"""DIAGNOSTIC (descriptive, no model fitted, not a test): what did holding a single at-the-money call or put to the end of the day earn?

Owner, 24 Nov 2026: holding a profitable single call / put to the end of the day is fine when the day's trend continues.
Rows: L5-O v1's decision rows (every 30 minutes 10:00-15:00, 2016-2023). Entry at the ask one minute after the decision, exit at the
bid at the quote stamped 15:55 ("close"), or 60 / 120 minutes later. gross = mid to mid, no costs; net = ask in, bid out, $0.70 a side.
"With the trend" = call if SPY is above the day's open at the decision, put if below. Strength = thirds of |move since the open| at
that decision time (full-sample thirds: a descriptive split, not a tradable rule). Intervals: day-block bootstrap, 2,000 resamples.
Usage: python -I diag_L5O_hold_to_close_v1.py ~/mm
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]
OPTD = f"{MM}/in/opra_0dte"; OUT = f"{MM}/out/L5O"
NS = 392; COMM = 0.007; MINPX = 0.05; LAT = 1; XCLOSE = 15 * 60 + 55 - 570
EXITS = (60, 120, "close")
P = lambda *a: print(*a, flush=True)  # noqa: E731


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float32)
        arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float32)
        out[nm] = arr
    return out


def ok_q(b, a):
    return np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0


rows = pd.read_parquet(f"{OUT}/L5O_oos_v1.parquet", columns=["date", "minute", "spot", "k0"])
pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "open", "high", "low", "close"])
PAN = {d: g.set_index("m") for d, g in pan.groupby("d", sort=True)}
rec = []
for date, g in rows.groupby("date", sort=True):
    st = load_day(date); pd_ = PAN.get(date)
    if st is None or pd_ is None or 570 not in pd_.index:
        continue
    K, B, A = st["K"], st["B"], st["A"]
    o0 = float(pd_.at[570, "open"])
    for minute, k0, spot in zip(g.minute.values.astype(int), g.k0.values.astype(int), g.spot.values.astype(float)):
        sofar = pd_.loc[570:minute]
        hi, lo = float(sofar.high.max()), float(sofar.low.min())
        ret_open = spot / o0 - 1.0
        rp = (spot - lo) / (hi - lo) if hi > lo else np.nan
        e = minute + 1 - 570 + LAT
        j = int(np.searchsorted(K, k0))
        if e >= NS or j >= len(K) or K[j] != k0:
            continue
        for ty, nm in ((0, "call"), (1, "put")):
            b, a = B[ty, j], A[ty, j]
            if not ok_q(b[e], a[e]) or a[e] < MINPX:
                continue
            ae, be = float(a[e]), float(b[e]); me = (ae + be) / 2
            for x in EXITS:
                s = XCLOSE if x == "close" else e + x
                if s <= e or s >= NS or not ok_q(b[s], a[s]):
                    continue
                ax, bx = float(a[s]), float(b[s]); mx = (ax + bx) / 2
                rec.append((date, minute, nm, str(x), ret_open, rp, ae, (mx - me) / ae, ((ae - me) + (mx - bx)) / ae, 2 * COMM / ae, (mx - me) * 100,
                            ((ae - me) + (mx - bx)) * 100 + 2 * COMM * 100, s - e))
E = pd.DataFrame(rec, columns=["date", "minute", "opt", "exit", "ret_open", "rp", "ask", "gross", "spread", "comm", "usd_gross", "usd_cost", "held"])
E["net"] = E.gross - E.spread - E.comm; E["usd_net"] = E.usd_gross - E.usd_cost
E["year"] = E.date.str[:4]
E["dir"] = np.sign(E.ret_open)
E["with"] = ((E.dir > 0) & (E.opt == "call")) | ((E.dir < 0) & (E.opt == "put"))
E["against"] = ((E.dir > 0) & (E.opt == "put")) | ((E.dir < 0) & (E.opt == "call"))
E["absret"] = E.ret_open.abs()
E["strength"] = E.groupby("minute").absret.transform(lambda s: pd.qcut(s, 3, labels=["weak", "middle", "strong"]).astype(str))
E["extreme"] = ((E.dir > 0) & (E.rp >= 0.8)) | ((E.dir < 0) & (E.rp <= 0.2))
UD = np.array(sorted(E.date.unique())); DIX = {d: i for i, d in enumerate(UD)}
BOOT = np.random.default_rng(11).integers(0, len(UD), (2000, len(UD)))


def stat(D, col):
    if len(D) < 30:
        return dict(n=int(len(D)))
    di = D.date.map(DIX).values
    s = np.bincount(di, weights=D[col].values, minlength=len(UD)); c = np.bincount(di, minlength=len(UD)).astype(float)
    num = s[BOOT].sum(1); den = c[BOOT].sum(1); bs = num[den > 0] / den[den > 0]
    by = D.groupby("year")[col].mean()
    return dict(n=int(len(D)), mean=round(float(D[col].mean()), 4), lo=round(float(np.percentile(bs, 2.5)), 4), hi=round(float(np.percentile(bs, 97.5)), 4),
                pos_years=int((by > 0).sum()), years=int(len(by)))


def line(D, label):
    g, nt = stat(D, "gross"), stat(D, "net")
    if "mean" not in g:
        return f"{label:<44} n {g['n']}"
    return (f"{label:<44} n {g['n']:>6} | before costs {g['mean']:+.3f} [{g['lo']:+.3f}, {g['hi']:+.3f}] {g['pos_years']}/{g['years']} yrs | "
            f"after costs {nt['mean']:+.3f} [{nt['lo']:+.3f}, {nt['hi']:+.3f}] {nt['pos_years']}/{nt['years']} yrs | win {float((D.net > 0).mean()):.3f} | "
            f"$ a contract {D.usd_net.mean():+.2f} | mean ask {D.ask.mean():.2f} | held {D.held.mean():.0f} min")


res = {}


def show(title, items):
    P("\n" + title)
    for label, D in items:
        P(line(D, label)); res[f"{title} :: {label}"] = dict(gross=stat(D, "gross"), net=stat(D, "net"))


C = E[E.exit == "close"]
show("A. TAKE EVERY TIME, HOLD TO 15:55 (per $ at risk)", [(f"{o} bought at {h}:00-{h}:59", C[(C.opt == o) & (C.minute // 60 == h)]) for o in ("call", "put") for h in (10, 11, 12, 13, 14)])
M = C[C.minute <= 14 * 60]
show("B. WITH or AGAINST the move since the open, HOLD TO 15:55, decisions 10:00-14:00",
     [(f"{w} the trend, {s} move so far", M[M[w] & (M.strength == s)]) for w in ("with", "against") for s in ("weak", "middle", "strong")])
show("C. WITH the trend, STRONG move so far, HOLD TO 15:55, by decision time",
     [(f"decision {m // 60}:{m % 60:02d}", C[C["with"] & (C.strength == "strong") & (C.minute == m)]) for m in sorted(C.minute.unique())])
S = E[E["with"] & (E.strength == "strong") & (E.minute <= 14 * 60)]
show("D. SAME TRADES (with the trend, strong, decisions 10:00-14:00) BY EXIT", [(f"exit {x}", S[S.exit == x]) for x in ("60", "120", "close")])
show("E. WITH the trend, STRONG and price still in the outer fifth of the day's range, HOLD TO 15:55",
     [("decisions 10:00-14:00, calls and puts", M[M["with"] & (M.strength == "strong") & M.extreme]),
      ("  calls only (up days)", M[M["with"] & (M.strength == "strong") & M.extreme & (M.opt == "call")]),
      ("  puts only (down days)", M[M["with"] & (M.strength == "strong") & M.extreme & (M.opt == "put")]),
      ("strong but NOT in the outer fifth", M[M["with"] & (M.strength == "strong") & ~M.extreme])])
show("F. WITH the trend, STRONG, HOLD TO 15:55, by year (decisions 10:00-14:00)", [(y, M[M["with"] & (M.strength == "strong") & (M.year == y)]) for y in sorted(M.year.unique())])
thr = E.groupby("minute").absret.quantile(2 / 3)
P("\nstrong = |move since the open| above (by decision time, %): " + "; ".join(f"{m // 60}:{m % 60:02d} {v * 100:.2f}" for m, v in thr.items()))
G = M[M["with"] & (M.strength == "strong")]
P(f"with-trend strong to the close: return distribution per $ at risk (net) - median {G.net.median():+.3f}, 10th pct {G.net.quantile(0.1):+.3f}, 90th pct {G.net.quantile(0.9):+.3f}, "
  f"share that lose more than half {float((G.net < -0.5).mean()):.3f}, share that at least double {float((G.net > 1.0).mean()):.3f}")
json.dump(res, open(f"{OUT}/L5O_diag_hold_to_close_v1.json", "w"), indent=1)
P("\nwritten", f"{OUT}/L5O_diag_hold_to_close_v1.json")
