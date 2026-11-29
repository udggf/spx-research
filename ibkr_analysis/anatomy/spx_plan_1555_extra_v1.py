"""Part AP: plan of the extra SPX days the 15:55 trades need (days not in the Part AO pull). Laptop, no network.
python -I -X utf8 spx_plan_1555_extra_v1.py <anatomy dir> <kaggle spy option parquet> <out json>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
A, KAG, OUT = sys.argv[1:4]
src = open(os.path.join(A, "optB_partAP_1555_v1.py"), encoding="utf-8").read().split("g = json.load")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "partAP_prep", "exec"), G); sys.argv = argv0
d, c, F, X5, trades = G["d"], G["c"], G["F"], G["X5"], G["trades"]
old = {p["date"] for p in json.load(open(os.path.join(A, "optB_out_v1", "spx", "spx_plan_v1.json")))["plan"]}
g = json.load(open(os.path.join(A, "optB_out_v1", "spx", "GSPC.json")))["chart"]["result"][0]
SPX = dict(zip(pd.to_datetime(g["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d"), g["indicators"]["quote"][0]["close"]))
TR = sorted({tr for k in F for tr in trades(F[k], X5)})
ent = sorted({d[i] for i, _ in TR})
E = ds.dataset(KAG, format="parquet").to_table(columns=["date", "expiry"], filter=ds.field("date").isin(ent)).to_pandas()
E["date"] = E.date.astype(str).str[:10]; E["expiry"] = E.expiry.astype(str).str[:10]
EX = E.drop_duplicates().groupby("date").expiry.apply(lambda s: sorted(set(s))).to_dict()
osi = lambda root, e, k: f"{root:<6s}{e[2:4]}{e[5:7]}{e[8:10]}C{int(round(k * 1000)):08d}"  # noqa: E731
perday = {}
for i, x in TR:
    days = [d[t] for t in range(i, x + 1)]
    if all(z in old for z in days):
        continue
    S = SPX[d[i - 1]] * 1.0; exps = set()
    for th in (7, 14, 21, 45):
        exps |= set([e for e in EX.get(d[i], []) if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= th][:2])
    ks = np.arange(np.floor(0.955 * S / 5) * 5, np.ceil(1.035 * S / 5) * 5 + 1, 5.0)
    syms = {osi("SPXW", e, k) for e in exps for k in ks}
    for z in days:
        if z <= max(exps) and z not in old:
            perday.setdefault(z, set()).update(syms)
plan = []
for z in sorted(perday):
    s = pd.Timestamp(f"{z} 15:50", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{z} 16:00", tz="America/New_York").tz_convert("UTC")
    plan.append(dict(date=z, symbols=sorted(perday[z]), start=s.isoformat(), end=e.isoformat()))
json.dump(dict(plan=plan), open(OUT, "w"))
print(f"{len(TR)} 15:55 trades; {len(plan)} extra days needed, {sum(len(p['symbols']) for p in plan):,} contract-days -> {OUT}")
