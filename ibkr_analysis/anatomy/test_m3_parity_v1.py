"""Parity: newrule_m3.features (live) against crypto_m3_structure_v1.build (development) on 200 random windows, and the same model chance. train2."""
import datetime as dt, sys
import numpy as np
import pandas as pd
import newrule_m3 as LM

ns = {}; exec(open("crypto_m3_structure_v1.py").read().split("cache = ")[0], ns)   # noqa: S102
rng = np.random.default_rng(3); worst = 0.0; n = 0; pdiff = 0.0
m = LM.M3(__import__("pathlib").Path("."))
for coin, day in (("BTC", dt.date(2026, 1, 21)), ("ETH", dt.date(2026, 1, 21)), ("SOL", dt.date(2026, 11, 25)), ("XRP", dt.date(2026, 12, 2))):
    W = ns["build"](coin, day, day).dropna(subset=LM.FEATS)
    secs = pd.concat([pd.read_parquet(f"{coin}/{(day - dt.timedelta(days=1)).isoformat()}.parquet"), pd.read_parquet(f"{coin}/{day.isoformat()}.parquet")])
    mid = (secs.high + secs.low) / 2; g = (secs.ts.values + 5) // 60
    agg = {int(k): [v.iloc[0], v.max(), v.min(), v.iloc[-1]] for k, v in pd.Series(mid.values, index=g).groupby(level=0)}
    for _, w in W.sample(50, random_state=int(rng.integers(1e6))).iterrows():
        f = LM.features(agg, int(w.t0))
        if f is None: print("live features missing", coin, w.t0); continue
        d = max(abs(f[k] - w[k]) for k in LM.FEATS); worst = max(worst, d); n += 1
        pdiff = max(pdiff, abs(m.p(f) - float(ns_p)) if (ns_p := m.m.predict_proba(pd.DataFrame([w[LM.FEATS]]).astype(float))[:, 1][0]) is not None else 0)
print(f"windows compared {n}; largest input difference {worst:.2e}; largest chance difference {pdiff:.2e}")
sys.exit(0 if n >= 190 and worst < 1e-6 and pdiff < 1e-6 else 1)
