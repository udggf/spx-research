"""Line 2: Scheduled US Economic News Releases Inside RTH (10:00 NY & 14:00/14:30 FOMC).

Strictly follows D:\\0dte\\ibkr_analysis\\anatomy\\ag_intraday\\PREREG_2026-11-27_intraday-edge-search_v1.md.
Uses D:\\0dte\\market_data\\hf_spy_stock_1m.parquet (UTC bar-START -> NY bar-END = ts + 1 min)
and official 2016-2025 release dates from ALFRED (rid=192 JOLTS, rid=97 New Home Sales),
Federal Reserve (scheduled 14:00 NY FOMC meetings), and deterministic official schedules
for ISM Manufacturing (1st US trading day), ISM Services (3rd US trading day), and
Conference Board Consumer Confidence (last Tuesday of month).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
HF_SPY = pathlib.Path(r"D:\0dte\market_data\hf_spy_stock_1m.parquet")
CAL_JSON = HERE / "official_calendar_2016_2025.json"

# Non-scheduled / off-hours emergency Fed statements (excluded per PREREG)
NON_1400_FOMC = {
    "2019-10-11",  # repo operations statement
    "2020-03-03",  # 10:00 AM emergency COVID cut
    "2020-03-15",  # Sunday emergency COVID cut
    "2020-03-23",  # 08:00 AM unlimited QE statement
    "2020-03-31",  # FIMA repo facility statement
    "2020-08-27",  # Jackson Hole AIT statement
    "2025-08-22",  # Jackson Hole 2025 statement
}


def fast_auc(y: np.ndarray, score: np.ndarray) -> float:
    m = np.isfinite(y) & np.isfinite(score)
    y = y[m]
    score = score[m]
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n1 < 5 or n0 < 5:
        return float("nan")
    order = np.argsort(score, kind="mergesort")
    s_sorted = score[order]
    y_sorted = y[order]
    n = len(s_sorted)
    ranks = np.empty(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        ranks[i : j + 1] = 0.5 * (i + j) + 1.0
        i = j + 1
    r1 = float(np.sum(ranks[y_sorted == 1]))
    return (r1 - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def bootstrap_auc(y: np.ndarray, score: np.ndarray, n_boot: int = 2000, seed: int = 42, alpha_bonf: float = 0.05):
    m = np.isfinite(y) & np.isfinite(score)
    y = y[m]
    score = score[m]
    pt = fast_auc(y, score)
    n = len(y)
    if not np.isfinite(pt) or n < 12:
        return pt, float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    aucs = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        aucs[b] = fast_auc(y[idx], score[idx])
    aucs = aucs[np.isfinite(aucs)]
    lo95, hi95 = np.quantile(aucs, [0.025, 0.975])
    q_b = max(alpha_bonf / 2.0, 1.0 / (len(aucs) + 1))
    lo_b = float(np.quantile(aucs, q_b))
    return float(pt), float(lo95), float(hi95), lo_b


def build_schedules(trading_dates: list[str], official: dict) -> dict[str, list[str]]:
    tset = set(trading_dates)
    by_ym: dict[str, list[str]] = {}
    for d in trading_dates:
        if "2016-01-01" <= d <= "2025-12-31":
            by_ym.setdefault(d[:7], []).append(d)

    ism_mfg = []
    ism_svc = []
    conf_board = []
    for ym, ds in sorted(by_ym.items()):
        ds = sorted(ds)
        if len(ds) >= 1:
            ism_mfg.append(ds[0])  # 1st business day of month
        if len(ds) >= 3:
            ism_svc.append(ds[2])  # 3rd business day of month
        # Last Tuesday of calendar month (if trading day; else nearest prior Tuesday)
        tues = [x for x in ds if dt.date.fromisoformat(x).weekday() == 1]
        if tues:
            conf_board.append(tues[-1])

    jolts = sorted(d for d in official["jolts"] if d in tset and "2016-01-01" <= d <= "2025-12-31")
    nhs = sorted(d for d in official["nhs"] if d in tset and "2016-01-01" <= d <= "2025-12-31")
    fomc = sorted(d for d in official["fomc"] if d in tset and d not in NON_1400_FOMC and "2016-01-01" <= d <= "2025-12-31")

    pooled_1000 = sorted(set(ism_mfg) | set(ism_svc) | set(jolts) | set(conf_board) | set(nhs))
    return {
        "ALL_1000": pooled_1000,
        "ISM_MFG": ism_mfg,
        "ISM_SVC": ism_svc,
        "JOLTS": jolts,
        "CONF_BOARD": conf_board,
        "NEW_HOME_SALES": nhs,
        "FOMC_1400": fomc,
    }


def main():
    print("Loading hf_spy_stock_1m.parquet...", flush=True)
    df = pd.read_parquet(HF_SPY, columns=["ts", "close", "volume"])
    # hf_spy ts is UTC bar-START (14:30 UTC = 09:30-09:31 NY bar -> bar-END is ts + 1 min)
    ts_end_ny = (pd.to_datetime(df["ts"], utc=True) + pd.Timedelta(minutes=1)).dt.tz_convert("America/New_York").dt.tz_localize(None)
    df["date"] = ts_end_ny.dt.strftime("%Y-%m-%d")
    df["minute"] = ts_end_ny.dt.hour * 60 + ts_end_ny.dt.minute
    df = df[(df["date"] >= "2016-01-01") & (df["date"] <= "2025-12-31") & (df["minute"] >= 571) & (df["minute"] <= 960)]
    df = df.sort_values(["date", "minute"]).drop_duplicates(["date", "minute"], keep="last")

    # Fast lookup: day -> {minute: (close, volume)}
    close_by_day = {}
    vol_by_day = {}
    for d, g in df.groupby("date"):
        close_by_day[d] = dict(zip(g["minute"].to_numpy(), g["close"].to_numpy()))
        vol_by_day[d] = dict(zip(g["minute"].to_numpy(), g["volume"].to_numpy()))

    official = json.loads(CAL_JSON.read_text(encoding="utf-8"))
    sched = build_schedules(sorted(close_by_day.keys()), official)

    # Zero-look-ahead volume spike audit (just proves release timestamp hits the exact minute!)
    vol_audit = {}
    for name, dates in sched.items():
        rel_m = 840 if name == "FOMC_1400" else 600  # 14:00 (840) or 10:00 (600)
        ratios = []
        for d in dates:
            vm = vol_by_day.get(d, {})
            # bar ending at rel_m+1 (e.g. 10:00-10:01) vs bar ending at rel_m (09:59-10:00)
            v_post = vm.get(rel_m + 1)
            v_pre = vm.get(rel_m)
            if v_post and v_pre and v_pre > 0:
                ratios.append(v_post / v_pre)
        vol_audit[name] = {
            "n_days": len(dates),
            "median_release_min_vol_ratio": round(float(np.median(ratios)), 2) if ratios else None,
        }
    print("=== RELEASE MINUTE VOLUME SPIKE AUDIT (post-release 1m / pre-release 1m) ===")
    for k, v in vol_audit.items():
        print(f"  {k:16s} | n={v['n_days']:4d} | median vol jump = {v['median_release_min_vol_ratio']}x")

    N_VARIANTS_LINE2 = 46
    results = []

    def eval_spec(group: str, dates: list[str], t_start: int, t_dec: int, t_exit: int, label_in: str, label_h: str):
        rows = []
        for d in dates:
            cm = close_by_day.get(d, {})
            p0 = cm.get(t_start)
            p1 = cm.get(t_dec)
            p2 = cm.get(t_exit)
            if p0 and p1 and p2 and p0 > 0 and p1 > 0:
                r_in = p1 / p0 - 1.0
                r_out = p2 / p1 - 1.0
                if r_out != 0.0:
                    rows.append((d, d[:4], d[:7], r_in, r_out, 1 if r_out > 0 else 0))
        rdf = pd.DataFrame(rows, columns=["date", "year", "ym", "x", "ret_out", "y"])
        b = rdf[rdf["date"] <= "2019-12-31"]
        c = rdf[(rdf["date"] >= "2020-01-01") & (rdf["date"] <= "2023-12-31")]
        rep = rdf[rdf["date"] >= "2024-01-01"]

        raw_b = fast_auc(b["y"].to_numpy(), b["x"].to_numpy())
        if not np.isfinite(raw_b):
            return
        sign = 1.0 if raw_b >= 0.5 else -1.0
        auc_b = raw_b if sign > 0 else 1.0 - raw_b

        auc_c, ci_lo, ci_hi, bonf_lo = bootstrap_auc(
            c["y"].to_numpy(), sign * c["x"].to_numpy(), n_boot=2000, seed=77, alpha_bonf=0.05 / N_VARIANTS_LINE2
        )
        auc_rep = fast_auc(rep["y"].to_numpy(), sign * rep["x"].to_numpy())

        # Directional average return (follow Build sign: long if sign*x > 0 else short)
        c_dir = np.where(sign * c["x"].to_numpy() > 0, c["ret_out"].to_numpy(), -c["ret_out"].to_numpy())
        rep_dir = np.where(sign * rep["x"].to_numpy() > 0, rep["ret_out"].to_numpy(), -rep["ret_out"].to_numpy())
        c_hit = float(np.mean(c_dir > 0)) if len(c_dir) else float("nan")
        rep_hit = float(np.mean(rep_dir > 0)) if len(rep_dir) else float("nan")

        # Yearly consistency on Check (2020-2023)
        yr_aucs = {}
        for yr, yg in c.groupby("year"):
            yr_aucs[yr] = round(fast_auc(yg["y"].to_numpy(), sign * yg["x"].to_numpy()), 4)
        valid_y = [v for v in yr_aucs.values() if np.isfinite(v)]
        yrs_gt50 = f"{sum(1 for v in valid_y if v > 0.50)}/{len(valid_y)}"

        # Monthly consistency on Check (only meaningful when >= 8 obs/month, else report yearly)
        mo_aucs = {}
        for ym, mg in c.groupby("ym"):
            a = fast_auc(mg["y"].to_numpy(), sign * mg["x"].to_numpy())
            if np.isfinite(a):
                mo_aucs[ym] = round(a, 4)

        results.append({
            "group": group,
            "input": label_in,
            "horizon": label_h,
            "build_sign": int(sign),
            "n_build": int(len(b)),
            "n_check": int(len(c)),
            "n_report": int(len(rep)),
            "auc_build": round(auc_b, 4),
            "auc_check": round(auc_c, 4) if np.isfinite(auc_c) else None,
            "ci95_lo": round(ci_lo, 4) if np.isfinite(ci_lo) else None,
            "ci95_hi": round(ci_hi, 4) if np.isfinite(ci_hi) else None,
            "bonf_lo": round(bonf_lo, 4) if np.isfinite(bonf_lo) else None,
            "check_hit_pct": round(c_hit * 100.0, 1) if np.isfinite(c_hit) else None,
            "check_mean_dir_ret_pct": round(float(np.mean(c_dir)) * 100.0, 3) if len(c_dir) else None,
            "check_years_gt50": yrs_gt50,
            "check_yearly_aucs": yr_aucs,
            "auc_report": round(auc_rep, 4) if np.isfinite(auc_rep) else None,
            "report_hit_pct": round(rep_hit * 100.0, 1) if np.isfinite(rep_hit) else None,
            "report_mean_dir_ret_pct": round(float(np.mean(rep_dir)) * 100.0, 3) if len(rep_dir) else None,
        })

    # 10:00 NY releases (6 groups x 2 init x 3 horizons = 36 variants)
    for grp in ["ALL_1000", "ISM_MFG", "ISM_SVC", "JOLTS", "CONF_BOARD", "NEW_HOME_SALES"]:
        for init_m, label_in in [(5, "10:00->10:05"), (15, "10:00->10:15")]:
            t_dec = 600 + init_m
            for h in (30, 60, 120):
                eval_spec(grp, sched[grp], 600, t_dec, t_dec + h, label_in, f"+{h}m")

    # 14:00 NY FOMC statement (2 init x 3 horizons = 6 variants)
    for init_m, label_in in [(5, "14:00->14:05"), (15, "14:00->14:15")]:
        t_dec = 840 + init_m
        for t_ex, label_h in [(t_dec + 30, "+30m"), (t_dec + 60, "+60m"), (955, "to_15:55")]:
            eval_spec("FOMC_1400", sched["FOMC_1400"], 840, t_dec, t_ex, label_in, label_h)

    # 14:30 NY FOMC press conference (2 inputs x 2 horizons = 4 variants)
    eval_spec("FOMC_1430_PC", sched["FOMC_1400"], 840, 870, 900, "14:00->14:30", "+30m")
    eval_spec("FOMC_1430_PC", sched["FOMC_1400"], 840, 870, 955, "14:00->14:30", "to_15:55")
    eval_spec("FOMC_1430_PC", sched["FOMC_1400"], 870, 885, 915, "14:30->14:45", "+30m")
    eval_spec("FOMC_1430_PC", sched["FOMC_1400"], 870, 885, 955, "14:30->14:45", "to_15:55")

    out = {
        "n_variants_line": len(results),
        "vol_audit": vol_audit,
        "results": results,
    }
    (HERE / "line2_news_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"\n=== LINE 2 LEADERBOARD (top 15 by Check AUC out of {len(results)} variants) ===")
    top = sorted([r for r in results if r["auc_check"] is not None], key=lambda x: x["auc_check"], reverse=True)[:15]
    for r in top:
        print(
            f"{r['group']:14s} | {r['input']:12s} | {r['horizon']:8s} | sgn={r['build_sign']:+d} | "
            f"n(B/C/R)={r['n_build']}/{r['n_check']}/{r['n_report']} | "
            f"Build={r['auc_build']:.4f} | Check={r['auc_check']:.4f} CI=[{r['ci95_lo']},{r['ci95_hi']}] Bonf={r['bonf_lo']} "
            f"yrs={r['check_years_gt50']} dirRet={r['check_mean_dir_ret_pct']:+.3f}% | "
            f"Rep={r['auc_report']} dirRet={r['report_mean_dir_ret_pct']}%"
        )

    print("\n=== ALL FOMC VARIANTS ===")
    for r in results:
        if r["group"].startswith("FOMC"):
            print(
                f"{r['group']:14s} | {r['input']:12s} | {r['horizon']:8s} | sgn={r['build_sign']:+d} | "
                f"n(B/C/R)={r['n_build']}/{r['n_check']}/{r['n_report']} | "
                f"Build={r['auc_build']:.4f} | Check={r['auc_check']:.4f} CI=[{r['ci95_lo']},{r['ci95_hi']}] Bonf={r['bonf_lo']} "
                f"yrs={r['check_years_gt50']} dirRet={r['check_mean_dir_ret_pct']:+.3f}% | "
                f"Rep={r['auc_report']} dirRet={r['report_mean_dir_ret_pct']}%"
            )


if __name__ == "__main__":
    main()
