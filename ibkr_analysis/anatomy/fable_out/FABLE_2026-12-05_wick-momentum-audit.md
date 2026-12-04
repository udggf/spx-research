[fable] thread wxaudit | input 19454 tokens | this call up to about $2.59 | spent $36.05 of $199.00 cap
`FIX BEFORE RUN: (B1) nothing separates wick × momentum from any other wick effect; (B2) no no-wick reference and no real-outcome placebo; (B3) guards do not enforce the prereg; (B4) X2 has no control and its label code first runs on real outcomes`

I traced both scripts by reading; nothing was run. I could not see `lw_columns.json`, `lw_mirror_map.json` or `wm_lib`, so points about column contents are marked "check".

## Blocking

**B1. J vs A measures "wicks used non-additively with any other column", not wick × momentum.** (prereg Question and Reading; `IC` in wx_train)
- The constraint itself is right: the root column sits on every branch, so each tree in A is all-REST or all-wick, and A = f(rest) + g(wicks).
- J can still win with no wick × momentum effect:
  - Wick × a scaling column: forming-bar wick × minutes into the bar, wick × volatility, or wick ÷ range (range is in B1).
  - A plain wick effect whose size differs by symbol, era or time of day. A fits one wick curve on all rows of 15 symbols but is scored only on SPY push rows; J can tailor it through REST.
  - A plain additive wick effect that A under-fits. In A a wick must win the root of a whole tree against every REST column; in J it can enter at any depth. With the 100-tree floor A may hold few wick trees. This is possible, not shown.
- Neither control tests this: `planted_b0` has no wick effect at all, and wx_train's assert refuses LW's `planted` mode.
- Fix:
  1. Allow `planted` (LW's additive ±0.15u wick effect) and register that C(J, A) must give p > 0.05.
  2. Add arm M with `[[REST idx], [WICK idx + REST idx not in MOM]]`, where MOM is a list of momentum column names written into the prereg. Overlapping groups are legal in LightGBM; wick and momentum then never share a branch. The primary statistic becomes C(J, M). Without M, change the claim to "wicks combined with some other input".
  3. Add one plant of wick × a non-momentum column (the same plant keyed on a volatility column instead of `b0_rsi15`); C(J, M) must not pass.

**B2. No no-wick reference, no real-outcome placebo.** (wx_gates; prereg Pass)
- J's columns are a subset of LW's B2, and A contains LW's B1. With enough data C(J, A) ≤ C(B2, B1). This test runs only after LW fails. If W-tree failed on C, a WX pass can come only from luck or from A being worse than B1.
- Case: LW gives C(B2, B1) = 0.0001. A's wick-only trees fit noise, so C(J, A) = 0.0010 with p = 0.003. It is read as "interaction" but is really A being damaged.
- Fix:
  - Use R = LW's `oof_<mode>_folds_B1.parquet` (the same model as a REST-only arm); train R anew for the path label.
  - Report C(J, R) and C(A, R). Pass also needs C(J, R) > 0 with p < 0.05. If C(A, R) < 0 with p < 0.05, report "unusable".
  - Restore LW's placebo, which WX dropped: run both arms with `--placebo b2` in the exec'd argv (wicks from other days; tag the file names). On real outcomes C(J_pl, A_pl) must give p > 0.05. Scrambled controls cannot see artefacts that need real outcomes with real REST structure.

**B3. Guards do not do what the prereg says.** (wx_train `WX_RUN_ALLOWED` line and the `pass` replacement; wx_gates line 6)
- The only gate is a hand-made file; no code checks that the controls ran or behaved.
- LW's `REAL_RUN_ALLOWED` check is replaced by `pass`, so WX real can run before LW real, though the prereg says "if LW fails".
- `ARMS` lets A and J be trained by different code versions, and wx_gates does not notice.
- Case: the planted_x A file predates a fix and J is from after it; the control "passes", the flag file is touched, X1 is read.
- Fix:
  - In real mode both scripts load the control JSONs and assert the registered bars.
  - Assert `gates_real.json` exists and W-tree `pass` is not True.
  - Write the sha256 of wx_train, lw_train, lw_common and `lw_columns.json` into each oof JSON.
  - wx_gates asserts equal hashes and that `J["y"]` equals `A["y"]`.

**B4. X2 is unverified.** (path block, wx_train)
- `if LABEL == "path": assert MODE == "real"` means the block cannot be rehearsed, and X2 has no power or false-alarm control.
- The 0.0009 bar is in X1's units. A 0.15u drift shifts the X2 label mean by only about 0.07, so the same plant gives about a quarter of the C.
- Missing minutes: NaN highs and lows count as "not reached", and the close at m+16 is not required (X1 requires it). Case: on a half-day, a row at 12:50 is dropped by X1 but labelled by X2 from 9 minutes.
- The indexes are otherwise correct: entry is the close of m+1, the window is minutes m+2 to m+16, the barrier is ±0.5·u15 at m, first touch wins, ties and neither give 0.
- Fix (or declare X2 "reported, cannot pass"):
  - Allow path in control modes: compute it, then apply the same day map (`G["perm"]`).
  - Plant by setting y to the planted sign with probability 0.08 on planted rows, and register its own bars.
  - Set NaN unless `CM[d_, jj+16]` is finite and at least 13 of the 15 minutes have highs and lows.

## Not blocking, but fix

**N1. REST already holds wick information (check).**
- B1 has bodies and ranges, and uw + lw = range − |body|. B0 has distance to the 6-bar high/low; on an up-push bar that set the high, `b0_dist_hi` is that bar's upper wick.
- Case: "long rejection wick on the push bar plus stretched RSI gives reversal" is fitted by both arms. C ≈ 0 and it is read as "no combination".
- The outer half of planted_x (|rsi| beyond the threshold) depends only on "any big wick", so it sits partly in the same hole.
- Fix: report the out-of-fold R² of `b2_m5_0_uw/lw` predicted from REST on SPY push rows. Write into Reading that a fail covers only what the 66 columns add beyond REST. Optional arm: REST from the closes-only build (`lw_out_co`).
- Other ways a real effect can hide:
  - It lives in the left-out mixed columns.
  - It is SPY-only and vetoed by the R7 sign condition.
  - It is one-sided: mirroring halves it, so C falls to a quarter.

**N2. Column groups rest on name endings.** (WICK line)
- Only `b2_cp` is excluded by name, and `len == 66` checks the count, not which columns. Case: a `b2_5_..._uw` column in WICK hands A a ready-made wick × momentum term.
- The mirror assert checks that the partner is in CS, not in the same group.
- Fix: exclude all four prefixes explicitly; assert mirror partners stay in their group; assert `b2_m5_0_uw/lw` in WICK and `b0_rsi15` in REST; save and print the 66 names.

**N3. The constraint is never checked in the fitted trees.**
- Fix: wrap `G["lgb"].train`. For A, assert each tree's split columns lie in one group (`trees_to_dataframe`). Log the number of wick-only trees in A and of mixed trees in J. That count also settles the under-fit question in B1.

**N4. NaN in the pass rule.** (wx_gates `o["pass"]`)
- `min(a, b, nan)` returns `min(a, b)`, so a NaN `C_R7` passes silently.
- Fix: `all(np.isfinite(v) and v > 0 for v in (...))`; add `n_R7` and assert it is > 0.

**N5. LW's trip-wires are dropped.**
- Scrambled controls cannot see look-ahead, and forming-bar wicks are the likeliest place for it.
- Fix: compute r2(J) and r2(A) as LW does and hold a pass if either exceeds 0.005.

## Controls and bars

- **planted_x (power)** shows J can find a large, common, step-shaped effect in one wick pair × rsi15. It misses:
  - Smaller effects. With q the planted share of push rows, perfect recovery gives C ≈ 0.0225·q; a 0.05u effect gives at most one ninth of that.
  - Other wick columns, graded effects, and crossover effects with no main-effect foothold. Check the logged "stretched share, all rows": away from 0.5, training contains an additive wick effect of 0.15·|1 − 2·share|.
  - Anything already in REST (N1), and X2.
  - Fix: require the full pass rule (era and R7 signs too), and add a 0.08u run so a fail can state a floor.
- **planted_b0 (false alarm)** shows the statistic does not turn an imperfectly fitted baseline effect into C > 0. It misses:
  - Every wick effect without interaction (B1) and anything needing real outcomes (B2).
  - It is one draw; p > 0.05 passes easily under a moderate bias.
  - Fix: also require C ≤ 0.00045. Report it if p > 0.95, because J is then handicapped and a fail is weaker. Run 3 more day-permutation seeds if affordable.
- **Bars:**
  - C ≥ 0.0009 equals 0.03u on all rows, or 0.15u on 4% fully recovered.
  - With p < 0.005 for two tests and the sign checks, that is reasonable for X1; it is not calibrated for X2.
  - Register the noise run too: bootstrap SD ≤ 0.00036 (LW's rule), else "underpowered".

## What matches the prereg

- **Inputs and constraints:** REST = B0 + B1, the constraint indexes follow CS order, and J is unconstrained.
- **Fit:** the six folds with a 20-session purge, 15 training symbols, mirroring, and the same seeds in both arms.
- **Statistic:** X1's label, `cvals(spy, J, A)` orientation, `boot_c` with the same seed and blocks, and the era and R7 subsets.
- **Crash risk:** I found no crash in the rehearsed paths; the only unrehearsed code is the path block (B4).

[fable] claude-fable-5-2 | stop end_turn | in 4 (+19450 cache write, 0 cache read) out 71090 | $3.0381 | total $39.09 of $199.00 | saved /home/replay/fable/out/wxaudit_01.md
