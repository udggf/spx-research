"""v2 (29 Nov 2026): moomoo deals split into round trips (moomoo_trips.split_trips); otherwise identical to v1.
PREREG_2026-11-27_owner-entry-edge_v1.md. Local only. py -3.14 -I -X utf8 owner_entry_edge_v1.py"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "guardrails")); sys.path.insert(0, os.path.join(HERE, "moomoo_records"))
from spy_chart import load  # noqa: E402
rng = np.random.default_rng(20261127); H = [1, 5, 15, 30]; ND = 200
M = load(); M = M[M.date >= "2024-01-01"]; PX = {d: pd.Series(x.close.values, index=x.minute.values) for d, x in M.groupby("date")}; days = sorted(PX)
I = pd.read_csv(os.path.join(HERE, "owner_trades_chart_tags_v1.csv")); I = I[(I.side == "buy") & (I.chart == True)]  # noqa: E712
I = pd.DataFrame(dict(rec="IBKR", t=pd.to_datetime(I.t, utc=True).dt.tz_convert("America/New_York"), dr=I.dr, quick=I.held_min < 15, pnl=I.pnl))
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv")); D["t"] = pd.to_datetime(D.create_time).dt.tz_localize("America/New_York")
D = D[D.code.str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+")].sort_values("t"); D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
import sys as _s; _s.path.insert(0, 'D:/0dte/ibkr_analysis'); from moomoo_trips import split_trips; D = split_trips(D)  # v2: one row per round trip
rows = []
for code, g in D.groupby("code"):
    if g.sgn.iloc[0] != 1:
        continue
    net = (g.sgn * g.qty).sum(); held = (g.t.iloc[-1] - g.t.iloc[0]).total_seconds() / 60
    rows.append(dict(rec="moomoo", t=g.t.iloc[0], dr=1 if "C" in code[-10:-6] or code.split(code[3:7])[0] and code[-9] == "C" else (1 if pd.Series([code]).str.extract(r"\d{6}([CP])")[0][0] == "C" else -1),
                     quick=(abs(net) < 1e-9) and held < 15, pnl=(-(g.sgn * g.qty * g.price * 100)).sum()))
Mo = pd.DataFrame(rows); Mo["dr"] = np.where(Mo.t.index.map(lambda k: True) & True, Mo.dr, Mo.dr)
T = pd.concat([I, Mo], ignore_index=True); T["date"] = T.t.dt.strftime("%Y-%m-%d"); T["em"] = T.t.dt.hour * 60 + T.t.dt.minute


def mv(d, m0, h, dr):
    s = PX.get(d)
    if s is None or (m0 not in s.index) or ((m0 + h) not in s.index):
        return np.nan
    return dr * (s[m0 + h] / s[m0] - 1) * 100


for h in H:
    T[f"m{h}"] = [mv(d, em - 1, h, dr) for d, em, dr in zip(T.date, T.em, T.dr)]
res = []
for rec, G in T.groupby("rec"):
    for h in H:
        g = G.dropna(subset=[f"m{h}"]); n = len(g)
        if n < 20:
            continue
        ca = np.full((n, ND), np.nan); cb = np.full((n, ND), np.nan)
        for j, r in enumerate(g.itertuples()):
            dd = rng.choice(days, ND); ca[j] = [mv(x, r.em - 1, h, r.dr) for x in dd]
            mm = r.em - 1 + rng.integers(-60, 61, ND); cb[j] = [mv(r.date, int(x), h, r.dr) for x in mm]
        o = g[f"m{h}"].mean(); A = np.nanmean(ca, 0); B = np.nanmean(cb, 0)
        q = g[g.quick == True][f"m{h}"]; s_ = g[g.quick == False][f"m{h}"]  # noqa: E712
        res.append(dict(rec=rec, h=h, n=n, owner=round(o, 4), hit=round((g[f"m{h}"] > 0).mean() * 100), ctrlA=round(np.nanmean(A), 4), A95=round(np.nanpercentile(A, 95), 4),
                        pA=round((A >= o).mean(), 3), ctrlB=round(np.nanmean(B), 4), B95=round(np.nanpercentile(B, 95), 4), pB=round((B >= o).mean(), 3),
                        quick_mean=round(q.mean(), 4), quick_n=len(q), held_mean=round(s_.mean(), 4), held_n=len(s_)))
R = pd.DataFrame(res); pd.set_option("display.width", 250); print(R.to_string(index=False))
R.to_csv(os.path.join(HERE, "owner_entry_edge_v2.csv"), index=False)
