"""OPT-B Part N: the owner's support-hold and rejection candles at EMAs (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part N). Laptop.
python -I optB_partN_hold_reject_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1")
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
fac = ac / c; ao, ah, al = o * fac, h * fac, l * fac


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


bl, bh = np.minimum(ao, ac), np.maximum(ao, ac); pbl = shift(bl, 1); pc = shift(ac, 1)
F = {k: np.concatenate([ac[k:] / ac[:-k] - 1, np.full(k, np.nan)]) for k in (1, 3, 5)}
EL = (8, 20, 60, 120, 250); DEL = (-0.04, -0.03, -0.02, -0.015, -0.01, 0.01, 0.015, 0.02, 0.03, 0.04)
EMA = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in EL}
for L in EL:
    EMA[L][:L] = np.nan
PER = (("R 2020-now", "2020-01-01", "2026-11-20"), ("E 1994-2019", "1994-01-01", "2019-12-31"))
SPAN = {nm: (int(np.argmax(d >= lo)), int(np.where(d <= hi)[0][-1])) for nm, lo, hi in PER}


def events(lv, kind):
    pv = shift(lv, 1)
    if kind.startswith("SH"):
        ev = (pc > pv) & (al <= lv) & (bl >= lv)
        if kind == "SH2":
            ev &= bl >= pbl
        side = pc > pv
    else:
        ev = (pc < pv) & (ah >= lv) & (bh <= lv)
        if kind == "RJ2":
            ev &= (ac - al) <= 0.5 * (ah - al)
        side = pc < pv
    return np.nan_to_num(ev, nan=0).astype(bool), np.nan_to_num(side, nan=0).astype(bool)


def stats(mask, t0, t1):
    idx = np.flatnonzero(mask[t0:t1 + 1]) + t0; idx = idx[np.isfinite(F[5][idx])]
    if not len(idx):
        return None
    return dict(n=int(len(idx)), f1=float(np.mean(F[1][idx]) * 100), f3=float(np.mean(F[3][idx]) * 100), f5=float(np.mean(F[5][idx]) * 100),
                up5=float(np.mean(F[5][idx] > 0) * 100))


RES = {}
for kind in ("SH1", "SH2", "RJ1", "RJ2"):
    P(f"\n{kind} ({'support held' if kind.startswith('SH') else 'rejection'}{', bodies stopped falling' if kind == 'SH2' else ', weak close' if kind == 'RJ2' else ''}): 5-day mean return after the event vs same-side days vs the same event at nearby non-EMA levels")
    RES[kind] = {}
    for L in EL:
        row = []; ok = True; RES[kind][L] = {}
        for nm, _, _ in PER:
            t0, t1 = SPAN[nm]; ev, side = events(EMA[L], kind); s = stats(ev, t0, t1); b = stats(side, t0, t1)
            pls = [stats(events(EMA[L] * (1 + dl), kind)[0], t0, t1) for dl in DEL]; pls = [x for x in pls if x and x["n"] >= 5]
            if not s or s["n"] < 15 or not pls:
                row.append(f"{nm[:1]} n {s['n'] if s else 0} (too few)"); ok = False; RES[kind][L][nm] = dict(n=s["n"] if s else 0); continue
            pm = float(np.median([x["f5"] for x in pls]))
            good = (s["f5"] > b["f5"] and s["f5"] > pm) if kind.startswith("SH") else (s["f5"] < b["f5"] and s["f5"] < pm)
            ok &= good
            RES[kind][L][nm] = dict(n=s["n"], f1=round(s["f1"], 3), f3=round(s["f3"], 3), f5=round(s["f5"], 3), up5=round(s["up5"], 1), base_f5=round(b["f5"], 3), base_up5=round(b["up5"], 1),
                                     placebo_f5=round(pm, 3), expected=bool(good))
            row.append(f"{nm[:1]} n {s['n']:3d} | 1d {s['f1']:+.2f}% 3d {s['f3']:+.2f}% 5d {s['f5']:+.2f}% (up after 5 days {s['up5']:.0f}%) | same-side days 5d {b['f5']:+.2f}% (up {b['up5']:.0f}%) | nearby levels 5d {pm:+.2f}% | {'as expected' if good else 'NOT as expected'}")
        RES[kind][L]["works"] = bool(ok)
        P(f"   EMA{L:<3d} " + "\n          ".join(row) + f"\n          -> WORKS AS THE OWNER SAYS: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partN_result_v1.json"), "w"), indent=1)
P("\ndone")
