# Antigravity Task 5 Pre-Registration (`ag_t5_prereg_v1.md`)

- **Clock time (Australia/Brisbane):** `2026-11-29 15:58:11 AEST`
- **Independence lock:** Written **before** running any Task 5 code and **before** opening Claude's Part A analysis/builder files (`botcheck_analysis_v1.py/.out`, `botcheck_data_v1.py`, `botcheck_swap*.py`, `pages/make_botcheck.py`, `pages/botcheck/`) or any Part B files (`PREREG_2026-11-29_location-gate-470_v1.md`, `location_gate_470_v1.py/.out`).
- **Real-trade permission:** The brief's permission line (`real-entry file may be read for Part B: ____ (YES / NO)`) was left **blank**. Per the brief's rule, Antigravity will **NOT** open or run anything reading `owner_real_trades_decompose_v1.csv`, `spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `moomoo_records\`, or `candle_shape_copy_v1.py`'s `# ---- examples` loader. Part B will be executed strictly as a **code & statistical review**.
- **Frozen / forbidden rules:** Never touch frozen bots (`FROZEN_2026-11-28_bot-*.json`), `s045-s079` answers, strategy files, or blind-test mapping.

---

## Part A: Independent Verification Plan (`ag_t5_recheck_v1.py` -> `ag_t5_results_v1.json`)

1. **A1 (Recompute claims from raw files):**
   - Load all 40 answers (`botcheck_answers/data/users/me/b000-b039.json`), moment charts (`botcheck_src/c0-c3.json`), and dates (`paper_bots/botcheck_key_LOCAL_ONLY.json`).
   - Recompute agree/disagree counts, confusion matrix (`bot_call` vs `owner_dir`), fast agrees (`secs < 20`), median seconds, and note themes.
   - Recompute wait-gate hold-rate lift (rule: `>= +15` percentage points and `>= 8` fired cases) for all 4 flags (`no solid candle`, `level in the way`, `chasing a stretch`, `against short frames`) across:
     - Variant 1: All 40, bot-trades only (`b007 = Hold`, `b010 = Hold`).
     - Variant 2: Excluding `edited_after_reveal` (`b007`, `b010`), bot-trades only.
     - Variant 3: `b007 = Buy` (per `also_ok: "buy"`), `b010 = Hold`, bot-trades only.
     - Variant 4: All 40 including bot-holds (checking exact wording of `PLAN_2026-11-29_bot-check-corrections_v1.md`).
     - Compute exact Fisher two-sided p-values for each flag to test statistical reliability.
   - Independently compute causal SPY 60m outcomes (entry = last 1m close `< t`, exit = last 1m close `< t + 60`) from SPY parquet data for: (a) all bot trades, (b) the bot trades where owner held, (c) owner's calls. Verify `botcheck_src` `next` prices match SPY parquet.
2. **A2 (Verify frozen v3 + v3.1 flags on all 40 moments, highlighting swapped `b000–b002` and `b011`):**
   - Recompute `v3(date, t)` (`bot_v3_owner_reads_v1.py`), `b5_of(date, t)` and `gate()` (`bot_v3_1_wait_gate_v1.py`), and frozen v3 prediction (`0.5 * knnP(k=5) + 0.5 * logP(lam=1.5, it=500)` trained on `FROZEN_2026-11-28_bot-v3.json`'s `train_X`, `train_y`).
   - Flag any mismatch in `call`, `conf` (to `0.01`), or `wait` flags between our recomputation, `botcheck_src` (`bot`), and `botcheck_answers` (`bot_call/bot_conf/bot_wait`).
3. **A3 (Freshness & zero chart look-ahead):**
   - Check date overlap of all 40 `botcheck_key` dates (including `b000–b002`, `b011`) against `replay_desk_key_v1.json` (`m000–m119`), `teachback_key_v1_LOCAL_ONLY.json` (`t000–t029`, plus any `r2` key file if present), and `spx_desk_key_LOCAL_ONLY.json` (`s000–s079`). (Audit 470-set exclusion via code review of `botcheck_data_v1.py` / `botcheck_swap*.py` in Step 4.)
   - Check every candle timestamp in `botcheck_src/c0-c3.json` (`m1`, `m15`, `m60`, `h4`, `dy`) to verify no candle contains data at or after `t` (and audit `pages/botcheck/` in Step 4 for pre-save rendering).
4. **A4 (Wait-gate robustness):** Decide whether any honest reading of 40 checks supports changing the wait gate.
5. **A5 (Stopping copy-bot work vs cheap zero-owner-time levers):** Evaluate Claude's recommendation using verified learning-curve evidence, the 40-moment SPY outcomes, and check whether frozen v3's confidence or agreement separates winners on these 40 moments.

---

## Part B: Code & Statistical Review Plan (Executed ONLY AFTER Part A results are written)

1. **B1:** Line-by-line diff of `location_gate_470_v1.py`'s flag logic against `ag_nison_recheck_v1.py` (`N1/N2/N3`); verify outcome causality (`close` of `t-1`).
2. **B2:** Audit bar-timestamp & entry-minute alignment (`moomoo` `time_key` = bar end vs start, `m > 570`, `m < t` vs `m <= t`) in `location_gate_470_v1.py` and the loader code (without reading any real-trade CSV).
3. **B3:** Audit the statistical inference (point permutation `p=0.65` vs day-clustered permutation, day bootstrap `39%`, `-1.5` pts on `n=372 / 121` days) to determine whether fixing the permutation to whole days could possibly change `FAIL`.
4. **B4:** Evaluate whether scoring real entries on SPY 60m instead of owner exits could plausibly flip `FAIL` to `PASS`, and state clearly what requires `YES` permission to verify directly.
