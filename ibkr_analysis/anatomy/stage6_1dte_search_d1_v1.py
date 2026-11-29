"""
Stage 6: Systematic SPY 1-Trading-Day DTE Strategy Search (Layer 1-9 + MTF 1m..1d + Owner Reversal Rule).
STRICTLY DESIGN SET ONLY: D1 = 2022-01-03 .. 2023-12-29 (physically loads ONLY D1 cache!).
Sealed OOS (2024-2025) is NEVER loaded or touched in this script.

Execution: OPRA-calibrated 1-DTE costs (base OPRA_mean = $0.015/side + $0.70/leg comm = $4.40/trade 1-leg,
$8.80/trade 2-leg). Conservative trade-bar stops (HIGH for short, LOW for long) and TPs (CLOSE), filled at s+1.
"""
from __future__ import annotations

import json
import os
import time
import numpy as np
import pandas as pd

CACHE_DIR = r"D:\0dte\ibkr_analysis\anatomy\stage6_1dte_cache_v1"
OUT_DIR = r"D:\0dte\ibkr_analysis\anatomy\stage6_1dte_out_v1"

M0 = 570
NM = 390
HALF_SPREAD = 0.015   # OPRA_mean: $0.030 round-trip spread ($3.00/contract)
COMM_1LEG = 1.40      # $0.70 * 2 sides
COMM_2LEG = 2.80      # $0.70 * 4 sides


def build_opt_lookup(opt_df: pd.DataFrame):
    """Build fast dict[(exp_dy, dy, right, strike)] -> (hi[390], lo[390], cl[390])."""
    t0 = time.time()
    out = {}
    for (ed, dy, r, k), g in opt_df.groupby(["exp_dy", "dy", "right", "strike"], sort=False):
        hi = np.full(NM, np.nan, dtype=np.float32)
        lo = np.full(NM, np.nan, dtype=np.float32)
        cl = np.full(NM, np.nan, dtype=np.float32)
        offs = g["m"].to_numpy(dtype=np.int32) - M0
        ok = (offs >= 0) & (offs < NM)
        hi[offs[ok]] = g["high"].to_numpy(dtype=np.float32)[ok]
        lo[offs[ok]] = g["low"].to_numpy(dtype=np.float32)[ok]
        cl[offs[ok]] = g["close"].to_numpy(dtype=np.float32)[ok]
        out[(int(ed), int(dy), str(r), int(k))] = (hi, lo, cl)
    print(f"Indexed {len(out):,} (exp, day, right, strike) 1-DTE series in {time.time()-t0:.1f}s", flush=True)
    return out


def get_px_causal(opt_map, ed: int, dy: int, right: str, k: int, m_target: int, max_fwd: int = 2, max_bwd: int = 0):
    """Causal price lookup: search m_target..m_target+max_fwd (or backward <= m_target ONLY when max_bwd>0 for quote observation)."""
    arrs = opt_map.get((ed, dy, right, k))
    if arrs is None:
        return None
    hi, lo, cl = arrs
    for dt in range(max_fwd + 1):
        ix = (m_target + dt) - M0
        if 0 <= ix < NM and np.isfinite(cl[ix]) and cl[ix] > 0:
            return float(cl[ix]), m_target + dt
    for dt in range(1, max_bwd + 1):
        ix = (m_target - dt) - M0
        if 0 <= ix < NM and np.isfinite(cl[ix]) and cl[ix] > 0:
            return float(cl[ix]), m_target - dt
    return None


def sim_1dte_1leg(opt_map, dy: int, next_dy: int, k: int, m_sig: int, right: str, side_short: bool,
                  exit_day: int, m_exit: int, stop_mult: float | None = None, tp_mult: float | None = None,
                  half_spread: float = HALF_SPREAD, delay: int = 0):
    """Simulate 1-leg 1DTE option (short or long), entry at m_sig+1 on `dy`, exit at `m_exit` on `exit_day` (dy or next_dy)."""
    ent = get_px_causal(opt_map, next_dy, dy, right, k, m_sig + 1 + delay, max_fwd=2)
    if ent is None:
        return None
    ent_mid, m_ent = ent
    if ent_mid < 0.10 or ent_mid > 30.0:
        return None
    ent_px = (ent_mid - half_spread) if side_short else (ent_mid + half_spread)
    if ent_px < 0.05:
        return None

    # Optional causal intraday L9 stop/TP monitoring across entry day (and exit day if overnight)
    ex_dy_act = exit_day
    m_ex_act = m_exit
    reason = "time"
    if stop_mult is not None or tp_mult is not None:
        stop_lvl = (ent_px * stop_mult) if (stop_mult is not None) else (1e9 if side_short else -1.0)
        tp_lvl = (ent_px * tp_mult) if (tp_mult is not None) else (-1.0 if side_short else 1e9)
        legs_to_scan = [(dy, m_ent + 1, 959 if exit_day == next_dy else m_exit)]
        if exit_day == next_dy:
            legs_to_scan.append((next_dy, 571, m_exit))
        stopped_or_tp = False
        for scan_dy, s0, s1 in legs_to_scan:
            arrs = opt_map.get((next_dy, scan_dy, right, k))
            if arrs is None:
                continue
            hi_a, lo_a, cl_a = arrs
            for s in range(s0, s1):
                ix = s - M0
                if ix < 0 or ix >= NM:
                    continue
                cs = float(cl_a[ix])
                if not np.isfinite(cs) or cs <= 0:
                    continue
                if side_short:
                    hs = float(hi_a[ix]) if np.isfinite(hi_a[ix]) else cs
                    if hs + half_spread >= stop_lvl:
                        ex_dy_act, m_ex_act, reason, stopped_or_tp = scan_dy, min(s + 1, s1), "stop", True
                        break
                    if cs + half_spread <= tp_lvl:
                        ex_dy_act, m_ex_act, reason, stopped_or_tp = scan_dy, min(s + 1, s1), "tp", True
                        break
                else:
                    ls = float(lo_a[ix]) if np.isfinite(lo_a[ix]) else cs
                    if ls - half_spread <= stop_lvl:
                        ex_dy_act, m_ex_act, reason, stopped_or_tp = scan_dy, min(s + 1, s1), "stop", True
                        break
                    if cs - half_spread >= tp_lvl:
                        ex_dy_act, m_ex_act, reason, stopped_or_tp = scan_dy, min(s + 1, s1), "tp", True
                        break
            if stopped_or_tp:
                break

    ex = get_px_causal(opt_map, next_dy, ex_dy_act, right, k, m_ex_act, max_fwd=3, max_bwd=2)
    if ex is None:
        return None
    ex_mid, _ = ex
    ex_px = (ex_mid + half_spread) if side_short else max(0.0, ex_mid - half_spread)
    pnl = ((ent_px - ex_px) if side_short else (ex_px - ent_px)) * 100.0 - COMM_1LEG
    mid_pnl = ((ent_mid - ex_mid) if side_short else (ex_mid - ent_mid)) * 100.0
    denom = max(ent_px * 100.0 * ((stop_mult - 1.0) if (side_short and stop_mult) else (1.5 if side_short else 1.0)), 100.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def sim_1dte_2leg(opt_map, dy: int, next_dy: int, legs: list[tuple[str, int, int]], m_sig: int,
                  exit_day: int, m_exit: int, half_spread: float = HALF_SPREAD, delay: int = 0):
    """legs: list of (right, strike, sign) where sign=+1 for LONG leg, -1 for SHORT leg."""
    ent_net = 0.0
    ent_mid_net = 0.0
    ex_net = 0.0
    ex_mid_net = 0.0
    for r, k, sgn in legs:
        e = get_px_causal(opt_map, next_dy, dy, r, k, m_sig + 1 + delay, max_fwd=2)
        x = get_px_causal(opt_map, next_dy, exit_day, r, k, m_exit, max_fwd=3, max_bwd=2)
        if e is None or x is None:
            return None
        em, xm = e[0], x[0]
        if em < 0.05:
            return None
        epx = (em + half_spread) if sgn > 0 else max(0.0, em - half_spread)
        xpx = max(0.0, xm - half_spread) if sgn > 0 else (xm + half_spread)
        ent_net += sgn * epx
        ent_mid_net += sgn * em
        ex_net += sgn * xpx
        ex_mid_net += sgn * xm
    pnl = (ex_net - ent_net) * 100.0 - COMM_2LEG
    mid_pnl = (ex_mid_net - ent_mid_net) * 100.0
    denom = max(abs(ent_net) * 100.0, 150.0)
    return pnl, mid_pnl, denom, abs(ent_net) * 100.0, "time"


def summarize_d1(trades: list[tuple], rng: np.random.Generator) -> dict:
    n = len(trades)
    if n < 20:
        return {"n": n, "pass": False}
    pnls = np.array([t[1] for t in trades], dtype=np.float64)
    mids = np.array([t[2] for t in trades], dtype=np.float64)
    denoms = np.array([t[3] for t in trades], dtype=np.float64)
    rets = pnls / denoms * 100.0
    dates = [t[0] for t in trades]
    yrs = np.array([int(d[:4]) for d in dates])
    qtrs = np.array([f"{d[:4]}Q{(int(d[5:7])-1)//3+1}" for d in dates])
    reasons = [t[5] for t in trades]

    mean_usd = float(pnls.mean())
    mid_usd = float(mids.mean())
    win = float((pnls > 0).mean())
    st_r = sum(1 for r in reasons if r == "stop") / n
    tp_r = sum(1 for r in reasons if r == "tp") / n
    worst = float(pnls.min())
    ex2 = float(np.sort(pnls)[:-2].mean()) if n > 5 else mean_usd

    B, blk = 1000, 5
    n_blk = (n + blk - 1) // blk
    starts = rng.integers(0, n, size=(B, n_blk))
    samp = ((starts[:, :, None] + np.arange(blk)[None, None, :]) % n).reshape(B, -1)[:, :n]
    lo95_usd = float(np.percentile(pnls[samp].mean(axis=1), 5.0))
    lo95_ret = float(np.percentile(rets[samp].mean(axis=1), 5.0))

    by_yr = {}
    yrs_pos = 0
    for y in (2022, 2023):
        mk = yrs == y
        if mk.any():
            s = float(pnls[mk].sum())
            by_yr[str(y)] = {"n": int(mk.sum()), "mean": round(float(pnls[mk].mean()), 2), "sum": round(s, 1)}
            if s > 0:
                yrs_pos += 1
    q_pos = sum(1 for q in np.unique(qtrs) if pnls[qtrs == q].sum() > 0)
    q_tot = len(np.unique(qtrs))
    passed = (n >= 60 and mean_usd > 0 and lo95_usd > 0 and ex2 > 0 and yrs_pos == 2)
    return {
        "n": n, "win": round(win, 3), "stop_r": round(st_r, 2), "tp_r": round(tp_r, 2),
        "mean_usd": round(mean_usd, 2), "lo95_usd": round(lo95_usd, 2),
        "mid_usd": round(mid_usd, 2), "cost_usd": round(mid_usd - mean_usd, 2),
        "ex2_usd": round(ex2, 2), "ret_pct": round(float(rets.mean()), 2),
        "lo95_ret": round(lo95_ret, 2), "worst_usd": round(worst, 1),
        "yrs_pos": f"{yrs_pos}/2", "qtrs_pos": f"{q_pos}/{q_tot}",
        "by_yr": by_yr, "pass": bool(passed),
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("=== Stage 6: SPY 1-DTE Strategy Search [STRICTLY D1 = 2022-2023 ONLY] ===", flush=True)

    sp = pd.read_parquet(os.path.join(CACHE_DIR, "mtf_stock_D1_2022_2023.parquet"))
    opt_df = pd.read_parquet(os.path.join(CACHE_DIR, "opt_1dte_D1_2022_2023.parquet"))
    opt_map = build_opt_lookup(opt_df)
    del opt_df

    cols = [c for c in sp.columns if c not in ("d",)]
    day_data = {}
    day_list = []
    for d, g in sp.groupby("d", sort=True):
        day_list.append(d)
        day_data[d] = {c: g[c].to_numpy() for c in cols}
    del sp
    print(f"Loaded D1 stock days: {len(day_list)} ({day_list[0]} .. {day_list[-1]}) in {time.time()-t0:.1f}s", flush=True)

    # Precompute 1DTE ATM straddle price at m=949 (15:50) for Layer 4 IV richness!
    eod_strad_pct = {}
    for d in day_list:
        dd = day_data[d]
        pos = int(np.searchsorted(dd["m"], 949))
        if pos >= len(dd["m"]) or dd["m"][pos] != 949:
            continue
        dy, ndy = int(dd["dy"][pos]), int(dd["next_dy"][pos])
        spot = float(dd["close"][pos])
        k0 = int(np.floor(spot + 0.5))
        qc = get_px_causal(opt_map, ndy, dy, "C", k0, 949, max_fwd=0, max_bwd=2)
        qp = get_px_causal(opt_map, ndy, dy, "P", k0, 949, max_fwd=0, max_bwd=2)
        if qc and qp:
            eod_strad_pct[d] = (qc[0] + qp[0]) / spot * 100.0

    rng = np.random.default_rng(20261124)
    results = []

    def rec(fam, name, trades):
        st = summarize_d1(trades, rng)
        st["family"] = fam
        st["name"] = name
        results.append(st)

    # =========================================================================
    # FAMILY 1 & 2: OVERNIGHT 1-DTE (Enter 15:50 -> Exit Next 09:35 / 10:00 / 11:00 / 15:50)
    # =========================================================================
    print("\n--- Running F1 (Overnight Short 1DTE VRP) & F2 (Overnight Long 1DTE Directional) ---", flush=True)
    eod_filters = {
        "ALL":             lambda d, dd, i: True,
        "NON_MACRO":       lambda d, dd, i: dd["is_cpinfp_tmrw"][i] == 0 and dd["is_fomc_tmrw"][i] == 0,
        "UP200":           lambda d, dd, i: dd["above200_eod"][i] == 1,
        "UP200_NON_MACRO": lambda d, dd, i: dd["above200_eod"][i] == 1 and dd["is_cpinfp_tmrw"][i] == 0 and dd["is_fomc_tmrw"][i] == 0,
        "BEAR_DN200":      lambda d, dd, i: dd["above200_eod"][i] == 0,
        "WEEKDAY":         lambda d, dd, i: dd["cal_dte"][i] == 1 and dd["is_cpinfp_tmrw"][i] == 0,
        "WEEKEND_FRI":     lambda d, dd, i: dd["cal_dte"][i] >= 3,
        "DIP_EOD_DN40":    lambda d, dd, i: dd["eod_ret_bp"][i] < -40 and dd["is_cpinfp_tmrw"][i] == 0,
        "UP200_DIP":       lambda d, dd, i: dd["above200_eod"][i] == 1 and (dd["eod_ret_bp"][i] < -30 or dd["cumrsi2_eod"][i] < 60),
        "RALLY_EOD_UP40":  lambda d, dd, i: dd["eod_ret_bp"][i] > 40 and dd["is_cpinfp_tmrw"][i] == 0,
        "IV_RICH_ON":      lambda d, dd, i: d in eod_strad_pct and np.isfinite(dd["on_rv10_pct"][i]) and dd["on_rv10_pct"][i] > 0.05 and (eod_strad_pct[d] / dd["on_rv10_pct"][i] > 2.2) and dd["is_cpinfp_tmrw"][i] == 0,
        "IV_CHEAP_ON":     lambda d, dd, i: d in eod_strad_pct and np.isfinite(dd["on_rv10_pct"][i]) and dd["on_rv10_pct"][i] > 0.05 and (eod_strad_pct[d] / dd["on_rv10_pct"][i] < 1.8),
        "ANTI_TOP_15m1h":  lambda d, dd, i: dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80 and dd["is_cpinfp_tmrw"][i] == 0,
        "MTF_OVERSOLD":    lambda d, dd, i: (dd["osc_15m"][i] < 30 or dd["osc_1h"][i] < 30 or dd["r6_1h"][i] < 35) and dd["is_cpinfp_tmrw"][i] == 0,
        "MTF_OVERBOUGHT":  lambda d, dd, i: (dd["osc_15m"][i] > 70 or dd["osc_1h"][i] > 70) and dd["is_cpinfp_tmrw"][i] == 0,
        "VIX_GE18":        lambda d, dd, i: np.isfinite(dd["vix_prev"][i]) and dd["vix_prev"][i] >= 18.0 and dd["is_cpinfp_tmrw"][i] == 0,
        "VIX_LT20":        lambda d, dd, i: np.isfinite(dd["vix_prev"][i]) and dd["vix_prev"][i] < 20.0 and dd["is_cpinfp_tmrw"][i] == 0,
    }
    eod_exits = [("N0935", 575), ("N1000", 600), ("N1100", 660), ("N1550", 950)]
    eod_structs = [
        ("F1_ON_SHORT", "SH_PUT",      lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0, 949, "P", True, ndy, mx)),
        ("F1_ON_SHORT", "SH_PUT_OTM1", lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0 - 1, 949, "P", True, ndy, mx)),
        ("F1_ON_SHORT", "SH_PUT_OTM2", lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0 - 2, 949, "P", True, ndy, mx)),
        ("F1_ON_SHORT", "SH_CALL",     lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0, 949, "C", True, ndy, mx)),
        ("F1_ON_SHORT", "SH_CALL_OTM1",lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0 + 1, 949, "C", True, ndy, mx)),
        ("F1_ON_SHORT", "SH_STRAD",    lambda dy, ndy, k0, mx: sim_1dte_2leg(opt_map, dy, ndy, [("C", k0, -1), ("P", k0, -1)], 949, ndy, mx)),
        ("F1_ON_SHORT", "PUT_CS2",     lambda dy, ndy, k0, mx: sim_1dte_2leg(opt_map, dy, ndy, [("P", k0, -1), ("P", k0 - 2, 1)], 949, ndy, mx)),
        ("F1_ON_SHORT", "CALL_CS2",    lambda dy, ndy, k0, mx: sim_1dte_2leg(opt_map, dy, ndy, [("C", k0, -1), ("C", k0 + 2, 1)], 949, ndy, mx)),
        ("F2_ON_LONG",  "LONG_CALL",   lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0, 949, "C", False, ndy, mx)),
        ("F2_ON_LONG",  "LONG_PUT",    lambda dy, ndy, k0, mx: sim_1dte_1leg(opt_map, dy, ndy, k0, 949, "P", False, ndy, mx)),
        ("F2_ON_LONG",  "CALL_DS2",    lambda dy, ndy, k0, mx: sim_1dte_2leg(opt_map, dy, ndy, [("C", k0, 1), ("C", k0 + 2, -1)], 949, ndy, mx)),
        ("F2_ON_LONG",  "PUT_DS2",     lambda dy, ndy, k0, mx: sim_1dte_2leg(opt_map, dy, ndy, [("P", k0, 1), ("P", k0 - 2, -1)], 949, ndy, mx)),
    ]
    for fname, ffn in eod_filters.items():
        # Pre-filter days once
        active = []
        for d in day_list:
            dd = day_data[d]
            pos = int(np.searchsorted(dd["m"], 949))
            if pos >= len(dd["m"]) or dd["m"][pos] != 949 or dd["next_dy"][pos] <= 0:
                continue
            if ffn(d, dd, pos):
                k0 = int(np.floor(float(dd["close"][pos]) + 0.5))
                active.append((d, int(dd["dy"][pos]), int(dd["next_dy"][pos]), k0))
        if len(active) < 25:
            continue
        for fam, sname, sfn in eod_structs:
            for ex_lbl, mx in eod_exits:
                tr = []
                for d, dy, ndy, k0 in active:
                    res = sfn(dy, ndy, k0, mx)
                    if res is not None:
                        tr.append((d, res[0], res[1], res[2], res[3], res[4]))
                rec(fam, f"{fname}__{sname}_{ex_lbl}", tr)

    # =========================================================================
    # FAMILY 3: OWNER REVERSAL RULE (1m..1d + MTF Confluences) ON 1-DTE!
    # =========================================================================
    print("--- Running F3: Owner Reversal Rule (1m..1d + MTF) on 1-DTE ---", flush=True)
    rev_sigs = {}
    for tf in ("1m", "5m", "15m", "1h", "4h"):
        rev_sigs[f"REV_BOT_full_{tf}"] = (lambda t=tf: lambda dd: np.where((dd[f"done_{t}"] == 1) & (dd[f"bot_full_{t}"] == 1), 1, 0))()
        rev_sigs[f"REV_BOT_raw_{tf}"] = (lambda t=tf: lambda dd: np.where((dd[f"done_{t}"] == 1) & (dd[f"bot_raw_{t}"] == 1), 1, 0))()
        rev_sigs[f"REV_TOP_full_{tf}"] = (lambda t=tf: lambda dd: np.where((dd[f"done_{t}"] == 1) & (dd[f"top_full_{t}"] == 1), -1, 0))()
    rev_sigs["MTF_15mBot_1hR6lt35"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["r6_1h"] < 35), 1, 0)
    rev_sigs["MTF_15mBot_4hOsc35"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["osc_4h"] < 35), 1, 0)
    rev_sigs["MTF_5mBot_15mR6lt30"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["bot_raw_5m"] == 1) & (dd["r6_15m"] < 30), 1, 0)
    rev_sigs["MTF_5mReBot_15mOsc30"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["re_bot_5m"] == 1) & (dd["osc_15m"] < 30), 1, 0)
    rev_sigs["MTF_15mBot_rvol15"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["rvol_15m"] >= 1.5), 1, 0)
    rev_sigs["MTF_15mBot_bullC"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bz_15m"] < -1.5) & (dd["bull_c_15m"] == 1), 1, 0)
    rev_sigs["MTF_15mTop_1hR6gt65"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["top_full_15m"] == 1) & (dd["r6_1h"] > 65), -1, 0)
    rev_sigs["MTF_5mTop_15mR6gt70"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["top_full_5m"] == 1) & (dd["r6_15m"] > 70), -1, 0)
    rev_sigs["REV_BOT_1d_at1000"] = lambda dd: np.where((dd["m"] == 599) & (dd["bot_raw_1d"] == 1), 1, 0)

    rev_execs = [
        ("LONG_EOD",     lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, dy, 950)),
        ("LONG_N0935",   lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, ndy, 575)),
        ("LONG_N1030",   lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, ndy, 630)),
        ("SHORT_EOD",    lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "P" if s > 0 else "C", True, dy, 950, 2.0, 0.50)),
        ("SHORT_N0935",  lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "P" if s > 0 else "C", True, ndy, 575)),
        ("SHORT_N1030",  lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "P" if s > 0 else "C", True, ndy, 630)),
    ]
    for sname, sfn in rev_sigs.items():
        # Find first trigger per day in [599..945]
        ev = []
        for d in day_list:
            dd = day_data[d]
            if dd["is_fomc_today"][0] == 1 or dd["next_dy"][0] <= 0:
                continue
            sa = sfn(dd)
            m_a = dd["m"]
            hits = np.where((m_a >= 599) & (m_a <= 945) & (sa != 0))[0]
            if len(hits):
                ix = int(hits[0])
                k0 = int(np.floor(float(dd["close"][ix]) + 0.5))
                ev.append((d, int(dd["dy"][ix]), int(dd["next_dy"][ix]), k0, int(m_a[ix]), int(sa[ix])))
        if len(ev) < 20:
            continue
        for ename, efn in rev_execs:
            tr = []
            for d, dy, ndy, k0, ms, s in ev:
                res = efn(dy, ndy, k0, ms, s)
                if res is not None:
                    tr.append((d, res[0], res[1], res[2], res[3], res[4]))
            rec("F3_REVERSAL_1DTE", f"{sname}__{ename}", tr)

    # =========================================================================
    # FAMILY 4: SAME-DAY INTRADAY 1-DTE (Short Put/Straddle & Long ORB Breakout)
    # =========================================================================
    print("--- Running F4: Same-Day Intraday 1-DTE (Zero Overnight Risk) ---", flush=True)
    for m_sig in (599, 659, 719, 779, 854):
        tlbl = f"{m_sig//60:02d}{m_sig%60:02d}"
        for flbl, ffn in [
            ("ALL", lambda dd, i: True),
            ("UP200", lambda dd, i: dd["above200_prev"][i] == 1),
            ("VWAP_UP", lambda dd, i: dd["vwap_bp"][i] > 0),
            ("VWAP_UP_ANTITOP", lambda dd, i: dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80),
        ]:
            for slbl, sfn in [
                ("SH_PUT_EOD", lambda dy, ndy, k0, ms: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "P", True, dy, 950, 2.0, None)),
                ("SH_PUT_TP50", lambda dy, ndy, k0, ms: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "P", True, dy, 950, 2.0, 0.50)),
                ("SH_STRAD_EOD", lambda dy, ndy, k0, ms: sim_1dte_2leg(opt_map, dy, ndy, [("C", k0, -1), ("P", k0, -1)], ms, dy, 950)),
            ]:
                tr = []
                for d in day_list:
                    dd = day_data[d]
                    if dd["is_fomc_today"][0] == 1 or dd["next_dy"][0] <= 0:
                        continue
                    pos = int(np.searchsorted(dd["m"], m_sig))
                    if pos >= len(dd["m"]) or dd["m"][pos] != m_sig or not ffn(dd, pos):
                        continue
                    k0 = int(np.floor(float(dd["close"][pos]) + 0.5))
                    res = sfn(int(dd["dy"][pos]), int(dd["next_dy"][pos]), k0, m_sig)
                    if res is not None:
                        tr.append((d, res[0], res[1], res[2], res[3], res[4]))
                rec("F4_INTRADAY_1DTE", f"T{tlbl}_{flbl}__{slbl}", tr)

    # Long 1DTE ORB Breakouts (same-day & overnight hold!)
    for blbl, bfn in [
        ("ORB_UP_MTF", lambda dd: np.where((dd["orh_bp"] > 5) & (dd["ema_tr_15m"] > 0) & (dd["ema_tr_1h"] >= 0) & (dd["vwap_bp"] > 0) & (dd["rvol_5m"] >= 1.2), 1, 0)),
        ("ORB_BOTH_MTF", lambda dd: np.where((dd["orh_bp"] > 5) & (dd["ema_tr_15m"] > 0) & (dd["vwap_bp"] > 0), 1, np.where((dd["orl_bp"] < -5) & (dd["ema_tr_15m"] < 0) & (dd["vwap_bp"] < 0), -1, 0))),
    ]:
        ev = []
        for d in day_list:
            dd = day_data[d]
            if dd["next_dy"][0] <= 0:
                continue
            sa = bfn(dd)
            m_a = dd["m"]
            hits = np.where((m_a >= 600) & (m_a <= 900) & (sa != 0))[0]
            if len(hits):
                ix = int(hits[0])
                k0 = int(np.floor(float(dd["close"][ix]) + 0.5))
                ev.append((d, int(dd["dy"][ix]), int(dd["next_dy"][ix]), k0, int(m_a[ix]), int(sa[ix])))
        for elbl, efn in [
            ("LONG_EOD_S50_TP200", lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, dy, 950, 0.50, 2.0)),
            ("LONG_EOD_NOSTOP",    lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, dy, 950)),
            ("LONG_N0935",         lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, ndy, 575)),
        ]:
            tr = [ (d, *efn(dy, ndy, k0, ms, s)) for d, dy, ndy, k0, ms, s in ev if efn(dy, ndy, k0, ms, s) is not None ]
            rec("F4_INTRADAY_1DTE", f"{blbl}__{elbl}", tr)

    # =========================================================================
    # FAMILY 5: SINGLE-INDICATOR MULTI-TIMEFRAME SWEEP (1m..1d) ON 1-DTE!
    # =========================================================================
    print("--- Running F5: Single-Indicator MTF Matrix (1m..1d) on 1-DTE ---", flush=True)
    for tf in ("1m", "5m", "15m", "1h", "4h", "1d"):
        dc = f"done_{tf}" if tf != "1d" else None
        def g_pos(dd, cond, dc_=dc):
            return np.where(((dd["m"] == 599) if dc_ is None else (dd[dc_] == 1)) & cond, 1, 0)
        def g_neg(dd, cond, dc_=dc):
            return np.where(((dd["m"] == 599) if dc_ is None else (dd[dc_] == 1)) & cond, -1, 0)
        ind_list = [
            (f"RSI6_OS_{tf}", lambda dd, t=tf, d_=dc: g_pos(dd, dd[f"r6_{t}"] < 20, d_)),
            (f"RSI6_OB_{tf}", lambda dd, t=tf, d_=dc: g_neg(dd, dd[f"r6_{t}"] > 80, d_)),
            (f"RSI2_OS_{tf}", lambda dd, t=tf, d_=dc: g_pos(dd, dd[f"r2_{t}"] < 10, d_)),
            (f"BOLL_LO_{tf}", lambda dd, t=tf, d_=dc: g_pos(dd, dd[f"bz_{t}"] < -2.0, d_)),
            (f"BOLL_HI_{tf}", lambda dd, t=tf, d_=dc: g_neg(dd, dd[f"bz_{t}"] > 2.0, d_)),
            (f"OSC_BOT_{tf}", lambda dd, t=tf, d_=dc: g_pos(dd, dd[f"osc_{t}"] < 20, d_)),
            (f"OSC_TOP_{tf}", lambda dd, t=tf, d_=dc: g_neg(dd, dd[f"osc_{t}"] > 80, d_)),
        ]
        for iname, ifn in ind_list:
            ev = []
            for d in day_list:
                dd = day_data[d]
                if dd["is_fomc_today"][0] == 1 or dd["is_cpinfp_tmrw"][0] == 1 or dd["next_dy"][0] <= 0:
                    continue
                sa = ifn(dd)
                m_a = dd["m"]
                hits = np.where((m_a >= 599) & (m_a <= 945) & (sa != 0))[0]
                if len(hits):
                    ix = int(hits[0])
                    k0 = int(np.floor(float(dd["close"][ix]) + 0.5))
                    ev.append((d, int(dd["dy"][ix]), int(dd["next_dy"][ix]), k0, int(m_a[ix]), int(sa[ix])))
            if len(ev) < 25:
                continue
            for elbl, efn in [
                ("LONG_N1000",  lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "C" if s > 0 else "P", False, ndy, 600)),
                ("SHORT_N1000", lambda dy, ndy, k0, ms, s: sim_1dte_1leg(opt_map, dy, ndy, k0, ms, "P" if s > 0 else "C", True, ndy, 600)),
            ]:
                tr = []
                for d, dy, ndy, k0, ms, s in ev:
                    res = efn(dy, ndy, k0, ms, s)
                    if res is not None:
                        tr.append((d, res[0], res[1], res[2], res[3], res[4]))
                rec("F5_MTF_IND_1DTE", f"{iname}__{elbl}", tr)

    with open(os.path.join(OUT_DIR, "stage6_1dte_d1_summary_v1.json"), "w") as f:
        json.dump(results, f, indent=1)

    n_pass = sum(1 for r in results if r.get("pass"))
    print(f"\nTotal Stage 6 1-DTE candidates tested on D1 (2022-2023): {len(results)} in {time.time()-t0:.1f}s | PASS={n_pass}", flush=True)
    for fam in ("F1_ON_SHORT", "F2_ON_LONG", "F3_REVERSAL_1DTE", "F4_INTRADAY_1DTE", "F5_MTF_IND_1DTE"):
        sub = [r for r in results if r["family"] == fam and r.get("n", 0) >= 35]
        sub.sort(key=lambda r: (r.get("pass", False), r.get("lo95_ret", -999.0), r.get("mean_usd", -999.0)), reverse=True)
        fp = sum(1 for r in sub if r.get("pass"))
        print(f"\n================ {fam} (tested={len([r for r in results if r['family']==fam])}, N>=35: {len(sub)}, PASS={fp}) ================")
        for r in sub[:15]:
            y22 = r["by_yr"].get("2022", {}).get("mean", float("nan"))
            y23 = r["by_yr"].get("2023", {}).get("mean", float("nan"))
            print(f"  {'PASS' if r['pass'] else '    '} {r['name']:44s} | N={r['n']:3d} | Win={r['win']:.3f} | Mean=${r['mean_usd']:+6.2f} (Lo95=${r['lo95_usd']:+6.2f}, Mid=${r['mid_usd']:+6.2f}) | Ex2=${r['ex2_usd']:+6.2f} | 22:${y22:+5.1f} 23:${y23:+5.1f} | Q={r['qtrs_pos']} | Wrst=${r['worst_usd']:+6.1f}")


if __name__ == "__main__":
    main()
