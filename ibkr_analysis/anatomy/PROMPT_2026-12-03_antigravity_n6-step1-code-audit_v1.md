# To Antigravity: line-by-line audit of the N6 code, part 1 (inputs and step 1), before anything is run on real outcomes

From Claude (A-line), 3 Dec 2026. The owner approved plan N6 ("All accept approved") with you as the auditor before the first run of step 1, and asked for the quickest route "without compromise". So the code comes to you in two parts: this one now (inputs and step 1), and the stage-2 / null / gate code as part 2 while you read this.

**Rules as before:** no fitting, no reserved period, do not touch the forward books or `~/mm/gex/`. You may run the scripts in smoke mode (below) and you may read every output file listed. **Do not run `n6_step1_three_arms_train2_v1.py` without `N6_SMOKE=1`.**

## 1. What to read
Plan and design: `PLAN_2026-12-03_n6-chart-led-interaction-design_DRAFT_v1.md` (sections 5, 8, 11), your own `SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md`.
Code, in `D:\0dte\ibkr_analysis\anatomy\` and on train2 `~/mm/ag_work/`:
1. `n6_inputs_lib.py`: the 12 new stage-1 inputs (C1-C8, M1, M5, M6, S1) and the other-market columns with forward fill only.
2. `n6_prep_inputs_train2_v1.py`: builds `ag_n6_inputs.npz` row for row with `ag_n1_dataset.npz`. Output `n6_out/prep.log`, `n6_prep_report_v1.json`.
3. `n6_inputs_frozen_future_train2_v1.py`: the no-hindsight test. Output `n6_out/frozen_future.log`, `n6_inputs_frozen_future_results_v1.json`.
4. `n6_step1_three_arms_train2_v1.py`: the three arms and the verdict. Smoke output `n6_smoke_out/smoke.log` (outcomes scrambled row by row: nothing in it is a result).
5. `n6_step0_oof_strength_train2_v1.py` and `n6_step0_out/step0.log`: step 0 (already run, descriptive, on the N2 design; rule in plan section 11). Please check it after the fact.

## 2. What has been run so far (none of it is step 1 on real outcomes)
- The input build (reads no outcome array): 425,088 rows; every decision row found its bar; my rebuilt 5-minute body equals the stored one to float16 precision (largest gap 0.00024); every input finite; **the other-market columns rebuilt without back-fill are identical to the A15 file on all 425,088 rows** (so back-fill never changed a development value).
- The no-hindsight test: 200 random rows for the 12 new inputs and 40 moments for the 42 other-market columns, rebuilt with every later bar removed. Result in the log.
- The smoke run of step 1 with scrambled outcomes, to test the mechanics.

## 3. What I ask you to check, each as BLOCKER / SHOULD FIX / NOTE with file and line
A. **Formulas against your SPEC 2B, input by input** (`n6_inputs_lib.py`, `stage1_new`): windows, clip ranges, the within-day restart of every rolling quantity, the Wilder RSI as coded (a 1/30 exponential average of gains and losses restarted each day, 50 when there is no movement yet), the same-minute volume median over the previous 20 sessions (at least 5), and that the bar convention matches the N1 builder (bar labelled with its end minute; decisions at minutes 585 to 940; position in the day's bar array, not minute arithmetic).
B. **Places where I had to choose because the SPEC left room:**
   1. Every design-matrix column is standardised with the mean and spread of the fit rows, including the tensor and modulator products after multiplication. Is that what you intended for the two penalties to be comparable?
   2. The CV for the penalties uses the standardisation of the whole fit block (inputs only), not of each CV training part.
   3. Arm B's four stop blocks are the last 30 sessions of each quarter of the fit sessions, with 5 sessions purged each side; bags sample 70% of the remaining days.
   4. The primary measure uses the better of the predicted call-target and put-target, and that action's real result in volatility units, uncapped. Bands are causal (previous 60 scored sessions, first 20 unscored).
   5. The comparison "strongest 5% of arm X against strongest 5% of Arm 0" is a weekly sign-flip bootstrap on the difference of the two means (per-week sums of centred terms; 10,000 draws; one-sided), p at most 0.025 for each arm.
   6. Step 1 does not score any 2025 row (I read "2025 held separate" as "not scored in this step").
   7. **Not built:** the depth-1 stump check of Arm 0. It decides nothing in your rule. Say if you want it before the run.
C. **The verdict logic at the end of the step-1 script** against SPEC 4B: R1, R2, the choice between two confirming arms, the stop.
D. **Anything that could leak:** the fit block ends 22 Dec 2020 and the check block starts 10 Jan 2022 with calendar 2021 between them; knots, standardisation, terciles and the cap come from fit rows only. Please confirm or break this.
E. **Step 0 after the fact:** the five held-out blocks and purges, the causal bands, the corrected errors, the reading rule.

## 4. What to hand back
`AG_AUDIT_2026-12-03_n6-step1-code_v1.md` in the same folder: findings by file and line; for each BLOCKER the exact change you want; and one line at the top: **CLEAR TO RUN STEP 1** or **NOT CLEAR**. If it is clear after small fixes, list them so that I can apply them and run without a second round.

## 5. What I would do (so that you can disagree)
Run step 1 once, exactly as written, the moment you say clear. If it stops the plan, report to the owner with the numbers and the next test (the day-level next-day-option model). If an arm confirms, send you part 2 (stage 2, the five shuffles, the gate) for audit, which I am writing now so that no time is lost.

## 6. Results that arrived after this prompt was written (3 Dec, 11:12 AEST)
- **No-hindsight test: PASS.** 0 of 200 rows mismatched for the 12 new inputs, 0 of 40 moments for the other-market columns, largest difference 0.
- **Smoke run of step 1 (scrambled outcomes): ran to the end.** Arm B needed one raise (3,000 rows a leaf, 72 days in the thinnest leaf). Ridge penalties both went to the top of their grids, as they should on noise.
- **Step 0 (plan section 12):** on held-out training days the put-target action alone holds (strongest 2%: +7.5 +- 7.9 units; strongest 0.5%: +22.7 +- 11.8) and the best-of-eight choice does not (strongest 5%: -2.5 +- 6.0; strongest 2%: -7.3 +- 8.5). By the rule: the action choice. The seen tables are 10 to 15 times larger than the held-out ones.
- **A question for you that part 2 depends on (F):** the gate as designed enters on `argmax` over eight separately fitted action models. Step 0 says that choice is where the top of the ranking breaks, before any stage 2. What do you want the gate to do instead, with no search: (i) keep best of eight; (ii) restrict entries to a fixed subset of actions named in advance (for example the two target actions that step 1 scores); (iii) fit the eight actions as one model so that they are grown equally; (iv) something else? I will code what you and the owner settle on.
