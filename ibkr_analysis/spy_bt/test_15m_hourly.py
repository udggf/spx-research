"""PREREG_2026-11-21_15m-hourly-confirm.md. python -I test_15m_hourly.py <spy_all_1m parquet> <spy_bt data dir>"""
import glob
import os
import sys

import numpy as np
import pandas as pd

PARQ, DB = sys.argv[1], sys.argv[2]
M0, M1 = 570, 959


def bb_rsi(close, n=20, k=2.0, rp=6):
    c = pd.Series(close)
    ma = c.rolling(n, min_periods=n).mean(); sd = c.rolling(n, min_periods=n).std(ddof=0)
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / rp, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / rp, adjust=False).mean()
    return (ma + k * sd).values, (ma - k * sd).values, (100 * up / (up + dn)).values


def events(day_close):
    """day_close: dict day -> minute-close array (index 0 = 09:30). Returns {variant: {day: [(minute, right)]}}."""
    days = sorted(day_close)
    rows15, rows60 = [], []
    for d in days:
        a = day_close[d]
        for m in range(584, 960, 15):
            if np.isfinite(a[m - M0]):
                rows15.append((d, m, a[m - M0]))
        for m in (629, 689, 749, 809, 869, 929, 959):
            if np.isfinite(a[m - M0]):
                rows60.append((d, m, a[m - M0]))
    f = pd.DataFrame(rows15, columns=["d", "m", "c"]); h = pd.DataFrame(rows60, columns=["d", "m", "c"])
    f["up"], f["lo"], f["rsi"] = bb_rsi(f.c.values); h["up"], h["lo"], h["rsi"] = bb_rsi(h.c.values)
    f["put"] = (f.c > f.up) & (f.rsi > 80); f["call"] = (f.c < f.lo) & (f.rsi < 25)
    f["put_new"] = f.put & ~f.put.shift(1, fill_value=False); f["call_new"] = f.call & ~f.call.shift(1, fill_value=False)
    h["key"] = h.d + h.m.astype(str).str.zfill(3)
    f["key"] = f.d + f.m.astype(str).str.zfill(3)
    # last completed hourly bar at or before the 15-minute close (same day or earlier)
    hk = h.key.values; pos = np.searchsorted(hk, f.key.values, side="right") - 1
    hv = h.iloc[np.clip(pos, 0, None)].reset_index(drop=True)
    f["h_rsi"] = np.where(pos >= 0, hv.rsi.values, np.nan); f["h_c"] = hv.c.values; f["h_up"] = hv.up.values; f["h_lo"] = hv.lo.values
    out = {"none": {}, "H-RSI": {}, "H-BB": {}}
    for _, r in f[(f.put_new | f.call_new) & (f.m >= 600) & (f.m <= 900)].iterrows():
        right = "P" if r.put_new else "C"
        conf = {"none": True,
                "H-RSI": (r.h_rsi > 80) if right == "P" else (r.h_rsi < 25),
                "H-BB": (r.h_c > r.h_up) if right == "P" else (r.h_c < r.h_lo)}
        for v, ok in conf.items():
            if ok:
                out[v].setdefault(r.d, []).append((int(r.m), right))
    return out


def run_rules(ev_by_day, outcome, hold):
    """outcome(day, minute, right) -> pnl or None. One position at a time, max 2 a day, stop after a loss."""
    res = []
    for d, ev in ev_by_day.items():
        free, n, lost = 0, 0, False
        for m, r in ev:
            if m < free:
                continue
            if n >= 2 or lost:
                break
            p = outcome(d, m, r)
            if p is None or not np.isfinite(p):
                continue
            res.append((d, m, r, p)); free = m + hold + 2; n += 1; lost = lost or p < 0
    return pd.DataFrame(res, columns=["d", "m", "right", "pnl"])


def summary(T, all_days, label, stress=0.0):
    if T.empty:
        print(f"  {label:34s} no trades"); return None
    x = T.pnl - stress
    dd = pd.Series(x.values, index=T.d).groupby(level=0).sum().reindex(all_days, fill_value=0.0).values
    rng = np.random.default_rng(5); bs = np.array([dd[rng.integers(0, len(dd), len(dd))].mean() for _ in range(5000)])
    yrs = x.groupby(T.d.str[:4]).sum()
    print(f"  {label:34s} trades {len(T):4d} | total ${x.sum():8,.0f} | per trade ${x.mean():6.2f} | win {100 * (x > 0).mean():3.0f}% | "
          f"P(mean>0) {np.mean(bs > 0):.2f} | by year " + " ".join(f"{y}:{v:+,.0f}" for y, v in yrs.items()))
    return x.mean(), np.mean(bs > 0), (yrs > 0).sum()


# ---------------- Set A: 2022-2025, dataset outcomes (per contract = label / 10) ----------------
cols = ["d", "m", "close", "a2_0d_call_20m", "a3_0d_put_20m", "a4_0d_call_60m", "a5_0d_put_60m"]
A = pd.read_parquet(PARQ, columns=cols)
A["d"] = A["d"].astype(str)
dc = {}
for d, g in A.groupby("d"):
    arr = np.full(M1 - M0 + 1, np.nan); arr[g.m.values - M0] = g.close.values
    dc[d] = pd.Series(arr).ffill().values
lab = A.set_index(["d", "m"])[cols[3:]]
EV = events(dc)
alld = sorted(dc)
print("SET A  2022-01-03 .. 2025-10-31 (last-trade prices, $1.16/contract commission; per contract)")
verdict = None
for hold, (cc, pc) in ((20, ("a2_0d_call_20m", "a3_0d_put_20m")), (60, ("a4_0d_call_60m", "a5_0d_put_60m"))):
    def outcome(d, m, r, cc=cc, pc=pc):
        try:
            v = lab.at[(d, m), cc if r == "C" else pc]
        except KeyError:
            return None
        return v / 10.0
    for var in ("none", "H-RSI", "H-BB"):
        T = run_rules(EV[var], outcome, hold)
        s = summary(T, alld, f"{hold}-min hold, confirm {var}")
        if hold == 20 and var == "H-RSI":
            s2 = summary(T, alld, "   ... with $2/contract spread stress", stress=2.0)
            if s and s2:
                verdict = s[0] > 0 and s[1] >= 0.95 and s[2] >= 3 and s2[0] > 0
print(f"\nPRIMARY (15m signal + hourly RSI confirmation + 20-min hold, set A): {'PASS' if verdict else 'FAIL'}")

# ---------------- Set B: Nov 2025 - Jul 2026, real bid / ask ----------------
days = sorted(f[-17:-7] for f in glob.glob(os.path.join(DB, "opt_*.csv.gz")))
dcB, books = {}, {}
for d in days:
    u = pd.read_csv(os.path.join(DB, f"spy_{d}.csv"), index_col=0)
    dcB[d] = ((u["bid"] + u["ask"]) / 2).reindex(range(M0, M1 + 2)).ffill().values[: M1 - M0 + 1]
EVB = events(dcB)
need = {d for v in EVB.values() for d in v}
for d in need:
    q = pd.read_csv(os.path.join(DB, f"opt_{d}.csv.gz")); books[d] = {}
    for r, g in q.groupby("right"):
        ks = np.sort(g.strike.unique()); bid = np.full((392, len(ks)), np.nan); ask = bid.copy()
        ki = np.searchsorted(ks, g.strike.values); mi = g.minute.values - M0
        bid[mi, ki] = g.bid.values; ask[mi, ki] = g.ask.values
        books[d][r] = (ks, pd.DataFrame(bid).ffill().values, pd.DataFrame(ask).ffill().values)
print("\nSET B  2025-11-03 .. 2026-07-09 (real bid / ask, $0.54/contract a side; second look)")
for hold in (15, 30, 60):
    def outcomeB(d, m, r, hold=hold):
        ks, bid, ask = books[d][r]; me = m + 2
        if me + hold > 955:
            return None
        spot = dcB[d][m - M0]; ok = np.isfinite(ask[me - M0]) & (ask[me - M0] > 0)
        if not ok.any():
            return None
        j = np.where(ok)[0][np.argmin(np.abs(ks[ok] - spot))]
        b = bid[me + hold - M0, j]
        return ((b if np.isfinite(b) else 0.0) - ask[me - M0, j]) * 100 - 1.08
    for var in ("none", "H-RSI", "H-BB"):
        summary(run_rules(EVB[var], outcomeB, hold), days, f"{hold}-min hold, confirm {var}")
