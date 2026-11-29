"""Part 3: Intraday 0DTE Exit Structure Efficiency on a Planted Edge (SPY 249d + SPXW Top-3 Replication).

Pre-registered in:
  D:\\0dte\\ibkr_analysis\\anatomy\\PREREG_2026-11-27_ag-stops-and-profit-taking_v1.md
Executed on train2 (~/mm/venv, nice, max 4 workers). Zero look-ahead:
  - Entries buy at ask_px_00 of first quote strictly >= T + 1 min.
  - Triggered exits fill at bid_px_00 of first quote strictly >= t_trig + 1 min.
  - SPXW replication strictly restricts strikes to |K - F_syn| <= 10 points.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import glob
import json
import math
import os
import pathlib
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

COMM_RT = 0.014  # $0.014/share round-trip ($1.40/contract)
HORIZONS = [10, 20, 30, 45, 60]
EXITS = [
    "T15", "T30", "T60", "TC",
    "S35+T30", "S50+T60",
    "P50+S35+T30", "P100+S50+T60",
    "G", "U+T30", "E1", "E2",
]
SEED = 20261127


def load_moomoo_spy(moomoo_dir: str) -> dict[str, dict[int, float]]:
    files = sorted(glob.glob(os.path.join(moomoo_dir, "1m", "SPY", "*.parquet")))
    dfs = [pd.read_parquet(f, columns=["time_key", "close"]) for f in files]
    df = pd.concat(dfs, ignore_index=True)
    ts = pd.to_datetime(df["time_key"])
    df["date"] = ts.dt.strftime("%Y-%m-%d")
    df["m"] = ts.dt.hour * 60 + ts.dt.minute  # bar END minute: 571..960
    df = df[(df["m"] >= 571) & (df["m"] <= 960)].sort_values(["date", "m"]).drop_duplicates(["date", "m"], keep="last")
    out = {}
    for d, g in df.groupby("date", sort=False):
        out[d] = dict(zip(g["m"].to_numpy(dtype=np.int32), g["close"].to_numpy(dtype=np.float64)))
    return out


def sim_12_exits(entry_m: int, entry_ask: float, spy_entry: float, is_call: bool,
                 qm: np.ndarray, qb: np.ndarray, spy_map: dict[int, float], exits_to_run: list[str]) -> dict[str, float]:
    """Simulate all requested exits strictly on post-entry quotes (qm > entry_m, capped at 955 = 15:55 NY)."""
    # Restrict quotes to entry_m < m <= 955
    mask = (qm > entry_m) & (qm <= 955) & np.isfinite(qb)
    m_all = qm[mask]
    b_all = qb[mask]
    if len(m_all) == 0:
        return {}

    pos_mask = b_all > 0.0
    m_pos = m_all[pos_mask]
    b_pos = b_all[pos_mask]

    # Forced 15:55 exit = last finite bid <= 955
    forced_bid = float(b_all[-1])

    def fill_at_or_after(target_m: int) -> float:
        idx = int(np.searchsorted(m_pos, target_m, side="left"))
        if idx < len(m_pos):
            return float(b_pos[idx])
        return forced_bid

    def ret_pct(sell_bid: float) -> float:
        return (sell_bid - entry_ask - COMM_RT) / entry_ask * 100.0

    # Pre-align SPY closes on m_all for U+T30
    spy_on_m = np.array([spy_map.get(int(x), np.nan) for x in m_all], dtype=np.float64)

    out = {}
    for ex in exits_to_run:
        if ex == "T15":
            out[ex] = ret_pct(fill_at_or_after(min(entry_m + 15, 955)))
        elif ex == "T30":
            out[ex] = ret_pct(fill_at_or_after(min(entry_m + 30, 955)))
        elif ex == "T60":
            out[ex] = ret_pct(fill_at_or_after(min(entry_m + 60, 955)))
        elif ex == "TC":
            out[ex] = ret_pct(forced_bid)
        elif ex == "S35+T30":
            lim_m = min(entry_m + 30, 955)
            hits = np.flatnonzero((m_all < lim_m) & (b_all <= 0.65 * entry_ask))
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "S50+T60":
            lim_m = min(entry_m + 60, 955)
            hits = np.flatnonzero((m_all < lim_m) & (b_all <= 0.50 * entry_ask))
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "P50+S35+T30":
            lim_m = min(entry_m + 30, 955)
            hits = np.flatnonzero((m_all < lim_m) & ((b_all >= 1.50 * entry_ask) | (b_all <= 0.65 * entry_ask)))
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "P100+S50+T60":
            lim_m = min(entry_m + 60, 955)
            hits = np.flatnonzero((m_all < lim_m) & ((b_all >= 2.00 * entry_ask) | (b_all <= 0.50 * entry_ask)))
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "G":
            lim_m = min(entry_m + 60, 955)
            sub_idx = np.flatnonzero(m_all < lim_m)
            best_g = -1e9
            armed = False
            trig_m = None
            for k in sub_idx:
                g_now = (b_all[k] - entry_ask) / entry_ask
                if g_now > best_g:
                    best_g = g_now
                if best_g >= 0.20:
                    armed = True
                if armed and g_now <= 0.70 * best_g:
                    trig_m = int(m_all[k])
                    break
            sell_b = fill_at_or_after(trig_m + 1) if trig_m is not None else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "U+T30":
            lim_m = min(entry_m + 30, 955)
            if is_call:
                adv = (m_all < lim_m) & np.isfinite(spy_on_m) & (spy_on_m <= spy_entry * (1.0 - 0.0015))
            else:
                adv = (m_all < lim_m) & np.isfinite(spy_on_m) & (spy_on_m >= spy_entry * (1.0 + 0.0015))
            hits = np.flatnonzero(adv)
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "E1":
            lim_m = min(entry_m + 5, 955)
            hits = np.flatnonzero((m_all < lim_m) & ((b_all >= 1.08 * entry_ask) | (b_all <= 0.89 * entry_ask)))
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
        elif ex == "E2":
            lim_m = min(entry_m + 15, 955)
            hits = np.flatnonzero((m_all < lim_m) & ((b_all >= 1.08 * entry_ask) | (b_all <= 0.89 * entry_ask)))
            sell_b = fill_at_or_after(int(m_all[hits[0]]) + 1) if len(hits) else fill_at_or_after(lim_m)
            out[ex] = ret_pct(sell_b)
    return out


def process_day(args):
    fp, date_s, mode, spy_map, exits_to_run, day_seed = args
    if not spy_map or len(spy_map) < 350:
        return []
    yymmdd = date_s.replace("-", "")[2:]
    try:
        if mode == "SPY":
            prefix = f"SPY   {yymmdd}"
            prefix_hi = f"SPY   {yymmdd}Z"
            df = pd.read_parquet(
                fp,
                columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"],
                filters=[("symbol", ">=", prefix), ("symbol", "<", prefix_hi)],
            )
            if df.empty:
                return []
            df = df[df["symbol"].str.startswith(prefix)].copy()
        else:
            prefix = f"SPXW  {yymmdd}"
            df = pd.read_parquet(fp, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
            if df.empty:
                return []
            df = df[df["symbol"].str.startswith(prefix)].copy()
    except Exception:
        return []

    if df.empty:
        return []

    sym = df["symbol"].astype(str)
    df["cp"] = sym.str[-9:-8]
    df["K"] = pd.to_numeric(sym.str[-8:], errors="coerce") / 1000.0
    df = df[df["cp"].isin(["C", "P"]) & df["K"].notna()].copy()

    ts_ny = pd.to_datetime(df["ts_recv"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    df["m"] = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    df = df[(df["m"] >= 571) & (df["m"] <= 956)].copy()
    if df.empty:
        return []

    df = df.sort_values(["symbol", "m"]).drop_duplicates(["symbol", "m"], keep="last")

    # Build per-contract quote arrays: (cp, K) -> (m_arr, bid_arr, ask_arr)
    contracts = {}
    for (cp, k), g in df.groupby(["cp", "K"], sort=False):
        contracts[(cp, float(k))] = (
            g["m"].to_numpy(dtype=np.int32),
            g["bid_px_00"].to_numpy(dtype=np.float64),
            g["ask_px_00"].to_numpy(dtype=np.float64),
        )

    # For SPXW mode, compute ATM parity forward F_syn per minute (strictly causal!) so we enforce |K - F_syn| <= 10 pts
    f_syn_map = {}
    if mode == "SPX":
        c_only = df[(df["cp"] == "C") & (df["bid_px_00"] > 0) & (df["ask_px_00"] >= df["bid_px_00"])].copy()
        p_only = df[(df["cp"] == "P") & (df["bid_px_00"] > 0) & (df["ask_px_00"] >= df["bid_px_00"])].copy()
        c_only["cm"] = 0.5 * (c_only["bid_px_00"] + c_only["ask_px_00"])
        p_only["pm"] = 0.5 * (p_only["bid_px_00"] + p_only["ask_px_00"])
        pr = pd.merge(c_only[["m", "K", "cm"]], p_only[["m", "K", "pm"]], on=["m", "K"])
        if not pr.empty:
            pr["dist"] = (pr["cm"] - pr["pm"]).abs()
            atm = pr.loc[pr.groupby("m")["dist"].idxmin()]
            f_syn_map = dict(zip(atm["m"].to_numpy(dtype=np.int32), (atm["K"] + atm["cm"] - atm["pm"]).to_numpy(dtype=np.float64)))

    rng = np.random.default_rng(day_seed)
    # 20 distinct random decision minutes in 10:00..15:00 NY (600..900), balanced 4 per horizon H
    dec_mins = sorted(rng.choice(np.arange(600, 901), size=20, replace=False).tolist())
    hs = HORIZONS * 4
    rng.shuffle(hs)
    cps = ["C"] * 10 + ["P"] * 10
    rng.shuffle(cps)

    avail_ks = {"C": sorted(k for (c, k) in contracts if c == "C"), "P": sorted(k for (c, k) in contracts if c == "P")}
    rows = []

    for T_dec, H, cp in zip(dec_mins, hs, cps):
        spy_T = spy_map.get(int(T_dec))
        if spy_T is None or not math.isfinite(spy_T):
            continue
        ks = avail_ks[cp]
        if not ks:
            continue

        if mode == "SPY":
            # Nearest ATM strike to SPY at T_dec
            K_sel = min(ks, key=lambda k: abs(k - spy_T))
        else:
            f_now = f_syn_map.get(int(T_dec))
            if f_now is None or not math.isfinite(f_now):
                continue
            # STRICT AUDIT RULE: Use ONLY strikes within 10 points of spot!
            near_ks = [k for k in ks if abs(k - f_now) <= 10.0]
            if not near_ks:
                continue
            K_sel = min(near_ks, key=lambda k: abs(k - f_now))

        qm, qb, qa = contracts[(cp, K_sel)]
        # Buy at ask_px_00 of first quote strictly AFTER decision minute (m >= T_dec + 1)
        idx_en = int(np.searchsorted(qm, int(T_dec) + 1, side="left"))
        while idx_en < len(qm):
            m_en = int(qm[idx_en])
            if m_en > int(T_dec) + 3 or m_en >= 950:
                idx_en = -1
                break
            b0, a0 = float(qb[idx_en]), float(qa[idx_en])
            if math.isfinite(b0) and math.isfinite(a0) and b0 > 0 and a0 >= b0 and (a0 - b0) / (0.5 * (a0 + b0)) <= 0.50:
                break
            idx_en += 1
        if idx_en < 0 or idx_en >= len(qm):
            continue

        m_en = int(qm[idx_en])
        entry_ask = float(qa[idx_en])
        entry_bid = float(qb[idx_en])
        spy_en = spy_map.get(m_en)
        spy_H = spy_map.get(min(m_en + H, 955))
        if spy_en is None or spy_H is None or spy_H == spy_en:
            continue

        is_call = (cp == "C")
        right = 1 if ((spy_H > spy_en) if is_call else (spy_H < spy_en)) else 0

        res_ex = sim_12_exits(m_en, entry_ask, spy_en, is_call, qm, qb, spy_map, exits_to_run)
        if not res_ex:
            continue

        rec = {
            "date": date_s, "T_dec": int(T_dec), "m_entry": m_en, "H": int(H),
            "cp": cp, "K": K_sel, "entry_ask": round(entry_ask, 4),
            "spread_pct": round((entry_ask - entry_bid) / entry_ask * 100.0, 2),
            "right": right,
        }
        for ex, val in res_ex.items():
            rec[ex] = round(val, 4)
        rows.append(rec)

    return rows


def eval_planted_metrics(df_half: pd.DataFrame, exits: list[str], seed: int = SEED) -> dict:
    """Evaluate all exits across planted hit rates 50%, 55%, 60%, 65% (mixed over H and per H), plus day-block bootstrap."""
    rng = np.random.default_rng(seed)

    # Exact stratified sampling per H so every level (50/55/60/65%) has equal count K per H
    def build_level_subset(sub: pd.DataFrame, target_p: float, r_gen):
        r1 = sub[sub["right"] == 1]
        r0 = sub[sub["right"] == 0]
        # Max common sample size K supporting up to 65% right and 50% wrong
        K = int(min(len(r1) / 0.65, len(r0) / 0.50))
        if K < 20:
            return sub.iloc[0:0]
        n1 = int(round(target_p * K))
        n0 = K - n1
        i1 = r_gen.choice(len(r1), size=n1, replace=False)
        i0 = r_gen.choice(len(r0), size=n0, replace=False)
        return pd.concat([r1.iloc[i1], r0.iloc[i0]], ignore_index=True)

    # Build subsets per H and concatenate for mixed
    level_dfs = {p: [] for p in (0.50, 0.55, 0.60, 0.65)}
    per_h_dfs = {(H, p): None for H in HORIZONS for p in (0.50, 0.55, 0.60, 0.65)}
    for H in HORIZONS:
        sub_h = df_half[df_half["H"] == H]
        for p in (0.50, 0.55, 0.60, 0.65):
            s_hp = build_level_subset(sub_h, p, rng)
            per_h_dfs[(H, p)] = s_hp
            level_dfs[p].append(s_hp)
    mixed_dfs = {p: pd.concat(level_dfs[p], ignore_index=True) for p in (0.50, 0.55, 0.60, 0.65)}

    def stats_for(sub: pd.DataFrame, ex: str) -> dict:
        v = sub[ex].to_numpy(dtype=float)
        day_means = sub.groupby("date")[ex].mean().to_numpy(dtype=float)
        return {
            "mean": round(float(np.mean(v)), 2),
            "median": round(float(np.median(v)), 2),
            "win_pct": round(float(np.mean(v > 0.0) * 100.0), 1),
            "p05": round(float(np.percentile(v, 5)), 2),
            "worst_day": round(float(np.min(day_means)), 2),
            "n": int(len(v)),
        }

    # Day-block bootstrap on edge kept at 60% vs 50% (using exact importance weights by day so same days resample together!)
    # Exact analytical day-block bootstrap of weighted edge kept:
    # For any day d, mean(p) = p * E[r | right=1] + (1-p) * E[r | right=0]
    # => edge_kept(p) = (p - 0.50) * (E[r | right=1] - E[r | right=0])!
    # We compute BOTH the concrete sampled table AND exact day-block bootstrap CI of (E[r|1] - E[r|0]) * (p - 0.50)!
    days = sorted(df_half["date"].unique().tolist())
    day_r1 = {d: {} for d in days}
    day_r0 = {d: {} for d in days}
    day_n1 = {}
    day_n0 = {}
    for d, g in df_half.groupby("date"):
        g1 = g[g["right"] == 1]
        g0 = g[g["right"] == 0]
        day_n1[d] = len(g1)
        day_n0[d] = len(g0)
        for ex in exits:
            day_r1[d][ex] = float(g1[ex].sum()) if len(g1) else 0.0
            day_r0[d][ex] = float(g0[ex].sum()) if len(g0) else 0.0

    b_rng = np.random.default_rng(seed + 999)
    n_days = len(days)
    boot_idx = b_rng.integers(0, n_days, size=(1000, n_days))
    n1_arr = np.array([day_n1[d] for d in days], dtype=float)
    n0_arr = np.array([day_n0[d] for d in days], dtype=float)

    out = {"mixed": {}, "per_H": {str(H): {} for H in HORIZONS}}
    for ex in exits:
        m50 = stats_for(mixed_dfs[0.50], ex)
        m55 = stats_for(mixed_dfs[0.55], ex)
        m60 = stats_for(mixed_dfs[0.60], ex)
        m65 = stats_for(mixed_dfs[0.65], ex)

        # Day-block bootstrap CI for edge kept at 60% (0.10 * (mean1 - mean0))
        s1_arr = np.array([day_r1[d][ex] for d in days], dtype=float)
        s0_arr = np.array([day_r0[d][ex] for d in days], dtype=float)
        mu1_b = s1_arr[boot_idx].sum(axis=1) / np.maximum(n1_arr[boot_idx].sum(axis=1), 1.0)
        mu0_b = s0_arr[boot_idx].sum(axis=1) / np.maximum(n0_arr[boot_idx].sum(axis=1), 1.0)
        ek60_b = 0.10 * (mu1_b - mu0_b)
        ci90_lo, ci90_hi = np.quantile(ek60_b, [0.05, 0.95])

        # Exact analytical mean1 - mean0 on full half (matches sampled edge_kept up to tiny sampling jitter)
        mu1_exact = float(df_half[df_half["right"] == 1][ex].mean())
        mu0_exact = float(df_half[df_half["right"] == 0][ex].mean())
        ek55_ex = 0.05 * (mu1_exact - mu0_exact)
        ek60_ex = 0.10 * (mu1_exact - mu0_exact)
        ek65_ex = 0.15 * (mu1_exact - mu0_exact)

        out["mixed"][ex] = {
            "p50": m50, "p55": m55, "p60": m60, "p65": m65,
            "edge_kept_55": round(ek55_ex, 2),
            "edge_kept_60": round(ek60_ex, 2),
            "edge_kept_65": round(ek65_ex, 2),
            "edge_kept_60_ci90": [round(float(ci90_lo), 2), round(float(ci90_hi), 2)],
            "net_at_60_exact": round(0.60 * mu1_exact + 0.40 * mu0_exact, 2),
            "net_at_50_exact": round(0.50 * mu1_exact + 0.50 * mu0_exact, 2),
            "net_at_65_exact": round(0.65 * mu1_exact + 0.35 * mu0_exact, 2),
        }

        for H in HORIZONS:
            sh = df_half[df_half["H"] == H]
            m1_h = float(sh[sh["right"] == 1][ex].mean())
            m0_h = float(sh[sh["right"] == 0][ex].mean())
            out["per_H"][str(H)][ex] = {
                "edge_kept_60": round(0.10 * (m1_h - m0_h), 2),
                "net_at_50": round(0.50 * m1_h + 0.50 * m0_h, 2),
                "net_at_60": round(0.60 * m1_h + 0.40 * m0_h, 2),
            }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    t0 = time.time()
    spy_by_day = load_moomoo_spy(os.path.expanduser("~/mm/in/moomoo"))

    # 1. Primary SPY 0DTE Chain (249 full days Nov 2025 - Oct 2026)
    opt_dir = os.path.expanduser("~/mm/in/owner_spy_chain_20251103_20261030/options")
    files = [f for f in sorted(glob.glob(os.path.join(opt_dir, "*.parquet"))) if not f.endswith("2026-10-30.parquet")]
    tasks = []
    for idx, f in enumerate(files):
        d = os.path.basename(f).replace(".parquet", "")
        if d in spy_by_day:
            tasks.append((f, d, "SPY", spy_by_day[d], EXITS, SEED + idx))

    print(f"[SPY 0DTE] Simulating 12 exits across {len(tasks)} days ({len(tasks)*20} target entries) with {args.workers} workers...", flush=True)
    all_rows = []
    with cf.ProcessPoolExecutor(max_workers=min(args.workers, 4)) as ex_pool:
        for res in ex_pool.map(process_day, tasks):
            all_rows.extend(res)
    df = pd.DataFrame(all_rows)
    print(f"[SPY 0DTE] Simulated {len(df):,} valid entries across {df['date'].nunique()} days in {time.time()-t0:.1f}s (median entry spread={df['spread_pct'].median():.2f}%)", flush=True)

    b_df = df[df["date"] <= "2026-04-30"].copy()
    c_df = df[df["date"] >= "2026-05-01"].copy()

    res_b = eval_planted_metrics(b_df, EXITS, seed=SEED + 1)
    res_c = eval_planted_metrics(c_df, EXITS, seed=SEED + 2)

    # Spearman rank correlation of edge_kept_60 across all 12 exits between Build & Check
    b_ek = [res_b["mixed"][e]["edge_kept_60"] for e in EXITS]
    c_ek = [res_c["mixed"][e]["edge_kept_60"] for e in EXITS]
    rho, p_rho = spearmanr(b_ek, c_ek)

    # Identify top 3 exits on Build by mixed edge_kept_60
    top3_build = sorted(EXITS, key=lambda e: res_b["mixed"][e]["edge_kept_60"], reverse=True)[:3]
    print(f"\n=== [SPY 0DTE] MIXED OVER H (Build={b_df['date'].nunique()}d vs Check={c_df['date'].nunique()}d) | Spearman rho={rho:.3f} (p={p_rho:.4f}) ===")
    print(f"{'Exit':12s} | {'B_50%':>7s} {'B_60%':>7s} {'B_EK60':>7s} | {'C_50%':>7s} {'C_60%':>7s} {'C_65%':>7s} {'C_EK60':>7s} {'C_CI90':>15s} | {'C_Med60':>7s} {'C_Win60':>7s} {'C_p05':>7s} {'C_WstD':>7s}")
    for e in sorted(EXITS, key=lambda x: res_c["mixed"][x]["edge_kept_60"], reverse=True):
        rb = res_b["mixed"][e]
        rc = res_c["mixed"][e]
        print(
            f"{e:12s} | {rb['net_at_50_exact']:+6.2f}% {rb['net_at_60_exact']:+6.2f}% {rb['edge_kept_60']:+6.2f}% | "
            f"{rc['net_at_50_exact']:+6.2f}% {rc['net_at_60_exact']:+6.2f}% {rc['net_at_65_exact']:+6.2f}% {rc['edge_kept_60']:+6.2f}% "
            f"[{rc['edge_kept_60_ci90'][0]:+5.2f},{rc['edge_kept_60_ci90'][1]:+5.2f}] | "
            f"{rc['p60']['median']:+6.1f}% {rc['p60']['win_pct']:6.1f}% {rc['p60']['p05']:+6.1f}% {rc['p60']['worst_day']:+6.1f}%"
        )

    print("\n=== [SPY 0DTE CHECK] EDGE KEPT AT 60% PER INDIVIDUAL HORIZON H ===")
    print(f"{'Exit':12s} | {'H=10m':>7s} {'H=20m':>7s} {'H=30m':>7s} {'H=45m':>7s} {'H=60m':>7s} | {'Mixed':>7s}")
    for e in sorted(EXITS, key=lambda x: res_c["mixed"][x]["edge_kept_60"], reverse=True):
        vals = [res_c["per_H"][str(H)][e]["edge_kept_60"] for H in HORIZONS]
        print(f"{e:12s} | {vals[0]:+6.2f}% {vals[1]:+6.2f}% {vals[2]:+6.2f}% {vals[3]:+6.2f}% {vals[4]:+6.2f}% | {res_c['mixed'][e]['edge_kept_60']:+6.2f}%")

    # 2. Optional SPXW Replication (Top 3 Build exits + E1/E2 reference, strictly |K - F_syn| <= 10 pts)
    spx_dir = os.path.expanduser("~/spxday/quotes")
    spx_files = sorted(glob.glob(os.path.join(spx_dir, "*.parquet")))
    rep_exits = list(dict.fromkeys(top3_build + ["S50+T60", "E1", "E2"]))
    spx_tasks = []
    for idx, f in enumerate(spx_files):
        d = os.path.basename(f).replace(".parquet", "")
        if d in spy_by_day:
            spx_tasks.append((f, d, "SPX", spy_by_day[d], rep_exits, SEED + 50000 + idx))

    t1 = time.time()
    print(f"\n[SPXW Replication] Running {rep_exits} across {len(spx_tasks)} days (strictly |K - F_syn| <= 10 pts)...", flush=True)
    spx_rows = []
    with cf.ProcessPoolExecutor(max_workers=min(args.workers, 4)) as ex_pool:
        for res in ex_pool.map(process_day, spx_tasks):
            spx_rows.extend(res)
    spx_df = pd.DataFrame(spx_rows)
    spx_res = None
    if not spx_df.empty:
        print(f"[SPXW Replication] Simulated {len(spx_df):,} entries across {spx_df['date'].nunique()} days in {time.time()-t1:.1f}s (median entry spread={spx_df['spread_pct'].median():.2f}%)", flush=True)
        spx_24 = eval_planted_metrics(spx_df[spx_df["date"] <= "2024-12-31"], rep_exits, seed=SEED + 10)
        spx_25 = eval_planted_metrics(spx_df[spx_df["date"] >= "2025-01-01"], rep_exits, seed=SEED + 11)
        spx_res = {"n_entries": int(len(spx_df)), "n_days": int(spx_df["date"].nunique()), "median_spread_pct": round(float(spx_df["spread_pct"].median()), 2), "exits": rep_exits, "y2024": spx_24, "y2025": spx_25}
        for e in rep_exits:
            r24 = spx_24["mixed"][e]
            r25 = spx_25["mixed"][e]
            print(f"  SPXW {e:12s} | 2024: 50%={r24['net_at_50_exact']:+6.2f}%, 60%={r24['net_at_60_exact']:+6.2f}%, EK60={r24['edge_kept_60']:+6.2f}% | 2025: 50%={r25['net_at_50_exact']:+6.2f}%, 60%={r25['net_at_60_exact']:+6.2f}%, EK60={r25['edge_kept_60']:+6.2f}%")

    payload = {
        "spy_n_entries": int(len(df)),
        "spy_build_days": int(b_df["date"].nunique()),
        "spy_check_days": int(c_df["date"].nunique()),
        "spy_median_spread_pct": round(float(df["spread_pct"].median()), 2),
        "spearman_rho_build_check": round(float(rho), 4),
        "spearman_p": round(float(p_rho), 5),
        "top3_build": top3_build,
        "build": res_b,
        "check": res_c,
        "spxw_replication": spx_res,
        "elapsed_sec": round(time.time() - t0, 1),
    }
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    print(f"\nSaved {args.out} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
