"""Stage 7 Model #4 (inwindow_exit_v1): Volatility-Scaled Survival-Probability
Early-Exit & Add-On Risk Manager for 15m Head Start Trades.

ZERO-LEAKAGE DESIGN:
  - Survival probability P_survive(k | z_rem_rv, z_rem_iv, delta_c, xcoin_c, k) is fit STRICTLY on
    PRE-TAPE 1-second klines (2026-02-01 .. 2026-07-31) across all hs50f_ok 15m Head Start windows!
  - Thresholds (exit_margin, add_margin) evaluated strictly on:
      Selection:           2026-08-07 .. 2026-09-30 (234 A_cap56 trades)
      Sealed Confirmation: 2026-10-01 .. 2026-11-13 ( 68 A_cap56 trades)
  - Exact fill simulator matching hs_inwindow.py (1c worse bid/ask, both 0.07 fee and live Gamma 0.05/0.01 fee).
"""
from __future__ import annotations

import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ndtr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler

DATA = Path("/home/replay/ctouch/data")
REV_OUT = Path("/home/replay/ctouch/review_20261125/out")
OUT_DIR = Path("/home/replay/ctouch/ag_v4_models_20261125")

DAYS_SEL = pd.date_range("2026-08-07", "2026-09-30").strftime("%Y-%m-%d").tolist()
DAYS_CNF = pd.date_range("2026-10-01", "2026-11-13").strftime("%Y-%m-%d").tolist()


def load_all_1s_mid(symbol: str, min_day: str, max_day: str):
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
    valid = ~np.isnan(arr)
    s = pd.Series(arr).ffill().to_numpy()
    return base, s, valid


def load_causal_iv_15m(coin: str) -> pd.DataFrame:
    iv = pd.read_parquet(DATA / f"deribit_shortiv_{coin}.parquet").sort_values("ts")
    iv = iv[iv["ts"] >= int(datetime(2026, 1, 25, tzinfo=timezone.utc).timestamp())].copy()
    iv["iv_15m_bp"] = iv["iv"] * 1e4 / math.sqrt(365.0 * 96.0)
    return iv[["ts", "iv_15m_bp"]].rename(columns={"ts": "t_feat"})


def vwap(prints, need_sh):
    got = val = 0.0
    for p, s in prints:
        t = min(s, need_sh - got)
        if t <= 0:
            break
        got += t
        val += t * p
    return (val / got, got) if got > 0 else (None, 0.0)


def summarize_delta(name: str, hold_pnl: np.ndarray, new_pnl: np.ndarray, acted: np.ndarray,
                    days_col: np.ndarray, days_grid: list[str]) -> dict:
    diff = new_pnl - hold_pnl
    n_act = int(acted.sum())
    by_day_h = pd.Series(hold_pnl).groupby(days_col).sum().reindex(days_grid, fill_value=0.0).to_numpy()
    by_day_n = pd.Series(new_pnl).groupby(days_col).sum().reindex(days_grid, fill_value=0.0).to_numpy()
    by_day_d = by_day_n - by_day_h
    rng = np.random.default_rng(7)
    idx = rng.integers(0, len(days_grid), size=(5000, len(days_grid)))
    p_no_gain = float(np.mean(by_day_d[idx].sum(axis=1) <= 0.0))

    def sh_dd(arr, trade_pnl):
        sd = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
        sh = (float(np.mean(arr)) / sd * math.sqrt(365.0)) if sd > 0 else 0.0
        eq = np.concatenate([[0.0], np.cumsum(trade_pnl)])
        dd = float(np.max(np.maximum.accumulate(eq) - eq))
        return sh, dd

    sh_h, dd_h = sh_dd(by_day_h, hold_pnl)
    sh_n, dd_n = sh_dd(by_day_n, new_pnl)
    return dict(
        name=name, n_act=n_act,
        hold_sum=float(hold_pnl.sum()), new_sum=float(new_pnl.sum()), delta=float(diff.sum()),
        sh_h=sh_h, sh_n=sh_n, dd_h=dd_h, dd_n=dd_n,
        worst_h=float(hold_pnl.min()), worst_n=float(new_pnl.min()),
        p_no_gain=p_no_gain,
    )


def main():
    t_start = time.time()
    print("=== Stage 7 Model #4: inwindow_exit_v1 (Pre-Tape Survival-Prob Early Exit & Add-On) ===")

    # 1. Load 1s klines (Feb-Nov 2026) and Deribit Short-IV
    b_base, b_log, b_val = load_all_1s_mid("BTCUSDT", "2026-02-01", "2026-11-14")
    e_base, e_log, e_val = load_all_1s_mid("ETHUSDT", "2026-02-01", "2026-11-14")
    b_r2_cs = np.cumsum(np.diff(b_log, prepend=b_log[0]) ** 2)
    e_r2_cs = np.cumsum(np.diff(e_log, prepend=e_log[0]) ** 2)
    iv_map = {"BTC": load_causal_iv_15m("BTC"), "ETH": load_causal_iv_15m("ETH")}
    print(f"Loaded 1s BTC/ETH + Deribit IV in {time.time()-t_start:.1f}s")

    # 2. Build PRE-TAPE (Feb 1 .. Jul 31, 2026) in-window survival training panel at k in {1, 3, 5}
    t_feb = int(datetime(2026, 2, 1, 6, 30, tzinfo=timezone.utc).timestamp())
    t_aug = int(datetime(2026, 8, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    pre_rows = []
    for t0 in range(t_feb, t_aug, 900):
        ib0 = t0 - b_base
        ie0 = t0 - e_base
        if ib0 < 22000 or ib0 + 905 >= len(b_log) or ie0 < 22000 or ie0 + 905 >= len(e_log):
            continue
        if not (b_val[ib0 - 6] and b_val[ib0 + 899] and e_val[ie0 - 6] and e_val[ie0 + 899]):
            continue
        h55_b = (b_log[ib0 - 6] - float(np.mean(b_log[ib0 - 60 : ib0 - 5]))) * 1e4
        h55_e = (e_log[ie0 - 6] - float(np.mean(e_log[ie0 - 60 : ie0 - 5]))) * 1e4
        s0_b = float(np.mean(b_log[ib0 - 60 : ib0]))
        s0_e = float(np.mean(e_log[ie0 - 60 : ie0]))
        up_b = int(float(np.mean(b_log[ib0 + 840 : ib0 + 900])) >= s0_b)
        up_e = int(float(np.mean(e_log[ie0 + 840 : ie0 + 900])) >= s0_e)

        for coin, h55, oh55, log_arr, olog_arr, r2_cs, i0, oi0, s0, os0, up in (
            ("BTC", h55_b, h55_e, b_log, e_log, b_r2_cs, ib0, ie0, s0_b, s0_e, up_b),
            ("ETH", h55_e, h55_b, e_log, b_log, e_r2_cs, ie0, ib0, s0_e, s0_b, up_e),
        ):
            if abs(h55) < 3.0:
                continue
            sg = 1.0 if h55 > 0 else -1.0
            lf = (log_arr[i0 - 6] - log_arr[i0 - 16]) * 1e4 * sg / abs(h55)
            if not ((0.0 <= lf <= 1.0) and (coin == "ETH" or oh55 * sg >= 3.0)):
                continue
            won = int((up == 1) == (h55 > 0))
            # 6h realized vol (scaled to 15m bp) strictly before t0
            var_6h = (r2_cs[i0 - 6] - r2_cs[i0 - 21606]) / 21600.0
            var_2h = (r2_cs[i0 - 6] - r2_cs[i0 - 7206]) / 7200.0
            rv6h_15m = math.sqrt(max(var_6h, 1e-12) * 900.0) * 1e4
            rv2h_15m = math.sqrt(max(var_2h, 1e-12) * 900.0) * 1e4
            for k in (1, 3, 5):
                ck = sg * (log_arr[i0 + 60 * k - 1] - s0) * 1e4
                ck_prev = sg * (log_arr[i0 + 60 * (k - 1) - 1] - s0) * 1e4
                ock = sg * (olog_arr[oi0 + 60 * k - 1] - os0) * 1e4
                pre_rows.append(dict(
                    t0=t0, t_feat=t0 - 60, coin=coin, k=k, won=won,
                    c=ck, dc=ck - ck_prev, oc=ock, abs_h=abs(h55),
                    rv6h_15m=rv6h_15m, rv2h_15m=rv2h_15m, is_eth=float(coin == "ETH"),
                ))

    pre_df = pd.DataFrame(pre_rows)
    # Join Deribit Short-IV strictly causal (ts <= t0 - 60)
    pre_parts = []
    for coin in ("BTC", "ETH"):
        sub = pre_df[pre_df["coin"] == coin].sort_values("t_feat")
        sub = pd.merge_asof(sub, iv_map[coin], on="t_feat", direction="backward", tolerance=1800)
        pre_parts.append(sub)
    pre_df = pd.concat(pre_parts, ignore_index=True)
    pre_df["iv_15m_bp"] = pre_df["iv_15m_bp"].fillna(pre_df["rv6h_15m"])

    # Compute remaining-time volatility-scaled z-scores
    # Remaining time to TWAP midpoint (14.5m) is (14.5 - k) minutes
    def add_z_feats(d: pd.DataFrame) -> pd.DataFrame:
        rem_sqrt = np.sqrt(np.maximum(14.5 - d["k"].values, 1.0) / 15.0)
        sig_blend = np.sqrt(np.maximum(d["rv6h_15m"].values, 1.0) * np.maximum(d["iv_15m_bp"].values, 1.0))
        d["z_rem_rv"] = d["c"].values / (np.maximum(d["rv6h_15m"].values, 1.0) * rem_sqrt)
        d["z_rem_iv"] = d["c"].values / (np.maximum(d["iv_15m_bp"].values, 1.0) * rem_sqrt)
        d["z_rem_bl"] = d["c"].values / (sig_blend * rem_sqrt)
        d["z_dc"] = d["dc"].values / np.maximum(sig_blend * math.sqrt(1.0 / 15.0), 1.0)
        d["z_oc"] = d["oc"].values / (np.maximum(d["rv6h_15m"].values, 1.0) * rem_sqrt)
        return d

    pre_df = add_z_feats(pre_df)
    print(f"Built PRE-TAPE (Feb-Jul) survival dataset: {len(pre_df):,} rows ({len(pre_df)//3:,} HS trades x 3 checkpoints)")

    # Fit survival models STRICTLY on PRE-TAPE (Feb-Jul) separately or pooled across k
    # Model S1: Theoretical Gaussian survival Phi(z_rem_bl) (zero fitted params!)
    # Model S2: 1-param calibrated logistic on z_rem_bl (fit on Pre-Tape)
    # Model S3: Full survival logistic on (z_rem_bl, z_rem_rv, z_rem_iv, z_dc, z_oc, k/5, is_eth) (fit on Pre-Tape)
    lr_zbl = LogisticRegression(C=10.0).fit(pre_df[["z_rem_bl"]].values, pre_df["won"].values)
    S_FEATS = ["z_rem_bl", "z_rem_rv", "z_rem_iv", "z_dc", "z_oc", "k", "is_eth"]
    sc_s = StandardScaler().fit(pre_df[S_FEATS].values)
    lr_full = LogisticRegression(C=0.2, max_iter=500).fit(sc_s.transform(pre_df[S_FEATS].values), pre_df["won"].values)
    print(f"Pre-Tape S2 (z_rem_bl): intercept={lr_zbl.intercept_[0]:+.4f}, coef={lr_zbl.coef_[0][0]:+.4f}")
    print("Pre-Tape S3 (full) coefs:", list(zip(S_FEATS, np.round(lr_full.coef_[0], 4))))

    # 3. Rebuild exact A_cap56 in-window book prices for ALL 302 audited trades (matching hs_inwindow.py)
    m15 = pd.read_parquet(REV_OUT / "m15_audit_rows.parquet")
    A = m15[m15["var"] == "A_cap56"].sort_values(["t0", "coin"]).reset_index(drop=True)
    ids = {}
    with open(DATA / "pm_ud" / "markets.jsonl", encoding="utf-8") as f:
        for line in f:
            j = json.loads(line)
            if j.get("W") == 15 and j.get("coin") in ("BTC", "ETH"):
                ids[(int(j["t0"]), j["coin"])] = j["id"]

    tr_rows = []
    for r in A.itertuples(index=False):
        coin = r.coin
        up = r.h55 > 0
        oi = 0 if up else 1
        sg = 1.0 if up else -1.0
        if coin == "BTC":
            log_arr, olog_arr, r2_cs, i0, oi0 = b_log, e_log, b_r2_cs, r.t0 - b_base, r.t0 - e_base
        else:
            log_arr, olog_arr, r2_cs, i0, oi0 = e_log, b_log, e_r2_cs, r.t0 - e_base, r.t0 - b_base
        s0 = float(np.mean(log_arr[i0 - 60 : i0]))
        os0 = float(np.mean(olog_arr[oi0 - 60 : oi0]))
        var_6h = (r2_cs[i0 - 6] - r2_cs[i0 - 21606]) / 21600.0
        rv6h_15m = math.sqrt(max(var_6h, 1e-12) * 900.0) * 1e4

        raw = json.loads((DATA / "pm_ud" / "trades" / f"{ids[(r.t0, coin)]}.json").read_text())
        seen = set()
        tr = []
        for it in raw:
            key = (int(it[0]), it[1], int(it[2]), float(it[3]), float(it[4]))
            if key not in seen:
                seen.add(key)
                tr.append(key)
        tr.sort(key=lambda x: x[0])

        for k in (1, 3, 5):
            tc = r.t0 + 60 * k
            w = [x for x in tr if tc <= x[0] <= tc + 15]
            ck = sg * (log_arr[i0 + 60 * k - 1] - s0) * 1e4
            ck_prev = sg * (log_arr[i0 + 60 * (k - 1) - 1] - s0) * 1e4
            ock = sg * (olog_arr[oi0 + 60 * k - 1] - os0) * 1e4
            buys = [(x[3], x[4]) for x in w if x[1] == "BUY" and x[2] == oi]
            sells = [(x[3], x[4]) for x in w if x[1] == "SELL" and x[2] == oi] or [
                (1.0 - x[3], x[4]) for x in w if x[1] == "BUY" and x[2] == 1 - oi
            ]
            ask, ask_got = vwap(buys, 50.0 / 0.5)
            bid, bid_got = vwap(sells, r.sh)
            tr_rows.append(dict(
                t0=r.t0, t_feat=r.t0 - 60, day=r.day, per="Sel" if r.day < "2026-10-01" else "Conf",
                coin=coin, k=k, won=int(r.won), usd=float(r.usd), sh=float(r.sh), q=float(r.q),
                hold_07=float(r.pnl), hold_lv=float(r.pnl_lv),
                c=ck, dc=ck - ck_prev, oc=ock, abs_h=abs(r.h55),
                rv6h_15m=rv6h_15m, is_eth=float(coin == "ETH"),
                ask=None if ask is None else min(0.99, ask + 0.01),
                ask_got=ask_got,
                bid=None if bid is None else max(0.01, bid - 0.01),
                bid_got=bid_got,
            ))

    tdf = pd.DataFrame(tr_rows)
    t_parts = []
    for coin in ("BTC", "ETH"):
        sub = tdf[tdf["coin"] == coin].sort_values("t_feat")
        sub = pd.merge_asof(sub, iv_map[coin], on="t_feat", direction="backward", tolerance=1800)
        t_parts.append(sub)
    tdf = pd.concat(t_parts, ignore_index=True).sort_values(["t0", "coin", "k"]).reset_index(drop=True)
    tdf["iv_15m_bp"] = tdf["iv_15m_bp"].fillna(tdf["rv6h_15m"])
    tdf = add_z_feats(tdf)

    # Score survival probabilities (100% OOS on BOTH Sel and Conf!)
    tdf["p_gauss"] = ndtr(np.clip(tdf["z_rem_bl"].values, -8.0, 8.0))
    tdf["p_s2_zbl"] = lr_zbl.predict_proba(tdf[["z_rem_bl"]].values)[:, 1]
    tdf["p_s3_full"] = lr_full.predict_proba(sc_s.transform(tdf[S_FEATS].values))[:, 1]

    print("\n================ SURVIVAL PROBABILITY CALIBRATION (100% OOS on A_cap56) ================")
    for per in ("Sel", "Conf"):
        sub = tdf[tdf["per"] == per]
        y = sub["won"].values
        print(f"  [{per}] N={len(sub)} checkpoints ({len(sub)//3} trades), actual win={y.mean():.3f}")
        for pc in ("p_gauss", "p_s2_zbl", "p_s3_full"):
            p = np.clip(sub[pc].values, 1e-4, 1 - 1e-4)
            print(f"    {pc:12s} | AUC={roc_auc_score(y, p):.4f} | Brier={brier_score_loss(y, p):.5f} | LL={log_loss(y, p):.5f} | meanP={p.mean():.3f}")
        # Also compare directly against market bid when bid is available!
        sub_b = sub[sub["bid"].notna()]
        print(f"    Market bid   (N={len(sub_b):3d}) | AUC={roc_auc_score(sub_b['won'], sub_b['bid']):.4f} | "
              f"Brier={brier_score_loss(sub_b['won'], sub_b['bid']):.5f} | meanBid={sub_b['bid'].mean():.3f} vs win={sub_b['won'].mean():.3f}")

    # 4. Evaluate EARLY EXIT (STOP / EV-EXIT) & ADD-ON on Sel and Sealed Conf!
    # Pivot to trade-level (302 trades) for clean sequential exit (can only sell ONCE, at earliest k in {1, 3, 5})
    trades = tdf[tdf["k"] == 1][["t0", "day", "per", "coin", "won", "usd", "sh", "q", "hold_07", "hold_lv"]].copy().reset_index(drop=True)
    by_k = {k: tdf[tdf["k"] == k].reset_index(drop=True) for k in (1, 3, 5)}

    def run_exit_rule(rule_name: str, check_fn, fee_mode: str = "07"):
        hold = trades["hold_07"].values if fee_mode == "07" else trades["hold_lv"].values
        new_p = hold.copy()
        acted = np.zeros(len(trades), dtype=bool)
        for i in range(len(trades)):
            fr = 0.07 if fee_mode == "07" else (0.05 if trades.at[i, "coin"] == "BTC" else 0.01)
            q_in = trades.at[i, "q"]
            sh = trades.at[i, "sh"]
            usd = trades.at[i, "usd"]
            for k in (1, 3, 5):
                rk = by_k[k].iloc[i]
                bid = rk["bid"]
                if bid is None or not math.isfinite(bid) or rk["bid_got"] < 0.95 * sh:
                    continue
                bid_net = bid - fr * bid * (1.0 - bid)
                if check_fn(k, rk, bid, bid_net):
                    # Exact sell PnL: proceeds - exit_fee - cost - entry_fee
                    new_p[i] = bid_net * sh - usd - sh * fr * q_in * (1.0 - q_in)
                    acted[i] = True
                    break
        return hold, new_p, acted

    def run_add_rule(rule_name: str, check_fn, fee_mode: str = "07"):
        hold = trades["hold_07"].values if fee_mode == "07" else trades["hold_lv"].values
        new_p = hold.copy()
        acted = np.zeros(len(trades), dtype=bool)
        for i in range(len(trades)):
            fr = 0.07 if fee_mode == "07" else (0.05 if trades.at[i, "coin"] == "BTC" else 0.01)
            won = trades.at[i, "won"]
            for k in (1, 3, 5):
                rk = by_k[k].iloc[i]
                ask = rk["ask"]
                if ask is None or not math.isfinite(ask) or ask > 0.85 or rk["ask_got"] < 25.0 / ask:
                    continue
                ask_net = ask + fr * ask * (1.0 - ask)
                if check_fn(k, rk, ask, ask_net):
                    sh_a = 50.0 / ask
                    add_pnl = (sh_a if won else 0.0) - 50.0 - fr * ask * (1.0 - ask) * sh_a
                    new_p[i] = hold[i] + add_pnl
                    acted[i] = True
                    break
        return hold, new_p, acted

    exit_rules = [
        ("Fixed STOP k=3 c<=-5bp", lambda k, r, b, bn: k == 3 and r["c"] <= -5.0),
        ("Fixed STOP k in {1,3,5} c<=-5bp", lambda k, r, b, bn: r["c"] <= -5.0),
        ("Fixed STOP k in {1,3,5} c<=0bp", lambda k, r, b, bn: r["c"] <= 0.0),
        ("M4_S2 EV-exit: bid_net > p_s2 + 0.02", lambda k, r, b, bn: bn > r["p_s2_zbl"] + 0.02),
        ("M4_S2 EV-exit: bid_net > p_s2 + 0.05", lambda k, r, b, bn: bn > r["p_s2_zbl"] + 0.05),
        ("M4_S2 EV-exit: bid_net > p_s2 + 0.08", lambda k, r, b, bn: bn > r["p_s2_zbl"] + 0.08),
        ("M4_S2 EV-exit (behind only): c<0 & bn>p+0.02", lambda k, r, b, bn: r["c"] < 0 and bn > r["p_s2_zbl"] + 0.02),
        ("M4_S2 EV-exit (behind only): c<0 & bn>p+0.05", lambda k, r, b, bn: r["c"] < 0 and bn > r["p_s2_zbl"] + 0.05),
        ("M4_S3 EV-exit: bid_net > p_s3 + 0.05", lambda k, r, b, bn: bn > r["p_s3_full"] + 0.05),
        ("M4_S3 EV-exit (behind only): c<0 & bn>p+0.05", lambda k, r, b, bn: r["c"] < 0 and bn > r["p_s3_full"] + 0.05),
        ("M4_z_rem STOP: z_rem_bl <= -0.50", lambda k, r, b, bn: r["z_rem_bl"] <= -0.50),
        ("M4_z_rem STOP: z_rem_bl <= -0.75", lambda k, r, b, bn: r["z_rem_bl"] <= -0.75),
    ]

    add_rules = [
        ("Fixed ADD k=3 c>=+5bp ask<=0.80", lambda k, r, a, an: k == 3 and r["c"] >= 5.0 and a <= 0.80),
        ("M4_S2 EV-add: p_s2 - ask_net > 0.05", lambda k, r, a, an: r["p_s2_zbl"] - an > 0.05),
        ("M4_S2 EV-add: p_s2 - ask_net > 0.08", lambda k, r, a, an: r["p_s2_zbl"] - an > 0.08),
        ("M4_S3 EV-add: p_s3 - ask_net > 0.05", lambda k, r, a, an: r["p_s3_full"] - an > 0.05),
        ("M4_S3 EV-add: p_s3 - ask_net > 0.08", lambda k, r, a, an: r["p_s3_full"] - an > 0.08),
    ]

    for fee_mode, fee_lbl in [("07", "Conservative 0.07 Fee"), ("lv", "Live Gamma Fee (0.05 BTC / 0.01 ETH)")]:
        print(f"\n================ EARLY EXIT EVALUATION ({fee_lbl}) ================")
        for rname, fn in exit_rules:
            h_all, n_all, a_all = run_exit_rule(rname, fn, fee_mode)
            m_s = (trades["per"] == "Sel").values
            m_c = (trades["per"] == "Conf").values
            ss = summarize_delta(rname, h_all[m_s], n_all[m_s], a_all[m_s], trades.loc[m_s, "day"].values, DAYS_SEL)
            sc = summarize_delta(rname, h_all[m_c], n_all[m_c], a_all[m_c], trades.loc[m_c, "day"].values, DAYS_CNF)
            print(f"  {rname:46s}")
            print(f"    SEL : act={ss['n_act']:3d} | Hold=${ss['hold_sum']:+6.1f} -> New=${ss['new_sum']:+6.1f} (d=${ss['delta']:+6.1f}) | Sh {ss['sh_h']:+4.2f}->{ss['sh_n']:+4.2f} | DD ${ss['dd_h']:3.0f}->${ss['dd_n']:3.0f} | P(<=0)={ss['p_no_gain']:.2f}")
            print(f"    CONF: act={sc['n_act']:3d} | Hold=${sc['hold_sum']:+6.1f} -> New=${sc['new_sum']:+6.1f} (d=${sc['delta']:+6.1f}) | Sh {sc['sh_h']:+4.2f}->{sc['sh_n']:+4.2f} | DD ${sc['dd_h']:3.0f}->${sc['dd_n']:3.0f} | P(<=0)={sc['p_no_gain']:.2f}")

        print(f"\n================ ADD-ON EVALUATION ({fee_lbl}) ================")
        for rname, fn in add_rules:
            h_all, n_all, a_all = run_add_rule(rname, fn, fee_mode)
            m_s = (trades["per"] == "Sel").values
            m_c = (trades["per"] == "Conf").values
            ss = summarize_delta(rname, h_all[m_s], n_all[m_s], a_all[m_s], trades.loc[m_s, "day"].values, DAYS_SEL)
            sc = summarize_delta(rname, h_all[m_c], n_all[m_c], a_all[m_c], trades.loc[m_c, "day"].values, DAYS_CNF)
            print(f"  {rname:46s}")
            print(f"    SEL : act={ss['n_act']:3d} | Hold=${ss['hold_sum']:+6.1f} -> New=${ss['new_sum']:+6.1f} (d=${ss['delta']:+6.1f}) | Sh {ss['sh_h']:+4.2f}->{ss['sh_n']:+4.2f} | DD ${ss['dd_h']:3.0f}->${ss['dd_n']:3.0f} | P(<=0)={ss['p_no_gain']:.2f}")
            print(f"    CONF: act={sc['n_act']:3d} | Hold=${sc['hold_sum']:+6.1f} -> New=${sc['new_sum']:+6.1f} (d=${sc['delta']:+6.1f}) | Sh {sc['sh_h']:+4.2f}->{sc['sh_n']:+4.2f} | DD ${sc['dd_h']:3.0f}->${sc['dd_n']:3.0f} | P(<=0)={sc['p_no_gain']:.2f}")

    # Save survival model params
    art = dict(
        s2_zbl_intercept=float(lr_zbl.intercept_[0]),
        s2_zbl_coef=float(lr_zbl.coef_[0][0]),
        s3_feats=S_FEATS,
        s3_mean=sc_s.mean_.tolist(),
        s3_scale=sc_s.scale_.tolist(),
        s3_coef=lr_full.coef_[0].tolist(),
        s3_intercept=float(lr_full.intercept_[0]),
    )
    (OUT_DIR / "inwindow_exit_v1_params.json").write_text(json.dumps(art, indent=2))
    print(f"\nCompleted Model #4 in {time.time()-t_start:.1f}s")


if __name__ == "__main__":
    main()
