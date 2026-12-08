# PREREG: do losing trades come when the two models lean opposite ways? (8 Dec 2026, ~13:15 AEST, Claude) - written before the split is scored

**Owner, 8 Dec:** "Active look ways to identify loses if possible".

## Known before the test
- 574 live-rule trades at the published fee: +91.6, Sharpe 13.7, worst day -12.9, drop 17.7. By who cleared (fee 0.07): both 201 (+15.4%), S1 only 298
  (+8.7%), M2 only 75 (+25.8%). Whether the NON-clearing model pointed the same way or the other way has NOT been looked at.

## Rules (fixed now)
- D1: skip a trade when the model that did not clear leans to the other side (its chance on our side under 0.5).
- D2: skip when the model that did not clear gives our side under 0.48 (a firm opposite lean).
- D3: stake 1.5 when both models lean our way (whether or not both clear), 0.5 when they lean opposite ways; average stake 1.

## Reading and bar (as today's loss cuts; D3 as a stake rule)
- Shown first: trades and results by "both lean our way" / "split". D1 / D2 by the loss-cut bar (Sharpe +1.0, total >= 90%, drop no larger, two of three
  weeks, 95% of random skips). D3: Sharpe +1.0 at equal average stake, total >= 90%, two of three weeks. A pass goes to the forward read.

## Expected, written first
- The two models share most inputs, so splits are few (under 20% of trades) and not much worse. Chance one qualifies ~15%.

## RESULT (8 Dec 2026, ~13:20 AEST): NONE QUALIFIES - a split between the models does not mark losers
`crypto_loss_id_model_split_v1.py` (train2). Both lean our way: 511 trades, won 59.9%, +15.1%; split: 63, won 55.6%, +22.6% (split trades earned MORE).
- D1 (skip splits): +77.3 (84%), Sharpe 13.4, 0/3 weeks. D2 (skip firm opposite leans): +90.3 (99%), 13.2, 2/3 weeks, 31% of random. D3 (stake
  1.5 / 0.5): +88.6, 13.6. Flat +91.6, 13.7.
- Against what was written first: as expected. **Next:** a source the models have never seen - the gap between Coinbase and Binance just
  before the open. The markets settle on Chainlink's multi-exchange price while every input here is Binance; a gap could show where the settlement
  price will lean.
