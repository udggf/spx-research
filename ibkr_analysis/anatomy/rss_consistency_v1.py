# Information only: per-year consistency (2018-2025, 8 funds) of the 19 repeating UP combos, and how many of their SPY days Model V1 does not already trade.
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, "."); import rss_train2_v1 as R
data, VIX = R.load(); ix = {k: i for i, k in enumerate(R.NAMES)}
conf = {f: R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX) for f in R.FUNDS}
P = json.load(open(os.path.expanduser("~/dipq/plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
COMBOS = ["S5+C7", "T1+T4+S7", "T1+T4+D1", "T1+S1+S7", "T1+S3+C7", "T1+S4+V4", "T1+S7+C5", "T1+S7+V5", "T4+T5+S7", "T4+S1+S7", "T5+S1+S5", "T5+S1+S7",
          "T5+S1+C7", "T5+S7+C3", "T5+S7+C5", "S1+S7+V5", "S1+C7+V5", "S3+C7+V5"]
tab = {}
for f, parts in conf.items():
    dd, MM, uu, _, _ = (np.concatenate([p[i] for p in parts]) for i in range(5)); w = (dd >= R.C_LO) & (dd <= R.C_HI); tab[f] = (dd[w], MM[w], uu[w])
sd, sM, _ = tab["SPY"]; S1 = set(sd[sM[:, ix["S5"]] & sM[:, ix["C7"]]]); V1 = S1 | F1
base = {(f, y): tab[f][2][tab[f][0] // 10000 == y].mean() for f in tab for y in range(2018, 2026)}
rows = []
for cmb in COMBOS:
    c = [ix[k] for k in cmb.split("+")]; per_y = {}; spy_days = []
    for f, (dd, MM, uu) in tab.items():
        a = MM[:, c].all(1)
        for d_, y_ in zip(dd[a], uu[a]): per_y.setdefault(d_ // 10000, []).append((y_, base[(f, d_ // 10000)]))
        if f == "SPY": spy_days = list(zip(dd[a], uu[a]))
    yrs = {y: (len(v), np.mean([a for a, _ in v]), np.mean([b for _, b in v])) for y, v in sorted(per_y.items())}
    good = sum(1 for n, r, b in yrs.values() if n >= 8 and r >= 0.55); counted = sum(1 for n, _, _ in yrs.values() if n >= 8)
    new = [(d, y) for d, y in spy_days if d not in V1]
    rows.append((cmb, len(spy_days), round(len(spy_days) / 7.0, 1), len(new), round(np.mean([y for _, y in new]) * 100) if new else None, good, counted,
                 " ".join("%d:%d/%.0f" % (y % 100, n, 100 * r) for y, (n, r, b) in yrs.items())))
print("combo | SPY days 2018-25 | per year | SPY days NOT in Model V1 | their up-first % | years >=55% (of years with >=8 fund-days) | per year n/rate (8 funds)")
for r in sorted(rows, key=lambda r: (-r[5] / max(r[6], 1), -r[1])): print(r)
