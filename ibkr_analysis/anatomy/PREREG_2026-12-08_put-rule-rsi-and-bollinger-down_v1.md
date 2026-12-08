# Put rule from the two steadiest down votes: 1-hour RSI and daily Bollinger turning low (written 8 Dec 2026, 21:23 AEST, before any run)

Owner, 8 Dec 2026 evening: "keep trying the put rule". From tonight: in busy hours the Bollinger-down vote was right in 7 of 7 years and the RSI-down vote in 6 of 7. IDEA, seen years
(2017-2020, 2022 - 19 Nov 2025), FITTED (both votes were chosen on these years). No new pricing, no pull. Nothing frozen is edited.

## Forms (fixed now; busy hours; no card up vote of the four showing)
- **R (reference):** RSI vote down. This is the filed RSI-down signal (card v3 SELL).
- **P1:** RSI vote down AND Bollinger vote down, same hour.
- **P2:** Bollinger vote down (with or without RSI).

## Shares (`ppr_train2_v1.py`, one run): sold at the close of t+1, bought back at t+61, less 9c
Per form: trades, trades a year, mean, right %, day-unit score, by year (8 or more trades to count), and chance: 10,000 random draws of the same number of busy hours within each year, p = share with a mean at least as good.
SHARES PASS = mean above zero, p at or under 0.017 (three forms), positive in all counted years but at most one with 5 or more counted.

## Puts already priced (the 335 RSI-down puts of `bho_trades_v1.csv`, real quotes, in the money; one put per signal hour)
- P1 = those puts whose hour also has the Bollinger vote down. Return a trade, winners, score, by year; against the remaining RSI-down puts with 10,000 shuffles within year (p).
- P2 cannot be priced from this file where RSI is not down; only its share result is read.
- PUT RULE CANDIDATE (P1) = shares pass AND puts mean 5% or more, score 2.0 or more, positive in all counted years but at most one with 4 or more counted.
  BETTER THAN RSI ALONE only if the shuffle p is at or under 0.05 as well. Otherwise the wording says exactly which part failed.
- Said first: P1 will be a small rule (a few to ten trades a year). It can add put days; it cannot be confirmed quickly.
