"""Build the Replay Desk moments (owner 27 Nov 2026: replay real SPY candles, owner chooses Buy / Hold / Sell, decisions recorded).
120 moments from SPY regular-hours 1-minute bars 2018-2025: 60 where the owner's V1 15-minute signal fired on a closed bar (close beyond the
Bollinger 20/2 band, RSI(6) > 80 / < 25, NEW0 > 80 / < 20) and 60 at random times; both 10:00-15:00 New York, full days only.
Each moment: the previous day + today's 1-minute bars up to the decision, the last 8 days of 15-minute bars and 30 days of 60-minute bars
(closed bars only), and the next 60 minutes of 1-minute bars to reveal after the decision. Dates are not written (day offsets only).
py -3.14 -I -X utf8 replay_desk_data_v1.py <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

OUT = sys.argv[1]; os.makedirs(os.path.join(OUT, "data"), exist_ok=True); rng = np.random.default_rng(1127)
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m.parquet"); ts = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, o=h.open, h=h.high, l=h.low, c=h.close, v=h.volume))
X = X[(X.date >= "2017-11-01") & (X.date <= "2025-12-31") & (X.m >= 570) & (X.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].reset_index(drop=True); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}
BY = {d: g.set_index("m") for d, g in X.groupby("date")}


def agg(w):
    g = X.assign(b=(X.m - 570) // w).groupby(["date", "b"])
    B = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum())).reset_index()
    B["m"] = 570 + w * B.b; B["end"] = np.minimum(B.m + w, 960); return B


B15, B60 = agg(15), agg(60)


def sma_cn(x, n):
    y = np.full(len(x), np.nan); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v):
            p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


c = B15.c.values; d_ = np.r_[np.nan, np.diff(c)]
rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
ma, sd = pd.Series(c).rolling(20).mean().values, pd.Series(c).rolling(20).std(ddof=0).values
ll, hh = B15.l.rolling(21).min().values, B15.h.rolling(21).max().values; new0 = sma_cn((c - ll) / (hh - ll) * 100, 5)
sig = np.where((c > ma + 2 * sd) & (rsi > 80) & (new0 > 80), -1, np.where((c < ma - 2 * sd) & (rsi < 25) & (new0 < 20), 1, 0))
B15["sig"] = sig
cand_sig = B15[(B15.sig != 0) & (B15.end >= 600) & (B15.end <= 900) & (B15.date >= "2018-01-01")]
pick_sig = cand_sig.iloc[rng.choice(len(cand_sig), 60, replace=False)]
rd = rng.choice([d for d in days if d >= "2018-01-01"], 60, replace=False); rm = 600 + 5 * rng.integers(0, 61, 60)
moments = [(str(r.date), int(r.end), int(r.sig)) for r in pick_sig.itertuples()] + [(str(d), int(m), 0) for d, m in zip(rd, rm)]
order = rng.permutation(len(moments)); moments = [moments[i] for i in order]


def cols(df, off_of):
    return dict(d=[int(off_of(x)) for x in df.date], m=[int(x) for x in df.m], o=[round(float(x), 2) for x in df.o], h=[round(float(x), 2) for x in df.h],
                l=[round(float(x), 2) for x in df.l], c=[round(float(x), 2) for x in df.c], v=[int(x) for x in df.v])


index = []; chunk = []
for k, (d, t, s) in enumerate(moments):
    i = di[d]; off = lambda x: di[x] - i  # noqa: E731
    p1 = days[i - 1]; m1 = pd.concat([BY[p1].reset_index().assign(date=p1), BY[d].reset_index().assign(date=d)])
    m1 = m1[(m1.date == p1) | (m1.m < t)]
    nxt = BY[d].reset_index().assign(date=d); nxt = nxt[(nxt.m >= t) & (nxt.m < t + 60)]
    f15 = B15[B15.date.isin(days[max(0, i - 8):i + 1])]; f15 = f15[(f15.date != d) | (f15.end <= t)]
    f60 = B60[B60.date.isin(days[max(0, i - 30):i + 1])]; f60 = f60[(f60.date != d) | (f60.end <= t)]
    mid = f"m{k:03d}"
    chunk.append(dict(id=mid, dow=pd.Timestamp(str(d)).day_name()[:3], t=t, m1=cols(m1, off), m15=cols(f15, off), m60=cols(f60, off), next=cols(nxt, off)))
    index.append(dict(id=mid, file=f"data/c{k // 20}.json", v1=s))
    if len(chunk) == 20 or k == len(moments) - 1:
        json.dump(chunk, open(os.path.join(OUT, "data", f"c{k // 20}.json"), "w"), separators=(",", ":")); chunk = []
json.dump(index, open(os.path.join(OUT, "data", "index.json"), "w"), separators=(",", ":"))
key = {m["id"]: dict(date=moments[j][0], t=moments[j][1], v1=moments[j][2]) for j, m in enumerate(index)}
json.dump(key, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "replay_desk_key_v1.json"), "w"), indent=0)   # dates kept locally only
print(len(index), "moments;", sum(1 for x in index if x["v1"]), "V1 signal moments; files:", sorted(os.listdir(os.path.join(OUT, "data"))))
print({f: os.path.getsize(os.path.join(OUT, "data", f)) // 1024 for f in os.listdir(os.path.join(OUT, "data"))}, "KB")
