"""OPT-B Part BA: position size for Dip-buy calls v2.0 (A fear / B deep / C ordinary), up to 40% a trade. Laptop.
py -3.14 -I -X utf8 optB_partBA_sizing_v1.py <anatomy dir> <spy option parquet>"""
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAX_far_otm_v1.py"), encoding="utf-8").read().split("need = set()")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}; exec(compile(src, "ax", "exec"), G); sys.argv = argv0
d, c, vix, ex5, bs_call, dt_, SIGS = G["d"], G["c"], G["vix"], G["ex5"], G["bs_call"], G["dt_"], G["SIGS"]
n = len(d)
TRIG = {"A": (SIGS["F"], 1.05, 30, "X4"), "B": (SIGS["D"], 1.02, 7, "X0"), "C": (SIGS["v1.2"], 1.00, 7, "X0")}


def exit_k(i, r):
    return next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1)) if r == "X0" else min(i + 5, n - 1)


def v2_trades(lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy:
            continue
        for tg in ("A", "B", "C"):
            if TRIG[tg][0][i]:
                k = exit_k(i, TRIG[tg][3]); out.append((i, k, tg)); busy = k; break
    return out


def skew(S, K, v):
    return v / 100 * min(max(0.80 - 2 * (K / S - 1), 0.55), 1.0)


def est(i, k, tg):
    _, m, md, _ = TRIG[tg]; K = round(m * c[i]); T0 = (md + 2) / 365; el = (dt_[k] - dt_[i]).days
    p0 = bs_call(c[i], K, T0, skew(c[i], K, vix[i])) * 1.03; p1 = bs_call(c[k], K, max(T0 - el / 365, 0), skew(c[k], K, vix[k])) * 0.97
    return (p1 - p0) / p0


OLD = [(d[i], tg, est(i, k, tg)) for i, k, tg in v2_trades("1994-01-03", "2013-12-31")]
NEW_T = v2_trades("2014-01-02", "2025-12-23")
need = set(); [need.update(d[i:k + 1]) for i, k, _ in NEW_T]
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def real(i, k, tg):
    _, m, md, _ = TRIG[tg]
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))]); a = float(np.atleast_1d(ch.loc[K, "ask"])[0])
    kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None


NEW = [(d[i], tg, r) for i, k, tg in NEW_T for r in [real(i, k, tg)] if r is not None]
ALL = OLD + NEW
for lab, rows in (("1994-2013 estimate", OLD), ("2014-2025 real", NEW)):
    df = pd.DataFrame(rows, columns=["d", "tg", "r"])
    P(f"{lab}: " + " | ".join(f"{tg} n {len(g)} mean {g.r.mean() * 100:+.1f}% win {(g.r > 0).mean() * 100:.0f}%" for tg, g in df.groupby("tg")))
df = pd.DataFrame(ALL, columns=["d", "tg", "r"])
fs = np.arange(0, 1.0, 0.01)
P("growth-maximising share per trigger on the pooled trades (each alone): " + ", ".join(
    f"{tg} {fs[int(np.argmax([np.log(np.maximum(1 + f * g.r.values, 1e-9)).mean() for f in fs]))]:.2f}" for tg, g in df.groupby("tg")))

YEARS = {}
for dd_, tg, r in ALL:
    YEARS.setdefault(int(dd_[:4]), []).append((tg, r))
GRID = [x / 100 for x in range(0, 45, 5)]
rng = np.random.default_rng(2026)


DRAWS = {}


def simulate(years, fA, fB, fC, npath=20000, nyr=10):
    """vectorised: each path = nyr calendar years drawn with replacement; trades inside a year keep their order."""
    ys = sorted(years); L = max(len(years[y]) for y in ys) or 1
    key = (tuple(ys), npath, nyr)
    if key not in DRAWS:
        DRAWS[key] = rng.integers(0, len(ys), (npath, nyr))
    draws = DRAWS[key]; fmap = {"A": fA, "B": fB, "C": fC}
    M = np.ones((len(ys), L))
    for a, y in enumerate(ys):
        for b, (tg, r) in enumerate(years[y]):
            M[a, b] = max(1 + fmap[tg] * r, 0.0)
    X = M[draws].reshape(npath, nyr * L)
    cum = np.cumprod(X, axis=1); peak = np.maximum.accumulate(np.maximum(cum, 1.0), axis=1)
    dd = (1 - cum / peak).max(axis=1)
    return cum[:, -1], dd, cum[:, L - 1]


def search(years, label):
    best = None; rows = []
    for fA, fB, fC in itertools.product(GRID, GRID, GRID):
        if fA + fB + fC == 0:
            continue
        end, dd, first = simulate(years, fA, fB, fC, npath=4000)
        p50 = float(np.median(end)); pdd = float((dd > 0.5).mean()); plow = float((end < 1).mean())
        rows.append((fA, fB, fC, p50, pdd, plow))
        if pdd <= 0.10 and plow <= 0.20 and (best is None or p50 > best[3]):
            best = (fA, fB, fC, p50, pdd, plow)
    P(f"\n{label}: best size set under the limits (drop > 50% <= 10%, end below start <= 20%): " +
      (f"A {best[0]:.0%} / B {best[1]:.0%} / C {best[2]:.0%}" if best else "none"))
    return best, rows


RES = {}
for label, years in (("ALL YEARS 1994-2025 (estimate + real)", YEARS), ("REAL QUOTES ONLY 2014-2025", {y: v for y, v in YEARS.items() if y >= 2014})):
    best, rows = search(years, label)
    R = pd.DataFrame(rows, columns=["fA", "fB", "fC", "median_end", "p_dd50", "p_below"])
    RES[label] = dict(best=best)
    if best:
        end, dd, first = simulate(years, *best[:3])
        RES[label].update(dict(ten_year=dict(p10=round(float(np.percentile(end, 10)) * 5000), p50=round(float(np.median(end)) * 5000), p90=round(float(np.percentile(end, 90)) * 5000)),
                               one_year=dict(p10=round(float(np.percentile(first, 10)) * 5000), p50=round(float(np.median(first)) * 5000), p90=round(float(np.percentile(first, 90)) * 5000)),
                               p_drop50=round(float((dd > 0.5).mean()) * 100, 1), p_below=round(float((end < 1).mean()) * 100, 1), median_drop=round(float(np.median(dd)) * 100, 1)))
        X = RES[label]
        P(f"   $5,000 -> one year: 10th pct ${X['one_year']['p10']:,} | middle ${X['one_year']['p50']:,} | 90th pct ${X['one_year']['p90']:,}")
        P(f"   $5,000 -> ten years: 10th pct ${X['ten_year']['p10']:,} | middle ${X['ten_year']['p50']:,} | 90th pct ${X['ten_year']['p90']:,} | chance of a >50% drop {X['p_drop50']}% | "
          f"chance of ending below $5,000 {X['p_below']}% | typical worst drop {X['median_drop']}%")
    # a few reference sets
    for ref in ((0.10, 0.10, 0.10), (0.10, 0.10, 0.0), (0.20, 0.20, 0.0), (0.25, 0.25, 0.10), (0.40, 0.40, 0.40), (0.40, 0.40, 0.0)):
        end, dd, first = simulate(years, *ref, npath=8000)
        P(f"   reference A {ref[0]:.0%} / B {ref[1]:.0%} / C {ref[2]:.0%}: ten-year middle ${np.median(end) * 5000:,.0f} | one-year middle ${np.median(first) * 5000:,.0f} | "
          f">50% drop {np.mean(dd > 0.5) * 100:.0f}% | below start {np.mean(end < 1) * 100:.0f}%")
    R.to_csv(os.path.join(OUTD, f"optB_partBA_grid_{'all' if 'ALL' in label else 'real'}_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUTD, "optB_partBA_result_v1.json"), "w"), indent=1, default=str)
P("done")
