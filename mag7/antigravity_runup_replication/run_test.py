"""Pre-registered Broad Earnings Straddle Run-up Test (TRAIN ONLY: E <= 2023-06-30).

Re-runnable with:
    python -I run_test.py

Strictly implements D:\\0dte\\mag7\\PREREG_2026-11-19_earnings-runup-broad.md (incl. Amendment 1)
and D:\\0dte\\mag7\\antigravity_runup_replication\\NOTES.md.

Hard rules enforced:
- Uses ONLY train events with E <= 2023-06-30.
- Never opens, loads, or summarizes any bar dated 2023-07-01 ET or later (ts < 2023-07-01 04:00:00 UTC).
- Writes outputs strictly inside D:\\0dte\\mag7\\antigravity_runup_replication\\.
"""

from __future__ import annotations

import bisect
import datetime as dt
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

OUT_DIR = Path(__file__).resolve().parent
OPT_DIR = Path(r"D:\0dte\market_data\hf_gemini\raw\options_1m")
SPY_PATH = Path(r"D:\0dte\two_tier\ml\spy_stock_to2023.parquet")
UNIV_PATH = Path(r"D:\0dte\mag7\data\universe_200.csv")
EARN_PATH = Path(r"D:\0dte\mag7\data\earnings_broad.csv")

ET = ZoneInfo("America/New_York")
CUTOFF_UTC_SCALAR = pa.scalar(
    pd.Timestamp("2023-07-01 04:00:00", tz="UTC").to_pydatetime(),
    type=pa.timestamp("us", tz="UTC"),
)
CUTOFF_DATE = dt.date(2023, 6, 30)
EPOCH_DATE = dt.date(1970, 1, 1)

# Confirmed corporate split / adjustment dates inside 2021-01-01..2023-06-30 from AUDIT.md
# (excludes $2.5 <-> $5.0 low-price discrete strike toggling)
CORPORATE_ACTION_SHIFTS: dict[str, list[tuple[dt.date, str]]] = {
    "AMZN": [(dt.date(2022, 6, 6), "20:1 split (audit strike shift 2022-06-02)")],
    "ANET": [(dt.date(2021, 11, 18), "4:1 split (audit strike shift 2021-11-16)")],
    "COHR": [
        (dt.date(2022, 6, 29), "merger/ticker strike shift 2022-06-29"),
        (dt.date(2022, 9, 8), "merger/ticker strike shift 2022-09-08"),
    ],
    "DELL": [(dt.date(2021, 11, 1), "VMware spin-off strike adjustment (2021-10-29)")],
    "GME": [(dt.date(2022, 7, 22), "4:1 split (audit strike shift 2022-07-20)")],
    "GOOGL": [(dt.date(2022, 7, 18), "20:1 split (audit strike shift 2022-07-14)")],
    "META": [(dt.date(2022, 6, 9), "FB->META ticker adoption (audit shift 2022-06-09)")],
    "PANW": [(dt.date(2022, 9, 14), "3:1 split (audit strike shift 2022-09-12)")],
    "TSLA": [(dt.date(2022, 8, 25), "3:1 split (audit strike shift 2022-08-23)")],
}


def _build_et_transitions() -> tuple[np.ndarray, np.ndarray]:
    trans_us: list[int] = []
    trans_off_us: list[int] = []
    prev_off = None
    for day_ord in range(dt.date(2014, 1, 1).toordinal(), dt.date(2024, 1, 1).toordinal()):
        d = dt.date.fromordinal(day_ord)
        for hr_utc in (6, 7):
            du = dt.datetime(d.year, d.month, d.day, hr_utc, 0, tzinfo=dt.timezone.utc)
            off = int(du.astimezone(ET).utcoffset().total_seconds()) * 1_000_000
            if off != prev_off:
                trans_us.append(int(du.timestamp()) * 1_000_000)
                trans_off_us.append(off)
                prev_off = off
    return np.array(trans_us, dtype=np.int64), np.array(trans_off_us, dtype=np.int64)


TRANS_US, TRANS_OFF_US = _build_et_transitions()


def load_trading_days() -> list[dt.date]:
    cutoff_pd = pd.Timestamp("2023-07-01 04:00:00", tz="UTC")
    spy = pd.read_parquet(SPY_PATH, columns=["ts"], filters=[("ts", "<", cutoff_pd)])
    ts_us = spy["ts"].to_numpy(dtype="datetime64[us]").view(np.int64)
    idx = np.searchsorted(TRANS_US, ts_us, side="right") - 1
    ts_et_us = ts_us + TRANS_OFF_US[idx]
    tday = (ts_et_us // 86_400_000_000).astype(np.int32)
    tod_min = ((ts_et_us % 86_400_000_000) // 60_000_000).astype(np.int32)
    in_rth = (tod_min >= 570) & (tod_min < 960)
    u_days, counts = np.unique(tday[in_rth], return_counts=True)
    tdays_i32 = np.sort(u_days[counts >= 200])
    return [EPOCH_DATE + dt.timedelta(days=int(x)) for x in tdays_i32]


def clustered_mean_stats(r: np.ndarray, clusters: np.ndarray) -> dict[str, float | int]:
    n = len(r)
    if n == 0:
        return {"n": 0, "g": 0, "mean": float("nan"), "se": float("nan"), "t": float("nan"), "median": float("nan"), "sd": float("nan")}
    mean_r = float(np.mean(r))
    med_r = float(np.median(r))
    sd_r = float(np.std(r, ddof=1)) if n > 1 else float("nan")
    _, inv = np.unique(clusters, return_inverse=True)
    g = int(inv.max() + 1)
    if g <= 1:
        return {"n": n, "g": g, "mean": mean_r, "se": float("nan"), "t": float("nan"), "median": med_r, "sd": sd_r}
    resid = r - mean_r
    cluster_sums = np.bincount(inv, weights=resid)
    var_mean = (g / (g - 1.0)) * float(np.sum(cluster_sums ** 2)) / (n * n)
    se = float(np.sqrt(var_mean))
    t_stat = mean_r / se if se > 0 else float("nan")
    return {"n": n, "g": g, "mean": mean_r, "se": se, "t": t_stat, "median": med_r, "sd": sd_r}


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(lines)


def _fmt_pct(x: float) -> str:
    return "NaN" if np.isnan(x) else f"{x * 100:.2f}%"


def _fmt_num(x: float, dec: int = 2) -> str:
    return "NaN" if np.isnan(x) else f"{x:.{dec}f}"


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tdays = load_trading_days()
    tday_to_idx = {d: i for i, d in enumerate(tdays)}
    tdays_set = set(tdays)

    univ = pd.read_csv(UNIV_PATH)
    univ_map = univ.set_index("ticker").to_dict(orient="index")

    # Strictly filter earnings_broad to filing_date <= 2023-06-30 (never inspect 2023-07-01+)
    earn_raw = pd.read_csv(EARN_PATH)
    earn_pre = earn_raw[earn_raw["filing_date"].astype(str) <= "2023-06-30"].copy()
    total_pre_filings = len(earn_pre)

    drops: dict[str, int] = {
        "dropped_other_202": 0,
        "dropped_intraday": 0,
        "dropped_not_in_universe": 0,
        "dropped_calendar_or_E_cutoff": 0,
        "dropped_no_option_file": 0,
        "dropped_no_bars_on_entry_day": 0,
        "dropped_no_expiry_le_14d": 0,
        "dropped_no_paired_strike_at_entry": 0,
        "dropped_missing_exit_trade": 0,
    }

    candidates_by_ticker: dict[str, list[dict]] = {}
    for row in earn_pre.itertuples(index=False):
        if row.kind != "earnings":
            drops["dropped_other_202"] += 1
            continue
        if row.timing not in ("after_close", "before_open"):
            drops["dropped_intraday"] += 1
            continue
        tkr = str(row.ticker)
        if tkr not in univ_map:
            drops["dropped_not_in_universe"] += 1
            continue
        fdate = dt.date.fromisoformat(str(row.filing_date))
        if row.timing == "after_close":
            if fdate not in tday_to_idx:
                drops["dropped_calendar_or_E_cutoff"] += 1
                continue
            idx_e = tday_to_idx[fdate]
            e_date = fdate
        else:  # before_open -> previous trading day
            pos = bisect.bisect_left(tdays, fdate)
            if pos <= 0:
                drops["dropped_calendar_or_E_cutoff"] += 1
                continue
            idx_e = pos - 1
            e_date = tdays[idx_e]

        if e_date > CUTOFF_DATE or idx_e < 3:
            drops["dropped_calendar_or_E_cutoff"] += 1
            continue
        d_date = tdays[idx_e - 3]
        e_prev_date = tdays[idx_e - 1]
        candidates_by_ticker.setdefault(tkr, []).append(
            {
                "ticker": tkr,
                "filing_date": fdate,
                "accepted_et": str(row.accepted_et),
                "timing": str(row.timing),
                "E": e_date,
                "D": d_date,
                "E_prev": e_prev_date,
            }
        )

    used_events: list[dict] = []

    for idx_tkr, (tkr, ev_list) in enumerate(sorted(candidates_by_ticker.items()), 1):
        # Determine required option parquet files (by expiry year in D.year..min(D.year+1, 2023))
        # Process ticker files grouped seamlessly if needed; track which years actually exist on disk
        needed_years: set[int] = set()
        for ev in ev_list:
            yr_d = ev["D"].year
            if yr_d <= 2023:
                needed_years.add(yr_d)
            if (ev["D"] + dt.timedelta(days=14)).year <= 2023:
                needed_years.add((ev["D"] + dt.timedelta(days=14)).year)

        avail_paths = {
            yr: OPT_DIR / f"{tkr}_{yr}.parquet"
            for yr in sorted(needed_years)
            if (OPT_DIR / f"{tkr}_{yr}.parquet").exists()
        }

        # Filter events that lack ANY relevant expiry-year option file first
        # (Wait: if D=2023-06-29, D+14=2023-07-13 still has yr 2023. If D=2016-02-01 on MSFT, 2016 missing.)
        ev_with_file: list[dict] = []
        target_day_ints: set[int] = set()
        for ev in ev_list:
            y0 = ev["D"].year
            y1 = (ev["D"] + dt.timedelta(days=14)).year
            yrs_for_ev = {y for y in (y0, y1) if y <= 2023 and y in avail_paths}
            if not yrs_for_ev:
                drops["dropped_no_option_file"] += 1
                continue
            ev["yrs"] = yrs_for_ev
            ev_with_file.append(ev)
            target_day_ints.add((ev["D"] - EPOCH_DATE).days)
            target_day_ints.add((ev["E"] - EPOCH_DATE).days)
            target_day_ints.add((ev["E_prev"] - EPOCH_DATE).days)

        if not ev_with_file:
            continue

        # Load each needed expiry-year parquet ONCE, keeping ONLY rows on {D, E_prev, E} for this ticker!
        # Also record all distinct listed expiry dates available in each file (with trades ts <= CUTOFF)
        per_day_frames: dict[int, list[pd.DataFrame]] = {}
        target_arr = np.array(sorted(target_day_ints), dtype=np.int32)

        for yr, p in sorted(avail_paths.items()):
            tbl = pq.read_table(
                p,
                columns=["ts", "expiry", "right", "strike", "close", "volume"],
                filters=[("ts", "<", CUTOFF_UTC_SCALAR)],
            )
            if tbl.num_rows == 0:
                continue
            vol_f = tbl["volume"].to_numpy(zero_copy_only=False)
            ts_us = tbl["ts"].to_numpy(zero_copy_only=False).view(np.int64)
            idx_t = np.searchsorted(TRANS_US, ts_us, side="right") - 1
            ts_et_us = ts_us + TRANS_OFF_US[idx_t]
            tday_i32 = (ts_et_us // 86_400_000_000).astype(np.int32)
            tod_min = ((ts_et_us % 86_400_000_000) // 60_000_000).astype(np.int32)

            mask = (vol_f > 0) & np.isin(tday_i32, target_arr)
            if not mask.any():
                continue

            exp_i32 = tbl["expiry"].cast(pa.int32()).to_numpy(zero_copy_only=False)[mask]
            r_c = pc.equal(tbl["right"], "C").to_numpy(zero_copy_only=False)[mask]
            k_f64 = tbl["strike"].to_numpy(zero_copy_only=False)[mask]
            c_f64 = tbl["close"].to_numpy(zero_copy_only=False)[mask]
            sub = pd.DataFrame(
                {
                    "yr": yr,
                    "tday": tday_i32[mask],
                    "tod_min": tod_min[mask],
                    "ts": ts_us[mask],
                    "exp": exp_i32,
                    "is_call": r_c,
                    "strike": k_f64,
                    "close": c_f64,
                }
            )
            for td_val, grp in sub.groupby("tday"):
                per_day_frames.setdefault(int(td_val), []).append(grp)

        for ev in ev_with_file:
            d_i32 = (ev["D"] - EPOCH_DATE).days
            e_i32 = (ev["E"] - EPOCH_DATE).days
            ep_i32 = (ev["E_prev"] - EPOCH_DATE).days
            yrs_ev = ev["yrs"]

            # Entry day D data
            d_list = [g for g in per_day_frames.get(d_i32, []) if int(g["yr"].iloc[0]) in yrs_ev]
            if not d_list:
                drops["dropped_no_bars_on_entry_day"] += 1
                continue
            df_d = pd.concat(d_list, ignore_index=True)

            # Nearest expiry strictly after E with (expiry - D) <= 14 calendar days among contracts traded on D
            cand_exps = df_d.loc[(df_d["exp"] > e_i32) & ((df_d["exp"] - d_i32) <= 14), "exp"].unique()
            if len(cand_exps) == 0:
                drops["dropped_no_expiry_le_14d"] += 1
                continue
            chosen_exp_i32 = int(np.min(cand_exps))
            chosen_exp_date = EPOCH_DATE + dt.timedelta(days=chosen_exp_i32)
            dte_entry = chosen_exp_i32 - d_i32

            # Entry window 15:40-15:44 ET (minute in [940, 944]) on chosen_exp
            ent_win = df_d[
                (df_d["exp"] == chosen_exp_i32) & (df_d["tod_min"] >= 940) & (df_d["tod_min"] <= 944)
            ].sort_values("ts")
            if ent_win.empty:
                drops["dropped_no_paired_strike_at_entry"] += 1
                continue

            # Deduplicate deterministically keeping last bar per (strike, is_call)
            ent_last = ent_win.groupby(["strike", "is_call"], as_index=False)["close"].last()
            ent_piv = ent_last.pivot(index="strike", columns="is_call", values="close")
            if True not in ent_piv.columns or False not in ent_piv.columns:
                drops["dropped_no_paired_strike_at_entry"] += 1
                continue
            ent_piv = ent_piv.dropna(subset=[True, False])
            if ent_piv.empty:
                drops["dropped_no_paired_strike_at_entry"] += 1
                continue

            # Pick strike with smallest |C - P|, deterministic tie-break lowest strike
            diffs = (ent_piv[True] - ent_piv[False]).abs()
            min_diff = float(diffs.min())
            tied = ent_piv[diffs == min_diff].sort_index()
            chosen_strike = float(tied.index[0])
            c_in = float(tied.iloc[0][True])
            p_in = float(tied.iloc[0][False])

            # Exit day E data for (chosen_exp_i32, chosen_strike)
            e_list = [g for g in per_day_frames.get(e_i32, []) if int(g["yr"].iloc[0]) in yrs_ev]
            if not e_list:
                drops["dropped_missing_exit_trade"] += 1
                continue
            df_e = pd.concat(e_list, ignore_index=True)
            ex_sub = df_e[(df_e["exp"] == chosen_exp_i32) & (df_e["strike"] == chosen_strike)].sort_values("ts")

            def pick_exit(is_c: bool) -> tuple[float | None, str]:
                leg = ex_sub[ex_sub["is_call"] == is_c]
                w1 = leg[(leg["tod_min"] >= 940) & (leg["tod_min"] <= 944)]
                if not w1.empty:
                    return float(w1["close"].iloc[-1]), "15:40-15:44"
                w2 = leg[(leg["tod_min"] >= 900) & (leg["tod_min"] <= 944)]
                if not w2.empty:
                    return float(w2["close"].iloc[-1]), "15:00-15:44"
                return None, "missing"

            c_out, win_c = pick_exit(True)
            p_out, win_p = pick_exit(False)
            if c_out is None or p_out is None:
                drops["dropped_missing_exit_trade"] += 1
                continue

            # Costs and returns (per share; 100-share multiplier -> $0.65/contract = $0.0065/sh)
            g_in = c_in + p_in
            g_out = c_out + p_out
            r_gross = (g_out - g_in) / g_in

            cost_in = (c_in + 0.02 + 0.0065) + (p_in + 0.02 + 0.0065)
            proc_out = (c_out - 0.02 - 0.0065) + (p_out - 0.02 - 0.0065)
            r_net = (proc_out - cost_in) / cost_in

            cost_in_5 = 1.05 * (c_in + p_in) + 0.013
            proc_out_5 = 0.95 * (c_out + p_out) - 0.013
            r_slip5 = (proc_out_5 - cost_in_5) / cost_in_5

            # Split check on hold [D, E]
            split_notes = [
                desc
                for s_date, desc in CORPORATE_ACTION_SHIFTS.get(tkr, [])
                if ev["D"] <= s_date <= ev["E"]
            ]

            # Timing check for after_close events: overnight loss > 25% from E-1 close to E open (09:30-09:59 ET)
            overnight_ret = float("nan")
            timing_flag = False
            if ev["timing"] == "after_close":
                ep_list = [g for g in per_day_frames.get(ep_i32, []) if int(g["yr"].iloc[0]) in yrs_ev]
                if ep_list:
                    df_ep = pd.concat(ep_list, ignore_index=True)
                    ep_sub = df_ep[(df_ep["exp"] == chosen_exp_i32) & (df_ep["strike"] == chosen_strike)].sort_values("ts")
                    def pick_e1_close(is_c: bool) -> float | None:
                        leg = ep_sub[ep_sub["is_call"] == is_c]
                        w1 = leg[(leg["tod_min"] >= 940) & (leg["tod_min"] <= 944)]
                        if not w1.empty:
                            return float(w1["close"].iloc[-1])
                        w2 = leg[(leg["tod_min"] >= 900) & (leg["tod_min"] <= 944)]
                        if not w2.empty:
                            return float(w2["close"].iloc[-1])
                        return None
                    def pick_e_open(is_c: bool) -> float | None:
                        leg = ex_sub[ex_sub["is_call"] == is_c]
                        w0 = leg[(leg["tod_min"] >= 570) & (leg["tod_min"] <= 599)]
                        if not w0.empty:
                            return float(w0["close"].iloc[0])
                        return None
                    c_e1 = pick_e1_close(True)
                    p_e1 = pick_e1_close(False)
                    c_op = pick_e_open(True)
                    p_op = pick_e_open(False)
                    if c_e1 is not None and p_e1 is not None and c_op is not None and p_op is not None and (c_e1 + p_e1) > 0:
                        overnight_ret = ((c_op + p_op) - (c_e1 + p_e1)) / (c_e1 + p_e1)
                        if overnight_ret < -0.25:
                            timing_flag = True

            iso = ev["E"].isocalendar()
            uinfo = univ_map[tkr]
            used_events.append(
                {
                    "ticker": tkr,
                    "E": ev["E"].isoformat(),
                    "D": ev["D"].isoformat(),
                    "timing": ev["timing"],
                    "accepted_et": ev["accepted_et"],
                    "expiry": chosen_exp_date.isoformat(),
                    "dte_entry": dte_entry,
                    "strike": chosen_strike,
                    "c_in": c_in,
                    "p_in": p_in,
                    "c_out": c_out,
                    "p_out": p_out,
                    "exit_window_c": win_c,
                    "exit_window_p": win_p,
                    "r": r_net,
                    "gross_return": r_gross,
                    "r_slip5pct": r_slip5,
                    "iso_week": f"{iso.year}-W{iso.week:02d}",
                    "year": ev["E"].year,
                    "mag7": bool(uinfo["mag7"]),
                    "rank": int(uinfo["rank"]),
                    "top50": int(uinfo["rank"]) <= 50,
                    "spans_split": bool(split_notes),
                    "split_note": "; ".join(split_notes),
                    "overnight_e1_to_e_open_ret": overnight_ret,
                    "timing_check_gt25pct_loss": timing_flag,
                }
            )

        if idx_tkr % 40 == 0 or idx_tkr == len(candidates_by_ticker):
            print(f"[test] {idx_tkr}/{len(candidates_by_ticker)} tickers evaluated ({len(used_events)} used) in {time.time() - t0:.1f}s", flush=True)

    df = pd.DataFrame(used_events).sort_values(["E", "ticker"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "events.csv", index=False)

    # Compute exact PASS / FAIL metrics on all used events
    r_all = df["r"].to_numpy()
    wk_all = df["iso_week"].to_numpy()
    st_all = clustered_mean_stats(r_all, wk_all)
    st_gross = clustered_mean_stats(df["gross_return"].to_numpy(), wk_all)
    st_slip5 = clustered_mean_stats(df["r_slip5pct"].to_numpy(), wk_all)

    n = len(df)
    mid = n // 2
    df_h1 = df.iloc[:mid]
    df_h2 = df.iloc[mid:]
    st_h1 = clustered_mean_stats(df_h1["r"].to_numpy(), df_h1["iso_week"].to_numpy())
    st_h2 = clustered_mean_stats(df_h2["r"].to_numpy(), df_h2["iso_week"].to_numpy())

    passed = (
        st_all["mean"] > 0
        and st_all["t"] >= 2.0
        and st_h1["mean"] > 0
        and st_h2["mean"] > 0
    )

    # Write RESULT.md
    md: list[str] = []
    md.append("# Pre-Registered Broad Earnings Straddle Run-up Test — TRAIN Result (`E <= 2023-06-30`)")
    md.append("")
    md.append(
        f"**Verdict (Train): {'PASS' if passed else 'FAIL'}** "
        f"(criteria: `mean(r) > 0`, `t >= 2.0` clustered by calendar week of `E`, and `mean(r) > 0` in both chronological halves)."
    )
    md.append("")

    md.append("## 1. Primary Train Result & Split-Half Check")
    main_rows = [
        [
            "All Used Train Events (Net `r`)",
            st_all["n"],
            st_all["g"],
            _fmt_pct(st_all["mean"]),
            _fmt_num(st_all["t"], 3),
            _fmt_pct(st_all["median"]),
            _fmt_pct(st_all["sd"]),
            f"{df['E'].min()} .. {df['E'].max()}",
        ],
        [
            "First Half (chronological `E`)",
            st_h1["n"],
            st_h1["g"],
            _fmt_pct(st_h1["mean"]),
            _fmt_num(st_h1["t"], 3),
            _fmt_pct(st_h1["median"]),
            _fmt_pct(st_h1["sd"]),
            f"{df_h1['E'].min()} .. {df_h1['E'].max()}",
        ],
        [
            "Second Half (chronological `E`)",
            st_h2["n"],
            st_h2["g"],
            _fmt_pct(st_h2["mean"]),
            _fmt_num(st_h2["t"], 3),
            _fmt_pct(st_h2["median"]),
            _fmt_pct(st_h2["sd"]),
            f"{df_h2['E'].min()} .. {df_h2['E'].max()}",
        ],
        [
            "All Used Train Events (Gross)",
            st_gross["n"],
            st_gross["g"],
            _fmt_pct(st_gross["mean"]),
            _fmt_num(st_gross["t"], 3),
            _fmt_pct(st_gross["median"]),
            _fmt_pct(st_gross["sd"]),
            f"{df['E'].min()} .. {df['E'].max()}",
        ],
        [
            "Beside: 5% Per-Leg Slippage + Comm.",
            st_slip5["n"],
            st_slip5["g"],
            _fmt_pct(st_slip5["mean"]),
            _fmt_num(st_slip5["t"], 3),
            _fmt_pct(st_slip5["median"]),
            _fmt_pct(st_slip5["sd"]),
            f"{df['E'].min()} .. {df['E'].max()}",
        ],
    ]
    md.append(md_table(["Sample / Metric", "Events (N)", "Week Clusters (G)", "Mean", "t (wk-clustered)", "Median", "SD", "E Range"], main_rows))
    md.append("")

    md.append("## 2. Event Funnel & Drop Counts (`earnings_broad.csv` `filing_date <= 2023-06-30`)")
    drop_rows = [
        ["Total raw filings with `filing_date <= 2023-06-30`", total_pre_filings],
        ["Dropped: `kind == 'other_202'` (earlier in 40-day cluster)", drops["dropped_other_202"]],
        ["Dropped: `timing == 'intraday'` (09:30–16:00 ET)", drops["dropped_intraday"]],
        ["Dropped: ticker not in `universe_200.csv`", drops["dropped_not_in_universe"]],
        ["Dropped: outside calendar / `E > 2023-06-30` / `idx(E) < 3`", drops["dropped_calendar_or_E_cutoff"]],
        ["Dropped: no expiry-year option file for `[D, D+14d]`", drops["dropped_no_option_file"]],
        ["Dropped: zero option trades on entry day `D` (e.g. pre-Oct-2021)", drops["dropped_no_bars_on_entry_day"]],
        ["Dropped: no traded expiry strictly `> E` with `<= 14d` from `D`", drops["dropped_no_expiry_le_14d"]],
        ["Dropped: no strike with both `C` & `P` traded in `D 15:40-15:44`", drops["dropped_no_paired_strike_at_entry"]],
        ["Dropped: missing `C` or `P` exit trade in `E 15:00-15:44`", drops["dropped_missing_exit_trade"]],
        ["**Used Train Events**", n],
    ]
    md.append(md_table(["Step / Reason", "Count"], drop_rows))
    md.append("")

    # Beside subgroups
    md.append("## 3. \"Beside\" Subgroups & Breakdowns (Net Return `r`)")
    def sub_row(label: str, sdf: pd.DataFrame) -> list[object]:
        st = clustered_mean_stats(sdf["r"].to_numpy(), sdf["iso_week"].to_numpy())
        return [label, st["n"], st["g"], _fmt_pct(st["mean"]), _fmt_num(st["t"], 3), _fmt_pct(st["median"]), _fmt_pct(st["sd"])]

    sub_rows = [
        sub_row("Mag 7 (`mag7 == True`)", df[df["mag7"]]),
        sub_row("Non-Mag 7 (`mag7 == False`)", df[~df["mag7"]]),
        sub_row("50 Most-Traded (`rank <= 50`)", df[df["top50"]]),
        sub_row("Ranks 51–178", df[~df["top50"]]),
        sub_row("Timing: `after_close`", df[df["timing"] == "after_close"]),
        sub_row("Timing: `before_open`", df[df["timing"] == "before_open"]),
    ]
    md.append(md_table(["Subgroup", "N", "Clusters", "Mean `r`", "t", "Median `r`", "SD `r`"], sub_rows))
    md.append("")

    md.append("### 3a. By Year of Event Day `E`")
    yr_rows = [sub_row(f"{y} (`2023` H1)" if y == 2023 else str(y), df[df["year"] == y]) for y in sorted(df["year"].unique())]
    md.append(md_table(["Year", "N", "Clusters", "Mean `r`", "t", "Median `r`", "SD `r`"], yr_rows))
    md.append("")

    md.append("### 3b. By Calendar Days to Expiry at Entry (`expiry - D`)")
    dte_rows = [sub_row(f"{d}d", df[df["dte_entry"] == d]) for d in sorted(df["dte_entry"].unique())]
    md.append(md_table(["DTE at Entry", "N", "Clusters", "Mean `r`", "t", "Median `r`", "SD `r`"], dte_rows))
    md.append("")

    md.append("## 4. Timing Check & Split-Spanning Audit")
    ac = df[df["timing"] == "after_close"]
    ac_meas = ac[ac["overnight_e1_to_e_open_ret"].notna()]
    ac_flagged = ac[ac["timing_check_gt25pct_loss"]]
    md.append(
        f"- **Overnight Timing Check (`after_close` / `16:00–23:59 ET` events whose straddle lost `> 25%` from `E-1` close to `E` open `09:30–09:59 ET`):** "
        f"**`{len(ac_flagged)}`** flagged out of `{len(ac_meas)}` measurable (`{len(ac)}` total used `after_close` events; `{len(ac) - len(ac_meas)}` lacked both legs in both `E-1` close and `E 09:30–09:59` open)."
    )
    if not ac_flagged.empty:
        fl_list = [f"{r.ticker} ({r.E}, {r.overnight_e1_to_e_open_ret * 100:.1f}%)" for r in ac_flagged.itertuples()]
        md.append(f"  - Flagged events: {', '.join(fl_list)}")
    split_held = df[df["spans_split"]]
    md.append(f"- **Holds spanning detected corporate splits (`[D, E]`):** `{len(split_held)}` events.")
    if not split_held.empty:
        for r in split_held.itertuples():
            md.append(f"  - `{r.ticker}` `D={r.D}..E={r.E}`: {r.split_note}")

    (OUT_DIR / "RESULT.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[result] N={n} mean_r={st_all['mean']*100:.3f}% t={st_all['t']:.3f} verdict={'PASS' if passed else 'FAIL'} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
