#!/usr/bin/env python3
"""Cycle A9 (`Combined-Bot v1`): Minute-by-Minute Combined-Leads State-Machine Bot.
Pre-registered in `PREREG_2026-12-02_ag-a9-combined-leads-bot_v1.md` and committed to git BEFORE first run.
  - Runs on train2 (`nice -n 10 ~/mm/venv/bin/python ag_a9_combined_leads_bot_v1.py`), pure market data ONLY (zero owner trades).
  - Continuous 1-minute clock (`09:40..15:45` NY): default when flat = `WAIT`; default when open = `HOLD` (NO 15-minute timer!).
  - Combines: Step Zero Wait shield + v4 chop shield + TP3/MB1 Two-Playbook routing (with NEW0, forming 4h/D tails,
    1h flip, 2-3 bar flush/wick/reclaim, 30m trend alignment) + Asymmetric Anti-Hope Stop + v3 BandWalk_EMA5 / 5m-mid Runner Hold.
  - Evaluates Block A (`2018-12-03..2024-07-31`), Block B (`2024-08-01..2025-10-31`), and Block C (`2025-11-03..2026-04-30`)
    on SPY (`+1m` entry & `+1m` exit delay) AND real `SPY 1DTE ATM` (primary) + `SPY 0DTE ATM` option quotes (`$1.40` comm,
    `missing bid = $0`). `May-Oct 2026` (`>= 2026-05-01`) is NOT loaded or touched.
"""
import glob, json, math, os, time
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
M1_DIR = os.path.join(MM, "in", "moomoo", "1m", "SPY")
D0_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy0dte")
D1_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy1dte")
OUT_DIR = os.path.join(MM, "ag_work")
os.makedirs(OUT_DIR, exist_ok=True)

CUTOFF_SEALED = "2026-05-01"
COMM_SPY = 1.40  # $0.70/side x 2 per contract ($0.014/sh)


def cl_t(vals, dates_arr):
    vals = np.asarray(vals, dtype=float)
    dates_arr = np.asarray(dates_arr)
    ok = np.isfinite(vals)
    vals, dates_arr = vals[ok], dates_arr[ok]
    if len(vals) < 5:
        return float("nan")
    s = pd.Series(vals).groupby(dates_arr).sum()
    if len(s) < 2:
        return float("nan")
    mu = float(vals.mean())
    dev = pd.Series(vals - mu).groupby(dates_arr).sum().to_numpy()
    se = math.sqrt(float(np.sum(dev ** 2))) / len(vals)
    return float(mu / se) if se > 0 else float("nan")


def calc_new0(hi: np.ndarray, lo: np.ndarray, cl: np.ndarray):
    s_hi, s_lo = pd.Series(hi), pd.Series(lo)
    def rsv(k):
        hh = s_hi.rolling(k, min_periods=max(2, k // 3)).max().to_numpy()
        ll = s_lo.rolling(k, min_periods=max(2, k // 3)).min().to_numpy()
        den = np.where(hh > ll, hh - ll, 1.0)
        return np.where(hh > ll, (cl - ll) / den * 100.0, 50.0)
    r21 = pd.Series(rsv(21)).ewm(alpha=1 / 5, adjust=False).mean().to_numpy()
    return r21.astype(np.float64)


def boll_forming(sum19: float, sq19: float, cur_c: float) -> float:
    if not np.isfinite(sum19):
        return 0.0
    s = sum19 + cur_c
    sq = sq19 + cur_c * cur_c
    mu = s / 20.0
    var = max(sq / 20.0 - mu * mu, 1e-8)
    return float(np.clip((cur_c - mu) / (2.0 * math.sqrt(var)), -4.0, 4.0))


def run_simulation():
    t0 = time.time()
    mfiles = sorted(glob.glob(os.path.join(M1_DIR, "*.parquet")))
    # Strictly load ONLY months <= 2026-04 so May-Oct 2026 is NEVER opened!
    mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
    print(f"[A9] Loading {len(mfiles)} monthly SPY 1m parquets (<= 2026-04 only; May-Oct 2026 untouched)...", flush=True)
    dfs = [pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in mfiles]
    raw = pd.concat(dfs, ignore_index=True)
    ts = pd.to_datetime(raw["time_key"])
    raw["date"] = ts.dt.strftime("%Y-%m-%d")
    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    rth = raw[(raw["date"] < CUTOFF_SEALED) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)

    day_bars = rth.groupby("date", sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size"))
    day_bars = day_bars[day_bars["n"] >= 180].copy()
    valid_dates = list(day_bars.index)
    d_idx_map = {d: i for i, d in enumerate(valid_dates)}
    rth = rth[rth["date"].isin(d_idx_map)].copy().reset_index(drop=True)
    print(f"[A9] Loaded {len(rth):,} RTH 1m bars across {len(valid_dates)} days ({valid_dates[0]}..{valid_dates[-1]}) [{time.time()-t0:.1f}s]", flush=True)

    # Precompute higher-timeframe finished series (strictly shifted by 1 when read!)
    Dc = day_bars["c"].to_numpy(np.float64); Dh = day_bars["h"].to_numpy(np.float64); Dl = day_bars["l"].to_numpy(np.float64)
    D_atr = pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    Dc_s = pd.Series(Dc)
    d_sum19 = Dc_s.rolling(19, min_periods=19).sum().shift(1).to_numpy()
    d_sq19 = (Dc_s ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    d_emas_prev = {L: Dc_s.ewm(span=L, adjust=False).mean().shift(1).to_numpy() for L in (8, 20, 60, 120, 250)}

    rth["b4h"] = np.where(rth["m"] <= 810, 0, 1)
    b4 = rth.groupby(["date", "b4h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b4_c, b4_h, b4_l = b4["c"].to_numpy(np.float64), b4["h"].to_numpy(np.float64), b4["l"].to_numpy(np.float64)
    b4_sum19 = pd.Series(b4_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    b4_sq19 = pd.Series(b4_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    b4_n0_prev = pd.Series(calc_new0(b4_h, b4_l, b4_c)).shift(1).bfill().to_numpy()
    b4_map = {idx: i for i, idx in enumerate(b4.index)}

    rth["b1h"] = ((rth["m"] - 541) // 60).astype(np.int8)
    b1h = rth.groupby(["date", "b1h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    h1_c, h1_h, h1_l, h1_o = b1h["c"].to_numpy(np.float64), b1h["h"].to_numpy(np.float64), b1h["l"].to_numpy(np.float64), b1h["o"].to_numpy(np.float64)
    h1_atr = pd.Series(h1_h - h1_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    h1_sum19 = pd.Series(h1_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    h1_sq19 = pd.Series(h1_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    h1_ma20_prev = pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    h1_ma20_prev4 = pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(4).to_numpy()
    h1_n0 = calc_new0(h1_h, h1_l, h1_c)
    h1_map = {idx: i for i, idx in enumerate(b1h.index)}

    rth["b15"] = ((rth["m"] - 571) // 15).astype(np.int8)
    b15 = rth.groupby(["date", "b15"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    m15_c, m15_h, m15_l, m15_o = b15["c"].to_numpy(np.float64), b15["h"].to_numpy(np.float64), b15["l"].to_numpy(np.float64), b15["o"].to_numpy(np.float64)
    m15_atr = pd.Series(m15_h - m15_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    m15_sum19 = pd.Series(m15_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    m15_sq19 = pd.Series(m15_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    m15_map = {idx: i for i, idx in enumerate(b15.index)}

    m15_piv_lo = np.zeros(len(b15), dtype=bool)
    m15_piv_hi = np.zeros(len(b15), dtype=bool)
    for k in range(1, len(b15) - 1):
        rg = max(m15_h[k] - m15_l[k], 1e-6)
        if m15_l[k] <= m15_l[k - 1] and m15_l[k] <= m15_l[k + 1]:
            wick_ok = (min(m15_o[k], m15_c[k]) - m15_l[k]) / rg >= 0.38
            touch_ok = np.sum(np.abs(m15_l[max(0, k - 50):k] - m15_l[k]) <= 0.25 * m15_atr[k]) >= 1
            if wick_ok or touch_ok:
                m15_piv_lo[k] = True
        if m15_h[k] >= m15_h[k - 1] and m15_h[k] >= m15_h[k + 1]:
            wick_ok = (m15_h[k] - max(m15_o[k], m15_c[k])) / rg >= 0.38
            touch_ok = np.sum(np.abs(m15_h[max(0, k - 50):k] - m15_h[k]) <= 0.25 * m15_atr[k]) >= 1
            if wick_ok or touch_ok:
                m15_piv_hi[k] = True

    # Continuous 1m & 5m causal series
    o1, h1, l1, c1 = rth["open"].to_numpy(np.float64), rth["high"].to_numpy(np.float64), rth["low"].to_numpy(np.float64), rth["close"].to_numpy(np.float64)
    m_arr = rth["m"].to_numpy(np.int16)
    s_c1 = pd.Series(c1)
    ma20_1m = s_c1.rolling(20, min_periods=10).mean().to_numpy()
    sd20_1m = np.maximum(s_c1.rolling(20, min_periods=10).std(ddof=0).to_numpy(), 1e-5)
    ma100_1m = s_c1.rolling(100, min_periods=30).mean().to_numpy()   # 5m 20-bar middle line
    sd100_1m = np.maximum(s_c1.rolling(100, min_periods=30).std(ddof=0).to_numpy(), 1e-5)
    ema25_1m = s_c1.ewm(span=25, adjust=False).mean().to_numpy()      # 5m EMA5 (for v3 BandWalk_EMA5!)
    atr1 = np.maximum(pd.Series(h1 - l1).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
    med_body20 = np.maximum(pd.Series(np.abs(c1 - o1)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
    bw5_raw = (4.0 * sd100_1m) / np.maximum(c1, 1.0)
    bw5_med = np.maximum(pd.Series(bw5_raw).rolling(2000, min_periods=200).median().to_numpy(), 1e-6)

    b1_pos = np.clip((c1 - ma20_1m) / (2.0 * sd20_1m), -4.0, 4.0)
    b1_lo = np.clip((l1 - ma20_1m) / (2.0 * sd20_1m), -5.0, 5.0)
    b1_hi = np.clip((h1 - ma20_1m) / (2.0 * sd20_1m), -5.0, 5.0)
    b5_pos = np.clip((c1 - ma100_1m) / (2.0 * sd100_1m), -4.0, 4.0)
    b5_lo = np.clip((l1 - ma100_1m) / (2.0 * sd100_1m), -5.0, 5.0)
    b5_hi = np.clip((h1 - ma100_1m) / (2.0 * sd100_1m), -5.0, 5.0)

    day_groups = rth.groupby("date", sort=True).indices
    target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]
    trades = []
    # Also save all 1m candidate signals (even when another trade is open) for the calm-replay alignment check!
    bar_signals = []
    day_closes_dict = {}  # for fast random-minute control on exact same days & hold durations

    print(f"[A9] Running minute-by-minute state machine across {len(target_days)} days...", flush=True)
    for di_cnt, d in enumerate(target_days):
        d_i = d_idx_map[d]
        if d_i < 20:
            continue
        idxs = day_groups[d]
        L_d = len(idxs)
        if L_d < 120:
            continue

        ms = m_arr[idxs]; cs = c1[idxs]; hs = h1[idxs]; ls = l1[idxs]; os_ = o1[idxs]
        day_closes_dict[d] = (ms, cs)

        y_high, y_low = Dh[d_i - 1], Dl[d_i - 1]
        atr_d = max(D_atr[d_i], 0.5)
        day_open = os_[0]

        run_d_hi, run_d_lo = -1e18, 1e18
        cur_4h, f4_o, f4_h, f4_l = -1, day_open, -1e18, 1e18
        cur_1h, f1_o, f1_h, f1_l = -1, day_open, -1e18, 1e18

        # Daily state-machine variables
        nxt_allowed_k = 0
        trades_today = 0
        consec_stops = 0

        for loc_k in range(L_d):
            g_k = idxs[loc_k]
            tm = int(ms[loc_k])
            px, hi_k, lo_k, op_k = cs[loc_k], hs[loc_k], ls[loc_k], os_[loc_k]

            # Track intraday high/low PRIOR to current bar for wall checks, then update
            prev_day_hi_20 = float(np.max(hs[:max(1, loc_k - 5)])) if loc_k >= 20 else -1e18
            prev_day_lo_20 = float(np.min(ls[:max(1, loc_k - 5)])) if loc_k >= 20 else 1e18

            if hi_k > run_d_hi: run_d_hi = hi_k
            if lo_k < run_d_lo: run_d_lo = lo_k

            b4_id = 0 if tm <= 810 else 1
            if b4_id != cur_4h:
                cur_4h, f4_o, f4_h, f4_l = b4_id, op_k, hi_k, lo_k
            else:
                if hi_k > f4_h: f4_h = hi_k
                if lo_k < f4_l: f4_l = lo_k

            b1h_id = (tm - 541) // 60
            if b1h_id != cur_1h:
                cur_1h, f1_o, f1_h, f1_l = b1h_id, op_k, hi_k, lo_k
            else:
                if hi_k > f1_h: f1_h = hi_k
                if lo_k < f1_l: f1_l = lo_k

            # Decision window: 09:40 .. 15:45 NY (580..945)
            if tm < 580 or tm > 945 or loc_k < 10 or loc_k + 2 >= L_d:
                continue

            # Compute causal features at loc_k
            a1 = atr1[g_k]
            bw5_r = float(bw5_raw[g_k] / bw5_med[g_k])
            sgn20 = np.sign(c1[max(0, g_k - 19):g_k + 1] - ma20_1m[max(0, g_k - 19):g_k + 1])
            chop_crosses20 = int(np.sum(sgn20[1:] * sgn20[:-1] < 0))
            if bw5_r < 0.65 and chop_crosses20 >= 5:
                continue  # dead chop box -> WAIT

            b15_id = (tm - 571) // 15
            i15 = m15_map[(d, b15_id)]
            i1h = h1_map[(d, b1h_id)]
            i4h = b4_map[(d, b4_id)]

            b15p = boll_forming(m15_sum19[i15], m15_sq19[i15], px)
            b60p = boll_forming(h1_sum19[i1h], h1_sq19[i1h], px)
            b240p = boll_forming(b4_sum19[i4h], b4_sq19[i4h], px)
            bdp = boll_forming(d_sum19[d_i], d_sq19[d_i], px)
            htf_tuple = (b15p, b60p, b240p, bdp)

            rng_d = max(run_d_hi - run_d_lo, 1e-4)
            d_push = (px - day_open) / atr_d
            d_ltail = (min(day_open, px) - run_d_lo) / rng_d
            d_utail = (run_d_hi - max(day_open, px)) / rng_d

            rng_4h = max(f4_h - f4_l, 1e-4)
            h4_ltail = (min(f4_o, px) - f4_l) / rng_4h
            h4_utail = (f4_h - max(f4_o, px)) / rng_4h

            e_cur = [(2.0 / (L + 1.0)) * px + (1.0 - 2.0 / (L + 1.0)) * d_emas_prev[L][d_i] for L in (8, 20, 60, 120, 250)]
            d_stack = sum(np.sign(e_cur[q] - e_cur[q + 1]) for q in range(4))
            h1_slp = ((h1_ma20_prev[i1h] - h1_ma20_prev4[i1h]) / max(h1_atr[i1h], 0.1)) if np.isfinite(h1_ma20_prev4[i1h]) else 0.0

            h1_flip = 0
            if i1h >= 1:
                if h1_c[i1h - 1] < h1_o[i1h - 1] and (px - f1_o) >= 0.15 * max(h1_atr[i1h], 0.1):
                    h1_flip = 1
                elif h1_c[i1h - 1] > h1_o[i1h - 1] and (f1_o - px) >= 0.15 * max(h1_atr[i1h], 0.1):
                    h1_flip = -1
            n0_1h_val = float(h1_n0[i1h - 1]) if i1h >= 1 else 50.0
            n0_4h_val = float(b4_n0_prev[i4h])

            # Structural 15m + yesterday + intraday (>20m old) levels
            a15 = max(m15_atr[i15], 0.15)
            hi_end = max(0, i15 - 1)
            lo_start = max(0, hi_end - 52)
            sup_cands = [m15_l[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_lo[z] and m15_l[z] < px]
            res_cands = [m15_h[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_hi[z] and m15_h[z] > px]
            if y_low < px: sup_cands.append(y_low)
            if y_high > px: res_cands.append(y_high)
            if prev_day_lo_20 < px: sup_cands.append(prev_day_lo_20)
            if prev_day_hi_20 > px: res_cands.append(prev_day_hi_20)
            dist_sup15 = (px - max(sup_cands)) / a15 if sup_cands else 10.0
            dist_res15 = (min(res_cands) - px) / a15 if res_cands else 10.0

            # 1m / 5m candle & transition metrics
            b1p, b1p_prev = float(b1_pos[g_k]), float(b1_pos[g_k - 1])
            b5p = float(b5_pos[g_k])
            rng1 = max(hi_k - lo_k, 1e-5)
            body1_sgn = (px - op_k) / rng1
            body1_rel = abs(px - op_k) / med_body20[g_k]
            rng_prev = max(hs[loc_k - 1] - ls[loc_k - 1], 1e-5)
            prev_lwick = (min(os_[loc_k - 1], cs[loc_k - 1]) - ls[loc_k - 1]) / rng_prev
            prev_uwick = (hs[loc_k - 1] - max(os_[loc_k - 1], cs[loc_k - 1])) / rng_prev

            dir30 = c1[g_k - 2] - c1[max(0, g_k - 32)]

            chosen_side = 0
            chosen_pb = ""
            for sgn in (1, -1):
                is_up = (sgn > 0)
                htf_against = sum(1 for v in htf_tuple if sgn * v <= -0.75)
                htf_with = sum(1 for v in htf_tuple if sgn * v >= 0.75)

                # Midday chop shield (11:30..13:15 NY): require volatility or strong HTF setup
                if 690 <= tm <= 795 and bw5_r < 1.00 and htf_against < 2 and abs(d_push) < 0.80:
                    continue

                # Hard Wait Pre-Gate (Step Zero + Must-Haves)
                b1_d = sgn * b1p
                b5_d = sgn * b5p
                if b1_d <= 0.0 or b1_d >= 0.85 or b5_d >= 0.80:
                    continue  # must be on favorable side of 1m 20MA without chasing
                if htf_with >= 4:
                    continue  # 4-TF exhaustion
                dist_wall = dist_res15 if is_up else dist_sup15
                if dist_wall < 0.30:
                    continue  # right into unbroken resistance/support wall

                b_fav = sgn * body1_sgn
                pw_fav = prev_lwick if is_up else prev_uwick
                if not ((b_fav >= 0.42 and body1_rel >= 0.80) or (pw_fav >= 0.45 and b_fav >= 0.25 and body1_rel >= 0.60)):
                    continue  # star / doji / weak candle -> WAIT

                # Stopped adverse extremes + 1m 20MA reclaim within last 10 bars
                if is_up:
                    stop_ok = np.min(ls[loc_k - 2:loc_k + 1]) >= np.min(ls[max(0, loc_k - 9):loc_k - 2]) - 0.05 * a1
                    was_across10 = np.any(c1[g_k - 9:g_k] < ma20_1m[g_k - 9:g_k])
                else:
                    stop_ok = np.max(hs[loc_k - 2:loc_k + 1]) <= np.max(hs[max(0, loc_k - 9):loc_k - 2]) + 0.05 * a1
                    was_across10 = np.any(c1[g_k - 9:g_k] > ma20_1m[g_k - 9:g_k])
                if not (stop_ok and was_across10):
                    continue
                reclaim_2bar_or_power = (sgn * b1p_prev > 0.0) or (body1_rel >= 1.25 and b_fav >= 0.50)
                if not reclaim_2bar_or_power:
                    continue

                # Check Playbook R (Multi-TF Stretched Reversal)
                flush5_30 = (-float(np.min(b5_lo[max(0, g_k - 29):g_k + 1]))) if is_up else float(np.max(b5_hi[max(0, g_k - 29):g_k + 1]))
                flush1_10 = (-float(np.min(b1_lo[g_k - 9:g_k + 1]))) if is_up else float(np.max(b1_hi[g_k - 9:g_k + 1]))
                stretch_R = (htf_against >= 2) or ((sgn * b60p <= -0.90 or sgn * b240p <= -0.90) and flush5_30 >= 1.00)
                if stretch_R:
                    n0_ok = ((50.0 - n0_1h_val) >= 22.0 or (50.0 - n0_4h_val) >= 22.0) if is_up else ((n0_1h_val - 50.0) >= 22.0 or (n0_4h_val - 50.0) >= 22.0)
                    tail_or_lvl_ok = ((h4_ltail >= 0.30 or d_ltail >= 0.30 or dist_sup15 <= 0.40) if is_up
                                      else (h4_utail >= 0.30 or d_utail >= 0.30 or dist_res15 <= 0.40))
                    flush_ok = (flush1_10 >= 0.90)
                    if int(n0_ok) + int(tail_or_lvl_ok) + int(flush_ok) >= 2:
                        chosen_side = sgn; chosen_pb = "R"; break

                # Check Playbook T (Aligned HTF Trend Pullback)
                h1_aligned = (sgn * b60p >= 0.05 and sgn * h1_slp >= 0.0) or (sgn * h1_flip > 0)
                d_aligned = (sgn * d_stack >= 0.0) and (sgn * bdp <= 0.85)
                dir30_ok = (sgn * dir30 > 0.0)
                if h1_aligned and d_aligned and dir30_ok:
                    dip5_15 = float(np.min(b5_lo[max(0, g_k - 14):g_k + 1])) if is_up else (-float(np.max(b5_hi[max(0, g_k - 14):g_k + 1])))
                    if dip5_15 <= 0.10 and (sgn * b15p >= -0.60) and (0.0 <= b5_d <= 0.65):
                        chosen_side = sgn; chosen_pb = "T"; break

            if chosen_side == 0:
                continue

            if d >= "2023-01-01":
                bar_signals.append((d, tm, chosen_side, chosen_pb))

            # Portfolio state-machine execution check (1 position at a time, max 2/day, anti-tilt)
            if loc_k < nxt_allowed_k or trades_today >= 2 or consec_stops >= 2:
                continue

            # ENTER at loc_k + 1 (1-minute execution delay!)
            ent_k = loc_k + 1
            ent_m = int(ms[ent_k])
            ent_px = cs[ent_k]
            stop_px = (float(np.min(ls[max(0, loc_k - 9):loc_k + 1])) - 0.15 * a1) if chosen_side > 0 else (float(np.max(hs[max(0, loc_k - 9):loc_k + 1])) + 0.15 * a1)

            # MINUTE-BY-MINUTE OPEN POSITION MANAGEMENT (NO 15-MINUTE TIMER! ZERO HOPE-HOLDING!)
            ex_k = L_d - 1
            ex_reason = "EOD"
            peak_fav = 0.0
            bw_armed = (chosen_side * b5_pos[idxs[ent_k]] >= 0.85)
            green_armed = False
            bad_1m = 0
            bad_ema5 = 0
            bad_5m_mid = 0

            for q in range(ent_k + 1, L_d - 1):
                mq = int(ms[q])
                gq = idxs[q]
                cq, oq = cs[q], os_[q]
                fav = chosen_side * (cq - ent_px)
                if fav > peak_fav:
                    peak_fav = fav
                if chosen_side * b5_pos[gq] >= 0.85:
                    bw_armed = True
                if peak_fav >= 0.50 * a15:
                    green_armed = True

                # Track consecutive closes across MAs
                bad_1m = (bad_1m + 1) if (chosen_side * (cq - ma20_1m[gq]) < 0) else 0
                bad_ema5 = (bad_ema5 + 1) if (chosen_side * (cq - ema25_1m[gq]) < 0) else 0
                bad_5m_mid = (bad_5m_mid + 1) if (chosen_side * (cq - ma100_1m[gq]) < 0) else 0

                if mq >= 954:
                    ex_k = q + 1; ex_reason = "EOD"; break
                # 1) Anti-hope fast invalidation cuts (never hold and hope when red & broken!)
                if chosen_side * (cq - stop_px) < 0:
                    ex_k = q + 1; ex_reason = "STOP_SWING"; break
                if (q - ent_k >= 4) and (fav < 0.0) and (bad_1m >= 2):
                    ex_k = q + 1; ex_reason = "STOP_UNDERWATER_MA"; break
                # 2) Winner / Band-Walk harvesting (lets winners run 20-120m+)
                b60_now = boll_forming(h1_sum19[h1_map[(d, (mq - 541) // 60)]], h1_sq19[h1_map[(d, (mq - 541) // 60)]], cq)
                if bw_armed and (chosen_side * b60_now >= 1.05) and (chosen_side * (cq - oq) <= 0.0):
                    ex_k = q + 1; ex_reason = "TP_HTF_CLIMAX"; break
                if bw_armed and bad_ema5 >= 2:
                    ex_k = q + 1; ex_reason = "TRAIL_BANDWALK_EMA5"; break
                if green_armed and bad_5m_mid >= 2:
                    ex_k = q + 1; ex_reason = "TRAIL_5M_MID"; break

            ex_m = int(ms[ex_k])
            ex_px = cs[ex_k]
            mv_sm_c = float(chosen_side * (ex_px / ent_px - 1.0) * 68000.0)

            # Side-by-side comparison on the EXACT SAME entry: artificial fixed 15m exit & E3 (15m cap)
            j15 = int(np.searchsorted(ms, min(ent_m + 15, 955), side="left"))
            j15 = min(j15, L_d - 1)
            mv_15m_c = float(chosen_side * (cs[j15] / ent_px - 1.0) * 68000.0)

            armed_e3 = (cs[loc_k] - ma20_1m[g_k]) * chosen_side >= 0
            ex_e3_k = j15
            for q in range(ent_k, L_d - 2):
                if int(ms[q]) + 1 > ent_m + 15 or int(ms[q]) >= 954:
                    break
                if (cs[q] - ma20_1m[idxs[q]]) * chosen_side >= 0:
                    armed_e3 = True
                elif armed_e3 and (cs[q + 1] - ma20_1m[idxs[q + 1]]) * chosen_side < 0:
                    ex_e3_k = min(q + 2, L_d - 1); break
            mv_e3_c = float(chosen_side * (cs[ex_e3_k] / ent_px - 1.0) * 68000.0)

            trades.append(dict(
                date=d, sig_m=tm, ent_m=ent_m, ex_m=ex_m, hold_m=(ex_m - ent_m),
                side=chosen_side, pb=chosen_pb, reason=ex_reason,
                mv_sm_c=mv_sm_c, mv_15m_c=mv_15m_c, mv_e3_c=mv_e3_c
            ))
            trades_today += 1
            if mv_sm_c < -5.0 and ex_reason.startswith("STOP"):
                consec_stops += 1
                nxt_allowed_k = ex_k + 2   # allow fast re-entry if setup re-confirms cleanly (unless 2 stops!)
            else:
                consec_stops = 0
                nxt_allowed_k = ex_k + 10  # 10m breather after winner/trail exit

        if (di_cnt + 1) % 400 == 0 or di_cnt + 1 == len(target_days):
            print(f"  {di_cnt+1}/{len(target_days)} days ({len(trades)} trades, {time.time()-t0:.1f}s)", flush=True)

    tdf = pd.DataFrame(trades)
    sig_df = pd.DataFrame(bar_signals, columns=["date", "t", "side", "pb"])
    sig_df.to_parquet(os.path.join(OUT_DIR, "ag_a9_bar_signals_pre_may2026.parquet"), index=False)
    return tdf, day_closes_dict


def eval_block(sub: pd.DataFrame, n_days_block: int, day_closes_dict: dict, name: str):
    if not len(sub):
        return {"name": name, "n": 0}
    dt = sub["date"].to_numpy()
    sm = sub["mv_sm_c"].to_numpy()
    m15 = sub["mv_15m_c"].to_numpy()
    e3 = sub["mv_e3_c"].to_numpy()

    # Random-minute control (500 draws on exact same days, sides, and hold_m durations!)
    rng = np.random.default_rng(20261202)
    rand_means = np.empty(500, dtype=float)
    tr_tuples = list(zip(sub["date"], sub["side"], sub["hold_m"]))
    for b in range(500):
        tot = 0.0
        for d, sgn, hm in tr_tuples:
            ms, cs = day_closes_dict[d]
            max_start = max(1, len(ms) - 10)
            i0 = int(rng.integers(5, max_start))
            m_end = min(int(ms[i0]) + max(int(hm), 1), 955)
            i1 = min(int(np.searchsorted(ms, m_end, side="left")), len(ms) - 1)
            tot += float(sgn * (cs[i1] / cs[i0] - 1.0) * 68000.0)
        rand_means[b] = tot / len(tr_tuples)
    beat_rand = float(np.mean(sm.mean() > rand_means) * 100.0)

    day_sums = pd.Series(sm).groupby(dt).sum().sort_values(ascending=False)
    best5 = set(day_sums.head(5).index)
    wo5 = float(sm[~np.isin(dt, list(best5))].mean()) if len(day_sums) > 5 else float("nan")

    by_pb = {pb: {"n": int(len(g)), "sm_c": round(float(g["mv_sm_c"].mean()), 2), "m15_c": round(float(g["mv_15m_c"].mean()), 2)}
             for pb, g in sub.groupby("pb")}
    by_reason = {rs: {"n": int(len(g)), "sm_c": round(float(g["mv_sm_c"].mean()), 2), "med_hold_m": round(float(g["hold_m"].median()), 1)}
                 for rs, g in sub.groupby("reason")}

    return {
        "name": name,
        "market_days": n_days_block,
        "n": int(len(sub)),
        "trades_per_day": round(len(sub) / max(n_days_block, 1), 2),
        "win_sm_pct": round(float((sm > 0).mean() * 100.0), 1),
        "med_hold_m": round(float(sub["hold_m"].median()), 1),
        "mean_hold_m": round(float(sub["hold_m"].mean()), 1),
        "sm_c": round(float(sm.mean()), 2),
        "sm_t": round(cl_t(sm, dt), 2),
        "sm_wo5_c": round(wo5, 2),
        "rand_mean_c": round(float(rand_means.mean()), 2),
        "beat_rand_pct": round(beat_rand, 1),
        "fixed_15m_c": round(float(m15.mean()), 2),
        "fixed_15m_t": round(cl_t(m15, dt), 2),
        "e3_15m_c": round(float(e3.mean()), 2),
        "e3_15m_t": round(cl_t(e3, dt), 2),
        "sm_minus_15m_c": round(float((sm - m15).mean()), 2),
        "calls": {"n": int((sub["side"] > 0).sum()), "sm_c": round(float(sm[sub["side"] > 0].mean()), 2) if (sub["side"] > 0).any() else 0.0},
        "puts": {"n": int((sub["side"] < 0).sum()), "sm_c": round(float(sm[sub["side"] < 0].mean()), 2) if (sub["side"] < 0).any() else 0.0},
        "by_playbook": by_pb,
        "by_exit_reason": by_reason,
    }


def price_options_block_c(sub_c: pd.DataFrame, folder: str, label: str):
    rets_net, rets_15_net, dt_out, sd_out = [], [], [], []
    drops = {"no_day_file": 0, "no_atm_entry": 0, "exit_missing_set0": 0}
    by_day_tr = {d: g for d, g in sub_c.groupby("date", sort=True)}

    for d, g_tr in by_day_tr.items():
        p = os.path.join(folder, f"{d}.parquet")
        if not os.path.exists(p):
            drops["no_day_file"] += len(g_tr)
            continue
        qdf = pd.read_parquet(p, columns=["minute", "right", "K", "bid", "ask"])
        for r in g_tr.itertuples():
            ent_m = int(r.ent_m)
            ex_m = int(r.ex_m)
            want_r = "C" if r.side > 0 else "P"

            chosen_K, ask_in = None, None
            for dm in (0, 1, 2):
                gm = qdf[qdf["minute"] == ent_m + dm]
                if not len(gm):
                    continue
                gc = gm[gm["right"] == "C"].drop_duplicates("K").set_index("K")
                gp = gm[gm["right"] == "P"].drop_duplicates("K").set_index("K")
                common = gc.index.intersection(gp.index)
                best_diff = 1e18
                for k in common:
                    ca, pa = float(gc.loc[k, "ask"]), float(gp.loc[k, "ask"])
                    cb, pb_v = float(gc.loc[k, "bid"]), float(gp.loc[k, "bid"])
                    cb0 = 0.0 if not np.isfinite(cb) else max(cb, 0.0)
                    pb0 = 0.0 if not np.isfinite(pb_v) else max(pb_v, 0.0)
                    if not (np.isfinite(ca) and ca > 0 and np.isfinite(pa) and pa > 0 and ca >= cb0 and pa >= pb0):
                        continue
                    diff = abs(0.5 * (cb0 + ca) - 0.5 * (pb0 + pa))
                    t_ask = ca if want_r == "C" else pa
                    if diff < best_diff and t_ask >= 0.05:
                        best_diff = diff; chosen_K = float(k); ask_in = t_ask
                if chosen_K is not None:
                    break

            if chosen_K is None or ask_in is None:
                drops["no_atm_entry"] += 1
                continue

            gk = qdf[(qdf["right"] == want_r) & (np.abs(qdf["K"] - chosen_K) < 1e-3)]
            def get_bid(target_m, count_drop=False):
                for dm in (0, 1, 2):
                    rx = gk[gk["minute"] == min(target_m, 955) + dm]
                    if len(rx):
                        b_raw = float(rx["bid"].iloc[0])
                        return 0.0 if (not np.isfinite(b_raw) or b_raw <= 0.0) else b_raw
                if count_drop:
                    drops["exit_missing_set0"] += 1
                return 0.0

            bid_sm = get_bid(ex_m, count_drop=True)
            bid_15 = get_bid(min(ent_m + 15, 955), count_drop=False)
            rets_net.append(((bid_sm - ask_in - COMM_SPY / 100.0) / ask_in) * 100.0)
            rets_15_net.append(((bid_15 - ask_in - COMM_SPY / 100.0) / ask_in) * 100.0)
            dt_out.append(d)
            sd_out.append(int(r.side))

    arr = np.array(rets_net, float)
    arr15 = np.array(rets_15_net, float)
    if not len(arr):
        return {"label": label, "n": 0, "drops": drops}
    dt_a = np.array(dt_out)
    day_sums = pd.Series(arr).groupby(dt_a).sum().sort_values(ascending=False)
    best3 = set(day_sums.head(3).index)
    wo3 = float(arr[~np.isin(dt_a, list(best3))].mean()) if len(day_sums) > 3 else float("nan")
    return {
        "label": label,
        "n": int(len(arr)),
        "days": int(len(day_sums)),
        "win_pct": round(float((arr > 0).mean() * 100.0), 1),
        "sm_net_pct": round(float(arr.mean()), 2),
        "sm_med_net_pct": round(float(np.median(arr)), 2),
        "sm_t": round(cl_t(arr, dt_a), 2),
        "sm_wo3_net_pct": round(wo3, 2),
        "fixed15_net_pct": round(float(arr15.mean()), 2),
        "fixed15_t": round(cl_t(arr15, dt_a), 2),
        "drops": drops,
    }


def main():
    tdf, day_closes_dict = run_simulation()
    all_days = sorted(day_closes_dict.keys())
    days_A = [d for d in all_days if "2018-12-03" <= d <= "2024-07-31"]
    days_B = [d for d in all_days if "2024-08-01" <= d <= "2025-10-31"]
    days_C = [d for d in all_days if "2025-11-01" <= d <= "2026-04-30"]

    res_A = eval_block(tdf[tdf["date"].isin(set(days_A))], len(days_A), day_closes_dict, "Block_A_2018_Jul2024")
    res_B = eval_block(tdf[tdf["date"].isin(set(days_B))], len(days_B), day_closes_dict, "Block_B_Aug2024_Oct2025")
    res_C = eval_block(tdf[tdf["date"].isin(set(days_C))], len(days_C), day_closes_dict, "Block_C_Nov2025_Apr2026")

    sub_C = tdf[tdf["date"].isin(set(days_C))].copy()
    opt_1dte = price_options_block_c(sub_C, D1_DIR, "SPY_1DTE_ATM_Primary")
    opt_0dte = price_options_block_c(sub_C, D0_DIR, "SPY_0DTE_ATM_Comparison")

    pass_A = (res_A.get("sm_c", -99) >= 12.0 and res_A.get("sm_t", -99) >= 2.5 and res_A.get("sm_wo5_c", -99) > 0 and res_A.get("beat_rand_pct", 0) >= 95.0)
    pass_B = (res_B.get("sm_c", -99) >= 5.7)
    pass_C = (opt_1dte.get("sm_net_pct", -99) > 0.0 and opt_1dte.get("sm_t", -99) >= 2.0 and opt_1dte.get("sm_wo3_net_pct", -99) > 0.0)

    out = {
        "block_A_spy": res_A,
        "block_B_spy": res_B,
        "block_C_spy": res_C,
        "block_C_opt_1dte_primary": opt_1dte,
        "block_C_opt_0dte_comparison": opt_0dte,
        "may_oct_2026_sealed": True,
        "bars": {"pass_A": pass_A, "pass_B": pass_B, "pass_C": pass_C, "earns_sealed_read": bool(pass_A and pass_B and pass_C)},
    }
    out_p = os.path.join(OUT_DIR, "ag_a9_results_v1.json")
    with open(out_p, "w") as f:
        json.dump(out, f, indent=2)

    print("\n=== CYCLE A9 (`Combined-Bot v1`) SUMMARY (May-Oct 2026 KEPT SEALED) ===")
    for r in (res_A, res_B, res_C):
        print(f"  {r['name']}: n={r.get('n',0)} ({r.get('trades_per_day',0)}/d, med_hold={r.get('med_hold_m',0)}m) | "
              f"StateMachine={r.get('sm_c',0):+.2f}c (t={r.get('sm_t',0):+.2f}, w/o5={r.get('sm_wo5_c',0):+.2f}c, rand%={r.get('beat_rand_pct',0):.1f}%) | "
              f"Fixed15m={r.get('fixed_15m_c',0):+.2f}c (t={r.get('fixed_15m_t',0):+.2f}) | E3={r.get('e3_15m_c',0):+.2f}c")
        print(f"    Playbooks={r.get('by_playbook')} | Exits={r.get('by_exit_reason')}")
    print(f"  Block C Real Quotes 1DTE (Primary): {opt_1dte}")
    print(f"  Block C Real Quotes 0DTE (Compare): {opt_0dte}")
    print(f"  PASS BARS: {out['bars']}", flush=True)


if __name__ == "__main__":
    main()
