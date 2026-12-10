#!/usr/bin/env python3
"""Plan N6, input library (`n6_inputs_lib.py`). Formulas: SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md, section 2B.
Everything here is computed from one-minute bars at or before the decision minute. No outcome is read anywhere in this file.
  load_rth(sym)        the regular-session bars exactly as the N1 builder loads them (minutes 571..960, de-duplicated, sorted)
  stage1_new(rth)      the 12 stage-1 inputs that are new: C1..C8, M1, M5, M6, S1 (all within the day; S1 uses prior days only)
  xmkt_columns(...)    the 42 other-market columns of cycle A15 rebuilt WITHOUT any back-fill (forward-fill only)
No `.bfill()` appears in this file."""
import glob, os
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
SYMS4 = ["SPY", "QQQ", "IWM", "DIA"]
XS = ["SPY", "QQQ", "IWM", "DIA", "VXX", "TLT", "HYG", "GLD", "SMH", "XLF", "XLE", "NVDA", "AAPL", "MSFT"]
NEW12 = ["c_body5m", "c_body_persist3", "c_wick_asym", "c_range_exp3", "c_up_prog15", "c_dn_prog15", "c_mid_min4", "c_mid_max4", "m_b1_pos", "m_accel3_10", "m_rsi6_5m", "s_vol_tod5m"]
STAGE1 = ["c_body5m", "c_body_persist3", "c_wick_asym", "c_range_exp3", "c_up_prog15", "c_dn_prog15", "c_mid_min4", "c_mid_max4",
          "m_b1_pos", "m_b5_pos", "m_b15_pos", "m_slp5", "m_accel3_10", "m_rsi6_5m",
          "s_vol_tod5m", "s_bw5_r", "s_dist_sup15", "s_dist_res15", "s_frac_day", "s_htf_raw"]


def load_rth(sym, cols=("open", "high", "low", "close", "volume"), first="2018-11", last="2025-11", cut="2025-11-20"):
    fs = sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")))
    fs = [f for f in fs if first <= os.path.basename(f)[:7] <= last]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key"] + list(cols)) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"]); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    rth = raw[(raw["date"] < cut) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)
    return rth.drop(columns=["time_key"])


def date_int(s):
    return (s.str[:4].astype(int) * 10000 + s.str[5:7].astype(int) * 100 + s.str[8:10].astype(int)).to_numpy(np.int64)


def stage1_new(rth):
    """Returns a float64 array (len(rth), 12) in the order of NEW12. Row i uses bars of its own day up to i, and for S1 the same
    minute of the previous 20 sessions. Rows too early in a day (or in the history) hold NaN; decision rows never are."""
    g = rth["date"].to_numpy(); o = rth["open"].to_numpy(np.float64); h = rth["high"].to_numpy(np.float64); l = rth["low"].to_numpy(np.float64)
    c = rth["close"].to_numpy(np.float64); v = np.maximum(rth["volume"].to_numpy(np.float64), 0.0); m = rth["m"].to_numpy(np.int64); n = len(rth)
    assert (pd.Series(g).is_monotonic_increasing)

    def G(x): return pd.Series(x).groupby(g, sort=False)
    def roll(x, w, f): r = getattr(G(x).rolling(w, min_periods=1), f)().to_numpy(); assert len(r) == n; return r
    def sh(x, k): return G(x).shift(k).to_numpy()

    rng1 = np.maximum(h - l, 1e-5)
    atr = np.maximum(roll(h - l, 20, "mean"), 1e-4)
    ma20 = roll(c, 20, "mean"); sd20 = np.maximum(np.nan_to_num(G(c).rolling(20, min_periods=1).std(ddof=0).to_numpy(), nan=0.0), 1e-5)
    z1 = (c - ma20) / sd20
    o5 = sh(o, 4); h5 = roll(h, 5, "max"); l5 = roll(l, 5, "min"); rng5 = np.maximum(h5 - l5, 1e-5); v5 = roll(v, 5, "sum")
    C1 = (c - o5) / rng5
    C2 = np.clip(roll((c - o) / atr, 3, "mean"), -4.0, 4.0)
    w1 = ((np.minimum(o, c) - l) - (h - np.maximum(o, c))) / rng1
    w5 = ((np.minimum(o5, c) - l5) - (h5 - np.maximum(o5, c))) / rng5
    C3 = 0.5 * (w5 + roll(w1, 3, "mean"))
    C4 = np.clip(roll(h - l, 3, "mean") / atr, 0.0, 5.0)
    hp = sh(roll(h, 15, "max"), 5); lp = sh(roll(l, 15, "min"), 5)          # bars k-19 .. k-5 of the same day
    C5 = np.clip((h5 - hp) / atr, -5.0, 5.0); C6 = np.clip((lp - l5) / atr, -5.0, 5.0)
    C7 = np.clip(roll(z1, 4, "min"), -4.0, 4.0); C8 = np.clip(roll(z1, 4, "max"), -4.0, 4.0)
    M1 = np.clip(0.5 * z1, -4.0, 4.0)
    M5 = np.clip(((c - sh(c, 3)) - 0.3 * (c - sh(c, 10))) / atr, -6.0, 6.0)
    dc = np.nan_to_num(c - sh(c, 1), nan=0.0)                               # first bar of a day: no change, so RSI starts at 50
    au = G(np.maximum(dc, 0.0)).ewm(alpha=1.0 / 30.0, adjust=False).mean().to_numpy(); ad = G(np.maximum(-dc, 0.0)).ewm(alpha=1.0 / 30.0, adjust=False).mean().to_numpy()
    assert len(au) == n and len(ad) == n
    rsi = np.where(au + ad > 0, 100.0 * au / np.maximum(au + ad, 1e-12), 50.0); M6 = (rsi - 50.0) / 25.0
    days = pd.unique(g); di = pd.Series(np.arange(len(days)), index=days).reindex(g).to_numpy()
    grid = np.full((len(days), 390), np.nan); grid[di, m - 571] = v5
    med = pd.DataFrame(grid).shift(1).rolling(20, min_periods=5).median().to_numpy()[di, m - 571]     # same minute, the 20 sessions before today
    S1 = np.clip(np.log1p(v5 / np.maximum(med, 1.0)), 0.0, 4.0)
    return np.column_stack([C1, C2, C3, C4, C5, C6, C7, C8, M1, M5, M6, S1])


def xmkt_columns(spy_rth, closes):
    """spy_rth: SPY bars (date, m, close) restricted to days with at least 180 bars, as the A15 builder does.
    closes: {symbol: DataFrame(date, m, close)}. Returns (key = date_int*1000+m, array (len, 42), filled-minute counts by symbol).
    Each symbol is laid on SPY's minutes with a forward fill only: a missing minute takes the last earlier price, never a later one."""
    key = pd.MultiIndex.from_frame(spy_rth[["date", "m"]]); n = len(spy_rth)
    loc = spy_rth.groupby("date", sort=False).cumcount().to_numpy(); first = np.arange(n) - loc; cols = []; filled = {}
    for sym in XS:
        s = closes[sym].set_index(["date", "m"])["close"]
        r = s.reindex(key); filled[sym] = int(r.isna().sum())
        cc = r.ffill().to_numpy(np.float64)
        lc = np.log(np.maximum(cc, 1e-6)); so = lc - lc[first]
        lc5 = pd.Series(lc).shift(5).to_numpy(); lc30 = pd.Series(lc).shift(30).to_numpy()
        r5 = np.where(loc >= 5, lc - lc5, so); r30 = np.where(loc >= 30, lc - lc30, so)
        for x in (r5, r30, so):
            sd = pd.Series(x).rolling(3900, min_periods=390).std(ddof=0).shift(1).to_numpy()
            z = np.clip(x / np.where(np.isfinite(sd) & (sd > 1e-7), sd, np.nan), -6.0, 6.0)
            cols.append(np.nan_to_num(z, nan=0.0).astype(np.float32))
    k = date_int(spy_rth["date"]) * 1000 + spy_rth["m"].to_numpy(np.int64)
    return k, np.column_stack(cols), filled
