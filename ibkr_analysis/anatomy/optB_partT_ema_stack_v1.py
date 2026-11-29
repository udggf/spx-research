"""OPT-B Part T: reading the whole EMA stack (8/20/60/120/250) with the candles on the dip-buy rule
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part T). Laptop.  python -I optB_partT_ema_stack_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(os.path.join(OUTD, "stitched_daily_now.csv")); dvf = pd.read_csv(os.path.join(OUTD, "stitched_div_now.csv"))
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


nz = lambda x, v: np.nan_to_num(x, nan=v).astype(bool) if isinstance(v, bool) else np.nan_to_num(x, nan=v)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = (np.nan_to_num(cum, nan=1e9) < 35) & (np.nan_to_num(ac - sma200, nan=-1) > 0); ex5 = np.nan_to_num(ac - sma5, nan=-1) > 0
EL = (8, 20, 60, 120, 250); EMA = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in EL}
for L in EL:
    EMA[L][:L] = np.nan
pc = shift(ac, 1); bl, bh = np.minimum(ao, ac), np.maximum(ao, ac)
HELD = {L: np.nan_to_num((pc > shift(EMA[L], 1)) & (al <= EMA[L]) & (bl >= EMA[L]), nan=0).astype(bool) for L in EL}
BROKE = {L: np.nan_to_num((pc > shift(EMA[L], 1)) & (ac < EMA[L]), nan=0).astype(bool) for L in EL}
REJ = {L: np.nan_to_num((pc < shift(EMA[L], 1)) & (ah >= EMA[L]) & (bh <= EMA[L]), nan=0).astype(bool) for L in EL}
count = sum(np.nan_to_num(ac > EMA[L], nan=0).astype(int) for L in EL)
stack = np.nan_to_num((EMA[20] > EMA[60]) & (EMA[60] > EMA[120]) & (EMA[120] > EMA[250]), nan=0).astype(bool)
multi_break = sum(BROKE[L].astype(int) for L in (20, 60, 120, 250)) >= 2
held_any = np.zeros(n, bool)
for L in EL:
    held_any |= HELD[L]
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("R 2020-20 Nov 2026", "2020-01-01", "2026-11-20"))


def run(lo, hi, mask, stack_exit):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos["i"]:
            i = pos["i"]; why = None
            for L in (20, 60, 120, 250):
                if np.isfinite(EMA[L][t]) and ac[t] < EMA[L][t] and pos["above_at_entry"].get(L, False):
                    pos["lost"].add(L)
            if ex5[t]:
                why = "normal"
            elif stack_exit and not held_any[t]:
                if any(REJ[L][t] for L in pos["lost"]) or count[t] <= pos["count0"] - 2:
                    why = "stack"
            if why:
                raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eq = pos["eq0"] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append(dict(entry=d[i], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            else:
                v = pos["eq0"] * ac[t] / ac[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and mask[t] and t < t1:
            pos = dict(i=t, eq0=eq, count0=int(count[t]), lost=set(), above_at_entry={L: bool(np.isfinite(EMA[L][t]) and ac[t] > EMA[L][t]) for L in (20, 60, 120, 250)})
    D = pd.DataFrame(T)
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2), stack_exits=int((D.why == "stack").sum())), D


LINES = (("T0 book rule", book, False), ("T1 bull stack only", book & stack, False), ("T2 skip dips that broke 2+ EMAs at once", book & ~multi_break, False),
         ("T3 T1 + T2", book & stack & ~multi_break, False), ("T4 stack-read exit", book, True), ("T5 T3 entries + T4 exit", book & stack & ~multi_break, True))
RES = {}; ALLT = {}
for lab, mask, sx in LINES:
    RES[lab] = {}; ALLT[lab] = {}
    P(f"\n{lab}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, mask, sx); RES[lab][nm] = s; ALLT[lab][nm] = D
        P(f"   {nm:20s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | stack exits {s['stack_exits']}")
P4 = [p[0] for p in PER[:4]]; base = RES["T0 book rule"]; bk = pd.concat([ALLT["T0 book rule"][p] for p in P4])
P("\nREADING (fixed): better = edge a year above the book's in all four periods AND worst trade no worse in any")
for lab, _, sx in LINES[1:]:
    e4 = sum(RES[lab][p]["E"] > base[p]["E"] for p in P4); w4 = all(RES[lab][p]["worst"] >= base[p]["worst"] for p in P4); extra = ""
    if sx:
        D = pd.concat([ALLT[lab][p] for p in P4]); m = D.merge(bk[["entry", "raw"]], on="entry", suffixes=("", "_book")); xx = m[m.why == "stack"]
        extra = f" | stack exits {len(xx)}: saved {int((xx.raw > xx.raw_book).sum())}, cost {int((xx.raw < xx.raw_book).sum())}"
    RES[lab]["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4))
    P(f"   {lab:42s} edge above in {e4}/4 | worst no worse: {w4} -> BETTER: {e4 == 4 and w4}{extra}")
P("\nTHE MARKED AND THE WORST TRADES (x = not bought)")
for e in ("2020-10-27", "2026-02-04", "2011-07-27", "2020-02-24", "2022-01-18", "2023-09-20", "2012-05-04", "2018-02-02", "2007-02-26"):
    cells = []
    for lab, _, _ in LINES:
        D = pd.concat([ALLT[lab][p] for p in P4]); x = D[D.entry == e]; cells.append(f"{lab.split()[0]} {x.raw.iloc[0] * 100:+6.2f}%" if len(x) else f"{lab.split()[0]}     x")
    t = int(np.where(d == e)[0][0])
    P(f"   {e}: " + " | ".join(cells) + f"   (stack {'bull' if stack[t] else 'not bull'}, EMAs broken that day: {[L for L in (20, 60, 120, 250) if BROKE[L][t]]}, above {int(count[t])} of 5)")
json.dump(RES, open(os.path.join(OUTD, "optB_partT_result_v1.json"), "w"), indent=1)
P("\ndone")
