# Nikkei 225 Data Quality & Consistency Checks (`date < 2025-07-01`)

> **Blinding Policy:** All raw and cleaned files store full fetched history untouched, but **every table, row count, date bound, missing-day list, and metric in this report is strictly restricted to dates `< 2025-07-01`** (last check date `2025-06-30`). Zero data dated `2025-07-01` or later is summarized or inspected.

## 1. Row Counts per Year (`< 2025-07-01`) & Calendar Alignment

### 1a. Annual Trading-Day & Daily Series Counts (`2010 .. 2025-06-30`)
| Year | JPX Cash Days | OSE Drv Days | FRED N225 | Yahoo ^N225 | CME NIY=F | CME NKD=F | FRED DEXJPUS | Yahoo USDJPY=X | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2010 | 245 | 245 | 245 | 243 | 252 | 252 | 250 | 261 |  |
| 2011 | 245 | 245 | 245 | 245 | 251 | 252 | 251 | 259 |  |
| 2012 | 248 | 248 | 248 | 248 | 244 | 250 | 251 | 261 |  |
| 2013 | 245 | 245 | 245 | 245 | 252 | 252 | 251 | 260 |  |
| 2014 | 244 | 244 | 244 | 244 | 252 | 252 | 250 | 261 |  |
| 2015 | 244 | 244 | 244 | 244 | 252 | 252 | 251 | 261 |  |
| 2016 | 245 | 245 | 245 | 245 | 250 | 250 | 251 | 261 |  |
| 2017 | 247 | 247 | 247 | 247 | 251 | 251 | 249 | 258 |  |
| 2018 | 245 | 245 | 245 | 246 | 251 | 251 | 249 | 261 |  |
| 2019 | 241 | 241 | 241 | 241 | 252 | 252 | 249 | 260 |  |
| 2020 | 242 | 243 | 243 | 242 | 253 | 253 | 250 | 262 |  |
| 2021 | 245 | 245 | 245 | 245 | 252 | 252 | 249 | 261 |  |
| 2022 | 244 | 248 | 244 | 244 | 251 | 251 | 250 | 260 |  |
| 2023 | 246 | 257 | 246 | 246 | 251 | 251 | 249 | 260 |  |
| 2024 | 245 | 255 | 245 | 245 | 252 | 252 | 251 | 262 |  |
| 2025 | 119 | 126 | 119 | 119 | 123 | 123 | 124 | 126 | H1 only (<2025-07-01) |

- **Pre-2010 History Counts:** `FRED NIKKEI225` (`1949-05-16 .. 2009-12-30`): `15114` rows; `Yahoo ^N225` (`1970-01-05 .. 2009-12-30`): `9858` rows; `CME NIY=F` (`2004-02-20 .. 2009-12-31`): `1481` rows; `CME NKD=F` (`2004-02-17 .. 2009-12-31`): `1481` rows; `FRED DEXJPUS` (`1971-01-04 .. 2009-12-31`): `9784` rows; `Yahoo USDJPY=X` (`1996-10-30 .. 2009-12-31`): `3399` rows.

### 1b. Missing & Extra Days vs Official JPX Cash Calendar (`2010-01-01 .. 2025-06-30`)
- Expected JPX cash trading days: `3790`
- Missing in `FRED NIKKEI225` (`0`): `None`
- Non-calendar dates present in `FRED NIKKEI225` (`1`): `['2020-10-01']` (`2020-10-01` = TSE arrowhead all-day outage when FRED repeated `2020-09-30` close `23185.12` while TSE cash was halted)
- Missing in `Yahoo ^N225` (`2`): `['2010-07-20', '2010-09-15']` (Yahoo feed omissions)
- Non-calendar dates present in `Yahoo ^N225` (`1`): `['2018-07-16']` (`2018-07-16` = Marine Day national holiday; Yahoo emitted a stale duplicate of `2018-07-13` OHLC with `volume = 0`)

### 1c. Intraday Index Coverage (`< 2025-07-01`)
| Year | 60m Bars | First Date (JST) | Last Date (JST) |
| --- | --- | --- | --- |
| 2023 | 196 | 2023-11-21 | 2023-12-29 |
| 2024 | 1703 | 2024-01-04 | 2024-12-30 |
| 2025 | 833 | 2025-01-06 | 2025-06-30 |

- Observed `60m` bar timestamps (`Asia/Tokyo`) before `2024-11-05`: `['09:00:00', '10:00:00', '11:00:00', '12:00:00', '13:00:00', '14:00:00', '15:00:00']`
- Observed `60m` bar timestamps (`Asia/Tokyo`) from `2024-11-05` to `2025-06-30`: `['09:00:00', '10:00:00', '11:00:00', '12:00:00', '13:00:00', '14:00:00', '15:00:00']` (confirms TSE close extension from `15:00` to `15:30` JST)
- `n225_index_intraday_5m.parquet` (`< 2025-07-01`): `0` rows (Yahoo rolling ~60-day window falls entirely at/after blinding cutoff)
- `n225_index_intraday_1m.parquet` (`< 2025-07-01`): `0` rows (Yahoo rolling ~7–30-day window falls entirely at/after blinding cutoff)

### 1d. Official Special Quotation (`n225_sq.csv`) Counts (`< 2025-07-01`)
| Year | Product | Expiry Type | SQ Count |
| --- | --- | --- | --- |
| 2020 | nikkei225_weekly_legacy | weekly_fri | 1 |
| 2021 | nikkei225_monthly | monthly | 12 |
| 2021 | nikkei225_weekly_legacy | weekly_fri | 40 |
| 2022 | nikkei225_monthly | monthly | 12 |
| 2022 | nikkei225_weekly_legacy | weekly_fri | 40 |
| 2023 | nikkei225_mini_weekly | weekly_fri | 24 |
| 2023 | nikkei225_monthly | monthly | 12 |
| 2023 | nikkei225_weekly_legacy | weekly_fri | 16 |
| 2024 | nikkei225_mini_weekly | weekly_fri | 41 |
| 2024 | nikkei225_monthly | monthly | 12 |
| 2025 | nikkei225_mini_weekly | weekly_fri | 19 |
| 2025 | nikkei225_mini_weekly | weekly_wed | 5 |
| 2025 | nikkei225_monthly | monthly | 6 |

- Total pre-blinding SQ entries (`2020-12-30 .. 2025-06-27`): `240` (all on valid JPX cash trading days: non-cash mismatches = `0`).
- Monthly SQ entries (`2021-01 .. 2025-06`) also include `nikkei_vi_sq_value` where published by JPX: `36` non-null rows.

### 1e. JPX Investor Flows (`investor_flows.parquet`) Counts (`< 2025-07-01`)
| Code | Product | Cycle | Rows | First period_to | Last period_to |
| --- | --- | --- | --- | --- | --- |
| 301 | Nikkei 225 Futures | annual | 135 | 2016-12-30 | 2024-12-30 |
| 303 | Nikkei 225 Options - Put | annual | 135 | 2016-12-30 | 2024-12-30 |
| 304 | Nikkei 225 Options - Call | annual | 135 | 2016-12-30 | 2024-12-30 |
| 313 | Nikkei 225 mini | annual | 135 | 2016-12-30 | 2024-12-30 |
| 315 | Nikkei 225 VI Futures | annual | 135 | 2016-12-30 | 2024-12-30 |
| 331 | Nikkei 225 Micro Futures | annual | 30 | 2023-12-29 | 2024-12-30 |
| 332 | Nikkei 225 mini Options - Put | annual | 30 | 2023-12-29 | 2024-12-30 |
| 333 | Nikkei 225 mini Options - Call | annual | 30 | 2023-12-29 | 2024-12-30 |

- Cash Equities (`stock_val`/`stock_vol` `.xls`, `2016..2024` `< 2025-07-01`): `1008` rows across `TSE 1st/2nd/Mothers/JASDAQ` (2016–2021), `Tokyo & Nagoya`, and `TSE Prime/Standard/Growth` (2022–2024). All pre-blinding derivatives CSVs & equities XLS archives downloaded from JPX archive pages are annual (`2016..2024`; rolling weekly/monthly JPX web links only cover recent weeks/months after `2025-07-01`).

## 2. Two-Source Comparisons & Internal Consistency (`< 2025-07-01`)

### 2a. Spot Index: FRED `NIKKEI225` vs Yahoo `^N225`
- Overlapping dates (`1970-01-05 .. 2025-06-30`): `13618`
- Mean abs diff: `0.685976` pts | Median abs diff: `0.000273` pts | Max abs diff: `453.4800` pts
- Dates with `|yahoo_close - fred_close| > 0.05` pts: `384` (`['1970-01-09', '1970-01-27', '1970-02-12', '1970-02-27', '1970-03-16', '1970-03-31', '1970-04-15', '1970-04-23', '1970-05-01', '1970-05-19']`)

### 2b. Official Special Quotation (`n225_sq.csv`) vs Yahoo `^N225` Open & Intraday Range
- Matched SQ dates (`2020-12-30 .. 2025-06-27`): `240`
- `|SQ - Yahoo Open|`: median `31.43` pts, 95th pct `242.49` pts, max `1213.96` pts (expected: Nikkei 225 index `Open` uses initial constituent quotes at 09:00 JST, whereas `SQ` waits up to ~09:15–09:30+ JST until every one of the 225 stocks records an opening print)
- Dates where `SQ` lies outside daily `[yahoo_low, yahoo_high]` (`42`): expected phenomenon ('phantom SQ') when individual constituents open above/below simultaneous index extremes: `frac = 17.5%`

### 2c. CME Futures (`NIY=F` Yen vs `NKD=F` USD) & Spot Basis
- Overlapping CME dates (`NIY=F` & `NKD=F`): `5357`
- `NIY=F - NKD=F` (pts): mean `-19.18`, median `-10.00`, p5/p95 `[-115.0, 55.0]`, max abs `910.0` (quantifies quanto USD-vs-JPY covariance + tick rounding)
- `NIY=F` vs Cash `N225` close (`5050` dates): median basis `2.87` pts (`0.019%`); caution: `NIY=F` daily close reflects CME Globex settlement (~16:00 Chicago / 06:00–07:00 JST next morning), NOT 15:00/15:30 JST Tokyo cash close.

### 2d. USD/JPY: FRED `DEXJPUS` (12:00 NY ET) vs Yahoo `USDJPY=X` (00:00 London)
- Same-date overlapping pairs (`1996-10-30 .. 2025-06-30`): `7145`
- Same-date `|Yahoo(t) - FRED(t)|`: mean `0.3311`, median `0.2100`, 95th pct `1.0300` JPY (clock difference: `00:00 London(t)` vs `12:00 NY(t)` ~17 hours apart)
- Calendar-row `|Yahoo(t) - FRED(t-1)|` (`7433` pairs): mean `0.4007`, median `0.2200` JPY (larger due to non-aligned weekend/holiday rows and Yahoo 00:00 FX session conventions)

### 2e. Investor Flows Internal Conservation Checks (`< 2025-07-01`)
- Equities `.xls` sub-category conservation max error across all `48` `(market, period_to)` tables (`2016..2024`): institutions=`0.0` JPY, financial_institutions=`0.0` JPY, foreigners=`0.0` JPY, individuals=`0.0` JPY (0.0 = exact!).
- Derivatives `Tousi_DV` subtotal conservation (`|market_total - (proprietary + brokerage)|` sales value max error across `51` N225 `(product, year)` pairs): `1000.0` JPY (within `10,000` JPY / `<=10` unit rounding of `1,000`-JPY CSV fields). Surveyed net-buy vs net-sell residual (`proprietary + brokerage` max abs `67096.0` contracts) is non-zero because JPX surveys only capital >= JPY 3B participants (counterparties < JPY 3B sit outside `market_total`).

## 3. Options & Volatility Index Checks (Requires Paid / Manual Unblock)

- **Put-Call Parity (`C - P` vs Futures Settlement):** **NOT RUN / BLOCKED** — `n225_options_eod.parquet` and OSE per-contract futures (`n225_futures_ose_daily.parquet`) require **J-Quants Standard (`¥3,300/mo`)** for regular monthly options or **J-Quants Premium (`¥16,500/mo`)** for mini/weekly options + OSE futures.
- **Expiry Final Value vs Intrinsic against Official SQ (`n225_sq.csv`):** **NOT RUN / BLOCKED** — requires `n225_options_eod.parquet`.
- **Regular (`¥1,000`) vs Mini (`¥100`) Option Price Parity (`1/10` yen check):** **NOT RUN / BLOCKED** — requires J-Quants Premium `n225_options_eod.parquet` covering `NK225E` & `NK225MWE`.
- **Nikkei VI (`nikkei_vi_daily.parquet`):** **NOT RUN / BLOCKED** — `indexes.nikkei.co.jp` and `investing.com` enforce Cloudflare `403` bot protection (stopped per Hard Rule 1); Yahoo `^JNIV` returned `404`. Monthly Nikkei VI SQ values (`2021-01..2022-05`) are preserved in `n225_sq.csv`.

## 4. Time Zones & Daily Valuation Reference Clocks

| Dataset / Column | Time Zone | Exact Valuation Time |
| --- | --- | --- |
| `n225_index_daily.parquet` (`fred_close`, `yahoo_*`) | Asia/Tokyo (`JST`, UTC+9, no DST) | TSE cash market close (`15:00 JST` pre-2024-11-05; `15:30 JST` from 2024-11-05 onward) |
| `n225_index_daily.parquet` (`sq_value` / `n225_sq.csv`) | Asia/Tokyo (`JST`, UTC+9, no DST) | Opening price of each of the 225 constituents on expiry Friday/Wednesday (`~09:00–09:30+ JST`) |
| `n225_index_intraday_{60m,5m,1m}.parquet` | UTC & `Asia/Tokyo` (`dt_jst`) | Bar start timestamps in JST (verified `09:00..15:00` JST in 60m) |
| `n225_futures_daily.parquet` / `n225m_front_continuous.parquet` | `America/New_York` trade date + `ts_jst` | CME Globex daily settlement (~16:00 CT / 06:00–07:00 JST next day) |
| `usdjpy_daily.parquet` (`fred_dexjpus`) | `America/New_York` (`12:00 ET`) | Federal Reserve H.10 Noon NY buying rate (`01:00/02:00 JST` next day) |
| `usdjpy_daily.parquet` (`yahoo_*`) | `Europe/London` (`00:00 GMT/BST`) | Yahoo FX daily bar start (`08:00/09:00 JST` same calendar date) |
| `investor_flows.parquet` | Asia/Tokyo (`JST`, UTC+9, no DST) | `pub_date` = 4th cash business day after `period_to` week at `15:30 JST` |

## 5. Contract-Rule & Market-Structure Changes (`2010 .. 2025-06-30`)

| Effective Date | Rule / Regime Change |
| --- | --- |
| 2011-02-14 | OSE Nikkei 225 options overnight extension; then `2011-07-19` `16:30–03:00` JST & `2011-11-21` TSE lunch `11:30–12:30` |
| 2014-03-24 | TSE/OSE derivatives integration (J-GATE): options & futures unified on OSE |
| 2015-05-25 | Regular Nikkei 225 Weekly Options launched (Friday expiries excluding monthly SQ Friday) |
| 2016-07-19 | J-GATE 2.0 upgrade: OSE night session extended to `16:30–05:30 JST`; `Nikkei 225 futures/options` ticks updated |
| 2018-07-17 | Tick size refinement & half-day/session refinements |
| 2020-10-01 | TSE arrowhead all-day cash outage (`FRED NIKKEI225` & `Yahoo ^N225` absent); OSE derivatives traded normally |
| 2021-09-21 | J-GATE 3.0 upgrade: OSE night session extended `16:30–06:00 JST` |
| 2022-04-04 | TSE cash market restructured (`1st/2nd/Mothers/JASDAQ` -> `Prime/Standard/Growth`; visible in `investor_flows.parquet`) |
| 2022-09-23 | JPX Holiday Trading introduced on selected national holidays (`is_holiday_trading_day=True` in `jpx_calendar.csv`) |
| 2023-05-29 | **Nikkei 225 mini Options (`¥100` multiplier)** & Nikkei 225 Micro Futures (`¥10`) launched; legacy weekly options superseded |
| 2023-08 | Weekly / mini option strike interval expansion around ATM (`±24` strikes at `¥125` intervals on nearest 3 expiries) |
| 2024-11-05 | TSE cash close extended `15:00 -> 15:30 JST`; OSE day `08:45–15:45 JST`, night `17:00–06:00 JST` (verified in `60m` bars) |
| 2025-05-26 | Wednesday Nikkei 225 mini weekly options launched (first Wed SQ `2025-05-28` in `n225_sq.csv`) |
