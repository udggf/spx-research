"""History check (descriptive) of R4, PREREG_2026-11-26_ta-time-rules_v1.md Amendment 2.
train2: ~/mm/venv/bin/python -I ta_time_r4_hist_v1.py ~/mm/in/lockbox_build <overnight features parquet> <out json>"""
import json, os, sys
import numpy as np, pandas as pd

BD, FEATP, OUTJ = sys.argv[1:4]
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; px = b.set_index(["date", "minute"]).B_close
F = pd.read_parquet(FEATP); F = F[(F.date >= "2016-07-01") & ~F.date.isin(EARLY)]
rows = []
for d, pre in zip(F.date, F.PRE):
    try:
        oc = (px[(d, 955)] / px[(d, 571)] - 1) * 1e4
    except KeyError:
        continue
    if not np.isfinite(pre) or pre == 0:
        continue
    s = 1 if pre > 0 else -1
    rows.append(dict(date=d, rule="R4", bp=s * oc))
    if abs(pre) >= 10:
        rows.append(dict(date=d, rule="R4 |PRE| >= 10 bp", bp=s * oc))
    rows.append(dict(date=d, rule="always long (comparison)", bp=oc))
T = pd.DataFrame(rows); T["per"] = np.where(T.date <= "2019-12-31", "2016-19", np.where(T.date <= "2023-12-31", "2020-23", "2024-25"))
rng = np.random.default_rng(3); OUT = {}
for rule, g in T.groupby("rule"):
    OUT[rule] = {}; print(rule)
    for p, h in list(g.groupby("per")) + [("all", g)]:
        v = h.bp.values; bs = [rng.choice(v, len(v)).mean() for _ in range(2000)]
        o = dict(n=len(v), hit=round(float((v > 0).mean() * 100), 1), mean=round(float(v.mean()), 2), median=round(float(np.median(v)), 2),
                 ci90=[round(float(np.percentile(bs, 5)), 2), round(float(np.percentile(bs, 95)), 2)]); OUT[rule][p] = o
        print(f"  {p}: {o['n']} days, hit {o['hit']}%, mean {o['mean']:+.2f} bp, median {o['median']:+.2f}, 90% [{o['ci90'][0]:+.2f}, {o['ci90'][1]:+.2f}]")
    OUT[rule]["by_year"] = {y: [len(h), round(float(h.bp.mean()), 1)] for y, h in g.groupby(g.date.str[:4])}
    print("  by year [days, mean bp]:", OUT[rule]["by_year"])
json.dump(OUT, open(OUTJ, "w"), indent=1); print("done")
