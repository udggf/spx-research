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
