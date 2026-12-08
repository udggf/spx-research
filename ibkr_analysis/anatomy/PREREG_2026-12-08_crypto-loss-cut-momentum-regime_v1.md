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
