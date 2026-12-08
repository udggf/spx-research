# PREREG: does the Coinbase - Binance price gap before the open mark losing trades? (8 Dec 2026, ~13:25 AEST, Claude) - written before any Coinbase price is fetched

**Owner, 8 Dec:** "Active look ways to identify loses if possible".

## Why
- Every model input is Binance. The markets settle on Chainlink's price, built from several data providers / exchanges (docs.chain.link, read 8 Dec).
  When US-dollar venues sit above or below Binance (USDT), the settlement price can lean away from what Binance shows. This source is new.

## Data
- Coinbase public 1-minute candles (BTC-USD, ETH-USD, SOL-USD, XRP-USD), 15 Nov - 5 Dec 2026, fetched once. Binance 1-second files (train2).
- Gap at entry = (Coinbase close of the minute ending 61 s before the open - Binance price at that same second) / Binance, in bp; minus the coin's
  median gap over the previous 24 hours (removes the slow USDT / USD basis). Signed by the trade's side (+ = Coinbase leans our way).
  Nothing after 61 s before the open is used (the decision is at 5 s before).

## Rules (fixed now)
- G1: the sign that marks losses is learned from EARLIER days only (the sign of the correlation between signed gap and loss on earlier days; first
  three days kept whole); skip the quarter of trades with the worst signed gap by that sign (cut from earlier days).
- G2: the same, skipping the worse half.
- G3: skip trades whose signed gap is beyond 2 bp against us (fixed sign: Coinbase below Binance for an Up trade, above for a Down trade).

## Reading and bar (as today's loss cuts)
- AUC of signed gap for loss (both signs shown); rules scored by the loss-cut bar (Sharpe +1.0, total >= 90%, drop no larger, two of three weeks,
  95% of random skips). A pass is read on the forward rows (the pilot's new-rule decisions) before anything changes.

## Expected, written first
- Gaps are a few bp and mostly the slow basis; after removing it, small and noisy. AUC 0.50 - 0.54. Chance a rule qualifies ~15%.
