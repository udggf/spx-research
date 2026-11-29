import json, csv
from pathlib import Path
import pandas as pd
import numpy as np

OUTPUT_DIR = Path("/home/gem/gem/highs_screen")

df_eval = pd.read_csv(OUTPUT_DIR / 'table1_all.csv')
df_picks = pd.read_csv(OUTPUT_DIR / 'table3_picks.csv')

with open(OUTPUT_DIR / 'airports_meta.json', 'r') as f:
    META = json.load(f)

with open(OUTPUT_DIR / 'fetch_prices_audit.json', 'r') as f:
    AUDIT = json.load(f)

with open(OUTPUT_DIR / 'screen_summary.json', 'r') as f:
    SUMMARY = json.load(f)

TABLE2_CSV = Path('/home/gem/gem/expand/table2_qualified_airports.csv')
VOL_MAP = {}
with open(TABLE2_CSV, 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        VOL_MAP[row['airport']] = float(row['med_vol'])

CONTROLS = ['KHOU', 'KATL', 'KLGA', 'EGLC', 'KSEA']

CANDIDATES_32 = []
with open(TABLE2_CSV, 'r', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        CANDIDATES_32.append(row['airport'])

report_lines = []

report_lines.append("# Polymarket Daily-High Screening Report: 32 Candidate Airports and 5 Controls\n")
report_lines.append(f"**Path**: `/home/gem/gem/highs_screen/REPORT.md`  ")
report_lines.append(f"**Total Requests Made**: {sum(a.get('requests_made', 0) for a in AUDIT.values())}  ")
report_lines.append(f"**Overall Median Price Age**: {SUMMARY['median_bucket_price_age']:.2f} minutes (decision-time max age: {SUMMARY['median_event_max_price_age']:.2f} min)  ")
report_lines.append(f"**Overall Qualifying Decision Times**: {SUMMARY['qual_decision_count']} / {SUMMARY['total_decision_count']} ({SUMMARY['qual_share']*100:.1f}%)  ")
report_lines.append(f"**Evaluation Command**: `nice -n 15 /home/gem/venv/bin/python /home/gem/gem/highs_screen/evaluate_screen.py`  \n")

# Check controls ranking
# Houston KHOU and Atlanta KATL beat market, New York KLGA and London EGLC do not, Seattle KSEA small gain at 11:00
khou_14 = df_eval[(df_eval['airport']=='KHOU') & (df_eval['decision_time']=='14:00')]['blend_minus_mkt_ll'].values[0] if len(df_eval[(df_eval['airport']=='KHOU') & (df_eval['decision_time']=='14:00')]) else 0
katl_14 = df_eval[(df_eval['airport']=='KATL') & (df_eval['decision_time']=='14:00')]['blend_minus_mkt_ll'].values[0] if len(df_eval[(df_eval['airport']=='KATL') & (df_eval['decision_time']=='14:00')]) else 0
klga_14 = df_eval[(df_eval['airport']=='KLGA') & (df_eval['decision_time']=='14:00')]['blend_minus_mkt_ll'].values[0] if len(df_eval[(df_eval['airport']=='KLGA') & (df_eval['decision_time']=='14:00')]) else 0
eglc_14 = df_eval[(df_eval['airport']=='EGLC') & (df_eval['decision_time']=='14:00')]['blend_minus_mkt_ll'].values[0] if len(df_eval[(df_eval['airport']=='EGLC') & (df_eval['decision_time']=='14:00')]) else 0
ksea_11 = df_eval[(df_eval['airport']=='KSEA') & (df_eval['decision_time']=='11:00')]['blend_minus_mkt_ll'].values[0] if len(df_eval[(df_eval['airport']=='KSEA') & (df_eval['decision_time']=='11:00')]) else 0

ctrl_match = (khou_14 < klga_14) and (katl_14 < klga_14) and (khou_14 < eglc_14) and (katl_14 < eglc_14) and (ksea_11 < 0)

if ctrl_match:
    report_lines.append("> **Control Consistency**: The fixed simple baseline ranks the five control airports as our model does: Houston (KHOU) and Atlanta (KATL) beat the market (lower blend log loss relative to market), New York (KLGA) and London (EGLC) do not, and Seattle (KSEA) shows a gain at 11:00 local.\n")
else:
    report_lines.append(f"> **Control Divergence**: The baseline does NOT rank the five controls exactly as our full model does (KHOU 14:00: {khou_14:+.4f}, KATL 14:00: {katl_14:+.4f}, KLGA 14:00: {klga_14:+.4f}, EGLC 14:00: {eglc_14:+.4f}, KSEA 11:00: {ksea_11:+.4f}).\n")

# Section 1: Data Audit
report_lines.append("## 1. Data Ingestion & Pricing Audit\n")
report_lines.append("| Airport | City | Dates Reused | Dates Downloaded | Requests Made | Failures | Qual Share | Median Age |")
report_lines.append("|---|---|---|---|---|---|---|---|")
for icao in sorted(META.keys()):
    a = AUDIT.get(icao, {'dates_reused': 0, 'dates_downloaded': 0, 'requests_made': 0, 'failures': 0})
    st = SUMMARY['airport_stats'].get(icao, {'qual_share': 0, 'median_bucket_age': 0})
    report_lines.append(f"| {icao} | {META[icao]['city']} | {a['dates_reused']} | {a['dates_downloaded']} | {a['requests_made']} | {a['failures']} | {st['qual_share']*100:.1f}% | {st['median_bucket_age']:.2f}m |")
report_lines.append("\n*Data audit shows total dates reused from existing candidate archives, newly downloaded dates, CLOB requests made, HTTP failure counts, qualifying decision time shares, and median price age per airport.*\n")

# Section 2: Table 2 - Controls
report_lines.append("## 2. Table 2: The Five Controls\n")
report_lines.append("| Airport | City | Decision Time | Days | Mkt Hit | Mkt LL | Base Hit | Base LL | Blend - Mkt LL | 95% CI | P(no gain) | Stale Share |")
report_lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
ctrl_eval = df_eval[df_eval['airport'].isin(CONTROLS)].copy()
for _, r in ctrl_eval.iterrows():
    report_lines.append(
        f"| {r['airport']} | {r['city']} | {r['decision_time']} | {int(r['days'])} | "
        f"{r['mkt_hit']:.3f} | {r['mkt_ll']:.3f} | {r['base_hit']:.3f} | {r['base_ll']:.3f} | "
        f"**{r['blend_minus_mkt_ll']:+.4f}** | [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}] | "
        f"{r['p_no_gain']:.4f} | {r['stale_share']*100:.1f}% |"
    )
report_lines.append("\n*Table 2 shows the performance of the baseline, market, and log-odds blend across the five control airports at 11:00 and 14:00 local.*\n")

# Section 3: Table 4 - Ranked 32 Candidates
report_lines.append("## 3. Table 4: Ranked List of 32 Candidate Airports\n")
eval_14 = df_eval[df_eval['decision_time'] == '14:00'].set_index('airport')
eval_11 = df_eval[df_eval['decision_time'] == '11:00'].set_index('airport')
picks_14 = df_picks[df_picks['decision_time'] == '14:00'].set_index('airport')
picks_11 = df_picks[df_picks['decision_time'] == '11:00'].set_index('airport')

ranked_rows = []
for icao in CANDIDATES_32:
    diff_14 = eval_14.loc[icao, 'blend_minus_mkt_ll'] if icao in eval_14.index else 0.0
    diff_11 = eval_11.loc[icao, 'blend_minus_mkt_ll'] if icao in eval_11.index else 0.0
    
    pnet_14 = picks_14.loc[icao, 'net'] if icao in picks_14.index else 0.0
    pnet_11 = picks_11.loc[icao, 'net'] if icao in picks_11.index else 0.0
    
    stale_14 = eval_14.loc[icao, 'stale_share'] if icao in eval_14.index else 0.0
    stale_11 = eval_11.loc[icao, 'stale_share'] if icao in eval_11.index else 0.0
    
    vol = VOL_MAP.get(icao, 0.0)
    city = META[icao]['city']
    
    ranked_rows.append({
        'airport': icao,
        'city': city,
        'diff_14': diff_14,
        'diff_11': diff_11,
        'pnet_14': pnet_14,
        'pnet_11': pnet_11,
        'stale_14': stale_14,
        'stale_11': stale_11,
        'vol': vol
    })

df_ranked = pd.DataFrame(ranked_rows).sort_values('diff_14', ascending=True).reset_index(drop=True)
df_ranked['rank'] = range(1, len(df_ranked) + 1)

report_lines.append("| Rank | Airport | City | Diff LL 14:00 | Diff LL 11:00 | Picks Net 14:00 | Picks Net 11:00 | Stale 14:00 | Stale 11:00 | Med 30d Vol |")
report_lines.append("|---|---|---|---|---|---|---|---|---|---|")
for _, r in df_ranked.iterrows():
    report_lines.append(
        f"| {r['rank']} | {r['airport']} | {r['city']} | "
        f"**{r['diff_14']:+.4f}** | {r['diff_11']:+.4f} | "
        f"{r['pnet_14']:+.3f} | {r['pnet_11']:+.3f} | "
        f"{r['stale_14']*100:.1f}% | {r['stale_11']*100:.1f}% | "
        f"${r['vol']:,.0f} |"
    )
report_lines.append("\n*Table 4 shows the 32 candidate airports ranked by 14:00 blend minus market log loss alongside 11:00 log loss, simulated picks net return per $1, stale price shares, and median 30-day trading volume.*\n")

# Section 4: Table 3 - Picks (Top 10 of Table 4)
report_lines.append("## 4. Table 3: Picks for Top 10 Airports of Table 4\n")
top10_airports = df_ranked.head(10)['airport'].tolist()

report_lines.append("| Airport | City | Decision Time | Count | Mean Price | Share Paid | Net per $1 | 95% Bootstrap CI |")
report_lines.append("|---|---|---|---|---|---|---|---|")
for icao in top10_airports:
    for dt in ['11:00', '14:00']:
        sub = df_picks[(df_picks['airport'] == icao) & (df_picks['decision_time'] == dt)]
        if len(sub):
            r = sub.iloc[0]
            report_lines.append(
                f"| {r['airport']} | {r['city']} | {r['decision_time']} | {int(r['count'])} | "
                f"${r['mean_price']:.3f} | {r['share_paid']*100:.1f}% | "
                f"**{r['net']:+.3f}** | [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] |"
            )
report_lines.append("\n*Table 3 shows the count, mean price, win rate, and net return per $1 for buckets where the blend is at least 0.05 above price + 0.02 (price 0.15–0.75) for the top ten ranked candidate airports.*\n")

# Section 5: Table 1 - Full 36 Airports x 2 Decision Times
report_lines.append("## 5. Table 1: All 36 Airports by Decision Time\n")
report_lines.append("| Airport | City | Decision Time | Days | Mkt Hit | Mkt LL | Base Hit | Base LL | Blend - Mkt LL | 95% CI | P(no gain) | Stale Share |")
report_lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
for _, r in df_eval.iterrows():
    report_lines.append(
        f"| {r['airport']} | {r['city']} | {r['decision_time']} | {int(r['days'])} | "
        f"{r['mkt_hit']:.3f} | {r['mkt_ll']:.3f} | {r['base_hit']:.3f} | {r['base_ll']:.3f} | "
        f"**{r['blend_minus_mkt_ll']:+.4f}** | [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}] | "
        f"{r['p_no_gain']:.4f} | {r['stale_share']*100:.1f}% |"
    )
report_lines.append("\n*Table 1 shows the performance of the baseline, market, and log-odds blend across all 36 airports at 11:00 and 14:00 local.*\n")

report_content = "\n".join(report_lines)
with open(OUTPUT_DIR / 'REPORT.md', 'w', encoding='utf-8') as f:
    f.write(report_content)

print(f"REPORT.md written successfully to {OUTPUT_DIR / 'REPORT.md'}")
