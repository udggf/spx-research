"""Fast Vectorized Data Audit for Options 1m Bars (< 2023-07-01 ONLY).

Writes: D:\\0dte\\mag7\\antigravity_runup_replication\\AUDIT.md
Hard rules:
- Loads options_1m and spy_stock_to2023 strictly with ts < 2023-07-01 04:00:00+00:00
  (never opens, loads, or summarizes any bar dated 2023-07-01 ET or later).
- Writes only inside D:\\0dte\\mag7\\antigravity_runup_replication\\.
"""

from __future__ import annotations

import datetime as dt
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

OUT_DIR = Path(r"D:\0dte\mag7\antigravity_runup_replication")
OPT_DIR = Path(r"D:\0dte\market_data\hf_gemini\raw\options_1m")
SPY_PATH = Path(r"D:\0dte\two_tier\ml\spy_stock_to2023.parquet")
UNIV_PATH = Path(r"D:\0dte\mag7\data\universe_200.csv")

ET = ZoneInfo("America/New_York")
CUTOFF_UTC_SCALAR = pa.scalar(
    pd.Timestamp("2023-07-01 04:00:00", tz="UTC").to_pydatetime(),
    type=pa.timestamp("us", tz="UTC"),
)
CUTOFF_DATE = dt.date(2023, 6, 30)
CUTOFF_DAY_I32 = (CUTOFF_DATE - dt.date(1970, 1, 1)).days
SPLIT_START_I32 = (dt.date(2021, 1, 1) - dt.date(1970, 1, 1)).days
EPOCH_DATE = dt.date(1970, 1, 1)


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


def load_trading_days() -> tuple[set[int], np.ndarray]:
    cutoff_pd = pd.Timestamp("2023-07-01 04:00:00", tz="UTC")
    spy = pd.read_parquet(SPY_PATH, columns=["ts"], filters=[("ts", "<", cutoff_pd)])
    ts_us = spy["ts"].to_numpy(dtype="datetime64[us]").view(np.int64)
    idx = np.searchsorted(TRANS_US, ts_us, side="right") - 1
    ts_et_us = ts_us + TRANS_OFF_US[idx]
    tday = (ts_et_us // 86_400_000_000).astype(np.int32)
    tod_min = ((ts_et_us % 86_400_000_000) // 60_000_000).astype(np.int32)
    in_rth = (tod_min >= 570) & (tod_min < 960)
    u_days, counts = np.unique(tday[in_rth], return_counts=True)
    tdays_sorted = np.sort(u_days[counts >= 200])
    return set(int(x) for x in tdays_sorted), tdays_sorted


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(lines)


def audit_ticker(tkr: str, ylist: list[tuple[int, Path]], tday_lookup_arr: np.ndarray) -> dict:
    file_stats: list[dict] = []
    non_tday_exps: list[tuple[int, int]] = []
    sum_1540_n = 0
    win_1540_n = 0
    sum_utc_hrs: set[int] = set()
    win_utc_hrs: set[int] = set()

    short_days_all: set[int] = set()
    win_dfs: list[pd.DataFrame] = []
    daily_strike_pairs: list[tuple[np.ndarray, np.ndarray]] = []

    for yr, p in sorted(ylist):
        tbl = pq.read_table(
            p,
            columns=["ts", "expiry", "right", "strike", "close"],
            filters=[("ts", "<", CUTOFF_UTC_SCALAR)],
        )
        n = tbl.num_rows
        if n == 0:
            file_stats.append({"ticker": tkr, "year": yr, "rows": 0, "dup_key": 0, "dup_full": 0})
            continue

        ts_us = tbl["ts"].to_numpy(zero_copy_only=False).view(np.int64)
        exp_i32 = tbl["expiry"].cast(pa.int32()).to_numpy(zero_copy_only=False)
        right_u8 = pc.equal(tbl["right"], "C").to_numpy(zero_copy_only=False).astype(np.uint8)
        strike_f64 = tbl["strike"].to_numpy(zero_copy_only=False)
        close_f64 = tbl["close"].to_numpy(zero_copy_only=False)

        # Packed 64-bit contract key + ts lexsort duplicate check (exact for strikes to 0.001)
        k_scaled = np.round(strike_f64 * 1000.0).astype(np.int64)
        packed = (exp_i32.astype(np.int64) << 33) | (right_u8.astype(np.int64) << 32) | (k_scaled & 0xFFFFFFFF)
        ord_i = np.lexsort((ts_us, packed))
        p_s = packed[ord_i]
        t_s = ts_us[ord_i]
        same_key = (p_s[1:] == p_s[:-1]) & (t_s[1:] == t_s[:-1])
        dup_key = int(same_key.sum())
        dup_full = 0
        if dup_key > 0:
            tbl_full = pq.read_table(
                p,
                columns=["open", "high", "low", "volume"],
                filters=[("ts", "<", CUTOFF_UTC_SCALAR)],
            )
            pos_d = np.where(same_key)[0]
            i1 = ord_i[pos_d]
            i2 = ord_i[pos_d + 1]
            open_f = tbl_full["open"].to_numpy(zero_copy_only=False)
            high_f = tbl_full["high"].to_numpy(zero_copy_only=False)
            low_f = tbl_full["low"].to_numpy(zero_copy_only=False)
            vol_f = tbl_full["volume"].to_numpy(zero_copy_only=False)
            dup_full = int(
                (
                    (open_f[i1] == open_f[i2])
                    & (high_f[i1] == high_f[i2])
                    & (low_f[i1] == low_f[i2])
                    & (close_f64[i1] == close_f64[i2])
                    & (vol_f[i1] == vol_f[i2])
                ).sum()
            )

        file_stats.append({"ticker": tkr, "year": yr, "rows": n, "dup_key": dup_key, "dup_full": dup_full})

        # Non-trading-day expiries <= 2023-06-30
        u_exp = np.unique(exp_i32)
        u_exp_pre = u_exp[u_exp <= CUTOFF_DAY_I32]
        if len(u_exp_pre):
            in_cal = np.isin(u_exp_pre, tday_lookup_arr)
            for bad_e in u_exp_pre[~in_cal]:
                non_tday_exps.append((int(bad_e), yr))

        # ET timestamps vectorized
        idx_t = np.searchsorted(TRANS_US, ts_us, side="right") - 1
        ts_et_us = ts_us + TRANS_OFF_US[idx_t]
        tday_i32 = (ts_et_us // 86_400_000_000).astype(np.int32)
        tod_min = ((ts_et_us % 86_400_000_000) // 60_000_000).astype(np.int32)

        # Timezone summer vs winter 15:40-15:44 ET check
        m1540 = (tod_min >= 940) & (tod_min <= 944)
        if m1540.any():
            u_1540_days = np.unique(tday_i32[m1540])
            sum_days = [int(d) for d in u_1540_days if (EPOCH_DATE + dt.timedelta(days=int(d))).month in (6, 7, 8)]
            win_days = [int(d) for d in u_1540_days if (EPOCH_DATE + dt.timedelta(days=int(d))).month in (1, 2, 12)]
            utc_hr = ((ts_us // 3_600_000_000) % 24).astype(np.int32)
            if sum_days:
                sm = m1540 & np.isin(tday_i32, sum_days)
                sum_1540_n += int(sm.sum())
                sum_utc_hrs.update(int(h) for h in np.unique(utc_hr[sm]))
            if win_days:
                wm = m1540 & np.isin(tday_i32, win_days)
                win_1540_n += int(wm.sum())
                win_utc_hrs.update(int(h) for h in np.unique(utc_hr[wm]))

        # Short-dated active days & 15:40-15:44 window (1..14 cal days)
        dte = exp_i32 - tday_i32
        is_tday = np.isin(tday_i32, tday_lookup_arr)
        is_short = is_tday & (dte >= 1) & (dte <= 14)
        if is_short.any():
            short_days_all.update(int(x) for x in np.unique(tday_i32[is_short]))
            wmask = is_short & m1540
            if wmask.any():
                win_dfs.append(
                    pd.DataFrame(
                        {
                            "tday": tday_i32[wmask],
                            "exp": exp_i32[wmask],
                            "strike": strike_f64[wmask],
                            "right": right_u8[wmask],
                            "ts": ts_us[wmask],
                            "close": close_f64[wmask],
                        }
                    )
                )

        # Daily strike distribution inside 2021-01-01..2023-06-30 for split check
        in_2123 = (tday_i32 >= SPLIT_START_I32) & (tday_i32 <= CUTOFF_DAY_I32)
        if in_2123.any():
            daily_strike_pairs.append((tday_i32[in_2123], strike_f64[in_2123]))

    paired_ntm_days = 0
    if win_dfs:
        wdf = pd.concat(win_dfs, ignore_index=True).sort_values("ts")
        last = wdf.groupby(["tday", "exp", "strike", "right"], as_index=False)["close"].last()
        piv = last.pivot(index=["tday", "exp", "strike"], columns="right", values="close")
        if 0 in piv.columns and 1 in piv.columns:
            piv = piv.dropna(subset=[0, 1])
            if not piv.empty:
                rel = (piv[1] - piv[0]).abs() / (piv[1] + piv[0]).clip(lower=1e-6)
                paired_ntm_days = int(piv[rel <= 0.30].index.get_level_values(0).nunique())

    split_events: list[dict] = []
    if daily_strike_pairs:
        d_all = np.concatenate([x[0] for x in daily_strike_pairs])
        k_all = np.concatenate([x[1] for x in daily_strike_pairs])
        order = np.lexsort((k_all, d_all))
        d_s = d_all[order]
        k_s = k_all[order]
        u_d, starts, cnts = np.unique(d_s, return_index=True, return_counts=True)
        if len(u_d) >= 10:
            meds = k_s[starts + cnts // 2]
            for i in range(3, len(u_d) - 3):
                pre_med = float(np.median(meds[max(0, i - 5) : i]))
                post_med = float(np.median(meds[i : min(len(u_d), i + 5)]))
                if pre_med <= 0 or post_med <= 0:
                    continue
                ratio = post_med / pre_med
                if ratio <= 0.55 or ratio >= 1.85:
                    shift_d = EPOCH_DATE + dt.timedelta(days=int(u_d[i]))
                    if not split_events or split_events[-1]["ticker"] != tkr or (shift_d - split_events[-1]["date"]).days > 10:
                        split_events.append(
                            {
                                "ticker": tkr,
                                "date": shift_d,
                                "pre_med_strike": round(pre_med, 2),
                                "post_med_strike": round(post_med, 2),
                                "ratio": round(ratio, 4),
                            }
                        )

    return {
        "file_stats": file_stats,
        "non_tday_exps": non_tday_exps,
        "sum_1540_n": sum_1540_n,
        "win_1540_n": win_1540_n,
        "sum_utc_hrs": sum_utc_hrs,
        "win_utc_hrs": win_utc_hrs,
        "short_days_n": len(short_days_all),
        "paired_ntm_n": paired_ntm_days,
        "split_events": split_events,
    }


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tdays_set, tdays_sorted = load_trading_days()
    univ = pd.read_csv(UNIV_PATH)
    univ_tickers = set(univ["ticker"].astype(str))

    files = sorted(OPT_DIR.glob("*.parquet"))
    ticker_year_files: dict[str, list[tuple[int, Path]]] = {}
    parsed_count = 0
    for p in files:
        tkr, yr_s = p.stem.rsplit("_", 1)
        yr = int(yr_s)
        if yr <= 2023:
            ticker_year_files.setdefault(tkr, []).append((yr, p))
            parsed_count += 1

    tickers_sorted = sorted(ticker_year_files.keys())
    all_file_stats: list[dict] = []
    non_tday_expiries: dict[dt.date, list[tuple[str, int]]] = {}
    sum_1540_count = 0
    win_1540_count = 0
    sum_utc_hrs: set[int] = set()
    win_utc_hrs: set[int] = set()
    short_exp_day_count = 0
    short_exp_paired_ntm_count = 0
    split_candidates: list[dict] = []

    for i, tkr in enumerate(tickers_sorted, 1):
        res = audit_ticker(tkr, ticker_year_files[tkr], tdays_sorted)
        all_file_stats.extend(res["file_stats"])
        for bad_e, yr in res["non_tday_exps"]:
            ed = EPOCH_DATE + dt.timedelta(days=bad_e)
            non_tday_expiries.setdefault(ed, []).append((tkr, yr))
        sum_1540_count += res["sum_1540_n"]
        win_1540_count += res["win_1540_n"]
        sum_utc_hrs.update(res["sum_utc_hrs"])
        win_utc_hrs.update(res["win_utc_hrs"])
        short_exp_day_count += res["short_days_n"]
        short_exp_paired_ntm_count += res["paired_ntm_n"]
        split_candidates.extend(res["split_events"])
        if i % 25 == 0 or i == len(tickers_sorted):
            print(f"[audit] {i}/{len(tickers_sorted)} tickers in {time.time() - t0:.1f}s", flush=True)

    stat_df = pd.DataFrame(all_file_stats)
    total_rows_all = int(stat_df["rows"].sum())
    total_dup_key_all = int(stat_df["dup_key"].sum())
    total_dup_full_all = int(stat_df["dup_full"].sum())
    in_univ = stat_df[stat_df["ticker"].isin(univ_tickers)]
    out_univ = stat_df[~stat_df["ticker"].isin(univ_tickers)]

    md: list[str] = []
    md.append("# Data Audit: Broad Options 1-Minute Dataset (`ts < 2023-07-01 ET`)")
    md.append("")
    md.append(
        "> **Scope & Blinding:** All `options_1m` parquet files (`<= 2023`) and `spy_stock_to2023.parquet` were loaded strictly with predicate `ts < 2023-07-01 04:00:00+00:00` (`ts_et < 2023-07-01`). Zero data dated `2023-07-01` or later was opened or summarized."
    )
    md.append("")
    md.append("## 1. Summary Inventory")
    md.append(
        f"- Total `.parquet` files scanned (`<= 2023`): `{parsed_count}` across `{stat_df['ticker'].nunique()}` tickers (`{len(in_univ)}` files for the `178` universe tickers, `{len(out_univ)}` files for `{out_univ['ticker'].nunique()}` non-universe tickers in directory)."
    )
    md.append(f"- Total loaded rows (`ts < 2023-07-01 ET`): `{total_rows_all:,}`")
    md.append(f"- US trading days (`2016-01-04 .. 2023-06-30`, `>= 200` RTH 1m bars in SPY): `{len(tdays_set)}`")
    md.append("")

    md.append("## 2. Time-Zone Check (Summer EDT vs Winter EST `15:40-15:44 ET` Bars)")
    md.append(
        f"- Summer (Jun/Jul/Aug) bars falling in `15:40-15:44 ET`: `{sum_1540_count:,}` rows | observed UTC hour(s): `{sorted(sum_utc_hrs)}` (expected `[19]` = UTC-4 EDT)"
    )
    md.append(
        f"- Winter (Dec/Jan/Feb) bars falling in `15:40-15:44 ET`: `{win_1540_count:,}` rows | observed UTC hour(s): `{sorted(win_utc_hrs)}` (expected `[20]` = UTC-5 EST)"
    )
    md.append("")

    md.append("## 3. Duplicate Rows & Non-Trading-Day Expiries (`<= 2023-06-30`)")
    md.append(
        f"- Duplicate `(ts, expiry, right, strike)` keys across all `{parsed_count}` files: `{total_dup_key_all:,}` (`exact full-row duplicates: {total_dup_full_all:,}`)"
    )
    dup_files = stat_df[stat_df["dup_key"] > 0]
    md.append(f"- Files with any key duplicates: `{len(dup_files)}`")
    if not dup_files.empty:
        top_dups = dup_files.sort_values("dup_key", ascending=False).head(15)
        md.append("")
        md.append(
            md_table(
                ["Ticker", "Year", "Rows", "Key Dups", "Exact Dups"],
                [[r.ticker, r.year, r.rows, r.dup_key, r.dup_full] for r in top_dups.itertuples()],
            )
        )
    md.append("")
    md.append(f"- Distinct expiry dates `<= 2023-06-30` NOT in SPY trading-day calendar: `{len(non_tday_expiries)}`")
    if non_tday_expiries:
        exp_rows = [
            [str(d), d.strftime("%a"), len(v), sorted(set(t for t, _ in v))[:8]]
            for d, v in sorted(non_tday_expiries.items())
        ]
        md.append(md_table(["Expiry Date", "Weekday", "File Count", "Sample Tickers"], exp_rows))
    md.append("")

    md.append("## 4. Short-Dated Entry/Exit Window Liquidity (`15:40-15:44 ET`)")
    share = (short_exp_paired_ntm_count / short_exp_day_count * 100.0) if short_exp_day_count else 0.0
    md.append(
        f"- Across all `{short_exp_day_count:,}` active `(ticker, trading_day <= 2023-06-30)` instances with `1–14` calendar-day expiries traded that day, **`{short_exp_paired_ntm_count:,}` (`{share:.2f}%`)** have at least one `(expiry, strike)` with BOTH Call and Put traded in `15:40-15:44 ET` near the money (`|C - P| / (C + P) <= 0.30`)."
    )
    md.append("")

    md.append("## 5. Strike Discontinuities Suggesting Stock Splits Inside `2021-01-01 .. 2023-06-30`")
    md.append(f"- Detected `>= 1.85x` or `<= 0.55x` persistent median-strike shifts: `{len(split_candidates)}` candidate events:")
    if split_candidates:
        md.append(
            md_table(
                ["Ticker", "Shift Date", "Pre 5d Med Strike", "Post 5d Med Strike", "Ratio"],
                [
                    [s["ticker"], s["date"], s["pre_med_strike"], s["post_med_strike"], s["ratio"]]
                    for s in split_candidates
                ],
            )
        )
    md.append("")

    md.append("## 6. Rows per Ticker & Year (178 Universe Tickers, `ts < 2023-07-01 ET`)")
    piv_rows = (
        in_univ.pivot(index="ticker", columns="year", values="rows")
        .reindex(univ["ticker"])
        .fillna(0)
        .astype(int)
    )
    cols_yrs = sorted(piv_rows.columns.tolist())
    tbl_rows = []
    for tkr, row in piv_rows.iterrows():
        tbl_rows.append([tkr] + [f"{int(row[y]):,}" for y in cols_yrs])
    md.append(md_table(["Ticker"] + [str(y) for y in cols_yrs], tbl_rows))

    (OUT_DIR / "AUDIT.md").write_text("\n".join(md), encoding="utf-8")
    print(
        f"[audit] wrote {OUT_DIR / 'AUDIT.md'} in {time.time() - t0:.1f}s "
        f"(files={parsed_count}, total_rows={total_rows_all:,}, dup_keys={total_dup_key_all}, splits={len(split_candidates)})",
        flush=True,
    )


if __name__ == "__main__":
    main()
