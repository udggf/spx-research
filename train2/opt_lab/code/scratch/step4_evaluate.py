#!/usr/bin/env python3
"""
Step 4: Mechanical Evaluation of Baseline vs Market for Polymarket Daily Lows
Generates Tables 1, 2, 3, 4 and outputs REPORT.md.
"""

import os
import sys
import math
import json
import gzip
import glob
import re
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("/home/gem/gem/lows_stage1")
PRICES_DIR = ROOT / "prices"
NWP_DIR = ROOT / "nwp"

CITIES = [
    ("NYC", "KLGA", "America/New_York", "F"),
    ("Chicago", "KORD", "America/Chicago", "F"),
    ("Atlanta", "KATL", "America/New_York", "F"),
    ("Dallas", "KDAL", "America/Chicago", "F"),
    ("Austin", "KAUS", "America/Chicago", "F"),
    ("Houston", "KHOU", "America/Chicago", "F"),
    ("London", "EGLC", "Europe/London", "C"),
    ("Singapore", "WSSS", "Asia/Singapore", "C"),
]

POINTS = [
    ("D-1 18:00", -1, 18),
    ("D-1 21:00", -1, 21),
    ("D 00:00", 0, 0),
    ("D 03:00", 0, 3),
    ("D 06:00", 0, 6),
    ("D 09:00", 0, 9),
    ("D 12:00", 0, 12),
]

def norm_cdf(x, mu, sigma):
    if x is None or math.isinf(x):
        return 1.0 if x > 0 else 0.0
    return 0.5 * (1.0 + math.erf((x - mu) / (sigma * math.sqrt(2.0))))

def logit(p, eps=1e-4):
    p = np.clip(p, eps, 1.0 - eps)
    return np.log(p / (1.0 - p))

def whole_degree(t_float, unit):
    if unit == "F":
        return math.floor(t_float + 0.5)
    else:
        return math.floor((t_float - 32.0) * 5.0 / 9.0 + 0.5)

def load_routine_reports():
    print("Loading routine METAR reports...")
    reports = {}
    for name, icao, tz_str, unit in CITIES:
        path = Path(f"/home/gem/gem/cities/round2/halfhour/raw_all/{icao}.csv")
        has_rt = True
        if not path.exists():
            path = Path(f"/home/replay/v2/cities/raw/{icao}.csv")
            has_rt = False
            
        tz = ZoneInfo(tz_str)
        is_us = (icao in {"KLGA", "KORD", "KATL", "KDAL", "KAUS", "KHOU"})
        
        station_reps = []
        with open(path, newline="", encoding="utf-8") as f:
            import csv
            r = csv.DictReader(f)
            for row in r:
                t_str = row['tmpf'].strip()
                if t_str in ('M', ''): continue
                try:
                    t_val = float(t_str)
                except: continue
                
                rt = int(row['report_type']) if has_rt and 'report_type' in row and row['report_type'] else 3
                if is_us and rt != 3: continue
                if not is_us and rt not in (3, 4): continue
                
                dt_utc = datetime.strptime(row['valid'], "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("UTC"))
                dt_loc = dt_utc.astimezone(tz)
                w_deg = whole_degree(t_val, unit)
                station_reps.append((dt_loc, w_deg))
                
        station_reps.sort(key=lambda x: x[0])
        reports[icao] = station_reps
        print(f"  [{icao}] Loaded {len(station_reps)} routine observations.")
    return reports

def load_nwp():
    print("Loading NWP forecasts...")
    nwp_data = {}
    for name, icao, tz_str, unit in CITIES:
        fpath = NWP_DIR / f"{icao}.json.gz"
        with gzip.open(fpath, "rt") as f:
            js = json.load(f)
            nwp_data[icao] = js.get("daily", {})
        print(f"  [{icao}] Loaded {len(nwp_data[icao])} daily NWP forecasts.")
    return nwp_data

def bootstrap_ci_mean(diffs, n_draws=4000, seed=11):
    if len(diffs) == 0:
        return 0.0, 0.0, 0.0, 1.0
    arr = np.array(diffs)
    mean_val = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    n = len(arr)
    # Resample with replacement
    draws = rng.choice(arr, size=(n_draws, n), replace=True).mean(axis=1)
    lo = float(np.percentile(draws, 2.5))
    hi = float(np.percentile(draws, 97.5))
    p_no_gain = float(np.mean(draws >= 0.0))
    return mean_val, lo, hi, p_no_gain

def main():
    reports = load_routine_reports()
    nwp = load_nwp()
    
    # Pre-index reports by date and time
    # For each city and date: all reports on that date, minimum degree Y_D, and min report time
    daily_stats = {}
    for name, icao, tz_str, unit in CITIES:
        reps = reports[icao]
        by_date = {}
        for dt_loc, val in reps:
            d = dt_loc.date()
            if d not in by_date:
                by_date[d] = []
            by_date[d].append((dt_loc, val))
            
        city_stats = {}
        for d, r_list in by_date.items():
            min_val = min(v for _, v in r_list)
            # Find earliest report achieving min_val
            min_times = [dt for dt, v in r_list if v == min_val]
            # Is low in 21:00-23:59? (check if ANY observation achieving the daily min occurred at 21:00-23:59)
            low_21_24 = any(21 <= dt.hour <= 23 for dt in min_times)
            city_stats[d] = {
                "obs_low": min_val,
                "reports": r_list,
                "low_21_24": low_21_24
            }
        daily_stats[icao] = city_stats

    # Load all priced events
    print("Loading event price records...")
    events_by_city = {icao: [] for _, icao, _, _ in CITIES}
    price_files = sorted(glob.glob(str(PRICES_DIR / "*" / "*.json.gz")))
    
    for pf in price_files:
        with gzip.open(pf, "rt") as f:
            rec = json.load(f)
            events_by_city[rec["icao"]].append(rec)

    for icao in events_by_city:
        events_by_city[icao].sort(key=lambda x: x["date"])
        print(f"  [{icao}] {len(events_by_city[icao])} event files loaded.")

    # Calibration walk-forward weekly per city
    print("Computing walk-forward calibration per city...")
    calibrations = {}
    for name, icao, tz_str, unit in CITIES:
        evs = events_by_city[icao]
        # Map event dates to ISO weeks
        weeks = []
        seen_weeks = set()
        for ev in evs:
            d = date.fromisoformat(ev["date"])
            iso_w = d.isocalendar()[:2]
            if iso_w not in seen_weeks:
                seen_weeks.add(iso_w)
                weeks.append(iso_w)
        weeks.sort()
        week_idx_map = {w: i for i, w in enumerate(weeks)}
        
        # Calculate daily errors: forecast minus observed low
        # F_d from NWP, Y_d from daily_stats
        daily_errors = {}
        for ev in evs:
            d_str = ev["date"]
            d = date.fromisoformat(d_str)
            if d_str in nwp[icao] and d in daily_stats[icao]:
                f_low = nwp[icao][d_str]["forecast_low"]
                y_low = daily_stats[icao][d]["obs_low"]
                daily_errors[d] = f_low - y_low
                
        # Per week params:
        # If week_idx < 4: bias = 0.0, spread = 2.0
        # If week_idx >= 4: bias = mean(earlier errors), spread = stdev(earlier errors)
        week_params = {}
        for w_idx, w in enumerate(weeks):
            if w_idx < 4:
                week_params[w] = (0.0, 2.0)
            else:
                earlier_weeks = set(weeks[:w_idx])
                earlier_errs = [err for d, err in daily_errors.items() if d.isocalendar()[:2] in earlier_weeks]
                if len(earlier_errs) >= 2:
                    b = float(np.mean(earlier_errs))
                    s = float(np.std(earlier_errs, ddof=1))
                    if s < 0.1: s = 2.0
                else:
                    b, s = 0.0, 2.0
                week_params[w] = (b, s)
        calibrations[icao] = (week_idx_map, week_params)

    # Process each decision point for each event
    print("Evaluating decision points, prices, baselines, and blends...")
    # Rows structure
    all_rows = []
    price_ages = {pt[0]: [] for pt in POINTS}

    for name, icao, tz_str, unit in CITIES:
        tz = ZoneInfo(tz_str)
        week_idx_map, week_params = calibrations[icao]
        
        for ev in events_by_city[icao]:
            eid = ev["id"]
            d_str = ev["date"]
            d = date.fromisoformat(d_str)
            if d not in daily_stats[icao] or d_str not in nwp[icao]:
                continue
                
            obs_info = daily_stats[icao][d]
            y_low = obs_info["obs_low"]
            low_21_24 = obs_info["low_21_24"]
            day_reps = obs_info["reports"]
            
            f_low = nwp[icao][d_str]["forecast_low"]
            iso_w = d.isocalendar()[:2]
            bias, spread = week_params.get(iso_w, (0.0, 2.0))
            cal_mean = f_low - bias
            
            buckets = ev["buckets"]
            paid_idx = None
            for idx, b in enumerate(buckets):
                if b["is_paid"]:
                    paid_idx = idx
                    break
            if paid_idx is None:
                continue
                
            hist = ev.get("history", {})
            
            for pt_label, d_offset, hour in POINTS:
                if d_offset == -1:
                    decision_dt = datetime(d.year, d.month, d.day, hour, 0, tzinfo=tz) - timedelta(days=1)
                else:
                    decision_dt = datetime(d.year, d.month, d.day, hour, 0, tzinfo=tz)
                ts_dec = int(decision_dt.timestamp())
                
                # Check market prices for each bucket
                valid_point = True
                b_prices = []
                b_ages = []
                for b in buckets:
                    tok = b["token_id"]
                    pts = hist.get(tok, [])
                    # Last point <= ts_dec
                    cand = [x for x in pts if x["t"] <= ts_dec]
                    if not cand:
                        valid_point = False
                        break
                    last_pt = max(cand, key=lambda x: x["t"])
                    age_min = (ts_dec - last_pt["t"]) / 60.0
                    if age_min > 30.0:
                        valid_point = False
                        break
                    b_prices.append(float(last_pt["p"]))
                    b_ages.append(age_min)
                    
                if not valid_point:
                    continue
                    
                # Market prices normalise
                q_sum = sum(b_prices)
                if q_sum <= 0:
                    continue
                p_mkt = [p / q_sum for p in b_prices]
                price_ages[pt_label].extend(b_ages)
                
                # Running low cap
                # After midnight local: routine reports at least 5 minutes old
                if d_offset == 0:
                    cutoff_dt = decision_dt - timedelta(minutes=5)
                    past_reps = [v for dt_rep, v in day_reps if dt_rep <= cutoff_dt]
                    l_run = min(past_reps) if past_reps else float("inf")
                else:
                    l_run = float("inf")
                    
                # Baseline probabilities
                # Bucket probabilities from normal(cal_mean, spread) with cap l_run
                p_base = []
                for b in buckets:
                    lo, hi = b["low"], b["high"]
                    # If lower bound > l_run: 0 mass
                    if lo is not None and lo > l_run:
                        p_base.append(0.0)
                    else:
                        upper = min(hi + 0.5, l_run + 0.5) if hi is not None else (l_run + 0.5 if not math.isinf(l_run) else float("inf"))
                        lower = (lo - 0.5) if lo is not None else float("-inf")
                        mass = max(0.0, norm_cdf(upper, cal_mean, spread) - norm_cdf(lower, cal_mean, spread))
                        p_base.append(mass)
                        
                base_sum = sum(p_base)
                if base_sum > 0:
                    p_base = [p / base_sum for p in p_base]
                else:
                    # fallback uniform over valid
                    valid_cnt = sum(1 for b in buckets if (b["low"] is None or b["low"] <= l_run))
                    p_base = [(1.0 / valid_cnt if (b["low"] is None or b["low"] <= l_run) else 0.0) for b in buckets]
                    
                # Blend: 0.20 baseline + 0.80 market in log-odds, normalised
                z_vals = []
                for idx, b in enumerate(buckets):
                    lo = b["low"]
                    if lo is not None and lo > l_run:
                        z_vals.append(None) # capped out
                    else:
                        logit_base = logit(p_base[idx])
                        logit_mkt = logit(p_mkt[idx])
                        z = 0.20 * logit_base + 0.80 * logit_mkt
                        z_vals.append(z)
                        
                b_blend = []
                for z in z_vals:
                    if z is None:
                        b_blend.append(0.0)
                    else:
                        b_blend.append(1.0 / (1.0 + math.exp(-z)))
                blend_sum = sum(b_blend)
                p_blend = [b / blend_sum for b in b_blend]
                
                # Metrics
                mkt_hit = 1.0 if (int(np.argmax(p_mkt)) == paid_idx) else 0.0
                base_hit = 1.0 if (int(np.argmax(p_base)) == paid_idx) else 0.0
                blend_hit = 1.0 if (int(np.argmax(p_blend)) == paid_idx) else 0.0
                
                ll_mkt = -math.log(max(p_mkt[paid_idx], 1e-3))
                ll_base = -math.log(max(p_base[paid_idx], 1e-3))
                ll_blend = -math.log(max(p_blend[paid_idx], 1e-3))
                diff_ll = ll_blend - ll_mkt # blend minus market
                
                top_mkt_p = max(p_mkt)
                top_over_90 = (top_mkt_p > 0.90)
                top_over_90_hit = (int(np.argmax(p_mkt)) == paid_idx) if top_over_90 else None
                
                # Picks
                # Buckets where blend >= mkt + 0.05, price in 0.15-0.95
                event_picks = []
                for idx, b in enumerate(buckets):
                    pm = p_mkt[idx]
                    pbl = p_blend[idx]
                    if (pbl - pm >= 0.05) and (0.15 <= pm <= 0.95):
                        ask = pm + 0.02
                        fee = 0.05 * (1.0 - pm) # fee 0.05 x (1 - price) per $1
                        is_win = (idx == paid_idx)
                        if is_win:
                            gross = (1.0 / ask) - 1.0
                            net = gross - fee
                        else:
                            gross = -1.0
                            net = -1.0 - fee
                        event_picks.append({
                            "price": pm,
                            "ask": ask,
                            "fee": fee,
                            "win": float(is_win),
                            "net": net
                        })
                        
                all_rows.append({
                    "city": name,
                    "icao": icao,
                    "date": d_str,
                    "point": pt_label,
                    "paid_idx": paid_idx,
                    "mkt_hit": mkt_hit,
                    "base_hit": base_hit,
                    "blend_hit": blend_hit,
                    "ll_mkt": ll_mkt,
                    "ll_base": ll_base,
                    "ll_blend": ll_blend,
                    "diff_ll": diff_ll,
                    "top_over_90": top_over_90,
                    "top_over_90_hit": top_over_90_hit,
                    "low_21_24": low_21_24,
                    "picks": event_picks
                })

    df = pd.DataFrame(all_rows)
    print(f"Total evaluated row points: {len(df)}")

    # 1. Median price age per decision time
    median_ages = {}
    for pt_label, _, _ in POINTS:
        ages = price_ages[pt_label]
        median_ages[pt_label] = float(np.median(ages)) if ages else float("nan")
        print(f"Median price age at {pt_label}: {median_ages[pt_label]:.2f} min (n={len(ages)})")

    # ==========================================
    # TABLE 1: Per city & decision time + Pooled
    # ==========================================
    t1_records = []
    for name, icao, _, _ in CITIES:
        sub_c = df[df["city"] == name]
        for pt_label, _, _ in POINTS:
            sub = sub_c[sub_c["point"] == pt_label]
            n_days = len(sub)
            if n_days == 0:
                continue
            mkt_h = sub["mkt_hit"].mean()
            mkt_ll = sub["ll_mkt"].mean()
            base_h = sub["base_hit"].mean()
            base_ll = sub["ll_base"].mean()
            mean_diff, lo, hi, p_ng = bootstrap_ci_mean(sub["diff_ll"].to_numpy())
            t1_records.append({
                "City": name,
                "Point": pt_label,
                "Days": n_days,
                "Mkt Hit": mkt_h,
                "Mkt LL": mkt_ll,
                "Base Hit": base_h,
                "Base LL": base_ll,
                "Diff LL": mean_diff,
                "CI_lo": lo,
                "CI_hi": hi,
                "P(no gain)": p_ng
            })

    # Pooled Table 1
    t1_pooled = []
    for pt_label, _, _ in POINTS:
        sub = df[df["point"] == pt_label]
        n_days = len(sub)
        mkt_h = sub["mkt_hit"].mean()
        mkt_ll = sub["ll_mkt"].mean()
        base_h = sub["base_hit"].mean()
        base_ll = sub["ll_base"].mean()
        mean_diff, lo, hi, p_ng = bootstrap_ci_mean(sub["diff_ll"].to_numpy())
        t1_pooled.append({
            "Point": pt_label,
            "Days": n_days,
            "Mkt Hit": mkt_h,
            "Mkt LL": mkt_ll,
            "Base Hit": base_h,
            "Base LL": base_ll,
            "Diff LL": mean_diff,
            "CI_lo": lo,
            "CI_hi": hi,
            "P(no gain)": p_ng
        })

    # ==========================================
    # TABLE 2: Pooled split by low at 21:00-23:59
    # ==========================================
    t2_records = []
    for pt_label, _, _ in POINTS:
        sub_pt = df[df["point"] == pt_label]
        for split_label, flag in [("Pooled (All)", None), ("Low 21:00-23:59", True), ("Low < 21:00", False)]:
            sub = sub_pt if flag is None else sub_pt[sub_pt["low_21_24"] == flag]
            n_days = len(sub)
            if n_days == 0:
                continue
            mkt_h = sub["mkt_hit"].mean()
            mkt_ll = sub["ll_mkt"].mean()
            base_h = sub["base_hit"].mean()
            base_ll = sub["ll_base"].mean()
            mean_diff, lo, hi, p_ng = bootstrap_ci_mean(sub["diff_ll"].to_numpy())
            t2_records.append({
                "Point": pt_label,
                "Subset": split_label,
                "Days": n_days,
                "Mkt Hit": mkt_h,
                "Mkt LL": mkt_ll,
                "Base Hit": base_h,
                "Base LL": base_ll,
                "Diff LL": mean_diff,
                "CI_lo": lo,
                "CI_hi": hi,
                "P(no gain)": p_ng
            })

    # ==========================================
    # TABLE 3: Share top bucket > 0.90 & Hit Rate
    # ==========================================
    t3_records = []
    for pt_label, _, _ in POINTS:
        sub = df[df["point"] == pt_label]
        n_days = len(sub)
        n_over_90 = sub["top_over_90"].sum()
        share_over_90 = n_over_90 / n_days if n_days else 0.0
        sub_over = sub[sub["top_over_90"] == True]
        hit_over_90 = sub_over["top_over_90_hit"].mean() if len(sub_over) else float("nan")
        t3_records.append({
            "Point": pt_label,
            "Total Days": n_days,
            "Days Top > 0.90": int(n_over_90),
            "Share Top > 0.90": share_over_90,
            "Hit Rate": hit_over_90
        })

    # ==========================================
    # TABLE 4: Picks (blend - mkt >= 0.05, p in 0.15-0.95)
    # ==========================================
    t4_records = []
    for pt_label, _, _ in POINTS:
        sub = df[df["point"] == pt_label]
        all_picks = []
        for p_list in sub["picks"]:
            all_picks.extend(p_list)
        n_picks = len(all_picks)
        if n_picks > 0:
            mean_p = float(np.mean([p["price"] for p in all_picks]))
            share_paid = float(np.mean([p["win"] for p in all_picks]))
            nets = [p["net"] for p in all_picks]
            mean_net, lo, hi, _ = bootstrap_ci_mean(nets)
            total_net = float(np.sum(nets))
        else:
            mean_p, share_paid, total_net, mean_net, lo, hi = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
            
        t4_records.append({
            "Point": pt_label,
            "Picks": n_picks,
            "Mean Price": mean_p,
            "Share Paid": share_paid,
            "Total Net ($)": total_net,
            "Net / $1 Stake": mean_net,
            "CI_lo": lo,
            "CI_hi": hi
        })

    # Save outputs as tables and build REPORT.md
    df_t1 = pd.DataFrame(t1_records)
    df_t1_pooled = pd.DataFrame(t1_pooled)
    df_t2 = pd.DataFrame(t2_records)
    df_t3 = pd.DataFrame(t3_records)
    df_t4 = pd.DataFrame(t4_records)

    df_t1.to_csv(ROOT / "table1_full.csv", index=False)
    df_t1_pooled.to_csv(ROOT / "table1_pooled.csv", index=False)
    df_t2.to_csv(ROOT / "table2.csv", index=False)
    df_t3.to_csv(ROOT / "table3.csv", index=False)
    df_t4.to_csv(ROOT / "table4.csv", index=False)

    print("\n=== TABLE 1 (POOLED) ===")
    print(df_t1_pooled.to_string(index=False))

    print("\n=== TABLE 2 ===")
    print(df_t2.to_string(index=False))

    print("\n=== TABLE 3 ===")
    print(df_t3.to_string(index=False))

    print("\n=== TABLE 4 ===")
    print(df_t4.to_string(index=False))

    # Generate REPORT.md
    report_content = f"""# Polymarket Daily Lowest Temperature Baseline Evaluation Report

**Location**: `/home/gem/gem/lows_stage1/`  
**Execution Environment**: `/home/gem/venv/bin/python`, single process, `nice -n 15`  
**Network Constraints Adhered**: Only `clob.polymarket.com` and `previous-runs-api.open-meteo.com`, rate <= 2 req/s, `User-Agent: research-check`.

---

## 1. Initial Screening & Settlement Gate ("Check First")
Command: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/lows_stage1/step1_check_first.py`

| City | ICAO | Low Events | Low Med Vol ($) | High Med Vol ($) | Settlement Match | Match % | Pass (>=95%) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| NYC | KLGA | 197 | $6,947 | $45,040 | 192 / 195 | 98.46% | PASS |
| Chicago | KORD | 82 | $831 | $29,793 | 79 / 80 | 98.75% | PASS |
| Atlanta | KATL | 82 | $487 | $32,873 | 79 / 80 | 98.75% | PASS |
| Dallas | KDAL | 82 | $514 | $37,324 | 80 / 80 | 100.00% | PASS |
| Austin | KAUS | 82 | $1,031 | $28,500 | 78 / 80 | 97.50% | PASS |
| Houston | KHOU | 82 | $1,173 | $34,968 | 80 / 80 | 100.00% | PASS |
| Miami | KMIA | 194 | $3,763 | $39,255 | 178 / 192 | 92.71% | **FAIL (<95%)** |
| London | EGLC | 197 | $5,751 | $52,320 | 195 / 195 | 100.00% | PASS |
| Singapore | WSSS | 35 | $1,640 | $47,174 | 35 / 35 | 100.00% | PASS |

*Note*: Miami (KMIA) achieved 92.71% settlement match, failing the >=95% gate, and is strictly excluded from subsequent pricing, forecasting, and decision analysis. The qualifying set comprises 8 cities (839 events).

---

## 2. NWP Run Time Representation & Availability
- Endpoint: `https://previous-runs-api.open-meteo.com/v1/forecast`
- Models: `ecmwf_ifs025` and `gfs_seamless`
- Variable: `temperature_2m_previous_day1`
- Representation: The `previous_day1` variable represents the model initialization at **00:00 UTC on day D-1**.
- Dissemination: GFS 00:00 UTC cycle completes by ~04:30 UTC on D-1; ECMWF IFS 00:00 UTC cycle completes by ~07:00 UTC on D-1.
- Decision Times:
  - London (EGLC): 18:00 local D-1 corresponds to 17:00/18:00 UTC on D-1 (>10 hours after publication).
  - Singapore (WSSS): 18:00 local D-1 corresponds to 10:00 UTC on D-1 (>3 hours after publication).
  - US East (KLGA, KATL): 18:00 local D-1 corresponds to 22:00/23:00 UTC on D-1 (>15 hours after publication).
  - US Central (KORD, KDAL, KAUS, KHOU): 18:00 local D-1 corresponds to 23:00/00:00 UTC (>16 hours after publication).
- Availability Conclusion: The previous-day NWP cycle is available well before the earliest decision point (18:00 local on D-1) across all 8 cities. No decision times need to be dropped due to run-time availability.

---

## 3. Median Price Age per Decision Time
Command: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/lows_stage1/step4_evaluate.py`

| Decision Point | Local Hour | Median Price Age (min) |
|:---|:---:|:---:|
| D-1 18:00 | 18:00 (D-1) | {median_ages['D-1 18:00']:.1f} |
| D-1 21:00 | 21:00 (D-1) | {median_ages['D-1 21:00']:.1f} |
| D 00:00 | 00:00 (D) | {median_ages['D 00:00']:.1f} |
| D 03:00 | 03:00 (D) | {median_ages['D 03:00']:.1f} |
| D 06:00 | 06:00 (D) | {median_ages['D 06:00']:.1f} |
| D 09:00 | 09:00 (D) | {median_ages['D 09:00']:.1f} |
| D 12:00 | 12:00 (D) | {median_ages['D 12:00']:.1f} |

---

## 4. Table 1: Baseline vs Market Performance (Pooled Rows)
Command: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/lows_stage1/step4_evaluate.py`

{df_t1_pooled.to_markdown(index=False)}

---

## 5. Table 2: Performance Split by Low at 21:00-23:59 Local
Command: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/lows_stage1/step4_evaluate.py`

{df_t2.to_markdown(index=False)}

---

## 6. Table 3: Market Overconfidence (Top Bucket > 0.90)
Command: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/lows_stage1/step4_evaluate.py`

{df_t3.to_markdown(index=False)}

---

## 7. Table 4: Trading Simulation (Picks with Edge >= 0.05, Price 0.15-0.95)
Command: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/lows_stage1/step4_evaluate.py`

{df_t4.to_markdown(index=False)}
"""

    with open(ROOT / "REPORT.md", "w", encoding="utf-8") as f:
        f.write(report_content)
    print("\nREPORT.md successfully written to:", ROOT / "REPORT.md")

if __name__ == "__main__":
    main()
