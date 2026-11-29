"""Live Replay moments (owner 27 Nov 2026: decisions are made second by second, reading the forming candle's body and wicks).
train2: python -I live_replay_data_v1.py <out dir>
- Days: the owner's SPY per-second best bid / ask files (Databento EQUS.MINI bbo-1s, 30 Apr - 29 Oct 2026, ~/mm/in/spy_bbo1s).
- Context candles: moomoo SPY 1-minute bars (real volume; time_key = bar END, start = time_key - 1 min), regular hours, the 3 trading days
  before plus today up to the start minute.
- 80 starts: 40 where the owner's V1 15-minute rule fired on a closed bar (Bollinger 20/2 break + RSI(6) > 80 / < 25 + NEW0 > 80 / < 20) and
  40 random 5-minute marks, all 09:45-15:25 New York; the live window is the next 30 minutes, one bid / ask per second (carried forward).
No dates are written (day offsets only); the key file with real dates stays local."""
import io, json, os, sys, glob
import numpy as np, pandas as pd, zstandard

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(271127); HOME = os.path.expanduser("~")
M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{HOME}/mm/in/moomoo/1m/SPY/2026-*.parquet"))])
end = pd.to_datetime(M.time_key); st_ = end - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=st_.dt.strftime("%Y-%m-%d"), m=st_.dt.hour * 60 + st_.dt.minute, o=M.open.values, h=M.high.values, l=M.low.values, c=M.close.values, v=M.volume.values))
X = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].reset_index(drop=True); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}
BY = {d: g for d, g in X.groupby("date")}
sec_days = sorted(f[10:18] for f in os.listdir(f"{HOME}/mm/in/spy_bbo1s") if f.endswith(".zst"))
sec_days = [f"{d[:4]}-{d[4:6]}-{d[6:]}" for d in sec_days]; usable = [d for d in sec_days if d in di and di[d] >= 3]


def sma_cn(x, n):
    y = np.full(len(x), np.nan); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v):
            p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


g = X.assign(b=(X.m - 570) // 15).groupby(["date", "b"]); B = pd.DataFrame(dict(h=g.h.max(), l=g.l.min(), c=g.c.last())).reset_index(); B["end"] = 570 + 15 * (B.b + 1)
c = B.c.values; d_ = np.r_[np.nan, np.diff(c)]
rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
ma, sd = pd.Series(c).rolling(20).mean().values, pd.Series(c).rolling(20).std(ddof=0).values
ll, hh = B.l.rolling(21).min().values, B.h.rolling(21).max().values; new0 = sma_cn((c - ll) / (hh - ll) * 100, 5)
B["sig"] = np.where((c > ma + 2 * sd) & (rsi > 80) & (new0 > 80), -1, np.where((c < ma - 2 * sd) & (rsi < 25) & (new0 < 20), 1, 0))
cs = B[(B.sig != 0) & B.date.isin(usable) & (B.end >= 585) & (B.end <= 925)]
ps = cs.iloc[rng.choice(len(cs), min(40, len(cs)), replace=False)]
rd = rng.choice(usable, 40, replace=True); rm = 585 + 5 * rng.integers(0, 69, 40)
mom = [(str(r.date), int(r.end), int(r.sig)) for r in ps.itertuples()] + [(str(d), int(m), 0) for d, m in zip(rd, rm)]
mom = [mom[i] for i in rng.permutation(len(mom))]


def secs(day, t):
    f = f"{HOME}/mm/in/spy_bbo1s/equs-mini-{day.replace('-', '')}.bbo-1s.csv.zst"
    q = pd.read_csv(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(f, "rb")), encoding="utf-8"), usecols=["ts_recv", "bid_px_00", "ask_px_00", "price", "size"])
    ts = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q["s"] = ts.dt.hour * 3600 + ts.dt.minute * 60 + ts.dt.second
    q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)]; s0 = t * 60; n = min(1800, 960 * 60 - s0)
    w = q[(q.s >= s0 - 5) & (q.s < s0 + n)].groupby("s").last().reindex(range(s0 - 5, s0 + n)).ffill().loc[s0:]
    v = q[(q.s >= s0) & (q.s < s0 + n)].groupby("s")["size"].sum().reindex(range(s0, s0 + n)).fillna(0)
    return w, v, n


index, chunk, key = [], [], {}
for k, (d, t, sg) in enumerate(mom):
    i = di[d]; ctx = pd.concat([BY[days[j]].assign(off=j - i) for j in range(i - 3, i)] + [BY[d][BY[d].m < t].assign(off=0)])
    w, v, n = secs(d, t)
    if w.bid_px_00.isna().any():
        continue
    base = round(float(w.bid_px_00.iloc[0]), 2); bid = np.round((w.bid_px_00.values - base) * 100).astype(int); ask = np.round((w.ask_px_00.values - base) * 100).astype(int)
    mid_id = f"L{k:03d}"
    chunk.append(dict(id=mid_id, dow=pd.Timestamp(d).day_name()[:3], t=t, base=base, bid=bid.tolist(), ask=ask.tolist(), vol=[int(x) for x in v.values],
                      ctx=dict(d=ctx.off.astype(int).tolist(), m=ctx.m.astype(int).tolist(), o=ctx.o.round(2).tolist(), h=ctx.h.round(2).tolist(),
                               l=ctx.l.round(2).tolist(), c=ctx.c.round(2).tolist(), v=ctx.v.astype(int).tolist())))
    index.append(dict(id=mid_id, file=f"data/L{len(index) // 10}.json", v1=sg)); key[mid_id] = dict(date=d, t=t, v1=sg)
    if len(chunk) == 10:
        json.dump(chunk, open(os.path.join(OUT, f"L{(len(index) - 1) // 10}.json"), "w"), separators=(",", ":")); chunk = []
if chunk:
    json.dump(chunk, open(os.path.join(OUT, f"L{(len(index) - 1) // 10}.json"), "w"), separators=(",", ":"))
json.dump(index, open(os.path.join(OUT, "live_moments.json"), "w"), separators=(",", ":")); json.dump(key, open(os.path.join(OUT, "live_key_LOCAL_ONLY.json"), "w"), indent=0)
print(len(index), "moments,", sum(1 for x in index if x["v1"]), "V1;", {f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT))})
