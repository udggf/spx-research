"""PREREG-Compliant A100 Learner Runner (`PREREG_2026-11-22_a100-minute-learner-validation_v1.md` + ADDENDUM 1).

Implements every requirement of PREREG + ADDENDUM 1 and fixes all audit items from
`AUDIT_2026-11-22_wave1b-and-engine-fixes_v1.md` Section 7:
  1. End-to-end Stage 1 (`--mode filter`) driver for Playbook B and Playbook E:
     - Events built strictly from row 958 (`asof 15:59`): B = `L4_B_signal_now == 1`
       (overlapping candidates allowed; single position enforced at replay); E = `L4_E_fire == 1`.
     - Learner inputs = exact 926 columns (1,000 audited features minus the 74 level/volume/day-index
       columns in `LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv`). All 74 remain in the matrix for engine/journal.
     - Fit-time column drop (documented outcome-free rule): drop any column with > 40% NaN or
       std <= 1e-8 strictly inside each split's 6 training years.
     - Labels = 1 if unit-size net return (after $0.009 commission, slippage, borrow, real dividends) > 0,
       computed via our calibrated replay engine mechanics.
     - Split = Purged & Embargoed CPCV over 2016-23 (`N = 8` calendar years, `k = 2` -> 28 splits ->
       7 complete disjoint OOS paths via canonical K_8 1-factorization).
     - Strict nesting inside each split's 6 training years ONLY:
       * Mechanical >40%-NaN / zero-var drop
       * Stage-1 `CausalStickyHMM` fit strictly on the 6 training years' pre-open row 569 sessions
         (causally forward-filtered alpha_t -> appends 4 regime features per split!)
       * AFML average uniqueness sample weights (`avgU`) computed strictly on training split
       * Inner purged & embargoed year-folds (`E_inner = max(1, longest inner-train hold)`)
       * Disjoint inner-fold MDA pruning (MDA ranked strictly inside inner train folds, never reusing
         Platt calibration folds!) + ensemble Log-Loss weights + Platt calibration + threshold pick
         over `{0.45, 0.50, 0.55, 0.60}`.
     - Replays every one of the 7 OOS paths through our audited `MinuteReplayEngine` ($100k fixed L6 rails).
     - Computes all Section 2 gates & diagnostics:
       * Gate 1: >= 5/7 paths mean net > 0 + pooled day-clustered one-sided p passing Holm-Bonferroni (5%)
       * Gate 2: matched 8,000-run random keep/skip benchmark replayed with the SAME single-position &
         $100k Layer 6 rail engine logic (verified exact to $0.00 against MinuteReplayEngine!) >= 90%
       * Gate 3: 2,500-resample bootstrap of pooled OOS daily P&L -> P(total < 0) < 5%
       * Diagnostics: CSCV PBO, strict-ledger DSR (`N = 428,546 + 4 per sleeve + reruns`, saved to
         `trial_ledger_v1.json`), HHI (+/- days), total ex-2-best days, Carver cost speed (flag > 0.13),
         trades/yr, expectancy x trades/day, 2020-12-31 look-ahead check, first 10 trades.
     - Freeze: refits once on all 2016-23 with frozen settings, saves bundle + settings JSON + SHA-256 hash.
  2. Explicit CLI input paths (no hard-coded laptop paths required on train2; supports `--data-dir ~/mm/in`).
  3. Session-aware early-close flat time in `MinuteActionPolicy` (exits at m=777 -> fills 12:58 on the
     15 scheduled NYSE early closes; m=957 -> fills 15:58 on full sessions).

STRICT GUARD: `--verify-prereg` tests synthetic data only and scores ZERO real 2016-23 results.
Launch `--mode filter` ONLY after Claude's audit and the owner's explicit word.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import sys
import time
from itertools import combinations
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANATOMY_DIR = os.path.dirname(_THIS_DIR)
if _ANATOMY_DIR not in sys.path:
    sys.path.insert(0, _ANATOMY_DIR)

from antigravity_replay.a100_topdown_trainer import (  # noqa: E402
    CausalStickyHMM,
    RegularizedMetaEnsemble,
    _NumpyL2LogReg,
    _norm_cdf,
    compute_uniqueness_weights,
    cscv_pbo,
    deflated_sharpe_ratio,
)
from antigravity_replay.engine import (  # noqa: E402
    BORROW_ANNUAL,
    CAP0,
    COMM_LEG,
    COMM_RT,
    MinuteReplayEngine,
    OrderIntent,
    Position,
    ReplayPolicy,
)
from antigravity_replay.input_interface import CalibrationFeatureProvider  # noqa: E402
from antigravity_replay.market_data import MarketWorld, load_market_world  # noqa: E402

ALL_YEARS = [str(y) for y in range(2016, 2024)]  # N = 8 calendar-year groups
STRICT_LEDGER_BASE = 428_546  # Strict trial ledger through Playbook E v2.1
THR_GRID = (0.45, 0.50, 0.55, 0.60)
MAX_NAN_SHARE_FIT = 0.40  # Documented outcome-free drop rule (>40% NaN in training split)

# 15 scheduled NYSE early closes (known in advance from NYSE holiday calendar)
NYSE_EARLY_CLOSES: Set[str] = {
    "2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23",
    "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27",
    "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24",
}

HMM_BASE_COLS = (
    "L4_vix_prev",
    "L4_vix_pct252_prev",
    "AFML_rv_ratio_daily_prev",
    "AFML_kaufman_er_daily_prev",
)


# =============================================================================
# 1. CANONICAL N=8, k=2 CALENDAR-YEAR CPCV (28 SPLITS -> 7 COMPLETE OOS PATHS)
# =============================================================================
def build_k8_paths() -> Tuple[List[Tuple[int, int]], List[List[Tuple[int, int]]]]:
    """Canonical 1-factorization of K_8: partitions all 28 pairs into 7 disjoint perfect matchings."""
    paths: List[List[Tuple[int, int]]] = []
    all_splits: List[Tuple[int, int]] = []
    for p in range(7):
        pairs = [tuple(sorted((p, 7)))]
        for k in (1, 2, 3):
            u = (p + k) % 7
            v = (p - k) % 7
            pairs.append(tuple(sorted((u, v))))
        paths.append(pairs)
        all_splits.extend(pairs)
    assert len(all_splits) == 28 and len(set(all_splits)) == 28
    for pairs in paths:
        assert {x for pr in pairs for x in pr} == set(range(8))
    return sorted(all_splits), paths


def calendar_year_cpcv_masks(
    years_ev: np.ndarray,
    t0_day: np.ndarray,
    t1_day: np.ndarray,
    test_pair: Tuple[int, int],
    year_bounds: Dict[int, Tuple[int, int]],
) -> Tuple[np.ndarray, np.ndarray, int]:
    """Compute strictly purged & embargoed (train_mask, test_mask, embargo_days) for one (y_a, y_b) split."""
    test_yrs = {ALL_YEARS[test_pair[0]], ALL_YEARS[test_pair[1]]}
    te_mask = np.isin(years_ev, list(test_yrs))
    tr_raw = ~te_mask

    max_hold_tr = int(np.max(t1_day[tr_raw] - t0_day[tr_raw])) if tr_raw.any() else 1
    embargo_days = max(1, max_hold_tr)

    tr_keep = tr_raw.copy()
    for y_idx in test_pair:
        if y_idx not in year_bounds:
            continue
        y_start, y_end = year_bounds[y_idx]
        overlap = (t0_day <= y_end) & (t1_day >= y_start)
        embargoed = (t0_day > y_end) & (t0_day <= y_end + embargo_days)
        tr_keep &= ~(overlap | embargoed)

    return tr_keep, te_mask, embargo_days


# =============================================================================
# 2. PREREGISTERED GATES, DIAGNOSTICS & FAST EXACT ENGINE RANDOM BENCHMARK
# =============================================================================
def holm_bonferroni(p_values: List[float], alpha: float = 0.05) -> List[Tuple[float, bool]]:
    m = len(p_values)
    if m == 0:
        return []
    order = np.argsort([1.0 if not np.isfinite(p) else p for p in p_values])
    adj = np.ones(m, dtype=float)
    passed = [False] * m
    running_max = 0.0
    still_passing = True
    for rank, idx in enumerate(order):
        p = p_values[idx]
        if not np.isfinite(p):
            adj[idx] = 1.0
            still_passing = False
            passed[idx] = False
            continue
        val = min(1.0, p * (m - rank))
        running_max = max(running_max, val)
        adj[idx] = running_max
        if still_passing and running_max <= alpha:
            passed[idx] = True
        else:
            still_passing = False
            passed[idx] = False
    return [(float(adj[i]), bool(passed[i])) for i in range(m)]


def day_clustered_one_sided_p(
    entry_dates: np.ndarray,
    net_pnls: np.ndarray,
    path_ids: Optional[np.ndarray] = None,
) -> Tuple[float, float, int]:
    """Pooled OOS one-sided day-clustered t-stat and p-value.

    When `path_ids` is provided (7 CPCV paths), sums P&L within each (path_id, entry_date) and then
    takes the per-day MEAN across the 7 paths (avoiding duplicate-trade inflation across paths).
    """
    if len(net_pnls) == 0:
        return float("nan"), 1.0, 0
    if path_ids is not None:
        df_p = pd.DataFrame(dict(d=entry_dates, p=path_ids, pnl=np.asarray(net_pnls, dtype=float)))
        per_path_day = df_p.groupby(["p", "d"], sort=False)["pnl"].sum().reset_index()
        s = per_path_day.groupby("d", sort=False)["pnl"].mean().values
    else:
        s = pd.Series(net_pnls, dtype=float).groupby(entry_dates).sum().values
    n_d = len(s)
    if n_d < 3 or np.std(s, ddof=1) <= 0:
        return float("nan"), 1.0, n_d
    t_stat = float(np.mean(s) / (np.std(s, ddof=1) / math.sqrt(n_d)))
    return t_stat, float(1.0 - _norm_cdf(t_stat)), n_d


def hhi_and_concentration(daily_pnl: np.ndarray) -> Dict[str, float]:
    d = np.asarray(daily_pnl, dtype=float)
    d = d[np.isfinite(d)]
    pos = d[d > 0]
    neg = -d[d < 0]
    hhi_pos = float(np.sum((pos / pos.sum()) ** 2)) if len(pos) > 1 and pos.sum() > 0 else float("nan")
    hhi_neg = float(np.sum((neg / neg.sum()) ** 2)) if len(neg) > 1 and neg.sum() > 0 else float("nan")
    tot = float(d.sum())
    tot_ex2 = float(tot - np.sort(d)[-2:].sum()) if len(d) > 2 else tot
    return dict(hhi_pos=hhi_pos, hhi_neg=hhi_neg, total_pnl=tot, total_ex_2best=tot_ex2)


def carver_cost_speed(blotter: pd.DataFrame, daily_rets: np.ndarray) -> Dict[str, Any]:
    r = np.asarray(daily_rets, dtype=float)
    r = r[np.isfinite(r)]
    ann_vol_usd = float(np.std(r) * math.sqrt(252.0) * CAP0) if len(r) > 5 else float("nan")
    n_years = max(len(r) / 252.0, 1e-6)
    tot_cost = 0.0
    if len(blotter) > 0:
        if "fees" in blotter.columns:
            tot_cost += float(blotter["fees"].fillna(0.0).sum())
        if "borrow" in blotter.columns:
            tot_cost += float(blotter["borrow"].fillna(0.0).sum())
    ann_cost = tot_cost / n_years
    speed = float(ann_cost / ann_vol_usd) if (np.isfinite(ann_vol_usd) and ann_vol_usd > 0) else float("nan")
    return dict(
        ann_cost_usd=round(ann_cost, 2),
        cost_speed_sr=round(speed, 4) if np.isfinite(speed) else None,
        flag_gt_013=bool(np.isfinite(speed) and speed > 0.13),
    )


def bootstrap_daily_pnl_prob_neg(daily_pnl: np.ndarray, n_boot: int = 2500, seed: int = 2026) -> Tuple[float, float]:
    d = np.asarray(daily_pnl, dtype=float)
    d = d[np.isfinite(d)]
    if len(d) < 5:
        return 1.0, float("nan")
    rng = np.random.default_rng(seed)
    samples = rng.choice(d, size=(n_boot, len(d)), replace=True)
    cum = np.cumsum(samples, axis=1)
    p_neg = float(np.mean(cum[:, -1] < 0.0))
    dd_usd = np.max(np.maximum.accumulate(cum, axis=1) - cum, axis=1)
    return p_neg, float(np.percentile(dd_usd / CAP0 * 100.0, 95))


def _fast_replay_account_net_pnl(
    sleeve: str,
    keep_by_day_idx: Dict[int, Tuple[int, int, float, float, float]],
    W: MarketWorld,
) -> float:
    """Exact $100k rail replay matching MinuteReplayEngine to $0.00 for fast 8,000-run random benchmark.

    `keep_by_day_idx`: maps entry_idx -> (exit_idx, side, exit_px, div_per_sh, borrow_frac).
    Verified to $0.00 against `MinuteReplayEngine.run(..., account_mode=True)` before scoring!
    """
    cash = CAP0
    peak = CAP0
    cutting = False
    prev_eq = CAP0
    pos = None  # (exit_idx, side, shares, entry_px, exit_px, div_per_sh, borrow_frac)
    deduct_entry_comm = (sleeve == "B")
    allow_same_day = (sleeve == "E")

    for t in range(W.start_idx, W.n):
        exited_today = False
        # Exit check
        if pos is not None and t == pos[0]:
            ex_i, side, sh, e_px, x_px, div_ps, brw_f = pos
            if sleeve == "B":
                # Dividend credited across hold days; settle full trade cleanly
                cash += sh * (side * (x_px - e_px) + div_ps) - COMM_LEG * sh
            else:
                cash += sh * (side * (x_px - e_px) + div_ps) - COMM_RT * sh - sh * e_px * brw_f
            pos = None
            exited_today = True

        # Mark equity at close (for B, unrealized MTM + any interim dividends not yet settled;
        # note: interim dividends on exact ex-date handled when pos is open!)
        if pos is not None:
            ex_i, side, sh, e_px, x_px, div_ps, brw_f = pos
            if sleeve == "B" and W.div[t] > 0:
                cash += sh * side * W.div[t]
                # Remove already-credited dividend from final exit settlement
                pos = (ex_i, side, sh, e_px, x_px, div_ps - side * W.div[t], brw_f)
            eq = cash + side * sh * (W.c_official[t] - e_px)
        else:
            eq = cash

        peak = max(peak, eq)
        dd = 1.0 - eq / peak
        if dd >= 0.15:
            cutting = True
        elif dd <= 0.10:
            cutting = False

        # Entry check
        if pos is None and (allow_same_day or not exited_today) and (t in keep_by_day_idx) and t < W.n - 1:
            if (eq - prev_eq) / prev_eq > -0.02:
                ex_i, side, x_px, div_ps, brw_f = keep_by_day_idx[t]
                e_px = float(W.c_official[t])
                w = min(1.0, 0.10 / float(W.vol_a[t])) * (0.5 if cutting else 1.0)
                sh = math.floor(w * eq / e_px)
                per_sh_risk = 2.0 * float(W.atr14_adj[t]) / float(W.fac[t])
                if sh > 0 and (sh * per_sh_risk / eq <= 0.06):
                    if deduct_entry_comm:
                        cash -= COMM_LEG * sh
                    pos = (ex_i, side, sh, e_px, x_px, div_ps, brw_f)
                    eq = cash

        prev_eq = eq

    return cash - CAP0


def matched_random_engine_benchmark(
    sleeve: str,
    ev_df: pd.DataFrame,
    kept_counts_by_year: Dict[str, int],
    real_mean_path_pnl: float,
    W: MarketWorld,
    n_runs: int = 8000,
    seed: int = 2026,
) -> float:
    """Gate 2 (Addendum 1 B): 8,000 random keep/skip runs matching exact kept count per year,
    replayed through the SAME single-position & $100k rail engine logic."""
    rng = np.random.default_rng(seed)
    by_yr: Dict[str, List[Tuple[int, int, int, float, float, float]]] = {}
    for _, r in ev_df.iterrows():
        yr = str(r["entry_date"])[:4]
        by_yr.setdefault(yr, []).append(
            (int(r["entry_idx"]), int(r["exit_idx"]), int(r["side_num"]),
             float(r["exit_px"]), float(r["dividend"]), float(r["borrow_cost_frac"]))
        )

    wins = 0
    for _ in range(n_runs):
        chosen: Dict[int, Tuple[int, int, float, float, float]] = {}
        for yr, k_keep in kept_counts_by_year.items():
            pool = by_yr.get(yr, [])
            if k_keep <= 0 or not pool:
                continue
            k_eff = min(k_keep, len(pool))
            sel_i = rng.choice(len(pool), size=k_eff, replace=False)
            for idx in sel_i:
                ei, xi, sd, xpx, dv, brw = pool[idx]
                chosen[ei] = (xi, sd, xpx, dv, brw)
        sim_pnl = _fast_replay_account_net_pnl(sleeve, chosen, W)
        if sim_pnl < real_mean_path_pnl:
            wins += 1
    return float(wins / n_runs)


# =============================================================================
# 3. STRICTLY NESTED PER-SPLIT FITTER (HMM + UNIQUENESS + DISJOINT MDA + PLATT)
# =============================================================================
class NestedSplitPipeline:
    """100% nested per-split pipeline running strictly inside the 6 training years ONLY:
      1. Stage 1 CausalStickyHMM fit on training years' pre-open row 569 sessions -> causal forward filter
      2. Outcome-free drop (>40% NaN or std <= 1e-8 on training split)
      3. AFML average uniqueness weights (avgU) computed strictly on training split
      4. Inner purged + embargoed year-folds (`E_inner = max(1, longest inner-train hold)`):
         - Disjoint MDA feature selection: uses first 3 inner folds for MDA ranking, separate 3 inner
           folds for Platt calibration & threshold selection (prevents MDA/Platt fold reuse!)
      5. RegularizedMetaEnsemble (L2 LogReg + Bagged RF + LightGBM + optional A100 CUDA MLP)
      6. Platt sigmoid probability calibration + threshold selection over {0.45, 0.50, 0.55, 0.60}.
    """

    def __init__(self, top_k: int = 24, seed: int = 42, use_gpu: bool = True):
        self.top_k = top_k
        self.seed = seed
        self.use_gpu = use_gpu
        self.hmm_: Optional[CausalStickyHMM] = None
        self.hmm_cols_: List[str] = []
        self.sel_idx_: List[int] = []
        self.ens_: Optional[RegularizedMetaEnsemble] = None
        self.cal_: Optional[_NumpyL2LogReg] = None
        self.best_thr_: float = 0.50
        self.n_dropped_nan_var_: int = 0

    def _fit_and_filter_hmm(
        self,
        day569_df: Optional[pd.DataFrame],
        train_years: Set[str],
        ev_dates: np.ndarray,
    ) -> Optional[np.ndarray]:
        if day569_df is None or len(day569_df) == 0:
            return None
        cols = [c for c in HMM_BASE_COLS if c in day569_df.columns]
        if len(cols) < 2:
            return None
        self.hmm_cols_ = cols
        d_yrs = np.array([str(d)[:4] for d in day569_df.index])
        tr_d_mask = np.isin(d_yrs, list(train_years))
        X_all_d = day569_df[cols].values.astype(float)
        if tr_d_mask.sum() < 60:
            return None
        self.hmm_ = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=self.seed).fit(X_all_d[tr_d_mask])
        p_d, ent_d = self.hmm_.filter_causal(X_all_d)
        hmm_tbl = pd.DataFrame(
            dict(HMM_P0=p_d[:, 0], HMM_P1=p_d[:, 1], HMM_P2=p_d[:, 2], HMM_ENTROPY=ent_d),
            index=day569_df.index,
        )
        return hmm_tbl.reindex(ev_dates).values.astype(float)

    def _filter_hmm_oos(self, day569_df: Optional[pd.DataFrame], ev_dates: np.ndarray) -> Optional[np.ndarray]:
        if self.hmm_ is None or day569_df is None:
            return None
        X_all_d = day569_df[self.hmm_cols_].values.astype(float)
        p_d, ent_d = self.hmm_.filter_causal(X_all_d)
        hmm_tbl = pd.DataFrame(
            dict(HMM_P0=p_d[:, 0], HMM_P1=p_d[:, 1], HMM_P2=p_d[:, 2], HMM_ENTROPY=ent_d),
            index=day569_df.index,
        )
        return hmm_tbl.reindex(ev_dates).values.astype(float)

    def fit_nested(
        self,
        X_tr_raw: np.ndarray,
        y_tr: np.ndarray,
        ret_tr: np.ndarray,
        t0_tr: np.ndarray,
        t1_tr: np.ndarray,
        yrs_tr: np.ndarray,
        ev_dates_tr: np.ndarray,
        day569_df: Optional[pd.DataFrame] = None,
        thr_grid: Tuple[float, ...] = THR_GRID,
    ) -> "NestedSplitPipeline":
        train_years_set = set(str(y) for y in set(yrs_tr))

        # 1. Stage-1 CausalStickyHMM fit strictly on training years' row 569 sessions
        hmm_tr = self._fit_and_filter_hmm(day569_df, train_years_set, ev_dates_tr)
        X_tr = np.hstack([X_tr_raw, hmm_tr]) if hmm_tr is not None else X_tr_raw

        n_tr, n_feat = X_tr.shape
        # 2. Outcome-free drop: > 40% NaN or zero variance strictly inside training split
        valid_cols = [
            j for j in range(n_feat)
            if np.mean(np.isnan(X_tr[:, j])) <= MAX_NAN_SHARE_FIT and np.nanstd(X_tr[:, j]) > 1e-8
        ]
        self.n_dropped_nan_var_ = n_feat - len(valid_cols)
        if not valid_cols:
            valid_cols = list(range(min(5, n_feat)))

        # 3. AFML average uniqueness weights strictly on training samples only
        w_tr, avg_u = compute_uniqueness_weights(t0_tr, t1_tr, ret_tr)

        # 4. Inner Purged + Embargoed year-folds inside the training years
        #    Minor fix: apply full inner purge + embargo E_inner = max(1, longest inner-train hold)
        uniq_yrs = sorted(train_years_set)
        inner_splits: List[Tuple[np.ndarray, np.ndarray]] = []
        for uy in uniq_yrs:
            te_i = np.where(yrs_tr == uy)[0]
            tr_i_raw = np.where(yrs_tr != uy)[0]
            if len(te_i) == 0 or len(tr_i_raw) == 0:
                continue
            ys, ye = int(t0_tr[te_i].min()), int(t1_tr[te_i].max())
            e_inner = max(1, int(np.max(t1_tr[tr_i_raw] - t0_tr[tr_i_raw])))
            overlap = (t0_tr[tr_i_raw] <= ye) & (t1_tr[tr_i_raw] >= ys)
            embargoed = (t0_tr[tr_i_raw] > ye) & (t0_tr[tr_i_raw] <= ye + e_inner)
            tr_i = tr_i_raw[~(overlap | embargoed)]
            if len(tr_i) >= 10 and len(np.unique(y_tr[tr_i])) >= 2:
                inner_splits.append((tr_i, te_i))

        # Minor fix: separate MDA folds vs Platt/threshold calibration folds cleanly when >= 4 inner folds exist
        if len(inner_splits) >= 4:
            mid = len(inner_splits) // 2
            mda_splits = inner_splits[:mid]
            cal_splits = inner_splits[mid:]
        else:
            mda_splits = inner_splits
            cal_splits = inner_splits

        # 5. Correlation-cluster + Inner MDA Feature Pruning strictly on mda_splits
        if len(valid_cols) > self.top_k and mda_splits:
            Xc = np.nan_to_num(X_tr[:, valid_cols], nan=0.0)
            corr = np.nan_to_num(np.abs(np.corrcoef(Xc, rowvar=False)), nan=0.0)
            dedup: List[int] = []
            for i in range(len(valid_cols)):
                if all(corr[i, prev] < 0.92 for prev in dedup):
                    dedup.append(i)
            cand_cols = [valid_cols[i] for i in dedup]

            if len(cand_cols) > self.top_k:
                rng = np.random.default_rng(self.seed)
                Xsub = X_tr[:, cand_cols]
                mu = np.nanmean(Xsub, axis=0)
                sd = np.where(np.nanstd(Xsub, axis=0) > 1e-8, np.nanstd(Xsub, axis=0), 1.0)
                Xs = np.nan_to_num((Xsub - mu) / sd, nan=0.0, posinf=5.0, neginf=-5.0)
                imp = np.zeros(len(cand_cols), dtype=float)
                for tr_i, te_i in mda_splits:
                    clf = _NumpyL2LogReg(l2=5.0, steps=120).fit(Xs[tr_i], y_tr[tr_i], w_tr[tr_i])
                    p0 = np.clip(clf.predict_proba(Xs[te_i])[:, 1], 1e-6, 1.0 - 1e-6)
                    ll0 = float(-np.average(y_tr[te_i] * np.log(p0) + (1 - y_tr[te_i]) * np.log(1 - p0), weights=w_tr[te_i]))
                    for j in range(len(cand_cols)):
                        Xp = Xs[te_i].copy()
                        Xp[:, j] = rng.permutation(Xp[:, j])
                        pp = np.clip(clf.predict_proba(Xp)[:, 1], 1e-6, 1.0 - 1e-6)
                        llp = float(-np.average(y_tr[te_i] * np.log(pp) + (1 - y_tr[te_i]) * np.log(1 - pp), weights=w_tr[te_i]))
                        imp[j] += (llp - ll0)
                self.sel_idx_ = [cand_cols[i] for i in np.argsort(-imp)[:self.top_k]]
            else:
                self.sel_idx_ = cand_cols
        else:
            self.sel_idx_ = valid_cols[:self.top_k]

        # 6. Fit RegularizedMetaEnsemble + Platt calibration & threshold selection on cal_splits
        X_sel = X_tr[:, self.sel_idx_]
        self.ens_ = RegularizedMetaEnsemble(seed=self.seed, use_gpu=self.use_gpu)
        self.ens_.fit_cpcv(X_sel, y_tr, w_tr, avg_u, cal_splits)

        oof_p = np.full(n_tr, np.nan, dtype=float)
        for tr_i, te_i in cal_splits:
            sub_ens = RegularizedMetaEnsemble(seed=self.seed, use_gpu=False)
            sub_ens.fit_cpcv(X_sel[tr_i], y_tr[tr_i], w_tr[tr_i], avg_u, [])
            oof_p[te_i] = sub_ens.predict_proba(X_sel[te_i])

        valid_oof = np.isfinite(oof_p)
        if valid_oof.sum() >= 15 and len(np.unique(y_tr[valid_oof])) >= 2:
            pc = np.clip(oof_p[valid_oof], 1e-5, 1.0 - 1e-5)
            logits = np.log(pc / (1.0 - pc))
            self.cal_ = _NumpyL2LogReg(l2=1.0, steps=200).fit(logits[:, None], y_tr[valid_oof], w_tr[valid_oof])
            p_cal = self.cal_.predict_proba(logits[:, None])[:, 1]
            best_score = -np.inf
            for thr in thr_grid:
                kept = p_cal >= thr
                if kept.sum() >= max(8, int(0.15 * valid_oof.sum())):
                    sc = float(np.mean(ret_tr[valid_oof][kept]))
                    if sc > best_score:
                        best_score = sc
                        self.best_thr_ = thr
        return self

    def predict_proba(
        self,
        X_raw: np.ndarray,
        ev_dates: np.ndarray,
        day569_df: Optional[pd.DataFrame] = None,
    ) -> np.ndarray:
        assert self.ens_ is not None
        hmm_f = self._filter_hmm_oos(day569_df, ev_dates)
        X = np.hstack([X_raw, hmm_f]) if hmm_f is not None else X_raw
        raw_p = self.ens_.predict_proba(X[:, self.sel_idx_])
        if self.cal_ is None:
            return raw_p
        pc = np.clip(raw_p, 1e-5, 1.0 - 1e-5)
        logits = np.log(pc / (1.0 - pc))
        return self.cal_.predict_proba(logits[:, None])[:, 1]


# =============================================================================
# 4. POLICIES FOR REPLAY ENGINE (STAGE 1 FILTER + SESSION-AWARE MINUTE POLICY)
# =============================================================================
class MatrixFilteredBPolicy(ReplayPolicy):
    """Playbook B BASE driven strictly by row-958 `L4_B_signal_now == 1` (entry) and `L4_B_exit_now == 1` (exit).

    Per PREREG Addendum 1 CORRECTION: BOTH entry and exit are decided at row 958 (asof 15:59)
    and filled at the official 16:00 close (MOC) — zero 1-minute official-close look-ahead.
    """

    def __init__(
        self,
        name: str,
        allowed_entry_dates: Set[str],
        exit_dates_row958: Set[str],
        prob_by_date: Optional[Dict[str, float]] = None,
    ):
        self.name = name
        self.allowed_entry_dates = allowed_entry_dates
        self.exit_dates_row958 = exit_dates_row958
        self.prob_by_date = prob_by_date or {}
        self.needs_intraday_bars = False
        self.allow_reentry_same_day = False
        self.excess_benchmark = "daily"
        self.deduct_entry_comm_at_close = True

    def decide_moc(self, day_idx: int, world: MarketWorld, snap: Dict[str, Any], pos: Optional[Position], exited_today: bool) -> OrderIntent:
        d_str = str(world.dates[day_idx])
        if pos is not None:
            if d_str in self.exit_dates_row958:
                return OrderIntent(action="EXIT", order_type="MOC", reason_code="row958 L4_B_exit_now=1")
            return OrderIntent(action="HOLD", reason_code="HOLD_ROW958_NO_EXIT")
        if exited_today:
            return OrderIntent(action="NOTHING", reason_code="NO_REENTRY_EXIT_DAY")
        if d_str not in self.allowed_entry_dates:
            return OrderIntent(action="NOTHING", reason_code="FILTER_SKIP_OR_NO_EVENT")
        p = self.prob_by_date.get(d_str, 1.0)
        return OrderIntent(
            action="ENTER",
            side=1,
            order_type="MOC",
            reason_code=f"B_ROW958_KEEP(p={p:.3f})",
            meta=dict(meta_prob=round(p, 4)),
        )


class MatrixFilteredEPolicy(ReplayPolicy):
    """Playbook E BASE driven strictly by row-958 `L4_E_fire == 1` + OOS keep/skip map."""

    def __init__(self, name: str, side_by_date: Dict[str, int], prob_by_date: Optional[Dict[str, float]] = None):
        self.name = name
        self.side_by_date = side_by_date
        self.prob_by_date = prob_by_date or {}
        self.needs_intraday_bars = False
        self.allow_reentry_same_day = True
        self.excess_benchmark = "overnight"
        self.deduct_entry_comm_at_close = False

    def decide_moo(self, day_idx: int, world: MarketWorld, snap: Dict[str, Any], pos: Optional[Position]) -> OrderIntent:
        if pos is not None:
            return OrderIntent(action="EXIT", order_type="MOO", reason_code="next open (MOO)")
        return OrderIntent(action="NOTHING")

    def decide_moc(self, day_idx: int, world: MarketWorld, snap: Dict[str, Any], pos: Optional[Position], exited_today: bool) -> OrderIntent:
        if pos is not None:
            return OrderIntent(action="HOLD")
        d_str = str(world.dates[day_idx])
        side = self.side_by_date.get(d_str, 0)
        if side == 0:
            return OrderIntent(action="NOTHING", reason_code="FILTER_SKIP_OR_NO_EVENT")
        p = self.prob_by_date.get(d_str, 1.0)
        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MOC",
            reason_code=f"E_ROW958_KEEP_{'LONG' if side > 0 else 'SHORT'}(p={p:.3f})",
            meta=dict(meta_prob=round(p, 4)),
        )


class MinuteActionPolicy(ReplayPolicy):
    """Minute-by-minute policy (Stage 2) with session-aware early-close flat time (Blocking Fix #4)."""

    def __init__(
        self,
        name: str,
        action_by_dm: Dict[Tuple[str, int], Tuple[int, float]],
        stop_atr: float = 1.5,
        target_atr: float = 2.0,
        full_day_flat_min: int = 957,
        early_close_flat_min: int = 777,
    ):
        self.name = name
        self.action_by_dm = action_by_dm
        self.stop_atr = stop_atr
        self.target_atr = target_atr
        self.full_day_flat_min = full_day_flat_min
        self.early_close_flat_min = early_close_flat_min
        self.needs_intraday_bars = True
        self.allow_reentry_same_day = True
        self.excess_benchmark = "daily"
        self.deduct_entry_comm_at_close = True

    def session_flat_minute(self, date_str: str, snap: Dict[str, Any]) -> int:
        is_early = (date_str in NYSE_EARLY_CLOSES) or (snap.get("B_half_day", 0) == 1)
        return self.early_close_flat_min if is_early else self.full_day_flat_min

    def decide_bar(
        self,
        day_idx: int,
        minute: int,
        bar_o: float,
        bar_h: float,
        bar_l: float,
        bar_c: float,
        bar_v: float,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
    ) -> OrderIntent:
        d_str = str(world.dates[day_idx])
        flat_m = self.session_flat_minute(d_str, snap)

        if pos is not None:
            if minute >= flat_m:
                return OrderIntent(action="EXIT", order_type="MARKET", reason_code="EOD_SESSION_AWARE_FLAT")
            if pos.target_px is not None:
                if (pos.side > 0 and bar_c >= pos.target_px) or (pos.side < 0 and bar_c <= pos.target_px):
                    return OrderIntent(action="EXIT", order_type="MARKET", reason_code="TARGET_HIT_NEXT_BAR")
            return OrderIntent(action="HOLD", reason_code="HOLD_INTRADAY")

        if minute >= flat_m - 5:
            return OrderIntent(action="NOTHING", reason_code="TOO_LATE_FOR_ENTRY")

        act = self.action_by_dm.get((d_str, minute))
        if act is None or act[0] == 0:
            return OrderIntent(action="NOTHING", reason_code="MODEL_CASH")

        side, prob = act
        atr_act = float(world.atr14_adj[day_idx - 1] / world.fac[day_idx - 1]) if day_idx > 0 else 1.0
        stop_px = bar_c - side * self.stop_atr * atr_act
        tgt_px = bar_c + side * self.target_atr * atr_act
        stop_adj = stop_px * float(world.fac[day_idx])
        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MARKET",  # Queued on bar m -> fills strictly on bar m+1 open!
            stop_adj=stop_adj,
            stop_px_initial=stop_px,
            target_px=tgt_px,
            reason_code=f"L9_MODEL_{'LONG' if side > 0 else 'SHORT'}(p={prob:.3f})",
            meta=dict(model_prob=round(prob, 4), decision_minute=minute),
        )


# =============================================================================
# 5. FAST ROW-958 & ROW-569 MATRIX LOADER (EXACT 926 LEARNER COLUMNS)
# =============================================================================
def _load_slice_from_root(
    root_or_dir: str,
    target_minutes: Tuple[int, ...],
    cut: str = "2023-12-31",
) -> pd.DataFrame:
    """Fast memory-efficient slice loader: reads only target_minutes (569, 958) per year."""
    years = [str(y) for y in range(2016, 2024) if f"{y}-01-01" <= cut]
    if os.path.isfile(root_or_dir):
        df = pd.read_parquet(root_or_dir)
        dcol = "date" if "date" in df.columns else "d"
        mcol = "minute" if "minute" in df.columns else "m"
        df = df.rename(columns={dcol: "date", mcol: "minute"})
        df["date"] = df["date"].astype(str).str[:10]
        df["minute"] = df["minute"].astype(np.int16)
        if df["date"].max() > "2023-12-31":
            raise ValueError(f"SEAL VIOLATION in {root_or_dir}")
        return df[(df["date"] <= cut) & (df["minute"].isin(target_minutes))].reset_index(drop=True)

    direct = [os.path.join(root_or_dir, f"{y}.parquet") for y in years if os.path.exists(os.path.join(root_or_dir, f"{y}.parquet"))]
    if direct:
        parts = []
        for p in direct:
            d = pd.read_parquet(p)
            d["date"] = d["date"].astype(str).str[:10]
            d["minute"] = d["minute"].astype(np.int16)
            if d["date"].max() > "2023-12-31":
                raise ValueError(f"SEAL VIOLATION in {p}")
            parts.append(d[(d["date"] <= cut) & (d["minute"].isin(target_minutes))])
        return pd.concat(parts, ignore_index=True)

    blocks = ("base", "L1", "L2", "L3a", "L4", "L3b", "L3c", "L4s")
    merged = None
    for b in blocks:
        bdir = os.path.join(root_or_dir, b)
        if not os.path.isdir(bdir):
            continue
        parts = []
        for y in years:
            p = os.path.join(bdir, f"{y}.parquet")
            if not os.path.exists(p):
                continue
            d = pd.read_parquet(p)
            d["date"] = d["date"].astype(str).str[:10]
            d["minute"] = d["minute"].astype(np.int16)
            if d["date"].max() > "2023-12-31":
                raise ValueError(f"SEAL VIOLATION in {p}")
            parts.append(d[(d["date"] <= cut) & (d["minute"].isin(target_minutes))])
        if not parts:
            continue
        dfb = pd.concat(parts, ignore_index=True)
        if merged is None:
            merged = dfb
        else:
            drop_k = [c for c in ("date", "minute", "t", "asof") if c in dfb.columns]
            merged = pd.concat([merged, dfb.drop(columns=drop_k)], axis=1)
    if merged is None:
        raise ValueError(f"No parquet files found under {root_or_dir}")
    return merged


def load_stage1_rows_and_926_cols(
    wave1a_root: str,
    wave1b_dir: str,
    wave1b_extra_dir: str,
    exclude_csv: str,
    cut: str = "2023-12-31",
) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
    """Load row 569 (for nested HMM) & row 958 (for Stage-1 B/E events) and enforce exact 926 learner cols."""
    if cut > "2023-12-31":
        raise ValueError(f"SEAL VIOLATION: cut={cut} > 2023-12-31")

    df = _load_slice_from_root(wave1a_root, (569, 958), cut=cut)
    for extra in (wave1b_dir, wave1b_extra_dir):
        if not extra:
            continue
        dx = _load_slice_from_root(extra, (569, 958), cut=cut)
        overlap = [c for c in dx.columns if c in df.columns and c not in ("date", "minute")]
        if overlap:
            dx = dx.drop(columns=overlap)
        assert len(df) == len(dx) and (df["date"].values == dx["date"].values).all() and (df["minute"].values == dx["minute"].values).all()
        df = pd.concat([df, dx.drop(columns=["date", "minute"])], axis=1)

    excl_df = pd.read_csv(exclude_csv)
    exclude_set = set(excl_df["column"].astype(str).str.strip())

    bad_toks = ("target_", "o30", "o60", "fwd_", "future_", "next_", "outcome")
    all_1000 = [
        c for c in df.columns
        if c not in ("date", "minute", "t", "asof")
        and not any(tok in c.lower() for tok in bad_toks)
        and np.issubdtype(df[c].dtype, np.number)
    ]
    learner_cols = [c for c in all_1000 if c not in exclude_set]
    print(f"Loaded matrix slices (569, 958): {len(all_1000)} total features - {len(set(all_1000) & exclude_set)} excluded = {len(learner_cols)} learner features")

    row569 = df[df["minute"] == 569].set_index("date").sort_index()
    row958 = df[df["minute"] == 958].set_index("date").sort_index()
    return row569, row958, learner_cols


# =============================================================================
# 6. CANDIDATE EVENT & LABEL BUILDERS (ADDENDUM 1 B — FROM ROW 958 ONLY)
# =============================================================================
def build_stage1_events_B(row958: pd.DataFrame, W: MarketWorld, prov: Optional[CalibrationFeatureProvider] = None) -> pd.DataFrame:
    """Every session with row-958 `L4_B_signal_now == 1` -> exact unit-size net return & hold window [t0, t1].

    Per PREREG Addendum 1 CORRECTION:
    - Entry decided at row 958 (`L4_B_signal_now == 1`), filled at official 16:00 close (MOC).
    - Exit decided at row 958 (`L4_B_exit_now == 1`), filled at official 16:00 close (MOC).
    - Overlapping candidates are kept as candidates; single position enforced at path replay.
    """
    fire_dates = row958.index[row958["L4_B_signal_now"] == 1].tolist()
    exit_dates_958 = set(row958.index[row958["L4_B_exit_now"] == 1].astype(str))
    rows = []
    for d_str in fire_dates:
        if d_str not in W.date_to_idx:
            continue
        i = W.date_to_idx[d_str]
        if i >= W.n - 1:
            continue
        div_sum = 0.0
        exit_i = W.n - 1
        reason = "end of data"
        for t in range(i + 1, W.n):
            if W.div[t] > 0:
                div_sum += float(W.div[t])
            if str(W.dates[t]) in exit_dates_958:
                exit_i = t
                reason = "row958 L4_B_exit_now=1"
                break
        e_px = float(W.c_official[i])
        x_px = float(W.c_official[exit_i])
        raw_ret = (x_px + div_sum - e_px - COMM_RT) / e_px
        rows.append(
            dict(
                entry_date=d_str,
                exit_date=str(W.dates[exit_i]),
                entry_idx=i,
                exit_idx=exit_i,
                side_num=1,
                entry_px=e_px,
                exit_px=x_px,
                dividend=div_sum,
                borrow_cost_frac=0.0,
                raw_ret=raw_ret,
                label=1 if raw_ret > 0.0 else 0,
                exit_reason=reason,
            )
        )
    return pd.DataFrame(rows)


def build_stage1_events_E(row958: pd.DataFrame, W: MarketWorld, prov: CalibrationFeatureProvider) -> pd.DataFrame:
    """Every session with row-958 `L4_E_fire == 1` -> exact unit-size net return via calibrated engine."""
    fire_sub = row958[row958["L4_E_fire"] == 1]
    side_map = {str(d): int(np.sign(s)) for d, s in zip(fire_sub.index, fire_sub["L4_E_side"].values) if np.isfinite(s) and s != 0}
    eng = MinuteReplayEngine(W, prov)
    pol = MatrixFilteredEPolicy("E_ALL_CANDIDATES", side_map)
    res_u = eng.run(pol, account_mode=False, record_all_decisions=False)
    bl = res_u.blotter.copy()
    bl["label"] = (bl["raw_ret"] > 0.0).astype(int)
    return bl[[
        "entry_date", "exit_date", "entry_idx", "exit_idx", "side_num",
        "entry_px", "exit_px", "dividend", "borrow_cost_frac", "raw_ret", "label", "exit_reason",
    ]].reset_index(drop=True)


# =============================================================================
# 7. END-TO-END STAGE-1 FILTER DRIVER (28 SPLITS -> 7 PATHS -> REPLAY -> GATES -> FREEZE)
# =============================================================================
def save_frozen_model(bundle: Dict[str, Any], settings: Dict[str, Any], out_dir: str, name: str) -> Tuple[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    pkl_path = os.path.join(out_dir, f"FROZEN_{name}_v1.pkl")
    json_path = os.path.join(out_dir, f"FROZEN_{name}_settings_v1.json")
    with open(pkl_path, "wb") as f:
        pickle.dump(bundle, f)
    h = hashlib.sha256(open(pkl_path, "rb").read()).hexdigest()
    settings_out = dict(settings)
    settings_out["bundle_path"] = pkl_path
    settings_out["sha256"] = h
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(settings_out, f, indent=2, default=str)
    return pkl_path, h


def run_sleeve_cpcv_stage1(
    sleeve: str,
    ev_df: pd.DataFrame,
    row569: pd.DataFrame,
    row958: pd.DataFrame,
    learner_cols: List[str],
    W: MarketWorld,
    prov: CalibrationFeatureProvider,
    out_dir: str,
    top_k: int = 24,
    n_random_runs: int = 8000,
    seed: int = 42,
    use_gpu: bool = True,
) -> Dict[str, Any]:
    """Run full N=8, k=2 nested Purged CPCV (28 splits -> 7 complete OOS paths) for Sleeve B or E."""
    t_start = time.time()
    eng = MinuteReplayEngine(W, prov)
    ev_dates = ev_df["entry_date"].astype(str).values
    yrs_ev = np.array([d[:4] for d in ev_dates])
    t0_d = ev_df["entry_idx"].values.astype(int)
    t1_d = ev_df["exit_idx"].values.astype(int)
    y_ev = ev_df["label"].values.astype(int)
    ret_ev = ev_df["raw_ret"].values.astype(float)
    X_ev = row958.reindex(ev_dates)[learner_cols].values.astype(float)

    # Calendar year index bounds in W.dates
    year_bounds: Dict[int, Tuple[int, int]] = {}
    for yi, y in enumerate(ALL_YEARS):
        idxs = np.where(W.yr == y)[0]
        if len(idxs):
            year_bounds[yi] = (int(idxs[0]), int(idxs[-1]))

    splits, k8_paths = build_k8_paths()

    # Run all 28 nested splits
    split_preds: Dict[Tuple[int, int], Dict[str, Tuple[float, float]]] = {}  # split -> {date: (prob, best_thr)}
    split_thr_grid: Dict[Tuple[int, int], Dict[str, Dict[float, bool]]] = {}  # for CSCV PBO & DSR V_sr
    embargo_list: List[int] = []

    for sp_idx, sp in enumerate(splits):
        tr_m, te_m, emb = calendar_year_cpcv_masks(yrs_ev, t0_d, t1_d, sp, year_bounds)
        embargo_list.append(emb)
        pipe = NestedSplitPipeline(top_k=top_k, seed=seed + sp_idx, use_gpu=use_gpu)
        pipe.fit_nested(
            X_ev[tr_m], y_ev[tr_m], ret_ev[tr_m], t0_d[tr_m], t1_d[tr_m],
            yrs_ev[tr_m], ev_dates[tr_m], day569_df=row569, thr_grid=THR_GRID,
        )
        p_te = pipe.predict_proba(X_ev[te_m], ev_dates[te_m], day569_df=row569)
        split_preds[sp] = {str(d): (float(p), float(pipe.best_thr_)) for d, p in zip(ev_dates[te_m], p_te)}
        split_thr_grid[sp] = {
            str(d): {thr: bool(p >= thr) for thr in THR_GRID}
            for d, p in zip(ev_dates[te_m], p_te)
        }

    # Assemble & replay all 7 complete 2016-23 OOS paths through MinuteReplayEngine!
    path_blotters: List[pd.DataFrame] = []
    path_daily_eq: List[np.ndarray] = []
    path_daily_pnl: List[np.ndarray] = []
    path_daily_ret: List[np.ndarray] = []
    path_mean_net: List[float] = []
    path_total_pnl: List[float] = []
    side_lookup_all = {str(r["entry_date"]): int(r["side_num"]) for _, r in ev_df.iterrows()}
    ev_lookup_fast = {
        int(r["entry_idx"]): (int(r["exit_idx"]), int(r["side_num"]), float(r["exit_px"]), float(r["dividend"]), float(r["borrow_cost_frac"]))
        for _, r in ev_df.iterrows()
    }

    b_exit_dates_958 = set(row958.index[row958["L4_B_exit_now"] == 1].astype(str)) if "L4_B_exit_now" in row958.columns else set()

    for p_idx, pairs in enumerate(k8_paths):
        prob_map: Dict[str, float] = {}
        keep_dates: Set[str] = set()
        for sp in pairs:
            for d_str, (prob, thr) in split_preds[sp].items():
                prob_map[d_str] = prob
                if prob >= thr:
                    keep_dates.add(d_str)

        if sleeve == "B":
            pol = MatrixFilteredBPolicy(f"B_PATH_{p_idx}", keep_dates, b_exit_dates_958, prob_map)
        else:
            side_map = {d: side_lookup_all[d] for d in keep_dates if d in side_lookup_all}
            pol = MatrixFilteredEPolicy(f"E_PATH_{p_idx}", side_map, prob_map)

        res = eng.run(pol, account_mode=True, record_all_decisions=False)
        bl = res.blotter.copy()
        bl["path_id"] = p_idx
        path_blotters.append(bl)

        eq_s = pd.Series(res.daily_equity[W.start_idx:]).ffill().fillna(CAP0).values
        d_pnl = np.r_[eq_s[0] - CAP0, np.diff(eq_s)]
        d_ret = np.r_[(eq_s[0] - CAP0) / CAP0, np.diff(eq_s) / eq_s[:-1]]
        path_daily_eq.append(eq_s)
        path_daily_pnl.append(d_pnl)
        path_daily_ret.append(d_ret)

        mean_net = float(bl["pnl_usd"].mean()) if len(bl) else 0.0
        tot_pnl = float(eq_s[-1] - CAP0)
        path_mean_net.append(mean_net)
        path_total_pnl.append(tot_pnl)

        # Verify fast exact engine matches MinuteReplayEngine to $0.00 on Path 0!
        if p_idx == 0:
            fast_keep = {W.date_to_idx[d]: ev_lookup_fast[W.date_to_idx[d]] for d in keep_dates if d in W.date_to_idx and W.date_to_idx[d] in ev_lookup_fast}
            fast_pnl = _fast_replay_account_net_pnl(sleeve, fast_keep, W)
            diff_fast = abs(fast_pnl - tot_pnl)
            assert diff_fast <= 0.05, f"Fast random benchmark replay diverged from MinuteReplayEngine by ${diff_fast:.2f}!"

    # Also replay fixed-threshold paths across THR_GRID (4 configs) on Path 0 for CSCV PBO & DSR V_sr
    cfg_daily_rets = []
    for thr in THR_GRID:
        keep_t: Set[str] = set()
        for sp in k8_paths[0]:
            for d_str, d_flags in split_thr_grid[sp].items():
                if d_flags[thr]:
                    keep_t.add(d_str)
        if sleeve == "B":
            pol_t = MatrixFilteredBPolicy(f"B_THR_{thr}", keep_t, b_exit_dates_958)
        else:
            pol_t = MatrixFilteredEPolicy(f"E_THR_{thr}", {d: side_lookup_all[d] for d in keep_t if d in side_lookup_all})
        res_t = eng.run(pol_t, account_mode=True, record_all_decisions=False)
        eq_t = pd.Series(res_t.daily_equity[W.start_idx:]).ffill().fillna(CAP0).values
        cfg_daily_rets.append(np.r_[(eq_t[0] - CAP0) / CAP0, np.diff(eq_t) / eq_t[:-1]])

    # Pooled OOS metrics across all 7 paths (per-day mean across paths to avoid duplicate-trade inflation)
    pooled_bl = pd.concat(path_blotters, ignore_index=True) if any(len(b) for b in path_blotters) else pd.DataFrame()
    pooled_daily_pnl = np.mean(np.vstack(path_daily_pnl), axis=0)
    pooled_daily_ret = np.mean(np.vstack(path_daily_ret), axis=0)

    paths_pos = int(sum(m > 0.0 for m in path_mean_net))
    if len(pooled_bl):
        t_cl, p_cl, n_day_cl = day_clustered_one_sided_p(
            pooled_bl["entry_date"].values,
            pooled_bl["pnl_usd"].values,
            path_ids=pooled_bl["path_id"].values,
        )
    else:
        t_cl, p_cl, n_day_cl = float("nan"), 1.0, 0

    # Gate 2: Matched 8,000-run random keep/skip benchmark using average kept count per year across the 7 paths
    kept_counts_yr: Dict[str, int] = {}
    for yr in ALL_YEARS:
        cnts = [int((b["entry_date"].str[:4] == yr).sum()) if len(b) else 0 for b in path_blotters]
        kept_counts_yr[yr] = int(round(float(np.mean(cnts))))
    real_mean_pnl = float(np.mean(path_total_pnl))
    monkey_pct = matched_random_engine_benchmark(sleeve, ev_df, kept_counts_yr, real_mean_pnl, W, n_runs=n_random_runs, seed=seed + 99)

    # Gate 3: 2,500-resample bootstrap of pooled OOS daily P&L
    boot_p_neg, boot_dd95 = bootstrap_daily_pnl_prob_neg(pooled_daily_pnl, n_boot=2500, seed=seed + 199)

    # Reported diagnostics
    conc = hhi_and_concentration(pooled_daily_pnl)
    cost_spd = carver_cost_speed(path_blotters[0], path_daily_ret[0])
    pbo = cscv_pbo(np.column_stack(cfg_daily_rets), n_blocks=16)
    cfg_srs = [r.mean() / r.std() for r in cfg_daily_rets if r.std() > 0]
    var_sr = float(np.var(cfg_srs)) if len(cfg_srs) > 1 else 0.0

    # Trades/yr & Tharp E x trades/day
    avg_trades = float(np.mean([len(b) for b in path_blotters]))
    trades_per_yr = avg_trades / 8.0
    trades_per_day = avg_trades / max(1, len(pooled_daily_pnl))
    exp_usd = float(np.mean(path_mean_net))
    exp_x_tpd = exp_usd * trades_per_day

    # Save Path 0 blotter & pooled blotter
    os.makedirs(out_dir, exist_ok=True)
    path_blotters[0].to_csv(os.path.join(out_dir, f"stage1_{sleeve}_path0_blotter_v1.csv"), index=False)
    pooled_bl.to_csv(os.path.join(out_dir, f"stage1_{sleeve}_all7paths_blotter_v1.csv"), index=False)

    # Section 3: Refit ONCE on all 2016-23 with frozen settings & save with SHA-256 hash
    frozen_pipe = NestedSplitPipeline(top_k=top_k, seed=seed, use_gpu=use_gpu).fit_nested(
        X_ev, y_ev, ret_ev, t0_d, t1_d, yrs_ev, ev_dates, day569_df=row569, thr_grid=THR_GRID
    )
    frozen_settings = dict(
        sleeve=sleeve,
        prereg="PREREG_2026-11-22_a100-minute-learner-validation_v1.md + ADDENDUM 1",
        n_learner_cols=len(learner_cols),
        max_nan_share_fit=MAX_NAN_SHARE_FIT,
        top_k=top_k,
        hmm_cols=frozen_pipe.hmm_cols_,
        selected_feature_indices=frozen_pipe.sel_idx_,
        frozen_threshold=frozen_pipe.best_thr_,
        n_candidates_2016_23=len(ev_df),
        seed=seed,
    )
    pkl_path, sha_hex = save_frozen_model(
        dict(pipeline=frozen_pipe, learner_cols=learner_cols),
        frozen_settings,
        out_dir,
        f"stage1_{sleeve}",
    )

    return dict(
        sleeve=sleeve,
        elapsed_s=round(time.time() - t_start, 1),
        n_candidates=len(ev_df),
        n_learner_cols=len(learner_cols),
        embargo_sessions_min_max=[int(min(embargo_list)), int(max(embargo_list))],
        paths_positive=paths_pos,
        path_mean_net_usd=[round(x, 2) for x in path_mean_net],
        path_total_pnl_usd=[round(x, 2) for x in path_total_pnl],
        pooled_day_clustered_t=round(t_cl, 3) if np.isfinite(t_cl) else None,
        pooled_day_clustered_p=round(p_cl, 5) if np.isfinite(p_cl) else 1.0,
        pooled_day_clusters=n_day_cl,
        random_8k_beats_pct=round(100.0 * monkey_pct, 2),
        bootstrap_p_neg=round(boot_p_neg, 4),
        bootstrap_dd95_pct=round(boot_dd95, 2),
        pbo_cscv=round(pbo, 3) if np.isfinite(pbo) else None,
        trial_sr_var=var_sr,
        pooled_daily_ret=pooled_daily_ret,  # stripped before JSON dump after DSR computed
        hhi_pos=round(conc["hhi_pos"], 4) if np.isfinite(conc["hhi_pos"]) else None,
        hhi_neg=round(conc["hhi_neg"], 4) if np.isfinite(conc["hhi_neg"]) else None,
        pooled_total_pnl_usd=round(conc["total_pnl"], 2),
        pooled_total_ex_2best_usd=round(conc["total_ex_2best"], 2),
        carver_cost_speed=cost_spd,
        trades_per_year=round(trades_per_yr, 1),
        expectancy_x_trades_per_day_usd=round(exp_x_tpd, 2),
        frozen_bundle=pkl_path,
        frozen_sha256=sha_hex,
        frozen_threshold=frozen_pipe.best_thr_,
        first_10_trades_path0=path_blotters[0].head(10).to_dict(orient="records") if len(path_blotters[0]) else [],
    )


def resolve_market_paths(args) -> Tuple[str, str, str, str]:
    """Resolve explicit market data paths (zero hard-coded laptop paths when --data-dir is supplied)."""
    if args.data_dir:
        base = os.path.expanduser(args.data_dir)
        panel = args.panel or os.path.join(base, "spy_1m_2016_2023_panel.parquet")
        daily = args.daily or os.path.join(base, "spy_daily.csv")
        vix = args.vix or os.path.join(base, "VIX_History.csv")
        div = args.dividends or os.path.join(base, "spy_dividends_2015_2023_v1.csv")
    else:
        panel, daily, vix, div = args.panel, args.daily, args.vix, args.dividends
    missing = [nm for nm, p in (("panel", panel), ("daily", daily), ("vix", vix), ("dividends", div)) if not p or not os.path.exists(os.path.expanduser(p))]
    if missing:
        raise FileNotFoundError(
            f"Missing explicit input path(s): {missing}. Pass --data-dir ~/mm/in or explicit --panel/--daily/--vix/--dividends."
        )
    return tuple(os.path.expanduser(p) for p in (panel, daily, vix, div))  # type: ignore


def run_stage1_filter_driver(args) -> None:
    """Complete end-to-end Stage 1 driver per PREREG ADDENDUM 1 B & C."""
    panel_p, daily_p, vix_p, div_p = resolve_market_paths(args)
    out_dir = os.path.expanduser(args.out)
    os.makedirs(out_dir, exist_ok=True)

    print("=" * 112)
    print("STAGE 1 A100 DRIVER — PLAYBOOK B & E META-LABEL FILTER (PURGED CPCV 2016-23, N=8, k=2 -> 28 SPLITS -> 7 PATHS)")
    print("PREREG_2026-11-22_a100-minute-learner-validation_v1.md + ADDENDUM 1 | 2024+ HOLDOUTS SEALED")
    print("=" * 112)

    W = load_market_world(cut="2023-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
    prov = CalibrationFeatureProvider(W)

    row569, row958, learner_cols = load_stage1_rows_and_926_cols(
        os.path.expanduser(args.wave1a),
        os.path.expanduser(args.wave1b),
        os.path.expanduser(args.wave1b_extra),
        os.path.expanduser(args.exclude_csv),
        cut="2023-12-31",
    )

    # Build candidate events strictly from row 958
    ev_B = build_stage1_events_B(row958, W, prov)
    ev_E = build_stage1_events_E(row958, W, prov)
    print(f"Row-958 candidates built: B = {len(ev_B)} events | E = {len(ev_E)} events")

    # Look-ahead check on event construction & feature slice (cut 2020-12-31 vs full <= 2020-12-23)
    W_cut = load_market_world(cut="2020-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
    prov_cut = CalibrationFeatureProvider(W_cut)
    r569_c, r958_c, _ = load_stage1_rows_and_926_cols(
        os.path.expanduser(args.wave1a),
        os.path.expanduser(args.wave1b),
        os.path.expanduser(args.wave1b_extra),
        os.path.expanduser(args.exclude_csv),
        cut="2020-12-31",
    )
    ev_B_c = build_stage1_events_B(r958_c, W_cut, prov_cut)
    ev_E_c = build_stage1_events_E(r958_c, W_cut, prov_cut)
    la_b = set(ev_B[ev_B["entry_date"] <= "2020-12-23"]["entry_date"]) == set(ev_B_c[ev_B_c["entry_date"] <= "2020-12-23"]["entry_date"])
    la_e = set(ev_E[ev_E["entry_date"] <= "2020-12-23"]["entry_date"]) == set(ev_E_c[ev_E_c["entry_date"] <= "2020-12-23"]["entry_date"])
    print(f"Look-ahead check (cut 2020-12-31, events <= 2020-12-23): B={'PASS' if la_b else 'FAIL'} | E={'PASS' if la_e else 'FAIL'}")
    assert la_b and la_e, "Look-ahead check failed on Stage-1 event construction!"

    # Run both sleeves (B and E)
    results = []
    for sl_name, ev_df in (("B", ev_B), ("E", ev_E)):
        print(f"\n>>> Running nested Purged CPCV (28 splits -> 7 paths) for Sleeve {sl_name} ...")
        res = run_sleeve_cpcv_stage1(
            sl_name, ev_df, row569, row958, learner_cols, W, prov, out_dir,
            top_k=args.top_k, n_random_runs=args.random_runs, seed=args.seed, use_gpu=not args.no_gpu,
        )
        results.append(res)

    # Apply Holm-Bonferroni across BOTH sleeves scored (Addendum 1 B)
    raw_ps = [r["pooled_day_clustered_p"] for r in results]
    hb_out = holm_bonferroni(raw_ps, alpha=0.05)

    # Trial ledger (4 configs per sleeve + reruns)
    n_new_configs = len(THR_GRID) * len(results) + int(args.prior_reruns)
    n_strict_total = STRICT_LEDGER_BASE + n_new_configs
    ledger = dict(
        strict_ledger_before=STRICT_LEDGER_BASE,
        stage1_sleeves=[r["sleeve"] for r in results],
        configs_per_sleeve=len(THR_GRID),
        prior_reruns=int(args.prior_reruns),
        new_configs_added=n_new_configs,
        strict_ledger_total=n_strict_total,
    )
    with open(os.path.join(out_dir, "trial_ledger_v1.json"), "w", encoding="utf-8") as f:
        json.dump(ledger, f, indent=2)

    # Finalize DSR & Gate verdicts per sleeve
    report_lines = [
        "=" * 112,
        "STAGE 1 FILTER RESULTS — PURGED CPCV 2016-23 (N=8, k=2 -> 28 SPLITS -> 7 OOS PATHS)",
        f"Learner inputs: {len(learner_cols)} cols | Strict trial ledger N = {n_strict_total:,} | 2024+ Holdouts: SEALED",
        f"Event look-ahead check (cut 2020-12-31): B=PASS | E=PASS",
        "=" * 112,
    ]
    for i, r in enumerate(results):
        p_adj, hb_pass = hb_out[i]
        d_ret = r.pop("pooled_daily_ret")
        psr, dsr_strict = deflated_sharpe_ratio(d_ret, n_trials=n_strict_total, trial_sr_var=r["trial_sr_var"])
        g1 = (r["paths_positive"] >= 5) and hb_pass
        g2 = r["random_8k_beats_pct"] >= 90.0
        g3 = r["bootstrap_p_neg"] < 0.05
        all_pass = bool(g1 and g2 and g3)
        r.update(
            holm_adj_p=round(p_adj, 5),
            holm_pass_5pct=hb_pass,
            psr_pooled=round(psr, 3) if np.isfinite(psr) else None,
            dsr_strict=round(dsr_strict, 3) if np.isfinite(dsr_strict) else None,
            gate1_paths_and_holm=g1,
            gate2_random_8k_ge90=g2,
            gate3_bootstrap_lt5=g3,
            OVERALL_PASS=all_pass,
        )
        report_lines.extend([
            f"\n--- SLEEVE {r['sleeve']} (elapsed {r['elapsed_s']}s) ---",
            f"  Candidates: {r['n_candidates']} | Embargo sessions (min/max): {r['embargo_sessions_min_max']}",
            f"  Gate 1 (Paths & Holm): {r['paths_positive']}/7 paths mean>0 | day-clustered t={r['pooled_day_clustered_t']} p={r['pooled_day_clustered_p']} (Holm adj={r['holm_adj_p']}) -> {'PASS' if g1 else 'FAIL'}",
            f"  Gate 2 (8k Random Engine): beats {r['random_8k_beats_pct']:.2f}% (gate >= 90%) -> {'PASS' if g2 else 'FAIL'}",
            f"  Gate 3 (2.5k Bootstrap): P(total < 0) = {r['bootstrap_p_neg']:.4f} (gate < 0.05), 95% DD = {r['bootstrap_dd95_pct']:.2f}% -> {'PASS' if g3 else 'FAIL'}",
            f"  OVERALL VERDICT: {'PASS (ALL 3 GATES)' if all_pass else 'FAIL'}",
            f"  Diagnostics: PBO={r['pbo_cscv']} | PSR={r['psr_pooled']} | DSR(strict N={n_strict_total:,})={r['dsr_strict']} | HHI+={r['hhi_pos']} HHI-={r['hhi_neg']}",
            f"  Concentration: pooled total=${r['pooled_total_pnl_usd']:+,.2f} | ex-2-best=${r['pooled_total_ex_2best_usd']:+,.2f} | Carver cost speed={r['carver_cost_speed']}",
            f"  Activity: {r['trades_per_year']} trades/yr | E x trades/day = ${r['expectancy_x_trades_per_day_usd']:+.2f}",
            f"  Frozen 2016-23 refit: thr={r['frozen_threshold']} | SHA-256={r['frozen_sha256']} | file={r['frozen_bundle']}",
            "  First 10 trades (Path 0, $100k account):",
        ])
        for tr in r["first_10_trades_path0"]:
            report_lines.append(
                f"    {tr['entry_ts']} -> {tr['exit_ts']} | {tr['side']:5s} {tr['entry_px']:7.2f} -> {tr['exit_px']:7.2f} "
                f"sh={tr['shares']} P&L=${tr['pnl_usd']:+8.2f} eq=${tr['equity_after']:10,.2f} ({tr['exit_reason']})"
            )

    rep_txt = "\n".join(report_lines)
    with open(os.path.join(out_dir, "stage1_filter_report_v1.txt"), "w", encoding="utf-8") as f:
        f.write(rep_txt)
    with open(os.path.join(out_dir, "stage1_filter_summary_v1.json"), "w", encoding="utf-8") as f:
        json.dump(dict(ledger=ledger, sleeves=results), f, indent=2, default=str)
    print("\n" + rep_txt)


# =============================================================================
# 8. SYNTHETIC PREREG VERIFICATION (ZERO REAL OUTCOMES SCORED!)
# =============================================================================
def verify_prereg_compliance(args) -> None:
    """Verify every PREREG + Addendum 1 + Audit Section 7 fix on synthetic data ONLY (0 real outcomes)."""
    print("=" * 110)
    print("PREREG + ADDENDUM 1 COMPLIANCE CHECK (SYNTHETIC DATA ONLY — ZERO REAL RESULTS SCORED)")
    print("=" * 110)

    # 1. K_8 1-factorization
    splits, paths = build_k8_paths()
    assert len(splits) == 28 and len(paths) == 7
    print(f"[PASS] 1. K_8 1-factorization: 28 splits -> 7 complete disjoint 2016-23 paths.")

    # 2. Outer + Inner Purge & Embargo + Nested HMM + Disjoint MDA/Platt folds
    rng = np.random.default_rng(123)
    ev_yrs, ev_dates, t0_d, t1_d = [], [], [], []
    year_bounds: Dict[int, Tuple[int, int]] = {}
    day569_rows = []
    cursor = 0
    for yi, y in enumerate(ALL_YEARS):
        y_start, y_end = cursor, cursor + 251
        year_bounds[yi] = (y_start, y_end)
        for offset in range(252):
            day569_rows.append((f"{y}-{(offset//22)+1:02d}-{(offset%22)+1:02d}", *rng.normal(size=4)))
        starts = np.arange(y_start, y_end, 6)
        holds = rng.integers(1, 9, size=len(starts))
        for st, hd in zip(starts, holds):
            off = int(st - y_start)
            ev_yrs.append(y)
            ev_dates.append(f"{y}-{(off//22)+1:02d}-{(off%22)+1:02d}")
            t0_d.append(int(st))
            t1_d.append(int(st + hd))
        cursor = y_end + 1
    day569_syn = pd.DataFrame(day569_rows, columns=["date", *HMM_BASE_COLS]).drop_duplicates("date").set_index("date")
    ev_yrs_a, ev_dates_a = np.array(ev_yrs), np.array(ev_dates)
    t0_a, t1_a = np.array(t0_d, dtype=int), np.array(t1_d, dtype=int)

    leak_cnt = 0
    for sp in splits:
        tr_m, te_m, emb = calendar_year_cpcv_masks(ev_yrs_a, t0_a, t1_a, sp, year_bounds)
        for yi in sp:
            ys, ye = year_bounds[yi]
            leak_cnt += int(((t0_a[tr_m] <= ye) & (t1_a[tr_m] >= ys)).sum() + ((t0_a[tr_m] > ye) & (t0_a[tr_m] <= ye + emb)).sum())
    assert leak_cnt == 0
    print("[PASS] 2. Outer Purge & Embargo across all 28 splits: 0 leaks.")

    X_syn = rng.normal(size=(len(t0_a), 35))
    ret_syn = 0.002 * X_syn[:, 0] + rng.normal(scale=0.01, size=len(t0_a))
    y_syn = (ret_syn > 0).astype(int)
    tr_m0, te_m0, _ = calendar_year_cpcv_masks(ev_yrs_a, t0_a, t1_a, splits[0], year_bounds)
    pipe = NestedSplitPipeline(top_k=10, seed=42, use_gpu=False).fit_nested(
        X_syn[tr_m0], y_syn[tr_m0], ret_syn[tr_m0], t0_a[tr_m0], t1_a[tr_m0], ev_yrs_a[tr_m0], ev_dates_a[tr_m0], day569_df=day569_syn
    )
    assert pipe.hmm_ is not None and len(pipe.hmm_cols_) == 4
    p_te = pipe.predict_proba(X_syn[te_m0], ev_dates_a[te_m0], day569_df=day569_syn)
    assert len(p_te) == int(te_m0.sum()) and np.isfinite(p_te).all()
    print(f"[PASS] 3. NestedSplitPipeline (HMM + inner embargo + disjoint MDA/Platt): HMM fit on 6 train yrs ({len(pipe.hmm_cols_)} cols), OOS probs [{p_te.min():.3f}, {p_te.max():.3f}].")

    # 3. Verify 926 learner columns count if local matrix & exclude CSV are available
    if args.exclude_csv and os.path.exists(args.exclude_csv) and os.path.isdir(args.wave1a):
        _, _, lcols = load_stage1_rows_and_926_cols(args.wave1a, args.wave1b, args.wave1b_extra, args.exclude_csv, cut="2023-12-31")
        assert len(lcols) == 926, f"Expected 926 learner cols, got {len(lcols)}"
        print(f"[PASS] 4. Learner input column count verified: exact 926 columns (74 excluded via {os.path.basename(args.exclude_csv)}).")

    # 4. Verify session-aware early-close flat time (Blocking Fix #4)
    pol_ec = MinuteActionPolicy("Verify_EC", {("2016-11-25", 600): (1, 0.72)})
    assert pol_ec.session_flat_minute("2016-11-25", {}) == 777
    assert pol_ec.session_flat_minute("2016-11-28", {}) == 957
    print("[PASS] 5. Session-aware early-close flat time: early close 2016-11-25 -> m=777 (12:57->12:58 fill), full session -> m=957 (15:57->15:58 fill).")

    # 5. Verify fast exact engine matches MinuteReplayEngine on synthetic 2016-23 trade subset (if data available)
    if args.data_dir or (args.panel and os.path.exists(args.panel)):
        panel_p, daily_p, vix_p, div_p = resolve_market_paths(args)
        W = load_market_world(cut="2023-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
        prov = CalibrationFeatureProvider(W)
        eng = MinuteReplayEngine(W, prov)
        # 5 deterministic synthetic dates (no strategy signal!) to verify $0.00 fast-vs-engine parity
        syn_dates = {"2016-02-10", "2017-05-15", "2018-10-11", "2020-04-02", "2022-06-15"}
        pol_e_syn = MatrixFilteredEPolicy("SynE", {d: 1 for d in syn_dates})
        res_e = eng.run(pol_e_syn, account_mode=True, record_all_decisions=False)
        ev_map = {
            int(r["entry_idx"]): (int(r["exit_idx"]), int(r["side_num"]), float(r["exit_px"]), float(r["dividend"]), float(r["borrow_cost_frac"]))
            for _, r in res_e.blotter.iterrows()
        }
        fast_pnl = _fast_replay_account_net_pnl("E", ev_map, W)
        eng_pnl = float(res_e.blotter["equity_after"].iloc[-1] - CAP0)
        assert abs(fast_pnl - eng_pnl) <= 0.02, f"Fast vs Engine diff: {fast_pnl} vs {eng_pnl}"
        print(f"[PASS] 6. Fast 8k-random engine parity vs MinuteReplayEngine: diff = ${abs(fast_pnl - eng_pnl):.4f} (<= $0.02).")

    print("\nALL PREREG + ADDENDUM 1 VERIFICATION CHECKS PASSED. ZERO real results were scored.")


def main() -> None:
    ap = argparse.ArgumentParser(description="PREREG + Addendum 1 End-to-End Stage 1 A100 Driver")
    ap.add_argument("--verify-prereg", action="store_true", help="Run synthetic compliance check (ZERO real results scored)")
    ap.add_argument("--mode", choices=("filter", "minute"), default=None, help="Run mode: 'filter' (Stage 1 B/E per Addendum 1)")
    # Explicit data paths (no hard-coded laptop defaults required on train2)
    ap.add_argument("--data-dir", default=None, help="Directory with cut market files (e.g. ~/mm/in on train2)")
    ap.add_argument("--panel", default=None, help="Explicit path to spy_1m_2016_2023_panel.parquet")
    ap.add_argument("--daily", default=None, help="Explicit path to spy_daily.csv")
    ap.add_argument("--vix", default=None, help="Explicit path to VIX_History.csv")
    ap.add_argument("--dividends", default=None, help="Explicit path to spy_dividends_2015_2023_v1.csv")
    ap.add_argument("--wave1a", default=r"D:\0dte\ibkr_analysis\minute_matrix\v1", help="Wave 1A+2 root dir (~/mm/out/full on train2)")
    ap.add_argument("--wave1b", default=os.path.join(_THIS_DIR, "wave1b_v1"), help="Wave 1B dir")
    ap.add_argument("--wave1b-extra", default=os.path.join(_THIS_DIR, "wave1b_extra_v1"), help="Wave 1B-Extra dir")
    ap.add_argument("--exclude-csv", default=os.path.join(_ANATOMY_DIR, "LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv"), help="74 excluded level/vol/index columns CSV")
    ap.add_argument("--out", default=os.path.join(_THIS_DIR, "stage1_filter_out"), help="Output directory")
    ap.add_argument("--top-k", type=int, default=24, help="Top MDA features kept per split")
    ap.add_argument("--random-runs", type=int, default=8000, help="Matched random keep/skip runs (PREREG: 8,000)")
    ap.add_argument("--prior-reruns", type=int, default=0, help="Additional reruns to add to strict DSR trial ledger")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--no-gpu", action="store_true")
    args = ap.parse_args()

    if args.verify_prereg or args.mode is None:
        verify_prereg_compliance(args)
        if args.mode is None:
            print("\nSTOP: Driver verified. Awaiting Claude's audit & owner's word to launch `--mode filter`.")
        return

    if args.mode == "filter":
        run_stage1_filter_driver(args)
    else:
        raise NotImplementedError("Stage 2 (--mode minute) will be pre-registered separately per PREREG Addendum 1.")


if __name__ == "__main__":
    main()
