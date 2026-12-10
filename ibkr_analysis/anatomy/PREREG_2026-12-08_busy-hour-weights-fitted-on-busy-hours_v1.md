# Busy-hour card: are the votes' scores the right ones for busy hours? And one new vote source (written 8 Dec 2026, 19:30 AEST, before any run)

Owner, 8 Dec 2026 evening: the trouble with 2 points is not that more points are bad; some technical votes carry a score they do not earn. And: is there any other vote to include.

Label: IDEA on seen years (2017-18, 2019-20, 2022 - 19 Nov 2025; 2021 and 2 Dec 2025 onward not touched). Description with one written comparison. By the power screen nothing here
can be confirmed inside 24 months; this is to choose what the forward record should carry, not to prove it. Nothing frozen is edited; Model V1 is not changed.

## What is known and what is new

Known (14:58 diagnosis): the 2-3 point band is weak (+19c on 113) because one heavy vote fires alone; card v3 (seven votes, weight 1, picked on all years) is FITTED.
New fact from reading the code today: every vote's weight is its score over ALL hours, but the rule trades only busy hours. The weights were never fitted where they are used.

## Part A: weights fitted on busy hours only, out of period (`cdw_train2_v1.py`, one run)

- Rows, busy cut, cost (9c), three folds (2017-18 / 2019-20 / 2022-25) exactly as `cdx_train2_v1.py`.
- FROZEN FORM: weight of a vote side = its day-unit score on all hours of the two other folds, floored at 0, one decimal; buy when the net is 1 or more.
- BUSY FORM: the same formula on the busy hours of the two other folds only; a side with fewer than 20 busy hits there gets 0.
  Bar: the net level that selects, on the two other folds' busy hours, the same share of hours as "frozen net 1 or more" selects there (and above 0). Fixed before the tested fold is scored.
- Read: trades, after-cost mean, up-hours, score, by fold and by the four periods, both forms; the selected busy-form trades split at the training median of their net (is it a ladder now).
- Per vote and side: frozen weight beside busy weight in each fold. OVER-SCORED = frozen weight 1.0 or more in at least two folds and busy weight 0 in at least two folds.
  UNDER-SCORED = the reverse (busy 1.0+ in two folds, frozen below 0.5 in two).
- Written comparison: BUSY FORM IS BETTER if its pooled mean is 10c or more above the frozen form, it is higher in at least two of three folds, and positive in all three.
  Otherwise NOT BETTER, and the mismatch list stands as description only.

## Part B: a vote from the option quotes (pool 6; stored rows, no pull)

Five pools of price-chart votes gave no new vote. The one source not yet tried as a VOTE in busy hours is the option market itself.
- Input: `oqs_rows_v1.csv` (size resting on same-day option quotes: level and 15-minute change; 2019-20 and 2022-23), the latest stamp at or before the decision minute.
- Four tries: level high / low third, change high / low third; thirds cut on the OTHER period. Busy hours only. Next hour in cents (shares), signed by the try.
- Goes on to a second step only if the pooled score is 2.5 or more in size and the sign is the same in both periods (the pools' bar). With 4 tries chance gives about 0.05 qualifiers.
- A second step would need 2017-18 rows built first; it is named, not run, here.

## Not done here
No option pricing, no forward change, no new recorder, no reserved read.

## RESULT (8 Dec 2026, 19:31 AEST, one run, `cdw_result_v1.json`). Seen years, shares after 9c.

**Part A: NOT BETTER by the written comparison (+2.3c; needed +10c).**
- Frozen form (scores from all hours): 380 trades, +58.2c, score 3.40; folds +24 / +73 / +65c.
- Busy form (scores from busy hours only): 378 trades, +60.5c, score 3.53; folds +22 / +74 / +72c. 361 trades are the same hours in both.
- No vote meets the written OVER-SCORED or UNDER-SCORED tag. Closest: breakout up is scored higher in busy hours (3.2 / 3.0 / 2.8 against 2.1 / 1.8 / 2.7);
  NEW0 turns high falls to 0.8 in one fold (2.7 frozen); short stretch has 11-27 busy hits a fold, too few to score; the RSI, bigger-chart and Bollinger down votes all score higher in busy hours.
- **The size of the score still says nothing, and which half wins flips by period.** Selected trades split at the training median:
  low half +71.8c (150), high half +53.1c (228). 2019-20: low +12c, high +122c. 2022-25: low +147c (66), high +5c (74).
- Mechanism: the owner's reading is right inside each period (a heavy vote fails to earn its score), but it is a different vote each time. In 2019-20 the heavy votes
  (breakout, short stretch, NEW0) paid and the light ones did not; in 2022-25 the light ones (solid candle, candle turn) paid and the heavy ones made +5c.
  A fixed re-weighting cannot fix a ranking that turns over; scores fitted on other periods carry the old ranking in.
- What it supports: treat the buy as yes / no (an up vote with any weight, no down vote objecting), which is what card v3 does, and stop reading the total as strength.
  The 2-point bar was a bet on the ranking; the 1-point bar is nearly the yes / no rule. No change to Model V1 follows.

**Part B: NO VOTE.** 1,224 of the busy hours matched to option-quote size. Level high -5.4c (score -0.32), level low -2.0c, change high -14.5c (-0.83; flips -48 / +9c),
change low +8.1c (0.46; flips). Nothing near 2.5. Size on option quotes says nothing about the next busy hour.

**Next:** votes from other markets at the decision minute (VIX, bonds, dollar over the last hour) in busy hours, two steps, if minute files for them are on hand; the files are checked first.
