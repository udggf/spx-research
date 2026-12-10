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

## INDEPENDENT REVIEW (8 Dec 2026, ~19:10 AEST; a separate reviewer told to find faults; its scripts train2:/tmp/aud_*.py) - M3 is NOT ready as a real-money vote
Confirmed by the reviewer: no input uses a price at or after t0 - 5 s (all inputs rebuilt from raw seconds, 192 windows, difference 2e-13); the
label (0 mismatches; equals the real settlement in 99.3% / 99.8% of the 7 - 8 Dec / 4 - 6 Dec windows); the fit reproduces exactly; the backtest
(566 / 1,247 trades, same rule, no duplicates, fee arithmetic); the live 7 - 8 Dec figures (31 / 71 / 51; rule A matches the pilot's orders 423 / 423);
the v1.14 pilot code (20,000 random cases per mode; unset, M3 changes 0 orders; after restarts or lost seconds M3 goes silent, never wrong).
WRONG in what Claude filed:
1. **The "check months Jan - Oct 2026" are 1 Jan - 26 Feb 2026 only** (53 days, 10,144 windows): no 1-second files exist for Mar - Oct, and the
   builder skips missing months silently. AUC 0.560 stands for those 53 days (day-block bootstrap 0.547 - 0.575), with a 9-month gap to the trading
   period. The same holds for the other "Jan - Oct 2026" checks filed today (the 5-minute / 1-hour models, the 1m / 5m card).
2. **The 4 - 6 Dec result is not at a buyable price**: the last taker BUY print is below the recorded ask in 54% of comparable cases, the real ask on
   chosen trades was 2 - 3c above it, and 43% of the prints fall after the decision. Its 88 / 115-trade figures are not executable results.
3. **The evidence that M3's added trades earn is weak**: 16 Nov - 4 Dec, 685 added trades +3.9% a trade (t 0.8; +1.4% at fee 0.07), B beat A on 8 of 19
   days; 7 - 8 Dec, 40 added trades on 26 windows +21.5% (t 1.08; chance the total is <= 0: 0.13). M3 failed its own written bar (Sharpe 12.4 < 14.2).
4. M3 leans Up (said Up 58.6% on 16 Nov - 4 Dec against 48.3% settled) and is over-confident at 0.58 - 0.62 (said 0.594, right 0.549).
5. Code: the pilot would stop at start if the M3 file were missing even with M3 off; M3 adds about 90 ms before the order; the prereg was committed
   2 minutes before its result (written-first cannot be shown from the commits).
**Decision recorded:** Claude's recommendation to switch M3 on as a vote is WITHDRAWN. M3 runs recorded-only (v1.14, once hardened); the 14 Dec read
judges M3's ADDED trades, by window, at the recorded asks, using the recorded chances. The owner decides after that.

## THE UNSEEN-MONTHS CHECK DONE PROPERLY (8 Dec 2026, ~19:40 AEST): M3 PASSES on Mar - Oct 2026
`crypto_m3_unseen_mar_oct_v1.py` (train2; 1-second files for 23 Feb - 12 Nov 2026 fetched after the review; model frozen, nothing refitted).
- 47,040 BTC + ETH windows on 245 days: log loss 0.69008 vs base 0.69314; AUC 0.547; side chance >= 0.55 on 32.1% of windows, right 56.1%;
  >= 0.58: 5,222 windows, right 58.5%. Every month above 0.53 AUC: Mar 0.559, Apr 0.550, May 0.540, Jun 0.548, Jul 0.543, Aug 0.561, Sep 0.545, Oct 0.531.
- The Up lean is confirmed: says Up in 54.8% of windows, Up settled in 49.8%.
- Reading: M3's direction reading is real and steady over eight unseen months (a little weaker than the Jan - Feb figure, 0.547 vs 0.560, and
  weakest in the latest month). This settles point 1 of the review. It does NOT settle point 3 (do its added trades earn at real asks): that is the
  14 Dec read on the recorded decisions. M3 stays recorded-only.

## FORWARD PEEK (10 Dec 2026, ~19:40 AEST, owner "M3 performance also") - DECIDES NOTHING; M3 stays recorded only
`crypto_m3_peek_v1.py` (VPS, read-only): every recorded 15m window, same cap rule as the live models, paper at the recorded best ask, fee 0.07 p (1 - p).
- M3 v1 (p4; 756 windows recorded): 111 would-be trades, won 45.9%, -9.1% a trade, -$30.25 at $3, t -0.93. Alone (S1 and M2 not clearing): 97, 45.4%, -10.1%.
  With S1-base same side: 11, 54.5%, +5.1%.
- M3 v2 (p5; 508 windows): 31 would-be trades, won 35.5%, -29.6% a trade, -$27.50 at $3, t -1.62.
- Neither has shown an edge forward; keeping both out of the vote saved about $30 each.
