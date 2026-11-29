"""OPT-B Part AB: the v1.1 dip-buy on several index ETFs from one account (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AB).
train2:  nice -n 10 ~/mm/venv/bin/python -I optB_partAB_multi_market_v1.py ~/mm/betf_out <out dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

B0 = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)  # noqa: E731


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


def signals(ao, ah, al, ac):
    n = len(ac); r2 = rsi(ac, 2); cum = r2 + shift(r2, 1)
    sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
    book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5)
    E = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().to_numpy(copy=True) for L in (20, 60, 120, 250)}
    for L in E:
        E[L][:L] = np.nan
    pc = shift(ac, 1)
    two = sum(B0((pc > shift(E[L], 1)) & (ac < E[L])).astype(int) for L in E) >= 2
    rej = B0((pc < shift(E[20], 1)) & (ah >= E[20]) & (np.maximum(ao, ac) <= E[20])) | B0((pc < shift(E[60], 1)) & (ah >= E[60]) & (np.maximum(ao, ac) <= E[60]))
    rej6 = B0(pd.Series(rej.astype(float)).rolling(6, min_periods=1).max().values)
    mu = pd.Series(ac / pc - 1).rolling(252, min_periods=200).mean().values
    return dict(v10=book, v11=book & ~two, v12=book & ~two & ~rej6, ex5=ex5, mu=mu)


def adjust_etf(px, dv):
    d = px.date.astype(str).str[:10].values; o, h, l, c = (px[k].values.astype(float) for k in ("open", "high", "low", "close")); n = len(d)
    Dv = np.zeros(n)
    for e, am in zip(dv.ex_date, dv.amount):
        k = int(np.searchsorted(d, str(e)[:10]))
        if k < n:
            Dv[k] += am
    ac = np.empty(n); ac[0] = c[0]
    for k in range(1, n):
        ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
    f = ac / c; return d, o * f, h * f, l * f, ac, c



ETFD, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
M = {}
for tk in ("SPY", "QQQ", "DIA", "IWM"):
    px = pd.read_csv(os.path.join(ETFD, f"{tk}_daily.csv")); dv = pd.read_csv(os.path.join(ETFD, f"{tk}_div.csv"))
    d, ao, ah, al, ac, c = adjust_etf(px, dv); S = signals(ao, ah, al, ac); r2 = rsi(ac, 2); S["cum"] = r2 + shift(r2, 1)
    M[tk] = dict(d=d, ac=ac, c=c, **S)
dates = M["SPY"]["d"]
for tk in M:
    assert (M[tk]["d"] == dates).all(), tk
t0 = int(np.argmax(dates >= "2016-01-04")); t1 = len(dates) - 1


def run(markets, slots, frac, ver="v11", lo="2016-01-04", hi="2026-11-23"):
    a = int(np.argmax(dates >= lo)); b = int(np.where(dates <= hi)[0][-1]); yrs = (pd.Timestamp(dates[b]) - pd.Timestamp(dates[a])).days / 365.25
    cash, pos, EQ, trades, inv = 1.0, {}, [], 0, 0
    for t in range(a, b + 1):
        exited = set()
        for tk in list(pos):                                                 # exits at the close
            p = pos[tk]
            if t > p["i"] and M[tk]["ex5"][t]:
                raw = M[tk]["ac"][t] / M[tk]["ac"][p["i"]] - 1 - COMM / M[tk]["c"][p["i"]]
                cash += p["amt"] * (1 + raw); del pos[tk]; exited.add(tk)
        val = cash + sum(p["amt"] * M[tk]["ac"][t] / M[tk]["ac"][p["i"]] for tk, p in pos.items())
        if t < b:
            cand = [tk for tk in markets if tk not in pos and tk not in exited and M[tk][ver][t]]
            cand.sort(key=lambda tk: M[tk]["cum"][t])
            for tk in cand:
                if len(pos) >= slots:
                    break
                amt = min(frac * val, cash)
                if amt <= 1e-9:
                    break
                cash -= amt; pos[tk] = dict(i=t, amt=amt); trades += 1
        val = cash + sum(p["amt"] * M[tk]["ac"][t] / M[tk]["ac"][p["i"]] for tk, p in pos.items())
        EQ.append(val); inv += bool(pos)
    E = pd.Series(EQ); dr = E.pct_change().fillna(0)
    return dict(cagr=round(float((E.iloc[-1] ** (1 / yrs) - 1) * 100), 2), drop=round(float((1 - E / E.cummax()).max() * 100), 1),
                sharpe=round(float(dr.mean() / dr.std() * np.sqrt(252)), 2), trades=trades, invested=round(inv / len(E) * 100, 1))


LINES = (("AB0 SPY only", ["SPY"], 1, 1.0, "v11"), ("AB1 4 ETFs, 1 at a time", ["SPY", "QQQ", "DIA", "IWM"], 1, 1.0, "v11"),
         ("AB2 SPY/QQQ/DIA, 1 at a time", ["SPY", "QQQ", "DIA"], 1, 1.0, "v11"), ("AB3 4 ETFs, up to 2 x 50%", ["SPY", "QQQ", "DIA", "IWM"], 2, 0.5, "v11"),
         ("AB4 SPY/QQQ/DIA, up to 2 x 50%", ["SPY", "QQQ", "DIA"], 2, 0.5, "v11"), ("AB5 SPY/QQQ/DIA, up to 3 x 33%", ["SPY", "QQQ", "DIA"], 3, 1 / 3, "v11"),
         ("AB6 SPY/QQQ/DIA, up to 2 x 50%, v1.2", ["SPY", "QQQ", "DIA"], 2, 0.5, "v12"))
PER = (("2016-2020", "2016-01-04", "2020-12-31"), ("2021-Nov 2026", "2021-01-01", "2026-11-23"), ("2016-Nov 2026", "2016-01-04", "2026-11-23"))
RES = {}
for lab, mk, sl, fr, ver in LINES:
    RES[lab] = {nm: run(mk, sl, fr, ver, lo, hi) for nm, lo, hi in PER}
    P(f"\n{lab}")
    for nm, _, _ in PER:
        s = RES[lab][nm]
        P(f"   {nm:14s} CAGR {s['cagr']:+6.2f}% | largest drop {s['drop']:5.1f}% | Sharpe {s['sharpe']:+.2f} | trades {s['trades']:4d} | days invested {s['invested']:5.1f}%")
for nm, lo, hi in PER:
    a = int(np.argmax(dates >= lo)); b = int(np.where(dates <= hi)[0][-1]); yrs = (pd.Timestamp(dates[b]) - pd.Timestamp(dates[a])).days / 365.25
    ac = M["SPY"]["ac"][a:b + 1]; P(f"SPY buy and hold {nm}: CAGR {((ac[-1] / ac[0]) ** (1 / yrs) - 1) * 100:+.2f}% | largest drop {(1 - ac / np.maximum.accumulate(ac)).max() * 100:.1f}%")
base = RES["AB0 SPY only"]
P("\nREADING (fixed): beats AB0 = CAGR higher in both halves AND whole-span drop <= 1.25 x AB0's; then prefer the higher Sharpe")
for lab, *_ in LINES[1:]:
    r = RES[lab]; ok = all(r[h]["cagr"] > base[h]["cagr"] for h in ("2016-2020", "2021-Nov 2026")) and r["2016-Nov 2026"]["drop"] <= 1.25 * base["2016-Nov 2026"]["drop"]
    r["beats_AB0"] = bool(ok)
    P(f"   {lab:38s} CAGR {r['2016-2020']['cagr']:+.2f} / {r['2021-Nov 2026']['cagr']:+.2f} vs {base['2016-2020']['cagr']:+.2f} / {base['2021-Nov 2026']['cagr']:+.2f}"
      f" | drop {r['2016-Nov 2026']['drop']:.1f}% vs limit {1.25 * base['2016-Nov 2026']['drop']:.1f}% | Sharpe {r['2016-Nov 2026']['sharpe']:+.2f} -> BEATS: {ok}")
json.dump(RES, open(os.path.join(OUT, "partAB_result_v1.json"), "w"), indent=1)
P("\ndone")
