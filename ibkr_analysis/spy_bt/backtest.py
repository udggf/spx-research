"""SPY 0DTE backtest of the owner's findings (PREREG_2026-11-21_spy-owner-findings.md). python -I backtest.py <data_dir>"""
import glob
import os
import sys

import numpy as np
import pandas as pd

D = sys.argv[1]
M0, M1 = 570, 960
COMM = 0.54
EXITS = [5, 15, 30, 60, "EOD", "stop/target"]
ENTRIES = ["E0 random", "E1 opening-range", "E2 20-min breakout", "E3 BB+RSI 1m", "E4 BB+RSI 15m"]
PRIMARY = ("E3 BB+RSI 1m", "15", "owner rules")
HALF = "2026-04-01"


def load(day):
    q = pd.read_csv(os.path.join(D, f"opt_{day}.csv.gz"))
    book = {}
    for r, g in q.groupby("right"):
        ks = np.sort(g["strike"].unique())
        bid = np.full((M1 - M0 + 1, len(ks)), np.nan); ask = bid.copy()
        ki = np.searchsorted(ks, g["strike"].values); mi = g["minute"].values - M0
        bid[mi, ki] = g["bid"].values; ask[mi, ki] = g["ask"].values
        book[r] = (ks, pd.DataFrame(bid).ffill().values, pd.DataFrame(ask).ffill().values)
    u = pd.read_csv(os.path.join(D, f"spy_{day}.csv"), index_col=0)
    mid = ((u["bid"] + u["ask"]) / 2).reindex(range(M0, M1 + 1)).ffill().values
    return book, mid


def bb_rsi(close, n=20, k=2.0, rp=6):
    c = pd.Series(close)
    ma = c.rolling(n, min_periods=n).mean(); sd = c.rolling(n, min_periods=n).std(ddof=0)
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / rp, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / rp, adjust=False).mean()
    rsi = 100 * up / (up + dn)
    return (ma + k * sd).values, (ma - k * sd).values, rsi.values


def reversal_events(close, minutes, upper, lower, rsi):
    """Fires when the condition becomes true; minutes = the minute at which each close is known."""
    ev, prev_p, prev_c = [], False, False
    for i in range(len(close)):
        put = close[i] > upper[i] and rsi[i] > 80
        call = close[i] < lower[i] and rsi[i] < 25
        if 600 <= minutes[i] <= 900:
            if put and not prev_p:
                ev.append((int(minutes[i]), "P"))
            elif call and not prev_c:
                ev.append((int(minutes[i]), "C"))
        prev_p, prev_c = put, call
    return ev


def signals(mid, entry, rng, day=None):
    """List of (minute_signal_known, right) events between 10:00 and 15:00."""
    ev = []
    if entry == "E0 random":
        m = int(rng.integers(600, 901)); ev.append((m, "C" if rng.random() < 0.5 else "P")); return ev
    if entry == "E3 BB+RSI 1m":
        up, lo, r = bb_rsi(mid)
        return reversal_events(mid, np.arange(M0, M1 + 1), up, lo, r)
    if entry == "E4 BB+RSI 15m":
        return E4_EVENTS.get(day, [])
    if entry == "E1 opening-range":
        hi, lo = np.nanmax(mid[0:30]), np.nanmin(mid[0:30])
        for m in range(600, 901):
            a, b = mid[m - M0 - 1], mid[m - M0]
            if a <= hi < b:
                ev.append((m, "C"))
            elif a >= lo > b:
                ev.append((m, "P"))
        return ev
    for m in range(600, 901):                                  # E2: cross of the previous 20-minute high / low
        i = m - M0
        hi, lo = np.nanmax(mid[i - 20:i]), np.nanmin(mid[i - 20:i])
        hi1, lo1 = np.nanmax(mid[i - 21:i - 1]), np.nanmin(mid[i - 21:i - 1])
        if mid[i - 1] <= hi1 and mid[i] > hi:
            ev.append((m, "C"))
        elif mid[i - 1] >= lo1 and mid[i] < lo:
            ev.append((m, "P"))
    return ev


def trade(book, mid, m_sig, right, ex, slip):
    ks, bid, ask = book[right]
    me = m_sig + 2                                            # quote one full minute after the signal minute ends
    if me > 955:
        return None
    spot = mid[m_sig - M0]
    ok = np.isfinite(ask[me - M0]) & (ask[me - M0] > 0)
    if not ok.any():
        return None
    j = np.where(ok)[0][np.argmin(np.abs(ks[ok] - spot))]
    pin = ask[me - M0, j] + slip
    if ex == "EOD":
        mx = 955
    elif ex == "stop/target":
        mx = min(me + 60, 955)
        for m in range(me + 1, mx + 1):
            b = bid[m - M0, j]
            if np.isfinite(b) and (b >= 1.3 * pin or b <= 0.7 * pin):
                mx = m; break
    else:
        mx = min(me + ex, 955)
    b = bid[mx - M0, j]
    pout = max((b if np.isfinite(b) else 0.0) - slip, 0.0)
    return me, mx, (pout - pin) * 100 - 2 * COMM


days = sorted(f[-17:-7] for f in glob.glob(os.path.join(D, "opt_*.csv.gz")))
days = [d for d in days if os.path.exists(os.path.join(D, f"spy_{d}.csv"))]
print(f"{len(days)} days {days[0]} .. {days[-1]}")
# 15-minute closes across days (regular hours): bar closes at minutes 584, 599, ..., 959
E4_EVENTS, cl, mins, dys = {}, [], [], []
for day in days:
    u = pd.read_csv(os.path.join(D, f"spy_{day}.csv"), index_col=0)
    mid_d = ((u["bid"] + u["ask"]) / 2).reindex(range(M0, M1 + 1)).ffill()
    for m in range(584, 960, 15):
        if np.isfinite(mid_d.loc[m]):
            cl.append(mid_d.loc[m]); mins.append(m); dys.append(day)
up15, lo15, r15 = bb_rsi(np.array(cl))
for day in days:
    idx = [i for i, d_ in enumerate(dys) if d_ == day]
    if idx:
        E4_EVENTS[day] = reversal_events(np.array(cl)[idx], np.array(mins)[idx], up15[idx], lo15[idx], r15[idx])
res = []        # (entry, exit, rules, slip, day, pnl)
for day in days:
    book, mid = load(day)
    if "C" not in book or "P" not in book or np.isnan(mid[0:30]).all():
        continue
    for entry in ENTRIES:
        ev = signals(mid, entry, np.random.default_rng(int(day.replace("-", ""))), day)
        for ex in EXITS:
            for rules in ("plain", "owner rules"):
                for slip in (0.0, 0.01):
                    free_at, n, lost = 0, 0, False
                    for m_sig, r in ev:
                        if m_sig + 2 <= free_at:
                            continue
                        if rules == "owner rules" and (n >= 2 or lost):
                            break
                        t = trade(book, mid, m_sig, r, ex, slip)
                        if t is None:
                            continue
                        me, mx, p = t
                        res.append((entry, str(ex), rules, slip, day, p)); free_at = mx; n += 1
                        lost = lost or p < 0
R = pd.DataFrame(res, columns=["entry", "exit", "rules", "slip", "day", "pnl"])
R.to_csv(os.path.join(D, "..", "trades.csv"), index=False)
alld = pd.Index(days)
rng = np.random.default_rng(3)
print(f"\n{'entry':20s} {'exit':12s} {'rules':12s} {'trades':>6s} {'total':>8s} {'/trade':>7s} {'win%':>5s} {'Nov-Mar':>8s} {'Apr-Jul':>8s} "
      f"{'P(>0)':>6s} {'+1c slip':>9s}")
out = []
for (e, x, ru), g in R[R.slip == 0].groupby(["entry", "exit", "rules"], sort=False):
    dd = g.groupby("day").pnl.sum().reindex(alld, fill_value=0.0).values
    bs = np.array([dd[rng.integers(0, len(dd), len(dd))].mean() for _ in range(2000)])
    s1 = R[(R.slip == 0.01) & (R.entry == e) & (R.exit == x) & (R.rules == ru)].pnl.sum()
    h1, h2 = g[g.day < HALF].pnl.sum(), g[g.day >= HALF].pnl.sum()
    out.append((e, x, ru, len(g), g.pnl.sum(), g.pnl.mean(), 100 * (g.pnl > 0).mean(), h1, h2, np.mean(bs > 0), s1))
    print(f"{e:20s} {x:12s} {ru:12s} {len(g):6d} {g.pnl.sum():8,.0f} {g.pnl.mean():7.1f} {100 * (g.pnl > 0).mean():5.0f} {h1:8,.0f} {h2:8,.0f} "
          f"{np.mean(bs > 0):6.2f} {s1:9,.0f}")
p = [o for o in out if (o[0], o[1], o[2]) == PRIMARY][0]
ok = p[7] > 0 and p[8] > 0 and p[9] >= 0.90 and p[10] > 0
print(f"\nPRIMARY ({PRIMARY[0]} + {PRIMARY[1]}-min exit + {PRIMARY[2]}): {'PASS' if ok else 'FAIL'} | total {p[4]:,.0f} on {p[3]} trades | "
      f"Nov-Mar {p[7]:,.0f} | Apr-Jul {p[8]:,.0f} | P(mean>0) {p[9]:.2f} | with 1c slippage {p[10]:,.0f}")
