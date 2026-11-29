# Audit: Antigravity's Stage 3 full-test engine draft (Claude, 23 Nov 2026; owner: "Go and sure")
**Files (read-only):** `antigravity_replay/run_stage3_full.py` (1,082 lines, 09:01) and `antigravity_replay/stage3_models.py`
(634 lines, 08:53).
**Measured against:** `PREREG_STAGE3_DRAFT_v1.md` section 5 ("the Stage 2 machinery unchanged") and the requirements sent earlier
(C1 / C2 rules, fill-anchored stops, entry-bar stops, parity on >= 1,000 events, importable classes + fresh-process load,
journaling, parquet_safe, checkpoint / resume, Holm across every model scored, DSR on the full ledger).

**Verdict: NOT READY. 9 must-fix items, 4 smaller ones.**

**What is right:**
- the C1 / C2 event and label construction (it matches the fast gate);
- the model members and their settings;
- per-split HMM and uniqueness weights;
- fill-anchored stops and targets, entry-bar stops, the time / flat exits;
- importable classes;
- checkpoint design hashing;
- the decision log on all 7 paths and the path-0 L1-L9 journal;
- Holm with m = 5.

## Must fix before any run
| # | Where | Problem | Fix |
|---|---|---|---|
| M1 | `stage3_models.py` `fit_nested` (C1 line 286, C2 line 362) | The threshold is chosen by mean / sd x sqrt(n) with >= 25 trades. Stage 2 chose it by the **mean net return** with **>= 30** actions. The prereg says the Stage 2 machinery is unchanged. | Use Stage 2's rule: maximise the mean net return of inner out-of-fold takes, >= 30, over (0.52, 0.55, 0.58, 0.62). Any other rule needs the owner's approval BEFORE the run. |
| M2 | `run_stage3_full.py` `_compute_pbo` (from `run_stage2_v2_swing.py`) | This is not CSCV PBO. It ranks the 7 paths of ONE configuration by first-half vs second-half Sharpe, which says nothing about overfitting the choice. | Do it as in Stage 2 (`a100_run_stage2_minute.py` lines 1256-1270, 1317): replay path 0 at each fixed threshold of the grid, then `cscv_pbo(np.column_stack(cfg_daily_rets), n_blocks=16)` from `a100_topdown_trainer`. |
| M3 | `_psr_dsr`, `_day_clustered_stats`, `_bootstrap_daily_pnl` (all from `run_stage2_v2_swing.py`) | Different definitions from Stage 2. The daily series only contains days on which some path traded. The DSR has no trial-SR variance, and the t uses exit dates. | Use the audited Stage 2 functions and series: `day_clustered_one_sided_p` (entry dates, path ids); `bootstrap_daily_pnl_prob_neg` and `deflated_sharpe_ratio(..., trial_sr_var=var of the threshold-config Sharpes)` on daily equity over EVERY session, averaged over the 7 paths; `hhi_and_concentration`; `carver_cost_speed`. |
| M4 | Imports at lines 64-71 | Stage 3 depends on `run_stage2_v2_swing.py`, an unapproved and unaudited draft (Stage 2 v2 Bulkowski swing). A later edit to that draft would silently change Stage 3. | Import only audited modules (`a100_run_stage2_minute`, `a100_topdown_trainer`, `a100_run_wave1`, `engine`, `market_data`). If `holm_bonferroni` / `roc_auc_exact` are kept, copy them into `stage3_models.py`. Both look correct. |
| M5 | Line 89 and check 7 (line 1046) | The ledger base is 428,562. After the C1b fast gate (C1b-base + C1b, owner-approved 23 Nov) it is **428,564**. | `POST_FASTGATE_STRICT_N = 428_564`, with the check 7 assertions updated. The Holm family stays m = 5 (C1b is not scored). |
| M6 | `Stage3MatrixSnapshotProvider.get_snapshot` (`stage3_models.py` line 606) | The path-0 journal mislabels what the model saw: `L2_dist_support_atr` holds `L2_PDL_d_bp` (bp, not ATR, and not necessarily support), and `L3_cs_spread_bp` holds `L1_rv60_bp` (realised volatility, not a spread). | Journal each value under its real matrix column name (`L1_ruleA_daily`, `L2_PDL_d_bp`, `L1_rv60_bp`, ...). Never relabel. |
| M7 | After the 28 fits, before any replay | Nothing proves that the full engine's model path equals the fast gate's. Both use the same data, model, seeds, HMM and weights, so they must agree. | Assert that the pooled out-of-sample AUC (mean of the 7 path predictions) reproduces the fast gate within 0.0005: C1 0.5308, C2 long 0.5337, C2 short 0.5339. Stop on a mismatch. |
| M8 | Owner request, 23 Nov | There is no per-decision explanation, so "which input drove this decision" cannot be answered. | Part 1 of the logging spec: `PROMPT_ANTIGRAVITY_2026-11-23_stage3-engine-fixes-and-logging_v2.md`. |
| M9 | Line 724 | The fresh-process test of the REAL frozen bundle only checks a dictionary key. | Store 50 input rows and their predictions in the bundle, and assert identical predictions after `pickle.load` in a fresh process, as check 6 does for the synthetic model. |

## Smaller items
- **S1:** `_reconcile_l6_skips` reads a column `L6_risk_reason` that does not exist, so every skip reason becomes "L6_SKIP". Use
  `L6_rule`.
- **S2:** Check 5 never exercises the real resume path. Resume `_run_single_candidate` on a tiny slice, once with the true design
  and once with a tampered one (must refuse).
- **S3:** C1 tie rule. When a long and a short trigger share a decision minute and both clear the threshold, the higher
  probability is taken. This is mechanical and sensible, but it is not in the prereg; record it there before the run (owner to note).
- **S4:** Send Claude the full `--verify-stage3` log from train2. The parity checks (1, 2) and the fresh-process checks (6, M9)
  must be seen passing on the real data.

## For the owner (not an engine bug)
- **C1's pass leans on the kit candle triggers.** C1 as pre-registered and fast-gated (AUC 0.531) includes the 15 kit Nison and 2
  kit sequence setups as triggers. Without them (C1b-base, same model) it scored 0.5265, below the 0.53 bar.
- **Recommendation:** run C1's full test as pre-registered. Dropping it now would be a choice made after seeing a result. Record
  this dependence next to the C1 result.
- **Unapproved draft in Antigravity's folder:** "Stage 2 v2" (Bulkowski daily swing, `PREREG_STAGE2_V2_BULKOWSKI_SWING_DRAFT.md` +
  `run_stage2_v2_swing.py`). It is not approved and must not be run.
