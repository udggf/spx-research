[fable] thread lwamend | input 28100 tokens | this call up to about $2.68 | spent $27.81 of $199.00 cap
`FIX BEFORE RUN:` (B1) C can pass under "extra columns add nothing" when the smaller model is noisy, and no rehearsal covers that case; (B2) g from other folds puts an outcome-free term into C, and the noise result p = 1.00 is unexplained; (B3) `information_only` is set without the rebuilt-highs-and-lows run; (B4) preflight accepts stale or unfinished rehearsals; (B5) three readings in section 15 overstate.

Not audited, because not supplied: `lw_dry_train2_v1.py` (truncation test), `wm_lib.py`, the feature builder. The sizes below are my estimates from stated assumptions, not runs.

## Blocking

**B1. Statistic C (`cvals`, section 15): the null is not "the extra columns add nothing".**
- **Right:** the sign, the one-sided p, the blocks and the threshold are as registered. If s_small were the true conditional mean, E[C] = 0 for any larger model.
- **Wrong:** C tests "B2's score adds nothing to B1's score". Write y = f + e, s_small = a·f + n_s, s_big = b·f + n_b, where f is the true baseline effect, n is fit error and F = E[f²]. With nothing in the extra columns, E[C] = F·(b·var(n_s) − a·cov(n_s, n_b)) / (a²F + var(n_s)).
- **Consequence:** this is zero only if B1 has no fit error, or B2's error is B1's plus independent noise. If B2 is a second, partly different fit of the same baseline effect, E[C] > 0. Different columns, feature_fraction 0.5 and different stopping points make it one.
- **Case:** a baseline effect just large enough for (1), G(B1) ≈ −0.10u, no wick information, and 25% of B1's fit error not shared by B2. E[C] is then about 0.0002 if B1's score is 80% signal and about 0.0008 if it is 50% signal. With a bootstrap SD near 0.0005 (the planted run implies no more), (2) fires roughly 3% to 25% of the time instead of 1%. (1) holds by assumption and every sign check in (3) carries the same bias.
- **Why the rehearsals miss it:** `planted_b0` and both shuffles use a clean step that B0 fits almost exactly, so the bias is near zero. Noise has F = 0.
- **Fix:**
  1. Add a placebo arm to the real run. Train B2 with its B2-only columns day-shuffled (the `planted_shuf` block, real outcomes); for C-tree use the `planted_shuf_b12` block. Add to (2): mean(c − c_placebo) > 0 on the same block draws, one-sided p < 0.05. This can only remove passes.
  2. Code it as a flag, not a new MODE. The outcome scramble runs on `MODE != "real"`, so a mode named `real_shuf` would be scrambled silently.
  3. Rehearse the placebo arm now on the existing planted and planted_shuf files (no training).
  4. Add one control in the bad regime: a weak graded effect on B0 inputs only, e.g. `Y -= 0.03*clip(b0_dist_lo - b0_dist_hi, -3, 3)`. Both tests and the placebo difference must show p > 0.05.
  5. Print `gam` from the noise run. Scores there are pure fit error, so 1 − gam is the unshared share assumed above.

**B2. `cvals`: g from the other folds.**
- **Wrong:** C = mean[y·r] − mean[s_small·r], with r = s_big − g·s_small. With g from the same rows the second term is exactly zero. With g from other folds it is not; it contains no outcome, can take either sign, and the bootstrap treats it as signal. Expected C under the null becomes (slope − 1) × that term, where slope is B1's calibration slope.
- **Case:** one fold (2020 is the candidate) holds five times the score variance and loads 1.3 against 0.6 elsewhere. At a score RMS of 0.045 the term is about 0.0005. A baseline shrunk to slope 1.5, which is usual after early stopping, turns that into +0.00025 on C: a quarter of the threshold with no outcome behind it.
- **Symptom:** the noise run's p = 1.00 means C sits at least 2.6 bootstrap SDs below zero. That is a 0.5% event for a centred statistic, yet it is recorded as "passing". It is either this term or a bootstrap SD that is too small, and the second would make real p-values too generous.
- **Fix:**
  1. In the `gam` line use the fold's own rows (`i`, not `o`). It still uses scores only, never y. Change that one line in section 15.
  2. First print mean[s_small·r] with the current code on the noise files.
  3. On the noise files, shuffle whole days of y within fold 2,000 times with scores fixed. The SD of C must match `null_sd_C`; if the bootstrap SD is clearly smaller, do not run on it.
  4. Rerun the gates on all rehearsal modes (minutes, no training) and write the new figures.

**B3. `test`: `information_only` ignores the rebuilt-highs-and-lows run.**
- **Wrong:** the code sets `cond2 and part and not cond1`. Section 15 requires (2) and all of (3). `lw_need` schedules the retrain only when `pass is None`, which never happens when (1) fails.
- **Case:** W-tree has G = −0.08, C = 0.0015, p = 0.002 and positive subsets. The JSON says "information only" and the rebuilt run was never made. If the files exist from another pair and C_co < 0, it still says True.
- **Fix:** set `need_co = cond2 and part and "C_co" not in o`. Make `lw_need` also act on `need_co`. Set `information_only = cond2 and cond3 and not cond1`, and None while pending. Apply the trip-wires to it too.

**B4. `lw_preflight_train2_v1.py` can pass when it should not.**
- **Stale results:** nothing ties `gates_*.json` to the current code. If the gates script is edited after this audit and `REAL_RUN_ALLOWED` is touched, the old rehearsal files still pass. Fix: assert every rehearsal JSON is newer than every `lw_*.py`; better, store the script's sha256 in the JSON and compare.
- **Unfinished rehearsals:** completion of `lw_chain4.sh` and of the noise rehearsal of chain 3 is never checked. A crash in the `--co` branch leaves an earlier `gates_noise.json` in place. Fix: assert the logs end in `CHAIN4_END` and `CHAIN3_END noise`, are newer than the code, and that noise S-tree has `C_co`.
- **Wrong timestamp:** `built` is the oldest feature file. "Truncation newer than the features" and `built < ok` need the newest. Features rebuilt for one symbol after the truncation test, or after permission, pass today.
- **Weak control criterion:** controls are judged by `not cond2`. A `planted_b0` result of C = 0.0008, p = 0.0002 proves bias and is accepted. Fix: require p > 0.05 for every silent control; on a miss, repeat on a new permutation seed.
- **Truncation variant:** the JSON does not say whether later FOMC dates were cut. Add a flag and assert it.

**B5. Section 15 readings (your question 5).**
- **Pass:** it shows "B2's score adds to B1's score out of fold" and, with the placebo arm, "more than shuffled columns do". It does not show "wick columns add information". B2-only columns also include non-candle items: highs and lows against EMAs and levels, 1-minute timing, and volume shares.
- **Fail, scope:** B0's distance from the 6-bar high equals high − close on a push bar that makes the high. B1's range − |body| is upper plus lower wick. So the last bar's wick is never withheld from the baseline. A fail closes "B2-only columns add nothing detectable to B1 on SPY push moments at 15 minutes", not "wicks in OHLC bars".
- **Fail, cause:** a fail can come from (1) or (3) with (2) met. Report which one.
- **Detectable size:** 0.075u and 0.09u are untested. Only 0.15u was rehearsed, on a one-split effect, for (2) alone, on the single permutation the statistic and 0.0009 were chosen on. Either plant 0.09u on a fresh permutation seed and require a pass, or delete the size.
- **Noise result:** "noise passing" with p = 1.00 is not a calibration pass.

## Minor
- **Trip-wire:** R² is checked only as big minus small, so a leak in a shared B0 column shows no gain. Also trip on absolute R² > 0.5%.
- **S-tree gate:** undefined when C-tree is HELD or W-tree is information-only (the code runs it in the second case, not the first). Its reading is also not written.
- **Row counts:** nothing asserts 27,070 moments with finite y in real mode, or R7 coverage.
- **Rehearsal gaps:** the noise rehearsal never runs co:B2, the real-only branches (S-tree gate, Gate 2 gate, None → True/HELD) or the real preflight block. Rehearse once on planted files with a switch that takes the real branches.
- **Bypass:** `lw_train ... real` and `lw_gates ... real` run without preflight if called directly. Require a token from the chain.
- **Text gaps:** section 10's forward verdict still names G. A crash rule is missing. Section 11's "result below" is missing. `planted_b0`'s 12.6% share is not in the text. `null_sd_C` from noise understates the real-run SD because scores are smaller there.

## Answers in one line each
1. The sign and bootstrap are right; the null is right only for a perfect or calibrated baseline (B1, B2).
2. The formula, `boot_c`, thresholds, subsets, S-tree gate, Gate 2 gate, closes-only retrain on the pass path and HELD match section 15; `information_only` does not (B3).
3. The new modes are coded correctly: the effect is planted before the shuffle, the B0 copy is valid and the mirror is consistent. They are the wrong regime for B1 and use a single draw.
4. Yes, a run can start when it should not (B4). The start, used and refuse-twice logic is sound.
5. Yes (B5).

On "no third version": B1's placebo arm can only remove passes and B2 removes a term with no outcome in it, so I would record both as audit corrections. If the statistic is left untouched, the only honest pass reading is the reworded one, with no wick claim.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+28096 cache write, 0 cache read) out 105377 | $4.4961 | total $32.31 of $199.00 | saved /home/replay/fable/out/lwamend_01.md
