"""OPT-B Part AM (from Part AL): base in SPY only above the 200-day average + dip-buy extra (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md,
Part AM). Laptop.  python -I -X utf8 optB_partAM_trend_overlay_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); HALFC = 0.0045
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAL_overlay_v1.py"), encoding="utf-8").read().split("LINES = {")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "partAL_prep", "exec"), G); sys.argv = argv0
d, ac, HELD, run, dates, n = G["d"], G["ac"], G["HELD"], G["run"], G["dates"], G["n"]
sma200 = pd.Series(ac).rolling(200).mean().values; base = np.nan_to_num(ac > sma200, nan=0).astype(float)
LINES = {"H hold SPY": np.ones(n), "O3 SPY + 1.0 extra in v1.2 trades": 1 + HELD["v1.2"].astype(float), "T SPY above 200-day only": base,
         "TO2 trend base + 1.0 extra in v1.1 trades": base + HELD["v1.1"].astype(float), "TO3 trend base + 1.0 extra in v1.2 trades": base + HELD["v1.2"].astype(float)}
t0 = int(np.argmax(d >= "1994-01-03"))
P(f"trend switches a year: {np.abs(np.diff(base[t0:])).sum() / ((dates.iloc[-1] - dates.iloc[t0]).days / 365.25):.1f}; days in SPY (trend base) {base[t0:].mean() * 100:.0f}%")
PER = (("P1 1994-2007", "1994-01-03", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("All 1994-2026", "1994-01-03", "2026-11-20"))
RES = {}
for R in (0.0, 0.06):
    P(f"\n=== borrowing at {R * 100:.0f}% a year")
    for lab, ex in LINES.items():
        s = RES[f"{lab} | {R}"] = {nm: run(ex, R, lo, hi) for nm, lo, hi in PER}
        P(f"   {lab:42s} " + " | ".join(f"{nm.split()[0]} {s[nm]['cagr']:+6.2f}% (drop {s[nm]['drop']:4.1f}%)" for nm, _, _ in PER[:4])
          + f" | ALL {s['All 1994-2026']['cagr']:+6.2f}% drop {s['All 1994-2026']['drop']:4.1f}% worst yr {s['All 1994-2026']['worst_year']:+5.1f}%")
o3, to3 = RES["O3 SPY + 1.0 extra in v1.2 trades | 0.06"]["All 1994-2026"], RES["TO3 trend base + 1.0 extra in v1.2 trades | 0.06"]["All 1994-2026"]
ok = to3["drop"] <= 2 / 3 * o3["drop"] and to3["cagr"] >= o3["cagr"] - 1.5
RES["verdict"] = dict(preferred=bool(ok))
P(f"\nREADING (fixed, R = 6%): TO3 preferred over O3 = drop <= 2/3 of O3's AND CAGR >= O3's - 1.5 points\n   TO3 CAGR {to3['cagr']}% drop {to3['drop']}% vs O3 CAGR {o3['cagr']}% drop {o3['drop']}% -> PREFERRED: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAM_result_v1.json"), "w"), indent=1)
P("\ndone")
