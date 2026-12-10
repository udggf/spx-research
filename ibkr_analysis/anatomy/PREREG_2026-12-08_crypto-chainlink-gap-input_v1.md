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

## RESULT (8 Dec 2026, ~15:55 AEST): NOT WORTH THE FORWARD READ - as an input on every window the gap adds almost nothing
`crypto_chainlink_gap_input_v1.py` (train2). 4,917 coin-windows with a gap; 3,189 predicted walk-forward on 10 days.
- Last fit's weights: logit p1 +0.36, logit p2 +0.61, gap +0.022 a bp (BTC / ETH), gap x SOL / XRP -0.020 (so about 0 on SOL / XRP). A 3 bp gap
  moves the chance about 1.6 points on BTC / ETH.
- Log loss: p1 0.68951, p2 0.68903, new chance 0.68989 (worse than both); AUC 0.554 / 0.552 / 0.552.
- Live rule on the predicted days: A (now) 246 trades, won 61.4%, +19.8%, total +48.6, Sharpe 25.8; B (add the new chance) 429, 57.6%, +9.0%, +38.7, 20.2;
  C (new chance alone) 359, 56.8%, +5.9%, +21.1, 10.6.
- Against what was written first: worse than expected (no log-loss gain). Reading: over ALL windows the gap is a small nudge (BTC / ETH only); the
  large splits seen earlier were on the trades the rule already picks, where the gap sorts among close calls. So the gap belongs as a rule on the
  chosen trades (S / K3 in the 14 Dec read), not as a model input. Nothing changes; the 14 Dec read decides S / K3.
