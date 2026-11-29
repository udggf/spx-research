import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from xgboost import XGBRegressor, XGBClassifier
from sklearn.linear_model import Ridge, HuberRegressor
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
    if len(sub11) == 0: continue
    last11 = sub11.iloc[-1]
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    
    t11 = last11['tmpf']
    dwp11 = last11['dwpf']
    dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
    w11 = last11['wspd']
    wd11 = last11['wdir']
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

# Debias models
for s in ['ai', 'ec', 'gf']:
    if f'f_{s}' in df.columns:
        err = df['day_high'] - df[f'f_{s}']
        bias = err.shift(1).rolling(50, min_periods=7).mean().fillna(0.0)
        df[f'x_{s}'] = df[f'f_{s}'] + bias

df['ai_ec_mean'] = 0.65 * df['x_ai'] + 0.35 * df['x_ec']
df['nwp_remaining_rise'] = np.maximum(df['x_ai'] - df['h11'], 0.0)
df['nwp_rise_11_14'] = df['t14_ai'] - df['t11_ai']
df['err_t11_ai'] = df['t11'] - df['t11_ai']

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

# Test: Remaining Rise Model
# Target: rise = day_high - h11
features_rise = [
    'nwp_remaining_rise', 'nwp_rise_11_14', 'err_t11_ai',
    'w11', 'u11', 'v11', 'w_surge', 'u_surge', 'stall11',
    'dpd11', 'rise_08_11', 'rise_06_11',
    'is_ovc', 'l_ceil', 'sw_ec', 'cc_ec', 'sin_doy', 'cos_doy'
]

# We will test multiple variations of Rise Prediction:
# 1. GradientBoostingRegressor on log(rise + 0.5)
# 2. XGBRegressor on rise
# 3. HuberRegressor on rise
# 4. Two-regime: Sea-breeze surge classifier * low-rise prediction + (1-p) * high-rise prediction

preds_dict = {
    'GBR_LogRise': [],
    'XGB_Rise': [],
    'Huber_Rise': [],
    'TwoRegime_Rise': [],
    'Blend_Rise_NWP': []
}
sigs_dict = {k: [] for k in preds_dict}

for w_idx in range(burn_weeks, len(unique_weeks)):
    cur_wk = unique_weeks[w_idx]
    tr = df_eval[df_eval['week'] < cur_wk]
    te = df_eval[df_eval['week'] == cur_wk]
    if len(te) == 0: continue
    
    tr_rise = np.maximum(tr['day_high'] - tr['h11'], 0.0)
    
    # 1. GBR on log(rise + 0.5)
    m_gbr = GradientBoostingRegressor(n_estimators=40, max_depth=2, learning_rate=0.04, min_samples_leaf=6, random_state=42)
    m_gbr.fit(tr[features_rise], np.log(tr_rise + 0.5))
    pred_rise_gbr = np.exp(m_gbr.predict(te[features_rise])) - 0.5
    pred_rise_gbr = np.maximum(pred_rise_gbr, 0.0)
    p_gbr = te['h11'].to_numpy() + pred_rise_gbr
    s_gbr = max(float(np.std(tr['day_high'] - (tr['h11'].to_numpy() + np.exp(m_gbr.predict(tr[features_rise])) - 0.5))), 1.05)
    
    # 2. XGB on rise
    m_xgb = XGBRegressor(n_estimators=40, max_depth=2, learning_rate=0.04, min_child_weight=6, reg_alpha=2.0, reg_lambda=5.0, subsample=0.85, random_state=42)
    m_xgb.fit(tr[features_rise], tr_rise)
    pred_rise_xgb = np.maximum(m_xgb.predict(te[features_rise]), 0.0)
    p_xgb = te['h11'].to_numpy() + pred_rise_xgb
    s_xgb = max(float(np.std(tr_rise - m_xgb.predict(tr[features_rise]))), 1.05)
    
    # 3. Huber on rise
    m_hub = HuberRegressor(alpha=15.0, max_iter=400)
    m_hub.fit(tr[features_rise], tr_rise)
    pred_rise_hub = np.maximum(m_hub.predict(te[features_rise]), 0.0)
    p_hub = te['h11'].to_numpy() + pred_rise_hub
    s_hub = max(float(np.std(tr_rise - m_hub.predict(tr[features_rise]))), 1.05)
    
    # 4. Two-regime classifier:
    # Target: is_capped = (rise <= 2.5)
    is_capped_tr = (tr_rise <= 2.5).astype(int)
    clf = XGBClassifier(n_estimators=30, max_depth=2, learning_rate=0.04, min_child_weight=5, random_state=42)
    clf.fit(tr[['w11', 'u11', 'stall11', 'w_surge', 'u_surge', 'cc_ec', 'sw_ec']], is_capped_tr)
    p_capped_te = clf.predict_proba(te[['w11', 'u11', 'stall11', 'w_surge', 'u_surge', 'cc_ec', 'sw_ec']])[:, 1]
    
    # In capped regime, rise is small (mean ~1.2 F)
    # In uncapped regime, rise follows regression
    p_two_reg = te['h11'].to_numpy() + (p_capped_te * 1.2 + (1.0 - p_capped_te) * pred_rise_xgb)
    s_two_reg = s_xgb
    
    # 5. Blend Rise with NWP consensus:
    # 0.50 * p_two_reg + 0.50 * te['ai_ec_mean']
    p_blend = 0.50 * p_two_reg + 0.50 * te['ai_ec_mean'].to_numpy()
    p_blend = np.maximum(p_blend, te['h11'].to_numpy())
    s_blend = 1.02
    
    for i in range(len(te)):
        preds_dict['GBR_LogRise'].append(p_gbr[i])
        sigs_dict['GBR_LogRise'].append(s_gbr)
        preds_dict['XGB_Rise'].append(p_xgb[i])
        sigs_dict['XGB_Rise'].append(s_xgb)
        preds_dict['Huber_Rise'].append(p_hub[i])
        sigs_dict['Huber_Rise'].append(s_hub)
        preds_dict['TwoRegime_Rise'].append(p_two_reg[i])
        sigs_dict['TwoRegime_Rise'].append(s_two_reg)
        preds_dict['Blend_Rise_NWP'].append(p_blend[i])
        sigs_dict['Blend_Rise_NWP'].append(s_blend)

print("\n=== EVALUATION OF RISE ARCHITECTURES ON B1 ===")
for name in preds_dict:
    hits, losses = [], []
    n_t = len(preds_dict[name])
    for i in range(n_t):
        bkts, paid_idx = eval_bkts[burn_start + i]
        m_val = preds_dict[name][i]
        s_val = sigs_dict[name][i]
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
    mae = np.mean(np.abs(np.array(preds_dict[name]) - np.array(actuals)))
    rmse = np.sqrt(np.mean((np.array(preds_dict[name]) - np.array(actuals))**2))
    print(f"  {name:<22} | Hit: {np.mean(hits)*100:5.2f}% | Log-Loss: {np.mean(losses):.3f} | MAE: {mae:.2f} F | RMSE: {rmse:.2f} F")
