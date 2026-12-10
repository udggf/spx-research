# PREREG: skip trades that go against the market's current momentum / reversal regime (8 Dec 2026, ~11:30 AEST, Claude) - written before any rule is scored

**Owner, 8 Dec:** pasted a deep-research answer (bad stretches come from states the market is in, best read from market data, not from our own
results; short-horizon crypto switches between momentum and reversal). Owner earlier: "Sure keep trying" (ways to cut losses).

## What is known before the test
- 574 trades: HOLD +76.2, Sharpe 12.0, worst day -13.4, drop 18.5. Pausing on our own losses failed (D1 - D4), as the research predicts (too slow).
- The worst days (19 - 20 Nov) were NOT mainly quiet days (41% / 21% of trades in the quiet third): quietness does not explain them.
- Whether our trades go with or against the coin's previous 15 minutes, and how the market's recent continuation rate relates to our results,
  has NOT been looked at.

## Data
- Market state from `panel_dev_v1.parquet` (BTC and ETH, every 15-minute window): `up` (window direction) and `r15m` (the 15 minutes before it).
  A window "continued" if its direction matched the sign of its previous 15 minutes. Only windows CLOSED before the trade's open are used.
- A trade goes "with" the move if the side bought matches the sign of the coin's own r15m at entry (as recorded with the trade), "against" otherwise.

## Rules, fixed now
- regime = share of the last N closed BTC + ETH windows that continued.
- M1: N = 24 windows each coin (6 hours). Skip a "with" trade when regime < 0.45; skip an "against" trade when regime > 0.55.
- M2: N = 24, threshold 0.50 both ways (skip whichever kind the regime disfavours).
- M3: N = 48 windows each coin (12 hours), 0.45 / 0.55.

## Reading (same bar as today's loss-cut tests)
- Total, Sharpe, worst day, drop, weeks; losses and wins removed. WORTH THE FORWARD READ only if all hold: Sharpe at least 1.0 above HOLD's; total
  at least 90% of HOLD's; worst drop no larger than HOLD's; better than HOLD in at least two of the three weeks; Sharpe beats at least 95% of 2,000
  random skips of the same size (seed 0). Best by Sharpe named; forward read 14 Dec; nothing in the pilot changes without the owner.
- Also shown: share of trades "with"; win rate of with / against trades when regime is above / below 0.5.

## Expected, written first
- The models already use r15m and longer moves, so part of this is inside them. Chance a rule qualifies ~15%.

## RESULT (8 Dec 2026, ~11:45 AEST): NONE OF THE THREE QUALIFIES
`crypto_loss_cut_regime_v1.py` (train2). 20% of our trades go with the coin's last 15 minutes, 80% against it (the models mostly buy reversals).
Regime (6 h) median 0.48, 10 - 90% 0.33 - 0.60.
- M1 (6 h, 0.45 / 0.55): +60.8 (80%), Sharpe 11.4, worst day -11.7, drop 13.7; removed 67 losses, 91 wins; 1/3 weeks; 62% of random.
- M2 (6 h, 0.50): +45.7 (60%), 10.8, worst day -5.7, drop 8.4; removed 102 losses, 148 wins; 0/3.
- M3 (12 h, 0.45 / 0.55): +71.6 (94%), 12.3, worst day -9.3, drop 13.7; removed 53 losses, 64 wins; 1/3; 75%.
- By kind and regime (descriptive): with the move, regime >= 0.5: 49 trades, won 63%, +23.1%; with, < 0.5: 65, 54%, +4.8%; against, >= 0.5: 221, 61%,
  +14.5%; against, < 0.5: 239, 59%, +12.4%. The regime matters little for the reversal trades that make up 80% of the book.
- Against what was written first: as expected (no rule). Reading: the research's momentum / reversal switching is not where our losses come from;
  our reversal trades earn in both regimes. 24 loss-cut rules scored on this sample today; the forward read on 14 Dec carries V2 (skip the quiet
  third), P1 (skip :00), K+ (stake up when 3+ coins clear) and A4 (stake by which model cleared).
