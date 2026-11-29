import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge, ElasticNet, HuberRegressor
from sklearn.ensemble import GradientBoostingRegressor
from xgboost import XGBRegressor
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

# Build comprehensive features for B1 (11:00 AM) and B2 (14:00 PM)
feats = {11: {}, 14: {}}

for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    
    sub11 = sub[sub['lhour'] <= 11.0]
    sub14 = sub[sub['lhour'] <= 14.0]
    sub10 = sub[sub['lhour'] <= 10.1]
    sub09 = sub[sub['lhour'] <= 9.1]
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    
    if len(sub11) > 0:
        l11 = sub11.iloc[-1]
        t11 = l11['tmpf']; dwp11 = l11['dwpf']
        dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
        w11 = l11['wspd']; wd11 = l11['wdir']
        u11 = -w11 * np.sin(np.radians(wd11))
        v11 = -w11 * np.cos(np.radians(wd11))
        h11 = sub11['tmpf'].max()
        stall11 = h11 - t11
        
        t10 = sub10.iloc[-1]['tmpf'] if len(sub10) > 0 else t11
        t09 = sub09.iloc[-1]['tmpf'] if len(sub09) > 0 else t11
        t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
        t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
        w08 = sub08.iloc[-1]['wspd'] if len(sub08) > 0 else w11
        u08 = -w08 * np.sin(np.radians(sub08.iloc[-1]['wdir'])) if len(sub08) > 0 else u11
        
        rise_10_11 = t11 - t10
        rise_09_11 = t11 - t09
        rise_08_11 = t11 - t08
        rise_06_11 = t11 - t06
        w_surge11 = w11 - w08
        u_surge11 = u11 - u08
        
        is_ovc11 = 1.0 if 'OVC' in str(l11.get('skyc1', '')) or 'VV' in str(l11.get('skyc1', '')) else 0.0
        is_clr11 = 1.0 if 'CLR' in str(l11.get('skyc1', '')) else 0.0
        ceil11 = l11['skyl1'] if pd.notna(l11['skyl1']) else 12000.0
        
        feats[11][d] = {
            't': t11, 'h': h11, 'dwp': dwp11, 'dpd': dpd11,
            'w': w11, 'wd': wd11, 'u': u11, 'v': v11, 'stall': stall11,
            'rise_10': rise_10_11, 'rise_09': rise_09_11,
            'rise_08': rise_08_11, 'rise_06': rise_06_11,
            'w_surge': w_surge11, 'u_surge': u_surge11,
            'is_ovc': is_ovc11, 'is_clr': is_clr11,
            'ceil': ceil11, 'l_ceil': np.log10(max(ceil11, 100))
        }

    if len(sub14) > 0:
        l14 = sub14.iloc[-1]
        t14 = l14['tmpf']; dwp14 = l14['dwpf']
        dpd14 = t14 - dwp14 if pd.notna(t14) and pd.notna(dwp14) else 0.0
        w14 = l14['wspd']; wd14 = l14['wdir']
        u14 = -w14 * np.sin(np.radians(wd14))
        v14 = -w14 * np.cos(np.radians(wd14))
        h14 = sub14['tmpf'].max()
        stall14 = h14 - t14
        
        t11_val = feats[11][d]['t'] if d in feats[11] else t14
        rise_11_14 = t14 - t11_val
        
        is_ovc14 = 1.0 if 'OVC' in str(l14.get('skyc1', '')) or 'VV' in str(l14.get('skyc1', '')) else 0.0
        ceil14 = l14['skyl1'] if pd.notna(l14['skyl1']) else 12000.0
        
        feats[14][d] = {
            't': t14, 'h': h14, 'dwp': dwp14, 'dpd': dpd14,
            'w': w14, 'wd': wd14, 'u': u14, 'v': v14, 'stall': stall14,
            'rise_11_14': rise_11_14, 'is_ovc': is_ovc14,
            'ceil': ceil14, 'l_ceil': np.log10(max(ceil14, 100))
        }

# Process NWP features
df_base = daily.join(nwp).join(obsfeat[['prev_high']]).sort_index()
m_cols = []
for s in ['ai', 'ec', 'gf', 'ic']:
    if f'f_{s}' in df_base.columns:
        err = df_base['day_high'] - df_base[f'f_{s}']
        bias = err.shift(1).rolling(50, min_periods=7).mean().fillna(0.0)
        df_base[f'x_{s}'] = df_base[f'f_{s}'] + bias
        m_cols.append(f'x_{s}')

# Weighted consensus (giving AI and EC the bulk of the weight)
df_base['nwp_consensus'] = 0.55 * df_base['x_ai'] + 0.30 * df_base['x_ec'] + 0.15 * df_base['x_gf']
df_base['nwp_ai_ec'] = 0.65 * df_base['x_ai'] + 0.35 * df_base['x_ec']
df_base['nwp_std'] = np.maximum(df_base[['x_ai', 'x_ec', 'x_gf']].std(axis=1), 0.3)
df_base['nwp_spread'] = df_base[['x_ai', 'x_ec', 'x_gf']].max(axis=1) - df_base[['x_ai', 'x_ec', 'x_gf']].min(axis=1)

df_base['dt'] = pd.to_datetime(df_base.index)
df_base['doy'] = df_base['dt'].dt.day_of_year
df_base['sin_doy'] = np.sin(2 * np.pi * df_base['doy'] / 365.25)
df_base['cos_doy'] = np.cos(2 * np.pi * df_base['doy'] / 365.25)

common_dates = sorted(set(df_base.index) & set(ev.index))
df_wf = df_base.loc[common_dates].copy()
df_wf['week'] = df_wf['dt'].dt.to_period('W-SUN').astype(str)
unique_weeks = sorted(df_wf['week'].unique())
burn_weeks = 6
burn_start = len(df_wf[df_wf['week'] < unique_weeks[burn_weeks]])

eval_bkts = []
for d in common_dates:
    e_row = ev.loc[d]
    bkts = json.loads(e_row['buckets_json'])
    paid_lab = e_row['paid_bucket']
    paid_idx = [j for j, b in enumerate(bkts) if b['label'] == paid_lab][0]
    eval_bkts.append((bkts, paid_idx))

print(f"Total dates: {len(common_dates)} | Burn-in: {burn_start} | Out-of-sample Test: {len(common_dates)-burn_start}")

# Test multiple feature sets and model configurations for B1
df_pt11 = df_wf.join(pd.DataFrame.from_dict(feats[11], orient='index')).ffill().bfill()
df_pt11['err_t11_ai'] = df_pt11['t'] - df_pt11['t11_ai']
df_pt11['err_t11_ec'] = df_pt11['t'] - df_pt11['t11_ec']
df_pt11['nwp_remaining_rise'] = df_pt11['f_ai'] - df_pt11['t11_ai']
df_pt11['nwp_rise_11_14'] = df_pt11['t14_ai'] - df_pt11['t11_ai']
df_pt11['diff_prev_high'] = df_pt11['t'] - df_pt11['prev_high']

# Candidate Models for B1:
candidate_configs = [
    {
        'name': 'Ridge_Kinematic_Consensus',
        'type': 'ridge', 'alpha': 20.0,
        'feats': ['nwp_consensus', 'x_ai', 'x_ec', 'x_gf', 't', 'h', 'err_t11_ai', 'err_t11_ec', 'u', 'v', 'w', 'stall', 'rise_08', 'dpd', 'is_ovc', 'l_ceil', 'prev_high', 'sin_doy', 'cos_doy']
    },
    {
        'name': 'XGB_Residual_Shrink0.85',
        'type': 'xgb_res', 'shrink': 0.85, 'lr': 0.03, 'md': 2, 'mcw': 6,
        'base_col': 'nwp_consensus',
        'feats': ['nwp_consensus', 'nwp_std', 't', 'h', 'err_t11_ai', 'err_t11_ec', 'u', 'v', 'w', 'u_surge', 'w_surge', 'stall', 'rise_06', 'rise_08', 'dpd', 'is_ovc', 'l_ceil', 'sin_doy', 'cos_doy']
    },
    {
        'name': 'XGB_Direct_DayHigh',
        'type': 'xgb_direct', 'lr': 0.03, 'md': 2, 'mcw': 6,
        'feats': ['nwp_consensus', 'x_ai', 'x_ec', 't', 'h', 'err_t11_ai', 'u', 'v', 'w', 'stall', 'rise_08', 'dpd', 'l_ceil', 'sin_doy', 'cos_doy']
    },
    {
        'name': 'Huber_Robust_Regressor',
        'type': 'huber', 'alpha': 15.0,
        'feats': ['nwp_consensus', 'x_ai', 'x_ec', 't', 'h', 'err_t11_ai', 'err_t11_ec', 'u', 'v', 'w', 'stall', 'rise_08', 'dpd', 'is_ovc', 'l_ceil', 'sin_doy', 'cos_doy']
    },
    {
        'name': 'SeaBreeze_Gated_Ensemble',
        'type': 'gated_sb',
        'feats': ['nwp_consensus', 'x_ai', 'x_ec', 't', 'h', 'err_t11_ai', 'u', 'v', 'w', 'stall', 'rise_08', 'dpd', 'l_ceil', 'sin_doy', 'cos_doy']
    }
]

print("\n--- Evaluating Candidate Configurations on KSFO B1 ---")
for cfg in candidate_configs:
    preds, sigs = [], []
    for w_idx in range(burn_weeks, len(unique_weeks)):
        cur_wk = unique_weeks[w_idx]
        tr = df_pt11[df_pt11['week'] < cur_wk]
        te = df_pt11[df_pt11['week'] == cur_wk]
        if len(te) == 0: continue
        
        f_cols = cfg['feats']
        if cfg['type'] == 'ridge':
            m = Ridge(alpha=cfg['alpha'])
            m.fit(tr[f_cols], tr['day_high'])
            p = m.predict(te[f_cols])
            s = max(float(np.std(tr['day_high'] - m.predict(tr[f_cols]))), 1.05)
        elif cfg['type'] == 'xgb_res':
            b_col = cfg['base_col']
            m = XGBRegressor(n_estimators=45, max_depth=cfg['md'], learning_rate=cfg['lr'], min_child_weight=cfg['mcw'], reg_alpha=2.0, reg_lambda=5.0, subsample=0.9, random_state=42)
            tr_res = tr['day_high'] - tr[b_col]
            m.fit(tr[f_cols], tr_res)
            p = te[b_col].to_numpy() + cfg['shrink'] * m.predict(te[f_cols])
            s = max(float(np.std(tr_res - m.predict(tr[f_cols]))), 1.08)
        elif cfg['type'] == 'xgb_direct':
            m = XGBRegressor(n_estimators=45, max_depth=cfg['md'], learning_rate=cfg['lr'], min_child_weight=cfg['mcw'], reg_alpha=2.0, reg_lambda=5.0, subsample=0.9, random_state=42)
            m.fit(tr[f_cols], tr['day_high'])
            p = m.predict(te[f_cols])
            s = max(float(np.std(tr['day_high'] - m.predict(tr[f_cols]))), 1.10)
        elif cfg['type'] == 'huber':
            m = HuberRegressor(alpha=cfg['alpha'], max_iter=500)
            m.fit(tr[f_cols], tr['day_high'])
            p = m.predict(te[f_cols])
            s = max(float(np.std(tr['day_high'] - m.predict(tr[f_cols]))), 1.05)
        elif cfg['type'] == 'gated_sb':
            # Early sea breeze: w >= 11 or u >= 9 or stall >= 1
            sb_tr = ((tr['w'] >= 11.0) | (tr['u'] >= 8.5) | (tr['stall'] >= 1.0))
            sb_te = ((te['w'] >= 11.0) | (te['u'] >= 8.5) | (te['stall'] >= 1.0))
            m1 = Ridge(alpha=15.0)
            m2 = Ridge(alpha=15.0)
            if sb_tr.sum() >= 10 and (~sb_tr).sum() >= 10:
                m1.fit(tr.loc[sb_tr, f_cols], tr.loc[sb_tr, 'day_high'])
                m2.fit(tr.loc[~sb_tr, f_cols], tr.loc[~sb_tr, 'day_high'])
                p1 = m1.predict(te[f_cols])
                p2 = m2.predict(te[f_cols])
                p = np.where(sb_te, p1, p2)
            else:
                m_all = Ridge(alpha=15.0)
                m_all.fit(tr[f_cols], tr['day_high'])
                p = m_all.predict(te[f_cols])
            s = 1.05
            
        for val in p:
            preds.append(val)
            sigs.append(s)
            
    # Score
    hits, losses = [], []
    n_t = len(preds)
    for i in range(n_t):
        bkts, paid_idx = eval_bkts[burn_start + i]
        m_val = preds[i]
        s_val = sigs[i]
        d_str = common_dates[burn_start + i]
        h_cut = feats[11][d_str]['h']
        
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
        
    hr = np.mean(hits)
    ll = np.mean(losses)
    # Also calculate MAE and RMSE
    actuals = [df_pt11.loc[common_dates[burn_start + i], 'day_high'] for i in range(n_t)]
    mae = np.mean(np.abs(np.array(preds) - np.array(actuals)))
    rmse = np.sqrt(np.mean((np.array(preds) - np.array(actuals))**2))
    print(f"  {cfg['name']:<28} | Hit: {hr*100:5.2f}% | Log-Loss: {ll:.3f} | MAE: {mae:.2f} F | RMSE: {rmse:.2f} F")
