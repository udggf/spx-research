"""
Stage 5 Wave 3b: Deep Plateau, Layer Ablation, and Execution-Stress Audit on D1 (2016-2021 ONLY).
Sealed OOS1 (2022-2023) and OOS2 (2024-2025) are NEVER touched here.

Examines the 3 distinct Wave 3 clusters:
  1) Layer 4 Real-Time IV-Richness (straddle_imp / rem_RV) + Layer 5 non-FOMC + Owner Anti-Top
     across BOTH Short ATM Put AND Delta-Neutral Short ATM Straddle (12:00 .. 14:45 plateau).
  2) Late-Day Power-Hour (13:30 .. 14:45, strictly post-FOMC!) VWAP + Anti-Top Short Put.
  3) Multi-Timeframe Trend Aligned (1d + 4h + 1h) + Owner Anti-Top Short Put (ATM & 1-OTM)
     + Playbook-B-style Prior-Day-Dip Short Put.
"""
from __future__ import annotations

import argparse
import os
import time
import numpy as np
import pandas as pd

from stage5_w3_mtf_0dte_search_v1 import (
    M0, NM, EXIT_HARD, load_opra_day, get_quote_causal,
    sim_short_opt, sim_short_straddle, summarize,
)


def straddle_iv_ratio(dd, idx, qmap):
    spot = float(dd["close"][idx])
    k0 = int(np.floor(spot + 0.5))
    off = int(dd["m"][idx]) - M0
    qc = get_quote_causal(qmap, "C", k0, off, max_fwd=0)
    qp = get_quote_causal(qmap, "P", k0, off, max_fwd=0)
    if qc is None or qp is None:
        return np.nan, np.nan
    strad = 0.5 * (qc[0] + qc[1] + qp[0] + qp[1])
    imp_move_pct = strad / spot * 100.0
    mins_left = max(EXIT_HARD - int(dd["m"][idx]), 15)
    rv_day = float(dd["rv_day_pct"][idx])
    exp_rem_rv = rv_day * np.sqrt(mins_left / 390.0) if np.isfinite(rv_day) and rv_day > 0 else np.nan
    ratio = imp_move_pct / exp_rem_rv if np.isfinite(exp_rem_rv) and exp_rem_rv > 1e-4 else np.nan
    return ratio, strad * 100.0


def run_clock(day_list, day_data, opra_cache, m_sig, cond_fn, kind="put",
              stop_m=2.5, tp_f=0.50, strike_off=0, min_cred=20.0,
              delay=0, slip=0.0, stop_lag=1, non_fomc=True):
    trades = []
    for d in day_list:
        dd = day_data[d]
        if non_fomc and dd["is_fomc_rate"][0] == 1:
            continue
        qmap = opra_cache.get(d)
        if not qmap:
            continue
        m_arr = dd["m"]
        pos = np.searchsorted(m_arr, m_sig)
        if pos >= len(m_arr) or m_arr[pos] != m_sig:
            continue
        if not cond_fn(dd, int(pos), qmap):
            continue
        spot = float(dd["close"][pos])
        k0 = int(np.floor(spot + 0.5))
        m_ent_sig = m_sig + delay
        if kind == "put":
            res = sim_short_opt_lag(qmap, k0, m_ent_sig, "P", stop_m, tp_f, -strike_off, min_cred, slip, stop_lag)
        elif kind == "strad":
            res = sim_short_strad_lag(qmap, k0, m_ent_sig, stop_m, tp_f, min_cred, slip, stop_lag)
        else:
            res = None
        if res is not None:
            trades.append((d, res[0], res[1], res[2], res[3], res[4]))
    return trades


def sim_short_opt_lag(qmap, k0, m_sig, right, stop_mult, tp_frac, strike_off, min_cred, slip, stop_lag):
    k = k0 + strike_off
    if abs(strike_off) > 2:
        return None
    off_ent = (m_sig + 1) - M0
    if off_ent < 1 or off_ent >= (EXIT_HARD - M0) - 2:
        return None
    q_ent = get_quote_causal(qmap, right, k, off_ent, max_fwd=1)
    if q_ent is None:
        return None
    eb, ea, off_ent = q_ent
    ent_px = eb - slip
    if ent_px * 100.0 < min_cred or ent_px <= 0.05:
        return None
    ent_mid = 0.5 * (eb + ea)
    off_lim = EXIT_HARD - M0
    b_arr, a_arr = qmap[(right, k)]
    stop_lvl = ent_px * stop_mult if stop_mult is not None else 1e9
    tp_lvl = ent_px * tp_frac if tp_frac is not None else -1.0
    off_ex = off_lim
    reason = "time"
    for s in range(off_ent + 1, off_lim):
        as_ = float(a_arr[s])
        if np.isfinite(as_) and as_ > 0.0:
            if as_ >= stop_lvl:
                off_ex = min(s + stop_lag, off_lim)
                reason = "stop"
                break
            if as_ <= tp_lvl:
                off_ex = min(s + 1, off_lim)
                reason = "tp"
                break
    q_ex = get_quote_causal(qmap, right, k, off_ex, max_fwd=3)
    if q_ex is None:
        idx = off_ex
        while idx > off_ent and not (np.isfinite(b_arr[idx]) and np.isfinite(a_arr[idx]) and a_arr[idx] > 0 and a_arr[idx] >= b_arr[idx] >= 0):
            idx -= 1
        if idx <= off_ent:
            return None
        xb, xa = float(b_arr[idx]), float(a_arr[idx])
    else:
        xb, xa, _ = q_ex
    ex_px = xa + slip
    ex_mid = 0.5 * (xb + xa)
    pnl = (ent_px - ex_px) * 100.0 - 1.40
    mid_pnl = (ent_mid - ex_mid) * 100.0
    denom = max(ent_px * 100.0 * (stop_mult - 1.0 if stop_mult else 2.0), 100.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def sim_short_strad_lag(qmap, k0, m_sig, stop_mult, tp_frac, min_cred, slip, stop_lag):
    off_ent = (m_sig + 1) - M0
    if off_ent < 1 or off_ent >= (EXIT_HARD - M0) - 2:
        return None
    qc = get_quote_causal(qmap, "C", k0, off_ent, max_fwd=0)
    qp = get_quote_causal(qmap, "P", k0, off_ent, max_fwd=0)
    if qc is None or qp is None:
        return None
    cb, ca, _ = qc
    pb, pa, _ = qp
    ent_px = (cb + pb) - 2.0 * slip
    if ent_px * 100.0 < min_cred:
        return None
    ent_mid = 0.5 * (cb + ca + pb + pa)
    off_lim = EXIT_HARD - M0
    cb_arr, ca_arr = qmap[("C", k0)]
    pb_arr, pa_arr = qmap[("P", k0)]
    stop_lvl = ent_px * stop_mult if stop_mult is not None else 1e9
    tp_lvl = ent_px * tp_frac if tp_frac is not None else -1.0
    off_ex = off_lim
    reason = "time"
    for s in range(off_ent + 1, off_lim):
        ac, ap = float(ca_arr[s]), float(pa_arr[s])
        if np.isfinite(ac) and np.isfinite(ap) and ac > 0.0 and ap > 0.0:
            comb = ac + ap
            if comb >= stop_lvl:
                off_ex = min(s + stop_lag, off_lim)
                reason = "stop"
                break
            if comb <= tp_lvl:
                off_ex = min(s + 1, off_lim)
                reason = "tp"
                break
    qcx = get_quote_causal(qmap, "C", k0, off_ex, max_fwd=3)
    qpx = get_quote_causal(qmap, "P", k0, off_ex, max_fwd=3)
    if qcx is None or qpx is None:
        return None
    xcb, xca, _ = qcx
    xpb, xpa, _ = qpx
    ex_px = (xca + xpa) + 2.0 * slip
    ex_mid = 0.5 * (xcb + xca + xpb + xpa)
    pnl = (ent_px - ex_px) * 100.0 - 2.80
    mid_pnl = (ent_mid - ex_mid) * 100.0
    denom = max(ent_px * 100.0 * (stop_mult - 1.0 if stop_mult else 1.5), 150.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def fmt(lbl, st):
    if st.get("n", 0) < 20:
        return f"  {lbl:50s} | N={st.get('n',0):3d} (skip)"
    return (f"  {'PASS' if st['pass'] else '    '} {lbl:46s} | N={st['n']:3d} | Win={st['win']:.3f} (St={st['stop_r']:.2f},TP={st['tp_r']:.2f}) | "
            f"Mean=${st['mean_usd']:+6.2f} (Lo95=${st['lo95_usd']:+6.2f}, Mid=${st['mid_usd']:+6.2f}) | "
            f"Ret={st['ret_pct']:+5.2f}% (Lo95={st['lo95_ret']:+5.2f}%) | Yrs={st['yrs_pos']} | Wrst=${st['worst_usd']:+6.1f}")


def main():
    mm_dir = "/home/replay/mm"
    t0 = time.time()
    df = pd.read_parquet(os.path.join(mm_dir, "in", "stage5_w3_mtf_panel_2016_2023_v1.parquet"))
    df = df[df["d"] <= "2021-12-31"].reset_index(drop=True)
    d1_days = sorted(df["d"].unique())
    cols = [c for c in df.columns if c != "d"]
    day_data = {d: {c: g[c].to_numpy() for c in cols} for d, g in df.groupby("d", sort=False)}
    del df
    opra_cache = {}
    for d in d1_days:
        p = os.path.join(mm_dir, "in", "opra_0dte", f"{d}.parquet")
        if os.path.exists(p):
            opra_cache[d] = load_opra_day(p)
    print(f"Loaded {len(opra_cache)} D1 days in {time.time()-t0:.1f}s", flush=True)
    rng = np.random.default_rng(20261124)

    # -------------------------------------------------------------------------
    # SECTION 1: IV_RATIO MONOTONICITY & TIME-OF-DAY PLATEAU (PUT & STRADDLE)
    # -------------------------------------------------------------------------
    print("\n================ 1. LAYER 4 IV-RICHNESS MONOTONICITY (Short ATM Put & Straddle, non-FOMC) ================")
    for m_sig, tlbl in [(719, "12:00"), (779, "13:00"), (839, "14:00"), (854, "14:15"), (869, "14:30"), (884, "14:45")]:
        print(f"\n  --- Entry {tlbl} (m={m_sig}) ---")
        for thr in (0.0, 0.90, 1.00, 1.10, 1.15, 1.20, 1.25):
            cond = (lambda th=thr: lambda dd, i, q: True if th == 0 else (straddle_iv_ratio(dd, i, q)[0] > th))()
            st_p = summarize(run_clock(d1_days, day_data, opra_cache, m_sig, cond, "put", 2.5, 0.50), rng)
            st_s = summarize(run_clock(d1_days, day_data, opra_cache, m_sig, cond, "strad", 1.75, 0.50), rng)
            print(fmt(f"PUT   ALL IV>{thr:.2f} S2.5 TP50", st_p))
            print(fmt(f"STRAD ALL IV>{thr:.2f} S1.75 TP50", st_s))

    # -------------------------------------------------------------------------
    # SECTION 2: LATE-DAY (13:30..14:45) ABLATION — LAYER BY LAYER!
    # -------------------------------------------------------------------------
    print("\n================ 2. LATE-DAY (13:30..14:45) LAYER ABLATION (Short ATM Put S2.5 TP50) ================")
    ablations = [
        ("0_BASE_ALL_NONFOMC",        lambda dd, i, q: True),
        ("1_L1_UP200",                lambda dd, i, q: dd["above200_1d"][i] == 1),
        ("2_L2_VWAP_UP",              lambda dd, i, q: dd["vwap_bp"][i] > 0),
        ("3_OWN_ANTI_TOP_15m1h",      lambda dd, i, q: dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80),
        ("4_L4_IVRICH_115",           lambda dd, i, q: straddle_iv_ratio(dd, i, q)[0] > 1.15),
        ("5_L4_IVRICH_115_ANTI_TOP",  lambda dd, i, q: straddle_iv_ratio(dd, i, q)[0] > 1.15 and dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80),
        ("6_L1_L4_IV115",             lambda dd, i, q: dd["above200_1d"][i] == 1 and straddle_iv_ratio(dd, i, q)[0] > 1.15),
        ("7_L1_L4_IV115_ANTI_TOP",    lambda dd, i, q: dd["above200_1d"][i] == 1 and straddle_iv_ratio(dd, i, q)[0] > 1.15 and dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80),
        ("8_L2_VWAP_ANTI_TOP_15m",    lambda dd, i, q: dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80),
        ("9_L1_L2_VWAP_ANTI_TOP_15m", lambda dd, i, q: dd["above200_1d"][i] == 1 and dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80),
    ]
    for m_sig, tlbl in [(809, "13:30"), (839, "14:00"), (854, "14:15"), (869, "14:30"), (884, "14:45")]:
        print(f"\n  --- Entry {tlbl} ---")
        for aname, afn in ablations:
            st = summarize(run_clock(d1_days, day_data, opra_cache, m_sig, afn, "put", 2.5, 0.50), rng)
            print(fmt(aname, st))

    # -------------------------------------------------------------------------
    # SECTION 3: EXECUTION STRESS ON TOP CANDIDATE FAMILIES (D1 2016-2021 ONLY!)
    # -------------------------------------------------------------------------
    print("\n================ 3. EXECUTION STRESS ON TOP WAVE 3 CANDIDATE FAMILIES (D1 2016-2021) ================")
    cands = [
        ("C1_1430_ALL_IV115_ANTITOP_PUT",   869, lambda dd, i, q: straddle_iv_ratio(dd, i, q)[0] > 1.15 and dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80, "put", 2.5, 0.50, 0),
        ("C2_1430_L1_IV115_PUT",            869, lambda dd, i, q: dd["above200_1d"][i] == 1 and straddle_iv_ratio(dd, i, q)[0] > 1.15, "put", 2.5, 0.50, 0),
        ("C3_1415_ALL_VWAP_ANTITOP_PUT",    854, lambda dd, i, q: dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80, "put", 2.5, 0.50, 0),
        ("C4_1415_ALL_IV115_ANTITOP_PUT",   854, lambda dd, i, q: straddle_iv_ratio(dd, i, q)[0] > 1.15 and dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80, "put", 2.5, 0.50, 0),
        ("C5_1415_ALL_IV115_STRAD",         854, lambda dd, i, q: straddle_iv_ratio(dd, i, q)[0] > 1.15, "strad", 1.75, 0.50, 0),
        ("C6_1430_ALL_IV115_STRAD",         869, lambda dd, i, q: straddle_iv_ratio(dd, i, q)[0] > 1.15, "strad", 1.75, 0.50, 0),
        ("C7_1200_L1_MTF_ALIGN_OTM1_PUT",   719, lambda dd, i, q: dd["above200_1d"][i] == 1 and dd["ema_tr_1h"][i] >= 0 and dd["ema_tr_4h"][i] >= 0 and dd["osc_15m"][i] < 80, "put", 2.5, 0.50, 1),
        ("C8_1300_L1_VWAP_ANTITOP_PUT_EOD", 779, lambda dd, i, q: dd["above200_1d"][i] == 1 and dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80 and dd["r6_15m"][i] < 80, "put", 2.0, None, 0),
        ("C9_1200_L1_PREV_DN40_PUT_TP50",   719, lambda dd, i, q: dd["above200_1d"][i] == 1 and dd["prev_ret_bp_1d"][i] < -40, "put", 2.0, 0.50, 0),
        ("C10_1415_ALL_VWAP_ANTITOP_EOD",   854, lambda dd, i, q: dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80, "put", 2.0, None, 0),
    ]
    stresses = [
        ("base",      0, 0.00, 1),
        ("delay_1m",  1, 0.00, 1),
        ("slip_1c",   0, 0.01, 1),
        ("d1m_s1c",   1, 0.01, 1),
        ("slag2_s1c", 0, 0.01, 2),
        ("slip_2c",   0, 0.02, 1),
    ]
    for cname, ms, cfn, kind, sm, tpf, soff in cands:
        print(f"\n  *** {cname} ***")
        for sname, dly, slp, slag in stresses:
            st = summarize(run_clock(d1_days, day_data, opra_cache, ms, cfn, kind, sm, tpf, soff, 20.0, dly, slp, slag), rng)
            print(fmt(sname, st))
            if sname == "base" and "by_yr" in st:
                yr_s = "  ".join(f"{y}:{v['mean']:+.1f}({v['n']})" for y, v in st["by_yr"].items())
                print(f"      by_yr: {yr_s}")


if __name__ == "__main__":
    main()
