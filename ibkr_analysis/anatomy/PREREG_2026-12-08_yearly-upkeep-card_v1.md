# Yearly upkeep rule on the yes / no card, walked forward (written 8 Dec 2026, 19:41 AEST, before any run)

Owner, 8 Dec 2026 evening: "do that". From `PREREG_2026-12-08_do-vote-scores-last_v1.md`: sides above zero over the last two years made +33.9c the next year, the others -10.6c.

Label: IDEA on seen years; the upkeep idea itself came from these years tonight, so this is description with a written comparison. Nothing frozen is edited.

## Rule (`yuc_train2_v1.py`, one run)
- Rows: busy hours as tonight. Test years 2019, 2020, 2022, 2023, 2024, 2025. Look-back = the two calendar years on file before the test year (2021 is skipped: for 2022 they are 2019 and 2020).
- KEPT side for a year: 20 or more busy hits in the look-back and its mean next-hour excess move, signed its way, above zero. Weight 1. Nothing from the test year or later is used.
- UPKEEP BUY: at least one kept up side fires and no kept down side fires. Bought at the close of t+1, sold at t+61, less 9c.
- UPKEEP SELL (beside, no verdict): at least one kept down side fires and no kept up side fires.
- Beside: the frozen form (net 1 or more, weights fitted without the tested period) and card v3's BUY on the same years.
- Written comparison for the BUY: HOLDS if the pooled after-cost mean is above zero, the day-unit score is 2.0 or more and 5 of 6 years are positive.
  BETTER THAN FROZEN if also 10c or more above the frozen form pooled and higher in 4 of 6 years.
- Also printed: the kept list each year, so the owner can see when a side was dropped or came back.
