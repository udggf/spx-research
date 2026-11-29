"""
Stage 6b: Strict D1 (2022-2023 ONLY) Plateau, Intrinsic-Settlement Audit, and Execution-Stress Check.
ZERO missing-exit survivorship bias: any option leg missing a trade at exit falls back conservatively
to exact intrinsic value + $0.02 floor (or last causal quote <= exit_m).
Sealed OOS (2024-2025) is NEVER loaded or touched here.
"""
from __future__ import annotations

import os
import time
import numpy as np
import pandas as pd

from stage6_1dte_search_d1_v1 import (
    CACHE_DIR, M0, NM, build_opt_lookup, get_px_causal, summarize_d1,
)


def exit_px_zero_drop(opt_map, spot_map, ed: int, dy: int, right: str, k: int, m_ex: int):
    """Causal exit mid price with ZERO survivorship bias:
    1) Try exact trade bar at m_ex..m_ex+2 (or m_ex-1..m_ex-2).
    2) If leg had no trade near m_ex (e.g. deep OTM worth $0.01 OR deep ITM illiquid at 15:50 on expiry),
       use exact SPY intrinsic value max(0, S - k) / max(0, k - S) + $0.02 conservative buffer!"""
    q = get_px_causal(opt_map, ed, dy, right, k, m_ex, max_fwd=2, max_bwd=2)
    if q is not None:
        return q[0]
    s = spot_map.get((dy, m_ex), spot_map.get((dy, m_ex - 1), spot_map.get((dy, 959), np.nan)))
    if not np.isfinite(s):
        return None
    intr = max(0.0, s - k) if right == "C" else max(0.0, k - s)
    return intr + 0.02


def sim_strad_exact(opt_map, spot_map, dy: int, ndy: int, k0: int, m_sig: int, m_exit: int,
                    half_spread: float = 0.015, delay: int = 0,
                    mon_stop_mult: float | None = None, mon_tp_frac: float | None = None):
    """Short 1-trading-DTE ATM Straddle (enter m_sig+1 on dy -> exit m_exit on ndy) with ZERO dropped blowout days."""
    ec = get_px_causal(opt_map, ndy, dy, "C", k0, m_sig + 1 + delay, max_fwd=2)
    ep = get_px_causal(opt_map, ndy, dy, "P", k0, m_sig + 1 + delay, max_fwd=2)
    if ec is None or ep is None:
        return None
    ent_mid = ec[0] + ep[0]
    ent_px = ent_mid - 2.0 * half_spread
    if ent_px < 0.20:
        return None

    m_ex_act = m_exit
    reason = "time"
    if mon_stop_mult is not None or mon_tp_frac is not None:
        stop_lvl = ent_px * mon_stop_mult if mon_stop_mult else 1e9
        tp_lvl = ent_px * mon_tp_frac if mon_tp_frac else -1.0
        c_arrs = opt_map.get((ndy, ndy, "C", k0))
        p_arrs = opt_map.get((ndy, ndy, "P", k0))
        if c_arrs is not None and p_arrs is not None:
            chi, _, ccl = c_arrs
            phi, _, pcl = p_arrs
            for s in range(572, m_exit):
                ix = s - M0
                cc = float(ccl[ix]) if np.isfinite(ccl[ix]) else np.nan
                pc = float(pcl[ix]) if np.isfinite(pcl[ix]) else np.nan
                if np.isfinite(cc) and np.isfinite(pc):
                    ch = float(chi[ix]) if np.isfinite(chi[ix]) else cc
                    ph = float(phi[ix]) if np.isfinite(phi[ix]) else pc
                    if (ch + ph) + 2.0 * half_spread >= stop_lvl:
                        m_ex_act = min(s + 1, m_exit)
                        reason = "stop"
                        break
                    if (cc + pc) + 2.0 * half_spread <= tp_lvl:
                        m_ex_act = min(s + 1, m_exit)
                        reason = "tp"
                        break

    xc = exit_px_zero_drop(opt_map, spot_map, ndy, ndy, "C", k0, m_ex_act)
    xp = exit_px_zero_drop(opt_map, spot_map, ndy, ndy, "P", k0, m_ex_act)
    if xc is None or xp is None:
        return None
    ex_mid = xc + xp
    ex_px = ex_mid + 2.0 * half_spread
    pnl = (ent_px - ex_px) * 100.0 - 2.80
    mid_pnl = (ent_mid - ex_mid) * 100.0
    denom = max(ent_px * 100.0, 200.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def sim_1leg_exact(opt_map, spot_map, dy: int, ndy: int, k: int, m_sig: int, right: str, side_short: bool,
                   exit_day: int, m_exit: int, stop_mult=None, tp_mult=None,
                   half_spread: float = 0.015, delay: int = 0):
    ent = get_px_causal(opt_map, ndy, dy, right, k, m_sig + 1 + delay, max_fwd=2)
    if ent is None:
        return None
    ent_mid, m_ent = ent
    if ent_mid < 0.10:
        return None
    ent_px = (ent_mid - half_spread) if side_short else (ent_mid + half_spread)
    if ent_px < 0.05:
        return None

    ex_dy_act, m_ex_act, reason = exit_day, m_exit, "time"
    if stop_mult is not None or tp_mult is not None:
        stop_lvl = (ent_px * stop_mult) if stop_mult is not None else (1e9 if side_short else -1.0)
        tp_lvl = (ent_px * tp_mult) if tp_mult is not None else (-1.0 if side_short else 1e9)
        arrs = opt_map.get((ndy, dy, right, k))
        if arrs is not None and exit_day == dy:
            hi_a, lo_a, cl_a = arrs
            for s in range(m_ent + 1, m_exit):
                ix = s - M0
                cs = float(cl_a[ix])
                if not np.isfinite(cs) or cs <= 0:
                    continue
                if side_short:
                    hs = float(hi_a[ix]) if np.isfinite(hi_a[ix]) else cs
                    if hs + half_spread >= stop_lvl:
                        m_ex_act, reason = min(s + 1, m_exit), "stop"
                        break
                    if cs + half_spread <= tp_lvl:
                        m_ex_act, reason = min(s + 1, m_exit), "tp"
                        break
                else:
                    ls = float(lo_a[ix]) if np.isfinite(lo_a[ix]) else cs
                    if ls - half_spread <= stop_lvl:
                        m_ex_act, reason = min(s + 1, m_exit), "stop"
                        break
                    if cs - half_spread >= tp_lvl:
                        m_ex_act, reason = min(s + 1, m_exit), "tp"
                        break

    ex_mid = exit_px_zero_drop(opt_map, spot_map, ndy, ex_dy_act, right, k, m_ex_act)
    if ex_mid is None:
        return None
    ex_px = (ex_mid + half_spread) if side_short else max(0.0, ex_mid - half_spread)
    pnl = ((ent_px - ex_px) if side_short else (ex_px - ent_px)) * 100.0 - 1.40
    mid_pnl = ((ent_mid - ex_mid) if side_short else (ex_mid - ent_mid)) * 100.0
    denom = max(ent_px * 100.0, 100.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def fmt(lbl, st):
    if st.get("n", 0) < 20:
        return f"  {lbl:44s} | N={st.get('n',0):3d}"
    y22 = st["by_yr"].get("2022", {}).get("mean", float("nan"))
    y23 = st["by_yr"].get("2023", {}).get("mean", float("nan"))
    return (f"  {'PASS' if st['pass'] else '    '} {lbl:40s} | N={st['n']:3d} | Win={st['win']:.3f} (St={st['stop_r']:.2f},TP={st['tp_r']:.2f}) | "
            f"Mean=${st['mean_usd']:+6.2f} (Lo95=${st['lo95_usd']:+6.2f}, Mid=${st['mid_usd']:+6.2f}) | Ex2=${st['ex2_usd']:+6.2f} | "
            f"22:${y22:+5.1f} 23:${y23:+5.1f} | Q={st['qtrs_pos']} | Wrst=${st['worst_usd']:+7.1f}")


def main():
    sp = pd.read_parquet(os.path.join(CACHE_DIR, "mtf_stock_D1_2022_2023.parquet"))
    opt_df = pd.read_parquet(os.path.join(CACHE_DIR, "opt_1dte_D1_2022_2023.parquet"))
    opt_map = build_opt_lookup(opt_df)
    del opt_df
    spot_map = sp.set_index(["dy", "m"])["close"].to_dict()

    cols = [c for c in sp.columns if c != "d"]
    day_data = {d: {c: g[c].to_numpy() for c in cols} for d, g in sp.groupby("d", sort=True)}
    day_list = sorted(day_data.keys())
    rng = np.random.default_rng(20261124)

    # 1. WEEKDAY vs WEEKEND STRADDLE DECOMPOSITION & EXIT TIME PLATEAU (ZERO DROPS!)
    print("\n================ 1. WEEKEND vs WEEKDAY 1-TRADING-DTE SHORT STRADDLE (ZERO DROPPED DAYS!) ================")
    for mode, cond in [
        ("WEEKEND (Fri/Pre-Hol cal_dte>=3)", lambda dd, p: dd["cal_dte"][p] >= 3),
        ("WEEKDAY (Mon-Thu cal_dte==1)",     lambda dd, p: dd["cal_dte"][p] == 1),
        ("WEEKDAY NON-MACRO (no CPI/NFP/FOMC)", lambda dd, p: dd["cal_dte"][p] == 1 and dd["is_cpinfp_tmrw"][p] == 0 and dd["is_fomc_tmrw"][p] == 0),
    ]:
        print(f"\n  --- {mode} ---")
        for ex_lbl, mx, stp, tpf in [
            ("Next 09:35 (overnight only!)", 575, None, None),
            ("Next 10:00",                   600, None, None),
            ("Next 11:00",                   660, None, None),
            ("Next 13:00",                   780, None, None),
            ("Next 15:50 (full expiry)",     950, None, None),
            ("Next 15:50 + Mon S1.75 TP50",  950, 1.75, 0.50),
            ("Next 15:50 + Mon S2.00 TP50",  950, 2.00, 0.50),
            ("Next 15:50 + Mon S1.50 TP40",  950, 1.50, 0.60),
        ]:
            tr = []
            for d in day_list:
                dd = day_data[d]
                p = int(np.searchsorted(dd["m"], 949))
                if p >= len(dd["m"]) or dd["m"][p] != 949 or dd["next_dy"][p] <= 0 or not cond(dd, p):
                    continue
                k0 = int(np.floor(float(dd["close"][p]) + 0.5))
                res = sim_strad_exact(opt_map, spot_map, int(dd["dy"][p]), int(dd["next_dy"][p]), k0, 949, mx, 0.015, 0, stp, tpf)
                if res is not None:
                    tr.append((d, *res))
            print(fmt(ex_lbl, summarize_d1(tr, rng)))

    # 2. EXECUTION STRESS ON TOP 3 DISTINCT 1-DTE FINALIST CANDIDATES (D1 2022-2023 ONLY!)
    print("\n================ 2. EXECUTION STRESS ON TOP 3 DISTINCT 1-DTE CANDIDATES (D1 2022-2023) ================")

    # A) Weekend Fri 15:50 -> Mon 15:50 Short Straddle (both unstopped & Mon S2.0 TP50)
    for clbl, mx, stp, tpf in [
        ("S6_F1_WEEKEND_STRAD_MON1550",         950, None, None),
        ("S6_F1b_WEEKEND_STRAD_MON0935_ONONLY", 575, None, None),
        ("S6_F1c_WEEKEND_STRAD_MON_S20_TP50",   950, 2.00, 0.50),
    ]:
        print(f"\n  *** {clbl} ***")
        for slbl, hs, dly in [("OPRA_mean ($8.80)", 0.015, 0), ("OPRA_p75 ($12.80)", 0.025, 0), ("STRESS_2x ($16.80)", 0.035, 0), ("DELAY_1m + mean", 0.015, 1)]:
            tr = []
            for d in day_list:
                dd = day_data[d]
                p = int(np.searchsorted(dd["m"], 949))
                if p >= len(dd["m"]) or dd["m"][p] != 949 or dd["next_dy"][p] <= 0 or dd["cal_dte"][p] < 3:
                    continue
                k0 = int(np.floor(float(dd["close"][p]) + 0.5))
                res = sim_strad_exact(opt_map, spot_map, int(dd["dy"][p]), int(dd["next_dy"][p]), k0, 949, mx, hs, dly, stp, tpf)
                if res is not None:
                    tr.append((d, *res))
            print(fmt(slbl, summarize_d1(tr, rng)))

    # B) Intraday 1-DTE Defined-Risk Long Call Breakout: ORB_UP_MTF (ZERO OVERNIGHT RISK!)
    print("\n  *** S6_F2_1DTE_ORB_UP_MTF_LONG_CALL (Zero Overnight!) ***")
    for plbl, sf, tm in [("S40_TP200", 0.60, 2.0), ("S50_TP200 (base)", 0.50, 2.0), ("S50_TP175", 0.50, 1.75), ("S50_TP250", 0.50, 2.5), ("NOSTOP_EOD", None, None)]:
        tr = []
        for d in day_list:
            dd = day_data[d]
            if dd["next_dy"][0] <= 0: continue
            sa = np.where((dd["orh_bp"] > 5) & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_1h"] >= 0) & (dd["vwap_bp"] > 0) & (dd["rvol_5m"] >= 1.2), 1, 0)
            hits = np.where((dd["m"] >= 600) & (dd["m"] <= 900) & (sa == 1))[0]
            if not len(hits): continue
            ix = int(hits[0])
            k0 = int(np.floor(float(dd["close"][ix]) + 0.5))
            res = sim_1leg_exact(opt_map, spot_map, int(dd["dy"][ix]), int(dd["next_dy"][ix]), k0, int(dd["m"][ix]), "C", False, int(dd["dy"][ix]), 950, sf, tm, 0.015, 0)
            if res is not None: tr.append((d, *res))
        print(fmt(f"plateau {plbl}", summarize_d1(tr, rng)))
    for slbl, hs, dly in [("OPRA_p75 ($6.40)", 0.025, 0), ("STRESS_2x ($8.40)", 0.035, 0), ("DELAY_1m + mean", 0.015, 1)]:
        tr = []
        for d in day_list:
            dd = day_data[d]
            if dd["next_dy"][0] <= 0: continue
            sa = np.where((dd["orh_bp"] > 5) & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_1h"] >= 0) & (dd["vwap_bp"] > 0) & (dd["rvol_5m"] >= 1.2), 1, 0)
            hits = np.where((dd["m"] >= 600) & (dd["m"] <= 900) & (sa == 1))[0]
            if not len(hits): continue
            ix = int(hits[0])
            k0 = int(np.floor(float(dd["close"][ix]) + 0.5))
            res = sim_1leg_exact(opt_map, spot_map, int(dd["dy"][ix]), int(dd["next_dy"][ix]), k0, int(dd["m"][ix]), "C", False, int(dd["dy"][ix]), 950, 0.50, 2.0, hs, dly)
            if res is not None: tr.append((d, *res))
        print(fmt(f"stress  {slbl}", summarize_d1(tr, rng)))

    # C) Overnight Short 1-OTM Call in Uptrend (UP200_NON_MACRO -> Next 11:00)
    print("\n  *** S6_F3_UP200_NONMACRO_SH_CALL_OTM1_N1100 ***")
    for slbl, hs, dly in [("OPRA_mean ($4.40)", 0.015, 0), ("OPRA_p75 ($6.40)", 0.025, 0), ("STRESS_2x ($8.40)", 0.035, 0), ("DELAY_1m + mean", 0.015, 1)]:
        tr = []
        for d in day_list:
            dd = day_data[d]
            p = int(np.searchsorted(dd["m"], 949))
            if p >= len(dd["m"]) or dd["m"][p] != 949 or dd["next_dy"][p] <= 0: continue
            if not (dd["above200_eod"][p] == 1 and dd["is_cpinfp_tmrw"][p] == 0 and dd["is_fomc_tmrw"][p] == 0): continue
            k0 = int(np.floor(float(dd["close"][p]) + 0.5))
            res = sim_1leg_exact(opt_map, spot_map, int(dd["dy"][p]), int(dd["next_dy"][p]), k0 + 1, 949, "C", True, int(dd["next_dy"][p]), 660, None, None, hs, dly)
            if res is not None: tr.append((d, *res))
        print(fmt(slbl, summarize_d1(tr, rng)))


if __name__ == "__main__":
    main()
