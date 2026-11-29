"""EXPLORATION X6 (descriptive arithmetic on used data, no new rule; 24 Nov 2026, owner: "50% of the amount can be spent on options at
one go"): the X4 call signal (first signal of the day above the training years' 80th percentile, one same-day SPY call held to the
15:55 quote, 2016-23, the same days for every strike) with a FRACTION of the account spent on premium at each trade.
Account path: A *= 1 + f * r, r = the trade's return on premium after the quoted spread and $0.70 a contract a side.
Usage: python -I explore_X6_sizing_call_signal_v1.py ~/mm
"""
import os
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]; OPTD = f"{MM}/in/opra_0dte"
NS = 392; COMM = 0.007; XCLOSE = 385; LAT = 1
P = lambda *a: print(*a, flush=True)  # noqa: E731
R = pd.read_parquet(f"{MM}/out/X1/X1_rows_v1.parquet", columns=["date", "year", "minute", "spot", "p_call", "call_thr80"])


def load_day(date):
    d = pd.read_parquet(os.path.join(OPTD, f"{date}.parquet"), columns=["bid_px_00", "ask_px_00", "symbol"])
    ts = d.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0) & (sym.str[12].values == "C")
    return pd.DataFrame(dict(k=k1000[ok] // 1000, s=si[ok], b=d["bid_px_00"].values[ok], a=d["ask_px_00"].values[ok])).set_index(["k", "s"])


OFFS = (-3, -2, -1, 0, 1, 2, 3)
LAB = {-3: "3 in the money", -2: "2 in the money", -1: "1 in the money", 0: "at the money", 1: "1 strike out", 2: "2 strikes out", 3: "3 strikes out"}
F1 = R[(R.p_call >= R.call_thr80) & (R.minute <= 899)].sort_values(["date", "minute"]).groupby("date").head(1)
rec = []
for r_ in F1.itertuples(index=False):
    q = load_day(r_.date); k0 = int(np.floor(r_.spot + 0.5)); e = int(r_.minute) + 1 - 570 + LAT
    for off in OFFS:
        try:
            be, ae = q.loc[(k0 + off, e)]; bx, ax = q.loc[(k0 + off, XCLOSE)]
        except KeyError:
            continue
        if not (np.isfinite(ae) and np.isfinite(be) and ae >= 0.05 and ae >= be and np.isfinite(bx) and bx >= 0):
            continue
        rec.append((r_.date, r_.year, off, ae, (bx - ae - 2 * COMM) / ae))
E = pd.DataFrame(rec, columns=["date", "year", "off", "ask", "r"])
full = E.groupby("date").off.nunique(); E = E[E.date.isin(full[full == len(OFFS)].index)].sort_values(["off", "date"])
E.to_csv(f"{MM}/out/X1/X6_call_signal_trades_v1.csv", index=False)
P(f"call signal, one call a day held to 15:55, {E.date.nunique()} days, 2016-23")
for off in OFFS:
    g = E[E.off == off]; v = g.r.values
    streak = cur = 0
    for x in v:
        cur = cur + 1 if x <= 0 else 0; streak = max(streak, cur)
    line = (f"{LAB[off]:<15} premium ${g.ask.mean() * 100:>4.0f} | mean {v.mean() * 100:+6.1f}% | median {np.median(v) * 100:+5.0f}% | winners {(v > 0).mean() * 100:4.0f}% | "
            f"lost over 50% {(v <= -0.5).mean() * 100:4.0f}% | lost over 90% {(v <= -0.9).mean() * 100:4.0f}% | longest run of losers {streak} | $10,000 ends at:")
    for f in (0.02, 0.05, 0.10, 0.25, 0.50):
        a = pk = 1.0; dd = 0.0
        for x in v:
            a *= 1 + f * x; pk = max(pk, a); dd = max(dd, 1 - a / pk)
        line += f"  {int(f * 100)}% a trade ${10000 * a:,.0f} (drop {dd * 100:.0f}%)"
    P(line)
P("done")
