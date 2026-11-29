"""Round 2 batch A (calendar, VIX, Davey daily) on SPY 2016-2023. PREREG_2026-11-22_round2-batchA-v1.md.
python -I round2_batchA_v1.py <spy_daily.csv> <VIX_History.csv> <us_events.csv> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
S = pd.read_csv(sys.argv[1]); S["date"] = S.date.astype(str).str[:10]; S = S[S.date <= "2023-12-31"].reset_index(drop=True)
dt = pd.to_datetime(S.date)
# dividend back-adjustment: 3rd Friday of Mar/Jun/Sep/Dec (or the trading day before if it is a holiday)
fac = np.ones(len(S))
for y in range(2015, 2024):
    for mth in (3, 6, 9, 12):
        f = pd.Timestamp(y, mth, 1); f = f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
        k = np.searchsorted(dt.values, np.datetime64(f), side="right") - 1          # trading day on / before the 3rd Friday
        if 0 < k < len(S):
            fac[:k] *= (1 - 0.004)
for c in ("open", "high", "low", "close"):
    S[c] = S[c] * fac
o, h, l, c = S.open.values, S.high.values, S.low.values, S.close.values; n = len(S)
yr = S.date.str[:4].values; mon = S.date.str[:7].values
ret = np.r_[np.nan, c[1:] / c[:-1] - 1]
ydrift = pd.Series(ret).groupby(yr).mean().to_dict()
start = int(np.argmax(S.date.values >= "2016-01-01"))
COST = lambda px: 2 * (0.0035 + 0.001) / px
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
GATE = norm.ppf(1 - 0.05 / 8)
lines = ["ROUND 2 BATCH A - CALENDAR, VIX AND DAVEY DAILY RULES ON SPY 2016-2023 (dividend-adjusted; costs; excess over the year's average day)",
         f"Bonferroni gate pooled t >= {GATE:.2f}", ""]


def report(name, T, gated=True, min_years=5, years=None):
    """T: DataFrame with columns yr, ex (excess per trade), raw (net return per trade)."""
    years = years or DES + CON
    T = T[T.yr.isin(years)]
    def st(x):
        x = np.asarray(x, float); return (x.mean(), x.mean() / (x.std(ddof=1) + 1e-12) * np.sqrt(len(x)), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))
    d = st(T.ex[T.yr.isin(DES)]); cc = st(T.ex[T.yr.isin(CON)]); a = st(T.ex)
    py = T.groupby("yr").ex.sum(); pos = int((py > 0).sum())
    rare = d[2] < 20 or cc[2] < 20
    ok = (not rare) and d[0] > 0 and cc[0] > 0 and a[1] >= GATE and pos >= min_years
    v = ("TOO RARE TO JUDGE" if rare else ("PASS" if ok else "FAIL")) if gated else "info"
    lines.append(f"{name}: trades {len(T)} | win {100 * (T.raw > 0).mean():.0f}% | avg net {100 * T.raw.mean():+.2f}% | excess per trade: "
                 f"DESIGN {1e4 * d[0]:+.1f} bp (t {d[1]:+.2f}, n {d[2]}) | CONFIRM {1e4 * cc[0]:+.1f} bp (t {cc[1]:+.2f}, n {cc[2]}) | pooled t {a[1]:+.2f} | "
                 f"years > 0: {pos}/{len(py)} -> {v}")


def trade(i_in, px_in, i_out, px_out, side, days):
    r = side * (px_out / px_in - 1) - COST(px_in)
    return dict(yr=yr[i_in], raw=r, ex=r - side * days * ydrift[yr[min(i_in + 1, n - 1)]])


# ---- H1 turn of the month
last = np.r_[mon[1:] != mon[:-1], True]           # last trading day of its month
T = [trade(k - 1, c[k - 1], k + 3, c[k + 3], 1, 4) for k in np.where(last)[0] if start <= k - 1 and k + 3 < n]
report("H1 turn of the month (close T-1 -> close T+3)", pd.DataFrame(T))

# ---- H2 / H3 OpEx week
ox, oxq = [], []
for y in range(2016, 2024):
    for mth in range(1, 13):
        f = pd.Timestamp(y, mth, 1); f = f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
        e = np.searchsorted(dt.values, np.datetime64(f), side="right") - 1         # expiry trading day
        mon_wk = f - pd.Timedelta(days=4)                                          # Monday of expiry week
        b = np.searchsorted(dt.values, np.datetime64(mon_wk), side="left") - 1     # last trading day before the week
        if b < start or e + 5 >= n:
            continue
        t2 = trade(b, c[b], e, c[e], 1, e - b); t2["q"] = mth in (3, 6, 9, 12); ox.append(t2)
        post = c[e + 5] / c[e] - 1
        diff = (c[e] / c[b] - 1) - post - 2 * COST(c[b])
        oxq.append(dict(yr=yr[b], raw=diff, ex=diff))
OX = pd.DataFrame(ox)
report("H2 OpEx week (close before the week -> close on expiry day)", OX)
report("   [info] H2 non-quarterly months only (no ex-dividend in the window)", OX[~OX.q], gated=False)
report("H3 OpEx week minus the 5 days after", pd.DataFrame(oxq))

# ---- H4 macro days CPI + NFP (not FOMC rate days), 2018-2023
E = pd.read_csv(sys.argv[3]); E = E[(E.unscheduled == 0)]
fomc = set(E[E.event == "FOMC_RATE"].date)
idx = {d: k for k, d in enumerate(S.date)}
T = []
for ev in ("CPI", "NFP"):
    for d in E[E.event == ev].date:
        if d in fomc or d not in idx or d > "2023-12-31":
            continue
        k = idx[d]; tr = trade(k - 1, c[k - 1], k, c[k], 1, 1); tr["ev"] = ev; T.append(tr)
T = pd.DataFrame(T)
report("H4 CPI + NFP days (close before -> close of the day), 2018-23", T, min_years=4, years=[str(y) for y in range(2018, 2024)])
for ev in ("CPI", "NFP"):
    report(f"   [info] H4 {ev} only", T[T.ev == ev], gated=False, years=[str(y) for y in range(2018, 2024)])

# ---- H5 / H6 VIX >= 90th percentile of the previous 504 days
V = pd.read_csv(sys.argv[2]); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vser = V.set_index("d").CLOSE
p90 = vser.shift(1).rolling(504).quantile(0.90)
vx, vq = vser.reindex(S.date).values, p90.reindex(S.date).values
sig = vx >= vq
for H, nm in ((5, "H5"), (20, "H6")):
    T, i = [], start
    while i < n - H:
        if sig[i]:
            T.append(trade(i, c[i], i + H, c[i + H], 1, H)); i += H
        else:
            i += 1
    report(f"{nm} VIX >= 90th percentile of 504 days, hold {H} days", pd.DataFrame(T))


# ---- H7 Davey 48-bar breakout + RSI(30) + cooldowns
def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


r30 = rsi(c, 30); hi48 = pd.Series(c).rolling(48).max().values; lo48 = pd.Series(c).rolling(48).min().values
for H in (20, 5, 10):
    T, i, block = [], start, -1
    while i < n - H - 1:
        side = 1 if (c[i] >= hi48[i] and r30[i] > 50) else (-1 if (c[i] <= lo48[i] and r30[i] < 50) else 0)
        if side and i > block:
            tr = trade(i + 1, o[i + 1], i + 1 + H, o[i + 1 + H], side, H); T.append(tr)
            i = i + 1 + H; block = i + (20 if tr["raw"] > 0 else 5)
        else:
            i += 1
    report(f"{'H7' if H == 20 else '   [info] H7'} Davey 48-bar close breakout + RSI(30) + cooldowns, signal held {H} days", pd.DataFrame(T), gated=(H == 20))

# ---- H8 Davey 2-bar mean reversion, stop and reverse, stop 0.75 x ATR(14)
tr_ = np.maximum(h - l, np.maximum(np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])))
atr = pd.Series(tr_).ewm(alpha=1 / 14, adjust=False).mean().values
two = np.zeros(n, int)
two[2:] = np.where((c[2:] < c[1:-1]) & (c[1:-1] < c[:-2]), 1, np.where((c[2:] > c[1:-1]) & (c[1:-1] > c[:-2]), -1, 0))
for use_stop in (True, False):
    T, pos, ent_i, ent_px, stop = [], 0, 0, 0.0, 0.0
    for i in range(start, n - 1):
        j = i + 1                                     # orders from signal at close i act on day j
        if pos and use_stop:                          # stop check during day j (before any new signal)
            hit = (l[j] <= stop) if pos > 0 else (h[j] >= stop)
            if hit:
                px = min(stop, o[j]) if pos > 0 else max(stop, o[j])
                T.append(trade(ent_i, ent_px, j, px, pos, j - ent_i)); pos = 0
                continue
        if two[i] and two[i] != pos:
            if pos:
                T.append(trade(ent_i, ent_px, j, o[j], pos, j - ent_i))
            pos, ent_i, ent_px = two[i], j, o[j]
            stop = ent_px - pos * 0.75 * atr[i]
            if use_stop and ((l[j] <= stop) if pos > 0 else (h[j] >= stop)):
                T.append(trade(ent_i, ent_px, j, stop, pos, 1)); pos = 0
    report(f"{'H8' if use_stop else '   [info] H8 without stop'} Davey 2-bar close reversal, stop-and-reverse{', stop 0.75 ATR(14)' if use_stop else ''}",
           pd.DataFrame(T), gated=use_stop)

txt = "\n".join(lines); print(txt)
open(os.path.join(sys.argv[4], "round2_batchA_v1_report.txt"), "w", encoding="utf-8").write(txt)
