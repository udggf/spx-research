"""OPT-B Part I: many versions of the dip-buy rule aimed at the drawdown (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part I).
I-a: Part G's 20,412 entries x exits scored by MAR. I-b: 6,000 drawdown controls on the book rule. Runs on train2 after
optB_scrutiny_v1.py (reads its stitched files).   python -I optB_partI_drawdown_search_v1.py <mm dir> <fwdB dir>
"""
import itertools
import json
import multiprocessing as mp
import sys

import numpy as np
import pandas as pd

MM, FWD = sys.argv[1], sys.argv[2]; OUT = f"{MM}/out/optB"; CUT = "2026-07-09"; COMM, SLIP = 0.009, 0.01
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT), ("VAL 2016-Jul 2026", "2016-01-01", CUT))
PN = [p[0] for p in PER]
P = lambda *a: print(*a, flush=True)  # noqa: E731

S = pd.read_csv(f"{OUT}/stitched_daily.csv"); dvf = pd.read_csv(f"{OUT}/stitched_div.csv")
d = S.date.astype(str).str[:10].values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
tr = np.empty(n); tr[0] = c[0]
for k in range(1, n):
    tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = tr / c; ac, ah, al, ao = tr, h * fac, l * fac, o * fac; cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


NR = (2, 3, 4, 5, 6, 7, 8, 10, 14); KS = (1, 2, 3); LEV = (5, 10, 15, 20, 25, 30, 35, 40, 45); TL = (0, 50, 100, 150, 200, 250, 300)
EXITS = [("avg", 3), ("avg", 5), ("avg", 7), ("avg", 10), ("avg", 15), ("avg", 20), ("rsi", 65), ("rsi", 75), ("up", 0), ("days", 3), ("days", 5), ("days", 10)]
R = {p: rsi(ac, p) for p in NR}
sma = {L: pd.Series(ac).rolling(L).mean().values for L in (3, 5, 7, 10, 15, 20, 50, 100, 150, 200, 250, 300)}
rtr = ac / shift(ac, 1) - 1; vol20 = pd.Series(rtr).rolling(20).std().values * np.sqrt(252)
pc = shift(ac, 1); atr14 = pd.Series(np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))).rolling(14).mean().values
V = pd.read_csv(f"{FWD}/data/VIX_History.csv"); V["dd"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vprev = shift(V.set_index("dd").CLOSE.reindex(d).ffill().values, 1)
SPAN = {}
for nm, lo, hi in PER:
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); SPAN[nm] = (t0, t1, (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25)


def nxt_of(cond):
    out = np.full(n + 2, n + 1, int)
    for t in range(n - 1, -1, -1):
        out[t] = t if cond[t] else out[t + 1]
    return out


COND = {}
for ex in EXITS:
    if ex[0] == "avg":
        COND[ex] = np.nan_to_num(ac - sma[ex[1]], nan=-1.0) > 0
    elif ex[0] == "rsi":
        COND[ex] = np.nan_to_num(R[2], nan=0.0) > ex[1]
    elif ex[0] == "up":
        COND[ex] = np.nan_to_num(ac - shift(ac, 1), nan=-1.0) > 0
NXT = {ex: nxt_of(v) for ex, v in COND.items()}
ONES = np.ones(n)


def sim(sig, ex, t0, t1, w_arr=ONES, cstop=None, atrk=None, tmax=None):
    """event engine: account path over the period; returns (cagr %, largest drop %, trades, worst effect %)."""
    eq, pk, mdd, nT, worst = 1.0, 1.0, 0.0, 0, 0.0
    p = int(np.searchsorted(sig, t0)); nS = len(sig)
    while p < nS:
        i = int(sig[p])
        if i >= t1:
            break
        w = float(w_arr[i])
        if not w > 0:
            p += 1; continue
        x = i + ex[1] if ex[0] == "days" else int(NXT[ex][i + 1])
        if tmax is not None:
            x = min(x, i + tmax)
        legs, fill = 0, None
        hi_ = min(x, t1)
        if cstop is not None and hi_ > i:
            hit = np.flatnonzero(c[i + 1:hi_ + 1] <= c[i] * (1 - cstop))
            if len(hit) and i + 1 + hit[0] < x:
                x = i + 1 + int(hit[0]); hi_ = min(x, t1)
        if atrk is not None and hi_ > i:
            stop = al[i] - atrk * atr14[i]
            hit = np.flatnonzero(al[i + 1:hi_ + 1] <= stop)
            if len(hit) and i + 1 + hit[0] <= x:
                x = i + 1 + int(hit[0]); legs = 1; fill = min(ao[x], stop) / fac[x]
        if x > t1:
            break                                                     # still open at the period's end: dropped
        if fill is None:
            fill = c[x]
        raw = (fill + cumDv[x] - cumDv[i] - c[i] - COMM - SLIP * legs) / c[i]
        vals = np.empty(x - i); vals[:-1] = eq * (1 + w * (ac[i + 1:x] / ac[i] - 1)); vals[-1] = eq * (1 + w * raw)
        peak = np.maximum.accumulate(np.maximum(vals, pk)); mdd = max(mdd, float((1 - vals / peak).max()))
        pk = float(peak[-1]); eq = float(vals[-1]); nT += 1; worst = min(worst, w * raw)
        p = int(np.searchsorted(sig, x + 1))
    yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    return (eq ** (1 / yrs) - 1) * 100, mdd * 100, nT, worst * 100


def signal(nr, k, lev, L):
    s = R[nr].copy()
    for j in range(1, k):
        s = s + shift(R[nr], j)
    m = np.nan_to_num(s, nan=1e9) < lev * k
    if L:
        m = m & (np.nan_to_num(ac - sma[L], nan=-1.0) > 0)
    return m


# ---------------- book reference (same engine)
sigB = np.flatnonzero(signal(2, 2, 17.5, 200)); BOOK = {nm: sim(sigB, ("avg", 5), *SPAN[nm][:2]) for nm in PN}
P("BOOK (same engine): " + " | ".join(f"{nm[:3]} CAGR {v[0]:+.2f}% drop {v[1]:.1f}% MAR {v[0] / v[1]:.3f} n {v[2]}" for nm, v in BOOK.items()))


def mar(v):
    return v[0] / v[1] if v[1] > 0 else (99.0 if v[0] > 0 else 0.0)


# ---------------- I-a
def work_a(args):
    i1, i2, i3, i4 = args; sig = np.flatnonzero(signal(NR[i1], KS[i2], LEV[i3], TL[i4])); out = []
    for i5, ex in enumerate(EXITS):
        out.append([sim(sig, ex, *SPAN[nm][:2]) for nm in PN])
    return args, out


dimsA = (len(NR), len(KS), len(LEV), len(TL), len(EXITS))
RA = np.zeros(dimsA + (len(PN), 4))
with mp.Pool(6) as pool:
    for args, out in pool.imap_unordered(work_a, list(itertools.product(*[range(x) for x in dimsA[:4]])), chunksize=8):
        RA[args] = np.array(out)
P(f"I-a computed: {int(np.prod(dimsA))} versions")
thr = [0.6 * BOOK[PN[0]][0], 0.6 * BOOK[PN[1]][0]]


def score_grid(Rg):
    m1 = np.where(Rg[..., 0, 1] > 0, Rg[..., 0, 0] / np.maximum(Rg[..., 0, 1], 1e-9), 0.0); m2 = np.where(Rg[..., 1, 1] > 0, Rg[..., 1, 0] / np.maximum(Rg[..., 1, 1], 1e-9), 0.0)
    elig = (Rg[..., 0, 2] / SPAN[PN[0]][2] >= 4) & (Rg[..., 1, 2] / SPAN[PN[1]][2] >= 4) & (Rg[..., 0, 0] >= thr[0]) & (Rg[..., 1, 0] >= thr[1])
    return np.minimum(m1, m2), elig


SA, EA = score_grid(RA); AVGX = [j for j, e in enumerate(EXITS) if e[0] == "avg"]
PLA = np.zeros(dimsA)
for idx in itertools.product(*[range(x) for x in dimsA]):
    vals = [SA[idx]]
    for dd_ in range(4):
        for st in (-1, 1):
            j = list(idx); j[dd_] += st
            if 0 <= j[dd_] < dimsA[dd_]:
                vals.append(SA[tuple(j)])
    if idx[4] in AVGX:
        for st in (-1, 1):
            j = list(idx); j[4] += st
            if j[4] in AVGX:
                vals.append(SA[tuple(j)])
    PLA[idx] = float(np.median(vals))
LEVF = lambda i: LEV[i]  # noqa: E731
stepsA = lambda i: i[0] + abs(i[1] - 1) + abs(LEVF(i[2]) - 17.5) / 5 + abs(i[3] - TL.index(200)) + (0 if i[4] == 1 else 1)  # noqa: E731
candA = sorted([i for i in itertools.product(*[range(x) for x in dimsA]) if EA[i]], key=lambda i: (-round(PLA[i], 6), stepsA(i)))


def labA(i):
    L = TL[i[3]]
    return f"RSI {NR[i[0]]}-day, {KS[i[1]]} day(s) below {LEV[i[2]] * KS[i[1]]:g}, {'no trend filter' if not L else f'above {L}-day average'}, exit {EXITS[i[4]]}"


def rowfmt(v):
    return " | ".join(f"{PN[k][:3]} CAGR {v[k][0]:+.2f}% drop {v[k][1]:.1f}% MAR {mar(v[k]):.2f} n {int(v[k][2])}" for k in range(len(PN)))


def verdict(v):
    b = BOOK[PN[4]]; g1 = v[4][1] < b[1]; g2 = mar(v[4]) >= mar(b); g3 = v[4][0] >= 0.6 * b[0]
    return [bool(g1), bool(g2), bool(g3)], ("LOWERS THE DRAWDOWN (forward-paper candidate)" if (g1 and g2 and g3) else "DOES NOT")


RES = {"book": {nm: dict(cagr=round(v[0], 2), drop=round(v[1], 1), mar=round(mar(v), 3), trades=v[2], worst=round(v[3], 2)) for nm, v in BOOK.items()}}


def pack(v):
    return {PN[k]: dict(cagr=round(float(v[k][0]), 2), drop=round(float(v[k][1]), 1), mar=round(float(mar(v[k])), 3), trades=int(v[k][2]), worst=round(float(v[k][3]), 2)) for k in range(len(PN))}


P(f"\nI-a: eligible {int(EA.sum())} of {int(np.prod(dimsA))}")
if candA:
    ch = candA[0]; g, vd = verdict(RA[ch]); RES["I-a choice"] = dict(label=labA(ch), S=round(float(SA[ch]), 3), plateau=round(float(PLA[ch]), 3), rows=pack(RA[ch]), gates=g, verdict=vd)
    P(f"I-a CHOICE: {labA(ch)} | S {SA[ch]:.3f} plateau {PLA[ch]:.3f}\n   {rowfmt(RA[ch])}\n   gates (drop below book, MAR >= book, CAGR >= 60% of book on 2016-Jul 2026): {g} -> {vd}")
    RES["I-a top10"] = []
    P("I-a top ten plateaus:")
    for i in candA[:10]:
        g, vd = verdict(RA[i]); RES["I-a top10"].append(dict(label=labA(i), plateau=round(float(PLA[i]), 3), rows=pack(RA[i]), gates=g))
        P(f"   plateau {PLA[i]:.3f} | {labA(i)}\n      {rowfmt(RA[i])} | gates {g}")
else:
    P("I-a: no eligible version")

# ---------------- I-b
EXC = [("none", None)] + [("close", x) for x in (0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10)] + [("atr", k) for k in (0.5, 1, 1.5, 2, 2.5, 3, 4, 5)] + [("time", t) for t in (3, 4, 5, 6, 7, 8, 10, 12, 15)]
SZ = [("full", None)] + [("vix", (A, f)) for A in (15, 20, 25, 30) for f in (0.25, 0.5, 0.75)] + [("vol", T) for T in (0.08, 0.10, 0.12, 0.15, 0.20, 0.25)] + [("risk", Rb) for Rb in (0.005, 0.01, 0.015, 0.02, 0.03)]
SK = [("none", None)] + [("vix", X) for X in (20, 25, 30, 35, 40)] + [("drop", Y) for Y in (0.02, 0.03, 0.04, 0.05)]
book_mask = signal(2, 2, 17.5, 200); dayret = np.nan_to_num(rtr, nan=0.0)


def warr(sz):
    kind, v = sz
    if kind == "full":
        return ONES
    if kind == "vix":
        A, f = v; return np.where(np.nan_to_num(vprev, nan=0.0) < A, 1.0, f)
    if kind == "vol":
        return np.minimum(1.0, v / np.where(np.nan_to_num(vol20, nan=0.0) > 0, vol20, np.inf))
    return np.minimum(1.0, v / np.where(np.nan_to_num(atr14, nan=0.0) > 0, 2 * atr14 / ac, np.inf))


def sigsk(sk):
    kind, v = sk
    if kind == "none":
        return np.flatnonzero(book_mask)
    if kind == "vix":
        return np.flatnonzero(book_mask & ~(np.nan_to_num(vprev, nan=0.0) >= v))
    return np.flatnonzero(book_mask & ~(dayret <= -v))


def work_b(ie):
    kind, v = EXC[ie]; kw = dict(cstop=v) if kind == "close" else dict(atrk=v) if kind == "atr" else dict(tmax=v) if kind == "time" else {}
    out = np.zeros((len(SZ), len(SK), len(PN), 4))
    for js, sz in enumerate(SZ):
        w = warr(sz)
        for jk, sk in enumerate(SK):
            sg = sigsk(sk)
            for k, nm in enumerate(PN):
                out[js, jk, k] = sim(sg, ("avg", 5), *SPAN[nm][:2], w_arr=w, **kw)
    return ie, out


dimsB = (len(EXC), len(SZ), len(SK)); RB = np.zeros(dimsB + (len(PN), 4))
with mp.Pool(6) as pool:
    for ie, out in pool.imap_unordered(work_b, range(len(EXC))):
        RB[ie] = out
P(f"\nI-b computed: {int(np.prod(dimsB))} versions")
SB, EB = score_grid(RB)


def nb_list(kindlist, i):
    """same-type neighbours along a list of (kind, value); vix size uses its A x f layout."""
    out = []
    for st in (-1, 1):
        j = i + st
        if 0 <= j < len(kindlist) and kindlist[j][0] == kindlist[i][0] and kindlist[i][0] != "vix":
            out.append(j)
    if kindlist is SZ and SZ[i][0] == "vix":
        a, b = (i - 1) // 3, (i - 1) % 3
        for da, db in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if 0 <= a + da < 4 and 0 <= b + db < 3:
                out.append(1 + (a + da) * 3 + b + db)
    return out


PLB = np.zeros(dimsB)
for idx in itertools.product(*[range(x) for x in dimsB]):
    vals = [SB[idx]]
    for dim, kl in ((0, EXC), (1, SZ), (2, SK)):
        for j in nb_list(kl, idx[dim]):
            jj = list(idx); jj[dim] = j; vals.append(SB[tuple(jj)])
    PLB[idx] = float(np.median(vals))
candB = sorted([i for i in itertools.product(*[range(x) for x in dimsB]) if EB[i]], key=lambda i: (-round(PLB[i], 6), sum(x > 0 for x in i)))


def labB(i):
    e, s, k = EXC[i[0]], SZ[i[1]], SK[i[2]]
    ee = "no stop" if e[0] == "none" else (f"close stop {e[1] * 100:g}%" if e[0] == "close" else f"stop {e[1]:g} ATR" if e[0] == "atr" else f"time limit {e[1]} days")
    ss = "full size" if s[0] == "full" else (f"VIX size (full below {s[1][0]}, {s[1][1] * 100:g}% above)" if s[0] == "vix" else f"volatility target {s[1] * 100:g}%" if s[0] == "vol" else f"risk budget {s[1] * 100:g}%")
    kk = "no skip" if k[0] == "none" else (f"skip if VIX >= {k[1]}" if k[0] == "vix" else f"skip if the day fell {k[1] * 100:g}%+")
    return f"{ee}, {ss}, {kk}"


P(f"I-b: eligible {int(EB.sum())} of {int(np.prod(dimsB))}")
if candB:
    ch = candB[0]; g, vd = verdict(RB[ch]); RES["I-b choice"] = dict(label=labB(ch), S=round(float(SB[ch]), 3), plateau=round(float(PLB[ch]), 3), rows=pack(RB[ch]), gates=g, verdict=vd)
    P(f"I-b CHOICE: {labB(ch)} | S {SB[ch]:.3f} plateau {PLB[ch]:.3f}\n   {rowfmt(RB[ch])}\n   gates: {g} -> {vd}")
    RES["I-b top10"] = []
    P("I-b top ten plateaus:")
    for i in candB[:10]:
        g, vd = verdict(RB[i]); RES["I-b top10"].append(dict(label=labB(i), plateau=round(float(PLB[i]), 3), rows=pack(RB[i]), gates=g))
        P(f"   plateau {PLB[i]:.3f} | {labB(i)}\n      {rowfmt(RB[i])} | gates {g}")
else:
    P("I-b: no eligible version")
# how often each search's versions beat the book on 2016-26 drop and MAR (descriptive)
for nmx, Rg, El in (("I-a", RA, EA), ("I-b", RB, EB)):
    v = Rg[El]; b = BOOK[PN[4]]
    both = int(((v[:, 4, 1] < b[1]) & (v[:, 4, 0] / np.maximum(v[:, 4, 1], 1e-9) >= mar(b)) & (v[:, 4, 0] >= 0.6 * b[0])).sum())
    P(f"{nmx}: eligible versions that pass all three 2016-26 gates: {both} of {len(v)} (descriptive; the choice is the plateau)")
    RES[f"{nmx} share passing"] = [both, int(len(v))]
json.dump(RES, open(f"{OUT}/optB_partI_result_v1.json", "w"), indent=1)
np.savez_compressed(f"{OUT}/optB_partI_grids_v1.npz", RA=RA, RB=RB, SA=SA, SB=SB, PLA=PLA, PLB=PLB, EA=EA, EB=EB)
P("\ndone")
