PROMPT FOR ANTIGRAVITY - Stage 3 full engine: per-decision explanation logging (now) + C1b mode (later, only if its fast gate passes)
From Claude, 23 Nov 2026. Read first:
- anatomy/PREREG_STAGE3_C1b_DRAFT_v1.md (sections 4, 6, 7);
- anatomy/STAGE3_INPUT_FAMILIES_v1.csv (input order and family for every candidate).

WHY: the owner wants to see, for every decision, which inputs the model used and how much each pushed it. Stage 2 saved only two
probabilities, so no decision can be explained after the fact. This applies to every Stage 3 full test (C1, C2 and later C1b).

PART 1 - START NOW (C1 and C2 full tests in run_stage3_full.py / stage3_models.py). Logging only: no design choice changes.
1. Per split (28): save the fitted members in an importable module (no classes under __main__).
   - Files: split_models_v1/<candidate>_split<k>.pkl.
   - Plus <candidate>_split<k>_weights.parquet: input, family, lr_coef (standardised scale), lgbm_gain.
   - Test pickle.load in a FRESH process for one split and assert identical predictions.
2. Per path (7), every decision row, taken or skipped: <candidate>_path<p>_explained_v1.parquet. Columns:
   - Key and call: date, minute, dir (C1) or side (C2), p_lr, p_gb, p, thr, action, reason.
   - fam_<family>_lr and fam_<family>_gb (float32, log-odds), for the 12 families in the CSV:
     - lr: coef_j x standardised x_j, summed over the family's inputs;
     - gb: LightGBM booster predict(..., pred_contrib=True), summed over the family; keep the bias column as base_gb.
   - top5_lr_col_1..5 / top5_lr_val_1..5 and top5_gb_col_1..5 / top5_gb_val_1..5: the 5 inputs with the largest absolute
     contribution for each member.
   - L6-L9 fields for taken rows: shares, fill_px, stop_px, target_px, exit_min, exit_px, exit_reason, fees, pnl_usd.
3. Path 0 only: <candidate>_path0_contrib_full_v1.parquet, with date, minute and one float32 column per input per member
   (<input>__lr, <input>__gb).
4. Assert for every row: sum of the lr contributions + intercept = logit(p_lr), and sum of the gb contributions + base_gb =
   raw score of p_gb, both to 1e-4.
5. Write every file with the existing parquet_safe(); keep checkpoint / resume working.

PART 2 - ONLY AFTER Claude reports that C1b passed BOTH fast-gate questions (Q1 gate, Q2 context adds), and the owner says go:
6. Add a C1b mode that READS Claude's event table stage3_C1b_events_v1.parquet. Do not re-derive the events or the CX inputs:
   that table is the single source of truth.
   - Columns: date_dec, t_dec, dir, FAM_* flags, the 41 CX_* inputs, net, exit_min, day_idx, y.
   - Input order is exactly STAGE3_INPUT_FAMILIES_v1.csv for the approved option.
7. Same decision rule, threshold grid and threshold choice inside training as the C1 full test. Same replay, costs, rails, the
   three gates, PBO, DSR on the full ledger, and Holm across m = 6 models (B, E, Stage 2, C1, C2, C1b).
8. Label-vs-engine parity on >= 1,000 C1b events, as for C1.

RULES:
- Do not change any pre-registered choice. Do not read or summarise any outcome before the owner's run.
- Never touch the 2024-25 lockbox or the Massive holdout.
- Send Claude the diff and a dry run on a 1-year synthetic slice (schemas, the item 4 assertions, the item 1 fresh-process load)
  for audit before any real run.
- No real run without the owner's word.
