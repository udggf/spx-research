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

## RESULT (8 Dec 2026, evening): staleness hurts; weekly refits are a little better; dropping old history is bad - but this ran on the wrong recipe
`crypto_fit_age_v1.py` (train2; output `research/fit_age_v1.out`).
**Error in this prereg, found from the result:** "S1-base exactly as crypto_newrule_wf_v1.py v1" is NOT the live S1-base. The live S1-base
(`crypto_newrule_wf2_v1.py` s1base) also trains on 2023 - 2024 and weights rows by age (half-life 12 months). So E_m here scores AUC 0.5547 and +7.2% a
trade at the asks, against the filed S1-base's 0.5575 and +11.2%. The comparisons below are valid among themselves (one recipe, only the fit data
changes), not as statements about the live model.
1. Mar - Oct 2026 (47,040 windows), AUC and difference from E_m [95% day-block interval]:
   E_m 0.5547 | E_w (weekly refit) 0.5561, +0.0014 [+0.0001, +0.0025] | S3 (3 months stale) 0.5517, -0.0030 [-0.0047, -0.0013] |
   S6 0.5509, -0.0038 [-0.0063, -0.0015] | R12 0.5546, -0.0002 [-0.0017, +0.0015] | R6 0.5538, -0.0010 | R3 0.5527, -0.0020.
2. Alone at the recorded asks (7 Dec test): filed S1-base 500 trades, won 58.6%, +11.2%, t 2.66 | E_m 521, 56.0%, +7.2%, t 1.72 | E_w 520, 56.2%, +7.5%,
   t 1.78 | S3 530, 57.7%, +10.5% | S6 627, 54.2%, +3.7% | R12 1,003, 53.3%, -0.9% | R6 1,207, -0.6% | R3 1,071, 50.9%, -2.4%.
- By the written rule: "staleness hurts" SHOWN (S3 and S6 intervals below 0); E_w PROPOSED (interval above 0, asks not below E_m) - on this recipe.
- Reading: (a) a model 3 - 6 months stale loses 0.003 - 0.004 AUC: the live snapshots need a maximum age; (b) weekly against monthly is a small,
  just-detectable gain; (c) short rolling windows over-trade and lose at the asks: old history must stay in; (d) the live recipe's extra history
  (2023 - 2024) and age weights are worth +0.0028 AUC and 4 points a trade over this recipe.
- **Next (addendum below, written before it runs): the same questions on the LIVE recipe.**

## ADDENDUM, written before it runs: fit age on the live S1-base recipe
- Recipe as `crypto_newrule_wf2_v1.py` s1base (2023 - 2024 + development months before the test period; weight 0.5 ^ (age in months / 12); same tree settings).
- Variants: M12 (filed: monthly refit, half-life 12) | W12 (weekly refit, half-life 12) | M6 / M24 (monthly, half-life 6 / 24 months) | M0 (monthly, no
  age weights).
- Same two readings and the same rule: a variant is PROPOSED only if its AUC difference from M12 has a 95% day-block interval above 0 AND its mean a
  trade at the asks is not below M12's. Expected: W12 +0.001 (chance its interval clears 0: 40%); half-life variants within noise.

## ADDENDUM RESULT (8 Dec 2026, 20:55 AEST by the VPS clock): on the live recipe nothing is PROPOSED - the recipe is already near its best
`crypto_fit_age_v2.py` (train2; output `research/fit_age_v2.out`). M12 reproduces the filed S1-base exactly (correlation 1.0000; the same 500 trades).
1. Mar - Oct 2026: M12 AUC 0.5575 | W12 (weekly refit) 0.5582, +0.0007 [-0.0004, +0.0017] | M6 -0.0001 [-0.0015, +0.0013] | M24 0.0000 | M0 (no age
   weights) 0.0000 [-0.0018, +0.0018].
2. At the asks: M12 500 trades, won 58.6%, +11.2%, t 2.66 | W12 497, 59.2%, +12.1%, t 2.87 | M24 504, 57.3%, +9.1% | M0 513, 57.3%, +10.6% |
   M6 639, 54.5%, +2.7%, t 0.73.
- By the rule: none proposed (W12's interval includes 0). Against what was written first: as expected.
- Reading: with three years of history in the fit, weekly against monthly refitting cannot be told apart, and the 12-month half-life is as good as
  any (a 6-month half-life over-trades and is clearly worse at the asks). From the first run (simpler recipe): a model 3 - 6 months stale is
  measurably worse. So the recipe stays; the practical rule is a MAXIMUM AGE for the live snapshots: refit monthly (first due early January 2027),
  each new snapshot checked (parity, dry run) before the owner restarts on it. The owner's call. M2 is not re-run for this (no effect to chase).
