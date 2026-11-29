"""Full-grid out-of-sample optimisation of Dip-buy calls v2.0 (SPY options).

Pre-registered in PREREG_2026-11-25_antigravity-dip-grid_v1.md before running any option result.
Usage:
  py -3.14 -I -X utf8 ag_dip_grid_v1.py --step0
  py -3.14 -I -X utf8 ag_dip_grid_v1.py --full
  py -3.14 -I -X utf8 ag_dip_grid_v1.py --audit-combo <trigger> <combo_id>
"""
import argparse
import io
import contextlib
import json
import math
import os
import sys
import time
from datetime import date as dt_date

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

ANAT = r"D:\0dte\ibkr_analysis\anatomy"
VIX_PATH = r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"
OPT_PATH = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
RESULTS_CSV = os.path.join(ANAT, "ag_dip_grid_results_v1.csv")
SUMMARY_JSON = os.path.join(ANAT, "ag_dip_grid_summary_v1.json")

CO = 0.007  # option commission per share each side ($0.007)
COMM = 0.009  # SPY share round-trip commission ($0.009 / share)

# ---- Grid definitions (exact match to PREREG_2026-11-25_antigravity-dip-grid_v1.md) ----
EXITS = ("X0", "1", "2", "3", "4", "5", "7", "10")
PARTIALS = ("1.5x", "2.0x", "none")  # ordered by profit-taking strictness for Rule 4

GRID_A = dict(
    rsi=(25, 35, 45, None),
    vix=(25, 28, 30, 32, 35),
    strike=(1.00, 1.02, 1.03, 1.05, 1.07, 1.10),
    expiry=(7, 14, 30, 45, 60),
    exit=EXITS,
    partial=PARTIALS,
)
GRID_B = dict(
    rsi=(25, 35, 45),
    bb_k=(1.5, 2.0, 2.5, "off"),
    fall_m=(1.0, 1.5, 2.0, "off"),
    ema_ver=("v1.0", "v1.1", "v1.2"),
    strike=(0.97, 0.99, 1.00, 1.02, 1.03, 1.05),
    expiry=(7, 14, 21, 30),
    exit=EXITS,
    partial=PARTIALS,
)
GRID_C = dict(
    rsi=(25, 35, 45),
    ema_ver=("v1.0", "v1.1", "v1.2"),
    strike=(0.95, 0.97, 0.99, 1.00, 1.02),
    expiry=(7, 14, 21, 30),
    exit=EXITS,
    partial=PARTIALS,
)

BASELINES = {
    "A": dict(rsi=35, vix=30, bb_k=None, fall_m=None, ema_ver=None, strike=1.05, expiry=30, exit="5", partial="none"),
    "B": dict(rsi=35, vix=None, bb_k=2.0, fall_m=1.5, ema_ver="v1.2", strike=1.02, expiry=7, exit="X0", partial="none"),
    "C": dict(rsi=35, vix=None, bb_k=None, fall_m=None, ema_ver="v1.2", strike=1.00, expiry=7, exit="X0", partial="none"),
}

FOLDS = {
    "A": dict(split="2022-01-01", yrs1=8.0, yrs2=4.0, min_trades=6, label1="2014-2021", label2="2022-2025"),
    "B": dict(split="2020-01-01", yrs1=6.0, yrs2=6.0, min_trades=8, label1="2014-2019", label2="2020-2025"),
    "C": dict(split="2020-01-01", yrs1=6.0, yrs2=6.0, min_trades=8, label1="2014-2019", label2="2020-2025"),
}


def load_engine():
    """Reuse the exact signal engine from the top of optB_gemini_dip_filter_v1.py."""
    src_path = os.path.join(ANAT, "optB_gemini_dip_filter_v1.py")
    src = open(src_path, encoding="utf-8").read().split("LINES = (")[0]
    argv0 = sys.argv
    sys.argv = ["x", ANAT]
    G = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, "gemini_prep", "exec"), G)
    sys.argv = argv0

    d = G["d"]
    c = G["c"]
    ac = G["ac"]
    cum = G["cum"]
    ex5 = G["ex5"]
    above200 = G["above200"]
    two = G["two"]
    skip12 = G["skip12"]
    rtr = G["rtr"]
    B0 = G["B0"]

    # VIX aligned identically to optB_partAR_highvix_explore_v1.py
    V = pd.read_csv(VIX_PATH)
    V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values

    # Depth indicators matching optB_partAX & optB_partBB exactly
    ma20 = pd.Series(ac).rolling(20).mean().values
    sd20 = pd.Series(ac).rolling(20).std(ddof=0).values
    sdr = pd.Series(rtr).rolling(20).std().shift(1).values

    n = len(d)
    # Precompute exit index array for every exit rule for O(1) lookup inside trade loops
    x0_arr = np.empty(n, dtype=np.int32)
    for i in range(n):
        hi = min(i + 11, n)
        found = min(i + 10, n - 1)
        for k in range(i + 1, hi):
            if ex5[k]:
                found = k
                break
        x0_arr[i] = found

    exit_arrays = {"X0": x0_arr}
    for ex_str in ("1", "2", "3", "4", "5", "7", "10"):
        step = int(ex_str)
        exit_arrays[ex_str] = np.minimum(np.arange(n, dtype=np.int32) + step, n - 1)

    return dict(
        d=d, c=c, ac=ac, cum=cum, ex5=ex5, above200=above200,
        two=two, skip12=skip12, rtr=rtr, B0=B0, vix=vix,
        ma20=ma20, sd20=sd20, sdr=sdr, n=n, exit_arrays=exit_arrays,
    )


def date_to_ord(s):
    return dt_date(int(s[:4]), int(s[5:7]), int(s[8:10])).toordinal()


def build_signal(E, trigger, rsi, vix_thr, bb_k, fall_m, ema_ver):
    B0 = E["B0"]
    cum = E["cum"]
    vix = E["vix"]
    hv30 = B0(vix >= 30)

    if trigger == "A":
        hv = B0(vix >= vix_thr)
        return hv if rsi is None else (B0(cum < rsi) & hv)

    base = B0(cum < rsi) & E["above200"]
    if ema_ver == "v1.1":
        base = base & ~E["two"]
    elif ema_ver == "v1.2":
        base = base & ~E["two"] & ~E["skip12"]
    elif ema_ver != "v1.0":
        raise ValueError(ema_ver)

    if trigger == "B":
        bb = B0(E["ac"] < E["ma20"] - bb_k * E["sd20"]) if bb_k != "off" else np.zeros(E["n"], dtype=bool)
        fl = B0(E["rtr"] <= -fall_m * E["sdr"]) if fall_m != "off" else np.zeros(E["n"], dtype=bool)
        return base & (bb | fl) & ~hv30

    if trigger == "C":
        deep0 = B0(E["ac"] < E["ma20"] - 2.0 * E["sd20"]) | B0(E["rtr"] <= -1.5 * E["sdr"])
        return base & ~deep0 & ~hv30

    raise ValueError(trigger)


def schedule_trades(d, exit_arr, sig, lo, hi):
    t0 = int(np.argmax(d >= lo))
    t1 = int(np.where(d <= hi)[0][-1])
    out = []
    busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i]:
            continue
        k = int(exit_arr[i])
        out.append((i, k))
        busy = k
    return out


def schedule_trades_partAN_shares(d, ex5, mask, lo, hi):
    """Exact optB_partAN_bigday_calls_v1.py share schedule (no 10-day cap) for Step 0 line 4."""
    n = len(d)
    t0 = int(np.argmax(d >= lo))
    t1 = int(np.where(d <= hi)[0][-1])
    pos = None
    T = []
    for t in range(t0, n):
        done = False
        if pos is not None and t > pos and ex5[t]:
            T.append((pos, t))
            pos = None
            done = True
        if pos is None and not done and t <= t1 and mask[t]:
            pos = t
        if pos is None and t > t1:
            break
    return T


class QuoteBook:
    """Fast in-memory call quote book preserving exact optB_partAX / optB_partBB selection semantics."""

    def __init__(self, opt_path, d, need_dates=None):
        t0 = time.time()
        filt = ds.field("right") == "call"
        if need_dates is not None:
            filt = filt & ds.field("date").isin(sorted(need_dates))
        else:
            filt = filt & (ds.field("date") >= "2014-01-01")
        tbl = ds.dataset(opt_path, format="parquet").to_table(
            columns=["date", "expiry", "strike", "bid", "ask"], filter=filt
        )
        df = tbl.to_pandas()
        df["date"] = df["date"].astype(str).str[:10]
        df["expiry"] = df["expiry"].astype(str).str[:10]
        df["strike"] = df["strike"].astype(np.float64)
        df["bid"] = df["bid"].astype(np.float64)
        df["ask"] = df["ask"].astype(np.float64)

        # Sort by (date, expiry, strike) and keep first duplicate to match Q.set_index().sort_index() + [0]
        df.sort_values(["date", "expiry", "strike"], kind="mergesort", inplace=True)
        dup_count = int(df.duplicated(subset=["date", "expiry", "strike"]).sum())
        if dup_count:
            df = df.drop_duplicates(subset=["date", "expiry", "strike"], keep="first")
        self.dup_count = dup_count
        self.n_rows = len(df)

        # Map date string -> SPY index i (only dates in d)
        self.d = d
        self.date_to_idx = {ds_: idx for idx, ds_ in enumerate(d)}
        self.d_ord = np.array([date_to_ord(ds_) for ds_ in d], dtype=np.int32)

        # Build fast lookup dicts:
        # 1) bid_map[(date_str, exp_str, strike)] = bid
        dates_v = df["date"].values
        exps_v = df["expiry"].values
        strikes_v = df["strike"].values
        bids_v = df["bid"].values
        asks_v = df["ask"].values

        self.bid_map = dict(zip(zip(dates_v, exps_v, strikes_v), bids_v))

        # 2) day_exps[date_str] = list of (exp_str, exp_ord, filtered_strikes, filtered_asks)
        #    NOTE: Preserve ALL listed expiries on date_str BEFORE ask/bid filter, matching optB_partAX:48!
        day_exps = {}
        n_df = len(df)
        if n_df > 0:
            # Find group boundaries on sorted (date, expiry)
            d_change = np.empty(n_df, dtype=bool)
            d_change[0] = True
            d_change[1:] = (dates_v[1:] != dates_v[:-1]) | (exps_v[1:] != exps_v[:-1])
            starts = np.flatnonzero(d_change)
            ends = np.r_[starts[1:], n_df]
            exp_ord_cache = {}
            for s, e in zip(starts, ends):
                ds_ = dates_v[s]
                ex_ = exps_v[s]
                eo = exp_ord_cache.get(ex_)
                if eo is None:
                    eo = date_to_ord(ex_)
                    exp_ord_cache[ex_] = eo
                st_sl = strikes_v[s:e]
                as_sl = asks_v[s:e]
                bd_sl = bids_v[s:e]
                ok = (as_sl >= 0.05) & (as_sl >= bd_sl)
                day_exps.setdefault(ds_, []).append((ex_, eo, st_sl[ok], as_sl[ok]))
        self.day_exps = day_exps
        self.entry_cache = {}
        self.ret_cache = {}
        self.load_sec = time.time() - t0

    def resolve_entry(self, i, m, md, spot):
        key = (i, m, md)
        res = self.entry_cache.get(key)
        if res is not None:
            return None if res is False else res
        ds_ = self.d[i]
        ex_list = self.day_exps.get(ds_)
        if not ex_list:
            self.entry_cache[key] = False
            return None
        d_ord_i = int(self.d_ord[i])
        chosen = None
        for item in ex_list:
            if item[1] - d_ord_i >= md:
                chosen = item
                break
        if chosen is None:
            self.entry_cache[key] = False
            return None
        ex_str, ex_ord, strikes, asks = chosen
        if len(strikes) == 0:
            self.entry_cache[key] = False
            return None
        target = m * spot
        idx = int(np.argmin(np.abs(strikes - target)))
        K = float(strikes[idx])
        if abs(K - target) > max(2.0, 0.006 * spot):
            self.entry_cache[key] = False
            return None
        ask = float(asks[idx])
        if not math.isfinite(ask) or ask <= 0:
            self.entry_cache[key] = False
            return None
        out = (ex_str, ex_ord, K, ask)
        self.entry_cache[key] = out
        return out

    def trade_returns(self, i, k, m, md, c):
        """Return (r_15, r_20, r_none) or None if entry/final exit quote is missing."""
        key = (i, k, m, md)
        cached = self.ret_cache.get(key)
        if cached is not None:
            return None if cached is False else cached

        ent = self.resolve_entry(i, m, md, float(c[i]))
        if ent is None:
            self.ret_cache[key] = False
            return None
        ex_str, ex_ord, K, ask = ent

        # Expiry clamp: kk = k if d[k] <= ex else last j in i+1..k with d[j] <= ex
        d = self.d
        if d[k] <= ex_str:
            kk = k
        else:
            kk = -1
            for j in range(k, i, -1):
                if d[j] <= ex_str:
                    kk = j
                    break
            if kk < 0:
                self.ret_cache[key] = False
                return None

        b_end = self.bid_map.get((d[kk], ex_str, K))
        if b_end is None or not math.isfinite(b_end):
            self.ret_cache[key] = False
            return None

        r_none = (b_end - ask - 2.0 * CO) / ask

        # Scan intermediate closes i+1..kk for first bid >= 1.5*ask and >= 2.0*ask
        t15 = 1.5 * ask
        t20 = 2.0 * ask
        b1_15 = None
        b1_20 = None
        bid_map = self.bid_map
        for j in range(i + 1, kk + 1):
            bj = bid_map.get((d[j], ex_str, K))
            if bj is not None and math.isfinite(bj):
                if b1_15 is None and bj >= t15:
                    b1_15 = bj
                if b1_20 is None and bj >= t20:
                    b1_20 = bj
                    break  # since t20 > t15, once b1_20 is hit both are found

        if b1_15 is None:
            r_15 = r_none
        else:
            r_15 = 0.5 * ((b1_15 - ask - 2.0 * CO) / ask + r_none)

        if b1_20 is None:
            r_20 = r_none
        else:
            r_20 = 0.5 * ((b1_20 - ask - 2.0 * CO) / ask + r_none)

        out = (r_15, r_20, r_none)
        self.ret_cache[key] = out
        return out


def score_10pct(rets, years):
    if len(rets) == 0:
        return float("nan")
    arr = np.asarray(rets, dtype=np.float64)
    return float(np.log(np.maximum(1.0 + 0.10 * arr, 1e-9)).sum() / years * 100.0)


def equity_stats(rets, frac, start_cash=5000.0):
    eq = start_cash
    peak = start_cash
    max_dd = 0.0
    for r in rets:
        eq = eq * max(1.0 + frac * r, 0.0)
        if eq > peak:
            peak = eq
        dd = 1.0 - eq / peak if peak > 0 else 1.0
        if dd > max_dd:
            max_dd = dd
    return eq, max_dd * 100.0


def run_step0(E):
    print("=== STEP 0: BASELINE REPRODUCTION CHECK ===", flush=True)
    d, c, ac, ex5 = E["d"], E["c"], E["ac"], E["ex5"]

    sig_A = build_signal(E, "A", 35, 30, None, None, None)
    sig_B = build_signal(E, "B", 35, None, 2.0, 1.5, "v1.2")
    sig_v12 = E["B0"](E["cum"] < 35) & E["above200"] & ~E["two"] & ~E["skip12"]
    sig_C = build_signal(E, "C", 35, None, None, None, "v1.2")

    T_A = schedule_trades(d, E["exit_arrays"]["5"], sig_A, "2014-01-02", "2025-12-23")
    T_B = schedule_trades(d, E["exit_arrays"]["X0"], sig_B, "2014-01-02", "2025-12-23")
    T_v12 = schedule_trades(d, E["exit_arrays"]["X0"], sig_v12, "2014-01-02", "2025-12-23")
    T_C = schedule_trades(d, E["exit_arrays"]["X0"], sig_C, "2014-01-02", "2025-12-23")

    need = set()
    for T in (T_A, T_B, T_v12, T_C):
        for i, k in T:
            need.update(d[i : k + 1])

    qb = QuoteBook(OPT_PATH, d, need_dates=need)
    print(f"Loaded Step 0 quotes: {qb.n_rows:,} rows (dups removed: {qb.dup_count}) in {qb.load_sec:.2f}s", flush=True)

    def eval_line(T, m, md):
        rows = []
        dropped = 0
        for i, k in T:
            res = qb.trade_returns(i, k, m, md, c)
            if res is None:
                dropped += 1
            else:
                rows.append((d[i], res[2]))  # partial="none"
        r_all = np.array([r for _, r in rows], dtype=np.float64)
        r_1419 = np.array([r for dt, r in rows if dt < "2020-01-01"], dtype=np.float64)
        r_2025 = np.array([r for dt, r in rows if dt >= "2020-01-01"], dtype=np.float64)
        r_1421 = np.array([r for dt, r in rows if dt < "2022-01-01"], dtype=np.float64)
        r_2225 = np.array([r for dt, r in rows if dt >= "2022-01-01"], dtype=np.float64)
        return dict(
            n=len(r_all), dropped=dropped,
            win=round(float((r_all > 0).mean() * 100.0)),
            mean=round(float(r_all.mean() * 100.0), 1),
            mean_1419=round(float(r_1419.mean() * 100.0), 1) if len(r_1419) else float("nan"),
            mean_2025=round(float(r_2025.mean() * 100.0), 1) if len(r_2025) else float("nan"),
            sc_1419=round(score_10pct(r_1419, 6.0), 2),
            sc_2025=round(score_10pct(r_2025, 6.0), 2),
            sc_1421=round(score_10pct(r_1421, 8.0), 2),
            sc_2225=round(score_10pct(r_2225, 4.0), 2),
            n_1419=len(r_1419), n_2025=len(r_2025),
            n_1421=len(r_1421), n_2225=len(r_2225),
        )

    res_A = eval_line(T_A, 1.05, 30)
    res_B = eval_line(T_B, 1.02, 7)
    res_v12 = eval_line(T_v12, 1.00, 7)
    res_C = eval_line(T_C, 1.00, 7)

    # Line 4: v1.2 SPY shares 1994-2026 (optB_partAN engine)
    T_sh = schedule_trades_partAN_shares(d, ex5, sig_v12, "1994-01-03", "2026-11-20")
    sh = np.array([ac[k] / ac[i] - 1.0 - COMM / c[i] for i, k in T_sh], dtype=np.float64)
    res_sh = dict(n=len(sh), win=round(float((sh > 0).mean() * 100.0)), mean=round(float(sh.mean() * 100.0), 2))

    # Also check with 10-day cap just for comparison
    T_sh10 = schedule_trades(d, E["exit_arrays"]["X0"], sig_v12, "1994-01-03", "2026-11-20")
    sh10 = np.array([ac[k] / ac[i] - 1.0 - COMM / c[i] for i, k in T_sh10], dtype=np.float64)

    checks = [
        ("A: 1.05x >= 30d, 5d", (res_A["n"], res_A["win"], res_A["mean"]), (20, 75, 50.9)),
        ("B: 1.02x >= 7d, X0", (res_B["n"], res_B["win"], res_B["mean"], res_B["sc_1419"], res_B["sc_2025"]), (33, 61, 38.5, 8.89, 7.93)),
        ("v1.2: 1.00x >= 7d, X0", (res_v12["n"], res_v12["win"], res_v12["mean"], res_v12["mean_1419"], res_v12["mean_2025"]), (82, 66, 19.4, -1.4, 39.3)),
        ("v1.2 shares 1994-2026", (res_sh["n"], res_sh["win"], res_sh["mean"]), (215, 79, 0.70)),
    ]

    all_ok = True
    for name, got, exp in checks:
        ok = got == exp
        if not ok:
            all_ok = False
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:24s} got={got}  expected={exp}", flush=True)

    print(f"\n  Additional baseline details:", flush=True)
    print(f"    Baseline A (F1 2014-21 / F2 2022-25): n={res_A['n_1421']}/{res_A['n_2225']} (drop {res_A['dropped']}), score={res_A['sc_1421']:+.2f}% / {res_A['sc_2225']:+.2f}%", flush=True)
    print(f"    Baseline B (F1 2014-19 / F2 2020-25): n={res_B['n_1419']}/{res_B['n_2025']} (drop {res_B['dropped']}), score={res_B['sc_1419']:+.2f}% / {res_B['sc_2025']:+.2f}%", flush=True)
    print(f"    Baseline C (F1 2014-19 / F2 2020-25): n={res_C['n_1419']}/{res_C['n_2025']} (drop {res_C['dropped']}), win={res_C['win']}%, mean={res_C['mean']:+.1f}%, score={res_C['sc_1419']:+.2f}% / {res_C['sc_2025']:+.2f}%", flush=True)
    print(f"    v1.2 shares w/ 10d cap (info): n={len(sh10)}, win={round(float((sh10>0).mean()*100))}%, mean={sh10.mean()*100:+.2f}%", flush=True)
    return all_ok, dict(A=res_A, B=res_B, v12=res_v12, C=res_C, shares_v12=res_sh)


def generate_trigger_specs(trigger):
    """Yield (sig_key, sig_params, strike_list, expiry_list)."""
    if trigger == "A":
        for rsi in GRID_A["rsi"]:
            for vix_thr in GRID_A["vix"]:
                yield (rsi, vix_thr, None, None, None), GRID_A["strike"], GRID_A["expiry"]
    elif trigger == "B":
        for rsi in GRID_B["rsi"]:
            for bb_k in GRID_B["bb_k"]:
                for fall_m in GRID_B["fall_m"]:
                    if bb_k == "off" and fall_m == "off":
                        continue
                    for ema_ver in GRID_B["ema_ver"]:
                        yield (rsi, None, bb_k, fall_m, ema_ver), GRID_B["strike"], GRID_B["expiry"]
    elif trigger == "C":
        for rsi in GRID_C["rsi"]:
            for ema_ver in GRID_C["ema_ver"]:
                yield (rsi, None, None, None, ema_ver), GRID_C["strike"], GRID_C["expiry"]
    else:
        raise ValueError(trigger)


def exit_neighbours(ex):
    fixed = ("1", "2", "3", "4", "5", "7", "10")
    if ex == "X0":
        return ["2", "3", "4"]
    idx = fixed.index(ex)
    nbrs = []
    if idx > 0:
        nbrs.append(fixed[idx - 1])
    if idx < len(fixed) - 1:
        nbrs.append(fixed[idx + 1])
    if ex in ("2", "3", "4"):
        nbrs.append("X0")
    return nbrs


def one_step_neighbours(trigger, key):
    """Return list of valid 1-step neighbour keys (differing in exactly one setting by 1 grid step)."""
    rsi, vix_thr, bb_k, fall_m, ema_ver, strike, expiry, ex, partial = key
    out = []

    def adj(seq, val):
        idx = seq.index(val)
        res = []
        if idx > 0:
            res.append(seq[idx - 1])
        if idx < len(seq) - 1:
            res.append(seq[idx + 1])
        return res

    if trigger == "A":
        for v in adj(GRID_A["rsi"], rsi):
            out.append((v, vix_thr, bb_k, fall_m, ema_ver, strike, expiry, ex, partial))
        for v in adj(GRID_A["vix"], vix_thr):
            out.append((rsi, v, bb_k, fall_m, ema_ver, strike, expiry, ex, partial))
        for v in adj(GRID_A["strike"], strike):
            out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, v, expiry, ex, partial))
        for v in adj(GRID_A["expiry"], expiry):
            out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, strike, v, ex, partial))
    elif trigger == "B":
        for v in adj(GRID_B["rsi"], rsi):
            out.append((v, vix_thr, bb_k, fall_m, ema_ver, strike, expiry, ex, partial))
        for v in adj(GRID_B["bb_k"], bb_k):
            if not (v == "off" and fall_m == "off"):
                out.append((rsi, vix_thr, v, fall_m, ema_ver, strike, expiry, ex, partial))
        for v in adj(GRID_B["fall_m"], fall_m):
            if not (bb_k == "off" and v == "off"):
                out.append((rsi, vix_thr, bb_k, v, ema_ver, strike, expiry, ex, partial))
        for v in adj(GRID_B["ema_ver"], ema_ver):
            out.append((rsi, vix_thr, bb_k, fall_m, v, strike, expiry, ex, partial))
        for v in adj(GRID_B["strike"], strike):
            out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, v, expiry, ex, partial))
        for v in adj(GRID_B["expiry"], expiry):
            out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, strike, v, ex, partial))
    elif trigger == "C":
        for v in adj(GRID_C["rsi"], rsi):
            out.append((v, vix_thr, bb_k, fall_m, ema_ver, strike, expiry, ex, partial))
        for v in adj(GRID_C["ema_ver"], ema_ver):
            out.append((rsi, vix_thr, bb_k, fall_m, v, strike, expiry, ex, partial))
        for v in adj(GRID_C["strike"], strike):
            out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, v, expiry, ex, partial))
        for v in adj(GRID_C["expiry"], expiry):
            out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, strike, v, ex, partial))

    for v in exit_neighbours(ex):
        out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, strike, expiry, v, partial))
    for v in adj(PARTIALS, partial):
        out.append((rsi, vix_thr, bb_k, fall_m, ema_ver, strike, expiry, ex, v))
    return out


def combo_key(row):
    return (
        row["rsi"], row["vix"], row["bb_k"], row["fall_m"], row["ema_ver"],
        row["strike"], row["expiry"], row["exit"], row["partial"],
    )


def spearman_corr(x, y):
    sx = pd.Series(x, dtype=np.float64).rank(method="average")
    sy = pd.Series(y, dtype=np.float64).rank(method="average")
    if sx.nunique() < 2 or sy.nunique() < 2:
        return float("nan")
    return float(sx.corr(sy))


def run_full_grid(E):
    t_start = time.time()
    step0_ok, step0_info = run_step0(E)
    if not step0_ok:
        print("FATAL: Step 0 baseline reproduction failed. Stopping.", flush=True)
        sys.exit(1)

    d, c, ac = E["d"], E["c"], E["ac"]
    print("\n=== LOADING FULL 2014-2025 CALL QUOTE BOOK ===", flush=True)
    qb = QuoteBook(OPT_PATH, d, need_dates=None)
    print(f"Loaded {qb.n_rows:,} call quote rows (dups removed: {qb.dup_count}) in {qb.load_sec:.2f}s", flush=True)

    all_rows = []
    summary = {"step0": step0_info, "triggers": {}}

    for trigger in ("A", "B", "C"):
        tg_t0 = time.time()
        fcfg = FOLDS[trigger]
        split_dt = fcfg["split"]
        yrs1, yrs2 = fcfg["yrs1"], fcfg["yrs2"]
        min_tr = fcfg["min_trades"]

        tg_rows = []
        sig_specs = list(generate_trigger_specs(trigger))
        print(f"\n=== TRIGGER {trigger}: {len(sig_specs)} signal masks x {len(EXITS)} exits ===", flush=True)

        for sig_params, strike_list, expiry_list in sig_specs:
            rsi, vix_thr, bb_k, fall_m, ema_ver = sig_params
            sig_mask = build_signal(E, trigger, rsi, vix_thr, bb_k, fall_m, ema_ver)

            for ex_str in EXITS:
                ex_arr = E["exit_arrays"][ex_str]
                # 1994-2013 shares (depends only on signal + exit)
                T_old = schedule_trades(d, ex_arr, sig_mask, "1994-01-03", "2013-12-31")
                sh_n = len(T_old)
                if sh_n > 0:
                    sh_rets = np.array([ac[k] / ac[i] - 1.0 - COMM / c[i] for i, k in T_old], dtype=np.float64)
                    sh_mean = float(sh_rets.mean() * 100.0)
                    sh_win = float((sh_rets > 0).mean() * 100.0)
                else:
                    sh_mean = float("nan")
                    sh_win = float("nan")

                # 2014-2025 option trade schedule
                T_opt = schedule_trades(d, ex_arr, sig_mask, "2014-01-02", "2025-12-23")
                is_f1 = [d[i] < split_dt for i, _ in T_opt]

                for m in strike_list:
                    for md in expiry_list:
                        # Compute all 3 partial variants simultaneously
                        r_f1 = ([], [], [])  # 1.5x, 2.0x, none
                        r_f2 = ([], [], [])
                        drop_f1 = 0
                        drop_f2 = 0
                        for (i, k), f1_flag in zip(T_opt, is_f1):
                            res = qb.trade_returns(i, k, m, md, c)
                            if res is None:
                                if f1_flag:
                                    drop_f1 += 1
                                else:
                                    drop_f2 += 1
                            else:
                                tgt = r_f1 if f1_flag else r_f2
                                tgt[0].append(res[0])
                                tgt[1].append(res[1])
                                tgt[2].append(res[2])

                        for p_idx, partial in enumerate(PARTIALS):
                            a1 = np.asarray(r_f1[p_idx], dtype=np.float64)
                            a2 = np.asarray(r_f2[p_idx], dtype=np.float64)
                            n1 = len(a1)
                            n2 = len(a2)
                            n_tot = n1 + n2

                            if n1 > 0:
                                win1 = float((a1 > 0).mean() * 100.0)
                                mean1 = float(a1.mean() * 100.0)
                                sc1 = float(np.log(np.maximum(1.0 + 0.10 * a1, 1e-9)).sum() / yrs1 * 100.0)
                            else:
                                win1 = mean1 = sc1 = float("nan")

                            if n2 > 0:
                                win2 = float((a2 > 0).mean() * 100.0)
                                mean2 = float(a2.mean() * 100.0)
                                sc2 = float(np.log(np.maximum(1.0 + 0.10 * a2, 1e-9)).sum() / yrs2 * 100.0)
                            else:
                                win2 = mean2 = sc2 = float("nan")

                            if n_tot > 0:
                                a_all = np.concatenate((a1, a2)) if (n1 and n2) else (a1 if n1 else a2)
                                win_all = float((a_all > 0).mean() * 100.0)
                                mean_all = float(a_all.mean() * 100.0)
                                sc_all = float(np.log(np.maximum(1.0 + 0.10 * a_all, 1e-9)).sum() / (yrs1 + yrs2) * 100.0)
                                _, max_dd10 = equity_stats(a_all, 0.10, start_cash=5000.0)
                            else:
                                win_all = mean_all = sc_all = max_dd10 = float("nan")

                            tg_rows.append(dict(
                                trigger=trigger,
                                rsi=rsi, vix=vix_thr, bb_k=bb_k, fall_m=fall_m, ema_ver=ema_ver,
                                strike=m, expiry=md, exit=ex_str, partial=partial,
                                n_f1=n1, drop_f1=drop_f1, win_f1=win1, mean_f1=mean1, score_f1=sc1,
                                n_f2=n2, drop_f2=drop_f2, win_f2=win2, mean_f2=mean2, score_f2=sc2,
                                n_all=n_tot, drop_all=drop_f1 + drop_f2,
                                win_all=win_all, mean_all=mean_all, score_all=sc_all,
                                max_dd10=max_dd10,
                                sh_n_9413=sh_n, sh_mean_9413=sh_mean, sh_win_9413=sh_win,
                            ))

        # ---- Apply Fixed Judging Rules 1-6 for this trigger ----
        by_key = {combo_key(r): r for r in tg_rows}
        base_spec = BASELINES[trigger]
        base_k = (
            base_spec["rsi"], base_spec["vix"], base_spec["bb_k"], base_spec["fall_m"],
            base_spec["ema_ver"], base_spec["strike"], base_spec["expiry"],
            base_spec["exit"], base_spec["partial"],
        )
        base_row = by_key[base_k]
        base_sc1 = base_row["score_f1"]
        base_sc2 = base_row["score_f2"]

        # Top-10% cutoffs on each choosing fold strictly among combos with >= min_trades on that fold
        elig_f1 = [r["score_f1"] for r in tg_rows if r["n_f1"] >= min_tr and math.isfinite(r["score_f1"])]
        elig_f2 = [r["score_f2"] for r in tg_rows if r["n_f2"] >= min_tr and math.isfinite(r["score_f2"])]
        cut_f1 = float(np.quantile(elig_f1, 0.90)) if elig_f1 else float("inf")
        cut_f2 = float(np.quantile(elig_f2, 0.90)) if elig_f2 else float("inf")

        # Rule 5: Spearman rank correlation across combinations meeting >= min_trades in BOTH folds
        both_min = [r for r in tg_rows if r["n_f1"] >= min_tr and r["n_f2"] >= min_tr]
        both_any = [r for r in tg_rows if r["n_f1"] >= 1 and r["n_f2"] >= 1]
        rho_min = spearman_corr([r["score_f1"] for r in both_min], [r["score_f2"] for r in both_min])
        rho_any = spearman_corr([r["score_f1"] for r in both_any], [r["score_f2"] for r in both_any])
        pass_rule5 = bool(math.isfinite(rho_min) and rho_min >= 0.20)

        # Precompute beats_both for fast Rule 4 plateau lookup
        beats_both_map = {}
        for k_, r in by_key.items():
            beats_both_map[k_] = bool(
                r["n_f1"] >= min_tr and r["n_f2"] >= min_tr
                and r["score_f1"] > base_sc1 and r["score_f2"] > base_sc2
            )

        c_min = c_r12_f1 = c_r12_f2 = c_r12 = c_r3 = c_r123 = c_r4 = c_r1234 = 0
        survivors = []

        for r in tg_rows:
            has_min = (r["n_f1"] >= min_tr) and (r["n_f2"] >= min_tr)
            p_f1_to_f2 = bool(has_min and r["score_f1"] >= cut_f1 and r["score_f2"] > base_sc2)
            p_f2_to_f1 = bool(has_min and r["score_f2"] >= cut_f2 and r["score_f1"] > base_sc1)
            p_r12 = p_f1_to_f2 and p_f2_to_f1
            p_r3 = bool(r["sh_n_9413"] > 0 and math.isfinite(r["sh_mean_9413"]) and r["sh_mean_9413"] > 0.0 and r["sh_win_9413"] >= 60.0)

            nbrs = one_step_neighbours(trigger, combo_key(r))
            n_nbr = len(nbrs)
            n_nbr_pass = sum(1 for nk in nbrs if beats_both_map.get(nk, False))
            nbr_frac = (n_nbr_pass / n_nbr) if n_nbr > 0 else 0.0
            p_r4 = bool(nbr_frac >= 0.70)

            p_all = p_r12 and p_r3 and p_r4 and pass_rule5

            r["pass_min_trades"] = has_min
            r["pass_f1_to_f2"] = p_f1_to_f2
            r["pass_f2_to_f1"] = p_f2_to_f1
            r["pass_rule12"] = p_r12
            r["pass_rule3"] = p_r3
            r["nbr_pass"] = n_nbr_pass
            r["nbr_total"] = n_nbr
            r["nbr_frac"] = round(nbr_frac, 4)
            r["pass_rule4"] = p_r4
            r["pass_rule5"] = pass_rule5
            r["pass_all"] = p_all
            r["is_baseline"] = (combo_key(r) == base_k)
            r["is_candidate"] = False

            if has_min:
                c_min += 1
            if p_f1_to_f2:
                c_r12_f1 += 1
            if p_f2_to_f1:
                c_r12_f2 += 1
            if p_r12:
                c_r12 += 1
            if p_r3:
                c_r3 += 1
            if p_r12 and p_r3:
                c_r123 += 1
            if p_r4:
                c_r4 += 1
            if p_r12 and p_r3 and p_r4:
                c_r1234 += 1
                survivors.append(r)

        # Rule 6: select at most one v2.1 candidate if Rule 5 passed
        cand_max = None
        cand_min = None
        if pass_rule5 and survivors:
            survivors_by_max = sorted(
                survivors,
                key=lambda r: (max(r["score_f1"], r["score_f2"]), min(r["score_f1"], r["score_f2"]), r["n_all"]),
                reverse=True,
            )
            survivors_by_min = sorted(
                survivors,
                key=lambda r: (min(r["score_f1"], r["score_f2"]), max(r["score_f1"], r["score_f2"]), r["n_all"]),
                reverse=True,
            )
            cand_max = survivors_by_max[0]
            cand_min = survivors_by_min[0]
            cand_max["is_candidate"] = True

        # Post-step-6 sizing check if candidate exists (plus baseline)
        def sizing_table_for(row):
            sig_m = build_signal(E, trigger, row["rsi"], row["vix"], row["bb_k"], row["fall_m"], row["ema_ver"])
            T_ = schedule_trades(d, E["exit_arrays"][row["exit"]], sig_m, "2014-01-02", "2025-12-23")
            p_i = PARTIALS.index(row["partial"])
            rets = []
            trade_log = []
            for i, k in T_:
                res = qb.trade_returns(i, k, row["strike"], row["expiry"], c)
                if res is not None:
                    rets.append(res[p_i])
                    ent = qb.resolve_entry(i, row["strike"], row["expiry"], float(c[i]))
                    trade_log.append(dict(
                        entry_date=d[i], exit_date=d[k], spot=round(float(c[i]), 2),
                        expiry=ent[0], strike=ent[2], ask=round(ent[3], 3), ret=round(res[p_i] * 100.0, 2),
                    ))
            sz = {}
            for pct in (5, 10, 15, 25, 40):
                end_v, dd_v = equity_stats(rets, pct / 100.0, start_cash=5000.0)
                sz[str(pct)] = dict(end_5k=round(end_v), mult=round(end_v / 5000.0, 2), max_dd=round(dd_v, 1))
            return sz, trade_log

        base_sz, _ = sizing_table_for(base_row)
        cand_sz, cand_trades = sizing_table_for(cand_max) if cand_max else (None, None)

        tg_elapsed = time.time() - tg_t0
        print(
            f"  Done {len(tg_rows):,} combos in {tg_elapsed:.1f}s | "
            f"baseline score: {base_sc1:+.2f}% / {base_sc2:+.2f}% (n={base_row['n_f1']}/{base_row['n_f2']}, drop={base_row['drop_all']})",
            flush=True,
        )
        print(
            f"  Top-10% cutoffs: F1>={cut_f1:+.2f}% (n_elig={len(elig_f1)}), F2>={cut_f2:+.2f}% (n_elig={len(elig_f2)})",
            flush=True,
        )
        print(
            f"  Counts: min_tr={c_min:,} | F1->F2={c_r12_f1:,} | F2->F1={c_r12_f2:,} | "
            f"Rule1-2(both)={c_r12:,} | Rule3(94-13)={c_r3:,} | R12+R3={c_r123:,} | "
            f"Rule4(plateau)={c_r4:,} | R1-4={c_r1234:,}",
            flush=True,
        )
        print(
            f"  Rule 5 Spearman rho (min_tr both, n={len(both_min):,}): {rho_min:+.4f} "
            f"(all >=1 trade, n={len(both_any):,}: {rho_any:+.4f}) -> {'PASS' if pass_rule5 else 'FAIL (< 0.20)'}",
            flush=True,
        )
        if not pass_rule5:
            print(f"  VERDICT {trigger}: the grid cannot choose settings for this trigger (keep v2.0)", flush=True)
        elif cand_max is None:
            print(f"  VERDICT {trigger}: keep v2.0 (0 combinations passed Rules 1-4)", flush=True)
        else:
            print(
                f"  VERDICT {trigger}: v2.1 CANDIDATE -> {combo_key(cand_max)} | "
                f"n={cand_max['n_all']} ({cand_max['n_f1']}/{cand_max['n_f2']}), "
                f"win={cand_max['win_all']:.1f}%, mean={cand_max['mean_all']:+.1f}%, "
                f"score={cand_max['score_f1']:+.2f}% / {cand_max['score_f2']:+.2f}%, "
                f"max_dd10={cand_max['max_dd10']:.1f}%, plateau={cand_max['nbr_pass']}/{cand_max['nbr_total']} ({cand_max['nbr_frac']*100:.0f}%)",
                flush=True,
            )
            if combo_key(cand_min) != combo_key(cand_max):
                print(
                    f"    Note: max(min_fold) tie-rule would pick {combo_key(cand_min)} "
                    f"(score={cand_min['score_f1']:+.2f}% / {cand_min['score_f2']:+.2f}%)",
                    flush=True,
                )

        # Save top 5 R1-4 survivors (even if Rule 5 failed, for transparent diagnostic reporting)
        top_r14 = sorted(
            survivors,
            key=lambda r: (max(r["score_f1"], r["score_f2"]), min(r["score_f1"], r["score_f2"])),
            reverse=True,
        )[:5]

        summary["triggers"][trigger] = dict(
            n_combos=len(tg_rows),
            fold_labels=(fcfg["label1"], fcfg["label2"]),
            min_trades=min_tr,
            baseline=base_row,
            baseline_sizing=base_sz,
            cut_f1=round(cut_f1, 4),
            cut_f2=round(cut_f2, 4),
            n_elig_f1=len(elig_f1),
            n_elig_f2=len(elig_f2),
            counts=dict(
                min_trades=c_min, f1_to_f2=c_r12_f1, f2_to_f1=c_r12_f2,
                rule12=c_r12, rule3=c_r3, rule12_and_3=c_r123,
                rule4=c_r4, rule1_to_4=c_r1234,
            ),
            spearman_min_trades=round(rho_min, 4) if math.isfinite(rho_min) else None,
            spearman_n_min_trades=len(both_min),
            spearman_all_ge1=round(rho_any, 4) if math.isfinite(rho_any) else None,
            spearman_n_all_ge1=len(both_any),
            pass_rule5=pass_rule5,
            candidate=cand_max,
            candidate_min_fold_alt=(cand_min if (cand_min and cand_max and combo_key(cand_min) != combo_key(cand_max)) else None),
            candidate_sizing=cand_sz,
            candidate_sample_trades=(cand_trades[:10] if cand_trades else None),
            top_r14_survivors=top_r14,
        )
        all_rows.extend(tg_rows)

    # Save full CSV (never drop losing combinations)
    print(f"\nWriting {len(all_rows):,} rows to {RESULTS_CSV} ...", flush=True)
    df_out = pd.DataFrame(all_rows)
    # Round floats cleanly for CSV readability while preserving full precision where needed
    for col in ("win_f1", "mean_f1", "score_f1", "win_f2", "mean_f2", "score_f2",
                "win_all", "mean_all", "score_all", "max_dd10", "sh_mean_9413", "sh_win_9413"):
        df_out[col] = df_out[col].round(3)
    df_out.to_csv(RESULTS_CSV, index=False)

    with open(SUMMARY_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str)

    print(f"DONE in {time.time() - t_start:.1f}s. Saved {RESULTS_CSV} and {SUMMARY_JSON}.", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step0", action="store_true", help="Run Step 0 baseline reproduction check only")
    ap.add_argument("--full", action="store_true", help="Run Step 0 + full 96,480-combination grid")
    args = ap.parse_args()

    E = load_engine()
    if args.step0 and not args.full:
        ok, _ = run_step0(E)
        sys.exit(0 if ok else 1)
    elif args.full:
        run_full_grid(E)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
