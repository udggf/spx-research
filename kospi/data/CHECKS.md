# Data Quality & Sanity Checks (`D:\0dte\kospi\data`)

Generated: `2026-11-19 08:29:56 KST`

## 1. Row Counts per Year & Calendar Alignment (Trading Days vs Official KRX Calendar)

| Dataset | Window | Expected KRX Trading Days | Observed Days | Missing Trading Days | Extra Days vs Calendar |
|---|---|---:|---:|---|---|
| `k200_index_daily` | 2010-01-01 .. 2026-11-18 | 4154 | 4154 | 0 | 0 |
| `k200_futures_daily` | 2010-03-11 .. 2026-11-18 | 4108 | 4108 | 0 | 0 |
| `investor_flows_daily (KOSPI, cal 2010+)` | 2010-01-01 .. 2026-11-18 | 4154 | 4154 | 0 | 0 |
| `investor_flows_daily (KPI200)` | 2015-01-02 .. 2026-11-18 | 2915 | 2915 | 0 | 0 |
| `investor_flows_daily (Futures)` | 2010-09-20 .. 2026-11-18 | 3974 | 3974 | 0 | 0 |

### Yearly Trading-Day & Row Counts

| Year | Official KRX Days | `k200_index_daily` | `k200_futures_daily` | `investor_flows_daily` | `usdkrw_daily` |
|---:|---:|---:|---:|---:|---:|
| 2005 | pre-2010 | 0 | 0 | 249 | 260 |
| 2006 | pre-2010 | 246 | 0 | 247 | 260 |
| 2007 | pre-2010 | 246 | 0 | 246 | 261 |
| 2008 | pre-2010 | 248 | 0 | 248 | 262 |
| 2009 | pre-2010 | 253 | 0 | 253 | 261 |
| 2010 | 251 | 251 | 205 | 251 | 261 |
| 2011 | 248 | 248 | 248 | 248 | 260 |
| 2012 | 248 | 248 | 248 | 248 | 261 |
| 2013 | 247 | 247 | 247 | 247 | 261 |
| 2014 | 245 | 245 | 245 | 245 | 261 |
| 2015 | 248 | 248 | 248 | 248 | 261 |
| 2016 | 246 | 246 | 246 | 246 | 261 |
| 2017 | 243 | 243 | 243 | 243 | 260 |
| 2018 | 244 | 244 | 244 | 244 | 261 |
| 2019 | 246 | 246 | 246 | 246 | 261 |
| 2020 | 248 | 248 | 248 | 248 | 262 |
| 2021 | 248 | 248 | 248 | 248 | 261 |
| 2022 | 246 | 246 | 246 | 246 | 260 |
| 2023 | 245 | 245 | 245 | 245 | 260 |
| 2024 | 244 | 244 | 244 | 244 | 262 |
| 2025 | 242 | 242 | 242 | 242 | 259 |
| 2026 | 215 | 215 | 215 | 215 | 229 |

### Intraday Series Coverage

| Dataset | Bars | Distinct Trading Dates | First Bar (KST) | Last Bar (KST) |
|---|---:|---:|---|---|
| `k200_index_intraday_1m` | 2710 | 7 | `2026-11-10 09:00:00+09:00` | `2026-11-18 15:30:00+09:00` |
| `k200_index_intraday_5m` | 4295 | 60 | `2026-08-21 09:00:00+09:00` | `2026-11-18 15:00:00+09:00` |
| `k200_index_intraday_60m` | 4367 | 729 | `2023-11-17 09:00:00+09:00` | `2026-11-18 15:00:00+09:00` |

## 2. KOSPI 200 Options EOD, Put-Call Parity, Expiry Intrinsic & VKOSPI Checks

- **NOT RUN — BLOCKED BY AUTHENTICATION:** `k200_options_eod.parquet` and `vkospi_daily.parquet` could not be downloaded without a user-supplied free KRX Open API key (`openapi.krx.co.kr`) or KRX Data Marketplace login (`data.krx.co.kr`, returning HTTP `400 'LOGOUT'`).
- **Checks awaiting Item A data:**
  1. Row counts per year and per expiry type (`monthly`, `thu_weekly`, `mon_weekly`).
  2. Put-call parity sanity (`C_setl - P_setl` vs `F_setl - K` discounted / `S - K` near-ATM deviations reported without modifying raw values).
  3. Expiry-day settlement price (`close` / `NXTDD_BAS_PRC`) vs intrinsic value `max(S_expiry_close - K, 0)` / `max(K - S_expiry_close, 0)` against the official final settlement index.


## 3. Cross-Source Price Comparisons

| Comparison Pair | Overlapping Days | Mean Diff | Median Abs Diff | Max Abs Diff | Notes |
|---|---:|---:|---:|---:|---|
| Naver `KPI200` daily close vs Yahoo `^KS200` `60m` last bar (`15:00` KST bar) | 729 | +0.0559 pts | 0.7200 pts | 29.1300 pts | Yahoo `^KS200` `1d` feed is truncated to 1 day; largest diff (e.g. `2026-06-23` `-29.13` pts) occurs where Yahoo `60m` stops at `14:00` KST without the `15:00` closing-auction bar |
| Naver `KPI200` daily close vs Naver `1m` final bar (`15:30` KST) | 6 | +0.0000 pts | 0.0000 pts | 0.0000 pts | Exact `0.0000` match confirms `15:30` KST auction close (`15:31`/`15:32` dissemination tail prints appear on some days) |
| Naver `FUT` front-month close minus Naver `KPI200` spot close (Basis) | 4108 | +0.521 pts | 0.650 pts | min -16.16 / max +21.93 | Note: spot closes `15:30` (`15:00` pre-Aug 2016) vs futures `15:45` (`15:15` pre-Aug 2016); non-simultaneous 15-min window! |
| USD/KRW: Naver KEB Hana Seoul close vs Yahoo `KRW=X` | 5571 | +3.15 KRW | 3.60 KRW | 5.44% | Largest gaps on Seoul year-end bank holidays (`2008-12-30` when NY/London traded) and 2006-07 Yahoo `KRW=X` bad ticks (`naver_hana_close` prioritized in `primary_close`) |
| USD/KRW: Naver KEB Hana Seoul close vs FRED `DEXKOUS` | 5408 | +1.11 KRW | 1.45 KRW | 5.10% | Seoul spot close vs Federal Reserve H.10 12:00 ET noon NY buying rate (`2008-12-30` Seoul bank closing day) |

## 4. Time Zones (KST) & Daily Value Semantics

- **Canonical Time Zone:** `Asia/Seoul` (**KST, UTC+9**; South Korea observes no daylight saving time).

- **`k200_index_daily.parquet`:** Daily `close` reflects KRX official closing auction value at `15:30 KST` (`15:00 KST` before `2016-08-01`; `16:30`/`16:00 KST` on CSAT days).

- **`k200_index_intraday_*.parquet`:** Bar timestamps stored in `Asia/Seoul`. Naver `1m` runs `09:00:00`..`15:30:00 KST` (occasional `15:31`/`15:32` dissemination tail prints included raw). Yahoo `^KS200` `5m`/`60m` labels bar start times (`09:00`..`14:55` / `09:00`..`15:00` KST; check CSAT days when `10:00`..`16:00` applies).

- **`k200_futures_daily.parquet`:** Naver `FUT` daily OHLCV is **last trade / closing call auction price** at `15:45 KST` (`15:15 KST` before `2016-08-01`; `16:45 KST` on CSAT days). Official daily **settlement price** (`SETL_PRC`) and **open interest** (`ACC_OPNINT_QTY`) await the KRX Open API key.

- **`usdkrw_daily.parquet`:** Mixed-timezone columns are separated intentionally: `naver_hana_close` (KEB Hana Seoul market closing rate), `fred_dexkous_noon_ny` (12:00 PM US Eastern Federal Reserve H.10 fixing), `yahoo_krwx_close` (Yahoo London/UTC snapshot).

- **`investor_flows_daily.parquet`:** Regular trading day net flows. Cash `KOSPI` (`2005-01-03..2026-11-18`) and `Futures` (`2010-09-20..2026-11-18`) come from `stock.naver.com/api/domestic/market/trend/daily` (`tradeType=KRX`) with sub-investor breakdown (`financial`, `insurance`, `trust_private`, `bank`, `other_fin`, `pension`, `other_corp`, `individual`, `foreign`, `institutional`) in **`100M KRW`** plus **`futures_*_contracts`** (`계약`). `KPI200` constituent flows (`2015-01-02..2026-11-18`) come from `m.stock.naver.com/api/index/KPI200/trend` (`100M KRW`; 3 groups only). Options investor flows await KRX Data Marketplace login.

  - `investor_flows_daily` Futures contract 4-group conservation (`2010-09-20+`, N=3974): exact 0 on `3959/3974` days (`15` late-2024+ days have small unallocated Naver residuals up to `1033.0` contracts; reported untouched), all-zero rows = `0`; KOSPI cash 4-group 100M KRW conservation (`2005+`, N=5397): max |sum| = `0.0500` 100M KRW.


## 5. Contract Changes Flagged Across Dataset History

| Milestone Date | Trading Day in `krx_calendar.csv` | Rule / Contract Change |
|---|---|---|
| `2012-03-09` | Yes | Options multiplier `KRW 100,000 -> KRW 500,000` (before 2015 options scope, covered in index/calendar) |
| `2015-07-20` | Yes | Mini KOSPI 200 Futures & Options listed |
| `2016-08-01` | Yes | Regular trading extended +30 min (Cash close `15:00->15:30`, Derivatives close `15:15->15:45`, Expiry `14:50->15:20`) |
| `2017-03-27` | Yes | KOSPI 200 Options & Futures multiplier halved **`KRW 500,000 -> KRW 250,000`** |
| `2019-09-23` | Yes | Thursday Weekly K200 Options listed (first expiry `2019-09-26`) |
| `2023-07-31` | Yes | Derivatives open moved 15 min earlier **`09:00->08:45 KST`**; Monday Weekly K200 Options listed (first expiry `2023-08-07`) |
| `2025-06-09` | Yes | KRX in-house Derivatives Night Session launched (`18:00-06:00+1d KST`, T+1 trade date convention; ended Eurex link) |
| `2025-10-02` | Yes | Chuseok holiday eve derivatives night session special closure |
| `2026-09-14` | Yes | KRX Equity real-time After-Market (`16:00-20:00 KST`) launched (`07:00` pre-market postponed to late 2027) |

### Official KRX Calendar vs Observed Naver `KPI200` Trading Days (`2010-01-01 .. 2026-11-18`): `0` Mismatches
