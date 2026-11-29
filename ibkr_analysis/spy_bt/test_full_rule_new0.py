"""PREREG_2026-11-21_full-rule-new0.md. python -I test_full_rule_new0.py <spy 1m parquet> <spy_bt data dir>"""
import glob
import os
import sys

import numpy as np
import pandas as pd

PARQ, DB = sys.argv[1], sys.argv[2]
M0, M1 = 570, 959


def tdx_sma(x, n):
    return pd.Series(x).ewm(alpha=1.0 / n, adjust=False).mean().values


def rsv(c, h, l, n):
    hh = pd.Series(h).rolling(n, min_periods=n).max().values; ll = pd.Series(l).rolling(n, min_periods=n).min().values
    rng = hh - ll
    return np.where(rng > 0, (c - ll) / np.where(rng > 0, rng, 1) * 100, 50.0)


def indicators(b):
    c = b.c.values
    s = pd.Series(c); ma = s.rolling(20, min_periods=20).mean(); sd = s.rolling(20, min_periods=20).std(ddof=0)
    d = s.diff(); up = d.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    b["up"], b["lo"], b["rsi"] = (ma + 2 * sd).values, (ma - 2 * sd).values, (100 * up / (up + dn)).values
    b["mid21"] = tdx_sma(rsv(c, b.h.values, b.l.values, 21), 5)
    return b


def bars(day_ohlc, closes):
    """day_ohlc: day -> DataFrame minute-indexed (o,h,l,c). closes: list of bar-close minutes. Bar = minutes since previous close."""
    rows = []
    for d in sorted(day_ohlc):
        x = day_ohlc[d]; prev = M0 - 1
        for m in closes:
            seg = x.loc[prev + 1:m]; prev = m
            if seg.c.notna().any():
                rows.append((d, m, seg.h.max(), seg.l.min(), seg.c.dropna().iloc[-1]))
    return indicators(pd.DataFrame(rows, columns=["d", "m", "h", "l", "c"]))


def events(day_ohlc):
    f = bars(day_ohlc, list(range(584, 960, 15))); h = bars(day_ohlc, [629, 689, 749, 809, 869, 929, 959])
    f["key"] = f.d + f.m.astype(str).str.zfill(3); h["key"] = h.d + h.m.astype(str).str.zfill(3)
    pos = np.searchsorted(h.key.values, f.key.values, side="right") - 1
    f["h_rsi"] = np.where(pos >= 0, h.rsi.values[np.clip(pos, 0, None)], np.nan)
    base_p = (f.c > f.up) & (f.rsi > 80); base_c = (f.c < f.lo) & (f.rsi < 25)
    variants = {
        "full rule + hourly RSI": (base_p & (f.mid21 > 80) & (f.h_rsi > 80), base_c & (f.mid21 < 20) & (f.h_rsi < 25)),
        "full rule (no hourly)": (base_p & (f.mid21 > 80), base_c & (f.mid21 < 20)),
        "calls without NEW0 + hourly": (base_p & (f.mid21 > 80) & (f.h_rsi > 80), base_c & (f.h_rsi < 25)),
    }
    out = {}
    for name, (p, c) in variants.items():
        pn = p & ~p.shift(1, fill_value=False); cn = c & ~c.shift(1, fill_value=False)
        sel = f[(pn | cn) & (f.m >= 600) & (f.m <= 900)]
        ev = {}
        for i, r in sel.iterrows():
            ev.setdefault(r.d, []).append((int(r.m), "P" if pn[i] else "C"))
        out[name] = ev
    return out


def run_rules(ev_by_day, outcome, hold):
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
        print(f"  {label:44s} no trades"); return None
    x = T.pnl - stress
    dd = pd.Series(x.values, index=T.d).groupby(level=0).sum().reindex(all_days, fill_value=0.0).values
    rng = np.random.default_rng(5); bs = np.array([dd[rng.integers(0, len(dd), len(dd))].mean() for _ in range(5000)])
    yrs = x.groupby(T.d.str[:4]).sum()
    print(f"  {label:44s} trades {len(T):4d} | total ${x.sum():7,.0f} | per trade ${x.mean():7.2f} | win {100 * (x > 0).mean():3.0f}% | "
          f"P(mean>0) {np.mean(bs > 0):.2f} | " + " ".join(f"{y}:{v:+,.0f}" for y, v in yrs.items()))
    return x.mean(), np.mean(bs > 0), (yrs > 0).sum()


# ---- Set A ----
cols = ["d", "m", "open", "high", "low", "close", "a2_0d_call_20m", "a3_0d_put_20m", "a4_0d_call_60m", "a5_0d_put_60m"]
A = pd.read_parquet(PARQ, columns=cols); A["d"] = A["d"].astype(str)
dayA = {d: g.set_index("m")[["open", "high", "low", "close"]].rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
            .reindex(range(M0, M1 + 1)) for d, g in A.groupby("d")}
lab = A.set_index(["d", "m"])[cols[6:]]
EV = events(dayA); alld = sorted(dayA)
print("SET A 2022-01-03 .. 2025-10-31 (last-trade prices, $1.16/contract commission, per contract)")
verdict = None
for hold, (cc, pc) in ((20, ("a2_0d_call_20m", "a3_0d_put_20m")), (60, ("a4_0d_call_60m", "a5_0d_put_60m"))):
    def outcome(d, m, r, cc=cc, pc=pc):
        try:
            return lab.at[(d, m), cc if r == "C" else pc] / 10.0
        except KeyError:
            return None
    for name in EV:
        T = run_rules(EV[name], outcome, hold)
        s = summary(T, alld, f"{hold}m hold | {name}")
        if hold == 20 and name == "full rule + hourly RSI":
            s2 = summary(T, alld, "   ... with $2/contract spread stress", 2.0)
            verdict = bool(s and s2 and s[0] > 0 and s[1] >= 0.95 and s[2] >= 3 and s2[0] > 0)
            if not T.empty:
                print(f"     signals: puts {int((T.right == 'P').sum())}, calls {int((T.right == 'C').sum())}")
print(f"\nPRIMARY (full rule incl. NEW0 + hourly RSI + 20-min hold, set A): {'PASS' if verdict else 'FAIL'}")

# ---- Set B ----
days = sorted(f[-17:-7] for f in glob.glob(os.path.join(DB, "opt_*.csv.gz")))
dayB = {}
for d in days:
    u = pd.read_csv(os.path.join(DB, f"spy_{d}.csv"), index_col=0)
    mid = ((u["bid"] + u["ask"]) / 2).reindex(range(M0, M1 + 1)).ffill()
    dayB[d] = pd.DataFrame({"o": mid, "h": mid, "l": mid, "c": mid})
EVB = events(dayB); books = {}
for d in {d for v in EVB.values() for d in v}:
    q = pd.read_csv(os.path.join(DB, f"opt_{d}.csv.gz")); books[d] = {}
    for r, g in q.groupby("right"):
        ks = np.sort(g.strike.unique()); bid = np.full((392, len(ks)), np.nan); ask = bid.copy()
        ki = np.searchsorted(ks, g.strike.values); mi = g.minute.values - M0
        bid[mi, ki] = g.bid.values; ask[mi, ki] = g.ask.values
        books[d][r] = (ks, pd.DataFrame(bid).ffill().values, pd.DataFrame(ask).ffill().values)
print("\nSET B 2025-11-03 .. 2026-07-09 (real bid / ask, $0.54/contract a side; second look)")
for hold in (15, 20, 60):
    def outcomeB(d, m, r, hold=hold):
        ks, bid, ask = books[d][r]; me = m + 2
        if me + hold > 955:
            return None
        spot = dayB[d].c.loc[m]; ok = np.isfinite(ask[me - M0]) & (ask[me - M0] > 0)
        if not ok.any():
            return None
        j = np.where(ok)[0][np.argmin(np.abs(ks[ok] - spot))]
        b = bid[me + hold - M0, j]
        return ((b if np.isfinite(b) else 0.0) - ask[me - M0, j]) * 100 - 1.08
    for name in EVB:
        summary(run_rules(EVB[name], outcomeB, hold), days, f"{hold}m hold | {name}")
