# PREREG 7 Dec 2026: build a model for the NEW 15-minute crypto rule, with a reserved backtest year (owner: "Keep improving the model ... must back to
# previous model high. Remember to leave a period for backtest always")

Written and committed before any model is trained. Research only: Binance public prices; nothing on the VPS changed; no orders.

## Reserved for backtest (never used to fit, choose inputs, or tune)
- ALL of 2024 (1 Jan - 31 Dec 2024, BTC and ETH). Never touched by any earlier test or by the old model (trained from 1 Jan 2025).
- Forward: every window from 7 Dec 2026 00:00 UTC on (real new-rule markets, real prints), scored later.
- A frozen candidate (model file, inputs, trade rule, all committed) is read on 2024 once. At most 3 candidates are read on 2024 today; every read is
  reported, failed ones included.

## Development data (fit and tune here only)
- BTC and ETH windows 1 Jan 2025 - 6 Dec 2026. Binance 1-second high/low (mid) and volume, 1-minute candles (close, volume, taker volume).
- Target: the rebuilt NEW rule (60 s mean of log mid over [t0+840, t0+900) >= over [t0-60, t0)), which matched 431 of 432 real settlements.
- Walk-forward by month: train on all development months before month m, predict m; the first predicted month is Apr 2025 (Jan - Mar 2025 train only).

## Inputs v1 (all known at t0-5 s: 1-second bars up to t0-6, 1-minute candles closed by t0-60)
- 1 s: H30, H60, H90 (newest bar minus the mean of the last k s), late share (last 10 s of H60), last-5 s move, 60 s range.
- 1 min: returns over 1, 3, 5, 15, 60, 240 min; RSI14; 60-min realized vol; volume last 15 min / prior 60; taker share last 5 and 15 min.
- Cross: the other coin's H60 and 5-min return. Time: hour, weekday. Coin.
- Model: XGBoost P(Up) (the house's member settings: eta 0.05, depth 4, min_child_weight 500, subsample / colsample 0.7, 300 rounds).

## Trade rule and price
- Side = the more likely side. Price = the average highest BUY print near the open [t0-10, t0+10) on the real new-rule markets (4 - 6 Dec 2026), in bins of
  the side's alignment with H60 (H60 x side sign: <= -8, -8 to -3, -3 to 3, 3 to 5, 5 to 8, 8 to 12, 12 to 20, >= 20 bp); a bin with fewer than 15
  priced windows is not traded. Fee 0.07 p (1 - p). Buy only if P(side) >= break-even + margin; the margin (0, 0.01, 0.02, 0.03, 0.05) and up to three
  input / setting variants are chosen on development walk-forward only, each run logged below.

## The bar ("previous model high")
- The old pilot's setup under the OLD rule on real settlements (24 Nov - 4 Dec 2026): 61.4% of 497 at about 0.55 = about +8% a trade.
- A candidate reaches the bar if, on 2024: mean result >= +8% a trade at the table prices, at least 3 trades a day on average, t >= 2, positive for BTC and
  ETH, and in both halves of 2024. It also must beat "H60 >= 3 bp alone" on the same 2024 windows.
- Reaching the bar on 2024 leads to the forward check (from 7 Dec, real prints) and then paper; money only on the owner's word.

## Expected, written first
- The new rule removed ~4 points from the head start; a model with more inputs may win back 1-3. Reaching +8% on 2024 is possible but unlikely today.

## Development log
(each walk-forward run: date, variant, margin, trades a day, win rate, mean per $1; filled in as it runs)
