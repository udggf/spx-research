#!/usr/bin/env python3
"""
Comprehensive Replay & Backtest Engine for San Francisco (KSFO):
Evaluates baseline and upgraded enhanced models across B1 (11h), B2 (14h), H4 (16h)
Walk-Forward Out-of-Sample Protocol on Polymarket Event Days (May - November 2026)
Zero Lookahead Bias
"""

import os
import sys
import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor, XGBClassifier
from sklearn.ensemble import GradientBoostingRegressor

BASE_DIR = "/home/gem/gem/cities/candidate_track/KSFO"
OUT_DIR = "/home/gem/gem/cities/candidate_track"

print("=" * 95)
print("KSFO BACKTEST REPLAY ENGINE: MULTI-VARIANT EVALUATION ACROSS B1 (11h), B2 (14h), H4 (16h)")
print("=" * 95)

# 1. Load Data
rep = pd.read_parquet(f"{BASE_DIR}/reports.parquet")
daily = pd.read_parquet(f"{BASE_DIR}/daily.parquet").set_index('date')
ev = pd.read_parquet(f"{BASE_DIR}/events.parquet").drop_duplicates('target_date').set_index('target_date')
nwp = pd.read_parquet(f"{BASE_DIR}/nwp_daily.parquet")
obsfeat = pd.read_parquet(f"{BASE_DIR}/obsfeat.parquet").set_index('date')

rep['dt'] = pd.to_datetime(rep['local'])
rep['ldate'] = rep['dt'].dt.strftime('%Y-%m-%d')
rep['lhour'] = rep['dt'].dt.hour + rep['dt'].dt.minute / 60.0
rep['tmpf'] = pd.to_numeric(rep['tmpf'], errors='coerce')
rep['dwpf'] = pd.to_numeric(rep['dwpf'], errors='coerce')
rep['wspd'] = pd.to_numeric(rep['sknt'], errors='coerce').fillna(0)
rep['wdir'] = pd.to_numeric(rep['drct'], errors='coerce').fillna(0)
rep['skyl1'] = pd.to_numeric(rep['skyl1'], errors='coerce')

feats_by_point = {11: {}, 14: {}, 16: {}}

for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    
    sub11 = sub[sub['lhour'] <= 11.0]
    sub14 = sub[sub['lhour'] <= 14.0]
    sub16 = sub[sub['lhour'] <= 16.0]
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    
    if len(sub11) > 0:
        l11 = sub11.iloc[-1]
        t11 = l11['tmpf']; dwp11 = l11['dwpf']
        dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
        w11 = l11['wspd']; wd11 = l11['wdir']
        h11 = sub11['tmpf'].max()
        stall11 = h11 - t11
        t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
        t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
        w08 = sub08.iloc[-1]['wspd'] if len(sub08) > 0 else w11
        u08 = -w08 * np.sin(np.radians(sub08.iloc[-1]['wdir'])) if len(sub08) > 0 else 0.0
        rise_08_11 = t11 - t08; rise_06_11 = t11 - t06
        w_surge11 = w11 - w08
        u11 = -w11 * np.sin(np.radians(wd11))
        v11 = -w11 * np.cos(np.radians(wd11))
        u_surge11 = u11 - u08
        is_ovc11 = 1.0 if 'OVC' in str(l11.get('skyc1', '')) or 'VV' in str(l11.get('skyc1', '')) else 0.0
        ceil11 = l11['skyl1'] if pd.notna(l11['skyl1']) else 12000.0
        feats_by_point[11][d] = {
            't': t11, 'h': h11, 'dwp': dwp11, 'dpd': dpd11,
            'w': w11, 'wd': wd11, 'u': u11, 'v': v11, 'stall': stall11,
            'rise_08': rise_08_11, 'rise_06': rise_06_11,
            'w_surge': w_surge11, 'u_surge': u_surge11,
            'is_ovc': is_ovc11, 'ceil': ceil11, 'l_ceil': np.log10(max(ceil11, 100))
        }

    if len(sub14) > 0:
        l14 = sub14.iloc[-1]
        t14 = l14['tmpf']; dwp14 = l14['dwpf']
        dpd14 = t14 - dwp14 if pd.notna(t14) and pd.notna(dwp14) else 0.0
        w14 = l14['wspd']; wd14 = l14['wdir']
        h14 = sub14['tmpf'].max()
        cool14 = h14 - t14
        rise_11_14 = t14 - t11 if len(sub11) > 0 else 0.0
        u14 = -w14 * np.sin(np.radians(wd14))
        v14 = -w14 * np.cos(np.radians(wd14))
        is_ovc14 = 1.0 if 'OVC' in str(l14.get('skyc1', '')) or 'VV' in str(l14.get('skyc1', '')) else 0.0
        ceil14 = l14['skyl1'] if pd.notna(l14['skyl1']) else 12000.0
        feats_by_point[14][d] = {
            't': t14, 'h': h14, 'dwp': dwp14, 'dpd': dpd14,
            'w': w14, 'wd': wd14, 'u': u14, 'v': v14,
            'cool': cool14, 'rise_11_14': rise_11_14, 'is_ovc': is_ovc14,
            'ceil': ceil14, 'l_ceil': np.log10(max(ceil14, 100))
        }

    if len(sub16) > 0:
        l16 = sub16.iloc[-1]
        t16 = l16['tmpf']; dwp16 = l16['dwpf']
        dpd16 = t16 - dwp16 if pd.notna(t16) and pd.notna(dwp16) else 0.0
        w16 = l16['wspd']; wd16 = l16['wdir']
        h16 = sub16['tmpf'].max()
        cool16 = h16 - t16
        rise_14_16 = t16 - t14 if len(sub14) > 0 else 0.0
        feats_by_point[16][d] = {
            't': t16, 'h': h16, 'dpd': dpd16, 'w': w16, 'wd': wd16,
            'u': -w16 * np.sin(np.radians(wd16)), 'v': -w16 * np.cos(np.radians(wd16)),
            'cool': cool16, 'rise_14_16': rise_14_16
        }

# Process NWP rolling bias correction
df_base = daily.join(nwp).join(obsfeat[['prev_high']]).sort_index()
m_cols = []
for s in ['ec', 'ai', 'gf', 'ic', 'mf']:
    if f'f_{s}' in df_base.columns:
        err = df_base['day_high'] - df_base[f'f_{s}']
        bias = err.shift(1).rolling(50, min_periods=7).mean().fillna(0.0)
        df_base[f'x_{s}'] = df_base[f'f_{s}'] + bias
        m_cols.append(f'x_{s}')

df_base['nwp_mean'] = df_base[m_cols].mean(axis=1)
df_base['ai_ec_mean'] = 0.65 * df_base['x_ai'] + 0.35 * df_base['x_ec']
df_base['nwp_consensus'] = 0.55 * df_base['x_ai'] + 0.30 * df_base['x_ec'] + 0.15 * df_base['x_gf']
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

eval_rows = []
for d in common_dates:
    e_row = ev.loc[d]
    bkts = json.loads(e_row['buckets_json'])
    paid_lab = e_row['paid_bucket']
    paid_idx = [j for j, b in enumerate(bkts) if b['label'] == paid_lab][0]
    eval_rows.append({
        'date': d, 'day_high': df_wf.loc[d, 'day_high'],
        'bkts': bkts, 'paid_idx': paid_idx, 'paid_lab': paid_lab
    })

n_test = len(eval_rows) - burn_start
all_results = []

for pt, pt_name in [(11, 'B1 (11:00 AM)'), (14, 'B2 (14:00 PM)'), (16, 'H4 (16:00 PM)')]:
    print(f"\n--- Running Walk-Forward Replay for Point: {pt_name} ---")
    df_pt = df_wf.join(pd.DataFrame.from_dict(feats_by_point[pt], orient='index')).ffill().bfill()
    
    preds_dict = {
        'Baseline_Case4': [],
        'Baseline_H4_In': [],
        'Enhanced_Optimized': []
    }
    sigs_dict = {k: [] for k in preds_dict}
    p_in_dict = {'Baseline_H4_In': [], 'Enhanced_Optimized': []}
    
    if pt == 11:
        df_pt['err_t11_ai'] = df_pt['t'] - df_pt['t11_ai']
        df_pt['err_t11_ec'] = df_pt['t'] - df_pt['t11_ec']
        df_pt['nwp_remaining_rise'] = np.maximum(df_pt['x_ai'] - df_pt['h'], 0.0)
        df_pt['nwp_rise_11_14'] = df_pt['t14_ai'] - df_pt['t11_ai']
        
        f_b1 = [
            'ai_ec_mean', 'x_ai', 'x_ec', 'x_gf', 't', 'h', 'stall',
            'err_t11_ai', 'err_t11_ec', 'nwp_remaining_rise', 'nwp_rise_11_14',
            'w', 'u', 'v', 'w_surge', 'u_surge', 'dpd',
            'rise_08', 'rise_06', 'is_ovc', 'l_ceil', 'sw_ec', 'cc_ec',
            'prev_high', 'sin_doy', 'cos_doy'
        ]
        
        for w_idx in range(burn_weeks, len(unique_weeks)):
            cur_wk = unique_weeks[w_idx]
            tr = df_pt[df_pt['week'] < cur_wk]
            te = df_pt[df_pt['week'] == cur_wk]
            if len(te) == 0: continue
            
            # Baseline V3
            f_old = ['nwp_mean', 't', 'h', 'rise_06', 'rise_08', 'dpd', 'u', 'v', 'is_ovc', 'l_ceil']
            m_v2 = XGBRegressor(n_estimators=50, max_depth=2, learning_rate=0.03, min_child_weight=8, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
            m_v2.fit(tr[f_old], tr['day_high'] - tr['nwp_mean'])
            p_base = te['nwp_mean'].to_numpy() + 0.8 * m_v2.predict(te[f_old])
            s_base = max(float(np.std((tr['day_high'] - tr['nwp_mean']) - m_v2.predict(tr[f_old]))), 1.2)
            p_in_hist = float((tr['h'] == tr['day_high']).mean())
            
            # Enhanced GBR + Ridge
            tr_rise = np.maximum(tr['day_high'] - tr['h'], 0.0)
            m_gbr = GradientBoostingRegressor(n_estimators=45, max_depth=2, learning_rate=0.035, min_samples_leaf=6, random_state=42)
            m_gbr.fit(tr[f_b1], np.log(tr_rise + 0.5))
            pred_rise = np.maximum(np.exp(m_gbr.predict(te[f_b1])) - 0.5, 0.0)
            p_gbr = te['h'].to_numpy() + pred_rise
            
            m_rdg = Ridge(alpha=25.0)
            m_rdg.fit(tr[f_b1], tr['day_high'])
            p_rdg = m_rdg.predict(te[f_b1])
            p_enh = 0.80 * p_gbr + 0.20 * p_rdg
            s_enh = 1.05
            
            for i in range(len(te)):
                preds_dict['Baseline_Case4'].append(p_base[i])
                sigs_dict['Baseline_Case4'].append(s_base)
                preds_dict['Baseline_H4_In'].append(p_base[i])
                sigs_dict['Baseline_H4_In'].append(s_base)
                p_in_dict['Baseline_H4_In'].append(p_in_hist)
                
                preds_dict['Enhanced_Optimized'].append(p_enh[i])
                sigs_dict['Enhanced_Optimized'].append(s_enh)
                p_in_dict['Enhanced_Optimized'].append(0.0) # B1 uses case 4 truncation
                
    elif pt == 14:
        df_pt['err_t14_ai'] = df_pt['t'] - df_pt['t14_ai']
        df_pt['err_t14_ec'] = df_pt['t'] - df_pt['t14_ec']
        f_b2 = [
            'nwp_consensus', 'x_ai', 'x_ec', 't', 'h', 'cool',
            'rise_11_14', 'err_t14_ai', 'err_t14_ec',
            'w', 'u', 'v', 'dpd', 'is_ovc', 'l_ceil',
            'sin_doy', 'cos_doy'
        ]
        
        for w_idx in range(burn_weeks, len(unique_weeks)):
            cur_wk = unique_weeks[w_idx]
            tr = df_pt[df_pt['week'] < cur_wk]
            te = df_pt[df_pt['week'] == cur_wk]
            if len(te) == 0: continue
            
            f_old = ['nwp_mean', 't', 'h', 'dpd', 'u', 'v', 'cool', 'rise_11_14']
            m_v2 = XGBRegressor(n_estimators=50, max_depth=2, learning_rate=0.03, min_child_weight=8, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
            m_v2.fit(tr[f_old], tr['day_high'] - tr['nwp_mean'])
            p_base = te['nwp_mean'].to_numpy() + 0.8 * m_v2.predict(te[f_old])
            s_base = max(float(np.std((tr['day_high'] - tr['nwp_mean']) - m_v2.predict(tr[f_old]))), 1.2)
            p_in_hist = float((tr['h'] == tr['day_high']).mean())
            
            # Dynamic Sea Breeze Classifier for P(High In)
            y_in_tr = (tr['day_high'] == tr['h']).astype(int)
            clf_in = XGBClassifier(n_estimators=35, max_depth=2, learning_rate=0.04, min_child_weight=6, random_state=42)
            f_in = ['cool', 'w', 'u', 'rise_11_14', 'dpd', 'err_t14_ai']
            clf_in.fit(tr[f_in], y_in_tr)
            p_in_dyn = clf_in.predict_proba(te[f_in])[:, 1]
            
            m_ridge = Ridge(alpha=15.0)
            m_ridge.fit(tr[f_b2], tr['day_high'])
            p_enh = m_ridge.predict(te[f_b2])
            s_enh = 0.95
            
            for i in range(len(te)):
                preds_dict['Baseline_Case4'].append(p_base[i])
                sigs_dict['Baseline_Case4'].append(s_base)
                preds_dict['Baseline_H4_In'].append(p_base[i])
                sigs_dict['Baseline_H4_In'].append(s_base)
                p_in_dict['Baseline_H4_In'].append(p_in_hist)
                
                preds_dict['Enhanced_Optimized'].append(p_enh[i])
                sigs_dict['Enhanced_Optimized'].append(s_enh)
                p_in_dict['Enhanced_Optimized'].append(p_in_dyn[i])
                
    else: # H4 (16:00 PM)
        for w_idx in range(burn_weeks, len(unique_weeks)):
            cur_wk = unique_weeks[w_idx]
            tr = df_pt[df_pt['week'] < cur_wk]
            te = df_pt[df_pt['week'] == cur_wk]
            if len(te) == 0: continue
            
            f_old = ['nwp_mean', 't', 'h', 'dpd', 'u', 'v', 'cool', 'rise_14_16']
            m_v2 = XGBRegressor(n_estimators=50, max_depth=2, learning_rate=0.03, min_child_weight=8, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
            m_v2.fit(tr[f_old], tr['day_high'] - tr['nwp_mean'])
            p_base = te['nwp_mean'].to_numpy() + 0.8 * m_v2.predict(te[f_old])
            s_base = 1.0
            p_in_hist = float((tr['h'] == tr['day_high']).mean())
            
            y_in_tr = (tr['day_high'] == tr['h']).astype(int)
            clf_in = XGBClassifier(n_estimators=25, max_depth=2, learning_rate=0.05, random_state=42)
            f_in = ['cool', 'w', 'u', 'rise_14_16']
            clf_in.fit(tr[f_in], y_in_tr)
            p_in_dyn = clf_in.predict_proba(te[f_in])[:, 1]
            
            for i in range(len(te)):
                preds_dict['Baseline_Case4'].append(p_base[i])
                sigs_dict['Baseline_Case4'].append(s_base)
                preds_dict['Baseline_H4_In'].append(p_base[i])
                sigs_dict['Baseline_H4_In'].append(s_base)
                p_in_dict['Baseline_H4_In'].append(p_in_hist)
                
                preds_dict['Enhanced_Optimized'].append(te['h'].iloc[i])
                sigs_dict['Enhanced_Optimized'].append(0.8)
                p_in_dict['Enhanced_Optimized'].append(p_in_dyn[i])

    # Score models
    for v_name in preds_dict:
        hits, losses = [], []
        for i in range(n_test):
            erow = eval_rows[burn_start + i]
            bkts = erow['bkts']
            paid_idx = erow['paid_idx']
            m_val = preds_dict[v_name][i]
            s_val = sigs_dict[v_name][i]
            d_str = erow['date']
            h_cut = feats_by_point[pt][d_str]['h']
            
            if v_name in ['Baseline_H4_In', 'Enhanced_Optimized'] and pt in [14, 16]:
                p_in = p_in_dict[v_name][i]
                probs = []
                upper_denom = max(1.0 - norm.cdf((h_cut + 0.5 - m_val) / s_val), 1e-4)
                for b in bkts:
                    if b['hi'] < h_cut:
                        probs.append(0.0)
                    elif b['lo'] <= h_cut <= b['hi']:
                        tail_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((h_cut + 0.5 - m_val) / s_val))
                        probs.append(p_in + (1.0 - p_in) * (tail_p / upper_denom))
                    else:
                        tail_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((b['lo'] - 0.5 - m_val) / s_val))
                        probs.append((1.0 - p_in) * (tail_p / upper_denom))
            else: # Case 4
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
            
        hr = float(np.mean(hits))
        ll = float(np.mean(losses))
        all_results.append({
            'point': pt_name, 'variant': v_name, 'n_test': n_test,
            'hit_rate': hr, 'log_loss': ll
        })
        print(f"  {v_name:<24} | Hit: {hr*100:5.1f}% | Log-Loss: {ll:.3f}")

df_all_res = pd.DataFrame(all_results)
df_all_res.to_csv(f"{OUT_DIR}/ksfo_replay_all_variants.csv", index=False)
print(f"\nAll results saved to {OUT_DIR}/ksfo_replay_all_variants.csv")
