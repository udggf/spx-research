# PREREG Cycle A14: ContextSwitch-MoE v3 (clean risk-adjusted target, measured cost, control without hindsight)

**Status:** written 10:22 AEST, 2 Dec 2026, by Claude, continuing Antigravity's A-line. Owner (10:17 AEST): "Before you run identify why we lost and try improve on it." The diagnosis is in `CYCLE_LOG_0dte_v1.md` ("Cycle A13 RESULT and the diagnosis", `a909324`). Committed to git BEFORE the first run.
**Compute and privacy:** pure market data only (the A12 dataset already on train2, then Modal A100). Estimated Modal spend under US$1 (21 runs of about 15-25 s); hard cap US$3.50; the chain stops if one run takes over 180 s.

## 1. Each change, tied to the diagnosed cause
| Diagnosed cause (A11-A13) | Change in A14 |
|---|---|
| 1. A12's within-day target leaked the day's past (Claude's error) | **Clean target:** the real outcome minus that action's training-window mean (as A11). No day average. |
| 4. Real cost is about 9 cents of SPY move a trade on 1DTE (measured), not 7 | **Hurdle 9 cents** in the target. |
| 5. The runner exit added noise, not profit, and was chosen on 82-92% of trades | **Risk-adjusted target:** each action's outcome is divided by that action's training standard deviation (then multiplied by the mean standard deviation to stay in cents), so a noisier exit must earn more to be chosen. |
| 1 again: the random control drew from the same days (hindsight in both directions) | **Control without hindsight:** the same actions on random decision rows of the whole test window. |
| 2-3. Gains sat on a few days; one trade is about 280 cents of noise | **Reported day by day:** the mean and t of one number a day, beside the per-trade mean. |
| 4 again: cost | **Reported beside the primary line:** the same trades on the 1DTE strike $5 in the money (cheaper per cent of SPY move if its spread is not wider). |

**Unchanged from A12:** the dataset (`ag_a12_dataset.npz`, decisions at 5-minute closes, 72 a day), inputs, experts and router, three exit styles, wait output, folds, four seeds, 8 passes (A13 showed more passes over-fit), batch 512, threshold rule, trade rule (one open at a time, at most 2 a day), option pricing rules, sealed months.
**Scripts:** `ag_a14_modal_moe_v1.py`, `ag_a14_score_train2_v1.py` (`diff` against the A12 scripts shows every changed line).

## 2. Check that the target has no built-in answer (the lesson of A12), done before any run
For each action the A14 target is a rising straight-line function of the real outcome (then clipped at -150 / +250). So any score ranks the target exactly as it ranks the real outcome: a no-skill rule cannot do better on the target than it does on real money. Checked with numbers before the run (rank correlation of "how far the day has moved" with the target against the same with the real outcome); the run does not start if they differ by more than 0.02 for any action.

## 3. Pass bars (all four needed to earn one read of May-Oct 2026 and forward paper)
1. **Shuffled outcomes (Fold 4):** |mean| under 2.0 cents or |t| under 1.5 (or no trades).
2. **Walk-forward SPY, Folds 1-4 pooled:** mean at least +12.0 cents, t at least 3.0, at least 3 of 4 folds above zero, above zero without the best 5 days, and above at least 95% of 500 random draws (**the new control**).
3. **Drift removed:** mean above +6.0 cents, t at least 2.2.
4. **Real option quotes, Fold 5, SPY 1DTE at the money:** mean net above 0%, t at least 2.0, above zero without the best 3 days.

The bars are A11's; only the random control inside bar 2 is changed, for the reason in section 1.

## 4. Written before the result
- **Expectation (Claude):** low odds of a pass. The diagnosis found little information in these inputs (rank correlation 0.01-0.08 with real outcomes in A11) and a sample too small to prove a 10-cent edge (t of about 1 at best). A14 removes the errors and the avoidable noise; it does not add information.
- **What each outcome would mean:**
  - Pass: one read of May-Oct 2026.
  - Per-trade and per-day means both above the 9-cent cost in at least 4 of 5 folds, bars not met: a lead worth a forward paper recorder, because only new days can add the missing sample.
  - Otherwise: with a clean target, clean control and honest cost, these inputs do not pay at the 5-minute scale. The next A-line design must add information the model has not seen (for example option-chain state by minute), for the owner to direct.
- **Caveat:** 2022 to April 2026 have now been read by A8-A13 and cycle 31. A pass here is weaker than its t-value suggests; the one read of May-Oct 2026 is the real test.
