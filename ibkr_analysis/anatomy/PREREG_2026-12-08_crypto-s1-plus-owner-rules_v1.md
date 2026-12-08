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

## RESULT (8 Dec 2026, 20:52 AEST by the VPS clock): NOT A BETTER S1 - NEW0 and structure nudge accuracy up within noise and make the trades WORSE at the real asks
`crypto_s1_plus_owner_rules_v1.py` (train2; output `research/s1plus_test_v1.out`). S reproduces the filed S1-base exactly (largest difference 0.0).
NEW0 present on 99.9% of development rows and 100% of 2023 - 2024; leak check before the run: deleting every second from t0 - 5 s changes nothing.
1. Mar - Oct 2026 (47,040 windows): S AUC 0.5575 | S+N (NEW0) 0.5589, +0.0014 [-0.0009, +0.0037] | S+T (structure) 0.5590, +0.0015 [-0.0011, +0.0041] |
   S+N+T 0.5596, +0.0021 [-0.0005, +0.0049]. Every interval includes 0.
2. Alone at the recorded asks (7 Dec test): S 500 trades, won 58.6%, +11.2%, t 2.66 (SOL + XRP 259, 58.7%, +11.8%) | S+N 541, won 55.3%, +5.1%, t 1.25
   (SOL + XRP 58.6%, +11.6%) | S+T 545, 53.9%, +2.9% (SOL + XRP 54.4%, +3.7%) | S+N+T 592, 52.7%, +0.7% (SOL + XRP 53.7%, +3.0%).
- By the rule: none is a better S1. Against what was written first: as expected.
- Reading: the extra inputs lift the direction score a hair (not distinguishable from 0) and at the same time make the model disagree with the market
  in more places where the market is right: more trades, fewer wins. NEW0 alone does the least harm (SOL + XRP unchanged) and the least good. The
  owner's NEW0 and the 1 / 5 / 15 / 60-minute structure are now tested on the exact live recipe with 2023 - 2024 in the fit: S1-base stays as it is.
  **Next:** the 15 Dec reads (new coins, the 5-minute model); and the settlement-side idea (how the start average forms in the last 60 s), rules first.
