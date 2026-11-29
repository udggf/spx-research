"""
Stage 6 SEALED OOS (2024-2025) Holdout Validation for Frozen 1-Trading-DTE Finalists:
  - S6-F1:    Weekend (cal_dte>=3) Short ATM Straddle (Fri 15:50 -> Mon 15:50, zero-drop exact intrinsic fallback)
  - S6-F1-L9: Same with Monday causal 1.75x stop / 50% TP
  - S6-F2:    Intraday 1-DTE Defined-Risk Long ATM Call (ORB_UP + 15m/1h EMA + VWAP + RVOL>=1.2, S50/TP200, same-day 15:50)
  - S6-F3:    Overnight 1-DTE Short 1-OTM Call (UP200 + Non-Macro, 15:50 -> Next 11:00)

Evaluates D1 (2022-2023), SEALED OOS (2024-2025), and ALL (2022-2025) across 4 OPRA-calibrated stress levels.
"""
from __future__ import annotations

import json
import os
import time
import numpy as np
import pandas as pd

from stage6_1dte_search_d1_v1 import CACHE_DIR, OUT_DIR, build_opt_lookup
from stage6_1dte_audit_d1_v1 import sim_strad_exact, sim_1leg_exact


def summarize_period(trades: list[dict], y0: int, y1: int, rng: np.random.Generator) -> dict:
    sub = [t for t in trades if y0 <= t["yr"] <= y1]
    n = len(sub)
    if n < 5:
        return {"n": n, "pass": False}
    pnls = np.array([t["pnl_usd"] for t in sub], dtype=np.float64)
    mids = np.array([t["mid_usd"] for t in sub], dtype=np.float64)
    denoms = np.array([t["denom"] for t in sub], dtype=np.float64)
    rets = pnls / denoms * 100.0
    yrs = np.array([t["yr"] for t in sub])
    qtrs = np.array([f"{t['date'][:4]}Q{(int(t['date'][5:7])-1)//3+1}" for t in sub])

    mean_usd = float(pnls.mean())
    mid_usd = float(mids.mean())
    win = float((pnls > 0).mean())
    st_r = sum(1 for t in sub if t["reason"] == "stop") / n
    tp_r = sum(1 for t in sub if t["reason"] == "tp") / n
    worst = float(pnls.min())
    ex2 = float(np.sort(pnls)[:-2].mean()) if n > 5 else mean_usd

    B, blk = 2000, 5
    n_blk = (n + blk - 1) // blk
    starts = rng.integers(0, n, size=(B, n_blk))
    samp = ((starts[:, :, None] + np.arange(blk)[None, None, :]) % n).reshape(B, -1)[:, :n]
    lo95_usd = float(np.percentile(pnls[samp].mean(axis=1), 5.0))
    lo95_ret = float(np.percentile(rets[samp].mean(axis=1), 5.0))

    by_yr = {}
    yrs_pos = 0
    for y in range(y0, y1 + 1):
        mk = yrs == y
        if mk.any():
            s = float(pnls[mk].sum())
            by_yr[str(y)] = {"n": int(mk.sum()), "mean": round(float(pnls[mk].mean()), 2), "sum": round(s, 1), "win": round(float((pnls[mk] > 0).mean()), 3)}
            if s > 0:
                yrs_pos += 1
    q_pos = sum(1 for q in np.unique(qtrs) if pnls[qtrs == q].sum() > 0)
    q_tot = len(np.unique(qtrs))

    # $100k L6 account replay (conservative 1% risk budget per trade, max 10 contracts)
    eq, peak, max_dd = 100000.0, 100000.0, 0.0
    eq_rets, tot_c, worst_acct = [], 0, 0.0
    for t in sub:
        # For straddles/short options, size by 2x entry credit or denom (conservative tail budget); for long calls, size by debit
        risk_c = max(t["denom"], 200.0)
        c = max(1, min(10, int(eq * 0.01 / risk_c)))
        tot_c += c
        dp = t["pnl_usd"] * c
        eq_rets.append(dp / eq)
        eq += dp
        worst_acct = min(worst_acct, dp)
        peak = max(peak, eq)
        max_dd = max(max_dd, (peak - eq) / peak)
    n_yrs = max(1, y1 - y0 + 1)
    cagr = ((eq / 100000.0) ** (1.0 / n_yrs) - 1.0) * 100.0
    arr_r = np.array(eq_rets)
    sharpe = float(arr_r.mean() / (arr_r.std(ddof=1) + 1e-12) * np.sqrt(len(arr_r) / n_yrs)) if len(arr_r) > 2 else 0.0

    passed = (n >= 50 and mean_usd > 0 and ex2 > 0 and (lo95_usd > 0 or yrs_pos == len(by_yr)))
    return {
        "n": n, "win": round(win, 3), "stop_r": round(st_r, 2), "tp_r": round(tp_r, 2),
        "mean_usd": round(mean_usd, 2), "lo95_usd": round(lo95_usd, 2),
        "mid_usd": round(mid_usd, 2), "cost_usd": round(mid_usd - mean_usd, 2),
        "ex2_usd": round(ex2, 2), "ret_pct": round(float(rets.mean()), 2), "lo95_ret": round(lo95_ret, 2),
        "worst_usd": round(worst, 1), "yrs_pos": f"{yrs_pos}/{len(by_yr)}", "qtrs_pos": f"{q_pos}/{q_tot}",
        "by_yr": by_yr,
        "l6_100k": {"end_eq": round(eq, 1), "cagr_pct": round(cagr, 2), "max_dd_pct": round(max_dd * 100, 2),
                    "sharpe": round(sharpe, 2), "avg_c": round(tot_c / n, 2), "worst_usd": round(worst_acct, 1)},
        "pass": bool(passed),
    }


def load_split(tag: str):
    sp = pd.read_parquet(os.path.join(CACHE_DIR, f"mtf_stock_{tag}.parquet"))
    opt_df = pd.read_parquet(os.path.join(CACHE_DIR, f"opt_1dte_{tag}.parquet"))
    opt_map = build_opt_lookup(opt_df)
    del opt_df
    spot_map = sp.set_index(["dy", "m"])["close"].to_dict()
    cols = [c for c in sp.columns if c != "d"]
    day_data = {d: {c: g[c].to_numpy() for c in cols} for d, g in sp.groupby("d", sort=True)}
    return sorted(day_data.keys()), day_data, opt_map, spot_map


def run_all_finalists(day_list, day_data, opt_map, spot_map, hs: float = 0.015, delay: int = 0):
    out = {k: [] for k in ("S6_F1_WEEKEND_STRAD_MON1550", "S6_F1_L9_WEEKEND_STRAD_S175_TP50", "S6_F2_1DTE_ORB_UP_MTF_LONG_CALL", "S6_F3_UP200_SH_CALL_OTM1_N1100")}
    for d in day_list:
        dd = day_data[d]
        yr = int(d[:4])
        # EOD finalists (S6-F1, S6-F1-L9, S6-F3)
        p = int(np.searchsorted(dd["m"], 949))
        if p < len(dd["m"]) and dd["m"][p] == 949 and dd["next_dy"][p] > 0:
            dy, ndy = int(dd["dy"][p]), int(dd["next_dy"][p])
            spot = float(dd["close"][p])
            k0 = int(np.floor(spot + 0.5))
            if dd["cal_dte"][p] >= 3:
                r1 = sim_strad_exact(opt_map, spot_map, dy, ndy, k0, 949, 950, hs, delay, None, None)
                if r1 is not None:
                    out["S6_F1_WEEKEND_STRAD_MON1550"].append({"date": d, "yr": yr, "spot": round(spot, 2), "k0": k0, "credit_usd": round(r1[3], 1), "pnl_usd": round(r1[0], 2), "mid_usd": round(r1[1], 2), "denom": round(r1[2], 1), "reason": r1[4]})
                r1b = sim_strad_exact(opt_map, spot_map, dy, ndy, k0, 949, 950, hs, delay, 1.75, 0.50)
                if r1b is not None:
                    out["S6_F1_L9_WEEKEND_STRAD_S175_TP50"].append({"date": d, "yr": yr, "spot": round(spot, 2), "k0": k0, "credit_usd": round(r1b[3], 1), "pnl_usd": round(r1b[0], 2), "mid_usd": round(r1b[1], 2), "denom": round(r1b[2], 1), "reason": r1b[4]})
            if dd["above200_eod"][p] == 1 and dd["is_cpinfp_tmrw"][p] == 0 and dd["is_fomc_tmrw"][p] == 0:
                r3 = sim_1leg_exact(opt_map, spot_map, dy, ndy, k0 + 1, 949, "C", True, ndy, 660, None, None, hs, delay)
                if r3 is not None:
                    out["S6_F3_UP200_SH_CALL_OTM1_N1100"].append({"date": d, "yr": yr, "spot": round(spot, 2), "k0": k0 + 1, "credit_usd": round(r3[3], 1), "pnl_usd": round(r3[0], 2), "mid_usd": round(r3[1], 2), "denom": round(r3[2], 1), "reason": r3[4]})

        # Intraday S6-F2 (1-DTE ORB_UP_MTF Long Call, zero overnight risk!)
        if dd["next_dy"][0] > 0:
            sa = (dd["orh_bp"] > 5) & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_1h"] >= 0) & (dd["vwap_bp"] > 0) & (dd["rvol_5m"] >= 1.2)
            hits = np.where((dd["m"] >= 600) & (dd["m"] <= 900) & sa)[0]
            if len(hits):
                ix = int(hits[0])
                spot = float(dd["close"][ix])
                k0 = int(np.floor(spot + 0.5))
                r2 = sim_1leg_exact(opt_map, spot_map, int(dd["dy"][ix]), int(dd["next_dy"][ix]), k0, int(dd["m"][ix]), "C", False, int(dd["dy"][ix]), 950, 0.50, 2.0, hs, delay)
                if r2 is not None:
                    out["S6_F2_1DTE_ORB_UP_MTF_LONG_CALL"].append({"date": d, "yr": yr, "m_sig": int(dd["m"][ix]), "spot": round(spot, 2), "k0": k0, "debit_usd": round(r2[3], 1), "pnl_usd": round(r2[0], 2), "mid_usd": round(r2[1], 2), "denom": round(r2[2], 1), "reason": r2[4]})
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("=== Stage 6 SEALED OOS (2024-2025) Holdout Validation: Frozen 1-Trading-DTE Finalists ===", flush=True)
    d1_days, d1_data, d1_opt, d1_spot = load_split("D1_2022_2023")
    oos_days, oos_data, oos_opt, oos_spot = load_split("OOS_2024_2025")

    stresses = [("OPRA_mean", 0.015, 0), ("OPRA_p75", 0.025, 0), ("STRESS_2x", 0.035, 0), ("DELAY_1m", 0.015, 1)]
    rng = np.random.default_rng(20261124)

    base_d1 = run_all_finalists(d1_days, d1_data, d1_opt, d1_spot, 0.015, 0)
    base_oos = run_all_finalists(oos_days, oos_data, oos_opt, oos_spot, 0.015, 0)

    summary = {}
    for fname in base_d1.keys():
        print(f"\n================ {fname} ================", flush=True)
        all_tr = base_d1[fname] + base_oos[fname]
        pd.DataFrame(all_tr).to_csv(os.path.join(OUT_DIR, f"{fname}_trades_2022_2025.csv"), index=False)

        sd1 = summarize_period(all_tr, 2022, 2023, rng)
        soos = summarize_period(all_tr, 2024, 2025, rng)
        sall = summarize_period(all_tr, 2022, 2025, rng)
        for lbl, st in [("D1  2022-2023", sd1), ("OOS 2024-2025", soos), ("ALL 2022-2025", sall)]:
            print(f"  [{lbl}] N={st['n']:3d} | Win={st['win']:.3f} (St={st['stop_r']:.2f},TP={st['tp_r']:.2f}) | "
                  f"Mean=${st['mean_usd']:+6.2f} (Lo95=${st['lo95_usd']:+6.2f}, Mid=${st['mid_usd']:+6.2f}, Cost=${st['cost_usd']:.2f}) | "
                  f"Ex2=${st['ex2_usd']:+6.2f} | Ret={st['ret_pct']:+5.2f}% | Wrst=${st['worst_usd']:+7.1f} | Yrs={st['yrs_pos']} Q={st['qtrs_pos']} | PASS={st['pass']}")
            print(f"      by_yr: {st['by_yr']}")
            print(f"      $100k L6: {st['l6_100k']}")

        # Worst 5 OOS trades
        df_o = pd.DataFrame(base_oos[fname])
        if len(df_o):
            print("  OOS Worst 5 trades:")
            print(df_o.nsmallest(5, "pnl_usd")[["date", "spot", "k0", "pnl_usd", "reason"]].to_string(index=False))

        # Stress tests on OOS & ALL
        st_out = {}
        for slbl, hs, dly in stresses[1:]:
            sd = run_all_finalists(d1_days, d1_data, d1_opt, d1_spot, hs, dly)[fname]
            so = run_all_finalists(oos_days, oos_data, oos_opt, oos_spot, hs, dly)[fname]
            st_d1 = summarize_period(sd, 2022, 2023, rng)
            st_oo = summarize_period(so, 2024, 2025, rng)
            st_al = summarize_period(sd + so, 2022, 2025, rng)
            st_out[slbl] = {"d1": st_d1, "oos": st_oo, "all": st_al}
            print(f"  [STRESS {slbl:9s}] D1=${st_d1['mean_usd']:+6.2f} (Lo95=${st_d1['lo95_usd']:+6.2f}) | "
                  f"OOS=${st_oo['mean_usd']:+6.2f} (Lo95=${st_oo['lo95_usd']:+6.2f}, Ex2=${st_oo['ex2_usd']:+6.2f}, Yrs={st_oo['yrs_pos']}) | "
                  f"ALL=${st_al['mean_usd']:+6.2f} (Lo95=${st_al['lo95_usd']:+6.2f}, Yrs={st_al['yrs_pos']})")

        summary[fname] = {"d1": sd1, "oos": soos, "all": sall, "stress": st_out}

    with open(os.path.join(OUT_DIR, "stage6_1dte_oos_summary_v1.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nDone in {time.time()-t0:.1f}s -> {OUT_DIR}")


if __name__ == "__main__":
    main()
