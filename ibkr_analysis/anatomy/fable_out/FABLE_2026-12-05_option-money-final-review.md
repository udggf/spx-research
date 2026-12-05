**FIX FIRST.** I found no proven leak in the code shown, but one input group is unverified, the rehearsals are stale, and a crash after the permission file is deleted would lose the saved result.

## BLOCKING

**B1. The look-ahead test covers only the 22 `om_add` columns.** It does not cover the builder's inputs, `u`, N6 or the thin zones. `om_add` with `OM_TRUNC=1` reads `u` and the builder columns from the unspoiled `om_v1`.
- Lines: `b = W.bars(r, 5)`; `q_ = searchsorted(fm, m, side="right") - 1; if q_ < 0 or m - fm[q_] > 5`; `U15 = px.U(15)`; `nx = n6[n6["m"] <= m]`.
- `lw_common` and the N6 scorer are not in this pack, so I cannot confirm their minute labels.
- The builder was first written for 5-minute decisions, where the label convention is harmless. It now decides every minute.
- Example: if `W.bars` labels a 5-minute bar by its first minute, then at m = 592 the code takes bar 591-595. RSI(6), NEW0, wick and rng then hold closes 3 minutes ahead on 4 of every 5 decisions. The `> 5` guard does not catch it.
- `u` divides 8 inputs and sets the thin-zone width. If `px.U(15)` uses the whole day or the whole sample, all of them are affected.
- Neither rehearsal nor the shuffled refits can detect this.
- Fix: run the same 22-day spoil through `om_build`, the N6 scorer and `om_ap`. Compare `u, rsi6, new0, wick, rng, mom5, cheap, n6_call, n6_put, thin_up, thin_dn` up to the cut.
- Minimum: confirm the day's first `W.bars(r,5)` label is 575 with close equal to the 1-minute close at 575; that `U(15)` uses only earlier minutes or days; and that N6's `m` is an END label.

**B2. The rehearsals are from before the last input change.** The `sha` assert will stop `MODE=real`. This is safe, because the permission file is still there. Rerun noise and planted, for `om` and for `omap`, after the fixes below, since they change the test file.

## SHOULD FIX

**S1. The result is saved only at the very end, after the permission is deleted.** After `os.remove`, the code runs `without_n6`, then 200 refits (my estimate is several hours), then `json.dump`. The `without_n6` branch runs only in real mode, so it has never been executed. A crash there leaves no `om_real.json` and no permission, and the air-pocket run cannot load `BASE`. Fix:
- Right after the first `print(json.dumps(o...))`, add `json.dump(o, open(os.path.join(OUT, f"{TAG}_{MODE}.json"), "w"), indent=1)`.
- Drop `if MODE == "real":` in front of the `without_n6` line, so both rehearsals exercise it.
- Run with output also written to a log file.

**S2. Half-days are inferred from the data, not the calendar.** The line is `transform("max") >= 890`. A full session with no at-the-money prints after 14:50 would be dropped whole, using knowledge of the afternoon. Fix: print the dropped dates from a rehearsal (dates are not results). They must be a subset of 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703. Or filter on that list.

**S3. `SHA` does not cover `lw_common.py`, `holdout_2021.py` or `om_ap_train2_v1.py` in the base run.** The test recomputes `CM` from `lw_common` for the exercise-value fill. Fix: add the files to the tuple.

## NOTE

- **Filter not in the plan:** `~(PR >= 0.05)` blocks plans under 5 cents of premium at the decision. It is not a leak. `feature_fraction` and `bagging_fraction` of 0.7 are also unwritten. Record both in an amendment before the run.
- **Shuffle rule is one count stricter than the plan:** `p = (1 + count) / 201 <= 0.05` allows 9 of 200; the plan's "5% of 200" allows 10. State that the code governs.
- **Reserved dates:** `om_add` and `om_ap` read `LC.data("SPY")` with no `holdout_2021.keep` of their own. Confirm `LC.data` drops reserved dates. Otherwise December 2021 prices sit in the EMA warm-up of the first January 2022 days.
- **The 6.5e-9 is not rounding.** It is the 250 EMA still carrying the spoiled day 40 sessions earlier (about 166 dollars x e^-24). It is harmless.
- **Air pockets:** "better than without" has no margin, so with no effect it is true about half the time. Read it only together with the 1% bound.

## Asked directly, nothing to fix

- **Threshold in the first 60 sessions:** threshold-level only. No test-year outcome enters. Scores on trained days are probably spread wider, so the cut starts too high and there are fewer trades in January to March. The shuffled refits have the same effect.
- **Walk-forward split:** all results are same-day, so 5 purged sessions are enough.
- **Y finite at trade time:** this does not drop losers. Y is missing only when the entry minute had no print; every exit is filled, at exercise value or better.
- **Trade simulation:** `free`, `EXIT`, the exercise-value fill and `at_5c` are right. The exercise-value fill is always pessimistic.
- **Put / call symmetry:** `SG` is complete. `rng, ivp, cheap, tleft, hold` are correctly outside it, and the thin swap is right.
- **Shuffled comparison:** fair to slightly strict. `min(mean, seed median)` lowers the bar the shuffles must reach. A single-seed null is like-for-like with the seed median. The shuffle keeps time-of-day, hold and drift effects, which is also strict.
- **Air-pocket code:** no leak. The whole-day low now only sets the array offset.