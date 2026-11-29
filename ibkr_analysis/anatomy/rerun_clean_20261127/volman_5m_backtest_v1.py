"""Bob Volman 5-Minute Price Action Backtester (1-minute exact execution + 200x random controls).

Strictly implements:
  D:\\0dte\\ibkr_analysis\\anatomy\\ag_intraday\\PREREG_2026-11-27_volman-5m_v1.md
Data:
  D:\\0dte\\market_data\\hf_spy_stock_1m_clean.parquet (2016-2025 RTH 1m bars)
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
HF_SPY = pathlib.Path(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet")
HALF_SPREAD = 0.01  # $0.01/share each side ($0.02 round trip)


def load_1m_and_5m():
    t0 = time.time()
    df = pd.read_parquet(HF_SPY, columns=["ts", "open", "high", "low", "close"])
    ts_ny = pd.to_datetime(df["ts"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    df["date"] = ts_ny.dt.strftime("%Y-%m-%d")
    df["m"] = ts_ny.dt.hour * 60 + ts_ny.dt.minute  # bar START minute: 570 (09:30) .. 959 (15:59)
    df = df[(df["date"] >= "2016-01-01") & (df["date"] <= "2025-12-31") & (df["m"] >= 570) & (df["m"] <= 959)].copy()
    df = df.sort_values(["date", "m"]).drop_duplicates(["date", "m"], keep="last").reset_index(drop=True)

    # Build fast per-day 1m array cache: date -> (m_arr, o, h, l, c)
    day_1m = {}
    for d, g in df.groupby("date", sort=False):
        day_1m[d] = (
            g["m"].to_numpy(dtype=np.int32),
            g["open"].to_numpy(dtype=np.float64),
            g["high"].to_numpy(dtype=np.float64),
            g["low"].to_numpy(dtype=np.float64),
            g["close"].to_numpy(dtype=np.float64),
        )

    # Aggregate strictly completed 5-minute bars (09:30-09:35 -> b5=0, end_m=575; ...; 15:55-16:00 -> b5=77, end_m=960)
    df["b5"] = (df["m"] - 570) // 5
    b5 = (
        df.groupby(["date", "b5"], sort=True, as_index=False)
        .agg(
            open=("open", "first"),
            high=("high", "max"),
            low=("low", "min"),
            close=("close", "last"),
            n_1m=("m", "count"),
        )
    )
    b5 = b5[b5["n_1m"] == 5].sort_values(["date", "b5"]).reset_index(drop=True)
    b5["start_m"] = 570 + b5["b5"] * 5
    b5["end_m"] = b5["start_m"] + 5

    # Continuous RTH 5m indicators (strictly causal)
    c = b5["close"]
    h = b5["high"]
    l = b5["low"]
    pc = c.shift(1)
    tr = pd.concat([(h - l), (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    b5["ema25"] = c.ewm(span=25, adjust=False).mean()
    b5["atr14"] = tr.ewm(alpha=1.0 / 14.0, adjust=False).mean()

    # Prior 20-day rolling median ATR (strictly shifted by 1 trading day!)
    day_atr = b5.groupby("date", sort=True)["atr14"].median()
    med_atr20 = day_atr.shift(1).rolling(20, min_periods=5).median()
    b5["med_atr20"] = b5["date"].map(med_atr20)

    print(f"Loaded {len(df):,} 1m bars and {len(b5):,} complete 5m bars across {len(day_1m)} days in {time.time()-t0:.1f}s", flush=True)
    return day_1m, b5


def count_separated_touches(arr: np.ndarray, level: float, tol: float, min_sep: int = 2) -> int:
    hits = np.flatnonzero(np.abs(arr - level) <= tol)
    if len(hits) == 0:
        return 0
    cnt = 1
    last = int(hits[0])
    for idx in hits[1:]:
        if int(idx) - last >= min_sep:
            cnt += 1
            last = int(idx)
    return cnt


def simulate_1m_bracket(m_arr, o_arr, h_arr, l_arr, c_arr, start_idx: int, direction: int, entry_px: float, stop_dist: float, tgt_dist: float):
    """Walk forward minute-by-minute from entry minute to 15:55 NY. Conservative stop-first tie-break."""
    stop_px = entry_px - direction * stop_dist
    tgt_px = entry_px + direction * tgt_dist
    n = len(m_arr)

    # Inside entry minute itself: only allow adverse stop if close breached stop (never optimistic same-bar target)
    if (direction == 1 and c_arr[start_idx] <= stop_px) or (direction == -1 and c_arr[start_idx] >= stop_px):
        exit_px = stop_px - direction * HALF_SPREAD
        net_r = (direction * (exit_px - entry_px)) / stop_dist
        return net_r, "STOP_SAME_MIN", int(m_arr[start_idx])

    for j in range(start_idx + 1, n):
        if m_arr[j] >= 955:
            exit_px = o_arr[j] - direction * HALF_SPREAD
            net_r = (direction * (exit_px - entry_px)) / stop_dist
            return net_r, "EOD", int(m_arr[j])
        if direction == 1:
            hit_stop = l_arr[j] <= stop_px
            hit_tgt = h_arr[j] >= tgt_px
        else:
            hit_stop = h_arr[j] >= stop_px
            hit_tgt = l_arr[j] <= tgt_px
        if hit_stop:  # Conservative: if both hit in same 1m bar, STOP wins
            exit_px = stop_px - direction * HALF_SPREAD
            net_r = (direction * (exit_px - entry_px)) / stop_dist
            return net_r, "STOP", int(m_arr[j])
        if hit_tgt:
            exit_px = tgt_px - direction * HALF_SPREAD
            net_r = (direction * (exit_px - entry_px)) / stop_dist
            return net_r, "TARGET", int(m_arr[j])

    # Fallback last bar of day
    exit_px = c_arr[-1] - direction * HALF_SPREAD
    net_r = (direction * (exit_px - entry_px)) / stop_dist
    return net_r, "EOD", int(m_arr[-1])


def scan_day_setups(g5: pd.DataFrame, d1m) -> list[dict]:
    """Detect all 5 Volman setups on one trading day's 5m bars and execute on 1m bars."""
    m_arr, o1, h1, l1, c1 = d1m
    n5 = len(g5)
    if n5 < 35:
        return []

    O = g5["open"].to_numpy()
    H = g5["high"].to_numpy()
    L = g5["low"].to_numpy()
    C = g5["close"].to_numpy()
    R = H - L
    EMA = g5["ema25"].to_numpy()
    ATR = g5["atr14"].to_numpy()
    MED = g5["med_atr20"].to_numpy()
    END_M = g5["end_m"].to_numpy()
    B5_IDX = g5["b5"].to_numpy()
    date_s = str(g5["date"].iloc[0])

    # Map minute -> index in 1m arrays
    m_to_idx = {int(m_arr[k]): k for k in range(len(m_arr))}

    # Track non-overlapping exit minute per (setup, bracket)
    busy_until = {}
    trades = []

    for i in range(28, n5 - 1):
        # Must be consecutive 5m bar next
        if B5_IDX[i + 1] != B5_IDX[i] + 1:
            continue
        em = int(END_M[i])
        if em < 590 or em > 915:  # 09:50 .. 15:15 NY
            continue
        atr = ATR[i]
        med = MED[i]
        if not (np.isfinite(atr) and atr > 0.02 and np.isfinite(med) and med > 0):
            continue
        # Volman Skip Rules #4 & #5
        if atr < 0.40 * med or atr > 2.20 * med:
            continue
        if R[i] > 1.80 * atr or R[i] <= 0:
            continue
        if abs(C[i] - EMA[i]) > 1.50 * atr:
            continue

        # Dominant pressure
        above6 = int(np.sum(C[i - 5 : i + 1] > EMA[i - 5 : i + 1]))
        below6 = int(np.sum(C[i - 5 : i + 1] < EMA[i - 5 : i + 1]))
        dom = 1 if (EMA[i] > EMA[i - 5] and above6 >= 4) else (-1 if (EMA[i] < EMA[i - 5] and below6 >= 4) else 0)
        if dom == 0:
            continue

        # Signal bar direction alignment (Volman p. 81)
        if dom == 1 and (O[i] - C[i]) > 0.35 * R[i]:
            continue
        if dom == -1 and (C[i] - O[i]) > 0.35 * R[i]:
            continue

        # Detect which of the 5 setups fire on bar i
        fired = []  # list of (setup_name, trigger_px, struct_stop_ref)

        if dom == 1:
            # 1. PB (Pattern Break — Buildup squeeze at multi-touch horizontal resistance + 25-EMA)
            win_h = H[i - 24 : i - 3]
            B = float(np.max(win_h))
            if count_separated_touches(win_h, B, 0.15 * atr, 2) >= 2:
                bu_h = float(np.max(H[i - 3 : i + 1]))
                bu_l = float(np.min(L[i - 3 : i + 1]))
                if (
                    bu_h <= B + 0.15 * atr
                    and bu_l >= B - 1.50 * atr
                    and (bu_h - bu_l) <= 1.75 * atr
                    and EMA[i] <= B + 0.20 * atr
                    and (B - EMA[i]) <= 1.40 * atr
                    and (B - C[i]) <= 0.50 * atr
                ):
                    fired.append(("PB", max(H[i], B) + 0.01, bu_l - 0.02))

            # 2. PBP (Pattern Break Pullback — Post-break ceiling test on broken barrier)
            win_h2 = H[i - 28 : i - 7]
            B2 = float(np.max(win_h2))
            if count_separated_touches(win_h2, B2, 0.15 * atr, 2) >= 2:
                if float(np.max(C[i - 7 : i - 1])) > B2 + 0.25 * atr:
                    pb_lo = float(np.min(L[i - 1 : i + 1]))
                    if (B2 - 0.40 * atr) <= pb_lo <= (B2 + 0.25 * atr) and pb_lo >= EMA[i] - 0.40 * atr and C[i] > B2:
                        fired.append(("PBP", H[i] + 0.01, float(np.min(L[i - 3 : i + 1])) - 0.02))

            # 3. PBC (Pattern Break Combi — Powerbar + Inside Bar at S&R / 25-EMA)
            r_prev = R[i - 1]
            if (
                r_prev >= 0.90 * atr
                and (C[i - 1] - O[i - 1]) >= 0.60 * r_prev
                and H[i - 1] >= float(np.max(H[i - 13 : i - 1])) - 0.25 * atr
                and H[i] <= H[i - 1] + 0.02
                and L[i] >= L[i - 1] - 0.02
                and R[i] <= 0.70 * r_prev
                and C[i] >= 0.5 * (H[i - 1] + L[i - 1])
            ):
                fired.append(("PBC", H[i] + 0.01, float(np.min(L[i - 1 : i + 1])) - 0.02))

            # 4. PR (Pullback Reversal — 35-68% orderly diagonal pullback to 25-EMA)
            sh_rel = int(np.argmax(H[i - 10 : i - 2]))
            sh_idx = (i - 10) + sh_rel
            H1 = float(H[sh_idx])
            L0 = float(np.min(L[max(0, sh_idx - 12) : sh_idx]))
            swing = H1 - L0
            if swing >= 2.0 * atr:
                pb_low = float(np.min(L[sh_idx + 1 : i + 1]))
                retr = (H1 - pb_low) / swing
                imp_rng = float(np.mean(R[max(0, sh_idx - 6) : sh_idx + 1]))
                pb_rng = float(np.mean(R[sh_idx + 1 : i + 1]))
                if (
                    0.35 <= retr <= 0.68
                    and float(np.min(L[i - 2 : i + 1])) <= EMA[i] + 0.25 * atr
                    and C[i] >= EMA[i] - 0.35 * atr
                    and pb_rng <= 1.15 * max(imp_rng, 1e-6)
                ):
                    fired.append(("PR", H[i] + 0.01, float(np.min(L[i - 3 : i + 1])) - 0.02))

            # 5. BFF (Break for Failure — Counter-trend box break trapped at trending 25-EMA)
            if EMA[i] > EMA[i - 8]:
                s_box = float(np.min(L[i - 10 : i - 2]))
                min_brk = float(np.min(L[i - 2 : i + 1]))
                if s_box >= EMA[i] - 0.20 * atr and min_brk < s_box - 0.05 * atr and min_brk >= EMA[i] - 0.55 * atr and H[i] >= s_box:
                    fired.append(("BFF", H[i] + 0.01, min_brk - 0.02))

        else:  # dom == -1 (exact mirror for Short)
            # 1. PB
            win_l = L[i - 24 : i - 3]
            B = float(np.min(win_l))
            if count_separated_touches(win_l, B, 0.15 * atr, 2) >= 2:
                bu_h = float(np.max(H[i - 3 : i + 1]))
                bu_l = float(np.min(L[i - 3 : i + 1]))
                if (
                    bu_l >= B - 0.15 * atr
                    and bu_h <= B + 1.50 * atr
                    and (bu_h - bu_l) <= 1.75 * atr
                    and EMA[i] >= B - 0.20 * atr
                    and (EMA[i] - B) <= 1.40 * atr
                    and (C[i] - B) <= 0.50 * atr
                ):
                    fired.append(("PB", min(L[i], B) - 0.01, bu_h + 0.02))

            # 2. PBP
            win_l2 = L[i - 28 : i - 7]
            B2 = float(np.min(win_l2))
            if count_separated_touches(win_l2, B2, 0.15 * atr, 2) >= 2:
                if float(np.min(C[i - 7 : i - 1])) < B2 - 0.25 * atr:
                    pb_hi = float(np.max(H[i - 1 : i + 1]))
                    if (B2 - 0.25 * atr) <= pb_hi <= (B2 + 0.40 * atr) and pb_hi <= EMA[i] + 0.40 * atr and C[i] < B2:
                        fired.append(("PBP", L[i] - 0.01, float(np.max(H[i - 3 : i + 1])) + 0.02))

            # 3. PBC
            r_prev = R[i - 1]
            if (
                r_prev >= 0.90 * atr
                and (O[i - 1] - C[i - 1]) >= 0.60 * r_prev
                and L[i - 1] <= float(np.min(L[i - 13 : i - 1])) + 0.25 * atr
                and H[i] <= H[i - 1] + 0.02
                and L[i] >= L[i - 1] - 0.02
                and R[i] <= 0.70 * r_prev
                and C[i] <= 0.5 * (H[i - 1] + L[i - 1])
            ):
                fired.append(("PBC", L[i] - 0.01, float(np.max(H[i - 1 : i + 1])) + 0.02))

            # 4. PR
            sl_rel = int(np.argmin(L[i - 10 : i - 2]))
            sl_idx = (i - 10) + sl_rel
            L1 = float(L[sl_idx])
            H0 = float(np.max(H[max(0, sl_idx - 12) : sl_idx]))
            swing = H0 - L1
            if swing >= 2.0 * atr:
                pb_hi = float(np.max(H[sl_idx + 1 : i + 1]))
                retr = (pb_hi - L1) / swing
                imp_rng = float(np.mean(R[max(0, sl_idx - 6) : sl_idx + 1]))
                pb_rng = float(np.mean(R[sl_idx + 1 : i + 1]))
                if (
                    0.35 <= retr <= 0.68
                    and float(np.max(H[i - 2 : i + 1])) >= EMA[i] - 0.25 * atr
                    and C[i] <= EMA[i] + 0.35 * atr
                    and pb_rng <= 1.15 * max(imp_rng, 1e-6)
                ):
                    fired.append(("PR", L[i] - 0.01, float(np.max(H[i - 3 : i + 1])) + 0.02))

            # 5. BFF
            if EMA[i] < EMA[i - 8]:
                r_box = float(np.max(H[i - 10 : i - 2]))
                max_brk = float(np.max(H[i - 2 : i + 1]))
                if r_box <= EMA[i] + 0.20 * atr and max_brk > r_box + 0.05 * atr and max_brk <= EMA[i] + 0.55 * atr and L[i] <= r_box:
                    fired.append(("BFF", L[i] - 0.01, max_brk + 0.02))

        if not fired:
            continue

        # Check trigger inside the NEXT 5-minute bar (minutes em .. em+4)
        next_mins = [em + k for k in range(5) if (em + k) in m_to_idx]
        if not next_mins:
            continue

        for sname, trig, struct_ref in fired:
            # Find first minute in next 5m bar that hits trigger
            trig_idx = None
            entry_raw = None
            for mm in next_mins:
                k1 = m_to_idx[mm]
                if dom == 1 and h1[k1] >= trig:
                    trig_idx = k1
                    entry_raw = max(o1[k1], trig) + HALF_SPREAD
                    break
                if dom == -1 and l1[k1] <= trig:
                    trig_idx = k1
                    entry_raw = min(o1[k1], trig) - HALF_SPREAD
                    break
            if trig_idx is None:
                continue

            entry_m = int(m_arr[trig_idx])
            # Evaluate BOTH pre-registered 1:2 brackets
            s_atr = float(atr)
            s_raw = abs(entry_raw - struct_ref)
            s_struct = float(np.clip(s_raw, 0.75 * atr, 1.50 * atr))

            for bname, stop_d in (("ATR_1_2", s_atr), ("STRUCT_1_2", s_struct)):
                key = (sname, bname)
                if entry_m <= busy_until.get(key, -1):
                    continue
                net_r, reason, exit_m = simulate_1m_bracket(m_arr, o1, h1, l1, c1, trig_idx, dom, entry_raw, stop_d, 2.0 * stop_d)
                busy_until[key] = exit_m
                trades.append({
                    "date": date_s,
                    "year": date_s[:4],
                    "setup": sname,
                    "bracket": bname,
                    "dir": dom,
                    "entry_m": entry_m,
                    "exit_m": exit_m,
                    "entry_px": round(entry_raw, 4),
                    "stop_dist": round(stop_d, 4),
                    "tgt_dist": round(2.0 * stop_d, 4),
                    "net_r": round(net_r, 4),
                    "reason": reason,
                })

    return trades


def day_block_boot_mean(tdf: pd.DataFrame, n_boot: int = 1000, seed: int = 42, alpha_bonf: float = 0.05 / 12.0):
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
    lo_bonf = float(np.quantile(means, q_b))
    return float(lo95), float(hi95), lo_bonf


def matched_random_control(tdf: pd.DataFrame, day_1m: dict, n_trials: int = 200, seed: int = 123):
    """200 matched random trials: same day, same direction, same stop/tgt $, entry within +/-60m inside [590..915]."""
    if len(tdf) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    rows = list(tdf[["date", "dir", "entry_m", "stop_dist", "tgt_dist"]].itertuples(index=False))
    # Pre-index valid candidate entry indices per trade
    cand_lists = []
    for d, dr, em, sd, td in rows:
        m_arr, o1, h1, l1, c1 = day_1m[d]
        lo_m = max(590, int(em) - 60)
        hi_m = min(915, int(em) + 60)
        idxs = np.flatnonzero((m_arr >= lo_m) & (m_arr <= hi_m))
        cand_lists.append((m_arr, o1, h1, l1, c1, idxs, int(dr), float(sd), float(td)))

    trial_means = np.empty(n_trials, dtype=float)
    for t in range(n_trials):
        tot = 0.0
        cnt = 0
        for m_arr, o1, h1, l1, c1, idxs, dr, sd, td in cand_lists:
            if len(idxs) == 0:
                continue
            k1 = int(idxs[rng.integers(0, len(idxs))])
            epx = o1[k1] + dr * HALF_SPREAD
            nr, _, _ = simulate_1m_bracket(m_arr, o1, h1, l1, c1, k1, dr, epx, sd, td)
            tot += nr
            cnt += 1
        trial_means[t] = tot / max(cnt, 1)

    obs_mean = float(tdf["net_r"].mean())
    p_val = float(np.mean(trial_means >= obs_mean))
    return float(np.mean(trial_means)), float(np.quantile(trial_means, 0.95)), p_val


def summarize_slice(tdf: pd.DataFrame) -> dict:
    if len(tdf) == 0:
        return {"n": 0, "win_pct": None, "mean_r": None, "sum_r": 0.0, "pf": None}
    r = tdf["net_r"].to_numpy()
    wins = r[r > 0]
    losses = -r[r < 0]
    pf = float(np.sum(wins) / np.sum(losses)) if np.sum(losses) > 0 else float("inf")
    return {
        "n": int(len(r)),
        "win_pct": round(float(np.mean(r > 0) * 100.0), 1),
        "mean_r": round(float(np.mean(r)), 4),
        "sum_r": round(float(np.sum(r)), 2),
        "pf": round(pf, 3) if np.isfinite(pf) else None,
    }


def main():
    t0 = time.time()
    day_1m, b5 = load_1m_and_5m()

    print("Scanning all 5 Volman setups across 2016-2025...", flush=True)
    all_trades = []
    for d, g5 in b5.groupby("date", sort=True):
        if d in day_1m:
            all_trades.extend(scan_day_setups(g5, day_1m[d]))

    tdf = pd.DataFrame(all_trades)
    print(f"Generated {len(tdf):,} executed trades across 10 years in {time.time()-t0:.1f}s", flush=True)

    # Add pooled ALL_VOLMAN per bracket (deduplicating overlapping entries on the same minute/day)
    pooled_rows = []
    for bname in ("ATR_1_2", "STRUCT_1_2"):
        sub = tdf[tdf["bracket"] == bname].sort_values(["date", "entry_m"]).copy()
        busy = {}
        for r in sub.to_dict("records"):
            d = r["date"]
            if r["entry_m"] <= busy.get(d, -1):
                continue
            busy[d] = r["exit_m"]
            rr = dict(r)
            rr["setup"] = "ALL_VOLMAN"
            pooled_rows.append(rr)
    tdf_all = pd.concat([tdf, pd.DataFrame(pooled_rows)], ignore_index=True)

    summary = []
    print("\n=== VOLMAN 5-MINUTE BACKTEST RESULTS (N = 12 PRE-REGISTERED VARIANTS) ===", flush=True)
    for bname in ("ATR_1_2", "STRUCT_1_2"):
        for sname in ("PB", "PBP", "PBC", "PR", "BFF", "ALL_VOLMAN"):
            sub = tdf_all[(tdf_all["setup"] == sname) & (tdf_all["bracket"] == bname)]
            b_df = sub[sub["date"] <= "2021-12-31"]
            c_df = sub[(sub["date"] >= "2022-01-01") & (sub["date"] <= "2024-12-31")]
            h_df = sub[sub["date"] >= "2025-01-01"]

            sb = summarize_slice(b_df)
            sc = summarize_slice(c_df)
            sh = summarize_slice(h_df)

            ci_lo, ci_hi, bonf_lo = day_block_boot_mean(c_df, n_boot=1000, seed=42, alpha_bonf=0.05 / 12.0)
            rmean, rp95, p_rand = matched_random_control(c_df, day_1m, n_trials=200, seed=123)

            # Check yearly breakdown (2022, 2023, 2024)
            c_yrs = {}
            for yr in ("2022", "2023", "2024"):
                yg = c_df[c_df["year"] == yr]
                c_yrs[yr] = round(float(yg["net_r"].mean()), 4) if len(yg) else None
            yrs_pos = sum(1 for v in c_yrs.values() if v is not None and v > 0)

            passed = bool(
                sc["mean_r"] is not None
                and sc["mean_r"] > 0
                and np.isfinite(rp95)
                and sc["mean_r"] > rp95
                and np.isfinite(bonf_lo)
                and bonf_lo > 0
                and yrs_pos >= 2
            )

            row = {
                "setup": sname,
                "bracket": bname,
                "build": sb,
                "check": sc,
                "holdout_2025": sh,
                "check_ci95": [round(ci_lo, 4) if np.isfinite(ci_lo) else None, round(ci_hi, 4) if np.isfinite(ci_hi) else None],
                "check_bonf_lo": round(bonf_lo, 4) if np.isfinite(bonf_lo) else None,
                "rand_mean_r": round(rmean, 4) if np.isfinite(rmean) else None,
                "rand_p95_r": round(rp95, 4) if np.isfinite(rp95) else None,
                "p_vs_rand": round(p_rand, 4) if np.isfinite(p_rand) else None,
                "check_yearly_mean_r": c_yrs,
                "check_years_pos": f"{yrs_pos}/3",
                "gate1_pass": passed,
            }
            summary.append(row)
            print(
                f"{bname:10s} | {sname:10s} | n(B/C/H)={sb['n']:4d}/{sc['n']:4d}/{sh['n']:3d} | "
                f"Build={sb['mean_r']:+.4f}R ({sb['win_pct']}%) | "
                f"Check={sc['mean_r']:+.4f}R ({sc['win_pct']}%, PF={sc['pf']}) | "
                f"Rand={rmean:+.4f}R p95={rp95:+.4f}R (p={p_rand:.3f}) | "
                f"CI95=[{row['check_ci95'][0]},{row['check_ci95'][1]}] Bonf={row['check_bonf_lo']} yrs={yrs_pos}/3 | "
                f"2025={sh['mean_r']}R | PASS={passed}",
                flush=True,
            )

    out_path = HERE / "volman_5m_results.json"
    out_path.write_text(json.dumps({"n_variants": 12, "elapsed_sec": round(time.time() - t0, 1), "results": summary}, indent=2), encoding="utf-8")
    # Save passing trades only if any passed Gate 1 (for Gate 2 0DTE option test)
    passers = [(r["setup"], r["bracket"]) for r in summary if r["gate1_pass"]]
    if passers:
        tdf_all[tdf_all.apply(lambda x: (x["setup"], x["bracket"]) in passers, axis=1)].to_csv(HERE / "volman_gate1_passers_trades.csv", index=False)
    print(f"\nDone in {time.time()-t0:.1f}s. Gate 1 passers: {passers}", flush=True)


if __name__ == "__main__":
    main()
