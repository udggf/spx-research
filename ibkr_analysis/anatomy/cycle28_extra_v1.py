"""Cycle 28 extra totals (post-hoc description, NOT a test; LOCAL ONLY, aggregates only): trades a year, dollars on one base (first lot, after commission), by source."""
import sys, numpy as np, pandas as pd
sys.argv = [sys.argv[0]]; src = open("cycle28_owner_entries_exit_v2.py").read().split("if COVERAGE: sys.exit(0)")[0]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(src)
R["yr"] = R.date.str[:4]; R["usd"] = R.p_in * 100 * R.qty
print("trades by year:", R.yr.value_counts().sort_index().to_dict(), "| days by year:", R.groupby("yr").date.nunique().to_dict())
for c in ("e1", "e3", "e4"):
    print(f"{c}: $ first lot after commission {np.nansum(R[c] * R.usd):+,.0f} | by year " + ", ".join(f"{y} {np.nansum(g[c] * g.usd):+,.0f}" for y, g in R.groupby("yr"))
          + " | by source " + ", ".join(f"{s} {np.nansum(g[c] * g.usd):+,.0f} (mean {g[c].mean()*100:+.1f}%)" for s, g in R.groupby("src")))
print(f"median premium ${R.usd.median():,.0f}; median E3 {R.e3.median()*100:+.1f}%; E3 share of trades > +50% {np.mean(R.e3 > .5):.0%}, < -50% {np.mean(R.e3 < -.5):.0%}")
big = R.usd >= R.usd.median(); print(f"E3 mean, larger-than-median premium {R[big].e3.mean()*100:+.1f}% vs smaller {R[~big].e3.mean()*100:+.1f}%")
