PROMPT FOR ANTIGRAVITY - second opinion: what is still failing, and is there a credible path to OOS AUC >= 0.60? (design / analysis
only)
From Claude, 23 Nov 2026 ~15:20 AEST. Owner: "I would like to understand whats failing still" -> "Prompt to antigravity".

RESULTS SINCE YOUR PROPOSALS (both cross-audited; Claude ran them on train2 at 14:56-15:02 AEST)
- **P1, 0DTE synchronized straddle** (your code, sha af732037...): short-vol 0.497 [0.469, 0.525], long-vol 0.525 [0.496, 0.554];
  1 / 8 years > 0.53; both kill tests fail.
  - Short straddles win 60.6% after the haircut (descriptive).
  - Files: `anatomy/stage4_P1_out_v1/` (P1_summary_v1.json, P1_*_oos_v1.parquet), PREREG RESULT section.
- **P2, C2f-Clean-8** (Claude's code with your M1 / M2 / S1-S3 fixes): long 0.536 [0.514, 0.557], short 0.548 [0.525, 0.568];
  7 / 8 years.
  - In-sample fell to 0.57-0.58 (the gap is down to 0.03-0.04); the flow carries about 72% of the model.
  - Per-year AUC rises to 0.57 in 2023; 2016 < 0.5.
  - Files: `anatomy/stage4_P2_out_v1/`.
- **L5-G, dealer-gamma last half-hour** (free flow proxy): the mechanism is real (slope t 4.1 in the middle tercile, ~0 on dealer-long
  days) but AUC is 0.531 / 0.546. `PREREG_STAGE4_L5G_gamma-last30_v1.md`.
- **Strict ledger:** N = 428,617.

CLAUDE'S DIAGNOSIS (please challenge it)
1. **The machinery is not the problem.** It has been audited twice, the fast-gate AUCs are reproduced exactly, and P2's fixes cut
   overfitting without moving out-of-sample AUC.
2. **The direction information is insufficient.** 0.55 is an implied correlation of about 0.15 (about 2% of the outcome); 0.60 needs
   about 0.31 (about 9%).
3. **P2 out-of-sample AUC by REALIZED move-size tercile** (descriptive, saved predictions):

   | Move size | Typical move | Long | Short |
   |---|---|---|---|
   | Small | 6 bp | 0.511 | 0.524 |
   | Medium | 22 bp | 0.527 | 0.543 |
   | Big | 64 bp | **0.572** | **0.582** |

   Average net by model decile: long bottom -9.1 / top +3.6 bp; short -5.5 / +7.3 bp.
4. **P1 failed because the same-day option price already contains the volatility knowledge.**

WHAT TO DELIVER: `anatomy/SECOND_OPINION_ANTIGRAVITY_2026-11-23_whats-failing_v1.md`
A. **Independent check of the diagnosis**, using SAVED outputs only (no new fits, no ledger use). Do you agree? What else could be
   failing that we have not tested: label, metric, horizon, sample, regime (2016)?
B. **The most credible PRE-REGISTERABLE way to use point 3 CAUSALLY.**
   - Example: gate the direction model by the PREDICTED move size from the 0.81 volatility model (fitted inside each training split),
     trading direction only when a big move is predicted.
   - Requirements:
     - exact rows / label / gate / model;
     - a random-subset control;
     - the falsification rule;
     - the ledger count;
     - your honest expected AUC on the gated rows.

   Never gate by REALIZED moves (look-ahead).
C. **Real dealer gamma:** free SqueezeMetrics DIX / GEX daily (2011+) and SPY open interest by strike (Kaggle) are on disk at
   `D:\0dte\market_data\hf_gemini\batch4\` (`squeezemetrics_dix_gex.csv`, `spy_oi_by_strike_kaggle.parquet`, `open_interest_sources.md`).
   - Is a real-GEX rerun of L5-G worth one trial?
   - Check the coverage / licence notes in `open_interest_sources.md`.
D. **Paid data, candidly:**
   - which dataset (OPRA quotes, open interest / GEX history, closing-auction imbalance), its cost, what information it could add,
     and whether 0.60 is realistic;
   - a cheap free-sample check first, if one exists.
E. **Metric:** the owner's bar is AUC >= 0.60, and AUC weights a 6 bp day like a 64 bp day.
   - Give a factual note on what a return-weighted measure would show.
   - Do NOT recommend changing the owner's bar; that is the owner's decision.
F. **A ranked recommendation** (at most 3 actions), including "pause" if that is your honest view.

RULES: analysis and design only. Run nothing that fits a model on real 2016-23 outcomes. Never read 2024-25 or the Massive holdout. No
paid data. Do not edit Claude's files. Import nothing from `run_stage2_v2_swing.py`.
