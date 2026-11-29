# Antigravity brief: search for an INTRADAY S&P 500 edge with information we have not used yet (27 Nov 2026, written by Claude)

## Goal
Find something that predicts the S&P 500's direction over the next 5-60 minutes well enough to pay for SAME-DAY OPTIONS (SPX / SPY 0DTE)
after their real bid / ask, and prove it on data the search did not use. Research only: no orders, no live trading, no paid data.
The owner trades only SPX options intraday. A rule must beat a random entry with the same exits, not just zero.

## Why the bar is high (read before you start)
- A same-day at-the-money option needs the index to move about 0.3-0.4% just to break even; the bid / ask costs 4-6% of premium a round trip.
- Over 6,000 chart / indicator / pattern rules have been tested here this month; none survived costs on unseen data. A search that big
  finds 55-58% "winners" by luck, so anything you find must survive the controls below.

## Closed: do NOT repeat (results in `D:\0dte\ibkr_analysis\anatomy\` PREREG / RESULT files)
- Candles (Nison), volume sequences (Coulling / Weis), Crabel states and opening-range breakouts, Fisher ACD, Williams, Carter, Raschke
  (round 3: 0 of 84), the pattern atlas (664 states), chart patterns traded with book stops / targets (0 of 30, worse than random:
  `PLAN_2026-11-26_patterns-as-trades_v1.md`).
- Moving-average / EMA-stack trend rules (R1-R3), pre-open hour (R4), the LITE model (20 inputs, AUC 0.52), the toolkit of 12 sleeves
  (`PREREG_2026-11-26_toolkit-prune_v1.md`: +0.2% on the unseen year), noise-band momentum (playbook H1), late-day momentum, gap fade, VWAP trend.
- Dealer gamma (GEX): predicts the SIZE of moves, not direction; same-day options already price the bigger moves
  (`PREREG_2026-11-26_spy-gex-intraday_v1.md`, `..._gex-0dte-straddle_v1.md`, `..._gex-10yr-daily_v1.md`).
- Options trade-flow (5-minute SPY / QQQ / IWM flow 2015-23: Stage 3 L3F, Stage 4 S1 / PBF).
- Bollinger / RSI / stochastic reversal families (thousands of versions, 21 Nov).

## Data you may use (all free / already owned)
- SPY 1-minute bars 2016 - Jan 2026 `D:\0dte\market_data\hf_spy_stock_1m.parquet`; moomoo 1-minute bars WITH pre / post market 2018-11 ..
  2026-11 for SPY QQQ IWM DIA SMH XLK XLF XLE TLT HYG GLD UVXY VXX AAPL MSFT NVDA AMZN GOOGL META TSLA (`D:\0dte\market_data\moomoo\1m\`,
  time_key = END of the bar: start-stamp by subtracting 1 minute, see its README).
- The owner's Databento SPY option chain, every contract, cbbo-1m (bid / ask each minute), 3 Nov 2025 - 30 Oct 2026: train2
  `~/mm/in/owner_spy_chain_20251103_20261030/options/<date>.parquet` (rows are stamped at the END of the minute).
- SPX same-day (SPXW 0DTE) near-the-money calls and puts, cbbo-1m, Jan 2024 - Oct 2025: train2 `~/spxday/quotes/<date>.parquet`.
  **WARNING (leak found 27 Nov):** each day holds only strikes from that day's EVENTUAL low - 10 to high + 10, so any input that uses strikes
  more than 10 points from the price leaks the day's future high / low (a skew input showed a fake AUC 0.62 and +15% a trade). Use only
  strikes within 10 points of the price (put strike ceil((S-10)/5)*5, call strike floor((S+10)/5)*5). Claude already tested and closed the
  option-quote inputs on this data (`PREREG_2026-11-27_spx-option-quote-signals_v1.md`): skip search 1 on these SPX files; on the owner's
  SPY chain (all strikes) it may still be run.
- VIX family daily (VIX, VIX9D, VIX1D, VIX3M, VVIX, SKEW): `D:\0dte\market_data\vix_yahoo\`.
- Compute: train2 (`ssh train2`, venv `~/mm/venv`), run long jobs with `nice`, at most 4 workers, delete temporary big files.

## What to search (in this order; stop a line as soon as it fails its gate)
1. **What the 0DTE option quotes say each minute** (never tested here): at-the-money implied volatility and its change over 5 / 15 min,
   put-minus-call implied vol at +/-1% (skew) and its change, call-minus-put mid-price change against the index's own change (does the option
   market move first?), quoted spread widening, quote size imbalance if the files carry sizes. Target: SPY / SPX return over the next
   5, 15, 30, 60 min. Data: the owner's SPY chain (build on Nov 2025 - Apr 2026, check on May - Oct 2026) and the SPX quotes (2024 build,
   Jan-Oct 2025 check).
2. **Scheduled news inside US hours**: 10:00 releases (ISM, JOLTS, consumer confidence, new home sales), 14:00 FOMC statements and the press
   conference: does the first 5 / 15 minutes' direction continue to the next 30-120 min? Release dates from free sources (FRED / ALFRED
   release calendar, Federal Reserve site). Build 2016-19, check 2020-23, report 2024-25.
3. **Cross-asset lead-lag at 1-5 minutes**: do TLT, HYG, UVXY / VXX, SMH, QQQ or the MAG7 move before SPY? (Low prior: these are arbitraged.)
   Moomoo 1-minute files, build 2019-21, check 2022-24, report 2025-26.

## How to test (mandatory; this is how Claude checks your report)
1. **Write a PREREG file before computing any result**, with the clock time read from the system (AEST), the exact inputs, target, split,
   and pass rule. Amend only before results, and say so.
2. **Split by time, never shuffle.** Build period / check period as above. Features may use only data from completed bars before the
   decision time (cbbo rows: a row stamped T is usable only at decisions at or after T). Daily inputs must come from the previous day.
3. **Direction gate (owner's rule):** out-of-sample AUC >= 0.60 on the check period, with a day-block bootstrap 95% interval above 0.50 and
   >= 2/3 of check months above 0.50. Below 0.60: report and stop; no money test.
4. **Money test only after the gate:** trade the signal on REAL same-day option quotes (buy at the ask of the quote stamped at or after the
   decision, sell at the bid), exits fixed in the PREREG (e.g. out at 15 / 30 min), 1 contract. Compare with 200 random entries per trade:
   same day, same option type, same moneyness, entry within +/-60 min, same exits. Pass = mean > 0 after bid / ask AND above the random
   control's 95th percentile in the check period.
5. **Count every variant** you try (inputs x horizons x thresholds) and report the count; the check-period bound must hold at 5% / N.
6. **Audit before reporting:** any win rate > 75% or profit factor > 5 intraday = look for look-ahead first (a past bug here used today's
   close in a "previous day" input). Enter after the decision, never at a price seen before it.
7. **Report**: one markdown file `D:\0dte\ibkr_analysis\anatomy\ag_intraday\REPORT_<date>.md` with every line tried (passes and fails),
   AUC per month, the money test table vs random, the variant count, code paths, and data hashes. Plain language, % and $ (never basis points).

## Rules
- No paid data, no sign-ups, no orders, no live trading, no API keys printed or copied.
- Do not use or copy the owner's personal trade files (IBKR / moomoo fills) or his private strategy documents.
- Do not edit anything in `D:\0dte\ibkr_analysis\paper_bots\`, `guardrails\` or the train2 cron jobs.

## What I (Claude) would have done
1. Start with search 1 on the owner's SPY chain, because it is the only information here that no test has touched and it is the market
   the owner trades. Per minute, from the mid prices: ATM implied vol (Black-Scholes, same-day expiry, time to the close), the +/-1% skew,
   and the 5-minute change in the ATM call mid minus the put mid, measured against the 5-minute SPY change ("option-led" residual).
2. Score each input ALONE first (AUC for the next 15 and 30 min, per month), then at most a 5-input logistic model; no boosted trees
   until something single passes 0.55 in both halves.
3. If nothing reaches AUC 0.56 in the build half, stop line 1 and write it up as closed; do not tune thresholds to rescue it.
4. Then line 2 (news): I expect the 14:00 FOMC first-15-minute move to be the only candidate worth a money test, with very few days
   (about 8 a year), so report it as a lead for forward paper, not a strategy.
5. Skip line 3 unless lines 1-2 leave time: lead-lag at 1 minute in these ETFs is almost certainly priced.
6. Expect a "no pass" overall and say so plainly; a clear negative with the controls above is a useful result.
