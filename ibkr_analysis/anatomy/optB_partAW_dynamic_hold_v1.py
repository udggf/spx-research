"""OPT-B Part AW: dynamic hold set by the layers (Layer 1 prior swing high / trend state, VIX days). Laptop.
py -3.14 -I -X utf8 optB_partAW_dynamic_hold_v1.py <anatomy dir> <spy option parquet>"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAR_highvix_explore_v1.py"), encoding="utf-8").read().split("RES = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "ar", "exec"), G); sys.argv = argv0
d, c, ac, vix, ex5, B0, bs_call, dt_ = G["d"], G["c"], G["ac"], G["vix"], G["ex5"], G["B0"], G["bs_call"], G["dt_"]
GG = G["G"]; GE = GG["G"]; cum = G["cum"]; ah, al = GE["ah"], GE["al"]
sys.path.insert(0, A)
from context_lib import layer1  # noqa: E402
st, piv = layer1(ah, al, ac, 3)
n = len(d)
lastH = np.full(n, np.nan); j = 0; cur = np.nan
for t in range(n):
    while j < len(piv) and piv[j][0] <= t:
        if piv[j][2] == "H":
            cur = piv[j][3]
        j += 1
    lastH[t] = cur
SIGS = {"v1.2": GG["VER"]["v1.2"], "F": B0((cum < 35) & (vix >= 30))}


def x0(i):
    return next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1))


def exit_k(i, r):
    if r == "X0":
        return x0(i)
    if r == "X4":
        return min(i + 5, n - 1)
    if r in ("D1", "D2"):
        cap = min(i + (10 if r == "D1" else 5), n - 1); H = lastH[i]
        for k in range(i + 1, cap + 1):
            if np.isfinite(H) and ac[k] >= H:
                return k
        return cap
    if r == "D3":
        k = x0(i)
        if st[k] < 1:
            return k
        cap = min(i + 10, n - 1)
        while k < cap and st[k + 1] >= 1:
            k += 1
        return min(k + 1, cap)
    if r == "D4":
        N = int(np.clip(round(5 * vix[i] / 20), 2, 10)) if np.isfinite(vix[i]) else 5
        return min(i + N, n - 1)
    raise ValueError(r)


def trades(sig, r, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i]:
            continue
        k = exit_k(i, r); out.append((i, k)); busy = k
    return out


def est(i, k):
    K = c[i]; T0 = 16 / 365; el = (dt_[k] - dt_[i]).days; p0 = bs_call(c[i], K, T0, vix[i] / 100) * 1.03
    if el >= 16:
        kk = max(j_ for j_ in range(i + 1, k + 1) if (dt_[j_] - dt_[i]).days <= 16); p1 = max(c[kk] - K, 0) * 0.97
    else:
        p1 = bs_call(c[k], K, T0 - el / 365, vix[k] / 100) * 0.97
    return (p1 - p0) / p0


RULES = ("X0", "X4", "D1", "D2", "D3", "D4"); RES = {"choice": {}, "real": {}}; CH = {}
P("1994-2013 (unseen): shares mean | days held | ESTIMATED ATM >= 14 d call mean, win")
for s, sig in SIGS.items():
    best = None
    for r in RULES:
        T = trades(sig, r, "1994-01-03", "2013-12-31"); sh = np.array([ac[k] / ac[i] - 1 - COMM / c[i] for i, k in T]); e = np.array([est(i, k) for i, k in T])
        e = e[np.isfinite(e)]; hd = np.mean([k - i for i, k in T])
        RES["choice"][f"{s} {r}"] = dict(n=len(T), shares=round(float(sh.mean() * 100), 2), days=round(float(hd), 1), est=round(float(e.mean() * 100), 1))
        P(f"   {s:4s} {r}: n {len(T):3d} | shares {sh.mean() * 100:+.2f}% | held {hd:.1f} d | est call {e.mean() * 100:+6.1f}% win {(e > 0).mean() * 100:.0f}%")
        if best is None or e.mean() > best[1]:
            best = (r, e.mean())
    CH[s] = best[0]; P(f"   -> chosen for {s}: {best[0]}")

need = set()
for s, sig in SIGS.items():
    for r in RULES:
        for i, k in trades(sig, r, "2014-01-02", "2025-12-23"):
            need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def call(i, k):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= 14)
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - c[i]))])
    if abs(K - c[i]) > 2:
        return None
    a = float(np.atleast_1d(ch.loc[K, "ask"])[0]); kk = k if d[k] <= ex else max(j_ for j_ in range(i + 1, k + 1) if d[j_] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None


def acct(r, f):
    eq = pk = 1.0; dd = 0
    for v in r:
        eq *= max(1 + f * v, 0); pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
    return round(eq * 1e4), round(dd * 100, 1)


P("\n2014-2025 REAL quotes, ATM >= 14 d: mean 2014-19 | 2020-25 | all, winners, days held | 10% sizing | shares 2014-2026")
for s, sig in SIGS.items():
    for r in RULES:
        T = trades(sig, r, "2014-01-02", "2025-12-23"); rows = [(d[i], call(i, k), k - i) for i, k in T]; rows = [x for x in rows if x[1] is not None]
        a = np.array([v for t_, v, _ in rows if t_ < "2020"]); b = np.array([v for t_, v, _ in rows if t_ >= "2020"]); al_ = np.r_[a, b]
        Ts = trades(sig, r, "2014-01-02", "2026-11-20"); sh = np.mean([ac[k] / ac[i] - 1 - COMM / c[i] for i, k in Ts])
        R = RES["real"][f"{s} {r}"] = dict(a=round(float(a.mean() * 100), 1) if len(a) else None, na=len(a), b=round(float(b.mean() * 100), 1), nb=len(b),
                                          all=round(float(al_.mean() * 100), 1), win=round(float((al_ > 0).mean() * 100)), days=round(float(np.mean([h for _, _, h in rows])), 1),
                                          shares=round(float(sh * 100), 2), a10=acct(al_, 0.10))
        P(f"   {s:4s} {r}{' (chosen)' if CH[s] == r else '':9s}: {R['a'] if R['a'] is not None else float('nan'):+6.1f}% ({R['na']}) | {R['b']:+6.1f}% ({R['nb']}) | all {R['all']:+6.1f}% win {R['win']}% held {R['days']} d"
          f" | 10%: ${R['a10'][0]:,} (drop {R['a10'][1]}%) | shares {R['shares']:+.2f}%")
    ch_, x0_, x4_ = RES["real"][f"{s} {CH[s]}"], RES["real"][f"{s} X0"], RES["real"][f"{s} X4"]
    if CH[s] in ("X0", "X4"):
        ok = None
    elif s == "F":
        ok = ch_["all"] > max(x0_["all"], x4_["all"]) and ch_["shares"] >= max(x0_["shares"], x4_["shares"])
    else:
        ok = ch_["a"] > max(x0_["a"], x4_["a"]) and ch_["b"] > max(x0_["b"], x4_["b"]) and ch_["shares"] >= max(x0_["shares"], x4_["shares"])
    RES["real"][f"{s} verdict"] = dict(chosen=CH[s], confirmed=ok); P(f"   -> {s}: chosen {CH[s]}, CONFIRMED vs X0 and X4: {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAW_result_v1.json"), "w"), indent=1, default=str)
P("done")
