"""OPT-B Part F: the FULL frozen Layer 1 (four states: rule A swing structure + rule B break of structure) on the dip-buy rule
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part F). Runs on train2 after optB_scrutiny_v1.py (reads its stitched files).
python -I optB_partF_layer1_full_v1.py <mm dir> <fwdB dir>
"""
import json
import sys

import numpy as np
import pandas as pd

MM, FWD = sys.argv[1], sys.argv[2]
OUT = f"{MM}/out/optB"; CUT = "2026-07-09"; COMM = 0.009
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
P = lambda *a: print(*a, flush=True)  # noqa: E731

src = open(f"{FWD}/playbook_B_v1.py", encoding="utf-8").read().replace('"2015-01-01"', '"1993-01-01"').splitlines()
cutl = next(i for i, ln in enumerate(src) if ln.startswith("W = World()"))
G = {"__name__": "playbook_B_v1_defs", "__file__": f"{FWD}/playbook_B_v1.py"}
argv0 = sys.argv; sys.argv = ["x", f"{OUT}/stitched_daily.csv", f"{FWD}/data/VIX_History.csv", f"{OUT}/stitched_div.csv", OUT]
exec(compile("\n".join(src[:cutl]), "playbook_B_v1.py", "exec"), G); W = G["World"](CUT); sys.argv = argv0
n, d, c, ac = W.n, W.dates, W.c, W.ac
ST4, _ = G["layer1"](W.ah, W.al, W.ac, 3)                       # frozen Layer 1, daily N = 3: +2 / +1 / -1 / -2 (0 before the first break)
A = W.ruleA                                                     # rule A alone, as Parts C and E
assert ((ST4 == 2) <= (A == 1)).all() and ((ST4 == -2) <= (A == -1)).all(), "four-state does not nest rule A"
B_up = ST4 > 0
NM4 = {2: "confirmed UP", 1: "new UP", -1: "new DOWN", -2: "confirmed DOWN", 0: "no break yet"}
mu252 = pd.Series(W.rtr).rolling(252, min_periods=200).mean().values
base = (np.nan_to_num(W.cum, nan=1e9) < 35) & (np.nan_to_num(ac - W.sma200, nan=-1.0) > 0)
ex = np.nan_to_num(ac - W.sma5, nan=-1.0) > 0
DT = pd.to_datetime(pd.Series(d))


def trades(mask, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); pos = None; R = []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos and ex[t]:
            i = pos; raw = (c[t] + float(W.Dv[i + 1:t + 1].sum()) - c[i] - COMM) / c[i]
            R.append(dict(entry_date=d[i], exit_date=d[t], i=i, x=t, raw=raw, exc=raw - (t - i) * mu252[i], s4=int(ST4[i]), sA=int(A[i]))); pos = None; done = True
        if pos is None and not done and mask[t] and t < t1:
            pos = t
    yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    return pd.DataFrame(R), yrs


def summ(g, yrs, w=None):
    if not len(g):
        return dict(trades=0, winners=None, mean=None, E=0.0, E_per_100=None, worst=None, total=0.0, largest_drop=0.0)
    w = np.ones(len(g)) if w is None else w
    r, e = w * g.raw.values, w * g.exc.values; eq, pk, dd = 1.0, 1.0, 0.0
    for (i, x), wi in zip(zip(g.i.values, g.x.values), w):
        if wi == 0:
            continue
        for t in range(i + 1, x + 1):
            eq *= 1 + wi * (ac[t] / ac[t - 1] - 1); pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
        eq *= 1 - wi * COMM / c[i]
    E = float(e.sum() * 100 / yrs); avg = float(w.mean())
    return dict(trades=int(len(g)), winners=round(float((g.raw > 0).mean() * 100), 1), mean=round(float(g.raw.mean() * 100), 3), E=round(E, 2),
                E_per_100=round(E / avg, 2) if avg > 0 else None, worst=round(float(r.min() * 100), 2), total=round(float((np.prod(1 + r) - 1) * 100), 1), largest_drop=round(dd * 100, 1))


RES = {"by_state": {}, "lines": {}}; BOOK = {}
for nm, lo, hi in PER:
    BOOK[nm] = trades(base, lo, hi)
ALL = pd.concat([BOOK[nm][0].assign(period=nm) for nm, _, _ in PER], ignore_index=True)
ALL.drop(columns=["i", "x"]).assign(state4=ALL.s4.map(NM4)).to_csv(f"{OUT}/optB_partF_trades_with_state4_v1.csv", index=False)
P(f"book rule's trades: {len(ALL)} | four-state at entry over all days 1994 - Jul 2026: " +
  str({NM4[k]: round(float((ST4[250:] == k).mean() * 100)) for k in (2, 1, -1, -2, 0)}) + "%")
P(f"rule A UP vs four-state on the trades: " + str(pd.crosstab(ALL.sA.map({1: "A up", 0: "A shaking", -1: "A down"}), ALL.s4.map(NM4)).to_dict()))

P("\nTHE BOOK RULE'S TRADES BY FULL LAYER 1 STATE AT ENTRY")
for nm, lo, hi in list(PER) + [("ALL 1994 - Jul 2026", None, None)]:
    g = ALL if lo is None else ALL[ALL.period == nm]; parts = []; RES["by_state"][nm] = {}
    for k in (2, 1, -1, -2):
        s = g[g.s4 == k]; v = dict(trades=int(len(s)), winners=round(float((s.raw > 0).mean() * 100), 1) if len(s) else None, mean=round(float(s.raw.mean() * 100), 3) if len(s) else None,
                                   sum_of_losses=round(float(s.raw[s.raw < 0].sum() * 100), 1)); RES["by_state"][nm][NM4[k]] = v
        parts.append(f"{NM4[k]} n {v['trades']:3d} win {v['winners']} mean {(v['mean'] if v['mean'] is not None else float('nan')):+.2f}%")
    P(f"  {nm:20s} " + " | ".join(parts))

LINES = (("Book rule (every signal)", base, None), ("F1 gate: confirmed UP only", base & (ST4 == 2), None), ("F2 gate: rule B up (confirmed or new UP)", base & B_up, None),
         ("Rule A UP only (Part C's C1, for comparison)", base & (A == 1), None), ("F3 size: 100% when rule B up, 50% otherwise", base, "size"))
P("\nGATES AND SIZE (E = edge a year, % of the account; E per 100 = per 100% of average trade size)")
for lab, mask, kind in LINES:
    RES["lines"][lab] = {}
    P(f"  {lab}")
    for nm, lo, hi in PER:
        if kind == "size":
            g, yrs = BOOK[nm]; s = summ(g, yrs, np.where(g.s4.values > 0, 1.0, 0.5))
        else:
            g, yrs = trades(mask, lo, hi); s = summ(g, yrs)
        RES["lines"][lab][nm] = s
        P(f"     {nm:18s} trades {s['trades']:3d} | winners {s['winners']}% | mean {(s['mean'] if s['mean'] is not None else float('nan')):+.2f}% | E {s['E']:+6.2f} | "
          f"E per 100 {(s['E_per_100'] if s['E_per_100'] is not None else float('nan')):+6.2f} | total {s['total']:+6.1f}% | worst {s['worst']}% | largest drop {s['largest_drop']}%")
bk = RES["lines"]["Book rule (every signal)"]
for lab, _, kind in LINES[1:]:
    key = "E_per_100" if kind == "size" else "E"
    b = all((RES["lines"][lab][nm][key] or -1e9) > bk[nm][key] for nm, _, _ in PER); RES["lines"][lab]["better_in_all_four"] = bool(b)
    P(f"  READING {lab}: {key} above the book rule's in all four periods: {b}")

P("\nTHE 20 WORST TRADES WITH BOTH READINGS")
for x in ALL.sort_values("raw").head(20).itertuples():
    P(f"  {x.entry_date} -> {x.exit_date} {x.raw * 100:+6.2f}%  rule A {({1: 'UP', 0: 'shaking', -1: 'DOWN'})[x.sA]:8s} full Layer 1 {NM4[x.s4]}")
for k in (10, 20, 40):
    w = ALL.sort_values("raw").head(k); b = ALL.sort_values("raw", ascending=False).head(k)
    P(f"  worst {k}: rule B down {int((w.s4 < 0).sum())} | best {k}: rule B down {int((b.s4 < 0).sum())}   (rule B down on {float((ALL.s4 < 0).mean() * 100):.0f}% of all trades)")
json.dump(RES, open(f"{OUT}/optB_partF_result_v1.json", "w"), indent=1)
P("\ndone")
