"""OPT-B Part AL: SPY held all the time + extra exposure during dip-buy trades, 1994-2026 (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md,
Part AL). Laptop.  python -I -X utf8 optB_partAL_overlay_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); HALFC = 0.0045
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, ac, book, two, skip12, ex5 = G["d"], G["c"], G["ac"], G["book"], G["two"], G["skip12"], G["ex5"]
n = len(d); dates = pd.to_datetime(pd.Series(d)); gap = np.r_[0, (dates.diff().dt.days.values[1:])]
VER = {"v1.0": book, "v1.1": book & ~two, "v1.2": book & ~two & ~skip12}


def in_trade(mask):
    """1 on days the dip-buy position is held overnight INTO the next day (from signal close to exit close)."""
    held = np.zeros(n, bool); pos = None
    for t in range(n):
        done = False
        if pos is not None and t > pos and ex5[t]:
            pos = None; done = True
        if pos is None and not done and mask[t]:
            pos = t
        held[t] = pos is not None
    return held


HELD = {v: in_trade(m) for v, m in VER.items()}
r = np.r_[0.0, ac[1:] / ac[:-1] - 1]                                    # total-return daily return (close to close)


def run(expo, R, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (dates[t1] - dates[t0]).days / 365.25
    eq, pk, dd, E, yr_eq = 1.0, 1.0, 0.0, [], {}
    for t in range(t0 + 1, t1 + 1):
        x = expo[t - 1]                                                     # exposure set at the previous close
        eq *= 1 + x * r[t] - max(x - 1, 0) * R * gap[t] / 365
        if expo[t] != expo[t - 1]:
            eq *= 1 - abs(expo[t] - expo[t - 1]) * HALFC / c[t]
        pk = max(pk, eq); dd = max(dd, 1 - eq / pk); yr_eq[d[t][:4]] = eq
    ys = sorted(yr_eq); prev = 1.0; yrets = {}
    for y in ys:
        yrets[y] = yr_eq[y] / prev - 1; prev = yr_eq[y]
    return dict(cagr=round((eq ** (1 / yrs) - 1) * 100, 2), drop=round(dd * 100, 1), worst_year=round(min(yrets.values()) * 100, 1),
                borrowed=round(float((expo[t0:t1 + 1] > 1).mean() * 100), 1))


LINES = {"H hold SPY": np.ones(n)}
for v, k in (("v1.0", "O1"), ("v1.1", "O2"), ("v1.2", "O3")):
    LINES[f"{k} SPY + 1.0 extra in {v} trades"] = 1 + HELD[v].astype(float)
for v, k in (("v1.1", "O2h"), ("v1.2", "O3h")):
    LINES[f"{k} SPY + 0.5 extra in {v} trades"] = 1 + 0.5 * HELD[v].astype(float)
PER = (("P1 1994-2007", "1994-01-03", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("All 1994-2026", "1994-01-03", "2026-11-20"))
RES = {}
for R in (0.0, 0.03, 0.06):
    P(f"\n=== borrowing at {R * 100:.0f}% a year")
    for lab, ex in LINES.items():
        RES[f"{lab} | {R}"] = {nm: run(ex, R, lo, hi) for nm, lo, hi in PER}
        s = RES[f"{lab} | {R}"]
        P(f"   {lab:34s} " + " | ".join(f"{nm.split()[0]} {s[nm]['cagr']:+6.2f}%" for nm, _, _ in PER[:4])
          + f" | ALL {s['All 1994-2026']['cagr']:+6.2f}% drop {s['All 1994-2026']['drop']:4.1f}% worst yr {s['All 1994-2026']['worst_year']:+5.1f}% borrowed {s['All 1994-2026']['borrowed']:4.1f}% of days")
P("\nREADING (fixed, R = 6%): beats holding = CAGR above H in all four periods AND whole-span drop <= 1.2 x H's")
H = RES["H hold SPY | 0.06"]
for lab in list(LINES)[1:]:
    s = RES[f"{lab} | 0.06"]; ok = all(s[p]["cagr"] > H[p]["cagr"] for p in [x[0] for x in PER[:4]]) and s["All 1994-2026"]["drop"] <= 1.2 * H["All 1994-2026"]["drop"]
    s["beats_hold"] = bool(ok)
    P(f"   {lab:34s} periods above H: {sum(s[p]['cagr'] > H[p]['cagr'] for p in [x[0] for x in PER[:4]])}/4 | drop {s['All 1994-2026']['drop']}% vs limit {1.2 * H['All 1994-2026']['drop']:.1f}% -> BEATS: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAL_result_v1.json"), "w"), indent=1)
P("\ndone")
