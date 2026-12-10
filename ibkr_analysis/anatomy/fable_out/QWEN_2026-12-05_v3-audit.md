## BLOCKING

**1. Option price input is the future entry fill.**
`v3_test`: `"prem_rel": E["atm_in_p"] / E["S"] * 100`. `atm_in_p` is the **high of minute j+1**, i.e. after the decision, and it is the denominator of `y = (out − in − fee)/in`. The tree sees the answer's own denominator.
Ex: two identical setups, one prints 1.00, one 1.40 in the next minute; the model learns "high prem_rel → bad" from a number nobody knows at j.
Fix: in `v3_data` store the last option print at or before the decision minute (`bars[i, mi0-1, close]`, walk back), use that for `prem_rel`.

**2. "Every setup" control is not every setup.**
`A = take(live)` — only month-scored rows, only >0-free, capped 2/day, one at a time. Amendment 2's −14% baseline is *all* setups.
Ex: a day with 6 setups contributes 2 to the baseline, and the 4 skipped are the ones the plan would have lost on.
Fix: `res["every_setup"] = stats(np.flatnonzero(np.isfinite(y)), y)` (all filled real setups, no `take`, no `live`).

**3. Placebo is not run through the model, and uses a different plan.**
`placebo_ret` keeps the model's chosen days/sides and only jitters the entry ±30 min; no refit, no selection, **no re-entry**, no 2-a-day/one-at-a-time after the jitter, and `np.nanmean` silently drops no-print draws while v3 counts them as −100%.
Ex: v3 picks a good day, placebo inherits that day for free; v3's re-entry gains have no placebo counterpart.
Fix: build placebo entry rows (random day/time, same module/side/risk rules), compute their returns with the same re-entry and missing-print rules, refit the same monthly tree on placebo outcomes, apply `take(pred>0)`, then take p95 of 1000.

**4. Crash when a traded set is empty.**
`stats`: `W = g.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), ...)` runs before the `if n` guard → `ZeroDivisionError` when `idx` is empty.
Ex: noise rehearsal where no prediction exceeds 0, or `shown_calls_puts` with no puts.
Fix: `if n == 0: return dict(n=0, mean=np.nan, lb5=np.nan, by_year=..., best5_share=None)` at the top of `stats`.

**5. Rehearsals are not the real test.**
`NP = 1000 if MODE == "real" else 100` (p95 of 100 ≠ p95 of 1000), and `if MODE == "real": res["shown_..."]` skips the whole reporting block that contains the empty-side `stats` call.
Ex: planted passes, real then dies on an empty put bucket after the permission token was deleted.
Fix: `NP = 1000` always; run the `shown_*` block in all modes.

**6. "ATM" is one-sided in the money.**
`v3_opt.pick`: `good = idx[(side*(tgt-K) >= 0) & (side*(tgt-K) <= 0.003*S)]` forces calls K≤S and puts K≥S, up to 0.3% ITM (≈$1.50 on SPY 500). Prereg says at the money; 1% ITM is a separate reported variant.
Ex: S=500.20, strikes 499/500/501 → picks 500 call only if printed, never 501; ITM options carry a smaller relative minute range, so the pessimistic fill is systematically kinder.
Fix: for `itm=0`, `cand = idx` and `argmin(|K − S|)` (either side).

**7. `SU_TRUNC` cannot see the option-price look-ahead.**
The truncation test only spoils SPY bars and only compares setup columns; `v3_data`/`v3_test` have no cut mode, so bug 1 passes the look-ahead rehearsal.
Fix: add the same cut to `v3_data` (spoil option bars with `mi > TM−570`) and compare `atm_in_p`, `prem_rel`, and every X column for events before the cut.

## MINOR

**8. Year gate passes with a missing year.** `npos == 2 and min(finite yrs) > -0.02` is true when 2025 has zero trades. Fix: require `all(np.isfinite(x) for x in yrs)` first.

**9. Setup universe selected on next-minute data.** `pick` needs a print at `mi0=j+1`, and `f_in[0] < 0.60` uses that minute's high. Fix: choose strike and apply the price floor from the last print ≤ j; log the skip.

**10. Open module misses 09:40.** `range(1, 9)` → decisions 09:32–09:39; prereg says 09:31–09:40. Fix: `range(1, 10)`.

**11. Day module runs to 14:35.** `range(14, 300, 5)` → last j=299, m=870 = 14:35, past the prereg's 14:30. Fix: `range(14, 295, 5)`.

**12. `SU_TRUNC` compares saved rows by `m`, not `j`.** After fix 10/11 the same minute can exist in both modules with different j; the merge on `["di","m","fake","module"]` then mismatches. Fix: key on `j`.

**13. Re-entry return uses the first premium as denominator.** `rec["atm_ret_p_20"] = pnl_p / f_in[0]` with `pnl_p` including the second trade. Ex: in 1.00, re-entry in 0.40 → the re-entry's ±% is scaled by 1.00. Fix: divide each leg by its own entry and average, or state the convention.

**14. Reported variants reuse the 20-minute trade list.** `shown_time60` uses `T` from `take` with `exit_j_20`; the 60-minute plan has different free times. Fix: rebuild `take` with `exit_j_60`/`re_exit_j_60`.

**15. Placebo cache key rounds risk.** `key = (d, j, sd, round(rk, 2))` but `rk` is used unrounded → 1.001 and 1.004 share a value. Fix: key on `round(rk, 6)`.

**16. `min_data_in_leaf` can exceed `num_leaves` capacity.** `max(20, int(0.05*len(tr)))` with ~10k training rows gives 500; depth 2 may then produce a constant model. Fix: `min(… , len(tr)//8)` or raise `num_leaves` — and log leaf counts.

**17. Permission hash omits model inputs.** `SHA` covers scripts, `su_events`, `v3_fills`, `vixd_scores` but not `va_scores`, `vb_scores`, `n6_wf_scores_v1`, or `su_out/opt/*.npz`. Fix: add them.

**18. Token burned on a crash.** `os.remove(V3_RUN_ALLOWED)` happens before any computation; a mid-run exception leaves no result and no permission. Fix: write `v3_real.json` with `status="started"` first, delete the token after a successful write.

**19. `assert` for permission.** `python -O` strips all of it. Fix: explicit `if …: raise SystemExit`.

**20. Duplicate-index lookups.** `VB.set_index(["di","m"])["b_pred"].get(...)` and `E["di"].map(VD["p_up5"])` raise or return a Series if those parquets have repeated keys (seeds/scales). Fix: `groupby(...).mean()` / `drop_duplicates` before indexing, as done for VA.

**21. Bootstrap clusters are 5 sessions, not days.** `map(kpos) // 5`; prereg says day-clustered. Fix: use the day index itself (or state the block choice in the prereg).