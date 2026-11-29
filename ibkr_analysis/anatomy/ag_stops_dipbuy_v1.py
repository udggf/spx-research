"""Part 2: Minute-level hard stops and half-sales for Dip-buy calls v2.0 (85 trades, 2016-2025).

Pre-registered in:
  D:\\0dte\\ibkr_analysis\\anatomy\\PREREG_2026-11-27_ag-stops-and-profit-taking_v1.md
Reuses loaders and baseline logic from ag_exit_model_v2.py (untouched).

Run:
  py -3.14 -I -X utf8 D:\\0dte\\ibkr_analysis\\anatomy\\ag_stops_dipbuy_v1.py
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

ANAT = r"D:\0dte\ibkr_analysis\anatomy"
if ANAT not in sys.path:
    sys.path.insert(0, ANAT)

import ag_exit_model_v2 as v2  # noqa: E402

OUT_CSV = os.path.join(ANAT, "ag_stops_dipbuy_trades_v1.csv")
OUT_JSON = os.path.join(ANAT, "ag_stops_dipbuy_summary_v1.json")
SEED = 20261127
N_BOOT = 2000


def ret_from_bid(bid: float, paid: float) -> float:
    return (bid - paid - v2.COMM_RT) / paid


def first_pos_fill_after(el_trig: int, q_el_pos: np.ndarray, q_day_pos: np.ndarray, q_min_pos: np.ndarray, q_bid_pos: np.ndarray, base_el: int, base_day: int, base_min: int, base_bid: float):
    """Fill strictly at first positive bid with elapsed >= el_trig + 1 (capped at baseline exit)."""
    idx = int(np.searchsorted(q_el_pos, el_trig + 1, side="left"))
    if idx < len(q_el_pos) and int(q_el_pos[idx]) <= base_el:
        return int(q_day_pos[idx]), int(q_min_pos[idx]), float(q_bid_pos[idx]), int(q_el_pos[idx])
    return base_day, base_min, base_bid, base_el


def paired_boot_ci90(r_arm: np.ndarray, r_base: np.ndarray, yrs: float, seed: int = SEED) -> tuple[float, float]:
    """90% paired trade-bootstrap CI for delta money/year (at 10% sizing)."""
    n = len(r_arm)
    if n == 0:
        return float("nan"), float("nan")
    du = np.log(np.maximum(1.0 + 0.10 * r_arm, 1e-9)) - np.log(np.maximum(1.0 + 0.10 * r_base, 1e-9))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    diffs = du[idx].sum(axis=1) / yrs * 100.0
    lo, hi = np.quantile(diffs, [0.05, 0.95])
    return float(lo), float(hi)


def main():
    NS = v2.load_be_namespace()
    d = NS["d"]
    plan_df = pd.read_csv(v2.PLAN_CSV)
    opra_df = pd.read_parquet(v2.INTRA_OPT)
    ref_base = pd.read_csv(v2.TRADES_CSV)

    paths, dropped = NS["build_real"]("2016-01-04", "2025-12-23")
    assert len(paths) == len(plan_df) == len(ref_base) == 85 and dropped == 0

    # Need SPY 1m bars for entry day (t=0) AND holding days (t=1..L)
    need_dates = set()
    for p in paths:
        i0 = p["i"]
        for t in range(0, p["L"] + 1):
            need_dates.add(str(d[i0 + t]))
    spy_by_date = v2.load_spy_minutes(need_dates)

    opra_df = opra_df.sort_values(["symbol", "date", "minute"], kind="mergesort")
    opra_by_sd = {}
    for (sym, dt_s), g in opra_df.groupby(["symbol", "date"], sort=False):
        opra_by_sd[(sym, dt_s)] = (
            g["minute"].values.astype(np.int32),
            g["bid"].values.astype(np.float64),
            g["ask"].values.astype(np.float64),
        )

    rows_out = []
    gap_stats = []

    for idx_t, (row, p, rref) in enumerate(zip(plan_df.itertuples(), paths, ref_base.itertuples())):
        entry_dt = str(row.entry)[:10]
        assert entry_dt == p["date"] == str(rref.entry_date)[:10]
        assert row.trigger == p["tg"] == rref.trigger
        sym = row.symbol
        paid = float(row.paid_ask_close)
        i = p["i"]
        L = p["L"]
        kb = p["kb"]
        year = int(entry_dt[:4])
        half = "2016-19" if year <= 2019 else "2020-25"

        # Entry day SPY 1m bars -> entry_day_low and entry_day_close
        sm0, so0, sh0, sl0, scl0, _ = spy_by_date[entry_dt]
        entry_day_low = float(np.min(sl0))
        entry_day_close = float(scl0[-1])

        # Gather ALL OPRA quotes across days t = 1..L
        all_el, all_day, all_min, all_bid = [], [], [], []
        for t in range(1, L + 1):
            dt_s = str(d[i + t])
            qm, qb, _ = opra_by_sd[(sym, dt_s)]
            fin = np.isfinite(qb)
            if fin.any():
                qm_f = qm[fin]
                qb_f = qb[fin]
                all_el.append((t - 1) * 389 + (qm_f - 570))
                all_day.append(np.full(len(qm_f), t, dtype=np.int32))
                all_min.append(qm_f)
                all_bid.append(qb_f)

        q_el_all = np.concatenate(all_el)
        q_day_all = np.concatenate(all_day)
        q_min_all = np.concatenate(all_min)
        q_bid_all = np.concatenate(all_bid)

        pos_mask = q_bid_all > 0.0
        q_el_pos = q_el_all[pos_mask]
        q_day_pos = q_day_all[pos_mask]
        q_min_pos = q_min_all[pos_mask]
        q_bid_pos = q_bid_all[pos_mask]

        # Step 0: Exact baseline exit = last finite bid on day <= kb
        kb_idx = int(np.flatnonzero(q_day_all <= kb)[-1])
        base_day = int(q_day_all[kb_idx])
        base_min = int(q_min_all[kb_idx])
        base_bid = float(q_bid_all[kb_idx])
        base_el = int(q_el_all[kb_idx])
        base_ret = ret_from_bid(base_bid, paid)

        # Verify EXACT match to ag_exit_trades_v2.csv!
        assert base_day == int(rref.base_exit_day), f"Day mismatch trade {idx_t}: {base_day} vs {rref.base_exit_day}"
        assert base_min == int(rref.base_exit_min), f"Min mismatch trade {idx_t}: {base_min} vs {rref.base_exit_min}"
        assert abs(base_bid - float(rref.base_exit_bid)) < 1e-6, f"Bid mismatch trade {idx_t}"
        assert abs(base_ret * 100.0 - float(rref.base_ret_pct)) < 0.02, f"Ret mismatch trade {idx_t}: {base_ret*100} vs {rref.base_ret_pct}"

        # Overnight gap stats (Part 1 #4): entry->day1 open, worst overnight gap during t=1..kb, and day1 open call bid vs paid
        prev_c = entry_day_close
        night1_gap = None
        worst_night_gap = 1e9
        for t in range(1, kb + 1):
            dt_s = str(d[i + t])
            _, sot, _, _, sclt, _ = spy_by_date[dt_s]
            g_pct = (float(sot[0]) / prev_c - 1.0) * 100.0
            if t == 1:
                night1_gap = g_pct
            if g_pct < worst_night_gap:
                worst_night_gap = g_pct
            prev_c = float(sclt[-1])
        d1_idx = np.flatnonzero(q_day_all == 1)
        d1_open_bid = float(q_bid_all[d1_idx[0]]) if len(d1_idx) else float("nan")
        d1_open_ret = ret_from_bid(d1_open_bid, paid) * 100.0 if math.isfinite(d1_open_bid) else float("nan")
        gap_stats.append({
            "entry_date": entry_dt, "trigger": row.trigger, "half": half,
            "night1_spy_gap_pct": round(night1_gap, 3),
            "worst_night_spy_gap_pct": round(worst_night_gap, 3),
            "day1_open_call_ret_pct": round(d1_open_ret, 2),
            "base_ret_pct": round(base_ret * 100.0, 2),
        })

        # Candidate OPRA quotes strictly before baseline exit (t=1..kb, el < base_el)
        pre_mask = q_el_all < base_el
        pre_el = q_el_all[pre_mask]
        pre_day = q_day_all[pre_mask]
        pre_min = q_min_all[pre_mask]
        pre_bid = q_bid_all[pre_mask]

        # Helper to record one arm row
        def add_arm(arm: str, ret_val: float, triggered: bool, trig_day, trig_min, fill_day, fill_min, fill_bid, half1_ret=None, half2_ret=None, stop_hit: bool = False):
            rows_out.append({
                "trade_id": idx_t,
                "entry_date": entry_dt,
                "year": year,
                "half": half,
                "trigger": row.trigger,
                "group": "A+B" if row.trigger in ("A", "B") else "C",
                "symbol": sym,
                "paid": paid,
                "arm": arm,
                "triggered": bool(triggered),
                "stop_hit": bool(stop_hit),
                "trig_day": trig_day,
                "trig_min": trig_min,
                "fill_day": fill_day,
                "fill_min": fill_min,
                "fill_bid": round(fill_bid, 4) if fill_bid is not None else None,
                "ret": ret_val,
                "ret_pct": round(ret_val * 100.0, 2),
                "base_ret": base_ret,
                "base_ret_pct": round(base_ret * 100.0, 2),
                "half1_ret_pct": round(half1_ret * 100.0, 2) if half1_ret is not None else None,
                "half2_ret_pct": round(half2_ret * 100.0, 2) if half2_ret is not None else None,
            })

        # BASE
        add_arm("BASE", base_ret, False, base_day, base_min, base_day, base_min, base_bid)

        # Arm 1: S50 (bid <= 0.50 * paid at any minute)
        hit50 = np.flatnonzero(pre_bid <= 0.50 * paid)
        if len(hit50):
            k = int(hit50[0])
            fd, fm, fb, fel = first_pos_fill_after(int(pre_el[k]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            add_arm("S50", ret_from_bid(fb, paid), True, int(pre_day[k]), int(pre_min[k]), fd, fm, fb, stop_hit=True)
        else:
            add_arm("S50", base_ret, False, base_day, base_min, base_day, base_min, base_bid, stop_hit=False)

        # Arm 2: S70 (bid <= 0.30 * paid at any minute)
        hit70 = np.flatnonzero(pre_bid <= 0.30 * paid)
        if len(hit70):
            k = int(hit70[0])
            fd, fm, fb, fel = first_pos_fill_after(int(pre_el[k]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            add_arm("S70", ret_from_bid(fb, paid), True, int(pre_day[k]), int(pre_min[k]), fd, fm, fb, stop_hit=True)
        else:
            add_arm("S70", base_ret, False, base_day, base_min, base_day, base_min, base_bid, stop_hit=False)

        # Arm 3: SL (SPY 1-minute close < entry_day_low at any minute strictly before base_el)
        sl_trig = None
        for t in range(1, kb + 1):
            dt_s = str(d[i + t])
            smt, _, _, _, sclt, _ = spy_by_date[dt_s]
            el_spy = (t - 1) * 389 + (smt - 570)
            valid_sl = (smt <= 958) & (el_spy < base_el) & (sclt < entry_day_low)
            if valid_sl.any():
                k = int(np.flatnonzero(valid_sl)[0])
                sl_trig = (t, int(smt[k]), int(el_spy[k]))
                break
        if sl_trig is not None:
            td, tm, tel = sl_trig
            fd, fm, fb, fel = first_pos_fill_after(tel, q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            add_arm("SL", ret_from_bid(fb, paid), True, td, tm, fd, fm, fb, stop_hit=True)
        else:
            add_arm("SL", base_ret, False, base_day, base_min, base_day, base_min, base_bid, stop_hit=False)

        # Arm 4: H50 (sell half first time bid >= 1.50 * paid; hold other half to normal exit)
        hit_h50 = np.flatnonzero(pre_bid >= 1.50 * paid)
        if len(hit_h50):
            k = int(hit_h50[0])
            fd, fm, fb, fel = first_pos_fill_after(int(pre_el[k]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            r1 = ret_from_bid(fb, paid)
            r2 = base_ret
            add_arm("H50", 0.5 * (r1 + r2), True, int(pre_day[k]), int(pre_min[k]), fd, fm, fb, half1_ret=r1, half2_ret=r2)
        else:
            add_arm("H50", base_ret, False, base_day, base_min, base_day, base_min, base_bid, half1_ret=base_ret, half2_ret=base_ret)

        # Arm 5: H100 (sell half first time bid >= 2.00 * paid; hold other half to normal exit)
        hit_h100 = np.flatnonzero(pre_bid >= 2.00 * paid)
        if len(hit_h100):
            k = int(hit_h100[0])
            fd, fm, fb, fel = first_pos_fill_after(int(pre_el[k]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            r1 = ret_from_bid(fb, paid)
            r2 = base_ret
            add_arm("H100", 0.5 * (r1 + r2), True, int(pre_day[k]), int(pre_min[k]), fd, fm, fb, half1_ret=r1, half2_ret=r2)
        else:
            add_arm("H100", base_ret, False, base_day, base_min, base_day, base_min, base_bid, half1_ret=base_ret, half2_ret=base_ret)

        # Arm 6: H50+S70 (H50 and S70 active together)
        k_h = int(hit_h50[0]) if len(hit_h50) else None
        k_s = int(hit70[0]) if len(hit70) else None
        if k_s is not None and (k_h is None or int(pre_el[k_s]) <= int(pre_el[k_h])):
            # S70 hit first -> sell all
            fd, fm, fb, fel = first_pos_fill_after(int(pre_el[k_s]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            r_all = ret_from_bid(fb, paid)
            add_arm("H50+S70", r_all, True, int(pre_day[k_s]), int(pre_min[k_s]), fd, fm, fb, half1_ret=r_all, half2_ret=r_all, stop_hit=True)
        elif k_h is not None:
            # H50 hit first -> sell half 1 at >= el_h + 1
            fd1, fm1, fb1, fel1 = first_pos_fill_after(int(pre_el[k_h]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
            r1 = ret_from_bid(fb1, paid)
            # Check if S70 hits AFTER H50 fill on remaining half
            rem_s = np.flatnonzero((pre_el > fel1) & (pre_bid <= 0.30 * paid))
            if len(rem_s):
                ks2 = int(rem_s[0])
                fd2, fm2, fb2, _ = first_pos_fill_after(int(pre_el[ks2]), q_el_pos, q_day_pos, q_min_pos, q_bid_pos, base_el, base_day, base_min, base_bid)
                r2 = ret_from_bid(fb2, paid)
                add_arm("H50+S70", 0.5 * (r1 + r2), True, int(pre_day[k_h]), int(pre_min[k_h]), fd1, fm1, fb1, half1_ret=r1, half2_ret=r2, stop_hit=True)
            else:
                add_arm("H50+S70", 0.5 * (r1 + base_ret), True, int(pre_day[k_h]), int(pre_min[k_h]), fd1, fm1, fb1, half1_ret=r1, half2_ret=base_ret, stop_hit=False)
        else:
            add_arm("H50+S70", base_ret, False, base_day, base_min, base_day, base_min, base_bid, half1_ret=base_ret, half2_ret=base_ret, stop_hit=False)

    out_df = pd.DataFrame(rows_out)
    out_df.to_csv(OUT_CSV, index=False)

    # Print Step 0 Baseline Verification
    print("=== STEP 0: BASELINE VERIFICATION (EXACT MATCH TO ag_exit_trades_v2.csv CONFIRMED) ===")
    base_only = out_df[out_df["arm"] == "BASE"]
    for grp in ("A+B", "C", "ALL"):
        sub = base_only if grp == "ALL" else base_only[base_only["group"] == grp]
        s1 = sub[sub["half"] == "2016-19"]["ret"].to_numpy()
        s2 = sub[sub["half"] == "2020-25"]["ret"].to_numpy()
        sa = sub["ret"].to_numpy()
        print(
            f"  {grp:3s} | n={len(sa):2d} ({len(s1)}/{len(s2)}) | "
            f"2016-19={v2.money_yr(s1, 4.0):+.2f}%/yr | 2020-25={v2.money_yr(s2, 6.0):+.2f}%/yr | "
            f"All10y={v2.money_yr(sa, 10.0):+.2f}%/yr | Worst={sa.min()*100:+.1f}% | MaxDD10={v2.max_dd_10(sa):.1f}%"
        )

    # Print Overnight Gap Stats (Part 1 #4)
    gdf = pd.DataFrame(gap_stats)
    print("\n=== OVERNIGHT GAP STATS ACROSS 85 DIP-BUY v2.0 TRADES (PART 1 #4) ===")
    for lbl, sub in [("ALL 85", gdf), ("A+B (39)", gdf[gdf["trigger"].isin(["A", "B"])]), ("C (46)", gdf[gdf["trigger"] == "C"])]:
        g1 = sub["night1_spy_gap_pct"].to_numpy()
        gw = sub["worst_night_spy_gap_pct"].to_numpy()
        c1 = sub["day1_open_call_ret_pct"].dropna().to_numpy()
        print(
            f"  {lbl:8s} | Night-1 SPY gap: min={g1.min():+.2f}%, p10={np.percentile(g1,10):+.2f}%, med={np.median(g1):+.2f}% | "
            f"Worst hold-night SPY gap: min={gw.min():+.2f}%, p10={np.percentile(gw,10):+.2f}% | "
            f"Day-1 open call P&L: min={c1.min():+.1f}%, p10={np.percentile(c1,10):+.1f}%, med={np.median(c1):+.1f}%"
        )

    # Evaluate all 6 arms vs BASE for A+B (primary) and C (separate)
    summary = {"baseline": {}, "gaps": {}, "arms": []}
    for lbl, sub in [("ALL", gdf), ("A+B", gdf[gdf["trigger"].isin(["A", "B"])]), ("C", gdf[gdf["trigger"] == "C"])]:
        g1 = sub["night1_spy_gap_pct"].to_numpy()
        gw = sub["worst_night_spy_gap_pct"].to_numpy()
        c1 = sub["day1_open_call_ret_pct"].dropna().to_numpy()
        summary["gaps"][lbl] = {
            "n": int(len(sub)),
            "night1_min_pct": round(float(g1.min()), 2),
            "night1_p10_pct": round(float(np.percentile(g1, 10)), 2),
            "night1_med_pct": round(float(np.median(g1)), 2),
            "worst_hold_night_min_pct": round(float(gw.min()), 2),
            "worst_hold_night_p10_pct": round(float(np.percentile(gw, 10)), 2),
            "day1_open_call_min_pct": round(float(c1.min()), 1),
            "day1_open_call_p10_pct": round(float(np.percentile(c1, 10)), 1),
            "n_night1_gap_below_neg1pct": int(np.sum(g1 <= -1.0)),
            "n_night1_gap_below_neg2pct": int(np.sum(g1 <= -2.0)),
        }

    for grp in ("A+B", "C"):
        print(f"\n=== PART 2 ARMS vs BASELINE — GROUP: {grp} ===")
        b_sub = out_df[(out_df["arm"] == "BASE") & (out_df["group"] == grp)].sort_values("trade_id")
        r_b1 = b_sub[b_sub["half"] == "2016-19"]["ret"].to_numpy()
        r_b2 = b_sub[b_sub["half"] == "2020-25"]["ret"].to_numpy()
        r_ba = b_sub["ret"].to_numpy()
        bm1, bm2, bma = v2.money_yr(r_b1, 4.0), v2.money_yr(r_b2, 6.0), v2.money_yr(r_ba, 10.0)
        # Ex top 2 baseline trades
        top2_idx = np.argsort(r_ba)[-2:]
        keep_ex2 = np.ones(len(r_ba), dtype=bool)
        keep_ex2[top2_idx] = False
        b_ex2 = v2.money_yr(r_ba[keep_ex2], 10.0)
        summary["baseline"][grp] = {
            "n": int(len(r_ba)), "money_yr_16_19": round(bm1, 2), "money_yr_20_25": round(bm2, 2),
            "money_yr_all": round(bma, 2), "money_yr_ex2": round(b_ex2, 2),
            "worst_pct": round(float(r_ba.min() * 100.0), 1), "max_dd10_pct": round(v2.max_dd_10(r_ba), 1),
        }

        for arm in ("S50", "S70", "SL", "H50", "H100", "H50+S70"):
            a_sub = out_df[(out_df["arm"] == arm) & (out_df["group"] == grp)].sort_values("trade_id")
            r_a1 = a_sub[a_sub["half"] == "2016-19"]["ret"].to_numpy()
            r_a2 = a_sub[a_sub["half"] == "2020-25"]["ret"].to_numpy()
            r_aa = a_sub["ret"].to_numpy()

            am1, am2, ama = v2.money_yr(r_a1, 4.0), v2.money_yr(r_a2, 6.0), v2.money_yr(r_aa, 10.0)
            dm1, dm2, dma = am1 - bm1, am2 - bm2, ama - bma
            ci_lo, ci_hi = paired_boot_ci90(r_aa, r_ba, 10.0, seed=SEED)
            better = int(np.sum((r_aa - r_ba) > 1e-9))
            worse = int(np.sum((r_aa - r_ba) < -1e-9))
            trig_n = int(a_sub["triggered"].sum())

            # Ex top 2 trades (sorted by arm return AND by baseline top-2 for clean paired view)
            a_ex2_paired = v2.money_yr(r_aa[keep_ex2], 10.0)
            top2_arm = np.argsort(r_aa)[-2:]
            km_arm = np.ones(len(r_aa), dtype=bool)
            km_arm[top2_arm] = False
            a_ex2_own = v2.money_yr(r_aa[km_arm], 10.0)

            stopped_mask = a_sub["stop_hit"].to_numpy()
            n_stopped = int(stopped_mask.sum())
            n_stopped_rec = int(np.sum(stopped_mask & (r_ba > 0.0)))

            confirmed = bool(dm1 > 0.0 and dm2 > 0.0 and ci_lo > 0.0)
            rec = {
                "group": grp, "arm": arm,
                "n_trig": trig_n, "better": better, "worse": worse,
                "d_money_16_19": round(dm1, 2), "d_money_20_25": round(dm2, 2), "d_money_all": round(dma, 2),
                "money_all": round(ama, 2), "ci90_lo": round(ci_lo, 2), "ci90_hi": round(ci_hi, 2),
                "ex2_own_money_yr": round(a_ex2_own, 2), "d_ex2_paired": round(a_ex2_paired - b_ex2, 2),
                "worst_pct": round(float(r_aa.min() * 100.0), 1),
                "max_dd10_pct": round(v2.max_dd_10(r_aa), 1),
                "n_stopped": n_stopped, "stopped_then_recovered": n_stopped_rec,
                "status": "CONFIRMED" if confirmed else "NOT_CONFIRMED",
            }
            summary["arms"].append(rec)
            stop_str = f"stop={n_stopped} (rec={n_stopped_rec})" if arm in ("S50", "S70", "SL", "H50+S70") else "stop=-"
            print(
                f"  {arm:7s} | trig={trig_n:2d} B/W={better:2d}/{worse:2d} | "
                f"d16-19={dm1:+5.2f} d20-25={dm2:+5.2f} dAll={dma:+5.2f}%/yr | "
                f"CI90=[{ci_lo:+5.2f},{ci_hi:+5.2f}] | ex2={a_ex2_own:+5.2f} (dEx2={a_ex2_paired-b_ex2:+5.2f}) | "
                f"worst={rec['worst_pct']:+5.1f}% dd10={rec['max_dd10_pct']:4.1f}% | {stop_str} | {rec['status']}"
            )

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(f"\nSaved {OUT_CSV} ({len(out_df)} rows) and {OUT_JSON}")


if __name__ == "__main__":
    main()
