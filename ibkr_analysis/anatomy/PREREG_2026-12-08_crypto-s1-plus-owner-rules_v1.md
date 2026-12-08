# PREREG: S1-base on its exact live recipe (2023 - 2024 added) with the owner's NEW0 and the candle structure as extra inputs (8 Dec 2026, 20:37 AEST by the VPS clock, Claude) - written before any NEW0 input is computed on crypto

**Owner, 8 Dec:** "should we improve s1 with a new version ... by introducing inputs like minute structures, 5m structures and 15m?" - "2023 2024
added, did you try my rules? new0?"

## What has and has not been tried (stated first)
- Candle-shape inputs in S1 (7 Dec, live recipe): better on BTC / ETH, worse on SOL / XRP; failed. Structure inputs with S1's inputs (M3 v3, today):
  no gain, but on a simplified fit (2025 only, other tree settings). **NEW0 has never been computed on crypto.** The owner's other signs (rejection
  tails, stall, volume at the low) are in M3 v2's inputs, tested only in that simplified fit.

## NEW0 (the owner's indicator, as coded for SPY in `ag_a10_market_prep_train2_v1.py` calc_new0, unchanged)
- Three stochastics of the close in the high - low range over 8 / 21 / 55 candles (the 8 smoothed twice at 1/3, the 21 and 55 once at 1/5).
  Pit = all three low (r8 < 20, r21 < 20, r55 < 25); peak = all three high (> 80, > 80, > 75).
- Inputs, on 5-minute, 15-minute and 60-minute candles ending 5 s before the open: r8, r21, r55, pit, peak, pit just ended, peak just ended, and the
  change in r21 from the candle before (24 inputs).

## Models: the live S1-base recipe exactly (`crypto_newrule_wf2_v1.py` s1base: 2023 - 2024 + development months before the test month, age weights with a
12-month half-life, depth 4, min_child_weight 500, 300 rounds, monthly walk-forward), with inputs:
- S (the 22 live inputs; must reproduce the filed walk-forward) | S+N (+ NEW0) | S+T (+ the 74 structure inputs of M3 v2) | S+N+T (both).

## Reading and bars
1. Unseen months Mar - Oct 2026 (BTC + ETH): AUC, log loss; each variant's AUC difference from S with a day-block bootstrap 95% interval.
2. Alone at the recorded asks, 16 Nov - 4 Dec, four coins, actual settlement, the 7 Dec test.
- A variant is A BETTER S1 only if its AUC interval against S is above 0 AND at the asks it wins at least as often as S and earns at least as much a
  trade, on all four coins together AND on SOL + XRP alone (the replication that the candle variant failed on 7 Dec).
- A better S1 then needs: an independent review, a forward snapshot, a dry run, the forward read, the owner. None better: recorded as such, and the
  refit schedule (fit-age test) stays the lever for S1.

## Expected, written first
- NEW0 is a stretched / turning measure, close to RSI and position-in-range, which S1 has or structure had: gain within noise. Chance any variant
  is a better S1 ~12%.
