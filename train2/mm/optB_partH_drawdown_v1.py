"""OPT-B Part H: lowering the dip-buy rule's drawdown (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part H).
Runs on train2 after optB_scrutiny_v1.py (reads its stitched files).  python -I optB_partH_drawdown_v1.py <mm dir> <fwdB dir>
"""
import json
import sys

import numpy as np
import pandas as pd

MM, FWD = sys.argv[1], sys.argv[2]; OUT = f"{MM}/out/optB"; CUT = "2026-07-09"; COMM, SLIP = 0.009, 0.01
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
P = lambda *a: print(*a, flush=True)  # noqa: E731

S = pd.read_csv(f"{OUT}/stitched_daily.csv"); dv = pd.read_csv(f"{OUT}/stitched_div.csv")
d = S.date.astype(str).str[:10].values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
Dv = np.zeros(n)
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
tr = np.empty(n); tr[0] = c[0]
for k in range(1, n):
    tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = tr / c; ac, ah, al, ao = tr, h * fac, l * fac, o * fac


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


r2 = rsi(ac, 2); cum = r2 + shift(r2, 1)
sma5 = pd.Series(ac).rolling(5).mean().values; sma200 = pd.Series(ac).rolling(200).mean().values
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
vol20 = pd.Series(rtr).rolling(20).std().values * np.sqrt(252)
pc = shift(ac, 1); atr14 = pd.Series(np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))).rolling(14).mean().values
V = pd.read_csv(f"{FWD}/data/VIX_History.csv"); V["dd"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = V.set_index("dd").CLOSE.reindex(d).ffill().values; vprev = shift(vix, 1)
sig = (np.nan_to_num(cum, nan=1e9) < 35) & (np.nan_to_num(ac - sma200, nan=-1.0) > 0)
up5 = np.nan_to_num(ac - sma5, nan=-1.0) > 0


def size_of(kind, t):
    if kind == "vol":
        return float(min(1.0, 0.15 / vol20[t])) if np.isfinite(vol20[t]) and vol20[t] > 0 else 1.0
    if kind == "vix":
        v = vprev[t]
        return 1.0 if v < 20 else (0.5 if v < 30 else 0.25)
    return 1.0


def run(lo, hi, cstop=None, size="flat", atr_stop=None):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd = 1.0, 1.0, 0.0; T = []; pos = None
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos["i"]:
            i, w = pos["i"], pos["w"]
            fill, legs, why = None, 0, None
            if atr_stop is not None and al[t] <= pos["stop"]:
                fill, legs, why = min(ao[t], pos["stop"]) / fac[t], 1, "atr stop"
            elif up5[t]:
                fill, why = c[t], "close>SMA5"
            elif cstop is not None and c[t] <= c[i] * (1 - cstop):
                fill, why = c[t], "close stop"
            if fill is not None and why != "close>SMA5" and why != "close stop":
                # intraday stop: mark the account to the fill, not to the close
                eq = pos["eq0"] * (1 + w * ((fill * fac[t] / ac[i]) - 1))
            else:
                eq = pos["eq0"] * (1 + w * (ac[t] / ac[i] - 1))
            if fill is not None:
                div = float(Dv[i + 1:t + 1].sum()); raw = (fill + div - c[i] - COMM - SLIP * legs) / c[i]
                eq = pos["eq0"] * (1 + w * raw)
                T.append(dict(entry=d[i], exit=d[t], w=w, raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
        if pos is None and not done and sig[t] and t < t1:
            pos = dict(i=t, w=size_of(size, t), eq0=eq, stop=(al[t] - atr_stop * atr14[t]) if atr_stop is not None else -np.inf)
    if pos is not None:                                           # open at the period's end: dropped, account restored
        eq = pos["eq0"]
    D = pd.DataFrame(T); cagr = (eq ** (1 / yrs) - 1) * 100
    return dict(trades=int(len(D)), avg_size=round(float(D.w.mean()), 3) if len(D) else None, total=round((eq - 1) * 100, 1), cagr=round(cagr, 2),
                largest_drop=round(mdd * 100, 1), mar=round(cagr / (mdd * 100), 3) if mdd > 0 else None,
                worst_effect=round(float((D.w * D.raw).min() * 100), 2) if len(D) else None, E=round(float((D.w * D.exc).sum() * 100 / yrs), 2) if len(D) else 0.0,
                stops=int((D.why != "close>SMA5").sum()) if len(D) else 0), D


LINES = (("H0 book rule", {}), ("H1 close stop 3%", dict(cstop=0.03)), ("H2 close stop 5%", dict(cstop=0.05)), ("H3 volatility size (15% target)", dict(size="vol")),
         ("H4 VIX size (100 / 50 / 25%)", dict(size="vix")), ("H5 volatility size + close stop 5%", dict(size="vol", cstop=0.05)),
         ("H6 VIX size + close stop 5%", dict(size="vix", cstop=0.05)), ("H7 stop 3 ATR (reference)", dict(atr_stop=3.0)))
RES = {}
for lab, kw in LINES:
    RES[lab] = {}
    P(f"\n{lab}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, **kw); RES[lab][nm] = s
        P(f"   {nm:18s} trades {s['trades']:3d} size {s['avg_size']} | CAGR {s['cagr']:+5.2f}% | largest drop {s['largest_drop']:5.1f}% | MAR {s['mar']} | worst trade on the account {s['worst_effect']:+6.2f}% | E {s['E']:+5.2f} | stopped {s['stops']}")
P("\nREADING (fixed): lowers = drop below the book's in >= 3 of 4 periods and never above it by more than 1 point; worth it = also MAR >= the book's in >= 3 of 4")
base = RES["H0 book rule"]; PN = [p[0] for p in PER]
for lab, _ in LINES[1:]:
    r = RES[lab]; below = sum(r[p]["largest_drop"] < base[p]["largest_drop"] for p in PN); worse = any(r[p]["largest_drop"] > base[p]["largest_drop"] + 1.0 for p in PN)
    mar = sum((r[p]["mar"] or 0) >= (base[p]["mar"] or 0) for p in PN); lowers = below >= 3 and not worse; worth = lowers and mar >= 3
    RES[lab]["verdict"] = dict(drop_lower_in=int(below), worse_by_more_than_1pt=bool(worse), mar_at_least_book_in=int(mar), lowers=bool(lowers), worth_it=bool(worth))
    P(f"   {lab:38s} drop lower in {below}/4 | worse by >1 pt somewhere: {worse} | MAR >= book in {mar}/4 -> LOWERS: {lowers} | WORTH IT: {worth}")
json.dump(RES, open(f"{OUT}/optB_partH_result_v1.json", "w"), indent=1)
P("\ndone")
