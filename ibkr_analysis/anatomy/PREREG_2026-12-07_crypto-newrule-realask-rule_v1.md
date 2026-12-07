# PREREG: the real-ask rule on new-rule windows, forward (7 Dec 2026, ~15:00 AEST, Claude) - written before any forward window is scored

**Owner, 7 Dec:** "I know bid ask getting higher hurt us so is new rule impacted and can we put on pilot starting now". Goal unchanged: $5k to $50k a year.

## Why
`PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md`, Amendment 2 RESULT: against the AVERAGE real ask the model has no edge to trade (the market
prices about two thirds of its lean). Against the RECORDED ask of the moment it did on 3,416 old-rule windows: model chance 3+ cents above ask + fee ->
236 trades, 59.3% at 0.511, +12.1% a trade (t 2.0); 5+ cents -> 58 trades, +24.2% (t 1.9). Mixed rule (old-rule asks, new-rule outcome), 18 days: not
proven. Only real new-rule books can settle it. The dry-run book `ct-newrule` records them for every window since 7 Dec 02:15 UTC.

## Data
- VPS `~/crypto_lab/data/newrule_paper/decisions_*.jsonl` (inputs, both books at t0-5 s, best ask, fill for the stake) and `outcomes.jsonl` (settled
  market). Windows 7 Dec 02:15 UTC - 20 Dec 23:45 UTC; rows with a skip reason or without both books are left out and counted.
- Models: (A, primary) S1-base snapshot `frozen_newrule_s1base_fwd_v1.xgb`: the 22 v1 inputs, trained on 2023 - 6 Dec 2026, weight 0.5^(age months/12)
  at 7 Dec, house settings; it has seen no forward window. Its chance is computed from the inputs the dry run recorded. It is a forward candidate only:
  NOT the freeze of the v2 prereg, and it never reads 2021 - 22. (B) frozen v1 (`frozen_newrule_v1.xgb`), the chance the dry run itself logged.

## Rule (paper)
- At t0-5 s buy the model's likelier side at the recorded best ask if p_side >= ask + fee(ask) + margin. Primary margin 0.03; also 0.05 and 0.02.
- Return per $1 = win / (ask + fee) - 1, outcome from the settled market. One trade per coin per window.
- Also reported, no rule: the same trades at the average fill for $10 and for $100 walking the recorded book (does size cost the edge);
  by coin, by with / against head start, by model-minus-ask bucket, and how many of them the pilot order path (cap = p - 1.75c - 2c) would have sent.

## Reads
- Interim: on or after 14 Dec 11:00 AEST (information; the only action it can trigger is FAIL-early: mean <= -8% on >= 60 trades at margin 0.03, model A).
- Decision: on or after 21 Dec 11:00 AEST, with the forward-entries read.
- PASS (model A, margin 0.03): >= 100 trades, mean >= +4% a trade, t >= 1.5, and the $100 fill mean > 0. FAIL: mean <= 0. Otherwise: extend 14 days.
- Trades at 13 a day (old-rule rate) would give about 180 by 21 Dec.

## Expected, written first
- Smaller than the old-rule sample: +3 to +6% at margin 0.03 with about 8 - 13 trades a day; model A ahead of B. Chance of PASS on 21 Dec about 35%,
  extend about 40%, FAIL about 25%.

## Not in this test
- Real money. The pilot switch is the owner's command only (`go_live_newrule.sh`); the order path stays a dry run.
- Stage 2 on real asks (spread, depth, ask change t0-20 -> t0-5): separate prereg once this book has about 7 days.
