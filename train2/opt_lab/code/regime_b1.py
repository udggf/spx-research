import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor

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
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    if len(sub11) == 0: continue
    
    last11 = sub11.iloc[-1]
    t11 = last11['tmpf']; dwp11 = last11['dwpf']
    dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
    w11 = last11['wspd']; wd11 = last11['wdir']
    u11 = -w11 * np.sin(np.radians(wd11))
    v11 = -w11 * np.cos(np.radians(wd11))
    h11 = sub11['tmpf'].max()
    stall11 = h11 - t11
    
    t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
    t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
    w08 = sub08.iloc[-1]['wspd'] if len(sub08) > 0 else w11
    u08 = -w08 * np.sin(np.radians(sub08.iloc[-1]['wdir'])) if len(sub08) > 0 else u11
    
    rise_08_11 = t11 - t08
    rise_06_11 = t11 - t06
    w_surge = w11 - w08
    u_surge = u11 - u08
    
    is_ovc = 1.0 if 'OVC' in str(last11.get('skyc1', '')) or 'VV' in str(last11.get('skyc1', '')) else 0.0
    ceil = last11['skyl1'] if pd.notna(last11['skyl1']) else 12000.0
    
    feats_b1[d] = {
        't11': t11, 'h11': h11, 'dwp11': dwp11, 'dpd11': dpd11,
        'w11': w11, 'u11': u11, 'v11': v11, 'stall11': stall11,
        'rise_08_11': rise_08_11, 'rise_06_11': rise_06_11,
        'w_surge': w_surge, 'u_surge': u_surge,
        'is_ovc': is_ovc, 'ceil': ceil, 'l_ceil': np.log10(max(ceil, 100))
    }

df_b1 = pd.DataFrame.from_dict(feats_b1, orient='index')
df = daily.join(df_b1).join(nwp).join(obsfeat[['prev_high']])
df['dt'] = pd.to_datetime(df.index)
df = df.sort_values('dt')

for s in ['ai', 'ec', 'gf']:
    if f'f_{s}' in df.columns:
        err = df['day_high'] - df[f'f_{s}']
        bias = err.shift(1).rolling(50, min_periods=7).mean().fillna(0.0)
        df[f'x_{s}'] = df[f'f_{s}'] + bias

df['ai_ec_mean'] = 0.65 * df['x_ai'] + 0.35 * df['x_ec']
df['nwp_remaining_rise'] = np.maximum(df['x_ai'] - df['h11'], 0.0)
df['nwp_rise_11_14'] = df['t14_ai'] - df['t11_ai']
df['err_t11_ai'] = df['t11'] - df['t11_ai']
df['err_t11_ec'] = df['t11'] - df['t11_ec']

df['doy'] = df['dt'].dt.day_of_year
df['sin_doy'] = np.sin(2 * np.pi * df['doy'] / 365.25)
df['cos_doy'] = np.cos(2 * np.pi * df['doy'] / 365.25)

common_dates = sorted(set(df.index) & set(ev.index))
df_eval = df.loc[common_dates].copy().ffill().bfill()
df_eval['week'] = df_eval['dt'].dt.to_period('W-SUN').astype(str)

eval_bkts = []
for d in common_dates:
    e_row = ev.loc[d]
    bkts = json.loads(e_row['buckets_json'])
    paid_lab = e_row['paid_bucket']
    paid_idx = [j for j, b in enumerate(bkts) if b['label'] == paid_lab][0]
    eval_bkts.append((bkts, paid_idx))

unique_weeks = sorted(df_eval['week'].unique())
burn_weeks = 6
burn_start = len(df_eval[df_eval['week'] < unique_weeks[burn_weeks]])

f_b1 = [
    'ai_ec_mean', 'x_ai', 'x_ec', 'x_gf', 't11', 'h11', 'stall11',
    'err_t11_ai', 'err_t11_ec', 'nwp_remaining_rise', 'nwp_rise_11_14',
    'w11', 'u11', 'v11', 'w_surge', 'u_surge', 'dpd11',
    'rise_08_11', 'rise_06_11', 'is_ovc', 'l_ceil', 'sw_ec', 'cc_ec',
    'prev_high', 'sin_doy', 'cos_doy'
]

test_records = []
for w_idx in range(burn_weeks, len(unique_weeks)):
    cur_wk = unique_weeks[w_idx]
    tr = df_eval[df_eval['week'] < cur_wk]
    te = df_eval[df_eval['week'] == cur_wk]
    if len(te) == 0: continue
    
    tr_rise = np.maximum(tr['day_high'] - tr['h11'], 0.0)
    m_gbr = GradientBoostingRegressor(n_estimators=45, max_depth=2, learning_rate=0.035, min_samples_leaf=6, random_state=42)
    m_gbr.fit(tr[f_b1], np.log(tr_rise + 0.5))
    pred_rise = np.maximum(np.exp(m_gbr.predict(te[f_b1])) - 0.5, 0.0)
    p_gbr = te['h11'].to_numpy() + pred_rise
    
    m_rdg = Ridge(alpha=25.0)
    m_rdg.fit(tr[f_b1], tr['day_high'])
    p_rdg = m_rdg.predict(te[f_b1])
    
    p_ens = 0.8 * p_gbr + 0.2 * p_rdg
    
    for i, (_, row) in enumerate(te.iterrows()):
        test_records.append({
            'date': row.name,
            'day_high': row['day_high'],
            'h11': row['h11'],
            't11': row['t11'],
            'w11': row['w11'],
            'u11': row['u11'],
            'dpd11': row['dpd11'],
            'sw_ec': row.get('sw_ec', np.nan),
            'cc_ec': row.get('cc_ec', np.nan),
            'pred_mu': p_ens[i],
            'month': pd.to_datetime(row.name).month
        })

df_test = pd.DataFrame(test_records)
n_t = len(df_test)

hits, losses, bkt_errs = [], [], []
for i in range(n_t):
    bkts, paid_idx = eval_bkts[burn_start + i]
    m_val = df_test.loc[i, 'pred_mu']
    s_val = 1.05
    h_cut = df_test.loc[i, 'h11']
    
    trunc_denom = max(1.0 - norm.cdf((h_cut - 0.5 - m_val) / s_val), 1e-4)
    probs = []
    for b in bkts:
        if b['hi'] < h_cut: probs.append(0.0)
        else:
            raw_p = norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((max(b['lo'], h_cut) - 0.5 - m_val) / s_val)
            probs.append(max(0.0, raw_p / trunc_denom))
    probs = np.array(probs)
    if probs.sum() > 0: probs /= probs.sum()
    else: probs = np.ones(len(bkts))/len(bkts)
    probs = np.clip(probs, 1e-4, 1 - 1e-4); probs /= probs.sum()
    
    p_idx = np.argmax(probs)
    hits.append(p_idx == paid_idx)
    losses.append(-np.log(probs[paid_idx]))
    bkt_errs.append(p_idx - paid_idx)

df_test['hit'] = hits
df_test['loss'] = losses
df_test['bkt_err'] = bkt_errs

print(f"Overall B1 Hit Rate: {df_test['hit'].mean()*100:.2f}% | Log Loss: {df_test['loss'].mean():.3f}")

print("\n--- Sub-regime Hit Rates on B1 ---")
for m in sorted(df_test['month'].unique()):
    sub = df_test[df_test['month'] == m]
    print(f"  Month {m:02d} (N={len(sub):<2}): Hit Rate = {sub['hit'].mean()*100:5.1f}%")

print(f"  Dry Days (DPD >= 10 F, N={(df_test['dpd11']>=10).sum()}): Hit Rate = {df_test.loc[df_test['dpd11']>=10, 'hit'].mean()*100:5.1f}%")
print(f"  Moist Days (DPD < 7 F, N={(df_test['dpd11']<7).sum()}): Hit Rate = {df_test.loc[df_test['dpd11']<7, 'hit'].mean()*100:5.1f}%")
print(f"  Strong Sea Breeze (w11 >= 11 kts, N={(df_test['w11']>=11).sum()}): Hit Rate = {df_test.loc[df_test['w11']>=11, 'hit'].mean()*100:5.1f}%")
print(f"  Light Wind (w11 <= 6 kts, N={(df_test['w11']<=6).sum()}): Hit Rate = {df_test.loc[df_test['w11']<=6, 'hit'].mean()*100:5.1f}%")
