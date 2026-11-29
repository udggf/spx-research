"""Stage 5 Wave 1 — Layer 1-9 0DTE Real-NBBO Strategy Discovery Engine (DESIGN 2016-2021 ONLY!).

Hard seals:
  - Physically refuses any opra_0dte date > '2021-12-31' during Wave 1 discovery (`2022-2023` stays 100% SEALED!).
  - Every strike chosen strictly inside [k0 - 2, k0 + 2] around entry spot (guaranteed present in plan_pad2.json, zero selection bias).
  - Real Databento OPRA cbbo-1m bid/ask execution: sell at bid_px_00, buy at ask_px_00, $0.70/contract/leg commission.
  - Minute-by-minute causal L9 stops & profit takes checked at minute s, filled at minute s+1 real NBBO; hard flat at 15:55 ET.

Runs on train2:
  /home/replay/mm/venv/bin/python -u stage5_0dte_L1L9_wave1_v1.py --mm-dir /home/replay/mm
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

DESIGN_YEARS = [str(y) for y in range(2016, 2022)]
DESIGN_MAX_DATE = "2021-12-31"
NS = 392
COMM_LEG = 0.007  # $0.70 / contract = $0.007 / share
MIN_BID = 0.05
EXIT_STAMP = 15 * 60 + 55 - 570  # 385 (15:55 ET)
EXIT_LOOKBACK = 5


def _P(*a: Any) -> None:
    print(*a, flush=True)


def _ok_q(b: float, a: float) -> bool:
    return bool(np.isfinite(b) and np.isfinite(a) and a > 0.0 and a >= b and b >= 0.0)


def _get_q(B: np.ndarray, A: np.ndarray, ty: int, j: int, s: int, back: int = 0) -> Optional[Tuple[float, float]]:
    lo = max(0, s - back)
    for q in range(s, lo - 1, -1):
        b, a = float(B[ty, j, q]), float(A[ty, j, q])
        if _ok_q(b, a):
            return b, a
    return None


def _load_opra_day(optd: str, date: str) -> Optional[Dict[str, Any]]:
    if date > DESIGN_MAX_DATE:
        raise ValueError(f"SEAL VIOLATION: Wave 1 design attempted to read {date} > {DESIGN_MAX_DATE}")
    fp = os.path.join(optd, f"{date}.parquet")
    if not os.path.exists(fp):
        return None
    d = pd.read_parquet(fp, columns=["bid_px_00", "ask_px_00", "symbol"])
    if d.empty:
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    if not ok.any():
        return None
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    B = np.full((2, len(K), NS), np.nan, np.float32)
    A = np.full((2, len(K), NS), np.nan, np.float32)
    B[typ[ok], ki, si[ok]] = d["bid_px_00"].values[ok].astype(np.float32)
    A[typ[ok], ki, si[ok]] = d["ask_px_00"].values[ok].astype(np.float32)
    return dict(K=K, B=B, A=A)


def _load_layers_and_flow(mm_dir: str, expiry_days: List[str]) -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    """Load frozen Layers 1-4 + L3f options flow for all target entry minutes on 2016-2021 expiry days."""
    from l3f_orderflow_v1 import FLOW_COLS, FlowState

    target_mins = [599, 629, 689, 779, 839, 869]
    exp_set = set(expiry_days)

    def _lb(blk: str, cols: List[str]) -> pd.DataFrame:
        parts = []
        for y in DESIGN_YEARS:
            df = pd.read_parquet(os.path.join(mm_dir, "out", "full", blk, f"{y}.parquet"), columns=["date", "minute"] + cols)
            df["date"] = df["date"].astype(str)
            df["minute"] = df["minute"].astype(int)
            parts.append(df[df["minute"].isin(target_mins)])
        return pd.concat(parts, ignore_index=True)

    base = _lb("base", ["B_ffill", "B_half_day", "B_gap_bp", "B_close", "B_hi_sofar", "B_lo_sofar", "B_vwap_hlc3"])
    l1 = _lb("L1", ["L1_state_15m", "L1_state_1h", "L1_state_daily", "L1_ruleA_15m", "L1_ruleA_1h", "L1_rv60_bp", "L1_atr_bp_daily"])
    l2 = _lb("L2", ["L2_ORH_d_bp", "L2_ORL_d_bp", "L2_PDH_d_bp", "L2_PDL_d_bp", "L2_POC_d_bp", "L2_VAH_d_bp", "L2_VAL_d_bp"])
    l3a = _lb("L3a", ["L3a_rvol_15m", "L3a_rvol_1h"])
    l4 = _lb("L4", ["L4_vix_prev", "L4_vix_pct252_prev", "L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow"])

    M = (
        base.merge(l1, on=["date", "minute"], validate="one_to_one")
        .merge(l2, on=["date", "minute"], validate="one_to_one")
        .merge(l3a, on=["date", "minute"], validate="one_to_one")
        .merge(l4, on=["date", "minute"], validate="one_to_one")
    )
    # Causal 20-day TOD median R_volratio computed over ALL 2016-2021 trading days BEFORE filtering to expiry days
    pv = M.pivot_table(index="date", columns="minute", values="L1_rv60_bp")
    med = pv.copy() * np.nan
    for c in pv.columns:
        s = pv[c].dropna()
        med.loc[s.index, c] = s.shift(1).rolling(20, min_periods=20).median().values
    M["R_volratio"] = [
        float(rv / med.at[d, m]) if (d in med.index and m in med.columns and np.isfinite(med.at[d, m]) and med.at[d, m] > 0) else np.nan
        for d, m, rv in zip(M["date"].values, M["minute"].values, M["L1_rv60_bp"].values)
    ]

    # Filter strictly to 2016-2021 expiry days & non-half-days
    M = M[M["date"].isin(exp_set) & (M["B_half_day"] == 0)].reset_index(drop=True)

    # Merge day flags (up_prev, vthird) from playbook_K_day_flags_v1.csv
    fl_d = pd.read_csv(os.path.join(mm_dir, "in", "playbook_K_day_flags_v1.csv"))
    fl_d["date"] = fl_d["date"].astype(str)
    M = M.merge(fl_d[["date", "known200", "up_prev", "vthird"]], on="date", how="left")

    # Add causal L3f options order flow at every target minute
    flow_path = os.path.join(mm_dir, "in", "options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet")
    FS = FlowState(flow_path, max_date="2023-12-31")
    flw = FS.feats(M["date"].values, M["minute"].values - 570)
    for idx_c, cname in enumerate(FLOW_COLS):
        M[cname] = flw[:, idx_c]

    # SPY 1m closes for intrinsic fallbacks (2016-2021 only)
    pan = pd.read_parquet(os.path.join(mm_dir, "in", "spy_1m_2016_2023_panel.parquet"), columns=["d", "m", "close"])
    pan["d"] = pan["d"].astype(str)
    pan = pan[pan["d"].isin(exp_set)]
    spy_c: Dict[str, np.ndarray] = {}
    for d, g in pan.groupby("d"):
        arr = np.full(NS, np.nan, np.float32)
        si = g["m"].values.astype(int) - 570
        ok = (si >= 0) & (si < NS)
        arr[si[ok]] = g["close"].values[ok].astype(np.float32)
        spy_c[str(d)] = arr
    return M, spy_c


def _sim_structure(
    st: Dict[str, Any],
    spy_arr: np.ndarray,
    spot_ent: float,
    e_stamp: int,
    legs_spec: List[Tuple[int, int, int]],  # [(type 0=C/1=P, strike_offset in [-2..2], side +1=long/-1=short)]
    is_credit: bool,
    width: Optional[float] = None,
    pt_frac: Optional[float] = None,
    sl_mult: Optional[float] = None,
    extra_slip_leg: float = 0.0,
) -> Optional[Dict[str, Any]]:
    """Simulate a 1-leg or 2-leg 0DTE structure with real OPRA NBBO quotes, causal L9 stops/PT, and 15:55 flat."""
    K, B, A = st["K"], st["B"], st["A"]
    k0 = int(np.floor(spot_ent + 0.5))
    legs = [(ty, k0 + off, sd) for ty, off, sd in legs_spec]
    jj = [int(np.searchsorted(K, k)) for _, k, _ in legs]
    if any(j >= len(K) or K[j] != k for j, (_, k, _) in zip(jj, legs)):
        return None

    # Entry fill at e_stamp real NBBO (strictly zero lookback at entry!)
    qe = [_get_q(B, A, ty, j, e_stamp, 0) for (ty, _, _), j in zip(legs, jj)]
    if any(q is None for q in qe):
        return None
    # Require minimum bid on short legs (and ask > 0 on long legs)
    for q, (_, _, sd) in zip(qe, legs):
        if sd < 0 and q[0] < MIN_BID:
            return None
        if sd > 0 and q[1] < 0.01:
            return None

    # Signed entry cashflow per share (positive = credit received, negative = debit paid)
    entry_cf = 0.0
    entry_mid = 0.0
    for (b, a), (_, _, sd) in zip(qe, legs):
        if sd < 0:
            entry_cf += (b - extra_slip_leg)
        else:
            entry_cf -= (a + extra_slip_leg)
        entry_mid += (-sd) * 0.5 * (b + a)

    if is_credit:
        if entry_cf < 0.05:
            return None
        if width is not None and (width - entry_cf) < 0.05:
            return None
        risk_sh = (width - entry_cf) if width is not None else max(entry_cf * (sl_mult if sl_mult else 3.0), 1.0)
    else:
        debit_in = -entry_cf
        if debit_in < 0.05:
            return None
        if width is not None and debit_in >= width - 0.05:
            return None
        risk_sh = debit_in

    # Helper: compute real NBBO close cost/value at stamp `s`
    def _close_at(s: int, lookback: int, final_exit: bool) -> Optional[Tuple[float, float, int]]:
        """Returns (exit_cf_per_share, exit_mid_cf_per_share, n_legs_traded_at_exit)."""
        qx = [_get_q(B, A, ty, j, s, lookback) for (ty, _, _), j in zip(legs, jj)]
        sp_s = float(spy_arr[min(s, NS - 1)])
        if not np.isfinite(sp_s):
            sp_s = float(spy_arr[max(0, min(s - 1, NS - 1))])
        if any(q is None for q in qx):
            if not final_exit:
                return None
            # Final 15:55 conservative intrinsic fallback for any leg missing quote in 15:50-15:55
            qx_f = []
            for q, (ty, k_v, sd) in zip(qx, legs):
                if q is not None:
                    qx_f.append(q)
                else:
                    intr = max(0.0, sp_s - k_v) if ty == 0 else max(0.0, k_v - sp_s)
                    qx_f.append((max(0.0, intr - 0.02), intr + 0.03))
            qx = qx_f

        ex_cf = 0.0
        ex_mid = 0.0
        n_tr = 0
        for (b, a), (_, _, sd) in zip(qx, legs):
            if sd < 0:  # buy back short at ask
                ex_cf -= (a + extra_slip_leg)
                n_tr += 1
            else:  # sell long at bid if bid > 0; else leave worthless ($0 exit comm)
                if b > 0.0:
                    ex_cf += max(0.0, b - extra_slip_leg)
                    n_tr += 1
            ex_mid += sd * 0.5 * (b + a)

        # Defined-risk vertical spread cap at final exit (Amendment 1 from playbook_K: never pay > width on 2-leg same-type spread)
        if final_exit and width is not None and len(legs) == 2 and legs[0][0] == legs[1][0]:
            if is_credit and (-ex_cf) > width:
                ex_cf = -width
                n_tr = 0
            elif (not is_credit) and ex_cf > width:
                ex_cf = width
                n_tr = 0
        return ex_cf, ex_mid, n_tr

    exit_stamp_used = EXIT_STAMP
    exit_reason = "time_1555"
    # Minute-by-minute causal L9 stop-loss / profit-take check (checked at s, filled at s+1!)
    if pt_frac is not None or sl_mult is not None:
        for s in range(e_stamp + 1, EXIT_STAMP - 1):
            c_chk = _close_at(s, lookback=0, final_exit=False)
            if c_chk is None:
                continue
            cur_pnl = entry_cf + c_chk[0]  # real NBBO mark-to-close before comm
            hit_sl = False
            hit_pt = False
            if is_credit:
                if sl_mult is not None and (-c_chk[0]) >= sl_mult * entry_cf:
                    hit_sl = True
                elif pt_frac is not None and cur_pnl >= pt_frac * entry_cf:
                    hit_pt = True
            else:
                deb_in = -entry_cf
                if sl_mult is not None and cur_pnl <= -sl_mult * deb_in:
                    hit_sl = True
                elif pt_frac is not None and cur_pnl >= pt_frac * deb_in:
                    hit_pt = True
            if hit_sl or hit_pt:
                exit_stamp_used = s + 1  # conservative 1-minute reaction lag!
                exit_reason = "stop" if hit_sl else "pt"
                break

    final_res = _close_at(exit_stamp_used, lookback=EXIT_LOOKBACK if exit_reason == "time_1555" else 2, final_exit=True)
    if final_res is None:
        return None
    ex_cf, ex_mid, n_exit_tr = final_res
    comm_sh = COMM_LEG * (len(legs) + n_exit_tr)
    pnl_sh = entry_cf + ex_cf - comm_sh
    pnl_mid_sh = entry_mid + ex_mid
    return dict(
        pnl_usd=pnl_sh * 100.0,
        pnl_mid_usd=pnl_mid_sh * 100.0,
        cost_usd=(pnl_mid_sh - pnl_sh) * 100.0,
        risk_usd=risk_sh * 100.0,
        ret_risk=pnl_sh / max(risk_sh, 0.05),
        entry_cf_usd=entry_cf * 100.0,
        exit_reason=exit_reason,
    )


def _score_trades(trades: List[Dict[str, Any]]) -> Dict[str, Any]:
    if len(trades) < 15:
        return dict(n=len(trades), passed=False)
    df = pd.DataFrame(trades)
    r = df["ret_risk"].values.astype(float)
    p = df["pnl_usd"].values.astype(float)
    pm = df["pnl_mid_usd"].values.astype(float)
    yrs = df["yr"].values
    rng = np.random.default_rng(7)
    # Day-block bootstrap (1 trade/day max, 4000 resamples)
    boots = r[rng.integers(0, len(r), (4000, len(r)))].mean(1)
    lo95 = float(np.percentile(boots, 5))
    ex2 = np.sort(r)[:-2]
    by_y = df.groupby("yr")["ret_risk"].agg(["count", "sum", "mean"])
    yrs_pos = int((by_y["sum"] > 0).sum())
    n_yrs = int(len(by_y))
    passed = bool(len(r) >= 40 and r.mean() > 0 and lo95 > 0 and ex2.mean() > 0 and yrs_pos >= 5)
    return dict(
        n=int(len(r)),
        win_rate=round(float((r > 0).mean()), 3),
        mean_usd=round(float(p.mean()), 2),
        mid_usd=round(float(pm.mean()), 2),
        cost_usd=round(float((pm - p).mean()), 2),
        mean_ret_pct=round(float(r.mean() * 100), 2),
        lo95_pct=round(float(lo95 * 100), 2),
        ex2_pct=round(float(ex2.mean() * 100), 2),
        tot_ret_pct=round(float(r.sum() * 100), 1),
        worst_pct=round(float(r.min() * 100), 1),
        yrs_pos=f"{yrs_pos}/{n_yrs}",
        by_yr={str(k): round(float(v["sum"] * 100), 1) for k, v in by_y.iterrows()},
        passed=passed,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mm-dir", default="/home/replay/mm")
    ap.add_argument("--out-dir", default="/home/replay/mm/out/stage5_0dte_w1")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()

    optd = os.path.join(args.mm_dir, "in", "opra_0dte")
    days = sorted(f[:-8] for f in os.listdir(optd) if f.endswith(".parquet") and f[:4] <= "2021")
    assert max(days) <= DESIGN_MAX_DATE
    _P(f"=== Stage 5 Wave 1: 0DTE Layer 1-9 Discovery (DESIGN 2016-2021 ONLY: {len(days)} expiry days) ===")

    M, spy_c = _load_layers_and_flow(args.mm_dir, days)
    M_by_dm = M.set_index(["date", "minute"])
    _P(f"Loaded Layers 1-4 + L3f flow ({len(M):,} rows) in {time.time() - t0:.1f}s; loading OPRA NBBO quotes...")

    opra_cache: Dict[str, Dict[str, Any]] = {}
    for d in days:
        st = _load_opra_day(optd, d)
        if st is not None:
            opra_cache[d] = st
    _P(f"Loaded {len(opra_cache)} OPRA 0DTE quote days in {time.time() - t0:.1f}s")

    # Define structured Layer 1-9 candidate battery across Families F1-F5
    # Each candidate: (name, family, minute, condition_fn(row)->dir (+1 bull, -1 bear, 0 neutral/straddle, None skip),
    #                  legs_fn(dir)->(legs_spec, is_credit, width), pt_frac, sl_mult)
    def _c_all(r): return 0
    def _c_up(r): return 0 if (r.known200 and r.up_prev) else None
    def _c_up_lowmid(r): return 0 if (r.known200 and r.up_prev and r.vthird in (0, 1)) else None
    def _c_up_mid(r): return 0 if (r.known200 and r.up_prev and r.vthird == 1) else None
    def _c_quiet_inOR(r):
        if not (np.isfinite(r.R_volratio) and r.R_volratio < 1.0): return None
        if not (np.isfinite(r.L2_ORH_d_bp) and np.isfinite(r.L2_ORL_d_bp) and r.L2_ORH_d_bp <= 0 and r.L2_ORL_d_bp >= 0): return None
        return 0
    def _c_up_quiet(r):
        return 0 if (r.known200 and r.up_prev and np.isfinite(r.R_volratio) and r.R_volratio < 1.05) else None

    # Directional Layer 1-4 conditions
    def _d_up_bull(r): return 1 if (r.known200 and r.up_prev) else None
    def _d_up_vwap(r): return 1 if (r.known200 and r.up_prev and r.B_close > r.B_vwap_hlc3) else None
    def _d_up_flow_pos(r): return 1 if (r.known200 and r.up_prev and np.isfinite(r.F_spy_np_sess) and r.F_spy_np_sess > 0.05) else None
    def _d_up_vwap_flow(r): return 1 if (r.known200 and r.up_prev and r.B_close > r.B_vwap_hlc3 and np.isfinite(r.F_spy_np_sess) and r.F_spy_np_sess > 0.0) else None
    def _d_up_dip(r): return 1 if (r.known200 and r.up_prev and (r.B_gap_bp < -15 or r.B_close < r.B_vwap_hlc3)) else None
    def _d_flow_2side(r):
        if not np.isfinite(r.F_spy_np_sess): return None
        if r.F_spy_np_sess > 0.08: return 1
        if r.F_spy_np_sess < -0.08: return -1
        return None
    def _d_flow_trend_2side(r):
        if not np.isfinite(r.F_spy_np_sess): return None
        if r.F_spy_np_sess > 0.05 and r.B_close > r.B_vwap_hlc3 and r.L1_state_15m >= 0: return 1
        if r.F_spy_np_sess < -0.05 and r.B_close < r.B_vwap_hlc3 and r.L1_state_15m <= 0: return -1
        return None
    def _d_orb_flow_breakout(r):
        if not (np.isfinite(r.L2_ORH_d_bp) and np.isfinite(r.L2_ORL_d_bp) and np.isfinite(r.F_spy_np_sess)): return None
        if r.L2_ORH_d_bp > 0 and r.F_spy_np_sess > 0.08 and r.L1_state_15m > 0: return 1
        if r.L2_ORL_d_bp < 0 and r.F_spy_np_sess < -0.08 and r.L1_state_15m < 0: return -1
        return None
    def _d_orb_vol_breakout(r):
        if not (np.isfinite(r.L2_ORH_d_bp) and np.isfinite(r.L2_ORL_d_bp) and np.isfinite(r.R_volratio)): return None
        if r.R_volratio < 1.15: return None
        if r.L2_ORH_d_bp > 0 and r.L1_state_15m > 0: return 1
        if r.L2_ORL_d_bp < 0 and r.L1_state_15m < 0: return -1
        return None
    def _d_f_flow_surge(r):
        if not (np.isfinite(r.F_spy_np_sess) and np.isfinite(r.F_spy_np_15m)): return None
        if r.F_spy_np_sess > 0.12 and r.F_spy_np_15m > 0.10: return 1
        if r.F_spy_np_sess < -0.12 and r.F_spy_np_15m < -0.10: return -1
        return None

    # Instrument builders (ALL strictly within [-2, +2])
    def _inst_straddle(_): return ([(0, 0, -1), (1, 0, -1)], True, None)
    def _inst_strangle1(_): return ([(0, 1, -1), (1, -1, -1)], True, None)
    def _inst_strangle2(_): return ([(0, 2, -1), (1, -2, -1)], True, None)
    def _inst_cs_atm2(d): return ([(1, 0, -1), (1, -2, 1)] if d > 0 else [(0, 0, -1), (0, 2, 1)], True, 2.0)
    def _inst_cs_otm1(d): return ([(1, -1, -1), (1, -2, 1)] if d > 0 else [(0, 1, -1), (0, 2, 1)], True, 1.0)
    def _inst_short1_atm(d): return ([(1, 0, -1)] if d > 0 else [(0, 0, -1)], True, None)
    def _inst_short1_otm1(d): return ([(1, -1, -1)] if d > 0 else [(0, 1, -1)], True, None)
    def _inst_short1_otm2(d): return ([(1, -2, -1)] if d > 0 else [(0, 2, -1)], True, None)
    def _inst_ds_atm2(d): return ([(0, 0, 1), (0, 2, -1)] if d > 0 else [(1, 0, 1), (1, -2, -1)], False, 2.0)
    def _inst_ds_itm1(d): return ([(0, -1, 1), (0, 1, -1)] if d > 0 else [(1, 1, 1), (1, -1, -1)], False, 2.0)
    def _inst_long1_atm(d): return ([(0, 0, 1)] if d > 0 else [(1, 0, 1)], False, None)

    SPECS = [
        # F1: Wingless Short Straddle / Strangle (2 legs, NO wings!)
        ("F1_strad_all_1000_hold",      "F1", 599, _c_all,        _inst_straddle,   None, None),
        ("F1_strad_up_1000_hold",       "F1", 599, _c_up,         _inst_straddle,   None, None),
        ("F1_strad_up_1000_sl2",        "F1", 599, _c_up,         _inst_straddle,   None, 2.0),
        ("F1_strad_up_1000_pt40_sl15",  "F1", 599, _c_up,         _inst_straddle,   0.40, 1.5),
        ("F1_strad_upLM_1000_hold",     "F1", 599, _c_up_lowmid,  _inst_straddle,   None, None),
        ("F1_strad_upMid_1000_hold",    "F1", 599, _c_up_mid,     _inst_straddle,   None, None),
        ("F1_strad_up_1130_hold",       "F1", 689, _c_up,         _inst_straddle,   None, None),
        ("F1_strad_up_1300_hold",       "F1", 779, _c_up,         _inst_straddle,   None, None),
        ("F1_strad_up_1400_hold",       "F1", 839, _c_up,         _inst_straddle,   None, None),
        ("F1_strad_quietOR_1030_hold",  "F1", 629, _c_quiet_inOR, _inst_straddle,   None, None),
        ("F1_strang1_all_1000_hold",    "F1", 599, _c_all,        _inst_strangle1,  None, None),
        ("F1_strang1_up_1000_hold",     "F1", 599, _c_up,         _inst_strangle1,  None, None),
        ("F1_strang1_up_1000_sl2",      "F1", 599, _c_up,         _inst_strangle1,  None, 2.0),
        ("F1_strang1_upQuiet_1030",     "F1", 629, _c_up_quiet,   _inst_strangle1,  None, None),
        ("F1_strang1_up_1300_hold",     "F1", 779, _c_up,         _inst_strangle1,  None, None),
        ("F1_strang2_up_1000_hold",     "F1", 599, _c_up,         _inst_strangle2,  None, None),
        # F2: 2-Leg Directional Credit Spreads (defined risk!)
        ("F2_cs2_up_1000_hold",         "F2", 599, _d_up_bull,        _inst_cs_atm2, None, None),
        ("F2_cs2_upVwap_1030_hold",     "F2", 629, _d_up_vwap,        _inst_cs_atm2, None, None),
        ("F2_cs2_upFlow_1030_hold",     "F2", 629, _d_up_flow_pos,    _inst_cs_atm2, None, None),
        ("F2_cs2_upVwapFlow_1130",      "F2", 689, _d_up_vwap_flow,   _inst_cs_atm2, None, None),
        ("F2_cs2_upVwapFlow_1300",      "F2", 779, _d_up_vwap_flow,   _inst_cs_atm2, None, None),
        ("F2_cs2_upDip_1000_hold",      "F2", 599, _d_up_dip,         _inst_cs_atm2, None, None),
        ("F2_cs2_flow2s_1030_hold",     "F2", 629, _d_flow_2side,     _inst_cs_atm2, None, None),
        ("F2_cs2_flow2s_1300_hold",     "F2", 779, _d_flow_2side,     _inst_cs_atm2, None, None),
        ("F2_cs2_flow2s_1400_hold",     "F2", 839, _d_flow_2side,     _inst_cs_atm2, None, None),
        ("F2_cs2_flowTr2s_1030",        "F2", 629, _d_flow_trend_2side, _inst_cs_atm2, None, None),
        ("F2_cs2_flowTr2s_1300",        "F2", 779, _d_flow_trend_2side, _inst_cs_atm2, None, None),
        ("F2_cs1_up_1000_hold",         "F2", 599, _d_up_bull,        _inst_cs_otm1, None, None),
        ("F2_cs1_upFlow_1030_hold",     "F2", 629, _d_up_flow_pos,    _inst_cs_otm1, None, None),
        ("F2_cs1_flow2s_1030_hold",     "F2", 629, _d_flow_2side,     _inst_cs_otm1, None, None),
        ("F2_cs1_flow2s_1300_hold",     "F2", 779, _d_flow_2side,     _inst_cs_otm1, None, None),
        ("F2_cs2_upFlow_1030_pt60",     "F2", 629, _d_up_flow_pos,    _inst_cs_atm2, 0.60, None),
        # F3: 1-Leg Short Put / Call (minimum friction, mandatory L9 stop!)
        ("F3_sp0_up_1000_sl2",          "F3", 599, _d_up_bull,        _inst_short1_atm,  None, 2.0),
        ("F3_sp0_up_1000_hold",         "F3", 599, _d_up_bull,        _inst_short1_atm,  None, None),
        ("F3_sp0_upFlow_1030_sl2",      "F3", 629, _d_up_flow_pos,    _inst_short1_atm,  None, 2.0),
        ("F3_sp0_upFlow_1030_hold",     "F3", 629, _d_up_flow_pos,    _inst_short1_atm,  None, None),
        ("F3_sp0_upVwapFlow_1300_sl2",  "F3", 779, _d_up_vwap_flow,   _inst_short1_atm,  None, 2.0),
        ("F3_sp0_flow2s_1030_sl2",      "F3", 629, _d_flow_2side,     _inst_short1_atm,  None, 2.0),
        ("F3_sp0_flow2s_1300_sl2",      "F3", 779, _d_flow_2side,     _inst_short1_atm,  None, 2.0),
        ("F3_sp0_flow2s_1300_hold",     "F3", 779, _d_flow_2side,     _inst_short1_atm,  None, None),
        ("F3_sp0_flow2s_1400_hold",     "F3", 839, _d_flow_2side,     _inst_short1_atm,  None, None),
        ("F3_sp1_up_1000_sl25",         "F3", 599, _d_up_bull,        _inst_short1_otm1, None, 2.5),
        ("F3_sp1_up_1000_hold",         "F3", 599, _d_up_bull,        _inst_short1_otm1, None, None),
        ("F3_sp1_upFlow_1030_hold",     "F3", 629, _d_up_flow_pos,    _inst_short1_otm1, None, None),
        ("F3_sp1_flow2s_1030_hold",     "F3", 629, _d_flow_2side,     _inst_short1_otm1, None, None),
        ("F3_sp1_flow2s_1300_hold",     "F3", 779, _d_flow_2side,     _inst_short1_otm1, None, None),
        ("F3_sp2_up_1000_hold",         "F3", 599, _d_up_bull,        _inst_short1_otm2, None, None),
        # F4: 2-Leg Directional Debit Spreads
        ("F4_ds2_orbFlow_1030_hold",    "F4", 629, _d_orb_flow_breakout, _inst_ds_atm2, None, None),
        ("F4_ds2_orbVol_1030_hold",     "F4", 629, _d_orb_vol_breakout,  _inst_ds_atm2, None, None),
        ("F4_ds2_flowSurge_1030",       "F4", 629, _d_f_flow_surge,      _inst_ds_atm2, None, None),
        ("F4_ds2_flowSurge_1300",       "F4", 779, _d_f_flow_surge,      _inst_ds_atm2, None, None),
        ("F4_ds2_flow2s_1300",          "F4", 779, _d_flow_2side,        _inst_ds_atm2, None, None),
        ("F4_dsITM_flowSurge_1030",     "F4", 629, _d_f_flow_surge,      _inst_ds_itm1, None, None),
        ("F4_dsITM_flow2s_1300",        "F4", 779, _d_flow_2side,        _inst_ds_itm1, None, None),
        # F5: Selective Single-Leg Long Call/Put
        ("F5_long_orbFlow_1030_hold",   "F5", 629, _d_orb_flow_breakout, _inst_long1_atm, None, None),
        ("F5_long_orbFlow_1030_sl40",   "F5", 629, _d_orb_flow_breakout, _inst_long1_atm, 0.80, 0.40),
        ("F5_long_flowSurge_1030",      "F5", 629, _d_f_flow_surge,      _inst_long1_atm, None, None),
        ("F5_long_flowSurge_1300",      "F5", 779, _d_f_flow_surge,      _inst_long1_atm, None, None),
    ]

    results = []
    for name, fam, m_dec, cond_fn, inst_fn, pt_f, sl_m in SPECS:
        e_stamp = (m_dec + 2) - 570  # e.g. m=599 (09:59 close=10:00) -> stamp 10:01 (31), exact playbook_K convention!
        trades = []
        for d in days:
            if d not in opra_cache or d not in spy_c or (d, m_dec) not in M_by_dm.index:
                continue
            row = M_by_dm.loc[(d, m_dec)]
            if int(row["B_ffill"]) == 1:
                continue
            direc = cond_fn(row)
            if direc is None:
                continue
            legs_spec, is_cred, width = inst_fn(direc)
            sim = _sim_structure(opra_cache[d], spy_c[d], float(row["B_close"]), e_stamp, legs_spec, is_cred, width, pt_f, sl_m)
            if sim is not None:
                sim["date"] = d
                sim["yr"] = d[:4]
                trades.append(sim)
        sc = _score_trades(trades)
        sc["name"] = name
        sc["fam"] = fam
        sc["m"] = m_dec
        results.append(sc)

    results_sorted = sorted(results, key=lambda x: (x.get("passed", False), x.get("lo95_pct", -999.0), x.get("mean_ret_pct", -999.0)), reverse=True)
    _P("\n=== WAVE 1 RESULTS ON 2016-2021 DESIGN SET (SORTED BY PASS & 95% LOWER BOUND) ===")
    _P(f"{'Name':28s} | {'N':>4s} | {'Win':>5s} | {'Mean$':>7s} | {'Mid$':>7s} | {'Cost$':>6s} | {'Ret%':>6s} | {'Lo95%':>6s} | {'Ex2%':>6s} | {'Yrs+':>4s} | PASS")
    for r in results_sorted:
        if r["n"] < 15:
            _P(f"{r['name']:28s} | {r['n']:4d} | (too few trades)")
            continue
        _P(
            f"{r['name']:28s} | {r['n']:4d} | {r['win_rate']:5.3f} | {r['mean_usd']:+7.2f} | {r['mid_usd']:+7.2f} | "
            f"{r['cost_usd']:6.2f} | {r['mean_ret_pct']:+6.2f} | {r['lo95_pct']:+6.2f} | {r['ex2_pct']:+6.2f} | {r['yrs_pos']:>4s} | {r['passed']}"
        )

    out_f = os.path.join(args.out_dir, "wave1_2016_2021_summary_v1.json")
    with open(out_f, "w", encoding="utf-8") as fh:
        json.dump(dict(design_years=DESIGN_YEARS, n_specs=len(SPECS), results=results_sorted), fh, indent=2)
    _P(f"\nSaved {out_f} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
