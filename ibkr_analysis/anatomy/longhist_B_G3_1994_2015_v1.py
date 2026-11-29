"""Long-history check of Playbook B (dip-buy in an uptrend) and G3 (overnight in an uptrend), 1994-2015
(PREREG_2026-11-24_long-history-1994-2015_v1.md). Runs on train2.

python -I longhist_B_G3_1994_2015_v1.py download <mm dir>     one Yahoo request, SPY daily + dividends 1993-01-29 .. 2014-12-31
python -I longhist_B_G3_1994_2015_v1.py run <mm dir> <playbook_F_below200_v1.py> <B blotter 2016-23 csv>
"""
import json
import os
import sys
import types
import urllib.request
import zoneinfo

import numpy as np
import pandas as pd

MODE, MM = sys.argv[1], sys.argv[2]
IN = f"{MM}/in/long_hist"; OUT = f"{MM}/out/longhist"
P = lambda *a: print(*a, flush=True)  # noqa: E731
NY = zoneinfo.ZoneInfo("America/New_York")

if MODE == "download":
    os.makedirs(IN, exist_ok=True)
    p1 = int(pd.Timestamp("1993-01-29", tz="UTC").timestamp()); p2 = int(pd.Timestamp("2015-01-01", tz="UTC").timestamp())
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1={p1}&period2={p2}&interval=1d&events=div"
    raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (research script)"}), timeout=90).read()
    j = json.loads(raw); r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"date": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d"), "open": q["open"],
                      "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"]}).dropna().drop_duplicates("date", keep="last")
    d = d[d.date <= "2014-12-31"]
    dv = pd.DataFrame([(pd.Timestamp(int(v["date"]), unit="s", tz="UTC").tz_convert(NY).strftime("%Y-%m-%d"), float(v["amount"]))
                       for v in (r.get("events", {}) or {}).get("dividends", {}).values()], columns=["ex_date", "amount"]).sort_values("ex_date")
    dv = dv[dv.ex_date <= "2014-12-31"]
    d.to_csv(f"{IN}/spy_daily_1993_2014_yahoo.csv", index=False); dv.to_csv(f"{IN}/spy_dividends_1993_2014_yahoo.csv", index=False)
    P(f"downloaded {len(raw):,} bytes; {len(d)} daily rows {d.date.min()} .. {d.date.max()}; {len(dv)} dividends {dv.ex_date.min()} .. {dv.ex_date.max()}")
    sys.exit(0)

FSRC, BB = sys.argv[3], sys.argv[4]
os.makedirs(OUT, exist_ok=True)
src = open(FSRC, encoding="utf-8").read().splitlines()
cut = next(i for i, ln in enumerate(src) if ln.startswith("class World"))
F = types.ModuleType("playbook_F_defs")
argv0 = sys.argv; sys.argv = ["x"] + ["-"] * 8 + [OUT]
exec(compile("\n".join(src[:cut]), "playbook_F_below200_v1.py", "exec"), F.__dict__)       # constants, shift, rsi
sim_start = next(i for i, ln in enumerate(src) if ln.startswith("def simulate")); sim_end = next(i for i, ln in enumerate(src) if ln.startswith("W = World(CUT)"))
exec(compile("\n".join(src[sim_start:sim_end]), "playbook_F_below200_v1.py", "exec"), F.__dict__)  # simulate, unchanged
sys.argv = argv0
COMM = F.COMM

# ---------------- stitched data
a = pd.read_csv(f"{IN}/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(f"{MM}/in/spy_daily_to2023.csv")
a["date"] = a.date.astype(str).str[:10]; b["date"] = b.date.astype(str).str[:10]
S = pd.concat([a[a.date <= "2014-12-31"], b[b.date >= "2015-01-01"]], ignore_index=True)[["date", "open", "high", "low", "close", "volume"]].reset_index(drop=True)
dv = pd.concat([pd.read_csv(f"{IN}/spy_dividends_1993_2014_yahoo.csv")[["ex_date", "amount"]], pd.read_csv(f"{MM}/in/spy_dividends_to2023.csv")[["ex_date", "amount"]]],
               ignore_index=True).drop_duplicates("ex_date").sort_values("ex_date")


class World:
    """The same arithmetic as playbook_F_below200_v1.World, on the stitched series from 1993."""
    def __init__(self):
        self.dates = S.date.values; n = self.n = len(S); self.yr = S.date.str[:4].values
        self.o, self.h, self.l, self.c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
        self.Dv = np.zeros(n)
        for e, am in zip(dv.ex_date, dv.amount):
            k = int(np.searchsorted(self.dates, e))
            if k < n:
                self.Dv[k] += am
        tr = np.empty(n); tr[0] = self.c[0]
        for k in range(1, n):
            tr[k] = tr[k - 1] * (self.c[k] + self.Dv[k]) / self.c[k - 1]
        self.fac = tr / self.c
        self.ao, self.ah, self.al, self.ac = (x * self.fac for x in (self.o, self.h, self.l, self.c))
        self.r2 = F.rsi(self.ac, 2); self.cum = self.r2 + F.shift(self.r2, 1)
        self.sma5 = pd.Series(self.ac).rolling(5).mean().values; self.sma200 = pd.Series(self.ac).rolling(200).mean().values
        self.ix = {d: i for i, d in enumerate(self.dates)}

    def span(self, lo, hi):
        return int(np.argmax(self.dates >= lo)), int(np.where(self.dates <= hi)[0][-1])


W = World()
up = np.isfinite(W.sma200) & (W.ac > W.sma200); mB = (W.cum < 35) & up
pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "open"]); pan["d"] = pan.d.astype(str)
O930 = pan[pan.m == 570].set_index("d").open.to_dict(); del pan


def g3(t0, t1, comm=COMM, minute_open=False):
    T = []
    for t in range(t0, t1):
        if not up[t]:
            continue
        d1 = W.dates[t + 1]; o = float(O930.get(d1, W.o[t + 1])) if minute_open else float(W.o[t + 1])
        T.append(dict(entry_date=W.dates[t], exit_date=d1, entry_px=W.c[t], exit_px=o, raw_ret=(o + W.Dv[t + 1] - W.c[t] - comm) / W.c[t], yr=W.yr[t]))
    return pd.DataFrame(T)


def b_trades(t0, t1, comm=COMM):
    d = pd.DataFrame(F.simulate(W, mB, 1, t0, t1)); d = d[d.exit_reason != "end of data"].copy()
    if comm != COMM:
        d["raw_ret"] = d.raw_ret - (comm - COMM) / d.entry_px
    return d


def stats(d, cond=True):
    if not len(d):
        return dict(trades=0)
    r = d.raw_ret.values.astype(float); rs = np.random.default_rng(5)
    boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)])
    lo = float(np.percentile(boot, 5)); ex2 = np.sort(r)[:-2] if len(r) > 2 else np.array([])
    by = d.groupby("yr").raw_ret.agg(["count", "sum"]); big = by[by["count"] >= 5]
    out = dict(trades=int(len(r)), winners_pct=round(float((r > 0).mean() * 100), 1), mean_pct=round(float(r.mean() * 100), 3), bound_pct=round(lo * 100, 3),
               mean_without_2_best_pct=round(float(ex2.mean() * 100), 3) if len(ex2) else None, worst_pct=round(float(r.min() * 100), 2), best_pct=round(float(r.max() * 100), 2),
               compounded_pct=round(float((np.prod(1 + r) - 1) * 100), 1), years=int(len(big)), years_positive=int((big["sum"] > 0).sum()))
    if cond:
        c = [len(r) >= 30, r.mean() > 0 and lo > 0, len(ex2) > 0 and ex2.mean() > 0, len(big) > 0 and (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
        out["holds"] = bool(all(c)); out["conditions"] = [bool(x) for x in c]
    return out


# ---------------- check 1: reproduce 2016-23 exactly
t0, t1 = W.span("2016-01-01", "2023-12-31")
mine = b_trades(t0, t1); off = pd.read_csv(BB); off = off[off.config.str.startswith("BASE")]
same = (len(mine) == len(off)) and (mine.entry_date.values == off.entry_date.values).all() and (mine.exit_date.values == off.exit_date.values).all() \
    and float(np.abs(mine.raw_ret.values - off.raw_ret.values).max()) < 1e-9
g = g3(t0, t1, minute_open=True); gm = float(g.raw_ret.mean() * 100); gc = float((np.prod(1 + g.raw_ret.values) - 1) * 100)
P(f"CHECK 1  B 2016-23: {len(mine)} trades vs official {len(off)}; identical dates and returns: {same}")
P(f"CHECK 1  G3 2016-23: {len(g)} nights, mean {gm:+.3f}%, compounded {gc:+.1f}%  (expected 1,616, +0.038%, +82.0%)")
if not (same and len(g) == 1616 and abs(gm - 0.038) < 0.0006 and abs(gc - 82.0) < 0.06):
    P("ENGINE DOES NOT REPRODUCE 2016-23: STOP"); sys.exit(1)

# ---------------- check 2: data sanity 1993-2014
A = S[S.date <= "2014-12-31"].copy(); A["pc"] = A.close.shift(1); A["y"] = A.date.str[:4]
san = A.groupby("y").apply(lambda x: pd.Series(dict(rows=len(x), open_outside_range=int(((x.open > x.high + 1e-6) | (x.open < x.low - 1e-6)).sum()),
                                                    open_equals_prev_close=int((np.abs(x.open - x.pc) < 1e-6).sum()), zero_volume=int((x.volume <= 0).sum()))))
P("\nCHECK 2  data sanity by year (Yahoo 1993-2014):"); P(san.T.to_string())
k = int(np.argmax(S.date.values >= "2015-01-01")); P(f"seam: {S.date[k - 1]} close {S.close[k - 1]:.2f} -> {S.date[k]} open {S.open[k]:.2f} close {S.close[k]:.2f}")
P(f"dividends 1993-2014: {int((dv.ex_date <= '2014-12-31').sum())} payments, sum ${float(dv[dv.ex_date <= '2014-12-31'].amount.sum()):.2f}")

# ---------------- results
LO, HI = "1994-01-01", "2015-12-31"
ERAS = (("1994-99", "1994-01-01", "1999-12-31"), ("2000-02", "2000-01-01", "2002-12-31"), ("2003-07", "2003-01-01", "2007-12-31"), ("2008-09", "2008-01-01", "2009-12-31"),
        ("2010-15", "2010-01-01", "2015-12-31"))
RES = {}
t0, t1 = W.span(LO, HI)
for nm, fn in (("B dip-buy in an uptrend", b_trades), ("G3 overnight in an uptrend", g3)):
    for comm in (COMM, 0.05):
        d = fn(t0, t1, comm); key = f"{nm} | ${comm:.3f} a share"
        R = dict(all_1994_2015=stats(d), authors_sample_1994_2007=stats(d[d.entry_date <= "2007-12-31"]), after_publication_2008_2015=stats(d[d.entry_date >= "2008-01-01"]),
                 eras={e: stats(d[(d.entry_date >= lo) & (d.entry_date <= hi)], cond=False) for e, lo, hi in ERAS},
                 by_year={y: f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in d.groupby("yr").raw_ret.agg(["count", "sum"]).iterrows()})
        RES[key] = R
        P(f"\n=== {key}")
        for kk in ("all_1994_2015", "authors_sample_1994_2007", "after_publication_2008_2015"):
            s = R[kk]; P(f"  {kk:28s} trades {s['trades']:5d} | winners {s['winners_pct']}% | mean {s['mean_pct']:+.3f}% | bound {s['bound_pct']:+.3f}% | without 2 best {s['mean_without_2_best_pct']:+.3f}% | "
                         f"years + {s['years_positive']}/{s['years']} | worst {s['worst_pct']:+.2f}% | compounded {s['compounded_pct']:+.1f}% | HOLDS: {s['holds']} {s['conditions']}")
        for e, s in R["eras"].items():
            if s["trades"]:
                P(f"    {e}: trades {s['trades']:5d} | winners {s['winners_pct']}% | mean {s['mean_pct']:+.3f}% | worst {s['worst_pct']:+.2f}% | compounded {s['compounded_pct']:+.1f}%")
        P(f"    by year {R['by_year']}")
        if comm == COMM:
            d.to_csv(f"{OUT}/longhist_{nm.split()[0]}_trades_v1.csv", index=False)

# ---------------- sizing arithmetic (descriptive)
DT = pd.to_datetime(pd.Series(W.dates))
holdB = np.zeros(W.n, bool)
for b_ in F.simulate(W, mB, 1, t0, t1):
    holdB[W.ix[b_["entry_date"]]:W.ix[b_["exit_date"]]] = True
one = np.ones(W.n); u = up.astype(float); hb = holdB.astype(float); both = (up | holdB).astype(float)
VAR = (("SPY held all the time (base)", one, one), ("Both rules, 1 x", both, hb), ("Both rules, 2 x", 2 * both, 2 * hb),
       ("SPY + dip-buy on top", one + hb, one + hb), ("SPY + dip-buy on top, HALF", one + 0.5 * hb, one + 0.5 * hb),
       ("SPY + overnight on top", one + u, one), ("SPY + overnight on top, HALF", one + 0.5 * u, one),
       ("SPY + both on top", one + both, one + hb), ("SPY + both on top, HALF", one + 0.5 * both, one + 0.5 * hb))
WIN = (("2000-02", "2000-01-01", "2002-12-31"), ("2007-09", "2007-01-01", "2009-12-31"))
SZ = {}
for rate in (0.0, 0.06):
    P(f"\n=== SIZING 1994-2015 | borrowing at {rate * 100:.0f}% a year")
    for name, night, day in VAR:
        eq, peak, dd, state = 1.0, 1.0, 0.0, 0.0
        yearly = {}; wdd = {w[0]: [None, 0.0] for w in WIN}
        for t in range(t0, t1):
            o1 = float(W.o[t + 1]); c0, c1, dvv = W.c[t], W.c[t + 1], W.Dv[t + 1]; cal = (DT[t + 1] - DT[t]).days; d1 = W.dates[t + 1]
            for e, r, px, is_night in ((float(night[t]), (o1 + dvv - c0) / c0, c0, True), (float(day[t]), (c1 - o1) / o1, o1, False)):
                y0 = eq
                if e != state:
                    eq *= 1 - 0.0045 / px * abs(e - state); state = e
                eq *= 1 + e * r - (max(e - 1.0, 0.0) * rate * cal / 365.0 if is_night else 0.0)
                peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
                yearly[W.yr[t + 1]] = yearly.get(W.yr[t + 1], 1.0) * eq / y0
                for wn, wl, wh in WIN:
                    if wl <= d1 <= wh:
                        pk = wdd[wn][0]; pk = eq if pk is None else max(pk, eq); wdd[wn][0] = pk; wdd[wn][1] = max(wdd[wn][1], 1 - eq / pk)
        yrs = (pd.Timestamp(W.dates[t1]) - pd.Timestamp(W.dates[t0])).days / 365.25
        s = dict(total_pct=round((eq - 1) * 100, 1), per_year_pct=round((eq ** (1 / yrs) - 1) * 100, 2), end_10k=round(10000 * eq), largest_drop_pct=round(dd * 100, 1),
                 worst_year_pct=round(min(yearly.values()) * 100 - 100, 1), drop_2000_02_pct=round(wdd["2000-02"][1] * 100, 1), drop_2007_09_pct=round(wdd["2007-09"][1] * 100, 1),
                 by_year={y: round(float(v - 1) * 100, 1) for y, v in yearly.items()})
        SZ[f"{name} | {rate * 100:.0f}%"] = s
        P(f"  {name:30s} {s['per_year_pct']:+6.2f}% a year | $10,000 -> ${s['end_10k']:>9,} | largest drop {s['largest_drop_pct']:4.1f}% | worst year {s['worst_year_pct']:+6.1f}% | "
          f"drop in 2000-02 {s['drop_2000_02_pct']:4.1f}% | in 2007-09 {s['drop_2007_09_pct']:4.1f}%")
        if rate > 0:
            P(f"      by year {s['by_year']}")
json.dump(dict(rules=RES, sizing=SZ), open(f"{OUT}/longhist_result_v1.json", "w"), indent=1)
P("\ndone")
