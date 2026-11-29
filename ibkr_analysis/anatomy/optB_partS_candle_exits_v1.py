"""OPT-B Part S: exits that read the candles at the EMAs, on the dip-buy rule (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part S). Laptop.
python -I optB_partS_candle_exits_v1.py <anatomy dir>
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


nz = lambda x, v: np.nan_to_num(x, nan=v)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = (nz(cum, 1e9) < 35) & (nz(ac - sma200, -1) > 0); ex5 = nz(ac - sma5, -1) > 0
EL = (60, 120, 250); EMA = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in EL}
for L in EL:
    EMA[L][:L] = np.nan
red = ac < ao; bh = np.maximum(ao, ac)
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("R 2020-20 Nov 2026", "2020-01-01", "2026-11-20"))


def lower(L, t):
    """the next slower EMA below EMA L on day t (by value), or None"""
    cand = [M for M in EL if M > L and np.isfinite(EMA[M][t]) and EMA[M][t] < EMA[L][t]]
    return min(cand, key=lambda M: EMA[L][t] - EMA[M][t]) if cand else None


def run(lo, hi, mode):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos["i"]:
            i, sL = pos["i"], pos["sL"]; why = None
            if ex5[t]:
                why = "normal"
            elif sL is not None and mode != "X0":
                below = ac[t] < EMA[sL][t]
                if mode == "X1" and below:
                    why = "EMA"
                elif mode == "X2" and below and t - 1 > i and ac[t - 1] < EMA[sL][t - 1] and red[t] and red[t - 1]:
                    why = "EMA"
                elif mode == "X3" and below:
                    nx = lower(sL, t)
                    if nx is not None and al[t] <= EMA[nx][t] <= ac[t]:
                        pos["sL"] = nx
                    else:
                        why = "EMA"
                elif mode == "X4":
                    if pos["broken"]:
                        nx = lower(sL, t)
                        if ac[t] > EMA[sL][t]:
                            pos["broken"] = False
                        elif ah[t] >= EMA[sL][t] and bh[t] <= EMA[sL][t]:
                            why = "EMA"
                        elif nx is not None and ac[t] < EMA[nx][t]:
                            why = "EMA"
                    elif below:
                        pos["broken"] = True
            if why:
                raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eq = pos["eq0"] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append(dict(entry=d[i], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            else:
                v = pos["eq0"] * ac[t] / ac[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and book[t] and t < t1:
            cand = [L for L in EL if np.isfinite(EMA[L][t]) and EMA[L][t] < ac[t]]
            sL = min(cand, key=lambda L: ac[t] - EMA[L][t]) if cand else None
            pos = dict(i=t, sL=sL, eq0=eq, broken=False)
    D = pd.DataFrame(T)
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2), ema_exits=int((D.why == "EMA").sum())), D


LAB = {"X0": "X0 book rule", "X1": "X1 first close below the support EMA (M4)", "X2": "X2 two red closes below it", "X3": "X3 sell unless the next EMA down held", "X4": "X4 sell only on a rejection or a second EMA lost"}
RES = {}; ALLT = {}
for mode in ("X0", "X1", "X2", "X3", "X4"):
    RES[mode] = {}; ALLT[mode] = {}
    P(f"\n{LAB[mode]}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, mode); RES[mode][nm] = s; ALLT[mode][nm] = D
        P(f"   {nm:20s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | EMA exits {s['ema_exits']}")
P4 = [p[0] for p in PER[:4]]
P("\nREADING (fixed): better = edge a year above the book's in all four periods AND worst trade no worse in any")
bk = pd.concat([ALLT["X0"][p] for p in P4])
for mode in ("X1", "X2", "X3", "X4"):
    e4 = sum(RES[mode][p]["E"] > RES["X0"][p]["E"] for p in P4); w4 = all(RES[mode][p]["worst"] >= RES["X0"][p]["worst"] for p in P4)
    D = pd.concat([ALLT[mode][p] for p in P4]); m = D.merge(bk[["entry", "raw"]], on="entry", suffixes=("", "_book")); xx = m[m.why == "EMA"]
    RES[mode]["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4), ema_exits=int(len(xx)), saved=int((xx.raw > xx.raw_book).sum()), cost=int((xx.raw < xx.raw_book).sum()))
    P(f"   {LAB[mode]:48s} edge above in {e4}/4 | worst no worse: {w4} -> BETTER: {e4 == 4 and w4} | EMA exits {len(xx)}: saved {int((xx.raw > xx.raw_book).sum())}, cost {int((xx.raw < xx.raw_book).sum())}")
P("\nTHE TRADES THE OWNER POINTED AT, AND THE WORST ONES (result, exit date)")
for e in ("2020-10-27", "2026-02-04", "2011-07-27", "2020-02-24", "2022-01-18", "2023-09-20", "2012-05-04"):
    cells = []
    for mode in ("X0", "X1", "X2", "X3", "X4"):
        D = pd.concat([ALLT[mode][p] for p in P4]); x = D[D.entry == e]
        cells.append(f"{mode} {x.raw.iloc[0] * 100:+6.2f}% ({x.exit.iloc[0]})" if len(x) else f"{mode} not bought")
    P(f"   {e}: " + " | ".join(cells))
json.dump(RES, open(os.path.join(OUTD, "optB_partS_result_v1.json"), "w"), indent=1)
P("\ndone")
