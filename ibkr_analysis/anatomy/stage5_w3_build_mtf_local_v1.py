"""
LOCAL ONLY — Stage 5 Wave 3 Multi-Timeframe Indicator & Owner Reversal Builder (v1).

Computes all technical indicators and the owner's reversal signals across ALL 6 timeframes
(1m, 5m, 15m, 1h, 4h, daily) causally aligned to every 1-minute decision point (09:30..15:59 ET)
on 2016-2023 SPY expiry days.

CONFIDENTIALITY:
- Proprietary formulas stay strictly on this laptop.
- Only opaque numeric feature/flag columns are exported to the parquet file uploaded to train2.
"""
from __future__ import annotations

import os
import re
import time
import numpy as np
import pandas as pd

SPY_1M_PATH = r"D:\0dte\market_data\spy_1m_2016_2023_panel.parquet"
SPY_DAILY_PATH = r"D:\0dte\ibkr_analysis\anatomy\spy_daily_to2023_local.csv"
EVENTS_PATH = r"D:\0dte\market_data\hf_gemini\us_events_2018_2024.csv"
DATES_PATH = r"D:\0dte\ibkr_analysis\anatomy\opra_0dte_dates_2016_2023.txt"
OUT_LOCAL = r"D:\0dte\ibkr_analysis\anatomy\stage5_w3_mtf_panel_2016_2023_v1.parquet"

# Official scheduled Federal Reserve FOMC rate decision dates for 2016-2017 (before us_events_2018_2024.csv)
# Source: federalreserve.gov FOMC calendars (pre-scheduled public calendar, zero look-ahead).
FOMC_RATE_2016_2017 = {
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15",
    "2016-07-27", "2016-09-21", "2016-11-02", "2016-12-14",
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14",
    "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
}


def tdx_rsi(close: np.ndarray, period: int) -> np.ndarray:
    """Exact moomoo/TDX RSI: SMA(MAX(C-LC,0), P, 1) / SMA(ABS(C-LC), P, 1) * 100."""
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    if n < 2:
        return out
    diff = np.diff(close)
    gain = np.maximum(diff, 0.0)
    size = np.abs(diff)
    alpha = 1.0 / period
    up = np.empty(n - 1, dtype=np.float64)
    mv = np.empty(n - 1, dtype=np.float64)
    up[0] = gain[0]
    mv[0] = size[0]
    one_m = 1.0 - alpha
    for i in range(1, n - 1):
        up[i] = alpha * gain[i] + one_m * up[i - 1]
        mv[i] = alpha * size[i] + one_m * mv[i - 1]
    out[1:] = np.where(mv > 1e-12, 100.0 * up / mv, 50.0)
    return out


def owner_osc_mid(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """Exact proprietary oscillator mid line (causal, seeded at 50)."""
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    if n < 21:
        return out
    hh = pd.Series(high).rolling(21, min_periods=21).max().to_numpy(dtype=np.float64)
    ll = pd.Series(low).rolling(21, min_periods=21).min().to_numpy(dtype=np.float64)
    rng = hh - ll
    rsv = np.where(rng > 1e-12, 100.0 * (close - ll) / np.where(rng > 1e-12, rng, 1.0), 50.0)
    prev = 50.0
    for i in range(20, n):
        prev = (rsv[i] + 4.0 * prev) / 5.0
        out[i] = prev
    return out


def boll_zscore(close: np.ndarray, period: int = 20) -> np.ndarray:
    """Exact moomoo BOLL(20, 2) signed z-score using population SD (STDP, ddof=0)."""
    s = pd.Series(close)
    ma = s.rolling(period, min_periods=period).mean().to_numpy(dtype=np.float64)
    sd = s.rolling(period, min_periods=period).std(ddof=0).to_numpy(dtype=np.float64)
    return np.where(sd > 1e-12, (close - ma) / np.where(sd > 1e-12, sd, 1.0), 0.0)


def ema_series(close: np.ndarray, span: int) -> np.ndarray:
    return pd.Series(close).ewm(span=span, adjust=False).mean().to_numpy(dtype=np.float64)


def wilder_natr_adx(high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14):
    """Causal Wilder NATR (%) and ADX(14)."""
    n = len(close)
    natr_arr = np.full(n, np.nan, dtype=np.float64)
    adx_arr = np.full(n, np.nan, dtype=np.float64)
    if n < 2 * period + 2:
        return natr_arr, adx_arr
    prev_c = close[:-1]
    tr = np.maximum(high[1:] - low[1:], np.maximum(np.abs(high[1:] - prev_c), np.abs(low[1:] - prev_c)))
    up_m = high[1:] - high[:-1]
    dn_m = low[:-1] - low[1:]
    plus_dm = np.where((up_m > dn_m) & (up_m > 0), up_m, 0.0)
    minus_dm = np.where((dn_m > up_m) & (dn_m > 0), dn_m, 0.0)

    atr = tr[:period].mean()
    natr_arr[period] = (atr / close[period] * 100.0) if close[period] > 0 else np.nan
    s_tr = tr[:period].sum()
    s_p = plus_dm[:period].sum()
    s_m = minus_dm[:period].sum()
    dx_list = []
    for i in range(period, len(tr)):
        if i > period:
            atr = (tr[i] + (period - 1) * atr) / period
            natr_arr[i + 1] = (atr / close[i + 1] * 100.0) if close[i + 1] > 0 else np.nan
            s_tr = s_tr - s_tr / period + tr[i]
            s_p = s_p - s_p / period + plus_dm[i]
            s_m = s_m - s_m / period + minus_dm[i]
        pdi = (100.0 * s_p / s_tr) if s_tr > 1e-12 else 0.0
        mdi = (100.0 * s_m / s_tr) if s_tr > 1e-12 else 0.0
        dx = (100.0 * abs(pdi - mdi) / (pdi + mdi)) if (pdi + mdi) > 1e-12 else 0.0
        dx_list.append((i + 1, dx))
    if len(dx_list) >= period:
        val = np.mean([x[1] for x in dx_list[:period]])
        adx_arr[dx_list[period - 1][0]] = val
        for idx, dx in dx_list[period:]:
            val = (dx + (period - 1) * val) / period
            adx_arr[idx] = val
    return natr_arr, adx_arr


def struct_trend_causal(high: np.ndarray, low: np.ndarray, close: np.ndarray, swing: int = 2) -> np.ndarray:
    """Exact causal structure_trend (core/decision/rule.py): +1 up, -1 down, 0 unknown."""
    n = len(close)
    out = np.zeros(n, dtype=np.int8)
    trend = 0
    res = np.nan
    sup = np.nan
    for i in range(n):
        j = i - swing
        if j >= swing:
            hj = high[j]
            lj = low[j]
            ok_h = True
            for k in range(j - swing, j):
                if not (hj > high[k]):
                    ok_h = False
                    break
            if ok_h:
                for k in range(j + 1, i + 1):
                    if not (hj >= high[k]):
                        ok_h = False
                        break
            if ok_h:
                res = hj
            ok_l = True
            for k in range(j - swing, j):
                if not (lj < low[k]):
                    ok_l = False
                    break
            if ok_l:
                for k in range(j + 1, i + 1):
                    if not (lj <= low[k]):
                        ok_l = False
                        break
            if ok_l:
                sup = lj
        if np.isfinite(res) and close[i] > res:
            trend = 1
        elif np.isfinite(sup) and close[i] < sup:
            trend = -1
        out[i] = trend
    return out


def candle_flags(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray):
    """Exact hammer/bullish_engulfing (+1) and shooting_star/bearish_engulfing (-1) per rule.py."""
    body = np.abs(c - o)
    rng = h - l
    top = np.maximum(o, c)
    bot = np.minimum(o, c)
    upper = h - top
    lower = bot - l
    ok_r = rng > 1e-9
    hammer = ok_r & (lower > 0) & (lower >= 2.0 * body) & (upper <= 0.15 * rng)
    sstar = ok_r & (upper > 0) & (upper >= 2.0 * body) & (lower <= 0.15 * rng)

    po = np.r_[np.nan, o[:-1]]
    pc = np.r_[np.nan, c[:-1]]
    ptop = np.maximum(po, pc)
    pbot = np.minimum(po, pc)
    bull_eng = (pc < po) & (c > o) & (top >= ptop) & (bot <= pbot)
    bear_eng = (pc > po) & (c < o) & (top >= ptop) & (bot <= pbot)
    bull = (hammer | bull_eng).astype(np.int8)
    bear = (sstar | bear_eng).astype(np.int8)
    return bull, bear


def compute_tf_indicators(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, v: np.ndarray) -> dict[str, np.ndarray]:
    """Compute complete moomoo + Layer 1-3 indicator bundle on a completed-bar OHLCV series."""
    bz = boll_zscore(c, 20)
    r1 = tdx_rsi(c, 6)
    r2 = tdx_rsi(c, 12)
    r3 = tdx_rsi(c, 24)
    rc2 = tdx_rsi(c, 2)
    osc = owner_osc_mid(h, l, c)
    e5 = ema_series(c, 5)
    e20 = ema_series(c, 20)
    e60 = ema_series(c, 60)
    ema_tr = np.where((c > e20) & (e5 > e20), 1, np.where((c < e20) & (e5 < e20), -1, 0)).astype(np.int8)
    ema_60 = np.where(c > e60, 1, np.where(c < e60, -1, 0)).astype(np.int8)
    med_v = pd.Series(v).rolling(20, min_periods=5).median().to_numpy(dtype=np.float64)
    rvol = np.where(med_v > 0, v / np.where(med_v > 0, med_v, 1.0), np.nan)
    natr_a, adx_a = wilder_natr_adx(h, l, c, 14)
    natr_up = np.zeros(len(c), dtype=np.int8)
    if len(c) > 3:
        valid = np.isfinite(natr_a[3:]) & np.isfinite(natr_a[:-3])
        natr_up[3:] = np.where(valid, np.where(natr_a[3:] > natr_a[:-3], 1, -1), 0).astype(np.int8)
    st = struct_trend_causal(h, l, c, swing=2)
    bull_c, bear_c = candle_flags(o, h, l, c)

    # Anonymized owner reversal signals (exact owner definitions: top & bot, with & without osc)
    top_raw = ((bz > 2.0) & (r1 > 80.0)).astype(np.int8)
    top_full = ((bz > 2.0) & (r1 > 80.0) & (osc > 80.0)).astype(np.int8)
    bot_raw = ((bz < -2.0) & (r1 < 25.0)).astype(np.int8)
    bot_full = ((bz < -2.0) & (r1 < 25.0) & (osc < 20.0)).astype(np.int8)
    bot_strict = ((bz < -2.0) & (r1 < 20.0) & (osc < 20.0)).astype(np.int8)
    # Fresh first-bar transition (not active on previous bar of this TF)
    top_fresh = ((top_full == 1) & (np.r_[0, top_full[:-1]] == 0)).astype(np.int8)
    bot_fresh = ((bot_full == 1) & (np.r_[0, bot_full[:-1]] == 0)).astype(np.int8)
    bot_raw_fresh = ((bot_raw == 1) & (np.r_[0, bot_raw[:-1]] == 0)).astype(np.int8)
    # Re-entry inside BOLL after previous bar was outside BOLL
    re_top = ((np.r_[0.0, bz[:-1]] > 2.0) & (bz <= 2.0)).astype(np.int8)
    re_bot = ((np.r_[0.0, bz[:-1]] < -2.0) & (bz >= -2.0)).astype(np.int8)

    return {
        "bz": bz.astype(np.float32),
        "r6": r1.astype(np.float32),
        "r12": r2.astype(np.float32),
        "r24": r3.astype(np.float32),
        "r2": rc2.astype(np.float32),
        "osc": osc.astype(np.float32),
        "ema_tr": ema_tr,
        "ema60": ema_60,
        "rvol": rvol.astype(np.float32),
        "adx": adx_a.astype(np.float32),
        "natr_up": natr_up,
        "st": st,
        "bull_c": bull_c,
        "bear_c": bear_c,
        "top_raw": top_raw,
        "top_full": top_full,
        "bot_raw": bot_raw,
        "bot_full": bot_full,
        "bot_strict": bot_strict,
        "top_fresh": top_fresh,
        "bot_fresh": bot_fresh,
        "bot_raw_fresh": bot_raw_fresh,
        "re_top": re_top,
        "re_bot": re_bot,
    }


def build_intraday_tf(df1m: pd.DataFrame, tf_min: int):
    """Build completed candles of length tf_min from 09:30 open (m=570).
    Returns bar arrays + causal end key (day_idx * 1000 + end_minute)."""
    m = df1m["m"].to_numpy(dtype=np.int32)
    day_idx = df1m["day_idx"].to_numpy(dtype=np.int32)
    slot = (m - 570) // tf_min
    # Expected completion minute of this slot (capped at session end 959 or actual last bar of session)
    bar_id = day_idx.astype(np.int64) * 1000 + slot.astype(np.int64)
    g = df1m.groupby(bar_id, sort=True)
    agg = g.agg(
        day_idx=("day_idx", "first"),
        slot=("m", lambda x: (x.iloc[0] - 570) // tf_min),
        end_m=("m", "max"),
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
        cnt=("m", "count"),
    ).reset_index(drop=True)
    # Exact causal completion minute: slot k ends at 570 + (k+1)*tf_min - 1 (capped at 959 for last partial bar like 15:30-15:59 on 1h/4h)
    sched_end = np.minimum(570 + (agg["slot"].to_numpy() + 1) * tf_min - 1, 959)
    # Use max(end_m, sched_end) for normal full days, or end_m on half-days (when session ends at 779)
    # Actually, on half days the session ends at m=779 so subsequent bars don't exist; using actual end_m if end_m == session_max else sched_end
    comp_m = np.maximum(agg["end_m"].to_numpy(), np.minimum(sched_end, agg["end_m"].to_numpy()))
    # Wait: if a 15m bar is still forming at m=575, its end_m in full dataset would be 584!
    # So using actual end_m from the completed day guarantees a bar is ONLY visible when minute >= end_m!
    end_key = agg["day_idx"].to_numpy(dtype=np.int64) * 1000 + agg["end_m"].to_numpy(dtype=np.int64)
    return (
        agg["open"].to_numpy(dtype=np.float64),
        agg["high"].to_numpy(dtype=np.float64),
        agg["low"].to_numpy(dtype=np.float64),
        agg["close"].to_numpy(dtype=np.float64),
        agg["volume"].to_numpy(dtype=np.float64),
        end_key,
    )


def main():
    t0 = time.time()
    print("Loading 1m SPY panel and daily SPY history...")
    df = pd.read_parquet(SPY_1M_PATH)
    df["d"] = df["d"].astype(str)
    df = df.sort_values(["d", "m"]).reset_index(drop=True)

    # Expiry dates filter (handle UTF-16 from PowerShell redirect or UTF-8)
    raw_bytes = open(DATES_PATH, "rb").read()
    text = raw_bytes.decode("utf-16") if raw_bytes[:2] in (b"\xff\xfe", b"\xfe\xff") else raw_bytes.decode("utf-8", errors="ignore")
    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
    exp_dates = sorted({line for line in raw_lines if re.fullmatch(r"\d{4}-\d{2}-\d{2}", line)})
    print(f"Target OPRA expiry dates: {len(exp_dates)} ({exp_dates[0]} .. {exp_dates[-1]})")

    all_days = np.array(sorted(df["d"].unique()))
    day_to_idx = {d: i for i, d in enumerate(all_days)}
    df["day_idx"] = df["d"].map(day_to_idx).astype(np.int32)
    m_key = df["day_idx"].to_numpy(dtype=np.int64) * 1000 + df["m"].to_numpy(dtype=np.int64)

    # 1) Intraday context on 1m bars (strictly causal)
    print("Computing intraday VWAP, ORH/ORL, RV, day return...")
    tp = (df["high"].to_numpy() + df["low"].to_numpy() + df["close"].to_numpy()) / 3.0
    vol = df["volume"].to_numpy()
    df["_pv"] = tp * vol
    df["_v"] = vol
    cum_pv = df.groupby("day_idx")["_pv"].cumsum().to_numpy()
    cum_v = df.groupby("day_idx")["_v"].cumsum().to_numpy()
    vwap = np.where(cum_v > 0, cum_pv / np.where(cum_v > 0, cum_v, 1.0), df["close"].to_numpy())
    close1m = df["close"].to_numpy(dtype=np.float64)
    vwap_dist_bp = ((close1m - vwap) / np.where(vwap > 0, vwap, 1.0) * 1e4).astype(np.float32)

    # Session open & ORH/ORL (09:30..09:59, known from m>=599)
    sess_open = df.groupby("day_idx")["open"].transform("first").to_numpy(dtype=np.float64)
    day_ret_bp = ((close1m - sess_open) / sess_open * 1e4).astype(np.float32)

    or_mask = df["m"] <= 599
    or_stats = df[or_mask].groupby("day_idx").agg(orh=("high", "max"), orl=("low", "min"))
    orh = df["day_idx"].map(or_stats["orh"]).to_numpy(dtype=np.float64)
    orl = df["day_idx"].map(or_stats["orl"]).to_numpy(dtype=np.float64)
    m_arr = df["m"].to_numpy(dtype=np.int32)
    orh_dist_bp = np.where(m_arr >= 599, (close1m - orh) / close1m * 1e4, np.nan).astype(np.float32)
    orl_dist_bp = np.where(m_arr >= 599, (close1m - orl) / close1m * 1e4, np.nan).astype(np.float32)

    # Intraday running hi/lo & range_bp & trailing 60-min realized vol (annualized %)
    hi_sofar = df.groupby("day_idx")["high"].cummax().to_numpy(dtype=np.float64)
    lo_sofar = df.groupby("day_idx")["low"].cummin().to_numpy(dtype=np.float64)
    range_sofar_bp = ((hi_sofar - lo_sofar) / sess_open * 1e4).astype(np.float32)
    pos_in_range = np.where(hi_sofar > lo_sofar, (close1m - lo_sofar) / np.where(hi_sofar > lo_sofar, hi_sofar - lo_sofar, 1.0), 0.5).astype(np.float32)

    # Intraday 1m log returns (zeroed at session open so overnight gap doesn't contaminate intraday RV)
    log_c = np.log(close1m)
    ret1m = np.r_[0.0, np.diff(log_c)]
    ret1m[df["day_idx"].to_numpy() != np.r_[-1, df["day_idx"].to_numpy()[:-1]]] = 0.0
    rv60_bp = (pd.Series(ret1m).rolling(60, min_periods=15).std(ddof=0).to_numpy() * np.sqrt(60.0) * 1e4).astype(np.float32)
    # Intraday cumulative RV from 09:30 to m (scaled to remaining day)
    df["_r2"] = ret1m * ret1m
    cum_r2 = df.groupby("day_idx")["_r2"].cumsum().to_numpy()
    mins_elapsed = np.maximum(m_arr - 569, 1)
    rv_sofar_day_pct = (np.sqrt(cum_r2 / mins_elapsed * 390.0) * 100.0).astype(np.float32)

    # 2) Build ALL 5 intraday timeframes (1m, 5m, 15m, 1h, 4h) and align causally!
    out_cols: dict[str, np.ndarray] = {
        "d": df["d"].to_numpy(),
        "m": m_arr.astype(np.int16),
        "close": close1m.astype(np.float32),
        "vwap_bp": vwap_dist_bp,
        "day_ret_bp": day_ret_bp,
        "orh_bp": orh_dist_bp,
        "orl_bp": orl_dist_bp,
        "range_bp": range_sofar_bp,
        "pos_rng": pos_in_range,
        "rv60_bp": rv60_bp,
        "rv_day_pct": rv_sofar_day_pct,
    }

    for tf_name, tf_min in [("1m", 1), ("5m", 5), ("15m", 15), ("1h", 60), ("4h", 240)]:
        ts = time.time()
        if tf_min == 1:
            o = df["open"].to_numpy(dtype=np.float64)
            h = df["high"].to_numpy(dtype=np.float64)
            l = df["low"].to_numpy(dtype=np.float64)
            c = close1m
            v = vol.astype(np.float64)
            ind = compute_tf_indicators(o, h, l, c, v)
            for k, arr in ind.items():
                out_cols[f"{k}_{tf_name}"] = arr
            # Flag: bar just completed at this minute (always 1 for 1m)
            out_cols[f"done_{tf_name}"] = np.ones(len(df), dtype=np.int8)
        else:
            o, h, l, c, v, end_key = build_intraday_tf(df, tf_min)
            ind = compute_tf_indicators(o, h, l, c, v)
            # Causal alignment: pos = index of last bar with end_key <= m_key
            pos = np.searchsorted(end_key, m_key, side="right") - 1
            valid = pos >= 0
            pclip = np.clip(pos, 0, len(end_key) - 1)
            just_done = (valid & (end_key[pclip] == m_key)).astype(np.int8)
            out_cols[f"done_{tf_name}"] = just_done
            # Also track "recent" (within last 2 completed bars) for top_full and bot_full on 1h/4h!
            pclip_prev = np.clip(pos - 1, 0, len(end_key) - 1)
            valid_prev = pos >= 1
            for k, arr in ind.items():
                if arr.dtype == np.int8:
                    mapped = np.where(valid, arr[pclip], 0).astype(np.int8)
                else:
                    mapped = np.where(valid, arr[pclip], np.nan).astype(np.float32)
                out_cols[f"{k}_{tf_name}"] = mapped
            if tf_name in ("15m", "1h", "4h"):
                for k in ("top_full", "bot_full", "bot_raw"):
                    a = ind[k]
                    rec = (np.where(valid, a[pclip], 0) | np.where(valid_prev, a[pclip_prev], 0)).astype(np.int8)
                    out_cols[f"{k}_rec2_{tf_name}"] = rec
        print(f"  TF {tf_name:3s} ready in {time.time()-ts:.1f}s")

    # 3) Daily timeframe (warmed up from 2015, STRICTLY prior completed daily bar d-1!)
    print("Computing daily timeframe (strictly prior completed bar) + macro calendar...")
    daily = pd.read_csv(SPY_DAILY_PATH)
    daily["date"] = daily["date"].astype(str)
    daily = daily.sort_values("date").reset_index(drop=True)
    d_o = daily["open"].to_numpy(dtype=np.float64)
    d_h = daily["high"].to_numpy(dtype=np.float64)
    d_l = daily["low"].to_numpy(dtype=np.float64)
    d_c = daily["close"].to_numpy(dtype=np.float64)
    d_v = daily["volume"].to_numpy(dtype=np.float64)
    d_ind = compute_tf_indicators(d_o, d_h, d_l, d_c, d_v)

    sma200 = pd.Series(d_c).rolling(200, min_periods=200).mean().to_numpy(dtype=np.float64)
    above200 = (d_c > sma200).astype(np.int8)
    cumrsi2 = d_ind["r2"].astype(np.float64) + np.r_[np.nan, d_ind["r2"][:-1].astype(np.float64)]
    daily_ret_bp = np.r_[np.nan, (d_c[1:] / d_c[:-1] - 1.0) * 1e4]
    rv5_daily = pd.Series(np.r_[np.nan, np.diff(np.log(d_c))]).rolling(5).std(ddof=0).to_numpy() * np.sqrt(252.0) * 100.0
    rv20_daily = pd.Series(np.r_[np.nan, np.diff(np.log(d_c))]).rolling(20).std(ddof=0).to_numpy() * np.sqrt(252.0) * 100.0

    # Shift by +1 trading day so row `date` holds STRICTLY PRIOR day's completed daily values!
    daily_prev = pd.DataFrame({"d": daily["date"]})
    daily_prev["above200_1d"] = np.r_[0, above200[:-1]].astype(np.int8)
    daily_prev["cumrsi2_1d"] = np.r_[np.nan, cumrsi2[:-1]].astype(np.float32)
    daily_prev["prev_ret_bp_1d"] = np.r_[np.nan, daily_ret_bp[:-1]].astype(np.float32)
    daily_prev["pdc"] = np.r_[np.nan, d_c[:-1]].astype(np.float32)
    daily_prev["pdh"] = np.r_[np.nan, d_h[:-1]].astype(np.float32)
    daily_prev["pdl"] = np.r_[np.nan, d_l[:-1]].astype(np.float32)
    daily_prev["rv5_1d"] = np.r_[np.nan, rv5_daily[:-1]].astype(np.float32)
    daily_prev["rv20_1d"] = np.r_[np.nan, rv20_daily[:-1]].astype(np.float32)
    for k, arr in d_ind.items():
        if arr.dtype == np.int8:
            daily_prev[f"{k}_1d"] = np.r_[0, arr[:-1]].astype(np.int8)
        else:
            daily_prev[f"{k}_1d"] = np.r_[np.nan, arr[:-1]].astype(np.float32)

    # Macro calendar (Layer 5: strictly pre-scheduled public calendar)
    ev = pd.read_csv(EVENTS_PATH)
    ev["date"] = ev["date"].astype(str)
    fomc_rate_dates = set(ev.loc[ev["event"] == "FOMC_RATE", "date"]) | FOMC_RATE_2016_2017
    fomc_any_dates = set(ev.loc[ev["event"].isin(["FOMC_RATE", "FOMC_MINUTES"]), "date"]) | FOMC_RATE_2016_2017
    cpi_nfp_dates = set(ev.loc[ev["event"].isin(["CPI", "NFP"]), "date"])
    daily_prev["is_fomc_rate"] = daily_prev["d"].isin(fomc_rate_dates).astype(np.int8)
    daily_prev["is_fomc_any"] = daily_prev["d"].isin(fomc_any_dates).astype(np.int8)
    daily_prev["is_cpi_nfp"] = daily_prev["d"].isin(cpi_nfp_dates).astype(np.int8)

    # Filter to expiry dates BEFORE merging daily_prev to save memory/time
    out_df = pd.DataFrame(out_cols)
    out_df = out_df[out_df["d"].isin(exp_dates)].reset_index(drop=True)
    out_df = out_df.merge(daily_prev, on="d", how="left")

    # Add gap_bp & PDH/PDL distance
    sess_open_exp = out_df.groupby("d")["close"].transform("first").to_numpy(dtype=np.float64)
    # Better: use actual open from df
    open_map = df.groupby("d")["open"].first()
    open_exp = out_df["d"].map(open_map).to_numpy(dtype=np.float64)
    pdc = out_df["pdc"].to_numpy(dtype=np.float64)
    out_df["gap_bp"] = ((open_exp - pdc) / np.where(pdc > 0, pdc, 1.0) * 1e4).astype(np.float32)
    c_exp = out_df["close"].to_numpy(dtype=np.float64)
    out_df["pdh_bp"] = ((c_exp - out_df["pdh"].to_numpy(dtype=np.float64)) / c_exp * 1e4).astype(np.float32)
    out_df["pdl_bp"] = ((c_exp - out_df["pdl"].to_numpy(dtype=np.float64)) / c_exp * 1e4).astype(np.float32)

    # Self-checks (zero look-ahead sanity)
    print("\n=== Self-Checks ===")
    print(f"Export rows: {len(out_df):,} | unique expiry dates: {out_df['d'].nunique()} | cols: {out_df.shape[1]}")
    for tf in ("1m", "5m", "15m", "1h", "4h", "1d"):
        tf_top = int(out_df[f"top_full_{tf}"].sum())
        tf_bot = int(out_df[f"bot_full_{tf}"].sum())
        tf_bot_r = int(out_df[f"bot_raw_{tf}"].sum())
        print(f"  TF {tf:3s}: top_full_mins={tf_top:6d} | bot_full_mins={tf_bot:6d} | bot_raw_mins={tf_bot_r:6d}")
    print(f"  FOMC rate expiry days (2016-2023): {out_df.groupby('d')['is_fomc_rate'].first().sum()}")
    print(f"  FOMC any  expiry days (2016-2023): {out_df.groupby('d')['is_fomc_any'].first().sum()}")

    # Verify causal 1h boundary: 09:30..10:28 must NOT have done_1h==1; 10:29 (m=629) MUST!
    m628_done = out_df.loc[out_df["m"] == 628, "done_1h"].mean()
    m629_done = out_df.loc[out_df["m"] == 629, "done_1h"].mean()
    print(f"  Causal 1h boundary check: m=628 done_1h={m628_done:.4f} (expect 0.0), m=629 done_1h={m629_done:.4f} (expect ~1.0)")
    assert m628_done == 0.0 and m629_done > 0.95, "1h boundary causality check failed!"

    out_df.to_parquet(OUT_LOCAL, index=False, compression="snappy")
    sz_mb = os.path.getsize(OUT_LOCAL) / 1e6
    print(f"\nSaved {OUT_LOCAL} ({sz_mb:.1f} MB) in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
