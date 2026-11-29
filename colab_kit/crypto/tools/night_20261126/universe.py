"""PREREG_2026-11-26_dip-universe_v1.md (D:\\0dte\\colab_kit\\crypto). train2: cd ~/cdip && nice -n 10 ~/venv/bin/python -I -W ignore universe.py"""
import itertools
import os
import sys

import numpy as np
import pandas as pd

HOME = os.path.expanduser("~")
FEE, FUND = 0.0005, 0.0003
D18 = ["BTC", "ETH", "SOL", "XRP", "AAVE", "ADA", "ARB", "ATOM", "AVAX", "BCH", "BNB", "DOGE", "DOT", "LINK", "LTC", "NEAR", "SUI", "UNI"]
C14 = ["BTC", "ETH", "BNB", "LTC", "XRP", "ADA", "LINK", "BCH", "DOGE", "ATOM", "TRX", "XLM", "ETC", "EOS"]


def rsi(c, n=2):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 * u / (u + dn)


def load(kind, vol_min, names=None, t_end=None):
    out = {}
    d = f"{HOME}/cdip/vision_{kind}"
    for f in sorted(os.listdir(d)):
        s = f[:-4].replace("USDT", "")
        if names is not None and s not in names:
            continue
        k = pd.read_csv(f"{d}/{f}")
        if len(k) < 260:
            continue
        ot = k.open_time.astype("int64")
        ot = np.where(ot > 1e14, ot // 1000, ot)                     # some newer files are in microseconds
        k.index = pd.to_datetime(ot, unit="ms", utc=True)
        k = k[~k.index.duplicated()].sort_index()
        if t_end is not None:
            k = k[k.index < t_end]
        c = k.close.astype(float)
        r = rsi(c); cum = r + r.shift(1)
        E = {L: c.ewm(span=L, adjust=False).mean().where(np.arange(len(c)) >= L) for L in (20, 60, 120, 250)}
        pc = c.shift(1)
        two = sum(((pc > E[L].shift(1)) & (c < E[L])).astype(int) for L in E) >= 2
        qv = k.quote_volume.astype(float).shift(1).rolling(30, min_periods=20).median()
        elig = (np.arange(len(c)) >= 250) & ((qv >= vol_min) if vol_min else True)
        sig = elig & (c > c.rolling(200).mean()) & (cum < 35) & ~two
        out[s] = pd.DataFrame(dict(c=c, lo=k.low.astype(float), cum=cum, sig=sig.fillna(False), ex=(c > c.rolling(5).mean()).fillna(False),
                                   elig=pd.Series(elig, index=k.index).fillna(False)))
    return out


def trades(M):
    rows = []
    for s, P in M.items():
        c, n, i = P.c.values, len(P), 0
        T = []
        while i < n:
            if P.sig.values[i]:
                j = i + 1
                while j < n and not P.ex.values[j]:
                    j += 1
                j = min(j, n - 1)                               # delisted / data end: closed at the last close
                if j <= i:
                    break
                T.append((P.index[i], c[j] / c[i] - 1 - 2 * FEE - FUND * (j - i), j - i)); i = j + 1
            else:
                i += 1
        if not T:
            continue
        h = max(1, int(round(np.mean([t[2] for t in T]))))
        fwd = (P.c.shift(-h) / P.c - 1 - 2 * FEE - FUND * h)[P.elig & (P.c > P.c.rolling(200).mean())]
        base = fwd.dropna().mean()
        rows += [dict(s=s, d=t[0], ret=t[1], ex=t[1] - base) for t in T]
    T = pd.DataFrame(rows)
    v = T.groupby(T.d.dt.date).ex.mean().values; rng = np.random.default_rng(3)
    p = float(np.mean(v[rng.integers(0, len(v), (10000, len(v)))].mean(1) <= 0))
    return T, p


def book(M, f, K):
    days = sorted(set().union(*[P.index for P in M.values()]))
    last = {s: P.index[-1] for s, P in M.items()}
    eq, pos, curve, wins = 1.0, {}, [], []
    SIG = {}
    for s, P in M.items():
        for d0, cv in zip(P.index[P.sig.values], P.cum.values[P.sig.values]):
            SIG.setdefault(d0, []).append((cv, s))
    for d in days:
        pnl = worst = 0.0
        for s, q in pos.items():
            P = M[s]
            if d not in P.index:
                continue
            c, lo = P.at[d, "c"], P.at[d, "lo"]
            worst += q["n"] * (q["last"] - lo); pnl += q["n"] * (c - q["last"]) - q["n"] * q["last"] * FUND; q["last"] = c
        if worst >= eq:
            curve.append((d, 0.0)); break
        eq += pnl
        for s in list(pos):
            P, q = M[s], pos[s]
            if (d in P.index and d > q["d0"] and P.at[d, "ex"]) or d >= last[s]:
                eq -= q["n"] * q["last"] * FEE; wins.append(q["last"] > q["e"]); del pos[s]
        cand = sorted((cv, s) for cv, s in SIG.get(d, []) if s not in pos and d < last[s])
        for _, s in cand:
            if len(pos) >= K or eq <= 0:
                break
            c = M[s].at[d, "c"]; n = f * eq / c; eq -= n * c * FEE
            pos[s] = dict(n=n, last=c, e=c, d0=d)
        curve.append((d, eq))
    E = pd.Series(dict(curve))
    E = E[E.index >= E.index[0] + pd.Timedelta(days=250)]
    yrs = (E.index[-1] - E.index[0]).days / 365.25
    cagr = (E.iloc[-1] / E.iloc[0]) ** (1 / yrs) - 1 if E.iloc[-1] > 0 else -1.0
    v = E.values; g1, dd1 = [], []
    for i in range(0, len(v) - 365, 7):
        w = v[i:i + 366]; g1.append(w[-1] / w[0]); dd1.append((w / np.maximum.accumulate(w) - 1).min())
    yr = " ".join(f"{y}:{g.iloc[-1] / g.iloc[0] - 1:+.0%}" for y, g in E.groupby(E.index.year))
    return dict(cagr=cagr, mdd=float((E / E.cummax() - 1).min()), med1=float(np.median(g1)), p50=float(np.mean(np.array(dd1) < -0.5)),
                win=float(np.mean(wins)) if wins else np.nan, n=len(wins), yrs=yr)


def show(nm, M):
    T, p = trades(M)
    print(f"  {nm}: coins with trades {T.s.nunique()} | trades {len(T)} won {(T.ret>0).mean():.1%} mean {T.ret.mean()*100:+.2f}% "
          f"excess {T.ex.mean()*100:+.2f}% P {p:.4f}", flush=True)
    return T, p


if __name__ == "__main__":
    t_end = {"futures": pd.Timestamp("2026-11-01", tz="UTC"), "spot": pd.Timestamp("2021-01-01", tz="UTC")}
    R = {}
    for per, kind, vmin, small in (("D", "futures", 20e6, D18), ("C", "spot", 5e6, C14)):
        MB = load(kind, vmin, t_end=t_end[kind]); MS = load(kind, None, names=small, t_end=t_end[kind])
        print(f"\n===== {per} ({kind}): broad universe {len(MB)} coins with >= 260 days; small list {len(MS)} =====", flush=True)
        TB, pB = show("broad", MB); TS, pS = show("small", MS)
        res = {}
        for nm, M in (("broad", MB), ("small", MS)):
            for f, K in itertools.product((0.10, 0.15, 0.20), (5, 10, 20)):
                b = book(M, f, K); res[(nm, f, K)] = b
                print(f"   {nm:5s} f {f:.0%} K {K:2d}: CAGR {b['cagr']:+6.1%} maxDD {b['mdd']:+6.1%} median 1y x{b['med1']:.2f} "
                      f"P(DD>50%) {b['p50']:.0%} | book trades {b['n']} won {b['win']:.0%} | {b['yrs']}", flush=True)
        R[per] = dict(TB=TB, pB=pB, res=res)
    print("\n===== VERDICT =====")
    pick = {}
    for nm in ("broad", "small"):
        ok = {k: v for k, v in R["D"]["res"].items() if k[0] == nm and v["p50"] <= 0.05}
        pick[nm] = max(ok, key=lambda k: ok[k]["cagr"]) if ok else None
        print(f"   D-chosen {nm}: {pick[nm]} -> D CAGR {R['D']['res'][pick[nm]]['cagr']:+.1%}, C CAGR {R['C']['res'][pick[nm]]['cagr']:+.1%}")
    c1 = all(R[p]["TB"].ex.mean() > 0 and R[p]["pB"] < 0.05 for p in ("D", "C"))
    c2 = all((R[p]["TB"].ret > 0).mean() >= 0.60 for p in ("D", "C"))
    c3 = all(R[p]["res"][pick["broad"]]["cagr"] > R[p]["res"][pick["small"]]["cagr"] for p in ("D", "C"))
    print(f"   broad excess>0 & P<0.05 on D and C: {c1}; win rate >= 60% both: {c2}; broad book beats small book on both: {c3} -> {'PASS' if c1 and c2 and c3 else 'FAIL'}")
    for p in ("D", "C"):
        b = R[p]["res"][pick["broad"]]
        print(f"   $5,000 at the chosen broad setting, {p}: about ${5000*b['cagr']:,.0f} a year (CAGR {b['cagr']:+.1%}, max drawdown {b['mdd']:+.0%})")
    print("done")
