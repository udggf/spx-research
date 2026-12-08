# PREREG: does the Chainlink - Binance gap just before the open mark losing trades? (8 Dec 2026, ~13:50 AEST, Claude) - written before any Chainlink price is joined to a trade

**Owner, 8 Dec:** "Active look ways to identify loses if possible". Follows the Coinbase test (faint lean, AUC 0.533).

## Why
- The markets settle on Chainlink's price. The VPS recorded Polymarket's real-time feed of Chainlink prices every second (`data/rtds/`, rows
  `px` = price, `twap60` = the 60-second average) for BTC / ETH / SOL / XRP, 16 Nov - 30 Nov 13:48 UTC. Every model input is Binance.

## Data
- Trades: the 574 live-rule trades, restricted to windows with Chainlink seconds around the decision (16 - 30 Nov). Scored at the published fee.
- Gap at the decision = (Chainlink px at 5 s before the open - Binance price at that second) / Binance, bp; minus the coin's median gap over the
  previous 24 hours (from Chainlink seconds sampled at every 15-minute decision time); signed by side (+ = Chainlink leans our way).

## Rules (fixed now; as the Coinbase test)
- K1: sign learned from earlier days only (first three days kept whole); skip the worst quarter. K2: the worse half. K3: skip when the signed gap is
  more than 2 bp against us (fixed sign).

## Reading and bar (as today's loss cuts)
- AUC of the signed gap for loss (both signs); the loss-cut bar on the trades in range (Sharpe +1.0, total >= 90%, drop no larger, better in two
  of the weeks in range, 95% of random skips). A pass goes to the forward rows only if a live Chainlink feed can be recorded (owner's call).

## Expected, written first
- Chainlink is built partly from Binance-led venues; the gap is small; but it is the settlement source itself. AUC 0.50 - 0.56. Chance a rule
  qualifies ~20%.
