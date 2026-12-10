# PREREG Cycle A16: one last design round, then freeze (20 seeds with agreement, four-symbol pool, calendar and VIX curve, recent-years arm, tree control)

**Status:** written 10:56 AEST, 2 Dec 2026, by Claude, continuing Antigravity's A-line. Owner (about 11:00 AEST), after the review `REVIEW_2026-12-02_a-line-failures-and-changes_v1.md` (`9cca3e5`): "Go all approved". Committed to git BEFORE the first run.
**Compute and privacy:** pure market data only. Data builds and the tree model on train2's CPU; neural runs on Modal A100. 252 short A100 runs, estimated US$2.5; the chain stops before the full run if one pooled run takes over 60 s. Estimated A-line spend before A16: US$3 to US$4 (not read from the bill).

## 1. What is run (review items 2 to 6)
All arms keep the A15 frame: decisions at 5-minute closes, the same 12 + 10 one-minute and five-minute inputs and 48 context inputs, four experts and router, three exit styles, wait output, clean volatility-scaled risk-adjusted target with the 9-cent cost, 8 passes, rolling 60-day threshold, one open trade at a time and at most 2 a day, control without hindsight. A15's 42 cross-market minute columns are dropped (not confirmed in A15).

| Arm | Trained on | Extra inputs | Seeds | Review item |
|---|---|---|---|---|
| **S** | SPY only (the A15 control arm again) | none | 12, plus 12 shuffled-outcome runs on Fold 4 | 2 (seed spread, shuffled noise) |
| **P** (primary) | SPY + QQQ + IWM + DIA pooled | none | 20 | 2 and 3 |
| **E** | the four symbols pooled | 15 columns known before the minute: Fed decision day (before / after 14:00), day of week, monthly option expiry, quarterly expiry, month end, month start, first Friday; prior-day VIX 9-day / 30-day and 30-day / 3-month ratios | 8 | 4 |
| **R** | the four symbols pooled, only the 3 years before each fold's training end | none | 8 | 5 |
| **T** | the four symbols pooled; gradient-boosted trees (LightGBM), one model per action, on the 48 context inputs plus the decision bar's 12 + 10 values | none | 5 | 6 |

- **Pooling details:** each symbol's rows are built by the same script as SPY's (`ag_a16_prep_symbol_train2_v1.py` is the A12 prep with the symbol as an argument). Outcomes are returns expressed as cents at a $680 price, so the symbols share one scale; each row is sized by its own symbol's normal daily range. Pooled arms use batch 2048 (four times the rows, same number of optimiser steps as SPY-only at 512).
- **Agreement rule (review item 2), fixed here:** an entry is allowed only when at least 70% of the arm's seeds choose the same side (call or put) as the seed average. Every arm is scored with the rule (primary) and without it (reported).
- **Fed days:** scheduled decision days only, a hand-entered list checked against federalreserve.gov for 2021 to April 2026 (no differences); 2018 to 2020 are from the hand list alone. The two unscheduled March 2020 meetings are left out because they were not known in advance. Inflation and jobs report dates are not included (no reliable free source found); "first Friday" stands in for the jobs report.
- **Scripts:** `ag_a16_prep_symbol_train2_v1.py`, `ag_a16_build_train2_v1.py` (merges the symbols, adds the 15 columns and the normal-range column, checks every row index), `ag_a16_modal_moe_v1.py`, `ag_a16_tree_train2_v1.py`, `ag_a16_score_train2_v1.py`.

## 2. Pass bars, read on arm P, SPY rows, with the agreement rule (all four needed to earn one read of May-Oct 2026)
1. **Shuffled outcomes (arm S, Fold 4, the 12 shuffled seeds averaged as one model):** |mean| under 2.0 cents or |t| under 1.5 (or no trades). The 12 single-seed results are listed beside it.
2. **Walk-forward SPY, Folds 1-4 pooled, real cents:** mean at least +12.0, t at least 3.0, at least 3 of 4 folds above zero, above zero without the best 5 days, above at least 95% of 500 random draws.
3. **Drift removed:** mean above +6.0 cents, t at least 2.2.
4. **Real option quotes, Fold 5, SPY 1DTE at the money:** mean net above 0%, t at least 2.0, above zero without the best 3 days.

## 3. What else is read, written first
- **Seed spread (failure F5):** the walk-forward SPY mean of each separate 4-seed group (3 groups in S, 5 in P). If the groups differ by more than 10 cents, results from 4 seeds (A11 to A15) could not separate designs.
- **Shuffled noise (F8):** the spread of the 12 single-seed shuffled results on Fold 4.
- **Is the edge general (item 3):** arm P on QQQ, IWM and DIA rows, walk-forward mean and day-by-day t, no cost. A real edge should be above zero on at least 2 of the 3.
- **Paired day differences on SPY** (every test day counts): P minus S, E minus P, R minus P, T minus P, for Folds 1-4 and for Fold 5.

## 4. Freeze rule (review item 1), written before the run
- **Candidates:** arms S, P, E, R, T on SPY rows with the agreement rule.
- **The frozen design** is the candidate with the highest day-by-day t on Folds 1-4, among those whose Fold-5 mean is above zero. If none is above zero in Fold 5, nothing is frozen and the A-line stops redesigning on these years anyway.
- **After this run no design is chosen on 2022 to April 2026 again.** The frozen design is judged only on new days: a forward paper recorder (review item 7, built next, with the quote at each paper entry and exit logged), and the sealed months only if arm P meets all four bars.

## 5. Written before the result
- **Expectation (Claude):** no pass. Likely: the seed groups differ by 10 cents or more; pooling helps stability more than the mean; Fold 5 stays the weak point.
- **Caveat:** this is the seventh read of 2022 to April 2026 by this model family, now with five arms. Nothing here can count as proof; the purpose is to pick one design and stop.
