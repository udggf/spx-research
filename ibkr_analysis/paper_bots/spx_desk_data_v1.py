"""SPX Replay Desk data (PREREG_2026-11-27_spx-replay-desk-50_v1.md, amended to 80). 80 moments, one per day, random 5-minute time 10:00-15:00 New York, on
SPX-quote days (friend_spx_dates.txt, Apr 2023 - Oct 2026) not used in Replay Desk 1 or the teach-back rounds. Candles: moomoo SPY 1m through
spy_clean_wicks_v1.clean (SPX stand-in). Same moment format as Desk 1 (m1 = previous day + today before t; m15 8 days, m60 30 days, h4 60 days,
dy 200 days of earlier days; next = the 60 minutes after t). Dates stay local (spx_desk_key_LOCAL_ONLY.json).
  py -3.14 -I -X utf8 spx_desk_data_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(os.path.dirname(HERE), "anatomy")
sys.path.insert(0, AN); from spy_clean_wicks_v1 import clean  # noqa: E402
OUT = os.path.join(AN, "spx_desk_src"); os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(20261127)
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
tsx = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=tsx.dt.strftime("%Y-%m-%d"), m=tsx.dt.hour * 60 + tsx.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values,
                      c=MM.close.values, v=MM.volume.values)).drop_duplicates(["date", "m"])
X = X[(X.date >= "2022-01-01") & (X.m >= 570) & (X.m < 960)]
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = clean(X[X.date.isin(full)]); print("bad-print wicks clamped:", X.attrs["n_clamped"])
days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}; BY = {d: g.reset_index(drop=True) for d, g in X.groupby("date")}
spx = set(open(os.path.join(HERE, "friend_spx_dates.txt")).read().split())
used = {v["date"] for v in json.load(open(os.path.join(HERE, "replay_desk_key_v1.json"))).values()}
for kf in ("teachback_key_v1_LOCAL_ONLY.json", "teachback_r2_key_LOCAL_ONLY.json"):
    used |= {v["date"] for v in json.load(open(os.path.join(HERE, kf))).values()}
POOL = [d for d in days if d in spx and d not in used and di[d] >= 200]
print("pool days:", len(POOL), POOL[0], "..", POOL[-1])
pick_days = sorted(rng.choice(POOL, 80, replace=False).tolist()); times = (600 + 5 * rng.integers(0, 61, 80)).tolist()
order = rng.permutation(80); moments = [(pick_days[i], int(times[i])) for i in order]
CACHE = {}


def day_bars(d, w):
    if (d, w) not in CACHE:
        g = BY[d].assign(b=(BY[d].m - 570) // w).groupby("b")
        B = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum())).reset_index()
        B["m"] = 570 + w * B.b; B["end"] = np.minimum(B.m + w, 960); B["date"] = d; CACHE[(d, w)] = B[["date", "m", "end", "o", "h", "l", "c", "v"]]
    return CACHE[(d, w)]


def full_bars(w, d, nd): i = di[d]; return pd.concat([day_bars(x, w) for x in days[max(0, i - nd):i]], ignore_index=True)


def cols(df, i):
    return dict(d=[int(di[x] - i) for x in df.date], m=[int(x) for x in df.m], o=[round(float(x), 2) for x in df.o], h=[round(float(x), 2) for x in df.h],
                l=[round(float(x), 2) for x in df.l], c=[round(float(x), 2) for x in df.c], v=[int(x) for x in df.v])


index, chunk, key = [], [], {}
for k, (d, t) in enumerate(moments):
    i = di[d]; p1 = days[i - 1]
    m1 = pd.concat([BY[p1].assign(date=p1), BY[d][BY[d].m < t].assign(date=d)], ignore_index=True)
    nxt = BY[d][(BY[d].m >= t) & (BY[d].m < t + 60)].assign(date=d)
    t15 = day_bars(d, 15); t15 = t15[t15.end <= t]; t60 = day_bars(d, 60); t60 = t60[t60.end <= t]
    mid = f"s{k:03d}"
    chunk.append(dict(id=mid, dow=pd.Timestamp(d).day_name()[:3], t=t, m1=cols(m1, i), m15=cols(pd.concat([full_bars(15, d, 8), t15]), i),
                      m60=cols(pd.concat([full_bars(60, d, 30), t60]), i), h4=cols(full_bars(240, d, 60), i), dy=cols(full_bars(390, d, 200), i),
                      next=cols(nxt, i)))
    index.append(dict(id=mid, file=f"data/c{k // 10}.json", v1=0)); key[mid] = dict(date=d, t=t)
    if len(chunk) == 10 or k == len(moments) - 1:
        json.dump(chunk, open(os.path.join(OUT, f"c{k // 10}.json"), "w"), separators=(",", ":")); chunk = []
    assert len(nxt) == 60, (d, t, len(nxt))
json.dump(index, open(os.path.join(OUT, "moments.json"), "w"), separators=(",", ":"))
json.dump(key, open(os.path.join(HERE, "spx_desk_key_LOCAL_ONLY.json"), "w"), indent=0)
print(len(index), "moments; years:", pd.Series([d[:4] for d, _ in moments]).value_counts().sort_index().to_dict(),
      {f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT))}, "KB")
