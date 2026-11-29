"""PREREG_2026-11-27_owner-exit-style_v1.md. LOCAL ONLY. Needs exit_style_data/spy0dte_atm2pct_v1.parquet (market data from train2).
py -3.14 -I -X utf8 owner_exit_style_v1.py"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "guardrails"))
from spy_chart import load  # noqa: E402
rng = np.random.default_rng(27); RATIO = 10.03; ND = 200
Q = pd.read_parquet(os.path.join(HERE, "exit_style_data", "spy0dte_atm2pct_v1.parquet"))
Q = Q[(Q.bid > 0) & (Q.ask > 0) & (Q.ask >= Q.bid)]
QB = {k: g.set_index("minute")[["bid", "ask"]] for k, g in Q.groupby(["date", "cp", "K"])}
KS = {k: np.sort(g.K.unique()) for k, g in Q.groupby(["date", "cp"])}
M = load(); PX = {d: pd.Series(x.close.values, index=x.minute.values) for d, x in M.groupby("date")}

T = pd.read_csv(os.path.join(HERE, "owner_trades_chart_tags_v1.csv")); T = T[T.side == "buy"].copy()
T["t"] = pd.to_datetime(T.t, utc=True).dt.tz_convert("America/New_York"); T["date"] = T.t.dt.strftime("%Y-%m-%d"); T["em"] = T.t.dt.hour * 60 + T.t.dt.minute
u = T.contract.str.split(); T["cp"] = u.str[1]; T["Kspx"] = u.str[2].astype(float); T["exp"] = pd.to_datetime("20" + u.str[0], format="%Y%m%d").dt.strftime("%Y-%m-%d")
T = T[(T.date >= "2025-11-03") & (T.date <= "2026-10-30") & (T.exp == T.date) & (T.em >= 571) & (T.em <= 930)].reset_index(drop=True)
print("owner SPX same-day buys in the chain period, 09:31-15:30:", len(T))

RULES = dict(E1=(0.08, -0.11, 5), E2=(0.08, -0.11, 15), E3=(0.15, -0.15, 15), E4=(None, None, 5), E5=(None, None, 15))


def trade(date, cp, K, m0, rule=None, exit_min=None):
    q = QB.get((date, cp, K))
    if q is None or (m0 + 1) not in q.index:
        return np.nan
    a = (q.ask.at[m0 + 1] + ((q.bid + q.ask) / 2).at[m0 + 1]) / 2
    if not a > 0:
        return np.nan
    if exit_min is not None:
        mm = q.index[(q.index >= min(exit_min, 959)) & (q.index <= 959)]
        if not len(mm):
            mm = q.index[q.index > m0 + 1]
            if not len(mm):
                return np.nan
            return ((q.bid + q.ask) / 2).at[mm[-1]] / a - 1
        return ((q.bid + q.ask) / 2).at[mm[0]] / a - 1
    tp, sl, hold = RULES[rule]; end = min(m0 + 1 + hold, 955)
    for m in q.index[(q.index > m0 + 1) & (q.index <= end)]:
        r = ((q.bid + q.ask) / 2).at[m] / a - 1
        if tp is not None and (r >= tp or r <= sl):
            return r
    mm = q.index[(q.index > m0 + 1) & (q.index <= end)]
    return ((q.bid + q.ask) / 2).at[mm[-1]] / a - 1 if len(mm) else np.nan


def nearestK(date, cp, k):
    ks = KS.get((date, cp))
    return None if ks is None else float(ks[np.argmin(np.abs(ks - k))])


rows = []
for r in T.itertuples():
    s = PX.get(r.date)
    if s is None or (r.em - 1) not in s.index:
        continue
    spy = s[r.em - 1]; K = nearestK(r.date, r.cp, r.Kspx / RATIO)
    if K is None:
        continue
    off = K - spy; out = dict(i=r.Index, real=r.ret / 100, off=off)
    out["E0"] = trade(r.date, r.cp, K, r.em, exit_min=int(round(r.em + r.held_min)))
    for k in RULES:
        out[k] = trade(r.date, r.cp, K, r.em, rule=k)
    ctl = {k: [] for k in RULES}
    mins = np.clip(r.em + rng.integers(-60, 61, ND), 571, 930)
    for m in mins:
        if (m - 1) not in s.index:
            continue
        Kc = nearestK(r.date, r.cp, s[m - 1] + off)
        for k in RULES:
            ctl[k].append(trade(r.date, r.cp, Kc, int(m), rule=k))
    for k in RULES:
        v = np.array(ctl[k], float); out[f"c_{k}"] = v
    rows.append(out)
R = pd.DataFrame(rows); print("mapped to SPY same-day quotes:", len(R))
ok = R.E0.notna()
rho = R.loc[ok, ["E0", "real"]].rank().corr().iloc[0, 1]; same = (np.sign(R.loc[ok, "E0"]) == np.sign(R.loc[ok, "real"])).mean()
print(f"VALIDITY (owner's actual exit time on the stand-in vs his real result): n {ok.sum()}, rank corr {rho:.2f}, same sign {same * 100:.0f}% "
      f"-> {'OK' if rho >= 0.5 and same >= 0.65 else 'NOT GOOD ENOUGH (indicative only)'}")
print(f"  stand-in at his exits: mean {R.E0.mean() * 100:+.1f}% of premium | his real: mean {R.real.mean() * 100:+.1f}%")
for k, (tp, sl, h) in RULES.items():
    v = R[k].dropna(); C = np.array([np.nanmean(np.vstack([np.resize(c, ND) for c in R.loc[v.index, f"c_{k}"]])[:, j]) for j in range(ND)])
    print(f"{k} ({'take ' + format(tp, '+.0%') + ' / cut ' + format(sl, '.0%') if tp else 'time only'}, out at {h} min): owner entries n {len(v)} mean {v.mean() * 100:+.1f}% "
          f"win {(v > 0).mean() * 100:.0f}% | random entries mean {np.nanmean(C) * 100:+.1f}% (95th {np.nanpercentile(C, 95) * 100:+.1f}%) "
          f"| {'ABOVE random' if v.mean() > np.nanpercentile(C, 95) else 'not above random'}")
