#!/usr/bin/env python3
"""Cycle A16 Step 1 (`ag_a16_prep_symbol_train2_v1.py <SYM>`): the A12 prep (5-minute decision rows) for any symbol.
Includes all Replay-Desk note cues: Volume surge/dry-up, intraday VWAP, multi-TF RSI(6/14), multi-TF MACD histograms,
30m Bollinger & slope, 6-TF up/down/sideways midline slopes, momentum speed/acceleration, NEW0, candlesticks, failed pushes.
  - Pure market data ONLY (`<= 2026-04-30`; `May-Oct 2026` NEVER opened).
  - Runs under `nice -n 10` with `max_workers=3` (Linux fork zero-copy shared arrays).
"""
import glob, math, multiprocessing as mp, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
SYM = sys.argv[1]
M1_DIR = os.path.join(MM, "in", "moomoo", "1m", SYM)
VIX_CSV = os.path.join(MM, "oos", "VIX_History_ext.csv")
D0_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy0dte")
D1_DIR = os.path.join(MM, "conf_v1", "claude_cache_spy1dte")
OUT_DIR = os.path.join(MM, "ag_work")
os.makedirs(OUT_DIR, exist_ok=True)
CUTOFF_SEALED = "2026-05-01"

G = {}


def calc_rsi(cl: np.ndarray, period: int) -> np.ndarray:
    s = pd.Series(cl)
    d = s.diff()
    up = d.clip(lower=0.0).ewm(alpha=1.0 / period, adjust=False).mean()
    dn = (-d.clip(upper=0.0)).ewm(alpha=1.0 / period, adjust=False).mean()
    rsi = np.where(up + dn > 1e-9, 100.0 * up / (up + dn), 50.0)
    return ((rsi - 50.0) / 25.0).astype(np.float32)


def calc_macd_hist(cl: np.ndarray, scale_arr: np.ndarray, fast=12, slow=26, sig=9) -> np.ndarray:
    s = pd.Series(cl)
    dif = s.ewm(span=fast, adjust=False).mean() - s.ewm(span=slow, adjust=False).mean()
    dea = dif.ewm(span=sig, adjust=False).mean()
    hist = (dif - dea).to_numpy()
    return np.clip(hist / np.maximum(scale_arr, 1e-4), -4.0, 4.0).astype(np.float32)


def calc_new0(hi: np.ndarray, lo: np.ndarray, cl: np.ndarray):
    s_hi, s_lo = pd.Series(hi), pd.Series(lo)
    def rsv(k):
        hh = s_hi.rolling(k, min_periods=max(2, k // 3)).max().to_numpy()
        ll = s_lo.rolling(k, min_periods=max(2, k // 3)).min().to_numpy()
        den = np.where(hh > ll, hh - ll, 1.0)
        return np.where(hh > ll, (cl - ll) / den * 100.0, 50.0)
    return pd.Series(rsv(21)).ewm(alpha=1 / 5, adjust=False).mean().to_numpy(np.float32)


def boll_forming(sum19: float, sq19: float, cur_c: float) -> float:
    if not np.isfinite(sum19):
        return 0.0
    s = sum19 + cur_c
    sq = sq19 + cur_c * cur_c
    mu = s / 20.0
    var = max(sq / 20.0 - mu * mu, 1e-8)
    return float(np.clip((cur_c - mu) / (2.0 * math.sqrt(var)), -4.0, 4.0))


def candle_rev_score(o0, h0, l0, c0, o1, h1, l1, c1):
    rg1 = max(h1 - l1, 1e-5); rg0 = max(h0 - l0, 1e-5)
    lw1 = (min(o1, c1) - l1) / rg1; uw1 = (h1 - max(o1, c1)) / rg1
    lw0 = (min(o0, c0) - l0) / rg0; uw0 = (h0 - max(o0, c0)) / rg0
    b1 = (c1 - o1) / rg1; b0 = (c0 - o0) / rg0
    bull = min(2.0, (1.0 if (lw1 >= 0.45 and (c1 - l1) / rg1 >= 0.55) else 0.0)
               + (1.0 if (b0 < -0.20 and b1 > 0.35 and c1 > o0 and o1 <= c0 + 0.1 * rg0) else 0.0)
               + (0.8 if (lw0 >= 0.45 and b1 >= 0.30 and c1 > max(o0, c0)) else 0.0) + max(0.0, b1) * 0.4)
    bear = min(2.0, (1.0 if (uw1 >= 0.45 and (h1 - c1) / rg1 >= 0.55) else 0.0)
               + (1.0 if (b0 > 0.20 and b1 < -0.35 and c1 < o0 and o1 >= c0 - 0.1 * rg0) else 0.0)
               + (0.8 if (uw0 >= 0.45 and b1 <= -0.30 and c1 < min(o0, c0)) else 0.0) + max(0.0, -b1) * 0.4)
    return float(bull), float(bear)


def count_failed_pushes(hs_w, ls_w, cs_w, atr_v):
    n = len(cs_w)
    if n < 6: return 0.0, 0.0
    top, bot = float(np.max(hs_w)), float(np.min(ls_w))
    fu, fd, lu, ld = 0, 0, -5, -5
    for j in range(1, n - 1):
        if j - lu >= 2 and hs_w[j] >= top - 0.60 * atr_v and hs_w[j] >= hs_w[j - 1] and cs_w[j + 1] < hs_w[j] - 0.35 * atr_v:
            fu += 1; lu = j
        if j - ld >= 2 and ls_w[j] <= bot + 0.60 * atr_v and ls_w[j] <= ls_w[j - 1] and cs_w[j + 1] > ls_w[j] + 0.35 * atr_v:
            fd += 1; ld = j
    return float(min(fu, 4)), float(min(fd, 4))


def sim_3_exit_styles(sgn: float, loc_k: int, ent_k: int, L_d: int, idxs: np.ndarray,
                      ms: np.ndarray, os_: np.ndarray, hs: np.ndarray, ls: np.ndarray, cs: np.ndarray,
                      a1: float, a15: float, dist_wall_ahead: float, d_str: str):
    ma20_1m = G["ma20_1m"]; ma100_1m = G["ma100_1m"]; ema5_1m = G["ema5_1m"]; ema25_1m = G["ema25_1m"]
    b5_pos = G["b5_pos"]; m15_map = G["m15_map"]

    ent_px = cs[ent_k]
    if sgn > 0:
        S_stop_base = float(np.min(ls[max(0, loc_k - 14):loc_k + 1])) - 0.35 * a1
    else:
        S_stop_base = float(np.max(hs[max(0, loc_k - 14):loc_k + 1])) + 0.35 * a1

    T_m1 = float(np.clip(min(max(dist_wall_ahead * a15, 0.85 * a15), 1.15 * a15), 0.75 * a15, 1.50 * a15))
    T_m2 = float(np.clip(max(dist_wall_ahead * a15, 1.35 * a15), 0.95 * a15, 2.80 * a15))

    ex_k1 = ex_k2 = ex_k3 = -1
    done1 = done2 = done3 = False
    S_m3 = S_stop_base; m3_armed = False
    peak_fav = 0.0; bad_base = 0; bad_m3 = 0
    push_attempts = 0; last_push_q = ent_k - 3

    n_5m = 0; prev5_hi, prev5_lo = -1e18, 1e18; cur5_hi, cur5_lo = hs[ent_k], ls[ent_k]
    n_15m = 0; prev15_hi, prev15_lo = -1e18, 1e18; cur15_hi, cur15_lo = hs[ent_k], ls[ent_k]

    for q in range(ent_k + 1, L_d - 1):
        mq = int(ms[q]); gq = idxs[q]
        cq, hq, lq, oq = cs[q], hs[q], ls[q], os_[q]
        if hq > cur5_hi: cur5_hi = hq
        if lq < cur5_lo: cur5_lo = lq
        if hq > cur15_hi: cur15_hi = hq
        if lq < cur15_lo: cur15_lo = lq

        fav = sgn * (cq - ent_px)
        fav_hi = sgn * ((hq - ent_px) if sgn > 0 else (ent_px - lq))
        if fav_hi > peak_fav: peak_fav = fav_hi

        if q - last_push_q >= 3 and q >= ent_k + 3:
            if sgn > 0 and hq >= hs[q - 1] and (ent_px + peak_fav - hq) <= 0.65 * a1 and (hq - cq) >= 0.45 * max(hq - lq, 1e-5):
                push_attempts += 1; last_push_q = q
            elif sgn < 0 and lq <= ls[q - 1] and (lq - (ent_px - peak_fav)) <= 0.65 * a1 and (cq - lq) >= 0.45 * max(hq - lq, 1e-5):
                push_attempts += 1; last_push_q = q

        bad_base = (bad_base + 1) if (sgn * (cq - S_stop_base) < 0.0) else 0
        bad_m3 = (bad_m3 + 1) if (sgn * (cq - S_m3) < 0.0) else 0

        if mq >= 954:
            if not done1: ex_k1 = q + 1; done1 = True
            if not done2: ex_k2 = q + 1; done2 = True
            if not done3: ex_k3 = q + 1; done3 = True
            break

        i15_q = m15_map[(d_str, (mq - 571) // 15)]
        b15_fav = sgn * boll_forming(G["m15_sum19"][i15_q], G["m15_sq19"][i15_q], cq)
        b5_fav = sgn * b5_pos[gq]
        m1_stall = (sgn * (cq - oq) < 0.0) or (sgn * (cq - ema5_1m[gq]) < 0.0)

        if not done1:
            if bad_base >= 2: ex_k1 = q + 1; done1 = True
            elif fav >= T_m1 or (b5_fav >= 0.85 and fav > 0.30 * a15 and m1_stall): ex_k1 = q + 1; done1 = True
            elif (q - ent_k >= 20) and fav < 0.15 * a15 and (sgn * (cq - ma100_1m[gq]) < 0.0): ex_k1 = q + 1; done1 = True

        if not done2:
            if bad_base >= 2: ex_k2 = q + 1; done2 = True
            elif b5_fav >= 0.92 and b15_fav >= 0.80 and fav > 0.35 * a15 and m1_stall: ex_k2 = q + 1; done2 = True
            elif push_attempts >= 2 and (q - ent_k >= 8) and (sgn * (cq - ma20_1m[gq]) < -0.10 * a1) and (sgn * (cq - ma100_1m[gq]) < 0.0 or sgn * (cq - ema25_1m[gq]) < -0.15 * a1):
                ex_k2 = q + 1; done2 = True
            elif fav >= T_m2 and not (b5_fav >= 0.65 and b15_fav < 0.90 and sgn * (cq - ema25_1m[gq]) > 0.0):
                ex_k2 = q + 1; done2 = True

        if not done3:
            if (not m3_armed) and (fav >= 1.15 * a15):
                m3_armed = True; S_m3 = ent_px + sgn * (0.35 * a15); bad_m3 = 0
            if bad_m3 >= 2: ex_k3 = q + 1; done3 = True
            elif m3_armed:
                if (mq % 5 == 0) and (n_5m >= 1):
                    if (sgn > 0 and cq < prev5_lo and cq < ema25_1m[gq]) or (sgn < 0 and cq > prev5_hi and cq > ema25_1m[gq]):
                        ex_k3 = q + 1; done3 = True
                if (not done3) and (mq % 15 == 0) and (n_15m >= 1):
                    if (sgn > 0 and cq < prev15_lo) or (sgn < 0 and cq > prev15_hi):
                        ex_k3 = q + 1; done3 = True

        if done1 and done2 and done3:
            break
        if mq % 5 == 0:
            prev5_hi, prev5_lo = cur5_hi, cur5_lo; cur5_hi, cur5_lo = -1e18, 1e18; n_5m += 1
        if mq % 15 == 0:
            prev15_hi, prev15_lo = cur15_hi, cur15_lo; cur15_hi, cur15_lo = -1e18, 1e18; n_15m += 1

    if ex_k1 < 0: ex_k1 = L_d - 1
    if ex_k2 < 0: ex_k2 = L_d - 1
    if ex_k3 < 0: ex_k3 = L_d - 1
    return (
        (float(sgn * (cs[ex_k1] / ent_px - 1.0) * 68000.0), float(sgn * (cs[ex_k2] / ent_px - 1.0) * 68000.0), float(sgn * (cs[ex_k3] / ent_px - 1.0) * 68000.0)),
        (int(ms[ex_k1]), int(ms[ex_k2]), int(ms[ex_k3]))
    )


def process_day_chunk(days_chunk):
    out_gk, out_dt, out_tm, out_entm, out_ctx, out_ymv, out_yex, out_m15 = [], [], [], [], [], [], [], []
    o1, h1, l1, c1, m_arr = G["o1"], G["h1"], G["l1"], G["c1"], G["m_arr"]
    ma20_1m, sd20_1m, ma100_1m, sd100_1m = G["ma20_1m"], G["sd20_1m"], G["ma100_1m"], G["sd100_1m"]
    b30_roll, slp1_arr, slp5_arr, slp15_arr, slp30_arr = G["b30_roll"], G["slp1_arr"], G["slp5_arr"], G["slp15_arr"], G["slp30_arr"]
    atr1, bw5_raw, bw5_med = G["atr1"], G["bw5_raw"], G["bw5_med"]
    Dc, Dh, Dl, D_atr, d_sum19, d_sq19, d_emas_prev, d_rsi_prev = G["Dc"], G["Dh"], G["Dl"], G["D_atr"], G["d_sum19"], G["d_sq19"], G["d_emas_prev"], G["d_rsi_prev"]
    b4_atr, b4_sum19, b4_sq19, b4_n0_prev, b4_map = G["b4_atr"], G["b4_sum19"], G["b4_sq19"], G["b4_n0_prev"], G["b4_map"]
    h1_c, h1_o, h1_atr, h1_sum19, h1_sq19, h1_ma20_prev, h1_ma20_prev4, h1_n0_mid, h1_rsi14, h1_macd, h1_pat_b, h1_pat_s, h1_map = (
        G["h1_c"], G["h1_o"], G["h1_atr"], G["h1_sum19"], G["h1_sq19"], G["h1_ma20_prev"], G["h1_ma20_prev4"],
        G["h1_n0_mid"], G["h1_rsi14"], G["h1_macd"], G["h1_pat_b"], G["h1_pat_s"], G["h1_map"]
    )
    m15_h, m15_l, m15_atr, m15_sum19, m15_sq19, m15_piv_lo, m15_piv_hi, m15_rsi14, m15_macd, m15_pat_b, m15_pat_s, m15_map = (
        G["m15_h"], G["m15_l"], G["m15_atr"], G["m15_sum19"], G["m15_sq19"],
        G["m15_piv_lo"], G["m15_piv_hi"], G["m15_rsi14"], G["m15_macd"], G["m15_pat_b"], G["m15_pat_s"], G["m15_map"]
    )
    vix_prev_map, vix_chg5_map = G["vix_prev_map"], G["vix_chg5_map"]

    for d in days_chunk:
        d_i = G["d_idx_map"][d]
        if d_i < 20: continue
        idxs = G["day_groups"][d]
        L_d = len(idxs)
        if L_d < 120: continue

        ms = m_arr[idxs]; cs = c1[idxs]; hs = h1[idxs]; ls = l1[idxs]; os_ = o1[idxs]
        y_close, y_high, y_low = Dc[d_i - 1], Dh[d_i - 1], Dl[d_i - 1]
        atr_d = max(D_atr[d_i], 0.5)
        day_open = os_[0]
        gap_pct = (day_open / y_close - 1.0) * 100.0
        vix_p = vix_prev_map.get(d, 18.0); vix_c5 = vix_chg5_map.get(d, 0.0)
        d_rsi_v = float(d_rsi_prev[d_i])
        dt_int = int(d[:4]) * 10000 + int(d[5:7]) * 100 + int(d[8:10])
        is_full_1m = (d >= "2022-01-01")

        run_d_hi, run_d_lo = -1e18, 1e18
        cur_4h, f4_o, f4_h, f4_l = -1, day_open, -1e18, 1e18
        cur_1h, f1_o, f1_h, f1_l = -1, day_open, -1e18, 1e18

        for loc_k in range(L_d):
            g_k = int(idxs[loc_k])
            tm = int(ms[loc_k])
            px, hi_k, lo_k, op_k = cs[loc_k], hs[loc_k], ls[loc_k], os_[loc_k]

            prev_hi20 = float(np.max(hs[:max(1, loc_k - 5)])) if loc_k >= 20 else -1e18
            prev_lo20 = float(np.min(ls[:max(1, loc_k - 5)])) if loc_k >= 20 else 1e18
            if hi_k > run_d_hi: run_d_hi = hi_k
            if lo_k < run_d_lo: run_d_lo = lo_k

            b4_id = 0 if tm <= 810 else 1
            if b4_id != cur_4h: cur_4h, f4_o, f4_h, f4_l = b4_id, op_k, hi_k, lo_k
            else:
                if hi_k > f4_h: f4_h = hi_k
                if lo_k < f4_l: f4_l = lo_k

            b1h_id = (tm - 541) // 60
            if b1h_id != cur_1h: cur_1h, f1_o, f1_h, f1_l = b1h_id, op_k, hi_k, lo_k
            else:
                if hi_k > f1_h: f1_h = hi_k
                if lo_k < f1_l: f1_l = lo_k

            if tm < 580 or tm > 940 or loc_k < 12 or loc_k + 2 >= L_d:
                continue
            if tm % 5 != 0:  # A12: decide only at 5-minute closes, every year (A11 used every minute from 2022, every 2nd before)
                continue

            a1 = atr1[g_k]
            pat1_b, pat1_s = candle_rev_score(os_[loc_k - 1], hs[loc_k - 1], ls[loc_k - 1], cs[loc_k - 1], op_k, hi_k, lo_k, px)
            fail_up15, fail_dn15 = count_failed_pushes(hs[max(0, loc_k - 15):loc_k + 1], ls[max(0, loc_k - 15):loc_k + 1], cs[max(0, loc_k - 15):loc_k + 1], a1)

            m1_mid, s1_v = ma20_1m[g_k], sd20_1m[g_k]
            mid_hold1 = 1.0 if (px > m1_mid and np.min(ls[loc_k - 3:loc_k + 1]) <= m1_mid + 0.25 * s1_v and np.min(cs[loc_k - 2:loc_k + 1]) >= m1_mid - 0.15 * s1_v) else (
                       -1.0 if (px < m1_mid and np.max(hs[loc_k - 3:loc_k + 1]) >= m1_mid - 0.25 * s1_v and np.max(cs[loc_k - 2:loc_k + 1]) <= m1_mid + 0.15 * s1_v) else 0.0)
            m5_mid, s5_v = ma100_1m[g_k], sd100_1m[g_k]
            mid_hold5 = 1.0 if (px > m5_mid and np.min(ls[max(0, loc_k - 9):loc_k + 1]) <= m5_mid + 0.25 * s5_v and px >= m5_mid) else (
                       -1.0 if (px < m5_mid and np.max(hs[max(0, loc_k - 9):loc_k + 1]) >= m5_mid - 0.25 * s5_v and px <= m5_mid) else 0.0)

            i15 = m15_map[(d, (tm - 571) // 15)]
            i1h = h1_map[(d, b1h_id)]
            i4h = b4_map[(d, b4_id)]
            b15p = boll_forming(m15_sum19[i15], m15_sq19[i15], px)
            b30p = float(b30_roll[g_k])
            b60p = boll_forming(h1_sum19[i1h], h1_sq19[i1h], px)
            b240p = boll_forming(b4_sum19[i4h], b4_sq19[i4h], px)
            bdp = boll_forming(d_sum19[d_i], d_sq19[d_i], px)
            htf_dn = float(sum(1 for v in (b15p, b60p, b240p, bdp) if v <= -0.70))
            htf_up = float(sum(1 for v in (b15p, b60p, b240p, bdp) if v >= 0.70))

            pat15_b = float(m15_pat_b[i15 - 1]) if i15 >= 1 else 0.0
            pat15_s = float(m15_pat_s[i15 - 1]) if i15 >= 1 else 0.0
            pat60_b = float(h1_pat_b[i1h - 1]) if i1h >= 1 else 0.0
            pat60_s = float(h1_pat_s[i1h - 1]) if i1h >= 1 else 0.0
            rsi15_v = float(m15_rsi14[i15 - 1]) if i15 >= 1 else 0.0
            rsi60_v = float(h1_rsi14[i1h - 1]) if i1h >= 1 else 0.0
            macd15_v = float(m15_macd[i15 - 1]) if i15 >= 1 else 0.0
            macd60_v = float(h1_macd[i1h - 1]) if i1h >= 1 else 0.0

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
                if h1_c[i1h - 1] < h1_o[i1h - 1] and (px - f1_o) >= 0.15 * max(h1_atr[i1h], 0.1): h1_flip = 1.0
                elif h1_c[i1h - 1] > h1_o[i1h - 1] and (f1_o - px) >= 0.15 * max(h1_atr[i1h], 0.1): h1_flip = -1.0
            n0_1h_norm = (float(h1_n0_mid[i1h - 1]) - 50.0) / 25.0 if i1h >= 1 else 0.0
            n0_4h_norm = (float(b4_n0_prev[i4h]) - 50.0) / 25.0

            a15 = max(m15_atr[i15], 0.15)
            hi_end = max(0, i15 - 1); lo_start = max(0, hi_end - 52)
            sup_cands = [m15_l[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_lo[z] and m15_l[z] < px]
            res_cands = [m15_h[z] for z in range(lo_start, max(0, hi_end - 1)) if m15_piv_hi[z] and m15_h[z] > px]
            if y_low < px: sup_cands.append(y_low)
            if y_high > px: res_cands.append(y_high)
            if prev_lo20 < px: sup_cands.append(prev_lo20)
            if prev_hi20 > px: res_cands.append(prev_hi20)
            dist_sup15 = float(min(10.0, (px - max(sup_cands)) / a15)) if sup_cands else 10.0
            dist_res15 = float(min(10.0, (min(res_cands) - px) / a15)) if res_cands else 10.0
            bw5_r = float(np.clip(bw5_raw[g_k] / bw5_med[g_k], 0.2, 5.0))

            # Momentum speed & acceleration (replay note: "momentum speed")
            roc3 = (px - cs[loc_k - 3]) / a1
            roc10 = (px - cs[loc_k - 10]) / a1
            speed3 = float(np.clip(roc3, -6.0, 6.0))
            accel3_10 = float(np.clip(roc3 - 0.3 * roc10, -6.0, 6.0))

            frac_day = (tm - 570.0) / 390.0
            tod_sin, tod_cos = math.sin(2.0 * math.pi * frac_day), math.cos(2.0 * math.pi * frac_day)

            ent_k = loc_k + 1; ent_m = int(ms[ent_k]); ent_px = cs[ent_k]
            j15 = min(int(np.searchsorted(ms, min(ent_m + 15, 955), side="left")), L_d - 1)
            mv_15 = float((cs[j15] / ent_px - 1.0) * 68000.0)

            up_mvs, up_exs = sim_3_exit_styles(+1.0, loc_k, ent_k, L_d, idxs, ms, os_, hs, ls, cs, a1, a15, dist_res15, d)
            dn_mvs, dn_exs = sim_3_exit_styles(-1.0, loc_k, ent_k, L_d, idxs, ms, os_, hs, ls, cs, a1, a15, dist_sup15, d)

            out_gk.append(g_k); out_dt.append(dt_int); out_tm.append(tm); out_entm.append(ent_m)
            out_ctx.append((
                b15p, b30p, b60p, b240p, bdp, htf_dn, htf_up,
                float(slp1_arr[g_k]), float(slp5_arr[g_k]), float(slp15_arr[g_k]), float(slp30_arr[g_k]),
                rsi15_v, rsi60_v, d_rsi_v, macd15_v, macd60_v, speed3, accel3_10,
                pat1_b, pat1_s, pat15_b, pat15_s, pat60_b, pat60_s,
                fail_up15, fail_dn15, mid_hold1, mid_hold5,
                d_stack, h1_slp, h1_vs_ma, d_push, d_ltail, d_utail,
                h4_push, h4_ltail, h4_utail, h1_flip, n0_1h_norm, n0_4h_norm,
                dist_sup15, dist_res15, bw5_r, (vix_p - 18.0) / 8.0, vix_c5, gap_pct, tod_sin, tod_cos
            ))
            out_ymv.append((*up_mvs, *dn_mvs))
            out_yex.append((*up_exs, *dn_exs))
            out_m15.append(mv_15)

    return (
        np.array(out_gk, np.int32), np.array(out_dt, np.int32), np.array(out_tm, np.int16), np.array(out_entm, np.int16),
        np.array(out_ctx, np.float32), np.array(out_ymv, np.float32), np.array(out_yex, np.int16), np.array(out_m15, np.float32)
    )


def extract_atm_day(args):
    day, dte_tag, folder = args
    p = os.path.join(folder, f"{day}.parquet")
    if not os.path.exists(p): return []
    df = pd.read_parquet(p, columns=["minute", "right", "K", "bid", "ask"])
    df = df[(df["minute"] >= 575) & (df["minute"] <= 958)]
    if not len(df): return []
    m0 = df[df["minute"].isin([585, 630, 720, 810, 900])]
    if not len(m0): m0 = df.iloc[:200]
    piv = m0.pivot_table(index=["minute", "K"], columns="right", values="ask", aggfunc="first")
    if "C" not in piv.columns or "P" not in piv.columns: return []
    piv = piv.dropna()
    if not len(piv): return []
    piv["diff"] = (piv["C"] - piv["P"]).abs()
    atm_ks = piv.groupby(level=0)["diff"].idxmin().apply(lambda x: x[1] if isinstance(x, tuple) else np.nan).dropna()
    if not len(atm_ks): return []
    k_lo, k_hi = float(atm_ks.min()) - 12.0, float(atm_ks.max()) + 12.0
    sub = df[(df["K"] >= k_lo) & (df["K"] <= k_hi)].copy()
    sub["date"] = day; sub["dte"] = np.int8(dte_tag); sub["minute"] = sub["minute"].astype(np.int16)
    sub["is_call"] = (sub["right"] == "C").astype(np.int8)
    sub["K"] = sub["K"].astype(np.float32); sub["bid"] = sub["bid"].astype(np.float32); sub["ask"] = sub["ask"].astype(np.float32)
    return sub[["date", "dte", "minute", "is_call", "K", "bid", "ask"]].drop_duplicates(["date", "dte", "minute", "is_call", "K"])


def main():
    t0 = time.time()
    mfiles = sorted(glob.glob(os.path.join(M1_DIR, "*.parquet")))
    mfiles = [f for f in mfiles if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
    print(f"[A12 Prep] Loading {len(mfiles)} monthly SPY 1m parquets (with volume)...", flush=True)
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in mfiles], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"])
    raw["date"] = ts.dt.strftime("%Y-%m-%d")
    raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    rth = raw[(raw["date"] < CUTOFF_SEALED) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)

    day_bars = rth.groupby("date", sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size"))
    day_bars = day_bars[day_bars["n"] >= 180].copy()
    valid_dates = list(day_bars.index)
    d_idx_map = {d: i for i, d in enumerate(valid_dates)}
    rth = rth[rth["date"].isin(d_idx_map)].copy().reset_index(drop=True)

    vx = pd.read_csv(VIX_CSV)
    vx["date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    vx = vx.sort_values("date").drop_duplicates("date").set_index("date")
    vx_aligned = vx["CLOSE"].reindex(valid_dates).ffill().bfill()
    vx_prev = vx_aligned.shift(1).bfill()
    G["vix_prev_map"] = vx_prev.to_dict()
    G["vix_chg5_map"] = ((vx_prev - vx_prev.shift(5).bfill()) / 5.0).to_dict()

    Dc, Dh, Dl = day_bars["c"].to_numpy(np.float64), day_bars["h"].to_numpy(np.float64), day_bars["l"].to_numpy(np.float64)
    Dc_s = pd.Series(Dc)
    G.update(
        valid_dates=valid_dates, d_idx_map=d_idx_map, Dc=Dc, Dh=Dh, Dl=Dl,
        D_atr=pd.Series(Dh - Dl).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy(),
        d_sum19=Dc_s.rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        d_sq19=(Dc_s ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        d_emas_prev={L: Dc_s.ewm(span=L, adjust=False).mean().shift(1).to_numpy() for L in (8, 20, 60, 120, 250)},
        d_rsi_prev=pd.Series(calc_rsi(Dc, 6)).shift(1).bfill().to_numpy(),
    )

    rth["b4h"] = np.where(rth["m"] <= 810, 0, 1)
    b4 = rth.groupby(["date", "b4h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b4_c, b4_h, b4_l = b4["c"].to_numpy(np.float64), b4["h"].to_numpy(np.float64), b4["l"].to_numpy(np.float64)
    G.update(
        b4_atr=pd.Series(b4_h - b4_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy(),
        b4_sum19=pd.Series(b4_c).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        b4_sq19=pd.Series(b4_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        b4_n0_prev=pd.Series(calc_new0(b4_h, b4_l, b4_c)).shift(1).bfill().to_numpy(),
        b4_map={idx: i for i, idx in enumerate(b4.index)},
    )

    rth["b1h"] = ((rth["m"] - 541) // 60).astype(np.int8)
    b1h = rth.groupby(["date", "b1h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    h1_c, h1_h, h1_l, h1_o = b1h["c"].to_numpy(np.float64), b1h["h"].to_numpy(np.float64), b1h["l"].to_numpy(np.float64), b1h["o"].to_numpy(np.float64)
    h1_atr = pd.Series(h1_h - h1_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    h1_pat_b, h1_pat_s = np.zeros(len(b1h), np.float32), np.zeros(len(b1h), np.float32)
    for k in range(1, len(b1h)):
        h1_pat_b[k], h1_pat_s[k] = candle_rev_score(h1_o[k-1], h1_h[k-1], h1_l[k-1], h1_c[k-1], h1_o[k], h1_h[k], h1_l[k], h1_c[k])
    G.update(
        h1_c=h1_c, h1_o=h1_o, h1_atr=h1_atr,
        h1_sum19=pd.Series(h1_c).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        h1_sq19=pd.Series(h1_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        h1_ma20_prev=pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(1).to_numpy(),
        h1_ma20_prev4=pd.Series(h1_c).rolling(20, min_periods=10).mean().shift(4).to_numpy(),
        h1_n0_mid=calc_new0(h1_h, h1_l, h1_c),
        h1_rsi14=calc_rsi(h1_c, 14), h1_macd=calc_macd_hist(h1_c, h1_atr),
        h1_pat_b=h1_pat_b, h1_pat_s=h1_pat_s, h1_map={idx: i for i, idx in enumerate(b1h.index)},
    )

    rth["b15"] = ((rth["m"] - 571) // 15).astype(np.int8)
    b15 = rth.groupby(["date", "b15"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    m15_c, m15_h, m15_l, m15_o = b15["c"].to_numpy(np.float64), b15["h"].to_numpy(np.float64), b15["l"].to_numpy(np.float64), b15["o"].to_numpy(np.float64)
    m15_atr = pd.Series(m15_h - m15_l).rolling(14, min_periods=5).mean().shift(1).bfill().to_numpy()
    m15_pat_b, m15_pat_s = np.zeros(len(b15), np.float32), np.zeros(len(b15), np.float32)
    for k in range(1, len(b15)):
        m15_pat_b[k], m15_pat_s[k] = candle_rev_score(m15_o[k-1], m15_h[k-1], m15_l[k-1], m15_c[k-1], m15_o[k], m15_h[k], m15_l[k], m15_c[k])
    m15_piv_lo, m15_piv_hi = np.zeros(len(b15), bool), np.zeros(len(b15), bool)
    for k in range(1, len(b15) - 1):
        rg = max(m15_h[k] - m15_l[k], 1e-6)
        if m15_l[k] <= m15_l[k - 1] and m15_l[k] <= m15_l[k + 1]:
            if (min(m15_o[k], m15_c[k]) - m15_l[k]) / rg >= 0.38 or np.sum(np.abs(m15_l[max(0, k - 50):k] - m15_l[k]) <= 0.25 * m15_atr[k]) >= 1:
                m15_piv_lo[k] = True
        if m15_h[k] >= m15_h[k - 1] and m15_h[k] >= m15_h[k + 1]:
            if (m15_h[k] - max(m15_o[k], m15_c[k])) / rg >= 0.38 or np.sum(np.abs(m15_h[max(0, k - 50):k] - m15_h[k]) <= 0.25 * m15_atr[k]) >= 1:
                m15_piv_hi[k] = True
    G.update(
        m15_h=m15_h, m15_l=m15_l, m15_atr=m15_atr,
        m15_sum19=pd.Series(m15_c).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        m15_sq19=pd.Series(m15_c ** 2).rolling(19, min_periods=19).sum().shift(1).to_numpy(),
        m15_piv_lo=m15_piv_lo, m15_piv_hi=m15_piv_hi,
        m15_rsi14=calc_rsi(m15_c, 14), m15_macd=calc_macd_hist(m15_c, m15_atr),
        m15_pat_b=m15_pat_b, m15_pat_s=m15_pat_s, m15_map={idx: i for i, idx in enumerate(b15.index)},
    )

    o1, h1, l1, c1 = rth["open"].to_numpy(np.float64), rth["high"].to_numpy(np.float64), rth["low"].to_numpy(np.float64), rth["close"].to_numpy(np.float64)
    v1 = np.maximum(rth["volume"].to_numpy(np.float64), 0.0)
    m_arr = rth["m"].to_numpy(np.int16)
    s_c1 = pd.Series(c1)
    ma20_1m = s_c1.rolling(20, min_periods=10).mean().to_numpy()
    sd20_1m = np.maximum(s_c1.rolling(20, min_periods=10).std(ddof=0).to_numpy(), 1e-5)
    ma100_1m = s_c1.rolling(100, min_periods=30).mean().to_numpy()
    sd100_1m = np.maximum(s_c1.rolling(100, min_periods=30).std(ddof=0).to_numpy(), 1e-5)
    ma300_1m = s_c1.rolling(300, min_periods=60).mean().to_numpy()
    sd300_1m = np.maximum(s_c1.rolling(300, min_periods=60).std(ddof=0).to_numpy(), 1e-5)
    ma600_1m = s_c1.rolling(600, min_periods=120).mean().to_numpy()
    sd600_1m = np.maximum(s_c1.rolling(600, min_periods=120).std(ddof=0).to_numpy(), 1e-5)
    ema5_1m = s_c1.ewm(span=5, adjust=False).mean().to_numpy()
    ema25_1m = s_c1.ewm(span=25, adjust=False).mean().to_numpy()
    atr1 = np.maximum(pd.Series(h1 - l1).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
    med_body20 = np.maximum(pd.Series(np.abs(c1 - o1)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
    med_vol20 = np.maximum(pd.Series(v1).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1.0)
    bw5_raw = (4.0 * sd100_1m) / np.maximum(c1, 1.0)
    bw5_med = np.maximum(pd.Series(bw5_raw).rolling(2000, min_periods=200).median().to_numpy(), 1e-6)

    b1_pos = np.clip((c1 - ma20_1m) / (2.0 * sd20_1m), -4.0, 4.0)
    b5_pos = np.clip((c1 - ma100_1m) / (2.0 * sd100_1m), -4.0, 4.0)
    b15_roll = np.clip((c1 - ma300_1m) / (2.0 * sd300_1m), -4.0, 4.0)
    b30_roll = np.clip((c1 - ma600_1m) / (2.0 * sd600_1m), -4.0, 4.0)

    # Continuous up/down/sideways midline slopes across 1m, 5m, 15m, 30m
    slp1_arr = np.clip((ma20_1m - pd.Series(ma20_1m).shift(5).bfill().to_numpy()) / sd20_1m, -4.0, 4.0)
    slp5_arr = np.clip((ma100_1m - pd.Series(ma100_1m).shift(25).bfill().to_numpy()) / sd100_1m, -4.0, 4.0)
    slp15_arr = np.clip((ma300_1m - pd.Series(ma300_1m).shift(75).bfill().to_numpy()) / sd300_1m, -4.0, 4.0)
    slp30_arr = np.clip((ma600_1m - pd.Series(ma600_1m).shift(150).bfill().to_numpy()) / sd600_1m, -4.0, 4.0)

    # Causal within-day session VWAP
    tp_vol = ((h1 + l1 + c1) / 3.0) * v1
    rth["tpv"] = tp_vol
    cum_tpv = rth.groupby("date", sort=False)["tpv"].cumsum().to_numpy()
    cum_vol = rth.groupby("date", sort=False)["volume"].cumsum().to_numpy(np.float64)
    vwap_arr = np.where(cum_vol > 0, cum_tpv / np.maximum(cum_vol, 1.0), c1)

    rsi6_1m = calc_rsi(c1, 6)
    macd1m = calc_macd_hist(c1, atr1, 12, 26, 9)
    rsi6_5m = calc_rsi(c1, 30)          # 6x 5m bars
    macd5m = calc_macd_hist(c1, 2.2 * atr1, 60, 130, 45)

    rng1 = np.maximum(h1 - l1, 1e-5)
    X1m = np.column_stack([
        (c1 - o1) / rng1,
        (h1 - np.maximum(o1, c1)) / rng1,
        (np.minimum(o1, c1) - l1) / rng1,
        np.clip(np.abs(c1 - o1) / med_body20, 0.0, 6.0),
        np.clip(np.log1p(v1 / med_vol20), 0.0, 4.0),
        b1_pos,
        b5_pos,
        rsi6_1m,
        macd1m,
        np.clip((c1 - vwap_arr) / (3.0 * atr1), -5.0, 5.0),
        np.clip((c1 - ma20_1m) / atr1, -6.0, 6.0),
        np.clip((h1 - l1) / atr1, 0.0, 6.0),
    ]).astype(np.float16)

    o5 = pd.Series(o1).shift(4).bfill().to_numpy()
    h5 = pd.Series(h1).rolling(5, min_periods=1).max().to_numpy()
    l5 = pd.Series(l1).rolling(5, min_periods=1).min().to_numpy()
    v5 = pd.Series(v1).rolling(5, min_periods=1).sum().to_numpy()
    med_v5 = np.maximum(pd.Series(v5).rolling(100, min_periods=20).median().shift(5).bfill().to_numpy(), 1.0)
    rng5 = np.maximum(h5 - l5, 1e-5)
    c_prev5 = s_c1.shift(5).bfill().to_numpy()
    X5m = np.column_stack([
        (c1 - o5) / rng5,
        (h5 - np.maximum(o5, c1)) / rng5,
        (np.minimum(o5, c1) - l5) / rng5,
        np.clip(np.log1p(v5 / med_v5), 0.0, 4.0),
        b5_pos,
        b15_roll,
        b30_roll,
        rsi6_5m,
        macd5m,
        np.clip((c1 - c_prev5) / (2.2 * atr1), -5.0, 5.0),
    ]).astype(np.float16)

    day_groups = rth.groupby("date", sort=True).indices
    day_start_rth = np.zeros(len(rth), dtype=np.int32)
    for d, idxs in day_groups.items():
        day_start_rth[idxs] = int(idxs[0])

    G.update(
        o1=o1, h1=h1, l1=l1, c1=c1, m_arr=m_arr,
        ma20_1m=ma20_1m, sd20_1m=sd20_1m, ma100_1m=ma100_1m, sd100_1m=sd100_1m,
        b30_roll=b30_roll, slp1_arr=slp1_arr, slp5_arr=slp5_arr, slp15_arr=slp15_arr, slp30_arr=slp30_arr,
        ema5_1m=ema5_1m, ema25_1m=ema25_1m, atr1=atr1,
        bw5_raw=bw5_raw, bw5_med=bw5_med, b5_pos=b5_pos, day_groups=day_groups,
    )

    target_days = [d for d in valid_dates if "2018-12-03" <= d < CUTOFF_SEALED]
    chunks = [target_days[i::18] for i in range(18)]
    print(f"[A12 Prep] Extracting 48-context + 3-exit-style trajectories across {len(target_days)} days (3 fork workers)...", flush=True)
    ctx_mp = mp.get_context("fork")
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx_mp) as ex:
        res_parts = list(ex.map(process_day_chunk, chunks))

    dec_gk = np.concatenate([p[0] for p in res_parts])
    dec_dt = np.concatenate([p[1] for p in res_parts])
    dec_tm = np.concatenate([p[2] for p in res_parts])
    dec_entm = np.concatenate([p[3] for p in res_parts])
    Xctx = np.concatenate([p[4] for p in res_parts])
    Y_moves = np.concatenate([p[5] for p in res_parts])
    Y_exm = np.concatenate([p[6] for p in res_parts])
    mv_15m = np.concatenate([p[7] for p in res_parts])

    order = np.lexsort((dec_tm, dec_dt))
    dec_gk, dec_dt, dec_tm, dec_entm = dec_gk[order], dec_dt[order], dec_tm[order], dec_entm[order]
    Xctx, Y_moves, Y_exm, mv_15m = Xctx[order], Y_moves[order], Y_exm[order], mv_15m[order]

    npz_p = os.path.join(OUT_DIR, f"ag_a16_{SYM}.npz")
    np.savez_compressed(
        npz_p,
        X1m=X1m, X5m=X5m, day_start_rth=day_start_rth,
        dec_gk=dec_gk, dec_dt=dec_dt, dec_tm=dec_tm, dec_entm=dec_entm,
        Xctx=Xctx, Y_moves=Y_moves, Y_exm=Y_exm, mv_15m=mv_15m,
    )
    print(f"[A12 Prep] Saved {npz_p}: N_dec={len(dec_gk):,}, X1m={X1m.shape}, X5m={X5m.shape}, Xctx={Xctx.shape}, size={os.path.getsize(npz_p)/1e6:.2f} MB [{time.time()-t0:.1f}s]", flush=True)

    return  # A12 reuses ag_a11_fold5_atm_quotes.parquet (same days, same quotes)
    d0_files = sorted(os.path.basename(x)[:-8] for x in glob.glob(os.path.join(D0_DIR, "*.parquet")))
    d0_files = [d for d in d0_files if "2025-11-01" <= d < CUTOFF_SEALED]
    tasks = [(d, 0, D0_DIR) for d in d0_files] + [(d, 1, D1_DIR) for d in d0_files]
    q_parts = []
    with ProcessPoolExecutor(max_workers=2) as ex:
        for q_res in ex.map(extract_atm_day, tasks, chunksize=16):
            if len(q_res): q_parts.append(q_res)
    q_out = pd.concat(q_parts, ignore_index=True)
    qp = os.path.join(OUT_DIR, "ag_a11_fold5_atm_quotes.parquet")
    q_out.to_parquet(qp, index=False, compression="zstd")
    print(f"[A12 Prep] Saved {qp}: rows={len(q_out):,}, size={os.path.getsize(qp)/1e6:.2f} MB [total {time.time()-t0:.1f}s]", flush=True)


if __name__ == "__main__":
    main()
