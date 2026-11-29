"""Descriptive arithmetic, no new rule: what Playbook B (dip-buy in an uptrend) and G3 (overnight in an uptrend) earn alone and together
in one account that is never more than 1 x long SPY. Each day is two segments: the night (close to the 09:30 open) and the day session.
G3 holds every night that starts above the 200-day average; B holds from its entry close to its exit close. Together = the union.
Costs: $0.0045 a share each time the account goes from flat to long or back (half of the $0.009 round trip).

python -I diag_playbook_B_plus_G3_combined_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel>
"""
import os
import sys
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "playbook_F_below200_v1.py"), encoding="utf-8").read().splitlines()
cut = next(i for i, ln in enumerate(src) if ln.startswith("W = World(CUT)"))
F = types.ModuleType("playbook_F_defs")
sys.argv = sys.argv[:6] + ["-", "-", "-", os.path.join(HERE, "playbook_combined_out_v1")]
exec(compile("\n".join(src[:cut]), "playbook_F_below200_v1.py", "exec"), F.__dict__)
PANEL = sys.argv[5]; P = F.P; CUT = F.CUT
W = F.World(CUT)
pan = pd.read_parquet(PANEL, columns=["d", "m", "open"]); pan["d"] = pan.d.astype(str); O930 = pan[pan.m == 570].set_index("d").open.to_dict(); del pan
mB = (W.cum < 35) & (W.ac > W.sma200); up = np.isfinite(W.sma200) & (W.ac > W.sma200)


def run(lo, hi):
    t0, t1 = W.span(lo, hi); n = t1 - t0
    holdB = np.zeros(W.n, bool)                                               # B is long from the close of day t into t+1
    for b in F.simulate(W, mB, 1, t0, t1):
        holdB[W.ix[b["entry_date"]]:W.ix[b["exit_date"]]] = True
    out = {}
    for name, night_on, day_on in (("G3 alone", up, np.zeros(W.n, bool)), ("B alone", holdB, holdB), ("B + G3 together", up | holdB, holdB), ("SPY held all the time", np.ones(W.n, bool), np.ones(W.n, bool))):
        eq, peak, dd, state, switches, seg_on = 1.0, 1.0, 0.0, False, 0, 0
        yearly = {}
        for t in range(t0, t1):
            o1 = float(O930.get(W.dates[t + 1], W.o[t + 1])); c0, c1, dv = W.c[t], W.c[t + 1], W.Dv[t + 1]
            for on, r, px in ((bool(night_on[t]), (o1 + dv - c0) / c0, c0), (bool(day_on[t]), (c1 - o1) / o1, o1)):
                y0 = eq
                if on != state:
                    eq *= 1 - 0.0045 / px; switches += 1; state = on
                if on:
                    eq *= 1 + r; seg_on += 1
                peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
                yearly[W.yr[t + 1]] = yearly.get(W.yr[t + 1], 1.0) * eq / y0
        yrs = (pd.Timestamp(W.dates[t1]) - pd.Timestamp(W.dates[t0])).days / 365.25
        out[name] = dict(total=(eq - 1) * 100, per_year=(eq ** (1 / yrs) - 1) * 100, drawdown=dd * 100, exposed=seg_on / (2 * n) * 100, switches_a_year=switches / yrs,
                         by_year={y: round((v - 1) * 100, 1) for y, v in yearly.items()})
    return out


for per, (lo, hi) in (("TEST 2016-2023", F.TEST), ("CHECK 2024-01 .. 2026-07", F.CHECK)):
    P(f"\n{per}")
    for name, s in run(lo, hi).items():
        P(f"  {name:22s} total {s['total']:+7.1f}% | {s['per_year']:+5.1f}% a year | largest drawdown {s['drawdown']:4.1f}% | in the market {s['exposed']:4.1f}% of the time | {s['switches_a_year']:.0f} entries or exits a year")
        P(f"      by year {s['by_year']}")
