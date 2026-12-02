# PREREG NB-D: the owner's reversal signs counted as points. Is the combination the signal?

**Status:** plan, committed before the run. Claude, 2 Dec 2026, 21:37 AEST (read from the train2 clock). Identification check. No model is fitted: every sign counts one point. No book touched. Both reserved years excluded (`holdout_2021`), no 2021 price even as lookback.
**Why:** Batches A, B and C tested his reads one at a time (29 checks, chance level). Asked what makes him enter a reversal, the owner answered (2 Dec):
- "those could all be signs but I have seen a confirmation usually be a combination of those";
- "worse ones are bearish engulfing candles that are really big, first one, then continuation of 2 or 3 more candles ... especially if it breaks the mid band within 5 candles, strong bearish, and if no claim back, very bad";
- "if there was significant volume ... people are swapping hands and usually may mean reverse";
- "when the top band is overstretched and down candles start accumulating, when price can no longer go up";
- "if the 1m band stops making higher highs and the 5m or 15m chart looks overstretched I will exit";
- "like the tree learns how many points this gives: if this gives 10, that gives 10, and all reach 40, strong negative sign".
**What was already tried, so this is not called new:** learned-weight models over many signs (the confluence models of cycles 1 to 9, 108 to 212 inputs including 14 Nison formations) failed on real option quotes; they were scored with the old robust loss. His own signs, counted with equal points in his context, against a dose-response test, has not been done.

## Context (when the signs are counted)
At least one higher frame (15-minute, 1-hour, 4-hour, daily band) stretched UP at 0.70 or beyond and none stretched down: bearish signs are counted, the side is DOWN. The mirror: bullish signs, side UP. Every other moment is left out.

## The ten signs (bearish wording; the bullish ones are the exact mirror). Each is 1 point
"Bar" = one-minute candle; all use the decision bar and earlier bars only. "1m range" = the average range of the last 20 bars; "median body" and "median volume" = of the 20 bars before.
1. **Big engulfing:** in the last 5 bars, a down candle whose body covers the previous candle's body and is at least twice the median body.
2. **Down candles accumulating:** at least 3 of the last 4 bars closed down.
3. **Breaks the mid band:** a close crossed below the 1-minute midline within the last 5 bars.
4. **No claim back:** the most recent cross of the midline, 3 to 15 bars ago, was downward and no bar has closed back above it.
5. **Volume on the drop:** the largest down candle of the last 5 bars traded at least twice the median volume.
6. **Failed pushes:** two or more separate pushes into the top of the last 15 bars, the last within 6 bars, and the close at least one 1m range below that high.
7. **First lower close off the high:** the 15-bar high was made in the last 5 bars and one of the last 3 bars closed below the previous bar's low.
8. **Solid candle through the mid band:** in the last 3 bars, a down candle with a body of at least 60% of its range and at least the median body, opening above the midline and closing below it.
9. **Sudden snap:** in the last 2 bars, a down bar with a range of at least 2.5 times the 1m range, starting within one 1m range of the 15-bar high.
10. **No more higher highs:** the last 5 bars made no high above the 15 bars before them.

## The two judged checks (60 minutes; 30 minutes and to the close shown beside)
Outcome: SPY move from the next minute's close, in cents at $680, signed toward the reversal. Difference of means over all rows, day-clustered standard error, as Batches B and C.
- **D1. More points, better turn.** Moments with 4 or more points against moments with 0 or 1. VALID: t at least 2, the same sign in 2019-2020 and 2022 to Nov 2025, AND the means of the four groups (0-1, 2-3, 4-5, 6+) do not fall as points rise (a group with fewer than 50 moments or 30 days is left out of that comparison).
- **D2. His worst case, word for word.** Signs 1, 2, 3 and 4 all present ("really big engulfing, then continuation, breaks the mid band within 5 candles, no claim back") against all other moments in the context. VALID: t at least 2, same sign in both periods.
- OPPOSITE, NOT SHOWN, TOO FEW as in Batch C.

## Shown, not judged
Each sign alone inside the context (present against absent): ten figures, to see which signs would earn points and which would not. Ten looks give a false "2" about one time in three, so none of them is a finding.

## What a result changes
- **D1 or D2 VALID:** the combination is information the tree does not have. The ten signs go to Antigravity for audit and then into the next design as inputs, where the tree learns the points itself (his idea). That is a design change with its own plan and the owner's go.
- **Neither:** the signs as coded do not make the turn more likely, alone or counted. The write-up says which definitions are most likely wrong and asks the owner about those only.

## RESULT (2 Dec 2026, about 21:50 AEST by the train2 clock): D1 NOT SHOWN, D2 NOT SHOWN
72,937 moments in the context (68.6% of all decisions, 1,474 days; reversal side down in 60.7%). Move toward the reversal over 60 minutes, cents.

| Points | Moments (days) | 60 min | 30 min | 2019-2020 / 2022-Nov 2025 |
|---|---|---|---|---|
| 0-1 | 28,094 (1,469) | -2.2 | -1.1 | -0.6 / -3.0 |
| 2-3 | 25,010 (1,459) | -2.3 | -1.4 | -4.4 / -1.1 |
| 4-5 | 9,733 (1,406) | +0.4 | +1.4 | -3.6 / +2.5 |
| 6+ | 1,087 (706) | -13.3 | -6.7 | -8.0 / -16.4 |

- **D1 (4+ points against 0-1):** +1.2 cents (t 0.46), periods -3.5 / +3.7; the groups do not rise with the points, and the highest group is the worst. NOT SHOWN.
- **D2 (big engulfing, then continuation, breaks the mid band, no claim back: all four):** 470 moments on 384 days, -15.9 against -1.9 for the rest: -14.0 cents (t -1.34), -17.9 / -12.0 by period; to the close -31.6 (t -1.8). NOT SHOWN, and it leans the OTHER way: once all four have happened, the next hour more often bounced than continued.
- **Each sign alone (not judged):** solid candle through the mid band +5.5 (t 1.7); no claim back +2.9 (t 1.1); no more new extremes +2.1; breaks the mid band +1.2; first close back +0.5; candles accumulating -0.9; big engulfing -1.9; failed pushes -2.3; volume on the move -3.3 (t -1.1); sudden snap +5.1 on 146 moments (t 0.2). None reaches 2.
- **Limits:** the context is wide (two thirds of all moments have at least one higher frame at 0.70), so it is closer to "any time" than to his "higher frames stretched"; the snap is too rare to judge (146 moments).
- **Reading:** counted with equal points, his signs do not make the turn more likely, and his strongest combination comes after most of the move is done. This agrees with Layer 5 (22 Nov): his confirmation finds true turns 71-76% of the time against 55%, but enters 1.7 ranges from the extreme against 0.8.
