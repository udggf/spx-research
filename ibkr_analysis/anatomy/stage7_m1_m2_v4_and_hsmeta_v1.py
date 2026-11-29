"""
Stage 7 — Model #1 (updown15_v4: Non-TA Microstructure + Derivatives + Deribit-IV + Calibrated)
        & Model #2 (hs_meta_v1: Dedicated Head Start "Hold vs Fade" Classifier + Dynamic Cap).

Strict chronological discipline (PREREG_AG_2026-11-25_crypto-4models_v1.md):
  - Model #1 (v4):
      * Train:      2025-01-01 .. 2026-05-31 (~98k 15m BTC+ETH windows)
      * Val/Calib:  2026-06-01 .. 2026-07-31 (~11.7k windows: early stopping + Platt/Isotonic calibration)
      * Selection:  2026-08-07 .. 2026-09-30 (55d Polymarket tape benchmark vs v3)
      * Sealed Cnf: 2026-10-01 .. 2026-11-13 (44d Sealed Confirmation vs v3)
  - Model #2 (hs_meta_v1):
      * Train/Sel:  ALL |H55| >= 3 bp Head Start windows in 2026-08-07 .. 2026-09-30 (55d)
      * Sealed Cnf: 2026-10-01 .. 2026-11-13 (44d) evaluated on EXACT audited m15_audit_rows.parquet fills!
"""
from __future__ import annotations

import json
import math
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb

DATA = Path("/home/replay/ctouch/data")
AUDIT_PATH = Path("/home/replay/ctouch/review_20261125/out/m15_audit_rows.parquet")
OUT_DIR = Path("/home/replay/ctouch/ag_v4_models_20261125")
OUT_DIR.mkdir(parents=True, exist_ok=True)

T_TR0 = int(datetime(2025, 1, 1, tzinfo=timezone.utc).timestamp())
T_VAL0 = int(datetime(2026, 6, 1, tzinfo=timezone.utc).timestamp())
T_SEL0 = int(datetime(2026, 8, 7, tzinfo=timezone.utc).timestamp())
T_CNF0 = int(datetime(2026, 10, 1, tzinfo=timezone.utc).timestamp())
T_END = int(datetime(2026, 11, 14, tzinfo=timezone.utc).timestamp())


def asof_align(ts_grid: np.ndarray, src_ts: np.ndarray, src_vals: np.ndarray, max_age_s: int) -> np.ndarray:
    """Strictly causal last-observation-carried-forward alignment: src_ts <= ts_grid, max age max_age_s."""
    idx = np.searchsorted(src_ts, ts_grid, side="right") - 1
    ok = idx >= 0
    ic = np.clip(idx, 0, len(src_ts) - 1)
    age = ts_grid - src_ts[ic]
    valid = ok & (age <= max_age_s)
    out = np.full(len(ts_grid), np.nan, dtype=np.float64)
    out[valid] = src_vals[ic[valid]]
    return out


def build_coin_panel_15m(coin: str) -> pd.DataFrame:
    """Build strictly causal 15m decision grid (ts <= t0 - 60) with Non-TA Derivatives + Deribit IV + Compact Flow."""
    t_s = time.time()
    sym = f"{coin}USDT"
    k = pd.read_parquet(DATA / f"klines_{sym}_1m.parquet").drop_duplicates("ts").sort_values("ts")
    k = k[(k["ts"] >= T_TR0 - 3 * 86400) & (k["ts"] <= T_END + 1800)].reset_index(drop=True)

    ts1 = k["ts"].to_numpy(dtype=np.int64)
    c1 = k["close"].to_numpy(dtype=np.float64)
    h1 = k["high"].to_numpy(dtype=np.float64)
    l1 = k["low"].to_numpy(dtype=np.float64)
    v1 = k["volume"].to_numpy(dtype=np.float64)
    nt1 = k["n_trades"].to_numpy(dtype=np.float64)
    tb1 = k["taker_base"].to_numpy(dtype=np.float64)

    # Dense 1-minute grid from min to max
    b1 = int(ts1.min()) // 60
    n1 = int(ts1.max()) // 60 - b1 + 1
    c_arr = np.full(n1, np.nan); m_arr = np.full(n1, np.nan)
    v_arr = np.zeros(n1); nt_arr = np.zeros(n1); tb_arr = np.zeros(n1)
    ix = (ts1 // 60 - b1).astype(np.int64)
    c_arr[ix] = c1
    m_arr[ix] = 0.5 * (h1 + l1)
    v_arr[ix] = v1
    nt_arr[ix] = nt1
    tb_arr[ix] = tb1
    c_arr = pd.Series(c_arr).ffill().to_numpy()
    m_arr = pd.Series(m_arr).ffill().to_numpy()
    lc = np.log(c_arr)
    lm = np.log(m_arr)
    r1m = np.r_[0.0, np.diff(lc)]
    cs_r2 = np.cumsum(r1m * r1m)
    cs_v = np.cumsum(v_arr)
    cs_tb = np.cumsum(tb_arr)
    cs_nt = np.cumsum(nt_arr)

    # 15-minute decision timestamps t0 in [T_TR0 .. T_END - 900]
    t0_grid = np.arange(T_TR0, T_END, 900, dtype=np.int64)
    # Bar ending at t0 is the bar with open_time = t0 - 60 (strictly closed BEFORE t0!)
    j = (t0_grid // 60 - 1) - b1
    # Outcome: 15m log return from close(t0-60) to close(t0+840) (Polymarket 15m up/down target!)
    j_end = (t0_grid // 60 + 14) - b1
    ok = (j >= 1450) & (j_end < n1)
    t0_grid, j, j_end = t0_grid[ok], j[ok], j_end[ok]

    # Target: up = 1 if close at t0+15m >= close at t0
    ret_fwd_bp = (lc[j_end] - lc[j]) * 1e4
    y_up = (ret_fwd_bp >= 0.0).astype(np.int8)

    # Compact price-action & spot-flow features (strictly <= j)
    def ret_bp(lag): return (lc[j] - lc[j - lag]) * 1e4
    def rv_15m_bp(win):
        var_1m = np.maximum(cs_r2[j] - cs_r2[j - win], 0.0) / win
        return np.sqrt(var_1m * 15.0) * 1e4
    def taker_imb(win):
        vv = cs_v[j] - cs_v[j - win]
        tb = cs_tb[j] - cs_tb[j - win]
        return np.where(vv > 1e-9, tb / np.where(vv > 1e-9, vv, 1.0) - 0.5, 0.0)

    r1, r3, r5, r15, r60, r240 = ret_bp(1), ret_bp(3), ret_bp(5), ret_bp(15), ret_bp(60), ret_bp(240)
    rv15 = rv_15m_bp(15)
    rv60 = rv_15m_bp(60)
    rv6h = rv_15m_bp(360)
    rv24h = rv_15m_bp(1440)
    r15_z = r15 / np.maximum(rv6h, 2.0)
    r60_z = r60 / np.maximum(rv6h * 2.0, 4.0)
    rv_ratio = rv15 / np.maximum(rv6h, 2.0)

    v15 = cs_v[j] - cs_v[j - 15]
    v6h_avg15 = (cs_v[j] - cs_v[j - 360]) / 24.0
    vol_z15 = np.log1p(v15 / np.maximum(v6h_avg15, 1e-9))
    nt15 = cs_nt[j] - cs_nt[j - 15]
    nt6h = cs_nt[j] - cs_nt[j - 360]
    tsz15 = np.where(nt15 > 0, v15 / np.maximum(nt15, 1.0), 0.0)
    tsz6h = np.where(nt6h > 0, (cs_v[j] - cs_v[j - 360]) / np.maximum(nt6h, 1.0), 1.0)
    trade_sz_z = np.log(np.maximum(tsz15, 1e-9) / np.maximum(tsz6h, 1e-9))

    # Strictly causal alignment point: t_obs = t0 - 60 (1 minute before window open, matching v3 early_signal!)
    t_obs = t0_grid - 60

    # 1) Futures Perp-Spot Basis (fut_prem2: 1m)
    fp = pd.read_parquet(DATA / f"fut_prem2_{sym}.parquet").drop_duplicates("ts").sort_values("ts")
    fp_ts = fp["ts"].to_numpy(dtype=np.int64)
    fp_v = fp["prem"].to_numpy(dtype=np.float64) * 1e4  # in bp
    prem = asof_align(t_obs, fp_ts, fp_v, 300)
    prem_15 = asof_align(t_obs - 900, fp_ts, fp_v, 600)
    prem_60 = asof_align(t_obs - 3600, fp_ts, fp_v, 600)
    prem_chg15 = prem - prem_15
    prem_chg60 = prem - prem_60
    # 6h rolling mean/std of prem on 1m series
    fp_s = pd.Series(fp_v)
    fp_z = ((fp_s - fp_s.rolling(360, min_periods=60).mean()) / np.maximum(fp_s.rolling(360, min_periods=60).std(), 0.2)).to_numpy()
    prem_z6h = asof_align(t_obs, fp_ts, fp_z, 300)

    # 2) Futures Metrics (5m: oi, ls_top, taker)
    fm = pd.read_parquet(DATA / f"fut_metrics_{sym}.parquet").drop_duplicates("ts").sort_values("ts")
    fm_ts = fm["ts"].to_numpy(dtype=np.int64)
    oi_v = fm["oi"].to_numpy(dtype=np.float64)
    ls_v = fm["ls_top"].to_numpy(dtype=np.float64)
    tk_v = fm["taker"].to_numpy(dtype=np.float64)
    oi_now = asof_align(t_obs, fm_ts, oi_v, 900)
    oi_15 = asof_align(t_obs - 900, fm_ts, oi_v, 900)
    oi_60 = asof_align(t_obs - 3600, fm_ts, oi_v, 900)
    oi_4h = asof_align(t_obs - 14400, fm_ts, oi_v, 900)
    oi_chg15 = (oi_now / np.maximum(oi_15, 1e-9) - 1.0) * 1e4
    oi_chg60 = (oi_now / np.maximum(oi_60, 1e-9) - 1.0) * 1e4
    oi_chg4h = (oi_now / np.maximum(oi_4h, 1e-9) - 1.0) * 1e4
    ls_now = asof_align(t_obs, fm_ts, ls_v, 900)
    ls_60 = asof_align(t_obs - 3600, fm_ts, ls_v, 900)
    ls_chg60 = ls_now - ls_60
    fut_taker = asof_align(t_obs, fm_ts, tk_v, 900)
    tk_s = pd.Series(tk_v).rolling(3, min_periods=1).mean().to_numpy()
    fut_taker15 = asof_align(t_obs, fm_ts, tk_s, 900)

    # 3) Funding Rate (8h)
    fn = pd.read_parquet(DATA / f"funding_{sym}.parquet").drop_duplicates("ts").sort_values("ts")
    funding = asof_align(t_obs, fn["ts"].to_numpy(dtype=np.int64), fn["rate"].to_numpy(dtype=np.float64) * 1e4, 36000)

    # 4) Deribit Short-Dated IV & 1h DVOL (ZERO in v3!)
    di = pd.read_parquet(DATA / f"deribit_shortiv_{coin}.parquet").drop_duplicates("ts").sort_values("ts")
    di_ts = di["ts"].to_numpy(dtype=np.int64)
    di_iv = di["iv"].to_numpy(dtype=np.float64)  # annualized % or decimal? check scale!
    if np.nanmedian(di_iv) < 5.0:
        di_iv = di_iv * 100.0
    deribit_iv = asof_align(t_obs, di_ts, di_iv, 1800)
    # Implied 15m 1-sigma move in bp: iv(%) / 100 / sqrt(35040) * 1e4
    iv_15m_bp = deribit_iv / 100.0 / math.sqrt(35040.0) * 1e4
    iv_to_rv6h = iv_15m_bp / np.maximum(rv6h, 2.0)

    dv = pd.read_parquet(DATA / f"dvol_{coin}_1h.parquet").drop_duplicates("ts").sort_values("ts")
    # Lag dvol by 3600s so bar closing at ts+3600 is strictly completed!
    dv_ts = dv["ts"].to_numpy(dtype=np.int64) + 3600
    dv_c = dv["close"].to_numpy(dtype=np.float64)
    dvol = asof_align(t_obs, dv_ts, dv_c, 7200)
    dvol_4h = asof_align(t_obs - 14400, dv_ts, dv_c, 7200)
    dvol_chg4h = dvol - dvol_4h

    # UTC session seasonality
    hod = ((t0_grid % 86400) / 3600.0)
    dow = ((t0_grid // 86400 + 4) % 7)  # 0=Mon .. 5=Sat, 6=Sun
    hr_sin = np.sin(2.0 * np.pi * hod / 24.0)
    hr_cos = np.cos(2.0 * np.pi * hod / 24.0)
    is_wknd = (dow >= 5).astype(np.float64)

    df = pd.DataFrame({
        "t0": t0_grid, "coin": coin, "y_up": y_up, "ret_fwd_bp": ret_fwd_bp.astype(np.float32),
        # Derivatives / positioning (11)
        "prem": prem, "prem_chg15": prem_chg15, "prem_chg60": prem_chg60, "prem_z6h": prem_z6h,
        "oi_chg15": oi_chg15, "oi_chg60": oi_chg60, "oi_chg4h": oi_chg4h,
        "ls_top": ls_now, "ls_chg60": ls_chg60, "fut_taker": fut_taker, "fut_taker15": fut_taker15, "funding": funding,
        # Options / vol regime (7)
        "deribit_iv": deribit_iv, "dvol": dvol, "dvol_chg4h": dvol_chg4h, "iv_to_rv6h": iv_to_rv6h,
        "rv15": rv15, "rv60": rv60, "rv6h": rv6h, "rv24h": rv24h, "rv_ratio": rv_ratio,
        # Compact price-action & flow (13)
        "r1": r1, "r3": r3, "r5": r5, "r15": r15, "r60": r60, "r240": r240,
        "r15_z": r15_z, "r60_z": r60_z,
        "spot_tk5": taker_imb(5), "spot_tk15": taker_imb(15), "spot_tk60": taker_imb(60),
        "vol_z15": vol_z15, "trade_sz_z": trade_sz_z,
        "hr_sin": hr_sin, "hr_cos": hr_cos, "is_wknd": is_wknd,
    })
    print(f"  Built {coin} 15m panel: {len(df):,} rows in {time.time()-t_s:.1f}s (iv med={np.nanmedian(deribit_iv):.1f}%, prem med={np.nanmedian(prem):.2f}bp)", flush=True)
    return df


def add_cross_coin(df_btc: pd.DataFrame, df_eth: pd.DataFrame) -> pd.DataFrame:
    """Attach strictly causal cross-coin features (BTC<->ETH)."""
    xcols = ["r5", "r15", "r60", "prem", "spot_tk15", "oi_chg15"]
    b_map = df_btc[["t0"] + xcols].rename(columns={c: f"x_{c}" for c in xcols})
    e_map = df_eth[["t0"] + xcols].rename(columns={c: f"x_{c}" for c in xcols})
    btc = df_btc.merge(e_map, on="t0", how="left")
    eth = df_eth.merge(b_map, on="t0", how="left")
    out = pd.concat([btc, eth], ignore_index=True).sort_values(["t0", "coin"]).reset_index(drop=True)
    out["is_eth"] = (out["coin"] == "ETH").astype(np.float32)
    out["r15_rel"] = out["r15"] - out["x_r15"]
    return out


def ece_score(y: np.ndarray, p: np.ndarray, n_bins: int = 10) -> float:
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        mk = (p >= bins[i]) & (p < bins[i + 1] if i < n_bins - 1 else p <= bins[i + 1])
        if mk.any():
            ece += mk.mean() * abs(y[mk].mean() - p[mk].mean())
    return float(ece)


def load_1s_hs_all() -> pd.DataFrame:
    """Compute exact 1-second Head Start H55, late_frac, and 15m Chainlink-TWAP stand-in label for ALL 15m BTC+ETH windows (7 Aug - 13 Nov)."""
    t0s = time.time()
    rows = []
    for coin in ("BTC", "ETH"):
        fs = [f for f in sorted((DATA / "klines_1s").glob(f"{coin}USDT-1s-2026-*.parquet")) if "2026-08-06" <= f.stem[-10:] <= "2026-11-14"]
        df = pd.concat([pd.read_parquet(f, columns=["ts", "high", "low"]) for f in fs], ignore_index=True)
        ts = df["ts"].to_numpy(dtype=np.int64)
        base = int(ts.min())
        arr = np.full(int(ts.max()) - base + 1, np.nan, dtype=np.float64)
        arr[ts - base] = np.log(0.5 * (df["high"].to_numpy(dtype=np.float64) + df["low"].to_numpy(dtype=np.float64)))
        lg = pd.Series(arr).ffill().to_numpy()

        for t0 in range(T_SEL0, T_END, 900):
            i = t0 - base
            if i < 70 or i + 900 >= len(lg):
                continue
            h55 = (lg[i - 6] - lg[i - 60: i - 5].mean()) * 1e4
            h60 = (lg[i - 1] - lg[i - 60: i].mean()) * 1e4
            sg = 1.0 if h55 >= 0 else -1.0
            lf = ((lg[i - 6] - lg[i - 16]) * 1e4 * sg / abs(h55)) if abs(h55) > 1e-6 else np.nan
            # Last 5s acceleration (t0-11 to t0-6)
            acc5 = (lg[i - 6] - lg[i - 11]) * 1e4 * sg
            # Exact 60s TWAP outcome (Polymarket Chainlink settlement stand-in)
            tw0 = lg[i - 60: i].mean()
            tw1 = lg[i + 840: i + 900].mean()
            up_twap = int(tw1 >= tw0)
            won_hs = int(up_twap == (1 if h55 >= 0 else 0))
            rows.append((t0, coin, h55, h60, lf, acc5, up_twap, won_hs))
    out = pd.DataFrame(rows, columns=["t0", "coin", "h55", "h60", "lf", "acc5", "up_twap", "won_hs"])
    # Cross-coin h55 agreement
    piv = out.pivot(index="t0", columns="coin", values="h55")
    out["other_h55"] = np.where(out["coin"] == "BTC", out["t0"].map(piv["ETH"]), out["t0"].map(piv["BTC"]))
    out["xcoin_agree"] = out["other_h55"] * np.sign(out["h55"])
    print(f"Built 1s Head Start table for ALL 7 Aug - 13 Nov windows: {len(out):,} rows in {time.time()-t0s:.1f}s", flush=True)
    return out


def eval_audit_subset(sub: pd.DataFrame, lbl: str) -> dict:
    """Exact day-level Sharpe, PnL, Ex2, and bootstrap P-value on audited Polymarket rows."""
    n = len(sub)
    if n < 5:
        return {"lbl": lbl, "n": n}
    pnl = sub["pnl"].to_numpy(dtype=np.float64)
    pnl_lv = sub["pnl_lv"].to_numpy(dtype=np.float64)
    won = sub["won"].to_numpy(dtype=np.float64)
    q = sub["q"].to_numpy(dtype=np.float64)
    # Day-level aggregation for Sharpe & bootstrap P
    gday = sub.groupby("day")["pnl"].sum()
    all_days = pd.date_range(sub["day"].min(), sub["day"].max()).strftime("%Y-%m-%d")
    dser = gday.reindex(all_days, fill_value=0.0).to_numpy(dtype=np.float64)
    sh = float(dser.mean() / (dser.std(ddof=1) + 1e-12) * math.sqrt(365.0))
    # Max DD on trade sequence
    eq = np.cumsum(pnl)
    dd = float((np.maximum.accumulate(np.r_[0.0, eq]) - np.r_[0.0, eq]).max())
    ex2 = float(np.sort(pnl)[:-2].sum()) if n > 4 else float(pnl.sum())
    # Bootstrap P(sum <= 0) on day returns
    rng = np.random.default_rng(42)
    idx = rng.integers(0, len(dser), size=(2000, len(dser)))
    p_val = float((dser[idx].sum(axis=1) <= 0).mean())
    return {
        "lbl": lbl, "n": n, "win": round(float(won.mean()), 4), "avg_q": round(float(q.mean()), 3),
        "pnl_07": round(float(pnl.sum()), 1), "pnl_lv": round(float(pnl_lv.sum()), 1),
        "sh_07": round(sh, 2), "dd_07": round(dd, 1), "pnl_dd": round(float(pnl.sum() / max(dd, 1.0)), 2),
        "ex2_07": round(ex2, 1), "p_val": round(p_val, 3),
    }


def main():
    t0 = time.time()
    print("=== Stage 7: Model #1 (updown15_v4) & Model #2 (hs_meta_v1) ===", flush=True)

    df_btc = build_coin_panel_15m("BTC")
    df_eth = build_coin_panel_15m("ETH")
    panel = add_cross_coin(df_btc, df_eth)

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
    ALL_V4_FEATS = NONTA_FEATS + COMPACT_TA_FEATS

    # =========================================================================
    # MODEL #1: updown15_v4 (Train Jan25-May26, Val/Calib Jun-Jul26, Test Aug-Nov26)
    # =========================================================================
    print("\n================ MODEL #1: updown15_v4 (Non-TA + Derivatives + IV + Calibrated) ================", flush=True)
    tr = panel[(panel["t0"] >= T_TR0) & (panel["t0"] < T_VAL0)].reset_index(drop=True)
    va = panel[(panel["t0"] >= T_VAL0) & (panel["t0"] < T_SEL0)].reset_index(drop=True)
    sel = panel[(panel["t0"] >= T_SEL0) & (panel["t0"] < T_CNF0)].reset_index(drop=True)
    cnf = panel[(panel["t0"] >= T_CNF0) & (panel["t0"] < T_END)].reset_index(drop=True)
    print(f"Splits: Train={len(tr):,} | Val/Calib={len(va):,} | Sel={len(sel):,} | Sealed Conf={len(cnf):,}", flush=True)

    v4_models = {}
    v4_preds = {}
    for mname, feats in [
        ("v4_nonta_only", NONTA_FEATS),
        ("v4_compact_ta", COMPACT_TA_FEATS),
        ("v4_hybrid_xgb", ALL_V4_FEATS),
    ]:
        X_tr, y_tr = tr[feats].to_numpy(np.float32), tr["y_up"].to_numpy(np.int32)
        X_va, y_va = va[feats].to_numpy(np.float32), va["y_up"].to_numpy(np.int32)
        X_se, y_se = sel[feats].to_numpy(np.float32), sel["y_up"].to_numpy(np.int32)
        X_cn, y_cn = cnf[feats].to_numpy(np.float32), cnf["y_up"].to_numpy(np.int32)

        clf = xgb.XGBClassifier(
            n_estimators=400, max_depth=3, learning_rate=0.03,
            subsample=0.75, colsample_bytree=0.75, min_child_weight=100,
            reg_lambda=10.0, reg_alpha=2.0, eval_metric="logloss",
            early_stopping_rounds=30, tree_method="hist", n_jobs=8, random_state=42,
        )
        clf.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], verbose=False)
        p_va_raw = clf.predict_proba(X_va)[:, 1]
        p_se_raw = clf.predict_proba(X_se)[:, 1]
        p_cn_raw = clf.predict_proba(X_cn)[:, 1]

        # Strict Platt logistic calibration fit ONLY on Val (Jun-Jul 2026)
        eps = 1e-5
        l_va = np.log(np.clip(p_va_raw, eps, 1 - eps) / (1 - np.clip(p_va_raw, eps, 1 - eps))).reshape(-1, 1)
        l_se = np.log(np.clip(p_se_raw, eps, 1 - eps) / (1 - np.clip(p_se_raw, eps, 1 - eps))).reshape(-1, 1)
        l_cn = np.log(np.clip(p_cn_raw, eps, 1 - eps) / (1 - np.clip(p_cn_raw, eps, 1 - eps))).reshape(-1, 1)
        cal = LogisticRegression(C=10.0).fit(l_va, y_va)
        p_se = cal.predict_proba(l_se)[:, 1]
        p_cn = cal.predict_proba(l_cn)[:, 1]

        for sp_lbl, yy, pp in [("Sel (Aug-Sep)", y_se, p_se), ("Conf (Oct-Nov)", y_cn, p_cn)]:
            auc = roc_auc_score(yy, pp)
            br = brier_score_loss(yy, pp)
            ll = log_loss(yy, pp)
            ece = ece_score(yy, pp)
            # Top 5% confidence accuracy (where v3 failed live!)
            conf = np.abs(pp - 0.5)
            q95 = np.percentile(conf, 95)
            top = conf >= q95
            acc95 = ((pp[top] >= 0.5).astype(int) == yy[top]).mean()
            mp95 = np.where(pp[top] >= 0.5, pp[top], 1 - pp[top]).mean()
            print(f"  {mname:15s} | {sp_lbl:14s} | AUC={auc:.4f} | Brier={br:.5f} | LogLoss={ll:.5f} | ECE={ece:.4f} | Top5%: acc={acc95:.3f} vs pred={mp95:.3f} (gap={acc95-mp95:+.3f})")

        # Top 10 features for v4_hybrid_xgb
        if mname == "v4_hybrid_xgb":
            imp = sorted(zip(feats, clf.feature_importances_), key=lambda x: x[1], reverse=True)
            print("  v4_hybrid_xgb top 12 features:", [(k, round(float(v), 4)) for k, v in imp[:12]])
            clf.save_model(str(OUT_DIR / "updown15_v4_hybrid.json"))
            v4_models["cal_coef"] = float(cal.coef_[0][0])
            v4_models["cal_int"] = float(cal.intercept_[0])
            v4_models["feats"] = feats

        v4_preds[mname] = (
            pd.DataFrame({"t0": sel["t0"], "coin": sel["coin"], "p_v4": p_se}),
            pd.DataFrame({"t0": cnf["t0"], "coin": cnf["coin"], "p_v4": p_cn}),
        )

    # Head-to-head comparison vs v3 on audited Polymarket m15_audit_rows (B0 & A_cap56)!
    audit = pd.read_parquet(AUDIT_PATH)
    p_v4_all = pd.concat(v4_preds["v4_hybrid_xgb"], ignore_index=True)
    p_nt_all = pd.concat(v4_preds["v4_nonta_only"], ignore_index=True).rename(columns={"p_v4": "p_nonta"})
    audit = audit.merge(p_v4_all, on=["t0", "coin"], how="left").merge(p_nt_all, on=["t0", "coin"], how="left")
    audit["per"] = np.where(audit["t0"] < T_CNF0, "Sel", "Conf")

    print("\n--- Head-to-Head Calibration on Audited v3 Trades (B0: 571 trades) ---")
    b0 = audit[audit["var"] == "B0"].copy()
    for per in ("Sel", "Conf"):
        sub = b0[b0["per"] == per].dropna(subset=["p", "p_v4"])
        # Direction v3 called: UP if p > 0.5 else DOWN; target is actual UP = won if side==UP else 1-won
        side_up = (sub["p"] >= 0.5).astype(int)
        y_up_act = np.where(side_up == 1, sub["won"], 1 - sub["won"])
        # Compare v3 predicted side prob vs v4 predicted side prob
        v4_agree = ((sub["p_v4"] >= 0.5).astype(int) == side_up)
        p_v3_side = np.where(side_up == 1, sub["p"], 1 - sub["p"])
        p_v4_side = np.where(side_up == 1, sub["p_v4"], 1 - sub["p_v4"])
        print(f"  B0 {per:4s} (N={len(sub):3d}): actual_win={sub['won'].mean():.3f} | v3_pred={p_v3_side.mean():.3f} (overconf={p_v3_side.mean()-sub['won'].mean():+.3f}) | v4_pred={p_v4_side.mean():.3f} (gap={p_v4_side.mean()-sub['won'].mean():+.3f})")
        s_ag = eval_audit_subset(sub[v4_agree], f"B0 + v4 AGREE ({per})")
        s_dg = eval_audit_subset(sub[~v4_agree], f"B0 + v4 DISAGREE ({per})")
        print(f"     v4 AGREE   : N={s_ag['n']:3d} Win={s_ag.get('win',0):.3f} PnL=${s_ag.get('pnl_07',0):+6.1f} (lv=${s_ag.get('pnl_lv',0):+6.1f}) Sh={s_ag.get('sh_07',0):+.2f}")
        print(f"     v4 DISAGREE: N={s_dg['n']:3d} Win={s_dg.get('win',0):.3f} PnL=${s_dg.get('pnl_07',0):+6.1f} (lv=${s_dg.get('pnl_lv',0):+6.1f}) Sh={s_dg.get('sh_07',0):+.2f}")

    print("\n--- Head Start Confirmation Comparison on Audited A_cap56 (302 trades): v3 lean vs v4 lean ---")
    a0 = audit[audit["var"] == "A_cap56"].copy()
    a0["hs_up"] = (a0["h55"] >= 0).astype(int)
    a0["lean_v3"] = (a0["p"] - 0.5) * np.where(a0["hs_up"] == 1, 1.0, -1.0)
    a0["lean_v4"] = (a0["p_v4"] - 0.5) * np.where(a0["hs_up"] == 1, 1.0, -1.0)
    a0["lean_nt"] = (a0["p_nonta"] - 0.5) * np.where(a0["hs_up"] == 1, 1.0, -1.0)
    for per in ("Sel", "Conf"):
        sub = a0[a0["per"] == per]
        print(f"  [{per}]")
        for lbl, mk in [
            ("A0_base (all cap56)",    np.ones(len(sub), bool)),
            ("v3 lean > 0",            sub["lean_v3"] > 0),
            ("v3 0 < lean <= 0.03",    (sub["lean_v3"] > 0) & (sub["lean_v3"] <= 0.03)),
            ("v3 lean > 0.03",         sub["lean_v3"] > 0.03),
            ("v4_hybrid lean > 0",     sub["lean_v4"] > 0),
            ("v4_nonta  lean > 0",     sub["lean_nt"] > 0),
            ("v3>0 AND v4>0",          (sub["lean_v3"] > 0) & (sub["lean_v4"] > 0)),
        ]:
            st = eval_audit_subset(sub[mk], lbl)
            print(f"    {lbl:22s}: N={st['n']:3d} Win={st.get('win',0):.3f} q={st.get('avg_q',0):.3f} PnL=${st.get('pnl_07',0):+6.1f} (lv=${st.get('pnl_lv',0):+6.1f}) Sh={st.get('sh_07',0):+.2f} DD=${st.get('dd_07',0):.0f} Ex2=${st.get('ex2_07',0):+6.1f} P={st.get('p_val',1):.3f}")

    # =========================================================================
    # MODEL #2: hs_meta_v1 (Purpose-Built Head Start "Hold vs Fade" Classifier)
    # =========================================================================
    print("\n================ MODEL #2: hs_meta_v1 (Purpose-Built Head Start Hold-vs-Fade) ================", flush=True)
    hs_all = load_1s_hs_all()
    # Join with our causal 15m panel + v4 predictions!
    hs_df = hs_all.merge(panel.drop(columns=["y_up", "ret_fwd_bp"]), on=["t0", "coin"], how="inner")
    hs_df = hs_df.merge(p_v4_all, on=["t0", "coin"], how="left")
    # Filter to Head Start trigger universe: |H55| >= 3.0 bp AND late_frac in [0, 1] (exact hs50f universe!)
    hs_df["abs_h"] = hs_df["h55"].abs()
    hs_df["sg"] = np.where(hs_df["h55"] >= 0, 1.0, -1.0)
    hs_df["z_h"] = hs_df["abs_h"] / np.maximum(hs_df["rv6h"], 2.0)
    hs_df["z_h_iv"] = hs_df["abs_h"] / np.maximum(hs_df["deribit_iv"] / 100.0 / math.sqrt(35040.0) * 1e4, 2.0)
    # Directional alignment features (signed with Head Start direction!)
    hs_df["r5_dir"] = hs_df["r5"] * hs_df["sg"]
    hs_df["r15_dir"] = hs_df["r15"] * hs_df["sg"]
    hs_df["r60_dir"] = hs_df["r60"] * hs_df["sg"]
    hs_df["prem_dir"] = hs_df["prem_chg15"] * hs_df["sg"]
    hs_df["tk5_dir"] = hs_df["spot_tk5"] * hs_df["sg"]
    hs_df["ftk_dir"] = (hs_df["fut_taker"] - 1.0) * hs_df["sg"]
    hs_df["lean_v4"] = (hs_df["p_v4"] - 0.5) * hs_df["sg"]
    hs_df["per"] = np.where(hs_df["t0"] < T_CNF0, "Sel", "Conf")

    hs_f = hs_df[(hs_df["abs_h"] >= 3.0) & (hs_df["lf"].between(0.0, 1.0))].copy()
    hs_sel = hs_f[hs_f["per"] == "Sel"].reset_index(drop=True)
    hs_cnf = hs_f[hs_f["per"] == "Conf"].reset_index(drop=True)
    print(f"Head Start hs50f-filtered universe (|H|>=3bp, lf in [0,1]): Sel={len(hs_sel):,} (win={hs_sel['won_hs'].mean():.3f}) | Sealed Conf={len(hs_cnf):,} (win={hs_cnf['won_hs'].mean():.3f})", flush=True)

    HS_FEATS_BASE = ["abs_h", "z_h", "z_h_iv", "lf", "acc5", "xcoin_agree", "r5_dir", "r15_dir", "r60_dir",
                     "prem_dir", "prem_z6h", "oi_chg15", "tk5_dir", "ftk_dir", "iv_to_rv6h", "rv_ratio", "dvol_chg4h", "is_eth"]
    HS_FEATS_PLUS = HS_FEATS_BASE + ["lean_v4"]

    # Fill NaNs strictly using Selection medians!
    meds = hs_sel[HS_FEATS_PLUS].median()

    def prep_X(df_, fcols):
        return df_[fcols].fillna(meds[fcols]).to_numpy(dtype=np.float64)

    # Fit 3 clean models STRICTLY on Selection (7 Aug - 30 Sep), evaluate on Sealed Conf (1 Oct - 13 Nov)!
    meta_scores = {}
    for name, fcols, kind in [
        ("M2_logit_pure_hs", HS_FEATS_BASE, "logit"),
        ("M2_logit_hs_v4",   HS_FEATS_PLUS, "logit"),
        ("M2_xgb_hs_v4",     HS_FEATS_PLUS, "xgb"),
    ]:
        X_s, y_s = prep_X(hs_sel, fcols), hs_sel["won_hs"].to_numpy(np.int32)
        X_c, y_c = prep_X(hs_cnf, fcols), hs_cnf["won_hs"].to_numpy(np.int32)
        if kind == "logit":
            sc = StandardScaler().fit(X_s)
            mdl = LogisticRegression(C=0.05, max_iter=500).fit(sc.transform(X_s), y_s)
            p_s = mdl.predict_proba(sc.transform(X_s))[:, 1]
            p_c = mdl.predict_proba(sc.transform(X_c))[:, 1]
            coef_top = sorted(zip(fcols, mdl.coef_[0]), key=lambda x: abs(x[1]), reverse=True)[:8]
        else:
            mdl = xgb.XGBClassifier(n_estimators=50, max_depth=2, learning_rate=0.05, subsample=0.75,
                                    colsample_bytree=0.75, min_child_weight=30, reg_lambda=15.0,
                                    eval_metric="logloss", random_state=42, n_jobs=4)
            mdl.fit(X_s, y_s)
            p_s = mdl.predict_proba(X_s)[:, 1]
            p_c = mdl.predict_proba(X_c)[:, 1]
            coef_top = sorted(zip(fcols, mdl.feature_importances_), key=lambda x: x[1], reverse=True)[:8]

        auc_c = roc_auc_score(y_c, p_c)
        br_c = brier_score_loss(y_c, p_c)
        ll_c = log_loss(y_c, p_c)
        # Compare vs simple |z_h| baseline (Family A sigmoid from M15_UPGRADES_repro.md!)
        p_base_c = 1.0 / (1.0 + np.exp(-(0.2412 + 0.2596 * hs_cnf["z_h"].to_numpy())))
        print(f"  {name:18s} | Conf ALL-HS (N={len(y_c):4d}): AUC={auc_c:.4f} | Brier={br_c:.5f} (base={brier_score_loss(y_c, p_base_c):.5f}) | LL={ll_c:.5f} (base={log_loss(y_c, p_base_c):.5f})")
        print(f"      top drivers: {[(k, round(float(v), 4)) for k, v in coef_top]}")

        # Map predictions onto exact audited Polymarket A_cap56 trades (302 trades: 234 Sel / 68 Conf)!
        pmap = pd.concat([
            pd.DataFrame({"t0": hs_sel["t0"], "coin": hs_sel["coin"], "p_meta": p_s}),
            pd.DataFrame({"t0": hs_cnf["t0"], "coin": hs_cnf["coin"], "p_meta": p_c}),
        ], ignore_index=True)
        a_m = a0.merge(pmap, on=["t0", "coin"], how="inner")
        # Polymarket fee at price q: conservative 0.07*q*(1-q)
        fee_07 = 0.07 * a_m["q"] * (1.0 - a_m["q"])
        a_m["edge"] = a_m["p_meta"] - (a_m["q"] + fee_07)

        # Pick best edge threshold strictly on Selection, then report BOTH Selection & Sealed Confirmation!
        for thr in (0.00, 0.02, 0.04, 0.06):
            st_s = eval_audit_subset(a_m[(a_m["per"] == "Sel") & (a_m["edge"] >= thr)], f"{name}_e{int(thr*100)}")
            st_c = eval_audit_subset(a_m[(a_m["per"] == "Conf") & (a_m["edge"] >= thr)], f"{name}_e{int(thr*100)}")
            print(f"      edge>={thr:.2f} | Sel: N={st_s['n']:3d} Win={st_s.get('win',0):.3f} PnL=${st_s.get('pnl_07',0):+6.1f} (Sh={st_s.get('sh_07',0):+.2f}) | "
                  f"Conf: N={st_c['n']:2d} Win={st_c.get('win',0):.3f} PnL=${st_c.get('pnl_07',0):+6.1f} (lv=${st_c.get('pnl_lv',0):+6.1f}, Sh={st_c.get('sh_07',0):+.2f}, Ex2=${st_c.get('ex2_07',0):+5.1f}, P={st_c.get('p_val',1):.3f})")
        meta_scores[name] = {"auc_conf": round(float(auc_c), 4), "brier_conf": round(float(br_c), 5), "top": [(k, round(float(v), 4)) for k, v in coef_top]}

    with open(OUT_DIR / "stage7_m1_m2_summary.json", "w") as f:
        json.dump({"v4": v4_models, "m2": meta_scores}, f, indent=2)
    print(f"\nStage 7 M1+M2 complete in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
