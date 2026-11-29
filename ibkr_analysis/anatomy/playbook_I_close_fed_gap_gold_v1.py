"""Fourth batch (PREREG_2026-11-24_playbook-I-close-fed-gap-gold_v1.md): I1 last-half-hour momentum every day, I2 the same on days
that have moved 1% or more, I3 the 24 hours before a scheduled Fed decision, I4 weak open in an uptrend, I5 gold (GLD) overnight
above its own 200-day average. The daily engine is playbook_F_below200_v1.py's and must reproduce Playbook B's trades first.

python -I playbook_I_close_fed_gap_gold_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel> <B blotter 2016-23>
    <B lockbox trades> <B massive trades> <out dir> <dir with the gld 1-minute files>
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
NRULES = 13                                                                  # rules tried today, for the stricter bound
FOMC = """2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17""".split()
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
    """vals: one return per trade; bootstrap over trades."""
    r = np.asarray(vals, float)
    if len(r) == 0:
        return dict(n=0, passed=False if test else None)
    rs = np.random.default_rng(5)
    boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)]) if len(r) > 3000 else r[rs.integers(0, len(r), (10000, len(r)))].mean(1)
    lo, lo_s = float(np.percentile(boot, 5)), float(np.percentile(boot, 100 * 0.05 / NRULES)); ex2 = np.sort(r)[:-2] if len(r) > 2 else np.array([])
    by = pd.Series(r).groupby(np.asarray(years)).agg(["count", "sum"]); big = by[by["count"] >= 5]
    out = dict(n=int(len(r)), winners=round(float((r > 0).mean()), 3), mean_pct=round(float(r.mean() * 100), 4), bound_pct=round(lo * 100, 4), strict_bound_pct=round(lo_s * 100, 4),
               total_pct=round(float(r.sum() * 100), 1), without_2_best_pct=round(float(ex2.mean() * 100), 4) if len(ex2) else None, worst_pct=round(float(r.min() * 100), 2),
               best_pct=round(float(r.max() * 100), 2), by_year={str(y): f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in by.iterrows()},
               years_5plus=int(len(big)), years_5plus_positive=int((big["sum"] > 0).sum()))
    if test:
        c = [len(r) >= 30, r.mean() > 0 and lo > 0, len(ex2) > 0 and ex2.mean() > 0, len(big) > 0 and (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
        out["passed"] = bool(all(c)); out["passed_strict"] = bool(all(c) and lo_s > 0); out["conditions"] = [bool(x) for x in c]
    else:
        out["check_holds"] = bool(r.mean() > 0 and lo > 0)
    return out


def show(nm, per, s, unit="trades"):
    if not s["n"]:
        P(f"\n{nm} | {per}: nothing"); return
    P(f"\n{nm} | {per}: {s['n']} {unit} | winners {s['winners']:.3f} | mean {s['mean_pct']:+.4f}% (one-sided 95% bound {s['bound_pct']:+.4f}%, at 5%/{NRULES} {s['strict_bound_pct']:+.4f}%) | "
      f"total {s['total_pct']:+.1f}% | without the 2 best {s['without_2_best_pct']}% | worst {s['worst_pct']:+.2f}%, best {s['best_pct']:+.2f}%")
    P(f"    by year: {s['by_year']} | years positive {s['years_5plus_positive']} of {s['years_5plus']}")
    if "passed" in s:
        P(f"    test conditions [30 trades, mean and bound, without 2 best, two-thirds of years] {s['conditions']} -> {'PASS' if s['passed'] else 'FAIL'}; at the stricter level: {'PASS' if s['passed_strict'] else 'FAIL'}")
    else:
        P(f"    check holds (mean and bound above zero): {s['check_holds']}")


def mean_pct(x):
    x = np.asarray(x, float); return round(float(x.mean() * 100), 4) if len(x) else None


PERIODS = (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2026-07", CHECK, False))
RES = {}

# ---------------- minute grid of full sessions
pan = pd.read_parquet(PANEL, columns=["d", "m", "open", "close"]); pan["d"] = pan.d.astype(str)
cnt = pan.groupby("d").m.agg(["max", "size"]); days = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); di = {d: i for i, d in enumerate(days)}
pan = pan[pan.d.isin(days) & (pan.m >= 570) & (pan.m <= 959)]; ii = pan.d.map(di).values; jj = pan.m.values - 570
G = {}
for c in ("open", "close"):
    g = np.full((len(days), 390), np.nan); g[ii, jj] = pan[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T
del pan
V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = V.set_index("d").CLOSE.reindex(W.dates).ffill().values.astype(float)
vrank = pd.Series(vix).rolling(252).rank(pct=True).values                    # VIX close ranked within its last 252 closes
I1530, I1355 = 930 - 570, 835 - 570                                          # bars that open at 15:30 and 13:55

rows = []
for d_i, d in enumerate(days):
    t = W.ix.get(d)
    if t is None or t < 1:
        continue
    pc = W.c[t - 1]; dv = W.Dv[t]; Op, Cl = G["open"][d_i], G["close"][d_i]
    rod = (Cl[I1530 - 1] + dv) / pc - 1.0                                    # previous close to 15:30
    e = Op[I1530]; last = (Cl[389] - e) / e                                  # the last half-hour, long
    gap = (Op[0] + dv) / pc - 1.0
    up_prev = bool(np.isfinite(W.sma200[t - 1]) and W.ac[t - 1] > W.sma200[t - 1]); known200 = bool(np.isfinite(W.sma200[t - 1]))
    e4 = Op[1]; day_rest = (W.c[t] - e4) / e4                                # 09:31 to the official close, long
    pre = (Op[I1355] + dv - pc) / pc                                         # previous close to 13:55, long
    rows.append(dict(date=d, yr=d[:4], rod=rod, last=last, e1530=e, gap=gap, up_prev=up_prev, known200=known200, e0931=e4, day_rest=day_rest, pre=pre, pc=pc,
                     vthird=(np.nan if not np.isfinite(vrank[t - 1]) else (0 if vrank[t - 1] <= 1 / 3 else (1 if vrank[t - 1] <= 2 / 3 else 2)))))
D = pd.DataFrame(rows)
D["side"] = np.sign(D.rod).astype(int)
D["r1"] = D.side * D["last"] - (COMM + 2 * SLIP) / D.e1530                    # I1 / I2 return of the day
D["r1_cheap"] = D.side * D["last"] - COMM / D.e1530
D["r4"] = D.day_rest - (COMM + 2 * SLIP) / D.e0931
D["r3"] = D.pre - (COMM + SLIP) / D.pc
D["fomc"] = D.date.isin(FOMC)
missing = [x for x in FOMC if x <= CUT and x not in set(D.date)]
P(f"\nfull sessions {len(D)} ({D.date.iloc[0]} .. {D.date.iloc[-1]}); FOMC statement days in the data {int(D.fomc.sum())} of {sum(x <= CUT for x in FOMC)}; not full sessions or missing: {missing}")

for nm, mask in (("I1 the close, every day", D.side != 0), ("I2 the close, big-move days", (D.side != 0) & (D.rod.abs() >= 0.01))):
    RES[nm] = {}
    for per, (lo, hi), is_test in PERIODS:
        X = D[(D.date >= lo) & (D.date <= hi) & mask]; s = stat(X.r1.values, X.yr.values, is_test)
        if s["n"]:
            L, S = X[X.side == 1], X[X.side == -1]; k = X[X.known200]
            s.update(long_n=int(len(L)), long_mean_pct=mean_pct(L.r1), short_n=int(len(S)), short_mean_pct=mean_pct(S.r1), cheap_cost_mean_pct=mean_pct(X.r1_cheap),
                     above200_n=int(k.up_prev.sum()), above200_mean_pct=mean_pct(k[k.up_prev].r1), below200_n=int((~k.up_prev).sum()), below200_mean_pct=mean_pct(k[~k.up_prev].r1),
                     by_vix_third={lab: f"{mean_pct(X[X.vthird == v].r1)}% ({int((X.vthird == v).sum())})" for v, lab in ((0, "low"), (1, "middle"), (2, "high"))},
                     per_year_pct=round(float(X.r1.sum() * 100 / ((pd.Timestamp(min(hi, CUT)) - pd.Timestamp(lo)).days / 365.25)), 2),
                     plain_last_half_hour_long_all_days_pct=mean_pct(D[(D.date >= lo) & (D.date <= hi)]["last"]))
        RES[nm][per] = s; show(nm, per, s, "days")
        if s["n"]:
            P(f"    long {s['long_n']} days mean {s['long_mean_pct']}%, short {s['short_n']} days mean {s['short_mean_pct']}% | with $0.009 a share: mean {s['cheap_cost_mean_pct']}% | "
              f"above the 200-day average {s['above200_n']} days mean {s['above200_mean_pct']}%, below {s['below200_n']} days mean {s['below200_mean_pct']}% | by VIX third {s['by_vix_third']} | "
              f"{s['per_year_pct']:+.2f}% a year at 1 x SPY | simply long every last half-hour: {s['plain_last_half_hour_long_all_days_pct']}%")

nm = "I3 before the Fed"; RES[nm] = {}
for per, (lo, hi), is_test in PERIODS:
    A = D[(D.date >= lo) & (D.date <= hi)]; X = A[A.fomc]; s = stat(X.r3.values, X.yr.values, is_test)
    s["same_window_other_days_mean_pct"] = mean_pct(A[~A.fomc].r3); s["same_window_other_days_n"] = int((~A.fomc).sum())
    RES[nm][per] = s; show(nm, per, s)
    P(f"    base rate: previous close to 13:55 on the other {s['same_window_other_days_n']} days: mean {s['same_window_other_days_mean_pct']}%")

nm = "I4 weak open in an uptrend"; RES[nm] = {}
for per, (lo, hi), is_test in PERIODS:
    A = D[(D.date >= lo) & (D.date <= hi) & D.up_prev]; X = A[A.gap <= -0.005]; s = stat(X.r4.values, X.yr.values, is_test)
    s["same_window_other_uptrend_days_mean_pct"] = mean_pct(A[A.gap > -0.005].r4); s["same_window_other_uptrend_days_n"] = int((A.gap > -0.005).sum())
    s["mean_gap_pct"] = mean_pct(X.gap)
    Bm = set(); t0, t1 = W.span(lo, hi)
    for b_ in F.simulate(W, mB, 1, t0, t1):
        Bm.update(W.dates[W.ix[b_["entry_date"]] + 1:W.ix[b_["exit_date"]] + 1])   # days B is holding into
    s["days_B_is_already_holding"] = int(X.date.isin(Bm).sum()); s["mean_pct_on_days_B_is_not_holding"] = mean_pct(X[~X.date.isin(Bm)].r4)
    RES[nm][per] = s; show(nm, per, s)
    P(f"    mean opening gap {s['mean_gap_pct']}% | base rate: 09:31 to the close on the other {s['same_window_other_uptrend_days_n']} uptrend days: mean {s['same_window_other_uptrend_days_mean_pct']}% | "
      f"days Playbook B is already holding: {s['days_B_is_already_holding']} of {s['n']}; mean on the days it is not: {s['mean_pct_on_days_B_is_not_holding']}%")
D.to_csv(os.path.join(OUT, "playbook_I_days_v1.csv"), index=False)

# ---------------- I5: gold (GLD) overnight above its own 200-day average
A = pd.concat([pd.read_parquet(os.path.join(XDIR, "gld_stock_1m_pre20251103.parquet"), columns=["ts", "open", "close"]),
               pd.read_parquet(os.path.join(XDIR, "ext_20260114", "gld_stock_1m_20251103_20260114.parquet"), columns=["ts", "open", "close"])], ignore_index=True)
ts = A.ts.dt.tz_convert("America/New_York"); A["d"] = ts.dt.strftime("%Y-%m-%d"); A["m"] = ts.dt.hour * 60 + ts.dt.minute
A = A[(A.m >= 570) & (A.m <= 959)].drop_duplicates(["d", "m"]).sort_values(["d", "m"])
g = A.groupby("d"); full = ((g.m.max() == 959) | (g.m.max() == 779)) & (g.m.min() <= 575)      # full sessions and 13:00 half-days, so that every night is its own
X = pd.DataFrame(dict(o=g.open.first(), c=g.close.last()))[full]
X["sma"] = X.c.rolling(200).mean(); X["r"] = (X.o.shift(-1) - X.c - COMM) / X.c; X["up"] = X.c > X.sma; X["intraday"] = X.c / X.o - 1.0
P(f"\nGLD daily bars {X.index[0]} .. {X.index[-1]} ({len(X)} full sessions); first day with a 200-day average {X[X.sma.notna()].index[0]}")
nm = "I5 gold overnight in its uptrend"; RES[nm] = {}
for per, (lo, hi), is_test in (("TEST 2016-10 .. 2023", TEST, True), ("CHECK 2024-01 .. 2026-01", ("2024-01-01", "2026-01-14"), False)):
    A_ = X[(X.index >= lo) & (X.index <= hi) & X.r.notna() & X.sma.notna()]; Z = A_[A_.up]
    s = stat(Z.r.values, [d[:4] for d in Z.index], is_test)
    s.update(nights_below_average_n=int((~A_.up).sum()), nights_below_average_mean_pct=mean_pct(A_[~A_.up].r), all_nights_mean_pct=mean_pct(A_.r), intraday_all_days_mean_pct=mean_pct(A_.intraday),
             gld_buy_and_hold_pct=round(float((A_.c.iloc[-1] / A_.c.iloc[0] - 1) * 100), 1), compounded_pct=round(float((np.prod(1 + Z.r.values) - 1) * 100), 1))
    RES[nm][per] = s; show(nm, per, s, "nights")
    P(f"    compounded {s['compounded_pct']:+.1f}% (holding GLD all period {s['gld_buy_and_hold_pct']:+.1f}%) | nights below the average: {s['nights_below_average_n']}, mean {s['nights_below_average_mean_pct']}% | "
      f"all nights mean {s['all_nights_mean_pct']}% | GLD open to close, all days: mean {s['intraday_all_days_mean_pct']}%")

P("\nSTATUS under the fixed definition (test pass + stricter level + check holds):")
for nm, r in RES.items():
    ks = list(r); t_, c_ = r[ks[0]], r[ks[1]]
    found = bool(t_.get("passed_strict") and c_.get("check_holds"))
    P(f"  {nm}: test {'PASS' if t_.get('passed') else 'FAIL'}, stricter level {'PASS' if t_.get('passed_strict') else 'FAIL'}, check {'holds' if c_.get('check_holds') else 'does not hold'} -> {'FOUND' if found else 'not found'}")
json.dump(RES, open(os.path.join(OUT, "playbook_I_result_v1.json"), "w"), indent=1, default=str)
P("written", OUT)
