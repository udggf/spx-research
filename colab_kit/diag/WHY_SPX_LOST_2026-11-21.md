# Why the SPX 1-minute 0-30 DTE models lost (diagnosis, 21 Nov 2026)

Source: the labelled dataset the models learned from (`spx_all_1m_0to30dte_2022_2025.parquet`, 18 action columns =
real P&L of each trade after its cost); script `why_spx_lost.py`, output `why_spx_lost.log`. No model was rerun.

## 1. The menu had almost nothing to find before any model chose
- 15 of the 18 actions lose on average after costs (2023-25). Before costs, 11 are at or below zero.
- The short-dated long options (0DTE 5/20/60 min, 5DTE 30 min) average -$1 to -$14 BEFORE the $23.20 cost: they are
  fairly priced at the minute scale. Every trade then loses about the cost. That is exactly the neural-exit and RL
  result (-$17 and -$22 a trade).
- The only actions with money in them are the bullish ones held for days: 5DTE call held 1 day (+$24 a trade), 21-30 DTE
  call debit (+$247), 21-30 DTE put credit spread (+$349). Their bearish mirrors lose about the same. The "edge" in the
  menu is the direction of the market in 2023-25 (a bull market), not something a model can time.

## 2. It learned the wrong market
- In 2022 (the first training year, a bear market) the signs were the opposite: bearish actions won (call credit
  spreads +$163, 2-day call spreads +$54) and the bullish ones lost (call debit -$424).
- In 2023 the model mostly picked bearish trades (call credit spreads and 1-day puts: 88 of 139 picks at q98) and they
  lost (-$191 a trade). It carried 2022 into a bull market.

## 3. Far less data than it looked like
- 374k minute rows, but for the actions that carry money the outcome is the same for every minute of a day (the day
  explains 53-100% of the variance; for 14-30 DTE it is 100%). Effective sample: about 950 independent days in total,
  a few hundred in the early training folds, for ~100 features and 4 model families. It could only memorise days.
  That is why 22 of the top 25 features were daily macro / volatility variables and none were minute-level.

## 4. Choosing the top 1-2% made it worse
- Picking the highest of 18 noisy predictions picks the most over-estimated one. Credit spreads win 74-78% of the time
  but lose 3-4x their average win when they lose, so they look excellent in a quiet validation quarter and give it back.

## 5. Smaller issue in the data
- 0-5 DTE trades are priced at each 1-minute bar's last trade (carried forward up to 3 minutes), not at the bid/ask;
  the fixed $23.20 stands in for spread + commission. 14-30 DTE uses real bid/ask. This adds noise, not the losses above.

## Conclusion
Minute-level SPY/SPX option trades are close to fairly priced, so costs decide them; the only money was being long in a
bull market, which the model, trained first on 2022, got backwards and could not learn from ~950 days. A simple
"trailing 20 days positive -> stay in" rule on the bullish multi-day actions made money in 2023-25, which is market
direction persistence (the same idea as the crypto trend model), not an options edge.
