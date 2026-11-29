"""Fifth batch (PREREG_2026-11-24_playbook-J-weak-close_v1.md): J1 weak close in an uptrend (IBS < 0.20 at 15:50, buy the close, sell the
next close), J2 the day after a weak close (buy the next open, sell that close), and both on QQQ / IWM / DIA as a robustness check.
The daily engine is playbook_F_below200_v1.py's and must reproduce Playbook B's trades first.

python -I playbook_J_weak_close_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel> <B blotter 2016-23>
    <B lockbox trades> <B massive trades> <out dir> <dir with qqq / iwm / dia 1-minute files>
"""
import json
import os
import sys
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "playbook_F_below200_v1.py"), encoding="utf-8").read().splitlines()
cut = next(i for i, ln in enumerate(src) if ln.startswith("W = World(CUT)"))
F = types.ModuleType("playbook_F_defs")
exec(compile("\n".join(src[:cut]), "playbook_F_below200_v1.py", "exec"), F.__dict__)
DAILY, VIXF, DIV15, DIV24, PANEL, BB1, BB2, BB3, OUT, XDIR = sys.argv[1:11]
COMM, SLIP, CUT, TEST, CHECK, P = F.COMM, F.SLIP, F.CUT, F.TEST, F.CHECK, F.P
NRULES = 15                                                                  # rules tried today, for the stricter bound
THR = 0.20
W = F.World(CUT)
mB = (W.cum < 35) & (W.ac > W.sma200)
b1 = pd.read_csv(BB1); b1 = b1[b1.config.astype(str).str.startswith("BASE (")]
for nm, ref, (lo, hi) in (("2016-23", b1, ("2016-01-01", "2023-12-31")), ("2024-25", pd.read_csv(BB2), ("2024-01-01", "2025-10-31")), ("2025-26", pd.read_csv(BB3), ("2025-11-03", CUT))):
    t0, t1 = W.span(lo, hi); mine = pd.DataFrame(F.simulate(W, mB, 1, t0, t1))
    ok = len(mine) == len(ref) and (mine.entry_date.values == ref.entry_date.astype(str).str[:10].values).all() and float(np.max(np.abs(mine.raw_ret.values - ref.raw_ret.values))) < 1e-9
    P(f"ENGINE CHECK {nm}: {len(ref)} B trades -> {'PASS' if ok else 'FAIL'}")
    if not ok:
        P("REFUSED: the engine does not reproduce Playbook B"); sys.exit(2)


def stat(vals, years, test):
    r = np.asarray(vals, float)
    if len(r) == 0:
        return dict(n=0, passed=False if test else None)
    rs = np.random.default_rng(5)
    boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)]) if len(r) > 3000 else r[rs.integers(0, len(r), (10000, len(r)))].mean(1)
    lo, lo_s = float(np.percentile(boot, 5)), float(np.percentile(boot, 100 * 0.05 / NRULES)); ex2 = np.sort(r)[:-2] if len(r) > 2 else np.array([])
    by = pd.Series(r).groupby(np.asarray(years)).agg(["count", "sum"]); big = by[by["count"] >= 5]
    out = dict(n=int(len(r)), winners=round(float((r > 0).mean()), 3), mean_pct=round(float(r.mean() * 100), 4), bound_pct=round(lo * 100, 4), strict_bound_pct=round(lo_s * 100, 4),
               total_pct=round(float(r.sum() * 100), 1), compounded_pct=round(float((np.prod(1 + r) - 1) * 100), 1), without_2_best_pct=round(float(ex2.mean() * 100), 4) if len(ex2) else None,
               worst_pct=round(float(r.min() * 100), 2), best_pct=round(float(r.max() * 100), 2), by_year={str(y): f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in by.iterrows()},
               years_5plus=int(len(big)), years_5plus_positive=int((big["sum"] > 0).sum()))
    if test:
        c = [len(r) >= 30, r.mean() > 0 and lo > 0, len(ex2) > 0 and ex2.mean() > 0, len(big) > 0 and (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
        out["passed"] = bool(all(c)); out["passed_strict"] = bool(all(c) and lo_s > 0); out["conditions"] = [bool(x) for x in c]
    else:
        out["check_holds"] = bool(r.mean() > 0 and lo > 0)
    return out


def show(nm, per, s):
    if not s["n"]:
        P(f"\n{nm} | {per}: nothing"); return
    P(f"\n{nm} | {per}: {s['n']} trades | winners {s['winners']:.3f} | mean {s['mean_pct']:+.4f}% (one-sided 95% bound {s['bound_pct']:+.4f}%, at 5%/{NRULES} {s['strict_bound_pct']:+.4f}%) | "
      f"total {s['total_pct']:+.1f}% (compounded {s['compounded_pct']:+.1f}%) | without the 2 best {s['without_2_best_pct']}% | worst {s['worst_pct']:+.2f}%, best {s['best_pct']:+.2f}%")
    P(f"    by year: {s['by_year']} | years positive {s['years_5plus_positive']} of {s['years_5plus']}")
    if "passed" in s:
        P(f"    test conditions [30 trades, mean and bound, without 2 best, two-thirds of years] {s['conditions']} -> {'PASS' if s['passed'] else 'FAIL'}; at the stricter level: {'PASS' if s['passed_strict'] else 'FAIL'}")
    else:
        P(f"    check holds (mean and bound above zero): {s['check_holds']}")


def mean_pct(x):
    x = np.asarray(x, float); return round(float(x.mean() * 100), 4) if len(x) else None


# ---------------- SPY: signal at 15:50 from the minute bars
pan = pd.read_parquet(PANEL, columns=["d", "m", "open", "high", "low", "close"]); pan["d"] = pan.d.astype(str)
pan = pan[(pan.m >= 570) & (pan.m <= 959)]
cnt = pan.groupby("d").m.agg(["max", "size"]); fulld = set(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)
O930 = pan[pan.m == 570].set_index("d").open.to_dict()
e = pan[pan.m <= 949].sort_values(["d", "m"]).groupby("d").agg(hi=("high", "max"), lo=("low", "min"), px=("close", "last")); del pan
rows = []
for t in range(200, W.n - 1):
    d = W.dates[t]
    if d in fulld and d in e.index:
        hi, lo, px = float(e.hi[d]), float(e.lo[d]), float(e.px[d])
    else:
        hi, lo, px = W.h[t], W.l[t], W.c[t]
    ibs = (px - lo) / (hi - lo) if hi > lo else 0.5
    apx = px * W.fac[t]; sma = W.sma200[t] + (apx - W.ac[t]) / 200.0
    ibs_d = (W.c[t] - W.l[t]) / (W.h[t] - W.l[t]) if W.h[t] > W.l[t] else 0.5
    o1 = float(O930.get(W.dates[t + 1], W.o[t + 1])); c0, c1, dv = W.c[t], W.c[t + 1], W.Dv[t + 1]
    rows.append(dict(date=d, yr=W.yr[t], t=t, ibs=ibs, up=bool(np.isfinite(sma) and apx > sma), ibs_daily=ibs_d, up_daily=bool(np.isfinite(W.sma200[t]) and W.ac[t] > W.sma200[t]),
                     r1=(c1 + dv - c0 - COMM) / c0, night=(o1 + dv - c0) / c0, day=(c1 - o1) / o1, r2=(c1 - o1 - (COMM + SLIP)) / o1))
D = pd.DataFrame(rows)
D["sig"] = D.up & (D.ibs < THR); D["sig_daily"] = D.up_daily & (D.ibs_daily < THR)
PERIODS = (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2026-07", CHECK, False))
RES = {"J1 weak close in an uptrend": {}, "J2 the day after a weak close": {}}
for per, (lo, hi), is_test in PERIODS:
    A = D[(D.date >= lo) & (D.date <= hi)]; X = A[A.sig]; oth = A[A.up & ~A.sig]
    t0, t1 = W.span(lo, hi); bd = set()
    for b_ in F.simulate(W, mB, 1, t0, t1):
        bd.update(range(W.ix[b_["entry_date"]], W.ix[b_["exit_date"]] + 1))
    inB = X.t.isin(bd)
    s1 = stat(X.r1.values, X.yr.values, is_test)
    s1.update(share_of_uptrend_days=round(float(len(X) / max(int(A.up.sum()), 1)), 3), night_part_mean_pct=mean_pct(X.night), day_part_mean_pct=mean_pct(X.day),
              base_rate_other_uptrend_days_pct=mean_pct(oth.r1), base_rate_n=int(len(oth)), entries_while_B_entering_or_holding=int(inB.sum()), mean_pct_when_B_is_not=mean_pct(X[~inB].r1),
              n_when_B_is_not=int((~inB).sum()), textbook_daily_bar_n=int(A.sig_daily.sum()), textbook_daily_bar_mean_pct=mean_pct(A[A.sig_daily].r1),
              same_signal_as_textbook=int((A.sig & A.sig_daily).sum()))
    RES["J1 weak close in an uptrend"][per] = s1; show("J1 weak close in an uptrend", per, s1)
    P(f"    {s1['share_of_uptrend_days']:.1%} of uptrend days | night part {s1['night_part_mean_pct']}%, day part {s1['day_part_mean_pct']}% (before costs) | base rate, close to close on the other {s1['base_rate_n']} uptrend days: {s1['base_rate_other_uptrend_days_pct']}% | "
      f"entries while B is entering or holding: {s1['entries_while_B_entering_or_holding']} of {s1['n']}; mean on the other {s1['n_when_B_is_not']}: {s1['mean_pct_when_B_is_not']}% | "
      f"textbook (finished daily bar): {s1['textbook_daily_bar_n']} trades, mean {s1['textbook_daily_bar_mean_pct']}%; both agree on {s1['same_signal_as_textbook']}")
    s2 = stat(X.r2.values, X.yr.values, is_test)
    s2.update(base_rate_other_uptrend_days_pct=mean_pct(oth.r2), mean_pct_when_B_is_not=mean_pct(X[~inB].r2))
    RES["J2 the day after a weak close"][per] = s2; show("J2 the day after a weak close", per, s2)
    P(f"    base rate, open to close after the other uptrend days: {s2['base_rate_other_uptrend_days_pct']}% | mean when B is not entering or holding: {s2['mean_pct_when_B_is_not']}%")
D.to_csv(os.path.join(OUT, "playbook_J_days_v1.csv"), index=False)

# ---------------- robustness: the same two rules on QQQ, IWM, DIA
RES["robustness"] = {}
P("\nROBUSTNESS - the same rules on other index funds (own bars, own 200-day average, no dividend adjustment):")
for sym in ("qqq", "iwm", "dia"):
    A = pd.read_parquet(os.path.join(XDIR, f"{sym}_stock_1m_pre20251103.parquet"), columns=["ts", "open", "high", "low", "close"])
    ts = A.ts.dt.tz_convert("America/New_York"); A["d"] = ts.dt.strftime("%Y-%m-%d"); A["m"] = ts.dt.hour * 60 + ts.dt.minute
    A = A[(A.m >= 570) & (A.m <= 959)].drop_duplicates(["d", "m"]).sort_values(["d", "m"])
    g = A.groupby("d"); ok = ((g.m.max() == 959) | (g.m.max() == 779)) & (g.m.min() <= 575)
    X = pd.DataFrame(dict(o=g.open.first(), c=g.close.last()))
    ee = A[A.m <= 949].groupby("d").agg(hi=("high", "max"), lo=("low", "min"), px=("close", "last"))
    X = X.join(ee)[ok]; X = X[X.index >= "2015-01-01"]
    X["sma"] = X.c.rolling(200).mean() + (X.px - X.c) / 200.0
    X["ibs"] = np.where(X.hi > X.lo, (X.px - X.lo) / (X.hi - X.lo), 0.5); X["sig"] = (X.px > X.sma) & (X.ibs < THR) & X.sma.notna()
    X["r1"] = (X.c.shift(-1) - X.c - COMM) / X.c; X["r2"] = (X.c.shift(-1) - X.o.shift(-1) - (COMM + SLIP)) / X.o.shift(-1)
    for per, (lo, hi), is_test in (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2025-10", ("2024-01-01", "2025-10-31"), False)):
        Z = X[(X.index >= lo) & (X.index <= hi) & X.sig & X.r1.notna()]
        for rn, col in (("J1", "r1"), ("J2", "r2")):
            s = stat(Z[col].values, [d[:4] for d in Z.index], is_test); RES["robustness"][f"{sym.upper()} {rn} {per}"] = s
            P(f"  {sym.upper()} {rn} {per}: {s['n']} trades, mean {s['mean_pct']:+.4f}% (bound {s['bound_pct']:+.4f}%), total {s['total_pct']:+.1f}%, winners {s['winners']:.3f}"
              + (f", test {'PASS' if s['passed'] else 'FAIL'}" if is_test else f", holds {s['check_holds']}"))

P("\nSTATUS under the fixed definition (test pass + stricter level + check holds):")
for nm in ("J1 weak close in an uptrend", "J2 the day after a weak close"):
    t_, c_ = RES[nm]["TEST 2016-2023"], RES[nm]["CHECK 2024-01 .. 2026-07"]
    found = bool(t_.get("passed_strict") and c_.get("check_holds"))
    P(f"  {nm}: test {'PASS' if t_.get('passed') else 'FAIL'}, stricter level {'PASS' if t_.get('passed_strict') else 'FAIL'}, check {'holds' if c_.get('check_holds') else 'does not hold'} -> {'FOUND' if found else 'not found'}")
json.dump(RES, open(os.path.join(OUT, "playbook_J_result_v1.json"), "w"), indent=1, default=str)
P("written", OUT)
