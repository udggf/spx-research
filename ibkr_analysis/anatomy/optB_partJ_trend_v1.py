"""OPT-B Part J: stronger long-term trend checks on the dip-buy rule (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part J).
Runs on train2 after optB_scrutiny_v1.py (reads its stitched files).  python -I optB_partJ_trend_v1.py <mm dir>
"""
import json
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]; OUT = f"{MM}/out/optB"; CUT = "2026-07-09"; COMM = 0.009
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
PN = [p[0] for p in PER]
P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(f"{OUT}/stitched_daily.csv"); dv = pd.read_csv(f"{OUT}/stitched_div.csv")
d = S.date.astype(str).str[:10].values; n = len(S); c = S.close.values.astype(float)
Dv = np.zeros(n)
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


nz = lambda x, v: np.nan_to_num(x, nan=v)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1)
sma5, sma50, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 50, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = (nz(cum, 1e9) < 35) & (nz(ac - sma200, -1) > 0)
rising200 = nz(sma200 - shift(sma200, 20), -1) > 0
gold = nz(sma50 - sma200, -1) > 0
above50 = nz(ac - sma50, -1) > 0
mom12 = nz(ac / shift(ac, 252) - 1, -1) > 0
fall5 = nz(ac / shift(ac, 5) - 1, 0) <= -0.05
exit5 = nz(ac - sma5, -1) > 0
below200 = nz(sma200 - ac, -1) > 0


def run(lo, hi, mask, trend_exit=False):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos:
            i = pos; why = "close>SMA5" if exit5[t] else ("below 200-day" if (trend_exit and below200[t]) else None)
            if why:
                raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eqx = eq0 * (1 + raw)
                pk = max(pk, eqx); mdd = max(mdd, 1 - eqx / pk); eq = eqx
                T.append(dict(entry=d[i], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            else:
                v = eq0 * (ac[t] / ac[i]); pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and mask[t] and t < t1:
            pos = t; eq0 = eq
    D = pd.DataFrame(T)
    return dict(trades=int(len(D)), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2), drop=round(mdd * 100, 1),
                worst=round(float(D.raw.min() * 100), 2), mean=round(float(D.raw.mean() * 100), 3), trend_exits=int((D.why == "below 200-day").sum())), D


LINES = (("J0 book rule", book, False), ("J1 200-day average rising", book & rising200, False), ("J2 50-day above 200-day", book & gold, False),
         ("J3 close also above 50-day", book & above50, False), ("J4 12-month return positive", book & mom12, False), ("J5 J1 + J2", book & rising200 & gold, False),
         ("J6 sell if the close falls below the 200-day", book, True), ("J7 J2 + J6", book & gold, True), ("J8 skip after a 5% fall in 5 days", book & ~fall5, False))
RES = {}; ALLT = {}
for lab, mask, tx in LINES:
    RES[lab] = {}; ALLT[lab] = []
    P(f"\n{lab}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, mask, tx); RES[lab][nm] = s; ALLT[lab].append(D)
        P(f"   {nm:18s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | trend exits {s['trend_exits']}")
base = RES["J0 book rule"]
P("\nREADING (fixed): better = edge a year above the book's in all four periods AND worst trade no worse in any period")
for lab, _, _ in LINES[1:]:
    e4 = sum(RES[lab][p]["E"] > base[p]["E"] for p in PN); w4 = all(RES[lab][p]["worst"] >= base[p]["worst"] for p in PN)
    RES[lab]["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4))
    P(f"   {lab:42s} edge above the book's in {e4}/4 | worst trade no worse everywhere: {w4} -> BETTER: {e4 == 4 and w4}")
BK = pd.concat(ALLT["J0 book rule"]).sort_values("raw").head(10)
P("\nTHE BOOK RULE'S TEN WORST TRADES, line by line (x = not bought; otherwise that line's result on the trade starting that day)")
hdr = "   entry       book   " + " ".join(f"{lab.split()[0]:>7s}" for lab, _, _ in LINES[1:]); P(hdr)
for x in BK.itertuples():
    cells = []
    for lab, _, _ in LINES[1:]:
        D = pd.concat(ALLT[lab]); m = D[D.entry == x.entry]
        cells.append(f"{m.raw.iloc[0] * 100:+6.2f}%" if len(m) else "      x")
    t = int(np.where(d == x.entry)[0][0])
    P(f"   {x.entry} {x.raw * 100:+6.2f}% " + " ".join(cells) + f"   (SPY {((ac[t] / sma200[t]) - 1) * 100:+.1f}% vs 200-day, 50>200 {bool(gold[t])}, 200 rising {bool(rising200[t])}, 12m {((ac[t] / ac[t - 252]) - 1) * 100:+.0f}%)")
json.dump(RES, open(f"{OUT}/optB_partJ_result_v1.json", "w"), indent=1)
P("\ndone")
