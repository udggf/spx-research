"""OPT-B Part AP: dip-buy calls only below the daily lower Bollinger band (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AP). Laptop.
py -3.14 -I -X utf8 optB_partAP_bb_calls_v1.py <anatomy dir> <spy option parquet>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAN_bigday_calls_v1.py"), encoding="utf-8").read().split("# ---- supporting check")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "partAN_prep", "exec"), G); sys.argv = argv0
d, c, ac, VER, trades, B0 = G["d"], G["c"], G["ac"], G["VER"], G["trades"], G["B0"]
ma20, sd20 = pd.Series(ac).rolling(20).mean().values, pd.Series(ac).rolling(20).std(ddof=0).values
BB = B0(ac < ma20 - 2 * sd20)

PER = (("P1", "1994-01-03", "2007-12-31"), ("P2", "2008-01-01", "2015-12-31"), ("P3", "2016-01-01", "2023-12-31"), ("P4", "2024-01-01", "2026-11-20"))
P("SUPPORTING CHECK (shares 1994-2026): mean SPY return a trade, band signals vs the version's other signals")
SUP = {}
for v, m in VER.items():
    T = trades(m, "1994-01-03", "2026-11-20"); row = {}
    for nm, lo, hi in PER:
        b = [ac[x] / ac[i] - 1 - COMM / c[i] for i, x in T if lo <= d[i] <= hi and BB[i]]
        o = [ac[x] / ac[i] - 1 - COMM / c[i] for i, x in T if lo <= d[i] <= hi and not BB[i]]
        row[nm] = (round(float(np.mean(b) * 100), 2) if b else None, len(b), round(float(np.mean(o) * 100), 2) if o else None, len(o))
    SUP[v] = row
    P(f"   {v}: " + " | ".join(f"{nm} band {r[0]}% (n {r[1]}) vs other {r[2]}% (n {r[3]})" for nm, r in row.items()))

MASKS = {}
for v, m in VER.items():
    MASKS[f"{v} | all"] = m; MASKS[f"{v} | BB"] = m & BB
TT = {k: trades(m, "2014-01-02", "2025-12-23") for k, m in MASKS.items()}
need = set()
for k in TT:
    for i, x in TT[k]:
        need |= set(d[i:min(x + 1, i + 40)])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"],
                                               filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
qd = set(Q.index.get_level_values(0).unique())
P("\ntrades 2014-2025: " + ", ".join(f"{k} {len(x)}" for k, x in TT.items()))


def price(i, x, mult, mind):
    dt, spot = d[i], c[i]
    if dt not in qd:
        return None
    day = Q.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > max(2.0, 0.006 * spot):
        return None
    ea = ch.loc[K, "ask"]; ea = float(ea.iloc[0]) if isinstance(ea, pd.Series) else float(ea)
    xd = d[x]
    if xd > ex:
        cand = [z for z in d[i + 1:x + 1] if z <= ex]
        if not cand:
            return None
        xd = cand[-1]
    try:
        xb = Q.loc[(xd, ex, K), "bid"]; xb = float(xb.iloc[0]) if isinstance(xb, pd.Series) else float(xb)
    except KeyError:
        return None
    return dict(signal=dt, exit=xd, K=K, ask=ea, bid=xb, r=(xb - ea - 2 * CO) / ea) if np.isfinite(xb) else None


def path(r, f):
    eq, pk, dd_ = 1.0, 1.0, 0.0
    for v in r:
        eq *= max(1 + f * v, 0.0); pk = max(pk, eq); dd_ = max(dd_, 1 - eq / pk) if pk > 0 else 1.0
    return round(10000 * eq), round(dd_ * 100, 1)


CON = (("1.00x >=7d", 1.00, 7), ("0.99x >=21d", 0.99, 21), ("0.95x >=21d", 0.95, 21))
HALF = (("2014-19", "2014-01-01", "2019-12-31"), ("2020-25", "2020-01-01", "2025-12-31"))
RES, cnt = {}, 0
P("\nmean return on premium a trade (n, winners) per half | account $10k at 10% / 25% (drop)")
for clab, m, md in CON:
    for v in VER:
        rows = {}
        for lab in ("all", "BB"):
            T = pd.DataFrame([p for p in (price(i, x, m, md) for i, x in TT[f"{v} | {lab}"]) if p]); rows[lab] = {}
            for nm, a, b in HALF:
                g = T[(T.signal >= a) & (T.signal <= b)] if len(T) else T; rr = g.r.values if len(g) else np.array([])
                s = dict(n=int(len(rr)), mean=round(float(rr.mean() * 100), 2) if len(rr) else None, win=round(float((rr > 0).mean() * 100)) if len(rr) else None)
                s["end_10"], s["drop_10"] = path(rr, 0.10); s["end_25"], s["drop_25"] = path(rr, 0.25)
                rows[lab][nm] = s
        u, b_ = rows["all"], rows["BB"]
        ok = all(b_[h]["n"] >= 10 and b_[h]["mean"] is not None and b_[h]["mean"] > 0 and b_[h]["mean"] > u[h]["mean"] for h in ("2014-19", "2020-25"))
        cnt += ok; RES[f"{v} | {clab}"] = dict(all=u, BB=b_, candidate=bool(ok))
        for lab in ("all", "BB"):
            r = rows[lab]
            P(f"   {v} {clab:12s} {lab:3s} " + " | ".join(f"{nm}: {r[nm]['mean'] if r[nm]['mean'] is not None else float('nan'):+7.2f}% (n {r[nm]['n']:3d}, w {r[nm]['win']}%) "
                                                     f"${r[nm]['end_10']:,} ({r[nm]['drop_10']}%) / ${r[nm]['end_25']:,} ({r[nm]['drop_25']}%)" for nm, _, _ in HALF)
              + (f"  -> CANDIDATE {ok}" if lab == "BB" else ""))
P(f"\nREADING (fixed): candidate in {cnt}/6 cells -> CONFIRMED ON SPY: {cnt >= 4}")
json.dump(dict(support=SUP, cells=RES, confirmed=cnt >= 4), open(os.path.join(OUTD, "optB_partAP_result_v1.json"), "w"), indent=1)
P("done")
