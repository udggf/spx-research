# PREREG Cycle A12: ContextSwitch-MoE v2 (within-day ranking, 5-minute decisions)

**Status:** written 09:58 AEST, 2 Dec 2026, by Claude, continuing Antigravity's A-line after its usage ran out. Owner said "Go" to this design (two changes to A11) at about 10:05 AEST. Committed to git BEFORE the first run.
**Compute and privacy:** pure market data only (train2, then Modal A100 through `~/mm/modal_venv`); no owner trade or replay file leaves the laptop. Estimated Modal spend under US$1 (21 short A100 runs; A11's took 12-26 s each); hard cap US$3.50; the chain stops if one run takes over 180 s.

## 1. Why, nearest earlier tests, and how this differs
- **Nearest earlier test: cycle A11** (`f39164e`, result `4cca49a`): +10.73 cents a trade in 2022-Oct 2025 (t 0.60), -4.62% a trade on real 1DTE quotes. Its result file showed two measured failures:
  1. It learned "buy a call and hold" (72% calls, 435 of 471 trades on the runner exit, median hold 74 minutes).
  2. Its minute timing beat only 5% of random-minute draws on the same days.
- **Other near tests:** cycle 31 (if / and cells at 15 minutes: no persistence), cycle 3 and cycles 8-22 (direction models, 0.51-0.55).
- **A12 = A11 with two changes, each aimed at one measured failure. Nothing else changes** (same 12 + 10 + 48 inputs, same four experts and router, same three exit styles, same wait output and 7-cent hurdle, same five folds, same four seeds, same pass bars).
  1. **Within-day ranking target.** In training, each action's outcome has that day's mean outcome of the same action taken away (mean over the day's decision rows). A call held on an up day then scores zero on average; only picking a better moment than the day's other moments scores. This replaces A11's "minus the training-period drift".
  2. **Decisions only at 5-minute closes** (09:40 to 15:40 New York, 73 a day, every year). A11 decided every minute from 2022 and every second minute before. No hard gate is added: the 5-minute and 15-minute structure enters through the same inputs, as the owner's principle says (context, not if / and gates).
- **Settings that follow from the two changes (stated so they are not hidden choices):**
  - Batch size 512 instead of 2048, because there are about a quarter as many rows; the number of optimiser steps stays near A11's.
  - Threshold candidates on the validation window are the quantiles 0.926 / 0.951 / 0.970 / 0.985 (default 0.960) instead of 0.985 / 0.990 / 0.994 / 0.997 (default 0.992): the same number of candidate entries a day as A11.
  - The Fold-5 option quotes file is A11's (`ag_a11_fold5_atm_quotes.parquet`), unchanged.
- **Scripts:** `ag_a12_prep_train2_v1.py`, `ag_a12_modal_moe_v1.py`, `ag_a12_score_train2_v1.py` (copies of the A11 scripts with only the changes above; `diff` against A11 shows every changed line).

## 2. Folds (unchanged from A11)
| Fold | Train | Inner validation | Test | Scored on |
|---|---|---|---|---|
| 1 | 2018-12 .. 2021-06 | 2021-07 .. 2021-12 | 2022 | SPY, entry one minute late |
| 2 | 2018-12 .. 2022-06 | 2022-07 .. 2022-12 | 2023 | SPY |
| 3 | 2018-12 .. 2023-06 | 2023-07 .. 2023-12 | 2024-01 .. 2024-10 | SPY |
| 4 | 2018-12 .. 2024-04 | 2024-05 .. 2024-10 | 2024-11 .. 2025-10 | SPY |
| 5 | 2018-12 .. 2025-04 | 2025-05 .. 2025-10 | 2025-11 .. 2026-04 | SPY, and real SPY 1DTE at-the-money quotes (primary) and 0DTE (ask in, bid out, $1.40 a contract, missing bid = $0) |

**May-Oct 2026 is not loaded or uploaded.**

## 3. Pass bars (unchanged from A11; all four needed to earn one read of May-Oct 2026 and forward paper)
1. **Shuffled outcomes (Fold 4):** |mean| under 2.0 cents or |t| under 1.5 (or no trades).
2. **Walk-forward SPY, Folds 1-4 pooled:** mean at least +12.0 cents, t at least 3.0, at least 3 of 4 folds above zero, above zero without the best 5 days, and above at least 95% of 500 random draws (same days, same action, random decision rows).
3. **Drift removed (training-period drift, as A11):** mean above +6.0 cents, t at least 2.2.
4. **Real option quotes, Fold 5, SPY 1DTE:** mean net above 0%, t at least 2.0, above zero without the best 3 days.

**Reported beside the bars, not a bar:** the timing edge (each trade's move minus the same day's mean move of the same action over the decision grid) with its day-clustered t, per fold and pooled. This is the direct measure of what the new target trains.

## 4. Written before the result
- **Expectation (Claude):** low odds. A11's timing was no better than chance, and A12 removes the drift that carried A11's +10.73 cents. A pooled timing edge near zero is the likely outcome.
- **What each outcome would mean:**
  - Timing edge clearly above zero (t at least 2) but the bars fail: these contexts hold some timing information, and the open question becomes cost and size, not direction.
  - Timing edge near zero: these inputs hold no usable within-day timing information at the 5-minute scale either; the next A-line design should change the information (not the model), for the owner to direct.
- **Same caveat as A11:** 2022 to April 2026 have been used by A8-A11 and cycle 31, so a pass here is weaker than its t-value suggests; the one read of May-Oct 2026 is the real test.
