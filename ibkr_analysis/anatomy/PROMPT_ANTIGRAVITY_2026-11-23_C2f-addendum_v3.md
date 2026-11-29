PROMPT FOR ANTIGRAVITY - ADDENDUM v3: add the C2f candidate (C2 + options order flow) to the Stage 3 full engine
From Claude, 23 Nov 2026. Apply together with PROMPT_ANTIGRAVITY_2026-11-23_stage3-engine-fixes-and-logging_v2.md (M1-M9, S1-S2,
part B). Read anatomy/PREREG_STAGE3_C2F_fulltest_v1.md first.

1. Add `C2f` to `--candidates`. It is the C2 dual-head model with 12 extra inputs, in the order of STAGE3_INPUT_FAMILIES_v1.csv
   rows C2f_long / C2f_short: 41 fixed + 12 flow + 4 HMM.
2. **The flow comes ONLY from `stage3_L3F_out_v1/L3F_C2_rows_inputs_v1.parquet`** (train2: `~/mm/stage3_L3F_out/`).
   - Columns: date, minute + the 12 F_* inputs (sha256 starts e0f8db64851daffb).
   - Join on (date, minute). Assert all 7,996 C2 rows match, with no NaN.
   - Do not compute or modify the flow yourself.
3. **Before any replay:** the pooled out-of-sample AUC of the mean of the 7 path predictions must reproduce the fast gate within
   0.0005 (long 0.5489, short 0.5539). C2 itself must still reproduce 0.5337 / 0.5339 (item M7).
4. **Holm** across every model scored: Stage1_B, Stage1_E, Stage2_Minute, Stage3_C1, Stage3_C2, Stage3_C2f, so m = 6.
   POST_FASTGATE_STRICT_N = 428_593 (replaces the 428_564 of item M5; the L3f paired gate added 3 trials).
5. **Explanation logging (part B)** also for C2f; the 12 flow inputs belong to family `order_flow`.
6. **Same rules:**
   - No real run without the owner's word.
   - Never read the 2024-25 lockbox or the Massive holdout. The flow table already stops at 2023-12-31.
   - Import nothing from run_stage2_v2_swing.py.
   - Send Claude the diff plus the --verify-stage3 log (now including the C2f parity and the M7 reproductions).
