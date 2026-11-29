import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from xgboost import XGBRegressor, XGBClassifier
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

feats_b2 = {}
for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    sub14 = sub[sub['lhour'] <= 14.0]
    sub11 = sub[sub['lhour'] <= 11.0]
    if len(sub14) == 0: continue
    
    last14 = sub14.iloc[-1]
    t14 = last14['tmpf']; dwp14 = last14['dwpf']
    dpd14 = t14 - dwp14 if pd.notna(t14) and pd.notna(dwp14) else 0.0
    w14 = last14['wspd']; wd14 = last14['wdir']
    u14 = -w14 * np.sin(np.radians(wd14))
    v14 = -w14 * np.cos(np.radians(wd14))
    h14 = sub14['tmpf'].max()
    cool14 = h14 - t14 # drop from peak
    
    t11 = sub11.iloc[-1]['tmpf'] if len(sub11) > 0 else t14
    rise_11_14 = t14 - t11
    
    is_ovc = 1.0 if 'OVC' in str(last14.get('skyc1', '')) or 'VV' in str(last14.get('skyc1', '')) else 0.0
    ceil = last14['skyl1'] if pd.notna(last14['skyl1']) else 12000.0
    
    feats_b2[d] = {
        't14': t14, 'h14': h14, 'dwp14': dwp14, 'dpd14': dpd14,
        'w14': w14, 'u14': u14, 'v14': v14, 'cool14': cool14,
        'rise_11_14': rise_11_14, 'is_ovc14': is_ovc, 'ceil14': ceil,
        'l_ceil14': np.log10(max(ceil, 100))
    }

df_b2 = pd.DataFrame.from_dict(feats_b2, orient='index')
df = daily.join(df_b2).join(nwp).join(obsfeat[['prev_high']])
df['dt'] = pd.to_datetime(df.index)
df = df.sort_values('dt')

# NWP models
for s in ['ai', 'ec', 'gf']:
    if f'f_{s}' in df.columns:
        err = df['day_high'] - df[f'f_{s}']
        bias = err.shift(1).rolling(50, min_periods=7).mean().fillna(0.0)
        df[f'x_{s}'] = df[f'f_{s}'] + bias

df['ai_ec_mean'] = 0.65 * df['x_ai'] + 0.35 * df['x_ec']
df['nwp_consensus'] = 0.55 * df['x_ai'] + 0.30 * df['x_ec'] + 0.15 * df['x_gf']
df['err_t14_ai'] = df['t14'] - df['t14_ai']
df['err_t14_ec'] = df['t14'] - df['t14_ec']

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

print(f"KSFO B2 Evaluation: Total={len(df_eval)} days | Test={len(df_eval)-burn_start} days")

# Let's test multiple B2 models:
# In B2, the high is already in 51% of the time!
# If cooling > 1 F (temperature dropped), probability that high is in is > 90%!
f_b2 = [
    'nwp_consensus', 'x_ai', 'x_ec', 't14', 'h14', 'cool14',
    'rise_11_14', 'err_t14_ai', 'err_t14_ec',
    'w14', 'u14', 'v14', 'dpd14', 'is_ovc14', 'l_ceil14',
    'sin_doy', 'cos_doy'
]

# We will test:
# 1. Baseline B2 (H4_High_In with static p_in)
# 2. Dynamic P(High In) Classifier + Residual MOS
# 3. Dynamic P(High In) + Calibrated Ridge MOS
# 4. GBR High-In

test_rows_b2 = []
for w_idx in range(burn_weeks, len(unique_weeks)):
    cur_wk = unique_weeks[w_idx]
    tr = df_eval[df_eval['week'] < cur_wk]
    te = df_eval[df_eval['week'] == cur_wk]
    if len(te) == 0: continue
    
    # Dynamic P(high is already in): target = (day_high == h14)
    y_in_tr = (tr['day_high'] == tr['h14']).astype(int)
    clf_in = XGBClassifier(n_estimators=35, max_depth=2, learning_rate=0.04, min_child_weight=6, random_state=42)
    f_in = ['cool14', 'w14', 'u14', 'rise_11_14', 'dpd14', 'err_t14_ai']
    clf_in.fit(tr[f_in], y_in_tr)
    p_in_pred = clf_in.predict_proba(te[f_in])[:, 1]
    
    # Regression model for tail rise
    m_reg = XGBRegressor(n_estimators=40, max_depth=2, learning_rate=0.03, min_child_weight=6, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
    tr_res = tr['day_high'] - tr['nwp_consensus']
    m_reg.fit(tr[f_b2], tr_res)
    pred_xgb = te['nwp_consensus'].to_numpy() + 0.85 * m_reg.predict(te[f_b2])
    sig_xgb = max(float(np.std(tr_res - m_reg.predict(tr[f_b2]))), 1.0)
    
    # Static p_in baseline
    p_in_static = float(y_in_tr.mean())
    
    # Ridge model
    m_ridge = Ridge(alpha=15.0)
    m_ridge.fit(tr[f_b2], tr['day_high'])
    pred_ridge = m_ridge.predict(te[f_b2])
    sig_ridge = max(float(np.std(tr['day_high'] - m_ridge.predict(tr[f_b2]))), 0.95)
    
    for i, (_, row) in enumerate(te.iterrows()):
        test_rows_b2.append({
            'date': row.name,
            'h14': row['h14'],
            'day_high': row['day_high'],
            'p_in_dynamic': p_in_pred[i],
            'p_in_static': p_in_static,
            'pred_xgb': pred_xgb[i],
            'sig_xgb': sig_xgb,
            'pred_ridge': pred_ridge[i],
            'sig_ridge': sig_ridge
        })

df_test_b2 = pd.DataFrame(test_rows_b2)
print(f"Scoring {len(df_test_b2)} out-of-sample days at B2...")

def score_b2(df_res, p_in_col, pred_col, sig_col, name=""):
    hits, losses = [], []
    for i, r in df_res.iterrows():
        bkts, paid_idx = eval_bkts[burn_start + i]
        m_val = r[pred_col]
        s_val = r[sig_col]
        h_cut = r['h14']
        p_in = r[p_in_col]
        
        upper_denom = max(1.0 - norm.cdf((h_cut + 0.5 - m_val) / s_val), 1e-4)
        probs = []
        for b in bkts:
            if b['hi'] < h_cut:
                probs.append(0.0)
            elif b['lo'] <= h_cut <= b['hi']:
                tail_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((h_cut + 0.5 - m_val) / s_val))
                probs.append(p_in + (1.0 - p_in) * (tail_p / upper_denom))
            else:
                tail_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((b['lo'] - 0.5 - m_val) / s_val))
                probs.append((1.0 - p_in) * (tail_p / upper_denom))
                
        probs = np.array(probs)
        if probs.sum() > 0: probs /= probs.sum()
        else: probs = np.ones(len(bkts))/len(bkts)
        probs = np.clip(probs, 1e-4, 1 - 1e-4); probs /= probs.sum()
        
        hits.append(np.argmax(probs) == paid_idx)
        losses.append(-np.log(probs[paid_idx]))
        
    hr = np.mean(hits)
    ll = np.mean(losses)
    print(f"  {name:<36} | Hit: {hr*100:5.2f}% | Log-Loss: {ll:.3f}")
    return hr, ll

print("\n=== B2 RESULTS COMPARISON ===")
score_b2(df_test_b2, 'p_in_static', 'pred_xgb', 'sig_xgb', 'Baseline_B2_Static_P_In')
score_b2(df_test_b2, 'p_in_dynamic', 'pred_xgb', 'sig_xgb', 'Dynamic_P_In_XGB')
score_b2(df_test_b2, 'p_in_dynamic', 'pred_ridge', 'sig_ridge', 'Dynamic_P_In_Ridge')
