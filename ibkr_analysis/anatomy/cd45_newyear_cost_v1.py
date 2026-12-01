"""Cycle 23, measure 2 and the added row (train2). Design in CYCLE_LOG_0dte_v1.md.
Measure 2: SPY next-day and same-day at-the-money options from the CD45 entry minute to 15:55 on the NEW YEAR's signal days and other days:
random side (mean of call and put) and the call alone, ask in, bid out (missing bid = $0), $1.40 commission.
Added row (C2): SPY 0.5%+ from the open at a 15-minute mark 10:30-13:30, first mark of the day, entry one minute later, held to 15:55; Jan 2024 - Oct 2026; index, cents.
Usage (train2, from ~/mm/conf_v1): python cd45_newyear_cost_v1.py cd45ny/out/cd_days_CD45_2024_2026.csv cd45ny/panel_massive_2025_26.parquet"""
import os, sys, numpy as np, pandas as pd, confluence_bench_v1 as B
AN = os.path.dirname(os.path.abspath(B.__file__)); _orig = B.day_quotes; _c1 = {}


def dq(d, src):
    if src != "spy1": return _orig(d, src)
    if d in _c1: return _c1[d]
    _c1.clear(); f = os.path.join(AN, "claude_cache_spy1dte", f"{d}.parquet")
    _c1[d] = None if not os.path.exists(f) else {k: g.set_index("minute")[["bid", "ask"]] for k, g in pd.read_parquet(f).groupby(["right", "K"])}
    return _c1[d]


B.day_quotes = dq
D = pd.read_csv(sys.argv[1]); N = D[(D.date >= "2025-11-03") & (D.date <= "2026-10-30")]; rows = []; miss = 0
for r in N.itertuples():
    e = int(r.minute) + 1
    for src, nm in (("spy1", "next-day"), ("spy", "same-day")):
        QQ = B.day_quotes(r.date, src)
        if QQ is None: miss += 1; continue
        c, p = B.price(QQ, e, 1, (None, -9.0, 400), 10), B.price(QQ, e, -1, (None, -9.0, 400), 10)
        if c is None or p is None: miss += 1; continue
        rows.append(dict(date=r.date, sig=bool(r.is_sig), kind=nm, call=c["ret"] - 1.40 / c["prem"], put=p["ret"] - 1.40 / p["prem"], call_usd=c["ret"] * c["prem"] - 1.40, prem=c["prem"]))
T = pd.DataFrame(rows); T["rand"] = (T.call + T.put) / 2; T.to_csv("cd45ny/out/cd45_newyear_option_days.csv", index=False)


def ts(x):
    x = np.asarray(x, float); return x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** 0.5), len(x)


print(f"NEW YEAR 2025-11-03 .. 2026-10-30, SPY options from one minute after the CD45 minute to the 15:55 bid, after $1.40 commission, % of premium (days without quotes: {miss})")
for nm in ("next-day", "same-day"):
    for lab, X in (("signal days", T[(T.kind == nm) & T.sig]), ("other days (10:00)", T[(T.kind == nm) & ~T.sig])):
        a, b, c = ts(X.rand), ts(X.call), ts(X.put)
        print(f"  {nm:8s} {lab:18s} n {a[2]:3d} | random side {a[0]:+6.2f}% (t {a[1]:+.2f}) | call {b[0]:+6.2f}% (t {b[1]:+.2f}; wins {float((X.call > 0).mean()) * 100:.0f}%; ${X.call_usd.mean():+.1f} a contract; without best 3 {np.sort(X.call.values)[:-3].mean():+.2f}%) | put {c[0]:+6.2f}% | premium ${X.prem.mean() * 100:.0f}")
P = pd.read_parquet(sys.argv[2], columns=["d", "m", "open", "close"]); P["d"] = P.d.astype(str); P = P[(P.d >= "2024-01-02") & (P.d <= "2026-10-30")]; out = []
for d, g in P.groupby("d"):
    c = g.set_index("m").close; o = g[g.m == 570].open
    if not len(o) or 954 not in c.index: continue
    o = float(o.iloc[0])
    for e in range(630, 811, 15):                                                              # mark e:00 = close of bar e-1 (start-stamped)
        if (e - 1) in c.index and (e + 0) in c.index and abs(c[e - 1] / o - 1) >= 0.005:
            sd = np.sign(c[e - 1] / o - 1); out.append((d, e, sd, sd * (c[954] / c[e] - 1) * 100)); break   # entry at the close of the minute after the decision, to the 15:54 bar close
C2 = pd.DataFrame(out, columns=["date", "e", "side", "mv"])
print(f"\nADDED ROW (C2): SPY 0.5%+ from the open at the first 15-minute mark 10:30-13:30, with the move, to 15:55; Jan 2024 - Oct 2026; cents at $680 (cost 13.7c next-day / 20.7c same-day)")
for lab, X in (("all", C2), ("2024", C2[C2.date < "2025"]), ("2025", C2[(C2.date >= "2025") & (C2.date < "2026")]), ("2026", C2[C2.date >= "2026"]), ("up moves", C2[C2.side > 0]), ("down moves", C2[C2.side < 0])):
    m, t, n = ts(X.mv); print(f"  {lab:10s} n {n:3d} | {m * 680:+6.1f}c (t {t:+.2f}; right way {float((X.mv > 0).mean()) * 100:.0f}%; swing {X.mv.std(ddof=1) * 680:.0f}c)")
