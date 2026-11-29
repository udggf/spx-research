"""Downtrend prediction and regime detection for the daily SPY dip-buy (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part Z).

Pure functions on a daily DataFrame with columns open, high, low, close, volume (index = dates, oldest first).
Every value at row t uses rows <= t only (causal). Execution timing (same close or next open) is the caller's choice;
for next-open execution shift the returned boolean columns by one row.

    feats = indicators(df)                 # EMAs, MACD, ATR, ADX/DI, KDJ, volume SMA
    feats = warning_score(feats)           # Layer 1: warn_rollover, warn_macd, warn_distrib, warn_volexp, warning (0-4)
    feats = downtrend_regime(feats)        # Layer 2: dt_structure, dt_trend, downtrend_confirmed
    feats = entry_exit_flags(feats, th=2)  # Layer 3: entry_ok, exit_warn, exit_ema120 (the ATR stop needs the entry, see hard_stop)
"""
import numpy as np
import pandas as pd

EMA_SPANS = (8, 20, 60, 120, 250)


def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def wilder(s, n):
    return s.ewm(alpha=1 / n, adjust=False).mean()


def indicators(df):
    f = pd.DataFrame(index=df.index)
    o, h, l, c, v = (df[k].astype(float) for k in ("open", "high", "low", "close", "volume"))
    f["open"], f["high"], f["low"], f["close"], f["volume"] = o, h, l, c, v
    for n in EMA_SPANS:
        e = ema(c, n); e.iloc[:n] = np.nan; f[f"ema{n}"] = e
    dif = ema(c, 12) - ema(c, 26); dea = ema(dif, 9)
    f["dif"], f["dea"], f["macd_hist"] = dif, dea, dif - dea
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    f["atr14"] = wilder(tr, 14)
    up, dn = h.diff(), -l.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    mdm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    atr = wilder(tr, 14)
    f["pdi"] = 100 * wilder(pdm, 14) / atr; f["mdi"] = 100 * wilder(mdm, 14) / atr
    dx = 100 * (f.pdi - f.mdi).abs() / (f.pdi + f.mdi).replace(0, np.nan)
    f["adx14"] = wilder(dx.fillna(0), 14)
    hh, ll = h.rolling(9).max(), l.rolling(9).min()
    rsv = ((c - ll) / (hh - ll).replace(0, np.nan) * 100).fillna(50.0)
    k = rsv.ewm(alpha=1 / 3, adjust=False).mean(); d = k.ewm(alpha=1 / 3, adjust=False).mean()
    f["kdj_k"], f["kdj_d"], f["kdj_j"] = k, d, 3 * k - 2 * d
    f["vol_sma20"] = v.rolling(20).mean()
    f["atr_sma20"] = f.atr14.rolling(20).mean()
    return f


def warning_score(f, converge=0.0025):
    f = f.copy()
    e8, e20 = f.ema8, f.ema20
    f["warn_rollover"] = (e8 < e8.shift(1)) & (e8 < e20 * (1 + converge))
    h = f["macd_hist"]
    falling2 = (h < h.shift(1)) & (h.shift(1) < h.shift(2))
    c = f.close
    new_hi = c.rolling(5).max() >= c.rolling(20).max()
    div = new_hi & (h.rolling(5).max() < h.shift(5).rolling(15).max())
    f["warn_macd"] = falling2 | div
    f["warn_distrib"] = (c < f.open) & ((c < e20) | (c < f.ema60)) & (f.volume > 1.2 * f.vol_sma20)
    f["warn_volexp"] = (f.atr14 > f.atr_sma20) & (c < e20)
    parts = ["warn_rollover", "warn_macd", "warn_distrib", "warn_volexp"]
    f[parts] = f[parts].fillna(False).astype(bool)
    f["warning"] = f[parts].sum(axis=1).astype(int)
    return f


def downtrend_regime(f):
    f = f.copy()
    above = sum((f.close > f[f"ema{n}"]).astype(int) for n in EMA_SPANS)
    f["ema_count"] = above
    f["dt_structure"] = (above < 3) & (f.ema8 < f.ema20)
    f["dt_trend"] = ((f.dif < 0) & (f["macd_hist"] < 0)) | ((f.adx14 > 20) & (f.mdi > f.pdi))
    f["downtrend_confirmed"] = (f.dt_structure | f.dt_trend).fillna(False).astype(bool)
    return f


def entry_exit_flags(f, th=2, exit_th=3):
    f = f.copy()
    j = f.kdj_j
    f["green"] = f.close > f.open
    f["kdj_hook"] = (j.shift(1) < 20) & (j > j.shift(1))
    f["blocked"] = f.downtrend_confirmed | (f.warning >= th)
    f["entry_ok"] = (~f.blocked) & f.green & f.kdj_hook.fillna(False)
    f["exit_warn"] = f.warning >= exit_th
    f["exit_ema120"] = (f.close < f.ema120).fillna(False)
    return f


def hard_stop(entry_price, atr_at_entry, mult=1.5):
    return entry_price - mult * atr_at_entry


def build(df, th=2, exit_th=3):
    return entry_exit_flags(downtrend_regime(warning_score(indicators(df))), th=th, exit_th=exit_th)
