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

## RESULT (8 Dec 2026, ~14:05 AEST): NO SKIP RULE QUALIFIES - but the settlement source leans clearly, in order
`crypto_loss_id_chainlink_gap_v1.py` (train2). 248 trades had a Chainlink second at the decision (16 - 30 Nov). Raw gap median -12.5 bp (the
USD / USDT basis); signed, demeaned gap 10 - 90% -2.53 / +3.04 bp.
- AUC for loss 0.561 (Chainlink leaning against our side = more losses). In order:
  Chainlink against us by > 2 bp: 39 trades, won 51%, +1.6% a trade; within 2 bp: 168, won 65%, +27.0%; our way by > 2 bp: 41, won 73%, +40.7%.
- K1 (worst quarter, sign from earlier days): +54.9 (88%), 0/3 weeks; K2: +49.8 (80%); K3 (skip > 2 bp against): +62.0 (99%), removed 19 losses and
  20 wins, 1/3 weeks, 8% of random. Flat on these 248: +62.6. None qualifies: the "against" group breaks even (it does not lose), so skipping it
  removes as many wins as losses.
- Against what was written first: AUC 0.561, at the top of what was written. Reading: the gap between the settlement price and Binance at the
  decision says something real about the result - the strongest single sign today - but it works as a lean towards the winners, not as a way to
  drop losers. Its use would be to stake MORE when Chainlink leans our way, or to find trades the models miss. Both need (a) a new prereg and
  (b) a live Chainlink feed: the recorder that wrote data/rtds stopped on 30 Nov.
