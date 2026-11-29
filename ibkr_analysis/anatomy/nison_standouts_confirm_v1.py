"""PREREG_2026-11-28_nison-standouts-confirm_v1.md. Fresh SPY days only. Laptop only."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
cr = open(os.path.join(AN, "chart_reader_bot_v1.py"), encoding="utf8").read(); exec(cr.split("# ---- Test A")[0])      # BY, days, di, bars, cm
used = set()
for k in ("replay_desk_key_v1.json", "spx_desk_key_LOCAL_ONLY.json", "teachback_key_v1_LOCAL_ONLY.json"):
    used |= {v["date"] for v in json.load(open(os.path.join(IB, "paper_bots", k))).values()}
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read(); exec(src.split("# ---- examples")[1].split("S, F = [], []")[0]); used |= set(E.date)
pool = [d for d in days[230:] if d >= "2016-01-01" and d not in used]
rg = np.random.default_rng(20261128); pick = sorted(rg.choice(pool, 600, replace=False))
TF = [("1m", 1, 1), ("15m", 15, 8), ("1h", 60, 30), ("4h", 240, 60)]
rows = []
for d in pick:
    T = BY[d]
    for t in range(600, 901, 30):
        pre = T[T.m < t]; aft = T[(T.m >= t) & (T.m < t + 60)]
        if not len(pre) or not len(aft): continue
        mv = (float(aft.c.iloc[-1]) / float(pre.c.iloc[-1]) - 1) * 100; pier = harb = 0
        for tag, w, nd in TF:
            B = bars(d, t, w, nd, False).iloc[-40:].reset_index(drop=True)
            if len(B) < 25: continue
            bb = [cm.Bar(i, None, float(r.o), float(r.h), float(r.l), float(r.c), float(r.v)) for i, r in enumerate(B.itertuples())]
            for s in cm.detect(bb, cm.Context(bb, dict(cm.DEFAULTS))):
                if s.bar_index < len(bb) - 3 or not s.context_satisfied: continue
                if s.name == "piercing_pattern": pier = 1
                if s.name == "harami" and s.direction == "bullish": harb = 1
        rows.append(dict(date=d, t=t, mv=mv, up=mv > 0, pier=pier, harb=harb))
R = pd.DataFrame(rows); R.to_csv(os.path.join(AN, "nison_standouts_confirm_v1.csv"), index=False)
base = R.up.mean(); print(f"fresh points {len(R)} on {R.date.nunique()} days | SPY up over next 60 min at all points {base:.1%} | mean move {R.mv.mean():+.3f}%")
days_ = R.date.unique(); g = np.random.default_rng(20261128)
for col, nm in (("pier", "Piercing pattern"), ("harb", "Bullish harami")):
    A = R[R[col] == 1]; diff = A.up.mean() - base
    G = R.assign(a=R[col], au=R[col] * R.up).groupby("date").agg(n=("up", "size"), u=("up", "sum"), na=("a", "sum"), ua=("au", "sum")).loc[days_].to_numpy(float)
    ix = g.integers(0, len(days_), (10000, len(days_))); Sm = G[ix].sum(1)
    bs = Sm[:, 3] / np.maximum(Sm[:, 2], 1) - Sm[:, 1] / Sm[:, 0]
    bs = np.array(bs); ok = diff >= 0.05 and A.mv.mean() > R.mv.mean() and np.mean(bs > 0) >= 0.99
    print(f"{nm:17s}: n {len(A)} | up {A.up.mean():.1%} (vs {base:.1%}: {diff * 100:+.1f} pts) | mean move {A.mv.mean():+.3f}% | "
          f"difference > 0 in {np.mean(bs > 0):.1%} of day resamples | {'PASS' if ok else 'FAIL'}")
