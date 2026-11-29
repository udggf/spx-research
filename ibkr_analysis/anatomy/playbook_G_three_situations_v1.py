"""Three more playbook candidates (PREREG_2026-11-24_playbook-G-three-situations_v1.md): G1 turn of the month, G2 volatility-spike
bounce in an uptrend, G3 overnight in an uptrend. The daily engine is playbook_F_below200_v1.py's (its definitions are executed
from that file), and it must reproduce Playbook B's own trades before anything is run.

python -I playbook_G_three_situations_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel> <B blotter 2016-23>
    <B lockbox trades> <B massive trades> <out dir>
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
DAILY, VIXF, DIV15, DIV24, PANEL, BB1, BB2, BB3, OUT = sys.argv[1:10]
COMM, CUT, TEST, CHECK, P = F.COMM, F.CUT, F.TEST, F.CHECK, F.P
W = F.World(CUT)

# ---------------- engine check
mB = (W.cum < 35) & (W.ac > W.sma200)
b1 = pd.read_csv(BB1); b1 = b1[b1.config.astype(str).str.startswith("BASE (")]
for nm, ref, (lo, hi) in (("2016-23", b1, ("2016-01-01", "2023-12-31")), ("2024-25", pd.read_csv(BB2), ("2024-01-01", "2025-10-31")), ("2025-26", pd.read_csv(BB3), ("2025-11-03", CUT))):
    t0, t1 = W.span(lo, hi); mine = pd.DataFrame(F.simulate(W, mB, 1, t0, t1))
    ok = len(mine) == len(ref) and (mine.entry_date.values == ref.entry_date.astype(str).str[:10].values).all() and float(np.max(np.abs(mine.raw_ret.values - ref.raw_ret.values))) < 1e-9
    P(f"ENGINE CHECK {nm}: {len(ref)} B trades -> {'PASS' if ok else 'FAIL'}")
    if not ok:
        P("REFUSED: the engine does not reproduce Playbook B"); sys.exit(2)

V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = V.set_index("d").CLOSE.reindex(W.dates).ffill().values.astype(float)
vavg = pd.Series(vix).shift(1).rolling(10).mean().values                     # average of the previous 10 closes
above = W.ac > W.sma200
m_g2 = (vix >= 1.20 * vavg) & above
pan = pd.read_parquet(PANEL, columns=["d", "m", "open"]); pan["d"] = pan.d.astype(str)
O930 = pan[pan.m == 570].set_index("d").open.to_dict(); del pan
ym = pd.Series(W.dates).str[:7].values


def g1(t0, t1):
    T = []
    for t in range(t0, t1):
        if ym[t] != ym[t + 1]:                                              # t is the last trading day of its month
            x = t + 3                                                         # the 3rd trading day of the new month
            if x > t1:
                break
            div = float(W.Dv[t + 1:x + 1].sum())
            T.append(dict(entry_date=W.dates[t], exit_date=W.dates[x], side=1, entry_px=round(W.c[t], 2), exit_px=round(W.c[x], 2), hold_days=3,
                          raw_ret=(W.c[x] + div - W.c[t] - COMM) / W.c[t], exit_reason="3rd trading day", yr=W.yr[t]))
    return T


def g3(t0, t1):
    T = []
    for t in range(t0, t1):
        if not (np.isfinite(W.sma200[t]) and above[t]):
            continue
        d1 = W.dates[t + 1]; o = float(O930.get(d1, W.o[t + 1]))
        T.append(dict(entry_date=W.dates[t], exit_date=d1, side=1, entry_px=round(W.c[t], 2), exit_px=round(o, 2), hold_days=0,
                      raw_ret=(o + W.Dv[t + 1] - W.c[t] - COMM) / W.c[t], exit_reason="next open", yr=W.yr[t]))
    return T


def stats(T, test):
    if not T:
        return dict(trades=0, passed=False if test else None)
    d = pd.DataFrame(T); r = d.raw_ret.values.astype(float); rs = np.random.default_rng(5)
    boot = r[rs.integers(0, len(r), (10000, len(r)))].mean(1) if len(r) * 10000 <= 3e7 else np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)])
    lo = float(np.percentile(boot, 5)); ex2 = np.sort(r)[:-2] if len(r) > 2 else np.array([])
    by = d.groupby("yr").raw_ret.agg(["count", "sum"]); big = by[by["count"] >= 5]
    out = dict(trades=int(len(r)), winners=round(float((r > 0).mean()), 3), mean_pct=round(float(r.mean() * 100), 3), median_pct=round(float(np.median(r) * 100), 3),
               lower_bound_pct=round(lo * 100, 3), total_pct=round(float(r.sum() * 100), 1), compounded_pct=round(float((np.prod(1 + r) - 1) * 100), 1),
               mean_without_2_best_pct=round(float(ex2.mean() * 100), 3) if len(ex2) else None, worst_pct=round(float(r.min() * 100), 2), best_pct=round(float(r.max() * 100), 2),
               by_year={y: f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in by.iterrows()}, years_5plus=int(len(big)), years_5plus_positive=int((big["sum"] > 0).sum()))
    if test:
        c = [out["trades"] >= 30, r.mean() > 0 and lo > 0, len(ex2) > 0 and ex2.mean() > 0, len(big) > 0 and (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
        out["conditions"] = dict(trades_30=bool(c[0]), mean_and_bound_above_zero=bool(c[1]), without_2_best_above_zero=bool(c[2]), two_thirds_of_years_positive=bool(c[3]))
        out["passed"] = bool(all(c))
    return out


RES = {}; ALLT = []
for nm in ("G1 turn of the month", "G2 volatility-spike bounce (uptrend)", "G3 overnight in an uptrend"):
    RES[nm] = {}
    for per, (lo, hi), is_test in (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2026-07", CHECK, False)):
        t0, t1 = W.span(lo, hi)
        T = g1(t0, t1) if nm.startswith("G1") else (g3(t0, t1) if nm.startswith("G3") else F.simulate(W, m_g2, 1, t0, t1))
        s = stats(T, is_test)
        days = t1 - t0 + 1; held = sum(max(t_["hold_days"], 0) for t_ in T) if not nm.startswith("G3") else 0
        bh = (W.ac[t1] / W.ac[t0] - 1) * 100
        s["share_of_days_in_market"] = round(held / days, 3) if not nm.startswith("G3") else "nights only"; s["spy_buy_and_hold_pct"] = round(float(bh), 1)
        if nm.startswith("G2"):
            B_ = F.simulate(W, mB, 1, t0, t1); bdays = set()
            for b_ in B_:
                i0, i1 = W.ix[b_["entry_date"]], W.ix[b_["exit_date"]]; bdays.update(range(i0, i1 + 1))
            s["entries_while_B_is_entering_or_holding"] = int(sum(W.ix[t_["entry_date"]] in bdays for t_ in T))
            notb = [t_ for t_ in T if W.ix[t_["entry_date"]] not in bdays]
            s["entries_B_does_not_have"] = len(notb); s["mean_pct_of_those"] = round(float(np.mean([t_["raw_ret"] for t_ in notb]) * 100), 3) if notb else None
        RES[nm][per] = s
        for t_ in T:
            ALLT.append(dict(rule=nm, period=per, **t_))
        if not s["trades"]:
            P(f"\n{nm} | {per}: no trades"); continue
        P(f"\n{nm} | {per}: {s['trades']} trades | winners {s['winners']:.3f} | mean {s['mean_pct']:+.3f}% a trade (one-sided 95% bound {s['lower_bound_pct']:+.3f}%) | median {s['median_pct']:+.3f}% | "
          f"total {s['total_pct']:+.1f}% (compounded {s['compounded_pct']:+.1f}%; holding SPY all period {s['spy_buy_and_hold_pct']:+.1f}%) | without the 2 best {s['mean_without_2_best_pct']}% | "
          f"worst {s['worst_pct']:+.2f}%, best {s['best_pct']:+.2f}% | in the market {s['share_of_days_in_market']}")
        P(f"    by year: {s['by_year']}")
        if nm.startswith("G2"):
            P(f"    entries while B is entering or holding: {s['entries_while_B_is_entering_or_holding']} of {s['trades']}; entries B does not have: {s['entries_B_does_not_have']}, mean {s['mean_pct_of_those']}%")
        if is_test:
            P(f"    conditions {s['conditions']} -> {'PASS' if s['passed'] else 'FAIL'}")
pd.DataFrame(ALLT).to_csv(os.path.join(OUT, "playbook_G_trades_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUT, "playbook_G_result_v1.json"), "w"), indent=1, default=str)
P("written", OUT)
