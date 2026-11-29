# Antigravity brief: build the final out-of-sample data set (data only, no strategy results)

Written 2026-11-26 ~23:40 AEST by Claude for the owner. Research, not trading. No orders, no paid data, no broker actions.

## Why
We will prune our SPY toolkit (the "grand book": 11 rule sleeves, plus round-3 book setups) and then run ONE final out-of-sample test.
Our test data (`D:\0dte\ibkr_analysis\minute_matrix\holdout_work_lockbox\build\full\base\<year>.parquet`) ends 2025-10-31, and 2024-25
has been looked at too often. The fresh span is **2025-11-03 .. 2026-11-25**. Those rules have never been run on it. You build that data
set so the test can run on it unchanged.

## Split of work (owner, 26 Nov: "why not use the Databento ones we created")
- **Claude does the Databento side on train2** (`~/mm/in/owner_spy_chain_20251103_20261030`): SPY minute bars from the 1-second quotes
  (midpoints) for 3 Nov 2025 - 29 Oct 2026, and option prices for the test. **Do not touch `D:\0dte\databento`** (24 GB raw) or the train2 copy.
- **You do the moomoo side** below. Claude will cross-check your moomoo bars against the Databento midpoints minute by minute; so keep
  `minute` and `date` exactly as specified, and write nothing derived from Databento.
- Disclosure for the report: this span is not fully fresh (SPY minutes Nov 2025 - Jul 2026 were opened once on 24 Nov for playbooks B / E;
  the old 0DTE bot was tested on these option quotes). The toolkit sleeves have never been run on it.

## HARD RULE: keep it unseen
Do **not** compute any trading rule, signal, return-after-signal, P&L, win rate or backtest on the new span, and do not report daily returns
or "how the market did". Only data-quality numbers (row counts, missing minutes, price-match errors against overlapping sources). If one
glance at a strategy result slips in, the test is spoiled. When unsure, stop and write the question in the report instead.

## Tasks (in order)
1. **SPY regular-hours minutes in our build format.**
   - Source: `D:\0dte\market_data\moomoo\1m\SPY\<YYYY-MM>.parquet`. Read `D:\0dte\market_data\moomoo\README.txt` first: bars are stamped at the bar's END, New York time; prices UNADJUSTED; extended hours.
   - Target: `D:\0dte\market_data\oos_2025_11\base\{2025,2026}.parquet`, columns `date` (YYYY-MM-DD), `minute`, `B_open`, `B_high`, `B_low`, `B_close`, `B_volume`, exactly like the lockbox base files.
   - `minute` = minutes from midnight of the bar's START (lockbox convention: 570 = the 09:30-09:31 bar = moomoo time_key 09:31).
   - Keep regular hours only (570..959).
   - **Check the convention before converting anything else.** On the overlap 2024-01 .. 2025-10, join moomoo to the lockbox SPY files and report:
     - the share of minutes matching to the cent;
     - the median and worst absolute close difference;
     - whether the lockbox is split/dividend-adjusted. If it is, apply the same adjustment to the new span and say how.
   - If the minute shift is off by one, fix the mapping, not the data.
   - Volume: report the ratio moomoo / lockbox (it may include or exclude odd lots).
2. **Calendar.**
   - List the full and early-close NYSE sessions from 2025-11-03 to 2026-11-25. Take them from nyse.com holiday pages (cite the URL); include 2025-11-28, 2025-12-24 and any 2026 early closes.
   - Put early-close days in `early_close.txt`. Report any full session missing minutes (over 5 missing = list it).
3. **Pre-open stand-in for ES (our ES 24-hour file ends 2025-11-03).**
   - From moomoo SPY extended hours, write `premarket\{2025,2026}.parquet` with the 04:00-09:30 and 16:00-20:00 minutes, same columns.
   - On the overlap 2019-2025, measure how well the SPY 08:29->09:29 move matches the ES move over the same hour (`D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet`, `ts` in UTC). Report the correlation and the hit rate of the same sign for |ES move| >= 10 bp. These are data-match numbers, not trading results; this is the one comparison you may do, and only on the OLD span.
4. **ES 24-hour after 2025-11-03: search only, do not pay.**
   - Look for a free source that allows research use (CME DataMine free tiers, Kaggle uploads, academic mirrors, the `D:\0dte\market_data` folders).
   - Report what exists, its licence, span and cost.
   - Download nothing paid and do not sign up for anything; free and no sign-up = download into `D:\0dte\market_data\oos_2025_11\es\`, its own folder, untouched.
5. **VIX daily** to 2026-11-25: check `D:\0dte\market_data\vix_yahoo` covers the span; extend it from the same Yahoo endpoint if not.
6. **Manifest:** `oos_2025_11\manifest.csv` (file, rows, first and last date, sha256) and `oos_2025_11\REPORT.md` (every check above, every choice made, every open question).

## What I (Claude) would have done
- Task 1 first, and spend most of the effort on the overlap check. A one-minute stamp slip or an adjustment mismatch would silently ruin the final test. I would not move on until the overlap matches to the cent on 99%+ of minutes, or the reason it doesn't is understood and written down.
- Reuse nothing from round-3 code. Write one small converter script (`D:\0dte\market_data\oos_2025_11\build_oos_v1.py`) that reads moomoo and writes base files, and re-run it end to end.
- Expect ES to be unobtainable for free and not waste hours on it. The fallback is the SPY pre-market stand-in, which is why task 3 measures it on the old span.
- Treat the 2026-11-26 / 27 Thanksgiving days as outside the span (the pull ended 25 Nov).
- Stop and ask rather than guess on anything that changes prices (adjustments, splits, bad prints). Never "clean" a price by smoothing: list bad minutes in the report instead.
- Run Python with `-I` on downloaded files, and keep scripts outside the data folders.
- Keep the report short: one table per check, then the open questions.
