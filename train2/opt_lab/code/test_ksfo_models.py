import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from xgboost import XGBRegressor, XGBClassifier
import warnings
warnings.filterwarnings('ignore')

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
    u11 = -w11 * np.sin(np.radians(wd11)) # westerly
    v11 = -w11 * np.cos(np.radians(wd11)) # southerly
    h11 = sub11['tmpf'].max()
    stall11 = h11 - t11
    
    last08 = sub08.iloc[-1] if len(sub08) > 0 else last11
    t08 = last08['tmpf']
    w08 = last08['wspd']
    wd08 = last08['wdir']
    u08 = -w08 * np.sin(np.radians(wd08))
    
    last06 = sub06.iloc[-1] if len(sub06) > 0 else last11
    t06 = last06['tmpf']
    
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

# NWP rolling bias correction on individual models
for s in ['ai', 'ec', 'gf', 'ic']:
    if f'f_{s}' in df.columns:
        err = df['day_high'] - df[f'f_{s}']
        bias = err.shift(1).rolling(45, min_periods=7).mean().fillna(0.0)
        df[f'x_{s}'] = df[f'f_{s}'] + bias

# High-accuracy NWP ensemble blends
df['ai_ec_blend'] = 0.65 * df['x_ai'] + 0.35 * df['x_ec']
df['ai_ec_gf_blend'] = 0.55 * df['x_ai'] + 0.30 * df['x_ec'] + 0.15 * df['x_gf']
df['nwp_best'] = df['ai_ec_blend'].fillna(df['x_ai']).fillna(df['x_ec'])

# Intraday NWP signals
df['nwp_rise_11_14'] = df['t14_ai'] - df['t11_ai']
df['nwp_remaining_rise'] = df['f_ai'] - df['t11_ai']
df['obs_diff_ai'] = df['t11'] - df['t11_ai']
df['obs_diff_ec'] = df['t11'] - df['t11_ec']
df['diff_prev_high'] = df['t11'] - df['prev_high']

df['doy'] = df['dt'].dt.day_of_year
df['sin_doy'] = np.sin(2 * np.pi * df['doy'] / 365.25)
df['cos_doy'] = np.cos(2 * np.pi * df['doy'] / 365.25)

common_dates = sorted(set(df.index) & set(ev.index))
df_eval = df.loc[common_dates].copy().ffill().bfill()
df_eval['week'] = df_eval['dt'].dt.to_period('W-SUN').astype(str)

eval_bkts = []
for d in df_eval.index:
    e_row = ev.loc[d]
    bkts = json.loads(e_row['buckets_json'])
    paid_lab = e_row['paid_bucket']
    paid_idx = [j for j, b in enumerate(bkts) if b['label'] == paid_lab][0]
    eval_bkts.append((bkts, paid_idx))

unique_weeks = sorted(df_eval['week'].unique())
burn_weeks = 6
burn_start = len(df_eval[df_eval['week'] < unique_weeks[burn_weeks]])

print(f"Data ready: {len(df_eval)} total days, {len(df_eval)-burn_start} test days.")

def evaluate_preds(preds, sigmas, h_cuts, eval_bkts, burn_start, name=""):
    hits, losses = [], []
    for i in range(len(preds)):
        bkts, paid_idx = eval_bkts[burn_start + i]
        m_val = preds[i]
        s_val = sigmas[i]
        h_cut = h_cuts[i]
        
        # Case 4 truncation: day_high >= h_cut
        trunc_denom = max(1.0 - norm.cdf((h_cut - 0.5 - m_val) / s_val), 1e-4)
        probs = []
        for b in bkts:
            if b['hi'] < h_cut:
                probs.append(0.0)
            else:
                lo_b = max(b['lo'], h_cut)
                raw_p = norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((lo_b - 0.5 - m_val) / s_val)
                probs.append(max(0.0, raw_p / trunc_denom))
        probs = np.array(probs)
        if probs.sum() > 0: probs /= probs.sum()
        else: probs = np.ones(len(bkts))/len(bkts)
        probs = np.clip(probs, 1e-4, 1 - 1e-4); probs /= probs.sum()
        
        hits.append(np.argmax(probs) == paid_idx)
        losses.append(-np.log(probs[paid_idx]))
    
    hr = np.mean(hits)
    ll = np.mean(losses)
    print(f"  {name:<32}: Hit Rate = {hr*100:5.2f}% | Log-Loss = {ll:.3f}")
    return hr, ll

feat_all = [
    'nwp_best', 'x_ai', 'x_ec', 'x_gf', 't11', 'h11', 'dpd11', 'dwp11',
    'w11', 'u11', 'v11', 'stall11', 'rise_08_11', 'rise_06_11',
    'w_surge', 'u_surge', 'is_ovc', 'l_ceil', 'sw_ec', 'cc_ai',
    'nwp_rise_11_14', 'nwp_remaining_rise', 'obs_diff_ai', 'obs_diff_ec',
    'prev_high', 'diff_prev_high', 'sin_doy', 'cos_doy'
]

model_preds = {
    'Baseline_v3_XGB': [],
    'NWP_Best_AI_EC': [],
    'Ridge_All_Features': [],
    'XGB_Enhanced_Feats': [],
    'Direct_Rise_Predictor': [],
    'Two_Regime_SeaBreeze_Model': [],
    'Hybrid_Ensemble': []
}
model_sigs = {k: [] for k in model_preds}
h_cuts_test = []

for w_idx in range(burn_weeks, len(unique_weeks)):
    cur_wk = unique_weeks[w_idx]
    tr = df_eval[df_eval['week'] < cur_wk]
    te = df_eval[df_eval['week'] == cur_wk]
    if len(te) == 0: continue
    
    # 0. Baseline V3 (old)
    f_old = ['nwp_best', 't11', 'h11', 'rise_06_11', 'rise_08_11', 'dpd11', 'u11', 'v11', 'is_ovc', 'l_ceil']
    m_base = XGBRegressor(n_estimators=50, max_depth=2, learning_rate=0.03, min_child_weight=8, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
    m_base.fit(tr[f_old], tr['day_high'] - tr['nwp_best'])
    p_base = te['nwp_best'].to_numpy() + 0.8 * m_base.predict(te[f_old])
    sig_base = max(float(np.std((tr['day_high'] - tr['nwp_best']) - m_base.predict(tr[f_old]))), 1.2)
    
    # 1. Direct NWP Best
    p_nwp = te['nwp_best'].to_numpy()
    sig_nwp = max(float(np.std(tr['day_high'] - tr['nwp_best'])), 1.5)
    
    # 2. Ridge All Features (predicts day_high directly)
    m_ridge = Ridge(alpha=25.0)
    m_ridge.fit(tr[feat_all], tr['day_high'])
    p_ridge = m_ridge.predict(te[feat_all])
    sig_ridge = max(float(np.std(tr['day_high'] - m_ridge.predict(tr[feat_all]))), 1.1)
    
    # 3. XGB Enhanced Features (predicts residual to nwp_best)
    m_xgb = XGBRegressor(n_estimators=45, max_depth=2, learning_rate=0.04, min_child_weight=6, reg_alpha=3.0, reg_lambda=6.0, subsample=0.85, random_state=42)
    tr_res = tr['day_high'] - tr['nwp_best']
    m_xgb.fit(tr[feat_all], tr_res)
    p_xgb = te['nwp_best'].to_numpy() + 0.85 * m_xgb.predict(te[feat_all])
    sig_xgb = max(float(np.std(tr_res - m_xgb.predict(tr[feat_all]))), 1.15)
    
    # 5. Direct Rise Predictor: Predicts remaining rise after 11 (day_high - h11 >= 0)
    tr_rise = np.maximum(tr['day_high'] - tr['h11'], 0.0)
    m_rise = Ridge(alpha=15.0)
    feat_rise = ['nwp_remaining_rise', 'nwp_rise_11_14', 'obs_diff_ai', 'w11', 'u11', 'w_surge', 'u_surge', 'dpd11', 'rise_08_11', 'stall11', 'is_ovc', 'l_ceil', 'sw_ec']
    m_rise.fit(tr[feat_rise], tr_rise)
    pred_rise = np.maximum(m_rise.predict(te[feat_rise]), 0.0)
    p_rise = te['h11'].to_numpy() + pred_rise
    sig_rise = max(float(np.std(tr_rise - m_rise.predict(tr[feat_rise]))), 1.1)
    
    # 6. Two-Regime Sea Breeze Onset Model:
    tr_is_early_sb = ((tr['w11'] >= 11.0) | (tr['u11'] >= 8.5) | (tr['stall11'] >= 1.0)).astype(float)
    te_is_early_sb = ((te['w11'] >= 11.0) | (te['u11'] >= 8.5) | (te['stall11'] >= 1.0)).astype(float)
    
    m_sb1 = Ridge(alpha=20.0)
    m_sb2 = Ridge(alpha=15.0)
    if tr_is_early_sb.sum() > 15 and (1 - tr_is_early_sb).sum() > 15:
        m_sb1.fit(tr.loc[tr_is_early_sb == 1, feat_all], tr.loc[tr_is_early_sb == 1, 'day_high'])
        m_sb2.fit(tr.loc[tr_is_early_sb == 0, feat_all], tr.loc[tr_is_early_sb == 0, 'day_high'])
        p_sb1 = m_sb1.predict(te[feat_all])
        p_sb2 = m_sb2.predict(te[feat_all])
        p_regime = te_is_early_sb.to_numpy() * p_sb1 + (1.0 - te_is_early_sb.to_numpy()) * p_sb2
    else:
        p_regime = p_ridge
    sig_regime = sig_ridge
    
    # 7. Hybrid Ensemble (blending Ridge direct + XGB residual + Rise Predictor)
    p_hybrid = 0.40 * p_ridge + 0.35 * p_xgb + 0.25 * p_rise
    sig_hybrid = 0.95 * min(sig_ridge, sig_xgb, sig_rise)
    
    for i in range(len(te)):
        h_cuts_test.append(te['h11'].iloc[i])
        model_preds['Baseline_v3_XGB'].append(p_base[i])
        model_sigs['Baseline_v3_XGB'].append(sig_base)
        
        model_preds['NWP_Best_AI_EC'].append(p_nwp[i])
        model_sigs['NWP_Best_AI_EC'].append(sig_nwp)
        
        model_preds['Ridge_All_Features'].append(p_ridge[i])
        model_sigs['Ridge_All_Features'].append(sig_ridge)
        
        model_preds['XGB_Enhanced_Feats'].append(p_xgb[i])
        model_sigs['XGB_Enhanced_Feats'].append(sig_xgb)
        
        model_preds['Direct_Rise_Predictor'].append(p_rise[i])
        model_sigs['Direct_Rise_Predictor'].append(sig_rise)
        
        model_preds['Two_Regime_SeaBreeze_Model'].append(p_regime[i])
        model_sigs['Two_Regime_SeaBreeze_Model'].append(sig_regime)
        
        model_preds['Hybrid_Ensemble'].append(p_hybrid[i])
        model_sigs['Hybrid_Ensemble'].append(sig_hybrid)

print("\n=== MODEL COMPARISON ON KSFO B1 (11:00 AM) ===")
for name in model_preds:
    evaluate_preds(model_preds[name], model_sigs[name], h_cuts_test, eval_bkts, burn_start, name)
