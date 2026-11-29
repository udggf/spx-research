"""Third batch (PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md): H1 noise-band intraday momentum (Zarattini, Aziz, Barbon 2024,
my implementation), H2 overnight below the 200-day average, and G3 on QQQ / IWM / DIA as a robustness check.

python -I playbook_H_intraday_momentum_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel> <B blotter 2016-23>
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
NRULES = 8                                                                   # rules tried today, for the stricter bound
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
    """vals: one return per unit (trade, night or traded day); bootstrap over units."""
    r = np.asarray(vals, float)
    if len(r) == 0:
        return dict(n=0, passed=False if test else None)
    rs = np.random.default_rng(5)
    boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)]) if len(r) > 3000 else r[rs.integers(0, len(r), (10000, len(r)))].mean(1)
    lo, lo_s = float(np.percentile(boot, 5)), float(np.percentile(boot, 100 * 0.05 / NRULES)); ex2 = np.sort(r)[:-2] if len(r) > 2 else np.array([])
    by = pd.Series(r).groupby(np.asarray(years)).agg(["count", "sum"]); big = by[by["count"] >= 5]
    out = dict(n=int(len(r)), winners=round(float((r > 0).mean()), 3), mean_pct=round(float(r.mean() * 100), 4), bound_pct=round(lo * 100, 4), strict_bound_pct=round(lo_s * 100, 4),
               total_pct=round(float(r.sum() * 100), 1), without_2_best_pct=round(float(ex2.mean() * 100), 4) if len(ex2) else None, worst_pct=round(float(r.min() * 100), 2),
               best_pct=round(float(r.max() * 100), 2), by_year={str(y): f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in by.iterrows()})
    if test:
        c = [len(r) >= 30, r.mean() > 0 and lo > 0, len(ex2) > 0 and ex2.mean() > 0, len(big) > 0 and (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
        out["passed"] = bool(all(c)); out["passed_strict"] = bool(all(c) and lo_s > 0); out["conditions"] = [bool(x) for x in c]
    else:
        out["check_holds"] = bool(r.mean() > 0 and lo > 0)
    return out


def show(nm, per, s, unit):
    if not s["n"]:
        P(f"\n{nm} | {per}: nothing"); return
    P(f"\n{nm} | {per}: {s['n']} {unit} | winners {s['winners']:.3f} | mean {s['mean_pct']:+.4f}% (one-sided 95% bound {s['bound_pct']:+.4f}%, at 5%/{NRULES} {s['strict_bound_pct']:+.4f}%) | "
      f"total {s['total_pct']:+.1f}% | without the 2 best {s['without_2_best_pct']}% | worst {s['worst_pct']:+.2f}%, best {s['best_pct']:+.2f}%")
    P(f"    by year: {s['by_year']}")
    if "passed" in s:
        P(f"    test conditions {s['conditions']} -> {'PASS' if s['passed'] else 'FAIL'}; at the stricter level: {'PASS' if s['passed_strict'] else 'FAIL'}")
    else:
        P(f"    check holds (mean and bound above zero): {s['check_holds']}")


RES = {}
# ---------------- H1: noise-band intraday momentum
pan = pd.read_parquet(PANEL, columns=["d", "m", "open", "high", "low", "close", "volume"]); pan["d"] = pan.d.astype(str)
cnt = pan.groupby("d").m.agg(["max", "size"]); days = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); di = {d: i for i, d in enumerate(days)}
pan = pan[pan.d.isin(days)]; ii = pan.d.map(di).values; jj = pan.m.values - 570
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((len(days), 390), np.nan); g[ii, jj] = pan[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g, nan=0.0)
O930 = dict(zip(days, G["open"][:, 0]))
move = np.abs(G["close"] / G["open"][:, [0]] - 1.0)
sig = np.full_like(move, np.nan)
cs = np.cumsum(move, axis=0)
sig[14:] = (cs[13:-1] - np.vstack([np.zeros((1, 390)), cs[:-14]])[:len(days) - 14]) / 14.0        # mean of the previous 14 sessions
tp = (G["high"] + G["low"] + G["close"]) / 3.0; cv = np.cumsum(G["volume"], axis=1)
vwap = np.where(cv > 0, np.cumsum(tp * G["volume"], axis=1) / np.where(cv > 0, cv, 1.0), G["close"])
DEC = list(range(29, 360, 30))                                                  # bars ending 10:00, 10:30, ..., 15:30
dret = pd.Series(W.c).pct_change().rolling(14).std().shift(1).values               # daily volatility from the previous 14 daily returns
rows = []
for d_i, d in enumerate(days):
    t = W.ix.get(d)
    if t is None or t < 1 or d_i < 14 or not np.isfinite(sig[d_i, 0]):
        continue
    o0 = G["open"][d_i, 0]; pc = W.c[t - 1]; ub = max(o0, pc) * (1 + sig[d_i]); lb = min(o0, pc) * (1 - sig[d_i])
    Cl, Op, Vw = G["close"][d_i], G["open"][d_i], vwap[d_i]
    pos, entry, ntr, r_cons, r_paper, r_long, r_short = 0, None, 0, 0.0, 0.0, 0.0, 0.0

    def close_pos(px):
        global pos, entry, ntr, r_cons, r_paper, r_long, r_short
        g_ = pos * (px - entry) / entry
        r_cons += g_ - (COMM + 2 * SLIP) / entry; r_paper += g_ - COMM / entry
        if pos == 1:
            r_long += g_ - (COMM + 2 * SLIP) / entry
        else:
            r_short += g_ - (COMM + 2 * SLIP) / entry
        ntr += 1; pos = 0; entry = None
    for k in DEC:
        p = Cl[k]; up = max(ub[k], Vw[k]); dn = min(lb[k], Vw[k])
        if pos == 1 and p < up:
            close_pos(Op[k + 1])
        elif pos == -1 and p > dn:
            close_pos(Op[k + 1])
        if pos == 0:
            if p > up:
                pos, entry = 1, Op[k + 1]
            elif p < dn:
                pos, entry = -1, Op[k + 1]
    if pos != 0:
        close_pos(Cl[389])
    lev = min(4.0, 0.02 / dret[t]) if (np.isfinite(dret[t]) and dret[t] > 0) else 1.0
    rows.append(dict(date=d, yr=d[:4], trades=ntr, r=r_cons, r_paper=r_paper, r_long=r_long, r_short=r_short, lev=lev, below200=bool(W.ac[t - 1] < W.sma200[t - 1])))
H = pd.DataFrame(rows)
RES["H1 noise-band intraday momentum"] = {}
for per, (lo, hi), is_test in (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2026-07", CHECK, False)):
    D = H[(H.date >= lo) & (H.date <= hi)]; T = D[D.trades > 0]
    s = stat(T.r.values, T.yr.values, is_test); yrs_n = len(D) / 252.0
    cum = D.r.cumsum().values; dd = float((np.maximum.accumulate(cum) - cum).max()) * 100
    lv = (D.r * D.lev); cl = (1 + lv).cumprod().values; ddl = float((1 - cl / np.maximum.accumulate(cl)).max()) * 100
    s.update(sessions=int(len(D)), traded_days=int(len(T)), trades=int(D.trades.sum()), per_year_pct=round(float(D.r.sum() * 100 / yrs_n), 2), largest_drawdown_pct=round(dd, 1),
             paper_costs_mean_pct=round(float(T.r_paper.mean() * 100), 4), paper_costs_per_year_pct=round(float(D.r_paper.sum() * 100 / yrs_n), 2),
             long_total_pct=round(float(D.r_long.sum() * 100), 1), short_total_pct=round(float(D.r_short.sum() * 100), 1),
             below200_days=int(T.below200.sum()), below200_mean_pct=round(float(T[T.below200].r.mean() * 100), 4) if T.below200.any() else None,
             above200_mean_pct=round(float(T[~T.below200].r.mean() * 100), 4),
             vol_target_per_year_pct=round(float((cl[-1] ** (1 / yrs_n) - 1) * 100), 1), vol_target_largest_drawdown_pct=round(ddl, 1), vol_target_mean_leverage=round(float(D.lev.mean()), 2))
    RES["H1 noise-band intraday momentum"][per] = s
    show("H1 noise-band intraday momentum", per, s, "traded days")
    P(f"    sessions {s['sessions']}, traded days {s['traded_days']}, trades {s['trades']} | at 1 x SPY: {s['per_year_pct']:+.2f}% a year, largest drawdown {s['largest_drawdown_pct']:.1f}% | "
      f"with the paper's costs: mean {s['paper_costs_mean_pct']:+.4f}%, {s['paper_costs_per_year_pct']:+.2f}% a year | long side {s['long_total_pct']:+.1f}%, short side {s['short_total_pct']:+.1f}% | "
      f"below the 200-day average: {s['below200_days']} traded days, mean {s['below200_mean_pct']}%; above: mean {s['above200_mean_pct']}%")
    P(f"    the paper's sizing (2% daily volatility target, at most 4 x; mean leverage {s['vol_target_mean_leverage']}): {s['vol_target_per_year_pct']:+.1f}% a year compounded, largest drawdown {s['vol_target_largest_drawdown_pct']:.1f}%")
H.to_csv(os.path.join(OUT, "playbook_H1_days_v1.csv"), index=False)

# ---------------- H2: overnight below the average (G3 on the other nights)
below = W.ac < W.sma200
RES["H2 overnight below the average"] = {}
for per, (lo, hi), is_test in (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2026-07", CHECK, False)):
    t0, t1 = W.span(lo, hi); r, y = [], []
    for t in range(t0, t1):
        if np.isfinite(W.sma200[t]) and below[t]:
            o = float(O930.get(W.dates[t + 1], W.o[t + 1])); r.append((o + W.Dv[t + 1] - W.c[t] - COMM) / W.c[t]); y.append(W.yr[t])
    s = stat(r, y, is_test); RES["H2 overnight below the average"][per] = s; show("H2 overnight below the average", per, s, "nights")

# ---------------- robustness: G3 (overnight in an uptrend) on QQQ, IWM, DIA
RES["G3 on other funds"] = {}
P("\nROBUSTNESS - G3 (overnight above the fund's own 200-day average) on other index funds, no dividend adjustment:")
for sym in ("qqq", "iwm", "dia"):
    A = pd.read_parquet(os.path.join(XDIR, f"{sym}_stock_1m_pre20251103.parquet"), columns=["ts", "open", "close"])
    ts = A.ts.dt.tz_convert("America/New_York"); A["d"] = ts.dt.strftime("%Y-%m-%d"); A["m"] = ts.dt.hour * 60 + ts.dt.minute
    A = A[(A.m >= 570) & (A.m <= 959)].sort_values(["d", "m"])
    g = A.groupby("d"); full = g.m.max() == 959
    X = pd.DataFrame(dict(o=g.open.first(), c=g.close.last()))[full]; X = X[X.index >= "2015-01-01"]
    X["sma"] = X.c.rolling(200).mean(); X["r"] = (X.o.shift(-1) - X.c - COMM) / X.c; X["up"] = X.c > X.sma
    for per, (lo, hi), is_test in (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2025-10", ("2024-01-01", "2025-10-31"), False)):
        Z = X[(X.index >= lo) & (X.index <= hi) & X.up & X.r.notna() & X.sma.notna()]
        s = stat(Z.r.values, [d[:4] for d in Z.index], is_test); RES["G3 on other funds"][f"{sym.upper()} {per}"] = s
        P(f"  {sym.upper()} {per}: {s['n']} nights, mean {s['mean_pct']:+.4f}% (bound {s['bound_pct']:+.4f}%), total {s['total_pct']:+.1f}%, winners {s['winners']:.3f}"
          + (f", test {'PASS' if s['passed'] else 'FAIL'}" if is_test else f", holds {s['check_holds']}"))
json.dump(RES, open(os.path.join(OUT, "playbook_H_result_v1.json"), "w"), indent=1, default=str)
P("written", OUT)
