# PREREG: one closure read of the frozen N6 score on SPY, January 2016 - October 2018 (v1, from Fable's draft)

Written 10 Dec 2026 (Brisbane), before any bar of the period is built into N6 inputs and before any outcome. Owner: "Go" (10 Dec) to
`fable_out/FABLE_2026-12-10_n6-review_01.md` section 4. N6 (frozen_v1, sha256 357a0660...) was developed on moomoo bars from November 2018;
SPY January 2016 - October 2018 was never used by N6. **Declared earlier use of these bars by other tests:** the lockbox SPY 1-minute bars of
2016-2018 were read by many other tests in this project (fs2, sc5-sc7, rb1-rb6, cycle tests); none involved N6's score.
**The question is narrow:** does the frozen score time entries better than chance, before cost, in volatility units? It says nothing about
money (SPY was $190-290, 2017 was the calmest year on record, there were no daily expiries).

## Model and rule
- frozen_v1 unchanged; the forward rule unchanged (98th percentile of the previous 60 scored sessions, first 20 untraded, one position at a
  time, call target or put target); inputs through the N6 input library and the N1 builder unchanged; only the bar loader is new. Half days
  as Amendment 2 of the reserved read (no decision after 12:59).

## Conditions, all checked before any outcome exists (any failure: no read, and the reason is written here)
1. **Vendor overlap:** at least 40 overlapping sessions after November 2018 built from both the lockbox bars and the moomoo bars (inputs and
   scores only, no outcomes): each input's correlation >= 0.98 (the volume input >= 0.90), score rank correlation >= 0.95, and >= 80% overlap
   of each session's top-2% rows. If no overlap can be built, no read.
2. **Input distributions on 2016-2018 vs training:** if more than 3 of the 20 inputs are badly shifted (mean off by more than half a training
   sd, or sd off by more than 25%), no read.
3. **Warm-up:** the N1 builder's multi-day windows plus the 20 unscored sessions; late-2015 bars are used for warm-up if held (inputs only).
4. **At least 600 counted sessions.**
5. **Power** by resampling gate weeks, in the outcome defined below: at least 60% at the gate's before-cost effect, else no read.
6. **Independent audit** of the loader and harness (a reviewer that did not build it), GO required.

## Outcome and test
- Per trade: the result before cost in volatility units (result in cents / the decision row's dollar volatility unit), minus the mean
  result of the same action at the same minute on the other counted sessions of the same half-year and the same volatility tercile
  (terciles of volatility / price, cut points fixed from the 2016-2018 inputs before any outcome).
- Test: 10,000 sign flips of weekly sums, one-sided.
- **SKILL CONFIRMED:** mean > 0 and p <= 0.025. **NOT CONFIRMED:** otherwise. If the frozen score turns out mostly additive (free check),
  a second word for the step-1 surfaces model is added BEFORE the read, each word at 0.0125.
- **If NOT CONFIRMED:** N6 and the chart-read score are closed: no refit, slice, gate or exit variant. The forward ledger runs unattended
  with one reading at 500 trades (and the shadow columns, `PREREG_2026-12-10_n6-forward-shadow-columns_v1.md`).
- **If CONFIRMED:** the score is kept as a candidate input for later designs only; no same-day at-the-money trading; any share / futures /
  deep-in-the-money form is a separate plan.
- **Shown, not gated:** cents before cost and after a price-scaled cost (about 1.9 bp); ranking on all scored rows; by year, tercile and
  action; the same-day other-minute placebo.
- **Expectation (Fable, written first):** NOT CONFIRMED about 85%. Power about 70% if the gate's before-cost effect is real and scales with
  volatility, about 25% if half real, about 10% if skill lives only in turbulent sessions.

## AMENDMENT 1 (10 Dec 2026, before anything of 2016-2018 is built): second word for the step-1 surfaces model
`NOTE_2026-12-10_n6-free-checks_v1.md` (8999d12), part B, found the frozen model about 94% additive (interaction share of score variance
0.06-0.08; penalties main 1 x N, interaction 100 x N), while the fold models behind the 2022-2024 gate trades were about 90% interaction
(both penalties 100 x N) and shared only 15-33% of their top-2% rows with the frozen model. As this rule's clause foresaw ("If the frozen
score turns out mostly additive"), a second word is added: **the step-1 surfaces model**, i.e. arm A exactly as fitted for step 1 (fit
Dec 2018 - Dec 2020, both penalties at the grid ceiling, `PLAN_2026-12-03_...` section 14), scored on 2016-2018 with the same rule,
outcome and test. **Each word at p <= 0.0125** (two words). The conditions 1-6 apply to both (overlap checks for both scores; power for
both). The step-1 model's parameters must be reproduced exactly from the step-1 script (hash and a parity check on its stored 2022-2024
scores) before any 2016-2018 bar is built.
