# PREREG: the Chainlink gap as an extra input beside the two models, walk-forward (8 Dec 2026, ~15:40 AEST, Claude) - written before any fit is run

**Owner, 8 Dec:** "Test approved" (Chainlink as an extra input, rather than in place of Binance; to be tested now with the data there is).

## Known before the test
- Chainlink - Binance gap at the decision, signed by side: 16 - 30 Nov (seen) against 51% won / our way 73%; 1 - 4 Dec (unseen) 40% / 71%.
- Feeding Chainlink in place of Binance made the frozen models worse (AUC 0.581 vs 0.588).

## Data
- Every 15-minute window, four coins, 16 Nov - 4 Dec, with a Chainlink second at 5 s before the open (VPS rtds to 30 Nov 13:48 UTC; AG-1 ticks from
  1 Dec 12:05 UTC); recorded asks and actual results; the two models' walk-forward chances as in `crypto_cap_real_fee_v1.py` (p1 S1-base, p2 M2).
- gap_up = Chainlink - Binance at t0 - 5, bp, minus the coin's median over the previous 24 hours of decision times (at least 40), + = Chainlink higher.

## Model (fixed now; small on purpose)
- Logistic regression of the result (Up = 1) on: logit(p1), logit(p2), gap_up, gap_up x coin flag (BTC / ETH = 0, SOL / XRP = 1). C = 1.0.
- Walk-forward by UTC day: for each day from the 6th day with data on, fit on all EARLIER days, predict that day. No day is predicted by a fit
  that saw it.

## Reading
- On the predicted days only: log loss and AUC of the new chance against p1 and p2 alone.
- The live rule on the predicted days: (A) as now, on p1 / p2; (B) a third model: the new chance clears when it gives our side >= ask + 1.75c + 3c,
  added to the two (order when any clears, none opposite); (C) the new chance alone as the order rule. Published fee scored. Trades, won, mean,
  total, Sharpe, worst day, drop.
- WORTH THE FORWARD READ only if: the new chance's log loss is below both p1's and p2's on the predicted days, AND (B) or (C) has a Sharpe at least
  1.0 above (A) with total at least 90% of (A). Then it goes to the 14 Dec forward read (Chainlink from the AG-1 ticks) unchanged; the pilot changes
  only after that, with a live Chainlink feed on the VPS and the owner.

## Expected, written first
- About 2 weeks of predicted days; the gap carries a few points of AUC. Log loss a little better; trading result uncertain. Chance worth the read ~30%.
