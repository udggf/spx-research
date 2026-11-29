"""OPT-B Part Y: a dip, not a downtrend continuation, on top of T2
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part Y). Laptop.  python -I optB_partY_dip_vs_continuation_v1.py <anatomy dir>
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


B0 = lambda x: np.nan_to_num(x, nan=0).astype(bool)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5)
EL = (8, 20, 60, 120, 250); EMA = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in EL}
for L in EL:
    EMA[L][:L] = np.nan
pc = shift(ac, 1)
BROKE = {L: B0((pc > shift(EMA[L], 1)) & (ac < EMA[L])) for L in EL}
t2 = book & ~(sum(BROKE[L].astype(int) for L in (20, 60, 120, 250)) >= 2)
dif = pd.Series(ac).ewm(span=12, adjust=False).mean().values - pd.Series(ac).ewm(span=26, adjust=False).mean().values
hist = dif - pd.Series(dif).ewm(span=9, adjust=False).mean().values
hh9, ll9 = pd.Series(ah).rolling(9).max().values, pd.Series(al).rolling(9).min().values
rsv = np.where(hh9 > ll9, (ac - ll9) / np.where(hh9 > ll9, hh9 - ll9, 1) * 100, 50.0)
K = pd.Series(rsv).ewm(alpha=1 / 3, adjust=False).mean().values; Dk = pd.Series(K).ewm(alpha=1 / 3, adjust=False).mean().values; J = 3 * K - 2 * Dk
green = ac > ao; hook = B0((J > shift(J, 1)) & (shift(J, 1) < 20))
rng_ = ah - al; bottomq = B0(ac <= al + 0.25 * rng_); anybreak = np.zeros(n, bool)
for L in (20, 60, 120, 250):
    anybreak |= BROKE[L]
red_bd = B0(~green & bottomq & anybreak)
G1 = B0(EMA[8] > EMA[20]); G2 = B0(dif > 0); G3 = B0(hist > shift(hist, 1))
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("R 2020-20 Nov 2026", "2020-01-01", "2026-11-20"))


def run(lo, hi, mask, wait=None, stop120=False):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T, pend = 1.0, 1.0, 0.0, None, [], None
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos["i"]:
            i = pos["i"]; why = "normal" if ex5[t] else ("stop120" if stop120 and pos["a120"] and np.isfinite(EMA[120][t]) and ac[t] < EMA[120][t] else None)
            if why:
                raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eq = pos["eq0"] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append(dict(entry=d[i], signal=d[pos["sig"]], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            else:
                v = pos["eq0"] * ac[t] / ac[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and t < t1:
            if wait is None:
                if mask[t]:
                    pos = dict(i=t, sig=t, eq0=eq, a120=bool(ac[t] > EMA[120][t]))
            else:
                if pend is None and mask[t]:
                    pend = t
                if pend is not None:
                    if wait[t]:
                        pos = dict(i=t, sig=pend, eq0=eq, a120=bool(ac[t] > EMA[120][t])); pend = None
                    elif t - pend >= 5:
                        pend = None
    D = pd.DataFrame(T, columns=["entry", "signal", "exit", "raw", "exc", "why"])
    if not len(D):
        return dict(trades=0, mean=0.0, E=0.0, cagr=0.0, drop=0.0, worst=0.0, stops=0), D
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2), stops=int((D.why == "stop120").sum())), D


REJ = {L: B0((pc < shift(EMA[L], 1)) & (ah >= EMA[L]) & (np.maximum(ao, ac) <= EMA[L])) for L in (20, 60)}
rej_any = REJ[20] | REJ[60]
Y1 = B0(pd.Series(rej_any.astype(float)).rolling(6, min_periods=1).max().values)            # signal day + 5 before
hi50 = pd.Series(ac).rolling(50).max().values; at_hi = B0(ac >= hi50)
last_hi = np.full(n, -10 ** 6)
for k in range(n):
    last_hi[k] = k if at_hi[k] else (last_hi[k - 1] if k else -10 ** 6)
Y2 = (np.arange(n) - last_hi) > 15
under = B0((ac < EMA[20]) & (ac < EMA[60])).astype(float)
Y3 = B0(pd.Series(under).shift(1).rolling(3).min().values)
LINES = (("B book rule", book, None, False), ("T2 base", t2, None, False), ("Y1 skip after an EMA20/60 rejection (6 days)", t2 & ~Y1, None, False),
         ("Y2 skip when no 50-day high in 15 days", t2 & ~Y2, None, False), ("Y3 skip after 3 days under EMA20 and EMA60", t2 & ~Y3, None, False),
         ("Y4 Y1 or Y2", t2 & ~(Y1 | Y2), None, False), ("Y5 Y1 or Y3", t2 & ~(Y1 | Y3), None, False))
RES, ALLT = {}, {}
for lab, mask, w, s1 in LINES:
    RES[lab] = {}; ALLT[lab] = {}
    P(f"\n{lab}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, mask, w, s1); RES[lab][nm] = s; ALLT[lab][nm] = D
        P(f"   {nm:20s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | EMA120 stops {s['stops']}")
P4 = [p[0] for p in PER[:4]]; base = RES["T2 base"]
P("\nREADING (fixed): better = edge a year above T2's in all four periods AND worst trade no worse in any")
for lab, *_ in LINES[2:]:
    e4 = sum(RES[lab][p]["E"] > base[p]["E"] for p in P4); w4 = all(RES[lab][p]["worst"] >= base[p]["worst"] for p in P4)
    RES[lab]["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4))
    bt = pd.concat([ALLT["T2 base"][p] for p in P4]); ln = pd.concat([ALLT[lab][p] for p in P4]); sk = bt[~bt.entry.isin(ln.entry)]
    P(f"   {lab:44s} edge above in {e4}/4 | worst no worse: {w4} -> BETTER: {e4 == 4 and w4} | T2 trades skipped {len(sk)}: winners {int((sk.raw > 0).sum())}"
      f" (sum {sk[sk.raw > 0].raw.sum() * 100:+.1f}%), losers {int((sk.raw <= 0).sum())} (sum {sk[sk.raw <= 0].raw.sum() * 100:+.1f}%)")
P("\nTHE TEN LOSERS OF THE LOSERS PAGE (T2 signal day; x = not bought; entry shown when it moved)")
for e in ("2022-01-18", "2023-09-20", "2023-02-17", "2023-10-19", "2020-02-25", "2024-04-15", "2020-10-27", "2020-09-18", "2025-02-24", "2025-11-14"):
    cells = []
    for lab, *_ in LINES[1:]:
        D = ALLT[lab]["R 2020-20 Nov 2026"]; x = D[D.signal == e]
        cells.append(f"{lab.split()[0]} {x.raw.iloc[0] * 100:+.2f}%" + (f"@{x.entry.iloc[0][5:]}" if x.entry.iloc[0] != e else "") if len(x) else f"{lab.split()[0]} x")
    P(f"   {e}: " + " | ".join(cells))
P("\nTHE TEN PAGE LOSERS: what each continuation sign said on the signal day")
for e in ("2022-01-18", "2023-09-20", "2023-02-17", "2023-10-19", "2020-02-25", "2024-04-15", "2020-10-27", "2020-09-18", "2025-02-24", "2025-11-14"):
    t = int(np.where(d == e)[0][0])
    P(f"   {e}: rejection in 6 days {bool(Y1[t])} | days since 50-day high {t - last_hi[t]} | 3 days under EMA20+60 {bool(Y3[t])}")
json.dump(RES, open(os.path.join(OUTD, "optB_partY_result_v1.json"), "w"), indent=1)
P("\ndone")
