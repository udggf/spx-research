"""Descriptive arithmetic, no new rule (24 Nov 2026, owner: "how can we improve"): the two confirmed rules (Playbook B dip-buy in
an uptrend, G3 overnight in an uptrend) at larger size, and added on top of SPY held all the time. Same engine, dates and prices as
diag_playbook_B_plus_G3_combined_v1.py; its 1 x rows must be reproduced first.

Each day is two segments: the night (close to the 09:30 open) and the day session. A variant is a pair of exposure series, in
multiples of the account (0 = cash, 1 = fully in SPY, 2 = twice the account in SPY).
Costs: $0.0045 a share on every share bought or sold when the multiple changes (half of the $0.009 round trip).
Borrowing: on the part above 1 x, RATE a year for every calendar night held, shown at 0% and at 6% (a high figure for 2016-21,
about right for 2023-25). No interest is credited on idle cash.
The account is set back to its multiple at every change of multiple; in between, the multiple drifts are ignored (arithmetic).

python -I diag_playbook_sizing_overlay_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel>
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
sys.argv = sys.argv[:6] + ["-", "-", "-", os.path.join(HERE, "playbook_sizing_out_v1")]
exec(compile("\n".join(src[:cut]), "playbook_F_below200_v1.py", "exec"), F.__dict__)
PANEL = sys.argv[5]; P = F.P; CUT = F.CUT
W = F.World(CUT)
pan = pd.read_parquet(PANEL, columns=["d", "m", "open"]); pan["d"] = pan.d.astype(str); O930 = pan[pan.m == 570].set_index("d").open.to_dict(); del pan
mB = (W.cum < 35) & (W.ac > W.sma200); up = np.isfinite(W.sma200) & (W.ac > W.sma200)
DT = pd.to_datetime(pd.Series(W.dates))


def run(lo, hi, rate):
    t0, t1 = W.span(lo, hi)
    holdB = np.zeros(W.n, bool)
    for b in F.simulate(W, mB, 1, t0, t1):
        holdB[W.ix[b["entry_date"]]:W.ix[b["exit_date"]]] = True
    z = np.zeros(W.n); one = np.ones(W.n); u = up.astype(float); hb = holdB.astype(float); both = (up | holdB).astype(float)
    variants = (
        ("SPY held all the time (base)", one, one),
        ("Both rules, 1 x", both, hb),
        ("Both rules, 1.5 x", 1.5 * both, 1.5 * hb),
        ("Both rules, 2 x", 2 * both, 2 * hb),
        ("Dip-buy alone, 2 x", 2 * hb, 2 * hb),
        ("SPY always + dip-buy on top", one + hb, one + hb),
        ("SPY always + overnight on top", one + u, one),
        ("SPY always + both on top", one + both, one + hb),
        # added 24 Nov 2026 19:12 AEST (owner: "up to 50% permitted", read as borrowing up to half the account, 1.5 x at most)
        ("SPY + dip-buy on top, HALF", one + 0.5 * hb, one + 0.5 * hb),
        ("SPY + overnight on top, HALF", one + 0.5 * u, one),
        ("SPY + both on top, HALF", one + 0.5 * both, one + 0.5 * hb),
    )
    out = {}
    for name, night, day in variants:
        eq, peak, dd, state, lev_nights, fin_total = 1.0, 1.0, 0.0, 0.0, 0, 0.0
        yearly = {}
        for t in range(t0, t1):
            o1 = float(O930.get(W.dates[t + 1], W.o[t + 1])); c0, c1, dv = W.c[t], W.c[t + 1], W.Dv[t + 1]
            cal = (DT[t + 1] - DT[t]).days
            for e, r, px, is_night in ((float(night[t]), (o1 + dv - c0) / c0, c0, True), (float(day[t]), (c1 - o1) / o1, o1, False)):
                y0 = eq
                if e != state:
                    eq *= 1 - 0.0045 / px * abs(e - state); state = e
                fin = max(e - 1.0, 0.0) * rate * cal / 365.0 if is_night else 0.0
                eq *= 1 + e * r - fin; fin_total += fin; lev_nights += cal if (is_night and e > 1) else 0
                peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
                yearly[W.yr[t + 1]] = yearly.get(W.yr[t + 1], 1.0) * eq / y0
        yrs = (pd.Timestamp(W.dates[t1]) - pd.Timestamp(W.dates[t0])).days / 365.25
        out[name] = dict(total=(eq - 1) * 100, per_year=(eq ** (1 / yrs) - 1) * 100, drawdown=dd * 100, end10k=10000 * eq,
                         borrowed_nights_a_year=lev_nights / yrs, worst_year=min(yearly.values()) * 100 - 100,
                         by_year={y: round(float(v - 1) * 100, 1) for y, v in yearly.items()})
    return out


for per, (lo, hi) in (("TEST 2016-2023", F.TEST), ("CHECK 2024-01 .. 2026-07", F.CHECK)):
    for rate in (0.0, 0.06):
        P(f"\n{per} | borrowing at {rate * 100:.0f}% a year")
        for name, s in run(lo, hi, rate).items():
            P(f"  {name:30s} total {s['total']:+7.1f}% | {s['per_year']:+5.1f}% a year | $10,000 -> ${s['end10k']:,.0f} | largest drop {s['drawdown']:4.1f}% | "
              f"worst year {s['worst_year']:+5.1f}% | nights on borrowed money {s['borrowed_nights_a_year']:.0f} a year")
            if rate > 0:
                P(f"      by year {s['by_year']}")
