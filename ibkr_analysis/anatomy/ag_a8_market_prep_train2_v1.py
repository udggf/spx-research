#!/usr/bin/env python3
"""Cycle A8 (`TP3-Selective`) Step 1 on train2 (`nice -n 10`, <= 2 workers, ZERO owner data!):
Builds:
  1. `~/mm/ag_work/ag_a8_spy_market_feats.parquet`:
     Strictly causal (`<= t`) 36 multi-timeframe transition, forming-HTF-candle, NEW0, and significant-level
     features + causal (+1m entry delay) SPY outcomes (15m, 45m, E3, and 60m dynamic runner exit + exit minutes)
     from `~/mm/in/moomoo/1m/SPY/2018-11..2026-10.parquet`.
     - 1-minute resolution (575..940 NY) for 2023-01-03 .. 2026-10-30
     - 5-minute resolution (585..930 NY) for 2019-06-03 .. 2022-12-30 (covers older Desk dates)
  2. `~/mm/ag_work/ag_a8_spy_atm_quotes.parquet`:
     Compact pure-market ATM Call & Put `(bid, ask)` series across minutes 575..958 NY for BOTH
     SPY 0DTE (`claude_cache_spy0dte`) and SPY 1DTE (`claude_cache_spy1dte`), 2025-11-03 .. 2026-10-30.
"""
import glob, math, os, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
M1_DIR = os.path.join(MM, "in", "moomoo", "1m", "SPY")
D0_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy0dte")
D1_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy1dte")
OUT_DIR = os.path.join(MM, "ag_work")
os.makedirs(OUT_DIR, exist_ok=True)


def calc_new0(hi: np.ndarray, lo: np.ndarray, cl: np.ndarray):
    """Causal NEW0 (RSV 8/21/55 smoothed) on a bar series."""
    s_hi = pd.Series(hi)
    s_lo = pd.Series(lo)
    def rsv(k):
        hh = s_hi.rolling(k, min_periods=max(2, k // 3)).max().to_numpy()
        ll = s_lo.rolling(k, min_periods=max(2, k // 3)).min().to_numpy()
        den = np.where(hh > ll, hh - ll, 1.0)
        return np.where(hh > ll, (cl - ll) / den * 100.0, 50.0)
    r8 = pd.Series(rsv(8)).ewm(alpha=1/3, adjust=False).mean().ewm(alpha=1/3, adjust=False).mean().to_numpy()
    r21 = pd.Series(rsv(21)).ewm(alpha=1/5, adjust=False).mean().to_numpy()
    r55 = pd.Series(rsv(55)).ewm(alpha=1/5, adjust=False).mean().to_numpy()
    pit = ((r8 < 20.0) & (r21 < 20.0) & (r55 < 25.0)).astype(np.float32)
    peak = ((r8 > 80.0) & (r21 > 80.0) & (r55 > 75.0)).astype(np.float32)
    return r21.astype(np.float32), pit, peak


def extract_atm_day(args):
    day, dte_tag, folder = args
    p = os.path.join(folder, f"{day}.parquet")
    if not os.path.exists(p):
        return []
    df = pd.read_parquet(p, columns=["minute", "right", "K", "bid", "ask"])
    if not len(df):
        return []
    df = df[(df["minute"] >= 575) & (df["minute"] <= 958)]
    if not len(df):
        return []
    # Group by minute to pick the ATM strike at each entry minute, OR keep strikes within +/-$6 of midday ATM?
    # WAIT: when exiting 15-60m later, we MUST sell the EXACT SAME STRIKE K that we bought at entry!
    # So per day, keep ALL strikes within +/-$12 of the session's price range (only ~25 strikes x 2 rights!),
    # which lets us price ANY hold duration on the exact entry strike K!
    c_df = df[df["right"] == "C"]
    p_df = df[df["right"] == "P"]
    # Estimate spot range from min |C_mid - P_mid| at 600, 750, 900
    m0 = df[df["minute"].isin([585, 630, 720, 810, 900])]
    if not len(m0):
        m0 = df.iloc[:200]
    piv = m0.pivot_table(index=["minute", "K"], columns="right", values="ask", aggfunc="first")
    if "C" not in piv.columns or "P" not in piv.columns:
        return []
    piv = piv.dropna()
    if not len(piv):
        return []
    piv["diff"] = (piv["C"] - piv["P"]).abs()
    atm_ks = piv.groupby(level=0)["diff"].idxmin().apply(lambda x: x[1] if isinstance(x, tuple) else np.nan).dropna()
    if not len(atm_ks):
        return []
    k_lo, k_hi = float(atm_ks.min()) - 10.0, float(atm_ks.max()) + 10.0
    sub = df[(df["K"] >= k_lo) & (df["K"] <= k_hi)].copy()
    sub["date"] = day
    sub["dte"] = np.int8(dte_tag)
    sub["minute"] = sub["minute"].astype(np.int16)
    sub["is_call"] = (sub["right"] == "C").astype(np.int8)
    sub["K"] = sub["K"].astype(np.float32)
    sub["bid"] = sub["bid"].astype(np.float32)
    sub["ask"] = sub["ask"].astype(np.float32)
    return sub[["date", "dte", "minute", "is_call", "K", "bid", "ask"]]


def build_atm_quotes():
    t0 = time.time()
    d0_files = sorted(os.path.basename(x)[:-8] for x in glob.glob(os.path.join(D0_DIR, "*.parquet")))
    d0_files = [d for d in d0_files if "2025-11-01" <= d <= "2026-10-30"]
    tasks = [(d, 0, D0_DIR) for d in d0_files] + [(d, 1, D1_DIR) for d in d0_files]
    parts = []
    with ProcessPoolExecutor(max_workers=2) as ex:
        for res in ex.map(extract_atm_day, tasks, chunksize=16):
            if len(res):
                parts.append(res)
    out = pd.concat(parts, ignore_index=True)
    out_p = os.path.join(OUT_DIR, "ag_a8_spy_atm_quotes.parquet")
    out.to_parquet(out_p, index=False, compression="zstd")
    sz_mb = os.path.getsize(out_p) / (1024 * 1024)
    print(f"[Quotes] Saved {out_p}: rows={len(out):,}, size={sz_mb:.2f} MB in {time.time()-t0:.1f}s", flush=True)


def build_market_features():
    t0 = time.time()
    mfiles = sorted(glob.glob(os.path.join(M1_DIR, "*.parquet")))
    mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-10"]
    print(f"[Feats] Loading {len(mfiles)} monthly SPY 1m parquets...", flush=True)
    dfs = [pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in mfiles]
    raw = pd.concat(dfs, ignore_index=True)
    ts = pd.to_datetime(raw["time_key"])
    raw["date"] = ts.dt.strftime("%Y-%m-%d")
    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    # RTH bars ONLY: 09:31 .. 16:00 (m = 571 .. 960; m is bar END minute, so m <= t is strictly causal at clock t!)
    rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)
    print(f"[Feats] RTH 1m bars loaded: {len(rth):,} across {rth['date'].nunique()} days ({time.time()-t0:.1f}s)", flush=True)

    # Build finished multi-TF series (Daily, 4h, 1h, 15m, 5m) across the whole timeline so rolling stats warm up cleanly!
    # 1) Daily finished bars
    day_bars = rth.groupby("date", sort=True).agg(
        o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size")
    )
    day_bars = day_bars[day_bars["n"] >= 180].copy()  # drop corrupt <3h days if any
    valid_dates = list(day_bars.index)
    d_idx_map = {d: i for i, d in enumerate(valid_dates)}
    Dc = day_bars["c"].to_numpy(dtype=np.float64)
    Dh = day_bars["h"].to_numpy(dtype=np.float64)
    Dl = day_bars["l"].to_numpy(dtype=np.float64)
    Do = day_bars["o"].to_numpy(dtype=np.float64)
    D_atr = pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    # Prior 19 finished daily closes sum & sumsq for causal forming Daily Bollinger(20)!
    Dc_s = pd.Series(Dc)
    d_sum19 = Dc_s.rolling(19, min_periods=19).sum().shift(1).to_numpy()
    d_sq19 = (Dc_s ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    # Prior daily EMA states (E_{d-1}) so forming E_d(t) = alpha * c(t) + (1 - alpha) * E_{d-1}!
    d_emas_prev = {L: Dc_s.ewm(span=L, adjust=False).mean().shift(1).to_numpy() for L in (8, 20, 60, 120, 250)}

    # 2) Finished 4h bars (2 per RTH day: bucket 0 = 571..810 [09:30-13:30], bucket 1 = 811..960 [13:30-16:00])
    rth = rth[rth["date"].isin(d_idx_map)].copy().reset_index(drop=True)
    rth["b4h"] = np.where(rth["m"] <= 810, 0, 1)
    b4 = rth.groupby(["date", "b4h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b4_c = b4["c"].to_numpy(dtype=np.float64)
    b4_h = b4["h"].to_numpy(dtype=np.float64)
    b4_l = b4["l"].to_numpy(dtype=np.float64)
    b4_atr = pd.Series(b4_h - b4_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    b4_sum19 = pd.Series(b4_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    b4_sq19 = pd.Series(b4_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    b4_n0_mid, _, _ = calc_new0(b4_h, b4_l, b4_c)
    b4_n0_prev = pd.Series(b4_n0_mid).shift(1).bfill().to_numpy()
    b4_map = {idx: i for i, idx in enumerate(b4.index)}

    # 3) Finished 1h bars (7 per RTH day: end minutes <=600, <=660, <=720, <=780, <=840, <=900, <=960)
    rth["b1h"] = ((rth["m"] - 541) // 60).astype(np.int8)  # 571..600->0, 601..660->1, ..., 901..960->6
    b1h = rth.groupby(["date", "b1h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    h1_c = b1h["c"].to_numpy(dtype=np.float64)
    h1_h = b1h["h"].to_numpy(dtype=np.float64)
    h1_l = b1h["l"].to_numpy(dtype=np.float64)
    h1_o = b1h["o"].to_numpy(dtype=np.float64)
    h1_atr = pd.Series(h1_h - h1_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    h1_sum19 = pd.Series(h1_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    h1_sq19 = pd.Series(h1_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    h1_ma20_prev = pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    h1_ma20_prev4 = pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(4).to_numpy()
    h1_n0_mid, h1_n0_pit, h1_n0_peak = calc_new0(h1_h, h1_l, h1_c)
    h1_map = {idx: i for i, idx in enumerate(b1h.index)}

    # 4) Finished 15m bars (end minutes 585, 600, ..., 960 -> bucket (m - 571)//15)
    rth["b15"] = ((rth["m"] - 571) // 15).astype(np.int8)
    b15 = rth.groupby(["date", "b15"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    m15_c = b15["c"].to_numpy(dtype=np.float64)
    m15_h = b15["h"].to_numpy(dtype=np.float64)
    m15_l = b15["l"].to_numpy(dtype=np.float64)
    m15_o = b15["o"].to_numpy(dtype=np.float64)
    m15_atr = pd.Series(m15_h - m15_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    m15_sum19 = pd.Series(m15_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    m15_sq19 = pd.Series(m15_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    m15_map = {idx: i for i, idx in enumerate(b15.index)}

    # Precompute significant 15m swing levels (3-bar pivot: bar k-1 confirmed once bar k closes, with >=40% rejection wick OR double touch!)
    m15_piv_lo = np.zeros(len(b15), dtype=bool)
    m15_piv_hi = np.zeros(len(b15), dtype=bool)
    for k in range(1, len(b15) - 1):
        rg = max(m15_h[k] - m15_l[k], 1e-6)
        if m15_l[k] <= m15_l[k - 1] and m15_l[k] <= m15_l[k + 1]:
            wick_ok = (min(m15_o[k], m15_c[k]) - m15_l[k]) / rg >= 0.38
            # Check prior touches in last 50 15m bars (strictly <= k)
            lo_win = m15_l[max(0, k - 50):k]
            touch_ok = np.sum(np.abs(lo_win - m15_l[k]) <= 0.25 * m15_atr[k]) >= 1
            if wick_ok or touch_ok:
                m15_piv_lo[k] = True  # Note: confirmed at close of bar k+1!
        if m15_h[k] >= m15_h[k - 1] and m15_h[k] >= m15_h[k + 1]:
            wick_ok = (m15_h[k] - max(m15_o[k], m15_c[k])) / rg >= 0.38
            hi_win = m15_h[max(0, k - 50):k]
            touch_ok = np.sum(np.abs(hi_win - m15_h[k]) <= 0.25 * m15_atr[k]) >= 1
            if wick_ok or touch_ok:
                m15_piv_hi[k] = True

    # 5) Continuous 1m rolling features across RTH (within-day / cross-day causal)
    o1 = rth["open"].to_numpy(dtype=np.float64)
    h1 = rth["high"].to_numpy(dtype=np.float64)
    l1 = rth["low"].to_numpy(dtype=np.float64)
    c1 = rth["close"].to_numpy(dtype=np.float64)
    m_arr = rth["m"].to_numpy(dtype=np.int16)
    d_arr = rth["date"].to_numpy()

    s_c1 = pd.Series(c1)
    ma20_1m = s_c1.rolling(20, min_periods=10).mean().to_numpy()
    sd20_1m = np.maximum(s_c1.rolling(20, min_periods=10).std(ddof=0).to_numpy(), 1e-5)
    ma100_1m = s_c1.rolling(100, min_periods=30).mean().to_numpy()  # 5m 20-bar middle line!
    sd100_1m = np.maximum(s_c1.rolling(100, min_periods=30).std(ddof=0).to_numpy(), 1e-5)
    atr1 = np.maximum(pd.Series(h1 - l1).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
    med_body20 = np.maximum(pd.Series(np.abs(c1 - o1)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
    bw5_raw = (4.0 * sd100_1m) / np.maximum(c1, 1.0)
    bw5_med = np.maximum(pd.Series(bw5_raw).rolling(2000, min_periods=200).median().to_numpy(), 1e-6)

    b1_pos_all = np.clip((c1 - ma20_1m) / (2.0 * sd20_1m), -4.0, 4.0)
    b1_lo_all = np.clip((l1 - ma20_1m) / (2.0 * sd20_1m), -5.0, 5.0)
    b1_hi_all = np.clip((h1 - ma20_1m) / (2.0 * sd20_1m), -5.0, 5.0)
    b5_pos_all = np.clip((c1 - ma100_1m) / (2.0 * sd100_1m), -4.0, 4.0)
    b5_lo_all = np.clip((l1 - ma100_1m) / (2.0 * sd100_1m), -5.0, 5.0)
    b5_hi_all = np.clip((h1 - ma100_1m) / (2.0 * sd100_1m), -5.0, 5.0)

    def boll_forming(sum19, sq19, cur_c):
        if not np.isfinite(sum19):
            return 0.0
        s = sum19 + cur_c
        sq = sq19 + cur_c * cur_c
        mu = s / 20.0
        var = max(sq / 20.0 - mu * mu, 1e-8)
        return float(np.clip((cur_c - mu) / (2.0 * math.sqrt(var)), -4.0, 4.0))

    # Group row slices per day for super-fast per-day feature & causal-exit loop
    day_groups = rth.groupby("date", sort=True).indices
    out_rows = []
    target_days = [d for d in valid_dates if "2019-06-01" <= d <= "2026-10-30"]
    print(f"[Feats] Extracting causal features & dynamic exits across {len(target_days)} days...", flush=True)

    for di_cnt, d in enumerate(target_days):
        d_i = d_idx_map[d]
        if d_i < 25:
            continue
        idxs = day_groups[d]
        L_d = len(idxs)
        if L_d < 100:
            continue

        # Yesterday's levels & close
        y_close = Dc[d_i - 1]
        y_high = Dh[d_i - 1]
        y_low = Dl[d_i - 1]
        atr_d = max(D_atr[d_i], 0.5)
        day_open = o1[idxs[0]]
        gap_pct = (day_open / y_close - 1.0) * 100.0

        # Track running day & 4h & 1h forming OHLC inside the day
        run_d_hi = -1e18
        run_d_lo = 1e18
        cur_4h = -1
        f4_o, f4_h, f4_l = day_open, -1e18, 1e18
        cur_1h = -1
        f1_o, f1_h, f1_l = day_open, -1e18, 1e18
        morn_hi_1015 = -1e18
        morn_lo_1015 = 1e18

        is_1m_era = (d >= "2023-01-01")
        ms = m_arr[idxs]
        cs = c1[idxs]
        hs = h1[idxs]
        ls = l1[idxs]
        os_ = o1[idxs]

        # Map minute -> local index in idxs
        for loc_k in range(L_d):
            g_k = idxs[loc_k]
            tm = int(ms[loc_k])
            px = cs[loc_k]
            hi_k = hs[loc_k]
            lo_k = ls[loc_k]
            op_k = os_[loc_k]

            if hi_k > run_d_hi: run_d_hi = hi_k
            if lo_k < run_d_lo: run_d_lo = lo_k
            if tm <= 615:
                if hi_k > morn_hi_1015: morn_hi_1015 = hi_k
                if lo_k < morn_lo_1015: morn_lo_1015 = lo_k

            b4_id = 0 if tm <= 810 else 1
            if b4_id != cur_4h:
                cur_4h = b4_id
                f4_o, f4_h, f4_l = op_k, hi_k, lo_k
            else:
                if hi_k > f4_h: f4_h = hi_k
                if lo_k < f4_l: f4_l = lo_k

            b1h_id = (tm - 541) // 60
            if b1h_id != cur_1h:
                cur_1h = b1h_id
                f1_o, f1_h, f1_l = op_k, hi_k, lo_k
            else:
                if hi_k > f1_h: f1_h = hi_k
                if lo_k < f1_l: f1_l = lo_k

            # Decide whether to emit row for this minute
            if is_1m_era:
                if tm < 575 or tm > 940:
                    continue
            else:
                if tm < 585 or tm > 930 or (tm % 5 != 0):
                    continue
            if loc_k < 8 or loc_k + 2 >= L_d:
                continue

            # 1) 1m / 5m 3-10 bar transition features (strictly loc_k and earlier!)
            b1p = float(b1_pos_all[g_k])
            b1_min5 = float(np.min(b1_lo_all[g_k - 4:g_k + 1]))
            b1_max5 = float(np.max(b1_hi_all[g_k - 4:g_k + 1]))
            b5p = float(b5_pos_all[g_k])
            w30 = max(0, g_k - 29)
            b5_min6 = float(np.min(b5_lo_all[w30:g_k + 1]))
            b5_max6 = float(np.max(b5_hi_all[w30:g_k + 1]))

            a1 = atr1[g_k]
            stop_ll = float(np.clip((np.min(ls[loc_k - 2:loc_k + 1]) - np.min(ls[max(0, loc_k - 7):loc_k - 2])) / a1, -5.0, 5.0))
            stop_hh = float(np.clip((np.max(hs[max(0, loc_k - 7):loc_k - 2]) - np.max(hs[loc_k - 2:loc_k + 1])) / a1, -5.0, 5.0))

            # 3-bar rejection wicks
            rng3 = np.maximum(hs[loc_k - 2:loc_k + 1] - ls[loc_k - 2:loc_k + 1], 1e-5)
            wbull3 = float(np.max((np.minimum(os_[loc_k - 2:loc_k + 1], cs[loc_k - 2:loc_k + 1]) - ls[loc_k - 2:loc_k + 1]) / rng3))
            wbear3 = float(np.max((hs[loc_k - 2:loc_k + 1] - np.maximum(os_[loc_k - 2:loc_k + 1], cs[loc_k - 2:loc_k + 1])) / rng3))

            # 1m & 5m 20MA reclaim sequence
            diff1 = c1[g_k - 4:g_k + 1] - ma20_1m[g_k - 4:g_k + 1]
            rec1 = 1.0 if (diff1[-1] > 0 and np.any(diff1[:-1] < 0)) else (-1.0 if (diff1[-1] < 0 and np.any(diff1[:-1] > 0)) else 0.0)
            diff5 = c1[max(0, g_k - 15):g_k + 1] - ma100_1m[max(0, g_k - 15):g_k + 1]
            rec5 = 1.0 if (diff5[-1] > 0 and np.any(diff5[:-1] < 0)) else (-1.0 if (diff5[-1] < 0 and np.any(diff5[:-1] > 0)) else 0.0)

            rng1 = max(hi_k - lo_k, 1e-5)
            body1_sgn = float((px - op_k) / rng1)
            body1_rel = float(np.clip(abs(px - op_k) / med_body20[g_k], 0.0, 6.0))
            # 2-bar composite body strength (for clean 2-bar turns)
            rng2 = max(max(hi_k, hs[loc_k - 1]) - min(lo_k, ls[loc_k - 1]), 1e-5)
            body2_sgn = float((px - os_[loc_k - 1]) / rng2)

            # Chop crosses in last 20 1m bars
            sgn20 = np.sign(c1[max(0, g_k - 19):g_k + 1] - ma20_1m[max(0, g_k - 19):g_k + 1])
            chop_x = float(np.sum(sgn20[1:] * sgn20[:-1] < 0) / 10.0)
            bw5_r = float(np.clip(bw5_raw[g_k] / bw5_med[g_k], 0.2, 5.0))

            # 2) Causal Higher-Timeframe Bollinger & Forming Candle Geometry
            b15_id = (tm - 571) // 15
            i15 = m15_map[(d, b15_id)]
            b15p = boll_forming(m15_sum19[i15], m15_sq19[i15], px)

            i1h = h1_map[(d, b1h_id)]
            b60p = boll_forming(h1_sum19[i1h], h1_sq19[i1h], px)

            i4h = b4_map[(d, b4_id)]
            b240p = boll_forming(b4_sum19[i4h], b4_sq19[i4h], px)
            bdp = boll_forming(d_sum19[d_i], d_sq19[d_i], px)

            htf_arr = (b15p, b60p, b240p, bdp)
            htf_dn = float(sum(1 for v in htf_arr if v <= -0.70))
            htf_up = float(sum(1 for v in htf_arr if v >= 0.70))

            # Forming Daily EMA stack
            e_cur = [ (2.0/(L+1.0))*px + (1.0 - 2.0/(L+1.0))*d_emas_prev[L][d_i] for L in (8, 20, 60, 120, 250) ]
            d_stack = float(sum(np.sign(e_cur[q] - e_cur[q + 1]) for q in range(4)))
            h1_slp = float(np.clip((h1_ma20_prev[i1h] - h1_ma20_prev4[i1h]) / max(h1_atr[i1h], 0.1), -4.0, 4.0)) if np.isfinite(h1_ma20_prev4[i1h]) else 0.0

            # Forming Daily & 4h candle shape (Clarif. 9)
            rng_d = max(run_d_hi - run_d_lo, 1e-4)
            d_push = float(np.clip((px - day_open) / atr_d, -4.0, 4.0))
            d_ltail = float((min(day_open, px) - run_d_lo) / rng_d)
            d_utail = float((run_d_hi - max(day_open, px)) / rng_d)

            atr_4h = max(b4_atr[i4h], 0.25)
            rng_4h = max(f4_h - f4_l, 1e-4)
            h4_push = float(np.clip((px - f4_o) / atr_4h, -4.0, 4.0))
            h4_ltail = float((min(f4_o, px) - f4_l) / rng_4h)
            h4_utail = float((f4_h - max(f4_o, px)) / rng_4h)

            # 1h flip & NEW0 (strictly last finished 1h/4h bar `i1h - 1` so zero look-ahead!)
            h1_flip = 0.0
            if i1h >= 1:
                prev_red = h1_c[i1h - 1] < h1_o[i1h - 1]
                prev_grn = h1_c[i1h - 1] > h1_o[i1h - 1]
                if prev_red and px > f1_o and (px - f1_o) >= 0.15 * max(h1_atr[i1h], 0.1):
                    h1_flip = 1.0
                elif prev_grn and px < f1_o and (f1_o - px) >= 0.15 * max(h1_atr[i1h], 0.1):
                    h1_flip = -1.0
            n0_1h = float(h1_n0_mid[i1h - 1]) if i1h >= 1 else 50.0
            n0_1h_pit = float(h1_n0_pit[i1h - 1]) if i1h >= 1 else 0.0
            n0_1h_pk = float(h1_n0_peak[i1h - 1]) if i1h >= 1 else 0.0
            n0_4h = float(b4_n0_prev[i4h])

            # 3) Significant 15m swing levels (confirmed strictly <= i15 - 2, since pivot k needs bar k+1 finished!)
            a15 = max(m15_atr[i15], 0.15)
            hi_end = max(0, i15 - 1)  # indices 0..i15-2 have k+1 <= i15-1 (finished!)
            lo_start = max(0, hi_end - 52)
            sup_cands = [m15_l[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_lo[z] and m15_l[z] < px]
            res_cands = [m15_h[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_hi[z] and m15_h[z] > px]
            sup_cands.append(y_low)
            res_cands.append(y_high)
            below_s = [v for v in sup_cands if v < px]
            above_r = [v for v in res_cands if v > px]
            dist_sup15 = float(min(10.0, (px - max(below_s)) / a15)) if below_s else 10.0
            dist_res15 = float(min(10.0, (min(above_r) - px) / a15)) if above_r else 10.0

            brk_morn = 0.0
            if tm > 615 and morn_hi_1015 > -1e17:
                if px > morn_hi_1015: brk_morn = 1.0
                elif px < morn_lo_1015: brk_morn = -1.0

            # 4) Causal outcomes entered at loc_k + 1 (1-minute delay!)
            ent_k = loc_k + 1
            ent_m = int(ms[ent_k])
            ent_px = cs[ent_k]

            def price_at_or_before(target_m):
                # Find bar in today's ms at target_m (capped at 955 / L_d-1)
                tm_cap = min(target_m, 955)
                j = int(np.searchsorted(ms, tm_cap, side="left"))
                if j >= L_d:
                    j = L_d - 1
                elif ms[j] > tm_cap and j > ent_k:
                    j -= 1
                return cs[j], int(ms[j])

            px15, _ = price_at_or_before(ent_m + 15)
            px45, _ = price_at_or_before(ent_m + 45)
            mv_15m_c = float((px15 / ent_px - 1.0) * 68000.0)
            mv_45m_c = float((px45 / ent_px - 1.0) * 68000.0)

            # Precompute E3 (15m armed 1m-20MA) and Dynamic Runner (6m stall scratch + armed 5m-20MA up to 60m cap) for +1 and -1
            res_ex = {}
            for sgn, tag in ((1.0, "up"), (-1.0, "dn")):
                # E3 (armed 1m 20MA, 15m cap, +1m fill delay)
                armed1 = (cs[loc_k] - ma20_1m[g_k]) * sgn >= 0
                ex_e3_m = min(ent_m + 15, 955)
                for q in range(ent_k, L_d - 2):
                    mq = int(ms[q])
                    if mq + 1 > ent_m + 15 or mq >= 954:
                        break
                    gq = idxs[q]
                    if (cs[q] - ma20_1m[gq]) * sgn >= 0:
                        armed1 = True
                        continue
                    if armed1 and (cs[q + 1] - ma20_1m[idxs[q + 1]]) * sgn < 0:
                        ex_e3_m = min(int(ms[q + 2]), 955)
                        break
                px_e3, ex_e3_m = price_at_or_before(ex_e3_m)
                res_ex[f"mv_e3_{tag}"] = float(sgn * (px_e3 / ent_px - 1.0) * 68000.0)
                res_ex[f"ex_e3_{tag}"] = ex_e3_m

                # Dynamic Runner Exit (Clarif. 4, 5, 8):
                # - Check at +5m (ent_k + 5): if stalled (< +0.15*atr1 AND wrong side of 1m 20MA), scratch at +6m (ent_k + 6)!
                # - Else hold up to 60m cap (min(ent_m + 60, 955)) until armed 5m-20MA (ma100_1m) lost for 3 consecutive 1m bars (+1m fill delay)!
                ex_dyn_m = min(ent_m + 60, 955)
                if ent_k + 6 < L_d:
                    q5 = ent_k + 5
                    if int(ms[q5]) <= ent_m + 6:
                        fav_move = sgn * (cs[q5] - ent_px)
                        on_1m_side = (cs[q5] - ma20_1m[idxs[q5]]) * sgn >= 0
                        if fav_move < 0.15 * a1 and not on_1m_side:
                            ex_dyn_m = min(int(ms[ent_k + 6]), 955)
                if ex_dyn_m == min(ent_m + 60, 955):
                    armed5 = (cs[loc_k] - ma100_1m[g_k]) * sgn >= 0
                    bad_run = 0
                    for q in range(ent_k + 5, L_d - 1):
                        mq = int(ms[q])
                        if mq >= ex_dyn_m or mq >= 954:
                            break
                        gq = idxs[q]
                        if (cs[q] - ma100_1m[gq]) * sgn >= 0:
                            armed5 = True
                            bad_run = 0
                        elif armed5:
                            bad_run += 1
                            if bad_run >= 3:
                                ex_dyn_m = min(int(ms[q + 1]), 955)
                                break
                px_dyn, ex_dyn_m = price_at_or_before(ex_dyn_m)
                res_ex[f"mv_dyn_{tag}"] = float(sgn * (px_dyn / ent_px - 1.0) * 68000.0)
                res_ex[f"ex_dyn_{tag}"] = ex_dyn_m

            out_rows.append((
                d, tm,
                b1p, b1_min5, b1_max5, b5p, b5_min6, b5_max6,
                stop_ll, stop_hh, wbull3, wbear3, rec1, rec5,
                body1_sgn, body1_rel, body2_sgn, chop_x, bw5_r,
                b15p, b60p, b240p, bdp, htf_dn, htf_up, d_stack, h1_slp,
                d_push, d_ltail, d_utail, h4_push, h4_ltail, h4_utail,
                h1_flip, n0_1h, n0_1h_pit, n0_1h_pk, n0_4h,
                dist_sup15, dist_res15, brk_morn, gap_pct, (tm - 570.0) / 390.0,
                mv_15m_c, mv_45m_c,
                res_ex["mv_e3_up"], res_ex["mv_e3_dn"], res_ex["ex_e3_up"], res_ex["ex_e3_dn"],
                res_ex["mv_dyn_up"], res_ex["mv_dyn_dn"], res_ex["ex_dyn_up"], res_ex["ex_dyn_dn"],
            ))

        if (di_cnt + 1) % 300 == 0 or di_cnt + 1 == len(target_days):
            print(f"  {di_cnt+1}/{len(target_days)} days ({len(out_rows):,} rows, {time.time()-t0:.1f}s)", flush=True)

    cols = [
        "date", "t",
        "b1p", "b1_min5", "b1_max5", "b5p", "b5_min6", "b5_max6",
        "stop_ll", "stop_hh", "wbull3", "wbear3", "rec1", "rec5",
        "body1_sgn", "body1_rel", "body2_sgn", "chop_x", "bw5_r",
        "b15p", "b60p", "b240p", "bdp", "htf_dn", "htf_up", "d_stack", "h1_slp",
        "d_push", "d_ltail", "d_utail", "h4_push", "h4_ltail", "h4_utail",
        "h1_flip", "n0_1h", "n0_1h_pit", "n0_1h_pk", "n0_4h",
        "dist_sup15", "dist_res15", "brk_morn", "gap_pct", "tod",
        "mv_15m_c", "mv_45m_c",
        "mv_e3_up", "mv_e3_dn", "ex_e3_up", "ex_e3_dn",
        "mv_dyn_up", "mv_dyn_dn", "ex_dyn_up", "ex_dyn_dn",
    ]
    fdf = pd.DataFrame(out_rows, columns=cols)
    fdf["t"] = fdf["t"].astype(np.int16)
    for c in cols[2:]:
        if c.startswith("ex_"):
            fdf[c] = fdf[c].astype(np.int16)
        else:
            fdf[c] = fdf[c].astype(np.float32)

    out_p = os.path.join(OUT_DIR, "ag_a8_spy_market_feats.parquet")
    fdf.to_parquet(out_p, index=False, compression="zstd")
    sz_mb = os.path.getsize(out_p) / (1024 * 1024)
    print(f"[Feats] Saved {out_p}: rows={len(fdf):,}, size={sz_mb:.2f} MB in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    build_market_features()
    build_atm_quotes()
