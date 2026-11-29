# Prompt for Antigravity: build the KOSPI 200 options research dataset (19 Nov 2026)

Paste everything inside the block into Antigravity, opened on `D:\0dte`.

```text
You are a data engineer. Build a clean, documented research dataset for KOSPI 200 index options (KRX), so a separate researcher can later test trading strategies. Your job is DATA ONLY: collect, clean, check and document. Do not backtest, do not compute strategy returns, do not look for patterns.

== HARD RULES ==
1. Free sources only. Respect each source's terms. If a site needs a login, an API key, or shows a bot check / CAPTCHA, STOP and tell me what account or key is needed; I will sign up and log in myself. Never bypass a login, CAPTCHA or bot check, and never type passwords. If I give you an API key, read it from an environment variable or a file I name; never print it, log it, or write it into code, notes or output files.
2. Write only inside D:\0dte\kospi\data\ (create it). Do not modify, move or delete anything else under D:\0dte.
3. Do not download anything for SPY / US options, and nothing under D:\0dte\databento.
4. Keep every raw download untouched in data\raw\<source>\ and build cleaned files from it with scripts (re-runnable with `python -I script.py`).

== WHAT I NEED (in priority order) ==
A. KOSPI 200 options, END-OF-DAY per series, as far back as possible (ideally 2015+): date, expiry, call/put, strike, open, high, low, close (settlement price if available), volume, open interest, and implied volatility / underlying price if the source gives them. Include weekly expiries (Thursday weeklies and Monday weeklies, from when they were listed) and monthlies. Candidate sources: KRX Open API (openapi.krx.co.kr, derivatives daily trading info; needs my free account and key), KRX Data Marketplace (data.krx.co.kr; login required since Dec 2024). Check both and tell me which needs what before downloading.
B. KOSPI 200 index: daily OHLC as far back as possible (Naver fchart JSON `https://fchart.stock.naver.com/siseJson.nhn?symbol=KPI200&requestType=1&startTime=...&endTime=...&timeframe=day` already works without login), plus any free INTRADAY history (1- or 5-minute) and how far back it goes.
C. VKOSPI (KOSPI 200 volatility index) daily history.
D. KOSPI 200 futures daily (front month): settlement, volume, open interest; plus the futures basis if available.
E. Investor flows: daily net buying by foreign / institutional / individual investors in KOSPI (cash market) and in KOSPI 200 futures and options, if freely available.
F. USD/KRW daily, and an official KRX trading calendar (holidays, half days, expiry dates, the 2025-2026 changes to session times and any night session).
G. Contract specifications over time: multiplier (KOSPI 200 options 250,000 KRW per point since 2017; check), tick sizes, expiry rules (monthly 2nd Thursday; weekly Thursday since 2019; weekly Monday since 2023; check), settlement time and method, trading hours, fees if published.

== CHECKS (write results to data\CHECKS.md) ==
- Row counts per year and per expiry type; trading days vs the official calendar; missing days listed.
- Put-call parity sanity on settlement prices for near-the-money series (report the size of deviations; do not fix them).
- Option settlement prices vs intrinsic value at expiry using the official final settlement index.
- Index levels from two sources compared where both exist.
- Time zones (all KST) and what time each "daily" value refers to (settlement vs last trade vs close auction).
- Contract changes across the history (multiplier, new weeklies, tick sizes) flagged by date.

== OUTPUT ==
data\README.md: every file, its source URL, licence / terms in one line each (commercial use allowed or not), date range, columns, units, time zone, and known gaps. Cleaned files as parquet: k200_options_eod.parquet, k200_index_daily.parquet, k200_index_intraday_<freq>.parquet (if any), vkospi_daily.parquet, k200_futures_daily.parquet, investor_flows_daily.parquet, usdkrw_daily.parquet, krx_calendar.csv, contract_specs.md. Plus CHECKS.md and the scripts. Say plainly what you could not get and what account or key would unlock it.
```
