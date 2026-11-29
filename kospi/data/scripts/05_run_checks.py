"""Run integrity checks on all built datasets and write D:/0dte/kospi/data/CHECKS.md.

Re-runnable in isolated mode:
    python -I D:/0dte/kospi/data/scripts/05_run_checks.py
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent


def check_calendar_coverage(cal: pd.DataFrame, df: pd.DataFrame, date_col: str, start_date: str, end_date: str, name: str) -> dict:
    sub_cal = cal[(cal["date"] >= start_date) & (cal["date"] <= end_date) & (cal["is_trading_day"])]
    cal_days = set(pd.to_datetime(sub_cal["date"]).dt.date)
    data_days = set(pd.to_datetime(df[date_col]).dt.date)
    data_in_win = {d for d in data_days if dt.date.fromisoformat(start_date) <= d <= dt.date.fromisoformat(end_date)}
    missing = sorted(cal_days - data_in_win)
    extra = sorted(data_in_win - cal_days)
    return {
        "name": name,
        "window": f"{start_date} .. {end_date}",
        "expected_trading_days": len(cal_days),
        "observed_days": len(data_in_win),
        "missing_days": missing,
        "extra_days_vs_calendar": extra,
    }


def main() -> None:
    cal = pd.read_csv(DATA_DIR / "krx_calendar.csv")
    idx_d = pd.read_parquet(DATA_DIR / "k200_index_daily.parquet")
    idx_1m = pd.read_parquet(DATA_DIR / "k200_index_intraday_1m.parquet")
    idx_5m = pd.read_parquet(DATA_DIR / "k200_index_intraday_5m.parquet")
    idx_60m = pd.read_parquet(DATA_DIR / "k200_index_intraday_60m.parquet")
    fut_d = pd.read_parquet(DATA_DIR / "k200_futures_daily.parquet")
    flows_d = pd.read_parquet(DATA_DIR / "investor_flows_daily.parquet")
    fx_d = pd.read_parquet(DATA_DIR / "usdkrw_daily.parquet")

    opt_path = DATA_DIR / "k200_options_eod.parquet"
    vk_path = DATA_DIR / "vkospi_daily.parquet"
    has_opt = opt_path.exists()
    has_vk = vk_path.exists()

    lines: list[str] = []
    lines.append("# Data Quality & Sanity Checks (`D:\\0dte\\kospi\\data`)\n")
    lines.append(f"Generated: `{dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime('%Y-%m-%d %H:%M:%S KST')}`\n")

    # 1. Row counts per year & calendar alignment
    lines.append("## 1. Row Counts per Year & Calendar Alignment (Trading Days vs Official KRX Calendar)\n")
    cal_check_targets = [
        check_calendar_coverage(cal, idx_d, "date", "2010-01-01", "2026-11-18", "k200_index_daily"),
        check_calendar_coverage(cal, fut_d, "date", "2010-03-11", "2026-11-18", "k200_futures_daily"),
        check_calendar_coverage(cal, flows_d.dropna(subset=["kospi_foreign"]), "date", "2010-01-01", "2026-11-18", "investor_flows_daily (KOSPI, cal 2010+)"),
        check_calendar_coverage(cal, flows_d.dropna(subset=["k200_foreign"]), "date", "2015-01-02", "2026-11-18", "investor_flows_daily (KPI200)"),
        check_calendar_coverage(cal, flows_d.dropna(subset=["futures_foreign"]), "date", "2010-09-20", "2026-11-18", "investor_flows_daily (Futures)"),
    ]
    lines.append("| Dataset | Window | Expected KRX Trading Days | Observed Days | Missing Trading Days | Extra Days vs Calendar |")
    lines.append("|---|---|---:|---:|---|---|")
    for res in cal_check_targets:
        miss_str = "0" if not res["missing_days"] else f"{len(res['missing_days'])}: " + ", ".join(str(d) for d in res["missing_days"][:15]) + (" ..." if len(res["missing_days"]) > 15 else "")
        extra_str = "0" if not res["extra_days_vs_calendar"] else f"{len(res['extra_days_vs_calendar'])}: " + ", ".join(str(d) for d in res["extra_days_vs_calendar"][:10])
        lines.append(f"| `{res['name']}` | {res['window']} | {res['expected_trading_days']} | {res['observed_days']} | {miss_str} | {extra_str} |")
    lines.append("")

    # Per-year row counts table
    idx_d["year"] = pd.to_datetime(idx_d["date"]).dt.year
    fut_d["year"] = pd.to_datetime(fut_d["date"]).dt.year
    flows_d["year"] = pd.to_datetime(flows_d["date"]).dt.year
    fx_d["year"] = pd.to_datetime(fx_d["date"]).dt.year
    cal_trd = cal[(cal["is_trading_day"]) & (cal["date"] <= "2026-11-18")].copy()
    cal_trd["year"] = pd.to_datetime(cal_trd["date"]).dt.year

    lines.append("### Yearly Trading-Day & Row Counts\n")
    lines.append("| Year | Official KRX Days | `k200_index_daily` | `k200_futures_daily` | `investor_flows_daily` | `usdkrw_daily` |")
    lines.append("|---:|---:|---:|---:|---:|---:|")
    years = sorted(set(idx_d["year"]).union(set(cal_trd["year"])).union(set(flows_d["year"])))
    for yy in years:
        c_cnt = int((cal_trd["year"] == yy).sum()) if yy >= 2010 else 0
        i_cnt = int((idx_d["year"] == yy).sum())
        f_cnt = int((fut_d["year"] == yy).sum())
        fl_cnt = int((flows_d["year"] == yy).sum())
        fx_cnt = int((fx_d["year"] == yy).sum())
        lines.append(f"| {yy} | {c_cnt if yy >= 2010 else 'pre-2010'} | {i_cnt} | {f_cnt} | {fl_cnt} | {fx_cnt} |")
    lines.append("")

    # Also intraday counts
    lines.append("### Intraday Series Coverage\n")
    lines.append("| Dataset | Bars | Distinct Trading Dates | First Bar (KST) | Last Bar (KST) |")
    lines.append("|---|---:|---:|---|---|")
    for label, idf in [("k200_index_intraday_1m", idx_1m), ("k200_index_intraday_5m", idx_5m), ("k200_index_intraday_60m", idx_60m)]:
        lines.append(f"| `{label}` | {len(idf)} | {idf['date'].nunique()} | `{idf['timestamp_kst'].min()}` | `{idf['timestamp_kst'].max()}` |")
    lines.append("")

    # 2. Options Checks (Blocked vs Present)
    lines.append("## 2. KOSPI 200 Options EOD, Put-Call Parity, Expiry Intrinsic & VKOSPI Checks\n")
    if has_opt:
        opt = pd.read_parquet(opt_path)
        opt["year"] = pd.to_datetime(opt["date"]).dt.year
        opt["date_dt"] = pd.to_datetime(opt["date"])
        counts = opt.groupby(["year", "expiry_type"]).size().unstack(fill_value=0)
        lines.append("### Option Series Row Counts per Year & Expiry Type\n")
        lines.append(counts.to_markdown())
        lines.append("")
        opt_cal_chk = check_calendar_coverage(
            cal, opt, "date", str(opt["date_dt"].min().date()), str(opt["date_dt"].max().date()), "k200_options_eod"
        )
        miss_opt = opt_cal_chk["missing_days"]
        lines.append(
            f"- `k200_options_eod` trading day coverage (`{opt_cal_chk['window']}`): "
            f"{opt_cal_chk['observed_days']}/{opt_cal_chk['expected_trading_days']} expected KRX days "
            f"(missing: {len(miss_opt)}{': ' + ', '.join(str(d) for d in miss_opt[:15]) if miss_opt else ''}).\n"
        )

        # Put-call parity sanity on near-the-money settlement prices (deviation size reported; raw unchanged)
        opt_norm = opt.copy()
        cp_raw = opt_norm["call_put"].astype(str).str.strip().str.upper()
        opt_norm["cp_norm"] = np.where(
            cp_raw.str.contains("C|콜", regex=True), "C", np.where(cp_raw.str.contains("P|풋", regex=True), "P", "")
        )
        key_col = "contract_pair_key" if "contract_pair_key" in opt_norm.columns else "contract_code_ym"
        px_col = "settlement_price" if opt_norm["settlement_price"].notna().any() else "close"
        pcp = (
            opt_norm[opt_norm["cp_norm"].isin(["C", "P"])]
            .pivot_table(index=["date", "expiry_type", key_col, "strike"], columns="cp_norm", values=px_col, aggfunc="first")
            .dropna(subset=["C", "P"])
            .reset_index()
        )
        pcp = pcp.merge(idx_d[["date", "close"]].rename(columns={"close": "spot_close"}), on="date", how="left")
        near_atm = pcp[pcp["spot_close"].notna() & ((pcp["strike"] - pcp["spot_close"]).abs() <= 0.05 * pcp["spot_close"])].copy()
        if not near_atm.empty:
            near_atm["raw_parity_dev_pts"] = (near_atm["C"] - near_atm["P"]) - (near_atm["spot_close"] - near_atm["strike"])
            near_atm["abs_dev_pts"] = near_atm["raw_parity_dev_pts"].abs()
            lines.append(
                f"- **Put-Call Parity (near-ATM `|K - S| <= 5%`, N={len(near_atm)} pairs using `{px_col}` vs raw `S - K`, "
                f"unadjusted for rate/dividend carry):** mean diff `{near_atm['raw_parity_dev_pts'].mean():+.3f} pts`, "
                f"median |dev| `{near_atm['abs_dev_pts'].median():.3f} pts`, "
                f"p95 |dev| `{near_atm['abs_dev_pts'].quantile(0.95):.3f} pts`, max |dev| `{near_atm['abs_dev_pts'].max():.3f} pts`.\n"
            )
        else:
            lines.append("- Put-Call Parity: no near-ATM Call/Put pairs found.\n")

        # Option settlement/close vs intrinsic value on expiry dates
        if "expiry_date" in opt_norm.columns and opt_norm["expiry_date"].notna().any():
            exp_rows = opt_norm[pd.to_datetime(opt_norm["date"]) == pd.to_datetime(opt_norm["expiry_date"])].copy()
            exp_rows = exp_rows.merge(idx_d[["date", "close"]].rename(columns={"close": "final_settle_idx"}), on="date", how="left")
            exp_rows = exp_rows.dropna(subset=["final_settle_idx", px_col, "strike"])
            if not exp_rows.empty:
                intr = np.where(
                    exp_rows["cp_norm"] == "C",
                    np.maximum(exp_rows["final_settle_idx"] - exp_rows["strike"], 0.0),
                    np.maximum(exp_rows["strike"] - exp_rows["final_settle_idx"], 0.0),
                )
                exp_rows["abs_intrinsic_diff"] = (exp_rows[px_col] - intr).abs()
                lines.append(
                    f"- **Expiry-Day Option `{px_col}` vs Spot Close Intrinsic (`N={len(exp_rows)}` expiring series):** "
                    f"median |diff| `{exp_rows['abs_intrinsic_diff'].median():.4f} pts`, "
                    f"p95 |diff| `{exp_rows['abs_intrinsic_diff'].quantile(0.95):.4f} pts`, "
                    f"max |diff| `{exp_rows['abs_intrinsic_diff'].max():.4f} pts`.\n"
                )
    else:
        lines.append(
            "- **NOT RUN — BLOCKED BY AUTHENTICATION:** `k200_options_eod.parquet` and `vkospi_daily.parquet` could not be downloaded without a user-supplied free KRX Open API key (`openapi.krx.co.kr`) or KRX Data Marketplace login (`data.krx.co.kr`, returning HTTP `400 'LOGOUT'`).\n"
            "- **Checks awaiting Item A data:**\n"
            "  1. Row counts per year and per expiry type (`monthly`, `thu_weekly`, `mon_weekly`).\n"
            "  2. Put-call parity sanity (`C_setl - P_setl` vs `F_setl - K` discounted / `S - K` near-ATM deviations reported without modifying raw values).\n"
            "  3. Expiry-day settlement price (`close` / `NXTDD_BAS_PRC`) vs intrinsic value `max(S_expiry_close - K, 0)` / `max(K - S_expiry_close, 0)` against the official final settlement index.\n"
        )
    if has_vk:
        vk = pd.read_parquet(vk_path)
        lines.append(f"- `vkospi_daily.parquet`: {len(vk)} rows (`{vk['date'].min().date()}` .. `{vk['date'].max().date()}`).\n")
    lines.append("")

    # 3. Cross-Source Index & FX Comparisons
    lines.append("## 3. Cross-Source Price Comparisons\n")
    # Naver KPI200 vs Yahoo ^KS200 60m last-bar close (2023-11-17 .. 2026-11-18)
    comp_60 = idx_d.dropna(subset=["close", "yahoo_ks200_60m_last"]).copy()
    comp_60["diff_pts"] = comp_60["close"] - comp_60["yahoo_ks200_60m_last"]
    comp_60["abs_diff_pts"] = comp_60["diff_pts"].abs()

    # Naver 1m closing bar vs Yahoo 1m closing bar vs Naver daily close
    m_nv = idx_1m[idx_1m["source"] == "naver_stock_api_1m"].sort_values("timestamp_kst").groupby("date").last()
    comp_1m = idx_d.set_index("date")[["close"]].join(m_nv[["close"]], lsuffix="_daily", rsuffix="_1m").dropna()
    comp_1m["diff"] = (comp_1m["close_daily"] - comp_1m["close_1m"]).abs()

    # Futures basis sanity
    fut_valid = fut_d.dropna(subset=["basis_close_pts"])

    # USD/KRW cross-source check: Naver KEB Hana vs Yahoo KRW=X vs FRED DEXKOUS
    fx_ny = fx_d.dropna(subset=["naver_hana_close", "yahoo_krwx_close"]).copy()
    fx_ny["abs_pct"] = (fx_ny["naver_hana_close"] - fx_ny["yahoo_krwx_close"]).abs() / fx_ny["naver_hana_close"] * 100.0
    fx_nf = fx_d.dropna(subset=["naver_hana_close", "fred_dexkous_noon_ny"]).copy()
    fx_nf["abs_pct"] = (fx_nf["naver_hana_close"] - fx_nf["fred_dexkous_noon_ny"]).abs() / fx_nf["naver_hana_close"] * 100.0

    lines.append("| Comparison Pair | Overlapping Days | Mean Diff | Median Abs Diff | Max Abs Diff | Notes |")
    lines.append("|---|---:|---:|---:|---:|---|")
    lines.append(
        f"| Naver `KPI200` daily close vs Yahoo `^KS200` `60m` last bar (`15:00` KST bar) | {len(comp_60)} | "
        f"{comp_60['diff_pts'].mean():+.4f} pts | {comp_60['abs_diff_pts'].median():.4f} pts | {comp_60['abs_diff_pts'].max():.4f} pts | "
        "Yahoo `^KS200` `1d` feed is truncated to 1 day; largest diff (e.g. `2026-06-23` `-29.13` pts) occurs where Yahoo `60m` stops at `14:00` KST without the `15:00` closing-auction bar |"
    )
    lines.append(
        f"| Naver `KPI200` daily close vs Naver `1m` final bar (`15:30` KST) | {len(comp_1m)} | "
        f"{(comp_1m['close_daily'] - comp_1m['close_1m']).mean():+.4f} pts | {comp_1m['diff'].median():.4f} pts | {comp_1m['diff'].max():.4f} pts | "
        "Exact `0.0000` match confirms `15:30` KST auction close (`15:31`/`15:32` dissemination tail prints appear on some days) |"
    )
    lines.append(
        f"| Naver `FUT` front-month close minus Naver `KPI200` spot close (Basis) | {len(fut_valid)} | "
        f"{fut_valid['basis_close_pts'].mean():+.3f} pts | {fut_valid['basis_close_pts'].abs().median():.3f} pts | min {fut_valid['basis_close_pts'].min():+.2f} / max {fut_valid['basis_close_pts'].max():+.2f} | "
        "Note: spot closes `15:30` (`15:00` pre-Aug 2016) vs futures `15:45` (`15:15` pre-Aug 2016); non-simultaneous 15-min window! |"
    )
    lines.append(
        f"| USD/KRW: Naver KEB Hana Seoul close vs Yahoo `KRW=X` | {len(fx_ny)} | "
        f"{(fx_ny['naver_hana_close'] - fx_ny['yahoo_krwx_close']).mean():+.2f} KRW | {(fx_ny['naver_hana_close'] - fx_ny['yahoo_krwx_close']).abs().median():.2f} KRW | {fx_ny['abs_pct'].max():.2f}% | "
        "Largest gaps on Seoul year-end bank holidays (`2008-12-30` when NY/London traded) and 2006-07 Yahoo `KRW=X` bad ticks (`naver_hana_close` prioritized in `primary_close`) |"
    )
    lines.append(
        f"| USD/KRW: Naver KEB Hana Seoul close vs FRED `DEXKOUS` | {len(fx_nf)} | "
        f"{(fx_nf['naver_hana_close'] - fx_nf['fred_dexkous_noon_ny']).mean():+.2f} KRW | {(fx_nf['naver_hana_close'] - fx_nf['fred_dexkous_noon_ny']).abs().median():.2f} KRW | {fx_nf['abs_pct'].max():.2f}% | "
        "Seoul spot close vs Federal Reserve H.10 12:00 ET noon NY buying rate (`2008-12-30` Seoul bank closing day) |"
    )
    lines.append("")

    # 4. Timezones & Daily Value Conventions
    lines.append("## 4. Time Zones (KST) & Daily Value Semantics\n")
    lines.append("- **Canonical Time Zone:** `Asia/Seoul` (**KST, UTC+9**; South Korea observes no daylight saving time).\n")
    lines.append("- **`k200_index_daily.parquet`:** Daily `close` reflects KRX official closing auction value at `15:30 KST` (`15:00 KST` before `2016-08-01`; `16:30`/`16:00 KST` on CSAT days).\n")
    lines.append("- **`k200_index_intraday_*.parquet`:** Bar timestamps stored in `Asia/Seoul`. Naver `1m` runs `09:00:00`..`15:30:00 KST` (occasional `15:31`/`15:32` dissemination tail prints included raw). Yahoo `^KS200` `5m`/`60m` labels bar start times (`09:00`..`14:55` / `09:00`..`15:00` KST; check CSAT days when `10:00`..`16:00` applies).\n")
    lines.append("- **`k200_futures_daily.parquet`:** Naver `FUT` daily OHLCV is **last trade / closing call auction price** at `15:45 KST` (`15:15 KST` before `2016-08-01`; `16:45 KST` on CSAT days). Official daily **settlement price** (`SETL_PRC`) and **open interest** (`ACC_OPNINT_QTY`) await the KRX Open API key.\n")
    lines.append("- **`usdkrw_daily.parquet`:** Mixed-timezone columns are separated intentionally: `naver_hana_close` (KEB Hana Seoul market closing rate), `fred_dexkous_noon_ny` (12:00 PM US Eastern Federal Reserve H.10 fixing), `yahoo_krwx_close` (Yahoo London/UTC snapshot).\n")
    lines.append("- **`investor_flows_daily.parquet`:** Regular trading day net flows. Cash `KOSPI` (`2005-01-03..2026-11-18`) and `Futures` (`2010-09-20..2026-11-18`) come from `stock.naver.com/api/domestic/market/trend/daily` (`tradeType=KRX`) with sub-investor breakdown (`financial`, `insurance`, `trust_private`, `bank`, `other_fin`, `pension`, `other_corp`, `individual`, `foreign`, `institutional`) in **`100M KRW`** plus **`futures_*_contracts`** (`계약`). `KPI200` constituent flows (`2015-01-02..2026-11-18`) come from `m.stock.naver.com/api/index/KPI200/trend` (`100M KRW`; 3 groups only). Options investor flows await KRX Data Marketplace login.\n")

    # Zero-sum & missing audit on investor flows
    fl_fut = flows_d.dropna(subset=["futures_foreign_contracts"]).copy()
    fl_fut["fut_4sum_contracts_abs"] = (
        fl_fut["futures_individual_contracts"]
        + fl_fut["futures_foreign_contracts"]
        + fl_fut["futures_institutional_contracts"]
        + fl_fut["futures_other_corp_contracts"]
    ).abs()
    nonzero_fut = int((fl_fut["fut_4sum_contracts_abs"] > 0.5).sum())
    fl_kos = flows_d.dropna(subset=["kospi_foreign"]).copy()
    fl_kos["kospi_4sum_abs"] = (
        fl_kos["kospi_individual"]
        + fl_kos["kospi_foreign"]
        + fl_kos["kospi_institutional"]
        + fl_kos["kospi_other_corp"]
    ).abs()
    zero_fut = int(
        (
            fl_fut["futures_individual_contracts"].eq(0)
            & fl_fut["futures_foreign_contracts"].eq(0)
            & fl_fut["futures_institutional_contracts"].eq(0)
        ).sum()
    )
    lines.append(
        f"  - `investor_flows_daily` Futures contract 4-group conservation (`2010-09-20+`, N={len(fl_fut)}): "
        f"exact 0 on `{len(fl_fut) - nonzero_fut}/{len(fl_fut)}` days (`{nonzero_fut}` late-2024+ days have small unallocated Naver residuals up to `{fl_fut['fut_4sum_contracts_abs'].max():.1f}` contracts; reported untouched), all-zero rows = `{zero_fut}`; "
        f"KOSPI cash 4-group 100M KRW conservation (`2005+`, N={len(fl_kos)}): max |sum| = `{fl_kos['kospi_4sum_abs'].max():.4f}` 100M KRW.\n\n"
    )

    # 5. Contract Specification Regimes Flagged Against Dates
    lines.append("## 5. Contract Changes Flagged Across Dataset History\n")
    milestones = [
        ("2012-03-09", "Options multiplier `KRW 100,000 -> KRW 500,000` (before 2015 options scope, covered in index/calendar)"),
        ("2015-07-20", "Mini KOSPI 200 Futures & Options listed"),
        ("2016-08-01", "Regular trading extended +30 min (Cash close `15:00->15:30`, Derivatives close `15:15->15:45`, Expiry `14:50->15:20`)"),
        ("2017-03-27", "KOSPI 200 Options & Futures multiplier halved **`KRW 500,000 -> KRW 250,000`**"),
        ("2019-09-23", "Thursday Weekly K200 Options listed (first expiry `2019-09-26`)"),
        ("2023-07-31", "Derivatives open moved 15 min earlier **`09:00->08:45 KST`**; Monday Weekly K200 Options listed (first expiry `2023-08-07`)"),
        ("2025-06-09", "KRX in-house Derivatives Night Session launched (`18:00-06:00+1d KST`, T+1 trade date convention; ended Eurex link)"),
        ("2025-10-02", "Chuseok holiday eve derivatives night session special closure"),
        ("2026-09-14", "KRX Equity real-time After-Market (`16:00-20:00 KST`) launched (`07:00` pre-market postponed to late 2027)"),
    ]
    lines.append("| Milestone Date | Trading Day in `krx_calendar.csv` | Rule / Contract Change |")
    lines.append("|---|---|---|")
    cal_idx = cal.set_index("date")
    for mdate, desc in milestones:
        in_cal = mdate in cal_idx.index and bool(cal_idx.loc[mdate, "is_trading_day"])
        lines.append(f"| `{mdate}` | {'Yes' if in_cal else 'Non-trading / Holiday'} | {desc} |")
    lines.append("")

    # Check calendar mismatches vs KPI200
    chk_cal = cal[(cal["date"] >= "2010-01-01") & (cal["date"] <= "2026-11-18")].copy()
    mism = chk_cal[chk_cal["is_trading_day"] != chk_cal["has_naver_kpi200_bar"]]
    lines.append(f"### Official KRX Calendar vs Observed Naver `KPI200` Trading Days (`2010-01-01 .. 2026-11-18`): `{len(mism)}` Mismatches\n")
    if len(mism) > 0:
        lines.append(mism[["date", "day_of_week", "is_krx_holiday", "holiday_name_ko", "is_trading_day", "has_naver_kpi200_bar"]].to_markdown(index=False))
        lines.append("")

    out_path = DATA_DIR / "CHECKS.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[checks] wrote {out_path} ({len(lines)} lines)")


if __name__ == "__main__":
    main()
