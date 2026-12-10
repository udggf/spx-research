#!/usr/bin/env python3
"""Power screen: SPY against SPX same-day option price gap per minute (PREREG_2026-12-08_spy-vs-spx-same-minute-price-gap_v1.md). Counts only; no trade result. One run."""
import glob, json, os, sys
import numpy as np, pandas as pd
D = os.path.expanduser("~/mm/in/chain_0dte_rec"); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sxg_results_v1.json"); COMM = 0.013
assert not os.path.exists(OUT), "result exists: one run only"


def load(root, day):
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(D, root, day + "*.parquet")))])
    t = pd.to_datetime(d["ts_recv"], utc=True).dt.tz_convert("America/New_York"); d["m"] = t.dt.hour * 60 + t.dt.minute
    d["k"] = d["symbol"].str[13:].astype(int) / 1000.0; d["cp"] = d["symbol"].str[12]; d["bid"] = np.nan_to_num(d["bid_px_00"].to_numpy(float)); d["ask"] = d["ask_px_00"].to_numpy(float)
    d = d[(d.m >= 575) & (d.m <= 955) & np.isfinite(d.ask) & (d.ask > 0)].sort_values("ts_recv").groupby(["m", "cp", "k"], as_index=False).last()
    return {m: g for m, g in d.groupby("m")}


def side(g):
    c = g[g.cp == "C"].set_index("k"); p = g[g.cp == "P"].set_index("k"); j = c.join(p, lsuffix="c", rsuffix="p", how="inner")
    if len(j) < 5: return None
    dm = (j.bidc + j.askc) / 2 - (j.bidp + j.askp) / 2; k0 = dm.abs().idxmin(); return float(k0 + dm[k0]), c.sort_index(), p.sort_index()


R = {}
for day in sorted({os.path.basename(f)[:10] for f in glob.glob(os.path.join(D, "SPY", "*.parquet"))}):
    A, X = load("SPY", day), load("SPXW", day); rows = []; mins = 0
    for m in sorted(set(A) & set(X)):
        a, x = side(A[m]), side(X[m])
        if a is None or x is None: continue
        mins += 1; Fa, Fx = a[0], x[0]
        for cp, ta, tx in (("C", a[1], x[1]), ("P", a[2], x[2])):
            ta = ta[(ta.index / Fa > 0.985) & (ta.index / Fa < 1.015)]
            if len(tx) < 5 or not len(ta): continue
            mx = tx.index.to_numpy() / Fx; ma = ta.index.to_numpy() / Fa; ok = (ma >= mx.min()) & (ma <= mx.max())
            fair = np.interp(ma, mx, tx.bid.to_numpy() / Fx) * Fa; gap = fair - ta.ask.to_numpy() - COMM
            rows += [(m, cp, float(k), float(v), float(q)) for k, v, q, o in zip(ta.index, gap, ta.ask, ok) if o]
    g = pd.DataFrame(rows, columns=["m", "cp", "k", "gap", "ask"]); pos = g[g.gap > 0]
    R[day] = dict(minutes=mins, quotes_compared=len(g), gaps_above_cost=len(pos), minutes_with_a_gap=int(pos.m.nunique()), median_gap_cents=round(float(pos.gap.median() * 100), 2) if len(pos) else None, p90_gap_cents=round(float(pos.gap.quantile(.9) * 100), 2) if len(pos) else None,
                  calls=int((pos.cp == "C").sum()), puts=int((pos.cp == "P").sum()), median_all_gap_cents=round(float(g.gap.median() * 100), 2), by_hour={int(h): int(n) for h, n in (pos.m // 60).value_counts().sort_index().items()})
    print(day, R[day])
json.dump(R, open(OUT, "w"), indent=1); os.chmod(OUT, 0o444)
