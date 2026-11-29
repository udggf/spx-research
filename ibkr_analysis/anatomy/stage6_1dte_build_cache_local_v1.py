"""
LOCAL ONLY — Stage 6 Fast Builder for SPY 1-Trading-Day DTE (2022-2023 D1 & 2024-2025 OOS)
+ Multi-Timeframe (1m, 5m, 15m, 1h, 4h, daily) Indicator & Owner Reversal Panel.

Physically writes SEPARATE D1 (2022-2023) and OOS (2024-2025) files so discovery code NEVER loads OOS!
Extracts ONLY 1-trading-DTE ATM +-2 strikes (both on entry day d_t and exit day d_{t+1} when expiry == d_{t+1})
in ~25 seconds using pure C/NumPy integer timestamps.
"""
from __future__ import annotations

import datetime as dt
import os
import time
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from stage5_w3_build_mtf_local_v1 import (
    compute_tf_indicators,
    build_intraday_tf,
)

STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m.parquet"
OPT_PATHS = {
    2022: r"D:\0dte\market_data\hf_spy_options_2022.parquet",
    2023: r"D:\0dte\market_data\hf_spy_options_2023.parquet",
    2024: r"D:\0dte\market_data\hf_spy_options_2024.parquet",
    2025: r"D:\0dte\market_data\hf_spy_options_2025.parquet",
}
EVENTS_PATH = r"D:\0dte\market_data\hf_gemini\us_events_2018_2024.csv"
VIX_PATH = r"D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv"
OUT_DIR = r"D:\0dte\ibkr_analysis\anatomy\stage6_1dte_cache_v1"

FOMC_RATE_2025 = {
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
}
# Pre-scheduled 2025 CPI/NFP dates (BLS release schedule)
CPI_NFP_2025 = {
    "2025-01-10", "2025-01-15", "2025-02-07", "2025-02-12", "2025-03-07", "2025-03-12",
    "2025-04-04", "2025-04-10", "2025-05-02", "2025-05-13", "2025-06-06", "2025-06-11",
    "2025-07-03", "2025-07-15", "2025-08-01", "2025-08-12", "2025-09-05", "2025-09-11",
    "2025-10-03", "2025-10-15", "2025-11-07", "2025-11-13", "2025-12-05", "2025-12-10",
}

ET = ZoneInfo("America/New_York")
EPOCH = dt.date(1970, 1, 1)


def build_dst_lut(yr0=2015, yr1=2026):
    d = dt.date(yr0, 1, 1)
    end = dt.date(yr1, 12, 31)
    mp = {}
    while d <= end:
        noon = dt.datetime(d.year, d.month, d.day, 12, 0, tzinfo=ET)
        mp[(d - EPOCH).days] = int(noon.utcoffset().total_seconds() // 60)
        d += dt.timedelta(days=1)
    base = min(mp)
    mx = max(mp)
    lut = np.array([mp.get(k, -300) for k in range(base, mx + 1)], dtype=np.int64)
    return lut, base


def ts_sec_to_et(ts_sec: np.ndarray, lut: np.ndarray, base: int):
    ts_min = ts_sec // 60
    utc_day = ts_min // 1440
    idx = np.clip(utc_day - base, 0, len(lut) - 1)
    et_min = ts_min + lut[idx]
    return (et_min // 1440).astype(np.int32), (et_min % 1440).astype(np.int16)


def build_mtf_stock_2022_2025(lut, base):
    """Build complete 6-TF (1m, 5m, 15m, 1h, 4h, 1d) causal indicator panel for 2022-2025 (warmed from 2021)."""
    t0 = time.time()
    print("Loading 1m SPY stock data (2021-2025 for full indicator warmup)...", flush=True)
    s = pd.read_parquet(STOCK_PATH, columns=["ts", "open", "high", "low", "close", "volume"])
    ts_sec = s["ts"].dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[s]").astype("int64")
    et_day, et_m = ts_sec_to_et(ts_sec, lut, base)

    d_warm = (dt.date(2020, 1, 1) - EPOCH).days
    d_2022 = (dt.date(2022, 1, 1) - EPOCH).days
    d_2025e = (dt.date(2025, 12, 31) - EPOCH).days

    mask = (et_day >= d_warm) & (et_day <= d_2025e) & (et_m >= 570) & (et_m <= 959)
    df = pd.DataFrame({
        "dy": et_day[mask],
        "m": et_m[mask],
        "open": s["open"].to_numpy(dtype=np.float64)[mask],
        "high": s["high"].to_numpy(dtype=np.float64)[mask],
        "low": s["low"].to_numpy(dtype=np.float64)[mask],
        "close": s["close"].to_numpy(dtype=np.float64)[mask],
        "volume": s["volume"].to_numpy(dtype=np.float64)[mask],
    }).sort_values(["dy", "m"]).reset_index(drop=True)

    # Daily bars from 2020-2025 (for SMA200 + daily indicators + next_trading_day mapping!)
    daily = df.groupby("dy", sort=True).agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
    ).reset_index()
    daily["d"] = [ (EPOCH + dt.timedelta(days=int(x))).isoformat() for x in daily["dy"] ]
    daily["next_dy"] = daily["dy"].shift(-1).fillna(-1).astype(np.int32)
    daily["cal_dte"] = (daily["next_dy"] - daily["dy"]).astype(np.int16)
    daily["dow"] = [ (EPOCH + dt.timedelta(days=int(x))).weekday() for x in daily["dy"] ]

    d_o = daily["open"].to_numpy(dtype=np.float64)
    d_h = daily["high"].to_numpy(dtype=np.float64)
    d_l = daily["low"].to_numpy(dtype=np.float64)
    d_c = daily["close"].to_numpy(dtype=np.float64)
    d_v = daily["volume"].to_numpy(dtype=np.float64)
    d_ind = compute_tf_indicators(d_o, d_h, d_l, d_c, d_v)

    sma200 = pd.Series(d_c).rolling(200, min_periods=200).mean().to_numpy()
    above200 = (d_c > sma200).astype(np.int8)
    cumrsi2 = d_ind["r2"].astype(np.float64) + np.r_[np.nan, d_ind["r2"][:-1].astype(np.float64)]
    daily_ret_bp = np.r_[np.nan, (d_c[1:] / d_c[:-1] - 1.0) * 1e4]
    # Overnight return from prev close to today open (causal!)
    on_ret = np.r_[np.nan, np.log(d_o[1:] / d_c[:-1])]
    on_rv10_pct = pd.Series(on_ret).rolling(10, min_periods=5).std(ddof=0).to_numpy() * 100.0
    rv5_d = pd.Series(np.r_[np.nan, np.diff(np.log(d_c))]).rolling(5).std(ddof=0).to_numpy() * np.sqrt(252.0) * 100.0
    rv20_d = pd.Series(np.r_[np.nan, np.diff(np.log(d_c))]).rolling(20).std(ddof=0).to_numpy() * np.sqrt(252.0) * 100.0

    # VIX prior close
    vdf = pd.read_csv(VIX_PATH)
    vcol_d = [c for c in vdf.columns if "date" in c.lower()][0]
    vcol_c = [c for c in vdf.columns if "close" in c.lower()][0]
    vdf["d_str"] = pd.to_datetime(vdf[vcol_d]).dt.strftime("%Y-%m-%d")
    vdf = vdf.sort_values("d_str").drop_duplicates("d_str")
    vmap = vdf.set_index("d_str")[vcol_c].to_dict()
    vix_raw = np.array([float(vmap.get(ds, np.nan)) for ds in daily["d"]], dtype=np.float64)
    vix_raw = pd.Series(vix_raw).ffill().to_numpy()

    # Macro calendar (strictly pre-scheduled)
    ev = pd.read_csv(EVENTS_PATH)
    ev["date"] = ev["date"].astype(str)
    fomc_set = set(ev.loc[ev["event"] == "FOMC_RATE", "date"]) | FOMC_RATE_2025
    cpinfp_set = set(ev.loc[ev["event"].isin(["CPI", "NFP"]), "date"]) | CPI_NFP_2025

    next_d_str = daily["d"].shift(-1).fillna("")
    # Build daily feature table:
    # - "_1d_prev": strictly PRIOR day's completed daily bar (safe for intraday use!)
    # - "_1d_eod": TODAY's completed daily bar (ONLY valid at m >= 945 / 15:45-15:59 EOD close entry!)
    daily_feat = pd.DataFrame({
        "dy": daily["dy"],
        "d": daily["d"],
        "next_dy": daily["next_dy"],
        "cal_dte": daily["cal_dte"],
        "dow": daily["dow"].astype(np.int8),
        "above200_prev": np.r_[0, above200[:-1]].astype(np.int8),
        "above200_eod": above200.astype(np.int8),
        "cumrsi2_prev": np.r_[np.nan, cumrsi2[:-1]].astype(np.float32),
        "cumrsi2_eod": cumrsi2.astype(np.float32),
        "prev_ret_bp": np.r_[np.nan, daily_ret_bp[:-1]].astype(np.float32),
        "eod_ret_bp": daily_ret_bp.astype(np.float32),
        "pdc": np.r_[np.nan, d_c[:-1]].astype(np.float32),
        "on_rv10_pct": on_rv10_pct.astype(np.float32),
        "rv5_prev": np.r_[np.nan, rv5_d[:-1]].astype(np.float32),
        "rv20_prev": np.r_[np.nan, rv20_d[:-1]].astype(np.float32),
        "vix_prev": np.r_[np.nan, vix_raw[:-1]].astype(np.float32),
        "is_fomc_today": daily["d"].isin(fomc_set).astype(np.int8),
        "is_fomc_tmrw": next_d_str.isin(fomc_set).astype(np.int8),
        "is_cpinfp_tmrw": next_d_str.isin(cpinfp_set).astype(np.int8),
    })
    for k in ("bz", "r6", "r12", "r2", "osc", "ema_tr", "st", "top_full", "bot_full", "bot_raw", "bull_c", "bear_c"):
        arr = d_ind[k]
        if arr.dtype == np.int8:
            daily_feat[f"{k}_1d"] = np.r_[0, arr[:-1]].astype(np.int8)
            daily_feat[f"{k}_1d_eod"] = arr.astype(np.int8)
        else:
            daily_feat[f"{k}_1d"] = np.r_[np.nan, arr[:-1]].astype(np.float32)
            daily_feat[f"{k}_1d_eod"] = arr.astype(np.float32)

    # Restrict intraday computation to 2021-10-01 .. 2025-12-31 (plenty of warmup for 4h/1h/15m/5m/1m!)
    d_in_warm = (dt.date(2021, 10, 1) - EPOCH).days
    df = df[df["dy"] >= d_in_warm].reset_index(drop=True)
    u_days = np.sort(df["dy"].unique())
    dy_to_idx = {int(x): i for i, x in enumerate(u_days)}
    df["day_idx"] = df["dy"].map(dy_to_idx).astype(np.int32)
    m_key = df["day_idx"].to_numpy(dtype=np.int64) * 1000 + df["m"].to_numpy(dtype=np.int64)

    # Intraday VWAP, ORH/ORL, RV, day return
    tp = (df["high"].to_numpy() + df["low"].to_numpy() + df["close"].to_numpy()) / 3.0
    vol = df["volume"].to_numpy()
    df["_pv"] = tp * vol
    df["_v"] = vol
    cum_pv = df.groupby("day_idx")["_pv"].cumsum().to_numpy()
    cum_v = df.groupby("day_idx")["_v"].cumsum().to_numpy()
    vwap = np.where(cum_v > 0, cum_pv / np.where(cum_v > 0, cum_v, 1.0), df["close"].to_numpy())
    close1m = df["close"].to_numpy(dtype=np.float64)
    vwap_bp = ((close1m - vwap) / np.where(vwap > 0, vwap, 1.0) * 1e4).astype(np.float32)

    sess_open = df.groupby("day_idx")["open"].transform("first").to_numpy(dtype=np.float64)
    day_ret_bp = ((close1m - sess_open) / sess_open * 1e4).astype(np.float32)
    or_stats = df[df["m"] <= 599].groupby("day_idx").agg(orh=("high", "max"), orl=("low", "min"))
    orh = df["day_idx"].map(or_stats["orh"]).to_numpy(dtype=np.float64)
    orl = df["day_idx"].map(or_stats["orl"]).to_numpy(dtype=np.float64)
    m_arr = df["m"].to_numpy(dtype=np.int32)
    orh_bp = np.where(m_arr >= 599, (close1m - orh) / close1m * 1e4, np.nan).astype(np.float32)
    orl_bp = np.where(m_arr >= 599, (close1m - orl) / close1m * 1e4, np.nan).astype(np.float32)

    log_c = np.log(close1m)
    ret1m = np.r_[0.0, np.diff(log_c)]
    ret1m[df["day_idx"].to_numpy() != np.r_[-1, df["day_idx"].to_numpy()[:-1]]] = 0.0
    df["_r2"] = ret1m * ret1m
    cum_r2 = df.groupby("day_idx")["_r2"].cumsum().to_numpy()
    mins_el = np.maximum(m_arr - 569, 1)
    rv_day_pct = (np.sqrt(cum_r2 / mins_el * 390.0) * 100.0).astype(np.float32)

    out_cols = {
        "dy": df["dy"].to_numpy(dtype=np.int32),
        "m": m_arr.astype(np.int16),
        "close": close1m.astype(np.float32),
        "vwap_bp": vwap_bp,
        "day_ret_bp": day_ret_bp,
        "orh_bp": orh_bp,
        "orl_bp": orl_bp,
        "rv_day_pct": rv_day_pct,
    }
    keep_keys = ("bz", "r6", "r12", "r2", "osc", "ema_tr", "rvol", "adx", "natr_up", "st", "bull_c", "bear_c",
                 "top_full", "bot_full", "bot_raw", "bot_strict", "re_top", "re_bot")
    for tf_name, tf_min in [("1m", 1), ("5m", 5), ("15m", 15), ("1h", 60), ("4h", 240)]:
        ts = time.time()
        if tf_min == 1:
            ind = compute_tf_indicators(df["open"].to_numpy(), df["high"].to_numpy(), df["low"].to_numpy(), close1m, vol)
            for k in keep_keys:
                out_cols[f"{k}_1m"] = ind[k]
            out_cols["done_1m"] = np.ones(len(df), dtype=np.int8)
        else:
            o, h, l, c, v, end_key = build_intraday_tf(df, tf_min)
            ind = compute_tf_indicators(o, h, l, c, v)
            pos = np.searchsorted(end_key, m_key, side="right") - 1
            valid = pos >= 0
            pclip = np.clip(pos, 0, len(end_key) - 1)
            out_cols[f"done_{tf_name}"] = (valid & (end_key[pclip] == m_key)).astype(np.int8)
            for k in keep_keys:
                arr = ind[k]
                if arr.dtype == np.int8:
                    out_cols[f"{k}_{tf_name}"] = np.where(valid, arr[pclip], 0).astype(np.int8)
                else:
                    out_cols[f"{k}_{tf_name}"] = np.where(valid, arr[pclip], np.nan).astype(np.float32)
        print(f"  MTF {tf_name:3s} ready in {time.time()-ts:.1f}s", flush=True)

    panel = pd.DataFrame(out_cols)
    panel = panel[panel["dy"] >= d_2022].reset_index(drop=True)
    panel = panel.merge(daily_feat, on="dy", how="left")
    print(f"Full 2022-2025 MTF stock panel ready: {len(panel):,} rows, {panel.shape[1]} cols in {time.time()-t0:.1f}s", flush=True)
    return panel, daily_feat[daily_feat["dy"] >= d_2022].reset_index(drop=True)


def extract_1dte_options_for_year(yr: int, daily_map: pd.DataFrame, stock_panel: pd.DataFrame, lut, base):
    """Extract all 1-trading-DTE option bars (both on day d_t when expiry==next_dy AND on day d_{t+1} when expiry==d_{t+1}
    for strikes within +-2 of day d_t's min..max rounded spot!)."""
    t0 = time.time()
    # Map each day dy -> (next_dy, min_k, max_k)
    sub_sp = stock_panel[(stock_panel["d"] >= f"{yr}-01-01") & (stock_panel["d"] <= f"{yr}-12-31")]
    # Also include first trading day of yr+1? Handled by reading yr parquet + linking across yr boundary if needed!
    # Wait: each year's parquet contains expiries in that year (including last trading day of yr-1 for Jan 2 expiry!)
    day_k = stock_panel.groupby("dy")["close"].agg(["min", "max"])
    # For every expiry date `exp_dy` in `yr`, find the prior trading day `prev_dy` whose next_dy == exp_dy!
    dm = daily_map[daily_map["next_dy"] > 0].copy()
    exp_to_range = {}
    y0 = (dt.date(yr, 1, 1) - EPOCH).days
    y1 = (dt.date(yr, 12, 31) - EPOCH).days
    for row in dm.itertuples(index=False):
        ed = int(row.next_dy)
        pd_ = int(row.dy)
        if y0 <= ed <= y1 and pd_ in day_k.index:
            lo_k = int(np.floor(float(day_k.loc[pd_, "min"]) + 0.5)) - 2
            hi_k = int(np.floor(float(day_k.loc[pd_, "max"]) + 0.5)) + 2
            exp_to_range[ed] = (pd_, lo_k, hi_k)

    # Fast LUT indexed by exp_dy - (y0 - 5)
    lut0 = y0 - 5
    lut_len = (y1 - lut0) + 10
    prev_lut = np.full(lut_len, -1, dtype=np.int32)
    lok_lut = np.full(lut_len, 999999, dtype=np.int32)
    hik_lut = np.full(lut_len, -1, dtype=np.int32)
    for ed, (pd_, lk, hk) in exp_to_range.items():
        ix = ed - lut0
        if 0 <= ix < lut_len:
            prev_lut[ix] = pd_
            lok_lut[ix] = lk
            hik_lut[ix] = hk

    pf = pq.ParquetFile(OPT_PATHS[yr])
    chunks = []
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "high", "low", "close"])
        ts_sec = tbl["ts"].to_numpy(zero_copy_only=False).astype("datetime64[s]").astype("int64")
        et_day, et_m = ts_sec_to_et(ts_sec, lut, base)
        rth = (et_m >= 570) & (et_m <= 959)
        if not rth.any():
            continue
        exp_days = tbl["expiry"].to_numpy(zero_copy_only=False).astype("datetime64[D]").astype("int32")
        ex_ix = exp_days - lut0
        in_lut = rth & (ex_ix >= 0) & (ex_ix < lut_len)
        if not in_lut.any():
            continue
        idx = np.where(in_lut)[0]
        ed_s = exp_days[idx]
        dy_s = et_day[idx]
        ex_ix_s = ed_s - lut0
        p_dy = prev_lut[ex_ix_s]
        # Keep rows where trade day is EITHER entry day (p_dy) OR expiry day (ed_s)!
        day_ok = (p_dy > 0) & ((dy_s == p_dy) | (dy_s == ed_s))
        if not day_ok.any():
            continue
        i1 = idx[day_ok]
        ex_ix1 = exp_days[i1] - lut0
        strikes = tbl["strike"].to_numpy(zero_copy_only=False)[i1]
        lk = lok_lut[ex_ix1]
        hk = hik_lut[ex_ix1]
        k_int = np.rint(strikes).astype(np.int32)
        k_ok = (np.abs(strikes - k_int) < 1e-5) & (k_int >= lk) & (k_int <= hk)
        if not k_ok.any():
            continue
        i2 = i1[k_ok]
        chunks.append(pd.DataFrame({
            "exp_dy": exp_days[i2].astype(np.int32),
            "dy": et_day[i2].astype(np.int32),
            "m": et_m[i2].astype(np.int16),
            "right": tbl["right"].to_numpy(zero_copy_only=False)[i2].astype(str),
            "strike": np.rint(tbl["strike"].to_numpy(zero_copy_only=False)[i2]).astype(np.int16),
            "high": tbl["high"].to_numpy(zero_copy_only=False)[i2].astype(np.float32),
            "low": tbl["low"].to_numpy(zero_copy_only=False)[i2].astype(np.float32),
            "close": tbl["close"].to_numpy(zero_copy_only=False)[i2].astype(np.float32),
        }))
    res = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
    print(f"  Extracted {yr} 1-trading-DTE ATM+-2 bars: {len(res):,} rows ({res['exp_dy'].nunique() if len(res) else 0} expiries) in {time.time()-t0:.2f}s", flush=True)
    return res


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    lut, base = build_dst_lut(2015, 2026)
    panel, daily_map = build_mtf_stock_2022_2025(lut, base)

    # Save physically separated D1 (2022-2023) and OOS (2024-2025) MTF panels!
    d2024 = (dt.date(2024, 1, 1) - EPOCH).days
    p_d1 = panel[panel["dy"] < d2024].reset_index(drop=True)
    p_oos = panel[panel["dy"] >= d2024].reset_index(drop=True)
    p_d1.to_parquet(os.path.join(OUT_DIR, "mtf_stock_D1_2022_2023.parquet"), index=False)
    p_oos.to_parquet(os.path.join(OUT_DIR, "mtf_stock_OOS_2024_2025.parquet"), index=False)
    print(f"Saved MTF panels: D1={len(p_d1):,} rows, OOS={len(p_oos):,} rows", flush=True)

    # Extract 1-trading-DTE option bars per year and save physically separated D1 & OOS!
    opt_22 = extract_1dte_options_for_year(2022, daily_map, panel, lut, base)
    opt_23 = extract_1dte_options_for_year(2023, daily_map, panel, lut, base)
    opt_d1 = pd.concat([opt_22, opt_23], ignore_index=True)
    opt_d1.to_parquet(os.path.join(OUT_DIR, "opt_1dte_D1_2022_2023.parquet"), index=False)
    del opt_22, opt_23, opt_d1

    opt_24 = extract_1dte_options_for_year(2024, daily_map, panel, lut, base)
    opt_25 = extract_1dte_options_for_year(2025, daily_map, panel, lut, base)
    opt_oos = pd.concat([opt_24, opt_25], ignore_index=True)
    opt_oos.to_parquet(os.path.join(OUT_DIR, "opt_1dte_OOS_2024_2025.parquet"), index=False)
    print(f"\nAll Stage 6 1-DTE caches built in {time.time()-t0:.1f}s -> {OUT_DIR}")


if __name__ == "__main__":
    main()
