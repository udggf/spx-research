# Upkeep on all history to date, with a break rule (written 8 Dec 2026, 20:19 AEST, before any run)

Owner: "Keep trying". Named in `PREREG_2026-12-08_yearly-upkeep-card_v1.md` after the two-year window proved too short. IDEA, seen years, designed after seeing that result: description with a written comparison.

## Rule (`yuc2_train2_v1.py`, one run; same rows, years, cost and beside-figures as the two-year test)
- KEPT side for test year Y: 20 or more busy hits over ALL years on file before Y, mean next-hour excess move its way above zero, and NOT BROKEN.
- BROKEN: below zero in each of the two most recent years on file before Y, each with 10 or more hits. (A broken side comes back only when that stops being true.)
- UPKEEP BUY: a kept up side fires, no kept down side fires. SELL beside.
- Written comparison: BETTER THAN THE TWO-YEAR WINDOW if the pooled after-cost mean is 10c or more above its +48.6c and at least 5 of 6 years are positive. Otherwise NO BETTER.
- Kept list printed per year.

## RESULT (8 Dec 2026, 20:19 AEST, one run, `yuc2_result_v1.json`): NO BETTER (+41.0c against the two-year window's +48.6c).

- All-history upkeep BUY: 318 trades, +41.0c after cost, 59% right, score 2.40, positive in all six years (+292 on 3 / +179 / +24 / +36 / +24 / +27c). SELL beside: 797, +23.8c, 2023 -24c.
- Why no better: "mean above zero to date" is too easy a bar. The hourly candle turn up (+11c pooled, a vote with no score) is above zero from 2022 on and is never broken by the rule,
  so it stays in for good and waters the buys down: 165 buys in 2022 at +24c where card v3 takes 91 at +57c. The long window did bring back the thin lasting votes (short stretch, NEW0, breakout in 2025).
- What two no-hindsight versions agree on: the busy-hour buy is positive in every year 2019-2025 at **+41 to +49c a trade**, against +69c (frozen) and +83c (v3) measured with later years in view.
  The difference is the price of not knowing in advance which votes are noise.
- A third version (a real evidence bar to enter, such as a score of 2 to date) would be the third design on the same six years tonight; it is named and NOT run: the forward record is the judge.
