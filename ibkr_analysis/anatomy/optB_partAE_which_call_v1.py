"""OPT-B Part AE: which call to buy for the v1.1 dip (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AE). Laptop.
python -I -X utf8 optB_partAE_which_call_v1.py <anatomy dir> <option parquet>
Same trades, data, costs and skip rule as Part AD; only the strike and the minimum days to expiry change.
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
d, c, ac, book, two, ex5 = G["d"], G["c"], G["ac"], G["book"], G["two"], G["ex5"]
v11 = book & ~two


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


LINES = {"C1 0.99 x, >=21d": (0.99, 21), "C2 0.97 x, >=21d": (0.97, 21), "C3 1.01 x, >=21d": (1.01, 21),
         "C4 0.99 x, >=45d": (0.99, 45), "C5 0.97 x, >=45d": (0.97, 45), "C6 0.95 x, >=45d": (0.95, 45)}
TR = trades(v11)
need = sorted(set(d[i] for i, _ in TR) | set(d[x] for _, x in TR))
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask", "delta"],
                                               filter=(ds.field("right") == "call") & ds.field("date").isin(need)).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
P(f"v1.1 trades {len(TR)} | call quotes {len(Q):,}")


def price(i, x, mult, mind):
    dt, dx, spot = d[i], d[x], c[i]
    try:
        day = Q.loc[dt]
    except KeyError:
        return None
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > 2.0:
        return None
    ea = float(ch.loc[K, "ask"])
    try:
        xb = float(Q.loc[(dx, ex, K), "bid"])
    except KeyError:
        return None
    if not np.isfinite(xb):
        return None
    return dict(signal=dt, exit=dx, expiry=ex, K=K, ask=ea, bid=xb, delta=float(ch.loc[K, "delta"]), r=(xb - ea - 2 * COMM_O) / ea,
                share=ac[x] / ac[i] - 1 - COMM / c[i])


RES = {}
for lab, (mult, mind) in LINES.items():
    T = pd.DataFrame([p for p in (price(i, x, mult, mind) for i, x in TR) if p]); T.to_csv(os.path.join(OUTD, f"optB_partAE_{lab.split()[0]}_v1.csv"), index=False)
    RES[lab] = {}
    P(f"\n{lab}")
    for nm, a, b in (("2016-2019", "2016-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2016-01-01", "2025-12-31")):
        g = T[(T.signal >= a) & (T.signal <= b)]; nall = sum(a <= d[i] <= b for i, _ in TR)
        s = dict(n=int(len(g)), skipped=int(nall - len(g)), win=round(float((g.r > 0).mean() * 100), 1), mean=round(float(g.r.mean() * 100), 2),
                 median=round(float(g.r.median() * 100), 2), worst=round(float(g.r.min() * 100), 1), delta=round(float(g.delta.mean()), 2), ask=round(float(g.ask.mean()), 2))
        for f in (0.10, 0.25):
            eq, pk, dd = 1.0, 1.0, 0.0
            for r in g.r.values:
                eq *= 1 + f * r; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
            s[f"end_{int(f * 100)}"] = round(10000 * eq); s[f"drop_{int(f * 100)}"] = round(dd * 100, 1)
        RES[lab][nm] = s
        P(f"   {nm}: n {s['n']:3d} (skipped {s['skipped']}) | winners {s['win']:5.1f}% | mean {s['mean']:+6.2f}% of premium | median {s['median']:+6.2f}% | worst {s['worst']:+6.1f}%"
          f" | delta {s['delta']:.2f} | avg ask ${s['ask']:.2f} | $10k at 10%: ${s['end_10']:,} (drop {s['drop_10']}%) | at 25%: ${s['end_25']:,} (drop {s['drop_25']}%)")
P("\nREADING (fixed): preferred over C1 = $10k path at 10% ends higher in BOTH halves AND whole-span drop at 10% no larger than C1's")
ref = RES["C1 0.99 x, >=21d"]
for lab in list(LINES)[1:]:
    r = RES[lab]; ok = all(r[h]["end_10"] > ref[h]["end_10"] for h in ("2016-2019", "2020-2025")) and r["all"]["drop_10"] <= ref["all"]["drop_10"]
    RES[lab]["preferred"] = bool(ok)
    P(f"   {lab}: ends ${r['2016-2019']['end_10']:,} / ${r['2020-2025']['end_10']:,} vs ${ref['2016-2019']['end_10']:,} / ${ref['2020-2025']['end_10']:,}"
      f" | drop {r['all']['drop_10']}% vs {ref['all']['drop_10']}% -> PREFERRED: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAE_result_v1.json"), "w"), indent=1)
P("\ndone")
