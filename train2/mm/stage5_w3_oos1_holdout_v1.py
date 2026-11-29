"""
Stage 5 Wave 3 Sealed OOS1 (2022-2023) Real OPRA NBBO Holdout Validator.
Evaluates ONLY the 3 pre-registered frozen Wave 3 finalists (W3-F1, W3-F2, W3-F3)
across D1 (2016-2021), sealed OOS1 (2022-2023), and ALL (2016-2023), with 6 execution
stress scenarios and $100k Layer 6 (1% risk-per-trade) account replay.
"""
from __future__ import annotations

import json
import os
import time
import numpy as np
import pandas as pd

from stage5_w3_mtf_0dte_search_v1 import M0, NM, EXIT_HARD, load_opra_day, get_quote_causal
from stage5_w3b_plateau_stress_d1_v1 import straddle_iv_ratio, sim_short_opt_lag, sim_short_strad_lag


def summarize_period(trades: list[dict], yr_min: int, yr_max: int, rng: np.random.Generator) -> dict:
    sub = [t for t in trades if yr_min <= t["yr"] <= yr_max]
    n = len(sub)
    if n < 5:
        return {"n": n, "pass": False}
    pnls = np.array([t["pnl_usd"] for t in sub], dtype=np.float64)
    mids = np.array([t["mid_usd"] for t in sub], dtype=np.float64)
    denoms = np.array([t["denom"] for t in sub], dtype=np.float64)
    rets = pnls / denoms * 100.0
    yrs = np.array([t["yr"] for t in sub])

    mean_usd = float(pnls.mean())
    mid_usd = float(mids.mean())
    cost_usd = mid_usd - mean_usd
    win = float((pnls > 0).mean())
    stop_r = float(sum(1 for t in sub if t["reason"] == "stop") / n)
    tp_r = float(sum(1 for t in sub if t["reason"] == "tp") / n)
    worst = float(pnls.min())
    ex2 = float(np.sort(pnls)[:-2].mean()) if n > 5 else mean_usd

    B = 2000
    blk = 5
    n_blk = (n + blk - 1) // blk
    starts = rng.integers(0, n, size=(B, n_blk))
    samp = ((starts[:, :, None] + np.arange(blk)[None, None, :]) % n).reshape(B, -1)[:, :n]
    lo95_usd = float(np.percentile(pnls[samp].mean(axis=1), 5.0))
    lo95_ret = float(np.percentile(rets[samp].mean(axis=1), 5.0))

    by_yr = {}
    yrs_pos = 0
    for y in range(yr_min, yr_max + 1):
        mk = yrs == y
        if mk.any():
            s = float(pnls[mk].sum())
            by_yr[str(y)] = {"n": int(mk.sum()), "mean": round(float(pnls[mk].mean()), 2), "sum": round(s, 1), "win": round(float((pnls[mk] > 0).mean()), 3)}
            if s > 0:
                yrs_pos += 1

    # $100k Layer 6 (1% risk per trade, max 10 contracts, sized by stop_risk_denom)
    eq = 100000.0
    peak = eq
    max_dd = 0.0
    eq_rets = []
    tot_c = 0
    worst_acct = 0.0
    for t in sub:
        risk_c = max(t["denom"], 100.0)
        c = max(1, min(10, int(eq * 0.01 / risk_c)))
        tot_c += c
        dp = t["pnl_usd"] * c
        eq_rets.append(dp / eq)
        eq += dp
        worst_acct = min(worst_acct, dp)
        peak = max(peak, eq)
        max_dd = max(max_dd, (peak - eq) / peak)
    n_yrs = max(1, yr_max - yr_min + 1)
    cagr = ((eq / 100000.0) ** (1.0 / n_yrs) - 1.0) * 100.0
    arr_r = np.array(eq_rets)
    sharpe = float(arr_r.mean() / (arr_r.std(ddof=1) + 1e-12) * np.sqrt(len(arr_r) / n_yrs)) if len(arr_r) > 2 else 0.0

    oos_pass = (n >= 30 and mean_usd > 0 and ex2 > 0 and (lo95_usd > 0 or (yrs_pos == len(by_yr) and mean_usd > 0)))
    return {
        "n": n,
        "win": round(win, 3),
        "stop_r": round(stop_r, 3),
        "tp_r": round(tp_r, 3),
        "mean_usd": round(mean_usd, 2),
        "lo95_usd": round(lo95_usd, 2),
        "mid_usd": round(mid_usd, 2),
        "cost_usd": round(cost_usd, 2),
        "ex2_usd": round(ex2, 2),
        "ret_pct": round(float(rets.mean()), 2),
        "lo95_ret": round(lo95_ret, 2),
        "worst_usd": round(worst, 1),
        "yrs_pos": f"{yrs_pos}/{len(by_yr)}",
        "by_yr": by_yr,
        "l6_100k": {
            "end_eq": round(eq, 1),
            "cagr_pct": round(cagr, 2),
            "max_dd_pct": round(max_dd * 100.0, 2),
            "sharpe": round(sharpe, 2),
            "avg_c": round(tot_c / n, 2),
            "worst_usd": round(worst_acct, 1),
        },
        "pass": bool(oos_pass),
    }


def run_finalist(days, day_data, opra_cache, m_sig, cond_fn, kind, stop_m, tp_f, min_cred,
                 delay=0, slip=0.0, stop_lag=1):
    trades = []
    for d in days:
        dd = day_data[d]
        if dd["is_fomc_rate"][0] == 1:
            continue
        qmap = opra_cache.get(d)
        if not qmap:
            continue
        m_arr = dd["m"]
        pos = np.searchsorted(m_arr, m_sig)
        if pos >= len(m_arr) or m_arr[pos] != m_sig:
            continue
        iv_r, strad_usd = straddle_iv_ratio(dd, int(pos), qmap)
        if not cond_fn(dd, int(pos), iv_r):
            continue
        spot = float(dd["close"][pos])
        k0 = int(np.floor(spot + 0.5))
        if kind == "strad":
            res = sim_short_strad_lag(qmap, k0, m_sig + delay, stop_m, tp_f, min_cred, slip, stop_lag)
        else:
            res = sim_short_opt_lag(qmap, k0, m_sig + delay, "P", stop_m, tp_f, 0, min_cred, slip, stop_lag)
        if res is not None:
            trades.append({
                "date": d, "yr": int(d[:4]), "m_sig": m_sig, "k0": k0, "spot": round(spot, 2),
                "iv_ratio": round(float(iv_r), 3) if np.isfinite(iv_r) else np.nan,
                "credit_usd": round(res[3], 1), "pnl_usd": round(res[0], 2), "mid_usd": round(res[1], 2),
                "cost_usd": round(res[1] - res[0], 2), "denom": round(res[2], 1), "reason": res[4],
            })
    return trades


def main():
    mm_dir = "/home/replay/mm"
    out_dir = "/home/replay/mm/out/stage5_w3_oos1"
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    print("=== Stage 5 Wave 3 SEALED OOS1 (2022-2023) Real OPRA NBBO Holdout Validation ===", flush=True)

    df = pd.read_parquet(os.path.join(mm_dir, "in", "stage5_w3_mtf_panel_2016_2023_v1.parquet"))
    all_days = sorted(df["d"].unique())
    cols = [c for c in df.columns if c != "d"]
    day_data = {d: {c: g[c].to_numpy() for c in cols} for d, g in df.groupby("d", sort=False)}
    del df

    opra_cache = {}
    for d in all_days:
        p = os.path.join(mm_dir, "in", "opra_0dte", f"{d}.parquet")
        if os.path.exists(p):
            opra_cache[d] = load_opra_day(p)
    print(f"Loaded {len(opra_cache)} total 2016-2023 OPRA NBBO days in {time.time()-t0:.1f}s", flush=True)

    finalists = [
        ("W3_F1_1300_STRAD_IV100", 779, lambda dd, i, iv: np.isfinite(iv) and iv > 1.00, "strad", 1.75, 0.50, 40.0),
        ("W3_F2_1445_PUT_IV125",   884, lambda dd, i, iv: np.isfinite(iv) and iv > 1.25, "put",   2.50, 0.50, 20.0),
        ("W3_F3_1430_PUT_L1_IV115_ANTITOP", 869,
         lambda dd, i, iv: dd["above200_1d"][i] == 1 and np.isfinite(iv) and iv > 1.15 and dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80,
         "put", 2.50, 0.50, 20.0),
    ]
    stresses = [
        ("delay_1m",      1, 0.00, 1),
        ("slip_1c",       0, 0.01, 1),
        ("d1m_s1c",       1, 0.01, 1),
        ("stop_lag2_s1c", 0, 0.01, 2),
        ("slip_2c",       0, 0.02, 1),
    ]

    rng = np.random.default_rng(20261124)
    summary = {}
    for fname, ms, cfn, kind, sm, tpf, mc in finalists:
        print(f"\n================ {fname} (m={ms}, {kind}, S{sm}, TP{tpf}) ================", flush=True)
        base_tr = run_finalist(all_days, day_data, opra_cache, ms, cfn, kind, sm, tpf, mc)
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
            tr_s = run_finalist(all_days, day_data, opra_cache, ms, cfn, kind, sm, tpf, mc, dly, slp, slag)
            sd1 = summarize_period(tr_s, 2016, 2021, rng)
            soos = summarize_period(tr_s, 2022, 2023, rng)
            sall = summarize_period(tr_s, 2016, 2023, rng)
            st_res[sname] = {"d1": sd1, "oos1": soos, "all": sall}
            print(f"  [STRESS {sname:13s}] D1=${sd1['mean_usd']:+6.2f} (Lo95=${sd1['lo95_usd']:+6.2f}) | "
                  f"OOS1=${soos['mean_usd']:+6.2f} (Lo95=${soos['lo95_usd']:+6.2f}, Yrs={soos['yrs_pos']}) | "
                  f"ALL=${sall['mean_usd']:+6.2f} (Lo95=${sall['lo95_usd']:+6.2f}, Yrs={sall['yrs_pos']})")

        summary[fname] = {"d1": s_d1, "oos1": s_oos, "all": s_all, "stress": st_res}

    with open(os.path.join(out_dir, "stage5_w3_oos1_summary_v1.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSaved {out_dir}/stage5_w3_oos1_summary_v1.json in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
