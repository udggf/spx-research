"""Replace ONE Bot Check moment with a new unseen one (owner 29 Nov 2026: chart 12 = b011 redone with a fresh chart). Same rules as botcheck_data_v1.py.
py -3.14 -X utf8 botcheck_swap_one_v1.py b011 20261201"""
import json, os, sys
MID, SEED = sys.argv[1], int(sys.argv[2])
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
code = open(os.path.join(HERE, "botcheck_data_v1.py"), encoding="utf8").read()
exec(code.split("index, chunk, key = [], [], {}\nfor k, (d, t)")[0])                    # data, POOL, bot, reasons(), cols()
KEY = json.load(open(os.path.join(HERE, "botcheck_key_LOCAL_ONLY.json")))
taken = {v["date"] for v in KEY.values()}
rg = np.random.default_rng(SEED); cand = [d for d in POOL if d not in taken]
new = [(d, int(600 + 5 * rg.integers(0, 61))) for d in rg.choice(cand, 1, replace=False).tolist()]
CF = f"c{int(MID[1:]) // 10}.json"; c0 = json.load(open(os.path.join(OUT, CF)))
for k, (d, t) in enumerate(new):
    i = di[d]; p1 = days[i - 1]
    m1 = pd.concat([BY[p1].assign(date=p1), BY[d][BY[d].m < t].assign(date=d)], ignore_index=True)
    nxt = BY[d][(BY[d].m >= t) & (BY[d].m < t + 60)].assign(date=d)
    t15 = day_bars(d, 15); t15 = t15[t15.end <= t]; t60 = day_bars(d, 60); t60 = t60[t60.end <= t]
    x = np.nan_to_num(np.array(V["v3"](d, t), float)); xb5 = V["b5_of"](d, t)
    P = 0.5 * V["knnP"](Xf, yf, x[None, :], 5) + 0.5 * V["logP"](Xf, yf, x[None, :], 1.5, it=500); call = int(P.argmax())
    gate = V["gate"](x, call, xb5)[1] if call != 1 else []
    mid = MID
    rec = dict(id=mid, dow=pd.Timestamp(d).day_name()[:3], t=t, m1=cols(m1, i), m15=cols(pd.concat([full_bars(15, d, 8), t15]), i),
               m60=cols(pd.concat([full_bars(60, d, 30), t60]), i), h4=cols(full_bars(240, d, 60), i), dy=cols(full_bars(390, d, 200), i),
               next=cols(nxt, i), bot=dict(call=CL[call], conf=round(float(P.max()), 2), why=reasons(x, call), wait=gate))
    assert len(nxt) == 60
    c0[[c["id"] for c in c0].index(mid)] = rec; KEY[mid] = dict(date=d, t=t, replaced_2026_11_29=True, why="owner redo")
json.dump(c0, open(os.path.join(OUT, CF), "w"), separators=(",", ":"))
json.dump(KEY, open(os.path.join(HERE, "botcheck_key_LOCAL_ONLY.json"), "w"), indent=0)
print("replaced", MID, [(c["id"], c["bot"]["call"], c["bot"]["wait"]) for c in c0 if c["id"] == MID], CF)
