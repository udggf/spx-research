"""OPT-B Part AU: smarter exits (sell when the ups stop / let it run / fixed) and rolling short calls. Laptop.
py -3.14 -I -X utf8 optB_partAU_exits_roll_v1.py <anatomy dir> <spy option parquet>"""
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
GG = G["G"]; cum = G["cum"]
SIGS = {"v1.2": GG["VER"]["v1.2"], "F": B0((cum < 35) & (vix >= 30))}
n = len(d)


def exit_of(i, rule):
    if rule == "X3":
        return min(i + 2, n - 1)
    if rule == "X4":
        return min(i + 5, n - 1)
    k0 = next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1))
    if rule == "X0":
        return k0
    if rule == "X1":
        for k in range(i + 2, k0 + 1):
            if ac[k] < ac[k - 1] and max(ac[i + 1:k]) > ac[i]:
                return k
        return k0
    raise ValueError(rule)                                      # X2 is x2() below


def x2(i):
    """let it run: from X0, hold while each close is higher than the previous; sell at the first close not higher (cap +5, 10 total)."""
    k0 = exit_of(i, "X0"); cap = min(k0 + 5, i + 10, n - 1); k = k0
    while k < cap:
        if ac[k + 1] > ac[k]:
            k += 1
        else:
            return k + 1
    return k


def ex(i, rule):
    return x2(i) if rule == "X2" else exit_of(i, rule)


def trades(sig, rule, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i]:
            continue
        k = ex(i, rule)
        if k <= i:
            continue
        out.append((i, k)); busy = k
    return out


def est(i, k):
    S0 = K = c[i]; T0 = 9 / 365; el = (dt_[k] - dt_[i]).days; p0 = bs_call(S0, K, T0, vix[i] / 100) * 1.03
    if el >= 9:
        kk = max(j for j in range(i + 1, k + 1) if (dt_[j] - dt_[i]).days <= 9); p1 = max(c[kk] - K, 0) * 0.97
    else:
        p1 = bs_call(c[k], K, T0 - el / 365, vix[k] / 100) * 0.97
    return (p1 - p0) / p0


RULES = ("X0", "X1", "X2", "X3", "X4"); RES = {"choice": {}, "real": {}, "roll": {}}
P("1994-2013 (exits never tried on these years): shares mean | days held | ESTIMATED ATM >= 7 d call mean, win")
CH = {}
for s, sig in SIGS.items():
    best = None
    for r in RULES:
        T = trades(sig, r, "1994-01-03", "2013-12-31"); sh = np.array([ac[k] / ac[i] - 1 - COMM / c[i] for i, k in T]); e = np.array([est(i, k) for i, k in T])
        hd = np.mean([k - i for i, k in T])
        RES["choice"][f"{s} {r}"] = dict(n=len(T), shares=round(sh.mean() * 100, 2), days=round(hd, 1), est=round(e.mean() * 100, 1), win=round((e > 0).mean() * 100))
        P(f"   {s:4s} {r}: n {len(T):3d} | shares {sh.mean() * 100:+.2f}% | held {hd:.1f} d | est call {e.mean() * 100:+6.1f}% win {(e > 0).mean() * 100:.0f}%")
        if best is None or e.mean() > best[1]:
            best = (r, e.mean())
    CH[s] = best[0]; P(f"   -> chosen for {s}: {best[0]}")

# ---- real quotes 2014-2025 ----
need = set()
for s, sig in SIGS.items():
    for r in RULES:
        for i, k in trades(sig, r, "2014-01-02", "2025-12-23"):
            need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def buy(t, mind):
    if d[t] not in qd:
        return None
    day = Q.loc[d[t]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[t])).days >= mind)
    if not exps:
        return None
    exn = exps[0]; ch = day.loc[exn]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - c[t]))])
    if abs(K - c[t]) > 2.0:
        return None
    return exn, K, float(np.atleast_1d(ch.loc[K, "ask"])[0])


def bid(t, exn, K):
    try:
        b = float(np.atleast_1d(Q.loc[(d[t], exn, K), "bid"])[0])
    except KeyError:
        return np.nan
    return b


def r0(i, k):
    b = buy(i, 7)
    if b is None:
        return None
    exn, K, a = b; kk = k if d[k] <= exn else max(j for j in range(i + 1, k + 1) if d[j] <= exn)
    x = bid(kk, exn, K)
    return (x - a - 2 * CO) / a if np.isfinite(x) else None


def r1(i, k):
    t = i; val = 1.0
    while True:
        b = buy(t, 1)
        if b is None:
            return None
        exn, K, a = b
        ends = [j for j in range(t + 1, k + 1) if d[j] <= exn]
        if not ends:
            return None
        e = ends[-1]; x = bid(e, exn, K)
        if not np.isfinite(x):
            x = max(c[e] - K, 0.0)
        val *= max((x - 2 * CO) / a, 0.0)
        if e >= k or val <= 0:
            return val - 1
        t = e


def acct(r, f):
    eq = pk = 1.0; dd = 0
    for v in r:
        eq *= max(1 + f * v, 0); pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
    return round(eq * 1e4), round(dd * 100, 1)


P("\n2014-2025 REAL SPY quotes, ATM >= 7 d: mean a trade 2014-19 | 2020-25 | all, winners | shares mean 2014-2026")
for s, sig in SIGS.items():
    for r in RULES:
        T = trades(sig, r, "2014-01-02", "2025-12-23"); rows = [(d[i], r0(i, k)) for i, k in T]; rows = [(a_, b_) for a_, b_ in rows if b_ is not None]
        a = np.array([v for t_, v in rows if t_ < "2020"]); b = np.array([v for t_, v in rows if t_ >= "2020"]); al = np.r_[a, b]
        Ts = trades(sig, r, "2014-01-02", "2026-11-20"); sh = np.mean([ac[k] / ac[i] - 1 - COMM / c[i] for i, k in Ts])
        RES["real"][f"{s} {r}"] = dict(a=round(a.mean() * 100, 1) if len(a) else None, na=len(a), b=round(b.mean() * 100, 1), nb=len(b), all=round(al.mean() * 100, 1),
                                      win=round((al > 0).mean() * 100), shares=round(sh * 100, 2))
        R = RES["real"][f"{s} {r}"]
        P(f"   {s:4s} {r}{' (chosen)' if CH[s] == r else '':9s}: {R['a'] if R['a'] is not None else float('nan'):+6.1f}% ({R['na']}) | {R['b']:+6.1f}% ({R['nb']}) | all {R['all']:+6.1f}% win {R['win']}% | shares {R['shares']:+.2f}%")
    c_, b_ = RES["real"][f"{s} {CH[s]}"], RES["real"][f"{s} X0"]
    if CH[s] == "X0":
        ok = None
    elif s == "F":
        ok = c_["all"] > b_["all"] and c_["shares"] >= b_["shares"]
    else:
        ok = c_["a"] > b_["a"] and c_["b"] > b_["b"] and c_["shares"] >= b_["shares"]
    RES["real"][f"{s} verdict"] = dict(chosen=CH[s], confirmed=ok)
    P(f"   -> {s}: chosen {CH[s]} CONFIRMED vs X0: {ok}")

P("\nROLLING (real quotes 2016-2025): R0 = ATM >= 7 d held | R1 = nearest >= 1 d ATM, rolled at each expiry")
for s, sig in SIGS.items():
    for r in dict.fromkeys(("X0", CH[s])):
        T = trades(sig, r, "2016-01-04", "2025-12-23"); out = {}
        for lab, fn in (("R0", r0), ("R1", r1)):
            rr = np.array([v for v in (fn(i, k) for i, k in T) if v is not None])
            out[lab] = dict(n=len(rr), mean=round(rr.mean() * 100, 1), win=round((rr > 0).mean() * 100), a10=acct(rr, 0.10), a25=acct(rr, 0.25))
        RES["roll"][f"{s} {r}"] = out
        P(f"   {s:4s} {r}: R0 n {out['R0']['n']} mean {out['R0']['mean']:+.1f}% win {out['R0']['win']}% 10% ${out['R0']['a10'][0]:,} ({out['R0']['a10'][1]}%) 25% ${out['R0']['a25'][0]:,} ({out['R0']['a25'][1]}%)"
          f" | R1 n {out['R1']['n']} mean {out['R1']['mean']:+.1f}% win {out['R1']['win']}% 10% ${out['R1']['a10'][0]:,} ({out['R1']['a10'][1]}%) 25% ${out['R1']['a25'][0]:,} ({out['R1']['a25'][1]}%)")
json.dump(RES, open(os.path.join(OUTD, "optB_partAU_result_v1.json"), "w"), indent=1, default=str)
P("done")
