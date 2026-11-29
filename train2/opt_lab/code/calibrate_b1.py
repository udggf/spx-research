import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from xgboost import XGBRegressor, XGBClassifier
from sklearn.linear_model import Ridge, LogisticRegression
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

# NWP models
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

# Features for B1
f_b1 = [
    'ai_ec_mean', 'x_ai', 'x_ec', 'x_gf', 't11', 'h11', 'stall11',
    'err_t11_ai', 'err_t11_ec', 'nwp_remaining_rise', 'nwp_rise_11_14',
    'w11', 'u11', 'v11', 'w_surge', 'u_surge', 'dpd11',
    'rise_08_11', 'rise_06_11', 'is_ovc', 'l_ceil', 'sw_ec', 'cc_ec',
    'prev_high', 'sin_doy', 'cos_doy'
]

# Let's test a sequence of refined models:
# 1. Ridge with Optimal L2 + Adaptive Kinematic Features
# 2. GBR on Rise + Ridge DayHigh Blend
# 3. XGBoost Residual with Sea Breeze Features
# 4. Tri-Blend Ensemble (Ridge + GBR + XGB)
# 5. Sigma Calibration (testing sigma = 0.90, 0.95, 1.00, 1.05, 1.10, 1.15)

runs = {
    'Ridge_Optimal': [],
    'GBR_Rise': [],
    'XGB_Res': [],
    'Tri_Blend': []
}

for w_idx in range(burn_weeks, len(unique_weeks)):
    cur_wk = unique_weeks[w_idx]
    tr = df_eval[df_eval['week'] < cur_wk]
    te = df_eval[df_eval['week'] == cur_wk]
    if len(te) == 0: continue
    
    # 1. Ridge
    m_rdg = Ridge(alpha=25.0)
    m_rdg.fit(tr[f_b1], tr['day_high'])
    p_rdg = m_rdg.predict(te[f_b1])
    
    # 2. GBR on Rise
    tr_rise = np.maximum(tr['day_high'] - tr['h11'], 0.0)
    m_gbr = GradientBoostingRegressor(n_estimators=45, max_depth=2, learning_rate=0.035, min_samples_leaf=6, random_state=42)
    m_gbr.fit(tr[f_b1], np.log(tr_rise + 0.5))
    pred_rise = np.maximum(np.exp(m_gbr.predict(te[f_b1])) - 0.5, 0.0)
    p_gbr = te['h11'].to_numpy() + pred_rise
    
    # 3. XGB on Residual to ai_ec_mean
    tr_res = tr['day_high'] - tr['ai_ec_mean']
    m_xgb = XGBRegressor(n_estimators=40, max_depth=2, learning_rate=0.035, min_child_weight=6, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
    m_xgb.fit(tr[f_b1], tr_res)
    p_xgb = te['ai_ec_mean'].to_numpy() + 0.80 * m_xgb.predict(te[f_b1])
    
    # 4. Tri-Blend
    p_tri = 0.45 * p_rdg + 0.35 * p_gbr + 0.20 * p_xgb
    p_tri = np.maximum(p_tri, te['h11'].to_numpy())
    
    for i in range(len(te)):
        runs['Ridge_Optimal'].append(p_rdg[i])
        runs['GBR_Rise'].append(p_gbr[i])
        runs['XGB_Res'].append(p_xgb[i])
        runs['Tri_Blend'].append(p_tri[i])

print("--- Testing Calibration Sigma on Tri_Blend ---")
n_t = len(runs['Tri_Blend'])
for sig_test in [0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.25]:
    hits, losses = [], []
    for i in range(n_t):
        bkts, paid_idx = eval_bkts[burn_start + i]
        m_val = runs['Tri_Blend'][i]
        s_val = sig_test
        d_str = common_dates[burn_start + i]
        h_cut = df_eval.loc[d_str, 'h11']
        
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
        
        hits.append(np.argmax(probs) == paid_idx)
        losses.append(-np.log(probs[paid_idx]))
    print(f"  Sigma = {sig_test:.2f} | Hit: {np.mean(hits)*100:5.2f}% | Log-Loss: {np.mean(losses):.3f}")

print("\n--- Model Comparison at optimal sigma = 1.00 ---")
for r_name in runs:
    hits, losses = [], []
    for i in range(n_t):
        bkts, paid_idx = eval_bkts[burn_start + i]
        m_val = runs[r_name][i]
        s_val = 1.00
        d_str = common_dates[burn_start + i]
        h_cut = df_eval.loc[d_str, 'h11']
        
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
        
        hits.append(np.argmax(probs) == paid_idx)
        losses.append(-np.log(probs[paid_idx]))
        
    actuals = [df_eval.loc[common_dates[burn_start + i], 'day_high'] for i in range(n_t)]
    mae = np.mean(np.abs(np.array(runs[r_name]) - np.array(actuals)))
    rmse = np.sqrt(np.mean((np.array(runs[r_name]) - np.array(actuals))**2))
    print(f"  {r_name:<16} | Hit: {np.mean(hits)*100:5.2f}% | Log-Loss: {np.mean(losses):.3f} | MAE: {mae:.2f} F | RMSE: {rmse:.2f} F")
