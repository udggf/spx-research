#!/usr/bin/env python3
"""PREREG_2026-12-06_setup1-reserved-2021-read_v1.md: the one read of reserved 2021 for setup 1 (S5 + C7, UP). Run once with HOLDOUT_READ=1."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
assert os.environ.get("HOLDOUT_READ") == "1", "the read needs HOLDOUT_READ=1"
import rss_train2_v1 as R
OUTF = os.path.join(HERE, "rss", "setup1_2021_read_v1.json"); assert not os.path.exists(OUTF), "refused: the 2021 read has already been made (write-once)"
H = os.path.expanduser("~"); LO, HI = 20130701, 20220107
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = R.di(pd.to_datetime(vx.DATE, format="%m/%d/%Y")); vx = vx[(vx["d"] >= 20100101) & (vx["d"] <= HI)]
VIX = dict(zip(vx["d"], vx["CLOSE"].astype(float))); ix = {k: i for i, k in enumerate(R.NAMES)}; rows, base = [], {}
for f in R.FUNDS:
    m = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", f"{f}_qfq.parquet")); m["d"] = R.di(m["time_key"])
    m = m[(m["d"] >= LO) & (m["d"] <= HI)][["d", "open", "high", "low", "close"]].drop_duplicates("d").sort_values("d").reset_index(drop=True)
    assert int(m["d"].max()) < 20251120
    parts = R.build(m, VIX); dd, MM, uu, _, _ = (np.concatenate([p[i] for p in parts]) for i in range(5))
    w = (dd >= 20210101) & (dd <= 20211231); a = MM[w][:, ix["S5"]] & MM[w][:, ix["C7"]]
    base[f] = float(uu[w].mean()); rows += [dict(d=int(x), f=f, y=float(v), b=base[f]) for x, v in zip(dd[w][a], uu[w][a])]
    print(f, "eligible 2021 days", int(w.sum()), "fired", int(a.sum()), "up first", int(uu[w][a].sum()), "base %.3f" % base[f], flush=True)
T = pd.DataFrame(rows); g = T.groupby("d").agg(y=("y", "mean"), b=("b", "mean")); yy = g["y"].to_numpy()
bi = np.random.default_rng(21).integers(0, len(yy), (4000, len(yy))); bs = yy[bi].mean(1)
spy = T[T.f == "SPY"]; rate, pbase = float(yy.mean()), float(g["b"].mean())
ok_spy = (len(spy) < 3) or (spy["y"].mean() > base["SPY"])
out = dict(dates=int(len(yy)), fund_days=int(len(T)), pooled_rate=rate, pooled_base=pbase, lo95=float(np.percentile(bs, 2.5)), hi95=float(np.percentile(bs, 97.5)),
           spy_cases=int(len(spy)), spy_rate=float(spy["y"].mean()) if len(spy) else None, spy_base=base["SPY"], base=base,
           spy_dates=[[int(a), int(b)] for a, b in zip(spy["d"], spy["y"])], PASS=bool(rate >= pbase + 0.05 and ok_spy))
json.dump(out, open(OUTF, "w"), indent=1); print(json.dumps(out, indent=1))
