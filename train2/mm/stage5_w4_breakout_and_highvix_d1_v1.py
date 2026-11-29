"""
Stage 5 Wave 4: Two Remaining Structurally Distinct 0DTE Hypotheses [STRICTLY D1 = 2016-2021 ONLY]:
  4A) High-VIX / Bear-Regime 0DTE VRP Harvesting (VIX_prev >= 18/20/22/25 or SPY < SMA200, non-FOMC, non-month-end check).
  4B) Cheap-IV (IV_ratio < 0.85/0.95) + Multi-Timeframe Momentum / Breakout LONG 0DTE Gamma
      (ORH/ORL breakout, Zarattini 14-day Noise Breakout, BOLL breakout continuation, MTF EMA/struct + RVOL surge + NATR rising).

Sealed OOS1 (2022-2023) and OOS2 (2024-2025) are NEVER touched in this script.
"""
from __future__ import annotations

import json
import os
import time
import numpy as np
import pandas as pd

from stage5_w3_mtf_0dte_search_v1 import (
    M0, NM, EXIT_HARD, load_opra_day, get_quote_causal,
    sim_long_opt, sim_debit_spr, sim_short_opt, sim_short_straddle, summarize,
)
from stage5_w3b_plateau_stress_d1_v1 import straddle_iv_ratio


def compute_zarattini_noise_bounds(day_list, day_data, lookback=14):
    """Exact causal Zarattini, Aziz & Barbon (2024) 14-day sigma noise bounds per minute."""
    # Precompute |close[d, m] / open[d] - 1| for every day and minute offset 0..389
    n_days = len(day_list)
    abs_move = np.full((n_days, NM), np.nan, dtype=np.float64)
    opens = np.full(n_days, np.nan, dtype=np.float64)
    prev_closes = np.full(n_days, np.nan, dtype=np.float64)
    for idx_d, d in enumerate(day_list):
        dd = day_data[d]
        m_a = dd["m"] - M0
        c_a = dd["close"]
        ok = (m_a >= 0) & (m_a < NM)
        if not ok.any():
            continue
        o0 = float(c_a[0])  # approx open via first bar close (or pdc + gap)
        pdc = float(dd["pdc"][0]) if np.isfinite(dd["pdc"][0]) else o0
        gap_bp = float(dd["gap_bp"][0]) if np.isfinite(dd["gap_bp"][0]) else 0.0
        o_exact = pdc * (1.0 + gap_bp / 1e4) if np.isfinite(pdc) and pdc > 0 else o0
        opens[idx_d] = o_exact
        prev_closes[idx_d] = pdc
        abs_move[idx_d, m_a[ok]] = np.abs(c_a[ok] / o_exact - 1.0)

    # Causal rolling mean over strictly prior `lookback` expiry days (note: expiry days proxy; valid causal sigma)
    bounds = {}
    for idx_d in range(lookback, n_days):
        sig = np.nanmean(abs_move[idx_d - lookback:idx_d, :], axis=0)
        o_ = opens[idx_d]
        pc_ = prev_closes[idx_d]
        ub = max(o_, pc_) * (1.0 + sig)
        lb = min(o_, pc_) * (1.0 - sig)
        bounds[day_list[idx_d]] = (ub, lb)
    return bounds


def main():
    mm_dir = "/home/replay/mm"
    out_dir = "/home/replay/mm/out/stage5_w4_d1"
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    print("=== Stage 5 Wave 4: High-VIX 0DTE VRP + Cheap-IV MTF Breakout Long Gamma [STRICTLY D1 2016-2021] ===", flush=True)

    df = pd.read_parquet(os.path.join(mm_dir, "in", "stage5_w3_mtf_panel_2016_2023_v1.parquet"))
    df = df[df["d"] <= "2021-12-31"].reset_index(drop=True)
    d1_days = sorted(df["d"].unique())

    vol_df = pd.read_parquet(os.path.join(mm_dir, "in", "cboe_vol_daily_to2023_v1.parquet"))
    vol_df["date"] = vol_df["date"].astype(str)
    vol_df = vol_df.sort_values("date").reset_index(drop=True)
    vol_df["vix_prev"] = vol_df["vix"].shift(1)
    vol_df["vix9d_prev"] = vol_df["vix9d"].shift(1)
    vol_df["vix3m_prev"] = vol_df["vix3m"].shift(1)
    vol_df["term_prev"] = vol_df["vix9d_prev"] / vol_df["vix3m_prev"]
    vix_map = vol_df.set_index("date")[["vix_prev", "vix9d_prev", "vix3m_prev", "term_prev"]].to_dict("index")

    cols = [c for c in df.columns if c != "d"]
    day_data = {}
    for d, g in df.groupby("d", sort=False):
        dd = {c: g[c].to_numpy() for c in cols}
        vm = vix_map.get(d, {})
        dd["vix_prev"] = float(vm.get("vix_prev", np.nan))
        dd["term_prev"] = float(vm.get("term_prev", np.nan))
        day_data[d] = dd
    del df

    opra_cache = {}
    for d in d1_days:
        p = os.path.join(mm_dir, "in", "opra_0dte", f"{d}.parquet")
        if os.path.exists(p):
            opra_cache[d] = load_opra_day(p)
    noise_bounds = compute_zarattini_noise_bounds(d1_days, day_data, lookback=14)
    print(f"Loaded {len(opra_cache)} D1 OPRA days + Zarattini bounds in {time.time()-t0:.1f}s", flush=True)

    rng = np.random.default_rng(20261124)
    results = []

    def rec(track, name, trades, min_n_pass=50):
        st = summarize(trades, rng)
        st["track"] = track
        st["name"] = name
        # Relax min N slightly to 40 for rare High-VIX/Bear regime diagnostics (tracked explicitly!)
        if st.get("n", 0) >= min_n_pass and st.get("mean_usd", -1) > 0 and st.get("lo95_usd", -1) > 0 and st.get("ex2_usd", -1) > 0:
            st["pass_w4"] = True
        else:
            st["pass_w4"] = False
        results.append(st)

    # =========================================================================
    # TRACK 4A: HIGH-VIX / FEAR-REGIME 0DTE VRP (Put / Call / Straddle)
    # =========================================================================
    print("\n--- Running TRACK 4A: High-VIX & Bear-Regime 0DTE VRP ---", flush=True)
    vix_gates = {
        "VIX_GE18": lambda dd, i, q: dd["vix_prev"] >= 18.0,
        "VIX_GE20": lambda dd, i, q: dd["vix_prev"] >= 20.0,
        "VIX_GE22": lambda dd, i, q: dd["vix_prev"] >= 22.0,
        "VIX_GE25": lambda dd, i, q: dd["vix_prev"] >= 25.0,
        "BEAR_DN200": lambda dd, i, q: dd["above200_1d"][i] == 0,
        "VIX_GE20_OR_BEAR": lambda dd, i, q: dd["vix_prev"] >= 20.0 or dd["above200_1d"][i] == 0,
        "VIX_GE20_IV100": lambda dd, i, q: dd["vix_prev"] >= 20.0 and straddle_iv_ratio(dd, i, q)[0] > 1.00,
        "VIX_GE18_IV110": lambda dd, i, q: dd["vix_prev"] >= 18.0 and straddle_iv_ratio(dd, i, q)[0] > 1.10,
        "VIX_GE20_BACKWD": lambda dd, i, q: dd["vix_prev"] >= 20.0 and dd["term_prev"] > 1.00,
        "VIX_GE20_CONTANGO": lambda dd, i, q: dd["vix_prev"] >= 20.0 and dd["term_prev"] < 1.00,
        "VIX_GE20_VWAP_UP": lambda dd, i, q: dd["vix_prev"] >= 20.0 and dd["vwap_bp"][i] > 0,
        "VIX_GE20_VWAP_DN": lambda dd, i, q: dd["vix_prev"] >= 20.0 and dd["vwap_bp"][i] < 0,
    }
    for m_sig in (599, 659, 719, 779, 854, 869, 884):
        tlbl = f"{m_sig//60:02d}{m_sig%60:02d}"
        for gname, gfn in vix_gates.items():
            for struct, fn in [
                ("PUT_S20_EOD", lambda q, k0, ms: sim_short_opt(q, k0, ms, "P", 2.0, None)),
                ("PUT_S25_TP50", lambda q, k0, ms: sim_short_opt(q, k0, ms, "P", 2.5, 0.50)),
                ("CALL_S25_TP50", lambda q, k0, ms: sim_short_opt(q, k0, ms, "C", 2.5, 0.50)),
                ("STRAD_S175_TP50", lambda q, k0, ms: sim_short_straddle(q, k0, ms, 1.75, 0.50)),
                ("STRAD_S175_EOD", lambda q, k0, ms: sim_short_straddle(q, k0, ms, 1.75, None)),
            ]:
                trades = []
                for d in d1_days:
                    dd = day_data[d]
                    if dd["is_fomc_rate"][0] == 1:
                        continue
                    qmap = opra_cache.get(d)
                    if not qmap:
                        continue
                    pos = int(np.searchsorted(dd["m"], m_sig))
                    if pos >= len(dd["m"]) or dd["m"][pos] != m_sig:
                        continue
                    if not gfn(dd, pos, qmap):
                        continue
                    k0 = int(np.floor(float(dd["close"][pos]) + 0.5))
                    res = fn(qmap, k0, m_sig)
                    if res is not None:
                        trades.append((d, res[0], res[1], res[2], res[3], res[4]))
                rec("4A_HIGHVIX", f"T{tlbl}_{gname}__{struct}", trades, min_n_pass=40)

    # =========================================================================
    # TRACK 4B: CHEAP-IV + MTF MOMENTUM / BREAKOUT LONG 0DTE GAMMA
    # =========================================================================
    print("--- Running TRACK 4B: Cheap-IV + MTF Breakout / Momentum LONG 0DTE Gamma ---", flush=True)

    def eval_breakout(sig_fn, exec_fn, m_min=600, m_max=900, iv_max=None):
        trades = []
        for d in d1_days:
            dd = day_data[d]
            qmap = opra_cache.get(d)
            if not qmap:
                continue
            side_arr = sig_fn(d, dd)
            m_arr = dd["m"]
            cands = np.where((m_arr >= m_min) & (m_arr <= m_max) & (side_arr != 0))[0]
            if len(cands) == 0:
                continue
            idx = int(cands[0])
            m_sig = int(m_arr[idx])
            if iv_max is not None:
                ivr, _ = straddle_iv_ratio(dd, idx, qmap)
                if not (np.isfinite(ivr) and ivr < iv_max):
                    continue
            side = int(side_arr[idx])
            k0 = int(np.floor(float(dd["close"][idx]) + 0.5))
            res = exec_fn(qmap, k0, m_sig, side)
            if res is not None:
                trades.append((d, res[0], res[1], res[2], res[3], res[4]))
        return trades

    def sig_orb(d, dd, dir_mode="both", mtf_align=False, rvol_min=0.0):
        up = dd["orh_bp"] > 5.0
        dn = dd["orl_bp"] < -5.0
        if mtf_align:
            up = up & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_1h"] >= 0) & (dd["vwap_bp"] > 0)
            dn = dn & (dd["ema_tr_15m"] < 0) & (dd["ema_tr_1h"] <= 0) & (dd["vwap_bp"] < 0)
        if rvol_min > 0:
            up = up & (dd["rvol_5m"] >= rvol_min)
            dn = dn & (dd["rvol_5m"] >= rvol_min)
        if dir_mode == "up":
            return np.where(up, 1, 0)
        if dir_mode == "dn":
            return np.where(dn, -1, 0)
        return np.where(up, 1, np.where(dn, -1, 0))

    def sig_zarattini(d, dd, check_every=30, dir_mode="both"):
        nb = noise_bounds.get(d)
        if nb is None:
            return np.zeros(len(dd["m"]), dtype=np.int8)
        ub, lb = nb
        offs = dd["m"] - M0
        on_slot = (offs >= 30) & ((offs % check_every) == (check_every - 1))
        c = dd["close"]
        u_v = ub[np.clip(offs, 0, NM - 1)]
        l_v = lb[np.clip(offs, 0, NM - 1)]
        up = on_slot & (c > u_v)
        dn = on_slot & (c < l_v)
        if dir_mode == "up":
            return np.where(up, 1, 0)
        if dir_mode == "dn":
            return np.where(dn, -1, 0)
        return np.where(up, 1, np.where(dn, -1, 0))

    def sig_boll_cont(d, dd, tf="15m", mtf=False):
        """INVERSE of reversal: breakout CONTINUATION outside BOLL with higher-TF trend + NATR rising!"""
        done = dd[f"done_{tf}"] == 1
        up = done & (dd[f"bz_{tf}"] > 2.0) & (dd[f"rvol_{tf}"] >= 1.3)
        dn = done & (dd[f"bz_{tf}"] < -2.0) & (dd[f"rvol_{tf}"] >= 1.3)
        if mtf:
            up = up & (dd["ema_tr_1h"] > 0) & (dd["ema_tr_4h"] >= 0) & (dd[f"natr_up_{tf}"] > 0)
            dn = dn & (dd["ema_tr_1h"] < 0) & (dd["ema_tr_4h"] <= 0) & (dd[f"natr_up_{tf}"] > 0)
        return np.where(up, 1, np.where(dn, -1, 0))

    def sig_mtf_all_align_break(d, dd):
        """All 5 intraday TFs + daily aligned in same direction with ADX > 20 & VWAP breakout."""
        up = (dd["done_5m"] == 1) & (dd["above200_1d"] == 1) & (dd["ema_tr_4h"] > 0) & (dd["ema_tr_1h"] > 0) & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_5m"] > 0) & (dd["adx_15m"] > 25) & (dd["rvol_5m"] >= 1.5)
        dn = (dd["done_5m"] == 1) & (dd["above200_1d"] == 0) & (dd["ema_tr_4h"] < 0) & (dd["ema_tr_1h"] < 0) & (dd["ema_tr_15m"] < 0) & (dd["ema_tr_5m"] < 0) & (dd["adx_15m"] > 25) & (dd["rvol_5m"] >= 1.5)
        return np.where(up, 1, np.where(dn, -1, 0))

    def sig_gao_intraday_mom(d, dd, min_bp=40.0):
        """Gao et al. (2018) Market Intraday Momentum: morning move 09:30..14:30 predicts last 60-90m!"""
        at = dd["m"] == 869  # 14:30
        up = at & (dd["day_ret_bp"] > min_bp) & (dd["vwap_bp"] > 0)
        dn = at & (dd["day_ret_bp"] < -min_bp) & (dd["vwap_bp"] < 0)
        return np.where(up, 1, np.where(dn, -1, 0))

    b_sigs = [
        ("ORB_BOTH", lambda d, dd: sig_orb(d, dd, "both", False, 0.0)),
        ("ORB_MTF_RVOL15", lambda d, dd: sig_orb(d, dd, "both", True, 1.5)),
        ("ORB_UP_MTF", lambda d, dd: sig_orb(d, dd, "up", True, 1.2)),
        ("ORB_DN_MTF", lambda d, dd: sig_orb(d, dd, "dn", True, 1.2)),
        ("ZARATTINI_30m_BOTH", lambda d, dd: sig_zarattini(d, dd, 30, "both")),
        ("ZARATTINI_15m_BOTH", lambda d, dd: sig_zarattini(d, dd, 15, "both")),
        ("ZARATTINI_30m_UP", lambda d, dd: sig_zarattini(d, dd, 30, "up")),
        ("ZARATTINI_30m_DN", lambda d, dd: sig_zarattini(d, dd, 30, "dn")),
        ("BOLL_CONT_5m_MTF", lambda d, dd: sig_boll_cont(d, dd, "5m", True)),
        ("BOLL_CONT_15m_MTF", lambda d, dd: sig_boll_cont(d, dd, "15m", True)),
        ("MTF_ALL_ALIGN_ADX25", sig_mtf_all_align_break),
        ("GAO_MOM_1430_40bp", lambda d, dd: sig_gao_intraday_mom(d, dd, 40.0)),
        ("GAO_MOM_1430_80bp", lambda d, dd: sig_gao_intraday_mom(d, dd, 80.0)),
    ]
    b_execs = [
        ("LONG_30m", lambda q, k0, ms, s: sim_long_opt(q, k0, ms, "C" if s > 0 else "P", hold_min=30)),
        ("LONG_60m", lambda q, k0, ms, s: sim_long_opt(q, k0, ms, "C" if s > 0 else "P", hold_min=60)),
        ("LONG_EOD_S50_TP200", lambda q, k0, ms, s: sim_long_opt(q, k0, ms, "C" if s > 0 else "P", hold_min=None, stop_frac=0.50, tp_mult=2.0)),
        ("LONG_EOD_NOSTOP", lambda q, k0, ms, s: sim_long_opt(q, k0, ms, "C" if s > 0 else "P", hold_min=None)),
        ("DEBIT1_60m", lambda q, k0, ms, s: sim_debit_spr(q, k0, ms, "C" if s > 0 else "P", width=1, hold_min=60)),
        ("DEBIT2_EOD", lambda q, k0, ms, s: sim_debit_spr(q, k0, ms, "C" if s > 0 else "P", width=2, hold_min=400)),
    ]
    for sname, sfn in b_sigs:
        for iv_tag, iv_m in [("ALL_IV", None), ("CHEAP_IV095", 0.95), ("CHEAP_IV085", 0.85)]:
            for ename, efn in b_execs:
                tr = eval_breakout(sfn, efn, m_min=600, m_max=900, iv_max=iv_m)
                rec("4B_BREAKOUT_LONG", f"{sname}_{iv_tag}__{ename}", tr, min_n_pass=50)

    with open(os.path.join(out_dir, "wave4_d1_summary_v1.json"), "w") as f:
        json.dump(results, f, indent=1)

    print(f"\nTotal Wave 4 candidates tested on D1 (2016-2021): {len(results)} in {time.time()-t0:.1f}s")
    for trk in ("4A_HIGHVIX", "4B_BREAKOUT_LONG"):
        sub = [r for r in results if r["track"] == trk and r.get("n", 0) >= 35]
        sub.sort(key=lambda r: (r.get("pass_w4", False), r.get("lo95_ret", -999.0), r.get("mean_usd", -999.0)), reverse=True)
        n_p = sum(1 for r in sub if r.get("pass_w4"))
        print(f"\n================ {trk} (tested={len([r for r in results if r['track']==trk])}, N>=35: {len(sub)}, PASS_W4={n_p}) ================")
        for r in sub[:18]:
            print(f"  {'PASS' if r['pass_w4'] else '    '} {r['name']:52s} | N={r['n']:3d} | Win={r['win']:.3f} (St={r['stop_r']:.2f},TP={r['tp_r']:.2f}) | Mean=${r['mean_usd']:+6.2f} (Lo95=${r['lo95_usd']:+6.2f}, Mid=${r['mid_usd']:+6.2f}) | Ret={r['ret_pct']:+5.2f}% (Lo95={r['lo95_ret']:+5.2f}%) | Yrs={r['yrs_pos']} | Wrst=${r['worst_usd']:+6.1f}")


if __name__ == "__main__":
    main()
