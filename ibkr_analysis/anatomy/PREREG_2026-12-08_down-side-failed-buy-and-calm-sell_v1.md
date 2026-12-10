# Down side for the busy-hour work: a failed buy, and the calm-market card sell with out-of-period points (written 8 Dec 2026, 14:27 AEST, before any number)

Owner, 8 Dec 2026: "All approved" (three directions to more trade days; this is direction 3, a down side) and "Go".
Shares only, free, data already on train2. One run (`ds_train2_v1.py`; the result file is read-only). No forward booking comes out of this test alone.

## Why these two

- The record so far: the card's sell side did not survive points fitted without the tested period (+14.5c, 2022-25 -3.9c); 58 measures on SPY's chart, 9 measures from
  outside it and the option market's own hour gave no new vote. So a down side cannot come from another vote of the same kind.
- **Arm FB (new signal, an outcome rather than a reading):** a busy-hour buy that is under water one hour later. Our own losing calls lose -37% against +22% a win, and
  down hours move further than up hours. Idea: buyers who followed the same push are trapped, and the next hour continues down.
  The exit-rule test says the opposite inside the hour (stops fire near the low and the price comes back), so this can fail; the test decides.
- **Arm CS (the one sell that was steady, re-asked honestly):** the busy-hour card sell in a calm rising market was positive in all four periods with the all-period points
  (description only) and just under its bar as puts (+4.25%, score 0.92). It was never read with points fitted without the tested period. The regime gate itself was found
  by looking at these years, so a pass here is a lead, not a finding.

## Rows

SPY, the five hourly decision minutes (10:35 ... 14:35), three folds: 2017-18, 2019-20, 2022 - 19 Nov 2025 (2021 and 20 Nov 2025 onward are not read).
Card points for each fold are fitted on the other two folds (as `hbo_train2_v1.py`). Busy = the last 60 minutes' movement above SPY's filed per-slot cut.
Outcome = SPY sold short at the close of minute t+1, bought back at the close of t+61, cents per US$680 of SPY, 9c cost.

## Rules (4 tries)

- **FB1 (main):** at decision minute t (11:35 ... 14:35): the previous slot (t-60) was a busy-hour buy signal (busy, net >= 1 point) AND SPY's close at t is below the
  close at t-59 (where that buy was filled). Both are known at t. Sell the next hour.
- **FB2:** FB1 and the hour just ended (at t) is itself busy.
- **CS3:** busy hour, net <= -3 points, SPY's previous close above its 200-day average, previous VIX close <= 20. Sell the next hour.
- **CS2:** the same at net <= -2 points.

Shown beside, no verdict: the previous buy signal was in profit at t (sold the next hour all the same); a busy hour without a buy signal that fell (sold the next hour);
FB1 bought instead of sold is the same number with the sign turned. Every rule also by fold, year, slot, and by trend (above / below the 200-day) x VIX (<= 20 / > 20).

## Words (fixed now)

Per rule: **TOO FEW** under 40 trades. **PASS**: 60 trades or more, after-cost mean positive in every fold that has 10 or more trades, pooled day-unit score >= 2.0.
**LEAN**: pooled mean positive, positive in at least two folds, score >= 1.0. Otherwise **NO**.
Four tries: one score of 2.0 by luck has roughly a 1 in 11 chance, so a single PASS is a candidate, to be priced as single SPY puts at real quotes (2017-18, 2019-20,
2022-23, on disk) with the rule written first. A LEAN is recorded and not priced. If FB1 is clearly negative (score <= -2.0) the reverse (buy again after a failed buy)
is NOT taken from this run; it would need its own rule and a fresh read.
Days in Nov 2025 after the VIX file ends have no regime label and are left out of CS and of the regime split.

## RESULT (8 Dec 2026, 14:28 AEST, one run, `ds_result_v1.json`)

- **FB1 NO:** 106 trades, -50.8c a trade after cost, 41% right, score -1.40. Folds +3.6c (28) / -45.5c (37) / -92.6c (41). **FB2 NO:** 92 trades, -55.9c, score -1.36.
- **CS3 LEAN:** 104 trades (13 a year), +30.0c, 53% right, score 1.25. Folds +51.9c (30) / -43.5c (10) / +31.2c (64). By year 2018 +91, 2019 -44, 2023 +2, 2024 +14, 2025 +75.
  **CS2 NO:** 184 trades, +18.3c, score 0.91 (2023 -32c).
- Beside: previous buy in profit, sold next hour +12.5c (186, score 0.61); busy hour fell with no buy signal, sold next hour +4.1c (825); card sell at 3 points without the
  calm gate +27.4c (227, score 1.51; folds -8 / +9 / +51); every row sold -9.6c.

**Where FB lost, and why.** The idea was wrong way round: after a busy-hour buy signal fails, the next hour goes UP on average (+42c before cost), it does not continue down.
- By size of the failed hour: fell more than 200c -> selling loses 100c (51 trades); fell under 50c -> selling makes +45c (23). The bigger the failure, the bigger the bounce.
- By time: 11:35 and 12:35 selling is mildly positive (+32c on 34, +37c on 25); 13:35 and 14:35 lose 109c and 213c (47 trades). The bounce is an afternoon thing.
- By year: 2018 flat, every year from 2020 negative for the seller.
- It is the card's signal that matters, not the fall: a busy hour that fell WITHOUT a buy signal before it leads nowhere (+4c on 825).
  So trapped buyers are not the story. The card's up reading is still right, one hour late.
- By the rule written above, the reverse (buy again after a failed buy) is not taken from this run (score -1.4 is not a result, and these rows are now seen).
  It matches the owner's own record (the quick re-entry after a failed call was his best money), so it gets its own rule on rows not yet looked at: DIA, QQQ, IWM.

**Where CS stands.** The calm-market sell at 3 points keeps its sign with out-of-period points but is thin: 13 trades a year at +30c, one fold of three negative,
and it already missed its bar as puts (+4.25%, score 0.92). Recorded as a lean; not priced, not booked. A down side is still not found.
