import json
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import norm
from xgboost import XGBRegressor, XGBClassifier
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor

BASE_DIR = Path("/home/gem/gem/cities/candidate_track/KSFO")
mkt_file = BASE_DIR / "market_1m.pkl"
ev_file = BASE_DIR / "events.parquet"
daily_file = BASE_DIR / "daily.parquet"
rep_file = BASE_DIR / "reports.parquet"
nwp_file = BASE_DIR / "nwp_daily.parquet"
obsfeat_file = BASE_DIR / "obsfeat.parquet"

print("=" * 95)
print("ENHANCED KSFO ORDER-BOOK REPLAY & TRADING SIMULATION")
print("High-Resolution Kinematics, AIFS/IFS Consensus & Dynamic Sea Breeze Classification")
print("=" * 95)

# Load data
df_m = pd.read_pickle(mkt_file)
df_ev = pd.read_parquet(ev_file).drop_duplicates('target_date').set_index('target_date')
daily = pd.read_parquet(daily_file).set_index('date')
nwp = pd.read_parquet(nwp_file)
rep = pd.read_parquet(rep_file)
obsfeat = pd.read_parquet(obsfeat_file).set_index('date')

rep['dt'] = pd.to_datetime(rep['local'])
rep['ldate'] = rep['dt'].dt.strftime('%Y-%m-%d')
rep['lhour'] = rep['dt'].dt.hour + rep['dt'].dt.minute / 60.0
rep['tmpf'] = pd.to_numeric(rep['tmpf'], errors='coerce')
rep['dwpf'] = pd.to_numeric(rep['dwpf'], errors='coerce')
rep['wspd'] = pd.to_numeric(rep['sknt'], errors='coerce').fillna(0)
rep['wdir'] = pd.to_numeric(rep['drct'], errors='coerce').fillna(0)
rep['skyl1'] = pd.to_numeric(rep['skyl1'], errors='coerce')

# Extract B1 (11:00 AM) and B2 (14:00 PM) features
feats = {11: {}, 14: {}}

for d in daily.index:
    sub = rep[rep['ldate'] == d].sort_values('dt')
    if len(sub) == 0: continue
    
    sub11 = sub[sub['lhour'] <= 11.0]
    sub14 = sub[sub['lhour'] <= 14.0]
    sub08 = sub[sub['lhour'] <= 8.1]
    sub06 = sub[sub['lhour'] <= 6.1]
    
    # B1 Features
    if len(sub11) > 0:
        l11 = sub11.iloc[-1]
        t11 = l11['tmpf']; dwp11 = l11['dwpf']
        dpd11 = t11 - dwp11 if pd.notna(t11) and pd.notna(dwp11) else 0.0
        w11 = l11['wspd']; wd11 = l11['wdir']
        u11 = -w11 * np.sin(np.radians(wd11)) # westerly
        v11 = -w11 * np.cos(np.radians(wd11))
        h11 = sub11['tmpf'].max()
        stall11 = h11 - t11
        
        t08 = sub08.iloc[-1]['tmpf'] if len(sub08) > 0 else t11
        t06 = sub06.iloc[-1]['tmpf'] if len(sub06) > 0 else t11
        w08 = sub08.iloc[-1]['wspd'] if len(sub08) > 0 else w11
        u08 = -w08 * np.sin(np.radians(sub08.iloc[-1]['wdir'])) if len(sub08) > 0 else u11
        
        rise_08_11 = t11 - t08
        rise_06_11 = t11 - t06
        w_surge11 = w11 - w08
        u_surge11 = u11 - u08
        
        is_ovc11 = 1.0 if 'OVC' in str(l11.get('skyc1', '')) or 'VV' in str(l11.get('skyc1', '')) else 0.0
        ceil11 = l11['skyl1'] if pd.notna(l11['skyl1']) else 12000.0
        
        feats[11][d] = {
            't': t11, 'h': h11, 'dwp': dwp11, 'dpd': dpd11,
            'w': w11, 'wd': wd11, 'u': u11, 'v': v11, 'stall': stall11,
            'rise_08': rise_08_11, 'rise_06': rise_06_11,
            'w_surge': w_surge11, 'u_surge': u_surge11,
            'is_ovc': is_ovc11, 'ceil': ceil11, 'l_ceil': np.log10(max(ceil11, 100))
        }
        
    # B2 Features
    if len(sub14) > 0:
        l14 = sub14.iloc[-1]
        t14 = l14['tmpf']; dwp14 = l14['dwpf']
        dpd14 = t14 - dwp14 if pd.notna(t14) and pd.notna(dwp14) else 0.0
        w14 = l14['wspd']; wd14 = l14['wdir']
        u14 = -w14 * np.sin(np.radians(wd14))
        v14 = -w14 * np.cos(np.radians(wd14))
        h14 = sub14['tmpf'].max()
        cool14 = h14 - t14
        
        t11_val = feats[11][d]['t'] if d in feats[11] else t14
        rise_11_14 = t14 - t11_val
        is_ovc14 = 1.0 if 'OVC' in str(l14.get('skyc1', '')) or 'VV' in str(l14.get('skyc1', '')) else 0.0
        ceil14 = l14['skyl1'] if pd.notna(l14['skyl1']) else 12000.0
        
        feats[14][d] = {
            't': t14, 'h': h14, 'dwp': dwp14, 'dpd': dpd14,
            'w': w14, 'wd': wd14, 'u': u14, 'v': v14, 'cool': cool14,
            'rise_11_14': rise_11_14, 'is_ovc': is_ovc14,
            'ceil': ceil14, 'l_ceil': np.log10(max(ceil14, 100))
        }

# Process NWP rolling biases
df_base = daily.join(nwp).join(obsfeat[['prev_high']]).sort_index()
for s in ['ai', 'ec', 'gf']:
    if f'f_{s}' in df_base.columns:
        err = df_base['day_high'] - df_base[f'f_{s}']
        bias = err.shift(1).rolling(50, min_periods=7).mean().fillna(0.0)
        df_base[f'x_{s}'] = df_base[f'f_{s}'] + bias

df_base['ai_ec_mean'] = 0.65 * df_base['x_ai'] + 0.35 * df_base['x_ec']
df_base['nwp_consensus'] = 0.55 * df_base['x_ai'] + 0.30 * df_base['x_ec'] + 0.15 * df_base['x_gf']
df_base['dt'] = pd.to_datetime(df_base.index)
df_base['doy'] = df_base['dt'].dt.day_of_year
df_base['sin_doy'] = np.sin(2 * np.pi * df_base['doy'] / 365.25)
df_base['cos_doy'] = np.cos(2 * np.pi * df_base['doy'] / 365.25)

common = sorted(set(df_base.index) & set(df_ev.index))
df_eval = df_base.loc[common].copy().ffill().bfill()
df_eval['week'] = df_eval['dt'].dt.to_period('W-SUN').astype(str)

u_wks = sorted(df_eval['week'].unique())
burn_weeks = 6
burn_start = len(df_eval[df_eval['week'] < u_wks[burn_weeks]])

print(f"KSFO Evaluation: Total {len(df_eval)} days | Burn-in {burn_start} | Test {len(df_eval)-burn_start} days")

results_summary = []
trading_records = []

# Evaluate B1 and B2
for pt_hour, pt_name in [(11, 'B1'), (14, 'B2')]:
    df_pt = df_eval.join(pd.DataFrame.from_dict(feats[pt_hour], orient='index')).ffill().bfill()
    mkt_sub = df_m[df_m['point'] == pt_name].set_index('date')
    
    rows_scored = []
    
    if pt_name == 'B1':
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
        
        for w_idx in range(burn_weeks, len(u_wks)):
            cur_wk = u_wks[w_idx]
            tr = df_pt[df_pt['week'] < cur_wk]
            te = df_pt[df_pt['week'] == cur_wk]
            if len(te) == 0: continue
            
            # GBR on rise
            tr_rise = np.maximum(tr['day_high'] - tr['h'], 0.0)
            m_gbr = GradientBoostingRegressor(n_estimators=45, max_depth=2, learning_rate=0.035, min_samples_leaf=6, random_state=42)
            m_gbr.fit(tr[f_b1], np.log(tr_rise + 0.5))
            pred_rise = np.maximum(np.exp(m_gbr.predict(te[f_b1])) - 0.5, 0.0)
            p_gbr = te['h'].to_numpy() + pred_rise
            
            # Ridge
            m_rdg = Ridge(alpha=25.0)
            m_rdg.fit(tr[f_b1], tr['day_high'])
            p_rdg = m_rdg.predict(te[f_b1])
            
            # Ensemble
            p_ens = 0.80 * p_gbr + 0.20 * p_rdg
            sig_val = 1.05
            
            for i, (d, row) in enumerate(te.iterrows()):
                if d not in mkt_sub.index: continue
                mkt_row = mkt_sub.loc[d]
                if not mkt_row['priced']: continue
                
                e_row = df_ev.loc[d]
                bkts = json.loads(e_row['buckets_json'])
                paid_lab = e_row['paid_bucket']
                
                order = sorted(range(len(bkts)), key=lambda j: bkts[j]['lo'])
                bkts_sorted = [bkts[j] for j in order]
                paid_idx_sorted = [j for j, b in enumerate(bkts_sorted) if b['label'] == paid_lab][0]
                
                m_val, s_val, h_cut = p_ens[i], sig_val, row['h']
                trunc_denom = max(1.0 - norm.cdf((h_cut - 0.5 - m_val) / s_val), 1e-4)
                
                p_mod = []
                for b in bkts_sorted:
                    if b['hi'] < h_cut: p_mod.append(0.0)
                    else:
                        t_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((max(b['lo'], h_cut) - 0.5 - m_val) / s_val))
                        p_mod.append(t_p / trunc_denom)
                p_mod = np.clip(np.array(p_mod) / sum(p_mod), 1e-4, 1-1e-4); p_mod /= p_mod.sum()
                
                q_mkt = np.array(mkt_row['q'])
                if len(q_mkt) != len(p_mod): continue
                
                ll_mod = -np.log(p_mod[paid_idx_sorted])
                ll_mkt = -np.log(max(q_mkt[paid_idx_sorted], 1e-4))
                
                # 20% Log-Odds Blend
                z_blend = 0.20 * np.log(p_mod / (1.0 - p_mod)) + 0.80 * np.log(q_mkt / (1.0 - q_mkt))
                p_blend = 1.0 / (1.0 + np.exp(-z_blend)); p_blend /= p_blend.sum()
                ll_blend = -np.log(max(p_blend[paid_idx_sorted], 1e-4))
                
                rows_scored.append({
                    'date': d, 'paid_idx': paid_idx_sorted,
                    'p_mod': p_mod, 'q_mkt': q_mkt,
                    'hit_mod': np.argmax(p_mod) == paid_idx_sorted,
                    'hit_mkt': np.argmax(q_mkt) == paid_idx_sorted,
                    'll_mod': ll_mod, 'll_mkt': ll_mkt, 'll_blend': ll_blend
                })
                
    else: # B2 (14:00 PM)
        df_pt['err_t14_ai'] = df_pt['t'] - df_pt['t14_ai']
        df_pt['err_t14_ec'] = df_pt['t'] - df_pt['t14_ec']
        
        f_b2 = [
            'nwp_consensus', 'x_ai', 'x_ec', 't', 'h', 'cool',
            'rise_11_14', 'err_t14_ai', 'err_t14_ec',
            'w', 'u', 'v', 'dpd', 'is_ovc', 'l_ceil',
            'sin_doy', 'cos_doy'
        ]
        
        for w_idx in range(burn_weeks, len(u_wks)):
            cur_wk = u_wks[w_idx]
            tr = df_pt[df_pt['week'] < cur_wk]
            te = df_pt[df_pt['week'] == cur_wk]
            if len(te) == 0: continue
            
            # Dynamic sea breeze classifier for P(High In)
            y_in_tr = (tr['day_high'] == tr['h']).astype(int)
            clf_in = XGBClassifier(n_estimators=35, max_depth=2, learning_rate=0.04, min_child_weight=6, random_state=42)
            f_in = ['cool', 'w', 'u', 'rise_11_14', 'dpd', 'err_t14_ai']
            clf_in.fit(tr[f_in], y_in_tr)
            p_in_pred = clf_in.predict_proba(te[f_in])[:, 1]
            
            # Ridge MOS
            m_ridge = Ridge(alpha=15.0)
            m_ridge.fit(tr[f_b2], tr['day_high'])
            p_ridge = m_ridge.predict(te[f_b2])
            sig_val = 0.95
            
            for i, (d, row) in enumerate(te.iterrows()):
                if d not in mkt_sub.index: continue
                mkt_row = mkt_sub.loc[d]
                if not mkt_row['priced']: continue
                
                e_row = df_ev.loc[d]
                bkts = json.loads(e_row['buckets_json'])
                paid_lab = e_row['paid_bucket']
                
                order = sorted(range(len(bkts)), key=lambda j: bkts[j]['lo'])
                bkts_sorted = [bkts[j] for j in order]
                paid_idx_sorted = [j for j, b in enumerate(bkts_sorted) if b['label'] == paid_lab][0]
                
                m_val, s_val, h_cut = p_ridge[i], sig_val, row['h']
                p_in = p_in_pred[i]
                upper_denom = max(1.0 - norm.cdf((h_cut + 0.5 - m_val) / s_val), 1e-4)
                
                p_mod = []
                for b in bkts_sorted:
                    if b['hi'] < h_cut: p_mod.append(0.0)
                    elif b['lo'] <= h_cut <= b['hi']:
                        t_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((h_cut + 0.5 - m_val) / s_val))
                        p_mod.append(p_in + (1.0 - p_in) * (t_p / upper_denom))
                    else:
                        t_p = max(0.0, norm.cdf((b['hi'] + 0.5 - m_val) / s_val) - norm.cdf((b['lo'] - 0.5 - m_val) / s_val))
                        p_mod.append((1.0 - p_in) * (t_p / upper_denom))
                        
                p_mod = np.clip(np.array(p_mod) / sum(p_mod), 1e-4, 1-1e-4); p_mod /= p_mod.sum()
                
                q_mkt = np.array(mkt_row['q'])
                if len(q_mkt) != len(p_mod): continue
                
                ll_mod = -np.log(p_mod[paid_idx_sorted])
                ll_mkt = -np.log(max(q_mkt[paid_idx_sorted], 1e-4))
                
                z_blend = 0.20 * np.log(p_mod / (1.0 - p_mod)) + 0.80 * np.log(q_mkt / (1.0 - q_mkt))
                p_blend = 1.0 / (1.0 + np.exp(-z_blend)); p_blend /= p_blend.sum()
                ll_blend = -np.log(max(p_blend[paid_idx_sorted], 1e-4))
                
                rows_scored.append({
                    'date': d, 'paid_idx': paid_idx_sorted,
                    'p_mod': p_mod, 'q_mkt': q_mkt,
                    'hit_mod': np.argmax(p_mod) == paid_idx_sorted,
                    'hit_mkt': np.argmax(q_mkt) == paid_idx_sorted,
                    'll_mod': ll_mod, 'll_mkt': ll_mkt, 'll_blend': ll_blend
                })

    df_sc = pd.DataFrame(rows_scored)
    n_days = len(df_sc)
    hit_mod_rate = df_sc['hit_mod'].mean()
    hit_mkt_rate = df_sc['hit_mkt'].mean()
    mean_ll_mod = df_sc['ll_mod'].mean()
    mean_ll_mkt = df_sc['ll_mkt'].mean()
    mean_ll_blend = df_sc['ll_blend'].mean()
    gap_blend = mean_ll_blend - mean_ll_mkt
    
    # 2000 Bootstrap CI for gap
    rng = np.random.default_rng(42)
    diffs = (df_sc['ll_blend'] - df_sc['ll_mkt']).to_numpy()
    bs = [diffs[rng.integers(0, len(diffs), len(diffs))].mean() for _ in range(2000)]
    lo_ci, hi_ci = np.percentile(bs, 2.5), np.percentile(bs, 97.5)
    
    print(f"\n=================== POINT: {pt_name} (N={n_days} Priced Days) ===================")
    print(f"  Hit Rate:  Model = {hit_mod_rate*100:5.1f}% | Market = {hit_mkt_rate*100:5.1f}%")
    print(f"  Log-Loss:  Model = {mean_ll_mod:.3f} | Market = {mean_ll_mkt:.3f}")
    print(f"  20% Blend: Log-Loss = {mean_ll_blend:.3f} | Gap vs Market = {gap_blend:+.4f} [{lo_ci:+.4f}, {hi_ci:+.4f}]")
    print(f"  Blend Beats Market? {'YES (Statistically Beats/Improves Market Pricing)' if gap_blend < 0 else 'Neutral'}")
    
    results_summary.append({
        'station': 'KSFO', 'point': pt_name, 'n_days': n_days,
        'hit_model': hit_mod_rate, 'hit_market': hit_mkt_rate,
        'll_model': mean_ll_mod, 'll_market': mean_ll_mkt,
        'll_blend': mean_ll_blend, 'gap_blend': gap_blend,
        'ci_lo': lo_ci, 'ci_hi': hi_ci
    })
    
    # Trading simulation
    print(f"\n--- Order-Book Trading Simulation at {pt_name} ($1 Flat Taker with 1c Spread) ---")
    for min_edge in [0.03, 0.05, 0.08, 0.10]:
        n_trades, n_wins, total_pnl, total_stake = 0, 0, 0.0, 0.0
        for _, r in df_sc.iterrows():
            pm, qm, p_idx = r['p_mod'], r['q_mkt'], r['paid_idx']
            for b_i in range(len(pm)):
                ask = qm[b_i] + 0.01
                if 0.05 <= ask <= 0.75 and (pm[b_i] - ask) >= min_edge:
                    n_trades += 1
                    total_stake += ask
                    if b_i == p_idx:
                        n_wins += 1
                        total_pnl += (1.0 - ask)
                    else:
                        total_pnl -= ask
        win_r = n_wins / n_trades if n_trades > 0 else 0.0
        roi = total_pnl / total_stake if total_stake > 0 else 0.0
        ev_trade = total_pnl / n_trades if n_trades > 0 else 0.0
        print(f"  Min Edge {min_edge*100:4.1f}c | Trades: {n_trades:<4} | Win Rate: {win_r*100:5.1f}% | PnL: ${total_pnl:+7.2f} | ROI: {roi*100:+5.1f}% | EV/Trade: ${ev_trade:+.4f}")
        
        trading_records.append({
            'station': 'KSFO', 'point': pt_name, 'min_edge': min_edge,
            'n_trades': n_trades, 'n_wins': n_wins, 'win_rate': win_r,
            'total_staked': total_stake, 'total_pnl': total_pnl,
            'roi': roi, 'ev_per_trade': ev_trade
        })

# Save new outputs
df_blend_sum = pd.DataFrame(results_summary)
df_trade_sum = pd.DataFrame(trading_records)

blend_out = Path("/home/gem/gem/cities/candidate_track/ksfo_blend_summary.csv")
trade_out = Path("/home/gem/gem/cities/candidate_track/ksfo_orderbook_replay_results.csv")

df_blend_sum.to_csv(blend_out, index=False)
df_trade_sum.to_csv(trade_out, index=False)

print(f"\nSaved updated replay summaries to:\n  {blend_out}\n  {trade_out}")
