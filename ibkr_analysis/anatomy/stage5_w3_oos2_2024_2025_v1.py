"""
Stage 5 Wave 3 SEALED OOS2 (2024-2025) Untouched Forward Validation for Frozen Finalist W3-F2.
Fast vectorized C/NumPy timestamp filtering (runs in ~15s across 65M option rows).

Frozen rule (ZERO parameter modifications from PREREG Section 6):
  - W3-F2: 14:45 ET (m_sig=884 -> entry 14:46 ET), non-FOMC rate decision days
  - Layer 4: real-time ATM straddle implied remaining move / trailing intraday RV > 1.25
  - Layer 7/8: Sell 0DTE ATM Put (k0 = floor(S_1445 + 0.5)), min credit >= $20
  - Layer 9: Causal 2.5x credit stop-loss + 50% credit take-profit (checked s -> filled s+1), hard 15:55 ET close.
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
EVENTS_PATH = r"D:\0dte\market_data\hf_gemini\us_events_2018_2024.csv"
OUT_DIR = r"D:\0dte\ibkr_analysis\anatomy\stage5_w3_out_v1"

FOMC_RATE_2025 = {
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
}

ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")

M_SIG = 884       # 14:44 bar close (14:45:00 ET decision)
M_EXIT = 955      # 15:55 ET hard exit
STOP_MULT = 2.50
TP_FRAC = 0.50
IV_THRESH = 1.25
MIN_CRED = 20.0
COMM_RT = 1.40


def build_dst_offset_map(yr_start: int = 2016, yr_end: int = 2026) -> dict[int, int]:
    """Map UTC date ordinal (days since 1970-01-01) -> ET UTC offset in minutes (-240 EDT or -300 EST)."""
    epoch = dt.date(1970, 1, 1)
    d = dt.date(yr_start, 1, 1)
    end = dt.date(yr_end, 12, 31)
    out = {}
    while d <= end:
        noon = dt.datetime(d.year, d.month, d.day, 12, 0, tzinfo=ET)
        off_min = int(noon.utcoffset().total_seconds() // 60)
        out[(d - epoch).days] = off_min
        d += dt.timedelta(days=1)
    return out


def ts_sec_to_et_day_and_min(ts_sec: np.ndarray, off_lut: np.ndarray, lut_base: int):
    """Ultra-fast pure integer UTC seconds -> (et_day_ordinal, et_minute_of_day)."""
    ts_min = ts_sec // 60  # minutes since 1970-01-01 UTC
    utc_day = ts_min // 1440
    idx = np.clip(utc_day - lut_base, 0, len(off_lut) - 1)
    et_min_epoch = ts_min + off_lut[idx]
    et_day = et_min_epoch // 1440
    et_m = (et_min_epoch % 1440).astype(np.int16)
    return et_day.astype(np.int32), et_m


def load_2024_2025_stock(off_lut: np.ndarray, lut_base: int):
    """Fast load of SPY 1m stock data -> daily SMA200 regime + 2024-2025 intraday RV at m=884."""
    t0 = time.time()
    s = pd.read_parquet(STOCK_PATH, columns=["ts", "close"])
    ts_sec = s["ts"].dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[s]").astype("int64")
    et_day, et_m = ts_sec_to_et_day_and_min(ts_sec, off_lut, lut_base)
    c_all = s["close"].to_numpy(dtype=np.float64)

    rth = (et_m >= 570) & (et_m <= 959)
    et_day = et_day[rth]
    et_m = et_m[rth]
    c_all = c_all[rth]

    # Sort by (et_day, et_m)
    order = np.lexsort((et_m, et_day))
    et_day, et_m, c_all = et_day[order], et_m[order], c_all[order]

    # Daily last close for SMA200
    chg = np.r_[True, et_day[1:] != et_day[:-1]]
    starts = np.where(chg)[0]
    ends = np.r_[starts[1:], len(et_day)]
    u_days = et_day[starts]
    d_close = c_all[ends - 1]
    sma200 = pd.Series(d_close).rolling(200, min_periods=200).mean().to_numpy()
    up_prev = np.r_[True, (d_close > sma200)[:-1]]

    epoch = dt.date(1970, 1, 1)
    d2024_0 = (dt.date(2024, 1, 1) - epoch).days
    d2025_1 = (dt.date(2025, 12, 31) - epoch).days

    day_info = {}
    for k in range(len(u_days)):
        dy = int(u_days[k])
        if dy < d2024_0 or dy > d2025_1:
            continue
        i0, i1 = int(starts[k]), int(ends[k])
        m_a = et_m[i0:i1]
        c_a = c_all[i0:i1]
        pos = int(np.searchsorted(m_a, M_SIG))
        if pos >= len(m_a) or m_a[pos] != M_SIG or pos < 60:
            continue
        r1 = np.diff(np.log(c_a[:pos + 1]))
        cum_r2 = float(np.sum(r1 * r1))
        mins_elapsed = max(M_SIG - 569, 1)
        rv_day_pct = float(np.sqrt(cum_r2 / mins_elapsed * 390.0) * 100.0)
        spot = float(c_a[pos])
        k0 = int(np.floor(spot + 0.5))
        d_str = (epoch + dt.timedelta(days=dy)).isoformat()
        day_info[dy] = {
            "d": d_str,
            "spot": spot,
            "k0": k0,
            "rv_day_pct": rv_day_pct,
            "up_prev": bool(up_prev[k]),
        }
    print(f"Loaded 2024-2025 SPY stock days: {len(day_info)} in {time.time()-t0:.2f}s", flush=True)
    return day_info


def extract_0dte_afternoon_fast(yr: int, day_info: dict, off_lut: np.ndarray, lut_base: int):
    """C-speed streaming extraction of 0DTE ATM afternoon bars (m in 880..958)."""
    t0 = time.time()
    path = OPT_PATHS[yr]
    pf = pq.ParquetFile(path)
    # Build fast LUT from day_ordinal -> target k0 (-1 if not in this year)
    epoch = dt.date(1970, 1, 1)
    y0 = (dt.date(yr, 1, 1) - epoch).days
    y1 = (dt.date(yr, 12, 31) - epoch).days
    k0_lut = np.full(y1 - y0 + 5, -1, dtype=np.int32)
    for dy, info in day_info.items():
        if y0 <= dy <= y1:
            k0_lut[dy - y0] = info["k0"]

    out_chunks = []
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "high", "close"])
        ts_sec = tbl["ts"].to_numpy(zero_copy_only=False).astype("datetime64[s]").astype("int64")
        et_day, et_m = ts_sec_to_et_day_and_min(ts_sec, off_lut, lut_base)
        # Fast integer afternoon mask FIRST (eliminates ~80% immediately!)
        m_ok = (et_m >= 880) & (et_m <= 958) & (et_day >= y0) & (et_day <= y1)
        if not m_ok.any():
            continue
        # Check expiry == et_day using date32 integer days directly!
        exp_days = tbl["expiry"].to_numpy(zero_copy_only=False).astype("datetime64[D]").astype("int32")
        dte0 = m_ok & (exp_days == et_day)
        if not dte0.any():
            continue
        # Check strike == k0[et_day]
        idx = np.where(dte0)[0]
        dy_sub = et_day[idx]
        strikes = tbl["strike"].to_numpy(zero_copy_only=False)[idx]
        tgt = k0_lut[dy_sub - y0]
        atm_ok = (tgt > 0) & (np.abs(strikes - tgt) < 1e-6)
        if not atm_ok.any():
            continue
        idx2 = idx[atm_ok]
        out_chunks.append(pd.DataFrame({
            "dy": et_day[idx2],
            "m": et_m[idx2],
            "right": tbl["right"].to_numpy(zero_copy_only=False)[idx2].astype(str),
            "high": tbl["high"].to_numpy(zero_copy_only=False)[idx2].astype(np.float64),
            "close": tbl["close"].to_numpy(zero_copy_only=False)[idx2].astype(np.float64),
        }))
    res = pd.concat(out_chunks, ignore_index=True) if out_chunks else pd.DataFrame()
    print(f"  Extracted {yr} 0DTE ATM afternoon bars: {len(res):,} rows ({res['dy'].nunique() if len(res) else 0} days) in {time.time()-t0:.2f}s", flush=True)
    return res


def sim_oos2(day_info: dict, opt_df: pd.DataFrame, fomc_dates: set[str],
             spread_half: float = 0.0154, delay: int = 0, use_high_for_stop: bool = True):
    grouped = {}
    for (dy, r), g in opt_df.groupby(["dy", "right"], sort=False):
        g = g.sort_values("m")
        m_a = g["m"].to_numpy(dtype=np.int32)
        h_a = g["high"].to_numpy(dtype=np.float64)
        c_a = g["close"].to_numpy(dtype=np.float64)
        hi = np.full(80, np.nan, dtype=np.float64)
        cl = np.full(80, np.nan, dtype=np.float64)
        ix = m_a - 880
        ok = (ix >= 0) & (ix < 80)
        hi[ix[ok]] = h_a[ok]
        cl[ix[ok]] = c_a[ok]
        grouped[(int(dy), str(r))] = (hi, cl)

    def get_bar_causal(pair, m_target, max_fwd=1):
        if pair is None:
            return None
        hi, cl = pair
        for dlt in range(max_fwd + 1):
            ix = (m_target + dlt) - 880
            if 0 <= ix < 80 and np.isfinite(cl[ix]) and cl[ix] > 0:
                return float(cl[ix]), float(hi[ix]), m_target + dlt
        return None

    trades = []
    for dy in sorted(day_info.keys()):
        info = day_info[dy]
        d = info["d"]
        if d in fomc_dates:
            continue
        c_pair = grouped.get((dy, "C"))
        p_pair = grouped.get((dy, "P"))
        if c_pair is None or p_pair is None:
            continue
        c_cl, p_cl = c_pair[1], p_pair[1]
        c_v = c_cl[M_SIG - 880] if np.isfinite(c_cl[M_SIG - 880]) else (c_cl[M_SIG - 881] if np.isfinite(c_cl[M_SIG - 881]) else np.nan)
        p_v = p_cl[M_SIG - 880] if np.isfinite(p_cl[M_SIG - 880]) else (p_cl[M_SIG - 881] if np.isfinite(p_cl[M_SIG - 881]) else np.nan)
        if not (np.isfinite(c_v) and np.isfinite(p_v)):
            continue
        strad = float(c_v + p_v)
        imp_move_pct = strad / info["spot"] * 100.0
        mins_left = max(M_EXIT - M_SIG, 15)
        exp_rem_rv = info["rv_day_pct"] * np.sqrt(mins_left / 390.0)
        if not np.isfinite(exp_rem_rv) or exp_rem_rv <= 1e-4:
            continue
        iv_ratio = imp_move_pct / exp_rem_rv
        if iv_ratio <= IV_THRESH:
            continue

        ent = get_bar_causal(p_pair, M_SIG + 1 + delay, max_fwd=1)
        if ent is None:
            continue
        ent_mid, _, m_ent = ent
        ent_px = ent_mid - spread_half
        if ent_px * 100.0 < MIN_CRED or ent_px <= 0.05:
            continue

        hi_arr, cl_arr = p_pair
        stop_lvl = ent_px * STOP_MULT
        tp_lvl = ent_px * TP_FRAC
        m_ex = M_EXIT
        reason = "time"
        for s in range(m_ent + 1, M_EXIT):
            ix = s - 880
            if ix < 0 or ix >= 80:
                continue
            hs, cs = hi_arr[ix], cl_arr[ix]
            ask_stop_est = (hs if (use_high_for_stop and np.isfinite(hs)) else cs) + spread_half
            ask_tp_est = cs + spread_half if np.isfinite(cs) else np.nan
            if np.isfinite(ask_stop_est) and ask_stop_est >= stop_lvl:
                m_ex = min(s + 1, M_EXIT)
                reason = "stop"
                break
            if np.isfinite(ask_tp_est) and ask_tp_est <= tp_lvl:
                m_ex = min(s + 1, M_EXIT)
                reason = "tp"
                break

        ex = get_bar_causal(p_pair, m_ex, max_fwd=2)
        if ex is None:
            ix = m_ex - 880
            while ix > (m_ent - 880) and not np.isfinite(cl_arr[ix]):
                ix -= 1
            if ix <= (m_ent - 880):
                continue
            ex_mid = float(cl_arr[ix])
        else:
            ex_mid = float(ex[0])
        ex_px = ex_mid + spread_half
        pnl = (ent_px - ex_px) * 100.0 - COMM_RT
        mid_pnl = (ent_mid - ex_mid) * 100.0
        denom = max(ent_px * 100.0 * (STOP_MULT - 1.0), 100.0)
        trades.append({
            "date": d, "yr": int(d[:4]), "spot": round(info["spot"], 2), "k0": info["k0"],
            "up_prev": info["up_prev"], "iv_ratio": round(iv_ratio, 3),
            "credit_usd": round(ent_px * 100.0, 1), "pnl_usd": round(pnl, 2),
            "mid_usd": round(mid_pnl, 2), "cost_usd": round(mid_pnl - pnl, 2),
            "denom": round(denom, 1), "reason": reason,
        })
    return trades


def report(lbl: str, trades: list[dict], rng: np.random.Generator):
    n = len(trades)
    if n < 5:
        print(f"  {lbl}: N={n} (too few)")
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
    print("=== Stage 5 Wave 3 SEALED OOS2 (2024-2025) Untouched Forward Test: Frozen W3-F2 ===", flush=True)
    off_map = build_dst_offset_map(2015, 2026)
    lut_base = min(off_map.keys())
    lut_max = max(off_map.keys())
    off_lut = np.array([off_map.get(k, -300) for k in range(lut_base, lut_max + 1)], dtype=np.int64)

    ev = pd.read_csv(EVENTS_PATH)
    fomc_dates = set(ev.loc[ev["event"] == "FOMC_RATE", "date"].astype(str)) | FOMC_RATE_2025

    day_info = load_2024_2025_stock(off_lut, lut_base)
    opt_parts = [extract_0dte_afternoon_fast(yr, day_info, off_lut, lut_base) for yr in (2024, 2025)]
    opt_df = pd.concat(opt_parts, ignore_index=True)

    rng = np.random.default_rng(20261124)
    print("\n=== FROZEN W3-F2 (14:45 ET, IV>1.25, non-FOMC, S2.5 TP50) ON UNTOUCHED 2024-2025 ===", flush=True)
    out = {}
    for lbl, hs, dly in [
        ("OPRA_med  ($3.40/tr)", 0.0100, 0),
        ("OPRA_mean ($4.48/tr)", 0.0154, 0),
        ("OPRA_p75  ($5.40/tr)", 0.0200, 0),
        ("STRESS_2x ($7.40/tr)", 0.0300, 0),
        ("DELAY_1m + OPRA_mean", 0.0154, 1),
    ]:
        tr = sim_oos2(day_info, opt_df, fomc_dates, spread_half=hs, delay=dly, use_high_for_stop=True)
        out[lbl] = report(lbl, tr, rng)
        if lbl.startswith("OPRA_mean"):
            df_tr = pd.DataFrame(tr)
            df_tr.to_csv(os.path.join(OUT_DIR, "W3_F2_OOS2_2024_2025_trades.csv"), index=False)
            print("\n  OOS2 Regime breakdown (OPRA_mean):")
            for reg, g in df_tr.groupby("up_prev"):
                print(f"    up_prev={str(reg):5s}: N={len(g):3d} | Win={(g['pnl_usd']>0).mean():.3f} | Mean=${g['pnl_usd'].mean():+6.2f} | Sum=${g['pnl_usd'].sum():+7.1f} | Wrst=${g['pnl_usd'].min():+6.1f}")
            print("\n  OOS2 Worst 6 trades:")
            print(df_tr.nsmallest(6, "pnl_usd")[["date", "spot", "k0", "iv_ratio", "credit_usd", "reason", "pnl_usd"]].to_string(index=False))

    with open(os.path.join(OUT_DIR, "W3_F2_OOS2_2024_2025_summary.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nDone in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
