# PREREG: the frozen hourly card on busy hours only, on the kept-back years (written 8 Dec 2026 ~07:35 AEST, before any number)

Owner's word: 8 Dec 2026, "I gave u approval" (reply to "Needs your word: checking busy hours only on the years I kept back").
Years read here: 3 Jan 2017 - 31 Dec 2018 and 2 Jan 2024 - 19 Nov 2025. Calendar 2021 and 20 Nov 2025 onward stay closed (`holdout_2021.py`).

## What is tested
The lead from `PREREG_2026-12-08_hourly-card-by-hour-type_v1.md` (a description on 2019-20 and 2022-23): the frozen card's 3-point trades earn
after a busy hour (+108c / 25 trades, +45c / 46 trades) and about nothing after a mid hour.

## Rule, fixed now
- Trades: the frozen card's own trades as already listed in `hen_trades_early_v1.csv` (2017-18) and `hen_trades_build_v1.csv` (rows from
  2 Jan 2024). Nothing about the card changes. Shares: buy close t+1, sell close t+61, cost 9c per $680 (`H.COST`).
- Busy: rv60 at the decision minute (root of the sum of squared 1-minute log returns over the last 60 bars, closes filled forward at most 5
  minutes; same formula as `hri_train2_v1.period`) ABOVE the frozen cutoff for that slot. Cutoffs come from the screening years only
  (`hbz_cuts_v1.json`, written before this file): 10:35 0.004377, 11:35 0.003432, 12:35 0.002906, 13:35 0.002721, 14:35 0.002829.
  Quiet: below 0.002736 / 0.002193 / 0.001802 / 0.001634 / 0.001695. Mid: between.

## Bars (verdict on BUSY trades only)
- PASS: after cost > 0 in 2017-18 AND in 2024 - 19 Nov 2025; busy beats the rest of the card's trades in both; pooled day-unit score
  (`H.score`) >= 2.0; pooled busy trades >= 30.
- LEAN: after cost > 0 in both and pooled score >= 1.0.
- TOO FEW: fewer than 20 pooled busy trades (no verdict).
- FAIL: anything else.
Reported beside it, no bar: quiet and mid, each year alone, percent right, the in-the-money call where quotes exist (`ITM` column), call and
put direction apart is not applicable (the card buys one side per trade as listed).

## Said now
- The cutoff is a fixed movement level from 2019-23. 2017 was a very quiet year, so it may hold few busy trades; 2018 and 2024-25 carry it.
- 2024 - 19 Nov 2025 is inside the years the card's votes were built on (the busy split was never looked at there). 2017-18 is the cleaner half.
- This is the second look at this idea (first: the description). One run; the result file is written once.

## What follows
- PASS or LEAN: busy trades priced as single calls / puts at real quotes on these years, and a "busy" tag kept beside the forward record in
  its own file (the frozen recorder is not edited).
- FAIL: the lead is closed with where it won and lost; next in the queue is 2a (rare events pooled by family).

## RESULT (8 Dec 2026 ~07:31 AEST, one run, `hbz_result_v1.json`): LEAN
- Busy trades, after cost: 2017-18 +40.7c (16 trades, 56% right); 2024 - 19 Nov 2025 +51.3c (15 trades, 60% right). Both positive.
- Busy beats the rest of the card: +34.8c and +48.8c. Pooled: 31 trades on 24 days, +45.8c, score 1.89 (PASS needed 2.0).
- By year: 2017 no busy trade at all (as said beforehand); 2018 +40.7c (16); 2024 +86.8c (5); 2025 +33.6c (10).
- In-the-money call where quotes exist (2018 only): +2.13% (9 trades, 67% win) against +1.44% quiet (59) and +1.07% mid (10).
- Where it won and lost: 11:35 (+110.8c, 7) and 13:35 (+144.1c, 8) carry it; 12:35 (-23.1c, 6) and 14:35 (-61.4c, 9) lose. Only about half
  the busy trades are right (56-60%); the money is in the size of the winners, as in the description years.
- Not the same shape everywhere: quiet hours earned in 2017-18 (+6.8c, 131 trades) and lost in 2024-25 (-9.3c, 89); mid hours earned in
  2024-25 (+31.0c, 37). Only "busy" is positive in all four periods: +108 (25), +45 (46), +41 (16), +51 (15) = 102 trades in about 9.8 years.
- Limits: about 10 busy trades a year; score just under the pass bar; 2024-25 is inside the card's build years.
- Next (as written above): the busy trades as single calls / puts at real quotes, own prereg.
