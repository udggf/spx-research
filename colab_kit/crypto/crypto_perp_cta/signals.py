"""
3-Pillar Crypto Perpetual Futures CTA Signal & Risk-Parity Engine.

Strictly causal: operates ONLY on closed 4H OHLC bars.
Zero fitted weights: equal 1/3 blend of Donchian + EWMAC + ATR Keltner.
"""
from typing import Dict, Tuple
import numpy as np
import pandas as pd

from .config import CTAConfig

BARS_PER_YEAR = 365.0 * 6.0  # 2,190 4-hour bars per year


def prepare_bars(df: pd.DataFrame, cfg: CTAConfig) -> pd.DataFrame:
    """Add strictly causal return, realized-vol, and ATR columns to 4H OHLC DataFrame."""
    h4 = df.sort_index().copy()
    h4["ret"] = h4["close"].pct_change()
    tr = pd.concat(
        [
            h4["high"] - h4["low"],
            (h4["high"] - h4["close"].shift(1)).abs(),
            (h4["low"] - h4["close"].shift(1)).abs(),
        ],
        axis=1,
    ).max(axis=1)
    h4["atr14"] = tr.ewm(span=cfg.atr_window, adjust=False).mean()
    h4["rv14"] = h4["ret"].rolling(cfg.rv_window, min_periods=24).std()
    return h4


def sig_donchian(h4: pd.DataFrame, cfg: CTAConfig) -> pd.Series:
    """Pillar A: Multi-horizon Donchian channel position in [-1, +1]."""
    sigs = []
    for w in cfg.donchian_windows:
        hh = h4["high"].rolling(w, min_periods=max(6, w // 2)).max()
        ll = h4["low"].rolling(w, min_periods=max(6, w // 2)).min()
        rng = (hh - ll).replace(0, np.nan)
        ch = (2.0 * (h4["close"] - ll) / rng - 1.0).ewm(span=cfg.donchian_smooth, adjust=False).mean()
        sigs.append(ch)
    return (sum(sigs) / len(sigs)).clip(-1.0, 1.0).fillna(0.0)


def sig_ewmac(h4: pd.DataFrame, cfg: CTAConfig) -> pd.Series:
    """Pillar B: Multi-horizon volatility-normalized EWMA crossover in [-1, +1]."""
    p_std = (h4["rv14"] * h4["close"]).replace(0, np.nan)
    sigs = []
    for fast, slow in cfg.ewmac_pairs:
        raw = (
            h4["close"].ewm(span=fast, adjust=False).mean()
            - h4["close"].ewm(span=slow, adjust=False).mean()
        ) / p_std
        z = raw / raw.rolling(360, min_periods=60).std().replace(0, np.nan)
        sigs.append((z / 1.5).clip(-1.0, 1.0))
    return (sum(sigs) / len(sigs)).clip(-1.0, 1.0).fillna(0.0)


def sig_atr_breakout(h4: pd.DataFrame, cfg: CTAConfig) -> pd.Series:
    """Pillar C: Multi-horizon ATR Keltner breakout in [-1, +1]."""
    sigs = []
    for sp in cfg.atr_spans:
        ema = h4["close"].ewm(span=sp, adjust=False).mean()
        raw = (h4["close"] - ema) / h4["atr14"].replace(0, np.nan)
        z = raw / raw.rolling(360, min_periods=60).std().replace(0, np.nan)
        sigs.append((z / 1.5).clip(-1.0, 1.0))
    return (sum(sigs) / len(sigs)).clip(-1.0, 1.0).fillna(0.0)


def compute_latest_targets(
    bars_map: Dict[str, pd.DataFrame], cfg: CTAConfig
) -> Tuple[int, Dict[str, dict]]:
    """
    Compute the latest closed-bar 3-pillar signals and vol-targeted portfolio weights.

    Returns:
      (latest_bar_ts, details_by_symbol)
    where details_by_symbol[sym] has:
      close, donchian, ewmac, atr_keltner, combined_signal, rv_ann, gov, target_weight
    """
    # Align common timestamps across all symbols
    prepared = {sym: prepare_bars(df, cfg) for sym, df in bars_map.items()}
    common_idx = None
    for df in prepared.values():
        common_idx = df.index if common_idx is None else common_idx.intersection(df.index)
    if common_idx is None or len(common_idx) < 120:
        raise ValueError(f"Insufficient aligned 4H bars ({0 if common_idx is None else len(common_idx)} < 120).")

    common_idx = common_idx.sort_values()
    per_coin_v4h = (cfg.target_vol / cfg.diversification_div) / np.sqrt(BARS_PER_YEAR)
    min_v4h = cfg.min_ann_vol / np.sqrt(BARS_PER_YEAR)

    raw_w = {}
    pillars = {}
    raw_port_ret = pd.Series(0.0, index=common_idx)

    for sym in cfg.symbols:
        h4 = prepared[sym].loc[common_idx]
        s_don = sig_donchian(h4, cfg)
        s_ewm = sig_ewmac(h4, cfg)
        s_atr = sig_atr_breakout(h4, cfg)
        s_comb = ((s_don + s_ewm + s_atr) / 3.0).clip(-1.0, 1.0)

        rv = h4["rv14"].clip(lower=min_v4h)
        w0 = (s_comb * (per_coin_v4h / rv)).clip(-cfg.max_coin_leverage, cfg.max_coin_leverage).fillna(0.0)
        raw_w[sym] = w0
        pillars[sym] = (h4, s_don, s_ewm, s_atr, s_comb, rv)

        # Realized return on bar t using strictly lagged weight w0[t-1]
        raw_port_ret += w0.shift(1).fillna(0.0) * h4["ret"].fillna(0.0)

    # Strictly causal portfolio-level vol governor (uses realized vol up to and including latest closed bar t)
    port_rv = raw_port_ret.rolling(cfg.port_rv_window, min_periods=30).std()
    tgt_4h = cfg.target_vol / np.sqrt(BARS_PER_YEAR)
    gov_series = (tgt_4h / port_rv.replace(0, np.nan)).clip(cfg.gov_min, cfg.gov_max).fillna(1.0)

    latest_ts = int(common_idx[-1])
    gov_latest = float(gov_series.iloc[-1])

    out: Dict[str, dict] = {}
    for sym in cfg.symbols:
        h4, s_don, s_ewm, s_atr, s_comb, rv = pillars[sym]
        target_w = float(
            np.clip(raw_w[sym].iloc[-1] * gov_latest, -cfg.max_coin_leverage, cfg.max_coin_leverage)
        )
        out[sym] = {
            "close": float(h4["close"].iloc[-1]),
            "donchian": float(s_don.iloc[-1]),
            "ewmac": float(s_ewm.iloc[-1]),
            "atr_keltner": float(s_atr.iloc[-1]),
            "combined_signal": float(s_comb.iloc[-1]),
            "rv_ann": float(rv.iloc[-1] * np.sqrt(BARS_PER_YEAR)),
            "gov": gov_latest,
            "target_weight": target_w,
        }
    return latest_ts, out
