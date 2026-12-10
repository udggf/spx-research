#!/usr/bin/env python3
"""F1-SD (`f1sd_signal_days_train2_v1.py`): the dip-buy v2.0 signal days re-derived from daily prices, compared with the days the
0DTE session's three trade files carry. Rule taken from PREREG_2026-11-26_forward-paper-v20_v1.md (the written rule).
Disclosure: while locating the data I saw the tracker's `signals` function, so this is a replication with separately written code,
not a blind one. Its `rsi` helper I have not seen; mine is Wilder's."""
import json, os
import numpy as np
import pandas as pd

H = os.path.expanduser("~"); C = H + "/mm/conf_v1"; HERE = os.path.dirname(os.path.abspath(__file__))
a = pd.read_csv(H + "/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(H + "/fwdD/data/SPY_daily_current.csv")
a.columns = [c.lower() for c in a.columns]; b.columns = [c.lower() for c in b.columns]
for x in (a, b): x["date"] = x["date"].astype(str).str[:10]
px = pd.concat([a[a["date"] < b["date"].min()][["date", "open", "high", "low", "close"]], b[["date", "open", "high", "low", "close"]]], ignore_index=True).drop_duplicates("date").sort_values("date").reset_index(drop=True)
da = pd.read_csv(H + "/mm/in/long_hist/spy_dividends_1993_2014_yahoo.csv"); db = pd.read_csv(H + "/fwdD/data/SPY_div_current.csv")
da.columns = [c.lower() for c in da.columns]; db.columns = [c.lower() for c in db.columns]
dcol_a = [c for c in da.columns if "date" in c][0]; acol_a = [c for c in da.columns if c not in (dcol_a,)][0]
dv = pd.concat([pd.DataFrame({"ex": da[dcol_a].astype(str).str[:10], "amt": da[acol_a].astype(float)}), pd.DataFrame({"ex": db["ex_date"].astype(str).str[:10], "amt": db["amount"].astype(float)})]).drop_duplicates("ex")
vx = pd.read_csv(H + "/mm/oos/VIX_History_ext.csv"); vx["date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vmap = dict(zip(vx["date"], vx["CLOSE"].astype(float)))
print("SPY daily %s to %s (%d days); dividends %d; VIX to %s" % (px["date"].min(), px["date"].max(), len(px), len(dv), max(vmap)), flush=True)

d = px["date"].to_numpy(); o, h, c = (px[k].to_numpy(float) for k in ("open", "high", "close")); n = len(d)
div = pd.Series(dv["amt"].to_numpy(), index=dv["ex"]).reindex(d).fillna(0.0).to_numpy()
tr = np.ones(n); tr[1:] = (c[1:] + div[1:]) / c[:-1]; ac = c[0] * np.cumprod(tr); f = ac / c; ao, ah = o * f, h * f     # total-return adjusted close
# Wilder's RSI(2)
ch = np.diff(ac, prepend=ac[0]); up = np.maximum(ch, 0); dn = np.maximum(-ch, 0); au = np.zeros(n); ad = np.zeros(n)
au[2] = up[1:3].mean(); ad[2] = dn[1:3].mean()
for k in range(3, n):
    au[k] = (au[k - 1] + up[k]) / 2.0; ad[k] = (ad[k - 1] + dn[k]) / 2.0
rsi2 = np.where(ad == 0, 100.0, 100.0 - 100.0 / (1.0 + au / np.maximum(ad, 1e-12))); rsi2[:2] = np.nan
rsum = rsi2 + np.roll(rsi2, 1); rsum[:3] = np.nan
S = pd.Series(ac); sma200 = S.rolling(200).mean().to_numpy(); ma20 = S.rolling(20).mean().to_numpy(); sd20 = S.rolling(20).std(ddof=0).to_numpy()
E = {}
for L in (20, 60, 120, 250):
    e = S.ewm(span=L, adjust=False).mean().to_numpy().copy(); e[:L] = np.nan; E[L] = e
pc = np.roll(ac, 1); pc[0] = np.nan
broken = sum(((pc > np.roll(E[L], 1)) & (ac < E[L])).astype(int) for L in E)
rej = np.zeros(n, bool)
for L in (20, 60):
    rej |= (pc < np.roll(E[L], 1)) & (ah >= E[L]) & (np.maximum(ao, ac) <= E[L])
rej6 = pd.Series(rej.astype(float)).rolling(6, min_periods=1).max().to_numpy() > 0
ret = ac / pc - 1.0; sdr = pd.Series(ret).rolling(20).std().shift(1).to_numpy()
vix = np.array([vmap.get(x, np.nan) for x in d])
dip = (rsum < 35) & (ac > sma200) & (broken < 2) & ~rej6
deep = (ac < ma20 - 2 * sd20) | (ret <= -1.5 * sdr)
A = (rsum < 35) & (vix >= 30); B = dip & deep & (vix < 30); Cc = dip & ~deep & (vix < 30)
mine = pd.Series(np.where(A, "A", np.where(B, "B", np.where(Cc, "C", ""))), index=d)

# their days: the signal day D and its trigger letter in each file
t47 = pd.read_csv(C + "/c47/cycle47_sessions_v1.csv"); t30 = pd.read_csv(C + "/c30/cycle30_sessions_v1.csv"); t29 = pd.read_csv(C + "/cycle29_sessions_v1.csv")
prev = dict(zip(d[1:], d[:-1]))
theirs = {}
for t in (t47, t30):
    for dd, tg in zip(t["date"].astype(str), t["tg"]):
        if isinstance(tg, str): theirs[dd] = tg
for xx, tg in zip(t29["date"].astype(str), t29["tg"]):                 # this file is keyed by the session AFTER the signal day
    if isinstance(tg, str): theirs[prev[xx]] = tg
spans = (("2013-04-01", "2015-12-31", "2013-2015"), ("2016-01-04", "2022-04-28", "2016-Apr 2022"), ("2022-04-29", "2026-11-24", "May 2022-Nov 2026"))
out = {}
for lo, hi, nm in spans:
    m = mine[(mine.index >= lo) & (mine.index <= hi)]; md = {k: v for k, v in m.items() if v}; td = {k: v for k, v in theirs.items() if lo <= k <= hi}
    both = sorted(set(md) & set(td)); only_m = sorted(set(md) - set(td)); only_t = sorted(set(td) - set(md)); same_tg = sum(md[k] == td[k] for k in both)
    out[nm] = {"mine": len(md), "theirs": len(td), "same_day": len(both), "same_day_and_trigger": int(same_tg), "only_mine": only_m, "only_theirs": only_t,
               "trigger_differs": [(k, md[k], td[k]) for k in both if md[k] != td[k]]}
    print("%-20s mine %3d | theirs %3d | same day %3d | same day and trigger %3d | only mine %s | only theirs %s | trigger differs %s" % (nm, len(md), len(td), len(both), same_tg, only_m, only_t, out[nm]["trigger_differs"]), flush=True)
json.dump(out, open(os.path.join(HERE, "f1sd_results_v1.json"), "w"), indent=1)
print("F1SD_END", flush=True)
