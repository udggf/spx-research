"""OPT-B Part AF: v1.0 / v1.1 / v1.2 on ^GSPC 1963-1993 and five foreign indices (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AF).
train2:  ~/mm/venv/bin/python -I optB_partAF_indices_v1.py <hist dir with the Yahoo JSON files> <out json>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

H, OUTJ = sys.argv[1], sys.argv[2]; COMMF = 0.00002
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
    mu = pd.Series(c / pc - 1).rolling(252, min_periods=200).mean().values
    return dict(v10=book, v11=book & ~two, v12=book & ~two & ~rej6, ex5=ex5, mu=mu)


def run(d, c, S, mask, t0, t1):
    yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25; eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos[0]:
            i = pos[0]
            if S["ex5"][t]:
                raw = c[t] / c[i] - 1 - COMMF; eq = pos[1] * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append((raw, raw - (t - i) * (S["mu"][i] if np.isfinite(S["mu"][i]) else 0.0))); pos = None; done = True
            else:
                v = pos[1] * c[t] / c[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and mask[t] and t < t1:
            pos = (t, eq)
    R = np.array([x[0] for x in T]); X = np.array([x[1] for x in T])
    return dict(trades=len(T), E=round(float(X.sum() * 100 / yrs), 2) if len(T) else 0.0, cagr=round((eq ** (1 / yrs) - 1) * 100, 2), drop=round(mdd * 100, 1),
                worst=round(float(R.min() * 100), 2) if len(T) else 0.0, win=round(float((R > 0).mean() * 100), 1) if len(T) else 0.0,
                mean=round(float(R.mean() * 100), 3) if len(T) else 0.0), R


SAMPLES = (("GSPC", "^GSPC 1963-1993", "1963-01-01", "1993-12-31"), ("N225", "^N225 Japan", None, "2026-11-23"), ("FTSE", "^FTSE UK", None, "2026-11-23"),
           ("GDAXI", "^GDAXI Germany", None, "2026-11-23"), ("HSI", "^HSI Hong Kong", None, "2026-11-23"), ("AXJO", "^AXJO Australia", None, "2026-11-23"))
RES, POOL = {}, {v: [] for v in ("v10", "v11", "v12")}
for f, lab, lo, hi in SAMPLES:
    r = json.load(open(os.path.join(H, f + ".json")))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; off = r["meta"].get("gmtoffset", 0)
    D = pd.DataFrame({"date": pd.to_datetime(np.array(r["timestamp"]) + off, unit="s").strftime("%Y-%m-%d"), "open": q["open"], "high": q["high"],
                      "low": q["low"], "close": q["close"]}).dropna().drop_duplicates("date", keep="last").reset_index(drop=True)
    D = D[(D.close > 0) & (D.high >= D.low)].reset_index(drop=True)
    bad = (D.high == D.low) | (D.high < D.close) | (D.low > D.close)                    # amended check (see prereg)
    yb = bad.groupby(D.date.str[:4]).mean(); badyears = sorted(y for y, v in yb.items() if v > 0.20)
    keep_from = str(int(max(badyears)) + 1) if badyears else D.date.str[:4].min()
    D = D[D.date.str[:4] >= keep_from].reset_index(drop=True)
    d, o, h, l, c = D.date.values, *(D[k].values.astype(float) for k in ("open", "high", "low", "close"))
    S = signals(o, h, l, c)
    t0 = 260 if lo is None else max(260, int(np.argmax(d >= lo))); t1 = int(np.where(d <= hi)[0][-1])
    RES[lab] = dict(bad_years_dropped=len(badyears), first_bad=badyears[:1], last_bad=badyears[-1:], data_from=d[0], scored=f"{d[t0]} .. {d[t1]}")
    P(f"\n{lab}: rows {len(D)} after dropping {len(badyears)} years with >20% missing intraday range (last bad year {badyears[-1] if badyears else '-'}); scored {d[t0]} .. {d[t1]}")
    for v in ("v10", "v11", "v12"):
        s, R = run(d, c, S, S[v], t0, t1); RES[lab][v] = s; POOL[v].extend(R.tolist())
        P(f"   {v}: trades {s['trades']:4d} | edge/yr {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | win {s['win']:5.1f}% | mean {s['mean']:+.3f}%")
P("\nREADING (fixed): confirmed = edge higher in >= 4 of 6 samples AND pooled per-trade mean higher")
for a, b in (("v10", "v11"), ("v11", "v12")):
    k = sum(RES[lab][b]["E"] > RES[lab][a]["E"] for _, lab, _, _ in SAMPLES); pa, pb = float(np.mean(POOL[a]) * 100), float(np.mean(POOL[b]) * 100)
    ok = k >= 4 and pb > pa; RES[f"{b} vs {a}"] = dict(samples_higher=k, pooled_a=round(pa, 3), pooled_b=round(pb, 3), n_a=len(POOL[a]), n_b=len(POOL[b]), confirmed=bool(ok))
    P(f"   {b} vs {a}: edge higher in {k}/6 | pooled mean per trade {pa:+.3f}% ({len(POOL[a])}) -> {pb:+.3f}% ({len(POOL[b])}) -> CONFIRMED: {ok}")
json.dump(RES, open(OUTJ, "w"), indent=1)
P("done")
