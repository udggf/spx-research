"""Stage 2 v2 Runner — Bulkowski Daily-Swing L1-L9 Learner (Anti-Overfit Redesign).

Matches PREREG_STAGE2_V2_BULKOWSKI_SWING_DRAFT.md exactly:
  - Fixed 32 stationary daily features (Bulkowski 3B.5/4B.54/5B.37 + L1-L4 context) + 4 per-split HMM = 36 total.
  - ZERO outcome-based feature selection, ZERO raw *_age counters, ZERO ResMLP.
  - Strictly regularized shallow ensemble: L2 LogReg(C=0.05) + shallow LightGBM(max_depth=2,
    num_leaves=4, min_child_samples=120, inner early stopping <= 150 trees).
  - Purged calendar-year CPCV (N=8, k=2 -> 28 splits -> 7 paths) with [t0, t1] purge + 5-day embargo.
  - Phase A (--phase fast_gate): CPCV OOS AUC + 97.5% day-block bootstrap CI + per-year AUC + in-sample overfit gap.
  - Phase B (--phase full): Full 7-path MinuteReplayEngine replay + 3 economic gates + Holm m=4
    + matched 8,000 random swing benchmark + 2,500 bootstrap + PBO + DSR + frozen model + SHA-256.
  - All pickled classes live in antigravity_replay.stage2_v2_models (never __main__), verified by
    a fresh-child-process plain `pickle.load()` test in --verify-v2.

Usage:
  py -3.14 run_stage2_v2_swing.py --verify-v2
  py -3.14 run_stage2_v2_swing.py --phase fast_gate --out-dir ...
  py -3.14 run_stage2_v2_swing.py --phase full --out-dir ...
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import pickle
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANAT_DIR = os.path.dirname(_THIS_DIR)
if _ANAT_DIR not in sys.path:
    sys.path.insert(0, _ANAT_DIR)

from antigravity_replay.bulkowski_daily import (  # noqa: E402
    BULKOWSKI_25_SPEC,
    STAGE2_V2_FEATURE_COLS,
    STAGE2_V2_HMM_COLS,
    DailyBulkowskiSnapshotProvider,
    build_daily_bulkowski_frame,
)
from antigravity_replay.engine import (  # noqa: E402
    BORROW_ANNUAL,
    CAP0,
    COMM_LEG,
    COMM_RT,
    SLIP_MKT_STOP,
    MinuteReplayEngine,
)
from antigravity_replay.market_data import (  # noqa: E402
    DEFAULT_DAILY_PATH,
    DEFAULT_DIV_PATH,
    DEFAULT_PANEL_PATH,
    DEFAULT_VIX_PATH,
    MarketWorld,
    load_market_world,
)
from antigravity_replay.stage2_v2_models import (  # noqa: E402
    STAGE2_V2_DIR_MARGIN,
    STAGE2_V2_EMBARGO_DAYS,
    STAGE2_V2_HORIZON_DAYS,
    STAGE2_V2_K_SL,
    STAGE2_V2_K_TP,
    STAGE2_V2_THR_GRID,
    NestedStage2V2SwingModel,
    Stage2V2SwingPolicy,
)

ALL_YEARS = [str(y) for y in range(2016, 2024)]
DEFAULT_STAGE2_V1_SUMMARY = os.path.join(_ANAT_DIR, "stage2_minute_out_v1", "stage2_summary_v1.json")


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Acklam rational inverse normal CDF (zero scipy dependency)."""
    p = min(max(float(p), 1e-12), 1.0 - 1e-12)
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00]
    plow, phigh = 0.02425, 1.0 - 0.02425
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)
    if p <= phigh:
        q = p - 0.5
        r = q * q
        return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)


def roc_auc_exact(y_true: np.ndarray, y_score: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int8)
    s = np.asarray(y_score, dtype=np.float64)
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = pd.Series(s).rank(method="average").values
    return (float(np.sum(ranks[y == 1])) - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def block_bootstrap_auc_ci(
    y_true: np.ndarray,
    y_score: np.ndarray,
    n_boot: int = 2000,
    block_size: int = 5,
    alpha: float = 0.025,
    seed: int = 2026,
) -> Tuple[float, float]:
    """Day-block bootstrap CI for ROC AUC (alpha=0.025 gives 97.5% Bonferroni CI for 2 heads)."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    n_blocks = int(math.ceil(n / block_size))
    max_start = max(1, n - block_size + 1)
    aucs = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        starts = rng.integers(0, max_start, size=n_blocks)
        idx = np.concatenate([np.arange(s, min(s + block_size, n)) for s in starts])[:n]
        aucs[b] = roc_auc_exact(y_true[idx], y_score[idx])
    aucs = aucs[np.isfinite(aucs)]
    lo = float(np.quantile(aucs, alpha / 2.0))
    hi = float(np.quantile(aucs, 1.0 - alpha / 2.0))
    return lo, hi


def k8_one_factorization(years: List[str]) -> List[List[Tuple[str, str]]]:
    """Exact 7-path 1-factorization of K_8 (each of the 28 year pairs appears in exactly 1 path)."""
    assert len(years) == 8
    fixed = years[0]
    rot = list(years[1:])
    paths: List[List[Tuple[str, str]]] = []
    for r in range(7):
        cur = rot[r:] + rot[:r]
        pairs = [tuple(sorted((fixed, cur[0])))]
        for i in range(1, 4):
            pairs.append(tuple(sorted((cur[i], cur[7 - i]))))
        paths.append(pairs)
    return paths


def holm_bonferroni(models_p: List[Tuple[str, float]], alpha: float = 0.05) -> List[Dict[str, Any]]:
    """Step-down Holm-Bonferroni across family of size m."""
    m = len(models_p)
    order = sorted(range(m), key=lambda i: models_p[i][1])
    adj = [0.0] * m
    passed = [False] * m
    running_max = 0.0
    still_rejecting = True
    for rank, idx in enumerate(order):
        raw_p = float(models_p[idx][1])
        ap = min(1.0, max(running_max, raw_p * (m - rank)))
        running_max = ap
        adj[idx] = ap
        if still_rejecting and ap < alpha:
            passed[idx] = True
        else:
            still_rejecting = False
            passed[idx] = False
    return [
        dict(model=models_p[i][0], raw_p=round(float(models_p[i][1]), 5), holm_adj_p=round(adj[i], 5), pass_5pct=passed[i])
        for i in range(m)
    ]


def _simulate_single_swing_trade(
    W: MarketWorld,
    entry_idx: int,
    side: int,
    horizon_days: int = STAGE2_V2_HORIZON_DAYS,
    k_sl: float = STAGE2_V2_K_SL,
    k_tp: float = STAGE2_V2_K_TP,
) -> Tuple[int, float, str, float, float, float]:
    """Simulate a single daily-swing trade matching MinuteReplayEngine to exact float parity.

    Returns: (exit_idx, exit_px, exit_reason, net_ret, div_per_sh, borrow_frac)
    """
    n = W.n
    entry_px = float(W.c_official[entry_idx])
    entry_ac = float(W.ac[entry_idx])
    entry_atr_adj = float(W.atr14_adj[entry_idx])
    stop_adj = entry_ac - side * k_sl * entry_atr_adj

    div_per_sh = 0.0
    borrow_frac = 0.0
    max_d = min(entry_idx + horizon_days, n - 1)

    for d in range(entry_idx + 1, max_d + 1):
        # 0. Overnight dividend & short borrow accrual (exact match to engine.py lines 513-526)
        nights_step = (pd.Timestamp(W.dates[d]) - pd.Timestamp(W.dates[d - 1])).days
        if W.div[d] > 0.0:
            div_per_sh += side * float(W.div[d])
        if side < 0:
            borrow_frac += BORROW_ANNUAL * nights_step / 365.0

        stop_px_d = stop_adj / float(W.fac[d])

        # 1. Overnight gap-through stop at 09:30 MOO
        open_px = float(W.o_eff[d])
        if (side > 0 and open_px <= stop_px_d) or (side < 0 and open_px >= stop_px_d):
            cps = COMM_RT + SLIP_MKT_STOP
            net_ret = (side * (open_px - entry_px) + div_per_sh - cps) / entry_px - borrow_frac
            return d, open_px, "stop_gap_open", net_ret, div_per_sh, borrow_frac

        # 2. Minute-by-minute intraday stop (or synthetic half-day bar)
        if W.is_full_day[d]:
            pi = int(W.panel_idx[d])
            o_arr = W.m_open[pi]
            h_arr = W.m_high[pi]
            l_arr = W.m_low[pi]
            hits = np.where((l_arr <= stop_px_d) if side > 0 else (h_arr >= stop_px_d))[0]
            if len(hits) > 0:
                k0 = int(hits[0])
                bo = float(o_arr[k0])
                fill_px = min(bo, stop_px_d) if side > 0 else max(bo, stop_px_d)
                cps = COMM_RT + SLIP_MKT_STOP
                net_ret = (side * (fill_px - entry_px) + div_per_sh - cps) / entry_px - borrow_frac
                return d, fill_px, "stop", net_ret, div_per_sh, borrow_frac
        else:
            bo, bh, bl = float(W.o_file[d]), float(W.h_file[d]), float(W.l_file[d])
            if (side > 0 and bl <= stop_px_d) or (side < 0 and bh >= stop_px_d):
                fill_px = min(bo, stop_px_d) if side > 0 else max(bo, stop_px_d)
                cps = COMM_RT + SLIP_MKT_STOP
                net_ret = (side * (fill_px - entry_px) + div_per_sh - cps) / entry_px - borrow_frac
                return d, fill_px, "stop", net_ret, div_per_sh, borrow_frac

        # 3. MOC take-profit / time stop / end-of-data
        close_px = float(W.c_official[d])
        if side * (float(W.ac[d]) - entry_ac) >= k_tp * entry_atr_adj:
            cps = COMM_RT
            net_ret = (side * (close_px - entry_px) + div_per_sh - cps) / entry_px - borrow_frac
            return d, close_px, "target_moc", net_ret, div_per_sh, borrow_frac
        if (d - entry_idx) >= horizon_days:
            cps = COMM_RT
            net_ret = (side * (close_px - entry_px) + div_per_sh - cps) / entry_px - borrow_frac
            return d, close_px, "time_moc", net_ret, div_per_sh, borrow_frac
        if d == n - 1:
            cps = COMM_RT
            net_ret = (side * (close_px - entry_px) + div_per_sh - cps) / entry_px - borrow_frac
            return d, close_px, "end of data", net_ret, div_per_sh, borrow_frac

    raise RuntimeError(f"Unreachable end in swing simulator for entry_idx={entry_idx}")


def build_daily_swing_events(
    W: MarketWorld,
    horizon_days: int = STAGE2_V2_HORIZON_DAYS,
    k_sl: float = STAGE2_V2_K_SL,
    k_tp: float = STAGE2_V2_K_TP,
) -> pd.DataFrame:
    """Build exact dual-head daily-swing triple-barrier events for all 2016..cut trading days (t < n-1)."""
    rows: List[Dict[str, Any]] = []
    for t in range(W.start_idx, W.n - 1):
        if not (np.isfinite(W.atr14_adj[t]) and W.atr14_adj[t] > 0.0):
            continue
        lx_i, lx_px, l_rsn, l_ret, l_div, l_bor = _simulate_single_swing_trade(W, t, +1, horizon_days, k_sl, k_tp)
        sx_i, sx_px, s_rsn, s_ret, s_div, s_bor = _simulate_single_swing_trade(W, t, -1, horizon_days, k_sl, k_tp)
        rows.append(
            dict(
                day_idx=t,
                date=str(W.dates[t]),
                year=str(W.yr[t]),
                entry_px=float(W.c_official[t]),
                stop_dist_actual=float(k_sl * W.atr14_adj[t] / W.fac[t]),
                long_exit_idx=lx_i,
                long_exit_px=lx_px,
                long_reason=l_rsn,
                long_net_ret=l_ret,
                long_div=l_div,
                long_borrow=l_bor,
                y_long=int(l_ret > 0.0),
                short_exit_idx=sx_i,
                short_exit_px=sx_px,
                short_reason=s_rsn,
                short_net_ret=s_ret,
                short_div=s_div,
                short_borrow=s_bor,
                y_short=int(s_ret > 0.0),
            )
        )
    return pd.DataFrame(rows)


def _fast_swing_random_replay_pnl(
    chosen_events: List[Tuple[int, int, int, float, float, float, float, float, str]],
    W: MarketWorld,
) -> float:
    """Fast exact single-position + $100k Layer 6 rail replay for matched random swing benchmark.

    Each tuple: (entry_idx, exit_idx, side, entry_px, exit_px, stop_dist, div_per_sh, borrow_frac, reason).
    """
    chosen_events.sort(key=lambda z: z[0])
    cash = CAP0
    peak = CAP0
    prev_eq = CAP0
    cutting = False
    next_free_day = -1
    for e_idx, x_idx, side, e_px, x_px, s_dist, div_sh, bor_f, rsn in chosen_events:
        if e_idx <= next_free_day:
            continue
        eq_now = cash
        if (eq_now - prev_eq) / max(prev_eq, 1.0) <= -0.02:
            continue
        vol_t = float(W.vol_a[e_idx])
        w = min(1.0, 0.10 / vol_t) * (0.5 if cutting else 1.0)
        sh = math.floor(w * eq_now / e_px)
        if sh <= 0 or (sh * s_dist / eq_now) > 0.06:
            continue
        exit_slip = SLIP_MKT_STOP if rsn.startswith("stop") else 0.0
        fees = (COMM_RT + exit_slip) * sh
        pnl = sh * side * (x_px - e_px) + sh * div_sh - fees - sh * e_px * bor_f
        cash += pnl
        peak = max(peak, cash)
        dd = 1.0 - cash / peak
        if dd >= 0.15:
            cutting = True
        elif dd <= 0.10:
            cutting = False
        prev_eq = cash
        next_free_day = x_idx  # allow_reentry_same_day = False -> earliest next entry is x_idx + 1
    return cash - CAP0


def matched_random_swing_benchmark(
    ev_df: pd.DataFrame,
    counts_by_year_side: Dict[Tuple[str, int], int],
    real_mean_path_pnl: float,
    W: MarketWorld,
    n_runs: int = 8000,
    seed: int = 2026,
) -> float:
    """Gate 2: 8,000 random entry-day runs matching exact trade count per year & exact Long/Short mix."""
    rng = np.random.default_rng(seed)
    pool_by_yr = {yr: np.where(ev_df["year"].values == yr)[0] for yr in ALL_YEARS}
    d_idx = ev_df["day_idx"].values.astype(int)
    e_px = ev_df["entry_px"].values.astype(float)
    s_dist = ev_df["stop_dist_actual"].values.astype(float)
    lx_i, lx_px, l_div, l_bor, l_rsn = (
        ev_df["long_exit_idx"].values.astype(int),
        ev_df["long_exit_px"].values.astype(float),
        ev_df["long_div"].values.astype(float),
        ev_df["long_borrow"].values.astype(float),
        ev_df["long_reason"].values,
    )
    sx_i, sx_px, s_div, s_bor, s_rsn = (
        ev_df["short_exit_idx"].values.astype(int),
        ev_df["short_exit_px"].values.astype(float),
        ev_df["short_div"].values.astype(float),
        ev_df["short_borrow"].values.astype(float),
        ev_df["short_reason"].values,
    )
    wins = 0
    for _ in range(n_runs):
        chosen = []
        for yr in ALL_YEARS:
            pool = pool_by_yr[yr]
            n_l = counts_by_year_side.get((yr, 1), 0)
            n_s = counts_by_year_side.get((yr, -1), 0)
            n_tot = min(n_l + n_s, len(pool))
            if n_tot <= 0:
                continue
            pick = rng.choice(pool, size=n_tot, replace=False)
            for idx in pick[: min(n_l, n_tot)]:
                chosen.append((d_idx[idx], lx_i[idx], 1, e_px[idx], lx_px[idx], s_dist[idx], l_div[idx], l_bor[idx], str(l_rsn[idx])))
            for idx in pick[min(n_l, n_tot) :]:
                chosen.append((d_idx[idx], sx_i[idx], -1, e_px[idx], sx_px[idx], s_dist[idx], s_div[idx], s_bor[idx], str(s_rsn[idx])))
        if _fast_swing_random_replay_pnl(chosen, W) < real_mean_path_pnl:
            wins += 1
    return float(wins / n_runs)


def _compute_daily_pnl_series(blotter: pd.DataFrame) -> pd.Series:
    if blotter.empty:
        return pd.Series(dtype=float)
    return blotter.groupby("exit_date")["pnl_usd"].sum().sort_index()


def _day_clustered_stats(path_blotters: List[pd.DataFrame]) -> Tuple[float, float, pd.Series]:
    all_dates = sorted({d for bl in path_blotters if not bl.empty for d in bl["exit_date"].unique()})
    if not all_dates:
        return 0.0, 1.0, pd.Series(dtype=float)
    mat = np.zeros((len(all_dates), len(path_blotters)), dtype=float)
    d2i = {d: i for i, d in enumerate(all_dates)}
    for p_idx, bl in enumerate(path_blotters):
        if bl.empty:
            continue
        for d, v in bl.groupby("exit_date")["pnl_usd"].sum().items():
            mat[d2i[d], p_idx] = float(v)
    pooled = pd.Series(np.mean(mat, axis=1), index=all_dates)
    n_c = len(pooled)
    mu = float(pooled.mean())
    sd = float(pooled.std(ddof=1)) if n_c > 1 else 0.0
    t_stat = mu / (sd / math.sqrt(n_c)) if sd > 1e-12 else 0.0
    p_one = 1.0 - _norm_cdf(t_stat)
    return t_stat, p_one, pooled


def _bootstrap_daily_pnl(pooled_day_pnl: pd.Series, n_boot: int = 2500, seed: int = 130) -> Tuple[float, float]:
    vals = pooled_day_pnl.values.astype(float)
    if len(vals) == 0:
        return 1.0, 0.0
    rng = np.random.default_rng(seed)
    n = len(vals)
    neg = 0
    dds = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        s = vals[rng.integers(0, n, size=n)]
        if float(np.sum(s)) < 0.0:
            neg += 1
        eq = CAP0 + np.cumsum(s)
        pk = np.maximum.accumulate(np.concatenate([[CAP0], eq]))[1:]
        dds[b] = float(np.max(1.0 - eq / np.maximum(pk, 1.0))) * 100.0
    return float(neg / n_boot), float(np.quantile(dds, 0.95))


def _psr_dsr(daily_rets: np.ndarray, strict_n: int) -> Tuple[float, float]:
    r = np.asarray(daily_rets, dtype=float)
    r = r[np.isfinite(r)]
    T = len(r)
    if T < 10:
        return 0.0, 0.0
    mu = float(np.mean(r))
    sd = float(np.std(r, ddof=1))
    if sd <= 1e-12:
        return 0.0, 0.0
    sr = mu / sd
    z = (r - mu) / sd
    skew = float(np.mean(z ** 3))
    kurt = float(np.mean(z ** 4))
    denom = math.sqrt(max(1e-12, (1.0 - skew * sr + ((kurt - 1.0) / 4.0) * (sr ** 2)) / max(T - 1, 1)))
    psr = _norm_cdf(sr / denom)
    # Bailey & Lopez de Prado (2014) expected max SR under null across strict_n trials
    euler_g = 0.5772156649
    sr_std_null = 1.0 / math.sqrt(max(T - 1, 1))
    sr_star = sr_std_null * ((1.0 - euler_g) * _norm_ppf(1.0 - 1.0 / max(strict_n, 2)) + euler_g * _norm_ppf(1.0 - 1.0 / (max(strict_n, 2) * math.e)))
    dsr = _norm_cdf((sr - sr_star) / denom)
    return psr, dsr


def _compute_pbo(path_blotters: List[pd.DataFrame]) -> float:
    """CSCV PBO across the 7 OOS paths (fraction of halves with rank below median)."""
    if len(path_blotters) < 2:
        return 1.0
    half_sr = []
    for bl in path_blotters:
        if bl.empty:
            half_sr.append((0.0, 0.0))
            continue
        dp = bl.groupby("exit_date")["pnl_usd"].sum().sort_index()
        mid = max(1, len(dp) // 2)
        h1, h2 = dp.iloc[:mid].values, dp.iloc[mid:].values
        s1 = float(np.mean(h1)) / max(float(np.std(h1, ddof=1)) if len(h1) > 1 else 1.0, 1e-6)
        s2 = float(np.mean(h2)) / max(float(np.std(h2, ddof=1)) if len(h2) > 1 else 1.0, 1e-6)
        half_sr.append((s1, s2))
    is_v = np.array([x[0] for x in half_sr])
    oos_v = np.array([x[1] for x in half_sr])
    best_idx = int(np.argmax(is_v))
    rank_oos = float(np.mean(oos_v <= oos_v[best_idx]))
    return float(1.0 - rank_oos)


def _load_prior_holm_and_ledger(stage2_v1_summary: str, extra_holm_p: Optional[List[str]]) -> Tuple[List[Tuple[str, float]], int]:
    prior_holm: List[Tuple[str, float]] = []
    strict_n = 428_558
    if stage2_v1_summary and os.path.exists(stage2_v1_summary):
        s2 = json.load(open(stage2_v1_summary, encoding="utf-8"))
        for row in s2.get("holm_family", []):
            prior_holm.append((str(row["model"]), float(row["raw_p"])))
        strict_n = int(s2.get("strict_N", strict_n))
    if not prior_holm:
        prior_holm = [("Stage1_B", 0.00636), ("Stage1_E", 0.05592), ("Stage2_Minute", 0.99708)]
    if extra_holm_p:
        for item in extra_holm_p:
            nm, pv = item.split("=", 1)
            prior_holm.append((nm.strip(), float(pv.strip())))
    return prior_holm, strict_n


def run_stage2_v2(
    phase: str,
    out_dir: str,
    cut: str = "2023-12-31",
    seed: int = 42,
    stage2_v1_summary: str = DEFAULT_STAGE2_V1_SUMMARY,
    extra_holm_p: Optional[List[str]] = None,
    allow_numpy_fallback: bool = False,
) -> Dict[str, Any]:
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    W = load_market_world(
        cut=cut,
        panel_path=DEFAULT_PANEL_PATH,
        daily_path=DEFAULT_DAILY_PATH,
        vix_path=DEFAULT_VIX_PATH,
        div_path=DEFAULT_DIV_PATH,
    )
    daily_df, _ = build_daily_bulkowski_frame(W)
    ev_df = build_daily_swing_events(W, STAGE2_V2_HORIZON_DAYS, STAGE2_V2_K_SL, STAGE2_V2_K_TP)
    n_ev = len(ev_df)
    print(
        f"[Stage2-v2] Loaded {n_ev} daily-swing events ({ev_df['date'].iloc[0]}..{ev_df['date'].iloc[-1]}) | "
        f"y_long={ev_df['y_long'].mean():.3f} y_short={ev_df['y_short'].mean():.3f} | "
        f"long exits={ev_df['long_reason'].value_counts(normalize=True).round(3).to_dict()}"
    )

    # 28 Purged Calendar-Year CPCV Splits (N=8, k=2, purge [t0, t1] overlap + 5-day embargo)
    year_pairs = list(itertools.combinations(ALL_YEARS, 2))
    split_oos: Dict[Tuple[str, str], Dict[str, Any]] = {}
    yrs_arr = ev_df["year"].values
    t0_arr = ev_df["day_idx"].values.astype(int)
    t1_arr = np.maximum(ev_df["long_exit_idx"].values.astype(int), ev_df["short_exit_idx"].values.astype(int))

    for s_idx, pair in enumerate(year_pairs):
        te_mask = np.isin(yrs_arr, list(pair))
        te_idx = np.where(te_mask)[0]
        # Purge any training event whose holding window [t0, t1] overlaps either test year + 5-day embargo after each test year
        tr_ok = ~te_mask
        for ty in pair:
            ty_rows = np.where(yrs_arr == ty)[0]
            ts, te_end = int(t0_arr[ty_rows].min()), int(t1_arr[ty_rows].max())
            overlap_or_embargo = (t1_arr >= ts) & (t0_arr <= te_end + STAGE2_V2_EMBARGO_DAYS)
            tr_ok &= ~overlap_or_embargo
        tr_idx = np.where(tr_ok)[0]

        mdl = NestedStage2V2SwingModel(
            seed=seed + s_idx,
            embargo_days=STAGE2_V2_EMBARGO_DAYS,
            allow_numpy_fallback=allow_numpy_fallback,
        ).fit_nested(daily_df, ev_df.iloc[tr_idx], thr_grid=STAGE2_V2_THR_GRID)

        te_days = ev_df["day_idx"].values[te_idx]
        p_l, p_s = mdl.predict_actions(daily_df, te_days)
        mem_l, mem_s = mdl.predict_member_probas(daily_df, te_days)
        split_oos[pair] = dict(
            te_idx=te_idx,
            p_l=p_l,
            p_s=p_s,
            thr=mdl.best_thr_,
            mem_l=mem_l,
            mem_s=mem_s,
            lgbm_iter_l=mdl.head_long_.best_lgbm_iter_,
            lgbm_iter_s=mdl.head_short_.best_lgbm_iter_,
        )
        if (s_idx + 1) % 7 == 0 or s_idx == 27:
            print(
                f"  CPCV split {s_idx + 1:2d}/28 {pair}: tr={len(tr_idx)} te={len(te_idx)} "
                f"thr={mdl.best_thr_:.2f} lgbm_iters=({mdl.head_long_.best_lgbm_iter_},{mdl.head_short_.best_lgbm_iter_})"
            )

    # Assemble 7 full 2016-23 OOS paths via K_8 1-factorization
    paths = k8_one_factorization(ALL_YEARS)
    p_l_paths = np.full((7, n_ev), np.nan, dtype=float)
    p_s_paths = np.full((7, n_ev), np.nan, dtype=float)
    thr_paths = np.full((7, n_ev), np.nan, dtype=float)
    member_names = sorted(next(iter(split_oos.values()))["mem_l"].keys())
    mem_l_paths = {nm: np.full((7, n_ev), np.nan, dtype=float) for nm in member_names}
    mem_s_paths = {nm: np.full((7, n_ev), np.nan, dtype=float) for nm in member_names}

    for pid, pair_list in enumerate(paths):
        for pair in pair_list:
            sp = split_oos[pair]
            ti = sp["te_idx"]
            p_l_paths[pid, ti] = sp["p_l"]
            p_s_paths[pid, ti] = sp["p_s"]
            thr_paths[pid, ti] = sp["thr"]
            for nm in member_names:
                mem_l_paths[nm][pid, ti] = sp["mem_l"][nm]
                mem_s_paths[nm][pid, ti] = sp["mem_s"][nm]

    assert np.all(np.isfinite(p_l_paths)) and np.all(np.isfinite(p_s_paths)), "Incomplete OOS path assembly!"

    # Save checkpoint & all-7-paths decision table
    with open(os.path.join(out_dir, "checkpoint_stage2_v2_splits.pkl"), "wb") as fh:
        pickle.dump(
            dict(
                design=dict(
                    horizon_days=STAGE2_V2_HORIZON_DAYS,
                    k_sl=STAGE2_V2_K_SL,
                    k_tp=STAGE2_V2_K_TP,
                    embargo_days=STAGE2_V2_EMBARGO_DAYS,
                    dir_margin=STAGE2_V2_DIR_MARGIN,
                    thr_grid=list(STAGE2_V2_THR_GRID),
                    feature_cols=list(STAGE2_V2_FEATURE_COLS),
                    hmm_cols=list(STAGE2_V2_HMM_COLS),
                    seed=seed,
                    n_events=n_ev,
                ),
                split_oos=split_oos,
            ),
            fh,
        )

    # Fit once on full 2016-23 for IN-SAMPLE OVERFIT TELEMETRY + FROZEN MODEL
    frozen_mdl = NestedStage2V2SwingModel(
        seed=seed,
        embargo_days=STAGE2_V2_EMBARGO_DAYS,
        allow_numpy_fallback=allow_numpy_fallback,
    ).fit_nested(daily_df, ev_df, thr_grid=STAGE2_V2_THR_GRID)
    is_p_l, is_p_s = frozen_mdl.predict_actions(daily_df, ev_df["day_idx"].values)
    is_mem_l, is_mem_s = frozen_mdl.predict_member_probas(daily_df, ev_df["day_idx"].values)

    # Phase A — Fast Signal & Overfit Gate
    y_l = ev_df["y_long"].values
    y_s = ev_df["y_short"].values
    oos_l_mean = np.mean(p_l_paths, axis=0)
    oos_s_mean = np.mean(p_s_paths, axis=0)

    auc_oos_l = roc_auc_exact(y_l, oos_l_mean)
    auc_oos_s = roc_auc_exact(y_s, oos_s_mean)
    ci_l = block_bootstrap_auc_ci(y_l, oos_l_mean, n_boot=2000, block_size=5, alpha=0.025, seed=2026)
    ci_s = block_bootstrap_auc_ci(y_s, oos_s_mean, n_boot=2000, block_size=5, alpha=0.025, seed=2027)
    auc_is_l = roc_auc_exact(y_l, is_p_l)
    auc_is_s = roc_auc_exact(y_s, is_p_s)

    per_yr_l = {yr: round(roc_auc_exact(y_l[yrs_arr == yr], oos_l_mean[yrs_arr == yr]), 4) for yr in ALL_YEARS}
    per_yr_s = {yr: round(roc_auc_exact(y_s[yrs_arr == yr], oos_s_mean[yrs_arr == yr]), 4) for yr in ALL_YEARS}
    yrs_pos_l = sum(1 for v in per_yr_l.values() if v > 0.50)
    yrs_pos_s = sum(1 for v in per_yr_s.values() if v > 0.50)

    fast_pass_l = bool((auc_oos_l >= 0.53) and (ci_l[0] > 0.50) and (yrs_pos_l >= 6))
    fast_pass_s = bool((auc_oos_s >= 0.53) and (ci_s[0] > 0.50) and (yrs_pos_s >= 6))
    fast_gate_pass = bool(fast_pass_l or fast_pass_s)

    member_diag: Dict[str, Any] = {}
    for nm in member_names:
        m_oos_l = roc_auc_exact(y_l, np.mean(mem_l_paths[nm], axis=0))
        m_oos_s = roc_auc_exact(y_s, np.mean(mem_s_paths[nm], axis=0))
        m_is_l = roc_auc_exact(y_l, is_mem_l[nm])
        m_is_s = roc_auc_exact(y_s, is_mem_s[nm])
        member_diag[nm] = dict(
            oos_auc_long=round(m_oos_l, 4),
            is_auc_long=round(m_is_l, 4),
            overfit_gap_long=round(m_is_l - m_oos_l, 4),
            oos_auc_short=round(m_oos_s, 4),
            is_auc_short=round(m_is_s, 4),
            overfit_gap_short=round(m_is_s - m_oos_s, 4),
        )

    prior_holm, prev_strict_n = _load_prior_holm_and_ledger(stage2_v1_summary, extra_holm_p)
    strict_n_phase_a = prev_strict_n + 2  # 2 directional heads tested

    summary: Dict[str, Any] = dict(
        phase=phase,
        elapsed_s=round(time.time() - t0, 1),
        n_events=n_ev,
        n_features=len(STAGE2_V2_FEATURE_COLS) + 4,
        ensemble_members=member_names,
        phase_a_fast_gate=dict(
            oos_auc_long=round(auc_oos_l, 4),
            ci975_long=[round(ci_l[0], 4), round(ci_l[1], 4)],
            years_gt_050_long=yrs_pos_l,
            per_year_oos_long=per_yr_l,
            is_auc_long=round(auc_is_l, 4),
            overfit_gap_long=round(auc_is_l - auc_oos_l, 4),
            pass_long=fast_pass_l,
            oos_auc_short=round(auc_oos_s, 4),
            ci975_short=[round(ci_s[0], 4), round(ci_s[1], 4)],
            years_gt_050_short=yrs_pos_s,
            per_year_oos_short=per_yr_s,
            is_auc_short=round(auc_is_s, 4),
            overfit_gap_short=round(auc_is_s - auc_oos_s, 4),
            pass_short=fast_pass_s,
            FAST_GATE_PASS=fast_gate_pass,
            member_overfit_telemetry=member_diag,
            platt_slope_long=round(float(frozen_mdl.head_long_.cal_.w_[0]), 5) if frozen_mdl.head_long_.cal_ else None,
            platt_slope_short=round(float(frozen_mdl.head_short_.cal_.w_[0]), 5) if frozen_mdl.head_short_.cal_ else None,
        ),
        strict_N=strict_n_phase_a,
    )

    print(
        f"[Phase A Fast Gate] Long OOS AUC={auc_oos_l:.4f} CI97.5={ci_l[0]:.4f}..{ci_l[1]:.4f} "
        f"({yrs_pos_l}/8 yrs > 0.50) IS={auc_is_l:.4f} (gap={auc_is_l - auc_oos_l:+.4f}) | "
        f"Short OOS AUC={auc_oos_s:.4f} CI97.5={ci_s[0]:.4f}..{ci_s[1]:.4f} "
        f"({yrs_pos_s}/8 yrs > 0.50) IS={auc_is_s:.4f} (gap={auc_is_s - auc_oos_s:+.4f}) -> "
        f"FAST_GATE_PASS={fast_gate_pass}"
    )

    if phase == "full":
        provider = DailyBulkowskiSnapshotProvider(W, daily_df)
        engine = MinuteReplayEngine(W, provider)
        path_blotters: List[pd.DataFrame] = []
        path_totals: List[float] = []
        path_means: List[float] = []
        dec_rows: List[Dict[str, Any]] = []
        path0_journal: Optional[pd.DataFrame] = None

        for pid in range(7):
            sig_map = {
                int(ev_df["day_idx"].iloc[i]): (float(p_l_paths[pid, i]), float(p_s_paths[pid, i]), float(thr_paths[pid, i]))
                for i in range(n_ev)
            }
            pol = Stage2V2SwingPolicy(
                signals_by_day=sig_map,
                horizon_days=STAGE2_V2_HORIZON_DAYS,
                k_sl=STAGE2_V2_K_SL,
                k_tp=STAGE2_V2_K_TP,
                dir_margin=STAGE2_V2_DIR_MARGIN,
                name=f"Stage2_V2_BulkowskiSwing_P{pid}",
            )
            res = engine.run(pol, account_mode=True, record_all_decisions=(pid == 0))
            bl = res.blotter.copy()
            bl["path_id"] = pid
            path_blotters.append(bl)
            tot = float(bl["pnl_usd"].sum()) if not bl.empty else 0.0
            mu = float(bl["pnl_usd"].mean()) if not bl.empty else 0.0
            path_totals.append(round(tot, 2))
            path_means.append(round(mu, 2))
            if pid == 0:
                path0_journal = res.journal
            for i in range(n_ev):
                pl, ps, th = float(p_l_paths[pid, i]), float(p_s_paths[pid, i]), float(thr_paths[pid, i])
                take = max(pl, ps) >= th and abs(pl - ps) >= STAGE2_V2_DIR_MARGIN
                act = ("ENTER_LONG" if pl >= ps else "ENTER_SHORT") if take else "CASH"
                dec_rows.append(
                    dict(
                        path_id=pid,
                        date=str(ev_df["date"].iloc[i]),
                        day_idx=int(ev_df["day_idx"].iloc[i]),
                        p_long=pl,
                        p_short=ps,
                        thr=th,
                        action=act,
                    )
                )

        all_bl = pd.concat(path_blotters, ignore_index=True) if any(not b.empty for b in path_blotters) else pd.DataFrame()
        all_bl.to_csv(os.path.join(out_dir, "stage2_v2_all7paths_blotter.csv"), index=False)
        pd.DataFrame(dec_rows).to_parquet(os.path.join(out_dir, "stage2_v2_all7paths_decisions.parquet"), index=False)
        if path0_journal is not None:
            path0_journal.to_parquet(os.path.join(out_dir, "stage2_v2_path0_journal_L1_L9.parquet"), index=False)

        paths_pos = sum(1 for m in path_means if m > 0.0)
        t_stat, p_one, pooled_day_pnl = _day_clustered_stats(path_blotters)
        holm_rows = holm_bonferroni(prior_holm + [("Stage2_V2_BulkowskiSwing", p_one)], alpha=0.05)
        my_holm = [r for r in holm_rows if r["model"] == "Stage2_V2_BulkowskiSwing"][0]

        # Matched 8,000 random swing benchmark
        counts_ys: Dict[Tuple[str, int], int] = {}
        if not all_bl.empty:
            for (yr, sd_n), cnt in all_bl.groupby([all_bl["entry_date"].str[:4], "side_num"]).size().items():
                counts_ys[(str(yr), int(sd_n))] = int(round(cnt / 7.0))
        mean_path_pnl = float(np.mean(path_totals))
        rand_beats = matched_random_swing_benchmark(ev_df, counts_ys, mean_path_pnl, W, n_runs=8000, seed=2026) * 100.0
        boot_p_neg, boot_dd95 = _bootstrap_daily_pnl(pooled_day_pnl, n_boot=2500, seed=130)

        strict_n_full = prev_strict_n + 2 + len(STAGE2_V2_THR_GRID)
        psr, dsr = _psr_dsr(pooled_day_pnl.values / CAP0, strict_n_full)
        pbo = _compute_pbo(path_blotters)

        # HHI, ex-2-best, Carver cost speed
        pos_days = pooled_day_pnl[pooled_day_pnl > 0].values
        neg_days = -pooled_day_pnl[pooled_day_pnl < 0].values
        hhi_pos = float(np.sum((pos_days / np.sum(pos_days)) ** 2)) if len(pos_days) > 0 else 0.0
        hhi_neg = float(np.sum((neg_days / np.sum(neg_days)) ** 2)) if len(neg_days) > 0 else 0.0
        ex_2best = float(pooled_day_pnl.sum() - pooled_day_pnl.nlargest(2).sum()) if len(pooled_day_pnl) >= 2 else float(pooled_day_pnl.sum())
        ann_cost = float(all_bl["fees"].sum()) / (7.0 * 8.0) if not all_bl.empty else 0.0
        ann_vol_usd = float(pooled_day_pnl.std(ddof=1) * math.sqrt(252.0)) if len(pooled_day_pnl) > 1 else 1.0
        cost_sr = ann_cost / max(ann_vol_usd, 1.0)

        gate1_pass = bool((paths_pos >= 5) and my_holm["pass_5pct"])
        gate2_pass = bool(rand_beats >= 90.0)
        gate3_pass = bool(boot_p_neg < 0.05)

        # Save frozen model (all classes from antigravity_replay.stage2_v2_models -> plain pickle.load works!)
        frozen_path = os.path.join(out_dir, "FROZEN_stage2_v2_swing_v1.pkl")
        with open(frozen_path, "wb") as fh:
            pickle.dump(
                dict(
                    model=frozen_mdl,
                    feature_cols=list(STAGE2_V2_FEATURE_COLS),
                    hmm_cols=list(STAGE2_V2_HMM_COLS),
                    horizon_days=STAGE2_V2_HORIZON_DAYS,
                    k_sl=STAGE2_V2_K_SL,
                    k_tp=STAGE2_V2_K_TP,
                    dir_margin=STAGE2_V2_DIR_MARGIN,
                    cut=cut,
                ),
                fh,
            )
        frozen_sha = hashlib.sha256(open(frozen_path, "rb").read()).hexdigest()

        summary.update(
            dict(
                elapsed_s=round(time.time() - t0, 1),
                paths_positive=paths_pos,
                path_total_pnl_usd=path_totals,
                path_mean_net_usd=path_means,
                total_trades_7paths=int(len(all_bl)),
                pooled_day_clustered_t=round(t_stat, 3),
                pooled_day_clustered_p=round(p_one, 5),
                holm_family_m=len(holm_rows),
                holm_family=holm_rows,
                holm_adj_p=my_holm["holm_adj_p"],
                holm_pass_5pct=my_holm["pass_5pct"],
                random_8k_beats_pct=round(rand_beats, 2),
                bootstrap_p_neg=round(boot_p_neg, 4),
                bootstrap_dd95_pct=round(boot_dd95, 2),
                gate1_pass=gate1_pass,
                gate2_pass=gate2_pass,
                gate3_pass=gate3_pass,
                OVERALL_PASS=bool(fast_gate_pass and gate1_pass and gate2_pass and gate3_pass),
                pbo_cscv=round(pbo, 3),
                psr=round(psr, 4),
                dsr_strict=round(dsr, 4),
                strict_N=strict_n_full,
                hhi_pos=round(hhi_pos, 4),
                hhi_neg=round(hhi_neg, 4),
                total_pnl=round(mean_path_pnl, 2),
                total_ex_2best=round(ex_2best, 2),
                carver_cost_speed=dict(ann_cost_usd=round(ann_cost, 2), cost_speed_sr=round(cost_sr, 4), flag_gt_013=bool(cost_sr > 0.13)),
                frozen_bundle=frozen_path,
                frozen_sha256=frozen_sha,
            )
        )

    out_json = os.path.join(out_dir, f"stage2_v2_{phase}_summary.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(f"[Stage2-v2] Saved summary to {out_json} in {time.time() - t0:.1f}s.")
    return summary


# =============================================================================
# PRE-LAUNCH VERIFICATION SUITE (--verify-v2): 6 MECHANICAL & ZERO-LEAK CHECKS
# =============================================================================
def run_verify_v2() -> None:
    t0 = time.time()
    print("=== Stage 2 v2 Pre-Launch Verification Suite (6 Checks, Zero 2016-23 Scoring) ===")

    # Check 1: Zero Look-Ahead Truncation Test (2020-12-31 vs 2023-12-31)
    W20 = load_market_world(cut="2020-12-31")
    W23 = load_market_world(cut="2023-12-31")
    df20, fires20 = build_daily_bulkowski_frame(W20)
    df23, fires23 = build_daily_bulkowski_frame(W23)
    m20 = df20["date"] >= "2016-01-01"
    sub20 = df20[m20].reset_index(drop=True)
    sub23 = df23[df23["date"].isin(sub20["date"])].reset_index(drop=True)
    assert len(sub20) == len(sub23) and (sub20["date"].values == sub23["date"].values).all()
    max_feat_diff = 0.0
    for col in list(STAGE2_V2_FEATURE_COLS) + list(STAGE2_V2_HMM_COLS):
        a, b = sub20[col].values.astype(float), sub23[col].values.astype(float)
        d = np.nanmax(np.abs(a - b)) if np.any(np.isfinite(a)) else 0.0
        assert np.all(np.isnan(a) == np.isnan(b)), f"NaN mask mismatch in {col}"
        max_feat_diff = max(max_feat_diff, float(d))
    pat_mismatches = 0
    n20_rows = len(df20)
    for name, _, _, _ in BULKOWSKI_25_SPEC:
        pat_mismatches += int(np.sum(fires20[name] != fires23[name][:n20_rows]))
    assert max_feat_diff == 0.0 and pat_mismatches == 0, f"Look-ahead leak! feat_diff={max_feat_diff} pat_mis={pat_mismatches}"
    print(f"  [PASS 1/6] Zero look-ahead truncation (2020 vs 2023): max |diff|={max_feat_diff:.1e} across all 33 cols, 0/25 pattern diffs.")

    # Check 2: 100% Label-vs-MinuteReplayEngine Exact Parity (Long + Short, stops, targets, time, dividends, half-days)
    ev23 = build_daily_swing_events(W23, STAGE2_V2_HORIZON_DAYS, STAGE2_V2_K_SL, STAGE2_V2_K_TP)
    provider = DailyBulkowskiSnapshotProvider(W23, df23)
    engine = MinuteReplayEngine(W23, provider)
    max_ret_diff, max_px_diff, n_checked = 0.0, 0.0, 0
    for side_lbl, side_num, ex_col, px_col, rsn_col, ret_col in (
        ("LONG", 1, "long_exit_idx", "long_exit_px", "long_reason", "long_net_ret"),
        ("SHORT", -1, "short_exit_idx", "short_exit_px", "short_reason", "short_net_ret"),
    ):
        # Greedy non-overlapping sample across all 8 years (~200 trades per side)
        picks: List[int] = []
        last_exit = -1
        for i in range(len(ev23)):
            di = int(ev23["day_idx"].iloc[i])
            if di > last_exit:
                picks.append(i)
                last_exit = int(ev23[ex_col].iloc[i])
        sig_map = {
            int(ev23["day_idx"].iloc[i]): ((0.80, 0.20, 0.52) if side_num > 0 else (0.20, 0.80, 0.52))
            for i in picks
        }
        pol = Stage2V2SwingPolicy(signals_by_day=sig_map, name=f"VerifyParity_{side_lbl}")
        res = engine.run(pol, account_mode=False, record_all_decisions=False)
        bl = res.blotter
        assert len(bl) == len(picks), f"{side_lbl} trade count mismatch: engine={len(bl)} vs expected={len(picks)}"
        for j, i in enumerate(picks):
            row_bl = bl.iloc[j]
            row_ev = ev23.iloc[i]
            assert int(row_bl["entry_idx"]) == int(row_ev["day_idx"])
            assert int(row_bl["exit_idx"]) == int(row_ev[ex_col]), f"exit_idx mismatch at {row_ev['date']}"
            assert str(row_bl["exit_reason"]) == str(row_ev[rsn_col]), f"reason mismatch: {row_bl['exit_reason']} vs {row_ev[rsn_col]}"
            max_px_diff = max(max_px_diff, abs(float(row_bl["exit_px"]) - float(row_ev[px_col])))
            max_ret_diff = max(max_ret_diff, abs(float(row_bl["raw_ret"]) - float(row_ev[ret_col])))
            n_checked += 1
    assert max_px_diff <= 0.0002 and max_ret_diff <= 1e-10, f"Parity diff too high: px={max_px_diff} ret={max_ret_diff}"
    print(f"  [PASS 2/6] Label-vs-Engine exact parity: {n_checked}/{n_checked} trades matched (max |px diff|=${max_px_diff:.5f}, max |ret diff|={max_ret_diff:.2e}).")

    # Check 3: Purged CPCV + 5-Day Embargo + 7-Path Factorization Integrity
    yrs_arr = ev23["year"].values
    t0_arr = ev23["day_idx"].values.astype(int)
    t1_arr = np.maximum(ev23["long_exit_idx"].values.astype(int), ev23["short_exit_idx"].values.astype(int))
    pairs = list(itertools.combinations(ALL_YEARS, 2))
    assert len(pairs) == 28
    for pair in pairs:
        te_mask = np.isin(yrs_arr, list(pair))
        tr_ok = ~te_mask
        for ty in pair:
            ty_rows = np.where(yrs_arr == ty)[0]
            ts, te_end = int(t0_arr[ty_rows].min()), int(t1_arr[ty_rows].max())
            tr_ok &= ~((t1_arr >= ts) & (t0_arr <= te_end + STAGE2_V2_EMBARGO_DAYS))
        tr_idx, te_idx = np.where(tr_ok)[0], np.where(te_mask)[0]
        assert len(set(yrs_arr[tr_idx]) & set(yrs_arr[te_idx])) == 0
        for ty in pair:
            ty_rows = np.where(yrs_arr == ty)[0]
            ts, te_end = int(t0_arr[ty_rows].min()), int(t1_arr[ty_rows].max())
            assert not np.any((t1_arr[tr_idx] >= ts) & (t0_arr[tr_idx] <= te_end + STAGE2_V2_EMBARGO_DAYS))
    paths = k8_one_factorization(ALL_YEARS)
    assert len(paths) == 7 and len({p for pl in paths for p in pl}) == 28
    print("  [PASS 3/6] Purged CPCV (28 splits, 7 paths): 0 year leaks, 0 [t0,t1] overlaps, >=5d embargo verified.")

    # Check 4: 32-Feature Matrix Cleanliness & 25 Bulkowski Pattern Sanity (2016-23)
    f23_eval = df23.iloc[ev23["day_idx"].values]
    nan_counts = {c: int(f23_eval[c].isna().sum()) for c in STAGE2_V2_FEATURE_COLS if f23_eval[c].isna().any()}
    pat_totals = {name: int(np.sum(fires23[name][ev23["day_idx"].values])) for name, _, _, _ in BULKOWSKI_25_SPEC}
    nonzero_pats = sum(1 for v in pat_totals.values() if v > 0)
    any_pat_days = int(np.sum((f23_eval["BK_pat_bull_score"] > 0) | (f23_eval["BK_pat_bear_score"] > 0)))
    assert len(nan_counts) == 0, f"Unexpected NaNs in 2016-23 feature matrix: {nan_counts}"
    assert nonzero_pats >= 18, f"Too few active Bulkowski patterns on SPY daily: {nonzero_pats}/25"
    print(f"  [PASS 4/6] Feature matrix clean (0 NaNs across 32 cols x {len(f23_eval)} days); {nonzero_pats}/25 Bulkowski patterns active ({any_pat_days} pattern days).")

    # Check 5: Synthetic Null-Signal Anti-Overfit Telemetry Check (NO real SPY target scoring!)
    rng = np.random.default_rng(777)
    ev_syn = ev23[["day_idx", "date", "year", "long_exit_idx", "short_exit_idx"]].copy()
    ev_syn["long_net_ret"] = rng.normal(0.0, 0.015, size=len(ev_syn))
    ev_syn["short_net_ret"] = rng.normal(0.0, 0.015, size=len(ev_syn))
    ev_syn["y_long"] = (ev_syn["long_net_ret"] > 0).astype(int)
    ev_syn["y_short"] = (ev_syn["short_net_ret"] > 0).astype(int)
    syn_tr = ev_syn[ev_syn["year"] <= "2021"]
    syn_te = ev_syn[ev_syn["year"] >= "2022"]
    syn_mdl = NestedStage2V2SwingModel(seed=42, allow_numpy_fallback=True).fit_nested(df23, syn_tr)
    p_l_tr, _ = syn_mdl.predict_actions(df23, syn_tr["day_idx"].values)
    p_l_te, _ = syn_mdl.predict_actions(df23, syn_te["day_idx"].values)
    auc_syn_is = roc_auc_exact(syn_tr["y_long"].values, p_l_tr)
    auc_syn_oos = roc_auc_exact(syn_te["y_long"].values, p_l_te)
    assert auc_syn_is < 0.62, f"Synthetic null in-sample AUC too high ({auc_syn_is:.4f}) — overfit guard failed!"
    print(
        f"  [PASS 5/6] Synthetic null anti-overfit check: members={[m for m, _, _ in syn_mdl.head_long_.models_]} | "
        f"IS AUC={auc_syn_is:.4f} (< 0.62) | OOS AUC={auc_syn_oos:.4f}."
    )

    # Check 6: Fresh-Child-Process Plain `pickle.load()` Round-Trip (Standing Audit Rule #7!)
    with tempfile.NamedTemporaryFile(suffix=".pkl", delete=False) as tf:
        tmp_pkl = tf.name
    try:
        with open(tmp_pkl, "wb") as fh:
            pickle.dump(dict(model=syn_mdl, feature_cols=list(STAGE2_V2_FEATURE_COLS)), fh)
        expected_pl = p_l_te[:20].tolist()
        child_code = (
            "import pickle, sys; "
            f"sys.path.insert(0, {repr(_ANAT_DIR)}); "
            f"b = pickle.load(open({repr(tmp_pkl)}, 'rb')); "
            "from antigravity_replay.market_data import load_market_world; "
            "from antigravity_replay.bulkowski_daily import build_daily_bulkowski_frame; "
            "W = load_market_world(cut='2023-12-31'); "
            "df, _ = build_daily_bulkowski_frame(W); "
            f"pl, _ = b['model'].predict_actions(df, {syn_te['day_idx'].values[:20].tolist()}); "
            "print(','.join(f'{v:.12f}' for v in pl))"
        )
        proc = subprocess.run([sys.executable, "-c", child_code], capture_output=True, text=True, check=True)
        child_pl = [float(x) for x in proc.stdout.strip().split(",")]
        max_pkl_diff = max(abs(a - b) for a, b in zip(expected_pl, child_pl))
        assert max_pkl_diff <= 1e-11, f"Fresh-process pickle mismatch: {max_pkl_diff}"
        print(f"  [PASS 6/6] Fresh-process plain `pickle.load()` round-trip: max |pred diff|={max_pkl_diff:.2e} (ZERO __main__ dependency).")
    finally:
        if os.path.exists(tmp_pkl):
            os.remove(tmp_pkl)

    print(f"=== ALL 6/6 STAGE 2 V2 VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s ===")


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 2 v2 Bulkowski Daily-Swing Runner")
    ap.add_argument("--verify-v2", action="store_true", help="Run 6 mechanical/zero-leakage checks (no real 2016-23 scoring)")
    ap.add_argument("--phase", choices=("fast_gate", "full"), default="fast_gate")
    ap.add_argument("--out-dir", default=os.path.join(_ANAT_DIR, "stage2_v2_swing_out"))
    ap.add_argument("--cut", default="2023-12-31")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--stage2-v1-summary", default=DEFAULT_STAGE2_V1_SUMMARY)
    ap.add_argument("--extra-holm-p", nargs="*", default=None, help="Optional extra Holm entries as Name=p_val")
    args = ap.parse_args()

    if args.verify_v2:
        run_verify_v2()
        return
    run_stage2_v2(
        phase=args.phase,
        out_dir=args.out_dir,
        cut=args.cut,
        seed=args.seed,
        stage2_v1_summary=args.stage2_v1_summary,
        extra_holm_p=args.extra_holm_p,
        allow_numpy_fallback=False,
    )


if __name__ == "__main__":
    main()
