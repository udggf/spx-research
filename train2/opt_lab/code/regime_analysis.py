import pandas as pd
import numpy as np

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
rep = pd.read_parquet(f'{cdir}/reports.parquet')
daily = pd.read_parquet(f'{cdir}/daily.parquet').set_index('date')
nwp = pd.read_parquet(f'{cdir}/nwp_daily.parquet')

rep['dt'] = pd.to_datetime(rep['local'])
rep['ldate'] = rep['dt'].dt.strftime('%Y-%m-%d')
rep['lhour'] = rep['dt'].dt.hour + rep['dt'].dt.minute / 60.0
rep['tmpf'] = pd.to_numeric(rep['tmpf'], errors='coerce')
rep['dwpf'] = pd.to_numeric(rep['dwpf'], errors='coerce')
rep['wspd'] = pd.to_numeric(rep['sknt'], errors='coerce').fillna(0)
rep['wdir'] = pd.to_numeric(rep['drct'], errors='coerce').fillna(0)

records = []
for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    sub11 = sub[sub['lhour'] <= 11.0]
    if len(sub11) == 0: continue
    dh = daily.loc[d, 'day_high']
    
    last11 = sub11.iloc[-1]
    t11 = last11['tmpf']
    h11 = sub11['tmpf'].max()
    w11 = last11['wspd']
    wd11 = last11['wdir']
    u11 = -w11 * np.sin(np.radians(wd11))
    v11 = -w11 * np.cos(np.radians(wd11))
    dwp11 = last11['dwpf']
    dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
    
    # 8 AM
    sub08 = sub[sub['lhour'] <= 8.1]
    t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
    rise08_11 = t11 - t08
    
    rise_after_11 = dh - h11
    
    records.append({
        'date': d, 'day_high': dh, 'h11': h11, 't11': t11, 'rise_after_11': rise_after_11,
        'w11': w11, 'wd11': wd11, 'u11': u11, 'v11': v11, 'dpd11': dpd11, 'rise08_11': rise08_11
    })

df = pd.DataFrame(records).set_index('date').join(nwp)

# Separate into 3 regimes:
# Regime Low: rise_after_11 <= 2 F (early sea breeze / fog holds)
# Regime Mid: 2 < rise_after_11 <= 6 F (normal)
# Regime High: rise_after_11 > 6 F (late sea breeze / offshore / strong heat)

df['regime'] = 'mid'
df.loc[df['rise_after_11'] <= 2.0, 'regime'] = 'low'
df.loc[df['rise_after_11'] > 6.0, 'regime'] = 'high'

print("Regime counts:")
print(df['regime'].value_counts())

print("\nMean feature values by regime:")
features = ['w11', 'u11', 'v11', 'dpd11', 'rise08_11', 'f_ai', 't11_ai', 't14_ai', 'sw_ec', 'cc_ec', 'f_ec']
for f in features:
    if f in df.columns:
        low_val = df.loc[df['regime'] == 'low', f].mean()
        mid_val = df.loc[df['regime'] == 'mid', f].mean()
        high_val = df.loc[df['regime'] == 'high', f].mean()
        print(f"  {f:<12}: Low={low_val:6.2f} | Mid={mid_val:6.2f} | High={high_val:6.2f}")
