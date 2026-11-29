import json
import numpy as np
import pandas as pd
from scipy.stats import norm

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
rep = pd.read_parquet(f'{cdir}/reports.parquet')
daily = pd.read_parquet(f'{cdir}/daily.parquet').set_index('date')
ev = pd.read_parquet(f'{cdir}/events.parquet').drop_duplicates('target_date').set_index('target_date')
nwp = pd.read_parquet(f'{cdir}/nwp_daily.parquet')

rep['dt'] = pd.to_datetime(rep['local'])
rep['ldate'] = rep['dt'].dt.strftime('%Y-%m-%d')
rep['lhour'] = rep['dt'].dt.hour + rep['dt'].dt.minute / 60.0
rep['tmpf'] = pd.to_numeric(rep['tmpf'], errors='coerce')
rep['dwpf'] = pd.to_numeric(rep['dwpf'], errors='coerce')
rep['wspd'] = pd.to_numeric(rep['sknt'], errors='coerce').fillna(0)
rep['wdir'] = pd.to_numeric(rep['drct'], errors='coerce').fillna(0)
rep['skyl1'] = pd.to_numeric(rep['skyl1'], errors='coerce')

records = []
for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    dh = daily.loc[d, 'day_high']
    sub11 = sub[sub['lhour'] <= 11.0]
    sub14 = sub[sub['lhour'] <= 14.0]
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    if len(sub11) == 0: continue
    
    max_rows = sub[sub['tmpf'] == dh]
    first_peak_hr = max_rows['lhour'].min()
    last_peak_hr = max_rows['lhour'].max()
    
    last11 = sub11.iloc[-1]
    t11 = last11['tmpf']
    dwp11 = last11['dwpf']
    dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
    w11 = last11['wspd']
    wd11 = last11['wdir']
    u11 = -w11 * np.sin(np.radians(wd11))  # zonal: positive is westerly onshore (coming from ~270)
    v11 = -w11 * np.cos(np.radians(wd11))  # meridional
    h11 = sub11['tmpf'].max()
    
    t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
    t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
    rise_08_11 = t11 - t08
    rise_06_11 = t11 - t06
    
    is_ovc11 = 1.0 if 'OVC' in str(last11.get('skyc1', '')) or 'VV' in str(last11.get('skyc1', '')) else 0.0
    ceil11 = last11['skyl1'] if pd.notna(last11['skyl1']) else 12000.0
    
    t14 = sub14.iloc[-1]['tmpf'] if len(sub14) > 0 else t11
    h14 = sub14['tmpf'].max() if len(sub14) > 0 else h11
    
    records.append({
        'date': d, 'day_high': dh, 'first_peak_hr': first_peak_hr, 'last_peak_hr': last_peak_hr,
        't11': t11, 'h11': h11, 'rise_after_11': dh - h11, 'rise_from_t11': dh - t11,
        'high_in_11': bool(dh == h11),
        'high_in_14': bool(dh == h14),
        't14': t14, 'h14': h14, 'rise_after_14': dh - h14,
        'w11': w11, 'wd11': wd11, 'u11': u11, 'v11': v11,
        'dpd11': dpd11, 'rise_08_11': rise_08_11, 'rise_06_11': rise_06_11,
        'is_ovc11': is_ovc11, 'ceil11': ceil11
    })

df_diag = pd.DataFrame(records).set_index('date')
df_full = df_diag.join(nwp)

print(f"Total days analyzed: {len(df_diag)}")
print("\n=== KSFO DIURNAL TIMING OF MAXIMUM TEMPERATURE ===")
print(f"High ALREADY IN by 11:00 AM: {df_diag['high_in_11'].mean()*100:.1f}% ({df_diag['high_in_11'].sum()}/{len(df_diag)})")
print(f"High ALREADY IN by 14:00 PM: {df_diag['high_in_14'].mean()*100:.1f}% ({df_diag['high_in_14'].sum()}/{len(df_diag)})")

print("\nPeak Hour Quantiles:")
print(df_diag['first_peak_hr'].describe())

print("\nDistribution of Afternoon Rise after 11:00 AM (day_high - h11):")
print(df_diag['rise_after_11'].describe())
print(f"  rise == 0 F (high in): {(df_diag['rise_after_11'] == 0).mean()*100:.1f}%")
print(f"  rise 1-2 F: {((df_diag['rise_after_11'] >= 1) & (df_diag['rise_after_11'] <= 2)).mean()*100:.1f}%")
print(f"  rise 3-5 F: {((df_diag['rise_after_11'] >= 3) & (df_diag['rise_after_11'] <= 5)).mean()*100:.1f}%")
print(f"  rise 6-10 F: {((df_diag['rise_after_11'] >= 6) & (df_diag['rise_after_11'] <= 10)).mean()*100:.1f}%")
print(f"  rise > 10 F: {(df_diag['rise_after_11'] > 10).mean()*100:.1f}%")

print("\n=== CORRELATION WITH AFTERNOON RISE (day_high - t11) ===")
corrs = {}
for col in ['rise_08_11', 'rise_06_11', 'dpd11', 'w11', 'u11', 'v11', 'is_ovc11', 'ceil11',
            'f_ec', 'f_ai', 'f_gf', 'f_ic', 'f_mf', 'sw_ec', 'cc_ec', 't11_ec', 't14_ec']:
    if col in df_full.columns:
        s = df_full[col].dropna()
        idx = s.index.intersection(df_full.index)
        c = df_full.loc[idx, 'rise_from_t11'].corr(df_full.loc[idx, col])
        corrs[col] = c

for k, v in sorted(corrs.items(), key=lambda x: abs(x[1]), reverse=True):
    print(f"  {k:<15}: corr = {v:+.3f}")

# Look at NWP model accuracy
print("\n=== NWP MODEL BIAS AND RMSE VS ACTUAL DAY HIGH ===")
for m in ['ec', 'ai', 'gf', 'ic', 'mf']:
    col = f'f_{m}'
    if col in df_full.columns:
        diff = df_full['day_high'] - df_full[col]
        print(f"  Model {m.upper()}: Mean Bias = {diff.mean():+.2f} F | Std Err = {diff.std():.2f} F | MAE = {diff.abs().mean():.2f} F")
