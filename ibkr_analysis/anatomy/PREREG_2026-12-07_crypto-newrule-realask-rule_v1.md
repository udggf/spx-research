# PREREG: the real-ask rule on new-rule windows, forward (7 Dec 2026, ~13:32 AEST, Claude) - written before any forward window is scored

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

## Addition (7 Dec 2026, ~13:39 AEST, before any forward window is scored): review of the old-rule evidence, and the dry-run order path now follows this rule
Owner, 7 Dec: "Do those now and fable review opus. Trading on realistic edge is what i need not fake ones."
- Review (script `crypto_newrule_realask_review_v1.py`, books with depth and ACTUAL settlements from `crypto_oldrule_books_rich_v1.py`, 3,482 windows):
  the rebuilt new-rule outcome equals the market's actual settlement on 99.1% of windows, so the rule mix is not what made the result. On the actual
  settlement, S1-base at margin 0.03: 241 trades, 58.5% at ask 0.511, +10.5% a trade (t 1.74); filling $100 through the book +8.2% (t 1.38; average
  fill 0.523; size at the best ask: median $28). Margin 0.02 +3.2% (t 0.7), 0.04 +6.2% (t 0.7), 0.05 +20.1% (t 1.6): positive at every margin but
  not in order and none past t 2. Frozen v1 at 0.03: +6.0% (t 1.0), last week -8.3%. Honest size of it: somewhere between 0 and +10% a trade.
- Open cost item: the fee is assumed 0.07 * p * (1 - p) for both coins; the markets report fee rate 0.05 (BTC) and 0.01 (ETH) under two fee types and
  no real fill has been checked against the charge. Until checked, results carry the assumed fee.
- Dry-run order path from v1.4 (`newrule_paper.py`): the S1-base snapshot's side; limit = min(best ask + 1c, cap), cap = (p_side - 1.75c - 3c) rounded
  DOWN to the cent, never above 0.65; no order if the best ask is above the cap. This is the rule above with the largest fee and a rounded-down cap,
  so it sends a little less often than the paper rule. The orders are a dry run (ledger `data/newrule_live_dryrun`); the paper read above is unchanged
  and stays the test. Real orders only by the owner's switch.

## Addition (7 Dec 2026, ~14:50 AEST, before any forward window is scored with M2): the M2 scorecard blend is read forward beside model A
- `PREREG_2026-12-07_crypto-realask-variants-solxrp_v1.md` RESULT: M2 passed on the independent SOL / XRP sample and takes the dry run's order rule
  (v1.7). Forward snapshot `frozen_newrule_m2_fwd_v1` (trained 2023 - 6 Dec 2026, m1 sha 431673feaadc, scorecard sha 0d16dfbeebfe).
- Model C = M2. Same rule (side's best ask, fee, margin 0.03, actual settlement), same dates, and the same PASS / FAIL / extend lines as model A, on all
  four coins. Its chance is a fixed function of the inputs recorded on every row, so every recorded forward row counts for it, including rows before v1.7.
- If both A and C pass: the one with the higher by-window t runs the order rule. If one passes: that one. Both are reported whatever happens.
- Expected for C, written first: fewer trades (about 5 - 8 a day on four coins), +4 to +8% a trade; chance of PASS on 21 Dec about 30% (fewer trades
  make the 100-trade line harder), extend about 45%.
