# Prompt for Antigravity: blind replication of the pre-earnings run-up test (19 Nov 2026)

Start only after the download has finished (Claude will confirm; about 536 files in
`D:\0dte\market_data\hf_gemini\raw\options_1m\`). Open Antigravity on `D:\0dte` and paste the block.

```text
You are an independent quantitative researcher. Your job: implement ONE pre-registered test from its written rules, independently, so your result can be compared with another implementation. Do not look at, open, list or search for any other implementation or result of this test: do NOT read anything under D:\0dte\mag7\ml\ (scripts, logs, parquet), and do not read any file whose name contains "runup" outside your own folder. Read only what is listed below.

== RULES ==
1. Read the pre-registration first and follow it exactly: D:\0dte\mag7\PREREG_2026-11-19_earnings-runup-broad.md (including Amendment 1). Run the TRAIN test only (events with E on or before 2023-06-30). Do NOT run the validation period (2023-07-01 onward) and do not open, load or summarise any data dated 2023-07-01 or later. Never touch 2024+ data.
2. Write only inside D:\0dte\mag7\antigravity_runup_replication\ (create it). Do not modify, move or delete anything else.
3. No variants: if something in the rules is ambiguous, choose the most literal reading, write your choice into NOTES.md BEFORE running, and do not try alternatives after seeing results.
4. No network access is needed; do not download anything.

== INPUTS ==
- Universe: D:\0dte\mag7\data\universe_200.csv (178 tickers; columns rank, ticker, cik, size_2022_mb, mag7).
- Earnings: D:\0dte\mag7\data\earnings_broad.csv (SEC 8-K item 2.02 filings: ticker, filing_date, acceptance_utc, items, accepted_et, timing in {after_close, before_open, intraday}, kind in {earnings, other_202}). Use kind == earnings and timing in {after_close, before_open}.
- Option 1-minute last-trade bars by EXPIRY year: D:\0dte\market_data\hf_gemini\raw\options_1m\<TICKER>_<year>.parquet (columns ts (UTC, bar START), underlying, expiry, right (C/P), strike, open, high, low, close, volume). Years 2021-2023 for all tickers; AAPL and TSLA also 2016-2020.
- Trading calendar: derive US trading days from D:\0dte\two_tier\ml\spy_stock_to2023.parquet (column ts, UTC; a day with >= 200 one-minute bars between 09:30 and 16:00 ET is a trading day).

== DATA AUDIT (write to AUDIT.md before running the test) ==
For the option files: rows per ticker and year; share of entry/exit windows (15:40-15:44 ET) with both legs traded near the money; any strike discontinuities suggesting stock splits inside 2021-2023 (list ticker and date; a hold spanning a split must be flagged); duplicate rows; expiry dates that are not trading days; the time-zone check that 15:40 ET bars exist in both summer and winter.

== OUTPUT ==
In D:\0dte\mag7\antigravity_runup_replication\: NOTES.md (your reading of every rule, written before running), AUDIT.md, run_test.py (re-runnable with `python -I run_test.py`), events.csv (one row per used event: ticker, E, D, timing, expiry, days to expiry at entry, strike, entry call and put prices, exit call and put prices, net return r, gross return), counts of dropped events by reason, and RESULT.md: number of events used, mean r, t (clustered by calendar week of E), median, SD, the two date halves, PASS/FAIL per the pre-registration, and the "beside" lines (Mag 7, 50 most-traded, after-close vs before-open, by year, by days to expiry, the timing check). Say plainly if anything could not be done.
```
