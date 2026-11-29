"""OPT-B Part AA: v1.0 / v1.1 / v1.2 unchanged on QQQ, IWM, DIA (2016 - 23 Nov 2026) and 177 single stocks (2016-2023)
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AA). train2:
nice -n 10 ~/mm/venv/bin/python -I optB_partAA_fresh_markets_v1.py ~/mm/betf_out ~/opt_lab/drivers/univ178_daily_2015_2023.parquet <out dir>
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

ETFD, UNIV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True); COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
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


def run(d, c, ac, S, mask, lo, hi):
    ok = np.where((d >= lo) & (d <= hi))[0]
    if len(ok) < 2:
        return dict(trades=0, E=0.0, cagr=0.0, drop=0.0, worst=0.0, mean=np.nan), pd.DataFrame(columns=["entry", "raw"])
    t0, t1 = ok[0], ok[-1]; yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos[0]:
            i = pos[0]
            if S["ex5"][t]:
                raw = ac[t] / ac[i] - 1 - COMM / c[i]; eq = pos[1] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append(dict(entry=d[i], raw=raw, exc=raw - (t - i) * (S["mu"][i] if np.isfinite(S["mu"][i]) else 0.0))); pos = None; done = True
            else:
                v = pos[1] * ac[t] / ac[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and mask[t] and t < t1:
            pos = (t, eq)
    D = pd.DataFrame(T, columns=["entry", "raw", "exc"])
    return dict(trades=int(len(D)), E=round(float(D.exc.sum() * 100 / yrs), 2) if len(D) else 0.0, cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2) if len(D) else 0.0, mean=float(D.raw.mean()) if len(D) else np.nan), D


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


VERS = ("v10", "v11", "v12"); RES = {"etf": {}, "stocks": {}}
P("INDEX ETFs, 2016-01-04 .. 2026-11-23 (and halves)")
etf_E = {}
for tk in ("QQQ", "IWM", "DIA"):
    px = pd.read_csv(os.path.join(ETFD, f"{tk}_daily.csv")); dv = pd.read_csv(os.path.join(ETFD, f"{tk}_div.csv"))
    d, ao, ah, al, ac, c = adjust_etf(px, dv); S = signals(ao, ah, al, ac); RES["etf"][tk] = {}
    for v in VERS:
        RES["etf"][tk][v] = {}
        for nm, lo, hi in (("2016-2026", "2016-01-04", "2026-11-23"), ("2016-2020", "2016-01-04", "2020-12-31"), ("2021-2026", "2021-01-01", "2026-11-23")):
            s, _ = run(d, c, ac, S, S[v], lo, hi); RES["etf"][tk][v][nm] = s
            P(f"   {tk} {v} {nm}: trades {s['trades']:3d} | edge/yr {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | drop {s['drop']:4.1f}% | worst {s['worst']:+6.2f}%")
    etf_E[tk] = {v: RES["etf"][tk][v]["2016-2026"]["E"] for v in VERS}

P("\nSINGLE STOCKS, 2016-01-04 .. 2023-12-29")
U = pd.read_parquet(UNIV); U["date"] = pd.to_datetime(U.date).dt.strftime("%Y-%m-%d"); rows, alltr = [], []
for tk, g in U.groupby("ticker"):
    g = g.sort_values("date").dropna(subset=["open", "high", "low", "close", "adjclose"])
    g = g[(g.close > 0) & (g.adjclose > 0)]
    if len(g) < 600:
        continue
    d = g.date.values; c = g.close.values.astype(float); f = g.adjclose.values.astype(float) / c
    ao, ah, al, ac = g.open.values * f, g.high.values * f, g.low.values * f, g.adjclose.values.astype(float)
    S = signals(ao, ah, al, ac); r = dict(ticker=tk)
    for v in VERS:
        s, D = run(d, c, ac, S, S[v], "2016-01-04", "2023-12-29"); r[f"{v}_E"] = s["E"]; r[f"{v}_n"] = s["trades"]; r[f"{v}_worst"] = s["worst"]
        D = D.assign(ticker=tk, ver=v); alltr.append(D)
    rows.append(r)
R = pd.DataFrame(rows); TR = pd.concat(alltr)
R.to_csv(os.path.join(OUT, "partAA_stocks_v1.csv"), index=False); TR.to_csv(os.path.join(OUT, "partAA_stock_trades_v1.csv"), index=False)


def sign_test(diff):
    diff = diff[diff != 0]; k = int((diff > 0).sum()); nn = len(diff)
    if nn == 0:
        return k, nn, 1.0
    p = sum(math.comb(nn, j) for j in range(0, min(k, nn - k) + 1)) / 2 ** nn * 2
    return k, nn, min(1.0, p)


P(f"   stocks used: {len(R)}")
for a, b in (("v10", "v11"), ("v11", "v12")):
    diff = R[f"{b}_E"] - R[f"{a}_E"]; k, nn, p = sign_test(diff.values)
    ta, tb = TR[TR.ver == a], TR[TR.ver == b]
    worst5 = ta.raw.quantile(0.05); wa = ta[ta.raw <= worst5]
    key = set(zip(tb.ticker, tb.entry)); removed = sum((t, e) not in key for t, e in zip(wa.ticker, wa.entry))
    etf_up = sum(etf_E[tk][b] > etf_E[tk][a] for tk in etf_E)
    st = dict(etf_higher=int(etf_up), stocks_higher=k, stocks_differ=nn, sign_p=round(p, 4), median_diff=round(float(diff.median()), 3), mean_diff=round(float(diff.mean()), 3),
              pooled_mean_a=round(float(ta.raw.mean() * 100), 3), pooled_mean_b=round(float(tb.raw.mean() * 100), 3), trades_a=len(ta), trades_b=len(tb),
              worst5pct_removed=f"{removed}/{len(wa)}")
    st["verdict"] = ("CONFIRMED" if etf_up >= 2 and k > nn - k and p < 0.05 else
                     ("same direction, not significant" if etf_up >= 2 and k > nn - k else "fails"))
    RES["stocks"][f"{b} vs {a}"] = st
    P(f"\n   {b} vs {a}: ETFs higher {etf_up}/3 | stocks higher {k} of {nn} that differ (sign p {p:.4f}) | per-stock edge diff median {st['median_diff']:+.3f} mean {st['mean_diff']:+.3f}"
      f" | pooled mean per trade {st['pooled_mean_a']:+.3f}% -> {st['pooled_mean_b']:+.3f}% ({len(ta)} -> {len(tb)} trades) | stocks' 5% worst trades removed {st['worst5pct_removed']}"
      f" -> {st['verdict']}")
json.dump(RES, open(os.path.join(OUT, "partAA_result_v1.json"), "w"), indent=1)
P("\ndone")
