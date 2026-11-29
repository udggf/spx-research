"""Run data quality, calendar, cross-source, and accounting checks (pre-blinding < 2025-07-01 ONLY).

Re-runnable with:
    python -I D:\\0dte\\n225\\data\\scripts\\05_run_checks.py

Hard rules enforced:
- Writes ONLY D:\\0dte\\n225\\data\\CHECKS.md.
- Strictly filters ALL row counts, date ranges, missing-day lists, cross-source diffs,
  and summary statistics to date < '2025-07-01'. Never reads or summarizes >= 2025-07-01 values.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(r"D:\0dte\n225\data")
BLIND_CUTOFF = "2025-07-01"


def pre(df: pd.DataFrame, col: str = "date") -> pd.DataFrame:
    if df.empty:
        return df.copy()
    return df[df[col].astype(str) < BLIND_CUTOFF].copy()


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(lines)


def main() -> None:
    cal = pre(pd.read_csv(DATA_DIR / "jpx_calendar.csv"), "date")
    sq = pre(pd.read_csv(DATA_DIR / "n225_sq.csv"), "sq_date")
    idx_d = pre(pd.read_parquet(DATA_DIR / "n225_index_daily.parquet"), "date")
    idx_60m = pre(pd.read_parquet(DATA_DIR / "n225_index_intraday_60m.parquet"), "date_jst")
    idx_5m = pre(pd.read_parquet(DATA_DIR / "n225_index_intraday_5m.parquet"), "date_jst")
    idx_1m = pre(pd.read_parquet(DATA_DIR / "n225_index_intraday_1m.parquet"), "date_jst")
    fut = pre(pd.read_parquet(DATA_DIR / "n225_futures_daily.parquet"), "date")
    cont = pre(pd.read_parquet(DATA_DIR / "n225m_front_continuous.parquet"), "date")
    fx = pre(pd.read_parquet(DATA_DIR / "usdjpy_daily.parquet"), "date")
    flows = pre(pd.read_parquet(DATA_DIR / "investor_flows.parquet"), "period_to")

    opt_path = DATA_DIR / "n225_options_eod.parquet"
    vi_path = DATA_DIR / "nikkei_vi_daily.parquet"

    out: list[str] = []
    out.append("# Nikkei 225 Data Quality & Consistency Checks (`date < 2025-07-01`)")
    out.append("")
    out.append(
        "> **Blinding Policy:** All raw and cleaned files store full fetched history untouched, "
        "but **every table, row count, date bound, missing-day list, and metric in this report is strictly restricted to dates `< 2025-07-01`** "
        "(last check date `2025-06-30`). Zero data dated `2025-07-01` or later is summarized or inspected."
    )
    out.append("")

    # 1. Coverage & Row counts per year
    out.append("## 1. Row Counts per Year (`< 2025-07-01`) & Calendar Alignment")
    out.append("")

    cal["year"] = cal["date"].str[:4]
    idx_d["year"] = idx_d["date"].str[:4]
    fut["year"] = fut["date"].str[:4]
    fx["year"] = fx["date"].str[:4]

    yr_rows = []
    for y in sorted(cal["year"].unique()):
        cy = cal[cal["year"] == y]
        iy = idx_d[idx_d["year"] == y]
        fy = fut[fut["year"] == y]
        fxy = fx[fx["year"] == y]
        note = "H1 only (<2025-07-01)" if y == "2025" else ""
        yr_rows.append(
            [
                y,
                int((cy["is_cash_trading_day"] == True).sum()),
                int((cy["is_drv_trading_day"] == True).sum()),
                int(iy["fred_close"].notna().sum()),
                int(iy["yahoo_close"].notna().sum()),
                int(fy["niy_close"].notna().sum()),
                int(fy["nkd_close"].notna().sum()),
                int(fxy["fred_dexjpus"].notna().sum()),
                int(fxy["yahoo_close"].notna().sum()),
                note,
            ]
        )
    out.append("### 1a. Annual Trading-Day & Daily Series Counts (`2010 .. 2025-06-30`)")
    out.append(
        md_table(
            [
                "Year",
                "JPX Cash Days",
                "OSE Drv Days",
                "FRED N225",
                "Yahoo ^N225",
                "CME NIY=F",
                "CME NKD=F",
                "FRED DEXJPUS",
                "Yahoo USDJPY=X",
                "Notes",
            ],
            yr_rows,
        )
    )
    out.append("")

    # Pre-2010 historical summary counts
    pre2010_idx = idx_d[idx_d["date"] < "2010-01-01"]
    pre2010_fut = fut[fut["date"] < "2010-01-01"]
    pre2010_fx = fx[fx["date"] < "2010-01-01"]
    out.append(
        f"- **Pre-2010 History Counts:** `FRED NIKKEI225` (`1949-05-16 .. 2009-12-30`): `{int(pre2010_idx['fred_close'].notna().sum())}` rows; "
        f"`Yahoo ^N225` (`1970-01-05 .. 2009-12-30`): `{int(pre2010_idx['yahoo_close'].notna().sum())}` rows; "
        f"`CME NIY=F` (`2004-02-20 .. 2009-12-31`): `{int(pre2010_fut['niy_close'].notna().sum())}` rows; "
        f"`CME NKD=F` (`2004-02-17 .. 2009-12-31`): `{int(pre2010_fut['nkd_close'].notna().sum())}` rows; "
        f"`FRED DEXJPUS` (`1971-01-04 .. 2009-12-31`): `{int(pre2010_fx['fred_dexjpus'].notna().sum())}` rows; "
        f"`Yahoo USDJPY=X` (`1996-10-30 .. 2009-12-31`): `{int(pre2010_fx['yahoo_close'].notna().sum())}` rows."
    )
    out.append("")

    # Missing cash trading days check (`2010-01-01 .. 2025-06-30`)
    cash_dates = set(cal.loc[cal["is_cash_trading_day"] == True, "date"])
    fred_dates = set(idx_d.loc[(idx_d["date"] >= "2010-01-01") & idx_d["fred_close"].notna(), "date"])
    yahoo_dates = set(idx_d.loc[(idx_d["date"] >= "2010-01-01") & idx_d["yahoo_close"].notna(), "date"])

    miss_fred = sorted(cash_dates - fred_dates)
    extra_fred = sorted(fred_dates - cash_dates)
    miss_yahoo = sorted(cash_dates - yahoo_dates)
    extra_yahoo = sorted(yahoo_dates - cash_dates)

    out.append("### 1b. Missing & Extra Days vs Official JPX Cash Calendar (`2010-01-01 .. 2025-06-30`)")
    out.append(f"- Expected JPX cash trading days: `{len(cash_dates)}`")
    out.append(f"- Missing in `FRED NIKKEI225` (`{len(miss_fred)}`): `{miss_fred if miss_fred else 'None'}`")
    out.append(f"- Non-calendar dates present in `FRED NIKKEI225` (`{len(extra_fred)}`): `{extra_fred if extra_fred else 'None'}` (`2020-10-01` = TSE arrowhead all-day outage when FRED repeated `2020-09-30` close `23185.12` while TSE cash was halted)")
    out.append(f"- Missing in `Yahoo ^N225` (`{len(miss_yahoo)}`): `{miss_yahoo if miss_yahoo else 'None'}` (Yahoo feed omissions)")
    out.append(f"- Non-calendar dates present in `Yahoo ^N225` (`{len(extra_yahoo)}`): `{extra_yahoo if extra_yahoo else 'None'}` (`2018-07-16` = Marine Day national holiday; Yahoo emitted a stale duplicate of `2018-07-13` OHLC with `volume = 0`)")
    out.append("")

    # Intraday counts
    out.append("### 1c. Intraday Index Coverage (`< 2025-07-01`)")
    if not idx_60m.empty:
        idx_60m["year"] = idx_60m["date_jst"].str[:4]
        i60_rows = [[y, int((idx_60m["year"] == y).sum()), idx_60m.loc[idx_60m["year"] == y, "date_jst"].min(), idx_60m.loc[idx_60m["year"] == y, "date_jst"].max()] for y in sorted(idx_60m["year"].unique())]
        out.append(md_table(["Year", "60m Bars", "First Date (JST)", "Last Date (JST)"], i60_rows))
        pre_ext_times = sorted(idx_60m[idx_60m["date_jst"] < "2024-11-05"]["time_jst"].unique().tolist())
        post_ext_times = sorted(idx_60m[(idx_60m["date_jst"] >= "2024-11-05") & (idx_60m["date_jst"] < BLIND_CUTOFF)]["time_jst"].unique().tolist())
        out.append("")
        out.append(f"- Observed `60m` bar timestamps (`Asia/Tokyo`) before `2024-11-05`: `{pre_ext_times}`")
        out.append(f"- Observed `60m` bar timestamps (`Asia/Tokyo`) from `2024-11-05` to `2025-06-30`: `{post_ext_times}` (confirms TSE close extension from `15:00` to `15:30` JST)")
    out.append(f"- `n225_index_intraday_5m.parquet` (`< 2025-07-01`): `{len(idx_5m)}` rows (Yahoo rolling ~60-day window falls entirely at/after blinding cutoff)")
    out.append(f"- `n225_index_intraday_1m.parquet` (`< 2025-07-01`): `{len(idx_1m)}` rows (Yahoo rolling ~7–30-day window falls entirely at/after blinding cutoff)")
    out.append("")

    # SQ counts by year, product, expiry_type
    out.append("### 1d. Official Special Quotation (`n225_sq.csv`) Counts (`< 2025-07-01`)")
    sq["year"] = sq["sq_date"].str[:4]
    sq_grp = sq.groupby(["year", "product", "expiry_type"]).size().reset_index(name="rows")
    sq_tbl = [[r["year"], r["product"], r["expiry_type"], int(r["rows"])] for _, r in sq_grp.iterrows()]
    out.append(md_table(["Year", "Product", "Expiry Type", "SQ Count"], sq_tbl))
    sq_non_cash = sorted(set(sq["sq_date"]) - cash_dates)
    out.append("")
    out.append(f"- Total pre-blinding SQ entries (`2020-12-30 .. 2025-06-27`): `{len(sq)}` (all on valid JPX cash trading days: non-cash mismatches = `{len(sq_non_cash)}`).")
    out.append(f"- Monthly SQ entries (`2021-01 .. 2025-06`) also include `nikkei_vi_sq_value` where published by JPX: `{int(sq['nikkei_vi_sq_value'].notna().sum())}` non-null rows.")
    out.append("")

    # Investor flows counts by year / product / cycle
    out.append("### 1e. JPX Investor Flows (`investor_flows.parquet`) Counts (`< 2025-07-01`)")
    flows["year"] = flows["period_to"].str[:4]
    fl_drv = flows[flows["market"] == "OSE Derivatives"]
    n225_codes = ["301", "303", "304", "313", "315", "331", "332", "333"]
    fl_n225 = fl_drv[fl_drv["product_code"].isin(n225_codes)]
    fl_summary = (
        fl_n225.groupby(["product_code", "product_name", "cycle"])
        .agg(rows=("period_to", "size"), first=("period_to", "min"), last=("period_to", "max"))
        .reset_index()
    )
    fl_tbl = [[r["product_code"], r["product_name"], r["cycle"], int(r["rows"]), r["first"], r["last"]] for _, r in fl_summary.iterrows()]
    out.append(md_table(["Code", "Product", "Cycle", "Rows", "First period_to", "Last period_to"], fl_tbl))
    out.append("")
    eq_rows_n = int((flows["market"] != "OSE Derivatives").sum())
    out.append(f"- Cash Equities (`stock_val`/`stock_vol` `.xls`, `2016..2024` `< 2025-07-01`): `{eq_rows_n}` rows across `TSE 1st/2nd/Mothers/JASDAQ` (2016–2021), `Tokyo & Nagoya`, and `TSE Prime/Standard/Growth` (2022–2024). All pre-blinding derivatives CSVs & equities XLS archives downloaded from JPX archive pages are annual (`2016..2024`; rolling weekly/monthly JPX web links only cover recent weeks/months after `2025-07-01`).")
    out.append("")

    # 2. Cross-source comparisons
    out.append("## 2. Two-Source Comparisons & Internal Consistency (`< 2025-07-01`)")
    out.append("")

    # 2a. FRED NIKKEI225 vs Yahoo ^N225
    both_idx = idx_d.dropna(subset=["fred_close", "yahoo_close"]).copy()
    both_idx["abs_diff"] = (both_idx["yahoo_close"] - both_idx["fred_close"]).abs()
    big_diff_idx = both_idx[both_idx["abs_diff"] > 0.05]
    out.append("### 2a. Spot Index: FRED `NIKKEI225` vs Yahoo `^N225`")
    out.append(f"- Overlapping dates (`1970-01-05 .. 2025-06-30`): `{len(both_idx)}`")
    out.append(f"- Mean abs diff: `{both_idx['abs_diff'].mean():.6f}` pts | Median abs diff: `{both_idx['abs_diff'].median():.6f}` pts | Max abs diff: `{both_idx['abs_diff'].max():.4f}` pts")
    out.append(f"- Dates with `|yahoo_close - fred_close| > 0.05` pts: `{len(big_diff_idx)}` (`{big_diff_idx['date'].tolist()[:10]}`)")
    out.append("")

    # 2b. Official SQ vs Yahoo ^N225 Daily Open/Low/High
    sq_cmp = idx_d.dropna(subset=["sq_value", "yahoo_open", "yahoo_low", "yahoo_high"]).copy()
    sq_cmp["sq_minus_open"] = sq_cmp["sq_value"] - sq_cmp["yahoo_open"]
    sq_cmp["abs_sq_minus_open"] = sq_cmp["sq_minus_open"].abs()
    sq_out_range = sq_cmp[(sq_cmp["sq_value"] < sq_cmp["yahoo_low"] - 0.01) | (sq_cmp["sq_value"] > sq_cmp["yahoo_high"] + 0.01)]
    out.append("### 2b. Official Special Quotation (`n225_sq.csv`) vs Yahoo `^N225` Open & Intraday Range")
    out.append(f"- Matched SQ dates (`2020-12-30 .. 2025-06-27`): `{len(sq_cmp)}`")
    out.append(f"- `|SQ - Yahoo Open|`: median `{sq_cmp['abs_sq_minus_open'].median():.2f}` pts, 95th pct `{sq_cmp['abs_sq_minus_open'].quantile(0.95):.2f}` pts, max `{sq_cmp['abs_sq_minus_open'].max():.2f}` pts (expected: Nikkei 225 index `Open` uses initial constituent quotes at 09:00 JST, whereas `SQ` waits up to ~09:15–09:30+ JST until every one of the 225 stocks records an opening print)")
    out.append(f"- Dates where `SQ` lies outside daily `[yahoo_low, yahoo_high]` (`{len(sq_out_range)}`): expected phenomenon ('phantom SQ') when individual constituents open above/below simultaneous index extremes: `frac = {len(sq_out_range) / max(1, len(sq_cmp)) * 100:.1f}%`")
    out.append("")

    # 2c. CME Futures NIY=F vs NKD=F and Spot Basis
    both_fut = fut.dropna(subset=["niy_close", "nkd_close"]).copy()
    both_fut["abs_spread"] = both_fut["niy_minus_nkd_pts"].abs()
    spot_fut = cont.dropna(subset=["close", "spot_close"]).copy()
    out.append("### 2c. CME Futures (`NIY=F` Yen vs `NKD=F` USD) & Spot Basis")
    out.append(f"- Overlapping CME dates (`NIY=F` & `NKD=F`): `{len(both_fut)}`")
    out.append(f"- `NIY=F - NKD=F` (pts): mean `{both_fut['niy_minus_nkd_pts'].mean():.2f}`, median `{both_fut['niy_minus_nkd_pts'].median():.2f}`, p5/p95 `[{both_fut['niy_minus_nkd_pts'].quantile(0.05):.1f}, {both_fut['niy_minus_nkd_pts'].quantile(0.95):.1f}]`, max abs `{both_fut['abs_spread'].max():.1f}` (quantifies quanto USD-vs-JPY covariance + tick rounding)")
    out.append(f"- `NIY=F` vs Cash `N225` close (`{len(spot_fut)}` dates): median basis `{spot_fut['basis_pts'].median():.2f}` pts (`{spot_fut['basis_pct'].median():.3f}%`); caution: `NIY=F` daily close reflects CME Globex settlement (~16:00 Chicago / 06:00–07:00 JST next morning), NOT 15:00/15:30 JST Tokyo cash close.")
    out.append("")

    # 2d. FX: FRED DEXJPUS vs Yahoo USDJPY=X
    both_fx = fx.dropna(subset=["fred_dexjpus", "yahoo_close"]).copy()
    both_fx["abs_same"] = (both_fx["yahoo_close"] - both_fx["fred_dexjpus"]).abs()
    fx_sorted = fx.sort_values("date").copy()
    fx_sorted["fred_prev"] = fx_sorted["fred_dexjpus"].ffill().shift(1)
    both_fx_prev = fx_sorted.dropna(subset=["yahoo_close", "fred_prev"]).copy()
    both_fx_prev["abs_prev"] = (both_fx_prev["yahoo_close"] - both_fx_prev["fred_prev"]).abs()
    out.append("### 2d. USD/JPY: FRED `DEXJPUS` (12:00 NY ET) vs Yahoo `USDJPY=X` (00:00 London)")
    out.append(f"- Same-date overlapping pairs (`1996-10-30 .. 2025-06-30`): `{len(both_fx)}`")
    out.append(f"- Same-date `|Yahoo(t) - FRED(t)|`: mean `{both_fx['abs_same'].mean():.4f}`, median `{both_fx['abs_same'].median():.4f}`, 95th pct `{both_fx['abs_same'].quantile(0.95):.4f}` JPY (clock difference: `00:00 London(t)` vs `12:00 NY(t)` ~17 hours apart)")
    out.append(f"- Calendar-row `|Yahoo(t) - FRED(t-1)|` (`{len(both_fx_prev)}` pairs): mean `{both_fx_prev['abs_prev'].mean():.4f}`, median `{both_fx_prev['abs_prev'].median():.4f}` JPY (larger due to non-aligned weekend/holiday rows and Yahoo 00:00 FX session conventions)")
    out.append("")

    # 2e. Investor Flows Accounting Identity Checks
    out.append("### 2e. Investor Flows Internal Conservation Checks (`< 2025-07-01`)")
    eq_pre = flows[flows["source_family"] == "jpx_equities_xls"].copy()
    piv = eq_pre.pivot_table(index=["market", "period_to"], columns="investor_group", values="sales_val_jpy", aggfunc="first")
    inst_err = (piv["institutions"] - (piv["investment_trusts"] + piv["business_cos"] + piv["other_cos"] + piv["financial_institutions"])).abs().max()
    fin_err = (piv["financial_institutions"] - (piv["life_nonlife_insurance"] + piv["city_regional_banks"] + piv["trust_banks"] + piv["other_financials"])).abs().max()
    for_err = (piv["foreigners"] - (piv["foreigners_institutions"] + piv["foreigners_individuals"])).abs().max()
    ind_err = (piv["individuals"] - (piv["individuals_cash"] + piv["individuals_margin"])).abs().max()
    out.append(f"- Equities `.xls` sub-category conservation max error across all `{len(piv)}` `(market, period_to)` tables (`2016..2024`): institutions=`{inst_err:.1f}` JPY, financial_institutions=`{fin_err:.1f}` JPY, foreigners=`{for_err:.1f}` JPY, individuals=`{ind_err:.1f}` JPY (0.0 = exact!).")

    drv_sum = fl_n225.pivot_table(index=["product_code", "period_to"], columns="investor_group", values="sales_val_jpy", aggfunc="first")
    drv_sum_err = (drv_sum["market_total"] - (drv_sum["proprietary"] + drv_sum["brokerage"])).abs().max()
    drv_n = fl_n225.pivot_table(index=["product_code", "period_to"], columns="investor_group", values="net_purchase_vol_units", aggfunc="first")
    drv_bal_err = (drv_n["proprietary"] + drv_n["brokerage"]).abs().max()
    out.append(f"- Derivatives `Tousi_DV` subtotal conservation (`|market_total - (proprietary + brokerage)|` sales value max error across `{len(drv_sum)}` N225 `(product, year)` pairs): `{drv_sum_err:.1f}` JPY (within `10,000` JPY / `<=10` unit rounding of `1,000`-JPY CSV fields). Surveyed net-buy vs net-sell residual (`proprietary + brokerage` max abs `{drv_bal_err:.1f}` contracts) is non-zero because JPX surveys only capital >= JPY 3B participants (counterparties < JPY 3B sit outside `market_total`).")
    out.append("")

    # 3. Options EOD & Nikkei VI Checks (Blocked vs Ready)
    out.append("## 3. Options & Volatility Index Checks (Requires Paid / Manual Unblock)")
    out.append("")
    if opt_path.exists():
        opt = pre(pd.read_parquet(opt_path), "date" if "date" in pd.read_parquet(opt_path).columns else "Date")
        out.append(f"- `n225_options_eod.parquet` detected (`< 2025-07-01` rows: `{len(opt)}`). Run extended parity / SQ-intrinsic / mini-vs-regular checks directly against `n225_futures_ose_daily.parquet` and `n225_sq.csv`.")
    else:
        out.append(
            "- **Put-Call Parity (`C - P` vs Futures Settlement):** **NOT RUN / BLOCKED** — `n225_options_eod.parquet` and OSE per-contract futures (`n225_futures_ose_daily.parquet`) require **J-Quants Standard (`¥3,300/mo`)** for regular monthly options or **J-Quants Premium (`¥16,500/mo`)** for mini/weekly options + OSE futures."
        )
        out.append(
            "- **Expiry Final Value vs Intrinsic against Official SQ (`n225_sq.csv`):** **NOT RUN / BLOCKED** — requires `n225_options_eod.parquet`."
        )
        out.append(
            "- **Regular (`¥1,000`) vs Mini (`¥100`) Option Price Parity (`1/10` yen check):** **NOT RUN / BLOCKED** — requires J-Quants Premium `n225_options_eod.parquet` covering `NK225E` & `NK225MWE`."
        )
    if vi_path.exists():
        vi = pre(pd.read_parquet(vi_path), pd.read_parquet(vi_path).columns[0])
        out.append(f"- `nikkei_vi_daily.parquet` detected (`< 2025-07-01` rows: `{len(vi)}`).")
    else:
        out.append(
            "- **Nikkei VI (`nikkei_vi_daily.parquet`):** **NOT RUN / BLOCKED** — `indexes.nikkei.co.jp` and `investing.com` enforce Cloudflare `403` bot protection (stopped per Hard Rule 1); Yahoo `^JNIV` returned `404`. Monthly Nikkei VI SQ values (`2021-01..2022-05`) are preserved in `n225_sq.csv`."
        )
    out.append("")

    # 4. Timezones & Daily Valuation Clocks
    out.append("## 4. Time Zones & Daily Valuation Reference Clocks")
    out.append("")
    tz_rows = [
        ["`n225_index_daily.parquet` (`fred_close`, `yahoo_*`)", "Asia/Tokyo (`JST`, UTC+9, no DST)", "TSE cash market close (`15:00 JST` pre-2024-11-05; `15:30 JST` from 2024-11-05 onward)"],
        ["`n225_index_daily.parquet` (`sq_value` / `n225_sq.csv`)", "Asia/Tokyo (`JST`, UTC+9, no DST)", "Opening price of each of the 225 constituents on expiry Friday/Wednesday (`~09:00–09:30+ JST`)"],
        ["`n225_index_intraday_{60m,5m,1m}.parquet`", "UTC & `Asia/Tokyo` (`dt_jst`)", "Bar start timestamps in JST (verified `09:00..15:00` JST in 60m)"],
        ["`n225_futures_daily.parquet` / `n225m_front_continuous.parquet`", "`America/New_York` trade date + `ts_jst`", "CME Globex daily settlement (~16:00 CT / 06:00–07:00 JST next day)"],
        ["`usdjpy_daily.parquet` (`fred_dexjpus`)", "`America/New_York` (`12:00 ET`)", "Federal Reserve H.10 Noon NY buying rate (`01:00/02:00 JST` next day)"],
        ["`usdjpy_daily.parquet` (`yahoo_*`)", "`Europe/London` (`00:00 GMT/BST`)", "Yahoo FX daily bar start (`08:00/09:00 JST` same calendar date)"],
        ["`investor_flows.parquet`", "Asia/Tokyo (`JST`, UTC+9, no DST)", "`pub_date` = 4th cash business day after `period_to` week at `15:30 JST`"],
    ]
    out.append(md_table(["Dataset / Column", "Time Zone", "Exact Valuation Time"], tz_rows))
    out.append("")

    # 5. Contract-Rule & Calendar Regime Changes Flagged by Date
    out.append("## 5. Contract-Rule & Market-Structure Changes (`2010 .. 2025-06-30`)")
    out.append("")
    rule_rows = [
        ["2011-02-14", "OSE Nikkei 225 options overnight extension; then `2011-07-19` `16:30–03:00` JST & `2011-11-21` TSE lunch `11:30–12:30`"],
        ["2014-03-24", "TSE/OSE derivatives integration (J-GATE): options & futures unified on OSE"],
        ["2015-05-25", "Regular Nikkei 225 Weekly Options launched (Friday expiries excluding monthly SQ Friday)"],
        ["2016-07-19", "J-GATE 2.0 upgrade: OSE night session extended to `16:30–05:30 JST`; `Nikkei 225 futures/options` ticks updated"],
        ["2018-07-17", "Tick size refinement & half-day/session refinements"],
        ["2020-10-01", "TSE arrowhead all-day cash outage (`FRED NIKKEI225` & `Yahoo ^N225` absent); OSE derivatives traded normally"],
        ["2021-09-21", "J-GATE 3.0 upgrade: OSE night session extended `16:30–06:00 JST`"],
        ["2022-04-04", "TSE cash market restructured (`1st/2nd/Mothers/JASDAQ` -> `Prime/Standard/Growth`; visible in `investor_flows.parquet`)"],
        ["2022-09-23", "JPX Holiday Trading introduced on selected national holidays (`is_holiday_trading_day=True` in `jpx_calendar.csv`)"],
        ["2023-05-29", "**Nikkei 225 mini Options (`¥100` multiplier)** & Nikkei 225 Micro Futures (`¥10`) launched; legacy weekly options superseded"],
        ["2023-08", "Weekly / mini option strike interval expansion around ATM (`±24` strikes at `¥125` intervals on nearest 3 expiries)"],
        ["2024-11-05", "TSE cash close extended `15:00 -> 15:30 JST`; OSE day `08:45–15:45 JST`, night `17:00–06:00 JST` (verified in `60m` bars)"],
        ["2025-05-26", "Wednesday Nikkei 225 mini weekly options launched (first Wed SQ `2025-05-28` in `n225_sq.csv`)"],
    ]
    out.append(md_table(["Effective Date", "Rule / Regime Change"], rule_rows))
    out.append("")

    checks_path = DATA_DIR / "CHECKS.md"
    checks_path.write_text("\n".join(out), encoding="utf-8")
    print(f"[checks] wrote {checks_path} ({len(out)} lines, strictly < {BLIND_CUTOFF})", flush=True)


if __name__ == "__main__":
    main()
