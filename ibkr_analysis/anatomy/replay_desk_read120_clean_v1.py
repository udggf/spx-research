"""Replay Desk 120-decision read, NEW0 part redone on hf_spy_stock_1m_clean.parquet (27 Nov 2026). Same definitions as
replay_desk_read120_v1.py: 中线 = SMA(RSV21, 5, 1) at the decision on 1h (finished candles), 4h and D (today's candle so far); daily middle
band = mean of the last 20 daily closes including today so far. Outcomes (mine) are the saved ones (closes; unaffected)."""
import glob, json, math
import numpy as np, pandas as pd

A = {}
for f in glob.glob(r"replay_desk_answers\data\users\me\m*.json"):
    d = json.load(open(f, encoding="utf8")); A[d["mid"]] = d
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json"))
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet"); ny = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute, o=h.open, h=h.high, l=h.low, c=h.close))
X = X[(X.m >= 570) & (X.m < 960)]
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)]; days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}; BY = {d: g for d, g in X.groupby("date")}


def agg(g, w):
    gg = g.assign(b=(g.m - 570) // w).groupby("b")
    return pd.DataFrame(dict(m=570 + w * gg.b.first(), o=gg.o.first(), h=gg.h.max(), l=gg.l.min(), c=gg.c.last()))


def bars(d, t, w, nd, forming):
    i = di[d]; P = [agg(BY[x], w) for x in days[max(0, i - nd):i]]; T = BY[d][BY[d].m < t]; T = agg(T, w)
    if not forming: T = T[T.m + w <= t]
    return pd.concat(P + [T], ignore_index=True)


def sma_cn(x, n):
    y, p = [], math.nan
    for v in x:
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y.append(p)
    return y


def mid(B):
    hh, ll, cc = B.h.values, B.l.values, B.c.values; r = []
    for i in range(len(cc)):
        if i < 20: r.append(math.nan); continue
        H, L = hh[i - 20:i + 1].max(), ll[i - 20:i + 1].min(); r.append((cc[i] - L) / (H - L) * 100 if H > L else math.nan)
    return sma_cn(r, 5)[-1]


rows = []
for k, a in sorted(A.items()):
    d, t = K[k]["date"], K[k]["t"]
    z = {60: mid(bars(d, t, 60, 30, False)), 240: mid(bars(d, t, 240, 60, True)), 390: mid(bars(d, t, 390, 200, True))}
    D = bars(d, t, 390, 200, True); above = D.c.iloc[-1] > D.c.iloc[-20:].mean()
    rows.append(dict(id=k, dir=a["dir"], mine=a.get("mine"), z=z, above=above))
tr = [r for r in rows if r["dir"] != "hold" and r["mine"] is not None]


def line(name, R):
    if R: w = sum(r["mine"] > 0 for r in R); print(f"{name:42s} {w:3d}/{len(R):3d} right ({w / len(R):4.0%})  avg {np.mean([r['mine'] for r in R]):+.3f}%")


B = [r for r in tr if r["dir"] == "buy"]; S = [r for r in tr if r["dir"] == "sell"]
line("buys, 1h 看底", [r for r in B if r["z"][60] < 20]); line("buys, no 1h 看底", [r for r in B if not r["z"][60] < 20])
line("buys, 看底 on 1h/4h/D", [r for r in B if min(r["z"].values()) < 20])
line("buys, daily above its middle band", [r for r in B if r["above"]]); line("buys, daily below its middle band", [r for r in B if not r["above"]])
line("sells, 看顶 on 1h/4h/D", [r for r in S if max(r["z"].values()) > 80]); line("sells, no 看顶", [r for r in S if not max(r["z"].values()) > 80])
line("sells, daily above its middle band", [r for r in S if r["above"]]); line("sells, daily below its middle band", [r for r in S if not r["above"]])
