"""OPT-B Part AG: trade the dip only when the trailing 252-session lag-1 autocorrelation of daily returns is negative
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AG). train2:
~/mm/venv/bin/python -I optB_partAG_autocorr_switch_v1.py <hist dir> <stitched_daily_now.csv> <stitched_div_now.csv> <out json>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

H, SPYF, DIVF, OUTJ = sys.argv[1:5]; COMMF = 0.00002; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
B0 = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)  # noqa: E731


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


def signals(o, h, l, c):
    r2 = rsi(c, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(c).rolling(k).mean().values for k in (5, 200))
    book = B0((cum < 35) & (c > sma200)); ex5 = B0(c > sma5)
    E = {L: pd.Series(c).ewm(span=L, adjust=False).mean().to_numpy(copy=True) for L in (20, 60, 120, 250)}
    for L in E:
        E[L][:L] = np.nan
    pc = shift(c, 1)
    two = sum(B0((pc > shift(E[L], 1)) & (c < E[L])).astype(int) for L in E) >= 2
    rej = B0((pc < shift(E[20], 1)) & (h >= E[20]) & (np.maximum(o, c) <= E[20])) | B0((pc < shift(E[60], 1)) & (h >= E[60]) & (np.maximum(o, c) <= E[60]))
    rej6 = B0(pd.Series(rej.astype(float)).rolling(6, min_periods=1).max().values)
    ret = pd.Series(c / pc - 1)
    mu = ret.rolling(252, min_periods=200).mean().values
    ac = ret.rolling(252).corr(ret.shift(1)).values
    neg = B0(ac < 0)
    return dict(v11=book & ~two, v12=book & ~two & ~rej6, ex5=ex5, mu=mu, neg=neg)


def run(d, c, S, mask, t0, t1, raw_px=None, cumDv=None):
    yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25; pos, T = None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos and S["ex5"][t]:
            i = pos
            raw = ((raw_px[t] + cumDv[t] - cumDv[i] - raw_px[i] - COMM) / raw_px[i]) if raw_px is not None else (c[t] / c[i] - 1 - COMMF)
            T.append((raw, raw - (t - i) * (S["mu"][i] if np.isfinite(S["mu"][i]) else 0.0))); pos = None; done = True
        if pos is None and not done and mask[t] and t < t1:
            pos = t
    R = np.array([x[0] for x in T]); X = np.array([x[1] for x in T])
    return dict(trades=len(T), E=round(float(X.sum() * 100 / yrs), 2) if len(T) else 0.0, worst=round(float(R.min() * 100), 2) if len(T) else 0.0,
                mean=round(float(R.mean() * 100), 3) if len(T) else 0.0)


RES = {}
P("PART AF SAMPLES")
for f, lab, lo, hi in (("GSPC", "^GSPC 1963-1993", "1963-01-01", "1993-12-31"), ("N225", "^N225", None, "2026-11-23"), ("FTSE", "^FTSE", None, "2026-11-23"),
                       ("GDAXI", "^GDAXI", None, "2026-11-23"), ("HSI", "^HSI", None, "2026-11-23"), ("AXJO", "^AXJO", None, "2026-11-23")):
    r = json.load(open(os.path.join(H, f + ".json")))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; off = r["meta"].get("gmtoffset", 0)
    D = pd.DataFrame({"date": pd.to_datetime(np.array(r["timestamp"]) + off, unit="s").strftime("%Y-%m-%d"), "open": q["open"], "high": q["high"],
                      "low": q["low"], "close": q["close"]}).dropna().drop_duplicates("date", keep="last").reset_index(drop=True)
    D = D[(D.close > 0) & (D.high >= D.low)].reset_index(drop=True)
    bad = (D.high == D.low) | (D.high < D.close) | (D.low > D.close)
    yb = bad.groupby(D.date.str[:4]).mean(); by = sorted(y for y, v in yb.items() if v > 0.20)
    if by:
        D = D[D.date.str[:4] > max(by)].reset_index(drop=True)
    d, o, h, l, c = D.date.values, *(D[k].values.astype(float) for k in ("open", "high", "low", "close"))
    S = signals(o, h, l, c); t0 = 260 if lo is None else max(260, int(np.argmax(d >= lo))); t1 = int(np.where(d <= hi)[0][-1])
    RES[lab] = dict(neg_share=round(float(S["neg"][t0:t1 + 1].mean() * 100), 1))
    for v in ("v11", "v12"):
        RES[lab][v] = run(d, c, S, S[v], t0, t1); RES[lab][v + "+AC"] = run(d, c, S, S[v] & S["neg"], t0, t1)
    P(f"   {lab:16s} AC<0 on {RES[lab]['neg_share']:5.1f}% of days | " + " | ".join(f"{k} edge {RES[lab][k]['E']:+5.2f} (n {RES[lab][k]['trades']})" for k in ("v11", "v11+AC", "v12", "v12+AC")))

P("\nSPY 1994-2026 (project file)")
S0 = pd.read_csv(SPYF); dvf = pd.read_csv(DIVF)
d = S0.date.astype(str).str[:10].values; o, h, l, c = (S0[k].values.astype(float) for k in ("open", "high", "low", "close")); n = len(d)
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac_ = np.empty(n); ac_[0] = c[0]
for k in range(1, n):
    ac_[k] = ac_[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = ac_ / c; S = signals(o * fac, h * fac, l * fac, ac_); cumDv = np.cumsum(Dv); RES["SPY"] = {}
for nm, lo, hi in (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
                   ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20")):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); RES["SPY"][nm] = dict(neg_share=round(float(S["neg"][t0:t1 + 1].mean() * 100), 1))
    for v in ("v11", "v12"):
        RES["SPY"][nm][v] = run(d, ac_, S, S[v], t0, t1, c, cumDv); RES["SPY"][nm][v + "+AC"] = run(d, ac_, S, S[v] & S["neg"], t0, t1, c, cumDv)
    r = RES["SPY"][nm]
    P(f"   {nm:20s} AC<0 on {r['neg_share']:5.1f}% of days | " + " | ".join(f"{k} edge {r[k]['E']:+5.2f} (n {r[k]['trades']}, worst {r[k]['worst']:+.2f}%)" for k in ("v11", "v11+AC", "v12", "v12+AC")))

P("\nREADING (fixed): confirmed = edge higher in >= 4 of 6 Part AF samples AND on SPY not lower in >= 3 of 4 periods")
labs = [k for k in RES if k != "SPY"]
for v in ("v11", "v12"):
    k6 = sum(RES[s][v + "+AC"]["E"] > RES[s][v]["E"] for s in labs); k4 = sum(RES["SPY"][p][v + "+AC"]["E"] >= RES["SPY"][p][v]["E"] for p in RES["SPY"])
    ok = k6 >= 4 and k4 >= 3; RES[f"{v} verdict"] = dict(samples_higher=k6, spy_periods_not_lower=k4, confirmed=bool(ok))
    P(f"   AC switch on {v}: higher in {k6}/6 samples | SPY not lower in {k4}/4 periods -> CONFIRMED: {ok}")
json.dump(RES, open(OUTJ, "w"), indent=1)
P("done")
