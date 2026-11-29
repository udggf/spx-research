"""Stage 7 Audit: Model #1 (updown15_v4) Full Polymarket Tape vs v3
& Model #2 (hs_meta_v1) Pre-Tape Training (Feb-Jul 2026) + Matched-N Price-Cap Ablation.

Strict zero-leakage chronological splits:
  - Model #1 (updown15_v4): Train 2025-01-01..2026-05-31, Val/Calib 2026-06-01..2026-07-31.
  - Model #2 (hs_meta_v1):  Train 2026-02-01..2026-07-31 (100% PRE-TAPE 1s klines!),
                            Val/Calib 2026-06-01..2026-07-31.
  - BOTH evaluated 100% OUT-OF-SAMPLE on:
      Selection:           2026-08-07 .. 2026-09-30 (55 days)
      Sealed Confirmation: 2026-10-01 .. 2026-11-13 (44 days)
  - Exact walk_honest Polymarket fill simulator matching m15_upgrade_test.py!
"""
from __future__ import annotations

import glob
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler

DATA = Path("/home/replay/ctouch/data")
REV_OUT = Path("/home/replay/ctouch/review_20261125/out")
OUT_DIR = Path("/home/replay/ctouch/ag_v4_models_20261125")

T_MIN = int(datetime(2026, 8, 7, tzinfo=timezone.utc).timestamp())
T_SPLIT = int(datetime(2026, 10, 1, tzinfo=timezone.utc).timestamp())
T_MAX = int(datetime(2026, 11, 14, tzinfo=timezone.utc).timestamp())

DAYS_SEL = pd.date_range("2026-08-07", "2026-09-30").strftime("%Y-%m-%d").tolist()
DAYS_CNF = pd.date_range("2026-10-01", "2026-11-13").strftime("%Y-%m-%d").tolist()
V3_CUT = 0.09774

# Import panel builder from stage7_m1_m2_v4_and_hsmeta_v1
import sys
sys.path.insert(0, str(OUT_DIR))
from stage7_m1_m2_v4_and_hsmeta_v1 import (
    build_coin_panel_15m,
    add_cross_coin,
    T_TR0,
    T_VAL0,
    T_SEL0,
    T_CNF0,
    T_END,
)

NONTA_FEATS = [
    "prem", "prem_chg15", "prem_chg60", "prem_z6h",
    "oi_chg15", "oi_chg60", "oi_chg4h", "ls_top", "ls_chg60", "fut_taker", "fut_taker15", "funding",
    "deribit_iv", "dvol", "dvol_chg4h", "iv_to_rv6h", "rv15", "rv60", "rv6h", "rv24h", "rv_ratio",
    "x_prem", "x_oi_chg15", "hr_sin", "hr_cos", "is_wknd", "is_eth",
]
COMPACT_TA_FEATS = [
    "r1", "r3", "r5", "r15", "r60", "r240", "r15_z", "r60_z",
    "spot_tk5", "spot_tk15", "spot_tk60", "vol_z15", "trade_sz_z",
    "x_r5", "x_r15", "x_r60", "x_spot_tk15", "r15_rel",
]
HYBRID_FEATS = NONTA_FEATS + COMPACT_TA_FEATS
T_TRAIN_END = T_VAL0


def fit_platt(p_raw: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    eps = 1e-5
    lg = np.log(np.clip(p_raw, eps, 1 - eps) / (1 - np.clip(p_raw, eps, 1 - eps))).reshape(-1, 1)
    cal = LogisticRegression(C=10.0).fit(lg, y)
    return float(cal.coef_[0][0]), float(cal.intercept_[0])


def apply_platt(p_raw: np.ndarray, a: float, b: float) -> np.ndarray:
    eps = 1e-5
    lg = np.log(np.clip(p_raw, eps, 1 - eps) / (1 - np.clip(p_raw, eps, 1 - eps)))
    return sigmoid(a * lg + b)


def fit_eval_xgb(panel: pd.DataFrame, feats: list[str], m_tr, m_va, m_se, m_co, mname: str):
    clf = xgb.XGBClassifier(
        n_estimators=400, max_depth=3, learning_rate=0.03,
        subsample=0.75, colsample_bytree=0.75, min_child_weight=100,
        reg_lambda=10.0, reg_alpha=2.0, eval_metric="logloss",
        early_stopping_rounds=30, tree_method="hist", n_jobs=8, random_state=42,
    )
    clf.fit(
        panel.loc[m_tr, feats].to_numpy(np.float32), panel.loc[m_tr, "y_up"].to_numpy(np.int32),
        eval_set=[(panel.loc[m_va, feats].to_numpy(np.float32), panel.loc[m_va, "y_up"].to_numpy(np.int32))],
        verbose=False,
    )
    p_va = clf.predict_proba(panel.loc[m_va, feats].to_numpy(np.float32))[:, 1]
    a, b = fit_platt(p_va, panel.loc[m_va, "y_up"].to_numpy(np.int32))
    p_all = apply_platt(clf.predict_proba(panel[feats].to_numpy(np.float32))[:, 1], a, b)
    print(f"  Fit {mname:12s} | Sel AUC={roc_auc_score(panel.loc[m_se,'y_up'], p_all[m_se]):.4f} | Conf AUC={roc_auc_score(panel.loc[m_co,'y_up'], p_all[m_co]):.4f}")
    return clf, p_all, (a, b)


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -20.0, 20.0)))


def logit(p: float) -> float:
    p = min(max(float(p), 1e-4), 1.0 - 1e-4)
    return math.log(p / (1.0 - p))


def walk_honest(buys, t_start, t_end, oi_target, cap, min_px=0.01, stake=50.0, slip_1c=True, fee_rate=0.07):
    usd = sh = fe = 0.0
    for ts, oi, p, sz in buys:
        if ts < t_start:
            continue
        if ts > t_end:
            break
        if oi != oi_target:
            continue
        q = p + (0.01 if slip_1c else 0.0)
        if q > cap + 1e-9:
            break
        if q < min_px - 1e-9 or q >= 0.999:
            continue
        take = min(sz, (stake - usd) / q)
        if take <= 1e-9:
            break
        usd += take * q
        sh += take
        fe += take * fee_rate * q * (1.0 - q)
        if usd >= stake - 1e-6:
            break
    avg_q = usd / sh if sh > 0 else float("nan")
    return usd, sh, fe, avg_q


def summarize_rows(rows: list[dict], days: list[str]) -> dict:
    if not rows:
        return dict(n=0, win=0.0, q=float("nan"), pnl=0.0, pnl_lv=0.0, roi=0.0, dd=0.0, ex2=0.0, p=1.0, sh=0.0)
    df = pd.DataFrame(rows).sort_values("t0")
    staked = float(df["usd"].sum())
    pnl = float(df["pnl"].sum())
    pnl_lv = float(df["pnl_lv"].sum())
    win = float(df["won"].mean())
    avg_q = float(df["usd"].sum() / df["sh"].sum())
    slot_pnl = df.groupby("t0")["pnl"].sum().sort_index().to_numpy()
    eq = np.concatenate([[0.0], np.cumsum(slot_pnl)])
    dd = float(np.max(np.maximum.accumulate(eq) - eq))
    by_day = df.groupby("day")["pnl"].sum().reindex(days, fill_value=0.0).to_numpy()
    rng = np.random.default_rng(42)
    idx = rng.integers(0, len(by_day), size=(5000, len(by_day)))
    p_le0 = float(np.mean(by_day[idx].sum(axis=1) <= 0.0))
    sd = float(np.std(by_day, ddof=1)) if len(by_day) > 1 else 0.0
    sh = (float(np.mean(by_day)) / sd * math.sqrt(365.0)) if sd > 0 else 0.0
    ex2 = float(np.sort(by_day)[:-2].sum()) if len(by_day) > 2 else pnl
    return dict(n=len(df), win=win, q=avg_q, pnl=pnl, pnl_lv=pnl_lv, roi=(pnl / staked if staked > 0 else 0.0), dd=dd, ex2=ex2, p=p_le0, sh=sh)


def fmt_s(s: dict) -> str:
    return (f"N={s['n']:3d} Win={s['win']:.3f} q={s['q']:.3f} "
            f"PnL=${s['pnl']:+7.1f} (lv=${s['pnl_lv']:+7.1f}) "
            f"Sh={s['sh']:+5.2f} DD=${s['dd']:5.0f} Ex2=${s['ex2']:+6.1f} P={s['p']:.3f}")


def load_all_1s_mid(symbol: str, min_day: str, max_day: str) -> tuple[int, np.ndarray]:
    files = sorted((DATA / "klines_1s").glob(f"{symbol}-1s-2026-*.parquet"))
    files = [f for f in files if min_day <= f.stem[-10:] <= max_day]
    dfs = [pd.read_parquet(f, columns=["ts", "high", "low"]) for f in files]
    df = pd.concat(dfs, ignore_index=True).sort_values("ts").drop_duplicates("ts")
    ts = df["ts"].to_numpy(dtype=np.int64)
    mid = 0.5 * (df["high"].to_numpy(dtype=np.float64) + df["low"].to_numpy(dtype=np.float64))
    base = int(ts[0])
    end = int(ts[-1])
    arr = np.full(end - base + 1, np.nan, dtype=np.float64)
    arr[ts - base] = np.log(mid)
    # Mark real gaps (> 30s missing) before ffill so we don't fabricate fake Head Starts across missing days!
    valid = ~np.isnan(arr)
    s = pd.Series(arr).ffill().to_numpy()
    return base, s, valid


def load_v3_refit() -> dict[tuple[int, str], tuple[float, float]]:
    # Search for pred_refit parquet files on train2
    cands = sorted(glob.glob("/home/replay/ctouch/**/pred_refit_2026-*.parquet", recursive=True))
    if not cands:
        print("  [WARN] pred_refit_2026-*.parquet not found; checking alternatives...")
        return {}
    dfs = [pd.read_parquet(fp, columns=["t", "coin", "r15", "p"]) for fp in cands]
    df = pd.concat(dfs, ignore_index=True).drop_duplicates(["t", "coin"])
    df = df[df["coin"].isin(["BTC", "ETH"])]
    return {(int(r.t), str(r.coin)): (float(r.p), float(r.r15)) for r in df.itertuples(index=False)}


def main():
    t_start = time.time()
    print("=== Stage 7 Tape Audit: Model #1 Standalone Tape & Model #2 Pre-Tape + Price-Cap Ablation ===")

    # 1. Build 15m panel & fit Model #1 variants (strictly Train <= May 2026, Calib Jun-Jul 2026)
    btc = build_coin_panel_15m("BTC")
    eth = build_coin_panel_15m("ETH")
    panel = add_cross_coin(btc, eth)
    panel["iv_bp15"] = panel["deribit_iv"] / 100.0 / math.sqrt(35040.0) * 1e4
    panel["ftk_imb"] = (panel["fut_taker"] - 1.0) / (panel["fut_taker"] + 1.0)

    m_tr = (panel["t0"] >= T_TR0) & (panel["t0"] < T_VAL0)
    m_va = (panel["t0"] >= T_VAL0) & (panel["t0"] < T_SEL0)
    m_se = (panel["t0"] >= T_SEL0) & (panel["t0"] < T_CNF0)
    m_co = (panel["t0"] >= T_CNF0) & (panel["t0"] < T_END)

    for mname, feats in [("v4_nonta", NONTA_FEATS), ("v4_hybrid", HYBRID_FEATS)]:
        _, p_all, _ = fit_eval_xgb(panel, feats, m_tr, m_va, m_se, m_co, mname)
        panel[f"p_{mname}"] = p_all

    # Index panel by (t0, coin)
    p_cols = [
        "p_v4_hybrid", "p_v4_nonta", "r5", "r15", "r60", "rv15", "rv60", "rv6h",
        "iv_bp15", "iv_to_rv6h", "prem", "prem_z6h", "oi_chg15", "ftk_imb",
        "spot_tk5", "spot_tk15", "hr_sin", "hr_cos", "is_eth", "x_r15",
    ]
    panel_map = {}
    for row in panel[panel["t0"] >= int(datetime(2026, 2, 1, tzinfo=timezone.utc).timestamp())][["t0", "coin"] + p_cols].itertuples(index=False):
        panel_map[(int(row[0]), str(row[1]))] = row[2:]

    # 2. Load 1s klines for ALL of Feb-Nov 2026 (265 days!)
    print("\nLoading 2026-02..2026-11 1s klines for Pre-Tape Model #2 training...")
    b_base, b_log, b_val = load_all_1s_mid("BTCUSDT", "2026-02-01", "2026-11-14")
    e_base, e_log, e_val = load_all_1s_mid("ETHUSDT", "2026-02-01", "2026-11-14")
    b_r2_cs = np.cumsum(np.diff(b_log, prepend=b_log[0]) ** 2)
    e_r2_cs = np.cumsum(np.diff(e_log, prepend=e_log[0]) ** 2)
    print(f"Loaded 1s BTC ({len(b_log):,}s) & ETH ({len(e_log):,}s) in {time.time()-t_start:.1f}s")

    # Build PRE-TAPE (Feb 1 .. Jul 31, 2026) Head Start events with exact hs50f_ok filter
    t_feb = int(datetime(2026, 2, 1, 3, 0, tzinfo=timezone.utc).timestamp())
    t_aug = int(datetime(2026, 8, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    pre_rows = []
    for t0 in range(t_feb, t_aug, 900):
        ib0 = t0 - b_base
        ie0 = t0 - e_base
        if ib0 < 7300 or ib0 + 905 >= len(b_log) or ie0 < 7300 or ie0 + 905 >= len(e_log):
            continue
        # Ensure real 1s data (not gap-filled) at start & settlement
        if not (b_val[ib0 - 6] and b_val[ib0 - 60] and b_val[ib0 + 899] and
                e_val[ie0 - 6] and e_val[ie0 - 60] and e_val[ie0 + 899]):
            continue
        h55_b = (b_log[ib0 - 6] - float(np.mean(b_log[ib0 - 60 : ib0 - 5]))) * 1e4
        h55_e = (e_log[ie0 - 6] - float(np.mean(e_log[ie0 - 60 : ie0 - 5]))) * 1e4
        # Exact TWAP settlement [t0-60..t0-1] vs [t0+840..t0+899] (Chainlink/Polymarket 1m TWAP)
        up_b = int(float(np.mean(b_log[ib0 + 840 : ib0 + 900])) >= float(np.mean(b_log[ib0 - 60 : ib0])))
        up_e = int(float(np.mean(e_log[ie0 + 840 : ie0 + 900])) >= float(np.mean(e_log[ie0 - 60 : ie0])))

        for coin, h55, oh55, log_arr, r2_cs, i0, up in (
            ("BTC", h55_b, h55_e, b_log, b_r2_cs, ib0, up_b),
            ("ETH", h55_e, h55_b, e_log, e_r2_cs, ie0, up_e),
        ):
            if abs(h55) < 3.0:
                continue
            sg = 1.0 if h55 > 0 else -1.0
            lf = (log_arr[i0 - 6] - log_arr[i0 - 16]) * 1e4 * sg / abs(h55)
            hs50f_ok = (0.0 <= lf <= 1.0) and (coin == "ETH" or oh55 * sg >= 3.0)
            if not hs50f_ok:
                continue
            pm = panel_map.get((t0, coin))
            if pm is None:
                continue
            var_1s = (r2_cs[i0 - 6] - r2_cs[i0 - 7206]) / 7200.0
            sig_15m_bp = math.sqrt(max(var_1s, 1e-12) * 900.0) * 1e4
            h_last5 = (log_arr[i0 - 6] - log_arr[i0 - 11]) * 1e4 * sg
            acc5 = h_last5 / max(abs(h55), 1.0)
            z_h55 = ((55.0 / 60.0) * abs(h55)) / max(sig_15m_bp, 1.0)
            p_v4_h, p_v4_n, r5, r15, r60, rv15, rv60, rv360, iv_bp15, iv_to_rv6h, prem_bp, prem_z6h, oi_chg15, ftk_imb, tk5, tk15, hr_sin, hr_cos, is_eth, x_r15 = pm
            iv_bp = iv_bp15 if (math.isfinite(iv_bp15) and iv_bp15 > 1.0) else sig_15m_bp
            z_h_iv = ((55.0 / 60.0) * abs(h55)) / max(iv_bp, 1.0)
            pre_rows.append(dict(
                t0=t0, coin=coin, won=int((up == 1) == (h55 > 0)),
                abs_h=abs(h55), z_h55=z_h55, z_h_iv=z_h_iv, lf=lf, acc5=acc5,
                xcoin_dir=oh55 * sg, xcoin_agree=float(oh55 * sg >= 3.0),
                r5_dir=r5 * sg, r15_dir=r15 * sg, r60_dir=r60 * sg,
                tk5_dir=tk5 * sg, tk15_dir=tk15 * sg,
                prem_dir=prem_z6h * sg if math.isfinite(prem_z6h) else 0.0,
                ftk_dir=ftk_imb * sg if math.isfinite(ftk_imb) else 0.0,
                oi_chg15=oi_chg15 if math.isfinite(oi_chg15) else 0.0,
                iv_to_rv6h=iv_to_rv6h if math.isfinite(iv_to_rv6h) else 1.0,
                lean_v4h=(p_v4_h - 0.5) * sg,
                lean_v4n=(p_v4_n - 0.5) * sg,
                is_eth=is_eth,
            ))

    pre_df = pd.DataFrame(pre_rows)
    print(f"Built PRE-TAPE (Feb-Jul 2026) hs50f_ok dataset: N={len(pre_df):,} (win={pre_df['won'].mean():.4f})")

    # Fit Model #2 variants STRICTLY on PRE-TAPE (Feb-Jul 2026) -> 100% OOS on BOTH Sel and Conf!
    M2_FEATS_PURE = ["z_h55", "z_h_iv", "abs_h", "lf", "acc5", "xcoin_dir", "r5_dir", "r15_dir", "r60_dir",
                     "tk5_dir", "prem_dir", "ftk_dir", "oi_chg15", "iv_to_rv6h", "is_eth"]
    M2_FEATS_WITH_V4 = M2_FEATS_PURE + ["lean_v4h", "lean_v4n"]

    m2_models = {}
    y_pre = pre_df["won"].values
    # 2a. 1-feature z_h55 baseline (exact match to m15_upgrade_test Family A, fit on Pre-Tape)
    lr_zh = LogisticRegression(C=1.0).fit(pre_df[["z_h55"]].values, y_pre)
    m2_models["M2_z_h55_only"] = ("raw", ["z_h55"], None, lr_zh)

    # 2b. 1-feature z_h_iv (Deribit Short-IV scaled head start)
    lr_ziv = LogisticRegression(C=1.0).fit(pre_df[["z_h_iv"]].values, y_pre)
    m2_models["M2_z_h_iv_only"] = ("raw", ["z_h_iv"], None, lr_ziv)

    # 2c. Regularized L2 Logistic (Pure HS + derivatives + IV)
    sc_pure = StandardScaler().fit(pre_df[M2_FEATS_PURE].fillna(0.0).values)
    lr_pure = LogisticRegression(C=0.05, max_iter=500).fit(sc_pure.transform(pre_df[M2_FEATS_PURE].fillna(0.0).values), y_pre)
    m2_models["M2_logit_pure_hs"] = ("scaled", M2_FEATS_PURE, sc_pure, lr_pure)

    # 2d. Regularized L2 Logistic (+ v4 leans)
    sc_v4 = StandardScaler().fit(pre_df[M2_FEATS_WITH_V4].fillna(0.0).values)
    lr_v4 = LogisticRegression(C=0.05, max_iter=500).fit(sc_v4.transform(pre_df[M2_FEATS_WITH_V4].fillna(0.0).values), y_pre)
    m2_models["M2_logit_hs_v4"] = ("scaled", M2_FEATS_WITH_V4, sc_v4, lr_v4)

    # 2e. Shallow XGB (train Feb-May, early stop Jun-Jul)
    m_p_tr = pre_df["t0"] < T_TRAIN_END
    m_p_va = ~m_p_tr
    xgb_m2 = xgb.XGBClassifier(
        n_estimators=250, max_depth=2, learning_rate=0.03,
        subsample=0.75, colsample_bytree=0.75, min_child_weight=80,
        reg_lambda=25.0, reg_alpha=3.0, eval_metric="logloss",
        early_stopping_rounds=25, random_state=42, n_jobs=4,
    )
    xgb_m2.fit(pre_df.loc[m_p_tr, M2_FEATS_WITH_V4], y_pre[m_p_tr],
               eval_set=[(pre_df.loc[m_p_va, M2_FEATS_WITH_V4], y_pre[m_p_va])], verbose=False)
    a_m2, b_m2 = fit_platt(xgb_m2.predict_proba(pre_df.loc[m_p_va, M2_FEATS_WITH_V4])[:, 1], y_pre[m_p_va])
    m2_models["M2_xgb_hs_v4"] = ("xgb", M2_FEATS_WITH_V4, (a_m2, b_m2), xgb_m2)

    print("Pre-Tape M2_logit_pure_hs coefs:",
          sorted(zip(M2_FEATS_PURE, np.round(lr_pure.coef_[0], 4)), key=lambda x: -abs(x[1]))[:8])

    # 3. Load Polymarket 15m TWAP markets (7 Aug .. 13 Nov) & v3 predictions
    v3_map = load_v3_refit()
    print(f"\nLoaded {len(v3_map):,} refit v3 predictions.")

    mkts = []
    with open(DATA / "pm_ud" / "markets.jsonl", encoding="utf-8") as f:
        for line in f:
            j = json.loads(line)
            if j.get("W") == 15 and j.get("coin") in ("BTC", "ETH") and j.get("twap"):
                t0 = int(j["t0"])
                if T_MIN <= t0 < T_MAX and j.get("up") in (0, 1):
                    mkts.append(j)
    mkts.sort(key=lambda x: (int(x["t0"]), x["coin"]))
    print(f"Loaded {len(mkts):,} Polymarket 15m TWAP markets (7 Aug .. 13 Nov).")

    # Build feature dataframe for all 15m markets
    m_rows = []
    for m in mkts:
        t0 = int(m["t0"])
        coin = str(m["coin"])
        up = int(m["up"])
        ib0 = t0 - b_base
        ie0 = t0 - e_base
        if ib0 < 7300 or ib0 + 10 >= len(b_log) or ie0 < 7300 or ie0 + 10 >= len(e_log):
            continue
        pm = panel_map.get((t0, coin))
        if pm is None:
            continue
        h55_b = (b_log[ib0 - 6] - float(np.mean(b_log[ib0 - 60 : ib0 - 5]))) * 1e4
        h55_e = (e_log[ie0 - 6] - float(np.mean(e_log[ie0 - 60 : ie0 - 5]))) * 1e4
        h60_b = (b_log[ib0 - 1] - float(np.mean(b_log[ib0 - 60 : ib0]))) * 1e4
        h60_e = (e_log[ie0 - 1] - float(np.mean(e_log[ie0 - 60 : ie0]))) * 1e4
        if coin == "BTC":
            h55, oh55, h60, log_arr, r2_cs, i0 = h55_b, h55_e, h60_b, b_log, b_r2_cs, ib0
        else:
            h55, oh55, h60, log_arr, r2_cs, i0 = h55_e, h55_b, h60_e, e_log, e_r2_cs, ie0
        var_1s = (r2_cs[i0 - 6] - r2_cs[i0 - 7206]) / 7200.0
        sig_15m_bp = math.sqrt(max(var_1s, 1e-12) * 900.0) * 1e4
        sg = 1.0 if h55 > 0 else -1.0
        lf = ((log_arr[i0 - 6] - log_arr[i0 - 16]) * 1e4 * sg / abs(h55)) if abs(h55) > 1e-9 else float("nan")
        hs50f_ok = (abs(h55) >= 3.0) and (0.0 <= lf <= 1.0) and (coin == "ETH" or oh55 * sg >= 3.0)
        h_last5 = (log_arr[i0 - 6] - log_arr[i0 - 11]) * 1e4 * sg
        acc5 = h_last5 / max(abs(h55), 1.0)
        z_h55 = ((55.0 / 60.0) * abs(h55)) / max(sig_15m_bp, 1.0)
        z_h60 = h60 / max(sig_15m_bp, 1.0)

        p_v4_h, p_v4_n, r5, r15, r60, rv15, rv60, rv360, iv_bp15, iv_to_rv6h, prem_bp, prem_z6h, oi_chg15, ftk_imb, tk5, tk15, hr_sin, hr_cos, is_eth, x_r15 = pm
        iv_bp = iv_bp15 if (math.isfinite(iv_bp15) and iv_bp15 > 1.0) else sig_15m_bp
        z_h_iv = ((55.0 / 60.0) * abs(h55)) / max(iv_bp, 1.0)
        p_v3, r15_v3 = v3_map.get((t0, coin), (float("nan"), float("nan")))

        m_rows.append(dict(
            id=m["id"], t0=t0, coin=coin, up=up,
            day=datetime.fromtimestamp(t0, timezone.utc).strftime("%Y-%m-%d"),
            per="Sel" if t0 < T_SPLIT else "Conf",
            h55=h55, oh55=oh55, h60=h60, lf=lf, hs50f_ok=hs50f_ok,
            abs_h=abs(h55), z_h55=z_h55, z_h_iv=z_h_iv, z_h60=z_h60, acc5=acc5,
            xcoin_dir=oh55 * sg, xcoin_agree=float(oh55 * sg >= 3.0),
            r5_dir=r5 * sg, r15_dir=r15 * sg, r60_dir=r60 * sg,
            tk5_dir=(tk5 - 0.5) * sg, tk15_dir=(tk15 - 0.5) * sg,
            prem_dir=prem_z6h * sg if math.isfinite(prem_z6h) else 0.0,
            ftk_dir=ftk_imb * sg if math.isfinite(ftk_imb) else 0.0,
            oi_chg15=oi_chg15 if math.isfinite(oi_chg15) else 0.0,
            iv_to_rv6h=iv_to_rv6h if math.isfinite(iv_to_rv6h) else 1.0,
            p_v3=p_v3, r15_v3=r15_v3, r15=r15,
            p_v4_h=p_v4_h, p_v4_n=p_v4_n,
            lean_v4h=(p_v4_h - 0.5) * sg, lean_v4n=(p_v4_n - 0.5) * sg,
            lean_v3=(p_v3 - 0.5) * sg if math.isfinite(p_v3) else float("nan"),
            is_eth=is_eth,
            won_hs=int((up == 1) == (h55 > 0)),
        ))

    fdf = pd.DataFrame(m_rows)
    # Score all Model #2 variants on fdf (100% OOS on BOTH Sel and Conf!)
    for mname, (kind, feats, aux, mdl) in m2_models.items():
        X = fdf[feats].fillna(0.0).values
        if kind == "raw":
            fdf[mname] = mdl.predict_proba(X)[:, 1]
        elif kind == "scaled":
            fdf[mname] = mdl.predict_proba(aux.transform(X))[:, 1]
        else:
            fdf[mname] = apply_platt(mdl.predict_proba(fdf[feats])[:, 1], *aux)

    # Print 100% OOS probability diagnostics for Model #2 on ALL hs50f_ok windows (Sel AND Conf!)
    print("\n================ MODEL #2 PRE-TAPE (100% OOS on Sel & Conf) PROBABILITY SKILL ================")
    for per in ("Sel", "Conf"):
        sub = fdf[(fdf["per"] == per) & (fdf["hs50f_ok"])]
        y = sub["won_hs"].values
        base_brier = brier_score_loss(y, np.full(len(y), y.mean()))
        print(f"  [{per}] hs50f_ok N={len(sub):,} (actual win={y.mean():.4f}, base Brier={base_brier:.5f})")
        for mname in m2_models:
            p = sub[mname].values
            auc = roc_auc_score(y, p)
            br = brier_score_loss(y, p)
            med = np.median(p)
            w_hi = y[p >= med].mean()
            w_lo = y[p < med].mean()
            print(f"    {mname:18s}: AUC={auc:.4f} | Brier={br:.5f} (dB={br-base_brier:+.5f}) | "
                  f"MeanP={p.mean():.4f} | TopHalf win={w_hi:.3f} vs BotHalf={w_lo:.3f} (spread={w_hi-w_lo:+.3f})")

    # Fit Selection-only Joint models for Model #1 comparison:
    # B_v3_H60: logit(p_v3) + z_h60  (benchmark from m15_upgrade_test)
    # B_v4h_H60: logit(p_v4_h) + z_h60
    # B_v3_v4n_H60: logit(p_v3) + logit(p_v4_n) + z_h60
    sel_j = fdf[(fdf["per"] == "Sel") & fdf["p_v3"].notna()].copy()
    lv3 = np.array([logit(p) for p in fdf["p_v3"].fillna(0.5)])
    lv4h = np.array([logit(p) for p in fdf["p_v4_h"]])
    lv4n = np.array([logit(p) for p in fdf["p_v4_n"]])
    zh60 = fdf["z_h60"].values
    sel_mask = (fdf["per"] == "Sel").values & fdf["p_v3"].notna().values

    lr_j_v3 = LogisticRegression(C=10.0).fit(np.column_stack([lv3[sel_mask], zh60[sel_mask]]), fdf.loc[sel_mask, "up"].values)
    lr_j_v4h = LogisticRegression(C=10.0).fit(np.column_stack([lv4h[sel_mask], zh60[sel_mask]]), fdf.loc[sel_mask, "up"].values)
    lr_j_combo = LogisticRegression(C=10.0).fit(np.column_stack([lv3[sel_mask], lv4n[sel_mask], zh60[sel_mask]]), fdf.loc[sel_mask, "up"].values)
    fdf["p_j_v3"] = lr_j_v3.predict_proba(np.column_stack([lv3, zh60]))[:, 1]
    fdf["p_j_v4h"] = lr_j_v4h.predict_proba(np.column_stack([lv4h, zh60]))[:, 1]
    fdf["p_j_combo"] = lr_j_combo.predict_proba(np.column_stack([lv3, lv4n, zh60]))[:, 1]

    # Choose Model #1 standalone thresholds strictly on Selection to match B0's trade rate (~3.5% of windows)
    v4h_conf_sel = np.abs(fdf.loc[fdf["per"] == "Sel", "p_v4_h"] - 0.5)
    cut_v4h_q95 = float(np.quantile(v4h_conf_sel, 0.95))
    cut_v4h_q97 = float(np.quantile(v4h_conf_sel, 0.97))
    v4n_conf_sel = np.abs(fdf.loc[fdf["per"] == "Sel", "p_v4_n"] - 0.5)
    cut_v4n_q95 = float(np.quantile(v4n_conf_sel, 0.95))
    print(f"\nSelection-only standalone cuts: v4_hybrid q95={cut_v4h_q95:.4f} q97={cut_v4h_q97:.4f} | v4_nonta q95={cut_v4n_q95:.4f}")

    # 4. Run EXACT walk_honest Polymarket Tape Simulation across all variants!
    print("\nRunning exact walk_honest Polymarket tape simulation across 7 Aug - 13 Nov...")
    trades_dir = DATA / "pm_ud" / "trades"
    res: dict[str, list[dict]] = {}

    def rec(vname, r, buys, td, want_up, cap, min_px=0.01, stake=50.0, extra=None):
        oi = 0 if want_up else 1
        live_rate = 0.05 if r.coin == "BTC" else 0.01
        usd, sh, fe07, avg_q = walk_honest(buys, td + 3, td + 5, oi, cap, min_px=min_px, stake=stake, fee_rate=0.07)
        if usd < 5.0 or sh <= 0:
            return False
        won = int(r.up == (1 if want_up else 0))
        pnl07 = (sh if won else 0.0) - usd - fe07
        pnl_lv = (sh if won else 0.0) - usd - fe07 * (live_rate / 0.07)
        d = dict(t0=r.t0, day=r.day, per=r.per, coin=r.coin, usd=usd, sh=sh, avg_q=avg_q, won=won, pnl=pnl07, pnl_lv=pnl_lv)
        if extra:
            d.update(extra)
        res.setdefault(vname, []).append(d)
        return True

    for r in fdf.itertuples(index=False):
        tf = trades_dir / f"{r.id}.json"
        if not tf.exists():
            continue
        raw = json.loads(tf.read_text(encoding="utf-8"))
        seen = set()
        buys = []
        for item in raw:
            if item[1] != "BUY":
                continue
            key = (int(item[0]), int(item[2]), float(item[3]), float(item[4]))
            if key not in seen:
                seen.add(key)
                buys.append(key)
        if not buys:
            continue
        buys.sort(key=lambda x: (x[0], -x[2]))
        t0 = r.t0

        # === MODEL #1: Standalone & Joint Tape Comparison (td = t0 + 3) ===
        if math.isfinite(r.p_v3) and math.isfinite(r.r15_v3) and abs(r.r15_v3) <= 3.0:
            if abs(r.p_v3 - 0.5) >= V3_CUT:
                v_up = r.p_v3 > 0.5
                rec("M1_B0_v3_cap70", r, buys, t0 + 3, v_up, 0.70, min_px=0.4501)
                rec("M1_C1_v3_cap62", r, buys, t0 + 3, v_up, 0.62, min_px=0.4501)
            # Joint B2 benchmarks (edge >= 0.05)
            for jname, pj in (("M1_J_v3_H60_e50", r.p_j_v3),
                              ("M1_J_v4h_H60_e50", r.p_j_v4h),
                              ("M1_J_v3v4n_H60_e50", r.p_j_combo)):
                j_up = pj >= 0.5
                pf = pj if j_up else (1.0 - pj)
                cap_j = min(0.62, pf - 0.07 * pf * (1.0 - pf) - 0.050)
                if cap_j > 0.45:
                    rec(jname, r, buys, t0 + 3, j_up, cap_j, min_px=0.4501)

        if abs(r.r15) <= 300.0:  # match v3's 3% (300bp) r15 sanity cap
            # Standalone v4_hybrid
            c_v4h = abs(r.p_v4_h - 0.5)
            if c_v4h >= cut_v4h_q95:
                rec("M1_v4h_q95_cap62", r, buys, t0 + 3, r.p_v4_h > 0.5, 0.62, min_px=0.4501)
                rec("M1_v4h_q95_cap70", r, buys, t0 + 3, r.p_v4_h > 0.5, 0.70, min_px=0.4501)
            if c_v4h >= cut_v4h_q97:
                rec("M1_v4h_q97_cap62", r, buys, t0 + 3, r.p_v4_h > 0.5, 0.62, min_px=0.4501)
            # Edge-based v4_hybrid (calibrated p_side - fee - 0.03)
            v4_up = r.p_v4_h > 0.5
            pf4 = r.p_v4_h if v4_up else (1.0 - r.p_v4_h)
            cap4 = min(0.62, pf4 - 0.07 * pf4 * (1.0 - pf4) - 0.03)
            if cap4 > 0.45:
                rec("M1_v4h_edge3c", r, buys, t0 + 3, v4_up, cap4, min_px=0.4501)
            # Pure non-TA standalone
            if abs(r.p_v4_n - 0.5) >= cut_v4n_q95:
                rec("M1_v4n_q95_cap62", r, buys, t0 + 3, r.p_v4_n > 0.5, 0.62, min_px=0.4501)

        # === MODEL #2: Head Start Static Caps vs Pre-Tape Dynamic Caps (td = t0 - 5) ===
        if r.hs50f_ok:
            want_up = r.h55 > 0
            ex = dict(
                p_zh=r.M2_z_h55_only, p_ziv=r.M2_z_h_iv_only,
                p_pure=r.M2_logit_pure_hs, p_v4=r.M2_logit_hs_v4, p_xgb=r.M2_xgb_hs_v4,
                lean_v3=r.lean_v3, lean_v4h=r.lean_v4h, lean_v4n=r.lean_v4n,
            )
            rec("HS_static_cap56", r, buys, t0 - 5, want_up, 0.56, extra=ex)
            rec("HS_static_cap54", r, buys, t0 - 5, want_up, 0.54, extra=ex)
            rec("HS_static_cap53", r, buys, t0 - 5, want_up, 0.53, extra=ex)
            rec("HS_static_cap52", r, buys, t0 - 5, want_up, 0.52, extra=ex)
            # v3 tail-veto test (veto if v3_lean > 0.03, keep everything else!)
            if not (math.isfinite(r.lean_v3) and r.lean_v3 > 0.03):
                rec("HS_cap56_veto_v3tail", r, buys, t0 - 5, want_up, 0.56)
                rec("HS_cap53_veto_v3tail", r, buys, t0 - 5, want_up, 0.53)
            # Pre-tape dynamic caps: cap = min(0.58, p_hat - fee - edge)
            for tag, p_hat in (
                ("M2_z_h55", r.M2_z_h55_only),
                ("M2_z_iv", r.M2_z_h_iv_only),
                ("M2_logit_pure", r.M2_logit_pure_hs),
                ("M2_logit_v4", r.M2_logit_hs_v4),
                ("M2_xgb_v4", r.M2_xgb_hs_v4),
            ):
                fe = 0.07 * p_hat * (1.0 - p_hat)
                for me_lbl, me in (("e25", 0.025), ("e40", 0.040)):
                    cap_d = min(0.58, p_hat - fe - me)
                    if cap_d >= 0.45:
                        rec(f"HS_{tag}_{me_lbl}", r, buys, t0 - 5, want_up, cap_d)

    # 5. Print Full Model #1 & Model #2 Tape Tables
    print("\n================ MODEL #1: FULL POLYMARKET TAPE RESULTS (walk_honest, 1c slip) ================")
    m1_names = [
        "M1_B0_v3_cap70", "M1_C1_v3_cap62",
        "M1_v4h_q95_cap70", "M1_v4h_q95_cap62", "M1_v4h_q97_cap62", "M1_v4h_edge3c", "M1_v4n_q95_cap62",
        "M1_J_v3_H60_e50", "M1_J_v4h_H60_e50", "M1_J_v3v4n_H60_e50",
    ]
    for vn in m1_names:
        rows = res.get(vn, [])
        s_sel = summarize_rows([x for x in rows if x["per"] == "Sel"], DAYS_SEL)
        s_cnf = summarize_rows([x for x in rows if x["per"] == "Conf"], DAYS_CNF)
        print(f"  {vn:20s} | SEL : {fmt_s(s_sel)}")
        print(f"  {'':20s} | CONF: {fmt_s(s_cnf)}")

    print("\n================ MODEL #2: HEAD START STATIC CAPS vs PRE-TAPE DYNAMIC CAPS (100% OOS) ================")
    hs_names = [
        "HS_static_cap56", "HS_static_cap54", "HS_static_cap53", "HS_static_cap52",
        "HS_cap56_veto_v3tail", "HS_cap53_veto_v3tail",
        "HS_M2_z_h55_e25", "HS_M2_z_h55_e40",
        "HS_M2_z_iv_e25", "HS_M2_z_iv_e40",
        "HS_M2_logit_pure_e25", "HS_M2_logit_pure_e40",
        "HS_M2_logit_v4_e25", "HS_M2_logit_v4_e40",
        "HS_M2_xgb_v4_e25", "HS_M2_xgb_v4_e40",
    ]
    for vn in hs_names:
        rows = res.get(vn, [])
        s_sel = summarize_rows([x for x in rows if x["per"] == "Sel"], DAYS_SEL)
        s_cnf = summarize_rows([x for x in rows if x["per"] == "Conf"], DAYS_CNF)
        print(f"  {vn:22s} | SEL : {fmt_s(s_sel)}")
        print(f"  {'':22s} | CONF: {fmt_s(s_cnf)}")

    # 6. CRITICAL ABLATION: Pure p_hat split INSIDE HS_static_cap56 and HS_static_cap53 (independent of q!)
    print("\n================ MODEL #2 ABLATION: PURE p_hat SPLIT INSIDE FIXED CAPS (ZERO q-CONFOUNDING) ================")
    for cap_name in ("HS_static_cap56", "HS_static_cap53"):
        df_c = pd.DataFrame(res[cap_name])
        print(f"\n  --- Inside {cap_name} ---")
        for col in ("p_zh", "p_ziv", "p_pure", "p_v4", "p_xgb"):
            med_sel = df_c.loc[df_c["per"] == "Sel", col].median()
            for per, days in (("Sel", DAYS_SEL), ("Conf", DAYS_CNF)):
                sub = df_c[df_c["per"] == per]
                hi = summarize_rows(sub[sub[col] >= med_sel].to_dict("records"), days)
                lo = summarize_rows(sub[sub[col] < med_sel].to_dict("records"), days)
                print(f"    {col:7s} [{per:4s}] | TOP-HALF: {fmt_s(hi)}")
                print(f"    {'':7s} {'':6s} | BOT-HALF: {fmt_s(lo)}")

    print(f"\nCompleted tape audit in {time.time()-t_start:.1f}s")


if __name__ == "__main__":
    main()
