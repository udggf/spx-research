"""Connors & Alvarez fixed rules on SPY daily 2016-2023. PREREG_2026-11-22_connors-alvarez-v1.md.
python -I connors_test_v1.py <spy_daily.csv> <VIX_History.csv> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
S = pd.read_csv(sys.argv[1]); S["date"] = S.date.astype(str).str[:10]; S = S.set_index("date")
V = pd.read_csv(sys.argv[2]); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); V = V.set_index("date")
S = S[S.index <= "2023-12-31"]; D = S.join(V[["OPEN", "CLOSE"]].rename(columns={"OPEN": "vo", "CLOSE": "vc"}), how="left")
c = D.close.values; n = len(c); yr = np.array([d[:4] for d in D.index]); mo_day = pd.to_datetime(D.index).day.values


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


sma = lambda x, k: pd.Series(x).rolling(k).mean().values
r2, s200, s5, s10 = rsi(c, 2), sma(c, 200), sma(c, 5), sma(c, 10)
low7, high7 = pd.Series(c).rolling(7).min().values, pd.Series(c).rolling(7).max().values
low10 = pd.Series(c).rolling(10).min().values
vc, vo = D.vc.values, D.vo.values; vs10 = sma(vc, 10); vr2 = rsi(vc, 2)
stretch = vc >= 1.05 * vs10; st3 = pd.Series(stretch.astype(int)).rolling(3).sum().values == 3
down = c < np.r_[np.nan, c[:-1]]; up = c > np.r_[np.nan, c[:-1]]
up4 = pd.Series(up.astype(int)).rolling(4).sum().values == 4
first23 = np.zeros(n, bool)
for i in range(1, n):
    first23[i] = mo_day[i] >= 23 and (mo_day[i - 1] < 23 or D.index[i][:7] != D.index[i - 1][:7])
above = c > s200
RULES = {
    "R1 RSI2<5, exit >SMA5": (above & (r2 < 5), 1, lambda i, j: c[j] > s5[j]),
    "R2 cumulative RSI2(2d)<35, exit RSI2>65": (above & (r2 + np.r_[np.nan, r2[:-1]] < 35), 1, lambda i, j: r2[j] > 65),
    "R3 Double 7's": (above & (c <= low7), 1, lambda i, j: c[j] >= high7[j]),
    "R4 VIX stretch 3 days, exit RSI2>65": (above & st3, 1, lambda i, j: r2[j] > 65),
    "R5 VIX RSI, exit RSI2>65": (above & (vr2 > 90) & (vo > np.r_[np.nan, vc[:-1]]) & (r2 < 30), 1, lambda i, j: r2[j] > 65),
    "R6 10-day low >SMA200, hold 5": (above & (c <= low10), 1, lambda i, j: j - i >= 5),
    "R7 end of month + down close, hold 5": (first23 & down, 1, lambda i, j: j - i >= 5),
    "R8 SHORT <SMA200 after 4 up closes, cover <SMA5": ((c < s200) & up4, -1, lambda i, j: c[j] < s5[j]),
    "R9 10-day low, exit >SMA10": (c <= low10, 1, lambda i, j: c[j] > s10[j]),
}
drift = pd.Series(np.r_[np.nan, c[1:] / c[:-1] - 1], index=D.index)
ydrift = drift.groupby(yr).mean().to_dict()
lines = ["CONNORS & ALVAREZ FIXED RULES ON SPY DAILY 2016-2023 (entry / exit at the close; SPY-share costs; no stops)", ""]
start = np.where(D.index >= "2016-01-01")[0][0]
o = D.open.values


def run(sig, d, ex, at_open):
    """at_open=False: book (buy / sell at the signal close). True: buy / sell at the NEXT open."""
    trades, daily = [], np.zeros(n); inm = np.zeros(n, bool); i = start
    while i < n - 2:
        if sig[i]:
            j = i + 1
            while j < n - 2 and not ex(i, j):
                j += 1
            pin, pout = (o[i + 1], o[j + 1]) if at_open else (c[i], c[j])
            cost = 2 * (0.0035 + 0.001) / pin
            trades.append((i, j, d * (pout / pin - 1) - cost))
            # daily series: close-to-close days inside the trade (open legs at the ends when at_open)
            if at_open:
                daily[i + 1] += d * (c[i + 1] / o[i + 1] - 1)
                for k in range(i + 2, j + 1):
                    daily[k] += d * (c[k] / c[k - 1] - 1)
                daily[j + 1] += d * (o[j + 1] / c[j] - 1) - cost; inm[i + 1:j + 2] = True
            else:
                for k in range(i + 1, j + 1):
                    daily[k] += d * (c[k] / c[k - 1] - 1)
                daily[j] -= cost; inm[i + 1:j + 1] = True
            i = j + 1 if not at_open else j + 1
        else:
            i += 1
    T = pd.DataFrame(trades, columns=["i", "j", "ret"]); T["yr"] = yr[T.i]; T["days"] = T.j - T.i
    T["exc_trade"] = T.ret / T.days.clip(lower=1) - d * T.yr.map(ydrift)
    ex_day = np.where(inm, daily - d * np.array([ydrift[y] for y in yr]), np.nan)
    return T, ex_day, inm


def st(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) + 1e-12) * np.sqrt(len(x))) if len(x) > 2 else (np.nan, np.nan)


gate = norm.ppf(1 - 0.05 / 9); mD, mC = (yr >= "2016") & (yr <= "2019"), (yr >= "2020")
for name, (sig, d, ex) in RULES.items():
    T, xd, inm = run(sig, d, ex, False)
    eD, tD = st(xd[mD]); eC, tC = st(xd[mC]); eA, tA = st(xd[mD | mC])
    py = {y: np.nansum(xd[yr == y]) for y in sorted(set(yr[start:]))}
    w, l = T.ret[T.ret > 0], T.ret[T.ret < 0]; eq = np.cumsum(T.ret.values)
    ok = eD > 0 and eC > 0 and tA >= gate and sum(v > 0 for v in py.values()) >= 5
    T2, xd2, _ = run(sig, d, ex, True); e2, t2 = st(xd2[mD | mC])
    lines.append(f"{name}")
    lines.append(f"   trades {len(T)} (avg {T.days.mean():.1f} days; in market {100 * inm[start:].mean():.0f}% of days) | win {100 * (T.ret > 0).mean():.0f}% | avg {100 * T.ret.mean():+.2f}% per trade | "
                 f"PF {w.sum() / -l.sum() if len(l) else float('nan'):.2f} | total {100 * T.ret.sum():+.1f}% | worst drawdown {100 * (eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min():+.1f}%")
    lines.append(f"   DAILY excess over SPY's average day (gate): 2016-19 {1e4 * eD:+.1f} bp (t {tD:+.2f}) | 2020-23 {1e4 * eC:+.1f} bp (t {tC:+.2f}) | pooled t {tA:+.2f} (need {gate:.2f}) | "
                 f"years with excess > 0: {sum(v > 0 for v in py.values())}/8 -> {'PASS' if ok else 'FAIL'}")
    lines.append(f"   [info] per-trade-averaged excess {1e4 * T.exc_trade.mean():+.1f} bp/day | next-open execution: {len(T2)} trades, total {100 * T2.ret.sum():+.1f}%, daily excess {1e4 * e2:+.1f} bp (t {t2:+.2f})")
txt = "\n".join(lines); print(txt)
open(os.path.join(sys.argv[3], "connors_test_v1_report.txt"), "w", encoding="utf-8").write(txt)
