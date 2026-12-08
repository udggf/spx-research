# PREREG: M3 - a third model from chart structure (trend and momentum on 1m / 5m / 15m candles) (8 Dec 2026, ~18:10 AEST, Claude) - written before any data is read

**Owner, 8 Dec:** "Draft the chart structure ... see if it as a third model assists us in any way based on the momentum and trend" (higher highs /
lower lows on the 1-, 5- and 15-minute candles).

## Known before the test
- The live models (S1-base, M2) use moves over fixed spans, price against its 30 / 60 / 90 s averages, RSI, volatility, volume and taker share;
  no candle structure (swing highs / lows, consecutive lower lows, a higher low after a fall). Trades bought while the last minute still fell did
  best (+24.9% vs +4.6%).

## Inputs (fixed now; candles built from Binance 1-second prices, aligned to END at the decision, 5 s before the open)
For each of 1-minute, 5-minute and 15-minute candles:
- ll / lh: how many of the last 3 candles made a lower low / lower high than the one before (0 - 3); hh / hl: the same for higher highs / higher lows.
- turn_up: the last candle's low is above the one before AND that one's low was below its predecessor (a higher low after a low); turn_dn mirror.
- trend: slope of the last 8 closes, divided by the 60-minute volatility; pos: where the last close sits in the last 8 candles' range (0 - 1).
- ret: the last candle's move (bp, over the 60-minute volatility); body: the last candle's body over its range (signed, -1 - 1).
(33 inputs.) Nothing else - no head start, no RSI, no volume: M3 is structure and momentum only, so it can add something the two models lack.

## Model (fixed now)
- XGBoost depth 3, 300 trees, learning rate 0.05, subsample 0.8; label = the new rule by our proxy (average of the window's last 60 s >= average of
  the 60 s BEFORE the open); fitted on BTC + ETH, all 2025; checked (never fitted) on BTC + ETH Jan - Oct 2026.

## Reading
1. Check months: log loss against the base rate, AUC, hit rate where M3's side chance >= 0.55.
2. On the backtest windows (16 Nov - 4 Dec, four coins, recorded asks, actual results, published fee), with the live rule's form for every model
   (cap = floor((side chance - 1.75c - 3c) x 100) / 100, at most 0.60; clears when the ask <= cap; order when any clears and none oppose):
   A = S1-base + M2 (now); B = S1-base + M2 + M3; C = M3 alone; F = A, skipping trades where M3 leans the other way by 3 points or more.
3. M3 ASSISTS only if (1) its check-month log loss is below the base rate's and AUC >= 0.53, AND one of: B's Sharpe at least 1.0 above A's with total at
   least 90% of A's; or F passes the loss-cut bar (Sharpe +1.0, total >= 90%, drop no larger, two of three weeks). Then it goes to the 14 Dec
   forward read unchanged; nothing changes in the pilot without the owner.

## Expected, written first
- Structure says something about the next 15 minutes (AUC 0.52 - 0.56 on the check months), much of it the same as the moves the two models
  already see. As a third vote it adds trades of its own quality; as a filter it removes winners too. Chance M3 assists ~20%.
