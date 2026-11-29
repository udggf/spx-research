"""OPT-B Part L: the owner's EMA120 and candlestick ideas on the dip-buy rule (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part L). Laptop.
python -I optB_partL_ema_candles_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); CUT = "2026-07-09"; COMM = 0.009
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
PN = [p[0] for p in PER]
P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(os.path.join(OUTD, "stitched_daily.csv")); dvf = pd.read_csv(os.path.join(OUTD, "stitched_div.csv"))
d = S.date.astype(str).str[:10].values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = ac / c; ao, ah, al = o * fac, h * fac, l * fac; cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


nz = lambda x, v: np.nan_to_num(x, nan=v)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1)
sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
ema120 = pd.Series(ac).ewm(span=120, adjust=False).mean().values
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = (nz(cum, 1e9) < 35) & (nz(ac - sma200, -1) > 0); ex5 = nz(ac - sma5, -1) > 0
below_ema = ac < ema120; red = ac < ao; green = ac > ao
gapdown_red = (ao < shift(al, 1)) & red
engulf = red & shift(green, 1).astype(bool) & (ao >= shift(ac, 1)) & (ac <= shift(ao, 1))
crows = red & shift(red, 1).astype(bool) & shift(red, 2).astype(bool) & (ac < shift(ac, 1)) & (shift(ac, 1) < shift(ac, 2))
below2 = below_ema & shift(below_ema, 1).astype(bool)


def run(lo, hi, mask, xcond=None):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos:
            i = pos; why = "close>SMA5" if ex5[t] else ("extra exit" if (xcond is not None and xcond[t]) else None)
            if why:
                raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eq = eq0 * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append(dict(entry=d[i], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            else:
                v = eq0 * ac[t] / ac[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and mask[t] and t < t1:
            pos = t; eq0 = eq
    D = pd.DataFrame(T)
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2), extra_exits=int((D.why == "extra exit").sum())), D


LINES = (("L0 book rule", book, None), ("L1 close also above EMA120", book & ~below_ema, None), ("L2 sell when the close falls below EMA120", book, below_ema),
         ("L3 sell after 2 closes below EMA120", book, below2), ("L4 skip gap-down red days", book & ~gapdown_red, None), ("L5 skip bearish engulfing days", book & ~engulf, None),
         ("L6 sell after three black crows", book, crows), ("L7 L2 + L4", book & ~gapdown_red, below_ema))
RES = {}; ALLT = {}
for lab, mask, xc in LINES:
    RES[lab] = {}; ALLT[lab] = []
    P(f"\n{lab}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, mask, xc); RES[lab][nm] = s; ALLT[lab].append(D)
        P(f"   {nm:18s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | extra exits {s['extra_exits']}")
base = RES["L0 book rule"]; BKALL = pd.concat(ALLT["L0 book rule"])
P("\nREADING (fixed): better = edge a year above the book's in all four periods AND worst trade no worse in any period")
for lab, _, xc in LINES[1:]:
    e4 = sum(RES[lab][p]["E"] > base[p]["E"] for p in PN); w4 = all(RES[lab][p]["worst"] >= base[p]["worst"] for p in PN)
    cut = ""
    if xc is not None:
        D = pd.concat(ALLT[lab]); m = D.merge(BKALL[["entry", "raw"]], on="entry", suffixes=("", "_book"))
        xx = m[m.why == "extra exit"]; cut = f" | extra exits {len(xx)}: they saved on {int((xx.raw > xx.raw_book).sum())}, cost on {int((xx.raw < xx.raw_book).sum())} (book trade a winner in {int((xx.raw_book > 0).sum())})"
    RES[lab]["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4))
    P(f"   {lab:40s} edge above the book's in {e4}/4 | worst no worse everywhere: {w4} -> BETTER: {e4 == 4 and w4}{cut}")
P("\nTHE BOOK RULE'S TEN WORST TRADES, line by line (x = not bought)")
P("   entry       book    " + " ".join(f"{lab.split()[0]:>7s}" for lab, _, _ in LINES[1:]))
for x in BKALL.sort_values("raw").head(10).itertuples():
    cells = []
    for lab, _, _ in LINES[1:]:
        D = pd.concat(ALLT[lab]); m = D[D.entry == x.entry]; cells.append(f"{m.raw.iloc[0] * 100:+6.2f}%" if len(m) else "      x")
    t = int(np.where(d == x.entry)[0][0])
    P(f"   {x.entry} {x.raw * 100:+6.2f}% " + " ".join(cells) + f"   (close {(ac[t] / ema120[t] - 1) * 100:+.1f}% vs EMA120; gap-down red {bool(gapdown_red[t])}; engulfing {bool(engulf[t])})")
json.dump(RES, open(os.path.join(OUTD, "optB_partL_result_v1.json"), "w"), indent=1)
P("\ndone")
