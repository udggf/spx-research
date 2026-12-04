# Antigravity: how should the candle wick test be fixed, or should it run at all?

The learned wick test failed its own rehearsal before any real outcome was read. Nothing has been run on real outcomes. Please decide independently what to do next. Any answer is fine, including "do not run it" or "ask a different question".

**The owner's words on what the model needs** (his words, not a rule to copy): "candle is an important part of momentumn especially wick size ... is there a way we get it to read candle wick, size and interpret the role of candle wicks across time across rsi and continuation?" and "it dont have to learn me i get things wrong but it needs those info". Rules must not be hardcoded; the model learns from data.

## Read first (train2 `~/mm/ag_work/`, same files in `D:\0dte\ibkr_analysis\anatomy\`)
- `PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md`, all of it; section 12 is the failed rehearsal.
- `lw_diag_oracle_train2_v1.py` and `lw_diag_power_train2_v1.py`: the two diagnostics behind section 12 (scrambled outcomes only).
- The code: `lw_common.py`, `lw_features_train2_v1.py`, `lw_train_train2_v1.py`, `lw_net_train2_v1.py`, `lw_gates_train2_v1.py`. Rehearsal outputs: `lw_out/oof_noise_*`, `oof_planted_*`, `oof_planted_shuf_*`, `gates_noise.json`, `gates_planted.json`, `gates_planted_shuf.json`.

## Do not open, so that your answer stays independent
- `fable_out/FABLE_2026-12-04_lw-test-fix.md` (and `~/fable/out/lwfix*`): another reviewer's answer to this question.
- Any result of the re-entry breakout test: `lw_out/px_results_v1.json`, `lw_out/px_real*`.

## Facts
- The N6 record is 907 entries, all in 2022 - 2025, averaging +9.0 cents after costs (standard error 6.7, SD 202). A round trip costs about 9 cents.
- The volatility unit u at SPY's push moments: median 60 cents since 2022, 36 cents in 2018 - 2020.
- One round of tree training (three rungs, six folds) takes 1.5 to 2 hours on train2. Networks read the planted wick effect much less well than the trees.

## Questions
1. Why did the rehearsal fail: the data, the models, the statistic, the size of the planted effect, or the question itself?
2. Should this test be fixed and run, replaced by a different test, or dropped? Judge it by whether a result could matter for trading SPY options at these costs.
3. If fixed: the exact replacement text for the preregistration (statistic, rows, thresholds, p-value method, replication conditions, rehearsals it must pass first, and what each outcome means), and the smallest true effect it would reliably detect, in u and in cents.
4. If replaced: where could candle wick information matter most for an option buyer, and what is the first test of it? Give the target, the inputs, the rows and the pass rule. Check the closed lines in the preregistration and `wm_out/` first so that nothing already failed is repeated.

## Rules
Read-only on existing files, jobs and crontabs. No `real` mode, and do not create `lw_out/REAL_RUN_ALLOWED`. Reserved dates stay closed: 2021, and 20 Nov 2025 - 2 Dec 2026; also `spy_bbo1s` and `~/mm/gex/`. If you need a run, use a copy in `~/mm/ag_work/ag_audit_tmp/`, `nice -n 10`, scrambled outcomes only.

## Output
Write `~/mm/ag_work/AG_DESIGN_2026-12-04_wick-test-redesign_v1.md`, starting with one line: FIX AND RUN, REPLACE, or DROP. Then reply with five lines the owner can read on a phone.
