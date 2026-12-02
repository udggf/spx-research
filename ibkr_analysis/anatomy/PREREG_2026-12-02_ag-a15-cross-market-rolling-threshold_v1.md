# PREREG Cycle A15: ContextSwitch-MoE v4 (cross-market context, rolling threshold, volatility-scaled training)

**Status:** written 10:33 AEST, 2 Dec 2026, by Claude, continuing Antigravity's A-line. Owner (about 10:27 AEST): "Go insoect what failed and try again". The inspection of A14 is in section 1. Committed to git BEFORE the first run.
**Compute and privacy:** pure market data only (train2, then Modal A100). 42 short A100 runs (two arms); estimated spend under US$1.50; hard cap US$3.50; the chain stops if one run takes over 150 s.

## 1. What failed in A14 (inspection of its saved files) and the change for each
| What failed in A14 | Evidence | Change in A15 |
|---|---|---|
| Little information, and only at the top | Rank correlation of the score with real outcomes 0.01-0.09 per action; only the top tenth of scores paid in every fold (+6 to +17 cents), the other nine tenths were flat | **New information:** 42 cross-market columns (14 symbols x 3): the 5-minute, 30-minute and since-09:31 returns of SPY, QQQ, IWM, DIA, VXX, TLT, HYG, GLD, SMH, XLF, XLE, NVDA, AAPL, MSFT, each divided by its own standard deviation over the previous 10 days. All known at the decision minute. |
| It traded unevenly | One fixed threshold per fold: 381 trades in 2022, 43 in 2023; 434 of 829 trades with VIX over 22 | **Rolling threshold:** an entry must be at or above the chosen quantile of all scores on the previous 60 trading days (never the same day). The quantile is chosen on the validation window from the same four candidates as A14. |
| A few wide-range days decide the result | All folds: total +12,677 cents, best 10 days +8,913, worst 10 days -7,748 | **Volatility-scaled training target:** each outcome is multiplied by (median training-day range / this day's normal range), where the normal range is the prior 14-day mean daily range over the prior close, known before the open. The 9-cent cost is scaled with it. |
| Cost about 9 cents a trade | 1DTE at the money: 1.31% of premium; $5 in the money was no cheaper | No change (kept in the target). |

**Two arms, same run:** arm B = with the 42 cross-market columns (**primary**: the bars are read on it); arm A = the identical model without them (control). The paired day difference B minus A (every test day counts, no trade = 0) says what the new information adds.

**Unchanged from A14:** decisions at 5-minute closes, the 12 + 10 + 48 inputs, experts and router, three exit styles, wait output, clean target form (outcome minus the training mean of the action, risk-adjusted by action), folds, four seeds, 8 passes, batch 512, trade rule (one open at a time, at most 2 a day), control without hindsight, option pricing rules, sealed months.

**Scripts:** `ag_a15_addon_prep_train2_v1.py` (adds the columns to the A12 dataset; checks that every row index matches), `ag_a15_modal_moe_v1.py`, `ag_a15_score_train2_v1.py`.

## 2. Check that the target has no built-in answer (done before any run)
The target of a row is its real outcome times a size fixed before that day's open, minus constants. Checked with numbers before the run: for every action, the rank correlation of "how far the day has moved" with the target must equal the same with the size-scaled real outcome to within 0.02; the run does not start otherwise.

## 3. Pass bars, read on arm B (all four needed to earn one read of May-Oct 2026 and forward paper)
1. **Shuffled outcomes (Fold 4):** |mean| under 2.0 cents or |t| under 1.5 (or no trades).
2. **Walk-forward SPY, Folds 1-4 pooled, real cents:** mean at least +12.0, t at least 3.0, at least 3 of 4 folds above zero, above zero without the best 5 days, above at least 95% of 500 random draws (control without hindsight).
3. **Drift removed:** mean above +6.0 cents, t at least 2.2.
4. **Real option quotes, Fold 5, SPY 1DTE at the money:** mean net above 0%, t at least 2.0, above zero without the best 3 days.

**Reported beside the bars, not bars:** the volatility-scaled mean and t (each trade sized by the day's normal range); the day-by-day mean and t; trades per month; arm A; the paired day difference.

## 4. Written before the result
- **Expectation (Claude):** a pass is unlikely. The steadier threshold and the scaling should raise t even with no new information (more, evener trades); whether the cross-market columns add anything is the open question.
- **What each outcome would mean:**
  - Pass: one read of May-Oct 2026.
  - Paired difference B minus A above zero with t at least 2 in Folds 1-4 and above zero in Fold 5: the cross-market information is real; keep it and widen it.
  - Paired difference not above zero: cross-market minute returns add nothing to this model; the next information to try is option-chain state by minute, for the owner to direct.
  - Arm B per-trade and per-day means above the 9-cent cost in at least 4 of 5 folds, bars not met: a lead worth a forward paper recorder.
- **Caveat:** this is the sixth read of 2022 to April 2026 by this model family, and A15 has two arms. A pass is weaker than its t-value suggests; the one read of May-Oct 2026 is the real test.
