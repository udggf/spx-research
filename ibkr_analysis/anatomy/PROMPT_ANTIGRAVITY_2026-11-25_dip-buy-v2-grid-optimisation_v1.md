# Brief for Antigravity: full-grid optimisation of "Dip-buy calls v2.0" (SPY options)

Written 25 Nov 2026 by Claude for the owner. You are taking over one job: search every combination of the strategy's settings
(signal thresholds, strike, days to expiry, holding days, partial exits) and report which combinations, if any, are better than
the current rule **on data they were not chosen on**. The owner will read your report on a phone, so write it in plain words.

Work only in `D:\0dte\ibkr_analysis\anatomy`. Research only: no orders, no paid data, no installs, nothing on the servers.

## 1. What the strategy is now (the baseline you must beat)

One strategy, three triggers, SPY options, one position at a time. At each US close take the FIRST trigger that fits.

| Trigger | Condition at the close | Call bought at the close | Sold |
|---|---|---|---|
| A. Fear | 2-day RSI sum < 35 AND VIX close >= 30 (no 200-day condition) | strike nearest 1.05 x close, nearest expiry >= 30 days | close 5 trading days later |
| B. Deep | v1.2 signal AND (close < lower Bollinger band (20, 2) OR day return <= -1.5 x sd of the prior 20 daily returns), VIX < 30 | 1.02 x, >= 7 days | first later close above the 5-day average |
| C. Ordinary | any other v1.2 signal, VIX < 30 | 1.00 x, >= 7 days | first later close above the 5-day average |

Definitions (all on SPY's dividend-adjusted close `ac`; copy the code, do not re-derive it):
- 2-day RSI = Wilder RSI(2); "RSI sum" = today's + yesterday's.
- v1.0 = RSI sum < 35 and `ac` > 200-day simple average.
- v1.1 = v1.0 minus days that broke 2 or more of EMA 20 / 60 / 120 / 250 (yesterday's close above the EMA, today's below).
- v1.2 = v1.1 minus days with an EMA20 or EMA60 rejection in the last 6 days (previous close below the EMA, high >= EMA,
  max(open, close) <= EMA).
- The engine for all of this is the top of `optB_gemini_dip_filter_v1.py` (everything before the line `LINES = (`), reused by
  `optB_partAN_bigday_calls_v1.py` -> `optB_partAR_highvix_explore_v1.py` -> `optB_partAX_far_otm_v1.py`. Reuse it by `exec` as
  those scripts do.

Option execution rules (keep exactly):
- Buy at the ASK at the signal close; sell at the BID at the exit close; $0.007 a share each side.
- Strike = listed strike nearest to multiple x close, accepted if within max($2, 0.6% of spot). Skip rows with ask < 0.05 or ask < bid.
- If the expiry comes before the exit, sell at the last close on or before expiry.
- A trade with no quote on its entry or exit day is dropped and counted.

## 2. Data (all local)

| What | Where |
|---|---|
| SPY daily + dividends, 1993 to 20 Nov 2026 | `optB_out_v1\stitched_daily_now.csv`, `optB_out_v1\stitched_div_now.csv` |
| VIX daily closes | `D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv` |
| SPY end-of-day option quotes, 2014-2025 (date, expiry, strike, right, bid, ask) | `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` |

Python: `py -3.14 -I -X utf8 <script> ...` (pandas, numpy, pyarrow are installed; scipy is NOT). There are no option quotes before 2014.

## 3. Step 0 - reproduce these numbers before anything else

If you cannot reproduce every line to the digit shown, STOP and report the difference. Do not continue with a different engine.

| Line (real quotes 2014-2025) | Trades | Winners | Mean a trade | Source script |
|---|---|---|---|---|
| A: 1.05 x >= 30 d, 5 days | 20 | 75% | +50.9% | `optB_partAX_far_otm_v1.py` ("F exit X4") |
| B: 1.02 x >= 7 d, normal exit | 33 | 61% | +38.5% | `optB_partBB_more_deep_v1.py` ("B0 current") |
| v1.2: 1.00 x >= 7 d, normal exit | 82 | 66% | +19.4% (2014-19 -1.4%, 2020-25 +39.3%) | `optB_partAX_far_otm_v1.py` ("v1.2 exit X0") |
| v1.2 SPY shares 1994-2026 | 215 | 79% | +0.70% | `optB_partAN_bigday_calls_v1.py` engine |

Score used everywhere below: **money a year at 10% sizing** = sum of ln(1 + 0.10 x r) over the trades, divided by the years, x 100.
Baseline B: +8.89% a year (2014-19), +7.93% (2020-25).

## 4. The grid (every combination, each trigger on its own)

Write the number of combinations per trigger at the top of your report.

**Trigger A (fear)**
- RSI sum below: 25 / 35 / 45 / no RSI condition
- VIX at least: 25 / 28 / 30 / 32 / 35
- Strike multiple: 1.00 / 1.02 / 1.03 / 1.05 / 1.07 / 1.10
- Nearest expiry at least: 7 / 14 / 30 / 45 / 60 days
- Exit: first close above the 5-day average, or fixed 1 / 2 / 3 / 4 / 5 / 7 / 10 trading days
- Partial exit: none / half sold at the first close with the call bid >= 1.5 x paid / half at >= 2.0 x paid (other half at the exit)

**Trigger B (deep)** - VIX below the fear threshold in force (30)
- RSI sum below: 25 / 35 / 45
- Bollinger depth: close below the (20, k) band with k = 1.5 / 2.0 / 2.5 / off
- Fall depth: day return <= -m x 20-day sd with m = 1.0 / 1.5 / 2.0 / off (band and fall cannot both be off; depth = band OR fall)
- EMA filters: v1.0 / v1.1 / v1.2
- Strike: 0.97 / 0.99 / 1.00 / 1.02 / 1.03 / 1.05
- Expiry at least: 7 / 14 / 21 / 30 days
- Exit and partial exit: as trigger A

**Trigger C (ordinary)** = signals of the chosen base that are not deep
- RSI sum below: 25 / 35 / 45; EMA filters v1.0 / v1.1 / v1.2
- Strike: 0.95 / 0.97 / 0.99 / 1.00 / 1.02; expiry at least 7 / 14 / 21 / 30 days
- Exit and partial exit: as trigger A

Load the quotes once into a dictionary keyed by (date, expiry, strike) so the grid runs in minutes, not hours.

## 5. How a combination is judged (fixed; do not change after seeing results)

A grid this size WILL produce good-looking winners by luck. So the choice and the verdict use different data.

1. **Two folds.** Triggers B and C: fold 1 = 2014-2019, fold 2 = 2020-2025. Trigger A (too few early trades): fold 1 = 2014-2021,
   fold 2 = 2022-2025. Rank every combination on fold 1 and read it on fold 2; then the reverse.
2. A combination **holds** only if, in BOTH directions, it is in the top 10% of its trigger's grid on the choosing fold AND beats
   the current baseline's score on the other fold, with at least 8 trades in each fold (6 for trigger A).
3. **Older years, shares only (1994-2013, no option prices):** on the combination's own signal and exit, mean SPY return a trade
   > 0 and at least 60% winners.
4. **Plateau:** at least 70% of its neighbours (one step in any single setting) also beat the baseline on both folds. A lone spike
   is rejected.
5. **Does the grid carry information at all?** For each trigger report the rank correlation between fold-1 and fold-2 scores
   across the whole grid. If it is below 0.2, say plainly "the grid cannot choose settings for this trigger" and name no winner.
6. Name **at most one** candidate per trigger: among combinations passing 1-4, the one with the highest of its two "other fold"
   scores. Call it a "v2.1 candidate". If nothing passes, the answer is "keep v2.0".

Position size is NOT part of the grid. After step 6, for any v2.1 candidate only, report the account at 5 / 10 / 15 / 25 / 40% of
the account a trade (end value and largest drop) beside the baseline's. The owner's ceiling is 40%; the current sizes are
A 15% / B 10% / C 5% (`optB_partBA_sizing_v1.py`).

## 6. Already tested and closed - do not re-test, do not propose

- Rolling into 1-day calls (much worse). Layer-based dynamic holds, "sell when the ups stop", the owner's reversal signal as an
  exit (all not better). Take-profit / stop on the whole position (1 of 20 passed).
- Trend / regime filters, momentum gates, VIX or option-cheapness timing of ordinary dips, autocorrelation switch.
- Far out-of-the-money calls on deep and ordinary dips (lose in 2014-19). Out-of-the-money calls held to expiry.
- Holding SPY shares, margin, selling puts on margin: the owner trades options only, no margin.
- Same-day (0DTE) versions.
The full ledger is `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md` (Parts A to BD). Read Parts AQ to BD before you start.

## 7. Rules of work

- **Write the plan first:** save `PREREG_2026-11-25_antigravity-dip-grid_v1.md` (grid, folds, judging rules, copied from this
  brief with any reading you had to fix) BEFORE running any option result. Put the clock time on it.
- New files only, all prefixed `ag_`. Do not edit or delete any existing file. Do not touch `train2`, cron jobs or paper books.
- Do not open, read or use `trading_strategy_v1.txt`, `layer4_identify_owner_v1.py`, `layer58_owner.py`,
  `reversal_0dte_quotes_v*.py` or `optB_partAV_reversal_exit_v1.py`: the owner's own rule is confidential and not part of this job.
- No look-ahead: every setting uses only data known at the signal close. Entries never use the exit day's information.
- Report every number with its trade count. Never drop losing combinations from a table.
- If a result looks too good (for example a mean above +100% a trade or 90% winners), assume a bug first and check 5 trades by hand.

## 8. What to hand back

1. `ag_dip_grid_v1.py` (the search) and `ag_dip_grid_results_v1.csv` (one row per combination: settings, trades, winners, mean,
   score per fold, 1994-2013 share mean and winners, pass / fail on each rule).
2. `AG_REPORT_2026-11-25_dip-grid_v1.md`, at most two pages, in this order:
   - the verdict in one sentence per trigger ("keep v2.0" or the v2.1 candidate with its settings);
   - Step 0 reproduction table (yours beside the expected numbers);
   - combinations per trigger, how many passed each rule, the fold-to-fold rank correlation;
   - for each candidate: trades a year, winners, mean a trade, score on each fold, largest drop at 10%, and the same for the baseline;
   - what you could not check and why.
3. Plain language: say "winners 61%" and "money a year", not jargon; times in AEST.

A result here is a candidate for forward paper trading only. Do not describe anything as proven or as advice.
