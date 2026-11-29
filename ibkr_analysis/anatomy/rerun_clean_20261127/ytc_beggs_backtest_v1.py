"""Lance Beggs YTC Price Action Trader Backtester — Case A (Intraday 30m/3m/1m) & Case B (Swing Weekly/Daily).

Strictly implements:
  D:\\0dte\\ibkr_analysis\\anatomy\\ag_intraday\\PREREG_2026-11-27_ytc-beggs_v1.md
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
HF_SPY = pathlib.Path(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet")
SPY_DAILY = pathlib.Path(r"D:\0dte\market_data\moomoo\daily\SPY_qfq.parquet")
HALF_SPREAD = 0.01  # $0.01/share each side ($0.02 round trip)


def build_causal_pivots(highs: np.ndarray, lows: np.ndarray, confirm_keys: np.ndarray):
    """Return lists of (confirm_key, price) for fractal k=2 swing highs & swing lows (strictly causal!)."""
    n = len(highs)
    sh = []
    sl = []
    for p in range(2, n - 2):
        # Confirmed ONLY when bar p+2 completes (confirm_keys[p+2])
        if highs[p] > highs[p - 1] and highs[p] > highs[p - 2] and highs[p] >= highs[p + 1] and highs[p] >= highs[p + 2]:
            sh.append((confirm_keys[p + 2], float(highs[p])))
        if lows[p] < lows[p - 1] and lows[p] < lows[p - 2] and lows[p] <= lows[p + 1] and lows[p] <= lows[p + 2]:
            sl.append((confirm_keys[p + 2], float(lows[p])))
    return sh, sl


def sim_two_part(o_arr, h_arr, l_arr, c_arr, start_idx: int, end_idx_excl: int, direction: int, entry_px: float, stop_dist: float, t1_dist: float, t2_dist: float):
    """Exact two-part YTC management (50% T1, 50% T2 with breakeven stop after T1 hit; conservative stop-first)."""
    stop_px = entry_px - direction * stop_dist
    t1_px = entry_px + direction * t1_dist
    t2_px = entry_px + direction * t2_dist

    p1_done = False
    p1_r = 0.0
    p2_stop = stop_px
    exit_idx = min(end_idx_excl - 1, len(o_arr) - 1)

    for j in range(start_idx, min(end_idx_excl, len(o_arr))):
        if direction == 1:
            hit_stop = l_arr[j] <= p2_stop
            hit_t1 = (not p1_done) and (h_arr[j] >= t1_px)
            hit_t2 = h_arr[j] >= t2_px
        else:
            hit_stop = h_arr[j] >= p2_stop
            hit_t1 = (not p1_done) and (l_arr[j] <= t1_px)
            hit_t2 = l_arr[j] <= t2_px

        # Conservative: if stop hits in same bar as T1/T2 before T1 was already banked, STOP wins for both legs
        if (not p1_done) and hit_stop:
            ex = p2_stop - direction * HALF_SPREAD
            r_both = (direction * (ex - entry_px)) / stop_dist
            return r_both, "STOP_BOTH", j

        if hit_t1:
            ex1 = t1_px - direction * HALF_SPREAD
            p1_r = (direction * (ex1 - entry_px)) / stop_dist
            p1_done = True
            p2_stop = entry_px  # Move Part 2 stop to breakeven!
            # Check if T2 also hit cleanly in same bar (only if bar didn't also hit BE stop after? conservatively wait for next bar for T2)
            continue

        if p1_done:
            if hit_stop:  # Breakeven stop on Part 2
                ex2 = p2_stop - direction * HALF_SPREAD
                p2_r = (direction * (ex2 - entry_px)) / stop_dist
                return 0.5 * (p1_r + p2_r), "T1_PLUS_BE", j
            if hit_t2:
                ex2 = t2_px - direction * HALF_SPREAD
                p2_r = (direction * (ex2 - entry_px)) / stop_dist
                return 0.5 * (p1_r + p2_r), "T1_PLUS_T2", j

    # Time exit at end_idx_excl - 1 close
    ex_last = c_arr[exit_idx] - direction * HALF_SPREAD
    r_last = (direction * (ex_last - entry_px)) / stop_dist
    if p1_done:
        return 0.5 * (p1_r + r_last), "T1_PLUS_TIME", exit_idx
    return r_last, "TIME_BOTH", exit_idx


def detect_ytc_setups_on_bar(i: int, O, H, L, C, R, EMA, ATR, htf_highs: list[float], htf_lows: list[float], ttf_highs: list[float], ttf_lows: list[float]):
    """Evaluate all 5 YTC setups (TST, BOF, BPB, PB, CPB) at completed TTF bar i. Returns list of (setup, dir, stop_ref)."""
    atr = ATR[i]
    if not (np.isfinite(atr) and atr > 0.01 and R[i] > 0):
        return []
    zone = 0.35 * atr

    above6 = int(np.sum(C[i - 5 : i + 1] > EMA[i - 5 : i + 1]))
    below6 = int(np.sum(C[i - 5 : i + 1] < EMA[i - 5 : i + 1]))
    trend = 1 if (EMA[i] > EMA[i - 6] and above6 >= 4) else (-1 if (EMA[i] < EMA[i - 6] and below6 >= 4) else 0)

    fired = []
    all_htf = htf_highs + htf_lows

    # --- 1. TST (Test of HTF S&R expected to hold) ---
    # Long at HTF support
    if C[i] >= O[i] and (C[i] - L[i]) >= 0.45 * R[i]:
        for lv in all_htf:
            if (L[i] - 0.5 * zone) <= lv <= (L[i] + zone) and C[i] > lv:
                fired.append(("TST", 1, float(np.min(L[i - 1 : i + 1])) - 0.15 * atr))
                break
    # Short at HTF resistance
    if C[i] <= O[i] and (H[i] - C[i]) >= 0.45 * R[i]:
        for lv in all_htf:
            if (H[i] - zone) <= lv <= (H[i] + 0.5 * zone) and C[i] < lv:
                fired.append(("TST", -1, float(np.max(H[i - 1 : i + 1])) + 0.15 * atr))
                break

    # --- 2. BOF (Breakout Failure at HTF S&R) ---
    min_l4 = float(np.min(L[i - 4 : i]))
    max_h4 = float(np.max(H[i - 4 : i]))
    if C[i] > O[i]:
        for lv in all_htf:
            if min_l4 < lv - 0.35 * atr and C[i] > lv and float(np.min(L[i - 4 : i + 1])) >= lv - 2.2 * atr:
                # Confirm price was above lv recently before the failed break (within i-10..i-2)
                if float(np.max(C[max(0, i - 10) : i])) > lv:
                    fired.append(("BOF", 1, float(np.min(L[i - 4 : i + 1])) - 0.15 * atr))
                    break
    if C[i] < O[i]:
        for lv in all_htf:
            if max_h4 > lv + 0.35 * atr and C[i] < lv and float(np.max(H[i - 4 : i + 1])) <= lv + 2.2 * atr:
                if float(np.min(C[max(0, i - 10) : i])) < lv:
                    fired.append(("BOF", -1, float(np.max(H[i - 4 : i + 1])) + 0.15 * atr))
                    break

    # --- 3. BPB (Breakout Pullback — failed BOF) ---
    if C[i] >= O[i]:
        pb_lo = float(np.min(L[i - 1 : i + 1]))
        for lv in all_htf:
            if float(np.max(C[i - 8 : i - 1])) > lv + 0.50 * atr and (lv - 0.35 * atr) <= pb_lo <= (lv + 0.35 * atr) and C[i] > lv:
                fired.append(("BPB", 1, float(np.min(L[i - 2 : i + 1])) - 0.15 * atr))
                break
    if C[i] <= O[i]:
        pb_hi = float(np.max(H[i - 1 : i + 1]))
        for lv in all_htf:
            if float(np.min(C[i - 8 : i - 1])) < lv - 0.50 * atr and (lv - 0.35 * atr) <= pb_hi <= (lv + 0.35 * atr) and C[i] < lv:
                fired.append(("BPB", -1, float(np.max(H[i - 2 : i + 1])) + 0.15 * atr))
                break

    # --- 4. PB (Simple Single-Leg Pullback in Trend) ---
    if trend == 1 and C[i] > O[i] and (C[i] - L[i]) >= 0.55 * R[i]:
        # Local high 2..6 bars ago
        sh_rel = int(np.argmax(H[i - 6 : i - 1]))
        if H[i - 6 + sh_rel] > H[i]:
            near_ema = float(np.min(L[i - 1 : i + 1])) <= EMA[i] + 0.35 * atr and C[i] >= EMA[i] - 0.35 * atr
            near_sw = any(abs(float(np.min(L[i - 1 : i + 1])) - lv) <= 0.45 * atr for lv in (ttf_highs + ttf_lows))
            if near_ema or near_sw:
                fired.append(("PB", 1, float(np.min(L[i - 2 : i + 1])) - 0.15 * atr))
    if trend == -1 and C[i] < O[i] and (H[i] - C[i]) >= 0.55 * R[i]:
        sl_rel = int(np.argmin(L[i - 6 : i - 1]))
        if L[i - 6 + sl_rel] < L[i]:
            near_ema = float(np.max(H[i - 1 : i + 1])) >= EMA[i] - 0.35 * atr and C[i] <= EMA[i] + 0.35 * atr
            near_sw = any(abs(float(np.max(H[i - 1 : i + 1])) - lv) <= 0.45 * atr for lv in (ttf_highs + ttf_lows))
            if near_ema or near_sw:
                fired.append(("PB", -1, float(np.max(H[i - 2 : i + 1])) + 0.15 * atr))

    # --- 5. CPB (Complex 3-Swing Pullback — trapped reversal traders) ---
    if trend == 1 and C[i] > O[i] and i >= 15:
        # Swing-1 low L_A in [i-14 .. i-5], bounce H_B after L_A, swing-3 low L_C < L_A in [i-3 .. i], close > L_A
        idx_a = (i - 14) + int(np.argmin(L[i - 14 : i - 4]))
        L_A = float(L[idx_a])
        H_B = float(np.max(H[idx_a + 1 : i - 1])) if idx_a + 1 < i - 1 else -1.0
        L_C = float(np.min(L[i - 3 : i + 1]))
        if H_B > L_A + 0.50 * atr and L_C < L_A - 0.05 * atr and C[i] > L_A:
            fired.append(("CPB", 1, L_C - 0.15 * atr))
    if trend == -1 and C[i] < O[i] and i >= 15:
        idx_a = (i - 14) + int(np.argmax(H[i - 14 : i - 4]))
        H_A = float(H[idx_a])
        L_B = float(np.min(L[idx_a + 1 : i - 1])) if idx_a + 1 < i - 1 else 1e18
        H_C = float(np.max(H[i - 3 : i + 1]))
        if L_B < H_A - 0.50 * atr and H_C > H_A + 0.05 * atr and C[i] < H_A:
            fired.append(("CPB", -1, H_C + 0.15 * atr))

    return fired


def compute_structural_targets(direction: int, entry_px: float, stop_dist: float, atr: float, htf_levels: list[float], ttf_levels: list[float]):
    """Compute Beggs structural T1 (nearest opposing TTF/HTF S&R) and T2 (next HTF S&R beyond T1)."""
    buf = 0.15 * atr
    if direction == 1:
        cands_t1 = sorted(lv - buf for lv in (ttf_levels + htf_levels) if (lv - buf) > entry_px + 0.25 * stop_dist)
        if not cands_t1:
            return None, None
        t1_px = cands_t1[0]
        t1_dist = t1_px - entry_px
        if t1_dist < 1.0 * stop_dist:
            return None, None
        cands_t2 = sorted(lv - buf for lv in htf_levels if (lv - buf) > t1_px + 0.35 * stop_dist and (lv - buf) <= entry_px + 4.0 * stop_dist)
        t2_dist = (cands_t2[0] - entry_px) if cands_t2 else max(2.5 * stop_dist, t1_dist + 0.8 * stop_dist)
        return t1_dist, t2_dist
    else:
        cands_t1 = sorted((lv + buf for lv in (ttf_levels + htf_levels) if (lv + buf) < entry_px - 0.25 * stop_dist), reverse=True)
        if not cands_t1:
            return None, None
        t1_px = cands_t1[0]
        t1_dist = entry_px - t1_px
        if t1_dist < 1.0 * stop_dist:
            return None, None
        cands_t2 = sorted((lv + buf for lv in htf_levels if (lv + buf) < t1_px - 0.35 * stop_dist and (lv + buf) >= entry_px - 4.0 * stop_dist), reverse=True)
        t2_dist = (entry_px - cands_t2[0]) if cands_t2 else max(2.5 * stop_dist, t1_dist + 0.8 * stop_dist)
        return t1_dist, t2_dist


def run_case_a_intraday():
    t0 = time.time()
    print("[Case A: Intraday 30m/3m/1m] Loading hf_spy_stock_1m_clean.parquet...", flush=True)
    df = pd.read_parquet(HF_SPY, columns=["ts", "open", "high", "low", "close"])
    ts_ny = pd.to_datetime(df["ts"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    df["date"] = ts_ny.dt.strftime("%Y-%m-%d")
    df["m"] = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    df = df[(df["date"] >= "2016-01-01") & (df["date"] <= "2025-12-31") & (df["m"] >= 570) & (df["m"] <= 959)].copy()
    df = df.sort_values(["date", "m"]).drop_duplicates(["date", "m"], keep="last").reset_index(drop=True)

    # Per-day 1m cache + prior-day High/Low
    day_1m = {}
    day_hl = {}
    dates_sorted = []
    for d, g in df.groupby("date", sort=True):
        dates_sorted.append(d)
        o1, h1, l1, c1 = g["open"].to_numpy(), g["high"].to_numpy(), g["low"].to_numpy(), g["close"].to_numpy()
        day_1m[d] = (g["m"].to_numpy(dtype=np.int32), o1, h1, l1, c1)
        day_hl[d] = (float(np.max(h1)), float(np.min(l1)))
    prev_day_hl = {dates_sorted[k]: day_hl[dates_sorted[k - 1]] for k in range(1, len(dates_sorted))}

    # HTF = 30-minute completed bars
    df["b30"] = (df["m"] - 570) // 30
    b30 = df.groupby(["date", "b30"], sort=True, as_index=False).agg(
        high=("high", "max"), low=("low", "min"), n_1m=("m", "count")
    )
    b30 = b30[b30["n_1m"] >= 25].sort_values(["date", "b30"]).reset_index(drop=True)
    b30["end_key"] = b30["date"] + "_" + (570 + (b30["b30"] + 1) * 30).astype(str).str.zfill(4)
    htf_sh, htf_sl = build_causal_pivots(b30["high"].to_numpy(), b30["low"].to_numpy(), b30["end_key"].to_numpy())

    # TTF = 3-minute completed bars
    df["b3"] = (df["m"] - 570) // 3
    b3 = df.groupby(["date", "b3"], sort=True, as_index=False).agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), n_1m=("m", "count")
    )
    b3 = b3[b3["n_1m"] == 3].sort_values(["date", "b3"]).reset_index(drop=True)
    b3["end_m"] = 570 + (b3["b3"] + 1) * 3
    b3["end_key"] = b3["date"] + "_" + b3["end_m"].astype(str).str.zfill(4)

    c = b3["close"]
    h = b3["high"]
    l = b3["low"]
    pc = c.shift(1)
    tr = pd.concat([(h - l), (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    b3["ema20"] = c.ewm(span=20, adjust=False).mean()
    b3["atr14"] = tr.ewm(alpha=1.0 / 14.0, adjust=False).mean()

    print(f"[Case A] Built {len(b30):,} 30m bars and {len(b3):,} 3m bars across {len(dates_sorted)} days in {time.time()-t0:.1f}s. Scanning setups...", flush=True)

    # Walk chronologically maintaining causal HTF & TTF pivot pointers
    O, H, L, C = b3["open"].to_numpy(), b3["high"].to_numpy(), b3["low"].to_numpy(), b3["close"].to_numpy()
    R = H - L
    EMA, ATR = b3["ema20"].to_numpy(), b3["atr14"].to_numpy()
    DATES, END_M, B3_IDX, END_KEY = b3["date"].to_numpy(), b3["end_m"].to_numpy(), b3["b3"].to_numpy(), b3["end_key"].to_numpy()

    p_htf_h = p_htf_l = 0
    act_htf_h = []
    act_htf_l = []
    act_ttf_h = []
    act_ttf_l = []
    # Precompute causal TTF pivots indexed by confirm bar i
    ttf_sh_by_i = {}
    ttf_sl_by_i = {}
    for p in range(2, len(b3) - 2):
        if DATES[p + 2] == DATES[p]:
            if H[p] > H[p - 1] and H[p] > H[p - 2] and H[p] >= H[p + 1] and H[p] >= H[p + 2]:
                ttf_sh_by_i[p + 2] = float(H[p])
            if L[p] < L[p - 1] and L[p] < L[p - 2] and L[p] <= L[p + 1] and L[p] <= L[p + 2]:
                ttf_sl_by_i[p + 2] = float(L[p])

    busy_until = {}  # (setup, date) -> exit_m
    trades = []
    cur_date = ""
    m_to_idx = {}
    end_1m_idx = 0

    for i in range(20, len(b3) - 1):
        d = DATES[i]
        ek = END_KEY[i]
        while p_htf_h < len(htf_sh) and htf_sh[p_htf_h][0] <= ek:
            act_htf_h.append(htf_sh[p_htf_h][1])
            if len(act_htf_h) > 12:
                act_htf_h.pop(0)
            p_htf_h += 1
        while p_htf_l < len(htf_sl) and htf_sl[p_htf_l][0] <= ek:
            act_htf_l.append(htf_sl[p_htf_l][1])
            if len(act_htf_l) > 12:
                act_htf_l.pop(0)
            p_htf_l += 1

        if i in ttf_sh_by_i:
            act_ttf_h.append(ttf_sh_by_i[i])
            if len(act_ttf_h) > 8:
                act_ttf_h.pop(0)
        if i in ttf_sl_by_i:
            act_ttf_l.append(ttf_sl_by_i[i])
            if len(act_ttf_l) > 8:
                act_ttf_l.pop(0)

        if d != cur_date:
            cur_date = d
            m_arr, o1, h1, l1, c1 = day_1m[d]
            m_to_idx = {int(m_arr[k]): k for k in range(len(m_arr))}
            eod_hits = np.flatnonzero(m_arr >= 955)
            end_1m_idx = int(eod_hits[0]) + 1 if len(eod_hits) else len(m_arr)

        if DATES[i + 1] != d or B3_IDX[i + 1] != B3_IDX[i] + 1:
            continue
        em = int(END_M[i])
        if em < 585 or em > 924:  # 09:45 .. 15:24 NY
            continue
        if DATES[i - 14] != d:  # require same-day lookback for intraday setups
            continue

        htf_h_now = list(act_htf_h)
        htf_l_now = list(act_htf_l)
        if d in prev_day_hl:
            htf_h_now.append(prev_day_hl[d][0])
            htf_l_now.append(prev_day_hl[d][1])

        fired = detect_ytc_setups_on_bar(i, O, H, L, C, R, EMA, ATR, htf_h_now, htf_l_now, act_ttf_h, act_ttf_l)
        if not fired or em not in m_to_idx:
            continue

        k1 = m_to_idx[em]  # exact open of next 1-minute bar after 3m bar i closes!
        m_arr, o1, h1, l1, c1 = day_1m[d]
        atr = float(ATR[i])
        htf_all = htf_h_now + htf_l_now
        ttf_all = act_ttf_h + act_ttf_l

        for sname, dr, stop_ref in fired:
            if em <= busy_until.get((sname, d), -1):
                continue
            entry_px = float(o1[k1]) + dr * HALF_SPREAD
            stop_dist = (entry_px - stop_ref) if dr == 1 else (stop_ref - entry_px)
            if stop_dist < 0.40 * atr or stop_dist > 2.50 * atr:
                continue
            t1_dist, t2_dist = compute_structural_targets(dr, entry_px, stop_dist, atr, htf_all, ttf_all)
            if t1_dist is None:
                continue
            net_r, reason, ex_k = sim_two_part(o1, h1, l1, c1, k1, end_1m_idx, dr, entry_px, stop_dist, t1_dist, t2_dist)
            ex_m = int(m_arr[ex_k])
            busy_until[(sname, d)] = ex_m
            trades.append({
                "date": d, "year": d[:4], "setup": sname, "dir": dr,
                "entry_m": em, "exit_m": ex_m, "stop_dist": round(stop_dist, 4),
                "t1_dist": round(t1_dist, 4), "t2_dist": round(t2_dist, 4),
                "net_r": round(net_r, 4), "reason": reason,
            })

    tdf = pd.DataFrame(trades)
    print(f"[Case A] Executed {len(tdf):,} intraday 3m trades in {time.time()-t0:.1f}s", flush=True)
    return tdf, day_1m


def run_case_b_swing():
    t0 = time.time()
    print("[Case B: Swing Weekly/Daily] Loading SPY_qfq.parquet...", flush=True)
    df = pd.read_parquet(SPY_DAILY, columns=["time_key", "open", "high", "low", "close"])
    df["date"] = pd.to_datetime(df["time_key"]).dt.strftime("%Y-%m-%d")
    df = df.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    dt_idx = pd.to_datetime(df["date"])
    iso = dt_idx.dt.isocalendar()
    df["yw"] = iso["year"].astype(str) + "-" + iso["week"].astype(str).str.zfill(2)

    # Completed weekly bars: confirmed strictly AFTER week_end_date!
    wk = df.groupby("yw", sort=True, as_index=False).agg(
        high=("high", "max"), low=("low", "min"), end_date=("date", "max")
    ).sort_values("end_date").reset_index(drop=True)
    htf_sh, htf_sl = build_causal_pivots(wk["high"].to_numpy(), wk["low"].to_numpy(), wk["end_date"].to_numpy())

    c = df["close"]
    h = df["high"]
    l = df["low"]
    pc = c.shift(1)
    tr = pd.concat([(h - l), (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    df["ema20"] = c.ewm(span=20, adjust=False).mean()
    df["atr14"] = tr.ewm(alpha=1.0 / 14.0, adjust=False).mean()

    O, H, L, C = df["open"].to_numpy(), df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
    R = H - L
    EMA, ATR, DATES = df["ema20"].to_numpy(), df["atr14"].to_numpy(), df["date"].to_numpy()

    ttf_sh_by_i = {}
    ttf_sl_by_i = {}
    for p in range(2, len(df) - 2):
        if H[p] > H[p - 1] and H[p] > H[p - 2] and H[p] >= H[p + 1] and H[p] >= H[p + 2]:
            ttf_sh_by_i[p + 2] = float(H[p])
        if L[p] < L[p - 1] and L[p] < L[p - 2] and L[p] <= L[p + 1] and L[p] <= L[p + 2]:
            ttf_sl_by_i[p + 2] = float(L[p])

    p_htf_h = p_htf_l = 0
    act_htf_h, act_htf_l, act_ttf_h, act_ttf_l = [], [], [], []
    busy_until = {}
    trades = []

    for i in range(40, len(df) - 2):
        d = DATES[i]
        # Strictly prior completed weeks ONLY (confirm end_date < d or <= d? Friday close is end_date; on Friday close end_date == d is completed!)
        while p_htf_h < len(htf_sh) and htf_sh[p_htf_h][0] <= d:
            act_htf_h.append(htf_sh[p_htf_h][1])
            if len(act_htf_h) > 12:
                act_htf_h.pop(0)
            p_htf_h += 1
        while p_htf_l < len(htf_sl) and htf_sl[p_htf_l][0] <= d:
            act_htf_l.append(htf_sl[p_htf_l][1])
            if len(act_htf_l) > 12:
                act_htf_l.pop(0)
            p_htf_l += 1

        if i in ttf_sh_by_i:
            act_ttf_h.append(ttf_sh_by_i[i])
            if len(act_ttf_h) > 8:
                act_ttf_h.pop(0)
        if i in ttf_sl_by_i:
            act_ttf_l.append(ttf_sl_by_i[i])
            if len(act_ttf_l) > 8:
                act_ttf_l.pop(0)

        fired = detect_ytc_setups_on_bar(i, O, H, L, C, R, EMA, ATR, act_htf_h, act_htf_l, act_ttf_h, act_ttf_l)
        if not fired:
            continue

        atr = float(ATR[i])
        htf_all = act_htf_h + act_htf_l
        ttf_all = act_ttf_h + act_ttf_l
        en_idx = i + 1  # Next trading day open

        for sname, dr, stop_ref in fired:
            if en_idx <= busy_until.get(sname, -1):
                continue
            entry_px = float(O[en_idx]) + dr * HALF_SPREAD
            stop_dist = (entry_px - stop_ref) if dr == 1 else (stop_ref - entry_px)
            if stop_dist < 0.40 * atr or stop_dist > 2.50 * atr:
                continue
            t1_dist, t2_dist = compute_structural_targets(dr, entry_px, stop_dist, atr, htf_all, ttf_all)
            if t1_dist is None:
                continue
            net_r, reason, ex_idx = sim_two_part(O, H, L, C, en_idx, min(en_idx + 20, len(df)), dr, entry_px, stop_dist, t1_dist, t2_dist)
            busy_until[sname] = ex_idx
            trades.append({
                "date": str(DATES[en_idx]), "year": str(DATES[en_idx])[:4], "setup": sname, "dir": dr,
                "entry_idx": en_idx, "exit_idx": ex_idx, "stop_dist": round(stop_dist, 4),
                "t1_dist": round(t1_dist, 4), "t2_dist": round(t2_dist, 4),
                "net_r": round(net_r, 4), "reason": reason,
            })

    tdf = pd.DataFrame(trades)
    print(f"[Case B] Executed {len(tdf):,} swing Weekly/Daily trades in {time.time()-t0:.1f}s", flush=True)
    return tdf, (O, H, L, C)


def add_pooled(tdf: pd.DataFrame, is_intraday: bool) -> pd.DataFrame:
    if tdf.empty:
        return tdf
    sort_cols = ["date", "entry_m"] if is_intraday else ["entry_idx"]
    sub = tdf.sort_values(sort_cols).to_dict("records")
    pooled = []
    if is_intraday:
        busy = {}
        for r in sub:
            if r["entry_m"] <= busy.get(r["date"], -1):
                continue
            busy[r["date"]] = r["exit_m"]
            rr = dict(r)
            rr["setup"] = "ALL_YTC"
            pooled.append(rr)
    else:
        busy_idx = -1
        for r in sub:
            if r["entry_idx"] <= busy_idx:
                continue
            busy_idx = r["exit_idx"]
            rr = dict(r)
            rr["setup"] = "ALL_YTC"
            pooled.append(rr)
    return pd.concat([tdf, pd.DataFrame(pooled)], ignore_index=True)


def day_block_boot(tdf: pd.DataFrame, n_boot: int = 1000, seed: int = 42, alpha_bonf: float = 0.05 / 12.0):
    if len(tdf) < 10:
        return float("nan"), float("nan"), float("nan")
    by_day = [g["net_r"].to_numpy() for _, g in tdf.groupby("date")]
    nd = len(by_day)
    if nd < 5:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        idx = rng.integers(0, nd, size=nd)
        means[b] = float(np.mean(np.concatenate([by_day[k] for k in idx])))
    lo95, hi95 = np.quantile(means, [0.025, 0.975])
    q_b = max(alpha_bonf / 2.0, 1.0 / (n_boot + 1))
    return float(lo95), float(hi95), float(np.quantile(means, q_b))


def forward_random_intraday(c_df: pd.DataFrame, day_1m: dict, n_trials: int = 200, seed: int = 123):
    if len(c_df) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    cands = []
    for d, dr, em, sd, t1, t2 in c_df[["date", "dir", "entry_m", "stop_dist", "t1_dist", "t2_dist"]].itertuples(index=False):
        m_arr, o1, h1, l1, c1 = day_1m[d]
        eod = np.flatnonzero(m_arr >= 955)
        end_i = int(eod[0]) + 1 if len(eod) else len(m_arr)
        # Forward-safe window [em .. min(924, em + 60)] -> ZERO backward trend-selection bias!
        idxs = np.flatnonzero((m_arr >= int(em)) & (m_arr <= min(924, int(em) + 60)))
        cands.append((o1, h1, l1, c1, end_i, idxs, int(dr), float(sd), float(t1), float(t2)))
    means = np.empty(n_trials, dtype=float)
    for t in range(n_trials):
        tot = 0.0
        cnt = 0
        for o1, h1, l1, c1, end_i, idxs, dr, sd, t1, t2 in cands:
            if len(idxs) == 0:
                continue
            k1 = int(idxs[rng.integers(0, len(idxs))])
            epx = float(o1[k1]) + dr * HALF_SPREAD
            nr, _, _ = sim_two_part(o1, h1, l1, c1, k1, end_i, dr, epx, sd, t1, t2)
            tot += nr
            cnt += 1
        means[t] = tot / max(cnt, 1)
    obs = float(c_df["net_r"].mean())
    return float(np.mean(means)), float(np.quantile(means, 0.95)), float(np.mean(means >= obs))


def forward_random_swing(c_df: pd.DataFrame, ohlc, n_trials: int = 200, seed: int = 123):
    if len(c_df) == 0:
        return float("nan"), float("nan"), float("nan")
    O, H, L, C = ohlc
    n_tot = len(O)
    rng = np.random.default_rng(seed)
    rows = list(c_df[["entry_idx", "dir", "stop_dist", "t1_dist", "t2_dist"]].itertuples(index=False))
    means = np.empty(n_trials, dtype=float)
    for t in range(n_trials):
        tot = 0.0
        cnt = 0
        for eidx, dr, sd, t1, t2 in rows:
            # Forward-safe window [eidx .. min(n_tot - 21, eidx + 10)]
            hi = min(n_tot - 2, int(eidx) + 10)
            k = int(rng.integers(int(eidx), hi + 1))
            epx = float(O[k]) + int(dr) * HALF_SPREAD
            nr, _, _ = sim_two_part(O, H, L, C, k, min(k + 20, n_tot), int(dr), epx, float(sd), float(t1), float(t2))
            tot += nr
            cnt += 1
        means[t] = tot / max(cnt, 1)
    obs = float(c_df["net_r"].mean())
    return float(np.mean(means)), float(np.quantile(means, 0.95)), float(np.mean(means >= obs))


def summ(df_s: pd.DataFrame) -> dict:
    if len(df_s) == 0:
        return {"n": 0, "win_pct": None, "mean_r": None, "sum_r": 0.0, "pf": None}
    r = df_s["net_r"].to_numpy()
    w = r[r > 0]
    lo = -r[r < 0]
    pf = float(np.sum(w) / np.sum(lo)) if np.sum(lo) > 0 else float("inf")
    return {
        "n": int(len(r)),
        "win_pct": round(float(np.mean(r > 0) * 100.0), 1),
        "mean_r": round(float(np.mean(r)), 4),
        "sum_r": round(float(np.sum(r)), 2),
        "pf": round(pf, 3) if np.isfinite(pf) else None,
    }


def evaluate_case(case_name: str, tdf: pd.DataFrame, is_intraday: bool, aux_data, build_end: str, check_end: str, check_years: list[str], req_yrs: int):
    tdf_all = add_pooled(tdf, is_intraday)
    out = []
    print(f"\n=== {case_name} ===", flush=True)
    for sname in ("TST", "BOF", "BPB", "PB", "CPB", "ALL_YTC"):
        sub = tdf_all[tdf_all["setup"] == sname]
        b_df = sub[sub["date"] <= build_end]
        c_df = sub[(sub["date"] > build_end) & (sub["date"] <= check_end)]
        h_df = sub[sub["date"] > check_end]
        sb, sc, sh = summ(b_df), summ(c_df), summ(h_df)
        ci_lo, ci_hi, bonf_lo = day_block_boot(c_df, n_boot=1000, seed=42, alpha_bonf=0.05 / 12.0)
        if is_intraday:
            rmean, rp95, pr = forward_random_intraday(c_df, aux_data, n_trials=200, seed=123)
        else:
            rmean, rp95, pr = forward_random_swing(c_df, aux_data, n_trials=200, seed=123)
        cyr = {yr: (round(float(c_df[c_df["year"] == yr]["net_r"].mean()), 4) if len(c_df[c_df["year"] == yr]) else None) for yr in check_years}
        ypos = sum(1 for v in cyr.values() if v is not None and v > 0)
        passed = bool(
            sc["mean_r"] is not None
            and sc["mean_r"] > 0
            and np.isfinite(rp95)
            and sc["mean_r"] > rp95
            and np.isfinite(bonf_lo)
            and bonf_lo > 0
            and ypos >= req_yrs
        )
        row = {
            "case": case_name, "setup": sname,
            "build": sb, "check": sc, "holdout": sh,
            "check_ci95": [round(ci_lo, 4) if np.isfinite(ci_lo) else None, round(ci_hi, 4) if np.isfinite(ci_hi) else None],
            "check_bonf_lo": round(bonf_lo, 4) if np.isfinite(bonf_lo) else None,
            "rand_mean_r": round(rmean, 4) if np.isfinite(rmean) else None,
            "rand_p95_r": round(rp95, 4) if np.isfinite(rp95) else None,
            "p_vs_rand": round(pr, 4) if np.isfinite(pr) else None,
            "check_yearly_mean_r": cyr,
            "check_years_pos": f"{ypos}/{len(check_years)}",
            "gate1_pass": passed,
        }
        out.append(row)
        print(
            f"{sname:7s} | n(B/C/H)={sb['n']:4d}/{sc['n']:4d}/{sh['n']:3d} | "
            f"Build={sb['mean_r']}R ({sb['win_pct']}%) | "
            f"Check={sc['mean_r']}R ({sc['win_pct']}%, PF={sc['pf']}) | "
            f"FwdRand={row['rand_mean_r']}R p95={row['rand_p95_r']}R (p={row['p_vs_rand']}) | "
            f"CI95={row['check_ci95']} Bonf={row['check_bonf_lo']} yrs={row['check_years_pos']} | "
            f"Holdout={sh['mean_r']}R ({sh['win_pct']}%) | PASS={passed}",
            flush=True,
        )
    return out


def main():
    t0 = time.time()
    tdf_a, day_1m = run_case_a_intraday()
    res_a = evaluate_case("CASE_A_INTRADAY_30m_3m_1m", tdf_a, True, day_1m, "2021-12-31", "2024-12-31", ["2022", "2023", "2024"], 2)

    tdf_b, ohlc = run_case_b_swing()
    res_b = evaluate_case("CASE_B_SWING_WEEKLY_DAILY", tdf_b, False, ohlc, "2019-12-31", "2023-12-31", ["2020", "2021", "2022", "2023"], 3)

    all_res = res_a + res_b
    (HERE / "ytc_beggs_results.json").write_text(
        json.dumps({"n_variants": 12, "elapsed_sec": round(time.time() - t0, 1), "results": all_res}, indent=2),
        encoding="utf-8",
    )
    passers = [(r["case"], r["setup"]) for r in all_res if r["gate1_pass"]]
    print(f"\nDone in {time.time()-t0:.1f}s. Gate 1 passers: {passers}", flush=True)


if __name__ == "__main__":
    main()
