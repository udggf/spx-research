# PREREG Cycle A13: ContextSwitch-MoE v2 trained for 40 passes (is A12 under-trained?)

**Status:** written 10:14 AEST, 2 Dec 2026, by Claude, continuing Antigravity's A-line. Owner said "Go" at about 10:06 AEST. Committed to git BEFORE the first run.
**Compute and privacy:** pure market data only (the A12 dataset already on train2, then Modal A100). Estimated Modal spend about US$1 (21 runs of roughly 1-1.5 minutes); hard cap US$3.50; the chain stops if one run takes over 180 s.

## 1. Why, nearest earlier test, and the one change
- **Owner's question (2 Dec, 10:01 AEST):** the A11 / A12 runs took 12-26 seconds each; was that a full training?
- **Nearest earlier test: cycle A12** (`5dfc4d5`, result `2d2b7eb`): walk-forward +7.31 cents (t 0.78), timing edge +9.63 cents (t 1.20) and positive in all five folds, real 1DTE quotes -2.12% a trade. Its scripts saved no training curve, so under-training could not be ruled out.
- **A13 = A12 with ONE change:** 40 passes through the training rows instead of 8. The learning-rate schedule (cosine) spans the 40 passes; the model is still taken at its best validation pass. The training and validation loss are saved after every pass.
- **Unchanged:** dataset (`ag_a12_dataset.npz`, sha-identical inputs to A12), target, inputs, experts, exits, hurdle, batch size, folds, four seeds, threshold rule, scorer, pass bars, sealed months.
- **Scripts:** `ag_a13_modal_moe_v1.py`, `ag_a13_score_train2_v1.py` (`diff` against the A12 scripts shows every changed line). No new prep.

## 2. What is read, written first
**A. Was A12 under-trained?** For each fold, the mean over the four seeds of the best validation loss in A13 is compared with A12's (from `a12_modal.log`).
- **"Under-trained"** if A13's is lower in at least 4 of 5 folds by more than twice A12's seed-to-seed spread (standard deviation over its four seeds) in that fold.
- **"Not under-trained"** otherwise. Also reported: the pass at which each run was best, and the real-against-shuffled validation loss in Fold 4.

**B. The same four pass bars as A11 / A12** (all four needed to earn one read of May-Oct 2026 and forward paper):
1. Shuffled outcomes (Fold 4): |mean| under 2.0 cents or |t| under 1.5 (or no trades).
2. Walk-forward SPY, Folds 1-4 pooled: mean at least +12.0 cents, t at least 3.0, at least 3 of 4 folds above zero, above zero without the best 5 days, above at least 95% of 500 random draws.
3. Drift removed: mean above +6.0 cents, t at least 2.2.
4. Real SPY 1DTE quotes, Fold 5: mean net above 0%, t at least 2.0, above zero without the best 3 days.

**Reported beside the bars:** the timing edge per fold and pooled, as in A12.

## 3. Written before the result
- **Expectation (Claude):** "not under-trained". With targets this noisy, more passes usually over-fit, and the best validation pass comes early.
- **What each outcome would mean:**
  - Under-trained and the timing edge grows (pooled t at least 2): the A-line has a real lead and the next step is a larger model or more data, still against the same bars.
  - Not under-trained: training length is not the limit; A12's weak timing lead stands as it is, and the next A-line design should change the information the model sees.
- **Caveat:** this is the third look at 2022 to April 2026 with this model family (A11, A12, A13). A pass here would be weaker than its t-value suggests; the one read of May-Oct 2026 is the real test.
