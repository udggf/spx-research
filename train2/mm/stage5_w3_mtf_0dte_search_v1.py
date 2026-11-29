"""
Stage 5 Wave 3: Multi-Timeframe (1m, 5m, 15m, 1h, 4h, 1d) + Reversal Signal 0DTE Discovery Engine.
STRICTLY DESIGN SET ONLY: D1 = 2016-01-08 .. 2021-12-31 (789 real Databento OPRA NBBO expiry days).
Sealed OOS1 (2022-2023) is NEVER loaded or touched in this script.

Execution: Real OPRA NBBO (sell at bid_px_00, buy at ask_px_00), $0.70/contract/leg comm,
signal at minute m -> entry at m+1, causal L9 stop/TP checked at s -> filled at s+1,
strikes strictly restricted to [k0-2, k0+2] around entry spot k0 = floor(S_m + 0.5).
"""
from __future__ import annotations

import argparse
import json
import os
import time
import numpy as np
import pandas as pd

COMM_PER_LEG = 0.70  # $0.70 per contract per side -> $1.40 round-trip per leg
M0 = 570
NM = 390
EXIT_HARD = 955  # 15:55 ET (offset 385)


def load_opra_day(path: str):
    """Load 1-min OPRA NBBO quotes into fast dict[(right, strike_int)] -> (bid[392], ask[392])."""
    df = pd.read_parquet(path, columns=["bid_px_00", "ask_px_00", "symbol"])
    if df.empty:
        return {}
    ts = df.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).to_numpy(dtype=np.int32) - M0
    sym = df["symbol"].astype(str)
    rights = sym.str[12].to_numpy()
    k1000 = sym.str[13:21].astype(int).to_numpy()
    ok = (si >= 0) & (si < NM) & (k1000 % 1000 == 0)
    if not ok.any():
        return {}
    si = si[ok]
    rights = rights[ok]
    strikes = (k1000[ok] // 1000).astype(np.int32)
    bids = df["bid_px_00"].to_numpy(dtype=np.float32)[ok]
    asks = df["ask_px_00"].to_numpy(dtype=np.float32)[ok]
    out = {}
    df_idx = pd.DataFrame({"r": rights, "k": strikes, "off": si, "b": bids, "a": asks})
    for (r, k), g in df_idx.groupby(["r", "k"], sort=False):
        b_arr = np.full(NM, np.nan, dtype=np.float32)
        a_arr = np.full(NM, np.nan, dtype=np.float32)
        offs = g["off"].to_numpy(dtype=np.int32)
        b_arr[offs] = g["b"].to_numpy(dtype=np.float32)
        a_arr[offs] = g["a"].to_numpy(dtype=np.float32)
        out[(str(r), int(k))] = (b_arr, a_arr)
    return out


def valid_quote(b: float, a: float) -> bool:
    return np.isfinite(b) and np.isfinite(a) and a > 0.0 and b >= 0.0 and a >= b


def get_quote_causal(qmap, right: str, k: int, off: int, max_fwd: int = 2):
    """Get valid (bid, ask) at offset `off` (or forward up to off+max_fwd if 1-min quote missing, never backward)."""
    pair = qmap.get((right, k))
    if pair is None:
        return None
    b_arr, a_arr = pair
    for dt in range(max_fwd + 1):
        idx = off + dt
        if idx >= NM:
            break
        b, a = float(b_arr[idx]), float(a_arr[idx])
        if valid_quote(b, a):
            return b, a, idx
    return None


def sim_long_opt(qmap, k0: int, m_sig: int, right: str, hold_min: int | None = 60,
                 stop_frac: float | None = None, tp_mult: float | None = None,
                 strike_off: int = 0, slip: float = 0.0):
    """Buy 1-leg 0DTE option at m_sig+1 ask; causal exit on stop/TP (s->s+1 bid) or hold/15:55."""
    k = k0 + strike_off
    if abs(strike_off) > 2:
        return None
    off_ent = (m_sig + 1) - M0
    if off_ent < 1 or off_ent >= (EXIT_HARD - M0) - 2:
        return None
    q_ent = get_quote_causal(qmap, right, k, off_ent, max_fwd=1)
    if q_ent is None:
        return None
    eb, ea, off_ent = q_ent
    ent_px = ea + slip
    if ent_px < 0.05 or ent_px > 25.0:
        return None
    ent_mid = 0.5 * (eb + ea)

    off_lim = min(EXIT_HARD - M0, off_ent + hold_min) if hold_min is not None else (EXIT_HARD - M0)
    b_arr, a_arr = qmap[(right, k)]

    off_ex = off_lim
    reason = "time"
    if stop_frac is not None or tp_mult is not None:
        stop_lvl = ent_px * stop_frac if stop_frac is not None else -1.0
        tp_lvl = ent_px * tp_mult if tp_mult is not None else 1e9
        for s in range(off_ent + 1, off_lim):
            bs = float(b_arr[s])
            if np.isfinite(bs) and bs >= 0.0:
                if bs <= stop_lvl:
                    off_ex = min(s + 1, off_lim)
                    reason = "stop"
                    break
                if bs >= tp_lvl:
                    off_ex = min(s + 1, off_lim)
                    reason = "tp"
                    break

    q_ex = get_quote_causal(qmap, right, k, off_ex, max_fwd=3)
    if q_ex is None:
        # fallback: last valid quote <= off_ex (rare late minute)
        idx = off_ex
        while idx > off_ent and not valid_quote(float(b_arr[idx]), float(a_arr[idx])):
            idx -= 1
        if idx <= off_ent:
            return None
        xb, xa = float(b_arr[idx]), float(a_arr[idx])
    else:
        xb, xa, _ = q_ex
    ex_px = max(0.0, xb - slip)
    ex_mid = 0.5 * (xb + xa)
    comm = 2.0 * COMM_PER_LEG
    pnl = (ex_px - ent_px) * 100.0 - comm
    mid_pnl = (ex_mid - ent_mid) * 100.0
    denom = max(ent_px * 100.0, 25.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def sim_debit_spr(qmap, k0: int, m_sig: int, right: str, width: int = 1, hold_min: int = 60, slip: float = 0.0):
    """2-leg ATM debit spread: buy k0, sell k0+width (C) or k0-width (P)."""
    k_long = k0
    k_short = k0 + width if right == "C" else k0 - width
    off_ent = (m_sig + 1) - M0
    if off_ent < 1 or off_ent >= (EXIT_HARD - M0) - 2:
        return None
    ql = get_quote_causal(qmap, right, k_long, off_ent, max_fwd=0)
    qs = get_quote_causal(qmap, right, k_short, off_ent, max_fwd=0)
    if ql is None or qs is None:
        return None
    elb, ela, _ = ql
    esb, esa, _ = qs
    ent_debit = (ela - esb) + 2.0 * slip
    if ent_debit < 0.05 or ent_debit >= width:
        return None
    ent_mid = 0.5 * (elb + ela) - 0.5 * (esb + esa)
    off_ex = min(EXIT_HARD - M0, off_ent + hold_min)
    qlx = get_quote_causal(qmap, right, k_long, off_ex, max_fwd=2)
    qsx = get_quote_causal(qmap, right, k_short, off_ex, max_fwd=2)
    if qlx is None or qsx is None:
        return None
    xlb, xla, _ = qlx
    xsb, xsa, _ = qsx
    ex_val = max(0.0, (xlb - xsa) - 2.0 * slip)
    ex_mid = 0.5 * (xlb + xla) - 0.5 * (xsb + xsa)
    comm = 4.0 * COMM_PER_LEG
    pnl = (ex_val - ent_debit) * 100.0 - comm
    mid_pnl = (ex_mid - ent_mid) * 100.0
    denom = max(ent_debit * 100.0, 25.0)
    return pnl, mid_pnl, denom, ent_debit * 100.0, "time"


def sim_short_opt(qmap, k0: int, m_sig: int, right: str, stop_mult: float = 2.0,
                  tp_frac: float | None = None, hold_min: int | None = None,
                  strike_off: int = 0, min_credit_usd: float = 15.0, slip: float = 0.0):
    """Sell 1-leg 0DTE option at m_sig+1 bid; causal L9 stop/TP checked at s -> filled at s+1 ask."""
    k = k0 + strike_off
    if abs(strike_off) > 2:
        return None
    off_ent = (m_sig + 1) - M0
    if off_ent < 1 or off_ent >= (EXIT_HARD - M0) - 2:
        return None
    q_ent = get_quote_causal(qmap, right, k, off_ent, max_fwd=1)
    if q_ent is None:
        return None
    eb, ea, off_ent = q_ent
    ent_px = eb - slip
    if ent_px * 100.0 < min_credit_usd or ent_px <= 0.05:
        return None
    ent_mid = 0.5 * (eb + ea)

    off_lim = min(EXIT_HARD - M0, off_ent + hold_min) if hold_min is not None else (EXIT_HARD - M0)
    b_arr, a_arr = qmap[(right, k)]

    stop_lvl = ent_px * stop_mult if stop_mult is not None else 1e9
    tp_lvl = ent_px * tp_frac if tp_frac is not None else -1.0
    off_ex = off_lim
    reason = "time"
    for s in range(off_ent + 1, off_lim):
        as_ = float(a_arr[s])
        if np.isfinite(as_) and as_ > 0.0:
            if as_ >= stop_lvl:
                off_ex = min(s + 1, off_lim)
                reason = "stop"
                break
            if as_ <= tp_lvl:
                off_ex = min(s + 1, off_lim)
                reason = "tp"
                break

    q_ex = get_quote_causal(qmap, right, k, off_ex, max_fwd=3)
    if q_ex is None:
        idx = off_ex
        while idx > off_ent and not valid_quote(float(b_arr[idx]), float(a_arr[idx])):
            idx -= 1
        if idx <= off_ent:
            return None
        xb, xa = float(b_arr[idx]), float(a_arr[idx])
    else:
        xb, xa, _ = q_ex
    ex_px = xa + slip
    ex_mid = 0.5 * (xb + xa)
    comm = 2.0 * COMM_PER_LEG
    pnl = (ent_px - ex_px) * 100.0 - comm
    mid_pnl = (ent_mid - ex_mid) * 100.0
    denom = max(ent_px * 100.0 * (stop_mult - 1.0 if stop_mult else 2.0), 100.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def sim_short_straddle(qmap, k0: int, m_sig: int, stop_mult: float = 1.75,
                       tp_frac: float | None = 0.50, min_credit_usd: float = 40.0, slip: float = 0.0):
    """Sell ATM Call + ATM Put at m_sig+1 bid; causal L9 combined stop/TP checked at s -> filled at s+1 ask."""
    off_ent = (m_sig + 1) - M0
    if off_ent < 1 or off_ent >= (EXIT_HARD - M0) - 2:
        return None
    qc = get_quote_causal(qmap, "C", k0, off_ent, max_fwd=0)
    qp = get_quote_causal(qmap, "P", k0, off_ent, max_fwd=0)
    if qc is None or qp is None:
        return None
    cb, ca, _ = qc
    pb, pa, _ = qp
    ent_px = (cb + pb) - 2.0 * slip
    if ent_px * 100.0 < min_credit_usd:
        return None
    ent_mid = 0.5 * (cb + ca + pb + pa)

    off_lim = EXIT_HARD - M0
    cb_arr, ca_arr = qmap[("C", k0)]
    pb_arr, pa_arr = qmap[("P", k0)]
    stop_lvl = ent_px * stop_mult if stop_mult is not None else 1e9
    tp_lvl = ent_px * tp_frac if tp_frac is not None else -1.0

    off_ex = off_lim
    reason = "time"
    for s in range(off_ent + 1, off_lim):
        ac, ap = float(ca_arr[s]), float(pa_arr[s])
        if np.isfinite(ac) and np.isfinite(ap) and ac > 0.0 and ap > 0.0:
            comb = ac + ap
            if comb >= stop_lvl:
                off_ex = min(s + 1, off_lim)
                reason = "stop"
                break
            if comb <= tp_lvl:
                off_ex = min(s + 1, off_lim)
                reason = "tp"
                break

    qcx = get_quote_causal(qmap, "C", k0, off_ex, max_fwd=3)
    qpx = get_quote_causal(qmap, "P", k0, off_ex, max_fwd=3)
    if qcx is None or qpx is None:
        return None
    xcb, xca, _ = qcx
    xpb, xpa, _ = qpx
    ex_px = (xca + xpa) + 2.0 * slip
    ex_mid = 0.5 * (xcb + xca + xpb + xpa)
    comm = 4.0 * COMM_PER_LEG
    pnl = (ent_px - ex_px) * 100.0 - comm
    mid_pnl = (ent_mid - ex_mid) * 100.0
    denom = max(ent_px * 100.0 * (stop_mult - 1.0 if stop_mult else 1.5), 150.0)
    return pnl, mid_pnl, denom, ent_px * 100.0, reason


def summarize(trades: list[tuple], rng: np.random.Generator) -> dict:
    """trades: list of (date_str, pnl_usd, mid_usd, denom, cred_or_deb, reason)."""
    n = len(trades)
    if n < 20:
        return {"n": n, "pass": False}
    pnls = np.array([t[1] for t in trades], dtype=np.float64)
    mids = np.array([t[2] for t in trades], dtype=np.float64)
    denoms = np.array([t[3] for t in trades], dtype=np.float64)
    rets = pnls / denoms * 100.0
    yrs = np.array([int(t[0][:4]) for t in trades])
    reasons = [t[5] for t in trades]

    mean_usd = float(pnls.mean())
    mid_usd = float(mids.mean())
    cost_usd = mid_usd - mean_usd
    win = float((pnls > 0).mean())
    stop_r = float(sum(1 for r in reasons if r == "stop") / n)
    tp_r = float(sum(1 for r in reasons if r == "tp") / n)
    worst = float(pnls.min())
    ex2 = float(np.sort(pnls)[:-2].mean()) if n > 5 else mean_usd

    # Stationary block bootstrap (mean block length = 5 trades) for 95% lower bound
    B = 1000
    idx = np.arange(n)
    boot_usd = np.empty(B, dtype=np.float64)
    boot_ret = np.empty(B, dtype=np.float64)
    blk = 5
    n_blk = (n + blk - 1) // blk
    starts = rng.integers(0, n, size=(B, n_blk))
    offsets = np.arange(blk)[None, None, :]
    samp = (starts[:, :, None] + offsets) % n
    samp = samp.reshape(B, -1)[:, :n]
    boot_usd = pnls[samp].mean(axis=1)
    boot_ret = rets[samp].mean(axis=1)
    lo95_usd = float(np.percentile(boot_usd, 5.0))
    lo95_ret = float(np.percentile(boot_ret, 5.0))

    by_yr = {}
    yrs_pos = 0
    for y in range(2016, 2022):
        mk = yrs == y
        if mk.any():
            s = float(pnls[mk].sum())
            by_yr[str(y)] = {"n": int(mk.sum()), "mean": round(float(pnls[mk].mean()), 2), "sum": round(s, 1)}
            if s > 0:
                yrs_pos += 1
    n_yrs = len(by_yr)
    passed = (n >= 60 and mean_usd > 0 and lo95_usd > 0 and ex2 > 0 and yrs_pos >= 5)
    return {
        "n": n,
        "win": round(win, 3),
        "stop_r": round(stop_r, 3),
        "tp_r": round(tp_r, 3),
        "mean_usd": round(mean_usd, 2),
        "lo95_usd": round(lo95_usd, 2),
        "mid_usd": round(mid_usd, 2),
        "cost_usd": round(cost_usd, 2),
        "ex2_usd": round(ex2, 2),
        "ret_pct": round(float(rets.mean()), 2),
        "lo95_ret": round(lo95_ret, 2),
        "worst_usd": round(worst, 1),
        "yrs_pos": f"{yrs_pos}/{n_yrs}",
        "yrs_pos_int": yrs_pos,
        "pass": bool(passed),
        "by_yr": by_yr,
    }


def eval_event_rule(day_list, day_data, opra_cache, sig_fn, exec_fn, m_min=600, m_max=885, non_fomc=True):
    """For each day, find first minute m in [m_min, m_max] where sig_fn(df_day) returns side ('B'/'S'/'N').
    Max 1 trade per day for clean daily independence."""
    trades = []
    for d in day_list:
        dd = day_data[d]
        if non_fomc and dd["is_fomc_rate"][0] == 1:
            continue
        qmap = opra_cache.get(d)
        if not qmap:
            continue
        m_arr = dd["m"]
        side_arr = sig_fn(dd)
        # Find first trigger within [m_min, m_max]
        cand = np.where((m_arr >= m_min) & (m_arr <= m_max) & (side_arr != 0))[0]
        if len(cand) == 0:
            continue
        idx = int(cand[0])
        m_sig = int(m_arr[idx])
        side = int(side_arr[idx])  # +1 bullish (buy C / sell P), -1 bearish (buy P / sell C)
        spot = float(dd["close"][idx])
        k0 = int(np.floor(spot + 0.5))
        res = exec_fn(qmap, k0, m_sig, side, dd, idx)
        if res is not None:
            trades.append((d, res[0], res[1], res[2], res[3], res[4]))
    return trades


def eval_clock_rule(day_list, day_data, opra_cache, m_sig: int, cond_fn, exec_fn, non_fomc=True):
    """Evaluate at fixed clock minute m_sig if cond_fn(dd, idx) is True."""
    trades = []
    for d in day_list:
        dd = day_data[d]
        if non_fomc and dd["is_fomc_rate"][0] == 1:
            continue
        qmap = opra_cache.get(d)
        if not qmap:
            continue
        m_arr = dd["m"]
        pos = np.searchsorted(m_arr, m_sig)
        if pos >= len(m_arr) or m_arr[pos] != m_sig:
            continue
        side = cond_fn(dd, int(pos), qmap)
        if side == 0:
            continue
        spot = float(dd["close"][pos])
        k0 = int(np.floor(spot + 0.5))
        res = exec_fn(qmap, k0, m_sig, side, dd, int(pos))
        if res is not None:
            trades.append((d, res[0], res[1], res[2], res[3], res[4]))
    return trades


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mm-dir", default="/home/replay/mm")
    ap.add_argument("--out-dir", default="/home/replay/mm/out/stage5_w3_d1")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()

    print("=== Stage 5 Wave 3: MTF (1m-1d) & Reversal 0DTE Search [STRICTLY D1 2016-2021] ===", flush=True)
    mtf_path = os.path.join(args.mm_dir, "in", "stage5_w3_mtf_panel_2016_2023_v1.parquet")
    df = pd.read_parquet(mtf_path)
    # STRICT ISOLATION: filter immediately to <= 2021-12-31!
    df = df[df["d"] <= "2021-12-31"].reset_index(drop=True)
    d1_days = sorted(df["d"].unique())
    print(f"Loaded D1 MTF panel: {len(df):,} rows across {len(d1_days)} expiry days ({d1_days[0]} .. {d1_days[-1]}) in {time.time()-t0:.1f}s", flush=True)

    # Also load VIX daily (strictly prior day!)
    vol_df = pd.read_parquet(os.path.join(args.mm_dir, "in", "cboe_vol_daily_to2023_v1.parquet"))
    vol_df["date"] = vol_df["date"].astype(str)
    vol_df = vol_df.sort_values("date").reset_index(drop=True)
    vol_df["vix_prev"] = vol_df["vix"].shift(1)
    vol_df["vix9d_prev"] = vol_df["vix9d"].shift(1)
    vol_df["vix3m_prev"] = vol_df["vix3m"].shift(1)
    vol_df["term_prev"] = vol_df["vix9d_prev"] / vol_df["vix3m_prev"]
    vix_map = vol_df.set_index("date")[["vix_prev", "vix9d_prev", "vix3m_prev", "term_prev"]].to_dict("index")

    # Convert day DataFrames to fast numpy dict per day
    cols = [c for c in df.columns if c != "d"]
    day_data = {}
    for d, g in df.groupby("d", sort=False):
        dd = {c: g[c].to_numpy() for c in cols}
        vm = vix_map.get(d, {})
        dd["vix_prev"] = float(vm.get("vix_prev", np.nan))
        dd["vix9d_prev"] = float(vm.get("vix9d_prev", np.nan))
        dd["term_prev"] = float(vm.get("term_prev", np.nan))
        day_data[d] = dd
    del df

    # Load D1 OPRA NBBO quote files into RAM
    opra_dir = os.path.join(args.mm_dir, "in", "opra_0dte")
    opra_cache = {}
    t_op = time.time()
    for d in d1_days:
        p = os.path.join(opra_dir, f"{d}.parquet")
        if os.path.exists(p):
            opra_cache[d] = load_opra_day(p)
    print(f"Loaded {len(opra_cache)} D1 OPRA NBBO days in {time.time()-t_op:.1f}s", flush=True)

    rng = np.random.default_rng(20261124)
    results = []

    def record(track, name, trades):
        st = summarize(trades, rng)
        st["track"] = track
        st["name"] = name
        results.append(st)
        return st

    # Execution wrappers
    def ex_long(hold_min, stop_f=None, tp_m=None):
        def fn(qmap, k0, m_sig, side, dd, idx):
            right = "C" if side > 0 else "P"
            return sim_long_opt(qmap, k0, m_sig, right, hold_min=hold_min, stop_frac=stop_f, tp_mult=tp_m)
        return fn

    def ex_debit(hold_min=60, width=1):
        def fn(qmap, k0, m_sig, side, dd, idx):
            right = "C" if side > 0 else "P"
            return sim_debit_spr(qmap, k0, m_sig, right, width=width, hold_min=hold_min)
        return fn

    def ex_short(stop_m=2.0, tp_f=None, hold_min=None, strike_off=0, min_cred=15.0):
        def fn(qmap, k0, m_sig, side, dd, idx):
            # side > 0 (bullish) -> SELL PUT; side < 0 (bearish) -> SELL CALL
            right = "P" if side > 0 else "C"
            soff = -strike_off if right == "P" else strike_off
            return sim_short_opt(qmap, k0, m_sig, right, stop_mult=stop_m, tp_frac=tp_f,
                                 hold_min=hold_min, strike_off=soff, min_credit_usd=min_cred)
        return fn

    def ex_straddle(stop_m=1.75, tp_f=0.50, min_cred=40.0):
        def fn(qmap, k0, m_sig, side, dd, idx):
            return sim_short_straddle(qmap, k0, m_sig, stop_mult=stop_m, tp_frac=tp_f, min_credit_usd=min_cred)
        return fn

    # =========================================================================
    # TRACK A: OWNER REVERSAL RULE DIRECT 0DTE (Every TF + MTF Confluences)
    # =========================================================================
    print("\n--- Running TRACK A: Owner Reversal Rule (1m..1d + MTF Confluences) ---", flush=True)
    track_a_sigs = {}
    for tf in ("1m", "5m", "15m", "1h", "4h"):
        # Bullish bottom reversal (full & raw without osc)
        track_a_sigs[f"REV_BOT_full_{tf}"] = (lambda t=tf: lambda dd: np.where((dd[f"done_{t}"] == 1) & (dd[f"bot_full_{t}"] == 1), 1, 0))()
        track_a_sigs[f"REV_BOT_raw_{tf}"] = (lambda t=tf: lambda dd: np.where((dd[f"done_{t}"] == 1) & (dd[f"bot_raw_{t}"] == 1), 1, 0))()
        track_a_sigs[f"REV_TOP_full_{tf}"] = (lambda t=tf: lambda dd: np.where((dd[f"done_{t}"] == 1) & (dd[f"top_full_{t}"] == 1), -1, 0))()
        track_a_sigs[f"REV_BOTH_full_{tf}"] = (lambda t=tf: lambda dd: np.where(dd[f"done_{t}"] == 1, dd[f"bot_full_{t}"].astype(np.int8) - dd[f"top_full_{t}"].astype(np.int8), 0))()

    # Prior-day daily reversal checked at 09:45 (m=584) or 10:00 (m=599)
    track_a_sigs["REV_BOT_full_1d_at1000"] = lambda dd: np.where((dd["m"] == 599) & (dd["bot_full_1d"] == 1), 1, 0)
    track_a_sigs["REV_BOT_raw_1d_at1000"] = lambda dd: np.where((dd["m"] == 599) & (dd["bot_raw_1d"] == 1), 1, 0)
    track_a_sigs["REV_TOP_full_1d_at1000"] = lambda dd: np.where((dd["m"] == 599) & (dd["top_full_1d"] == 1), -1, 0)

    # MTF Confluences (Owner Scenario 3 & Cross-Timeframe Validation)
    track_a_sigs["MTF_15mBot_1hR6lt35"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["r6_1h"] < 35), 1, 0)
    track_a_sigs["MTF_15mBotFull_1hOsc30"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_full_15m"] == 1) & (dd["osc_1h"] < 30), 1, 0)
    track_a_sigs["MTF_15mBot_4hOsc35"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["osc_4h"] < 35), 1, 0)
    track_a_sigs["MTF_15mBot_1dUp200"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_15mBotFull_1dUp200"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_full_15m"] == 1) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_5mBot_15mR6lt30_1dUp"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["bot_raw_5m"] == 1) & (dd["r6_15m"] < 30) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_5mBot_1hR6lt35_1dUp"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["bot_raw_5m"] == 1) & (dd["r6_1h"] < 35) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_5mBot_4hUp_1dUp"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["bot_raw_5m"] == 1) & (dd["ema_tr_4h"] >= 0) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_15mBot_rvol15"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bot_raw_15m"] == 1) & (dd["rvol_15m"] >= 1.5), 1, 0)
    track_a_sigs["MTF_5mBot_rvol15_1dUp"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["bot_raw_5m"] == 1) & (dd["rvol_5m"] >= 1.5) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_5mReBot_15mOsc30_1dUp"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["re_bot_5m"] == 1) & (dd["osc_15m"] < 30) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_15mBot_bullC"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["bz_15m"] < -1.5) & (dd["bull_c_15m"] == 1) & (dd["above200_1d"] == 1), 1, 0)
    track_a_sigs["MTF_15mTop_1hR6gt65"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["top_full_15m"] == 1) & (dd["r6_1h"] > 65), -1, 0)
    track_a_sigs["MTF_15mTop_1dDn200"] = lambda dd: np.where((dd["done_15m"] == 1) & (dd["top_raw_15m"] == 1) & (dd["above200_1d"] == 0), -1, 0)
    track_a_sigs["MTF_5mTop_15mR6gt70"] = lambda dd: np.where((dd["done_5m"] == 1) & (dd["top_full_5m"] == 1) & (dd["r6_15m"] > 70), -1, 0)
    track_a_sigs["MTF_1mBot_15mR6lt25_1dUp"] = lambda dd: np.where((dd["bot_full_1m"] == 1) & (dd["r6_15m"] < 25) & (dd["above200_1d"] == 1), 1, 0)

    execs_a = [
        ("LONG_20m", ex_long(20)),
        ("LONG_60m", ex_long(60)),
        ("LONG_EOD_L9", ex_long(None, stop_f=0.50, tp_m=2.0)),
        ("DEBIT1_60m", ex_debit(60, 1)),
        ("SHORT_L9_EOD", ex_short(stop_m=2.0, tp_f=None)),
        ("SHORT_L9_TP50", ex_short(stop_m=2.0, tp_f=0.50)),
    ]
    for sname, sfn in track_a_sigs.items():
        for ename, efn in execs_a:
            tr = eval_event_rule(d1_days, day_data, opra_cache, sfn, efn, m_min=599, m_max=885, non_fomc=True)
            record("A_REVERSAL", f"{sname}__{ename}", tr)

    # =========================================================================
    # TRACK B: SINGLE-INDICATOR MULTI-TIMEFRAME SWEEP (1m, 5m, 15m, 1h, 4h, 1d)
    # =========================================================================
    print("--- Running TRACK B: Single-Indicator MTF Matrix (1m, 5m, 15m, 1h, 4h, 1d) ---", flush=True)
    for tf in ("1m", "5m", "15m", "1h", "4h", "1d"):
        done_col = f"done_{tf}" if tf != "1d" else None
        def gate(dd, cond, dc=done_col):
            if dc is None:
                return np.where((dd["m"] == 599) & cond, 1, 0)
            return np.where((dd[dc] == 1) & cond, 1, 0)
        def gate_s(dd, cond, dc=done_col):
            if dc is None:
                return np.where((dd["m"] == 599) & cond, -1, 0)
            return np.where((dd[dc] == 1) & cond, -1, 0)

        ind_tests = [
            (f"RSI6_OS_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, dd[f"r6_{t}"] < 20, dc)),
            (f"RSI6_OB_{tf}", lambda dd, t=tf, dc=done_col: gate_s(dd, dd[f"r6_{t}"] > 80, dc)),
            (f"RSI12_OS_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, dd[f"r12_{t}"] < 30, dc)),
            (f"RSI2_OS_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, dd[f"r2_{t}"] < 10, dc)),
            (f"BOLL_LO_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, dd[f"bz_{t}"] < -2.0, dc)),
            (f"BOLL_HI_{tf}", lambda dd, t=tf, dc=done_col: gate_s(dd, dd[f"bz_{t}"] > 2.0, dc)),
            (f"OSC_BOT_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, dd[f"osc_{t}"] < 20, dc)),
            (f"OSC_TOP_{tf}", lambda dd, t=tf, dc=done_col: gate_s(dd, dd[f"osc_{t}"] > 80, dc)),
            (f"BULL_CNDL_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, (dd[f"bull_c_{t}"] == 1) & (dd["above200_1d"] == 1), dc)),
            (f"RVOL2_DIP_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, (dd[f"rvol_{t}"] >= 2.0) & (dd[f"bz_{t}"] < -1.0), dc)),
            # Uptrend-gated oversold on every TF!
            (f"UP200_RSI6_OS_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, (dd["above200_1d"] == 1) & (dd[f"r6_{t}"] < 25), dc)),
            (f"UP200_BOLL_LO_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, (dd["above200_1d"] == 1) & (dd[f"bz_{t}"] < -1.8), dc)),
            (f"UP200_OSC_BOT_{tf}", lambda dd, t=tf, dc=done_col: gate(dd, (dd["above200_1d"] == 1) & (dd[f"osc_{t}"] < 20), dc)),
        ]
        for iname, ifn in ind_tests:
            for ename, efn in [("LONG_60m", ex_long(60)), ("SHORT_L9_EOD", ex_short(2.0, None)), ("SHORT_L9_TP50", ex_short(2.0, 0.50))]:
                tr = eval_event_rule(d1_days, day_data, opra_cache, ifn, efn, m_min=599, m_max=885, non_fomc=True)
                record("B_MTF_IND", f"{iname}__{ename}", tr)

    # =========================================================================
    # TRACK C: REVERSAL DETECTION + LAYER 1-9 PREMIUM & SELECTIVE STRUCTURES
    # =========================================================================
    print("--- Running TRACK C: Layer 1-9 + MTF Reversal Detection + L4/L5/L9 Upgrades ---", flush=True)

    def straddle_iv_ratio(dd, idx, qmap):
        """Causal Layer 4: ATM straddle implied remaining move (%) vs intraday realized vol."""
        spot = float(dd["close"][idx])
        k0 = int(np.floor(spot + 0.5))
        off = int(dd["m"][idx]) - M0
        qc = get_quote_causal(qmap, "C", k0, off, max_fwd=0)
        qp = get_quote_causal(qmap, "P", k0, off, max_fwd=0)
        if qc is None or qp is None:
            return np.nan, np.nan
        strad = 0.5 * (qc[0] + qc[1] + qp[0] + qp[1])
        imp_move_pct = strad / spot * 100.0
        mins_left = max(EXIT_HARD - int(dd["m"][idx]), 15)
        rv_day = float(dd["rv_day_pct"][idx])
        exp_rem_rv = rv_day * np.sqrt(mins_left / 390.0) if np.isfinite(rv_day) and rv_day > 0 else np.nan
        ratio = imp_move_pct / exp_rem_rv if np.isfinite(exp_rem_rv) and exp_rem_rv > 1e-4 else np.nan
        return ratio, strad * 100.0

    # C1: Clock-based & Late-Day (10:00..14:30) with L5 non-FOMC + L9 TP/Stop + MTF Reversal Filter + L4 IV Richness
    clock_filters = {
        "L1_UP200": lambda dd, i, q: 1 if dd["above200_1d"][i] == 1 else 0,
        "L1_UP200_ANTI_TOP_15m1h": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80) else 0,
        "L1_UP200_VWAP_ANTI_TOP": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80 and dd["r6_15m"][i] < 80) else 0,
        "L1_UP200_MTF_ALIGN": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["ema_tr_1h"][i] >= 0 and dd["ema_tr_4h"][i] >= 0 and dd["osc_15m"][i] < 80) else 0,
        "L1_UP200_PULLBACK_15m": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and (dd["r6_15m"][i] < 45 or dd["vwap_bp"][i] < 0)) else 0,
        "L1_UP200_IVRICH": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and (straddle_iv_ratio(dd, i, q)[0] > 1.15)) else 0,
        "L1_UP200_VWAP_IVRICH": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["vwap_bp"][i] > 0 and (straddle_iv_ratio(dd, i, q)[0] > 1.05)) else 0,
        "L1_UP200_VIXgtRV20": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and np.isfinite(dd["vix_prev"]) and np.isfinite(dd["rv20_1d"][i]) and dd["vix_prev"] > dd["rv20_1d"][i] * 1.10) else 0,
        "L1_UP200_CONTANGO": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and np.isfinite(dd["term_prev"]) and dd["term_prev"] < 0.95) else 0,
        "ALL_IVRICH_ANTI_TOP": lambda dd, i, q: 1 if (dd["osc_15m"][i] < 80 and dd["osc_1h"][i] < 80 and (straddle_iv_ratio(dd, i, q)[0] > 1.25)) else 0,
        "ALL_VWAP_UP": lambda dd, i, q: 1 if (dd["vwap_bp"][i] > 0 and dd["osc_15m"][i] < 80) else 0,
        # Bear / Down-day mirror (sell Call!)
        "BEAR_DN200_ANTI_BOT": lambda dd, i, q: -1 if (dd["above200_1d"][i] == 0 and dd["osc_15m"][i] > 20 and dd["osc_1h"][i] > 20) else 0,
        "BEAR_DN200_BELOW_VWAP": lambda dd, i, q: -1 if (dd["above200_1d"][i] == 0 and dd["vwap_bp"][i] < 0 and dd["osc_15m"][i] > 20) else 0,
    }
    for m_sig in (599, 629, 659, 689, 719, 779, 854, 869):
        lbl_t = f"{m_sig//60:02d}{m_sig%60:02d}"
        for fname, ffn in clock_filters.items():
            for ename, efn in [
                ("SH_S20_EOD", ex_short(2.0, None, min_cred=20.0)),
                ("SH_S20_TP50", ex_short(2.0, 0.50, min_cred=20.0)),
                ("SH_S25_TP50", ex_short(2.5, 0.50, min_cred=20.0)),
                ("SH_OTM1_S25_TP50", ex_short(2.5, 0.50, strike_off=1, min_cred=15.0)),
            ]:
                tr = eval_clock_rule(d1_days, day_data, opra_cache, m_sig, ffn, efn, non_fomc=True)
                record("C1_CLOCK_MTF", f"T{lbl_t}_{fname}__{ename}", tr)

    # C2: Short Straddle with L5 Non-FOMC + L4 IV Richness + L9 Profit Target (35%/50%) + ADX low trend
    strad_filters = {
        "ALL_NONFOMC": lambda dd, i, q: 1,
        "UP200": lambda dd, i, q: 1 if dd["above200_1d"][i] == 1 else 0,
        "IVRICH_115": lambda dd, i, q: 1 if straddle_iv_ratio(dd, i, q)[0] > 1.15 else 0,
        "IVRICH_130": lambda dd, i, q: 1 if straddle_iv_ratio(dd, i, q)[0] > 1.30 else 0,
        "VIXgtRV20": lambda dd, i, q: 1 if (np.isfinite(dd["vix_prev"]) and np.isfinite(dd["rv20_1d"][i]) and dd["vix_prev"] > dd["rv20_1d"][i] * 1.15) else 0,
        "ADX15_LT25": lambda dd, i, q: 1 if (np.isfinite(dd["adx_15m"][i]) and dd["adx_15m"][i] < 25) else 0,
        "NEUTRAL_OSC": lambda dd, i, q: 1 if (25 <= dd["osc_15m"][i] <= 75 and 25 <= dd["osc_1h"][i] <= 75) else 0,
        "CONTANGO": lambda dd, i, q: 1 if (np.isfinite(dd["term_prev"]) and dd["term_prev"] < 0.95) else 0,
    }
    for m_sig in (599, 629, 659, 719, 779, 854):
        lbl_t = f"{m_sig//60:02d}{m_sig%60:02d}"
        for fname, ffn in strad_filters.items():
            for ename, efn in [
                ("STRAD_S150_TP35", ex_straddle(1.50, 0.65)),
                ("STRAD_S175_TP50", ex_straddle(1.75, 0.50)),
                ("STRAD_S200_TP50", ex_straddle(2.00, 0.50)),
                ("STRAD_S175_EOD", ex_straddle(1.75, None)),
            ]:
                tr = eval_clock_rule(d1_days, day_data, opra_cache, m_sig, ffn, efn, non_fomc=True)
                record("C2_STRADDLE", f"T{lbl_t}_{fname}__{ename}", tr)

    # C3: High-Conviction Selective Dip / Gap / Exhaustion Days (0DTE cousin of Playbook B!)
    sel_filters = {
        "UP200_GAP_DN25": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["gap_bp"][i] < -25) else 0,
        "UP200_GAP_DN40": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["gap_bp"][i] < -40) else 0,
        "UP200_PREV_DN40": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["prev_ret_bp_1d"][i] < -40) else 0,
        "UP200_CUMRSI2_LT60": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["cumrsi2_1d"][i] < 60) else 0,
        "UP200_DIP_OR_GAP": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and (dd["gap_bp"][i] < -25 or dd["prev_ret_bp_1d"][i] < -40 or dd["cumrsi2_1d"][i] < 50)) else 0,
        "UP200_MORN_FLUSH": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["day_ret_bp"][i] < -35) else 0,
        "UP200_MORN_FLUSH_RECLAIM": lambda dd, i, q: 1 if (dd["above200_1d"][i] == 1 and dd["day_ret_bp"][i] < -25 and dd["pos_rng"][i] > 0.35) else 0,
        "ALL_GAP_DN40": lambda dd, i, q: 1 if (dd["gap_bp"][i] < -40) else 0,
        "UP200_GAP_UP30_CALL": lambda dd, i, q: -1 if (dd["above200_1d"][i] == 1 and dd["gap_bp"][i] > 30 and dd["osc_15m"][i] > 75) else 0,
    }
    for m_sig in (584, 599, 629, 659, 719):
        lbl_t = f"{m_sig//60:02d}{m_sig%60:02d}"
        for fname, ffn in sel_filters.items():
            for ename, efn in [
                ("SH_S20_EOD", ex_short(2.0, None)),
                ("SH_S20_TP50", ex_short(2.0, 0.50)),
                ("SH_S25_TP40", ex_short(2.5, 0.60)),
                ("LONG_60m", ex_long(60)),
                ("LONG_EOD_L9", ex_long(None, 0.50, 2.0)),
            ]:
                tr = eval_clock_rule(d1_days, day_data, opra_cache, m_sig, ffn, efn, non_fomc=True)
                record("C3_SELECTIVE", f"T{lbl_t}_{fname}__{ename}", tr)

    # Save full results
    out_json = os.path.join(args.out_dir, "wave3_d1_summary_v1.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=1)

    # Print crisp summaries per track
    print(f"\nTotal Wave 3 candidates tested on D1 (2016-2021): {len(results)} in {time.time()-t0:.1f}s")
    passed_all = [r for r in results if r.get("pass")]
    print(f"Total PASSING D1 gate (N>=60, Mean>0, Lo95>0, Ex2>0, Yrs>=5/6): {len(passed_all)}", flush=True)

    for trk in ("A_REVERSAL", "B_MTF_IND", "C1_CLOCK_MTF", "C2_STRADDLE", "C3_SELECTIVE"):
        sub = [r for r in results if r["track"] == trk and r.get("n", 0) >= 40]
        sub.sort(key=lambda r: (r.get("pass", False), r.get("lo95_ret", -999.0), r.get("mean_usd", -999.0)), reverse=True)
        n_pass = sum(1 for r in sub if r.get("pass"))
        print(f"\n================ {trk} (tested={len([r for r in results if r['track']==trk])}, N>=40: {len(sub)}, PASS={n_pass}) ================")
        for r in sub[:15]:
            print(f"  {'PASS' if r['pass'] else '    '} {r['name']:48s} | N={r['n']:3d} | Win={r['win']:.3f} (St={r['stop_r']:.2f},TP={r['tp_r']:.2f}) | Mean=${r['mean_usd']:+6.2f} (Lo95=${r['lo95_usd']:+6.2f}, Mid=${r['mid_usd']:+6.2f}) | Ret={r['ret_pct']:+5.2f}% (Lo95={r['lo95_ret']:+5.2f}%) | Yrs={r['yrs_pos']} | Wrst=${r['worst_usd']:+6.1f}")

    # Dedicated Owner-Reversal Direct Table across ALL 6 timeframes (LONG vs SHORT)
    print("\n================ OWNER REVERSAL DIRECT COMPARISON BY TIMEFRAME (1m..1d) ================")
    for tf in ("1m", "5m", "15m", "1h", "4h"):
        for var in (f"REV_BOT_full_{tf}", f"REV_BOT_raw_{tf}", f"REV_TOP_full_{tf}"):
            row_s = []
            for ename in ("LONG_20m", "LONG_60m", "SHORT_L9_EOD", "SHORT_L9_TP50"):
                m = [r for r in results if r["name"] == f"{var}__{ename}"]
                if m and m[0]["n"] >= 20:
                    r = m[0]
                    row_s.append(f"{ename}: N={r['n']:3d} ${r['mean_usd']:+6.2f} (Lo95=${r['lo95_usd']:+6.2f})")
                else:
                    n_ = m[0]["n"] if m else 0
                    row_s.append(f"{ename}: N={n_:3d} (skip)")
            print(f"  {var:22s} | " + " | ".join(row_s))


if __name__ == "__main__":
    main()
