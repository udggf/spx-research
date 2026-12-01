"""Best-case check (review step 4; DESCRIPTIVE, subset chosen after outcomes): option returns of the owner's FIRST regular-hours moomoo entry of
the day vs later entries, on cycle 28's priced trades. LOCAL ONLY, totals only. Definition logged 1 Dec 2026 23:40 AEST before this ran."""
import sys, io, contextlib, numpy as np, pandas as pd
sys.argv = [sys.argv[0]]; src = open("cycle28_owner_entries_exit_v2.py").read().split("if COVERAGE: sys.exit(0)")[0]
a = "# ---- SPY 1-minute closes"; assert src.count(a) == 1
src = src.replace(a, 'P["fod"] = P.groupby(["src", "date"]).m.rank(method="first") == 1\n' + a)
b = "out = dict(date=d, src=r.src,"; assert src.count(b) == 1; src = src.replace(b, "out = dict(date=d, fod=r.fod, src=r.src,")
with contextlib.redirect_stdout(io.StringIO()): exec(src)


def ct(x, days):
    x = pd.Series(np.asarray(x, float), index=days).dropna()
    if len(x) < 5: return np.nan, np.nan, len(x)
    dev = (x - x.mean()).groupby(level=0).sum(); se = np.sqrt((dev ** 2).sum()) / len(x)
    return x.mean() * 100, x.mean() / se, len(x)


for name, g in (("moomoo FIRST of day", R[(R.src == "moomoo") & R.fod]), ("moomoo later", R[(R.src == "moomoo") & ~R.fod]),
                ("IBKR FIRST of day", R[(R.src == "IBKR") & R.fod]), ("IBKR later", R[(R.src == "IBKR") & ~R.fod])):
    print(f"{name:<20} n {len(g):3d} on {g.date.nunique():3d} days | " + " | ".join(
        "{} {:+.1f}% (t {:+.2f})".format(lab, *ct(g[c], g.date.values)[:2]) for c, lab in (("e1", "+5m"), ("e2", "+10m"), ("e3", "rule"), ("e4", "his exit")))
          + f" | $ first lot: rule {np.nansum(g.e3 * g.p_in * 100 * g.qty):+,.0f}, his {np.nansum(g.e4 * g.p_in * 100 * g.qty):+,.0f}")
