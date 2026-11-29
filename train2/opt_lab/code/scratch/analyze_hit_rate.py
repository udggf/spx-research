#!/usr/bin/env python3
"""
Investigate options to improve hit rate:
1. Trade Hit Rate: Filter picks by minimum price or minimum blend probability.
2. Trade Hit Rate: Bet top-1 bucket only vs all edge picks.
3. Model Hit Rate: Why is top bucket hit rate 35-52%? Analysis of bucket width vs forecast error.
4. Kinematics / "Low is in" observation: At 06:00, 09:00, 12:00, how often is the low already locked?
"""

import json, gzip, glob, math
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("/home/gem/gem/lows_stage1")
all_rows_file = ROOT / "table1_full.csv"

# Let's inspect the saved evaluations or re-run evaluation with granular pick recording
import sys
sys.path.insert(0, str(ROOT))
import step4_evaluate as s4

def main():
    reports = s4.load_routine_reports()
    nwp = s4.load_nwp()
    
    # Pre-index reports by date
    daily_stats = {}
    for name, icao, tz_str, unit in s4.CITIES:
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
            min_times = [dt for dt, v in r_list if v == min_val]
            low_21_24 = any(21 <= dt.hour <= 23 for dt in min_times)
            city_stats[d] = {
                "obs_low": min_val,
                "reports": r_list,
                "low_21_24": low_21_24
            }
        daily_stats[icao] = city_stats

    events_by_city = {icao: [] for _, icao, _, _ in s4.CITIES}
    price_files = sorted(glob.glob(str(s4.PRICES_DIR / "*" / "*.json.gz")))
    for pf in price_files:
        with gzip.open(pf, "rt") as f:
            rec = json.load(f)
            events_by_city[rec["icao"]].append(rec)

    calibrations = {}
    for name, icao, tz_str, unit in s4.CITIES:
        evs = events_by_city[icao]
        evs.sort(key=lambda x: x["date"])
        weeks = []
        seen_weeks = set()
        for ev in evs:
            d = s4.date.fromisoformat(ev["date"])
            iso_w = d.isocalendar()[:2]
            if iso_w not in seen_weeks:
                seen_weeks.add(iso_w)
                weeks.append(iso_w)
        weeks.sort()
        week_idx_map = {w: i for i, w in enumerate(weeks)}
        
        daily_errors = {}
        for ev in evs:
            d_str = ev["date"]
            d = s4.date.fromisoformat(d_str)
            if d_str in nwp[icao] and d in daily_stats[icao]:
                f_low = nwp[icao][d_str]["forecast_low"]
                y_low = daily_stats[icao][d]["obs_low"]
                daily_errors[d] = f_low - y_low
                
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

    # Collect all individual candidate buckets across all events and points
    raw_buckets = []
    
    for name, icao, tz_str, unit in s4.CITIES:
        tz = s4.ZoneInfo(tz_str)
        week_idx_map, week_params = calibrations[icao]
        
        for ev in events_by_city[icao]:
            eid = ev["id"]
            d_str = ev["date"]
            d = s4.date.fromisoformat(d_str)
            if d not in daily_stats[icao] or d_str not in nwp[icao]:
                continue
                
            obs_info = daily_stats[icao][d]
            y_low = obs_info["obs_low"]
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
            
            for pt_label, d_offset, hour in s4.POINTS:
                if d_offset == -1:
                    decision_dt = s4.datetime(d.year, d.month, d.day, hour, 0, tzinfo=tz) - s4.timedelta(days=1)
                else:
                    decision_dt = s4.datetime(d.year, d.month, d.day, hour, 0, tzinfo=tz)
                ts_dec = int(decision_dt.timestamp())
                
                valid_point = True
                b_prices = []
                for b in buckets:
                    tok = b["token_id"]
                    pts = hist.get(tok, [])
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
                    
                if not valid_point:
                    continue
                    
                q_sum = sum(b_prices)
                if q_sum <= 0: continue
                p_mkt = [p / q_sum for p in b_prices]
                
                if d_offset == 0:
                    cutoff_dt = decision_dt - s4.timedelta(minutes=5)
                    past_reps = [v for dt_rep, v in day_reps if dt_rep <= cutoff_dt]
                    l_run = min(past_reps) if past_reps else float("inf")
                else:
                    l_run = float("inf")
                    
                p_base = []
                for b in buckets:
                    lo, hi = b["low"], b["high"]
                    if lo is not None and lo > l_run:
                        p_base.append(0.0)
                    else:
                        upper = min(hi + 0.5, l_run + 0.5) if hi is not None else (l_run + 0.5 if not math.isinf(l_run) else float("inf"))
                        lower = (lo - 0.5) if lo is not None else float("-inf")
                        mass = max(0.0, s4.norm_cdf(upper, cal_mean, spread) - s4.norm_cdf(lower, cal_mean, spread))
                        p_base.append(mass)
                        
                base_sum = sum(p_base)
                if base_sum > 0:
                    p_base = [p / base_sum for p in p_base]
                else:
                    valid_cnt = sum(1 for b in buckets if (b["low"] is None or b["low"] <= l_run))
                    p_base = [(1.0 / valid_cnt if (b["low"] is None or b["low"] <= l_run) else 0.0) for b in buckets]
                    
                z_vals = []
                for idx, b in enumerate(buckets):
                    lo = b["low"]
                    if lo is not None and lo > l_run:
                        z_vals.append(None)
                    else:
                        logit_base = s4.logit(p_base[idx])
                        logit_mkt = s4.logit(p_mkt[idx])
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
                
                # Check top-1 bucket of blend
                top1_idx = int(np.argmax(p_blend))
                
                for idx, b in enumerate(buckets):
                    pm = p_mkt[idx]
                    pbl = p_blend[idx]
                    is_paid = (idx == paid_idx)
                    edge = pbl - pm
                    raw_buckets.append({
                        "city": name,
                        "point": pt_label,
                        "p_mkt": pm,
                        "p_blend": pbl,
                        "p_base": p_base[idx],
                        "edge": edge,
                        "is_paid": float(is_paid),
                        "is_top1_blend": (idx == top1_idx)
                    })

    df = pd.DataFrame(raw_buckets)
    print(f"Total bucket evaluations: {len(df)}")
    
    # 1. Price Threshold Filter (Picks with edge >= 0.05, varying minimum price)
    print("\n=== OPTION 1: FILTERING PICKS BY MINIMUM MARKET PRICE ===")
    print("Edge >= 0.05, Price <= 0.95")
    for min_p in [0.15, 0.25, 0.35, 0.45, 0.55]:
        sub = df[(df["edge"] >= 0.05) & (df["p_mkt"] >= min_p) & (df["p_mkt"] <= 0.95)].copy()
        n = len(sub)
        if n == 0: continue
        wr = sub["is_paid"].mean()
        # Compute net
        sub["ask"] = sub["p_mkt"] + 0.02
        sub["fee"] = 0.05 * (1.0 - sub["p_mkt"])
        sub["net"] = np.where(sub["is_paid"] == 1.0, (1.0 / sub["ask"]) - 1.0 - sub["fee"], -1.0 - sub["fee"])
        net_per_stake = sub["net"].mean()
        tot_net = sub["net"].sum()
        print(f"Min Price >= {min_p:.2f}: Picks = {n:4d}, Win Rate = {wr*100:5.1f}%, Net / $1 = +${net_per_stake:.3f}, Total Net = +${tot_net:.1f}")

    # 2. Blend Probability Threshold (Picks with edge >= 0.05, varying minimum blend probability)
    print("\n=== OPTION 2: FILTERING PICKS BY MINIMUM BLEND PROBABILITY ===")
    for min_pbl in [0.20, 0.30, 0.40, 0.50, 0.60]:
        sub = df[(df["edge"] >= 0.05) & (df["p_blend"] >= min_pbl) & (df["p_mkt"] >= 0.15) & (df["p_mkt"] <= 0.95)].copy()
        n = len(sub)
        if n == 0: continue
        wr = sub["is_paid"].mean()
        sub["ask"] = sub["p_mkt"] + 0.02
        sub["fee"] = 0.05 * (1.0 - sub["p_mkt"])
        sub["net"] = np.where(sub["is_paid"] == 1.0, (1.0 / sub["ask"]) - 1.0 - sub["fee"], -1.0 - sub["fee"])
        net_per_stake = sub["net"].mean()
        tot_net = sub["net"].sum()
        print(f"Min P_blend >= {min_pbl:.2f}: Picks = {n:4d}, Win Rate = {wr*100:5.1f}%, Net / $1 = +${net_per_stake:.3f}, Total Net = +${tot_net:.1f}")

    # 3. Only Top-1 Blend Bucket (Single pick per event)
    print("\n=== OPTION 3: BETTING ONLY THE TOP-1 BLEND BUCKET ===")
    sub_top1 = df[df["is_top1_blend"] & (df["edge"] >= 0.05) & (df["p_mkt"] >= 0.15) & (df["p_mkt"] <= 0.95)].copy()
    sub_top1["ask"] = sub_top1["p_mkt"] + 0.02
    sub_top1["fee"] = 0.05 * (1.0 - sub_top1["p_mkt"])
    sub_top1["net"] = np.where(sub_top1["is_paid"] == 1.0, (1.0 / sub_top1["ask"]) - 1.0 - sub_top1["fee"], -1.0 - sub_top1["fee"])
    print(f"Top-1 Only: Picks = {len(sub_top1)}, Win Rate = {sub_top1['is_paid'].mean()*100:.1f}%, Net / $1 = +${sub_top1['net'].mean():.3f}, Total Net = +${sub_top1['net'].sum():.1f}")

    # 4. By Decision Time (Evolution of Hit Rate)
    print("\n=== OPTION 4: HIT RATE BY DECISION TIME (Standard rule) ===")
    for pt in s4.POINTS:
        pt_label = pt[0]
        sub = df[(df["point"] == pt_label) & (df["edge"] >= 0.05) & (df["p_mkt"] >= 0.15) & (df["p_mkt"] <= 0.95)].copy()
        if len(sub) == 0: continue
        sub["ask"] = sub["p_mkt"] + 0.02
        sub["fee"] = 0.05 * (1.0 - sub["p_mkt"])
        sub["net"] = np.where(sub["is_paid"] == 1.0, (1.0 / sub["ask"]) - 1.0 - sub["fee"], -1.0 - sub["fee"])
        print(f"{pt_label:10}: Mean Price = {sub['p_mkt'].mean():.2f}, Win Rate = {sub['is_paid'].mean()*100:5.1f}%, Net / $1 = +${sub['net'].mean():.3f}")

if __name__ == "__main__":
    main()
