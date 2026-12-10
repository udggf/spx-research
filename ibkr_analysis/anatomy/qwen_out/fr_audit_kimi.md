## BLOCKING — do not read the judged result as valid

1. **Arm B has within-day look-ahead — `load_cands()`**
   - `du = C_.groupby("di")["u"].mean()` uses **all candidates that day**, including afternoon candidates, and assigns that day’s `u_rel` to every morning row. An afternoon volatility spike can therefore change a 09:40 prediction.
   - **Fix:** for each candidate, use its own causal `cd["u"]`; divide by a baseline computed only from the preceding 20 sessions. Do not use a full-day numerator.

2. **Future 5m ranges are used before 09:35 — `Day.U()`**
   - For `q < 0`, `np.nanmean(self.U5[:3])` includes `U5[2]`, calculated from the candle ending 09:45. Thus, while processing 09:31–09:34 bars, early 1m zigzags can depend on future ranges; those swings can later affect continuation references and arm B’s `t1`.
   - **Fix:** store the previous session’s U separately and use only that before the first complete 5m candle. If unavailable, return unavailable—never inspect `U5[:3]`.

3. **Arm A’s cut-off is calibrated on the wrong number of days — `calib()`**
   - `ndays = len(jobs)` counts only days present in `cands.parquet`; zero-candidate days disappear. Example: 500 training days, 400 with candidates and 1,200 trades gives code rate 3.0/day versus the required 2.4/day, selecting the wrong `c_A`.
   - **Fix:** run/include every eligible training day, including empty candidate lists, and divide by the total number of eligible training days.

4. **Arm B is not the preregistered model — `feats()` and `fit_B()`**
   - **Test count is absent:** two otherwise identical candidates with two and five tests receive identical feature vectors. Store the supporting zone’s test count and append it to `feats()`.
   - **The one-day embargo is a no-op:** for a fold trained through 2019-12-31, `di > max_training_di` automatically includes every 2020-Q1 validation day, including the first. Explicitly remove the boundary trading day—for example, drop the first validation trading day—before selecting lambda.

5. **Trades exit on levels that are not ceiling/floor zones — `ceilings_for()` and `manage()`**
   - `ceilings_for()` uses `zones_at()`, which also returns the last 5m swing extreme and day high/low. Example: with no ceiling zone, a call can hit the earlier day high, followed by a 5m close below it, and code exits `"ceiling"`; the written exit rule would not.
   - **Fix:** separate actual floor/ceiling zone records from swing/day levels. Only actual opposing zones should drive the ceiling/floor exit.

6. **Continuation candidates use the wrong tolerance and an extra restriction — `candidates_at()`**
   - Every reference uses `0.5 * u`, ignoring a zone’s frozen `tol`. Example: zone `tol=0.10`, current `0.5U=0.30`, close 0.20 beyond the edge: plan says continuation; code rejects it.
   - The additional `pc` “first close beyond” condition also rejects a candle merely because the previous candle was already beyond the reference; that condition is not in the plan.
   - **Fix:** carry each reference’s applicable tolerance—frozen zone tolerance for zones—and remove the first-cross condition unless separately preregistered.

7. **The contradiction/wait rule is implemented differently — `run_book()`**
   - It considers only candidates already above the entry cut-off and applies the tie rule even when both sides are on the **same** timeframe. Example with `c_A=.50`: call 1m `.50`, put 5m `.48` should wait (difference `.02`), but code enters; call/put both on 1m at `.60/.58` should not trigger the different-timeframe rule, but code waits.
   - **Fix:** evaluate the opposing-side/different-timeframe `.05` rule on the candidate stream before applying the entry cut-off, then apply the arm’s entry rule.

8. **The random-minute control receives different management — `real()`**
   - Actual trades pass candidates and `score_fn` into `manage()`, enabling opposite-candidate exits. Random controls call `manage(..., np.inf)` without candidates. A random trade therefore remains open through an opposite candidate that would have exited an actual trade, invalidating the required 3 bp comparison.
   - **Fix:** give random entries the same arm-specific candidate map, score function and cut-off, with only entry minute and fallback stop changed. Redraw invalid minutes so daily trade counts remain equal.

9. **The pre-run gate and look-ahead check do not enforce section 9 — driver, `checks()`, `real()`**
   - `MODE=real` never reads or validates the look-ahead, mirror, plant or fidelity results; it runs even if recorded checks failed.
   - `checks()` compares only a candidate tuple. It omits swings, zones, trend features, actions and arm B features, so neither look-ahead bug above is reliably tested.
   - **Fix:** abort `real()` unless every required check is present and passing. Extend look-ahead comparisons to all decision inputs, arm B features and actions; require plant recovery day-by-day rather than allowing an average over only the matched half to certify the check.

## MINOR

- **`Day.levels(tf=1)`:** at `qi=60`, `K[qi-60:qi+1]` contains 61 candles, not 60. This slightly changes 1m tolerance. Use `qi-59` when including the current candle, or explicitly use the preceding 60 excluding it.
- **`candidates_at()`:** `len(K) < 4` skips a valid three-candle 5m pattern at 09:45, delaying the earliest such candidate until 09:50. Three candles suffice for the stated lowest/highest-of-three test; the existing `p` guards handle the other requirements.
- **`World` / `Day.__init__()` era boundary:** on the first judged day, the “previous session” can be 2020-12-31, and continuous EMAs are likewise seeded across the 2020→2022 gap. Use the actual prior session if seed-only data is permitted; otherwise reset/report insufficient seed rather than silently using 2020 prices.
- **`stats()` / `real()` reporting:** `per_day` divides by days with trades—300 trades on 100 active days out of 1,000 judged days is reported as 3.0 rather than 0.3. Also missing are the required cut-off grid, 10/20-minute exits, per-day demeaned results, attempt/trend/background splits and paired arm comparison. Use all eligible days and add the prescribed report tables.

After these changes, regenerate `cands.parquet`, calibration and arm B artifacts, then rerun all checks before any judged output is read.