"""Parity (newrule_paper v1.15): M3 v2's live inputs against crypto_m3_v2_v1.build (development) on 200 windows (4 coins x 2 days x 25) from the
recorded 1-second files, every F2 input and the model chance p5. The live minute candles are built second by second by newrule_paper's own
Bars.add_mid (taken from the file), up to the bar opening at t0 - 6 s, complete minutes only (as the pilot's snapshot). train2 ~/mm/crypto1s:
  ~/mm/venv/bin/python test_m3v2_parity_v1.py newrule_paper_v115_src.py"""
import ast, datetime as dt, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
import crypto_m3_v2_v1 as D
import newrule_m3v2 as LM

COINS = ("BTC", "ETH", "SOL", "XRP")
tree = ast.parse(open(sys.argv[1]).read()); cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Bars")
g = {}; exec(compile(ast.Module([n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "add_mid"], []), "add_mid", "exec"), g)   # noqa: S102
add_mid = g["add_mid"]
assert LM.F2 == D.F2, "input list differs from the development file"
m = LM.M3v2(Path("."))
rng = np.random.default_rng(15); worst = 0.0; pdiff = 0.0; n = 0; tsec = []; per_in = {}
for day in (dt.date(2026, 11, 20), dt.date(2026, 12, 2)):
    B = {c: D.build(c, day, day).set_index("t0") for c in COINS}
    for c in COINS:
        o = B[LM.other(c)]
        for nm in LM.XB: B[c][nm] = o[nm[3:]].reindex(B[c].index).values
    pick = {c: sorted(rng.choice(B[c].dropna(subset=LM.F2).index.values, 25, replace=False)) for c in COINS}
    t0s = sorted(set(int(t) for c in COINS for t in pick[c]))
    sec = {c: pd.concat([pd.read_parquet(f"{c}/{(day - dt.timedelta(days=1)).isoformat()}.parquet"), pd.read_parquet(f"{c}/{day.isoformat()}.parquet")]).sort_values("ts")
           for c in COINS}
    bars = type("B", (), {})(); bars.agg = {c: {} for c in COINS}; pos = {c: 0 for c in COINS}
    arr = {c: (sec[c].ts.values, ((sec[c].high + sec[c].low) / 2).values, sec[c].volume.values) for c in COINS}
    for t0 in t0s:
        for c in COINS:
            ts, mid, vol = arr[c]
            while pos[c] < len(ts) and ts[pos[c]] <= t0 - 6:
                add_mid(bars, c, int(ts[pos[c]]), float(mid[pos[c]]), float(vol[pos[c]])); pos[c] += 1
        t1 = time.time()
        snap = {x: {i: v[:4] + [v[5]] for i, v in bars.agg[x].items() if v[4] >= 60} for x in COINS}   # the pilot's snapshot line
        own = {x: LM.own(snap[x], t0) for x in COINS}
        for c in COINS:
            if t0 not in pick[c]: continue
            f = LM.features(own, c)
            if f is None: print("live inputs missing", c, t0); continue
            w = B[c].loc[t0]; d = {k: abs(f[k] - float(w[k])) for k in LM.F2}; k_ = max(d, key=d.get)
            worst = max(worst, d[k_]); n += 1
            for k in LM.F2: per_in[k] = max(per_in.get(k, 0.0), d[k])
            p_ref = float(m.m.predict_proba(pd.DataFrame([w[LM.F2].astype(float)]))[:, 1][0]); pdiff = max(pdiff, abs(m.p(f) - p_ref))
        tsec.append(time.time() - t1)
print(f"windows compared {n}; largest input difference {worst:.2e} (worst input {max(per_in, key=per_in.get)}); largest p5 difference {pdiff:.2e}; "
      f"live compute for 4 coins: median {np.median(tsec) * 1000:.0f} ms, max {max(tsec) * 1000:.0f} ms")
sys.exit(0 if n == 200 and worst < 1e-6 and pdiff < 1e-6 else 1)
