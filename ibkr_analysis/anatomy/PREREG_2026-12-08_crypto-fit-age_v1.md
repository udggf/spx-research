# PREREG: how fresh must the model's fit be? (8 Dec 2026, 20:21 AEST by the VPS clock, Claude) - written before any variant is fitted

**Owner, 8 Dec:** "Go keep improving". Lead from the M3 v3 test: S1-base's inputs fitted once on 2025 scored below the walk-forward S1-base.
CORRECTION to that lead, written first: that comparison also changed the tree settings (depth 3 against S1-base's depth 4 with a minimum leaf
weight) and added mirror training, so it does not show that fit age is "worth a third of the edge". This test changes ONLY the fit data.

## Fixed settings
- S1-base exactly as `crypto_newrule_wf_v1.py` v1: 22 inputs, XGBoost eta 0.05, depth 4, min_child_weight 500, subsample 0.7, colsample 0.7, seed 0,
  300 rounds; development panel (BTC + ETH, 1 Jan 2025 on); label = the new-rule proxy `up`. 2021 - 2022 and 2024 are never read.

## Variants (the fit data used to predict each test window)
- E_m (now): every month before the test month (monthly refit, expanding).
- E_w: every day before the test WEEK (weekly refit, expanding; 7-day blocks from 1 Mar 2026).
- S3 / S6: as E_m but the fit data ends 3 / 6 months before the test month (a stale model).
- R3 / R6 / R12: only the last 3 / 6 / 12 months before the test month (a rolling window).

## Reading
1. Unseen months Mar - Oct 2026 (BTC + ETH, 47,040 windows): log loss and AUC of each variant; the AUC difference from E_m with a day-block bootstrap
   95% interval (2,000 draws, seed 0).
2. Alone at the recorded asks, 16 Nov - 4 Dec, four coins, actual settlement, the 7 Dec test (side chance >= ask + 0.07 p (1 - p) + 0.03): trades, won,
   mean a trade, t.
- A variant is PROPOSED to the owner (a refit schedule or a fit window for the live snapshots) only if its AUC difference from E_m is positive with a
  95% interval above 0 AND its mean a trade at the asks is not below E_m's. "Staleness hurts" is recorded if S3's or S6's interval is below 0: then the
  live snapshots get a maximum age (proposed: refit monthly), the owner's call.
- M2 is tested the same way next only if S1-base shows an effect.

## Expected, written first
- Weekly against monthly: within noise (+0.0005). Stale by 3 - 6 months: -0.001 to -0.003. A 12-month window about equal to expanding; 3 months worse
  (too little data). Chance of a proposal ~25%; chance "staleness hurts" is shown ~45%.
