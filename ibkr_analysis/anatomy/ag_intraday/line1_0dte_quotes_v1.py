"""Line 1: 0DTE Option Quote Signals (SPY 2025-11..2026-10 & SPX 2024-01..2025-10).

Executed on train2 (~/mm/venv, nice, max 4 workers). Strictly follows:
  D:\\0dte\\ibkr_analysis\\anatomy\\ag_intraday\\PREREG_2026-11-27_intraday-edge-search_v1.md
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import glob
import hashlib
import json
import math
import os
import pathlib
import sys
import time

import numpy as np
import pandas as pd

R_RATE = 0.04
SQRT_2PI = math.sqrt(2.0 * math.pi)
SQRT_2 = math.sqrt(2.0)


def norm_cdf(x: np.ndarray) -> np.ndarray:
    # Fast Abramowitz & Stegun 7.1.26 erf approximation (max err < 1.5e-7)
    a = np.abs(x) / SQRT_2
    t = 1.0 / (1.0 + 0.3275911 * a)
    poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
    erf_a = 1.0 - poly * np.exp(-a * a)
    erf_x = np.where(x >= 0.0, erf_a, -erf_a)
    return 0.5 * (1.0 + erf_x)


def bs_price_vega(S: np.ndarray, K: np.ndarray, tau: np.ndarray, sig: np.ndarray, is_call: np.ndarray):
    sq = sig * np.sqrt(tau)
    d1 = (np.log(S / K) + (R_RATE + 0.5 * sig * sig) * tau) / sq
    d2 = d1 - sq
    disc = np.exp(-R_RATE * tau)
    c_px = S * norm_cdf(d1) - K * disc * norm_cdf(d2)
    px = np.where(is_call, c_px, c_px - S + K * disc)
    vega = S * np.sqrt(tau) * np.exp(-0.5 * d1 * d1) / SQRT_2PI
    return px, vega


def implied_vol_vec(px: np.ndarray, S: np.ndarray, K: np.ndarray, tau: np.ndarray, is_call: np.ndarray) -> np.ndarray:
    """Vectorized bisection-guarded Black-Scholes IV solver."""
    disc = np.exp(-R_RATE * tau)
    intrinsic = np.where(is_call, np.maximum(S - K * disc, 0.0), np.maximum(K * disc - S, 0.0))
    valid = np.isfinite(px) & np.isfinite(S) & np.isfinite(K) & (tau > 0) & (px > intrinsic + 1e-4)
    out = np.full_like(px, np.nan, dtype=float)
    if not np.any(valid):
        return out
    p = px[valid]
    s = S[valid]
    k = K[valid]
    t = tau[valid]
    ic = is_call[valid]
    lo = np.full_like(p, 0.01)
    hi = np.full_like(p, 5.00)
    # 22 bisection iterations -> precision < 5 / 2^22 ~ 1.2e-6, zero divergence risk
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        pm, _ = bs_price_vega(s, k, t, mid, ic)
        lo = np.where(pm < p, mid, lo)
        hi = np.where(pm >= p, mid, hi)
    iv = 0.5 * (lo + hi)
    iv = np.where((iv <= 0.011) | (iv >= 4.99), np.nan, iv)
    out[valid] = iv
    return out


def load_moomoo_spy(moomoo_dir: str) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(moomoo_dir, "1m", "SPY", "*.parquet")))
    dfs = [pd.read_parquet(f, columns=["time_key", "open", "close", "volume"]) for f in files]
    df = pd.concat(dfs, ignore_index=True)
    # time_key is bar END in NY local time
    df["ts_ny"] = pd.to_datetime(df["time_key"])
    df["date"] = df["ts_ny"].dt.strftime("%Y-%m-%d")
    df["minute"] = df["ts_ny"].dt.hour * 60 + df["ts_ny"].dt.minute
    # RTH bar ends: 09:31 (571) .. 16:00 (960)
    df = df[(df["minute"] >= 571) & (df["minute"] <= 960)].sort_values("ts_ny").drop_duplicates("ts_ny", keep="last")
    return df[["date", "minute", "ts_ny", "open", "close", "volume"]].reset_index(drop=True)


def extract_day_features(args):
    fp, date_s, mode, spy_day_dict = args
    # spy_day_dict maps minute -> close
    if not spy_day_dict or len(spy_day_dict) < 350:
        return None
    yymmdd = date_s.replace("-", "")[2:]
    try:
        if mode == "SPY":
            prefix = f"SPY   {yymmdd}"
            prefix_hi = f"SPY   {yymmdd}Z"
            cols = ["ts_recv", "symbol", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"]
            df = pd.read_parquet(fp, columns=cols, filters=[("symbol", ">=", prefix), ("symbol", "<", prefix_hi)])
            if df.empty:
                return None
            df = df[df["symbol"].str.startswith(prefix)].copy()
        else:
            prefix = f"SPXW  {yymmdd}"
            cols = ["ts_recv", "symbol", "bid_px_00", "ask_px_00"]
            df = pd.read_parquet(fp, columns=cols)
            if df.empty:
                return None
            df = df[df["symbol"].str.startswith(prefix)].copy()
    except Exception:
        return None

    if df.empty:
        return None

    # Parse OCC symbol: last 9 chars = [C/P][8-digit strike*1000]
    sym = df["symbol"].astype(str)
    df["cp"] = sym.str[-9:-8]
    df["K"] = pd.to_numeric(sym.str[-8:], errors="coerce") / 1000.0
    df = df[df["cp"].isin(["C", "P"]) & df["K"].notna()].copy()

    # Convert ts_recv UTC -> NY naive minute
    ts_ny = pd.to_datetime(df["ts_recv"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    df["minute"] = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    df = df[(df["minute"] >= 571) & (df["minute"] <= 959)].copy()
    if df.empty:
        return None

    # Quote quality filter
    bid = df["bid_px_00"].to_numpy(dtype=float)
    ask = df["ask_px_00"].to_numpy(dtype=float)
    mid = 0.5 * (bid + ask)
    rel_spr = (ask - bid) / np.where(mid > 0, mid, np.nan)
    ok = np.isfinite(bid) & np.isfinite(ask) & (bid > 0) & (ask >= bid) & (rel_spr <= 0.50)
    df = df.loc[ok].copy()
    if df.empty:
        return None
    df["mid"] = 0.5 * (df["bid_px_00"] + df["ask_px_00"])
    df["rel_spr"] = (df["ask_px_00"] - df["bid_px_00"]) / df["mid"]
    if mode == "SPY":
        bsz = df["bid_sz_00"].to_numpy(dtype=float)
        asz = df["ask_sz_00"].to_numpy(dtype=float)
        denom = bsz + asz
        df["qimb"] = np.where(denom > 0, (bsz - asz) / denom, np.nan)
    else:
        df["qimb"] = np.nan

    # Deduplicate (minute, K, cp) keeping last row in that minute
    df = df.drop_duplicates(["minute", "K", "cp"], keep="last")

    # Pivot calls and puts per (minute, K)
    c_df = df[df["cp"] == "C"][["minute", "K", "mid", "rel_spr", "qimb"]].rename(
        columns={"mid": "c_mid", "rel_spr": "c_spr", "qimb": "c_qimb"}
    )
    p_df = df[df["cp"] == "P"][["minute", "K", "mid", "rel_spr", "qimb"]].rename(
        columns={"mid": "p_mid", "rel_spr": "p_spr", "qimb": "p_qimb"}
    )
    pairs = pd.merge(c_df, p_df, on=["minute", "K"], how="inner")
    if pairs.empty:
        return None

    pairs["spy"] = pairs["minute"].map(spy_day_dict)
    pairs = pairs[pairs["spy"].notna()].copy()
    if pairs.empty:
        return None

    # Synthetic forward F = K + C - P
    pairs["F_syn"] = pairs["K"] + pairs["c_mid"] - pairs["p_mid"]
    pairs["tau"] = np.maximum(960.0 - pairs["minute"].to_numpy(dtype=float), 1.0) / (365.0 * 1440.0)

    # For ATM selection per minute:
    # For SPY, use |K - spy|; for SPX, use |c_mid - p_mid| (minimizes |K - F_syn|)
    if mode == "SPY":
        pairs["atm_dist"] = (pairs["K"] - pairs["spy"]).abs()
    else:
        pairs["atm_dist"] = (pairs["c_mid"] - pairs["p_mid"]).abs()

    # Get ATM row per minute
    atm_idx = pairs.groupby("minute")["atm_dist"].idxmin()
    atm = pairs.loc[atm_idx].sort_values("minute").copy()
    atm = atm.set_index("minute")

    # Compute ATM IV (using parity forward F_syn for consistent BS call/put IV)
    S_atm = atm["F_syn"].to_numpy(dtype=float) if mode == "SPX" else atm["spy"].to_numpy(dtype=float)
    K_atm = atm["K"].to_numpy(dtype=float)
    tau_atm = atm["tau"].to_numpy(dtype=float)
    iv_c = implied_vol_vec(atm["c_mid"].to_numpy(dtype=float), S_atm, K_atm, tau_atm, np.ones(len(atm), dtype=bool))
    iv_p = implied_vol_vec(atm["p_mid"].to_numpy(dtype=float), S_atm, K_atm, tau_atm, np.zeros(len(atm), dtype=bool))
    atm["atm_iv"] = np.nanmean(np.vstack([iv_c, iv_p]), axis=0)
    atm["atm_spread_rel"] = 0.5 * (atm["c_spr"] + atm["p_spr"])
    atm["qimb_net"] = atm["c_qimb"] - atm["p_qimb"]

    # Skew at +/- 1% (or nearest symmetric OTM pair within 0.4%..1.2% on SPX)
    # Build lookup of spot F_ref per minute
    ref_map = atm["F_syn" if mode == "SPX" else "spy"].to_dict()
    df["ref_S"] = df["minute"].map(ref_map)
    df = df[df["ref_S"].notna()].copy()
    df["mny"] = df["K"] / df["ref_S"] - 1.0

    # OTM Put closest to -1.0% (within -1.5% .. -0.4%)
    otm_p = df[(df["cp"] == "P") & (df["mny"] <= -0.004) & (df["mny"] >= -0.015)].copy()
    otm_c = df[(df["cp"] == "C") & (df["mny"] >= 0.004) & (df["mny"] <= 0.015)].copy()

    skew_map = {}
    if not otm_p.empty and not otm_c.empty:
        otm_p["d1"] = (otm_p["mny"] + 0.01).abs()
        otm_c["d1"] = (otm_c["mny"] - 0.01).abs()
        p_sel = otm_p.loc[otm_p.groupby("minute")["d1"].idxmin()].copy()
        c_sel = otm_c.loc[otm_c.groupby("minute")["d1"].idxmin()].copy()
        p_tau = np.maximum(960.0 - p_sel["minute"].to_numpy(dtype=float), 1.0) / (365.0 * 1440.0)
        c_tau = np.maximum(960.0 - c_sel["minute"].to_numpy(dtype=float), 1.0) / (365.0 * 1440.0)
        p_sel["iv"] = implied_vol_vec(
            p_sel["mid"].to_numpy(dtype=float),
            p_sel["ref_S"].to_numpy(dtype=float),
            p_sel["K"].to_numpy(dtype=float),
            p_tau,
            np.zeros(len(p_sel), dtype=bool),
        )
        c_sel["iv"] = implied_vol_vec(
            c_sel["mid"].to_numpy(dtype=float),
            c_sel["ref_S"].to_numpy(dtype=float),
            c_sel["K"].to_numpy(dtype=float),
            c_tau,
            np.ones(len(c_sel), dtype=bool),
        )
        sk = pd.merge(p_sel[["minute", "iv"]], c_sel[["minute", "iv"]], on="minute", suffixes=("_p", "_c"))
        sk["skew_1pct"] = sk["iv_p"] - sk["iv_c"]
        skew_map = dict(zip(sk["minute"], sk["skew_1pct"]))

    # Fixed-strike option-led residual: lookup (minute, K) -> (c_mid - p_mid)
    cm_pm_map = dict(zip(zip(pairs["minute"], pairs["K"]), pairs["c_mid"] - pairs["p_mid"]))

    # Assemble minute-indexed frame 571..959
    mins = np.arange(571, 960)
    out = pd.DataFrame({"minute": mins})
    out["date"] = date_s
    out["spy"] = out["minute"].map(spy_day_dict)
    out = out.merge(
        atm.reset_index()[["minute", "K", "F_syn", "atm_iv", "atm_spread_rel", "qimb_net"]],
        on="minute",
        how="left",
    )
    out["skew_1pct"] = out["minute"].map(skew_map)

    # Deltas (strictly backward looking)
    out["d_atm_iv_5m"] = out["atm_iv"] - out["atm_iv"].shift(5)
    out["d_atm_iv_15m"] = out["atm_iv"] - out["atm_iv"].shift(15)
    out["d_skew_5m"] = out["skew_1pct"] - out["skew_1pct"].shift(5)
    out["d_skew_15m"] = out["skew_1pct"] - out["skew_1pct"].shift(15)
    out["d_spread_5m"] = out["atm_spread_rel"] - out["atm_spread_rel"].shift(5)
    out["d_spread_15m"] = out["atm_spread_rel"] - out["atm_spread_rel"].shift(15)
    out["qimb_net_5m"] = out["qimb_net"].rolling(5, min_periods=3).mean()

    # Fixed-strike option-led residual for 1m and 5m
    k_arr = out["K"].to_numpy()
    f_arr = out["F_syn"].to_numpy()
    s_arr = out["spy"].to_numpy()
    m_arr = out["minute"].to_numpy()
    lead1 = np.full(len(out), np.nan)
    lead5 = np.full(len(out), np.nan)
    for i in range(len(out)):
        m_now = int(m_arr[i])
        if i >= 1 and np.isfinite(k_arr[i - 1]) and np.isfinite(f_arr[i - 1]) and np.isfinite(s_arr[i]) and np.isfinite(s_arr[i - 1]):
            k0 = float(k_arr[i - 1])
            cp0 = cm_pm_map.get((m_now - 1, k0))
            cp1 = cm_pm_map.get((m_now, k0))
            if cp0 is not None and cp1 is not None and f_arr[i - 1] > 0 and s_arr[i - 1] > 0:
                lead1[i] = (cp1 - cp0) / f_arr[i - 1] - (s_arr[i] / s_arr[i - 1] - 1.0)
        if i >= 5 and np.isfinite(k_arr[i - 5]) and np.isfinite(f_arr[i - 5]) and np.isfinite(s_arr[i]) and np.isfinite(s_arr[i - 5]):
            k0 = float(k_arr[i - 5])
            cp0 = cm_pm_map.get((m_now - 5, k0))
            cp1 = cm_pm_map.get((m_now, k0))
            if cp0 is not None and cp1 is not None and f_arr[i - 5] > 0 and s_arr[i - 5] > 0:
                lead5[i] = (cp1 - cp0) / f_arr[i - 5] - (s_arr[i] / s_arr[i - 5] - 1.0)
    out["opt_lead_1m"] = lead1
    out["opt_lead_5m"] = lead5

    # Forward targets (strictly forward: T + h vs T, plus +1m delay audit target)
    for h in (5, 15, 30, 60):
        out[f"ret_{h}m"] = out["spy"].shift(-h) / out["spy"] - 1.0
        out[f"ret_{h}m_d1"] = out["spy"].shift(-(h + 1)) / out["spy"].shift(-1) - 1.0

    # Keep decision window 09:46 (586) .. 15:50 (950)
    out = out[(out["minute"] >= 586) & (out["minute"] <= 950)].copy()

    # Alignment sanity stat for SPY mode
    parity_err = float(np.nanmedian(np.abs(out["F_syn"] - out["spy"]))) if mode == "SPY" else float("nan")
    return out, parity_err


from scipy.stats import rankdata

def fast_auc(y: np.ndarray, score: np.ndarray) -> float:
    """Exact ROC AUC via C-vectorized rankdata (Mann-Whitney U)."""
    m = np.isfinite(y) & np.isfinite(score)
    y = y[m]
    score = score[m]
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n1 < 20 or n0 < 20:
        return float("nan")
    ranks = rankdata(score, method="average")
    r1 = float(np.sum(ranks[y == 1]))
    return (r1 - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def day_block_bootstrap_auc(df_sub: pd.DataFrame, score_col: str, y_col: str, n_boot: int = 1000, seed: int = 42, alpha_bonf: float = 0.05):
    """Day-block bootstrap returning (point_auc, ci95_lo, ci95_hi, bonf_lo)."""
    sub = df_sub[["date", score_col, y_col]].dropna()
    if len(sub) < 100:
        return float("nan"), float("nan"), float("nan"), float("nan")
    pt = fast_auc(sub[y_col].to_numpy(), sub[score_col].to_numpy())
    # Pre-split by day for fast resampling
    days = []
    for _, g in sub.groupby("date"):
        days.append((g[y_col].to_numpy(), g[score_col].to_numpy()))
    n_days = len(days)
    if n_days < 10:
        return pt, float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    aucs = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        idx = rng.integers(0, n_days, size=n_days)
        yb = np.concatenate([days[k][0] for k in idx])
        sb = np.concatenate([days[k][1] for k in idx])
        aucs[b] = fast_auc(yb, sb)
    aucs = aucs[np.isfinite(aucs)]
    lo95, hi95 = np.quantile(aucs, [0.025, 0.975])
    # One-sided / two-sided conservative Bonferroni lower bound
    q_bonf = max(alpha_bonf / 2.0, 1.0 / (len(aucs) + 1))
    lo_bonf = float(np.quantile(aucs, q_bonf))
    return float(pt), float(lo95), float(hi95), lo_bonf


def evaluate_panel(df: pd.DataFrame, mode: str, build_end: str, features: list[str], n_variants_line: int, n_variants_all: int = 333) -> dict:
    df = df.copy()
    df["ym"] = df["date"].str[:7]
    b_mask = df["date"] <= build_end
    c_mask = df["date"] > build_end
    build_df = df[b_mask].copy()
    check_df = df[c_mask].copy()

    res = {
        "mode": mode,
        "build_days": int(build_df["date"].nunique()),
        "check_days": int(check_df["date"].nunique()),
        "build_range": [str(build_df["date"].min()), str(build_df["date"].max())],
        "check_range": [str(check_df["date"].min()), str(check_df["date"].max())],
        "check_months": sorted(check_df["ym"].unique().tolist()),
        "singles": [],
        "logistic": [],
    }

    for h in (5, 15, 30, 60):
        # Strictly exit by 15:55 (955)
        max_min = 955 - h
        b_h = build_df[build_df["minute"] <= max_min].copy()
        c_h = check_df[check_df["minute"] <= max_min].copy()
        rcol = f"ret_{h}m"
        d1col = f"ret_{h}m_d1"
        b_h = b_h[b_h[rcol].notna() & (b_h[rcol] != 0.0)].copy()
        c_h = c_h[c_h[rcol].notna() & (c_h[rcol] != 0.0)].copy()
        b_h["y"] = (b_h[rcol] > 0).astype(int)
        c_h["y"] = (c_h[rcol] > 0).astype(int)
        c_h["y_d1"] = np.where(c_h[d1col].notna() & (c_h[d1col] != 0.0), (c_h[d1col] > 0).astype(float), np.nan)

        feat_scores = []
        for f in features:
            raw_b = fast_auc(b_h["y"].to_numpy(), b_h[f].to_numpy())
            if not np.isfinite(raw_b):
                continue
            sign = 1.0 if raw_b >= 0.5 else -1.0
            auc_b = raw_b if sign > 0 else 1.0 - raw_b
            c_h["_s"] = sign * c_h[f]
            auc_c = fast_auc(c_h["y"].to_numpy(), c_h["_s"].to_numpy())
            auc_d1 = fast_auc(c_h["y_d1"].to_numpy(), c_h["_s"].to_numpy())
            # Monthly AUCs on Check
            m_aucs = {}
            for ym, mg in c_h.groupby("ym"):
                m_aucs[ym] = round(fast_auc(mg["y"].to_numpy(), mg["_s"].to_numpy()), 4)
            valid_m = [v for v in m_aucs.values() if np.isfinite(v)]
            n_m_gt50 = sum(1 for v in valid_m if v > 0.50)

            # Only run 1,000-rep bootstrap if Check AUC >= 0.525 or top candidate (always run for top 5 later too)
            ci_lo = ci_hi = bonf_lo = float("nan")
            if np.isfinite(auc_c) and auc_c >= 0.52:
                _, ci_lo, ci_hi, bonf_lo = day_block_bootstrap_auc(
                    c_h, "_s", "y", n_boot=1000, seed=100 + h, alpha_bonf=0.05 / n_variants_line
                )
            row = {
                "horizon_m": h,
                "feature": f,
                "build_sign": int(sign),
                "auc_build": round(auc_b, 4),
                "auc_check": round(auc_c, 4),
                "auc_check_d1": round(auc_d1, 4) if np.isfinite(auc_d1) else None,
                "ci95_lo": round(ci_lo, 4) if np.isfinite(ci_lo) else None,
                "ci95_hi": round(ci_hi, 4) if np.isfinite(ci_hi) else None,
                "bonf_lo": round(bonf_lo, 4) if np.isfinite(bonf_lo) else None,
                "months_gt50": f"{n_m_gt50}/{len(valid_m)}",
                "monthly_check": m_aucs,
                "n_check_rows": int(c_h[["_s", "y"]].dropna().shape[0]),
            }
            res["singles"].append(row)
            feat_scores.append((auc_b, f))

        # Pre-registered 5-input L2 logistic regression (top 5 Build features, standardized on Build)
        feat_scores.sort(reverse=True)
        top5 = [f for _, f in feat_scores[:5]]
        if len(top5) >= 3:
            from sklearn.linear_model import LogisticRegression
            b_xy = b_h[top5 + ["y"]].dropna()
            c_xy = c_h[["date", "ym", "y", "y_d1"] + top5].dropna(subset=top5 + ["y"]).copy()
            if len(b_xy) > 500 and len(c_xy) > 500:
                mu = b_xy[top5].mean()
                sd = b_xy[top5].std().replace(0, 1.0)
                Xb = ((b_xy[top5] - mu) / sd).clip(-5, 5).to_numpy()
                Xc = ((c_xy[top5] - mu) / sd).clip(-5, 5).to_numpy()
                clf = LogisticRegression(C=0.1, max_iter=500)
                clf.fit(Xb, b_xy["y"].to_numpy())
                pb = clf.predict_proba(Xb)[:, 1]
                pc = clf.predict_proba(Xc)[:, 1]
                c_xy["_p"] = pc
                auc_b = fast_auc(b_xy["y"].to_numpy(), pb)
                auc_c, ci_lo, ci_hi, bonf_lo = day_block_bootstrap_auc(
                    c_xy, "_p", "y", n_boot=1000, seed=200 + h, alpha_bonf=0.05 / n_variants_line
                )
                auc_d1 = fast_auc(c_xy["y_d1"].to_numpy(), pc)
                m_aucs = {
                    ym: round(fast_auc(mg["y"].to_numpy(), mg["_p"].to_numpy()), 4)
                    for ym, mg in c_xy.groupby("ym")
                }
                valid_m = [v for v in m_aucs.values() if np.isfinite(v)]
                n_m_gt50 = sum(1 for v in valid_m if v > 0.50)
                res["logistic"].append({
                    "horizon_m": h,
                    "top5_features": top5,
                    "auc_build": round(auc_b, 4),
                    "auc_check": round(auc_c, 4),
                    "auc_check_d1": round(auc_d1, 4) if np.isfinite(auc_d1) else None,
                    "ci95_lo": round(ci_lo, 4) if np.isfinite(ci_lo) else None,
                    "ci95_hi": round(ci_hi, 4) if np.isfinite(ci_hi) else None,
                    "bonf_lo": round(bonf_lo, 4) if np.isfinite(bonf_lo) else None,
                    "months_gt50": f"{n_m_gt50}/{len(valid_m)}",
                    "monthly_check": m_aucs,
                    "n_check_rows": int(len(c_xy)),
                })

    # Ensure bootstrap is computed for top 3 Check single features even if < 0.52
    top_singles = sorted(res["singles"], key=lambda x: x["auc_check"], reverse=True)[:3]
    for row in top_singles:
        if row["ci95_lo"] is None:
            h = row["horizon_m"]
            f = row["feature"]
            c_h = check_df[check_df["minute"] <= 955 - h].copy()
            rcol = f"ret_{h}m"
            c_h = c_h[c_h[rcol].notna() & (c_h[rcol] != 0.0)].copy()
            c_h["y"] = (c_h[rcol] > 0).astype(int)
            c_h["_s"] = row["build_sign"] * c_h[f]
            _, ci_lo, ci_hi, bonf_lo = day_block_bootstrap_auc(
                c_h, "_s", "y", n_boot=1000, seed=300 + h, alpha_bonf=0.05 / n_variants_line
            )
            row["ci95_lo"] = round(ci_lo, 4) if np.isfinite(ci_lo) else None
            row["ci95_hi"] = round(ci_hi, 4) if np.isfinite(ci_hi) else None
            row["bonf_lo"] = round(bonf_lo, 4) if np.isfinite(bonf_lo) else None

    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["SPY", "SPX"], required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    t0 = time.time()
    moomoo_dir = os.path.expanduser("~/mm/in/moomoo")
    spy_df = load_moomoo_spy(moomoo_dir)
    spy_by_day = {d: dict(zip(g["minute"], g["close"])) for d, g in spy_df.groupby("date")}

    if args.mode == "SPY":
        opt_dir = os.path.expanduser("~/mm/in/owner_spy_chain_20251103_20261030/options")
        files = sorted(glob.glob(os.path.join(opt_dir, "*.parquet")))
        # Exclude partial day 2026-10-30 per README
        files = [f for f in files if not f.endswith("2026-10-30.parquet")]
        build_end = "2026-04-30"
        features = [
            "atm_iv", "d_atm_iv_5m", "d_atm_iv_15m",
            "skew_1pct", "d_skew_5m", "d_skew_15m",
            "opt_lead_5m", "opt_lead_1m",
            "atm_spread_rel", "d_spread_5m", "d_spread_15m",
            "qimb_net", "qimb_net_5m",
        ]
        n_variants_line = 56
    else:
        opt_dir = os.path.expanduser("~/spxday/quotes")
        files = sorted(glob.glob(os.path.join(opt_dir, "*.parquet")))
        build_end = "2024-12-31"
        features = [
            "atm_iv", "d_atm_iv_5m", "d_atm_iv_15m",
            "skew_1pct", "d_skew_5m", "d_skew_15m",
            "opt_lead_5m", "opt_lead_1m",
            "atm_spread_rel", "d_spread_5m", "d_spread_15m",
        ]
        n_variants_line = 48

    tasks = []
    for f in files:
        date_s = os.path.basename(f).replace(".parquet", "")
        if date_s in spy_by_day:
            tasks.append((f, date_s, args.mode, spy_by_day[date_s]))

    print(f"[{args.mode}] Extracting 0DTE quote features across {len(tasks)} days with {args.workers} workers...", flush=True)
    panels = []
    parity_errs = []
    with cf.ProcessPoolExecutor(max_workers=min(args.workers, 4)) as ex:
        for res in ex.map(extract_day_features, tasks):
            if res is not None:
                df_d, perr = res
                panels.append(df_d)
                if np.isfinite(perr):
                    parity_errs.append(perr)

    full = pd.concat(panels, ignore_index=True)
    print(
        f"[{args.mode}] Extracted {len(full):,} rows across {full['date'].nunique()} days in {time.time()-t0:.1f}s "
        f"(median |F_syn - SPY|={np.nanmedian(parity_errs) if parity_errs else float('nan'):.4f})",
        flush=True,
    )

    out = evaluate_panel(full, args.mode, build_end, features, n_variants_line=n_variants_line)
    out["elapsed_sec"] = round(time.time() - t0, 1)
    out["n_files_input"] = len(tasks)
    out["median_parity_err"] = round(float(np.nanmedian(parity_errs)), 4) if parity_errs else None
    out["n_variants_line"] = n_variants_line

    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)

    # Print concise leaderboard
    top_s = sorted(out["singles"], key=lambda x: x["auc_check"], reverse=True)[:10]
    print(f"\n=== [{args.mode}] TOP 10 SINGLE FEATURES (by Check AUC) ===", flush=True)
    for r in top_s:
        print(
            f"h={r['horizon_m']:2d}m | {r['feature']:15s} | sign={r['build_sign']:+d} | "
            f"Build={r['auc_build']:.4f} | Check={r['auc_check']:.4f} (d1={r['auc_check_d1']}) | "
            f"CI95=[{r['ci95_lo']}, {r['ci95_hi']}] | BonfLo={r['bonf_lo']} | mos>0.5={r['months_gt50']}",
            flush=True,
        )
    print(f"\n=== [{args.mode}] 5-INPUT LOGISTIC MODELS ===", flush=True)
    for r in out["logistic"]:
        print(
            f"h={r['horizon_m']:2d}m | Build={r['auc_build']:.4f} | Check={r['auc_check']:.4f} (d1={r['auc_check_d1']}) | "
            f"CI95=[{r['ci95_lo']}, {r['ci95_hi']}] | BonfLo={r['bonf_lo']} | mos>0.5={r['months_gt50']} | top5={r['top5_features']}",
            flush=True,
        )


if __name__ == "__main__":
    main()
