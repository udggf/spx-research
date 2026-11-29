r"""Wave 1B Standalone Causal Minute Feature Builder (Dalton AMT + AFML + L3d/L3e Flow).

Builds a standalone, strictly causal `(date, minute)` parquet over ALL 2016-2023 bars
(including half-days up to their actual close; zero EOD day-dropping; 2024+ SEALED):
  - Dalton Market Profile / Auction Market Theory (`L1_dalton_*`, `L2_dalton_*`, `L3_dalton_*`)
    following BOOKS2_L1_L2_L3_dalton_market_profile.md Part IV
  - Expanding/fixed-window AFML microstructure (`L3_afml_*`: FFD(0.35), Corwin-Schultz,
    Roll, Amihud, Kaufman ER, bulk-volume VPIN proxy, causal rolling entropy)
  - Causal Momentum & Volume Flow (`L3d_*`, `L3e_*`: RSI, MACD, Grimes 3/10/16, session VWAP,
    CMF, OBV z-score, and TRUE volume-weighted Weis Wave)
  - Strictly 1-day-lagged VIX & causal volatility/halt flags (`L1_vol_*`, `L0_*`)

Outputs in D:\0dte\ibkr_analysis\anatomy\antigravity_replay\:
  1. wave1b_dalton_afml_flow_v1.parquet          (2016-01-04 .. 2023-12-29)
  2. wave1b_dalton_afml_flow_cut2020_v1.parquet  (built strictly on <= 2020-12-31)
  3. WAVE1B_COLUMNS_v1.md                        (column dictionary with exact 'known at' rules)
  4. Runs internal 0-diff truncation look-ahead check across ALL columns <= 2020-12-23.
"""
from __future__ import annotations

import math
import os
import sys
import time
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANATOMY_DIR = os.path.dirname(_THIS_DIR)
if _ANATOMY_DIR not in sys.path:
    sys.path.insert(0, _ANATOMY_DIR)

from antigravity_replay.market_data import (  # noqa: E402
    DEFAULT_DAILY_PATH,
    DEFAULT_DIV_PATH,
    DEFAULT_PANEL_PATH,
    DEFAULT_VIX_PATH,
    _assert_not_sealed,
)

# Column metadata registry: col -> (group, dtype, known_at, description)
COL_DOCS: List[Tuple[str, str, str, str]] = []


def _doc(col: str, grp: str, dt: str, known_at: str, desc: str) -> None:
    COL_DOCS.append((col, grp, dt, known_at, desc))


def _wilder_rsi(x: np.ndarray, p: int) -> np.ndarray:
    s = pd.Series(x, dtype=float)
    d = s.diff()
    u = d.clip(lower=0.0).ewm(alpha=1.0 / p, adjust=False).mean()
    dn = (-d.clip(upper=0.0)).ewm(alpha=1.0 / p, adjust=False).mean()
    return (100.0 * u / (u + dn).replace(0.0, np.nan)).values


def _ffd_weights(d: float = 0.35, width: int = 50) -> np.ndarray:
    w = [1.0]
    for k in range(1, width):
        w.append(-w[-1] * (d - k + 1.0) / k)
    return np.array(w[::-1], dtype=float)


def _apply_ffd(x: np.ndarray, d: float = 0.35, width: int = 50) -> np.ndarray:
    """Strictly causal fixed-width fractional differentiation (fixed d & weights -> zero fit leak)."""
    w = _ffd_weights(d, width)
    out = np.full(len(x), np.nan, dtype=float)
    if len(x) < width:
        return out
    # Vectorized convolution (valid mode starts at index width-1 -> strictly causal!)
    conv = np.convolve(np.nan_to_num(x, nan=0.0), w[::-1], mode="valid")
    # Mask anywhere a NaN appeared inside the window
    isnan_win = np.convolve(np.isnan(x).astype(float), np.ones(width), mode="valid") > 0
    conv[isnan_win] = np.nan
    out[width - 1:] = conv
    return out


def _corwin_schultz_bp(h: np.ndarray, l: np.ndarray, win: int = 20) -> np.ndarray:
    """Causal Corwin-Schultz (2012) high-low spread estimator in basis points."""
    hl = np.log(np.maximum(h, 1e-8) / np.maximum(l, 1e-8))
    beta = hl ** 2 + np.r_[np.nan, hl[:-1] ** 2]
    h2 = np.maximum(h, np.r_[np.nan, h[:-1]])
    l2 = np.minimum(l, np.r_[np.nan, l[:-1]])
    gamma = np.log(np.maximum(h2, 1e-8) / np.maximum(l2, 1e-8)) ** 2
    den = 3.0 - 2.0 * math.sqrt(2.0)
    alpha = (np.sqrt(2.0 * beta) - np.sqrt(beta)) / den - np.sqrt(gamma / den)
    alpha = np.maximum(alpha, 0.0)
    spread = 2.0 * (np.exp(alpha) - 1.0) / (1.0 + np.exp(alpha))
    return pd.Series(spread * 1e4).rolling(win, min_periods=max(5, win // 2)).mean().values


def _kaufman_er(c: np.ndarray, win: int = 10) -> np.ndarray:
    s = pd.Series(c, dtype=float)
    direction = (s - s.shift(win)).abs()
    volatility = s.diff().abs().rolling(win).sum()
    return (direction / volatility.replace(0.0, np.nan)).values


def _roll_spread_bp(c: np.ndarray, win: int = 20) -> np.ndarray:
    dc = np.r_[np.nan, np.diff(c)]
    s0 = pd.Series(dc)
    s1 = s0.shift(1)
    cov = s0.rolling(win, min_periods=max(5, win // 2)).cov(s1).values
    sp = 2.0 * np.sqrt(np.maximum(-cov, 0.0)) / np.maximum(c, 1e-8) * 1e4
    return sp


def _weis_wave_volume(c: np.ndarray, v: np.ndarray, rev_thresh: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Causal volume-weighted Weis Wave (true book version using volume, zero future pivots).

    Tracks cumulative wave volume in current direction (+1 up, -1 down). Flips direction
    causally when price reverses by >= rev_thresh from the running wave extreme.
    """
    n = len(c)
    w_dir = np.zeros(n, dtype=np.int8)
    w_vol = np.zeros(n, dtype=float)
    if n == 0:
        return w_dir, w_vol

    cur_dir = 1
    ext_px = c[0]
    cum_v = v[0]
    w_dir[0] = cur_dir
    w_vol[0] = cum_v
    for i in range(1, n):
        px = c[i]
        th = rev_thresh[i] if np.isfinite(rev_thresh[i]) and rev_thresh[i] > 0 else 0.0
        if cur_dir > 0:
            if px >= ext_px:
                ext_px = px
                cum_v += v[i]
            elif (ext_px - px) >= th and th > 0:
                cur_dir = -1
                ext_px = px
                cum_v = v[i]
            else:
                cum_v += v[i]
        else:
            if px <= ext_px:
                ext_px = px
                cum_v += v[i]
            elif (px - ext_px) >= th and th > 0:
                cur_dir = 1
                ext_px = px
                cum_v = v[i]
            else:
                cum_v += v[i]
        w_dir[i] = cur_dir
        w_vol[i] = cum_v * cur_dir
    return w_dir, w_vol


def _tpo_profile_70(highs_30m: np.ndarray, lows_30m: np.ndarray, tick: float = 0.05) -> Tuple[float, float, float, int, int, float]:
    """Dalton exact stepwise 70% TPO Value Area (Method 2B.1) over 30m periods.

    Returns: (poc, vah, val, sell_tail_tpos, buy_tail_tpos, tpo_imbalance)
    """
    valid = np.isfinite(highs_30m) & np.isfinite(lows_30m)
    if not valid.any():
        return np.nan, np.nan, np.nan, 0, 0, np.nan
    hs = highs_30m[valid]
    ls = lows_30m[valid]
    lo_g = math.floor(float(np.min(ls)) / tick)
    hi_g = math.ceil(float(np.max(hs)) / tick)
    n_bins = hi_g - lo_g + 1
    if n_bins <= 0 or n_bins > 20000:
        mid = 0.5 * (float(np.max(hs)) + float(np.min(ls)))
        return mid, float(np.max(hs)), float(np.min(ls)), 0, 0, 0.0

    counts = np.zeros(n_bins, dtype=np.int32)
    for h_val, l_val in zip(hs, ls):
        i0 = max(0, int(round(l_val / tick)) - lo_g)
        i1 = min(n_bins - 1, int(round(h_val / tick)) - lo_g)
        counts[i0:i1 + 1] += 1

    tot = int(counts.sum())
    if tot == 0:
        return np.nan, np.nan, np.nan, 0, 0, np.nan

    # POC = longest TPO row closest to midpoint of range
    max_c = int(counts.max())
    cands = np.where(counts == max_c)[0]
    mid_bin = 0.5 * (n_bins - 1)
    poc_i = int(cands[np.argmin(np.abs(cands - mid_bin))])

    # Stepwise dual-price 70% VA expansion (Method 2B.1)
    lo_i = hi_i = poc_i
    acc = int(counts[poc_i])
    target = 0.70 * tot
    while acc < target and (lo_i > 0 or hi_i < n_bins - 1):
        up_sum = int(counts[hi_i + 1:min(n_bins, hi_i + 3)].sum()) if hi_i + 1 < n_bins else -1
        dn_sum = int(counts[max(0, lo_i - 2):lo_i].sum()) if lo_i > 0 else -1
        if up_sum >= dn_sum and hi_i + 1 < n_bins:
            step_hi = min(n_bins - 1, hi_i + 2)
            acc += int(counts[hi_i + 1:step_hi + 1].sum())
            hi_i = step_hi
        elif lo_i > 0:
            step_lo = max(0, lo_i - 2)
            acc += int(counts[step_lo:lo_i].sum())
            lo_i = step_lo
        else:
            break

    # Single-print tails at top (selling tail) and bottom (buying tail)
    sell_tail = 0
    for k in range(n_bins - 1, poc_i, -1):
        if counts[k] == 1:
            sell_tail += 1
        else:
            break
    buy_tail = 0
    for k in range(0, poc_i):
        if counts[k] == 1:
            buy_tail += 1
        else:
            break

    # Body-of-profile TPO imbalance (excluding single-print tails, Method 3B.2)
    top_end = n_bins - sell_tail
    bot_start = buy_tail
    tpo_above = int(counts[poc_i + 1:top_end].sum()) if poc_i + 1 < top_end else 0
    tpo_below = int(counts[bot_start:poc_i].sum()) if bot_start < poc_i else 0
    denom = tpo_above + tpo_below
    tpo_imb = float((tpo_above - tpo_below) / denom) if denom > 0 else 0.0

    poc_px = (lo_g + poc_i) * tick
    vah_px = (lo_g + hi_i) * tick
    val_px = (lo_g + lo_i) * tick
    return poc_px, vah_px, val_px, sell_tail, buy_tail, tpo_imb


def _compute_daily_context(cut: str) -> pd.DataFrame:
    """Compute strictly 1-day-lagged daily VIX, ATR14, RV ratio, FFD(0.35), RSI(2), CS spread."""
    S = pd.read_csv(DEFAULT_DAILY_PATH)
    S["date"] = S["date"].astype(str).str[:10]
    S = S[(S["date"] >= "2015-01-01") & (S["date"] <= cut)].reset_index(drop=True)
    n = len(S)
    h, l, c = S["high"].values.astype(float), S["low"].values.astype(float), S["close"].values.astype(float)

    dv = pd.read_csv(DEFAULT_DIV_PATH)
    dv["ex_date"] = dv["ex_date"].astype(str).str[:10]
    dv = dv[dv["ex_date"] <= cut]
    Dv = np.zeros(n, dtype=float)
    for e, a in zip(dv["ex_date"].values, dv["amount"].values):
        k = int(np.searchsorted(S["date"].values, e))
        if k < n:
            Dv[k] += float(a)
    tr = np.empty(n, dtype=float)
    tr[0] = c[0]
    for k in range(1, n):
        tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
    fac = tr / c
    ah, al, ac = h * fac, l * fac, c * fac

    pc = np.r_[np.nan, ac[:-1]]
    trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))
    atr14_actual = pd.Series(trr).rolling(14).mean().values / fac
    rtr = ac / pc - 1.0
    rv5 = pd.Series(rtr).rolling(5).std().values
    rv20 = pd.Series(rtr).rolling(20).std().values
    rv_ratio = rv5 / np.maximum(rv20, 1e-8)

    # VIX strictly lagged 1 full trading day (CBOE VIX closes 16:15 ET!)
    V = pd.read_csv(DEFAULT_VIX_PATH)
    V["d"] = pd.to_datetime(V["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    V = V[V["d"] <= cut]
    vix = V.set_index("d")["CLOSE"].reindex(S["date"]).ffill().values.astype(float)
    vix_ewma = pd.Series(vix).ewm(alpha=0.05, adjust=False).mean().values
    vix_pct1y = pd.Series(vix).rolling(252, min_periods=60).rank(pct=True).values

    # Daily AFML & momentum (all lagged 1 full day when broadcast to intraday minute rows!)
    ffd_d = _apply_ffd(np.log(np.maximum(ac, 1e-8)), d=0.35, width=50)
    cs_d = _corwin_schultz_bp(ah, al, win=20)
    er_d = _kaufman_er(ac, win=10)
    rsi2_d = _wilder_rsi(ac, 2)

    # Daily Dalton 1-TF state ending on day t (strictly lagged 1 day for intraday day t+1)
    # +1 if h[t] > h[t-1] and l[t] >= l[t-1]; -1 if l[t] < l[t-1] and h[t] <= h[t-1]; else 0
    tf1_d = np.zeros(n, dtype=np.int8)
    for k in range(1, n):
        if ah[k] > ah[k - 1] and al[k] >= al[k - 1]:
            tf1_d[k] = 1
        elif al[k] < al[k - 1] and ah[k] <= ah[k - 1]:
            tf1_d[k] = -1

    # Lag every single daily series by 1 full trading day so it is 100% known at 09:30 of day t!
    def _lag1(arr: np.ndarray) -> np.ndarray:
        out = np.full(n, np.nan, dtype=float)
        out[1:] = arr[:-1]
        return out

    return pd.DataFrame(
        dict(
            date=S["date"].values,
            prev_close_official=_lag1(c),
            prev_high_daily=_lag1(h),
            prev_low_daily=_lag1(l),
            prev_atr14=_lag1(atr14_actual),
            L1_vol_vix_prev=_lag1(vix),
            L1_vol_vix_ewma_ratio_prev=_lag1(vix / np.maximum(vix_ewma, 1e-6)),
            L1_vol_vix_pct_1y_prev=_lag1(vix_pct1y),
            L1_vol_rv_ratio_prev=_lag1(rv_ratio),
            L1_dalton_daily_1tf_prev=_lag1(tf1_d),
            L3_afml_ffd_logc_daily_prev=_lag1(ffd_d),
            L3_afml_corwin_schultz_daily_prev=_lag1(cs_d),
            L3_afml_kaufman_er_daily_prev=_lag1(er_d),
            L3d_rsi2_daily_prev=_lag1(rsi2_d),
        )
    )


def _resample_completed_htf(
    df: pd.DataFrame,
    period_min: int,
    prefix: str,
) -> pd.DataFrame:
    """Compute completed-bar HTF features (15m or 1h) mapped ONLY onto completed bar closes & forward-filled.

    Strict causality rule:
    - A 15m bar spans [570..584] (closes at m=584), [585..599] (closes at m=599), etc.
    - A 1h bar matches context_lib.TF_ENDS['1h']: ends at m = 570 + {59,119,179,239,299,359,389}.
    - Features appear ONLY at the bar's closing minute and stay constant until the next bar closes!
    """
    d_arr = df["date"].values
    m_arr = df["minute"].values
    if period_min == 15:
        bar_id = (m_arr - 570) // 15
        bar_end_m = 570 + (bar_id + 1) * 15 - 1
    elif period_min == 60:
        # Match context_lib: 60m bars end at k = 59, 119, 179, 239, 299, 359, and final 30m at 389
        k = m_arr - 570
        bar_id = np.minimum(k // 60, 6)
        end_lookup = np.array([570 + 59, 570 + 119, 570 + 179, 570 + 239, 570 + 299, 570 + 359, 570 + 389])
        bar_end_m = end_lookup[bar_id]
    else:
        raise ValueError(period_min)

    tmp = pd.DataFrame(
        dict(
            date=d_arr,
            bar_id=bar_id,
            end_m=bar_end_m,
            minute=m_arr,
            open=df["open"].values,
            high=df["high"].values,
            low=df["low"].values,
            close=df["close"].values,
            volume=df["volume"].values,
        )
    )
    agg = (
        tmp.groupby(["date", "bar_id"], sort=False)
        .agg(
            open=("open", "first"),
            high=("high", "max"),
            low=("low", "min"),
            close=("close", "last"),
            volume=("volume", "sum"),
            last_m=("minute", "max"),
            end_m=("end_m", "first"),
        )
        .reset_index()
    )
    # Only bars that ACTUALLY reached their closing minute are completed!
    # (On half-days ending at m=780, the last partial bar is NOT falsely treated as a full completed 1h bar)
    completed = agg[agg["last_m"] == agg["end_m"]].reset_index(drop=True)

    bh = completed["high"].values
    bl = completed["low"].values
    bc = completed["close"].values
    bv = completed["volume"].values

    feats = pd.DataFrame(dict(date=completed["date"].values, minute=completed["end_m"].values))
    if period_min == 15:
        feats["L3_afml_corwin_schultz_15m"] = _corwin_schultz_bp(bh, bl, win=20)
        feats["L3_afml_kaufman_er_15m"] = _kaufman_er(bc, win=10)
        feats["L3_afml_roll_spread_15m"] = _roll_spread_bp(bc, win=20)
        ret15 = np.r_[np.nan, np.diff(bc) / np.maximum(bc[:-1], 1e-8)]
        dvol15 = np.maximum(bc * bv, 1.0)
        feats["L3_afml_amihud_15m"] = pd.Series(np.abs(ret15) / dvol15 * 1e9).rolling(20, min_periods=5).mean().values
        # Signed volume imbalance on 15m bars
        sgn = np.sign(np.r_[0.0, np.diff(bc)])
        sv = pd.Series(sgn * bv).rolling(20, min_periods=5).sum()
        tv = pd.Series(bv).rolling(20, min_periods=5).sum().replace(0.0, np.nan)
        feats["L3_afml_signed_vol_imb_15m"] = (sv / tv).values

        feats["L3d_rsi14_15m"] = _wilder_rsi(bc, 14)
        ema12 = pd.Series(bc).ewm(span=12, adjust=False).mean()
        ema26 = pd.Series(bc).ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        feats["L3d_macd_hist_15m"] = (macd - macd.ewm(span=9, adjust=False).mean()).values
        # Adam Grimes 3/10/16 SMA MACD (Method 5B.10)
        g_fast = pd.Series(bc).rolling(3).mean() - pd.Series(bc).rolling(10).mean()
        g_sig = g_fast.rolling(16).mean()
        feats["L3d_grimes_3_10_16_15m"] = (g_fast - g_sig).values

        # CMF(20) & OBV z-score(20)
        mfm = np.where(bh > bl, ((bc - bl) - (bh - bc)) / (bh - bl), 0.0)
        mfv = mfm * bv
        feats["L3e_cmf20_15m"] = (
            pd.Series(mfv).rolling(20, min_periods=5).sum()
            / pd.Series(bv).rolling(20, min_periods=5).sum().replace(0.0, np.nan)
        ).values
        obv_step = sgn * bv
        obv_s = pd.Series(obv_step)
        feats["L3e_obv_z20_15m"] = (
            (obv_s - obv_s.rolling(20, min_periods=5).mean())
            / obv_s.rolling(20, min_periods=5).std().replace(0.0, np.nan)
        ).values

        # Volume-weighted Weis Wave on 15m bars (reversal threshold = 0.25 * ATR14_15m)
        pc = np.r_[np.nan, bc[:-1]]
        tr15 = np.maximum(bh - bl, np.maximum(np.abs(bh - pc), np.abs(bl - pc)))
        atr15 = pd.Series(tr15).rolling(14, min_periods=5).mean().values
        _, wv15 = _weis_wave_volume(bc, bv, 0.25 * atr15)
        # Normalize by trailing 20-bar median 15m volume so stationary across 2016-23
        vmed15 = pd.Series(bv).rolling(20, min_periods=5).median().shift(1).values
        feats["L3e_weis_wave_vol_15m"] = wv15 / np.maximum(vmed15, 1.0)
    else:
        feats["L3_afml_kaufman_er_1h"] = _kaufman_er(bc, win=10)
        feats["L3d_rsi14_1h"] = _wilder_rsi(bc, 14)
        ema12 = pd.Series(bc).ewm(span=12, adjust=False).mean()
        ema26 = pd.Series(bc).ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        feats["L3d_macd_hist_1h"] = (macd - macd.ewm(span=9, adjust=False).mean()).values

    # Merge onto minute rows and forward-fill chronologically (never backward-fill!)
    merged = df[["date", "minute"]].merge(feats, on=["date", "minute"], how="left")
    feat_cols = [c for c in feats.columns if c not in ("date", "minute")]
    merged[feat_cols] = merged[feat_cols].ffill()
    return merged[feat_cols]


def build_wave1b(cut: str = "2023-12-31") -> pd.DataFrame:
    """Build complete Wave 1B causal minute matrix strictly cut at `cut`."""
    _assert_not_sealed(DEFAULT_PANEL_PATH, cut)
    t0 = time.time()

    # 1. Load raw 1-minute panel strictly <= cut (keep ALL days, including half-days!)
    P = pd.read_parquet(DEFAULT_PANEL_PATH)
    P["date"] = P["d"].astype(str)
    P["minute"] = P["m"].astype(np.int32)
    P = P[(P["date"] >= "2016-01-01") & (P["date"] <= cut)].sort_values(["date", "minute"]).reset_index(drop=True)
    n_rows = len(P)

    # Causal halt / zero-vol forward-fill flag (strictly uses bar t and bar t-1 only)
    same_px = (P["close"].values == np.r_[np.nan, P["close"].values[:-1]]) & (
        P["date"].values == np.concatenate([[""], P["date"].values[:-1]])
    )
    is_halt_ffill = ((P["volume"].values == 0.0) & same_px).astype(np.int8)

    # 2. Daily context (ALL strictly lagged 1 full trading day!)
    daily_ctx = _compute_daily_context(cut)
    daily_map = daily_ctx.set_index("date")

    # Join daily lagged context onto every minute row
    out = pd.DataFrame(dict(date=P["date"].values, minute=P["minute"].values))
    out["L0_is_halt_ffill"] = is_halt_ffill
    for c in [
        "L1_vol_vix_prev",
        "L1_vol_vix_ewma_ratio_prev",
        "L1_vol_vix_pct_1y_prev",
        "L1_vol_rv_ratio_prev",
        "L1_dalton_daily_1tf_prev",
        "L3_afml_ffd_logc_daily_prev",
        "L3_afml_corwin_schultz_daily_prev",
        "L3_afml_kaufman_er_daily_prev",
        "L3d_rsi2_daily_prev",
    ]:
        out[c] = P["date"].map(daily_map[c]).values.astype(np.float32)

    prev_close_arr = P["date"].map(daily_map["prev_close_official"]).values.astype(float)
    prev_high_arr = P["date"].map(daily_map["prev_high_daily"]).values.astype(float)
    prev_low_arr = P["date"].map(daily_map["prev_low_daily"]).values.astype(float)
    prev_atr_arr = P["date"].map(daily_map["prev_atr14"]).values.astype(float)
    prev_atr_safe = np.where(np.isfinite(prev_atr_arr) & (prev_atr_arr > 1e-6), prev_atr_arr, np.nan)

    # 3. Dalton Market Profile (Day-by-day chronological walk -> strictly zero future lookahead!)
    # Pre-allocate arrays
    d_prev_poc = np.full(n_rows, np.nan, dtype=np.float32)
    d_prev_vah = np.full(n_rows, np.nan, dtype=np.float32)
    d_prev_val = np.full(n_rows, np.nan, dtype=np.float32)
    d_prev_va_w = np.full(n_rows, np.nan, dtype=np.float32)
    d_va_mig = np.zeros(n_rows, dtype=np.int8)
    d_bracket_days = np.zeros(n_rows, dtype=np.int16)
    d_prev_poor_hi = np.zeros(n_rows, dtype=np.int8)
    d_prev_poor_lo = np.zeros(n_rows, dtype=np.int8)
    d_poor_hi_5d = np.zeros(n_rows, dtype=np.int8)
    d_poor_lo_5d = np.zeros(n_rows, dtype=np.int8)
    d_prev_day_type = np.full(n_rows, -1, dtype=np.int8)
    d_open_rel_va = np.zeros(n_rows, dtype=np.int8)
    d_rth_gap_atr = np.full(n_rows, np.nan, dtype=np.float32)
    d_on_inv_atr = np.full(n_rows, np.nan, dtype=np.float32)

    d_ib_hi = np.full(n_rows, np.nan, dtype=np.float32)
    d_ib_lo = np.full(n_rows, np.nan, dtype=np.float32)
    d_ib_w_atr = np.full(n_rows, np.nan, dtype=np.float32)
    d_ib_ext_up = np.zeros(n_rows, dtype=np.float32)
    d_ib_ext_dn = np.zeros(n_rows, dtype=np.float32)
    d_open_type = np.full(n_rows, np.nan, dtype=np.float32)
    d_halfback_dist = np.full(n_rows, np.nan, dtype=np.float32)
    d_rot_factor = np.full(n_rows, np.nan, dtype=np.float32)
    d_intra_1tf = np.zeros(n_rows, dtype=np.int8)
    d_tpo_imb = np.full(n_rows, np.nan, dtype=np.float32)
    d_poc_mig = np.full(n_rows, np.nan, dtype=np.float32)
    d_elongated = np.zeros(n_rows, dtype=np.int8)

    # Also compute live session VWAP & running 5m realized vol cleanly inside the same day loop
    vwap_dist_atr = np.full(n_rows, np.nan, dtype=np.float32)
    vwap_z = np.full(n_rows, np.nan, dtype=np.float32)
    rv_5m_run = np.full(n_rows, np.nan, dtype=np.float32)

    # Group row indices by date
    day_bounds = P.groupby("date", sort=False).indices
    dates_ordered = list(day_bounds.keys())

    # Rolling Dalton state from PRIOR completed days only
    prev_poc = prev_vah = prev_val = np.nan
    prev_sell_tail = prev_buy_tail = 0
    prev_day_type_val = -1
    prev2_vah = prev2_val = np.nan
    bracket_cnt = 0
    poor_hi_hist: List[int] = []
    poor_lo_hist: List[int] = []

    o_all = P["open"].values
    h_all = P["high"].values
    l_all = P["low"].values
    c_all = P["close"].values
    v_all = P["volume"].values
    m_all = P["minute"].values

    for d_str in dates_ordered:
        idxs = day_bounds[d_str]
        i0, i1 = int(idxs[0]), int(idxs[-1]) + 1
        sl = slice(i0, i1)
        m_d = m_all[sl]
        o_d = o_all[sl]
        h_d = h_all[sl]
        l_d = l_all[sl]
        c_d = c_all[sl]
        v_d = v_all[sl]
        atr_p = prev_atr_safe[i0]
        pcl = prev_close_arr[i0]
        ph_d = prev_high_arr[i0]
        pl_d = prev_low_arr[i0]

        # Broadcast strictly prior-day Dalton context across all minutes of today
        if np.isfinite(prev_poc):
            d_prev_poc[sl] = prev_poc
            d_prev_vah[sl] = prev_vah
            d_prev_val[sl] = prev_val
            if np.isfinite(atr_p):
                d_prev_va_w[sl] = (prev_vah - prev_val) / atr_p
            # VA migration (day t-1 vs day t-2)
            if np.isfinite(prev2_vah):
                if prev_val > prev2_vah:
                    mig = 2
                elif prev_vah > prev2_vah and prev_val > prev2_val:
                    mig = 1
                elif prev_vah < prev2_val:
                    mig = -2
                elif prev_vah < prev2_vah and prev_val < prev2_val:
                    mig = -1
                else:
                    mig = 0
                d_va_mig[sl] = mig
            d_bracket_days[sl] = bracket_cnt
            d_prev_poor_hi[sl] = 1 if prev_sell_tail <= 1 else 0
            d_prev_poor_lo[sl] = 1 if prev_buy_tail <= 1 else 0
            d_poor_hi_5d[sl] = sum(poor_hi_hist[-5:])
            d_poor_lo_5d[sl] = sum(poor_lo_hist[-5:])
            d_prev_day_type[sl] = prev_day_type_val

        # Open-based Dalton context (known at 09:30 open o_d[0])
        open0 = float(o_d[0])
        if np.isfinite(atr_p) and np.isfinite(pcl):
            d_on_inv_atr[sl] = (open0 - pcl) / atr_p
        if np.isfinite(atr_p) and np.isfinite(ph_d) and np.isfinite(pl_d):
            if open0 > ph_d:
                d_rth_gap_atr[sl] = (open0 - ph_d) / atr_p
            elif open0 < pl_d:
                d_rth_gap_atr[sl] = (open0 - pl_d) / atr_p
            else:
                d_rth_gap_atr[sl] = 0.0
            if np.isfinite(prev_vah) and np.isfinite(prev_val):
                if open0 > ph_d:
                    d_open_rel_va[sl] = 2
                elif open0 > prev_vah:
                    d_open_rel_va[sl] = 1
                elif open0 < pl_d:
                    d_open_rel_va[sl] = -2
                elif open0 < prev_val:
                    d_open_rel_va[sl] = -1
                else:
                    d_open_rel_va[sl] = 0

        # Live causal running high/low, Halfback, Elongated flag, Session VWAP & 5m RV
        run_hi = np.maximum.accumulate(h_d)
        run_lo = np.minimum.accumulate(l_d)
        halfback = 0.5 * (run_hi + run_lo)
        if np.isfinite(atr_p):
            d_halfback_dist[sl] = (c_d - halfback) / atr_p
            d_elongated[sl] = ((run_hi - run_lo) >= 2.0 * atr_p).astype(np.int8)

        # Running session VWAP
        tp = (h_d + l_d + c_d) / 3.0
        cum_v = np.cumsum(v_d)
        cum_pv = np.cumsum(tp * v_d)
        vwap = np.where(cum_v > 0, cum_pv / np.maximum(cum_v, 1e-8), c_d)
        if np.isfinite(atr_p):
            vwap_dist_atr[sl] = (c_d - vwap) / atr_p
        cum_p2v = np.cumsum((tp ** 2) * v_d)
        v_var = np.maximum(cum_p2v / np.maximum(cum_v, 1e-8) - vwap ** 2, 0.0)
        vwap_z[sl] = np.where(v_var > 1e-10, (c_d - vwap) / np.sqrt(np.maximum(v_var, 1e-10)), 0.0)

        # Causal intraday 5m realized vol up to minute m
        ret1m = np.r_[0.0, np.diff(np.log(np.maximum(c_d, 1e-8)))]
        rv_5m_run[sl] = np.sqrt(np.cumsum(ret1m ** 2) * 252.0)

        # Intraday 30-minute TPO periods (A=0..M=12): strictly causal at completed 30m closes!
        # Period p spans minutes [570 + 30*p .. 570 + 30*p + 29], completes at m = 570 + 30*p + 29
        p_hi = np.full(13, np.nan)
        p_lo = np.full(13, np.nan)
        p_open = np.full(13, np.nan)
        p_close = np.full(13, np.nan)
        p_done = np.zeros(13, dtype=bool)
        for p_idx in range(13):
            m_start = 570 + 30 * p_idx
            m_end = m_start + 29
            mask_p = (m_d >= m_start) & (m_d <= m_end)
            if mask_p.any():
                p_hi[p_idx] = float(h_d[mask_p].max())
                p_lo[p_idx] = float(l_d[mask_p].min())
                p_open[p_idx] = float(o_d[mask_p][0])
                p_close[p_idx] = float(c_d[mask_p][-1])
                if int(m_d[mask_p][-1]) == m_end:
                    p_done[p_idx] = True

        # Initial Balance (A+B) becomes known ONLY at m >= 629 (10:29 close)
        ib_h = ib_l = np.nan
        if p_done[0] and p_done[1]:
            ib_h = max(p_hi[0], p_hi[1])
            ib_l = min(p_lo[0], p_lo[1])
            ib_mask = m_d >= 629
            if ib_mask.any():
                sub_idx = i0 + np.where(ib_mask)[0]
                d_ib_hi[sub_idx] = ib_h
                d_ib_lo[sub_idx] = ib_l
                if np.isfinite(atr_p):
                    d_ib_w_atr[sub_idx] = (ib_h - ib_l) / atr_p
                    d_ib_ext_up[sub_idx] = np.maximum(run_hi[ib_mask] - ib_h, 0.0) / atr_p
                    d_ib_ext_dn[sub_idx] = np.maximum(ib_l - run_lo[ib_mask], 0.0) / atr_p

        # Opening Type (Method 1B.2): known ONLY after A-period completes (m >= 599)
        if p_done[0] and np.isfinite(atr_p):
            a_rng = max(p_hi[0] - p_lo[0], 1e-6)
            # Open-Drive: open within 10% of A-period extreme & closes near opposite extreme
            if (open0 - p_lo[0]) <= 0.10 * a_rng and (p_close[0] - open0) >= 0.60 * a_rng:
                otype = 2.0   # OD Up
            elif (p_hi[0] - open0) <= 0.10 * a_rng and (open0 - p_close[0]) >= 0.60 * a_rng:
                otype = -2.0  # OD Down
            elif (p_close[0] - open0) >= 0.40 * a_rng:
                otype = 1.0   # OTD Up
            elif (open0 - p_close[0]) >= 0.40 * a_rng:
                otype = -1.0  # OTD Down
            else:
                otype = 0.0   # Open-Auction
            d_open_type[i0 + np.where(m_d >= 599)[0]] = otype

        # Causal completed 30-minute updates: Rotation Factor, 30m 1-TF, Running TPO Imbalance, POC Migration
        rf_cum = 0.0
        ib_poc = np.nan
        cur_1tf = 0
        cur_imb = np.nan
        cur_pmig = np.nan
        for p_idx in range(13):
            if not p_done[p_idx]:
                continue
            m_end = 570 + 30 * p_idx + 29
            m_next_end = m_end + 30
            if p_idx >= 1 and p_done[p_idx - 1]:
                # Additive Rotation Factor (Method 3B.3): +1 for HH, -1 for LH, +1 for HL, -1 for LL
                rf_step = (1.0 if p_hi[p_idx] > p_hi[p_idx - 1] else (-1.0 if p_hi[p_idx] < p_hi[p_idx - 1] else 0.0))
                rf_step += (1.0 if p_lo[p_idx] > p_lo[p_idx - 1] else (-1.0 if p_lo[p_idx] < p_lo[p_idx - 1] else 0.0))
                rf_cum += rf_step
                # 30m One-Timeframing
                if p_lo[p_idx] >= p_lo[p_idx - 1] and p_hi[p_idx] > p_hi[p_idx - 1]:
                    cur_1tf = 1
                elif p_hi[p_idx] <= p_hi[p_idx - 1] and p_lo[p_idx] < p_lo[p_idx - 1]:
                    cur_1tf = -1
                else:
                    cur_1tf = 0

            # Running TPO profile at end of completed 30m period (starting from B-period)
            if p_idx >= 1:
                poc_k, _, _, _, _, imb_k = _tpo_profile_70(p_hi[:p_idx + 1], p_lo[:p_idx + 1])
                cur_imb = imb_k
                if p_idx == 1:
                    ib_poc = poc_k
                if np.isfinite(ib_poc) and np.isfinite(poc_k) and np.isfinite(atr_p):
                    cur_pmig = (poc_k - ib_poc) / atr_p

            # Stamp forward from m_end onward (next completed 30m period overwrites from its own m_end;
            # never drops back to NaN if a subsequent 30m bar is incomplete/missing on a halt day)
            seg_mask = m_d >= m_end
            if seg_mask.any():
                sub_idx = i0 + np.where(seg_mask)[0]
                d_rot_factor[sub_idx] = rf_cum
                d_intra_1tf[sub_idx] = cur_1tf
                if np.isfinite(cur_imb):
                    d_tpo_imb[sub_idx] = cur_imb
                if np.isfinite(cur_pmig):
                    d_poc_mig[sub_idx] = cur_pmig

        # End of day: update prior-day Dalton memory for NEXT trading day ONLY
        eod_poc, eod_vah, eod_val, eod_stail, eod_btail, _ = _tpo_profile_70(p_hi, p_lo)
        if np.isfinite(eod_poc):
            if np.isfinite(prev_vah) and np.isfinite(prev_val):
                overlaps = (eod_val <= prev_vah) and (eod_vah >= prev_val)
                bracket_cnt = (bracket_cnt + 1) if overlaps else 1
            else:
                bracket_cnt = 1
            prev2_vah, prev2_val = prev_vah, prev_val
            prev_poc, prev_vah, prev_val = eod_poc, eod_vah, eod_val
            prev_sell_tail, prev_buy_tail = eod_stail, eod_btail
            poor_hi_hist.append(1 if eod_stail <= 1 else 0)
            poor_lo_hist.append(1 if eod_btail <= 1 else 0)

            # Classify EOD Day Type (0=Nontrend, 1=Normal, 2=NormalVar, 3=NeutralCenter, 4=NeutralExt, 5=Trend)
            day_hi, day_lo, day_cl = float(h_d.max()), float(l_d.min()), float(c_d[-1])
            day_rng = max(day_hi - day_lo, 1e-6)
            if np.isfinite(ib_h) and np.isfinite(ib_l):
                ib_w = max(ib_h - ib_l, 1e-6)
                re_up = day_hi > ib_h + 0.05
                re_dn = day_lo < ib_l - 0.05
                mult = day_rng / ib_w
                if not re_up and not re_dn:
                    prev_day_type_val = 0 if (np.isfinite(atr_p) and day_rng < 0.5 * atr_p) else 1
                elif re_up and re_dn:
                    close_pos = (day_cl - day_lo) / day_rng
                    prev_day_type_val = 4 if (close_pos >= 0.85 or close_pos <= 0.15) else 3
                elif mult >= 2.0:
                    prev_day_type_val = 5  # Trend
                else:
                    prev_day_type_val = 2  # Normal Variation
            else:
                prev_day_type_val = 0

    # Assign Dalton columns & live distances to prior-day VA
    out["L2_dalton_prev_poc"] = d_prev_poc
    out["L2_dalton_prev_vah"] = d_prev_vah
    out["L2_dalton_prev_val"] = d_prev_val
    out["L2_dalton_prev_va_width_atr"] = d_prev_va_w
    out["L2_dalton_dist_prev_poc_atr"] = ((c_all - d_prev_poc) / prev_atr_safe).astype(np.float32)
    out["L2_dalton_dist_prev_vah_atr"] = ((c_all - d_prev_vah) / prev_atr_safe).astype(np.float32)
    out["L2_dalton_dist_prev_val_atr"] = ((c_all - d_prev_val) / prev_atr_safe).astype(np.float32)
    out["L2_dalton_va_migration_prev"] = d_va_mig
    out["L2_dalton_bracket_days_prev"] = d_bracket_days
    out["L2_dalton_prev_poor_high"] = d_prev_poor_hi
    out["L2_dalton_prev_poor_low"] = d_prev_poor_lo
    out["L2_dalton_poor_high_5d"] = d_poor_hi_5d
    out["L2_dalton_poor_low_5d"] = d_poor_lo_5d
    out["L1_dalton_prev_day_type"] = d_prev_day_type
    out["L1_dalton_open_rel_prev_va"] = d_open_rel_va
    out["L2_dalton_rth_gap_atr"] = d_rth_gap_atr
    out["L3_dalton_on_inventory_atr"] = d_on_inv_atr
    out["L2_dalton_ib_high"] = d_ib_hi
    out["L2_dalton_ib_low"] = d_ib_lo
    out["L2_dalton_ib_width_atr"] = d_ib_w_atr
    out["L2_dalton_ib_ext_up_atr"] = d_ib_ext_up
    out["L2_dalton_ib_ext_dn_atr"] = d_ib_ext_dn
    out["L1_dalton_open_type"] = d_open_type
    out["L2_dalton_halfback_dist_atr"] = d_halfback_dist
    out["L3_dalton_rot_factor_30m"] = d_rot_factor
    out["L1_dalton_intraday_1tf_30m"] = d_intra_1tf
    out["L3_dalton_tpo_imb_30m"] = d_tpo_imb
    out["L3_dalton_poc_migration_30m"] = d_poc_mig
    out["L3_dalton_elongated_flag"] = d_elongated

    out["L3d_vwap_dist_atr_1m"] = vwap_dist_atr
    out["L3d_vwap_z_1m"] = vwap_z
    out["L1_vol_rv_5m_running"] = rv_5m_run

    # 4. 1-Minute AFML & Momentum / Volume Flow (strictly causal bar-by-bar)
    out["L3_afml_ffd_logc_1m"] = _apply_ffd(np.log(np.maximum(c_all, 1e-8)), d=0.35, width=50).astype(np.float32)
    out["L3d_rsi14_1m"] = _wilder_rsi(c_all, 14).astype(np.float32)

    # 1m Bulk-volume VPIN proxy (50-bar rolling |buy_vol - sell_vol| / total_vol)
    sgn1 = np.sign(np.r_[0.0, np.diff(c_all)])
    buy_v1 = np.where(sgn1 > 0, v_all, np.where(sgn1 == 0, 0.5 * v_all, 0.0))
    sell_v1 = v_all - buy_v1
    tot_v50 = pd.Series(v_all).rolling(50, min_periods=10).sum().replace(0.0, np.nan)
    out["L3_afml_vpin_proxy_1m"] = (
        pd.Series(np.abs(buy_v1 - sell_v1)).rolling(50, min_periods=10).sum() / tot_v50
    ).values.astype(np.float32)

    # 1m Causal Rolling Entropy (fixed sign-state alphabet {-1, 0, +1} over trailing 60 bars -> zero fit leak!)
    r1_sgn = np.where(sgn1 > 0, 2, np.where(sgn1 < 0, 0, 1))
    ent_out = np.full(n_rows, np.nan, dtype=np.float32)
    w_ent = 60
    c0 = pd.Series((r1_sgn == 0).astype(float)).rolling(w_ent).mean().values
    c1 = pd.Series((r1_sgn == 1).astype(float)).rolling(w_ent).mean().values
    c2 = pd.Series((r1_sgn == 2).astype(float)).rolling(w_ent).mean().values
    with np.errstate(divide="ignore", invalid="ignore"):
        h_val = -(
            np.where(c0 > 0, c0 * np.log(c0), 0.0)
            + np.where(c1 > 0, c1 * np.log(c1), 0.0)
            + np.where(c2 > 0, c2 * np.log(c2), 0.0)
        ) / math.log(3.0)
    ent_out[w_ent - 1:] = h_val[w_ent - 1:].astype(np.float32)
    out["L3_afml_entropy_1m"] = ent_out

    # 1m CMF(20), OBV z-score(20), and TRUE Volume-Weighted Weis Wave (reversal = 0.05 * prev_atr14)
    mfm1 = np.where(h_all > l_all, ((c_all - l_all) - (h_all - c_all)) / (h_all - l_all), 0.0)
    out["L3e_cmf20_1m"] = (
        pd.Series(mfm1 * v_all).rolling(20, min_periods=5).sum()
        / pd.Series(v_all).rolling(20, min_periods=5).sum().replace(0.0, np.nan)
    ).values.astype(np.float32)
    obv1 = pd.Series(sgn1 * v_all)
    out["L3e_obv_z20_1m"] = (
        (obv1 - obv1.rolling(20, min_periods=5).mean())
        / obv1.rolling(20, min_periods=5).std().replace(0.0, np.nan)
    ).values.astype(np.float32)

    wdir1, wvol1 = _weis_wave_volume(c_all, v_all, 0.05 * prev_atr_safe)
    vmed1 = pd.Series(v_all).rolling(60, min_periods=10).median().shift(1).values
    out["L3e_weis_wave_dir_1m"] = wdir1
    out["L3e_weis_wave_vol_1m"] = (wvol1 / np.maximum(vmed1, 1.0)).astype(np.float32)

    # 5. Completed 15m and 1h HTF Blocks (strictly change ONLY on completed bar closes!)
    htf15 = _resample_completed_htf(P, 15, "15m")
    htf1h = _resample_completed_htf(P, 60, "1h")
    for c in htf15.columns:
        out[c] = htf15[c].values.astype(np.float32)
    for c in htf1h.columns:
        out[c] = htf1h[c].values.astype(np.float32)

    elapsed = time.time() - t0
    print(f"Built Wave 1B matrix (cut={cut}): {out.shape[0]:,} rows x {out.shape[1]} cols in {elapsed:.1f}s")
    return out


def write_column_dict(df: pd.DataFrame, path: str) -> None:
    lines = [
        "# Wave 1B Column Dictionary (`wave1b_dalton_afml_flow_v1.parquet`)",
        "",
        f"- **Rows:** `{len(df):,}` (`{df['date'].min()}` .. `{df['date'].max()}`, includes all 9 half-days up to actual close; `2024+` SEALED)",
        f"- **Key:** `(date: string YYYY-MM-DD, minute: int32 570..959)`",
        f"- **Columns:** `{len(df.columns)}` (`2` keys + `{len(df.columns) - 2}` causal features)",
        "",
        "| Column | Group | Dtype | Known At Rule |",
        "|---|---|---|---|",
    ]
    for c in df.columns:
        if c in ("date", "minute"):
            continue
        grp = c.split("_")[0]
        dt = str(df[c].dtype)
        if "_prev" in c or c in ("L1_dalton_open_rel_prev_va", "L2_dalton_rth_gap_atr", "L3_dalton_on_inventory_atr", "L2_dalton_poor_high_5d", "L2_dalton_poor_low_5d"):
            known = "09:30 open (strictly from day <= t-1, or 09:30 open price)"
        elif "_ib_" in c:
            known = "10:29 close (m >= 629; NaN before Initial Balance completes)"
        elif "open_type" in c:
            known = "09:59 close (m >= 599; NaN before A-period completes)"
        elif "_30m" in c:
            known = "Completed 30m TPO period closes only (m = 599, 629, ..., 959)"
        elif "_15m" in c:
            known = "Completed 15m bar closes only (m = 584, 599, ..., 959)"
        elif "_1h" in c:
            known = "Completed 1h bar closes only (m = 629, 689, 749, 809, 869, 929, 959)"
        elif c == "L0_is_halt_ffill":
            known = "Minute m close (volume == 0 & price unchanged from m-1)"
        else:
            known = "Minute m close (strictly causal running 1m calculation)"
        lines.append(f"| `{c}` | `{grp}` | `{dt}` | {known} |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    full_df = build_wave1b(cut="2023-12-31")
    cut_df = build_wave1b(cut="2020-12-31")

    full_path = os.path.join(_THIS_DIR, "wave1b_dalton_afml_flow_v1.parquet")
    cut_path = os.path.join(_THIS_DIR, "wave1b_dalton_afml_flow_cut2020_v1.parquet")
    dict_path = os.path.join(_THIS_DIR, "WAVE1B_COLUMNS_v1.md")

    full_df.to_parquet(full_path, index=False)
    cut_df.to_parquet(cut_path, index=False)
    write_column_dict(full_df, dict_path)

    # Built-in 0-diff truncation look-ahead verification up to 2020-12-23
    feat_cols = [c for c in full_df.columns if c not in ("date", "minute")]
    a = full_df[full_df["date"] <= "2020-12-23"].reset_index(drop=True)
    b = cut_df[cut_df["date"] <= "2020-12-23"].reset_index(drop=True)
    assert len(a) == len(b), f"Row count mismatch: {len(a)} vs {len(b)}"
    bad = []
    for c in feat_cols:
        eq = np.isclose(a[c].values, b[c].values, rtol=0, atol=1e-6, equal_nan=True)
        if not eq.all():
            bad.append((c, int((~eq).sum())))
    print(f"LOOK-AHEAD CHECK (cut 2020-12-31 vs full, {len(a):,} rows <= 2020-12-23, {len(feat_cols)} cols): "
          f"{'PASS (0 diffs)' if not bad else f'FAIL: {bad}'}")
    assert not bad, f"Look-ahead failure: {bad}"
    print(f"Saved: {full_path} ({os.path.getsize(full_path)/1e6:.1f} MB)")
    print(f"Saved: {dict_path}")


if __name__ == "__main__":
    main()
