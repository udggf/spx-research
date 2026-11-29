# Nikkei 225 Options & Market Research Dataset (`D:\0dte\n225\data\`)

> **Blinding & Scope Rule:** All raw files under `raw/` and cleaned files in this folder store all available fetched history untouched, while **all documented row counts, date bounds, and data quality summaries (`CHECKS.md` and below) are strictly restricted to `< 2025-07-01`** (through `2025-06-30`). Zero data dated `2025-07-01` or later has been summarized, charted, or analyzed.

---

## 1. File Inventory & Source Documentation

### 1.1 Cleaned Research Datasets (Available Free)

| File | Source URL | Licence / Terms | Commercial Use | Date Range (`< 2025-07-01` Verified) | Time Zone | Columns & Units | Known Gaps |
|---|---|---|---|---|---|---|---|
| `n225_index_daily.parquet` | FRED [`NIKKEI225`](https://fred.stlouisfed.org/series/NIKKEI225) & Yahoo Finance [`^N225`](https://query1.finance.yahoo.com/v8/finance/chart/%5EN225) | FRED: Nikkei Inc. copyrighted series, non-commercial research; Yahoo: personal non-commercial API terms | **No** (personal research only) | `1949-05-16 .. 2025-06-30` (`19,364` pre-blinding rows; FRED `1949-05-16+`, Yahoo OHLCV `1970-01-05+`) | `Asia/Tokyo` (JST, UTC+9, no DST) | `date`, `fred_close`, `yahoo_{open,high,low,close,adjclose,volume}`, `open,high,low,close,volume` (index pts / shares), `close_source`, `timezone`, `sq_value,sq_product,sq_expiry_type,nikkei_vi_sq_value`, calendar flags | `OHLC` absent `1949–1969` (FRED close only); `Yahoo` missing `2010-07-20`, `2010-09-15` & emits zero-volume stale duplicate on holiday `2018-07-16`; `FRED` carried forward close on `2020-10-01` TSE outage |
| `n225_index_intraday_60m.parquet` | Yahoo Finance [`^N225` `60m`](https://query1.finance.yahoo.com/v8/finance/chart/%5EN225) | Yahoo Finance personal non-commercial API terms | **No** | `2023-11-21 .. 2025-06-30` (`2,732` pre-blinding bars) | `UTC` (`timestamp_utc`) & `Asia/Tokyo` (`dt_jst`) | `timestamp_utc`, `dt_jst`, `date_jst`, `time_jst`, `open,high,low,close` (index pts), `volume`, `interval` | Yahoo `60m` retention begins `2023-11-21`; earlier intraday index bars unavailable free |
| `n225_index_intraday_5m.parquet` | Yahoo Finance [`^N225` `5m`](https://query1.finance.yahoo.com/v8/finance/chart/%5EN225) | Yahoo Finance personal non-commercial API terms | **No** | `0` rows `< 2025-07-01` (stored rolling window starts after blinding cutoff) | `UTC` & `Asia/Tokyo` | Same schema as `60m` | Yahoo retains only ~60 calendar days of `5m` bars |
| `n225_index_intraday_1m.parquet` | Yahoo Finance [`^N225` `1m`](https://query1.finance.yahoo.com/v8/finance/chart/%5EN225) | Yahoo Finance personal non-commercial API terms | **No** | `0` rows `< 2025-07-01` (stored rolling window starts after blinding cutoff) | `UTC` & `Asia/Tokyo` | Same schema as `60m` | Yahoo retains only ~7–30 calendar days of `1m` bars |
| `n225_sq.csv` | JPX Official SQ Archives (`sq_his.pdf`, `sq_his_mini_weekly.pdf`, `sq.pdf`, `sq_mini_weekly.pdf`) under [jpx.co.jp](https://www.jpx.co.jp/english/markets/derivatives/special-quotation/index.html) | JPX Website Terms: free informational use; copyright © JPX | **Check JPX licence** (internal research only without redistribution) | `2020-12-30 .. 2025-06-27` (`240` pre-blinding SQs: `54` monthly, `97` legacy weekly Fri, `84` mini weekly Fri, `5` mini weekly Wed starting `2025-05-28`; plus post-cutoff schedule stored) | `Asia/Tokyo` (`09:00+ JST` opening auction) | `sq_date`, `product`, `expiry_type`, `contract_label`, `n225_sq_value` (pts), `nikkei_vi_sq_value` (`2021-01..2022-05` monthly only), `source` | JPX PDF archives start `2020-12-30` (weeklies) / `2021-01-08` (monthlies); pre-2021 SQ values require J-Quants or JPX archival purchase |
| `n225_futures_daily.parquet` | Yahoo Finance CME [`NIY=F`](https://query1.finance.yahoo.com/v8/finance/chart/NIY%3DF) & [`NKD=F`](https://query1.finance.yahoo.com/v8/finance/chart/NKD%3DF) | Yahoo Finance / CME delayed non-commercial API terms | **No** | `2004-02-17 .. 2025-06-30` (`5,409` pre-blinding rows; `NIY=F` `2004-02-20+`) | `America/New_York` trade date + `ts_jst` | `date`, `niy_{ts_utc,ts_jst,open,high,low,close,volume}` (JPY 500/pt), `nkd_{...}` (USD 5/pt), `spot_close`, `niy_minus_nkd_pts`, `niy_minus_spot_pts`, `cme_trade_date_tz`, `ose_contract_data_note` | **OSE individual contract months, day/night splits, settlement prices, and OI are NOT included** (require paid J-Quants Premium) |
| `n225m_front_continuous.parquet` | Yahoo Finance CME [`NIY=F`](https://query1.finance.yahoo.com/v8/finance/chart/NIY%3DF) (continuous JPY proxy) | Yahoo Finance / CME non-commercial API terms | **No** | `2004-02-20 .. 2025-06-30` (`5,370` pre-blinding rows) | `America/New_York` trade date + `ts_jst` | `date`, `open,high,low,close` (index pts), `volume`, `spot_close`, `basis_pts`, `basis_pct`, `symbol` (`NIY=F`), `contract_unit_jpy` (`500`), `proxy_for`, `trade_date_tz`, `ts_jst`, `roll_rule` | Proxy using CME Yen `NIY=F` (auto-roll on expiry without explicit roll flags); CME close is ~06:00–07:00 JST next morning, not Tokyo 15:45 close |
| `investor_flows.parquet` | JPX [Derivatives by Investor Type (`Tousi_DV`)](https://www.jpx.co.jp/english/markets/statistics-derivatives/sector/index.html) & [Equities by Investor Type](https://www.jpx.co.jp/english/markets/statistics-equities/investor-type/index.html) | JPX Website Terms: copyright © JPX; internal informational use | **Check JPX licence** | `2016-12-30 .. 2024-12-30` (`6,303` pre-blinding rows: annual derivatives `2016–2024` + annual cash equities `2016–2024`; rolling recent weekly/monthly stored separately post-cutoff) | `Asia/Tokyo` (`pub_time_jst = 15:30 JST` on 4th business day of following week) | `market`, `source_family`, `product_code`, `product_name`, `cycle`, `period_code`, `period_from`, `period_to`, `pub_date`, `pub_time_jst`, `investor_code`, `investor_group`, `sub_detail`, `unit_vol`, `unit_val`, raw `{sales,purchase,total,net_purchase}_{vol,val}` & normalized `*_units` / `*_jpy` | Pre-`2025-07-01` archives on `jpx.co.jp` contain **annual** breakdowns only (historical weekly CSVs/XLS are pruned after a rolling ~5 weeks & ~12 months); survey covers participants with capital `>= JPY 3B` only (`98%+` of market) |
| `usdjpy_daily.parquet` | FRED [`DEXJPUS`](https://fred.stlouisfed.org/series/DEXJPUS) & Yahoo Finance [`USDJPY=X`](https://query1.finance.yahoo.com/v8/finance/chart/USDJPY%3DX) | FRED H.10 public Federal Reserve release; Yahoo personal non-commercial API terms | **FRED: Yes** / **Yahoo: No** | `1971-01-04 .. 2025-06-30` (`13,949` pre-blinding rows; FRED `1971+`, Yahoo `1996-10-30+`) | FRED: `12:00 America/New_York`; Yahoo: `00:00 Europe/London` | `date`, `fred_dexjpus` (JPY per 1 USD), `yahoo_{open,high,low,close,ts_jst}`, `fred_obs_time`, `yahoo_bar_start_time`, `close_diff_same_date` | Yahoo daily FX returns `open == close` at `00:00 GMT/BST` (`08:00/09:00 JST`), ~17h before same-date FRED `12:00 NY ET` |
| `jpx_calendar.csv` | Cabinet Office [`syukujitsu.csv`](https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv) + JPX [Holiday Trading](https://www.jpx.co.jp/english/derivatives/rules/holidaytrading/index.html) & [Last Trading Day](https://www.jpx.co.jp/english/derivatives/rules/last-trading-day/index.html) + FRED cross-check | CAO: Japanese Gov public open data; JPX: © JPX | **CAO: Yes** / **JPX: Check licence** | `2010-01-01 .. 2027-12-31` (`2010 .. 2025-06-30` expected: `3,790` cash days) | `Asia/Tokyo` (JST, UTC+9, no DST) | `date`, `day_of_week`, `is_weekend`, `is_national_holiday`, `national_holiday_name_ja`, `is_year_end_new_year_closed`, `is_half_day`, `is_cash_trading_day`, `is_drv_trading_day`, `is_holiday_trading_day`, `has_fred_n225_pre202507`, `cash_session_jst`, `drv_day_session_jst`, `drv_night_session_jst`, `is_monthly_sq`, `monthly_sq_ym`, `is_weekly_fri_sq`, `is_weekly_wed_sq` | `2020-10-01` cash day flagged `False` manually due to TSE arrowhead outage; `is_holiday_trading_day` derived from finalized JPX Excel files (`2022-09-23+`) |
| `contract_specs.md` | Official JPX/OSE specification HTMLs in `raw/jpx/` | JPX Website Terms: © JPX | Internal reference | `2010 .. 2026` institutional rule timeline | `Asia/Tokyo` (JST, UTC+9, no DST) | Markdown reference tables for Regular (`¥1,000`) & Mini (`¥100`) Options, Large & Mini Futures, ticks, strikes, SCB/DCB limits, fees, and historical session timeline | Complete from official JPX web specifications |
| `CHECKS.md` | Generated by `scripts/05_run_checks.py` | Local generated report | Internal reference | **Strictly `< 2025-07-01`** | `Asia/Tokyo` & source native | Year/product counts, calendar missing days, SQ-vs-open, CME spread, FX clock offset, investor-flow identities | Options & Nikkei VI checks blocked pending keys/files below |

---

## 2. Plain Summary of Unavailable Data & How to Unlock Each

1. **Options End-of-Day (`n225_options_eod.parquet`) — NOT OBTAINED FREE**
   - **What is missing:** Daily per-series EOD OHLC, settlement/theoretical price, volume, open interest, implied volatility, underlying price, and day/night session breakdown for Regular Nikkei 225 Options (`¥1,000`) and Nikkei 225 mini Options (`¥100`).
   - **Why blocked:** J-Quants v2 Free plan (`¥0/mo`) **excludes all derivatives endpoints**. JPX's free Daily Report archive (`jpx.co.jp/english/markets/statistics-derivatives/daily/`) contains only PDFs / ZIPs of PDFs (~1.5 GB rolling from **`2025-02`**, zero `2010–2024` history).
   - **What unlocks it:**
     - **J-Quants Standard (`¥3,300/mo`)**: unlocks `/v2/derivatives/bars/daily/options/225` (Regular Monthly 225 options only, 10-yr rolling depth, no mini or weekly options).
     - **J-Quants Premium (`¥16,500/mo`)**: unlocks `/v2/derivatives/bars/daily/options` (all index options including **Nikkei 225 mini & weekly options** `NK225MWE` back to `2008-05-07`) and `/v2/derivatives/bars/daily/futures` (OSE Large/Mini futures per contract month & session).
     - Put your API key in an environment variable (`JQUANTS_API_KEY`) or external key file and run `scripts/02_fetch_jquants_and_manual.py` + `scripts/04_build_parquets.py`.

2. **Intraday Option Trades / Quotes (`n225_options_intraday_*.parquet`) — NOT OBTAINED FREE**
   - **What is missing:** Tick/bar intraday option quotes or trades for either Regular or Mini options.
   - **Why blocked:** Neither JPX Web, J-Quants v2 (any tier), nor Yahoo Finance provides free intraday option data.
   - **What unlocks it:** Commercial market data purchase (JPX Historical Data Service / Databento / Bloomberg / Refinitiv).

3. **OSE Futures Per-Contract Month & Session (`n225_futures_ose_daily.parquet`) — NOT OBTAINED FREE**
   - **What is missing:** Individual OSE contract-month OHLC, settlement, volume, OI, and day vs night splits (`fut_bydd`).
   - **What unlocks it:** **J-Quants Premium (`¥16,500/mo`)** (`/v2/derivatives/bars/daily/futures`). Meanwhile, `n225_futures_daily.parquet` and `n225m_front_continuous.parquet` provide free daily CME `NIY=F` (JPY) and `NKD=F` (USD) continuous proxies.

4. **Nikkei 225 Volatility Index (`nikkei_vi_daily.parquet`) — NOT OBTAINED AUTOMATED FREE**
   - **What is missing:** Daily Nikkei VI series (`2010+`).
   - **Why blocked:** Both `indexes.nikkei.co.jp` and `investing.com` return Cloudflare `403` bot challenges (halted per Hard Rule 1); Yahoo `^JNIV` returns `404`. *(Monthly Nikkei VI SQ values `2021-01..2022-05` are included in `n225_sq.csv`.)*
   - **What unlocks it:** Open `https://indexes.nikkei.co.jp/en/nkave/index/profile?idx=nk225vi` in a browser yourself, download the CSV into `D:\0dte\n225\data\raw\nikkei_manual\nikkei_stock_average_volatility_index_daily_en.csv`, and re-run `scripts/04_build_parquets.py`.

---

## 3. Re-runnable Pipeline (`D:\0dte\n225\data\scripts\`)

Run strictly inside isolated Python (`python -I`):

```powershell
python -I D:\0dte\n225\data\scripts\01_fetch_raw_public.py
python -I D:\0dte\n225\data\scripts\03_build_calendar_and_specs.py
python -I D:\0dte\n225\data\scripts\04_build_parquets.py
python -I D:\0dte\n225\data\scripts\05_run_checks.py
```

Optional paid/manual fetch (only when `JQUANTS_API_KEY` or `--key-file` is supplied):

```powershell
python -I D:\0dte\n225\data\scripts\02_fetch_jquants_and_manual.py --key-file C:\path\to\jq.key --endpoint options_all --start 2010-01-01 --end 2025-06-30
```
