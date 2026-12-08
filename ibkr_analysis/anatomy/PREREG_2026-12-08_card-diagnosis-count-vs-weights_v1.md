# Diagnosis of the hourly card in busy hours: plain vote count against weighted points, and which votes carry (written 8 Dec 2026, 14:57 AEST, before any number)

Owner: "Thats surprising" (a higher point total did not pick better hours on 2024-25), "Go run those". DESCRIPTION on years already seen; no verdict, no rule change,
nothing frozen is touched. Shares, free, one run (`cdx_train2_v1.py`).

## Rows

SPY, the five hourly slots, busy hours only (filed cut), 2017-18, 2019-20, 2022 - 19 Nov 2025 (shown as four periods: the last fold split at 1 Jan 2024).
Outcome: bought at the close of t+1, sold at the close of t+61, cents per US$680, 9c cost. Weighted points for each fold are fitted on the other two folds.

## What is computed

1. **Count against weights.** For each busy hour: the weighted net (as now) and the plain count = up votes minus down votes, no weights. For bars net >= 1, 1.5, 2, 3
   and count >= 1, 2, 3: trades, after-cost mean, up-hour %, day-unit score, by period. Also the rank correlation of each measure with the next hour's move inside
   busy hours, by period.
2. **Bands.** The next hour by band of weighted net (below 0, 0 to 1, 1-1.5, 1.5-2, 2-3, 3+) and by count (<= -1, 0, 1, 2, 3+), by period.
3. **Votes.** For each vote: how often it is up in a busy hour and the next hour when it is (by period); and the 1-point rule recomputed with that vote removed.
   A vote "carries" if removing it lowers the rule's after-cost mean in at least three of the four periods; it "hurts" if removing it raises the mean in at least three.

## What would count as "the plain count does as well" (fixed now)

At the count bar whose number of trades is closest to the weighted 1-point rule: after-cost mean within 10c of the weighted rule's pooled mean AND positive in all four
periods. If so, a simpler card is proposed as a NEW candidate with its own rule and forward record; the frozen card and its records stay as they are.

## RESULT (8 Dec 2026, 14:58 AEST, one run, `cdx_result_v1.json`). Description on seen years; shares after 9c; periods 2017-18 / 2019-20 / 2022-23 / 2024-25.

**1. Plain count against weights: the count does NOT do as well (by the rule written above).**
- Weighted, 1 point or more: 380 trades, +58.2c, 63% up-hours, score 3.40; periods +24 / +73 / +62 / +70c.
- Plain count 1 or more (the closest in number): 575 trades, +40.9c, 60%, score 3.02; periods +3 / +65 / +38 / +46c. Positive in all four, but 17c lower (limit 10c).
- Why the weights help: they switch off two up votes that say nothing in busy hours. "Hourly candle turn" up: +3c on 512 hours. "Heavy-volume candle" up: -8c on 221.
  The count treats them like the votes that work.
- Rank correlation with the next hour is small and about equal for both (0.06 to 0.13).

**2. The point total is not a ladder. It dips in the middle.** Next hour by weighted total:
- below 0: -43c (1,083 hours; negative in all four periods). 0 to 1: -2c (988).
- 1 to 1.5: +65c (165; +31 / +48 / +133 / +139). 1.5 to 2: +84c (62).
- **2 to 3: +19c (113; +1 / +101 / +6 / -26).** 3 and over: +99c (40; +41 / +245 / +47 / +78).
- So "2 points or more" is 113 hours of the weak middle band plus 40 strong ones: that is why the 2-point bar did worse than the 1-point bar.
  The 2-3 band is mostly one heavy vote firing alone (quiet-day breakout 2.7, NEW0 turns high 2.2), with nothing else agreeing.

**3. Which votes do the work.**
- Up votes that pay in busy hours: quiet-day breakout +64c (131 hours, positive in all four periods, score 3.17); short stretch with the daily far side +141c (31);
  NEW0 1-hour turns high +51c (74); solid candle through the middle +28c (125, positive in all four).
- Up votes that do not: hourly candle turn (+3c), heavy-volume candle (-8c).
- The down votes matter mostly as a veto on buying, and three of them point down in every period:
  **1-hour RSI turns low: the next hour averages -70c on 441 busy hours (-29 / -108 / -44 / -81c).** Bigger chart turns stretched low: -32c on 490 (all four negative).
  Daily Bollinger turns low: -52c on 157 (all four negative). Removing the RSI or the bigger-chart vote lowers the buy rule in three of four periods.
- One down vote flipped: hourly candle turn DOWN was followed by -87 / -80c in 2017-20 and +69 / +76c in 2022-25. It carries weight 2.0 in the card, and it is why
  the card's sell side as a whole did not survive.

**What this adds up to.** The card in busy hours is roughly: one of four up votes fires and none of three down votes objects. The size of the total adds little.
And a down side may exist after all, in a narrower form than the flipped card: busy hour with the 1-hour RSI vote down. Caution: these votes were chosen because they
worked on 2019-2025, so only 2017-18 (58 hours, -29c) is a kept-back reading for the RSI vote, and it is thin.
