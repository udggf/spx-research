"""OPT-B Part V: the owner's reversal rule (confidential, local only) and the Bollinger band combined with the dip-buy
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part V + addendum). Laptop only.
python -I optB_partV_reversal_bb_v1.py <anatomy dir> <minute panel parquet>
"""
import contextlib
import io
import json
import os
import sys

import numpy as np
import pandas as pd

A, PAN = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); COMM, SLIP = 0.009, 0.01
sys.path.insert(0, A)
from context_lib import Panel  # noqa: E402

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
fac = ac / c; ah, al = h * fac, l * fac; cumDv = np.cumsum(Dv); ix = {x: i for i, x in enumerate(d)}


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


B0 = lambda x: np.nan_to_num(x, nan=0).astype(bool)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5)
ma20, sd20 = pd.Series(ac).rolling(20).mean().values, pd.Series(ac).rolling(20).std(ddof=0).values
below_bb = B0(ac < ma20 - 2 * sd20); r6 = rsi(ac, 6)
hh, ll = pd.Series(ah).rolling(21).max().values, pd.Series(al).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (ac - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
own_daily = below_bb & B0(r6 < 25) & B0(mid < 20); own_daily_b = below_bb & B0(r6 < 25)
EMAS = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in (20, 60, 120, 250)}
broke2 = sum(B0((shift(ac, 1) > shift(EMAS[L], 1)) & (ac < EMAS[L])).astype(int) for L in EMAS) >= 2

# ---- intraday: the owner's rule on 15m (as coded in layer4_identify_owner_v1.py), plus 1h / 4h band + RSI(6)
with contextlib.redirect_stdout(io.StringIO()):
    PN_ = Panel(PAN)
B15, B1h, B4h = PN_.bars("15m"), PN_.bars("1h"), PN_.bars("4h")


def own_flags(B, H=None, full=True):
    cc = pd.Series(B["c"]); ma, sd = cc.rolling(20).mean().values, cc.rolling(20).std(ddof=0).values
    rr = rsi(B["c"], 6)
    f = (B["c"] < ma - 2 * sd) & (rr < 25)
    if full:
        hh_, ll_ = pd.Series(B["h"]).rolling(21).max().values, pd.Series(B["l"]).rolling(21).min().values
        mid_ = pd.Series(np.where(hh_ > ll_, (B["c"] - ll_) / np.where(hh_ > ll_, hh_ - ll_, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
        hrs = rsi(H["c"], 6); j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hrs[np.clip(j, 0, None)], np.nan)
        f = f & (mid_ < 20) & (hr < 25)
    return np.nan_to_num(f, nan=0).astype(bool)


f15 = own_flags(B15, B1h, True); f15s, f1hs, f4hs = own_flags(B15, full=False), own_flags(B1h, full=False), own_flags(B4h, full=False)
DAYS = PN_.DAYS; dpos = np.array([ix.get(x, -1) for x in DAYS])
day_own = np.zeros(n, bool); day_mtf = np.zeros(n, bool)
for di in np.unique(B15["day"][f15]):
    if dpos[di] >= 0:
        day_own[dpos[di]] = True
d15 = set(B15["day"][f15s]); d1h = set(B1h["day"][f1hs]); d4h = set(B4h["day"][f4hs])
for di in d15 & d1h & d4h:
    if dpos[di] >= 0:
        day_mtf[dpos[di]] = True
first_flag = {}                                                         # daily index -> (close price of the first owner 15m flag bar that day)
for k in np.flatnonzero(f15):
    di = B15["day"][k]
    if dpos[di] >= 0 and dpos[di] not in first_flag:
        first_flag[dpos[di]] = float(B15["c"][k])
have_min = np.zeros(n, bool); have_min[dpos[dpos >= 0]] = True
P(f"minute days {len(DAYS)} ({DAYS[0]} .. {DAYS[-1]}); 15m owner signals {int(f15.sum())} on {int(day_own.sum())} days; 3-timeframe days {int(day_mtf.sum())}")


def run(lo, hi, mask, timing=False):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T, pend = 1.0, 1.0, 0.0, None, [], None
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos["i"] and ex5[t]:
            i, px = pos["i"], pos["px"]; raw = (c[t] + cumDv[t] - cumDv[i] - px - COMM - pos["slip"]) / px
            eq = pos["eq0"] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
            T.append(dict(entry=d[i], raw=raw, exc=raw - (t - i) * mu252[i])); pos = None; done = True
        elif pos is not None and t > pos["i"]:
            v = pos["eq0"] * (c[t] + cumDv[t] - cumDv[pos["i"]]) / pos["px"]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and t < t1:
            if not timing:
                if mask[t]:
                    pos = dict(i=t, px=c[t], eq0=eq, slip=0.0)
            else:
                if pend is not None and t > pend and t in first_flag:
                    pos = dict(i=t, px=first_flag[t], eq0=eq, slip=SLIP); pend = None
                elif pend is not None and t - pend >= 3:
                    pend = None
                if pos is None and mask[t] and pend is None:
                    pend = t
    D = pd.DataFrame(T)
    if not len(D):
        return dict(trades=0, E=0.0, worst=0.0, mean=None, cagr=0.0, drop=0.0)
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2))


PD = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"))
PM = (("P3 2016-2023", "2016-01-04", "2023-12-31"), ("P4m 2024-9 Jul 2026", "2024-01-01", "2026-07-09"))
LINES = (("V0 book rule", book, False, PD), ("V1a only below the daily lower band", book & below_bb, False, PD), ("V1b skip below the daily lower band", book & ~below_bb, False, PD),
         ("V4 owner's rule on daily bars", book & own_daily, False, PD), ("V4b daily band + RSI(6) < 25, no NEW0", book & own_daily_b, False, PD),
         ("V0m book rule, minute window", book & have_min, False, PM), ("V2 timing: buy at the owner's 15m signal (next 3 days)", book & have_min, True, PM),
         ("V3 confirmation: owner's 15m signal on the signal day", book & day_own, False, PM), ("V5 V3 + skip 2-EMA breaks (T2)", book & day_own & ~broke2, False, PM),
         ("V6 15m + 1h + 4h band + RSI agree on the signal day", book & day_mtf, False, PM), ("T2 alone, minute window", book & have_min & ~broke2, False, PM))
RES = {}
for lab, mask, tim, per in LINES:
    RES[lab] = {}
    P(f"\n{lab}")
    for nm, lo, hi in per:
        s = run(lo, hi, mask, tim); RES[lab][nm] = s
        P(f"   {nm:20s} trades {s['trades']:3d} | mean {s['mean'] if s['mean'] is None else f'{s[chr(109) + chr(101) + chr(97) + chr(110)]:+.2f}'}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}%")
P("\nREADING (fixed): better = edge a year above the book's in every measured period AND worst trade no worse")
for lab, _, _, per in LINES:
    if lab.startswith("V0"):
        continue
    base = RES["V0 book rule"] if per is PD else RES["V0m book rule, minute window"]
    e = sum(RES[lab][p[0]]["E"] > base[p[0]]["E"] for p in per); w = all(RES[lab][p[0]]["worst"] >= base[p[0]]["worst"] for p in per)
    P(f"   {lab:58s} edge above in {e}/{len(per)} | worst no worse: {w} -> BETTER: {e == len(per) and w}")
json.dump(RES, open(os.path.join(OUTD, "optB_partV_result_v1.json"), "w"), indent=1)
P("\ndone")
