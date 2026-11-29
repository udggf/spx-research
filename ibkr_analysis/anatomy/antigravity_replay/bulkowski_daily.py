"""Strictly causal Bulkowski (2008) daily candlestick features, 25 empirical-direction
Investment-Grade / Top-15 patterns, and L1-L4 daily swing context for Stage 2 v2.

Reference:
  D:/0dte/ibkr_analysis/anatomy/research/books2/BOOKS2_BULKOWSKI_CANDLESTICK_STATS.md
  D:/0dte/ibkr_analysis/anatomy/antigravity_replay/PREREG_STAGE2_V2_BULKOWSKI_SWING_DRAFT.md

Zero-lookahead guarantee:
  - Uses ONLY MarketWorld forward-adjusted OHLC (ao, ah, al, ac; dividends paid <= day t),
    v_file, o_eff, c_official, and prior-day VIX (vix_prev).
  - Every baseline rolling median/mean for range, body, shadow, volume, and spread uses
    strictly prior bars (shift(1)).
  - Verified by automatic 2020-12-31 truncation test (max |diff| == 0.0 across all 32 features).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

from antigravity_replay.input_interface import MinuteInputProvider
from antigravity_replay.market_data import MarketWorld, _shift

# Exact pre-registered 32 stationary daily features (zero price levels, zero raw *_age counters)
STAGE2_V2_FEATURE_COLS: Tuple[str, ...] = (
    # Group A — Bulkowski Continuous Candle Geometry & Climax (3B.5, 7 features)
    "BK_range_ratio_22",
    "BK_body_ratio_22",
    "BK_climax_146_hi",
    "BK_climax_146_lo",
    "BK_ushadow_ratio_6",
    "BK_lshadow_ratio_6",
    "BK_bar_clv",
    # Group B — Bulkowski Trend, 252-Day Range & Confirmation (3B.5 + 5B.37, 7 features)
    "BK_dist_ema50_atr",
    "BK_below_ema50",
    "BK_pos_252d",
    "BK_in_low_third_252d",
    "BK_rvol_21",
    "BK_gap_atr",
    "BK_primary_x_pullback",
    # Group C — Bulkowski Empirical-Direction Investment-Grade & Top-15 Patterns (4B.54, 6 features)
    "BK_pat_bull_score",
    "BK_pat_bear_score",
    "BK_pat_net_dir",
    "BK_pat_height_atr",
    "BK_gap_conf_82",
    "BK_brk_vol_conf_91",
    # Group D — Core L1/L2/L3/L4 Daily Swing Context (12 features)
    "L1_above_sma200",
    "L1_dist_sma200_atr",
    "L1_dist_sma5_atr",
    "L1_ret_1d_atr",
    "L1_ret_5d_atr",
    "L1_ret_20d_atr",
    "L1_atr14_pct_rank_252",
    "L1_rv_ratio_5_20",
    "L4_vix_prev",
    "L4_vix_pct252_prev",
    "L4_cum_rsi2",
    "L3_cs_spread_rel",
)

# 4 strictly causal daily inputs to per-split CausalStickyHMM (fit strictly inside training years)
STAGE2_V2_HMM_COLS: Tuple[str, ...] = (
    "L4_vix_prev",
    "L4_vix_pct252_prev",
    "L1_rv_ratio_5_20",
    "L1_kaufman_er_10",
)

# 25 non-rare Bulkowski Investment-Grade & Top-15 patterns: (name, emp_dir, emp_acc_bull, n_bars)
# Textbook-inverted patterns carry Bulkowski's ACTUAL empirical direction!
BULKOWSKI_25_SPEC: Tuple[Tuple[str, int, float, int], ...] = (
    # 10 newly added Investment-Grade & Top-15 patterns missing from L3b
    ("three_outside_up", +1, 0.75, 3),
    ("three_outside_dn", -1, 0.69, 3),
    ("two_black_gapping", -1, 0.68, 2),
    ("above_the_stomach", +1, 0.66, 2),
    ("last_engulfing_bot", -1, 0.65, 2),
    ("last_engulfing_top", +1, 0.68, 2),
    ("deliberation", +1, 0.77, 3),          # Empirical Bull cont 77% (NOT textbook bearish)
    ("matching_low", -1, 0.61, 2),          # Empirical Bear cont 61%
    ("stick_sandwich", -1, 0.62, 3),        # Empirical Bear cont 62%
    ("thrusting", +1, 0.57, 2),             # Empirical Bull rev 57%
    # 15 empirical-direction-verified core patterns
    ("hammer", +1, 0.60, 1),
    ("inverted_hammer", -1, 0.65, 1),       # Empirical Bear cont 65% (inverted vs textbook)
    ("hanging_man", +1, 0.59, 1),           # Empirical Bull cont 59% (inverted vs textbook)
    ("engulfing_bull", +1, 0.63, 2),
    ("engulfing_bear", -1, 0.79, 2),
    ("piercing", +1, 0.64, 2),
    ("dark_cloud", -1, 0.60, 2),
    ("morning_star", +1, 0.78, 3),
    ("evening_star", -1, 0.72, 3),
    ("three_black_crows", -1, 0.78, 3),
    ("three_white_soldiers", +1, 0.82, 3),
    ("doji_star_bull", -1, 0.64, 2),        # Empirical Bear cont 64% (inverted vs textbook)
    ("doji_star_bear", +1, 0.69, 2),        # Empirical Bull cont 69% (inverted vs textbook)
    ("falling_window", -1, 0.67, 2),
    ("rising_window", +1, 0.65, 2),
)


def _rolling_pct_rank(arr: np.ndarray, window: int = 252, min_periods: int = 60) -> np.ndarray:
    """Strictly causal rolling percentile rank in [0, 1] using only values <= t."""
    n = len(arr)
    out = np.full(n, np.nan, dtype=float)
    for t in range(n):
        v = arr[t]
        if not np.isfinite(v):
            continue
        s = max(0, t - window + 1)
        win = arr[s:t + 1]
        ok = win[np.isfinite(win)]
        if len(ok) >= min_periods:
            out[t] = float(np.mean(ok <= v))
    return out


def _wilder_rsi(close: np.ndarray, period: int = 2) -> np.ndarray:
    """Strictly causal Wilder RSI (alpha = 1/period)."""
    s = pd.Series(close, dtype=float)
    diff = s.diff()
    gain = diff.clip(lower=0.0)
    loss = (-diff).clip(lower=0.0)
    avg_g = gain.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    avg_l = loss.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    rs = avg_g / avg_l.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    rsi = rsi.where(avg_l > 0.0, 100.0)
    rsi = rsi.where((avg_g > 0.0) | (avg_l > 0.0), 50.0)
    return rsi.values.astype(float)


def _corwin_schultz_spread(ah: np.ndarray, al: np.ndarray) -> np.ndarray:
    """Strictly causal 2-day Corwin-Schultz (2012) high-low spread estimator (non-negative)."""
    n = len(ah)
    out = np.full(n, np.nan, dtype=float)
    denom = 3.0 - 2.0 * math.sqrt(2.0)
    for t in range(1, n):
        h1, l1 = ah[t], al[t]
        h0, l0 = ah[t - 1], al[t - 1]
        if not (h1 > l1 > 0 and h0 > l0 > 0):
            continue
        b = (math.log(h0 / l0) ** 2) + (math.log(h1 / l1) ** 2)
        h2 = max(h0, h1)
        l2 = min(l0, l1)
        g = math.log(h2 / l2) ** 2
        alpha = (math.sqrt(2.0 * b) - math.sqrt(b)) / denom - math.sqrt(g / denom)
        if alpha <= 0.0:
            out[t] = 0.0
        else:
            ea = math.exp(alpha)
            out[t] = 2.0 * (ea - 1.0) / (1.0 + ea)
    return out


def detect_bulkowski_25_patterns(W: MarketWorld) -> Tuple[Dict[str, np.ndarray], np.ndarray]:
    """Detect all 25 non-rare Bulkowski daily patterns strictly causally on W.

    Returns:
      fires: dict[pattern_name -> bool array (W.n,)]
      pat_height_atr: float array (W.n,) giving max pattern envelope height / atr14_adj when firing
    """
    n = W.n
    ao, ah, al, ac = W.ao, W.ah, W.al, W.ac
    atr = np.where(np.isfinite(W.atr14_adj) & (W.atr14_adj > 1e-8), W.atr14_adj, np.nan)

    rng = np.maximum(ah - al, 1e-8)
    body = np.abs(ac - ao)
    bh = np.maximum(ao, ac)
    bl = np.minimum(ao, ac)
    mid = 0.5 * (ao + ac)
    ush = ah - bh
    lsh = bl - al
    clv = (ac - al) / rng

    white = ac > ao
    black = ac < ao

    med_body_22 = pd.Series(body).shift(1).rolling(22, min_periods=10).median().values
    long_b = body >= 1.2 * np.where(np.isfinite(med_body_22), med_body_22, np.inf)
    short_b = body <= 0.55 * np.where(np.isfinite(med_body_22), med_body_22, 0.0)
    doji = body <= 0.12 * rng

    sma10 = pd.Series(ac).rolling(10, min_periods=10).mean().values
    up_tr = _shift(ac, 1) > _shift(sma10, 1)
    dn_tr = _shift(ac, 1) < _shift(sma10, 1)

    # Shifted helpers (strictly past bars t-1 and t-2)
    ao1, ah1, al1, ac1 = _shift(ao, 1), _shift(ah, 1), _shift(al, 1), _shift(ac, 1)
    ao2, ah2, al2, ac2 = _shift(ao, 2), _shift(ah, 2), _shift(al, 2), _shift(ac, 2)
    bh1, bl1, mid1, body1 = _shift(bh, 1), _shift(bl, 1), _shift(mid, 1), _shift(body, 1)
    bh2, bl2, mid2 = _shift(bh, 2), _shift(bl, 2), _shift(mid, 2)
    clv1, clv2 = _shift(clv, 1), _shift(clv, 2)
    w1, w2 = np.concatenate([[False], white[:-1]]), np.concatenate([[False, False], white[:-2]])
    b1, b2 = np.concatenate([[False], black[:-1]]), np.concatenate([[False, False], black[:-2]])
    lb1, lb2 = np.concatenate([[False], long_b[:-1]]), np.concatenate([[False, False], long_b[:-2]])
    sb1 = np.concatenate([[False], short_b[:-1]])
    up_tr1 = np.concatenate([[False], up_tr[:-1]])
    dn_tr1 = np.concatenate([[False], dn_tr[:-1]])
    up_tr2 = np.concatenate([[False, False], up_tr[:-2]])
    dn_tr2 = np.concatenate([[False, False], dn_tr[:-2]])
    atr1 = _shift(atr, 1)

    engulf_bull_raw = b1 & white & (ao <= bl1) & (ac >= bh1) & (body > body1)
    engulf_bear_raw = w1 & black & (ao >= bh1) & (ac <= bl1) & (body > body1)
    engulf_bull_1 = np.concatenate([[False], engulf_bull_raw[:-1]])
    engulf_bear_1 = np.concatenate([[False], engulf_bear_raw[:-1]])

    fires: Dict[str, np.ndarray] = {}

    # --- 10 Newly Added Investment-Grade & Top-15 Patterns ---
    fires["three_outside_up"] = b2 & engulf_bull_1 & white & (ac > ac1)
    fires["three_outside_dn"] = w2 & engulf_bear_1 & black & (ac < ac1)
    fires["two_black_gapping"] = dn_tr1 & b1 & ((ah1 < al2) | ((ao1 < bl2) & (bh1 < bl2))) & black & (ah < ah1)
    fires["above_the_stomach"] = dn_tr1 & b1 & white & (ao >= mid1) & (ac >= mid1)
    fires["last_engulfing_bot"] = dn_tr1 & w1 & black & (ao >= bh1) & (ac <= bl1)
    fires["last_engulfing_top"] = up_tr1 & b1 & white & (ao <= bl1) & (ac >= bh1)
    fires["deliberation"] = (
        w2 & lb2 & w1 & lb1 & white & short_b
        & (ao > ao1) & (ao1 > ao2) & (ac > ac1) & (ac1 > ac2)
        & (np.abs(ao - ac1) <= 0.5 * atr1)
    )
    fires["matching_low"] = dn_tr1 & b1 & lb1 & black & (np.abs(ac - ac1) <= 0.15 * atr1)
    fires["stick_sandwich"] = b2 & w1 & (ac1 > ac2) & black & (np.abs(ac - ac2) <= 0.15 * atr1)
    fires["thrusting"] = dn_tr1 & b1 & white & (ao < al1) & (ac > ac1) & (ac < mid1)

    # --- 15 Empirical-Direction-Verified Core Patterns ---
    hammer_shape = (body > 0.0) & (lsh >= 2.0 * body) & (ush <= 0.35 * body) & (rng >= 0.4 * atr1)
    inv_hammer_shape = (body > 0.0) & (ush >= 2.0 * body) & (lsh <= 0.35 * body) & (rng >= 0.4 * atr1)
    fires["hammer"] = dn_tr & hammer_shape
    fires["inverted_hammer"] = dn_tr & inv_hammer_shape
    fires["hanging_man"] = up_tr & hammer_shape
    fires["engulfing_bull"] = dn_tr1 & engulf_bull_raw
    fires["engulfing_bear"] = up_tr1 & engulf_bear_raw
    fires["piercing"] = dn_tr1 & b1 & lb1 & white & (ao < ac1) & (ac > mid1) & (ac < ao1)
    fires["dark_cloud"] = up_tr1 & w1 & lb1 & black & (ao > ac1) & (ac < mid1) & (ac > ao1)
    fires["morning_star"] = dn_tr2 & b2 & lb2 & sb1 & (bh1 <= ac2 + 0.15 * atr1) & white & (ac > mid2)
    fires["evening_star"] = up_tr2 & w2 & lb2 & sb1 & (bl1 >= ac2 - 0.15 * atr1) & black & (ac < mid2)
    fires["three_black_crows"] = (
        b2 & b1 & black
        & (ac < ac1) & (ac1 < ac2)
        & (ao <= ao1) & (ao1 <= ao2)
        & (clv < 0.35) & (clv1 < 0.35) & (clv2 < 0.35)
    )
    fires["three_white_soldiers"] = (
        w2 & w1 & white
        & (ac > ac1) & (ac1 > ac2)
        & (ao >= ao1) & (ao1 >= ao2)
        & (clv > 0.65) & (clv1 > 0.65) & (clv2 > 0.65)
    )
    fires["doji_star_bull"] = dn_tr1 & b1 & lb1 & doji & (bh <= ac1 + 0.10 * atr1)
    fires["doji_star_bear"] = up_tr1 & w1 & lb1 & doji & (bl >= ac1 - 0.10 * atr1)
    fires["falling_window"] = ah < al1
    fires["rising_window"] = al > ah1

    # Sanitize NaNs in boolean arrays and compute max pattern envelope height / ATR
    h2_env = np.maximum(ah, ah1)
    l2_env = np.minimum(al, al1)
    h3_env = np.maximum(h2_env, ah2)
    l3_env = np.minimum(l2_env, al2)
    env_by_len = {
        1: (ah - al) / atr,
        2: (h2_env - l2_env) / atr,
        3: (h3_env - l3_env) / atr,
    }
    pat_h = np.zeros(n, dtype=float)
    for name, _, _, n_bars in BULKOWSKI_25_SPEC:
        m = np.asarray(fires[name], dtype=bool)
        m[:25] = False
        fires[name] = m
        env = np.where(np.isfinite(env_by_len[n_bars]), env_by_len[n_bars], 0.0)
        pat_h = np.where(m, np.maximum(pat_h, env), pat_h)

    return fires, np.clip(pat_h, 0.0, 5.0)


def build_daily_bulkowski_frame(W: MarketWorld) -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    """Build the strictly causal 32-feature daily DataFrame (+ 4 HMM inputs + pattern metadata).

    Indexed by day_idx 0..W.n-1 with column 'date' = W.dates.
    """
    n = W.n
    ao, ah, al, ac, vol = W.ao, W.ah, W.al, W.ac, W.v_file
    atr = np.where(np.isfinite(W.atr14_adj) & (W.atr14_adj > 1e-8), W.atr14_adj, np.nan)
    atr_f = np.where(np.isfinite(W.atr14_frac) & (W.atr14_frac > 1e-6), W.atr14_frac, np.nan)

    rng = np.maximum(ah - al, 1e-8)
    body = np.abs(ac - ao)
    bh = np.maximum(ao, ac)
    bl = np.minimum(ao, ac)
    ush = ah - bh
    lsh = bl - al

    # Group A — Bulkowski Continuous Candle Geometry & Climax (3B.5)
    med_rng_22 = pd.Series(rng).shift(1).rolling(22, min_periods=10).median().values
    mean_rng_22 = pd.Series(rng).shift(1).rolling(22, min_periods=10).mean().values
    med_body_22 = pd.Series(body).shift(1).rolling(22, min_periods=10).median().values
    mean_ush_6 = pd.Series(ush).shift(1).rolling(6, min_periods=4).mean().values
    mean_lsh_6 = pd.Series(lsh).shift(1).rolling(6, min_periods=4).mean().values

    bk_range_ratio_22 = np.clip(rng / np.maximum(med_rng_22, 1e-8), 0.0, 5.0)
    bk_body_ratio_22 = np.clip(body / np.maximum(med_body_22, 1e-8), 0.0, 5.0)

    prev3_max_h = pd.Series(ah).shift(1).rolling(3, min_periods=3).max().values
    prev3_min_l = pd.Series(al).shift(1).rolling(3, min_periods=3).min().values
    climax_size = rng > 1.46 * mean_rng_22
    bk_climax_146_hi = np.where(climax_size & (ah > prev3_max_h), 1.0, 0.0)
    bk_climax_146_lo = np.where(climax_size & (al < prev3_min_l), 1.0, 0.0)

    bk_ushadow_ratio_6 = np.clip(ush / np.maximum(mean_ush_6, 1e-8), 0.0, 5.0)
    bk_lshadow_ratio_6 = np.clip(lsh / np.maximum(mean_lsh_6, 1e-8), 0.0, 5.0)
    bk_bar_clv = np.clip((ac - al) / rng, 0.0, 1.0)

    # Group B — Bulkowski Trend, 252-Day Range & Confirmation (3B.5 + 5B.37)
    ema50 = pd.Series(ac).ewm(span=50, adjust=False).mean().values
    sma200 = pd.Series(ac).rolling(200, min_periods=120).mean().values
    sma5 = pd.Series(ac).rolling(5, min_periods=5).mean().values

    bk_dist_ema50_atr = np.clip((ac - ema50) / atr, -6.0, 6.0)
    bk_below_ema50 = np.where(np.isfinite(ema50) & (ac < ema50), 1.0, 0.0)

    hi_252 = pd.Series(ah).rolling(252, min_periods=60).max().values
    lo_252 = pd.Series(al).rolling(252, min_periods=60).min().values
    bk_pos_252d = np.clip((ac - lo_252) / np.maximum(hi_252 - lo_252, 1e-8), 0.0, 1.0)
    bk_in_low_third_252d = np.where(np.isfinite(bk_pos_252d) & (bk_pos_252d < (1.0 / 3.0)), 1.0, 0.0)

    mean_vol_21 = pd.Series(vol).shift(1).rolling(21, min_periods=10).mean().values
    bk_rvol_21 = np.clip(vol / np.maximum(mean_vol_21, 1.0), 0.0, 5.0)

    prev_c_off = _shift(W.c_official, 1)
    prev_atr_act = _shift(W.atr14_adj / W.fac, 1)
    bk_gap_atr = np.clip((W.o_eff - prev_c_off) / np.maximum(prev_atr_act, 1e-8), -4.0, 4.0)

    ret_5d = ac / _shift(ac, 5) - 1.0
    prim_sign = np.where(ac >= sma200, 1.0, -1.0)
    bk_primary_x_pullback = np.clip(prim_sign * (-ret_5d / atr_f), -6.0, 6.0)

    # Group C — Bulkowski 25 Patterns (4B.54)
    fires, bk_pat_height_atr = detect_bulkowski_25_patterns(W)
    bull_score = np.zeros(n, dtype=float)
    bear_score = np.zeros(n, dtype=float)
    firing_names: List[str] = [""] * n
    for name, emp_dir, emp_acc, _ in BULKOWSKI_25_SPEC:
        wt = max(0.0, emp_acc - 0.50)
        m = fires[name]
        if emp_dir > 0:
            bull_score += np.where(m, wt, 0.0)
        else:
            bear_score += np.where(m, wt, 0.0)
        for idx in np.where(m)[0]:
            tag = f"{name}({'+' if emp_dir > 0 else '-'})"
            firing_names[idx] = f"{firing_names[idx]}|{tag}" if firing_names[idx] else tag

    bk_pat_bull_score = np.clip(bull_score, 0.0, 1.5)
    bk_pat_bear_score = np.clip(bear_score, 0.0, 1.5)
    bk_pat_net_dir = bk_pat_bull_score - bk_pat_bear_score

    prev_pat_dir = np.sign(_shift(bk_pat_net_dir, 1))
    prev_pat_dir = np.where(np.isfinite(prev_pat_dir), prev_pat_dir, 0.0)
    bk_gap_conf_82 = prev_pat_dir * np.clip(bk_gap_atr, -2.0, 2.0)

    bk_brk_vol_conf_91 = np.where(
        (ac > prev3_max_h) & (bk_rvol_21 > 1.0),
        1.0,
        np.where((ac < prev3_min_l) & (bk_rvol_21 > 1.0), -1.0, 0.0),
    )

    # Group D — Core L1/L2/L3/L4 Daily Swing Context (12 features)
    l1_above_sma200 = np.where(np.isfinite(sma200) & (ac > sma200), 1.0, 0.0)
    l1_dist_sma200_atr = np.clip((ac - sma200) / atr, -10.0, 10.0)
    l1_dist_sma5_atr = np.clip((ac - sma5) / atr, -5.0, 5.0)
    l1_ret_1d_atr = np.clip((ac / _shift(ac, 1) - 1.0) / atr_f, -5.0, 5.0)
    l1_ret_5d_atr = np.clip(ret_5d / (atr_f * math.sqrt(5.0)), -5.0, 5.0)
    l1_ret_20d_atr = np.clip((ac / _shift(ac, 20) - 1.0) / (atr_f * math.sqrt(20.0)), -5.0, 5.0)
    l1_atr14_pct_rank_252 = _rolling_pct_rank(atr_f, window=252, min_periods=60)

    rv5 = pd.Series(W.rtr).rolling(5, min_periods=5).std().values
    rv20 = pd.Series(W.rtr).rolling(20, min_periods=15).std().values
    l1_rv_ratio_5_20 = np.clip(rv5 / np.maximum(rv20, 1e-6), 0.0, 4.0)

    # Causal 10-day Kaufman efficiency ratio (for HMM regime input)
    abs_chg_1 = np.abs(ac - _shift(ac, 1))
    path_10 = pd.Series(abs_chg_1).rolling(10, min_periods=10).sum().values
    l1_kaufman_er_10 = np.clip(np.abs(ac - _shift(ac, 10)) / np.maximum(path_10, 1e-8), 0.0, 1.0)

    l4_vix_prev = W.vix_prev.copy()
    l4_vix_pct252_prev = _rolling_pct_rank(l4_vix_prev, window=252, min_periods=60)

    rsi2 = _wilder_rsi(ac, period=2)
    l4_cum_rsi2 = 0.5 * (rsi2 + _shift(rsi2, 1))

    cs_raw = _corwin_schultz_spread(ah, al)
    cs_med60 = pd.Series(cs_raw).shift(1).rolling(60, min_periods=20).median().values
    l3_cs_spread_rel = np.clip(cs_raw / np.maximum(cs_med60, 1e-5), 0.0, 5.0)

    df = pd.DataFrame(
        dict(
            day_idx=np.arange(n, dtype=int),
            date=W.dates,
            year=W.yr,
            # Group A
            BK_range_ratio_22=bk_range_ratio_22,
            BK_body_ratio_22=bk_body_ratio_22,
            BK_climax_146_hi=bk_climax_146_hi,
            BK_climax_146_lo=bk_climax_146_lo,
            BK_ushadow_ratio_6=bk_ushadow_ratio_6,
            BK_lshadow_ratio_6=bk_lshadow_ratio_6,
            BK_bar_clv=bk_bar_clv,
            # Group B
            BK_dist_ema50_atr=bk_dist_ema50_atr,
            BK_below_ema50=bk_below_ema50,
            BK_pos_252d=bk_pos_252d,
            BK_in_low_third_252d=bk_in_low_third_252d,
            BK_rvol_21=bk_rvol_21,
            BK_gap_atr=bk_gap_atr,
            BK_primary_x_pullback=bk_primary_x_pullback,
            # Group C
            BK_pat_bull_score=bk_pat_bull_score,
            BK_pat_bear_score=bk_pat_bear_score,
            BK_pat_net_dir=bk_pat_net_dir,
            BK_pat_height_atr=bk_pat_height_atr,
            BK_gap_conf_82=bk_gap_conf_82,
            BK_brk_vol_conf_91=bk_brk_vol_conf_91,
            # Group D
            L1_above_sma200=l1_above_sma200,
            L1_dist_sma200_atr=l1_dist_sma200_atr,
            L1_dist_sma5_atr=l1_dist_sma5_atr,
            L1_ret_1d_atr=l1_ret_1d_atr,
            L1_ret_5d_atr=l1_ret_5d_atr,
            L1_ret_20d_atr=l1_ret_20d_atr,
            L1_atr14_pct_rank_252=l1_atr14_pct_rank_252,
            L1_rv_ratio_5_20=l1_rv_ratio_5_20,
            L4_vix_prev=l4_vix_prev,
            L4_vix_pct252_prev=l4_vix_pct252_prev,
            L4_cum_rsi2=l4_cum_rsi2,
            L3_cs_spread_rel=l3_cs_spread_rel,
            # Extra HMM input + journal metadata
            L1_kaufman_er_10=l1_kaufman_er_10,
            L3_cs_bp=cs_raw * 10000.0,
            BK_firing_patterns=firing_names,
        )
    )
    return df, fires


class DailyBulkowskiSnapshotProvider(MinuteInputProvider):
    """Strictly causal L1-L4 snapshot provider for MinuteReplayEngine L1-L9 journaling.

    - At MOO (09:30 open) and intraday BARs: serves strictly day t - 1's closing snapshot
      (zero same-day close lookahead!).
    - At MOC (16:00 close) and HALF_DAY close: serves day t's closing snapshot (known at close).
    """

    def __init__(self, W: MarketWorld, daily_df: pd.DataFrame):
        self.W = W
        self.df = daily_df

    def get_snapshot(self, day_idx: int, minute: int, phase: str) -> Dict[str, Any]:
        idx = day_idx if phase in ("MOC", "HALF_DAY") else max(0, day_idx - 1)
        row = self.df.iloc[idx]
        above200 = float(row["L1_above_sma200"])
        dist50 = float(row["BK_dist_ema50_atr"])
        if above200 > 0.5 and dist50 > 0.0:
            regime = "UP"
        elif above200 < 0.5 and dist50 < 0.0:
            regime = "DOWN"
        else:
            regime = "SHAKING"
        return dict(
            L1_regime=regime,
            L1_vix_prev=float(row["L4_vix_prev"]),
            L1_atr14_pct=round(float(self.W.atr14_frac[idx]) * 100.0, 4) if np.isfinite(self.W.atr14_frac[idx]) else np.nan,
            L2_dist_support_atr=float(row["BK_pos_252d"]),
            L3_relvol=float(row["BK_rvol_21"]),
            L3_cs_spread_bp=float(row["L3_cs_bp"]),
            L4_setup=str(row["BK_firing_patterns"]) or "NONE",
            BK_pat_net_dir=float(row["BK_pat_net_dir"]),
            BK_gap_conf_82=float(row["BK_gap_conf_82"]),
            BK_range_ratio_22=float(row["BK_range_ratio_22"]),
        )
