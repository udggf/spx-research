**FIX FIRST.** I found no blocking bug in the four files shown, but two things must be closed before the run. Neither needs a change to a fingerprinted file, so the rehearsals stay valid.

## Blocking

**1. Most model inputs have never had a look-ahead test, and the shuffle rehearsal cannot catch a leaking input.**

- **Lines (`v3_test_train2_v1.py`):** `X[nm] = ...` (from `va_scores`), `X["b_move"]` (from `vb_scores`), `X["n6_own"]`, `X["vix_up"]` / `X["vix_dv"]`, and `risk_u` / `rawrisk_u`, which divide by `u = px.U(15)` from `lw_common`.
- **Gap:** the prereg requires a "look-ahead test of all inputs", but the test run covers only the setup builder. Its `cols` list in `su_build_train2_v1.py` does not even include `u`. I cannot see the code that produced the four score files or `lw_common`.
- **Example A (timing):** Amendment 3 fixed v3's own option-price input, which had used the entry minute's high. Step B's "move vs option price" may have the same fault. Take a setup at j = 44 where the last print is 1.20 and the high of bar mi = 45 is 1.40. If `b_pred` saw 1.40, it encodes the 17% entry slippage, which is the largest part of the outcome. The tree then learns to skip those setups and passes falsely.
- **Example B (in-sample stacking):** if the step A or step B model was fitted once over 2022-2025 and scored on the same dates, v3's 2023-2025 months are not out of sample. The "train2" naming makes this worth checking.
- **Fix:**
  1. For va, vb, n6 and vixd, write down the fit schedule. Every 2022-2025 score must come from a model fitted only on earlier dates with closed labels.
  2. Rerun each scorer with all SPY and option prices after the same two cuts multiplied by 1.37. Scores at or before the cut must be identical.
  3. In a one-off script outside the fingerprinted files, compare `px.U(15)[k, j]` clean against spoiled for all minutes before the cut. The difference must be 0.
  4. If everything is identical and the files are byte-unchanged, run. If a score file leaks, drop or rebuild that input and rerun both rehearsals.

**2. A crash burns the one run.**

- **Line (`v3_test_train2_v1.py`):** `open(os.path.join(OUT, "v3_real.started"), "w").write("started")`. This is written before anything is computed, and the gate then refuses any rerun.
- **Example:** the placebo loop reloads a compressed day file for every traded day in each of 1,000 draws, so it is long. A power cut or out-of-memory kill there leaves `v3_real.started` with no result and nothing seen. This contradicts Amendment 3 ("consumed only after the result is written").
- **Fix (no code change, since that would void the rehearsals):** add one sentence to the prereg now: "If the real run dies before `v3_real.json` exists and nothing was printed, delete `v3_real.started` and rerun the identical fingerprint once; logged." Send stdout to a log file so this can be proven.

## Checked and clean
- **Alignment:** the j / mi alignment is right everywhere: decision price and strike choice use bars up to mi = j, entry is at j + 1, exit at exit_j + 1, and the placebo uses the same rule.
- **Training:** the monthly split uses only earlier days, and results use unclipped values.
- **Selection and gates:** the first-2 and one-at-a-time rule, the year rule, the day-clustered bound and the empty-selection path all behave as written.
- **Fingerprint:** the gate checks the fingerprint before writing `v3_real.started`.

## Not blocking, but write down before the run
- **Months scored:** check `months_scored` in the rehearsal JSON. If it is 34 rather than 35, January 2023 is silently not traded, against the prereg's "Jan 2023 - Nov 2025". This happens if the first 2022 setup falls in February because the 20-day range needs 20 sessions in the new era.
- **Stale VIX:** the VIX file is named `pre20251103`. If it ends there, the VIX inputs for 3-19 Nov 2025 are stale (not look-ahead).