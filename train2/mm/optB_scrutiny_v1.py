"""OPT-B: every part of the dip-buy rule scrutinised and optimised (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md). Parts A, B, C.
Runs on train2:  nice python -I optB_scrutiny_v1.py <mm dir> <fwdB dir> <ref dir with the official B trade files>
"""
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd

MM, FWD, REF = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = f"{MM}/out/optB"; os.makedirs(OUT, exist_ok=True)
CUT = "2026-07-09"; COMM, SLIP = 0.009, 0.01
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
P = lambda *a: print(*a, flush=True)  # noqa: E731

# ---------------- data
a = pd.read_csv(f"{MM}/in/long_hist/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(f"{FWD}/data/spy_daily.csv")
for x in (a, b):
    x["date"] = x.date.astype(str).str[:10]
S = pd.concat([a[a.date <= "2014-12-31"], b[(b.date >= "2015-01-01") & (b.date <= CUT)]], ignore_index=True)[["date", "open", "high", "low", "close", "volume"]]
dv = pd.concat([pd.read_csv(f"{MM}/in/long_hist/spy_dividends_1993_2014_yahoo.csv")[["ex_date", "amount"]],
                pd.read_csv(f"{FWD}/data/spy_dividends_2015_2023_v1.csv")[["ex_date", "amount"]],
                pd.read_csv(f"{FWD}/data/spy_dividends_2024_20260709_v1.csv")[["ex_date", "amount"]]], ignore_index=True)
dv = dv[dv.ex_date <= CUT].drop_duplicates("ex_date").sort_values("ex_date")
S.to_csv(f"{OUT}/stitched_daily.csv", index=False); dv.to_csv(f"{OUT}/stitched_div.csv", index=False)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


dates = S.date.values; n = len(S)
o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
Dv = np.zeros(n)
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(dates, e))
    if k < n:
        Dv[k] += am
tr = np.empty(n); tr[0] = c[0]
for k in range(1, n):
    tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = tr / c; ao, ah, al, ac = o * fac, h * fac, l * fac, c * fac
cumDv = np.cumsum(Dv)
rtr = ac / shift(ac, 1) - 1
mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values      # trailing, ends at the entry day
pc = shift(ac, 1); atr14 = pd.Series(np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))).rolling(14).mean().values
sma = {L: pd.Series(ac).rolling(L).mean().values for L in (3, 5, 7, 10, 100, 150, 200, 250)}
R = {p: rsi(ac, p) for p in (2, 3, 4)}
SPAN = {}
for nm, lo, hi in PER:
    t0 = int(np.argmax(dates >= lo)); t1 = int(np.where(dates <= hi)[0][-1])
    SPAN[nm] = (t0, t1, (pd.Timestamp(dates[t1]) - pd.Timestamp(dates[t0])).days / 365.25)
PN = [p[0] for p in PER]

# ---------------- exits
EXITS = [("avg", 3), ("avg", 5), ("avg", 7), ("avg", 10), ("rsi", 65), ("rsi", 75), ("up", 0), ("days", 3), ("days", 5)]
ELAB = {("avg", 3): "close above 3-day average", ("avg", 5): "close above 5-day average", ("avg", 7): "close above 7-day average", ("avg", 10): "close above 10-day average",
        ("rsi", 65): "2-day RSI above 65", ("rsi", 75): "2-day RSI above 75", ("up", 0): "first up close", ("days", 3): "after 3 days", ("days", 5): "after 5 days"}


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


def trades_fast(sig_idx, ex, t0, t1):
    I, X = [], []; p = int(np.searchsorted(sig_idx, t0)); nS = len(sig_idx)
    while p < nS:
        i = int(sig_idx[p])
        if i >= t1:
            break
        x = i + ex[1] if ex[0] == "days" else int(NXT[ex][i + 1])
        if x > t1:
            break                                               # still open at the period's end: dropped
        I.append(i); X.append(x); p = int(np.searchsorted(sig_idx, x + 1))   # no re-entry on the exit day
    return np.array(I, int), np.array(X, int)


def rets(I, X, comm=COMM):
    if not len(I):
        return np.array([]), np.array([])
    raw = (c[X] + cumDv[X] - cumDv[I] - c[I] - comm) / c[I]
    return raw, raw - (X - I) * mu252[I]


def summ(raw, exc, yrs):
    if not len(raw):
        return dict(trades=0, per_year=0.0, winners=None, mean=None, exc=None, E=0.0, worst=None, comp=0.0)
    return dict(trades=int(len(raw)), per_year=round(len(raw) / yrs, 1), winners=round(float((raw > 0).mean() * 100), 1), mean=round(float(raw.mean() * 100), 3),
                exc=round(float(exc.mean() * 100), 3), E=round(float(exc.sum() * 100 / yrs), 3), worst=round(float(raw.min() * 100), 2),
                comp=round(float((np.prod(1 + raw) - 1) * 100), 1))


def signal(nr, k, lev, L):
    s = R[nr].copy()
    for j in range(1, k):
        s = s + shift(R[nr], j)
    m = np.nan_to_num(s, nan=1e9) < lev * k
    if L:
        m = m & (np.nan_to_num(ac - sma[L], nan=-1.0) > 0)
    return m


BASE = (2, 2, 17.5, 200, ("avg", 5))
mB = signal(2, 2, 17.5, 200); sigB = np.flatnonzero(mB)

# ---------------- engine check
ok = True
for nm, files in (("P3 2016-2023", ["playbook_B_blotter_unit_v1.csv"]), ("P4 2024-Jul 2026", ["lockbox_B_base_trades_v1.csv", "massive_B_base_trades_v1.csv"])):
    off = pd.concat([pd.read_csv(f"{REF}/{f}") for f in files], ignore_index=True)
    if "config" in off.columns:
        off = off[off.config.str.startswith("BASE")]
    t0, t1, _ = SPAN[nm]; I, X = trades_fast(sigB, ("avg", 5), t0, t1); raw, _ = rets(I, X)
    same = len(I) == len(off) and (dates[I] == off.entry_date.values).all() and (dates[X] == off.exit_date.values).all() and float(np.abs(raw - off.raw_ret.values).max()) < 1e-9
    P(f"ENGINE CHECK {nm}: {len(I)} trades vs official {len(off)}; identical dates and returns: {same}"); ok &= bool(same)
lh = pd.read_csv(f"{MM}/out/longhist/longhist_B_trades_v1.csv")
mine = []
for nm in PN[:2]:
    t0, t1, _ = SPAN[nm]; I, X = trades_fast(sigB, ("avg", 5), t0, t1); mine += list(zip(dates[I], dates[X]))
ref = list(zip(lh.entry_date, lh.exit_date)); diff = sorted(set(mine) ^ set(ref))
P(f"ENGINE CHECK 1994-2015: {len(mine)} trades vs the long-history run's {len(ref)}; differing trades: {diff}")
if not ok or len(diff) > 2:
    P("ENGINE DOES NOT REPRODUCE THE BOOK RULE: STOP"); sys.exit(1)

# ---------------- Part A: the joint grid
NR, KS, LEV, TL = (2, 3, 4), (1, 2, 3), (5, 10, 15, 17.5, 20, 25, 30), (0, 100, 150, 200, 250)
dims = (len(NR), len(KS), len(LEV), len(TL), len(EXITS))
E = np.zeros(dims + (4,)); NT = np.zeros(dims + (4,), int); MEAN = np.full(dims + (4,), np.nan); EXC = np.full(dims + (4,), np.nan); WORST = np.full(dims + (4,), np.nan)
WIN = np.full(dims + (4,), np.nan)
for (i1, nr), (i2, k), (i3, lev), (i4, L) in itertools.product(enumerate(NR), enumerate(KS), enumerate(LEV), enumerate(TL)):
    sig = np.flatnonzero(signal(nr, k, lev, L))
    for i5, ex in enumerate(EXITS):
        for ip, nm in enumerate(PN):
            t0, t1, yrs = SPAN[nm]; I, X = trades_fast(sig, ex, t0, t1); raw, exc = rets(I, X)
            NT[i1, i2, i3, i4, i5, ip] = len(raw)
            if len(raw):
                E[i1, i2, i3, i4, i5, ip] = exc.sum() * 100 / yrs; MEAN[i1, i2, i3, i4, i5, ip] = raw.mean() * 100; EXC[i1, i2, i3, i4, i5, ip] = exc.mean() * 100
                WORST[i1, i2, i3, i4, i5, ip] = raw.min() * 100; WIN[i1, i2, i3, i4, i5, ip] = (raw > 0).mean() * 100
Sc = np.minimum(E[..., 0], E[..., 1])
PL = np.zeros(dims)
for idx in itertools.product(*[range(d) for d in dims]):
    vals = [Sc[idx]]
    for d in range(4):
        for st in (-1, 1):
            j = list(idx); j[d] += st
            if 0 <= j[d] < dims[d]:
                vals.append(Sc[tuple(j)])
    if idx[4] <= 3:
        for st in (-1, 1):
            j = list(idx); j[4] += st
            if 0 <= j[4] <= 3:
                vals.append(Sc[tuple(j)])
    PL[idx] = float(np.median(vals))
yr1, yr2 = SPAN[PN[0]][2], SPAN[PN[1]][2]
ELIG = (NT[..., 0] / yr1 >= 4) & (NT[..., 1] / yr2 >= 4)
bidx = (NR.index(2), KS.index(2), LEV.index(17.5), TL.index(200), EXITS.index(("avg", 5)))
steps = lambda idx: sum(abs(x - y) for x, y in zip(idx[:4], bidx[:4])) + (0 if idx[4] == bidx[4] else 1)  # noqa: E731
cand = sorted([idx for idx in itertools.product(*[range(d) for d in dims]) if ELIG[idx]], key=lambda idx: (-round(PL[idx], 6), steps(idx)))
chosen = cand[0]


def lab(idx):
    L = TL[idx[3]]
    return f"RSI {NR[idx[0]]}-day, {KS[idx[1]]} day(s) summed, average below {LEV[idx[2]]:g} (sum below {LEV[idx[2]] * KS[idx[1]]:g}), " \
           f"{'no trend filter' if not L else f'close above {L}-day average'}, exit {ELAB[EXITS[idx[4]]]}"


def row(idx):
    return {PN[ip]: dict(trades=int(NT[idx + (ip,)]), winners=None if np.isnan(WIN[idx + (ip,)]) else round(float(WIN[idx + (ip,)]), 1),
                         mean=None if np.isnan(MEAN[idx + (ip,)]) else round(float(MEAN[idx + (ip,)]), 3), exc=None if np.isnan(EXC[idx + (ip,)]) else round(float(EXC[idx + (ip,)]), 3),
                         E=round(float(E[idx + (ip,)]), 2), worst=None if np.isnan(WORST[idx + (ip,)]) else round(float(WORST[idx + (ip,)]), 2)) for ip in range(4)}


def line(idx):
    r = row(idx)
    return " | ".join(f"{PN[ip][:2]} n {r[PN[ip]]['trades']:4d} mean {r[PN[ip]]['mean'] if r[PN[ip]]['mean'] is not None else float('nan'):+.2f}% E {r[PN[ip]]['E']:+6.2f}" for ip in range(4))


P(f"\nPART A: {int(np.prod(dims))} configurations; eligible (at least 4 trades a year in P1 and P2): {int(ELIG.sum())}")
flatS = np.sort(Sc[ELIG])[::-1]; flatP = np.sort(PL[ELIG])[::-1]
P(f"BOOK VALUES: {lab(bidx)}")
P(f"  design score S {Sc[bidx]:+.2f} (rank {int((flatS > Sc[bidx]).sum()) + 1} of {int(ELIG.sum())} eligible) | plateau {PL[bidx]:+.2f} (rank {int((flatP > PL[bidx]).sum()) + 1})")
for ip in range(4):
    v = E[..., ip][ELIG]; P(f"  E in {PN[ip]}: {E[bidx + (ip,)]:+.2f} (rank {int((v > E[bidx + (ip,)]).sum()) + 1} of {len(v)}; median of all eligible {np.median(v):+.2f}, best {v.max():+.2f})")
P(f"  {line(bidx)}")
P(f"\nCHOSEN (highest plateau, design years only): {lab(chosen)}")
P(f"  design score S {Sc[chosen]:+.2f} | plateau {PL[chosen]:+.2f} | steps from the book values {steps(chosen)}")
P(f"  {line(chosen)}")
P("\nTEN HIGHEST PLATEAU SCORES (for scrutiny; nothing is chosen from P3 / P4):")
for idx in cand[:10]:
    P(f"  plateau {PL[idx]:+.2f} S {Sc[idx]:+.2f} | {lab(idx)}\n      {line(idx)}")


# validation of the chosen configuration against the book values
def daily_dd(idx, names):
    eq, pk, dd = 1.0, 1.0, 0.0
    sig = np.flatnonzero(signal(NR[idx[0]], KS[idx[1]], LEV[idx[2]], TL[idx[3]]))
    for nm in names:
        t0, t1, _ = SPAN[nm]; I, X = trades_fast(sig, EXITS[idx[4]], t0, t1)
        for i, x in zip(I, X):
            for t in range(i + 1, x + 1):
                eq *= ac[t] / ac[t - 1]; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
            eq *= 1 - COMM / c[i]
    return dd * 100, (eq - 1) * 100


def val(idx):
    sig = np.flatnonzero(signal(NR[idx[0]], KS[idx[1]], LEV[idx[2]], TL[idx[3]])); raws = []
    for nm in PN[2:]:
        t0, t1, _ = SPAN[nm]; I, X = trades_fast(sig, EXITS[idx[4]], t0, t1); raws.append(rets(I, X)[0])
    r = np.concatenate(raws); rs = np.random.default_rng(5); boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)])
    dd, tot = daily_dd(idx, PN[2:])
    return dict(trades=int(len(r)), mean=round(float(r.mean() * 100), 3), bound=round(float(np.percentile(boot, 5) * 100), 3), worst=round(float(r.min() * 100), 2),
                largest_drop=round(dd, 1), total=round(tot, 1), E_P3=round(float(E[idx + (2,)]), 2), E_P4=round(float(E[idx + (3,)]), 2))


vb, vc = val(bidx), val(chosen)
g1 = vc["E_P3"] > vb["E_P3"] and vc["E_P4"] > vb["E_P4"]; g2 = vc["mean"] > 0 and vc["bound"] > 0
g3 = vc["worst"] >= 1.5 * vb["worst"] and vc["largest_drop"] <= 1.5 * vb["largest_drop"]
verdict = "IMPROVES ON THE BOOK VALUES (candidate for forward paper)" if (g1 and g2 and g3) else "THE BOOK VALUES STAY"
P(f"\nVALIDATION 2016 - Jul 2026 (P3 + P4):\n  book   {vb}\n  chosen {vc}")
P(f"  gate 1 (E above the book's in P3 and in P4): {g1} | gate 2 (mean and bound above zero): {g2} | gate 3 (worst trade and largest drop within 1.5 x): {g3}")
P(f"  VERDICT: {verdict}" + ("" if chosen != bidx else "  (the chosen configuration IS the book rule)"))

P("\nEACH PART ON ITS OWN, from the book values (all four periods):")
ONE = {}
for d, name, vals in ((0, "RSI length", NR), (1, "days summed", KS), (2, "average level", LEV), (3, "trend filter", TL), (4, "exit", [ELAB[e] for e in EXITS])):
    P(f"  -- {name}")
    for j, v in enumerate(vals):
        idx = list(bidx); idx[d] = j; idx = tuple(idx); ONE[f"{name}={v}"] = row(idx)
        P(f"     {str(v):28s}{' (book)' if idx == bidx else '       '} {line(idx)}")

# ---------------- Part B: mechanics at the book values
m5 = np.nan_to_num(ac - sma[5], nan=-1.0) > 0


def sim_loop(t0, t1, entry="close", stop=None, tmax=None, nmax=1, mode="split", comm=COMM, mask=None):
    m = mB if mask is None else mask; T = []; pos = None
    for t in range(t0, t1 + 1):
        exited = False
        if pos is not None and t > pos["i0"]:
            fill, legs = None, 0
            if stop is not None and al[t] <= pos["stop_adj"]:
                fill, legs = min(ao[t], pos["stop_adj"]) / fac[t], 1
            elif m5[t]:
                fill = c[t]
            elif tmax is not None and t - pos["i0"] >= tmax:
                fill = c[t]
            if fill is not None:
                rs, ex = [], []
                for iu, pu, slip_u, dstart, days0 in pos["units"]:
                    r = (fill + cumDv[t] - cumDv[dstart] - pu - comm - slip_u - SLIP * legs) / pu
                    rs.append(r); ex.append(r - (t - iu - days0) * mu252[iu])
                w = 1.0 / nmax if mode == "split" else 1.0
                T.append((pos["i0"], t, w * sum(rs), w * sum(ex), len(rs))); pos = None; exited = True
        if pos is not None and not exited and m[t] and t > pos["last"] and len(pos["units"]) < nmax and t < t1:
            pos["units"].append((t, c[t], 0.0, t, 0.0)); pos["last"] = t
        if pos is None and not exited and m[t] and t < t1:
            sa = al[t] - stop * atr14[t] if stop is not None else -np.inf
            pos = dict(i0=t, last=t, stop_adj=sa, units=[(t, c[t], 0.0, t, 0.0)] if entry == "close" else [(t, o[t + 1], SLIP, t + 1, 0.5)])
    return T


def bsum(T, yrs):
    if not T:
        return summ(np.array([]), np.array([]), yrs)
    return summ(np.array([x[2] for x in T]), np.array([x[3] for x in T]), yrs)


MECH = (("BOOK RULE", {}), ("B1 buy at the next open", dict(entry="open")), ("B2 stop 3 ATR", dict(stop=3.0)), ("B3 stop 2 ATR", dict(stop=2.0)), ("B4 stop 1 ATR", dict(stop=1.0)),
        ("B5 time limit 5 days", dict(tmax=5)), ("B6 time limit 10 days", dict(tmax=10)), ("B7 up to 2 buys, half each", dict(nmax=2)), ("B8 up to 3 buys, a third each", dict(nmax=3)),
        ("B9 up to 3 buys, full size each (borrowing)", dict(nmax=3, mode="full")), ("B10 costs $0.03 a share", dict(comm=0.03)), ("B11 costs $0.05 a share", dict(comm=0.05)))
P("\nPART B: mechanics at the book values")
RB = {}
for nm_, kw in MECH:
    RB[nm_] = {}; parts = []
    for nm in PN:
        t0, t1, yrs = SPAN[nm]; s = bsum(sim_loop(t0, t1, **kw), yrs); RB[nm_][nm] = s
        parts.append(f"{nm[:2]} n {s['trades']:3d} win {s['winners']} mean {s['mean']:+.2f}% E {s['E']:+6.2f} worst {s['worst']:+.1f}%")
    better = all(RB[nm_][nm]["E"] > RB["BOOK RULE"][nm]["E"] for nm in PN) if nm_ != "BOOK RULE" else None
    RB[nm_]["better_in_all_four"] = better
    P(f"  {nm_:44s} {' | '.join(parts)}" + ("" if better is None else f" | better in all four: {better}"))
chk = RB["BOOK RULE"]; P(f"  (loop check: book rule by the loop engine P3 trades {chk[PN[2]]['trades']}, E {chk[PN[2]]['E']:+.2f}; by the fast engine E {E[bidx + (2,)]:+.2f})")

# ---------------- Part C: our layers as extra filters (definitions of 22 Nov, playbook_B_v1.World)
src = open(f"{FWD}/playbook_B_v1.py", encoding="utf-8").read()
assert src.count('"2015-01-01"') == 1
src = src.replace('"2015-01-01"', '"1993-01-01"').splitlines(); cutl = next(i for i, ln in enumerate(src) if ln.startswith("W = World()"))
G = {"__name__": "playbook_B_v1_defs", "__file__": f"{FWD}/playbook_B_v1.py"}
argv0 = sys.argv; sys.argv = ["x", f"{OUT}/stitched_daily.csv", f"{FWD}/data/VIX_History.csv", f"{OUT}/stitched_div.csv", OUT]
exec(compile("\n".join(src[:cutl]), "playbook_B_v1.py", "exec"), G)
WB = G["World"](CUT); sys.argv = argv0
mb2 = (np.nan_to_num(WB.cum, nan=1e9) < 35) & (np.nan_to_num(WB.ac - WB.sma200, nan=-1.0) > 0)
P(f"\nPART C: layer states from playbook_B_v1.World on the stitched series; base mask identical to this engine's: {bool((mb2 == mB).all())} (days {WB.n} vs {n})")
LAY = (("C1 Layer 1 trend state UP", WB.ruleA == 1), ("C2 VIX (prior close) below 35", np.nan_to_num(WB.vprev, nan=99.0) < 35),
       ("C3 within 0.5 ATR of support", WB.sup_dist <= 0.5), ("C4 within 1 ATR of support", WB.sup_dist <= 1.0), ("C5 within 2 ATR of support", WB.sup_dist <= 2.0),
       ("C6 relative volume at least 0.8", np.nan_to_num(WB.relvol, nan=0.0) >= 0.8), ("C7 relative volume at least 1.0", np.nan_to_num(WB.relvol, nan=0.0) >= 1.0),
       ("C8 relative volume at least 1.25", np.nan_to_num(WB.relvol, nan=0.0) >= 1.25))
RC = {}
for nm_, flt in LAY:
    RC[nm_] = {}; parts = []; sig = np.flatnonzero(mB & flt)
    for ip, nm in enumerate(PN):
        t0, t1, yrs = SPAN[nm]; I, X = trades_fast(sig, ("avg", 5), t0, t1); raw, exc = rets(I, X); s = summ(raw, exc, yrs); RC[nm_][nm] = s
        parts.append(f"{nm[:2]} n {s['trades']:3d} win {s['winners']} mean {(s['mean'] if s['mean'] is not None else float('nan')):+.2f}% E {s['E']:+6.2f}")
    better = all(RC[nm_][nm]["E"] > float(E[bidx + (ip,)]) for ip, nm in enumerate(PN)); RC[nm_]["better_in_all_four"] = better
    P(f"  {nm_:34s} {' | '.join(parts)} | better in all four: {better}")
# trend state split of the book rule's trades, all periods
P("  book rule's trades by Layer 1 state at entry:")
for ip, nm in enumerate(PN):
    t0, t1, yrs = SPAN[nm]; I, X = trades_fast(sigB, ("avg", 5), t0, t1); raw, _ = rets(I, X); st = WB.ruleA[I]
    P(f"     {nm}: " + " | ".join(f"{lb} n {int((st == v).sum())} mean {(raw[st == v].mean() * 100 if (st == v).any() else float('nan')):+.2f}%" for v, lb in ((1, 'UP'), (0, 'SHAKING'), (-1, 'DOWN'))))

json.dump(dict(book=dict(label=lab(bidx), S=float(Sc[bidx]), plateau=float(PL[bidx]), rows=row(bidx), validation=vb),
               chosen=dict(label=lab(chosen), S=float(Sc[chosen]), plateau=float(PL[chosen]), rows=row(chosen), validation=vc, gates=[bool(g1), bool(g2), bool(g3)], verdict=verdict),
               top10=[dict(label=lab(i), S=float(Sc[i]), plateau=float(PL[i]), rows=row(i)) for i in cand[:10]], one_at_a_time=ONE, mechanics=RB, layers=RC,
               n_config=int(np.prod(dims)), n_eligible=int(ELIG.sum())), open(f"{OUT}/optB_result_v1.json", "w"), indent=1)
np.savez_compressed(f"{OUT}/optB_grid_v1.npz", E=E, NT=NT, MEAN=MEAN, EXC=EXC, WORST=WORST, WIN=WIN, S=Sc, PL=PL, ELIG=ELIG)
P("\ndone")
