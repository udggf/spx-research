"""Why did the SPX 1-minute 0-30 DTE models lose? Diagnosis from the labelled dataset itself (no model).

D1 the menu: what each of the 18 actions earned on average after its cost, before any model chose (by year)
D2 how much information there was: share of each label's variance that is just "which day" + effective sample size
D3 did the world stay the same: per-year sign of each action's mean (non-stationarity)
D4 the payoff shape: win rate vs average win / loss (short-vol "pennies before a steamroller")
D5 what a simple day-level rule could have done: trailing 20-day mean of the action -> trade next day only if > 0
python -I why_spx_lost.py <parquet>"""
import sys
import numpy as np
import pandas as pd

P = sys.argv[1]
A = ['a0_0d_call_5m', 'a1_0d_put_5m', 'a2_0d_call_20m', 'a3_0d_put_20m', 'a4_0d_call_60m', 'a5_0d_put_60m',
     'a6_0d_sell_pcs', 'a7_0d_sell_ccs', 'a8_5d_call_30m', 'a9_5d_put_30m', 'a10_5d_call_1d', 'a11_5d_put_1d',
     'a12_5d_sell_pcs_2d', 'a13_5d_sell_ccs_2d', 'a14_21d_call_deb_5d', 'a15_21d_put_deb_5d', 'a16_21d_sell_pcs_7d',
     'a17_21d_sell_ccs_7d']
COST = {a: (46.40 if 'sell' in a and '21d' not in a else (6.40 if '21d' in a else 23.20)) for a in A}
df = pd.read_parquet(P, columns=['d', 'm'] + A)
df['year'] = df['d'].astype(str).str[:4]
pd.set_option('display.width', 250)

print('D1  THE MENU: average $ per trade AFTER its cost (cost in brackets), all labelled minutes, by year')
rows = []
for a in A:
    s = df[['year', a]].dropna()
    r = {'action': a, 'cost': COST[a], 'n_rows': len(s), 'days': df.loc[s.index, 'd'].nunique()}
    for y in ('2022', '2023', '2024', '2025'):
        v = s.loc[s['year'] == y, a]
        r[y] = round(v.mean(), 1) if len(v) else np.nan
    oos = s.loc[s['year'] >= '2023', a]
    r['oos_mean'] = round(oos.mean(), 1); r['oos_gross'] = round(oos.mean() + COST[a], 1)
    r['win%'] = round((oos > 0).mean() * 100, 1)
    r['avg_win'] = round(oos[oos > 0].mean(), 0); r['avg_loss'] = round(oos[oos <= 0].mean(), 0)
    rows.append(r)
t1 = pd.DataFrame(rows).set_index('action')
print(t1.to_string())
print(f"  actions with a positive OOS mean after cost: {(t1['oos_mean'] > 0).sum()} of 18; "
      f"positive before cost: {(t1['oos_gross'] > 0).sum()} of 18")

print('\nD2  HOW MUCH INFORMATION: share of label variance explained by the day alone, and effective sample size')
rows = []
for a in A:
    s = df[['d', 'year', a]].dropna(); s = s[s['year'] >= '2022']
    g = s.groupby('d')[a]
    tot = s[a].var(); between = (g.transform('mean') - s[a].mean()).pow(2).mean()
    icc = between / tot if tot > 0 else np.nan
    m_bar = g.size().mean()
    deff = 1 + (m_bar - 1) * icc
    lag1 = s[a].autocorr(lag=1)
    rows.append({'action': a, 'rows': len(s), 'days': g.ngroups, 'rows/day': round(m_bar), 'day_share_of_var': round(icc, 2),
                 'lag1_corr': round(lag1, 2), 'effective_N': int(len(s) / deff)})
t2 = pd.DataFrame(rows).set_index('action')
print(t2.to_string())

print('\nD3  DID IT STAY THE SAME: sign of each action\'s yearly mean (2022 = training only)')
sg = t1[['2022', '2023', '2024', '2025']].apply(np.sign).astype('Int64')
flips = (sg.diff(axis=1).abs() > 0).sum(axis=1)
print(pd.concat([sg, flips.rename('sign_flips')], axis=1).to_string())

print('\nD5  SIMPLE DAY-LEVEL RULE (one trade a day at the first labelled minute, only if the action\'s trailing 20-day mean > 0), OOS 2023-25')
rows = []
for a in A:
    s = df[['d', 'year', a]].dropna()
    first = s.groupby('d').first()
    dm = s.groupby('d')[a].mean()
    trail = dm.rolling(20, min_periods=10).mean().shift(1)
    take = first[a][(trail > 0) & (first['year'] >= '2023')]
    allday = first[a][first['year'] >= '2023']
    rows.append({'action': a, 'every_day_mean': round(allday.mean(), 1), 'rule_days': len(take), 'rule_mean': round(take.mean(), 1),
                 'rule_total': round(take.sum(), 0)})
print(pd.DataFrame(rows).set_index('action').to_string())
