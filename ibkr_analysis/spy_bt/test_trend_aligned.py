"""PREREG_2026-11-21_trend-aligned-reversal.md. python -I test_trend_aligned.py <spy 1m parquet> <spy_bt data dir>"""
import glob
import os
import sys

import numpy as np
import pandas as pd

PARQ, DB = sys.argv[1], sys.argv[2]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_full_rule_new0.py"), encoding="utf-8").read()
exec(src.split("def events(day_ohlc):")[0])          # M0, M1, tdx_sma, rsv, indicators, bars
exec("def run_rules" + src.split("def run_rules")[1].split("# ---- Set A ----")[0])   # run_rules, summary


def base_events(day_ohlc):
    f = bars(day_ohlc, list(range(584, 960, 15)))
    p = (f.c > f.up) & (f.rsi > 80) & (f.mid21 > 80); c = (f.c < f.lo) & (f.rsi < 25) & (f.mid21 < 20)
    pn = p & ~p.shift(1, fill_value=False); cn = c & ~c.shift(1, fill_value=False)
    sel = f[(pn | cn) & (f.m >= 600) & (f.m <= 900)].copy()
    sel["right"] = np.where(pn[sel.index], "P", "C")
    return sel[["d", "m", "right"]]


def trend_tables(day_ohlc):
    days = sorted(day_ohlc)
    dclose = pd.Series({d: day_ohlc[d].c.dropna().iloc[-1] for d in days if day_ohlc[d].c.notna().any()})
    ma50 = dclose.rolling(50, min_periods=50).mean()
    daily_up = (dclose > ma50).shift(1)                       # yesterday's close vs its 50-day average
    daily_ok = ma50.shift(1).notna()
    rows = []
    for d in days:
        x = day_ohlc[d]
        for m in (809, 959):                                  # 4-hour bars: 09:30-13:29 (close 13:29), 13:30-15:59
            seg = x.c.loc[:m].dropna()
            if len(seg):
                rows.append((d, m, seg.iloc[-1]))
    h4 = pd.DataFrame(rows, columns=["d", "m", "c"])
    h4["ma"] = h4.c.rolling(20, min_periods=20).mean()
    h4["key"] = h4.d + h4.m.astype(str).str.zfill(3)
    return daily_up, daily_ok, h4


def filtered(sig, daily_up, daily_ok, h4):
    s = sig.copy()
    s["key"] = s.d + s.m.astype(str).str.zfill(3)
    pos = np.searchsorted(h4.key.values, s.key.values, side="right") - 1
    hv = h4.iloc[np.clip(pos, 0, None)].reset_index(drop=True)
    h4_up = np.where((pos >= 0) & hv.ma.notna().values, hv.c.values > hv.ma.values, np.nan)
    d_up = s.d.map(daily_up).astype(float).values; d_ok = s.d.map(daily_ok).fillna(False).values
    want_up = (s.right == "C").values
    t1 = d_ok & (d_up == want_up)
    t2 = ~np.isnan(h4_up) & (h4_up == want_up)
    return {"base (no filter)": s, "T1 daily": s[t1], "T2 4-hour": s[t2], "T3 both": s[t1 & t2]}


def direction(sel, day_ohlc, H):
    r = []
    for _, x in sel.iterrows():
        c = day_ohlc[x.d].c.ffill()
        if x.m + 1 + H <= M1:
            mv = (c.loc[x.m + 1 + H] / c.loc[x.m + 1] - 1) * 1e4
            r.append(-mv if x.right == "P" else mv)
    r = np.array(r)
    if len(r) < 3:
        return len(r), np.nan, np.nan, np.nan
    return len(r), r.mean(), 100 * (r > 0).mean(), r.mean() / r.std() * np.sqrt(len(r))


A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "a4_0d_call_60m", "a5_0d_put_60m"]); A["d"] = A["d"].astype(str)
day = {d: g.set_index("m")[["open", "high", "low", "close"]].rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
          .reindex(range(M0, M1 + 1)) for d, g in A.groupby("d")}
sig = base_events(day); daily_up, daily_ok, h4 = trend_tables(day)
V = filtered(sig, daily_up, daily_ok, h4)
print("STAGE 1, design years 2022-2023 (signed SPY move after the signal; no options, no costs)")
best, best_t = None, -9
for name, s in V.items():
    sd = s[s.d < "2024-01-01"]
    for H in (20, 60):
        n, mean, hit, t = direction(sd, day, H)
        print(f"  {name:18s} {H:2d} min: signals {n:4d} | mean {mean:+6.2f} bp | right way {hit:4.1f}% | t {t:+.2f}")
        if H == 60 and name != "base (no filter)" and np.isfinite(t) and t > best_t:
            best, best_t = name, t
if best_t < 2.0:
    print(f"\nSTAGE 1 STOP: best filter {best} has t {best_t:+.2f} < 2.0 at 60 minutes on the design years.")
    print("Check years NOT opened for a choice (reported below for the record only, all filters, no decision).")
else:
    print(f"\nCHOSEN on design years: {best} (t {best_t:+.2f})")
print("\nCHECK years 2024-01-02 .. 2025-10-31")
for name, s in V.items():
    if best_t >= 2.0 and name != best:
        continue
    sc = s[s.d >= "2024-01-01"]
    n, mean, hit, t = direction(sc, day, 60)
    tag = ""
    if best_t >= 2.0:
        tag = "PASS" if (mean > 0 and t >= 1.5 and hit > 50) else "FAIL"
    print(f"  {name:18s} 60 min: signals {n:4d} | mean {mean:+6.2f} bp | right way {hit:4.1f}% | t {t:+.2f} {tag}")
