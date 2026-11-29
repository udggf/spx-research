"""OPT-B Part G: wider search of every number of the dip-buy rule (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part G).
Runs on train2 after optB_scrutiny_v1.py (reads its stitched files).  python -I optB_partG_wide_v1.py <mm dir>
"""
import itertools
import json
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]; OUT = f"{MM}/out/optB"; CUT = "2026-07-09"; COMM = 0.009
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
PN = [p[0] for p in PER]
P = lambda *a: print(*a, flush=True)  # noqa: E731

S = pd.read_csv(f"{OUT}/stitched_daily.csv"); dv = pd.read_csv(f"{OUT}/stitched_div.csv")
dates = S.date.astype(str).str[:10].values; n = len(S); c = S.close.values.astype(float)
Dv = np.zeros(n)
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(dates, e))
    if k < n:
        Dv[k] += am
tr = np.empty(n); tr[0] = c[0]
for k in range(1, n):
    tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
ac = tr; cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
sma = {L: pd.Series(ac).rolling(L).mean().values for L in (3, 5, 7, 10, 15, 20, 50, 100, 150, 200, 250, 300)}
NR = (2, 3, 4, 5, 6, 7, 8, 10, 14); KS = (1, 2, 3); LEV = (5, 10, 15, 20, 25, 30, 35, 40, 45); TL = (0, 50, 100, 150, 200, 250, 300)
EXITS = [("avg", 3), ("avg", 5), ("avg", 7), ("avg", 10), ("avg", 15), ("avg", 20), ("rsi", 65), ("rsi", 75), ("up", 0), ("days", 3), ("days", 5), ("days", 10)]
ELAB = {("avg", k): f"close above {k}-day average" for k in (3, 5, 7, 10, 15, 20)}
ELAB.update({("rsi", 65): "2-day RSI above 65", ("rsi", 75): "2-day RSI above 75", ("up", 0): "first up close", ("days", 3): "after 3 days", ("days", 5): "after 5 days", ("days", 10): "after 10 days"})
R = {p: rsi(ac, p) for p in NR}
SPAN = {}
for nm, lo, hi in PER:
    t0 = int(np.argmax(dates >= lo)); t1 = int(np.where(dates <= hi)[0][-1]); SPAN[nm] = (t0, t1, (pd.Timestamp(dates[t1]) - pd.Timestamp(dates[t0])).days / 365.25)


def nxt_of(cond):
    out = np.full(n + 1, n, int)
    for t in range(n - 1, -1, -1):
        out[t] = t if cond[t] else out[t + 1]
    return out


NXT = {}
for ex in EXITS:
    if ex[0] == "avg":
        NXT[ex] = nxt_of(np.nan_to_num(ac - sma[ex[1]], nan=-1.0) > 0)
    elif ex[0] == "rsi":
        NXT[ex] = nxt_of(np.nan_to_num(R[2], nan=0.0) > ex[1])
    elif ex[0] == "up":
        NXT[ex] = nxt_of(np.nan_to_num(ac - shift(ac, 1), nan=-1.0) > 0)


def trades_fast(sig, ex, t0, t1):
    I, X = [], []; p = int(np.searchsorted(sig, t0)); nS = len(sig)
    while p < nS:
        i = int(sig[p])
        if i >= t1:
            break
        x = i + ex[1] if ex[0] == "days" else int(NXT[ex][i + 1])
        if x > t1:
            break
        I.append(i); X.append(x); p = int(np.searchsorted(sig, x + 1))
    return np.array(I, int), np.array(X, int)


def rets(I, X):
    if not len(I):
        return np.array([]), np.array([])
    raw = (c[X] + cumDv[X] - cumDv[I] - c[I] - COMM) / c[I]
    return raw, raw - (X - I) * mu252[I]


def signal(nr, k, lev, L):
    s = R[nr].copy()
    for j in range(1, k):
        s = s + shift(R[nr], j)
    m = np.nan_to_num(s, nan=1e9) < lev * k
    if L:
        m = m & (np.nan_to_num(ac - sma[L], nan=-1.0) > 0)
    return m


dims = (len(NR), len(KS), len(LEV), len(TL), len(EXITS))
E = np.zeros(dims + (4,)); NT = np.zeros(dims + (4,), int); MEAN = np.full(dims + (4,), np.nan); WORST = np.full(dims + (4,), np.nan); WIN = np.full(dims + (4,), np.nan)
for (i1, nr), (i2, k), (i3, lev), (i4, L) in itertools.product(enumerate(NR), enumerate(KS), enumerate(LEV), enumerate(TL)):
    sig = np.flatnonzero(signal(nr, k, lev, L))
    for i5, ex in enumerate(EXITS):
        for ip, nm in enumerate(PN):
            t0, t1, yrs = SPAN[nm]; I, X = trades_fast(sig, ex, t0, t1); raw, exc = rets(I, X); NT[i1, i2, i3, i4, i5, ip] = len(raw)
            if len(raw):
                E[i1, i2, i3, i4, i5, ip] = exc.sum() * 100 / yrs; MEAN[i1, i2, i3, i4, i5, ip] = raw.mean() * 100
                WORST[i1, i2, i3, i4, i5, ip] = raw.min() * 100; WIN[i1, i2, i3, i4, i5, ip] = (raw > 0).mean() * 100
Sc = np.minimum(E[..., 0], E[..., 1]); PL = np.zeros(dims); AVGX = [j for j, e in enumerate(EXITS) if e[0] == "avg"]
for idx in itertools.product(*[range(d) for d in dims]):
    vals = [Sc[idx]]
    for dd in range(4):
        for st in (-1, 1):
            j = list(idx); j[dd] += st
            if 0 <= j[dd] < dims[dd]:
                vals.append(Sc[tuple(j)])
    if idx[4] in AVGX:
        for st in (-1, 1):
            j = list(idx); j[4] += st
            if j[4] in AVGX:
                vals.append(Sc[tuple(j)])
    PL[idx] = float(np.median(vals))
ELIG = (NT[..., 0] / SPAN[PN[0]][2] >= 4) & (NT[..., 1] / SPAN[PN[1]][2] >= 4)
ref = (0, 1, None, TL.index(200), EXITS.index(("avg", 5)))           # book: RSI 2, 2 days, level 17.5 (not in grid), 200, 5-day exit


def steps(idx):
    return abs(idx[0]) + abs(idx[1] - 1) + min(abs(LEV[idx[2]] - 17.5) / 5, 9) + abs(idx[3] - ref[3]) + (0 if idx[4] == ref[4] else 1)


ALLI = [idx for idx in itertools.product(*[range(d) for d in dims]) if ELIG[idx]]
order = lambda L_: sorted(L_, key=lambda i: (-round(PL[i], 6), steps(i)))  # noqa: E731
G1 = order(ALLI)[0]; G2 = order([i for i in ALLI if TL[i[3]] != 0])[0]


def lab(idx):
    L = TL[idx[3]]
    return (f"RSI {NR[idx[0]]}-day, {KS[idx[1]]} day(s) summed below {LEV[idx[2]] * KS[idx[1]]:g} (average {LEV[idx[2]]:g}), "
            f"{'no trend filter' if not L else f'close above {L}-day average'}, exit {ELAB[EXITS[idx[4]]]}")


def row(idx):
    return {PN[ip]: dict(trades=int(NT[idx + (ip,)]), winners=None if np.isnan(WIN[idx + (ip,)]) else round(float(WIN[idx + (ip,)]), 1),
                         mean=None if np.isnan(MEAN[idx + (ip,)]) else round(float(MEAN[idx + (ip,)]), 3), E=round(float(E[idx + (ip,)]), 2),
                         worst=None if np.isnan(WORST[idx + (ip,)]) else round(float(WORST[idx + (ip,)]), 2)) for ip in range(4)}


def cfg_trades(nr, k, lev, L, ex, names):
    sig = np.flatnonzero(signal(nr, k, lev, L)); out = []
    for nm in names:
        t0, t1, _ = SPAN[nm]; I, X = trades_fast(sig, ex, t0, t1); out += list(zip(I, X))
    return out


def val(nr, k, lev, L, ex):
    tl = cfg_trades(nr, k, lev, L, ex, PN[2:]); I = np.array([a for a, _ in tl]); X = np.array([b for _, b in tl])
    r = rets(I, X)[0]; rs = np.random.default_rng(5); boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)])
    eq, pk, dd = 1.0, 1.0, 0.0
    for i, x in tl:
        for t in range(i + 1, x + 1):
            eq *= ac[t] / ac[t - 1]; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
        eq *= 1 - COMM / c[i]
    Es = []
    for nm in PN[2:]:
        t0, t1, yrs = SPAN[nm]; sig = np.flatnonzero(signal(nr, k, lev, L)); I2, X2 = trades_fast(sig, ex, t0, t1); Es.append(round(float(rets(I2, X2)[1].sum() * 100 / yrs), 2))
    return dict(trades=int(len(r)), mean=round(float(r.mean() * 100), 3), bound=round(float(np.percentile(boot, 5) * 100), 3), worst=round(float(r.min() * 100), 2),
                largest_drop=round(dd * 100, 1), total=round((eq - 1) * 100, 1), E_P3=Es[0], E_P4=Es[1])


def per_all(nr, k, lev, L, ex):
    sig = np.flatnonzero(signal(nr, k, lev, L)); o = {}
    for nm in PN:
        t0, t1, yrs = SPAN[nm]; I, X = trades_fast(sig, ex, t0, t1); raw, exc = rets(I, X)
        o[nm] = dict(trades=int(len(raw)), winners=round(float((raw > 0).mean() * 100), 1) if len(raw) else None, mean=round(float(raw.mean() * 100), 3) if len(raw) else None,
                     E=round(float(exc.sum() * 100 / yrs), 2), worst=round(float(raw.min() * 100), 2) if len(raw) else None)
    return o


BOOKP = (2, 2, 17.5, 200, ("avg", 5)); vb = val(*BOOKP); book_rows = per_all(*BOOKP)
RES = dict(n_config=int(np.prod(dims)), n_eligible=int(ELIG.sum()), book=dict(rows=book_rows, validation=vb))
P(f"PART G: {int(np.prod(dims))} configurations, {int(ELIG.sum())} eligible")
P(f"BOOK: " + " | ".join(f"{k[:2]} n {v['trades']} mean {v['mean']:+.2f}% E {v['E']:+.2f}" for k, v in book_rows.items()) + f"\n   validation {vb}")
for nmc, idx in (("G1 (all)", G1), ("G2 (with a trend filter)", G2)):
    v = val(NR[idx[0]], KS[idx[1]], LEV[idx[2]], TL[idx[3]], EXITS[idx[4]])
    g1 = v["E_P3"] > vb["E_P3"] and v["E_P4"] > vb["E_P4"]; g2 = v["mean"] > 0 and v["bound"] > 0
    g3 = v["worst"] >= 1.5 * vb["worst"] and v["largest_drop"] <= 1.5 * vb["largest_drop"]
    verdict = "IMPROVES ON THE BOOK VALUES (forward-paper candidate)" if (g1 and g2 and g3) else "THE BOOK VALUES STAY"
    RES[nmc] = dict(label=lab(idx), S=round(float(Sc[idx]), 2), plateau=round(float(PL[idx]), 2), rows=row(idx), validation=v, gates=[bool(g1), bool(g2), bool(g3)], verdict=verdict)
    P(f"\nCHOICE {nmc}: {lab(idx)}\n   S {Sc[idx]:+.2f} plateau {PL[idx]:+.2f}\n   " + " | ".join(f"{k[:2]} n {x['trades']} mean {x['mean']:+.2f}% E {x['E']:+.2f} worst {x['worst']}" for k, x in row(idx).items()))
    P(f"   validation {v}\n   gates: E above book in P3 and P4 {g1} | mean and bound above zero {g2} | worst trade and drop within 1.5 x {g3}\n   VERDICT: {verdict}")

P("\nBEST PLATEAU FOR EACH RSI LENGTH (descriptive; nothing chosen from it)")
RES["by_rsi_length"] = {}
for i0, nr in enumerate(NR):
    cand = [i for i in ALLI if i[0] == i0]
    if not cand:
        P(f"  RSI {nr}: no eligible configuration"); continue
    for tag, pool in (("any", cand), ("with trend filter", [i for i in cand if TL[i[3]] != 0])):
        if not pool:
            continue
        b = order(pool)[0]; v = val(NR[b[0]], KS[b[1]], LEV[b[2]], TL[b[3]], EXITS[b[4]])
        RES["by_rsi_length"][f"{nr} {tag}"] = dict(label=lab(b), plateau=round(float(PL[b]), 2), S=round(float(Sc[b]), 2), rows=row(b), validation=v)
        P(f"  RSI {nr:2d} [{tag:17s}] plateau {PL[b]:+5.2f} | {lab(b)}\n        " + " | ".join(f"{k[:2]} n {x['trades']:3d} mean {x['mean']:+.2f}% E {x['E']:+5.2f}" for k, x in row(b).items()) +
          f"\n        2016-26: mean {v['mean']:+.3f}% bound {v['bound']:+.3f}% worst {v['worst']}% largest drop {v['largest_drop']}% total {v['total']}%")

P("\nMAP: RSI length x level, at 2 days summed, 200-day filter, 5-day exit (average trade % / edge a year E, each period)")
MAPD = {}
for nr in NR:
    for lev in (5, 10, 15, 17.5, 20, 25, 30, 35, 40, 45):
        MAPD[f"{nr}|{lev:g}"] = per_all(nr, 2, lev, 200, ("avg", 5))
    P(f"  RSI {nr:2d}: " + " ".join(f"[{lev:g}: " + "/".join(f"{MAPD[f'{nr}|{lev:g}'][p]['E']:+.1f}" for p in PN) + "]" for lev in (5, 10, 17.5, 25, 35, 45)))
RES["map"] = MAPD; RES["levels"] = [5, 10, 15, 17.5, 20, 25, 30, 35, 40, 45]; RES["rsi_lengths"] = list(NR)
json.dump(RES, open(f"{OUT}/optB_partG_result_v1.json", "w"), indent=1)
np.savez_compressed(f"{OUT}/optB_partG_grid_v1.npz", E=E, NT=NT, MEAN=MEAN, WORST=WORST, WIN=WIN, S=Sc, PL=PL, ELIG=ELIG)
P("\ndone")
