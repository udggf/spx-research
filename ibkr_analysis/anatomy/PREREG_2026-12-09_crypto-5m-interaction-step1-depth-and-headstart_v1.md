# PREREG: interaction test, cheap first step - does M3-5m need interactions, and is it just a head-start reader? (9 Dec 2026, ~08:56 AEST, Claude)

**Owner, 9 Dec:** "Yes, run it" (the reviewer's cheap first step of the three-arm interaction test, SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md
applied to the 5-minute market). Written before any number. 2025 only (the fit block); Mar - Oct 2026 and all forward data are not touched.

## Data
- BTC + ETH, every 5-minute window of 2025, M3-5m's inputs (M3F, built by crypto_5m_m3inputs_v1.py, cached) and the native head start hs_z
  (crypto_5m_native_v1.py cache). Label y5 (Binance stand-in of the TWAP rule).

## A. Depth (does M3-5m need interactions?)
- Four folds = the four quarters of 2025; each fold's test quarter is predicted by a model fitted on the other three, with one day removed on each side
  of the test quarter. Mirror training as in M3. XGBoost, learning rate 0.05, subsample 0.8, depth 1 / 2 / 3; tree count by early stopping (100) on the
  last 15% of the training days, up to 3,000.
- Out-of-fold log loss for each depth.
- **Interactions matter** only if depth 2 or 3 beats depth 1 by at least 0.0005 in pooled out-of-fold log loss AND in at least 3 of 4 quarters.
  Otherwise M3-5m is additive (each input on its own is enough).

## B. Head start (is M3-5m just reading the head start?)
- On the depth-3 out-of-fold predictions: the correlation of M3-5m's log-odds with hs_z, and its AUC inside each tenth of hs_z (mean of ten).
- **Head-start reader** if the mean AUC inside the tenths is at most 0.52. If above, M3-5m sees something besides the head start.

## What follows (fixed now)
- Additive AND head-start reader: the full three-arm test starts from the native inputs (head start as the additive control's lead term).
- Interactions matter OR not a head-start reader: the full three-arm test is built with M3's candle inputs as the C block.
- Either way the full test gets its own prereg and the owner's go before it runs.

## Expected, written first
- Depth 3 beats depth 1 by 0.0002 - 0.0008 (chance "interactions matter" ~40%). Correlation with hs_z 0.6 - 0.8; mean AUC inside tenths 0.52 - 0.55
  (chance "head-start reader" ~40%).

## RESULT (9 Dec 2026, 08:57 AEST): interactions just under the line (additive by the rule); M3-5m is mostly, not only, a head-start reader
`crypto_5m_interaction_step1_v1.py` (train2; early5m/interaction_step1_v1.out). 2025 only, quarter folds.
- A. Pooled out-of-fold log loss: depth 1 0.68176 (AUC 0.5851) | depth 2 0.68132 (0.5863) | depth 3 0.68127 (0.5865). Depth 3 vs 1: gain +0.00050
  (printed rounded; below 0.0005 at full precision, the script's flag says no), better in 4 of 4 quarters; depth 2 vs 1: +0.00044, 4 of 4.
  **INTERACTIONS MATTER: no by the rule - right at the line.** Combining inputs helps a little and every quarter, but the gain is small; each input on
  its own carries nearly all of it.
- B. M3-5m's log-odds correlate 0.841 with the head start; the head start ALONE has AUC 0.5881, more than M3-5m's whole 0.5865 out of fold.
  Inside head-start tenths M3-5m keeps AUC 0.512 - 0.549 (mean 0.5242; highest in the two outer tenths). **Head-start reader: no by the rule
  (0.5242 > 0.52)** - but most of what it reads is the head start; what is left is small.
- Against what was written first: depth gain at the top of 0.0002 - 0.0008; correlation 0.841 just above 0.6 - 0.8; tenths mean inside 0.52 - 0.55.
- NEXT (fixed above): the full three-arm test uses M3's candle inputs as the C block; it gets its own prereg and the owner's go before it runs.
