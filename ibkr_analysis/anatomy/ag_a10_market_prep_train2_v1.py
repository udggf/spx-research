#!/usr/bin/env python3
"""Cycle A10 Step 1 on train2 (`nice -n 10`, <= 2 workers, ZERO owner data, `May-Oct 2026` NOT loaded):
Builds:
  1. `~/mm/ag_work/ag_a10_spy_market_tt.parquet`:
     Strictly causal (`<= t`) multi-timeframe candlestick, midline-hold, failed-multi-push, cross-TF overstretch,
     and top-down thesis features (`D/4h -> 1h/15m -> 5m -> 1m`) + causal (+1m entry, +1m exit) outcomes for the
     owner's `Midline-Hold + Multi-Push Failure + 5m/15m Overstretch + Target/Trend` exit engine alongside Fixed 15m.
  2. `~/mm/ag_work/ag_a10_blockc_atm_quotes.parquet`:
     Deduplicated `SPY 1DTE` & `SPY 0DTE` ATM option quotes (`+- $12` strike band) for `Block C` (`2025-11-03..2026-04-30`).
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
CUTOFF_SEALED = "2026-05-01"


def calc_new0(hi: np.ndarray, lo: np.ndarray, cl: np.ndarray):
    s_hi, s_lo = pd.Series(hi), pd.Series(lo)
    def rsv(k):
        hh = s_hi.rolling(k, min_periods=max(2, k // 3)).max().to_numpy()
        ll = s_lo.rolling(k, min_periods=max(2, k // 3)).min().to_numpy()
        den = np.where(hh > ll, hh - ll, 1.0)
        return np.where(hh > ll, (cl - ll) / den * 100.0, 50.0)
    r8 = pd.Series(rsv(8)).ewm(alpha=1 / 3, adjust=False).mean().ewm(alpha=1 / 3, adjust=False).mean().to_numpy()
    r21 = pd.Series(rsv(21)).ewm(alpha=1 / 5, adjust=False).mean().to_numpy()
    r55 = pd.Series(rsv(55)).ewm(alpha=1 / 5, adjust=False).mean().to_numpy()
    pit = ((r8 < 20.0) & (r21 < 20.0) & (r55 < 25.0)).astype(np.float32)
    peak = ((r8 > 80.0) & (r21 > 80.0) & (r55 > 75.0)).astype(np.float32)
    return r21.astype(np.float32), pit, peak


def boll_forming(sum19: float, sq19: float, cur_c: float) -> float:
    if not np.isfinite(sum19):
        return 0.0
    s = sum19 + cur_c
    sq = sq19 + cur_c * cur_c
    mu = s / 20.0
    var = max(sq / 20.0 - mu * mu, 1e-8)
    return float(np.clip((cur_c - mu) / (2.0 * math.sqrt(var)), -4.0, 4.0))


def candle_rev_score(o_prev: float, h_prev: float, l_prev: float, c_prev: float,
                     o_cur: float, h_cur: float, l_cur: float, c_cur: float) -> tuple[float, float]:
    """Causal bullish (+score) and bearish (+score) candlestick pattern strength (hammer/star, engulfing, 2-bar turn)."""
    rg1 = max(h_cur - l_cur, 1e-5)
    rg0 = max(h_prev - l_prev, 1e-5)
    lw1 = (min(o_cur, c_cur) - l_cur) / rg1
    uw1 = (h_cur - max(o_cur, c_cur)) / rg1
    lw0 = (min(o_prev, c_prev) - l_prev) / rg0
    uw0 = (h_prev - max(o_prev, c_prev)) / rg0
    body1 = (c_cur - o_cur) / rg1
    body0 = (c_prev - o_prev) / rg0

    # Bullish: hammer wick closing in upper half OR bullish engulfing OR prev hammer + green confirm
    hammer_b = 1.0 if (lw1 >= 0.45 and (c_cur - l_cur) / rg1 >= 0.55) else 0.0
    engulf_b = 1.0 if (body0 < -0.20 and body1 > 0.35 and c_cur > o_prev and o_cur <= c_prev + 0.1 * rg0) else 0.0
    two_bar_b = 0.8 if (lw0 >= 0.45 and body1 >= 0.30 and c_cur > max(o_prev, c_prev)) else 0.0
    bull = min(2.0, hammer_b + engulf_b + two_bar_b + max(0.0, body1) * 0.4)

    # Bearish mirror
    star_s = 1.0 if (uw1 >= 0.45 and (h_cur - c_cur) / rg1 >= 0.55) else 0.0
    engulf_s = 1.0 if (body0 > 0.20 and body1 < -0.35 and c_cur < o_prev and o_cur >= c_prev - 0.1 * rg0) else 0.0
    two_bar_s = 0.8 if (uw0 >= 0.45 and body1 <= -0.30 and c_cur < min(o_prev, c_prev)) else 0.0
    bear = min(2.0, star_s + engulf_s + two_bar_s + max(0.0, -body1) * 0.4)
    return float(bull), float(bear)


def count_failed_pushes(hs_w: np.ndarray, ls_w: np.ndarray, cs_w: np.ndarray, os_w: np.ndarray, atr_v: float) -> tuple[float, float]:
    """Count failed attempts to push higher (`fail_up`) and failed attempts to push lower (`fail_dn`) in window."""
    n = len(cs_w)
    if n < 6:
        return 0.0, 0.0
    top = float(np.max(hs_w))
    bot = float(np.min(ls_w))
    fail_up = 0
    fail_dn = 0
    last_up_j = -5
    last_dn_j = -5
    for j in range(1, n - 1):
        # Local push toward top that got rejected (local peak or upper wick near top, followed by lower close)
        if j - last_up_j >= 2 and hs_w[j] >= top - 0.60 * atr_v and hs_w[j] >= hs_w[j - 1] and cs_w[j + 1] < hs_w[j] - 0.35 * atr_v:
            fail_up += 1; last_up_j = j
        if j - last_dn_j >= 2 and ls_w[j] <= bot + 0.60 * atr_v and ls_w[j] <= ls_w[j - 1] and cs_w[j + 1] > ls_w[j] + 0.35 * atr_v:
            fail_dn += 1; last_dn_j = j
    return float(min(fail_up, 4)), float(min(fail_dn, 4))


def extract_atm_day(args):
    day, dte_tag, folder = args
    p = os.path.join(folder, f"{day}.parquet")
    if not os.path.exists(p):
        return []
    df = pd.read_parquet(p, columns=["minute", "right", "K", "bid", "ask"])
    df = df[(df["minute"] >= 575) & (df["minute"] <= 958)]
    if not len(df):
        return []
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
    k_lo, k_hi = float(atm_ks.min()) - 12.0, float(atm_ks.max()) + 12.0
    sub = df[(df["K"] >= k_lo) & (df["K"] <= k_hi)].copy()
    sub["date"] = day
    sub["dte"] = np.int8(dte_tag)
    sub["minute"] = sub["minute"].astype(np.int16)
    sub["is_call"] = (sub["right"] == "C").astype(np.int8)
    sub["K"] = sub["K"].astype(np.float32)
    sub["bid"] = sub["bid"].astype(np.float32)
    sub["ask"] = sub["ask"].astype(np.float32)
    return sub[["date", "dte", "minute", "is_call", "K", "bid", "ask"]].drop_duplicates(["date", "dte", "minute", "is_call", "K"])


def build_blockc_quotes():
    t0 = time.time()
    d0_files = sorted(os.path.basename(x)[:-8] for x in glob.glob(os.path.join(D0_DIR, "*.parquet")))
    d0_files = [d for d in d0_files if "2025-11-01" <= d < CUTOFF_SEALED]
    tasks = [(d, 0, D0_DIR) for d in d0_files] + [(d, 1, D1_DIR) for d in d0_files]
    parts = []
    with ProcessPoolExecutor(max_workers=2) as ex:
        for res in ex.map(extract_atm_day, tasks, chunksize=16):
            if len(res):
                parts.append(res)
    out = pd.concat(parts, ignore_index=True)
    out_p = os.path.join(OUT_DIR, "ag_a10_blockc_atm_quotes.parquet")
    out.to_parquet(out_p, index=False, compression="zstd")
    print(f"[Quotes] Saved {out_p}: rows={len(out):,}, size={os.path.getsize(out_p)/1e6:.2f} MB [{time.time()-t0:.1f}s]", flush=True)


def sim_target_trend_exit(sgn: float, loc_k: int, ent_k: int, L_d: int, idxs: np.ndarray,
                          ms: np.ndarray, os_: np.ndarray, hs: np.ndarray, ls: np.ndarray, cs: np.ndarray,
                          a1: float, a15: float, dist_wall_ahead: float,
                          ma20_1m: np.ndarray, ma100_1m: np.ndarray, sd100_1m: np.ndarray,
                          ema5_1m: np.ndarray, ema25_1m: np.ndarray,
                          b5_pos: np.ndarray, m15_sum19: np.ndarray, m15_sq19: np.ndarray, m15_map: dict,
                          h1_sum19: np.ndarray, h1_sq19: np.ndarray, h1_map: dict, d_str: str):
    """Owner's Candlestick + Midline-Hold + Multi-Attempt Push Failure + 1m/5m/15m Overstretch Exit (+1m fill delay)."""
    g_k = idxs[loc_k]
    ent_px = cs[ent_k]

    opp_5m = ((ma100_1m[g_k] + 2.0 * sd100_1m[g_k]) - ent_px) if sgn > 0 else (ent_px - (ma100_1m[g_k] - 2.0 * sd100_1m[g_k]))
    wall_d = dist_wall_ahead * a15
    if sgn * b5_pos[g_k] < 0.10:
        T_dist = float(np.clip(min(max(opp_5m, 0.85 * a15), max(wall_d, 0.90 * a15)), 0.85 * a15, 2.80 * a15))
    else:
        T_dist = float(np.clip(max(wall_d, 1.30 * a15), 1.00 * a15, 3.20 * a15))

    if sgn > 0:
        S_break = float(np.min(ls[max(0, loc_k - 14):loc_k + 1])) - 0.35 * a1
    else:
        S_break = float(np.max(hs[max(0, loc_k - 14):loc_k + 1])) + 0.35 * a1

    ex_k = L_d - 1
    # 0=EOD, 1=STRUCT_BREAK, 2=MULTI_PUSH_MID_LOST, 3=HIT_TARGET, 4=OVERSTRETCH_5M15M_TP, 5=RUN_5M_BREAK, 6=RUN_15M_BREAK
    ex_code = 0
    runner_mode = False
    peak_fav = 0.0
    bad_struct = 0
    push_attempts = 0
    last_push_q = ent_k - 3

    n_5m = 0
    prev5_hi, prev5_lo = -1e18, 1e18
    cur5_hi, cur5_lo = hs[ent_k], ls[ent_k]
    n_15m = 0
    prev15_hi, prev15_lo = -1e18, 1e18
    cur15_hi, cur15_lo = hs[ent_k], ls[ent_k]

    for q in range(ent_k + 1, L_d - 1):
        mq = int(ms[q])
        gq = idxs[q]
        cq, hq, lq, oq = cs[q], hs[q], ls[q], os_[q]
        if hq > cur5_hi: cur5_hi = hq
        if lq < cur5_lo: cur5_lo = lq
        if hq > cur15_hi: cur15_hi = hq
        if lq < cur15_lo: cur15_lo = lq

        fav = sgn * (cq - ent_px)
        fav_hi = sgn * ((hq - ent_px) if sgn > 0 else (ent_px - lq))
        if fav_hi > peak_fav:
            peak_fav = fav_hi

        # Detect failed push attempt: bar tested near trade's peak (or pushed) and closed back down off high/low
        if q - last_push_q >= 3 and q >= ent_k + 3:
            if sgn > 0 and hq >= hs[q - 1] and (ent_px + peak_fav - hq) <= 0.65 * a1 and (hq - cq) >= 0.45 * max(hq - lq, 1e-5):
                push_attempts += 1; last_push_q = q
            elif sgn < 0 and lq <= ls[q - 1] and (lq - (ent_px - peak_fav)) <= 0.65 * a1 and (cq - lq) >= 0.45 * max(hq - lq, 1e-5):
                push_attempts += 1; last_push_q = q

        bad_struct = (bad_struct + 1) if (sgn * (cq - S_break) < 0.0) else 0

        if mq >= 954:
            ex_k = q + 1; ex_code = 0; break

        # 1) Hard swing-structure break (2 closes beyond S_break)
        if bad_struct >= 2:
            ex_k = q + 1; ex_code = 1; break

        i15_q = m15_map[(d_str, (mq - 571) // 15)]
        b15_q = boll_forming(m15_sum19[i15_q], m15_sq19[i15_q], cq)
        b5_fav = sgn * b5_pos[gq]
        b15_fav = sgn * b15_q

        # 2) Cross-TF Overstretch check ("if 1m is keeping going, is 5m overstretched? Same for 15m"):
        #    When BOTH 5m (>=0.92) AND 15m (>=0.80) are stretched in favor, take profit on first 1m candlestick stall / EMA5 loss!
        if b5_fav >= 0.92 and b15_fav >= 0.80 and fav > 0.35 * a15:
            rg_q = max(hq - lq, 1e-5)
            adv_wick = ((hq - max(oq, cq)) / rg_q) if sgn > 0 else ((min(oq, cq) - lq) / rg_q)
            m1_stalled = (sgn * (cq - oq) < 0.0) or (adv_wick >= 0.45) or (sgn * (cq - ema5_1m[gq]) < 0.0)
            if m1_stalled:
                ex_k = q + 1; ex_code = 4; break

        # 3) Multi-Attempt Push Failure + Losing the Midline ("losing midline after several attempts to push higher")
        if push_attempts >= 2 and (q - ent_k >= 8):
            lost_1m_mid = (sgn * (cq - ma20_1m[gq]) < -0.10 * a1) and (sgn * (cs[q - 1] - ma20_1m[idxs[q - 1]]) < 0.0)
            lost_5m_mid_or_ema = (sgn * (cq - ma100_1m[gq]) < 0.0) or (sgn * (cq - ema25_1m[gq]) < -0.15 * a1)
            if lost_1m_mid and lost_5m_mid_or_ema:
                ex_k = q + 1; ex_code = 2; break

        # 4) Target T_dist reached: take profit UNLESS 1m keeps going while 15m is NOT overstretched!
        if (not runner_mode) and (fav >= T_dist):
            i1h_q = h1_map[(d_str, (mq - 541) // 60)]
            b60_q = boll_forming(h1_sum19[i1h_q], h1_sq19[i1h_q], cq)
            keep_going = (
                (sgn * (cq - ema5_1m[gq]) >= 0.0 or sgn * (cq - ema25_1m[gq]) > 0.0)
                and (b5_fav >= 0.65)
                and (b15_fav < 0.90)
                and (sgn * b60_q < 1.05)
            )
            if not keep_going:
                ex_k = q + 1; ex_code = 3; break
            else:
                runner_mode = True
                S_break = ent_px + sgn * (0.45 * T_dist)
                bad_struct = 0

        # 5) In Runner mode: hold while midline holds; exit when 5m or 15m structure breaks
        if runner_mode:
            if (mq % 5 == 0) and (n_5m >= 1):
                broke5 = (cq < prev5_lo and cq < ema25_1m[gq]) if sgn > 0 else (cq > prev5_hi and cq > ema25_1m[gq])
                if broke5:
                    ex_k = q + 1; ex_code = 5; break
            if (mq % 15 == 0) and (n_15m >= 1):
                broke15 = (cq < prev15_lo) if sgn > 0 else (cq > prev15_hi)
                if broke15:
                    ex_k = q + 1; ex_code = 6; break

        if mq % 5 == 0:
            prev5_hi, prev5_lo = cur5_hi, cur5_lo
            cur5_hi, cur5_lo = -1e18, 1e18
            n_5m += 1
        if mq % 15 == 0:
            prev15_hi, prev15_lo = cur15_hi, cur15_lo
            cur15_hi, cur15_lo = -1e18, 1e18
            n_15m += 1

    ex_m = int(ms[ex_k])
    mv_c = float(sgn * (cs[ex_k] / ent_px - 1.0) * 68000.0)
    return mv_c, ex_m, ex_code


def build_market_tt():
    t0 = time.time()
    mfiles = sorted(glob.glob(os.path.join(M1_DIR, "*.parquet")))
    mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
    print(f"[Feats] Loading {len(mfiles)} monthly SPY 1m parquets (<= 2026-04 only)...", flush=True)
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

    Dc, Dh, Dl = day_bars["c"].to_numpy(np.float64), day_bars["h"].to_numpy(np.float64), day_bars["l"].to_numpy(np.float64)
    D_atr = pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    Dc_s = pd.Series(Dc)
    d_sum19 = Dc_s.rolling(19, min_periods=19).sum().shift(1).to_numpy()
    d_sq19 = (Dc_s ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    d_emas_prev = {L: Dc_s.ewm(span=L, adjust=False).mean().shift(1).to_numpy() for L in (8, 20, 60, 120, 250)}

    rth["b4h"] = np.where(rth["m"] <= 810, 0, 1)
    b4 = rth.groupby(["date", "b4h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b4_c, b4_h, b4_l = b4["c"].to_numpy(np.float64), b4["h"].to_numpy(np.float64), b4["l"].to_numpy(np.float64)
    b4_atr = pd.Series(b4_h - b4_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    b4_sum19 = pd.Series(b4_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    b4_sq19 = pd.Series(b4_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    b4_n0_mid, _, _ = calc_new0(b4_h, b4_l, b4_c)
    b4_n0_prev = pd.Series(b4_n0_mid).shift(1).bfill().to_numpy()
    b4_map = {idx: i for i, idx in enumerate(b4.index)}

    rth["b1h"] = ((rth["m"] - 541) // 60).astype(np.int8)
    b1h = rth.groupby(["date", "b1h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    h1_c, h1_h, h1_l, h1_o = b1h["c"].to_numpy(np.float64), b1h["h"].to_numpy(np.float64), b1h["l"].to_numpy(np.float64), b1h["o"].to_numpy(np.float64)
    h1_atr = pd.Series(h1_h - h1_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    h1_sum19 = pd.Series(h1_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    h1_sq19 = pd.Series(h1_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    h1_ma20_prev = pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    h1_ma20_prev4 = pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(4).to_numpy()
    h1_n0_mid, h1_n0_pit, h1_n0_pk = calc_new0(h1_h, h1_l, h1_c)
    h1_map = {idx: i for i, idx in enumerate(b1h.index)}

    rth["b15"] = ((rth["m"] - 571) // 15).astype(np.int8)
    b15 = rth.groupby(["date", "b15"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    m15_c, m15_h, m15_l, m15_o = b15["c"].to_numpy(np.float64), b15["h"].to_numpy(np.float64), b15["l"].to_numpy(np.float64), b15["o"].to_numpy(np.float64)
    m15_atr = pd.Series(m15_h - m15_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    m15_sum19 = pd.Series(m15_c).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    m15_sq19 = pd.Series(m15_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy()
    m15_map = {idx: i for i, idx in enumerate(b15.index)}

    # Precompute finished 15m & 1h candlestick reversal scores (strictly shifted when read!)
    m15_pat_b = np.zeros(len(b15), np.float32); m15_pat_s = np.zeros(len(b15), np.float32)
    for k in range(1, len(b15)):
        m15_pat_b[k], m15_pat_s[k] = candle_rev_score(m15_o[k-1], m15_h[k-1], m15_l[k-1], m15_c[k-1], m15_o[k], m15_h[k], m15_l[k], m15_c[k])
    h1_pat_b = np.zeros(len(b1h), np.float32); h1_pat_s = np.zeros(len(b1h), np.float32)
    for k in range(1, len(b1h)):
        h1_pat_b[k], h1_pat_s[k] = candle_rev_score(h1_o[k-1], h1_h[k-1], h1_l[k-1], h1_c[k-1], h1_o[k], h1_h[k], h1_l[k], h1_c[k])

    m15_piv_lo = np.zeros(len(b15), dtype=bool)
    m15_piv_hi = np.zeros(len(b15), dtype=bool)
    for k in range(1, len(b15) - 1):
        rg = max(m15_h[k] - m15_l[k], 1e-6)
        if m15_l[k] <= m15_l[k - 1] and m15_l[k] <= m15_l[k + 1]:
            if (min(m15_o[k], m15_c[k]) - m15_l[k]) / rg >= 0.38 or np.sum(np.abs(m15_l[max(0, k - 50):k] - m15_l[k]) <= 0.25 * m15_atr[k]) >= 1:
                m15_piv_lo[k] = True
        if m15_h[k] >= m15_h[k - 1] and m15_h[k] >= m15_h[k + 1]:
            if (m15_h[k] - max(m15_o[k], m15_c[k])) / rg >= 0.38 or np.sum(np.abs(m15_h[max(0, k - 50):k] - m15_h[k]) <= 0.25 * m15_atr[k]) >= 1:
                m15_piv_hi[k] = True

    o1, h1, l1, c1 = rth["open"].to_numpy(np.float64), rth["high"].to_numpy(np.float64), rth["low"].to_numpy(np.float64), rth["close"].to_numpy(np.float64)
    m_arr = rth["m"].to_numpy(np.int16)
    s_c1 = pd.Series(c1)
    ma20_1m = s_c1.rolling(20, min_periods=10).mean().to_numpy()
    sd20_1m = np.maximum(s_c1.rolling(20, min_periods=10).std(ddof=0).to_numpy(), 1e-5)
    ma100_1m = s_c1.rolling(100, min_periods=30).mean().to_numpy()
    sd100_1m = np.maximum(s_c1.rolling(100, min_periods=30).std(ddof=0).to_numpy(), 1e-5)
    ema5_1m = s_c1.ewm(span=5, adjust=False).mean().to_numpy()
    ema25_1m = s_c1.ewm(span=25, adjust=False).mean().to_numpy()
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
    out_rows = []
    print(f"[Feats] Computing causal top-down, candlestick, midline & overstretch features across {len(target_days)} days...", flush=True)

    for di_cnt, d in enumerate(target_days):
        d_i = d_idx_map[d]
        if d_i < 20:
            continue
        idxs = day_groups[d]
        L_d = len(idxs)
        if L_d < 120:
            continue

        ms = m_arr[idxs]; cs = c1[idxs]; hs = h1[idxs]; ls = l1[idxs]; os_ = o1[idxs]
        y_close, y_high, y_low = Dc[d_i - 1], Dh[d_i - 1], Dl[d_i - 1]
        atr_d = max(D_atr[d_i], 0.5)
        day_open = os_[0]
        gap_pct = (day_open / y_close - 1.0) * 100.0

        run_d_hi, run_d_lo = -1e18, 1e18
        cur_4h, f4_o, f4_h, f4_l = -1, day_open, -1e18, 1e18
        cur_1h, f1_o, f1_h, f1_l = -1, day_open, -1e18, 1e18
        is_1m_era = (d >= "2023-01-01")

        for loc_k in range(L_d):
            g_k = idxs[loc_k]
            tm = int(ms[loc_k])
            px, hi_k, lo_k, op_k = cs[loc_k], hs[loc_k], ls[loc_k], os_[loc_k]

            prev_hi20 = float(np.max(hs[:max(1, loc_k - 5)])) if loc_k >= 20 else -1e18
            prev_lo20 = float(np.min(ls[:max(1, loc_k - 5)])) if loc_k >= 20 else 1e18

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

            if is_1m_era:
                if tm < 576 or tm > 945:
                    continue
            else:
                if tm < 580 or tm > 945 or (tm % 3 != 0 and tm % 5 != 0):
                    continue
            if loc_k < 12 or loc_k + 2 >= L_d:
                continue

            a1 = atr1[g_k]
            b1p = float(b1_pos[g_k])
            b1_min5 = float(np.min(b1_lo[g_k - 4:g_k + 1]))
            b1_max5 = float(np.max(b1_hi[g_k - 4:g_k + 1]))
            b5p = float(b5_pos[g_k])
            w30 = max(0, g_k - 29)
            b5_min6 = float(np.min(b5_lo[w30:g_k + 1]))
            b5_max6 = float(np.max(b5_hi[w30:g_k + 1]))

            stop_ll = float(np.clip((np.min(ls[loc_k - 2:loc_k + 1]) - np.min(ls[max(0, loc_k - 8):loc_k - 2])) / a1, -5.0, 5.0))
            stop_hh = float(np.clip((np.max(hs[max(0, loc_k - 8):loc_k - 2]) - np.max(hs[loc_k - 2:loc_k + 1])) / a1, -5.0, 5.0))

            # NEW: Candlestick pattern scores (1m, finished 15m, finished 1h), Midline-Hold, and Failed Multi-Push counts!
            pat1_b, pat1_s = candle_rev_score(os_[loc_k - 1], hs[loc_k - 1], ls[loc_k - 1], cs[loc_k - 1], op_k, hi_k, lo_k, px)
            fail_up15, fail_dn15 = count_failed_pushes(hs[max(0, loc_k - 15):loc_k + 1], ls[max(0, loc_k - 15):loc_k + 1],
                                                       cs[max(0, loc_k - 15):loc_k + 1], os_[max(0, loc_k - 15):loc_k + 1], a1)
            # Midline hold on 1m & 5m (+1 = dipped into midline & held above; -1 = bounced into midline & rejected below)
            m1_mid = ma20_1m[g_k]; s1_v = sd20_1m[g_k]
            mid_hold1 = 1.0 if (px > m1_mid and np.min(ls[loc_k - 3:loc_k + 1]) <= m1_mid + 0.25 * s1_v and np.min(cs[loc_k - 2:loc_k + 1]) >= m1_mid - 0.15 * s1_v) else (
                       -1.0 if (px < m1_mid and np.max(hs[loc_k - 3:loc_k + 1]) >= m1_mid - 0.25 * s1_v and np.max(cs[loc_k - 2:loc_k + 1]) <= m1_mid + 0.15 * s1_v) else 0.0)
            m5_mid = ma100_1m[g_k]; s5_v = sd100_1m[g_k]
            mid_hold5 = 1.0 if (px > m5_mid and np.min(ls[max(0, loc_k - 9):loc_k + 1]) <= m5_mid + 0.25 * s5_v and px >= m5_mid) else (
                       -1.0 if (px < m5_mid and np.max(hs[max(0, loc_k - 9):loc_k + 1]) >= m5_mid - 0.25 * s5_v and px <= m5_mid) else 0.0)

            rng3 = np.maximum(hs[loc_k - 2:loc_k + 1] - ls[loc_k - 2:loc_k + 1], 1e-5)
            wbull3 = float(np.max((np.minimum(os_[loc_k - 2:loc_k + 1], cs[loc_k - 2:loc_k + 1]) - ls[loc_k - 2:loc_k + 1]) / rng3))
            wbear3 = float(np.max((hs[loc_k - 2:loc_k + 1] - np.maximum(os_[loc_k - 2:loc_k + 1], cs[loc_k - 2:loc_k + 1])) / rng3))

            diff1 = c1[g_k - 4:g_k + 1] - ma20_1m[g_k - 4:g_k + 1]
            rec1 = 1.0 if (diff1[-1] > 0 and np.any(diff1[:-1] < 0)) else (-1.0 if (diff1[-1] < 0 and np.any(diff1[:-1] > 0)) else 0.0)
            diff5 = c1[max(0, g_k - 15):g_k + 1] - ma100_1m[max(0, g_k - 15):g_k + 1]
            rec5 = 1.0 if (diff5[-1] > 0 and np.any(diff5[:-1] < 0)) else (-1.0 if (diff5[-1] < 0 and np.any(diff5[:-1] > 0)) else 0.0)

            rng1 = max(hi_k - lo_k, 1e-5)
            body1_sgn = float((px - op_k) / rng1)
            body1_rel = float(np.clip(abs(px - op_k) / med_body20[g_k], 0.0, 6.0))
            rng2 = max(max(hi_k, hs[loc_k - 1]) - min(lo_k, ls[loc_k - 1]), 1e-5)
            body2_sgn = float((px - os_[loc_k - 1]) / rng2)

            sgn20 = np.sign(c1[max(0, g_k - 19):g_k + 1] - ma20_1m[max(0, g_k - 19):g_k + 1])
            chop_x = float(np.sum(sgn20[1:] * sgn20[:-1] < 0) / 10.0)
            bw5_r = float(np.clip(bw5_raw[g_k] / bw5_med[g_k], 0.2, 5.0))
            dir30_atr = float(np.clip((c1[g_k] - c1[max(0, g_k - 30)]) / (5.5 * a1), -4.0, 4.0))

            i15 = m15_map[(d, (tm - 571) // 15)]
            i1h = h1_map[(d, b1h_id)]
            i4h = b4_map[(d, b4_id)]
            b15p = boll_forming(m15_sum19[i15], m15_sq19[i15], px)
            b60p = boll_forming(h1_sum19[i1h], h1_sq19[i1h], px)
            b240p = boll_forming(b4_sum19[i4h], b4_sq19[i4h], px)
            bdp = boll_forming(d_sum19[d_i], d_sq19[d_i], px)
            htf_dn = float(sum(1 for v in (b15p, b60p, b240p, bdp) if v <= -0.70))
            htf_up = float(sum(1 for v in (b15p, b60p, b240p, bdp) if v >= 0.70))

            pat15_b = float(m15_pat_b[i15 - 1]) if i15 >= 1 else 0.0
            pat15_s = float(m15_pat_s[i15 - 1]) if i15 >= 1 else 0.0
            pat60_b = float(h1_pat_b[i1h - 1]) if i1h >= 1 else 0.0
            pat60_s = float(h1_pat_s[i1h - 1]) if i1h >= 1 else 0.0

            e_cur = [(2.0 / (L + 1.0)) * px + (1.0 - 2.0 / (L + 1.0)) * d_emas_prev[L][d_i] for L in (8, 20, 60, 120, 250)]
            d_stack = float(sum(np.sign(e_cur[q] - e_cur[q + 1]) for q in range(4)))
            h1_slp = float(np.clip((h1_ma20_prev[i1h] - h1_ma20_prev4[i1h]) / max(h1_atr[i1h], 0.1), -4.0, 4.0)) if np.isfinite(h1_ma20_prev4[i1h]) else 0.0
            h1_vs_ma = float(np.clip((px - h1_ma20_prev[i1h]) / max(h1_atr[i1h], 0.1), -4.0, 4.0)) if np.isfinite(h1_ma20_prev[i1h]) else 0.0

            rng_d = max(run_d_hi - run_d_lo, 1e-4)
            d_push = float(np.clip((px - day_open) / atr_d, -4.0, 4.0))
            d_ltail = float((min(day_open, px) - run_d_lo) / rng_d)
            d_utail = float((run_d_hi - max(day_open, px)) / rng_d)

            rng_4h = max(f4_h - f4_l, 1e-4)
            h4_push = float(np.clip((px - f4_o) / max(b4_atr[i4h], 0.25), -4.0, 4.0))
            h4_ltail = float((min(f4_o, px) - f4_l) / rng_4h)
            h4_utail = float((f4_h - max(f4_o, px)) / rng_4h)

            h1_flip = 0.0
            if i1h >= 1:
                if h1_c[i1h - 1] < h1_o[i1h - 1] and (px - f1_o) >= 0.15 * max(h1_atr[i1h], 0.1):
                    h1_flip = 1.0
                elif h1_c[i1h - 1] > h1_o[i1h - 1] and (f1_o - px) >= 0.15 * max(h1_atr[i1h], 0.1):
                    h1_flip = -1.0
            n0_1h = float(h1_n0_mid[i1h - 1]) if i1h >= 1 else 50.0
            n0_1h_pit = float(h1_n0_pit[i1h - 1]) if i1h >= 1 else 0.0
            n0_1h_pk = float(h1_n0_pk[i1h - 1]) if i1h >= 1 else 0.0
            n0_4h = float(b4_n0_prev[i4h])

            a15 = max(m15_atr[i15], 0.15)
            hi_end = max(0, i15 - 1)
            lo_start = max(0, hi_end - 52)
            sup_cands = [m15_l[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_lo[z] and m15_l[z] < px]
            res_cands = [m15_h[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_hi[z] and m15_h[z] > px]
            if y_low < px: sup_cands.append(y_low)
            if y_high > px: res_cands.append(y_high)
            if prev_lo20 < px: sup_cands.append(prev_lo20)
            if prev_hi20 > px: res_cands.append(prev_hi20)
            dist_sup15 = float(min(10.0, (px - max(sup_cands)) / a15)) if sup_cands else 10.0
            dist_res15 = float(min(10.0, (min(res_cands) - px) / a15)) if res_cands else 10.0

            ent_k = loc_k + 1
            ent_m = int(ms[ent_k])
            ent_px = cs[ent_k]
            j15 = min(int(np.searchsorted(ms, min(ent_m + 15, 955), side="left")), L_d - 1)
            mv_15m_c = float((cs[j15] / ent_px - 1.0) * 68000.0)

            mv_tt_up, ex_tt_up, cd_up = sim_target_trend_exit(
                +1.0, loc_k, ent_k, L_d, idxs, ms, os_, hs, ls, cs, a1, a15, dist_res15,
                ma20_1m, ma100_1m, sd100_1m, ema5_1m, ema25_1m, b5_pos, m15_sum19, m15_sq19, m15_map, h1_sum19, h1_sq19, h1_map, d
            )
            mv_tt_dn, ex_tt_dn, cd_dn = sim_target_trend_exit(
                -1.0, loc_k, ent_k, L_d, idxs, ms, os_, hs, ls, cs, a1, a15, dist_sup15,
                ma20_1m, ma100_1m, sd100_1m, ema5_1m, ema25_1m, b5_pos, m15_sum19, m15_sq19, m15_map, h1_sum19, h1_sq19, h1_map, d
            )

            out_rows.append((
                d, tm, ent_m,
                b1p, b1_min5, b1_max5, b5p, b5_min6, b5_max6,
                stop_ll, stop_hh, wbull3, wbear3, rec1, rec5,
                pat1_b, pat1_s, pat15_b, pat15_s, pat60_b, pat60_s,
                fail_up15, fail_dn15, mid_hold1, mid_hold5,
                body1_sgn, body1_rel, body2_sgn, chop_x, bw5_r, dir30_atr,
                b15p, b60p, b240p, bdp, htf_dn, htf_up, d_stack, h1_slp, h1_vs_ma,
                d_push, d_ltail, d_utail, h4_push, h4_ltail, h4_utail,
                h1_flip, n0_1h, n0_1h_pit, n0_1h_pk, n0_4h,
                dist_sup15, dist_res15, gap_pct, (tm - 570.0) / 390.0,
                mv_15m_c, mv_tt_up, mv_tt_dn, ex_tt_up, ex_tt_dn, cd_up, cd_dn,
            ))

        if (di_cnt + 1) % 350 == 0 or di_cnt + 1 == len(target_days):
            print(f"  {di_cnt+1}/{len(target_days)} days ({len(out_rows):,} rows, {time.time()-t0:.1f}s)", flush=True)

    cols = [
        "date", "t", "ent_m",
        "b1p", "b1_min5", "b1_max5", "b5p", "b5_min6", "b5_max6",
        "stop_ll", "stop_hh", "wbull3", "wbear3", "rec1", "rec5",
        "pat1_b", "pat1_s", "pat15_b", "pat15_s", "pat60_b", "pat60_s",
        "fail_up15", "fail_dn15", "mid_hold1", "mid_hold5",
        "body1_sgn", "body1_rel", "body2_sgn", "chop_x", "bw5_r", "dir30_atr",
        "b15p", "b60p", "b240p", "bdp", "htf_dn", "htf_up", "d_stack", "h1_slp", "h1_vs_ma",
        "d_push", "d_ltail", "d_utail", "h4_push", "h4_ltail", "h4_utail",
        "h1_flip", "n0_1h", "n0_1h_pit", "n0_1h_pk", "n0_4h",
        "dist_sup15", "dist_res15", "gap_pct", "tod",
        "mv_15m_c", "mv_tt_up", "mv_tt_dn", "ex_tt_up", "ex_tt_dn", "cd_up", "cd_dn",
    ]
    fdf = pd.DataFrame(out_rows, columns=cols)
    for c in ("t", "ent_m", "ex_tt_up", "ex_tt_dn"):
        fdf[c] = fdf[c].astype(np.int16)
    for c in ("cd_up", "cd_dn"):
        fdf[c] = fdf[c].astype(np.int8)
    for c in cols[3:58]:
        fdf[c] = fdf[c].astype(np.float32)

    out_p = os.path.join(OUT_DIR, "ag_a10_spy_market_tt.parquet")
    fdf.to_parquet(out_p, index=False, compression="zstd")
    print(f"[Feats] Saved {out_p}: rows={len(fdf):,}, size={os.path.getsize(out_p)/1e6:.2f} MB [{time.time()-t0:.1f}s]", flush=True)


if __name__ == "__main__":
    build_market_tt()
    build_blockc_quotes()
