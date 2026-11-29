import gzip, json, math, os, sys, re, csv
from pathlib import Path
from datetime import datetime, date, time, timezone
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

PRICES_DIR = Path("/home/gem/gem/highs_screen/prices")
OUTPUT_DIR = Path("/home/gem/gem/highs_screen")

with open(OUTPUT_DIR / 'airports_meta.json', 'r') as f:
    META = json.load(f)

with gzip.open(OUTPUT_DIR / 'events_all.json.gz', 'rt') as f:
    ALL_EVENTS = json.load(f)

events_by_icao = {}
for e in ALL_EVENTS:
    events_by_icao.setdefault(e['icao'], []).append(e)

TABLE2_CSV = Path('/home/gem/gem/expand/table2_qualified_airports.csv')
TABLE2_VOL = {}
with open(TABLE2_CSV, 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        TABLE2_VOL[row['airport']] = float(row['med_vol'])

CONTROLS = ['KHOU', 'KATL', 'KLGA', 'EGLC', 'KSEA']

def whole_degree(t_float, unit):
    if unit == "F":
        return math.floor(t_float + 0.5)
    else:
        return math.floor((t_float - 32.0) * 5.0 / 9.0 + 0.5)

def parse_bucket(title):
    t = title.replace("−", "-")
    t = re.sub(r'(?<=\d)-(?=-?\d)', ' to ', t)
    nums = [int(x) for x in re.findall(r"-?\d+", t)]
    if "or below" in t or "or lower" in t:
        return (-999, nums[0])
    if "or higher" in t or "or above" in t:
        return (nums[0], 999)
    return (nums[0], nums[1]) if len(nums) == 2 else (nums[0], nums[0])

def norm_cdf(x, mu, sigma):
    if x is None or math.isinf(x):
        return 1.0 if x > 0 else 0.0
    return 0.5 * (1.0 + math.erf((x - mu) / (sigma * math.sqrt(2.0))))

def logit(p, eps=1e-4):
    p = np.clip(p, eps, 1.0 - eps)
    return np.log(p / (1.0 - p))

def bootstrap_ci_mean(diffs, n_draws=4000, seed=11):
    if len(diffs) == 0:
        return 0.0, 0.0, 0.0, 1.0
    arr = np.array(diffs)
    mean_val = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    n = len(arr)
    draws = rng.choice(arr, size=(n_draws, n), replace=True).mean(axis=1)
    lo = float(np.percentile(draws, 2.5))
    hi = float(np.percentile(draws, 97.5))
    p_no_gain = float(np.mean(draws >= 0.0))
    return mean_val, lo, hi, p_no_gain

# 1. Load NWP forecasts
df_nwp = pd.read_csv(OUTPUT_DIR / 'nwp_daily.csv')
nwp_map = {}
for _, row in df_nwp.iterrows():
    nwp_map[(row['icao'], row['date'])] = float(row['f_high'])

# 2. Load Routine METAR Reports
print("Loading routine METAR reports...")
raw_reports = {}
US_AIRPORTS = {"KLGA", "KORD", "KATL", "KDAL", "KAUS", "KHOU", "KMIA", "KSEA", "KLAX", "KSFO", "KDEN"}

for icao in META:
    p1 = Path(f"/home/gem/gem/cities/round2/halfhour/raw_all/{icao}.csv")
    p2 = Path(f"/home/replay/v2/cities/raw/{icao}.csv")
    p = p1 if p1.exists() else p2
    
    tz = ZoneInfo(META[icao]['tz'])
    unit = META[icao]['unit_raw']
    is_us = (icao in US_AIRPORTS)
    
    reps_by_date = {}
    with open(p, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            t_str = r["tmpf"].strip()
            if t_str in ("M", ""): continue
            try:
                t_val = float(t_str)
            except ValueError:
                continue
            dt_utc = datetime.strptime(r["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            dt_loc = dt_utc.astimezone(tz)
            rt = int(r["report_type"]) if "report_type" in r and r["report_type"] else 3
            if is_us:
                if rt != 3: continue
            else:
                if rt not in (3, 4): continue
                
            deg = whole_degree(t_val, unit)
            d = dt_loc.date()
            reps_by_date.setdefault(d, []).append((dt_loc, deg))
            
    raw_reports[icao] = reps_by_date

# 3. Walk-forward weekly calibration
print("Computing walk-forward weekly calibration...")
calib_map = {}

for icao in META:
    reps = raw_reports[icao]
    dates = sorted([d for (ic, d) in nwp_map if ic == icao])
    
    daily_err = {}
    for d_str in dates:
        d = date.fromisoformat(d_str)
        day_reps = reps.get(d, [])
        if not day_reps: continue
        obs_high = max(t for _, t in day_reps)
        f_high = nwp_map[(icao, d_str)]
        err = f_high - obs_high
        iso_y, iso_w, _ = d.isocalendar()
        daily_err[d_str] = {
            'date': d_str,
            'iso_week': (iso_y, iso_w),
            'f_high': f_high,
            'obs_high': obs_high,
            'err': err
        }
        
    all_weeks = sorted(list(set(v['iso_week'] for v in daily_err.values())))
    
    for d_str, info in daily_err.items():
        w = info['iso_week']
        w_idx = all_weeks.index(w)
        
        if w_idx < 4:
            bias = 0.0
            spread = 2.0
        else:
            earlier_weeks = set(all_weeks[:w_idx])
            earlier_errs = [v['err'] for v in daily_err.values() if v['iso_week'] in earlier_weeks]
            bias = float(np.mean(earlier_errs))
            spread = float(np.std(earlier_errs, ddof=1)) if len(earlier_errs) > 1 else 2.0
            if spread < 0.5: spread = 0.5
            
        calib_map[(icao, d_str)] = (bias, spread)

print("Calibration ready. Evaluating decision points across all airports...")

DECISIONS = [
    ("11:00", 11, time(10, 55), "11"),
    ("14:00", 14, time(13, 55), "14")
]

eval_records = []
picks_records = []
overall_bucket_ages = []
overall_event_max_ages = []
total_decision_count = 0
qual_decision_count = 0

airport_stats = {}

for icao in sorted(META.keys()):
    airport_stats[icao] = {
        'total_decisions': 0,
        'qual_decisions': 0,
        'bucket_ages': [],
        'event_max_ages': []
    }
    ev_list = events_by_icao.get(icao, [])
    tz = ZoneInfo(META[icao]['tz'])
    reps_by_d = raw_reports[icao]
    
    for dt_label, hour_int, cut_time, win_code in DECISIONS:
        stale_mid_total = 0
        stale_mid_count = 0
        
        diff_ll_list = []
        mkt_hit_list = []
        base_hit_list = []
        mkt_ll_list = []
        base_ll_list = []
        
        picks_list = []
        
        for ev in ev_list:
            d_str = ev['date']
            d_obj = date.fromisoformat(d_str)
            D = pd.Timestamp(d_str, tz=tz)
            T_sec = int((D + pd.Timedelta(hours=hour_int)).timestamp())
            
            total_decision_count += 1
            airport_stats[icao]['total_decisions'] += 1
            
            p_file = PRICES_DIR / icao / f"{d_str}_{win_code}.json.gz"
            if not p_file.exists():
                continue
                
            try:
                with gzip.open(p_file, 'rt') as fh:
                    js = json.load(fh)
            except Exception:
                continue
                
            hist = js.get('history', js)
            mkts = ev['markets']
            
            # Sort markets strictly by bucket lower bound
            parsed_raw = [parse_bucket(m['bucket']) for m in mkts]
            order = sorted(range(len(mkts)), key=lambda j: parsed_raw[j][0])
            
            mkts = [mkts[j] for j in order]
            buckets = [parsed_raw[j] for j in order]
            toks = [m['token'] for m in mkts]
            
            paid_idx = None
            for idx, m in enumerate(mkts):
                if m.get('paid'):
                    paid_idx = idx
                    break
            if paid_idx is None:
                continue
                
            # Check price points at or before T
            qualifies = True
            raw_prices = []
            ages = []
            
            for t_idx, tok in enumerate(toks):
                t_pts = [x for x in hist.get(tok, []) if x['t'] <= T_sec]
                if not t_pts:
                    qualifies = False
                    break
                x_last = max(t_pts, key=lambda x: x['t'])
                age_m = (T_sec - x_last['t']) / 60.0
                if age_m > 30.0:
                    qualifies = False
                    break
                ages.append(age_m)
                raw_prices.append(float(x_last['p']))
                
            if not qualifies or len(raw_prices) != len(toks):
                continue
                
            # This decision time qualifies!
            qual_decision_count += 1
            airport_stats[icao]['qual_decisions'] += 1
            airport_stats[icao]['bucket_ages'].extend(ages)
            airport_stats[icao]['event_max_ages'].append(max(ages))
            overall_bucket_ages.extend(ages)
            overall_event_max_ages.append(max(ages))
            
            # Normalised market prices
            sum_p = sum(raw_prices)
            if sum_p <= 0:
                continue
            p_mkt = np.array([p / sum_p for p in raw_prices])
            
            # Check stale prices (buckets priced 0.05 - 0.95)
            for t_idx, tok in enumerate(toks):
                pm_val = raw_prices[t_idx]
                if 0.05 <= pm_val <= 0.95:
                    stale_mid_total += 1
                    pts_30m = [x for x in hist.get(tok, []) if (T_sec - 1800) <= x['t'] <= T_sec]
                    if len(set(x['p'] for x in pts_30m)) <= 1:
                        stale_mid_count += 1
                        
            # NWP baseline
            bias, spread = calib_map.get((icao, d_str), (0.0, 2.0))
            f_high = nwp_map.get((icao, d_str))
            if f_high is None:
                continue
            mu = f_high - bias
            sigma = spread
            
            # Normal distribution over sorted buckets
            p_norm = []
            for (L_b, U_b) in buckets:
                a_edge = -np.inf if L_b == -999 else (L_b - 0.5)
                b_edge = np.inf if U_b == 999 else (U_b + 0.5)
                pr = norm_cdf(b_edge, mu, sigma) - norm_cdf(a_edge, mu, sigma)
                p_norm.append(max(0.0, pr))
            p_norm = np.array(p_norm)
            
            # Running high from routine reports <= cut_time
            day_reps = reps_by_d.get(d_obj, [])
            reps_cut = [t for dt, t in day_reps if dt.time() <= cut_time]
            if reps_cut:
                rh = max(reps_cut)
                # Find bucket index containing rh
                rh_bucket_idx = 0
                for b_i, (L_b, U_b) in enumerate(buckets):
                    if L_b <= rh <= U_b:
                        rh_bucket_idx = b_i
                        break
                    elif rh < L_b:
                        rh_bucket_idx = b_i
                        break
                    elif b_i == len(buckets) - 1 and rh > U_b:
                        rh_bucket_idx = b_i
                        break
                # Zero mass strictly below rh_bucket_idx
                p_norm[:rh_bucket_idx] = 0.0
                
            norm_sum = np.sum(p_norm)
            if norm_sum > 0:
                p_base = p_norm / norm_sum
            else:
                p_base = np.zeros_like(p_norm)
                p_base[-1] = 1.0
                
            # Blend: 0.20 logit(base) + 0.80 logit(mkt)
            z_base = logit(p_base, eps=1e-4)
            z_mkt = logit(p_mkt, eps=1e-4)
            z_blend = 0.20 * z_base + 0.80 * z_mkt
            b_blend = 1.0 / (1.0 + np.exp(-z_blend))
            p_blend = b_blend / np.sum(b_blend)
            
            # Hit rates
            mkt_h = 1.0 if np.argmax(p_mkt) == paid_idx else 0.0
            base_h = 1.0 if np.argmax(p_base) == paid_idx else 0.0
            blend_h = 1.0 if np.argmax(p_blend) == paid_idx else 0.0
            
            # Log loss
            ll_mkt = -math.log(max(p_mkt[paid_idx], 1e-4))
            ll_base = -math.log(max(p_base[paid_idx], 1e-4))
            ll_blend = -math.log(max(p_blend[paid_idx], 1e-4))
            diff_ll = ll_blend - ll_mkt
            
            mkt_hit_list.append(mkt_h)
            base_hit_list.append(base_h)
            mkt_ll_list.append(ll_mkt)
            base_ll_list.append(ll_base)
            diff_ll_list.append(diff_ll)
            
            # Picks
            for b_idx in range(len(buckets)):
                pm = p_mkt[b_idx]
                pbl = p_blend[b_idx]
                if (0.15 <= pm <= 0.75) and (pbl >= (pm + 0.02) + 0.05):
                    ask = pm + 0.02
                    fee = 0.05 * (1.0 - pm)
                    is_paid = (b_idx == paid_idx)
                    net = ((1.0 / ask) - 1.0 - fee) if is_paid else (-1.0 - fee)
                    picks_list.append({
                        'airport': icao,
                        'decision_time': dt_label,
                        'date': d_str,
                        'bucket_idx': b_idx,
                        'price': pm,
                        'ask': ask,
                        'fee': fee,
                        'win': float(is_paid),
                        'net': net
                    })
                    
        # Summarize this airport and decision time
        n_days = len(diff_ll_list)
        if n_days > 0:
            mean_diff, ci_lo, ci_hi, p_no_gain = bootstrap_ci_mean(diff_ll_list, seed=11)
            stale_share = (stale_mid_count / stale_mid_total) if stale_mid_total > 0 else 0.0
            eval_records.append({
                'airport': icao,
                'city': META[icao]['city'],
                'decision_time': dt_label,
                'days': n_days,
                'mkt_hit': float(np.mean(mkt_hit_list)),
                'mkt_ll': float(np.mean(mkt_ll_list)),
                'base_hit': float(np.mean(base_hit_list)),
                'base_ll': float(np.mean(base_ll_list)),
                'blend_minus_mkt_ll': mean_diff,
                'ci_lo': ci_lo,
                'ci_hi': ci_hi,
                'p_no_gain': p_no_gain,
                'stale_share': stale_share
            })
        else:
            eval_records.append({
                'airport': icao,
                'city': META[icao]['city'],
                'decision_time': dt_label,
                'days': 0,
                'mkt_hit': 0.0,
                'mkt_ll': 0.0,
                'base_hit': 0.0,
                'base_ll': 0.0,
                'blend_minus_mkt_ll': 0.0,
                'ci_lo': 0.0,
                'ci_hi': 0.0,
                'p_no_gain': 1.0,
                'stale_share': 0.0
            })
            
        n_picks = len(picks_list)
        if n_picks > 0:
            mean_p = float(np.mean([p['price'] for p in picks_list]))
            share_paid = float(np.mean([p['win'] for p in picks_list]))
            nets = [p['net'] for p in picks_list]
            mean_net, net_lo, net_hi, _ = bootstrap_ci_mean(nets, seed=11)
        else:
            mean_p = 0.0
            share_paid = 0.0
            mean_net = 0.0
            net_lo = 0.0
            net_hi = 0.0
            
        picks_records.append({
            'airport': icao,
            'city': META[icao]['city'],
            'decision_time': dt_label,
            'count': n_picks,
            'mean_price': mean_p,
            'share_paid': share_paid,
            'net': mean_net,
            'ci_lo': net_lo,
            'ci_hi': net_hi
        })

df_eval = pd.DataFrame(eval_records)
df_picks = pd.DataFrame(picks_records)

df_eval.to_csv(OUTPUT_DIR / 'table1_all.csv', index=False)
df_picks.to_csv(OUTPUT_DIR / 'table3_picks.csv', index=False)

# Save overall stats
overall_summary = {
    'total_decision_count': total_decision_count,
    'qual_decision_count': qual_decision_count,
    'qual_share': (qual_decision_count / total_decision_count) if total_decision_count > 0 else 0.0,
    'median_bucket_price_age': float(np.median(overall_bucket_ages)) if overall_bucket_ages else 0.0,
    'median_event_max_price_age': float(np.median(overall_event_max_ages)) if overall_event_max_ages else 0.0,
    'airport_stats': {
        k: {
            'qual_share': (v['qual_decisions'] / v['total_decisions']) if v['total_decisions'] > 0 else 0.0,
            'median_bucket_age': float(np.median(v['bucket_ages'])) if v['bucket_ages'] else 0.0,
            'median_max_age': float(np.median(v['event_max_ages'])) if v['event_max_ages'] else 0.0,
            'qual_decisions': v['qual_decisions'],
            'total_decisions': v['total_decisions']
        } for k, v in airport_stats.items()
    }
}
with open(OUTPUT_DIR / 'screen_summary.json', 'w') as f:
    json.dump(overall_summary, f, indent=2)

print(f"Evaluation complete. Evaluated {len(df_eval)} airport-decision pairs.")
print(f"Overall qualifying decision times: {qual_decision_count}/{total_decision_count} ({overall_summary['qual_share']*100:.1f}%)")
print(f"Overall median bucket price age: {overall_summary['median_bucket_price_age']:.2f} min")
print(f"Overall median event max price age: {overall_summary['median_event_max_price_age']:.2f} min")
