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

## RESULT (8 Dec 2026, ~13:45 AEST): NONE QUALIFIES - a weak lean only
`crypto_coinbase_fetch_v1.py` + `crypto_loss_id_coinbase_gap_v1.py` (train2). FIRST RUN HAD A DATA ERROR: the fetch started at 20 Nov, not 15 Nov
(wrong timestamp), so only 386 trades had a gap; that run showed AUC 0.573 (Coinbase below Binance on our side = more losses) and no rule
qualified (G3 +94.8, Sharpe 13.9). Refetched from 15 Nov and rerun unchanged; the full run is the result:
- 574 of 574 trades with a gap; signed gap median -0.06 bp, 10 - 90% -3.28 / +2.87 bp. AUC for loss: 0.533 with the sign "Coinbase leaning
  against our side" (0.467 the other way). The lean seen on the partial run is weaker once 16 - 19 Nov is in.
- G1 (worst quarter, sign learned from earlier days): +72.3 (79%), Sharpe 13.1, worst day -7.9, drop 13.3; 0/3 weeks. G2 (worse half): +49.9, 8.5.
  G3 (skip when Coinbase is more than 2 bp against us): +86.0 (94%), 13.2, removed 51 losses and 58 wins; 2/3 weeks; 58% of random.
- Against what was written first: as expected (AUC in 0.50 - 0.54). Reading: the multi-exchange gap carries a faint signal about losers, the first
  source today with any lean, but not enough to cut trades on. Written now for the 14 Dec forward read (Coinbase 1-minute candles are public, so
  no recorder is needed): G3 unchanged, and the AUC of the signed gap on the new-rule forward rows.
