"""PREREG_2026-11-21_strategy-search.md. python -I strategy_search.py <spy 1m parquet>"""
import itertools
import math
import os
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
M0, NM = 570, 390
STRESS = 2.0
DESIGN_END, VALID_START = "2023-12-29", "2024-01-02"
t0 = time.time()

cols = ["d", "m", "gex_prev", "vix_prev", "open", "high", "low", "close", "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m",
        "a4_0d_call_60m", "a5_0d_put_60m"]
A = pd.read_parquet(PARQ, columns=cols); A["d"] = A["d"].astype(str)
DAYS = np.array(sorted(A.d.unique())); D = len(DAYS); di = {d: i for i, d in enumerate(DAYS)}
ri, mi = A.d.map(di).values, (A.m.values - M0)
G = {}
GEX = A.groupby("d").gex_prev.first().reindex(None).values if False else None
for c in cols[4:]:
    g = np.full((D, NM), np.nan); g[ri, mi] = A[c].values; G[c] = g
for c in ("open", "high", "low", "close"):
    G[c] = pd.DataFrame(G[c].T).ffill().bfill().values.T          # fill gaps inside each day
LAB = {(5, "C"): G["a0_0d_call_5m"], (5, "P"): G["a1_0d_put_5m"], (20, "C"): G["a2_0d_call_20m"], (20, "P"): G["a3_0d_put_20m"],
       (60, "C"): G["a4_0d_call_60m"], (60, "P"): G["a5_0d_put_60m"]}
GEX = A.groupby("d").gex_prev.first().loc[DAYS].values; VIX = A.groupby("d").vix_prev.first().loc[DAYS].values
OPEN0 = G["open"][:, 0]
print(f"loaded {D} days in {time.time() - t0:.0f}s", flush=True)


def bars(ends):
    """Continuous bar series across days for bar-end minutes `ends` (offsets 0..389)."""
    starts = [0] + [e + 1 for e in ends[:-1]]
    H = np.stack([G["high"][:, s:e + 1].max(axis=1) for s, e in zip(starts, ends)], axis=1)
    L = np.stack([G["low"][:, s:e + 1].min(axis=1) for s, e in zip(starts, ends)], axis=1)
    C = G["close"][:, ends]
    return H.ravel(), L.ravel(), C.ravel(), np.tile(np.array(ends), D), np.repeat(np.arange(D), len(ends))


def rsi(c, p):
    s = pd.Series(c); d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * up / (up + dn)).values


def new0_mid(h, l, c):
    hh = pd.Series(h).rolling(21, min_periods=21).max().values; ll = pd.Series(l).rolling(21, min_periods=21).min().values
    rng = hh - ll; rsv = np.where(rng > 0, (c - ll) / np.where(rng > 0, rng, 1) * 100, 50.0)
    return pd.Series(rsv).ewm(alpha=1 / 5, adjust=False).mean().values


# hourly bars (09:30-based) for confirmation, mapped to each signal bar via the last COMPLETED hourly bar
HE = [59, 119, 179, 239, 299, 359, 389]
hH, hL, hC, hEnd, hDay = bars(HE)
HRSI = {p: rsi(hC, p) for p in (6, 14)}
hkey = hDay * 1000 + hEnd

TF = {tf: bars(list(range(tf - 1, NM, tf))) for tf in (5, 15, 30)}
PRE = {}
for tf, (H, L, C, END, DAY) in TF.items():
    key = DAY * 1000 + END
    hpos = np.searchsorted(hkey, key, side="right") - 1
    PRE[tf] = dict(C=C, END=END, DAY=DAY, mid=new0_mid(H, L, C), hpos=hpos,
                   rsi={p: rsi(C, p) for p in (6, 14)},
                   bb={(n, k): (pd.Series(C).rolling(n, min_periods=n).mean().values,
                                pd.Series(C).rolling(n, min_periods=n).std(ddof=0).values) for n in (14, 20, 30) for k in (1.5, 2.0, 2.5)})
print(f"indicators ready {time.time() - t0:.0f}s", flush=True)


def cond(H, L, C):
    ma = pd.Series(C).rolling(20, min_periods=20).mean().values; sd = pd.Series(C).rolling(20, min_periods=20).std(ddof=0).values
    r = rsi(C, 6); m = new0_mid(H, L, C)
    return (C > ma + 2 * sd) & (r > 80) & (m > 80), (C < ma - 2 * sd) & (r < 25) & (m < 20), ma, sd

def tf_series(ends):
    H, L, C, END, DAY = bars(ends)
    top, bot, ma, sd = cond(H, L, C)
    return dict(C=C, END=END, DAY=DAY, top=top, bot=bot, ma=ma, sd=sd, key=DAY * 1000 + END)

S15 = tf_series(list(range(14, NM, 15)))
S60 = tf_series([59, 119, 179, 239, 299, 359, 389])
S240 = tf_series([239, 389])
S5 = tf_series(list(range(4, NM, 5)))

def recent(Shi, key, which):
    """condition true on the last or previous completed higher-timeframe bar at time key"""
    pos = np.searchsorted(Shi["key"], key, side="right") - 1
    arr = Shi[which]
    a = np.where(pos >= 0, arr[np.clip(pos, 0, None)], False)
    b = np.where(pos >= 1, arr[np.clip(pos - 1, 0, None)], False)
    return a | b

top15 = S15["top"] & ~np.r_[False, S15["top"][:-1]]; bot15 = S15["bot"] & ~np.r_[False, S15["bot"][:-1]]
ok15 = (S15["END"] >= 30) & (S15["END"] <= 330)
h_top, h_bot = recent(S60, S15["key"], "top"), recent(S60, S15["key"], "bot")
f_top, f_bot = recent(S240, S15["key"], "top"), recent(S240, S15["key"], "bot")
# 5-minute re-entry bars
re_put = np.r_[False, S5["C"][:-1] > (S5["ma"] + 2 * S5["sd"])[:-1]] & (S5["C"] <= S5["ma"] + 2 * S5["sd"])
re_call = np.r_[False, S5["C"][:-1] < (S5["ma"] - 2 * S5["sd"])[:-1]] & (S5["C"] >= S5["ma"] - 2 * S5["sd"])

def entries(version):
    need4 = version in ("V2", "V4"); trig5 = version in ("V3", "V4")
    put = top15 & ok15 & h_top & (f_top if need4 else True)
    call = bot15 & ok15 & h_bot & (f_bot if need4 else True)
    ev = []
    for i in np.where(put | call)[0]:
        day, m, right = S15["DAY"][i], S15["END"][i], ("P" if put[i] else "C")
        if trig5:
            k0 = np.searchsorted(S5["key"], day * 1000 + m, side="right")
            hit = None
            for k in range(k0, min(k0 + 6, len(S5["C"]))):
                if S5["DAY"][k] != day or S5["END"][k] > m + 30:
                    break
                if (re_put[k] if right == "P" else re_call[k]):
                    hit = S5["END"][k]; break
            if hit is None or hit > 330:
                continue
            m = hit
        ev.append((day, m, right))
    return ev

def trade(ev, hold):
    out = []; last, cnt, lost, free = -1, 0, False, -1
    for day, m, right in ev:
        if day != last:
            last, cnt, lost, free = day, 0, False, -1
        if cnt >= 2 or lost or m <= free:
            continue
        v = LAB[(hold, right)][day, m]
        if not np.isfinite(v):
            continue
        p = v / 10.0 - STRESS; out.append((day, m, right, p)); cnt += 1; free = m + hold + 1; lost = p < 0
    return pd.DataFrame(out, columns=["day", "m", "right", "pnl"])

H1 = DAYS <= "2023-12-29"
print("MULTI-TIMEFRAME CONFLUENCE, SPY 0 DTE, 2022-01-03 .. 2025-10-31, per contract after the $2 spread charge")
print(f"  raw 15-min reversal signals 10:00-15:00: {int(((top15 | bot15) & ok15).sum())}")
for hold in (60, 20):
    for v in ("V1", "V2", "V3", "V4"):
        T = trade(entries(v), hold)
        if T.empty:
            print(f"  {v} hold {hold}: no trades"); continue
        daily = np.zeros(D); np.add.at(daily, T.day.values, T.pnl.values)
        t_all = daily.mean() / (daily.std(ddof=1) + 1e-12) * math.sqrt(D)
        a = T[H1[T.day.values]]; b = T[~H1[T.day.values]]
        hit = 100 * (T.pnl > 0).mean()
        ok = len(T) >= 30 and len(a) and len(b) and a.pnl.mean() > 0 and b.pnl.mean() > 0 and t_all >= 2.5
        tag = ("PASS" if ok else "FAIL") if hold == 60 else "(beside)"
        print(f"  {v} hold {hold}: trades {len(T):4d} (puts {int((T.right == 'P').sum())}, calls {int((T.right == 'C').sum())}) | per trade ${T.pnl.mean():6.2f} | "
              f"win {hit:3.0f}% | 2022-23 ${a.pnl.mean() if len(a) else float('nan'):6.2f} ({len(a)}) | 2024-25 ${b.pnl.mean() if len(b) else float('nan'):6.2f} ({len(b)}) | "
              f"total ${T.pnl.sum():7,.0f} | t {t_all:+.2f} {tag}")
