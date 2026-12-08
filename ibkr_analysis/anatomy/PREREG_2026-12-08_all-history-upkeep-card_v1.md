# Upkeep on all history to date, with a break rule (written 8 Dec 2026, 20:19 AEST, before any run)

Owner: "Keep trying". Named in `PREREG_2026-12-08_yearly-upkeep-card_v1.md` after the two-year window proved too short. IDEA, seen years, designed after seeing that result: description with a written comparison.

## Rule (`yuc2_train2_v1.py`, one run; same rows, years, cost and beside-figures as the two-year test)
- KEPT side for test year Y: 20 or more busy hits over ALL years on file before Y, mean next-hour excess move its way above zero, and NOT BROKEN.
- BROKEN: below zero in each of the two most recent years on file before Y, each with 10 or more hits. (A broken side comes back only when that stops being true.)
- UPKEEP BUY: a kept up side fires, no kept down side fires. SELL beside.
- Written comparison: BETTER THAN THE TWO-YEAR WINDOW if the pooled after-cost mean is 10c or more above its +48.6c and at least 5 of 6 years are positive. Otherwise NO BETTER.
- Kept list printed per year.
