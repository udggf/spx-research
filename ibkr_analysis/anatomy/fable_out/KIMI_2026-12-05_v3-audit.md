## BLOCKING

1. **The model uses a future option price.**  
   Line: `"prem_rel": E["atm_in_p"] / E["S"] * 100`. `atm_in_p` is the high of the entry minute. Example: a 10:00 setup uses the 10:00–10:01 high to decide whether to enter during that same minute. **Fix:** remove this input, or use only a price already observable at the SPY decision; keep the entry bar solely for execution and outcomes.

2. **Risk clipping moves the stop away from the wick tip.**  
   Lines: `risk_c = float(np.clip(risk, 0.25, 1.50)); stop = S - side * risk_c`. Example: with `S=500`, wick tip `497`, the written stop is about `496.97`; the code uses `498.50` and also changes the target. **Fix:** keep `stop = tip - side * 0.03`, calculate raw risk from that stop, and use raw risk for the 1.5R target. Do the same for re-entry and placebos.

3. **Delayed fills can produce impossible trade ordering.**  
   Lines: `g_in = fill(..., True)` and `g_out = fill(..., lag=5)`. Example: a re-entry signal at `j=50` can exit SPY at `51`; its option exit print can be minute `52`, while its delayed entry print is minute `54`. The code then sells before buying. **Fix:** use `lag=0` for the written next-minute fills and log missing prints. If lags are retained, save actual fill minutes and require entry before exit, and the first exit before re-entry.

4. **“One at a time” ignores delayed option exits.**  
   Line: `free = max(E.at[i, "exit_j_20"], ...)` uses SPY exits only. Example: SPY exits at `j=30`, but the option exit is found at option minute `36`; a new setup at `j=31` is accepted and enters at minute `32`. **Fix:** store actual option entry/exit minutes, including re-entry, and accept a new setup only when its entry minute is after the previous position’s final option exit minute.

5. **Strike selection uses future prints and can leave the ATM rule.**  
   Lines: `idx = ... np.isfinite(Z["bars"][:, mi, 1])` and `cand = good if len(good) else idx`. Example: the strike chosen at the decision has no entry-minute print, so the code retrospectively chooses another strike that did print; if none is in the band, even a far-ITM contract can be labelled ATM. **Fix:** choose the strike from the contract universe known at the decision, then test that chosen contract for a print. Log/skip if none satisfies the declared strike rule.

6. **An unwritten premium filter removes trades.**  
   Line: `if f_in is None or f_in[0] < 0.60: ... "no_fill_or_cheap"`. Example: a valid 50-cent ATM option is excluded although the plan has no 60-cent minimum. This also changes the training sample and benchmarks. **Fix:** remove the price filter, or add it by amendment before the run and apply it everywhere.

7. **Missing exits are silently converted into total losses.**  
   Line: `pnl_p = ... if f_out else -f_in[0]`. This is neither the written next-minute fill nor merely “missing prints logged”; re-entry entry/exit failures are not fully logged either. **Fix:** apply one declared missing-print rule consistently, log every affected leg, and do not invent a `-100%` exit without an amendment.

8. **The tree is not trained on the actual net result.**  
   Line: `yc = np.clip(y, -1, 3)`. Example: a setup losing 180% of the initial premium after two legs is trained as `-100%`; a 400% winner becomes 300%. Predictions and the selected setups can change. **Fix:** train on `y` directly.

9. **The monthly refit is not “all earlier setups, at least 12 months.”**  
   Lines: `tr = np.flatnonzero(dpos < start - 5)` and `if len(tr) < 200`. The first line discards five recent sessions without a written embargo; the second allows 200 rows from much less than 12 months. **Fix:** use `dpos < start` and explicitly require at least 12 months of training history.

10. **The code takes the first two setups, not the best two.**  
    Line: `T = take(live & (pred > 0))`, with `take()` scanning chronologically. Example: predictions `.02, .03, .20` for three compatible setups produce trades on the first two. **Fix:** implement the written best-two rule with non-overlap, or amend “best” to “first” before the run.

11. **The “every setup” control does not take every setup.**  
    Line: `A = take(live)`. It applies the two-a-day and non-overlap filters. Example: the third valid setup on a day is absent from the control mean, changing the three-point gate. **Fix:** calculate this control over all scored eligible setups, without `take()`.

12. **The placebos do not run the same plan.**  
    Lines: `placebo_ret()` and `v = ((fo[0] - fi[0] - FEE) ...)`. They omit re-entry and calculate each replacement independently, so two random replacements on one day can overlap and both be counted. **Fix:** run the common stop/target/time/re-entry logic, including both option legs, then enforce the same daily non-overlap and two-position rules within each placebo draw.

13. **Some placebo entries fall outside the 30-minute window.**  
    Line: `j = j - (j - 14) % 5`. Example: with `j0=45`, the window starts at `15`; drawing `15` rounds down to `14`, which is 31 minutes before the original entry. **Fix:** draw directly from valid module-aligned indices inside `[lo, hi]`.

14. **The lower bound is not day-clustered as registered.**  
    Line: `blk = (...map(kpos) // 5)`. This resamples arbitrary five-session blocks; the daily sum `d` is calculated and never used. **Fix:** cluster by `di`, calculate returns and trade counts per day, resample days, and take the 5th percentile of those trade-weighted means.

15. **The rehearsals do not preserve the outcomes’ overall level.**  
    Line: `y[i] = src[int(rng.integers(len(src)))]` samples with replacement, with source-day outcomes reused according to target-day setup counts. A high-return source day can therefore be copied into many more setups. **Fix:** permute outcomes within each year without replacement, subject to moving them across days, so the year’s outcome multiset and mean remain exactly unchanged; rerun both rehearsals.

16. **An empty selection crashes instead of producing a failed result.**  
    Line: `W = g.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), ...)`. If no setup is traded, `len(ub)==0`, causing division by zero. The permission token has already been deleted. **Fix:** return an empty statistics record before bootstrapping, make all gates fail cleanly, and write the JSON atomically. Consume the permission only after successful output, or record a crashed attempt explicitly.

17. **The rehearsal hash does not cover everything that can change the real result.**  
    Line: the `SHA = {...}` tuple omits the A/B/N6 score files, `lw_common`, SPY inputs, and option caches used by placebos. Example: changing `va_scores.parquet` after both rehearsals changes real predictions while the rehearsal check still passes. **Fix:** include every result-changing script, score file, and data/cache manifest in the hash checked against both rehearsals.

18. **A missing trading year can satisfy the year gate.**  
    Line: `npos == 2 or ... min(x for x in yrs if np.isfinite(x))`. Example: positive 2023 and 2024, but no 2025 trades, gives `npos=2`; the missing year is ignored and the check can pass. **Fix:** require all three yearly means to be finite before applying the three-year/two-of-three rule.

## MINOR

19. **The open module omits the final possible trigger.**  
    Line: `range(1, 9)` ends at `j=8` (09:39). A touch during 09:38–09:39 followed by a push during 09:39–09:40 is omitted despite the written window ending at 09:40. **Fix:** use `range(1, 10)`, or amend the stated window.

20. **The 60-minute report reuses 20-minute position selection.**  
    Line: `("time60", "atm_ret_p_60")` is evaluated on the same `T`. Two trades can be non-overlapping under 20-minute exits but overlap under 60-minute exits. **Fix:** construct the 60-minute report’s selection using `exit_j_60` and `re_exit_j_60`.

21. **The look-ahead rehearsal does not test all model inputs.**  
    Line: the truncation test’s `cols = [...]` covers only part of the setup file; it never checks `prem_rel`, volume, A/B/N6, or step V joins. **Fix:** run truncation through the complete feature-building pipeline and compare every pre-cut `X` column, not only selected setup columns.