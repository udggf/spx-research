"""Late-window step 2 follow-up 2 (train2): does the chance map hold by quarter and on weekends in the 2-year calibration set? (4 - 6 Dec was Fri night + weekend.)"""
import sys
import numpy as np
import pandas as pd
src = open("crypto_newrule_lock_v1.py").read().split("\nrows = []")[0]
exec(compile(src, "lock_head", "exec"))
out = []
for c, X in CO.items():
    t0 = np.arange(A, CAL_END + 1, 900); u = X.up(t0)
    for s in (840, 850, 860, 870): out.append(pd.DataFrame(dict(coin=c, t0=t0, s=s, z=X.z(t0, np.full(len(t0), s)), up=u)))
Z = pd.concat(out).dropna(); Z["chance"] = chance_lead(Z.z.abs()); Z["won"] = ((Z.z > 0) == (Z.up == 1)).astype(int)
dt = pd.to_datetime(Z.t0, unit="s"); Z["q"] = dt.dt.to_period("Q").astype(str); Z["wkend"] = np.where(dt.dt.dayofweek >= 5, "weekend", "weekday"); Z["m"] = dt.dt.to_period("M").astype(str)
for lo, hi in ((0.6, 0.85), (0.85, 0.97)):
    g = Z[(Z.chance >= lo) & (Z.chance < hi)]
    print(f"chance {lo}-{hi}, seconds 840-870: all n {len(g)} chance {g.chance.mean():.3f} actual {g.won.mean():.3f}")
    print("  by quarter (n, actual):", {k: (len(x), round(float(x.won.mean()), 3)) for k, x in g.groupby("q")})
    print("  weekday / weekend (n, chance, actual):", {k: (len(x), round(float(x.chance.mean()), 3), round(float(x.won.mean()), 3)) for k, x in g.groupby("wkend")})
    print("  last 3 months (n, actual):", {k: (len(x), round(float(x.won.mean()), 3)) for k, x in g[g.m >= "2026-09"].groupby("m")})
    # how unusual is a 2.3-day stretch: windows per rolling 221-window block with the leader state in this band at second 850, share won
    w = Z[(Z.s == 850) & (Z.chance >= lo) & (Z.chance < hi) & (Z.coin == "BTC")].sort_values("t0"); blk = (w.t0 // (221 * 900))
    r = w.groupby(blk).won.agg(["size", "mean"]); r = r[r["size"] >= 15]
    print(f"  BTC, second 850, blocks of 2.3 days with >= 15 such windows: {len(r)} blocks; share of blocks with ALL won {np.mean(r['mean'] == 1):.3f}; block win share pctiles 10/50/90: {np.round(np.percentile(r['mean'], [10, 50, 90]), 3)}")
