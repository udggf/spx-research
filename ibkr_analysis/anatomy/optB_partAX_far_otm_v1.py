"""OPT-B Part AX: far OTM calls with longer expiry on dips (F / D / v1.2), exits X0 / X4. Laptop.
py -3.14 -I -X utf8 optB_partAX_far_otm_v1.py <anatomy dir> <spy option parquet>"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAR_highvix_explore_v1.py"), encoding="utf-8").read().split("RES = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "ar", "exec"), G); sys.argv = argv0
d, c, ac, vix, ex5, B0, bs_call, dt_ = G["d"], G["c"], G["ac"], G["vix"], G["ex5"], G["B0"], G["bs_call"], G["dt_"]
GG = G["G"]; cum = G["cum"]; VER, BIG = GG["VER"], GG["BIG"]
ma20, sd20 = pd.Series(ac).rolling(20).mean().values, pd.Series(ac).rolling(20).std(ddof=0).values
BB = B0(ac < ma20 - 2 * sd20); hv = B0(vix >= 30)
SIGS = {"F": B0(cum < 35) & hv, "D": VER["v1.2"] & (BB | BIG["BG3"]) & ~hv, "v1.2": VER["v1.2"]}
n = len(d)


def exit_k(i, r):
    return next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1)) if r == "X0" else min(i + 5, n - 1)


def trades(sig, r, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i]:
            continue
        k = exit_k(i, r); out.append((i, k)); busy = k
    return out


need = set()
for s, sig in SIGS.items():
    for r in ("X0", "X4"):
        for i, k in trades(sig, r, "2014-01-02", "2025-12-23"):
            need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def call(i, k, m, md):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))])
    if abs(K - m * c[i]) > max(2.0, 0.006 * c[i]):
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


def stats(rows):
    al = np.array([v for _, v in rows]); a = np.array([v for t, v in rows if t < "2020"]); b = np.array([v for t, v in rows if t >= "2020"])
    wo = np.sort(al)[:-2] if len(al) > 2 else np.array([np.nan])
    return dict(n=len(al), mean=round(float(al.mean() * 100), 1), median=round(float(np.median(al) * 100), 1), win=round(float((al > 0).mean() * 100)),
                best=round(float(1 + al.max()), 1), wo2=round(float(wo.mean() * 100), 1), a=round(float(a.mean() * 100), 1) if len(a) else None,
                b=round(float(b.mean() * 100), 1) if len(b) else None, acct10=acct(al, 0.10))


RES = {}; BEST = {}
for s, sig in SIGS.items():
    for r in ("X0", "X4"):
        T = trades(sig, r, "2014-01-02", "2025-12-23")
        base = stats([(d[i], v) for i, k in T for v in [call(i, k, 1.00, 7)] if v is not None]); RES[f"{s} {r} base"] = base
        P(f"\n{s} exit {r}: BASELINE ATM >= 7 d: n {base['n']} mean {base['mean']:+.1f}% (median {base['median']:+.1f}%) win {base['win']}% best x{base['best']} | without 2 best {base['wo2']:+.1f}% | "
          f"2014-19 {base['a']} / 2020-25 {base['b']} | 10%: ${base['acct10'][0]:,} (drop {base['acct10'][1]}%)")
        for m in (1.03, 1.05, 1.07, 1.10):
            for md in (14, 30, 45, 60):
                rows = [(d[i], v) for i, k in T for v in [call(i, k, m, md)] if v is not None]
                if len(rows) < 5:
                    continue
                S = stats(rows); key = f"{s} {r} {m:.2f}x >={md}d"; RES[key] = S
                ok = S["wo2"] > base["wo2"] and S["acct10"][1] <= 1.5 * base["acct10"][1] and (s == "F" or ((S["a"] or -1) > 0 and (S["b"] or -1) > 0))
                S["better"] = bool(ok)
                if s not in BEST or S["wo2"] > RES[BEST[s]]["wo2"]:
                    BEST[s] = key
                P(f"   {m:.2f} x >={md:2d}d: n {S['n']:3d} mean {S['mean']:+6.1f}% (median {S['median']:+6.1f}%) win {S['win']:3d}% best x{S['best']:<4} | wo2best {S['wo2']:+6.1f}% | "
                  f"{S['a']} / {S['b']} | 10%: ${S['acct10'][0]:,} (drop {S['acct10'][1]}%) | BETTER {ok}")
P("\nBEST far-OTM cell per set (by mean without the 2 best): " + ", ".join(f"{s}: {k}" for s, k in BEST.items()))


# 1994-2013 Black-Scholes estimate for those cells (no skew: labelled, likely unreliable for far strikes)
def est(i, k, m, md):
    K = m * c[i]; T0 = (md + 2) / 365; el = (dt_[k] - dt_[i]).days; p0 = bs_call(c[i], K, T0, vix[i] / 100) * 1.03
    p1 = bs_call(c[k], K, max(T0 - el / 365, 0), vix[k] / 100) * 0.97
    return (p1 - p0) / p0


for s, key in BEST.items():
    parts = key.split(); r, m, md = parts[1], float(parts[2][:-1]), int(parts[3][2:-1])
    e = np.array([est(i, k, m, md) for i, k in trades(SIGS[s], r, "1994-01-03", "2013-12-31")]); e = e[np.isfinite(e)]
    RES[key]["est_1994_2013"] = dict(n=len(e), mean=round(float(e.mean() * 100), 1), win=round(float((e > 0).mean() * 100)))
    P(f"   {key}: 1994-2013 estimate n {len(e)} mean {e.mean() * 100:+.1f}% win {(e > 0).mean() * 100:.0f}%")
json.dump(RES, open(os.path.join(OUTD, "optB_partAX_result_v1.json"), "w"), indent=1)
P("done")
