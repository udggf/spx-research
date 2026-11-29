"""Plan for a narrow SPX call pull (owner "Go", 25 Nov 2026): (1) fear-dip trades (2-day RSI sum < 35, VIX >= 30, no 200-day rule),
strikes 0.95-1.12 x spot, expiries around 7 / 14 / 30 days; (2) stock-replacement trades (v1.1 / v1.2), strikes 0.92-0.985 x spot,
expiries around 21 / 45 / 90 days. Same plan format as databento_opra_spx_dipbuy_v1.py (its downloader is reused with --plan).
py -3.14 -I -X utf8 spx_plan_fear_sr_v1.py <anatomy dir> <GSPC.json> <spy option parquet> <out plan json>"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, GSPC, KAG, OUT = sys.argv[1:5]
src = open(os.path.join(A, "optB_partAR_highvix_explore_v1.py"), encoding="utf-8").read().split("RES = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "ar", "exec"), G); sys.argv = argv0
d, ftrades = G["d"], G["trades"]; GG = G["G"]
VER, vtrades = GG["VER"], GG["trades"]
g = json.load(open(GSPC))["chart"]["result"][0]
gd = pd.to_datetime(g["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d")
spx = dict(zip(gd, g["indicators"]["quote"][0]["close"]))
JOBS = [(i, x, (0.95, 1.12), (7, 14, 30)) for i, x in ftrades(30, "2014-01-02", "2025-12-23")]
for v in ("v1.1", "v1.2"):
    JOBS += [(i, x, (0.92, 0.985), (21, 45, 90)) for i, x in vtrades(VER[v], "2014-01-02", "2025-12-23")]
ent = sorted({d[i] for i, _, _, _ in JOBS})
E = ds.dataset(KAG, format="parquet").to_table(columns=["date", "expiry"], filter=ds.field("date").isin(ent)).to_pandas()
E["date"] = E.date.astype(str).str[:10]; E["expiry"] = E.expiry.astype(str).str[:10]
EX = E.drop_duplicates().groupby("date").expiry.apply(lambda s: sorted(set(s))).to_dict()


def osi(root, exp, k):
    return f"{root:<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}C{int(round(k * 1000)):08d}"


perday = {}
for i, x, (lo, hi), ths in JOBS:
    S = spx.get(d[i])
    if S is None or d[i] not in EX:
        continue
    exps = set()
    for th in ths:
        later = [e for e in EX[d[i]] if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= th]
        exps |= set(later[:2])
    ks = np.arange(np.floor(lo * S / 5) * 5, np.ceil(hi * S / 5) * 5 + 1, 5.0)
    syms = {osi("SPXW", e, k) for e in exps for k in ks}
    last = max(exps)
    for t in range(i, x + 1):
        if d[t] > last:
            break
        perday.setdefault(d[t], set()).update(syms)
plan = []
for dt in sorted(perday):
    s = pd.Timestamp(f"{dt} 15:50", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{dt} 16:00", tz="America/New_York").tz_convert("UTC")
    plan.append(dict(date=dt, symbols=sorted(perday[dt]), start=s.isoformat(), end=e.isoformat()))
json.dump(dict(spx_close={k: spx[k] for k in sorted(spx) if "2013-12-01" <= k <= "2026-01-31"}, trades_used=len(JOBS), plan=plan), open(OUT, "w"))
n = [len(p["symbols"]) for p in plan]
print(f"plan: {len(JOBS)} trades, {len(plan)} days, {sum(n):,} contract-days (median {int(np.median(n))}, max {max(n)}) -> {OUT}; nothing requested")
