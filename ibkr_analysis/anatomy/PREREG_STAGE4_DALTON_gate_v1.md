# Stage 4 Dalton stand-aside gate on P2 (Claude, 23 Nov 2026; owner "Go"). Fixed BEFORE any outcome is touched. No model is refitted.
**Source:** Dalton, Jones & Dalton, *Mind Over Markets* (2nd ed.), pp. 265-269, method 5B.34, `research\books\L5_BOOK_REVIEW_2026-11-23.md`.
- **Claim:** stand aside on non-trend and non-conviction days, judged after the initial balance (10:30).
- **Our diagnosis:** P2 is a coin flip on small-move decisions (AUC 0.51-0.52) and 0.57-0.58 on big-move decisions.

## Rows and predictions
- P2's SAVED out-of-sample predictions (`stage4_P2_out_v1/P2_{long,short}_oos_v1.parquet`; model, splits and labels unchanged) at rows
  with minute >= 629 (10:30, 11:30, 12:00, 13:00, 13:30, 14:30, 15:00). The 10:00 row is excluded because the initial balance is not
  complete.

## The book gate (all causal at row m; audited Wave 1B Dalton columns + base volume)
**Stand aside if F1 OR F2.**
- **F1, non-trend** (book: narrow initial balance, no range extension, low volume pace). All three must hold:
  - IB_Rel = today's `L2_dalton_ib_width_atr` / its median over the previous 20 sessions <= **0.65**;
  - `L2_dalton_ib_ext_up_atr` == 0 AND `L2_dalton_ib_ext_dn_atr` == 0 at row m (no extension so far);
  - vol_pace = session volume through minute m / its median through the same minute over the previous 20 sessions <= **0.70**.
- **F2, non-conviction** (book: open auction in value, rotation without one-timeframing). Both must hold:
  - `L1_dalton_open_rel_prev_va` == 0 (open inside the previous value area);
  - `L1_dalton_intraday_1tf_30m` == 0 (the last completed 30-minute period is not one-timeframing).
- The book's "no buying / selling tails" condition is not available as a column and is left out (stated now).
- Missing gate inputs mean the row is kept, not stood aside.

## Evaluation (per head)
- **Kept rows:**
  - pooled AUC of the saved predictions with a 97.5% day-block interval (2,000 resamples);
  - years > 0.5;
  - the kept share.
- **Stood-aside rows:** AUC, for information.
- **Control:** 1,000 random subsets of the >= 10:30 rows with the same size as the kept set (seed 11). Report where the kept AUC
  sits in that distribution (percentile and p-value).
- **Reference:** AUC of all >= 10:30 rows without the gate.

## Pass rule (the owner's bar)
- kept AUC >= 0.60;
- the interval's lower end > 0.50;
- >= 6 / 8 years above 0.50;
- kept AUC above the 95th percentile of the random subsets.

**Otherwise:** report and stop. No threshold is tuned afterwards.

## Ledger
- +2 (two heads; a selection rule on existing predictions).
- **Prior:** the gate will stand aside on a modest share of rows. A gain toward 0.56-0.57 is plausible; 0.60 is unlikely.

## RESULT (23 Nov 2026, 15:34 AEST; local, saved predictions; `stage4_dalton_out_v1/`): FAIL. The book gate does not find the coin-flip days.
| Head | Rows >= 10:30 | Stood aside (F1 / F2) | AUC all | AUC kept [97.5%] | Years | AUC stood aside | Random-subset p95 | p vs random |
|---|---|---|---|---|---|---|---|---|
| long | 13,991 | 7.8% (1.1% / 6.8%) | 0.537 | 0.538 [0.516, 0.560] | 7 / 8 | 0.531 | 0.540 | 0.35 |
| short | 13,991 | 7.8% (1.1% / 6.8%) | 0.550 | 0.549 [0.527, 0.571] | 7 / 8 | 0.558 | 0.552 | 0.69 |

**Reading:**
- Dalton's stand-aside conditions, with the book thresholds, flag only 7.8% of decisions.
- Those flagged days are not worse for the model (the short head is even slightly better there).
- Keeping the rest changes the AUC by about 0, no better than random subsets.
- The book filters do not separate the small-move days on which our model is a coin flip.

**Ledger:** +2 -> strict N 428,619.
