"""OPT-B Parts O, P, Q: the moving-average rules of Nison (ch. 13), Raschke & Connors (Street Smarts ch. 10, Holy Grail) and Grimes
(ch. 7 impulse-then-pullback) on SPY daily (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md). Laptop.
python -I optB_partOPQ_books_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); sys.path.insert(0, A)
from nison_patterns import CODES, detect  # noqa: E402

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
COMM, SLIP = 0.009, 0.01


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


F5 = np.concatenate([ac[5:] / ac[:-5] - 1, np.full(5, np.nan)])
PER = (("E 1994-2019", "1994-01-01", "2019-12-31"), ("R 2020-now", "2020-01-01", "2026-11-20"))
SPAN = {nm: (int(np.argmax(d >= lo)), int(np.where(d <= hi)[0][-1])) for nm, lo, hi in PER}
RES = {}

# ================= PART O: Nison reversal candle at the line
st = np.sign(np.nan_to_num(ac - shift(ac, 3), nan=0.0))            # prior short-term move [op], used as the pattern's trend input
FL = detect(ao, ah, al, ac, st)
REV = [k for k, v in CODES.items() if v[1] in (4, 5, 6, 8)]
bullc = np.zeros(n, bool); bearc = np.zeros(n, bool)
for k in REV:
    if CODES[k][2] > 0:
        bullc |= FL[k]
    elif CODES[k][2] < 0:
        bearc |= FL[k]
LINES = {"EMA60": pd.Series(ac).ewm(span=60, adjust=False).mean().values, "SMA65": pd.Series(ac).rolling(65).mean().values}
LINES["EMA60"][:60] = np.nan
DEL = (-0.04, -0.03, -0.02, -0.015, -0.01, 0.01, 0.015, 0.02, 0.03, 0.04)


def o_events(lv, kind, candle=True):
    was = shift(ac, 2) > shift(lv, 2) if kind == "bull" else shift(ac, 2) < shift(lv, 2)
    touch = (al <= lv) | (shift(al, 1) <= shift(lv, 1)) if kind == "bull" else (ah >= lv) | (shift(ah, 1) >= shift(lv, 1))
    side = ac >= lv if kind == "bull" else ac <= lv
    ev = np.nan_to_num(was & touch & side, nan=0).astype(bool)
    return ev & (bullc if kind == "bull" else bearc) if candle else ev


def mstat(ev, t0, t1):
    idx = np.flatnonzero(ev[t0:t1 + 1]) + t0; idx = idx[np.isfinite(F5[idx])]
    return (int(len(idx)), float(np.mean(F5[idx]) * 100) if len(idx) else np.nan, float(np.mean(F5[idx] > 0) * 100) if len(idx) else np.nan)


P("PART O - Nison reversal candle at the line: 5-day return after the event (n, mean, % up) vs plain touch, same-side days, nearby levels")
RES["O"] = {}
for ln, lv in LINES.items():
    for kind in ("bull", "bear"):
        ok = True; rows = []; RES["O"][f"{ln} {kind}"] = {}
        for nm, _, _ in PER:
            t0, t1 = SPAN[nm]
            e = mstat(o_events(lv, kind), t0, t1); pl = mstat(o_events(lv, kind, False), t0, t1)
            side = mstat(np.nan_to_num((shift(ac, 1) > shift(lv, 1)) if kind == "bull" else (shift(ac, 1) < shift(lv, 1)), nan=0).astype(bool), t0, t1)
            near = [mstat(o_events(lv * (1 + dl), kind), t0, t1) for dl in DEL]; near = [x[1] for x in near if x[0] >= 5]
            nm_ = float(np.median(near)) if near else np.nan
            if e[0] < 10:
                good = False; tag = "too few"
            else:
                good = (e[1] > pl[1] and e[1] > side[1] and e[1] > nm_) if kind == "bull" else (e[1] < pl[1] and e[1] < side[1] and e[1] < nm_)
                tag = "as the book says" if good else "NOT"
            ok &= good
            RES["O"][f"{ln} {kind}"][nm] = dict(n=e[0], f5=round(e[1], 3), up=round(e[2], 1), plain_n=pl[0], plain_f5=round(pl[1], 3), side_f5=round(side[1], 3), near_f5=round(nm_, 3), ok=bool(good))
            rows.append(f"{nm[:1]} candle n {e[0]:3d} 5d {e[1]:+.2f}% (up {e[2]:.0f}%) | plain touch n {pl[0]:3d} {pl[1]:+.2f}% | same-side {side[1]:+.2f}% | nearby {nm_:+.2f}% | {tag}")
        RES["O"][f"{ln} {kind}"]["works"] = bool(ok)
        P(f"   {ln} {kind:4s} " + "\n              ".join(rows) + f"\n              -> WORKS: {ok}")

# ================= PARTS P, Q: Holy Grail and Grimes impulse-then-pullback, as trades
pc = shift(ac, 1)
trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc))); trr[0] = ah[0] - al[0]
upm = ah - shift(ah, 1); dnm = shift(al, 1) - al
pdm = np.where((upm > dnm) & (upm > 0), upm, 0.0); ndm = np.where((dnm > upm) & (dnm > 0), dnm, 0.0)
wil = lambda x: pd.Series(np.nan_to_num(x)).ewm(alpha=1 / 14, adjust=False).mean().values  # noqa: E731
atr14 = wil(trr); pdi = 100 * wil(pdm) / atr14; ndi = 100 * wil(ndm) / atr14
dx = 100 * np.abs(pdi - ndi) / np.where(pdi + ndi > 0, pdi + ndi, np.nan); adx = pd.Series(np.nan_to_num(dx)).ewm(alpha=1 / 14, adjust=False).mean().values
adx[:40] = np.nan
e20 = pd.Series(ac).ewm(span=20, adjust=False).mean().values
atr20 = pd.Series(trr).ewm(alpha=1 / 20, adjust=False).mean().values
up_k, lo_k = e20 + 2.25 * atr20, e20 - 2.25 * atr20
armL_hg = np.nan_to_num((adx > 30) & (adx > shift(adx, 1)) & (pdi > ndi), nan=0).astype(bool)
armS_hg = np.nan_to_num((adx > 30) & (adx > shift(adx, 1)) & (ndi > pdi), nan=0).astype(bool)
armL_gk = ac > up_k; armS_gk = ac < lo_k
touchL = np.nan_to_num((pc > shift(e20, 1)) & (al <= e20), nan=0).astype(bool)
touchS = np.nan_to_num((pc < shift(e20, 1)) & (ah >= e20), nan=0).astype(bool)


def recent(arm, t, after):
    a = max(t - 10, after + 1, 0)
    return bool(arm[a:t].any())


def trade_run(lo, hi, side, arm):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); T = []; last_exit = t0 - 1; t = t0
    touch = touchL if side > 0 else touchS
    while t <= t1 - 2:
        if not (touch[t] and t > last_exit and (arm is None or recent(arm, t, last_exit))):
            t += 1; continue
        if side > 0:
            target = float(np.max(ah[max(t - 20, 0):t]))
        else:
            target = float(np.min(al[max(t - 20, 0):t]))
        fill_i = None; fill = None; ext = al[t] if side > 0 else ah[t]
        for k in range(t + 1, min(t + 4, t1 + 1)):
            lvl = ah[k - 1] * (1 + 0.01 / max(c[k - 1], 1)) if side > 0 else al[k - 1] * (1 - 0.01 / max(c[k - 1], 1))
            if (side > 0 and ah[k] > lvl) or (side < 0 and al[k] < lvl):
                fill_i = k; fill = max(ao[k], lvl) if side > 0 else min(ao[k], lvl); break
            ext = min(ext, al[k]) if side > 0 else max(ext, ah[k])
        if fill_i is None:
            t += 1; continue
        stop = (min(ext, al[fill_i]) if side > 0 else max(ext, ah[fill_i])) * (1 - side * 0.01 / max(c[fill_i], 1))
        xi, px, why = None, None, None
        for k in range(fill_i + 1, min(fill_i + 21, t1 + 1)):
            if side > 0:
                if al[k] <= stop:
                    xi, px, why = k, min(ao[k], stop), "stop"; break
                if ah[k] >= target:
                    xi, px, why = k, max(ao[k], target), "target"; break
            else:
                if ah[k] >= stop:
                    xi, px, why = k, max(ao[k], stop), "stop"; break
                if al[k] <= target:
                    xi, px, why = k, min(ao[k], target), "target"; break
        if xi is None:
            xi = min(fill_i + 20, t1); px = ac[xi]; why = "time"
        if side > 0 and target <= fill:
            why = why
        r = side * (px / fill - 1) - (COMM + SLIP * 2) / c[fill_i]
        T.append(dict(touch=d[t], entry=d[fill_i], exit=d[xi], r=r, why=why)); last_exit = xi; t = xi + 1
    return pd.DataFrame(T)


def tstat(D):
    if not len(D):
        return dict(n=0)
    r = D.r.values * 100
    return dict(n=int(len(r)), win=round(float((r > 0).mean() * 100), 1), mean=round(float(r.mean()), 3), total=round(float(r.sum()), 1),
                target=int((D.why == "target").sum()), stop=int((D.why == "stop").sum()), time=int((D.why == "time").sum()))


for part, name, armL, armS in (("P", "Holy Grail (ADX > 30 trend, pullback to the 20-EMA)", armL_hg, armS_hg), ("Q", "Grimes impulse-then-pullback (close outside the 2.25-ATR band, then the 20-EMA)", armL_gk, armS_gk)):
    P(f"\nPART {part} - {name}: trades (n, winners, mean % a trade after costs, sum) vs the plain 20-EMA touch with the same mechanics")
    RES[part] = {}
    for side, lab, arm in ((1, "long (support hold)", armL), (-1, "short (rejection)", armS)):
        ok = True; rows = []; RES[part][lab] = {}
        for nm, lo, hi in PER:
            s = tstat(trade_run(lo, hi, side, arm)); b = tstat(trade_run(lo, hi, side, None))
            good = s.get("n", 0) >= 10 and s["mean"] > 0 and s["mean"] > b.get("mean", -99); ok &= good
            RES[part][lab][nm] = dict(setup=s, plain=b, ok=bool(good))
            rows.append(f"{nm[:1]} n {s.get('n', 0):3d} win {s.get('win')}% mean {s.get('mean')}% sum {s.get('total')} (target {s.get('target')} / stop {s.get('stop')} / time {s.get('time')}) | plain touch n {b.get('n')} win {b.get('win')}% mean {b.get('mean')}% | {'as the book says' if good else 'NOT'}")
        RES[part][lab]["works"] = bool(ok)
        P(f"   {lab:22s} " + "\n                          ".join(rows) + f"\n                          -> WORKS: {ok}")
P(f"\nreference: SPY's average 5-day move E {np.nanmean(F5[SPAN['E 1994-2019'][0]:SPAN['E 1994-2019'][1]]) * 100:+.2f}%, R {np.nanmean(F5[SPAN['R 2020-now'][0]:SPAN['R 2020-now'][1]]) * 100:+.2f}%")
json.dump(RES, open(os.path.join(OUTD, "optB_partOPQ_result_v1.json"), "w"), indent=1)
P("\ndone")
