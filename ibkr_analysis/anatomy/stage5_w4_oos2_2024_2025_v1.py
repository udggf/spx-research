"""
Stage 5 Wave 4 SEALED OOS2 (2024-2025) Untouched Forward Validation for Frozen Finalist W4-B3.

Exact Frozen Rule (ZERO changes from PREREG Section 8):
  - W4-B3: First minute m in [600..900] (10:00..15:00 ET) where:
      * L2: close > ORH * (1 + 5bp) AND close > intraday VWAP
      * L1/MTF: completed 15m EMA trend UP (close > ema20 & ema5 > ema20) AND completed 1h EMA trend >= 0
      * L3a: completed 5m relative volume >= 1.2 (vs 20-bar rolling median)
      * L4: real-time 0DTE ATM straddle implied remaining move / trailing intraday RV < 0.85 (CHEAP IV!)
  - L7/L8: Buy 0DTE ATM Call (k0 = floor(S_m + 0.5)) at m+1
  - L9: Causal 50% stop-loss (checked conservatively on bar LOW) + 2.0x take-profit (checked conservatively on bar CLOSE),
        filled at s+1, hard 15:55 ET close. Max 1 trade/day.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

STOCK_PATH = r"D:\0dte\market_data\hf_spy_stock_1m.parquet"
OPT_PATHS = {
    2024: r"D:\0dte\market_data\hf_spy_options_2024.parquet",
    2025: r"D:\0dte\market_data\hf_spy_options_2025.parquet",
}
OUT_DIR = r"D:\0dte\ibkr_analysis\anatomy\stage5_w4_out_v1"

ET = ZoneInfo("America/New_York")
M0 = 570
NM = 390
M_EXIT = 955
STOP_FRAC = 0.50
TP_MULT = 2.00
IV_MAX = 0.85
COMM_RT = 1.40


def build_dst_offset_map(yr_start=2015, yr_end=2026):
    epoch = dt.date(1970, 1, 1)
    d = dt.date(yr_start, 1, 1)
    end = dt.date(yr_end, 12, 31)
    out = {}
    while d <= end:
        noon = dt.datetime(d.year, d.month, d.day, 12, 0, tzinfo=ET)
        out[(d - epoch).days] = int(noon.utcoffset().total_seconds() // 60)
        d += dt.timedelta(days=1)
    lut_base = min(out.keys())
    lut_max = max(out.keys())
    lut = np.array([out.get(k, -300) for k in range(lut_base, lut_max + 1)], dtype=np.int64)
    return lut, lut_base


def ts_sec_to_et(ts_sec: np.ndarray, off_lut: np.ndarray, lut_base: int):
    ts_min = ts_sec // 60
    utc_day = ts_min // 1440
    idx = np.clip(utc_day - lut_base, 0, len(off_lut) - 1)
    et_min = ts_min + off_lut[idx]
    return (et_min // 1440).astype(np.int32), (et_min % 1440).astype(np.int16)


def ema_tr(c: np.ndarray) -> np.ndarray:
    s = pd.Series(c)
    e5 = s.ewm(span=5, adjust=False).mean().to_numpy()
    e20 = s.ewm(span=20, adjust=False).mean().to_numpy()
    return np.where((c > e20) & (e5 > e20), 1, np.where((c < e20) & (e5 < e20), -1, 0)).astype(np.int8)


def build_2024_2025_signals(off_lut, lut_base):
    """Build exact causal MTF (5m rvol, 15m/1h ema_tr, VWAP, ORH, rv_day_pct) for 2024-2025 using 2023 warmup."""
    t0 = time.time()
    s = pd.read_parquet(STOCK_PATH, columns=["ts", "open", "high", "low", "close", "volume"])
    ts_sec = s["ts"].dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[s]").astype("int64")
    et_day, et_m = ts_sec_to_et(ts_sec, off_lut, lut_base)

    epoch = dt.date(1970, 1, 1)
    d_warm = (dt.date(2023, 1, 1) - epoch).days
    d_2024 = (dt.date(2024, 1, 1) - epoch).days
    d_2025e = (dt.date(2025, 12, 31) - epoch).days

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

    # Daily SMA200 for regime attribution
    daily_c = df.groupby("dy")["close"].last().sort_index()
    sma200 = daily_c.rolling(200, min_periods=200).mean()
    up_prev_map = (daily_c > sma200).shift(1).to_dict()

    u_days = np.sort(df["dy"].unique())
    dy_to_idx = {int(d): i for i, d in enumerate(u_days)}
    df["day_idx"] = df["dy"].map(dy_to_idx).astype(np.int32)
    m_key = df["day_idx"].to_numpy(dtype=np.int64) * 1000 + df["m"].to_numpy(dtype=np.int64)

    # Build completed 5m (rvol), 15m (ema_tr), 1h (ema_tr) strictly causally!
    def map_tf(tf_min):
        slot = (df["m"].to_numpy(dtype=np.int32) - 570) // tf_min
        bid = df["day_idx"].to_numpy(dtype=np.int64) * 1000 + slot.astype(np.int64)
        agg = df.groupby(bid, sort=True).agg(
            day_idx=("day_idx", "first"),
            end_m=("m", "max"),
            close=("close", "last"),
            volume=("volume", "sum"),
        ).reset_index(drop=True)
        end_key = agg["day_idx"].to_numpy(dtype=np.int64) * 1000 + agg["end_m"].to_numpy(dtype=np.int64)
        pos = np.searchsorted(end_key, m_key, side="right") - 1
        valid = pos >= 0
        pclip = np.clip(pos, 0, len(end_key) - 1)
        return agg, valid, pclip

    a5, v5, p5 = map_tf(5)
    med5 = pd.Series(a5["volume"].to_numpy()).rolling(20, min_periods=5).median().to_numpy()
    rvol5_b = np.where(med5 > 0, a5["volume"].to_numpy() / np.where(med5 > 0, med5, 1.0), np.nan)
    df["rvol_5m"] = np.where(v5, rvol5_b[p5], np.nan)

    a15, v15, p15 = map_tf(15)
    et15 = ema_tr(a15["close"].to_numpy())
    df["ema_tr_15m"] = np.where(v15, et15[p15], 0)

    a1h, v1h, p1h = map_tf(60)
    et1h = ema_tr(a1h["close"].to_numpy())
    df["ema_tr_1h"] = np.where(v1h, et1h[p1h], 0)

    # Filter to 2024-2025 only and find the FIRST trigger candidate minute per day!
    df24 = df[df["dy"] >= d_2024].reset_index(drop=True)
    # Compute intraday VWAP, ORH, rv_day_pct per day
    candidates = {}
    for dy, g in df24.groupby("dy", sort=True):
        m_a = g["m"].to_numpy(dtype=np.int32)
        h_a = g["high"].to_numpy(dtype=np.float64)
        l_a = g["low"].to_numpy(dtype=np.float64)
        c_a = g["close"].to_numpy(dtype=np.float64)
        v_a = g["volume"].to_numpy(dtype=np.float64)
        tp = (h_a + l_a + c_a) / 3.0
        cum_v = np.cumsum(v_a)
        vwap = np.where(cum_v > 0, np.cumsum(tp * v_a) / np.where(cum_v > 0, cum_v, 1.0), c_a)
        vwap_bp = (c_a - vwap) / np.where(vwap > 0, vwap, 1.0) * 1e4

        or_m = m_a <= 599
        if not or_m.any():
            continue
        orh = float(h_a[or_m].max())
        orh_bp = np.where(m_a >= 599, (c_a - orh) / c_a * 1e4, np.nan)

        # Causal intraday rv_day_pct
        ret1m = np.r_[0.0, np.diff(np.log(c_a))]
        cum_r2 = np.cumsum(ret1m * ret1m)
        mins_el = np.maximum(m_a - 569, 1)
        rv_day_pct = np.sqrt(cum_r2 / mins_el * 390.0) * 100.0

        # EXACT W4-B3 trigger condition (first minute in [600..900])!
        trig = (
            (m_a >= 600) & (m_a <= 900)
            & (orh_bp > 5.0)
            & (vwap_bp > 0.0)
            & (g["ema_tr_15m"].to_numpy() > 0)
            & (g["ema_tr_1h"].to_numpy() >= 0)
            & (g["rvol_5m"].to_numpy() >= 1.2)
        )
        hits = np.where(trig)[0]
        if len(hits) == 0:
            continue
        ix = int(hits[0])
        spot = float(c_a[ix])
        k0 = int(np.floor(spot + 0.5))
        d_str = (epoch + dt.timedelta(days=int(dy))).isoformat()
        candidates[int(dy)] = {
            "d": d_str,
            "m_sig": int(m_a[ix]),
            "spot": spot,
            "k0": k0,
            "rv_day_pct": float(rv_day_pct[ix]),
            "up_prev": bool(up_prev_map.get(int(dy), True)),
        }
    print(f"Built 2024-2025 W4-B3 stock trigger candidates: {len(candidates)} days in {time.time()-t0:.2f}s", flush=True)
    return candidates


def extract_0dte_atm_fast(yr: int, cands: dict, off_lut, lut_base):
    """Extract 0DTE ATM Call & Put bars for candidate trigger days in year `yr`."""
    t0 = time.time()
    pf = pq.ParquetFile(OPT_PATHS[yr])
    epoch = dt.date(1970, 1, 1)
    y0 = (dt.date(yr, 1, 1) - epoch).days
    y1 = (dt.date(yr, 12, 31) - epoch).days
    k0_lut = np.full(y1 - y0 + 5, -1, dtype=np.int32)
    ms_lut = np.full(y1 - y0 + 5, 9999, dtype=np.int32)
    for dy, info in cands.items():
        if y0 <= dy <= y1:
            k0_lut[dy - y0] = info["k0"]
            ms_lut[dy - y0] = info["m_sig"]

    chunks = []
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "low", "close"])
        ts_sec = tbl["ts"].to_numpy(zero_copy_only=False).astype("datetime64[s]").astype("int64")
        et_day, et_m = ts_sec_to_et(ts_sec, off_lut, lut_base)
        in_yr = (et_day >= y0) & (et_day <= y1) & (et_m >= 595) & (et_m <= 958)
        if not in_yr.any():
            continue
        exp_days = tbl["expiry"].to_numpy(zero_copy_only=False).astype("datetime64[D]").astype("int32")
        dte0 = in_yr & (exp_days == et_day)
        if not dte0.any():
            continue
        idx = np.where(dte0)[0]
        dy_s = et_day[idx]
        m_s = et_m[idx]
        tgt_k = k0_lut[dy_s - y0]
        tgt_m = ms_lut[dy_s - y0]
        strikes = tbl["strike"].to_numpy(zero_copy_only=False)[idx]
        ok = (tgt_k > 0) & (m_s >= tgt_m - 2) & (np.abs(strikes - tgt_k) < 1e-6)
        if not ok.any():
            continue
        i2 = idx[ok]
        chunks.append(pd.DataFrame({
            "dy": et_day[i2],
            "m": et_m[i2],
            "right": tbl["right"].to_numpy(zero_copy_only=False)[i2].astype(str),
            "low": tbl["low"].to_numpy(zero_copy_only=False)[i2].astype(np.float64),
            "close": tbl["close"].to_numpy(zero_copy_only=False)[i2].astype(np.float64),
        }))
    res = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
    print(f"  Extracted {yr} 0DTE ATM bars: {len(res):,} rows ({res['dy'].nunique() if len(res) else 0} days) in {time.time()-t0:.2f}s", flush=True)
    return res


def sim_w4_b3_oos2(cands: dict, opt_df: pd.DataFrame, spread_half: float = 0.01085, delay: int = 0):
    grouped = {}
    for (dy, r), g in opt_df.groupby(["dy", "right"], sort=False):
        g = g.sort_values("m")
        m_a = g["m"].to_numpy(dtype=np.int32)
        lo_a = g["low"].to_numpy(dtype=np.float64)
        cl_a = g["close"].to_numpy(dtype=np.float64)
        lo = np.full(NM, np.nan, dtype=np.float64)
        cl = np.full(NM, np.nan, dtype=np.float64)
        ix = m_a - M0
        ok = (ix >= 0) & (ix < NM)
        lo[ix[ok]] = lo_a[ok]
        cl[ix[ok]] = cl_a[ok]
        grouped[(int(dy), str(r))] = (lo, cl)

    def get_bar_causal(pair, m_t, max_fwd=1):
        if pair is None:
            return None
        lo, cl = pair
        for dlt in range(max_fwd + 1):
            ix = (m_t + dlt) - M0
            if 0 <= ix < NM and np.isfinite(cl[ix]) and cl[ix] > 0:
                return float(cl[ix]), float(lo[ix]), m_t + dlt
        return None

    trades = []
    for dy in sorted(cands.keys()):
        info = cands[dy]
        m_sig = info["m_sig"]
        c_pair = grouped.get((dy, "C"))
        p_pair = grouped.get((dy, "P"))
        if c_pair is None or p_pair is None:
            continue
        # Causal ATM straddle implied move at m_sig (allow 1-bar backward lookup <= m_sig if exact bar had no trade)
        c_cl, p_cl = c_pair[1], p_pair[1]
        ix_s = m_sig - M0
        cv = c_cl[ix_s] if np.isfinite(c_cl[ix_s]) else (c_cl[ix_s - 1] if ix_s > 0 and np.isfinite(c_cl[ix_s - 1]) else np.nan)
        pv = p_cl[ix_s] if np.isfinite(p_cl[ix_s]) else (p_cl[ix_s - 1] if ix_s > 0 and np.isfinite(p_cl[ix_s - 1]) else np.nan)
        if not (np.isfinite(cv) and np.isfinite(pv)):
            continue
        strad = float(cv + pv)
        imp_move_pct = strad / info["spot"] * 100.0
        mins_left = max(M_EXIT - m_sig, 15)
        exp_rem_rv = info["rv_day_pct"] * np.sqrt(mins_left / 390.0)
        if not np.isfinite(exp_rem_rv) or exp_rem_rv <= 1e-4:
            continue
        iv_ratio = imp_move_pct / exp_rem_rv
        if iv_ratio >= IV_MAX:
            continue

        # Entry: Buy 0DTE ATM Call at m_sig + 1 + delay
        ent = get_bar_causal(c_pair, m_sig + 1 + delay, max_fwd=1)
        if ent is None:
            continue
        ent_mid, _, m_ent = ent
        ent_px = ent_mid + spread_half
        if ent_px < 0.05 or ent_px > 25.0:
            continue

        # Causal L9 monitoring: stop conservatively on bar LOW, TP conservatively on bar CLOSE, filled at s+1
        lo_arr, cl_arr = c_pair
        stop_lvl = ent_px * STOP_FRAC
        tp_lvl = ent_px * TP_MULT
        m_ex = M_EXIT
        reason = "time"
        for s in range(m_ent + 1, M_EXIT):
            ix = s - M0
            if ix < 0 or ix >= NM:
                continue
            ls, cs = lo_arr[ix], cl_arr[ix]
            bid_stop_est = (ls if np.isfinite(ls) else cs) - spread_half
            bid_tp_est = cs - spread_half if np.isfinite(cs) else np.nan
            if np.isfinite(bid_stop_est) and bid_stop_est <= stop_lvl:
                m_ex = min(s + 1, M_EXIT)
                reason = "stop"
                break
            if np.isfinite(bid_tp_est) and bid_tp_est >= tp_lvl:
                m_ex = min(s + 1, M_EXIT)
                reason = "tp"
                break

        ex = get_bar_causal(c_pair, m_ex, max_fwd=2)
        if ex is None:
            ix = m_ex - M0
            while ix > (m_ent - M0) and not np.isfinite(cl_arr[ix]):
                ix -= 1
            if ix <= (m_ent - M0):
                continue
            ex_mid = float(cl_arr[ix])
        else:
            ex_mid = float(ex[0])
        ex_px = max(0.0, ex_mid - spread_half)
        pnl = (ex_px - ent_px) * 100.0 - COMM_RT
        mid_pnl = (ex_mid - ent_mid) * 100.0
        denom = max(ent_px * 100.0, 25.0)
        trades.append({
            "date": info["d"], "yr": int(info["d"][:4]), "m_sig": m_sig, "spot": round(info["spot"], 2),
            "k0": info["k0"], "up_prev": info["up_prev"], "iv_ratio": round(iv_ratio, 3),
            "debit_usd": round(ent_px * 100.0, 1), "pnl_usd": round(pnl, 2),
            "mid_usd": round(mid_pnl, 2), "cost_usd": round(mid_pnl - pnl, 2),
            "denom": round(denom, 1), "reason": reason,
        })
    return trades


def report(lbl: str, trades: list[dict], rng: np.random.Generator):
    n = len(trades)
    if n < 5:
        print(f"  {lbl}: N={n}")
        return {}
    pnls = np.array([t["pnl_usd"] for t in trades], dtype=np.float64)
    mids = np.array([t["mid_usd"] for t in trades], dtype=np.float64)
    denoms = np.array([t["denom"] for t in trades], dtype=np.float64)
    rets = pnls / denoms * 100.0
    yrs = np.array([t["yr"] for t in trades])
    B, blk = 2000, 5
    n_blk = (n + blk - 1) // blk
    starts = rng.integers(0, n, size=(B, n_blk))
    samp = ((starts[:, :, None] + np.arange(blk)[None, None, :]) % n).reshape(B, -1)[:, :n]
    lo95 = float(np.percentile(pnls[samp].mean(axis=1), 5.0))
    lo95_r = float(np.percentile(rets[samp].mean(axis=1), 5.0))
    ex2 = float(np.sort(pnls)[:-2].mean()) if n > 5 else float(pnls.mean())
    st_r = sum(1 for t in trades if t["reason"] == "stop") / n
    tp_r = sum(1 for t in trades if t["reason"] == "tp") / n
    by_yr = {}
    for y in (2024, 2025):
        mk = yrs == y
        if mk.any():
            by_yr[str(y)] = {"n": int(mk.sum()), "mean": round(float(pnls[mk].mean()), 2), "sum": round(float(pnls[mk].sum()), 1), "win": round(float((pnls[mk] > 0).mean()), 3)}
    print(f"  {lbl:30s} | N={n:3d} | Win={(pnls>0).mean():.3f} (St={st_r:.2f},TP={tp_r:.2f}) | "
          f"Mean=${pnls.mean():+6.2f} (Lo95=${lo95:+6.2f}, Mid=${mids.mean():+6.2f}, Cost=${(mids-pnls).mean():.2f}) | "
          f"Ex2=${ex2:+6.2f} | Ret={rets.mean():+5.2f}% (Lo95={lo95_r:+5.2f}%) | Wrst=${pnls.min():+6.1f}")
    print(f"      by_yr: {by_yr}")
    return {"n": n, "win": round(float((pnls > 0).mean()), 3), "mean_usd": round(float(pnls.mean()), 2),
            "lo95_usd": round(lo95, 2), "mid_usd": round(float(mids.mean()), 2), "ex2_usd": round(ex2, 2),
            "worst_usd": round(float(pnls.min()), 1), "by_yr": by_yr}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("=== Stage 5 Wave 4 SEALED OOS2 (2024-2025) Untouched Forward Test: Frozen W4-B3 (Long 0DTE ORB+MTF) ===", flush=True)
    off_lut, lut_base = build_dst_offset_map()
    cands = build_2024_2025_signals(off_lut, lut_base)
    opt_df = pd.concat([extract_0dte_atm_fast(yr, cands, off_lut, lut_base) for yr in (2024, 2025)], ignore_index=True)

    rng = np.random.default_rng(20261124)
    print("\n=== FROZEN W4-B3 (ORB_UP + 15m/1h EMA + VWAP + RVOL>=1.2 + IV<0.85, LONG ATM CALL S50 TP200) ON 2024-2025 ===", flush=True)
    out = {}
    for lbl, hs, dly in [
        ("OPRA_mean ($3.57/tr)", 0.01085, 0),
        ("OPRA_p75  ($5.40/tr)", 0.02000, 0),
        ("STRESS_2x ($7.40/tr)", 0.03000, 0),
        ("DELAY_1m + OPRA_mean", 0.01085, 1),
    ]:
        tr = sim_w4_b3_oos2(cands, opt_df, spread_half=hs, delay=dly)
        out[lbl] = report(lbl, tr, rng)
        if lbl.startswith("OPRA_mean"):
            df_tr = pd.DataFrame(tr)
            df_tr.to_csv(os.path.join(OUT_DIR, "W4_B3_OOS2_2024_2025_trades.csv"), index=False)
            print("\n  OOS2 Regime breakdown:")
            for reg, g in df_tr.groupby("up_prev"):
                print(f"    up_prev={str(reg):5s}: N={len(g):3d} | Win={(g['pnl_usd']>0).mean():.3f} | Mean=${g['pnl_usd'].mean():+6.2f} | Sum=${g['pnl_usd'].sum():+7.1f}")
            print("\n  OOS2 Worst 5 trades:")
            print(df_tr.nsmallest(5, "pnl_usd")[["date", "m_sig", "spot", "k0", "iv_ratio", "debit_usd", "reason", "pnl_usd"]].to_string(index=False))

    with open(os.path.join(OUT_DIR, "W4_B3_OOS2_2024_2025_summary.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nDone in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
