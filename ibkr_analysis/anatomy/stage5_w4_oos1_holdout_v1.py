"""
Stage 5 Wave 4 Sealed OOS1 (2022-2023) Real OPRA NBBO Holdout Validator.
Evaluates ONLY the 3 frozen Wave 4 finalists (W4-B1, W4-B3, W4-A1) across D1, sealed OOS1 (2022-2023), and ALL (2016-2023).
"""
from __future__ import annotations

import json
import os
import time
import numpy as np
import pandas as pd

from stage5_w3_mtf_0dte_search_v1 import M0, NM, EXIT_HARD, load_opra_day, sim_long_opt
from stage5_w3b_plateau_stress_d1_v1 import straddle_iv_ratio, sim_short_opt_lag
from stage5_w3_oos1_holdout_v1 import summarize_period
from stage5_w4_breakout_and_highvix_d1_v1 import compute_zarattini_noise_bounds


def main():
    mm_dir = "/home/replay/mm"
    out_dir = "/home/replay/mm/out/stage5_w4_oos1"
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    print("=== Stage 5 Wave 4 SEALED OOS1 (2022-2023) Real OPRA NBBO Holdout Validation ===", flush=True)

    df = pd.read_parquet(os.path.join(mm_dir, "in", "stage5_w3_mtf_panel_2016_2023_v1.parquet"))
    all_days = sorted(df["d"].unique())
    vol_df = pd.read_parquet(os.path.join(mm_dir, "in", "cboe_vol_daily_to2023_v1.parquet"))
    vol_df["date"] = vol_df["date"].astype(str)
    vol_df = vol_df.sort_values("date").reset_index(drop=True)
    vol_df["vix_prev"] = vol_df["vix"].shift(1)
    vix_map = vol_df.set_index("date")["vix_prev"].to_dict()

    cols = [c for c in df.columns if c != "d"]
    day_data = {}
    for d, g in df.groupby("d", sort=False):
        dd = {c: g[c].to_numpy() for c in cols}
        dd["vix_prev"] = float(vix_map.get(d, np.nan))
        day_data[d] = dd
    del df

    opra_cache = {}
    for d in all_days:
        p = os.path.join(mm_dir, "in", "opra_0dte", f"{d}.parquet")
        if os.path.exists(p):
            opra_cache[d] = load_opra_day(p)
    nb = compute_zarattini_noise_bounds(all_days, day_data, 14)
    print(f"Loaded {len(opra_cache)} total 2016-2023 OPRA NBBO days in {time.time()-t0:.1f}s", flush=True)

    def sig_z15_both(d, dd):
        b = nb.get(d)
        if b is None:
            return np.zeros(len(dd["m"]), np.int8)
        ub, lb = b
        offs = dd["m"] - M0
        on = (offs >= 30) & ((offs % 15) == 14)
        c = dd["close"]
        return np.where(on & (c > ub[np.clip(offs, 0, NM - 1)]), 1, np.where(on & (c < lb[np.clip(offs, 0, NM - 1)]), -1, 0))

    def sig_orb_up_mtf(d, dd):
        up = (dd["orh_bp"] > 5.0) & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_1h"] >= 0) & (dd["vwap_bp"] > 0) & (dd["rvol_5m"] >= 1.2)
        return np.where(up, 1, 0)

    def run_long(sig_fn, iv_max, delay=0, slip=0.0):
        trades = []
        for d in all_days:
            dd = day_data[d]
            qmap = opra_cache.get(d)
            if not qmap:
                continue
            side_arr = sig_fn(d, dd)
            m_arr = dd["m"]
            cands = np.where((m_arr >= 600) & (m_arr <= 900) & (side_arr != 0))[0]
            if len(cands) == 0:
                continue
            idx = int(cands[0])
            m_sig = int(m_arr[idx])
            ivr, _ = straddle_iv_ratio(dd, idx, qmap)
            if not (np.isfinite(ivr) and ivr < iv_max):
                continue
            side = int(side_arr[idx])
            spot = float(dd["close"][idx])
            k0 = int(np.floor(spot + 0.5))
            res = sim_long_opt(qmap, k0, m_sig + delay, "C" if side > 0 else "P", hold_min=None, stop_frac=0.50, tp_mult=2.0, slip=slip)
            if res is not None:
                trades.append({
                    "date": d, "yr": int(d[:4]), "m_sig": m_sig, "right": "C" if side > 0 else "P",
                    "k0": k0, "spot": round(spot, 2), "iv_ratio": round(float(ivr), 3),
                    "debit_usd": round(res[3], 1), "pnl_usd": round(res[0], 2), "mid_usd": round(res[1], 2),
                    "cost_usd": round(res[1] - res[0], 2), "denom": round(res[2], 1), "reason": res[4],
                })
        return trades

    def run_w4_a1(delay=0, slip=0.0, stop_lag=1):
        trades = []
        for d in all_days:
            dd = day_data[d]
            qmap = opra_cache.get(d)
            if not qmap or dd["is_fomc_rate"][0] == 1 or not (dd["vix_prev"] >= 18.0):
                continue
            pos = int(np.searchsorted(dd["m"], 854))
            if pos >= len(dd["m"]) or dd["m"][pos] != 854:
                continue
            ivr, _ = straddle_iv_ratio(dd, pos, qmap)
            if not (np.isfinite(ivr) and ivr > 1.10):
                continue
            spot = float(dd["close"][pos])
            k0 = int(np.floor(spot + 0.5))
            res = sim_short_opt_lag(qmap, k0, 854 + delay, "P", 2.5, 0.50, 0, 20.0, slip, stop_lag)
            if res is not None:
                trades.append({
                    "date": d, "yr": int(d[:4]), "m_sig": 854, "right": "P",
                    "k0": k0, "spot": round(spot, 2), "vix_prev": round(dd["vix_prev"], 2),
                    "iv_ratio": round(float(ivr), 3), "credit_usd": round(res[3], 1),
                    "pnl_usd": round(res[0], 2), "mid_usd": round(res[1], 2),
                    "cost_usd": round(res[1] - res[0], 2), "denom": round(res[2], 1), "reason": res[4],
                })
        return trades

    rng = np.random.default_rng(20261124)
    summary = {}
    configs = [
        ("W4_B1_ZAR15_BOTH_IV095_LONG", lambda dly, slp, slag: run_long(sig_z15_both, 0.95, dly, slp)),
        ("W4_B3_ORB_UP_MTF_IV085_LONG", lambda dly, slp, slag: run_long(sig_orb_up_mtf, 0.85, dly, slp)),
        ("W4_A1_1415_VIX18_IV110_PUT",  lambda dly, slp, slag: run_w4_a1(dly, slp, slag)),
    ]
    stresses = [("delay_1m", 1, 0.0, 1), ("slip_1c", 0, 0.01, 1), ("d1m_s1c", 1, 0.01, 1), ("slip_2c", 0, 0.02, 1)]

    for fname, runner in configs:
        print(f"\n================ {fname} ================", flush=True)
        base_tr = runner(0, 0.0, 1)
        pd.DataFrame(base_tr).to_csv(os.path.join(out_dir, f"{fname}_trades_2016_2023.csv"), index=False)
        s_d1 = summarize_period(base_tr, 2016, 2021, rng)
        s_oos = summarize_period(base_tr, 2022, 2023, rng)
        s_all = summarize_period(base_tr, 2016, 2023, rng)
        for lbl, st in [("D1   2016-2021", s_d1), ("OOS1 2022-2023", s_oos), ("ALL  2016-2023", s_all)]:
            print(f"  [{lbl}] N={st['n']:3d} | Win={st['win']:.3f} (St={st['stop_r']:.2f},TP={st['tp_r']:.2f}) | "
                  f"Mean=${st['mean_usd']:+6.2f} (Lo95=${st['lo95_usd']:+6.2f}, Mid=${st['mid_usd']:+6.2f}, Cost=${st['cost_usd']:.2f}) | "
                  f"Ex2=${st['ex2_usd']:+6.2f} | Ret={st['ret_pct']:+5.2f}% (Lo95={st['lo95_ret']:+5.2f}%) | Wrst=${st['worst_usd']:+6.1f} | Yrs={st['yrs_pos']} | PASS={st['pass']}")
            print(f"      by_yr: {st['by_yr']}")
            print(f"      $100k L6: {st['l6_100k']}")
        st_res = {}
        for sname, dly, slp, slag in stresses:
            tr_s = runner(dly, slp, slag)
            sd1 = summarize_period(tr_s, 2016, 2021, rng)
            soos = summarize_period(tr_s, 2022, 2023, rng)
            sall = summarize_period(tr_s, 2016, 2023, rng)
            st_res[sname] = {"d1": sd1, "oos1": soos, "all": sall}
            print(f"  [STRESS {sname:8s}] D1=${sd1['mean_usd']:+6.2f} (Lo95=${sd1['lo95_usd']:+6.2f}) | "
                  f"OOS1=${soos['mean_usd']:+6.2f} (Lo95=${soos['lo95_usd']:+6.2f}, Yrs={soos['yrs_pos']}) | "
                  f"ALL=${sall['mean_usd']:+6.2f} (Lo95=${sall['lo95_usd']:+6.2f}, Yrs={sall['yrs_pos']})")
        summary[fname] = {"d1": s_d1, "oos1": s_oos, "all": s_all, "stress": st_res}

    with open(os.path.join(out_dir, "stage5_w4_oos1_summary_v1.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSaved {out_dir}/stage5_w4_oos1_summary_v1.json in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
