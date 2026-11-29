import json
import numpy as np
import pandas as pd
from scipy.stats import norm
from xgboost import XGBRegressor
from sklearn.linear_model import Ridge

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

feats = {}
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
    t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
    t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
    rise_08_11 = t11 - t08
    rise_06_11 = t11 - t06
    is_ovc = 1.0 if 'OVC' in str(last11.get('skyc1', '')) or 'VV' in str(last11.get('skyc1', '')) else 0.0
    ceil = last11['skyl1'] if pd.notna(last11['skyl1']) else 12000.0
    
    feats[d] = {
        't11': t11, 'h11': h11, 'dwp11': dwp11, 'dpd11': dpd11,
        'w11': w11, 'u11': u11, 'v11': v11,
        'rise_08_11': rise_08_11, 'rise_06_11': rise_06_11,
        'is_ovc': is_ovc, 'ceil': ceil, 'l_ceil': np.log10(max(ceil, 100))
    }

df_f = pd.DataFrame.from_dict(feats, orient='index')
df = daily.join(df_f).join(nwp)
df['dt'] = pd.to_datetime(df.index)
df = df.sort_values('dt')

# Debias NWP models individually
m_cols = []
for s_name in ['ec', 'ai', 'gf', 'ic', 'mf']:
    f_col = f"f_{s_name}"
    if f_col in df.columns:
        err = df['day_high'] - df[f_col]
        bias = err.shift(1).rolling(60, min_periods=10).mean().fillna(0.0)
        df[f"x_{s_name}"] = df[f_col] + bias
        m_cols.append(f"x_{s_name}")

df['nwp_mean'] = df[m_cols].mean(axis=1)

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

f_tree = ['nwp_mean', 't11', 'h11', 'rise_06_11', 'rise_08_11', 'dpd11', 'u11', 'v11', 'is_ovc', 'l_ceil']

v3_preds, v3_sigs = [], []
test_records = []

for w_idx in range(burn_weeks, len(unique_weeks)):
    cur_wk = unique_weeks[w_idx]
    tr = df_eval[df_eval['week'] < cur_wk]
    te = df_eval[df_eval['week'] == cur_wk]
    if len(te) == 0: continue
    
    m_v3 = XGBRegressor(n_estimators=50, max_depth=2, learning_rate=0.03, min_child_weight=8, reg_alpha=2.0, reg_lambda=5.0, random_state=42)
    tr_res = tr['day_high'] - tr['nwp_mean']
    m_v3.fit(tr[f_tree], tr_res)
    pred_res = m_v3.predict(te[f_tree])
    p_v3 = te['nwp_mean'].to_numpy() + 0.8 * pred_res
    sig_v3 = max(float(np.std(tr_res - m_v3.predict(tr[f_tree]))), 1.2)
    
    for idx_in_te, (_, row) in enumerate(te.iterrows()):
        test_records.append({
            'date': row.name,
            'day_high': row['day_high'],
            'pred_mu': p_v3[idx_in_te],
            'pred_sig': sig_v3,
            'h11': row['h11'],
            't11': row['t11'],
            'rise_after_11': row['day_high'] - row['h11'],
            'w11': row['w11'],
            'u11': row['u11'],
            'dpd11': row['dpd11'],
            'is_ovc': row['is_ovc'],
            'ceil': row['ceil'],
            'x_ai': row.get('x_ai', np.nan),
            'x_ec': row.get('x_ec', np.nan)
        })

df_test = pd.DataFrame(test_records)
print(f"Total test days evaluated: {len(df_test)}")

# Score V3
hits = []
losses = []
pred_idx_list = []
paid_idx_list = []
err_mu_list = []
bracket_err_list = []

for i, row in df_test.iterrows():
    bkts, paid_idx = eval_bkts[burn_start + i]
    m_val = row['pred_mu']
    s_val = row['pred_sig']
    h_cut = row['h11']
    
    # Case 4 truncation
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
    
    pred_idx = np.argmax(probs)
    hits.append(pred_idx == paid_idx)
    losses.append(-np.log(probs[paid_idx]))
    pred_idx_list.append(pred_idx)
    paid_idx_list.append(paid_idx)
    err_mu_list.append(row['day_high'] - m_val)
    bracket_err_list.append(pred_idx - paid_idx)

df_test['hit'] = hits
df_test['loss'] = losses
df_test['pred_idx'] = pred_idx_list
df_test['paid_idx'] = paid_idx_list
df_test['mu_err'] = err_mu_list
df_test['bkt_err'] = bracket_err_list

print(f"\nV3 Overall Hit Rate: {df_test['hit'].mean()*100:.2f}% | Mean Log-Loss: {df_test['loss'].mean():.3f}")
print("\nBracket Error Distribution (pred_bracket - paid_bracket):")
print(df_test['bkt_err'].value_counts().sort_index())

print("\nError Breakdown:")
print(f"  Exact Hit (0 brackets off): {(df_test['bkt_err'] == 0).sum()} ({(df_test['bkt_err'] == 0).mean()*100:.1f}%)")
print(f"  Underpredicted by 1 bracket (-1): {(df_test['bkt_err'] == -1).sum()} ({(df_test['bkt_err'] == -1).mean()*100:.1f}%)")
print(f"  Overpredicted by 1 bracket (+1): {(df_test['bkt_err'] == 1).sum()} ({(df_test['bkt_err'] == 1).mean()*100:.1f}%)")
print(f"  Missed by 2 brackets: {df_test['bkt_err'].isin([-2, 2]).sum()} ({df_test['bkt_err'].isin([-2, 2]).mean()*100:.1f}%)")
print(f"  Missed by >= 3 brackets: {(df_test['bkt_err'].abs() >= 3).sum()} ({(df_test['bkt_err'].abs() >= 3).mean()*100:.1f}%)")

print("\nTop 15 Worst Misses (sorted by loss):")
worst = df_test.sort_values('loss', ascending=False).head(15)
for _, r in worst.iterrows():
    print(f"  Date: {r['date']} | High: {r['day_high']:.1f} | Pred Mu: {r['pred_mu']:.1f} (err: {r['mu_err']:+.1f}) | Bkt Err: {r['bkt_err']:+d} | H11: {r['h11']:.1f} | Rise11: {r['rise_after_11']:.1f} | W11: {r['w11']:.1f} | OVC: {r['is_ovc']} | Loss: {r['loss']:.2f}")

print("\nAnalysis of Misses where Underpredicted (pred < actual):")
under = df_test[df_test['bkt_err'] < 0]
print(f"  N = {len(under)} days. Mean actual high = {under['day_high'].mean():.1f} | Mean pred = {under['pred_mu'].mean():.1f} | Mean rise after 11 = {under['rise_after_11'].mean():.1f}")
print(f"  Mean wind speed: {under['w11'].mean():.1f} kts | Mean u11: {under['u11'].mean():.1f}")

print("\nAnalysis of Misses where Overpredicted (pred > actual):")
over = df_test[df_test['bkt_err'] > 0]
print(f"  N = {len(over)} days. Mean actual high = {over['day_high'].mean():.1f} | Mean pred = {over['pred_mu'].mean():.1f} | Mean rise after 11 = {over['rise_after_11'].mean():.1f}")
print(f"  Mean wind speed: {over['w11'].mean():.1f} kts | Mean u11: {over['u11'].mean():.1f}")
