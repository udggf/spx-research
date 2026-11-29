"""OPT-B Part U: Elder's EMA rules (E02 hold / rejection, E03 value zone, E11 Impulse censorship on the dip-buy)
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part U). Laptop.  python -I optB_partU_elder_v1.py <anatomy dir>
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


def ema(x, N):
    e = pd.Series(x).ewm(span=N, adjust=False).mean().values; e[:N] = np.nan; return e


B0 = lambda x: np.nan_to_num(x, nan=0).astype(bool)  # noqa: E731
F5 = np.concatenate([ac[5:] / ac[:-5] - 1, np.full(5, np.nan)])
bl, bh = np.minimum(ao, ac), np.maximum(ao, ac)
PER2 = (("E 1994-2019", "1994-01-01", "2019-12-31"), ("R 2020-now", "2020-01-01", "2026-11-20"))
SPAN = {nm: (int(np.argmax(d >= lo)), int(np.where(d <= hi)[0][-1])) for nm, lo, hi in PER2}
DEL = (-0.04, -0.03, -0.02, -0.015, -0.01, 0.01, 0.015, 0.02, 0.03, 0.04)


def mstat(ev, t0, t1):
    idx = np.flatnonzero(ev[t0:t1 + 1]) + t0; idx = idx[np.isfinite(F5[idx])]
    return (int(len(idx)), float(np.mean(F5[idx]) * 100) if len(idx) else np.nan, float(np.mean(F5[idx] > 0) * 100) if len(idx) else np.nan)


RES = {}


def ident(title, ev_fn, side_fn, bull):
    P(f"\n{title}"); ok = True; out = {}
    for nm, _, _ in PER2:
        t0, t1 = SPAN[nm]; e = mstat(ev_fn(1.0), t0, t1); s = mstat(side_fn(), t0, t1)
        near = [mstat(ev_fn(1 + dl), t0, t1) for dl in DEL]; near = [x[1] for x in near if x[0] >= 5]; nm_ = float(np.median(near)) if near else np.nan
        good = e[0] >= 15 and ((e[1] > s[1] and e[1] > nm_) if bull else (e[1] < s[1] and e[1] < nm_)); ok &= good
        out[nm] = dict(n=e[0], f5=round(e[1], 3), up=round(e[2], 1), side_f5=round(s[1], 3), near_f5=round(nm_, 3), ok=bool(good))
        P(f"   {nm}: n {e[0]:4d} | 5d {e[1]:+.2f}% (up {e[2]:.0f}%) | same-side days {s[1]:+.2f}% | nearby levels {nm_:+.2f}% | {'as Elder says' if good else 'NOT'}")
    out["works"] = bool(ok); P(f"   -> WORKS: {ok}"); RES[title] = out


# U1 (E02)
for N in (22, 26):
    E = ema(ac, N); rising = E > shift(E, 1); falling = E < shift(E, 1)
    ident(f"U1 E02 support hold at a RISING EMA{N}", lambda f, E=E, r=rising: B0(r & (shift(ac, 1) > shift(E * f, 1)) & (al <= E * f) & (bl >= E * f)),
          lambda E=E, r=rising: B0(r & (shift(ac, 1) > shift(E, 1))), True)
    ident(f"U1 E02 rejection at a FALLING EMA{N}", lambda f, E=E, fl=falling: B0(fl & (shift(ac, 1) < shift(E * f, 1)) & (ah >= E * f) & (bh <= E * f)),
          lambda E=E, fl=falling: B0(fl & (shift(ac, 1) < shift(E, 1))), False)
# U2 (E03)
e13, e26 = ema(ac, 13), ema(ac, 26); r26 = e26 > shift(e26, 1); f26 = e26 < shift(e26, 1)
zlo, zhi = np.minimum(e13, e26), np.maximum(e13, e26)
ident("U2 E03 pullback into the value zone, EMA26 rising", lambda f: B0(r26 & (ac >= zlo * f) & (ac <= zhi * f)), lambda: B0(r26 & (ac > zhi)), True)
ident("U2 E03 rally into the value zone, EMA26 falling", lambda f: B0(f26 & (ac >= zlo * f) & (ac <= zhi * f)), lambda: B0(f26 & (ac < zlo)), False)

# U3 (E11) on the dip-buy
macd = pd.Series(ac).ewm(span=12, adjust=False).mean().values - pd.Series(ac).ewm(span=26, adjust=False).mean().values
mh = macd - pd.Series(macd).ewm(span=9, adjust=False).mean().values
dred = B0((e13 < shift(e13, 1)) & (mh < shift(mh, 1)))
wk = pd.to_datetime(pd.Series(d)).dt.to_period("W-FRI")
wc = pd.Series(ac).groupby(wk.values).last(); we13 = wc.ewm(span=13, adjust=False).mean(); wm = wc.ewm(span=12, adjust=False).mean() - wc.ewm(span=26, adjust=False).mean()
wmh = wm - wm.ewm(span=9, adjust=False).mean(); wred_w = ((we13.diff() < 0) & (wmh.diff() < 0)).astype(bool)
wred_w.iloc[:30] = False
prev_week = wk - 1                                                      # last completed week
wred = np.array([bool(wred_w.get(p, False)) for p in prev_week.values])
from_r2 = lambda x: (100 * x.clip(lower=0).ewm(alpha=0.5, adjust=False).mean() / (x.clip(lower=0).ewm(alpha=0.5, adjust=False).mean() + (-x.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean())).values  # noqa: E731
r2 = from_r2(pd.Series(ac).diff()); cum = r2 + shift(r2, 1)
sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5)
EMAS = {L: ema(ac, L) for L in (20, 60, 120, 250)}
broke2 = sum(B0((shift(ac, 1) > shift(EMAS[L], 1)) & (ac < EMAS[L])).astype(int) for L in EMAS) >= 2
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("R 2020-20 Nov 2026", "2020-01-01", "2026-11-20"))


def run(lo, hi, mask, wait=False):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T, pend = 1.0, 1.0, 0.0, None, [], None
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos[0] and ex5[t]:
            i = pos[0]; raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eq = pos[1] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
            T.append(dict(entry=d[i], raw=raw, exc=raw - (t - i) * mu252[i])); pos = None; done = True
        elif pos is not None and t > pos[0]:
            v = pos[1] * ac[t] / ac[pos[0]]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and t < t1:
            if not wait:
                if mask[t]:
                    pos = (t, eq)
            else:
                if mask[t] and pend is None:
                    pend = t
                if pend is not None:
                    if t - pend > 5 or ex5[t] and t > pend:
                        pend = None
                    elif not dred[t] and not wred[t]:
                        pos = (t, eq); pend = None
    D = pd.DataFrame(T)
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2)), D


LINES = (("U0 book rule", book, False), ("U3a skip when the weekly Impulse is red", book & ~wred, False), ("U3b Elder timing: buy on loss of red", book, True),
         ("U3c U3a + skip dips that broke 2 EMAs (T2)", book & ~wred & ~broke2, False), ("T2 alone (reference)", book & ~broke2, False))
P("\nU3 (E11) Impulse censorship on the dip-buy")
RES["U3"] = {}
for lab, mask, w in LINES:
    RES["U3"][lab] = {}
    P(f"  {lab}")
    for nm, lo, hi in PER:
        s, _ = run(lo, hi, mask, w); RES["U3"][lab][nm] = s
        P(f"     {nm:20s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}%")
P4 = [p[0] for p in PER[:4]]; base = RES["U3"]["U0 book rule"]
for lab, _, _ in LINES[1:]:
    e4 = sum(RES["U3"][lab][p]["E"] > base[p]["E"] for p in P4); ge4 = sum(RES["U3"][lab][p]["E"] >= base[p]["E"] for p in P4); w4 = all(RES["U3"][lab][p]["worst"] >= base[p]["worst"] for p in P4)
    P(f"  READING {lab:44s} edge above in {e4}/4 (at least equal in {ge4}/4) | worst no worse: {w4} -> BETTER: {e4 == 4 and w4}")
json.dump(RES, open(os.path.join(OUTD, "optB_partU_result_v1.json"), "w"), indent=1)
P("\ndone")
