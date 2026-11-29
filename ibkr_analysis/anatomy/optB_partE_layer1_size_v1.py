"""OPT-B Part E: Layer 1 (daily trend state) as SIZE on the dip-buy rule's own trades, and what Layer 1 rejects
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part E). Runs on train2 after optB_scrutiny_v1.py (it reads that run's stitched files).
python -I optB_partE_layer1_size_v1.py <mm dir> <fwdB dir>
"""
import json
import sys

import numpy as np
import pandas as pd

MM, FWD = sys.argv[1], sys.argv[2]
OUT = f"{MM}/out/optB"; CUT = "2026-07-09"; COMM, RATE = 0.009, 0.06
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
P = lambda *a: print(*a, flush=True)  # noqa: E731

src = open(f"{FWD}/playbook_B_v1.py", encoding="utf-8").read().replace('"2015-01-01"', '"1993-01-01"').splitlines()
cutl = next(i for i, ln in enumerate(src) if ln.startswith("W = World()"))
G = {"__name__": "playbook_B_v1_defs", "__file__": f"{FWD}/playbook_B_v1.py"}
argv0 = sys.argv; sys.argv = ["x", f"{OUT}/stitched_daily.csv", f"{FWD}/data/VIX_History.csv", f"{OUT}/stitched_div.csv", OUT]
exec(compile("\n".join(src[:cutl]), "playbook_B_v1.py", "exec"), G); W = G["World"](CUT); sys.argv = argv0
n, d, c, ac = W.n, W.dates, W.c, W.ac
mu252 = pd.Series(W.rtr).rolling(252, min_periods=200).mean().values
m = (np.nan_to_num(W.cum, nan=1e9) < 35) & (np.nan_to_num(ac - W.sma200, nan=-1.0) > 0)
ex = np.nan_to_num(ac - W.sma5, nan=-1.0) > 0
DT = pd.to_datetime(pd.Series(d)); LAB = {1: "UP", 0: "SHAKING", -1: "DOWN"}

ROWS = []
for nm, lo, hi in PER:
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); pos = None
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos and ex[t]:
            i = pos; div = float(W.Dv[i + 1:t + 1].sum()); raw = (c[t] + div - c[i] - COMM) / c[i]
            ROWS.append(dict(period=nm, entry_date=d[i], exit_date=d[t], i=i, x=t, hold=t - i, cal=int((DT[t] - DT[i]).days), entry_px=round(float(c[i]), 2), exit_px=round(float(c[t]), 2),
                             raw=raw, exc=raw - (t - i) * mu252[i], state=LAB[int(W.ruleA[i])], vix_prev=round(float(W.vprev[i]), 1), cum_rsi2=round(float(W.cum[i]), 1)))
            pos = None; done = True
        if pos is None and not done and m[t] and t < t1:
            pos = t
T = pd.DataFrame(ROWS); T.drop(columns=["i", "x"]).to_csv(f"{OUT}/optB_partE_trades_with_state_v1.csv", index=False)
P(f"book rule's trades with their Layer 1 state: {len(T)} ({T.groupby('period').size().to_dict()})")

SIZES = (("Flat 100 / 100", 1.0, 1.0), ("E1 130 / 60", 1.3, 0.6), ("E2 100 / 50", 1.0, 0.5), ("Gate 100 / 0 (same trades, others skipped)", 1.0, 0.0))
RES = {}
for nm, lo, hi in PER:
    g = T[T.period == nm]; yrs = (pd.Timestamp(d[int(np.where(d <= hi)[0][-1])]) - pd.Timestamp(d[int(np.argmax(d >= lo))])).days / 365.25
    RES[nm] = {}
    for lab, wu, wo in SIZES:
        w = np.where(g.state.values == "UP", wu, wo); fin = np.maximum(w - 1.0, 0.0) * RATE * g.cal.values / 365.0
        r = w * g.raw.values - fin; e = w * g.exc.values - fin
        eq, pk, dd = 1.0, 1.0, 0.0
        for (i, x), wi, fi in zip(zip(g.i.values, g.x.values), w, fin):
            if wi == 0:
                continue
            for t in range(i + 1, x + 1):
                eq *= 1 + wi * (ac[t] / ac[t - 1] - 1); pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
            eq *= 1 - wi * COMM / c[i] - fi
        avg = float(w.mean()); E = float(e.sum() * 100 / yrs)
        RES[nm][lab] = dict(avg_size=round(avg, 3), E=round(E, 2), E_per_100=round(E / avg, 2) if avg > 0 else None, total_pct=round(float((np.prod(1 + r) - 1) * 100), 1),
                            worst_trade_effect_pct=round(float(r.min() * 100), 2), largest_drop_pct=round(dd * 100, 1))
P("\nPART E: Layer 1 as size (E = edge a year, % of the account; 'per 100' = per 100% of average trade size)")
for lab, _, _ in SIZES:
    P(f"  {lab}")
    for nm, _, _ in PER:
        s = RES[nm][lab]; P(f"     {nm:18s} average size {s['avg_size'] * 100:5.0f}% | E {s['E']:+6.2f} | E per 100 {s['E_per_100']:+6.2f} | total {s['total_pct']:+6.1f}% | worst trade {s['worst_trade_effect_pct']:+6.2f}% | largest drop {s['largest_drop_pct']:4.1f}%")
for lab in ("E1 130 / 60", "E2 100 / 50"):
    b = all(RES[nm][lab]["E_per_100"] > RES[nm]["Flat 100 / 100"]["E_per_100"] for nm, _, _ in PER)
    P(f"  READING {lab}: E per 100 above flat in all four periods: {b} -> {'BETTER (forward-paper line)' if b else 'NO CHANGE'}")
    RES[lab + " better_in_all_four"] = bool(b)

P("\nWHAT LAYER 1 REJECTS (state SHAKING or DOWN at entry)")
T["rej"] = T.state != "UP"; allw = T.sort_values("raw")
for nm, g in list(T.groupby("period", sort=False)) + [("ALL 1994 - Jul 2026", T)]:
    a, r = g[~g.rej], g[g.rej]
    P(f"  {nm:20s} kept (UP) {len(a):3d}: winners {(a.raw > 0).mean() * 100:4.0f}% mean {a.raw.mean() * 100:+.2f}% losers {int((a.raw <= 0).sum()):3d} sum of losses {a.raw[a.raw < 0].sum() * 100:+7.1f}% | "
      f"rejected {len(r):3d}: winners {(r.raw > 0).mean() * 100:4.0f}% mean {r.raw.mean() * 100:+.2f}% losers {int((r.raw <= 0).sum()):3d} sum of losses {r.raw[r.raw < 0].sum() * 100:+7.1f}% sum of gains {r.raw[r.raw > 0].sum() * 100:+7.1f}%")
for k in (10, 20, 40):
    w = allw.head(k); P(f"  of the {k} worst trades: rejected {int(w.rej.sum())}, kept {int((~w.rej).sum())}  (rejected share of ALL trades: {T.rej.mean() * 100:.0f}%)")
for k in (20, 40):
    w = T.sort_values("raw", ascending=False).head(k); P(f"  of the {k} best trades: rejected {int(w.rej.sum())}, kept {int((~w.rej).sum())}")
P("\n  the 20 worst trades of the book rule, with the Layer 1 state at entry:")
for x in allw.head(20).itertuples():
    P(f"     {x.entry_date} -> {x.exit_date} ({x.hold:2d} days) {x.raw * 100:+6.2f}%  {x.state:8s} {'REJECTED' if x.rej else 'kept'}  SPY {x.entry_px} -> {x.exit_px}  VIX {x.vix_prev}")
P("\n  rejected trades that lost more than 1%:")
for x in T[T.rej & (T.raw < -0.01)].sort_values("raw").itertuples():
    P(f"     {x.entry_date} -> {x.exit_date} {x.raw * 100:+6.2f}%  {x.state}")
P("\n  kept (UP) trades that lost more than 1%:")
for x in T[(~T.rej) & (T.raw < -0.01)].sort_values("raw").itertuples():
    P(f"     {x.entry_date} -> {x.exit_date} {x.raw * 100:+6.2f}%  {x.state}")
json.dump(RES, open(f"{OUT}/optB_partE_result_v1.json", "w"), indent=1)
P("\ndone")
