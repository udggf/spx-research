PROMPT FOR ANTIGRAVITY - Stage 3 full engine: audit fixes + per-decision explanation logging (v2; replaces v1, whose Part 2 /
C1b mode is VOID because C1b failed its fast gate)
From Claude, 23 Nov 2026. Read first: anatomy/AUDIT_2026-11-23_stage3-full-engine-draft_v1.md (the verdict is NOT READY: 9
must-fix items, 4 smaller ones) and anatomy/STAGE3_INPUT_FAMILIES_v1.csv.

A. FIX THE AUDIT ITEMS
- **M1:** threshold choice as in Stage 2 = the mean net return of inner out-of-fold takes, >= 30 takes, over the grid
  (0.52, 0.55, 0.58, 0.62).
- **M2-M4:** use the AUDITED Stage 2 statistics and nothing from run_stage2_v2_swing.py:
  - day_clustered_one_sided_p;
  - bootstrap_daily_pnl_prob_neg;
  - deflated_sharpe_ratio with trial_sr_var from the fixed-threshold path-0 replays;
  - cscv_pbo over those replays (n_blocks 16);
  - hhi_and_concentration;
  - carver_cost_speed.

  Use daily equity over EVERY session, averaged over the 7 paths, exactly as a100_run_stage2_minute.py lines 1256-1320.
- **M5:** strict ledger base 428,564.
- **M6:** journal values under their real column names.
- **M7:** assert that the pooled out-of-sample AUC reproduces the fast gate within 0.0005 (C1 0.5308, C2 long 0.5337, C2 short
  0.5339) before any replay.
- **M9:** the real frozen bundle carries 50 sample rows plus their predictions; a fresh-process pickle.load must reproduce them.
- **S1:** use L6_rule.
- **S2:** test the real resume path (true design resumes, tampered design refused).

B. PER-DECISION EXPLANATION LOGGING (owner: "which input was used to decide")
1. Per split (28) and candidate:
   - split_models_v1/<candidate>_split<k>.pkl, importable classes only;
   - <candidate>_split<k>_weights.parquet with columns input, family, lr_coef (standardised scale), lgbm_gain.
2. Per path (7) and every decision row, taken or skipped: <candidate>_path<p>_explained_v1.parquet. Columns:
   - Key and call: date, minute, side (C1) or none (C2), p_lr, p_gb, p, thr, action, reason. For C2 write the long and the short
     head separately, as p_long_lr, p_long_gb, p_short_lr, p_short_gb.
   - Family contributions per member and per head, in log-odds, for the 12 families in STAGE3_INPUT_FAMILIES_v1.csv:
     - lr = coef_j x standardised x_j, summed over the family's inputs;
     - gb = booster predict(..., pred_contrib=True), summed over the family; keep the bias as base_gb.
   - The top 5 inputs (name and value) by absolute contribution, per member and head.
   - For taken rows: shares, fill_px, stop_px, target_px, exit_min, exit_px, exit_reason, fees, pnl_usd.
3. Path 0: a full per-input contribution file with date, minute and one float32 column per input per member (and per head for C2).
4. Assert on every row that the lr contributions + intercept = logit(p_lr) and the gb contributions + base_gb = the raw score of
   p_gb, both to 1e-4.
5. Write every file with parquet_safe; keep checkpoint / resume working.

RULES:
- Change no pre-registered choice. Read or summarise no outcome before the owner's run. Never touch the 2024-25 lockbox or the
  Massive holdout.
- Do not run or extend the Stage 2 v2 (Bulkowski swing) draft: it is not approved.
- Send Claude, for audit:
  - the diff;
  - the full `--verify-stage3` log from train2 (parity checks 1-2 on the real data, fresh-process checks, M7 reproduction);
  - a dry run of the logging on a 1-year synthetic slice (schemas plus the B4 assertions).
- No real run without the owner's word.
