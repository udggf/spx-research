# PREREG: buying against the bigger trend - skip it? (8 Dec 2026, ~19:45 AEST, Claude) - written before any trade is split by these trends

**Owner, 8 Dec:** "No breakdown by coin we need to address the buying against trend issue".

## Known before the test
- Against the last 1 - 15 minutes, the models' trades did BETTER (still-falling bounce buys +24.9%; bounce in a steady fall +19.2%). The bigger trend
  (60 minutes, 4 hours, the 15-minute candle structure) has not been used to split the trades.

## Trades and results
- The 574 live-rule trades, 16 Nov - 4 Dec, recorded asks, published fee; results scored BOTH ways: actual settlement and the new-rule proxy (the two
  differ in 0.9% of windows). All coins together (no coin split, owner's word).

## "Against the trend" (fixed now)
- T1: the side bought is against the last 60 minutes' move (r60m), with |r60m| >= 20 bp.
- T2: against the last 4 hours' move (r240m), with |r240m| >= 40 bp.
- T3: against the 15-minute candle structure: for an Up buy, at least 2 of the last 3 fifteen-minute candles made lower lows AND at least 2 lower highs
  (mirror for a Down buy) - from M3's inputs.
- T4: against both T1 and T2.
For each: (a) trades against vs with; (b) skip the against trades, scored by the loss-cut bar (Sharpe +1.0, total >= 90%, drop no larger, two of three
weeks, 95% of random skips); (c) stake 0.5 on against trades and 1.5 on with-trend trades (equal average stake), Sharpe +1.0 and total >= 90%.

## Reading
- A pass goes to the 14 Dec forward read unchanged; nothing changes in the pilot without the owner. If none passes, the answer for the owner is
  what the against-trend trades earned, plainly.

## Expected, written first
- The models' edge is mostly bought against short moves; against the bigger trend may be weaker. Chance one rule passes ~25%.

## RESULT (8 Dec 2026, ~20:00 AEST): NO AGAINST-TREND RULE PASSES - against-trend trades earn the same as with-trend trades
`crypto_against_trend_v1.py` (train2). Actual settlement (new-rule results in brackets):
- T1 against 60 min: 375 trades won 60%, +15.7% (+16.3%) | with / no trend 199 won 58%, +16.4% (+17.3%).
- T2 against 4 hours: 334, 60%, +16.5% (+16.6%) | 240, 58%, +15.1% (+16.8%).
- T3 against the 15-min candles: 291, 60%, +16.8% (+17.5%) | 283, 58%, +15.1% (+15.8%).
- T4 against both 60 min and 4 hours: 264, 59%, +14.6% (+14.6%) | 310, 59%, +17.1% (+18.4%).
- Skipping against-trend trades keeps 36 - 60% of the profit, Sharpe 8.4 - 11.6 against 13.7 (13.9); stake 0.5 / 1.5 Sharpe 11.2 - 13.5. None passes.
- Against what was written first: worse for the idea than expected. Reading: in this backtest, the trend at 60 minutes, 4 hours or the 15-minute
  candles does not separate winners from losers; the against-trend trades are about two thirds of all trades and earn about the same. The live
  losses against the trend are the losing side of trades that win about 6 in 10. T4 (against both) is the only one a little weaker (14.6% vs
  17-18%); it goes into the 14 Dec read as a description, not a rule.
