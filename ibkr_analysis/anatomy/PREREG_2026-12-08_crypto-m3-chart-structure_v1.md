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

## RESULT (8 Dec 2026, ~18:40 AEST): M3 reads direction on its own, but by the written bar it does NOT assist the live rule
`crypto_m3_structure_v1.py` (train2; output `research/m3_structure_v1.out`; model `m3_structure_v1.json`, frozen now). First run stopped at step 2 (a
name clash: the backtest loader redefined a path variable); fixed and rerun; step 1 printed the same both times.
1. Check months (never fitted): log loss 0.68772 vs base 0.69320; AUC 0.560; side chance >= 0.55 on 31.0% of windows, right 57.6%. Strongest inputs:
   15-minute higher highs, 1-minute candle body, 5-minute position in range, 15-minute position, 1-minute move, 5-minute lower lows. MET.
2. Backtest windows (16 Nov - 4 Dec, old-rule settlements, published fee):
   - A now: 566 trades, won 59.5%, +16.4%, total +93.0, Sharpe 14.2, worst day -12.9, drop 17.7.
   - B with M3 as a third vote: 1,247 trades, won 54.0%, +9.5%, total +118.4 (127% of A), Sharpe 12.4, worst day -11.1, drop 26.9.
   - C M3 alone: 831 trades, won 50.8%, +5.9%, total +49.0, Sharpe 6.2.
   - F A minus M3's strong objections: 524 trades, +15.0%, +78.6, Sharpe 13.2, drop 15.8.
3. B (Sharpe below A) and F (Sharpe below A) do not meet the bar: M3 DOES NOT ASSIST by the written rule. B adds 27% more profit at a lower Sharpe
   and a larger drop; by the owner's rule (highest Sharpe) the live rule stays.
- Against what was written first: M3's own reading is stronger than expected (AUC 0.560 at the top of the range); as a third vote it adds profit,
  not Sharpe. These markets settled on the OLD rule while M3 learned the new one. Written now for the 14 Dec forward read (new-rule rows, model
  frozen): A, B and C side by side by Sharpe and total; B is put to the owner only if its Sharpe is not below A's there.

## INTERIM LOOK ON THE LIVE PILOT'S DECISIONS (8 Dec 2026, ~20:45 AEST; owner "check how well it would be"); the 14 Dec read still decides
`crypto_m3_live_interim_v1.py` (train2; Binance 1-second bars 7 - 8 Dec from the public API in `live1s/`, apart from the daily files). 423 live-rule
coin-windows with a result, 7 Dec 05:30 - 8 Dec 07:45 UTC, recorded asks, published fee:
- A live rule: 31 trades, won 54.8%, +10.7% a trade, total +3.31, t 0.51.
- B + M3 third vote: 71 trades, won 56.3%, +16.8% a trade, total +11.90, t 1.16.
- C M3 alone: 51 trades, won 58.8%, +24.4% a trade, total +12.43, t 1.38.
- D1 blended: 15 trades, won 66.7%, +39.9% a trade, total +5.98, t 1.39.
- Reading: on the second new-rule sample (live asks) M3 again adds trades of at least the same quality, as on 4 - 6 Dec (BTC / ETH prints). The 19-day
  old-rule-priced backtest is the one that disagrees. Small: about 1.4 days. Interim only; the rule and the model are unchanged.
