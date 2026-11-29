"""Playback Desk data (owner 29 Nov 2026: "yes please"; 40 a day for 10 days). 400 fresh days on SPX-quote days (Apr 2023 - Oct 2026) never
used by any desk, teach-back, SPX desk (s000-s079), Bot Check or live round, and not one of his real trading days. Each moment starts at a random
5-minute time 10:00-14:30 New York and plays 1-minute candles to the close. Same candle format as the SPX desk. Dates stay local
(playback_key_LOCAL_ONLY.json).  py -3.14 -X utf8 playback_data_v1.py"""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(os.path.dirname(HERE), "anatomy")
src = open(os.path.join(HERE, "spx_desk_data_v1.py"), encoding="utf8").read()
top = src.split("index, chunk, key = [], [], {}")[0].replace('OUT = os.path.join(AN, "spx_desk_src")', 'OUT = os.path.join(AN, "playback_src")')
G = {"__file__": os.path.join(HERE, "spx_desk_data_v1.py"), "__name__": "pb"}; exec(top, G)
days, di, BY, spx, day_bars, full_bars, cols, OUT = (G[k] for k in ("days", "di", "BY", "spx", "day_bars", "full_bars", "cols", "OUT"))
used = set()
for kf in ("replay_desk_key_v1.json", "teachback_key_v1_LOCAL_ONLY.json", "teachback_r2_key_LOCAL_ONLY.json", "spx_desk_key_LOCAL_ONLY.json",
           "botcheck_key_LOCAL_ONLY.json", "live_key_LOCAL_ONLY.json", "teachback_key_LOCAL_ONLY.json"):
    p = os.path.join(HERE, kf)
    if os.path.exists(p): used |= {v["date"] for v in json.load(open(p)).values()}
used |= set(pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v2.csv")).date)      # his real trading days (dates only)
POOL = [d for d in days if d in spx and d not in used and di[d] >= 200]
rng = np.random.default_rng(20261129 + 7); NM = 400
pick = rng.choice(POOL, NM, replace=False).tolist(); t0s = (600 + 5 * rng.integers(0, 55, NM)).tolist()
print("pool days:", len(POOL), "| picked", NM)
index, chunk, key = [], [], {}
for k, (d, t) in enumerate(zip(pick, t0s)):
    i = di[d]; p1 = days[i - 1]
    m1 = pd.concat([BY[p1].assign(date=p1), BY[d][BY[d].m < t].assign(date=d)], ignore_index=True)
    nxt = BY[d][BY[d].m >= t].assign(date=d)
    t15 = day_bars(d, 15); t15 = t15[t15.end <= t]; t60 = day_bars(d, 60); t60 = t60[t60.end <= t]
    mid = f"p{k:03d}"
    chunk.append(dict(id=mid, dow=pd.Timestamp(d).day_name()[:3], t=int(t), m1=cols(m1, i), m15=cols(pd.concat([full_bars(15, d, 8), t15]), i),
                      m60=cols(pd.concat([full_bars(60, d, 30), t60]), i), h4=cols(full_bars(240, d, 60), i), dy=cols(full_bars(390, d, 200), i), next=cols(nxt, i)))
    index.append(dict(id=mid, file=f"data/c{k // 10:02d}.json")); key[mid] = dict(date=d, t=int(t))
    if len(chunk) == 10:
        json.dump(chunk, open(os.path.join(OUT, f"c{k // 10:02d}.json"), "w"), separators=(",", ":")); chunk = []
json.dump(index, open(os.path.join(OUT, "moments.json"), "w"), separators=(",", ":"))
json.dump(key, open(os.path.join(HERE, "playback_key_LOCAL_ONLY.json"), "w"), indent=0)
print(len(index), "moments | years", pd.Series([d[:4] for d in pick]).value_counts().sort_index().to_dict())
