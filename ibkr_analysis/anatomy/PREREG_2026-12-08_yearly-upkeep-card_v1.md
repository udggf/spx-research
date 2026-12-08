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

## RESULT (8 Dec 2026, 19:42 AEST, one run, `yuc_result_v1.json`): HOLDS, NOT BETTER THAN FROZEN.

- **Upkeep BUY:** 326 trades in six years, +48.6c after cost, 60% right, score 2.97, positive in all six years (+292 on 3 / +179 / +33 / +44 / +31 / +38c).
  This is the first figure for the buy side that uses nothing from the tested year or later: no weights, no vote choice.
- Frozen form on the same years: 289 trades, +68.8c, score 3.36. Card v3: 230, +83.3c, 4.10. Both chose weights or votes with later years in view, so they flatter.
  Upkeep is 20c under the frozen form and above it in 3 of 6 years.
- Upkeep SELL (beside): 775 trades, +25.3c, score 1.97; 2023 -27c.
- **Why it is not better (mechanism).** A two-year window is too short to tell a thin vote from a dead one:
  - it let the two no-score votes in when they had a lucky pair of years (candle turn up from 2022, heavy volume from 2024): 2022 has 179 buys at +33c against v3's 91 at +57c;
  - in 2025 it dropped breakout, solid candle and NEW0, not because they failed but because they had under 20 busy hits in 2023-24;
  - in 2019 it had only one up vote to work with (3 trades).
- Reading: scores last (tonight's earlier result), so a short window throws away the proof a lasting vote has built up. The fix that follows is the opposite of fast upkeep:
  judge each side on ALL its history to date, and drop it only on a clear break. That variant is named here, not run.
- Honest size of the buy side with no hindsight: about +49c a trade, some 70% of the frozen figure.
