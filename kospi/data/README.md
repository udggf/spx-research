# KOSPI 200 Index Derivatives Research Dataset (`D:\0dte\kospi\data`)

Clean, reproducible research dataset built strictly from **free public sources** (`data\raw\<source>\` kept untouched; every deliverable rebuilt with standalone `python -I` scripts under `data\scripts\`).
**Scope:** Data engineering only — no backtesting, returns, or strategy signals.

---

## Status Summary: What Is Built vs. Blocked

| Prompt Item | Target File | Status | Exact Blocker & What Unlocks It |
|---|---|---|---|
| **A. K200 Options EOD** | `k200_options_eod.parquet` | **Blocked (`401`)** | KRX Open API (`https://data-dbg.krx.co.kr/svc/apis/drv/opt_bydd_trd`) requires a free `AUTH_KEY`, and KRX Data Marketplace (`data.krx.co.kr`) returns `400 'LOGOUT'` without login. **Unlock:** Register a free account at `https://openapi.krx.co.kr`, request an API key (`My Page -> API 인증키 신청`), apply for `opt_bydd_trd`, then run `scripts\02_fetch_krx_openapi.py --key-file <path>` and re-run `04` + `05`. |
| **B. K200 Index Daily** | `k200_index_daily.parquet` | **Built** | Official `krx_official_close` column (`kospi_dd_trd`) is `NaN` until KRX Open API key is supplied; Naver `KPI200` (`2006+`) and Yahoo `^KS200` `60m` close (`2023-11-17+`) match tightly. |
| **B. K200 Index Intraday** | `k200_index_intraday_{1m,5m,60m}.parquet` | **Built (short history)** | Free public endpoints cap intraday lookbacks: `1m` (`7d`, Naver+Yahoo), `5m` (`60d`, Yahoo), `60m` (`730d`, Yahoo). No free multi-year 1m/5m source exists without paid vendor feeds or KRX Data Marketplace tick/minute downloads. |
| **C. VKOSPI Daily** | `vkospi_daily.parquet` | **Blocked (`401`)** | Not exposed via Naver `fchart` (`VKOSPI` returns empty) or Yahoo Finance (`^VKOSPI` not available). **Unlock:** Same free `openapi.krx.co.kr` account + apply for `drvprod_dd_trd` (or `data.go.kr` Financial Services Commission Index API `GetMarketIndexInfoService_V2` key), then run `02 -> 04 -> 05`. |
| **D. K200 Futures Daily** | `k200_futures_daily.parquet` | **Built (partial)** | Naver `FUT` gives front-month continuous OHLCV (`2010-03-11..2026-11-18`) + computed basis; official KRX `settlement_price` (`SETL_PRC`), `open_interest`, and `front_month_contract` (`ISU_NM`) are `NaN` until unlocked via `openapi.krx.co.kr` (`fut_bydd_trd`). |
| **E. Investor Flows Daily** | `investor_flows_daily.parquet` | **Built (Cash + Futures; no Options)** | Cash `KOSPI` (`2005+`), `KPI200` (`2015+`), and `Futures` (`2010-09+`, both `100M_KRW` and `contracts`) are built. **Options** investor flows (`options_*`) are `NaN` because neither `openapi.krx.co.kr` nor Naver's JSON APIs expose K200 options net buying; **Unlock Options Flows:** Free KRX account login on `https://data.krx.co.kr` (manual or authenticated session download). |
| **F. USD/KRW Daily** | `usdkrw_daily.parquet` | **Built** | Complete `1981-04-13..2026-11-18` across FRED `DEXKOUS`, KEB Hana via Naver (`2004+`), and Yahoo `KRW=X` (`2003-12+`). |
| **F. KRX Calendar** | `krx_calendar.csv` | **Built** | Complete `2010-01-01..2027-12-31` from official KRX holidays (`2008–2027`), 0 mismatches vs observed `KPI200` (`2010–2026-11-18`). |
| **G. Contract Specs** | `contract_specs.md` | **Built** | Compiled from verified `global.krx.co.kr` pages (`spec_*.html`), KRX fee notices, and regulatory announcements. |

---

## Clean Deliverable Files Reference

> **All timestamps and daily settlement dates use `Asia/Seoul` (KST, UTC+9; no DST) unless explicitly column-scoped (`fred_dexkous_noon_ny` = 12:00 ET NY buying rate; `yahoo_krwx_*` = London/UTC snapshot date).**

### 1. `k200_options_eod.parquet` *(Pending KRX Open API Key)*
- **Source URL:** `https://data-dbg.krx.co.kr/svc/apis/drv/opt_bydd_trd` (requires free `AUTH_KEY`)
- **Licence / Commercial Use:** KRX Open API Terms (`OPPINFO002.jsp`, rev. `2025-12-26`) — non-commercial personal/internal research only, **commercial use and redistribution NOT allowed** (`10,000 req/day/key`).
- **Date Range:** `2010-01-04` onward via API (will be built for requested window `2015-01-01..2026-11-18` once key is provided).
- **Planned Columns / Units:** `date`, `symbol` (`ISU_CD`), `contract_name` (`ISU_NM`), `call_put`, `expiry_type` (`monthly`/`thu_weekly`/`mon_weekly`), `contract_code_ym`, `contract_pair_key`, `strike` (index pts), `expiry_date`, `open`, `high`, `low`, `close`, `settlement_price` (`NXTDD_BAS_PRC`, index pts), `implied_volatility` (`%`), `volume` (contracts), `trading_value_krw` (KRW), `open_interest` (contracts).
- **Time Zone:** `Asia/Seoul` (`15:45 KST` close; `15:20 KST` on expiry day).
- **Known Gaps:** File absent until `02_fetch_krx_openapi.py` is run with a user KRX API key.

### 2. `k200_index_daily.parquet`
- **Source URLs:** `https://fchart.stock.naver.com/siseJson.nhn?symbol=KPI200&timeframe=day` (primary); `fchart` `KOSPI` & `069500`; `https://query1.finance.yahoo.com/v8/finance/chart/%5EKS200` (`60m` & `1d`).
- **Licence / Commercial Use:** Naver & Yahoo Finance Terms — unofficial/public web feeds (`robots.txt Disallow: /` on Naver chart hosts); personal research only, **commercial use and redistribution NOT allowed**.
- **Date Range:** `2006-01-03 .. 2026-11-18` (`5,147` rows).
- **Columns & Units:** `date` (`datetime64[ns]`), `open`, `high`, `low`, `close` (index points), `volume_k_shares` (`1,000` constituent shares), `kospi_close` (index pts), `kodex200_etf_close` (KRW), `yahoo_ks200_60m_last` (index pts, `2023-11-17+`), `yahoo_ks200_1d_close` (index pts, single latest day only due to Yahoo `1d` truncation), `krx_official_close` (`NaN` pending key), `source`, `timezone`.
- **Time Zone:** `Asia/Seoul` (`15:30 KST` official close since `2016-08-01`; `15:00 KST` prior; `16:30`/`16:00 KST` on CSAT days).
- **Known Gaps:** 0 missing trading days `2010–2026-11-18`; Yahoo `^KS200` `1d` API returns only the latest session (`60m` bar gives 729 overlapping days instead); `krx_official_close` awaits key.

### 3. `k200_index_intraday_1m.parquet`, `_5m.parquet`, `_60m.parquet`
- **Source URLs:** `1m`: `https://api.stock.naver.com/chart/domestic/index/KPI200/minute` merged with `https://query1.finance.yahoo.com/v8/finance/chart/%5EKS200?interval=1m&range=7d`; `5m` (`range=60d`) & `60m` (`range=730d`): Yahoo `v8/finance/chart/%5EKS200`.
- **Licence / Commercial Use:** Naver & Yahoo Finance Terms — personal research only, **commercial use and redistribution NOT allowed**.
- **Date Ranges & Sizes:**
  - `k200_index_intraday_1m.parquet`: `2026-11-10 09:00 .. 2026-11-18 15:30 KST` (`2,710` rows across `7` trading days).
  - `k200_index_intraday_5m.parquet`: `2026-08-21 09:00 .. 2026-11-18 15:00 KST` (`4,295` rows across `60` trading days).
  - `k200_index_intraday_60m.parquet`: `2023-11-17 09:00 .. 2026-11-18 15:00 KST` (`4,367` rows across `729` trading days).
- **Columns & Units:** `timestamp_kst` (`datetime64[ns, Asia/Seoul]`), `date`, `open`, `high`, `low`, `close` (index points), `volume_k_shares` (`1m`, `1,000` shares — note Naver JSON labels per-bar volume `"accumulatedTradingVolume"`), `volume` (`5m`/`60m`, Yahoo reported index volume), `source`, `interval`, `timezone`.
- **Time Zone:** `Asia/Seoul`.
- **Known Gaps:** Free feeds limit history to `7d` (`1m`), `60d` (`5m`), `730d` (`60m`). Yahoo `1m` rows (`2026-11-10`) have `NaN` volume; Naver `1m` includes `15:31`/`15:32` dissemination prints on `2026-11-12` & `2026-11-16`; Yahoo `60m` omits the `15:00` bar on rare days (e.g. `2026-06-23`, causing `-29.13` pt gap vs `15:30` close).

### 4. `vkospi_daily.parquet` *(Pending KRX Open API Key)*
- **Source URL:** `https://data-dbg.krx.co.kr/svc/apis/idx/drvprod_dd_trd` (`IDX_NM == '코스피 200 변동성지수'`, requires free `AUTH_KEY`).
- **Licence / Commercial Use:** KRX Open API Terms — non-commercial personal/internal research only, **commercial use and redistribution NOT allowed**.
- **Date Range / Columns / Units / TZ:** Will contain `date`, `open`, `high`, `low`, `close` (annualized implied vol index points, e.g. `%` * 1), `source`, `timezone` (`Asia/Seoul`) once fetched.
- **Known Gaps:** File absent until `02_fetch_krx_openapi.py` is run with a user KRX API key.

### 5. `k200_futures_daily.parquet`
- **Source URL:** `https://fchart.stock.naver.com/siseJson.nhn?symbol=FUT&timeframe=day` (primary); `https://data-dbg.krx.co.kr/svc/apis/drv/fut_bydd_trd` (optional enrichment).
- **Licence / Commercial Use:** Naver Terms — personal research only, **commercial use and redistribution NOT allowed**.
- **Date Range:** `2010-03-11 .. 2026-11-18` (`4,108` rows, 0 missing trading days).
- **Columns & Units:** `open`, `high`, `low`, `close` (index points, `15:45 KST` close since `2016-08-01`; `15:15` prior), `volume_contracts` (front-month continuous contracts), `date`, `k200_spot_close` (pts), `basis_close_pts` (`futures close - spot close`), `basis_close_pct` (`%`), `settlement_price` (`NaN`), `open_interest` (`NaN`), `front_month_contract` (`NaN`), `source`, `timezone` (`Asia/Seoul`).
- **Known Gaps:** `FUT` reflects Naver's continuous front-month price series (no contract identifier, OI, or official daily settlement `SETL_PRC` without KRX key). **Basis caveat:** Cash closes `15:30` (`15:00` pre-Aug 2016) vs Futures `15:45` (`15:15` pre-Aug 2016) — `basis_close_pts` mixes a 15-minute non-simultaneous window!

### 6. `investor_flows_daily.parquet`
- **Source URLs:**
  - `https://stock.naver.com/api/domestic/market/trend/daily?tradeType=KRX&marketType={KOSPI,FUT}` (`2005+` KOSPI cash, `2010-09-20+` Futures)
  - `https://m.stock.naver.com/api/index/KPI200/trend?bizdate=YYYYMMDD` (`2015-01-02 .. 2026-11-18` KPI200 constituents)
- **Licence / Commercial Use:** Naver Terms — personal research only, **commercial use and redistribution NOT allowed**.
- **Date Range:** `2005-01-03 .. 2026-11-18` (`5,397` rows; `KPI200` `2,915` rows `2015+`; `FUT` `3,974` rows `2010-09-20+`).
- **Columns & Units:**
  - Value flows in **`100M_KRW`** (`억원`): `kospi_{individual,foreign,institutional,other_corp,financial,insurance,trust_private,bank,other_fin,pension}`, `k200_{individual,foreign,institutional}`, `futures_{individual,foreign,institutional,other_corp,financial,insurance,trust_private,bank,other_fin,pension}`.
  - Contract flows in **`contracts`** (`계약`): `futures_{individual,foreign,institutional,other_corp,financial,insurance,trust_private,pension}_contracts`, `futures_total_contracts_vol`.
  - Options flows (`NaN`): `options_individual`, `options_foreign`, `options_institutional`.
  - Metadata: `unit_value` (`100M_KRW`), `unit_futures_contracts` (`contracts`), `source`, `timezone` (`Asia/Seoul`).
- **Known Gaps:** `k200_*` begins `2015-01-02` and has 3 main categories only; `futures_*` begins `2010-09-20` (all KRX regular market); `options_*` is all-`NaN` (needs `data.krx.co.kr` login); 15 late-2024+ `FUT` rows have non-zero 4-party sums preserved untouched (`CHECKS.md`).

### 7. `usdkrw_daily.parquet`
- **Source URLs:**
  - `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS` (U.S. Fed H.10 via FRED)
  - `https://api.stock.naver.com/marketindex/exchange/FX_USDKRW/prices` (KEB Hana Seoul close)
  - `https://query1.finance.yahoo.com/v8/finance/chart/KRW=X`
- **Licence / Commercial Use:** Mixed — FRED `DEXKOUS` (U.S. Fed H.10) is **Public Domain: Citation requested (commercial use allowed with attribution)**; Naver/KEB Hana & Yahoo `KRW=X` are **personal/non-commercial only**. Filter `primary_source == 'fred_dexkous'` or column `fred_dexkous_noon_ny` if strict commercial compatibility is required.
- **Date Range:** `1981-04-13 .. 2026-11-18` (`11,631` rows: FRED `1981-04-13..2026-11-13`; Yahoo `2003-12-01..2026-11-18`; Naver/Hana `2004-04-12..2026-11-18`).
- **Columns & Units:** `date`, `fred_dexkous_noon_ny`, `yahoo_krwx_open`, `yahoo_krwx_high`, `yahoo_krwx_low`, `yahoo_krwx_close`, `naver_hana_close`, `primary_close` (KRW per 1 USD; preference order `naver_hana_close > yahoo_krwx_close > fred_dexkous_noon_ny`), `primary_source`.
- **Time Zone:** Separated by column (`naver_hana_close` = Seoul close KST; `fred_dexkous_noon_ny` = 12:00 ET NY; `yahoo_krwx_*` = London/UTC snapshot).
- **Known Gaps:** US vs Korean holiday schedules differ slightly (e.g. `2008-12-30` Seoul bank holiday causes ~5% divergence vs NY/London); `yahoo_krwx_close` contains isolated bad ticks in 2006–2007 (`naver_hana_close` takes priority in `primary_close`).

### 8. `krx_calendar.csv` & `contract_specs.md`
- **Source URLs:**
  - `https://open.krx.co.kr/contents/MKD/01/0110/01100305/MKD01100305.jsp` & `https://global.krx.co.kr/contents/GLB/05/0501/0501110000/GLB0501110000.jsp` (KRX holidays 2008–2027)
  - `https://global.krx.co.kr/contents/GLB/02/0201/0201040202/GLB0201040202.jsp` (K200 Options specs), `GLB0201040201` (Futures), `GLB0201040207` (Mini Options), `GLB0303020100` (Trading Hours), `GLB0303040200` (Settlement), `GLB0502020101` & `GLB0502020201` (Night Session).
- **Licence / Commercial Use:** Korea Exchange public web reference (`robots.txt Allow: /`) — internal research/reference use with attribution; **commercial redistribution NOT allowed** without KRX agreement.
- **Date Range (`krx_calendar.csv`):** `2010-01-01 .. 2027-12-31` (`6,574` calendar days).
- **Columns (`krx_calendar.csv`):** `date`, `day_of_week`, `is_weekend`, `is_krx_holiday`, `holiday_name_ko`, `holiday_name_en`, `is_trading_day`, `has_naver_kpi200_bar`, `special_session_type`, `equity_open_kst`, `equity_close_kst`, `equity_aftermarket_kst`, `drv_open_kst`, `drv_close_kst`, `drv_expiry_close_kst`, `night_session_status`, `night_session_open_kst`, `night_session_close_kst`, `night_session_note`, `is_monthly_expiry`, `monthly_contract_ym`, `is_thu_weekly_expiry`, `is_mon_weekly_expiry`.
- **Time Zone & Known Gaps:** All times **KST (`Asia/Seoul`)**. 2027 South Korean temporary/CSAT holidays beyond KRX's published `2027` base holiday list may still be amended by KRX closer to date.

### 9. `CHECKS.md` & `scripts/`
- **`CHECKS.md`:** Generated automatically by `scripts\05_run_checks.py` (`99+` lines covering calendar mismatches, yearly counts, intraday coverage, blocked/completed options parity & expiry intrinsic checks, cross-source diffs, KST timestamps, and regime milestones).
- **Scripts (`D:\0dte\kospi\data\scripts\`):** All re-runnable independently with `python -I`:
  1. `01_fetch_raw_public.py` — Fetches untouched free public raw files into `data\raw\{krx_open,krx_openapi_docs,naver,yahoo,fred}\`.
  2. `02_fetch_krx_openapi.py` — Authenticated KRX Open API downloader (`--key-file <path>` or `KRX_OPENAPI_KEY` env var); stops cleanly with instructions if no key is provided and never logs/prints/stores keys.
  3. `03_build_calendar_and_specs.py` — Builds `krx_calendar.csv` and `contract_specs.md`.
  4. `04_build_parquets.py` — Builds all Parquet deliverables from `data\raw\`.
  5. `05_run_checks.py` — Verifies calendar, counts, cross-source parity/diffs, flow conservation, and options checks (when present), outputting `CHECKS.md`.

---

## How to Rebuild or Unlock Remaining Items

```powershell
# 1. Re-run public collection & rebuild all currently available files:
python -I D:\0dte\kospi\data\scripts\01_fetch_raw_public.py
python -I D:\0dte\kospi\data\scripts\03_build_calendar_and_specs.py
python -I D:\0dte\kospi\data\scripts\04_build_parquets.py
python -I D:\0dte\kospi\data\scripts\05_run_checks.py

# 2. Optional: Unlock Items A (Options EOD), C (VKOSPI), D (Futures settlement/OI), B (official K200 close):
#    Put ONLY your KRX Open API key in a local file (outside this folder), then run:
python -I D:\0dte\kospi\data\scripts\02_fetch_krx_openapi.py --key-file C:\path\to\krx_key.txt --start 20150101 --end 20261118
#    (4 APIs * 2,915 days = 11,660 calls; exceeds 10,000/day key cap, so run twice across 2 days or pass --apis opt_bydd_trd drvprod_dd_trd fut_bydd_trd first = 8,745 calls)
python -I D:\0dte\kospi\data\scripts\04_build_parquets.py
python -I D:\0dte\kospi\data\scripts\05_run_checks.py
```
