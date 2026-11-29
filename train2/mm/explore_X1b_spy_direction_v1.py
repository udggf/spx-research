"""EXPLORATION X1b (exploratory, not pre-registered): do the call / put models' best moments show in SPY's own move to 15:55?
Reads X1_rows_v1.parquet (out-of-sample scores of the 69-input models, 5-minute grid, 2016-2023). Usage: python -I explore_X1b_spy_direction_v1.py ~/mm
"""
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]
D = pd.read_parquet(f"{MM}/out/X1/X1_rows_v1.parquet")
D["bp"] = D.spy_to_close * 1e4
YEARS = sorted(D.year.unique()); ud = np.array(sorted(D.date.unique())); dix = D.date.map({d: i for i, d in enumerate(ud)}).values
BOOT = np.random.default_rng(3).integers(0, len(ud), (2000, len(ud)))
P = lambda *a: print(*a, flush=True)  # noqa: E731


def ci(vals, rows):
    s = np.bincount(dix[rows], weights=vals, minlength=len(ud)); c = np.bincount(dix[rows], minlength=len(ud)).astype(float)
    num = s[BOOT].sum(1); den = c[BOOT].sum(1); b = num[den > 0] / den[den > 0]
    return np.percentile(b, [2.5, 97.5])


def line(msk, label, sign=1.0):
    rows = np.where(msk & np.isfinite(D.bp.values))[0]
    if len(rows) < 30:
        return f"{label:<58} n {len(rows)}"
    v = sign * D.bp.values[rows]; lo, hi = ci(v, rows); y = D.year.values[rows]
    by = {yy: v[y == yy].mean() for yy in YEARS if (y == yy).any()}
    dm = pd.Series(v).groupby(D.date.values[rows]).mean()
    return (f"{label:<58} n {len(rows):>6} on {len(dm):>4} days | mean {v.mean():+6.1f} bp [{lo:+.1f}, {hi:+.1f}] | right direction {float((v > 0).mean()):.3f} | "
            f"mean of day means {dm.mean():+.1f} bp, days right {float((dm > 0).mean()):.3f} | positive years {sum(x > 0 for x in by.values())}/{len(by)} | "
            + " ".join(f"{yy[2:]}:{x:+.0f}" for yy, x in by.items()))


for sd, sign in (("call", 1.0), ("put", -1.0)):
    p = D[f"p_{sd}"].values; ok = np.isfinite(p) & np.isfinite(D.bp.values)
    t5 = np.zeros(len(D), bool); t10 = np.zeros(len(D), bool); b10 = np.zeros(len(D), bool)
    for yy in YEARS:
        m = ok & (D.year.values == yy)
        t5 |= m & (p >= np.quantile(p[m], 0.8)); t10 |= m & (p >= np.quantile(p[m], 0.9)); b10 |= m & (p <= np.quantile(p[m], 0.1))
    n90 = ok & (p >= D[f"{sd}_thr90"].values); n80 = ok & (p >= D[f"{sd}_thr80"].values)
    P(f"\n=== SPY's move from the entry minute to 15:55, in the direction of a {sd} (basis points; 1 bp = 0.01%), by the {sd} model's score")
    P(line(ok, "every decision", sign)); P(line(t5, "top fifth (within the year)", sign)); P(line(t10, "top tenth (within the year)", sign))
    P(line(n80, "above the training years' 80th percentile", sign)); P(line(n90, "above the training years' 90th percentile", sign)); P(line(b10, "lowest tenth", sign))
    for nm, m in (("80th", n80), ("90th", n90)):
        F1 = D[m & (D.minute <= 899)].sort_values(["date", "minute"]).groupby("date").head(1).index.values
        P(line(np.isin(np.arange(len(D)), F1), f"ONE A DAY: first signal above the {nm} pct", sign))
    vr = D.vix_rank.values; v1, v2 = np.nanquantile(vr, [1 / 3, 2 / 3])
    for lab, m in (("VIX rank low third", vr < v1), ("VIX rank middle third", (vr >= v1) & (vr < v2)), ("VIX rank high third", vr >= v2)):
        P(line(n90 & m, f"   above the 90th pct, {lab}", sign))
both = np.isfinite(D.p_call.values) & np.isfinite(D.p_put.values)
c90 = both & (D.p_call.values >= D.call_thr90.values); p90 = both & (D.p_put.values >= D.put_thr90.values)
P(f"\noverlap: call signal on {int(c90.sum())} decisions, put signal on {int(p90.sum())}, both at once on {int((c90 & p90).sum())}")
P(line(c90 & ~p90, "call signal only: SPY move to 15:55")); P(line(p90 & ~c90, "put signal only: SPY move to 15:55 (plain, not sign-flipped)"))
