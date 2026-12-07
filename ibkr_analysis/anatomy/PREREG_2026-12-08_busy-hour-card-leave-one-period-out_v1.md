# PREREG: the card's side in busy hours with weights fitted WITHOUT the period being tested (written 8 Dec 2026 ~09:43 AEST, before any number)

Owner: "Do it". Fable audit, finding 1: the card's weights (`svs8_train2_v1.py`) pool 2017-18, 2019-20 and 2022 - Nov 2025, so no period is
out of sample for the net score.

## Method
- Three folds by source period: 2017-18, 2019-20, 2022 - 19 Nov 2025. For each fold the nine votes' up and down weights are recomputed
  exactly as in `svs8` (day-unit score of the vote's state against the slot mean, floored at zero, one decimal) from the OTHER TWO periods
  only, then the net score is formed on the held-out period.
- Not refitted, said now: which nine votes are on the card (chosen earlier on all periods), the vote cuts (from 2022-25) and the busy
  cutoffs (2019-20 + 2022-23). So this removes the weight fit, not every choice.
- Weights from two periods are smaller than from three (a score grows with the square root of the days), so a fixed bar of 2 points is
  harder to reach. Main rule keeps the bars as written; beside it the same rules with bars scaled by 0.82 (1.64 and 0.82).

## Rules, busy hours only, cost 9c
A. CARD ANY: the card's side when |net| >= 1 (buys and sells).   B. CARD 2: buy when net >= 2.

## Words (each rule)
HOLDS: mean after cost above zero in each of the three folds AND pooled day-unit score >= 2.5 (rule A) or >= 2.0 with at least 60 trades
(rule B). WEAKER BUT POSITIVE: all three folds above zero, score under the bar. FAILS: any fold at or below zero.
Reported beside: the filed (all-period) weights on the same rows, buys and sells apart for rule A, and the refitted weights per fold.

## What follows
A HOLDS: the busy-hour card side is the base; next it is priced as single calls and puts at real quotes (rule first) and the forward
record takes rule A beside rule B. FAILS: the weights were the edge; the card is rebuilt with weights fitted per fold only, or dropped.
