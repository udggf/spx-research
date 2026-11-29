import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge, Lasso, ElasticNet, HuberRegressor
from xgboost import XGBRegressor, XGBClassifier

cdir = '/home/gem/gem/cities/candidate_track/KSFO'
rep = pd.read_parquet(f'{cdir}/reports.parquet')
daily = pd.read_parquet(f'{cdir}/daily.parquet').set_index('date')
ev = pd.read_parquet(f'{cdir}/events.parquet').drop_duplicates('target_date').set_index('target_date')
nwp = pd.read_parquet(f'{cdir}/nwp_daily.parquet')
obsfeat = pd.read_parquet(f'{cdir}/obsfeat.parquet').set_index('date')

rep['dt'] = pd.to_datetime(rep['local'])
rep['ldate'] = rep['dt'].dt.strftime('%Y-%m-%d')
rep['lhour'] = rep['dt'].dt.hour + rep['dt'].dt.minute / 60.0
rep['tmpf'] = pd.to_numeric(rep['tmpf'], errors='coerce')
rep['dwpf'] = pd.to_numeric(rep['dwpf'], errors='coerce')
rep['wspd'] = pd.to_numeric(rep['sknt'], errors='coerce').fillna(0)
rep['wdir'] = pd.to_numeric(rep['drct'], errors='coerce').fillna(0)
rep['skyl1'] = pd.to_numeric(rep['skyl1'], errors='coerce')

feats_b1 = {}
for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    sub11 = sub[sub['lhour'] <= 11.0]
    if len(sub11) == 0: continue
    last11 = sub11.iloc[-1]
    sub10 = sub[sub['lhour'] <= 10.1]
    sub09 = sub[sub['lhour'] <= 9.1]
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    
    t11 = last11['tmpf']
    dwp11 = last11['dwpf']
    dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
    w11 = last11['wspd']
    wd11 = last11['wdir']
    u11 = -w11 * np.sin(np.radians(wd11)) # westerly onshore
    v11 = -w11 * np.cos(np.radians(wd11)) # southerly
    h11 = sub11['tmpf'].max()
    stall11 = h11 - t11
    
    t10 = sub10.iloc[-1]['tmpf'] if len(sub10) > 0 else t11
    t09 = sub09.iloc[-1]['tmpf'] if len(sub09) > 0 else t11
    t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
    t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
    
    w08 = sub08.iloc[-1]['wspd'] if len(sub08) > 0 else w11
    wd08 = sub08.iloc[-1]['wdir'] if len(sub08) > 0 else wd11
    u08 = -w08 * np.sin(np.radians(wd08))
    
    rise_10_11 = t11 - t10
    rise_09_11 = t11 - t09
    rise_08_11 = t11 - t08
    rise_06_11 = t11 - t06
    w_surge = w11 - w08
    u_surge = u11 - u08
    
    is_ovc = 1.0 if 'OVC' in str(last11.get('skyc1', '')) or 'VV' in str(last11.get('skyc1', '')) else 0.0
    is_clr = 1.0 if 'CLR' in str(last11.get('skyc1', '')) else 0.0
    ceil = last11['skyl1'] if pd.notna(last11['skyl1']) else 12000.0
    
    feats_b1[d] = {
        't11': t11, 'h11': h11, 'dwp11': dwp11, 'dpd11': dpd11,
        'w11': w11, 'wd11': wd11, 'u11': u11, 'v11': v11, 'stall11': stall11,
        't10': t10, 't09': t09, 't08': t08, 't06': t06,
        'rise_10_11': rise_10_11, 'rise_09_11': rise_09_11,
        'rise_08_11': rise_08_11, 'rise_06_11': rise_06_11,
        'w_surge': w_surge, 'u_surge': u_surge,
        'is_ovc': is_ovc, 'is_clr': is_clr, 'ceil': ceil, 'l_ceil': np.log10(max(ceil, 100))
    }

df_b1 = pd.DataFrame.from_dict(feats_b1, orient='index')
df = daily.join(df_b1).join(nwp).join(obsfeat[['prev_high']])
df['dt'] = pd.to_datetime(df.index)
df = df.sort_values('dt')

# NWP rolling bias correction
m_cols = []
for s in ['ec', 'ai', 'gf', 'ic', 'mf']:
    if f'f_{s}' in df.columns:
        err = df['day_high'] - df[f'f_{s}']
        bias = err.shift(1).rolling(60, min_periods=10).mean().fillna(0.0)
        df[f'x_{s}'] = df[f'f_{s}'] + bias
        m_cols.append(f'x_{s}')

df['nwp_mean'] = df[m_cols].mean(axis=1)
df['nwp_std'] = np.maximum(df[m_cols].std(axis=1), 0.4)
df['nwp_spread'] = df[m_cols].max(axis=1) - df[m_cols].min(axis=1)

# AIFS and ECMWF specific signals
df['ai_ec_mean'] = 0.65 * df['x_ai'] + 0.35 * df['x_ec']
df['nwp_rise_11_14'] = df['t14_ai'] - df['t11_ai']
df['nwp_remaining_rise'] = df['f_ai'] - df['t11_ai']
df['err_t11_ai'] = df['t11'] - df['t11_ai']
df['err_t11_ec'] = df['t11'] - df['t11_ec']

df['doy'] = df['dt'].dt.day_of_year
df['sin_doy'] = np.sin(2 * np.pi * df['doy'] / 365.25)
df['cos_doy'] = np.cos(2 * np.pi * df['doy'] / 365.25)
df['target_res'] = df['day_high'] - df['nwp_mean']
df['target_res_ai_ec'] = df['day_high'] - df['ai_ec_mean']

common_dates = sorted(set(df.index) & set(ev.index))
df_eval = df.loc[common_dates].copy().ffill().bfill()
df_eval['week'] = df_eval['dt'].dt.to_period('W-SUN').astype(str)

unique_weeks = sorted(df_eval['week'].unique())
burn_weeks = 6
burn_start = len(df_eval[df_eval['week'] < unique_weeks[burn_weeks]])

print(f"KSFO B1 Diagnostics: Total={len(df_eval)} days | Test={len(df_eval)-burn_start} days")

corr = df_eval.corr(numeric_only=True)['target_res_ai_ec'].sort_values(ascending=False)
print("\nTop Positive Correlations with target_res_ai_ec (AIFS+ECMWF residual):")
print(corr.head(15))
print("\nTop Negative Correlations with target_res_ai_ec:")
print(corr.tail(15))
