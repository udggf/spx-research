"""Stage 4 P1 — Synchronized 0DTE ATM Straddle Mispricing (PREREG_STAGE4_P1_0dte-straddle_v1.md).

Design & seals:
- Strictly 2016-01-01 .. 2023-12-31 ONLY (hard seal on every option, flow, panel, and CBOE read).
- Zero imports from run_stage2_v2_swing.py.
- Outcome-free dry run (--dry-run, default) builds eligible 0DTE sessions, synchronized bar-m / m+1 / m+2
  straddle prices, strike-movement stats, all 28 causal inputs, and runs a synthetic-label unit check on
  the model/raking pipeline — WITHOUT EVER computing V_exp, real labels, real AUCs, or P&L!
- Real fast-gate evaluation requires explicit --run-real (only after Claude audits code & dry run).

Usage:
  python -I stage4_P1_0dte_straddle_v1.py --mm-dir /home/replay/mm --opts-dir /home/replay/spy_opts --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

YEARS = [str(y) for y in range(2016, 2024)]
ROWS_FULL = [599, 689, 779]
ROWS_EARLY = [599, 689]
SYNC_MIN_VOL = 5.0
MAX_DATE_SEAL = "2023-12-31"

INPUTS_28 = [
    # Group 1: Implied vs Realized Vol (8)
    "IM_m",
    "IM_vs_rv60",
    "IM_vs_atr",
    "vix_vix3m_prev",
    "vix9d_vix_prev",
    "vvix_prev",
    "skew_prev",
    "R_volratio",
    # Group 2: Intraday Regime & Context (12)
    "L1_rv60_bp",
    "L1_atr_bp_daily",
    "L4_vix_prev",
    "L4_vix_pct252_prev",
    "L3a_rvol_15m",
    "L3a_rvol_1h",
    "abs_gap_atr",
    "R_er_30",
    "R_er_60",
    "range_pos_dist",
    "B_minutes_to_close",
    "L4_dow",
    # Group 3: Options Flow Activity & Skew (8)
    "F_spy_act_15m",
    "abs_F_spy_np_15m",
    "abs_F_spy_np_sess",
    "F_spy_pc_sess",
    "F_spy_call_aggr_15m",
    "F_spy_put_aggr_15m",
    "F_spy_aggr_share_15m",
    "F_qqq_act_15m",
]
assert len(INPUTS_28) == 28

GROUP_IDX = {
    "implied_vs_rv": list(range(0, 8)),
    "regime_context": list(range(8, 20)),
    "flow_activity": list(range(20, 28)),
}


def _P(*args: Any) -> None:
    print(*args, flush=True)


def _load_matrix_block(mm_dir: str, block: str, cols: List[str]) -> pd.DataFrame:
    parts = [
        pd.read_parquet(
            os.path.join(mm_dir, "out", "full", block, f"{y}.parquet"),
            columns=["date", "minute"] + cols,
        )
        for y in YEARS
    ]
    d = pd.concat(parts, ignore_index=True)
    d["date"] = d["date"].astype(str)
    d["minute"] = d["minute"].astype(int)
    if d["date"].max() > MAX_DATE_SEAL:
        raise ValueError(f"SEAL violation in matrix block {block}: {d['date'].max()} > {MAX_DATE_SEAL}")
    return d


def _load_cboe_prev(cboe_path: str, dates: np.ndarray) -> Dict[str, np.ndarray]:
    """Load hard-cut CBOE daily vol curve (<= 2023-12-31) and map strictly previous day (date < d) onto `dates`."""
    df = pd.read_parquet(cboe_path)
    df["date"] = df["date"].astype(str)
    if df["date"].max() > MAX_DATE_SEAL:
        raise ValueError(f"SEAL violation in CBOE table: {df['date'].max()} > {MAX_DATE_SEAL}")
    df = df.sort_values("date").reset_index(drop=True)
    c_dates = df["date"].values
    out: Dict[str, np.ndarray] = {}
    for col in ("vix", "vix3m", "vix9d", "vvix", "skew"):
        vals = df[col].values.astype(float)
        # Forward-fill strictly within past observations for minor CBOE holiday quirks, then look up strictly < d
        s_clean = pd.Series(vals).ffill().values
        pos = np.searchsorted(c_dates, dates, side="left") - 1
        arr = np.where(pos >= 0, s_clean[np.maximum(pos, 0)], np.nan)
        out[col] = arr
    return {
        "vix_vix3m_prev": np.where(
            (out["vix"] > 0) & (out["vix3m"] > 0), np.log(out["vix"] / out["vix3m"]), np.nan
        ),
        "vix9d_vix_prev": np.where(
            (out["vix9d"] > 0) & (out["vix"] > 0), np.log(out["vix9d"] / out["vix"]), np.nan
        ),
        "vvix_prev": out["vvix"],
        "skew_prev": out["skew"],
    }


def _extract_0dte_bars(opts_dir: str) -> Tuple[Dict[str, np.ndarray], Dict[Tuple[str, int, float, str], Tuple[float, float, float]]]:
    """Read 2016..2023 SPY option trade bars strictly <= 2023-12-31, keeping ONLY 0DTE (trade_date == expiry).

    Returns:
      listed_strikes_by_day: date -> sorted ascending float array of strikes having BOTH C and P listed on that 0DTE day.
      bars_by_key: (date, hm, strike, right) -> (open, close, volume) for hm in {599,600,601,689,690,691,779,780,781}.
    """
    target_hms = {599, 600, 601, 689, 690, 691, 779, 780, 781}
    strikes_c: Dict[str, set] = {}
    strikes_p: Dict[str, set] = {}
    bars_by_key: Dict[Tuple[str, int, float, str], Tuple[float, float, float]] = {}

    for y in YEARS:
        fp = os.path.join(opts_dir, f"{y}.parquet")
        if not os.path.exists(fp):
            raise FileNotFoundError(f"Missing SPY option bars file: {fp}")
        pf = pq.ParquetFile(fp)
        for rg in range(pf.num_row_groups):
            t = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "open", "close", "volume"]).to_pandas()
            if t.empty:
                continue
            exp_s = pd.to_datetime(t["expiry"]).dt.strftime("%Y-%m-%d")
            # Hard seal: drop anything beyond 2023-12-31 before any other processing
            t = t[exp_s <= MAX_DATE_SEAL].copy()
            if t.empty:
                continue
            exp_s = exp_s.loc[t.index]
            ts_ny = pd.to_datetime(t["ts"], utc=True).dt.tz_convert("America/New_York")
            d_s = ts_ny.dt.strftime("%Y-%m-%d")
            # Hard seal + 0DTE filter: trade_date == expiry AND trade_date <= 2023-12-31
            is_0dte = (d_s == exp_s) & (d_s <= MAX_DATE_SEAL)
            if not is_0dte.any():
                continue
            sub = t.loc[is_0dte].copy()
            d_sub = d_s.loc[is_0dte].values
            hm_sub = (ts_ny.loc[is_0dte].dt.hour * 60 + ts_ny.loc[is_0dte].dt.minute).values.astype(int)
            r_sub = sub["right"].astype(str).str.upper().str[0].values
            k_sub = sub["strike"].values.astype(float)

            # Record all listed 0DTE strikes seen on that day (both C and P required to be a listed straddle strike)
            tmp_df = pd.DataFrame({"d": d_sub, "r": r_sub, "k": k_sub}).drop_duplicates()
            for d_v, r_v, k_v in zip(tmp_df["d"].values, tmp_df["r"].values, tmp_df["k"].values):
                if r_v == "C":
                    strikes_c.setdefault(d_v, set()).add(float(k_v))
                elif r_v == "P":
                    strikes_p.setdefault(d_v, set()).add(float(k_v))

            # Retain only the 9 target minute bars {599,600,601,689,690,691,779,780,781}
            in_hm = np.isin(hm_sub, list(target_hms))
            if not in_hm.any():
                continue
            o_sub = sub["open"].values.astype(float)[in_hm]
            c_sub = sub["close"].values.astype(float)[in_hm]
            v_sub = sub["volume"].values.astype(float)[in_hm]
            for d_v, hm_v, k_v, r_v, o_v, c_v, vol_v in zip(
                d_sub[in_hm], hm_sub[in_hm], k_sub[in_hm], r_sub[in_hm], o_sub, c_sub, v_sub
            ):
                if r_v in ("C", "P"):
                    bars_by_key[(str(d_v), int(hm_v), float(k_v), str(r_v))] = (float(o_v), float(c_v), float(vol_v))

    listed_strikes_by_day: Dict[str, np.ndarray] = {}
    for d_v in sorted(set(strikes_c.keys()) & set(strikes_p.keys())):
        both = sorted(strikes_c[d_v] & strikes_p[d_v])
        if both:
            listed_strikes_by_day[d_v] = np.array(both, dtype=float)
    return listed_strikes_by_day, bars_by_key


def _nearest_strike(ks_sorted: np.ndarray, spot: float) -> float:
    """Nearest listed strike to `spot`; ties broken to the lower strike (`np.argmin` on ascending sorted array)."""
    idx = int(np.argmin(np.abs(ks_sorted - float(spot))))
    return float(ks_sorted[idx])


def _build_flow_inputs(flow_path: str, dates: np.ndarray, mins: np.ndarray) -> Dict[str, np.ndarray]:
    """Build all 8 causal options-flow features at bar `m` (completed 5m buckets stamp + 5 <= m + 1)."""
    from l3f_orderflow_v1 import FLOW_COLS, FlowState

    FS = FlowState(flow_path, max_date=MAX_DATE_SEAL)
    flw = FS.feats(dates, mins - 570)
    get_flw = lambda c: flw[:, FLOW_COLS.index(c)]

    out: Dict[str, np.ndarray] = {
        "F_spy_act_15m": get_flw("F_spy_act_15m"),
        "abs_F_spy_np_15m": np.abs(get_flw("F_spy_np_15m")),
        "abs_F_spy_np_sess": np.abs(get_flw("F_spy_np_sess")),
        "F_spy_pc_sess": get_flw("F_spy_pc_sess"),
    }

    fl = pd.read_parquet(flow_path)
    if str(fl["date"].max()) > MAX_DATE_SEAL:
        raise ValueError(f"SEAL violation in flow extract: {fl['date'].max()} > {MAX_DATE_SEAL}")
    fl = fl[(fl["mod"] >= 570) & (fl["mod"] <= 970) & ((fl["mod"] - 570) % 5 == 0)].copy()
    fl["k"] = ((fl["mod"] - 570) // 5).astype(int)
    days = FS.days
    fdi = FS.fdi

    qty_cols = {
        "cap": "call_ask_premium",
        "cbp": "call_bid_premium",
        "cp": "call_premium",
        "pap": "put_ask_premium",
        "pbp": "put_bid_premium",
        "pp": "put_premium",
        "cav": "call_ask_volume",
        "cbv": "call_bid_volume",
        "pav": "put_ask_volume",
        "pbv": "put_bid_volume",
        "cv": "call_volume",
        "pv": "put_volume",
    }
    cs: Dict[Tuple[str, str], np.ndarray] = {}
    for sym in ("SPY", "QQQ"):
        g = fl[(fl["symbol"] == sym) & (fl["date"].isin(fdi))]
        have = np.zeros(len(days), dtype=bool)
        have[[fdi[d] for d in g["date"].unique()]] = True
        for q, col in qty_cols.items():
            mat = np.zeros((len(days), 81), dtype=float)
            mat[g["date"].map(fdi).values, g["k"].values] = g[col].fillna(0.0).values
            c_arr = np.concatenate([np.zeros((len(days), 1)), np.cumsum(mat, axis=1)], axis=1)
            c_arr[~have] = np.nan
            cs[(sym, q)] = c_arr

    di = np.array([fdi.get(str(d), -1) for d in dates])
    okd = di >= 0
    dis = np.where(okd, di, 0)
    n = np.clip((mins - 570 + 1) // 5, 0, 81)

    def ws(sym: str, q: str, w: int) -> np.ndarray:
        C = cs[(sym, q)]
        lo = np.maximum(n - w, 0)
        return np.where(okd, C[dis, n] - C[dis, lo], np.nan)

    def ratio(num: np.ndarray, den: np.ndarray) -> np.ndarray:
        return np.where(np.isfinite(den), np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0), np.nan)

    out["F_spy_call_aggr_15m"] = ratio(ws("SPY", "cap", 3) - ws("SPY", "cbp", 3), ws("SPY", "cp", 3))
    out["F_spy_put_aggr_15m"] = ratio(ws("SPY", "pap", 3) - ws("SPY", "pbp", 3), ws("SPY", "pp", 3))
    out["F_spy_aggr_share_15m"] = ratio(
        ws("SPY", "cav", 3) + ws("SPY", "cbv", 3) + ws("SPY", "pav", 3) + ws("SPY", "pbv", 3),
        ws("SPY", "cv", 3) + ws("SPY", "pv", 3),
    )

    # F_qqq_act_15m: exact same 20-session causal median-activity formula as F_spy_act_15m
    q_tot = cs[("QQQ", "cv")] + cs[("QQQ", "pv")]
    q_v3 = np.full_like(q_tot, np.nan)
    for nb in range(82):
        q_v3[:, nb] = q_tot[:, nb] - q_tot[:, max(nb - 3, 0)]
    q_med3 = np.full_like(q_v3, np.nan)
    for nb in range(82):
        r_ok = np.where(np.isfinite(q_v3[:, nb]))[0]
        q_med3[r_ok, nb] = pd.Series(q_v3[r_ok, nb]).shift(1).rolling(20, min_periods=20).median().values
    qv, qm = q_v3[dis, n], q_med3[dis, n]
    out["F_qqq_act_15m"] = np.where(okd & np.isfinite(qm) & (qm > 0), qv / np.where(qm > 0, qm, 1.0), np.nan)
    return out


def build_p1_dataset(
    mm_dir: str,
    opts_dir: str,
    flow_path: str,
    cboe_path: str,
    include_outcomes: bool = False,
) -> Tuple[pd.DataFrame, np.ndarray, Dict[str, Any]]:
    """Build synchronized 0DTE straddle dataset and 28 causal inputs.

    When `include_outcomes=False` (--dry-run), NEVER reads S_close to compute V_exp, labels, or P&L!
    """
    from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES
    from antigravity_replay.market_data import load_market_world

    t0 = time.time()
    W = load_market_world(
        cut=MAX_DATE_SEAL,
        panel_path=os.path.join(mm_dir, "in", "spy_1m_2016_2023_panel.parquet"),
        daily_path=os.path.join(mm_dir, "in", "spy_daily_to2023.csv"),
        vix_path=os.path.join(mm_dir, "in", "VIX_History_to2023.csv"),
        div_path=os.path.join(mm_dir, "in", "spy_dividends_to2023.csv"),
    )
    early = set(NYSE_EARLY_CLOSES)

    _P("[P1] Extracting 0DTE SPY option bars (2016..2023, hard seal <= 2023-12-31)...")
    listed_strikes_by_day, bars_by_key = _extract_0dte_bars(opts_dir)
    _P(f"[P1] Extracted {len(listed_strikes_by_day)} 0DTE expiry dates, {len(bars_by_key):,} target-minute option bars ({time.time() - t0:.1f}s)")

    base = _load_matrix_block(mm_dir, "base", ["B_ffill", "B_minutes_to_close", "B_gap_bp", "B_close", "B_hi_sofar", "B_lo_sofar"])
    l1 = _load_matrix_block(mm_dir, "L1", ["L1_rv60_bp", "L1_atr_bp_daily"])
    l3a = _load_matrix_block(mm_dir, "L3a", ["L3a_rvol_15m", "L3a_rvol_1h"])
    l4 = _load_matrix_block(mm_dir, "L4", ["L4_vix_prev", "L4_vix_pct252_prev", "L4_dow"])
    M = (
        base.merge(l1, on=["date", "minute"], validate="one_to_one")
        .merge(l3a, on=["date", "minute"], validate="one_to_one")
        .merge(l4, on=["date", "minute"], validate="one_to_one")
    )
    ff = set(zip(M.loc[M["B_ffill"] == 1, "date"], M.loc[M["B_ffill"] == 1, "minute"]))
    Mi = M.set_index(["date", "minute"])
    m_keys = set(Mi.index)

    # Precompute R_volratio across ALL trading sessions (strictly causal shift(1).rolling(20))
    pv_rv = M[M["minute"].isin(ROWS_FULL)].pivot_table(index="date", columns="minute", values="L1_rv60_bp")
    med_rv = pv_rv.copy() * np.nan
    for col in pv_rv.columns:
        s = pv_rv[col].dropna()
        med_rv.loc[s.index, col] = s.shift(1).rolling(20, min_periods=20).median().values

    # Diagnostic counters per year (strictly outcome-free!)
    diag_sessions: Dict[str, int] = {y: 0 for y in YEARS}
    diag_cand_rows: Dict[str, int] = {y: 0 for y in YEARS}
    diag_sync_m1: Dict[str, int] = {y: 0 for y in YEARS}
    diag_sync_m2: Dict[str, int] = {y: 0 for y in YEARS}

    recs: List[Dict[str, Any]] = []
    for t in range(W.start_idx, W.n):
        d = str(W.dates[t])
        yr = d[:4]
        if yr not in diag_sessions or not W.is_full_day[t] or t == 0 or W.panel_idx[t] < 0:
            continue
        ks = listed_strikes_by_day.get(d)
        if ks is None or len(ks) == 0:
            continue
        diag_sessions[yr] += 1
        pi = int(W.panel_idx[t])
        o_arr = np.asarray(W.m_open[pi], dtype=float)
        c_arr = np.asarray(W.m_close[pi], dtype=float)
        is_early = d in early
        rws = ROWS_EARLY if is_early else ROWS_FULL
        rem_end = 779 if is_early else 959

        for m in rws:
            if (d, m) not in m_keys or (d, m) in ff or (d, m + 1) in ff:
                continue
            diag_cand_rows[yr] += 1
            s_m = float(Mi.at[(d, m), "B_close"])
            k_sel = _nearest_strike(ks, s_m)

            cm = bars_by_key.get((d, m, k_sel, "C"))
            pm = bars_by_key.get((d, m, k_sel, "P"))
            c1 = bars_by_key.get((d, m + 1, k_sel, "C"))
            p1 = bars_by_key.get((d, m + 1, k_sel, "P"))
            if cm is None or pm is None or c1 is None or p1 is None:
                continue
            if cm[2] < SYNC_MIN_VOL or pm[2] < SYNC_MIN_VOL or c1[2] < SYNC_MIN_VOL or p1[2] < SYNC_MIN_VOL:
                continue
            if cm[1] <= 0 or pm[1] <= 0 or c1[0] <= 0 or p1[0] <= 0:
                continue

            diag_sync_m1[yr] += 1
            im_m = (cm[1] + pm[1]) / s_m
            p_ent = c1[0] + p1[0]

            # Check whether nearest listed strike moved between bar m close and bar m+1 open / close
            s_m1_open = float(o_arr[m + 1 - 570])
            s_m1_close = float(c_arr[m + 1 - 570])
            k_m1_open = _nearest_strike(ks, s_m1_open)
            k_m1_close = _nearest_strike(ks, s_m1_close)

            # Check Kill Test (a) bar m+2 sync availability (same locked strike K)
            c2 = bars_by_key.get((d, m + 2, k_sel, "C"))
            p2 = bars_by_key.get((d, m + 2, k_sel, "P"))
            has_m2 = bool(
                (d, m + 2) not in ff
                and c2 is not None
                and p2 is not None
                and c2[2] >= SYNC_MIN_VOL
                and p2[2] >= SYNC_MIN_VOL
                and c2[0] > 0
                and p2[0] > 0
            )
            p_ent_m2 = float(c2[0] + p2[0]) if has_m2 else np.nan
            if has_m2:
                diag_sync_m2[yr] += 1

            recs.append(
                dict(
                    day_idx=t,
                    date=d,
                    minute=m,
                    rem_min=int(rem_end - m + 1),
                    S_m=s_m,
                    K=k_sel,
                    C_close_m=cm[1],
                    P_close_m=pm[1],
                    C_vol_m=cm[2],
                    P_vol_m=pm[2],
                    IM_m=im_m,
                    C_open_m1=c1[0],
                    P_open_m1=p1[0],
                    C_vol_m1=c1[2],
                    P_vol_m1=p1[2],
                    P_ent=p_ent,
                    has_m2=has_m2,
                    P_ent_m2=p_ent_m2,
                    strike_moved_m1_open=bool(k_m1_open != k_sel),
                    strike_moved_m1_close=bool(k_m1_close != k_sel),
                )
            )

    E = pd.DataFrame(recs)
    if E.empty:
        raise RuntimeError("No synchronized 0DTE straddle rows found!")
    G = Mi.loc[list(zip(E["date"], E["minute"]))].reset_index()

    # Build all 28 causal inputs
    cboe_d = _load_cboe_prev(cboe_path, E["date"].values)
    flow_d = _build_flow_inputs(flow_path, E["date"].values, E["minute"].values)

    def _eff(day_i: int, m_i: int, w: int) -> float:
        c_a = np.asarray(W.m_close[int(W.panel_idx[day_i])], dtype=float)
        k_i = m_i - 570
        k0 = max(k_i - w, 0)
        seg = c_a[k0 : k_i + 1]
        den = float(np.nansum(np.abs(np.diff(seg))))
        return float(abs(seg[-1] - seg[0]) / den) if den > 0 else 0.0

    rv60 = G["L1_rv60_bp"].values.astype(float)
    atr_bp = G["L1_atr_bp_daily"].values.astype(float)
    rem = E["rem_min"].values.astype(float)
    im_arr = E["IM_m"].values.astype(float)

    exp_rv60 = rv60 * 1e-4 * np.sqrt(rem / 60.0)
    exp_atr = atr_bp * 1e-4 * np.sqrt(rem / 390.0)
    r_volratio = np.array(
        [
            rv60[i] / med_rv.at[d_v, m_v]
            if (d_v in med_rv.index and m_v in med_rv.columns and np.isfinite(med_rv.at[d_v, m_v]) and med_rv.at[d_v, m_v] > 0)
            else np.nan
            for i, (d_v, m_v) in enumerate(zip(E["date"].values, E["minute"].values))
        ],
        dtype=float,
    )
    rng_sf = (G["B_hi_sofar"] - G["B_lo_sofar"]).values.astype(float)
    r_pos = np.where(rng_sf > 0, (G["B_close"].values.astype(float) - G["B_lo_sofar"].values.astype(float)) / np.where(rng_sf > 0, rng_sf, 1.0), 0.5)

    feats: Dict[str, np.ndarray] = {
        "IM_m": im_arr,
        "IM_vs_rv60": np.where(np.isfinite(exp_rv60) & (exp_rv60 > 1e-8), im_arr / np.where(exp_rv60 > 1e-8, exp_rv60, 1.0), np.nan),
        "IM_vs_atr": np.where(np.isfinite(exp_atr) & (exp_atr > 1e-8), im_arr / np.where(exp_atr > 1e-8, exp_atr, 1.0), np.nan),
        "vix_vix3m_prev": cboe_d["vix_vix3m_prev"],
        "vix9d_vix_prev": cboe_d["vix9d_vix_prev"],
        "vvix_prev": cboe_d["vvix_prev"],
        "skew_prev": cboe_d["skew_prev"],
        "R_volratio": r_volratio,
        "L1_rv60_bp": rv60,
        "L1_atr_bp_daily": atr_bp,
        "L4_vix_prev": G["L4_vix_prev"].values.astype(float),
        "L4_vix_pct252_prev": G["L4_vix_pct252_prev"].values.astype(float),
        "L3a_rvol_15m": G["L3a_rvol_15m"].values.astype(float),
        "L3a_rvol_1h": G["L3a_rvol_1h"].values.astype(float),
        "abs_gap_atr": np.where(np.isfinite(atr_bp) & (atr_bp > 1e-8), np.abs(G["B_gap_bp"].values.astype(float)) / np.where(atr_bp > 1e-8, atr_bp, 1.0), np.nan),
        "R_er_30": np.array([_eff(t_i, m_i, 30) for t_i, m_i in zip(E["day_idx"].values, E["minute"].values)], dtype=float),
        "R_er_60": np.array([_eff(t_i, m_i, 60) for t_i, m_i in zip(E["day_idx"].values, E["minute"].values)], dtype=float),
        "range_pos_dist": np.abs(r_pos - 0.5),
        "B_minutes_to_close": G["B_minutes_to_close"].values.astype(float),
        "L4_dow": G["L4_dow"].values.astype(float),
        **flow_d,
    }
    X = np.column_stack([feats[c] for c in INPUTS_28])
    assert X.shape == (len(E), 28)

    if include_outcomes:
        # Strictly ONLY executed in --run-real (NEVER in --dry-run!)
        daily_df = pd.read_csv(os.path.join(mm_dir, "in", "spy_daily_to2023.csv"), usecols=["date", "close"])
        daily_df["date"] = daily_df["date"].astype(str)
        if daily_df["date"].max() > MAX_DATE_SEAL:
            raise ValueError(f"SEAL violation in spy_daily_to2023.csv: {daily_df['date'].max()} > {MAX_DATE_SEAL}")
        s_close_map = dict(zip(daily_df["date"].values, daily_df["close"].values.astype(float)))
        E["S_close"] = E["date"].map(s_close_map).astype(float)
        if E["S_close"].isna().any():
            raise ValueError("Missing official S_close in spy_daily_to2023.csv for 0DTE dates")
        E["V_exp"] = np.abs(E["S_close"] - E["K"])
        E["H_cost"] = np.maximum(0.06, 0.025 * E["P_ent"])
        E["pnl_sv"] = E["P_ent"] - E["V_exp"] - E["H_cost"]
        E["pnl_lv"] = E["V_exp"] - E["P_ent"] - E["H_cost"]
        E["y_short_vol"] = (E["pnl_sv"] > 0.0).astype(int)
        E["y_long_vol"] = (E["pnl_lv"] > 0.0).astype(int)
        E["H_cost_2x"] = np.maximum(0.12, 0.050 * E["P_ent_m2"])
        E["pnl_sv_m2"] = E["P_ent_m2"] - E["V_exp"] - E["H_cost_2x"]
        E["pnl_lv_m2"] = E["V_exp"] - E["P_ent_m2"] - E["H_cost_2x"]
        E["y_short_vol_m2"] = np.where(E["has_m2"], (E["pnl_sv_m2"] > 0.0).astype(int), -1)
        E["y_long_vol_m2"] = np.where(E["has_m2"], (E["pnl_lv_m2"] > 0.0).astype(int), -1)

    diag = {
        "sessions_0dte_by_year": diag_sessions,
        "cand_rows_by_year": diag_cand_rows,
        "sync_m1_rows_by_year": diag_sync_m1,
        "sync_m2_rows_by_year": diag_sync_m2,
        "sync_m1_share_by_year": {
            y: round(diag_sync_m1[y] / diag_cand_rows[y], 4) if diag_cand_rows[y] > 0 else 0.0 for y in YEARS
        },
        "sync_m2_share_of_m1_by_year": {
            y: round(diag_sync_m2[y] / diag_sync_m1[y], 4) if diag_sync_m1[y] > 0 else 0.0 for y in YEARS
        },
        "total_0dte_sessions": int(sum(diag_sessions.values())),
        "total_cand_rows": int(sum(diag_cand_rows.values())),
        "total_sync_m1_rows": int(sum(diag_sync_m1.values())),
        "total_sync_m2_rows": int(sum(diag_sync_m2.values())),
        "missing_share_28_inputs": {c: round(float(np.isnan(feats[c]).mean()), 4) for c in INPUTS_28},
        "year_bounds": {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)},
    }
    return E, X, diag


def robust_scale(Xtr: np.ndarray, Xte: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    med = np.nanmedian(Xtr, axis=0)
    q75 = np.nanpercentile(Xtr, 75, axis=0)
    q25 = np.nanpercentile(Xtr, 25, axis=0)
    iqr = np.where((q75 - q25) > 1e-12, q75 - q25, 1.0)
    med = np.where(np.isfinite(med), med, 0.0)
    fn = lambda A: np.nan_to_num(np.clip((A - med) / iqr, -4.0, 4.0), nan=0.0, posinf=4.0, neginf=-4.0)
    return fn(Xtr), fn(Xte)


def raked_balanced_weights(yrs: np.ndarray, mins: np.ndarray, y: np.ndarray, n_iter: int = 25) -> np.ndarray:
    """Iterative proportional fitting (raking) on training rows so total weight is equal across:
    (1) each calendar year present, (2) each decision minute present, and (3) both binary classes y in {0, 1}.
    Rescaled to mean 1.0; passed with class_weight=None to BOTH LR and LGBM for exact 50/50 parity!
    """
    n = len(y)
    w = np.ones(n, dtype=float)
    uniq_y = np.unique(yrs)
    uniq_m = np.unique(mins)
    for _ in range(n_iter):
        for uy in uniq_y:
            m = yrs == uy
            s = w[m].sum()
            if s > 0:
                w[m] *= (n / len(uniq_y)) / s
        for um in uniq_m:
            m = mins == um
            s = w[m].sum()
            if s > 0:
                w[m] *= (n / len(uniq_m)) / s
        for c in (0, 1):
            m = y == c
            s = w[m].sum()
            if s > 0:
                w[m] *= (n / 2.0) / s
    w *= n / max(w.sum(), 1e-12)
    return w


def fit_predict_p1(
    Ztr: np.ndarray,
    ytr: np.ndarray,
    wtr: np.ndarray,
    Zte: np.ndarray,
    seed: int,
    return_shares: bool = False,
) -> Tuple[np.ndarray, Optional[Dict[str, Dict[str, float]]]]:
    import lightgbm as lgb
    from sklearn.linear_model import LogisticRegression

    mcs = max(50, int(0.04 * len(ytr)))
    lr = LogisticRegression(C=0.01, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(
        max_depth=2,
        num_leaves=4,
        min_child_samples=mcs,
        n_estimators=100,
        learning_rate=0.03,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        reg_lambda=25.0,
        random_state=seed,
        verbose=-1,
    )
    gb.fit(Ztr, ytr, sample_weight=wtr)
    p = 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])
    if not return_shares:
        return p, None
    c_lr = np.abs(Zte * lr.coef_[0])
    c_gb = np.abs(gb.booster_.predict(Zte, pred_contrib=True)[:, :-1])
    tot_lr = max(float(c_lr.sum(1).mean()), 1e-12)
    tot_gb = max(float(c_gb.sum(1).mean()), 1e-12)
    sh = {
        "lr": {g: float(c_lr[:, idx].sum(1).mean() / tot_lr) for g, idx in GROUP_IDX.items()},
        "gb": {g: float(c_gb[:, idx].sum(1).mean() / tot_gb) for g, idx in GROUP_IDX.items()},
    }
    return p, sh


def _quantiles(arr: np.ndarray) -> Dict[str, float]:
    a = arr[np.isfinite(arr)]
    if len(a) == 0:
        return {}
    qs = np.percentile(a, [0, 10, 25, 50, 75, 90, 100])
    return {
        "count": int(len(a)),
        "mean": round(float(a.mean()), 5),
        "min": round(float(qs[0]), 5),
        "p10": round(float(qs[1]), 5),
        "p25": round(float(qs[2]), 5),
        "median": round(float(qs[3]), 5),
        "p75": round(float(qs[4]), 5),
        "p90": round(float(qs[5]), 5),
        "max": round(float(qs[6]), 5),
    }


def run_dry_run(mm_dir: str, opts_dir: str, flow_path: str, cboe_path: str, out_dir: str) -> None:
    """Strictly outcome-free dry run: ZERO labels, ZERO V_exp, ZERO real AUCs, ZERO P&L!"""
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    _P("=== Stage 4 P1 (0DTE Synchronized Straddle) OUTCOME-FREE DRY RUN ===")
    _P("    (ZERO S_close exit reads, ZERO labels, ZERO real AUCs, ZERO P&L)")
    E, X, diag = build_p1_dataset(mm_dir, opts_dir, flow_path, cboe_path, include_outcomes=False)

    # Hard assertions verifying ZERO outcome columns exist in E
    for forbidden in ("S_close", "V_exp", "pnl_sv", "pnl_lv", "y_short_vol", "y_long_vol"):
        assert forbidden not in E.columns, f"Dry-run must not contain outcome column {forbidden}"
    assert E["date"].max() <= MAX_DATE_SEAL
    assert "run_stage2_v2_swing" not in sys.modules

    _P("\n--- 1. Eligible 0DTE Sessions & Sync-Filter Pass Rates per Year ---")
    _P(f"{'Year':>6s} | {'0DTE Sess':>9s} | {'Cand Rows':>9s} | {'Sync m&m+1':>10s} | {'Pass %':>7s} | {'Sync m+2':>8s} | {'m+2/m+1 %':>9s}")
    for y in YEARS:
        _P(
            f"{y:>6s} | {diag['sessions_0dte_by_year'][y]:9d} | {diag['cand_rows_by_year'][y]:9d} | "
            f"{diag['sync_m1_rows_by_year'][y]:10d} | {100 * diag['sync_m1_share_by_year'][y]:6.1f}% | "
            f"{diag['sync_m2_rows_by_year'][y]:8d} | {100 * diag['sync_m2_share_of_m1_by_year'][y]:8.1f}%"
        )
    tot_p1 = 100.0 * diag["total_sync_m1_rows"] / max(diag["total_cand_rows"], 1)
    tot_p2 = 100.0 * diag["total_sync_m2_rows"] / max(diag["total_sync_m1_rows"], 1)
    _P(
        f"{'TOTAL':>6s} | {diag['total_0dte_sessions']:9d} | {diag['total_cand_rows']:9d} | "
        f"{diag['total_sync_m1_rows']:10d} | {tot_p1:6.1f}% | {diag['total_sync_m2_rows']:8d} | {tot_p2:8.1f}%"
    )
    h1_rows = sum(diag["sync_m1_rows_by_year"][y] for y in ("2016", "2017", "2018", "2019"))
    h2_rows = sum(diag["sync_m1_rows_by_year"][y] for y in ("2020", "2021", "2022", "2023"))
    _P(f"  Half-sample synced rows: 2016-2019 = {h1_rows:,} | 2020-2023 = {h2_rows:,}")
    _P(f"  Synced rows by decision minute: {E['minute'].value_counts().sort_index().to_dict()}")

    im_q = _quantiles(E["IM_m"].values)
    pent_q = _quantiles(E["P_ent"].values)
    pent2_q = _quantiles(E["P_ent_m2"].values)
    _P("\n--- 2. Distributions of IM_m (fraction), P_ent ($), and P_ent_m2 ($) ---")
    _P(f"  IM_m    : {im_q}")
    _P(f"  P_ent   : {pent_q}")
    _P(f"  P_ent_m2: {pent2_q}")

    mv_open = float(E["strike_moved_m1_open"].mean())
    mv_close = float(E["strike_moved_m1_close"].mean())
    mv_by_yr = E.groupby(E["date"].str[:4])[["strike_moved_m1_open", "strike_moved_m1_close"]].mean().round(4).to_dict()
    _P("\n--- 3. Share of Synced Rows Where Nearest Strike Moved Between Bar m and Bar m+1 ---")
    _P(f"  vs bar m+1 open : {100 * mv_open:.2f}% ({int(E['strike_moved_m1_open'].sum())}/{len(E)})")
    _P(f"  vs bar m+1 close: {100 * mv_close:.2f}% ({int(E['strike_moved_m1_close'].sum())}/{len(E)})")
    _P(f"  by year (m+1 open): {mv_by_yr['strike_moved_m1_open']}")

    _P("\n--- 4. Schema & Missing-Share Check (28 Causal Inputs) ---")
    _P(f"  E shape={E.shape}, X shape={X.shape}, date range=[{E['date'].min()}, {E['date'].max()}]")
    _P(f"  E columns: {list(E.columns)}")
    _P(f"  INPUTS_28 ({len(INPUTS_28)}): {INPUTS_28}")
    _P(f"  Missing share per input: {diag['missing_share_28_inputs']}")

    # 5. Synthetic-label unit test (raking, robust scaling, LR & LGBM parity, multi-leaf check)
    _P("\n--- 5. Synthetic-Label Pipeline Check (Raking, Balance, LGBM Splits) ---")
    rng = np.random.default_rng(2026)
    y_syn = (rng.uniform(size=len(E)) < 0.62).astype(int)  # asymmetric synthetic base rate (62/38 like VRP)
    yrs_arr = E["date"].str[:4].values
    mins_arr = E["minute"].values
    w_syn = raked_balanced_weights(yrs_arr, mins_arr, y_syn)
    yr_sums = {y: round(float(w_syn[yrs_arr == y].sum()), 4) for y in YEARS}
    m_sums = {int(m): round(float(w_syn[mins_arr == m].sum()), 4) for m in sorted(set(mins_arr))}
    c_sums = {c: round(float(w_syn[y_syn == c].sum()), 4) for c in (0, 1)}
    assert abs(c_sums[0] - c_sums[1]) < 1e-3, f"Class mass imbalance: {c_sums}"
    Ztr, _ = robust_scale(X, X)
    assert np.all(np.isfinite(Ztr)) and float(np.max(np.abs(Ztr))) <= 4.0 + 1e-12
    p_syn, sh_syn = fit_predict_p1(Ztr, y_syn, w_syn, Ztr, seed=42, return_shares=True)
    assert np.all(np.isfinite(p_syn))
    _P(f"  Raked year weight sums : {yr_sums}")
    _P(f"  Raked min weight sums  : {m_sums}")
    _P(f"  Raked class weight sums: {c_sums} (exact 50/50!)")
    _P(f"  Synthetic balanced mean pred={p_syn.mean():.4f}, min_child_samples={max(50, int(0.04 * len(y_syn)))}, shares={sh_syn}")

    report = {
        "mode": "OUTCOME_FREE_DRY_RUN",
        "seal_max_date": E["date"].max(),
        "diag": {k: v for k, v in diag.items() if k != "year_bounds"},
        "half_sample_rows": {"2016_2019": h1_rows, "2020_2023": h2_rows},
        "rows_by_minute": {int(k): int(v) for k, v in E["minute"].value_counts().sort_index().items()},
        "IM_m_dist": im_q,
        "P_ent_dist": pent_q,
        "P_ent_m2_dist": pent2_q,
        "strike_moved_m1_open_pct": round(100 * mv_open, 3),
        "strike_moved_m1_close_pct": round(100 * mv_close, 3),
        "strike_moved_by_year": mv_by_yr,
        "inputs_28": INPUTS_28,
        "synthetic_check": {"year_sums": yr_sums, "min_sums": m_sums, "class_sums": c_sums, "mean_pred": round(float(p_syn.mean()), 4)},
        "elapsed_s": round(time.time() - t0, 1),
    }
    rep_path = os.path.join(out_dir, "P1_dryrun_report_v1.json")
    with open(rep_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    _P(f"\n=== DRY RUN COMPLETE in {time.time() - t0:.1f}s -> {rep_path} ===")


def _judge_p1(y: np.ndarray, p: np.ndarray, dates: np.ndarray, level: float = 0.975, n_boot: int = 2000, seed: int = 7) -> Dict[str, Any]:
    from sklearn.metrics import roc_auc_score

    auc = float(roc_auc_score(y, p))
    ud, inv = np.unique(dates, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    st = np.searchsorted(inv[order], np.arange(len(ud)))
    en = np.r_[st[1:], len(inv)]
    rng = np.random.default_rng(seed)
    boots: List[float] = []
    for _ in range(n_boot):
        idx = np.concatenate([order[st[k] : en[k]] for k in rng.integers(0, len(ud), len(ud))])
        if len(np.unique(y[idx])) == 2:
            boots.append(float(roc_auc_score(y[idx], p[idx])))
    lo, hi = np.percentile(boots, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    yrs = np.array([str(d)[:4] for d in dates])
    per_yr = {
        yy: round(float(roc_auc_score(y[yrs == yy], p[yrs == yy])), 4)
        for yy in YEARS
        if int((yrs == yy).sum()) > 0 and len(np.unique(y[yrs == yy])) == 2
    }
    m_h1 = np.isin(yrs, ["2016", "2017", "2018", "2019"])
    m_h2 = np.isin(yrs, ["2020", "2021", "2022", "2023"])
    auc_h1 = round(float(roc_auc_score(y[m_h1], p[m_h1])), 4) if len(np.unique(y[m_h1])) == 2 else float("nan")
    auc_h2 = round(float(roc_auc_score(y[m_h2], p[m_h2])), 4) if len(np.unique(y[m_h2])) == 2 else float("nan")
    return {
        "n": int(len(y)),
        "base_rate": round(float(y.mean()), 4),
        "auc_oos": round(auc, 4),
        "ci": [round(float(lo), 4), round(float(hi), 4)],
        "ci_level": level,
        "mean_per_year": round(float(np.mean(list(per_yr.values()))), 4),
        "years_above_050": int(sum(v > 0.50 for v in per_yr.values())),
        "years_above_053": int(sum(v > 0.53 for v in per_yr.values())),
        "auc_by_year": per_yr,
        "auc_2016_2019": auc_h1,
        "auc_2020_2023": auc_h2,
    }


def _run_cpcv_head(
    X: np.ndarray,
    y: np.ndarray,
    dates: np.ndarray,
    day_idx: np.ndarray,
    mins: np.ndarray,
    year_bounds: Dict[int, Tuple[int, int]],
    seed_base: int = 42,
) -> Tuple[np.ndarray, float, Dict[str, Dict[str, float]]]:
    from antigravity_replay.a100_run_wave1 import build_k8_paths, calendar_year_cpcv_masks
    from sklearn.metrics import roc_auc_score

    splits, _ = build_k8_paths()
    yrs = np.array([str(d)[:4] for d in dates])
    preds = np.full((len(y), len(splits)), np.nan, dtype=float)
    shares: List[Dict[str, Dict[str, float]]] = []

    for s_i, sp in enumerate(splits):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        tri, tei = np.where(tr)[0], np.where(te)[0]
        Ztr, Zte = robust_scale(X[tri], X[tei])
        wtr = raked_balanced_weights(yrs[tri], mins[tri], y[tri])
        p_te, sh = fit_predict_p1(Ztr, y[tri], wtr, Zte, seed=seed_base + s_i, return_shares=True)
        preds[tei, s_i] = p_te
        if sh is not None:
            shares.append(sh)

    p_oos = np.nanmean(preds, axis=1)
    assert np.all(np.isfinite(p_oos)) and (np.isfinite(preds).sum(1) == 7).all()

    Zall, _ = robust_scale(X, X)
    wall = raked_balanced_weights(yrs, mins, y)
    p_in, _ = fit_predict_p1(Zall, y, wall, Zall, seed=seed_base, return_shares=False)
    auc_in = float(roc_auc_score(y, p_in))
    avg_sh = {
        m: {g: round(float(np.mean([s[m][g] for s in shares])), 4) for g in GROUP_IDX}
        for m in ("lr", "gb")
    }
    return p_oos, auc_in, avg_sh


def run_real_fastgate(mm_dir: str, opts_dir: str, flow_path: str, cboe_path: str, out_dir: str) -> None:
    """Real 2016-23 fast gate + Kill Tests (a) and (b). DO NOT RUN until Claude audits code + dry run!"""
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    E, X, diag = build_p1_dataset(mm_dir, opts_dir, flow_path, cboe_path, include_outcomes=True)
    yb = diag["year_bounds"]
    results: Dict[str, Any] = {
        "prereg": "PREREG_STAGE4_P1_0dte-straddle_v1.md",
        "rows_per_year_sync_m1": diag["sync_m1_rows_by_year"],
        "rows_per_year_sync_m2": diag["sync_m2_rows_by_year"],
        "heads": {},
    }

    m2_mask = E["has_m2"].values.astype(bool)
    for head, y_col, y_m2_col in (
        ("short_vol", "y_short_vol", "y_short_vol_m2"),
        ("long_vol", "y_long_vol", "y_long_vol_m2"),
    ):
        y = E[y_col].values.astype(int)
        p_oos, auc_in, sh = _run_cpcv_head(X, y, E["date"].values, E["day_idx"].values.astype(int), E["minute"].values, yb)
        r = _judge_p1(y, p_oos, E["date"].values)
        r["auc_in_sample"] = round(auc_in, 4)
        r["is_oos_gap"] = round(r["auc_in_sample"] - r["auc_oos"], 4)
        q = pd.qcut(pd.Series(p_oos).rank(method="first"), 10, labels=False)
        dec = pd.Series(y).groupby(q).mean()
        r["top10_win"] = round(float(dec.iloc[-1]), 4)
        r["bottom10_win"] = round(float(dec.iloc[0]), 4)
        r["group_shares"] = sh

        # Kill Test (a): m+2 delayed entry + 2x haircut
        Em2 = E.loc[m2_mask].reset_index(drop=True)
        Xm2 = X[m2_mask]
        ym2 = Em2[y_m2_col].values.astype(int)
        p_m2, auc_in_m2, _ = _run_cpcv_head(
            Xm2, ym2, Em2["date"].values, Em2["day_idx"].values.astype(int), Em2["minute"].values, yb
        )
        rm2 = _judge_p1(ym2, p_m2, Em2["date"].values)
        rm2["auc_in_sample"] = round(auc_in_m2, 4)
        rm2["is_oos_gap"] = round(rm2["auc_in_sample"] - rm2["auc_oos"], 4)
        drop_a = round(r["auc_oos"] - rm2["auc_oos"], 4)
        kill_a_pass = bool(drop_a <= 0.03 and rm2["auc_oos"] >= 0.58)
        kill_b_pass = bool(r["auc_2016_2019"] >= 0.58 and r["auc_2020_2023"] >= 0.58)
        passed = bool(
            r["auc_oos"] >= 0.60
            and r["ci"][0] > 0.54
            and r["years_above_053"] >= 6
            and kill_a_pass
            and kill_b_pass
        )
        r["kill_test_a_m2_2x"] = {**rm2, "auc_drop_vs_primary": drop_a, "PASS": kill_a_pass}
        r["kill_test_b_halves"] = {"2016_2019": r["auc_2016_2019"], "2020_2023": r["auc_2020_2023"], "PASS": kill_b_pass}
        r["PASS"] = passed
        results["heads"][head] = r

        pd.DataFrame(
            dict(date=E["date"].values, minute=E["minute"].values, K=E["K"].values, y=y, p_oos=p_oos)
        ).to_parquet(os.path.join(out_dir, f"P1_{head}_oos_v1.parquet"), index=False)
        pd.DataFrame(
            dict(date=Em2["date"].values, minute=Em2["minute"].values, K=Em2["K"].values, y=ym2, p_oos=p_m2)
        ).to_parquet(os.path.join(out_dir, f"P1_{head}_m2_2x_oos_v1.parquet"), index=False)

        _P(
            f"[P1 {head:9s}] OOS={r['auc_oos']:.4f} {r['ci']} | mean_yr={r['mean_per_year']:.4f} | "
            f"h1={r['auc_2016_2019']:.4f} h2={r['auc_2020_2023']:.4f} | IS={r['auc_in_sample']:.4f} (gap {r['is_oos_gap']:+.4f}) | "
            f"m2_2x={rm2['auc_oos']:.4f} (drop {drop_a:+.4f}, killA={kill_a_pass}, killB={kill_b_pass}) | PASS={passed}"
        )

    results["ledger_added"] = 4
    results["elapsed_s"] = round(time.time() - t0, 1)
    with open(os.path.join(out_dir, "P1_summary_v1.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
    _P(f"Done in {time.time() - t0:.1f}s")


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 4 P1 — Synchronized 0DTE ATM Straddle")
    ap.add_argument("--mm-dir", default="/home/replay/mm")
    ap.add_argument("--opts-dir", default="/home/replay/spy_opts")
    ap.add_argument("--flow-path", default=None)
    ap.add_argument("--cboe-path", default=None)
    ap.add_argument("--out-dir", default="/home/replay/mm/stage4_P1_out")
    ap.add_argument("--dry-run", action="store_true", help="Outcome-free dry run only (ZERO labels/AUCs/P&L)")
    ap.add_argument("--run-real", action="store_true", help="Run real 2016-23 fast gate (ONLY after Claude audit + owner word)")
    args = ap.parse_args()

    if args.mm_dir not in sys.path:
        sys.path.insert(0, args.mm_dir)
    flow_path = args.flow_path or os.path.join(args.mm_dir, "in", "options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet")
    cboe_path = args.cboe_path or os.path.join(args.mm_dir, "in", "cboe_vol_daily_to2023_v1.parquet")

    if args.run_real and not args.dry_run:
        run_real_fastgate(args.mm_dir, args.opts_dir, flow_path, cboe_path, args.out_dir)
    else:
        run_dry_run(args.mm_dir, args.opts_dir, flow_path, cboe_path, args.out_dir)


if __name__ == "__main__":
    main()
