"""OPT-B Part AD: v1.0 / v1.1 / v1.2 dip-buys as ~1% ITM SPY calls on end-of-day option quotes
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AD). Laptop.  python -I -X utf8 optB_partAD_calls_versions_v1.py <anatomy dir> <option parquet>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); COMM_O = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, ac, book, two, skip12, ex5 = G["d"], G["c"], G["ac"], G["book"], G["two"], G["skip12"], G["ex5"]
VER = {"v1.0": book, "v1.1": book & ~two, "v1.2": book & ~two & ~skip12}


def trades(mask, lo="2016-01-04", hi="2025-12-23"):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); pos, T = None, []
    for t in range(t0, len(d)):
        done = False
        if pos is not None and t > pos and ex5[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and t <= t1 and mask[t]:
            pos = t
        if pos is None and t > t1:
            break
    return T


TT = {v: trades(m) for v, m in VER.items()}
need = sorted(set(d[i] for v in TT for i, _ in TT[v]) | set(d[x] for v in TT for _, x in TT[v]))
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(need)).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
P(f"trades: " + ", ".join(f"{v} {len(x)}" for v, x in TT.items()) + f" | call quotes {len(Q):,} on {Q.index.get_level_values(0).nunique()} dates")


def price(i, x):
    dt, dx, spot = d[i], d[x], c[i]
    try:
        day = Q.loc[dt]
    except KeyError:
        return None
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= 21)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - 0.99 * spot))])
    if abs(K - 0.99 * spot) > 2.0:
        return None
    ea = float(ch.loc[K, "ask"])
    try:
        xb = float(Q.loc[(dx, ex, K), "bid"])
    except KeyError:
        return None
    if not np.isfinite(xb):
        return None
    return dict(signal=dt, exit=dx, expiry=ex, K=K, ask=ea, bid=xb, r=(xb - ea - 2 * COMM_O) / ea, share=ac[x] / ac[i] - 1 - COMM / c[i])


RES = {}
for v, lst in TT.items():
    T = pd.DataFrame([p for p in (price(i, x) for i, x in lst) if p]); T.to_csv(os.path.join(OUTD, f"optB_partAD_calls_{v.replace('.', '')}_v1.csv"), index=False)
    RES[v] = {}
    P(f"\n{v}")
    for nm, a, b in (("2016-2019", "2016-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2016-01-01", "2025-12-31")):
        g = T[(T.signal >= a) & (T.signal <= b)]; nall = sum(a <= d[i] <= b for i, _ in lst)
        s = dict(n=int(len(g)), skipped=int(nall - len(g)), win=round(float((g.r > 0).mean() * 100), 1), mean=round(float(g.r.mean() * 100), 2), median=round(float(g.r.median() * 100), 2),
                 worst=round(float(g.r.min() * 100), 1), shares=round(float(g.share.mean() * 100), 3))
        for f in (0.10, 0.25):
            eq, pk, dd = 1.0, 1.0, 0.0
            for r in g.r.values:
                eq *= 1 + f * r; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
            s[f"end_{int(f * 100)}"] = round(10000 * eq); s[f"drop_{int(f * 100)}"] = round(dd * 100, 1)
        RES[v][nm] = s
        P(f"   {nm}: n {s['n']:3d} (skipped {s['skipped']}) | winners {s['win']:5.1f}% | mean {s['mean']:+6.2f}% of premium | median {s['median']:+6.2f}% | worst {s['worst']:+6.1f}%"
          f" | shares {s['shares']:+.2f}% | $10k at 10%: ${s['end_10']:,} (drop {s['drop_10']}%) | at 25%: ${s['end_25']:,} (drop {s['drop_25']}%)")
P("\nREADING (fixed): better = mean on premium higher in both halves AND $10k path at 25% ends higher (whole span)")
for a, b in (("v1.0", "v1.1"), ("v1.1", "v1.2")):
    ok = all(RES[b][h]["mean"] > RES[a][h]["mean"] for h in ("2016-2019", "2020-2025")) and RES[b]["all"]["end_25"] > RES[a]["all"]["end_25"]
    RES[f"{b} vs {a}"] = bool(ok); P(f"   {b} vs {a}: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAD_result_v1.json"), "w"), indent=1)
P("\ndone")
