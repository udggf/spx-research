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

## RESULT (8 Dec 2026 ~09:44 AEST; one run; `hbo_result_v1.json`; the all-period weights reproduce the filed ones exactly)

**Both rules HOLD by the written words, with weights that never saw the period they trade. About 40% of the filed edge was the weight fit.**
- A CARD ANY (side at |net| >= 1): 1,195 trades on 586 days, +28.4c after cost, right 56%, score 2.92 (bar 2.5). Folds after cost:
  2017-18 +30.3c (218), 2019-20 +57.9c (345), 2022-25 +11.6c (632). With the filed weights on the same rows: +47.6c, score 5.39.
- B CARD 2 (buy at net >= 2): 153 trades on 94 days, +40.1c after cost, right 63%, score 2.03 (bar 2.0, at least 60 trades): HOLDS by
  three hundredths. Folds +16.7c (40), +146.2c (32), +9.6c (81). Filed weights: +66.7c, 3.77.
- Bars scaled by 0.82 (description): A +28.5c, 2.99; B +52.6c on 201, 3.11.

**Where it holds and where it does not (description, not pre-worded):**
- Buys at 1 point: 380 trades on 237 days, +58.2c after cost, right 63%, score 3.40; folds +24.4c / +72.7c / +64.9c. The steadiest line.
- Sells at 1 point: 815 trades, +14.5c, score 1.20; 2022-25 fold -3.9c. With the filed weights the sell side looked as good as the buy
  side (+48.2c, 4.19): that was the fit. The sell side does not survive.

**Mechanism.** The up votes are a handful of the same continuation states in every period (the 1-hour NEW0 turn, the short stretch, the
contraction-day breakout); their weights barely move when a period is left out (3.3 -> 2.2-3.1, 3.0 -> 1.8-2.8, 2.6 -> 1.8-2.7), so the
buy side keeps its edge. The down weights swing (the hourly candle turn 0.7 -> 0.0-2.0, RSI 3.3 -> 1.9-3.7): the sell side was learnt
per period and does not carry.

**Limits, unchanged:** the choice of the nine votes, the vote cuts and the busy cutoffs were not refitted; the one fully clean quarter
(2021 Q1) had 14 buys and they lost; 2022-25 is the weakest fold for the 2-point bar.

**Standing after the audit and these three runs:** the busy-hour BUY side of the card is a real candidate with out-of-period weights
(49 trades a year at 1 point, +58c; 20 a year at 2 points, +40c). The sell side is dropped. Plain busy-hour rules carry nothing.
