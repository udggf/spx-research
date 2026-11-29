# Re-audit: Stage 3 full engine after Antigravity's fixes (Claude, 23 Nov 2026 ~13:40 AEST)
**Files:**
- `antigravity_replay/run_stage3_full.py` (sha 9b721b32... models / b9fb5b63... runner);
- `antigravity_replay/stage3_models.py`;
- the diff `PATCH_STAGE3_FULL_AUDIT_FIXES_v2.diff` (2,069 lines);
- the log `verify_stage3_train2_v2.log` (9 / 9 PASS, 1,538 s).

The hashes match locally and on train2, as does the flow table (e0f8db64...).

**Verdict: PASS. Ready to launch on the owner's word, with the launch settings below.**

## Item by item
| Item | Finding |
|---|---|
| M1 threshold | Inner OOF mean net return, >= 30 takes (`STAGE3_MIN_INNER_TAKES = 30`), C1 and C2 / C2f. Matches Stage 2. |
| M2 PBO | Fixed-threshold path-0 replays over (0.52, 0.55, 0.58, 0.62) -> audited `cscv_pbo(n_blocks=16)`; `trial_sr_var` from those configs. |
| M3 statistics | Audited `day_clustered_one_sided_p` (entry dates, path ids), `bootstrap_daily_pnl_prob_neg`, `deflated_sharpe_ratio(trial_sr_var)`, `hhi_and_concentration`, `carver_cost_speed`. Daily equity over EVERY session, averaged over the 7 paths. Same as Stage 2. |
| M4 imports | Nothing from `run_stage2_v2_swing.py` (asserted in check 7). |
| M5 / Holm | Base 428,593 + 4 thresholds x candidates. Holm uses the audited Stage 2 function over Stage1_B, Stage1_E, Stage2_Minute + the candidates (m = 6). |
| M6 journal | The snapshot passes the real matrix / F_* names; nothing is relabelled. |
| M7 | A hard stop before any replay if the pooled OOS AUC differs from the fast gate by > 0.0005. The verify run reproduced all five AUCs with 0.0000 difference. |
| M8 / part B | Per split: the model + weights. Per path: explained tables (member probabilities, bases, 13 family sums, top 5 per member and head, trade fields). Path 0: the full per-input matrix. The B4 identity is ASSERTED on every row (`explain_batch`), with an observed max error <= 4.9e-15. |
| M9 | The frozen bundles carry 50 sample rows; fresh-process `pickle.load` parity is C1 0, C2 0, C2f 5.6e-17. |
| S1 | Skip reasons come from the `L6_rule` column. |
| S2 | The real resume path is tested: fresh == resumed, and a tampered design is refused. |
| C2f | Reads only the flow table (sha prefix checked, 7,996 rows, 0 NaN, max date <= 2023-12-31); the input order matches the CSV; parity check 2 passes. |
| Seal | Every loader cuts at 2023-12-31. |
| Verify suite | It did not score real outcomes beyond the already-known fast-gate AUCs. Check 5 replays a model trained on SYNTHETIC labels, which says nothing about the candidates. |

## Launch settings (not code changes)
- **Ledger:** add the trials run after addendum v3: the L3f robustness = 8. Launch with `--extra-ledger-trials 8`, so strict N =
  428,593 + 4 x 3 + 8 = 428,613.
- **C1 tie rule (S3):** recorded in `PREREG_STAGE3_DRAFT_v1.md` before the run. When a long and a short trigger share a decision
  minute and both clear the threshold, the higher probability is taken.
- **Command (train2, background, logged):**
  `cd ~/mm && nohup nice -n 10 ./venv/bin/python -u antigravity_replay/run_stage3_full.py --candidates C1 C2 C2f --mm-dir /home/replay/mm --out-dir /home/replay/mm/stage3_full_out --extra-ledger-trials 8 > stage3_full.log 2>&1 &`
- **Run time is uncertain:** the nested inner-fold fits and the 8,000-run random benchmarks dominate. The first candidate's
  timestamps will be used to estimate the rest; no ETA is given before then.
