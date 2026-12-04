[fable] thread lwamend | input 152395 tokens | this call up to about $3.92 | spent $32.31 of $199.00 cap
`FIX BEFORE RUN:` preflight can still pass on rehearsals older than the new code. Old step-effect `planted_b0` files satisfy the weak-control check, and the placebo path need never have run.

Not seen this round: `lw_chain4.sh`, `lw_dry_train2_v1.py`. Nothing below was run by me.

## Blocking

**1. `lw_preflight_train2_v1.py`: nothing ties the rehearsals to the new training and chain code.**
- **Wrong:** the sha check covers only the gates script, and the two log checks only look for the END text. The mode name `planted_b0` was reused for a different control.
- **Case:** the gates are re-run by hand on the five modes and chain 4 is not. The old logs still carry their END lines, the old 0.075u-step `oof_planted_b0_*` files get a fresh sha, and old `oof_noise_co_*` files supply `C_co`. Preflight prints OK. The weak control was never trained, and `--placebo`, the `pl:` jobs and the new `lw_need` first execute in the real run, after real gate results are printed.
- **Fix** (preflight real block, with the `code` list moved up):
  - `assert "planted_b0: graded effect on B0 inputs only" in open(os.path.join(O, "chain4.log")).read()`. Only the new recipe prints that line.
  - `assert os.path.getmtime(os.path.join(O, "chain3_noise.log")) > max(map(os.path.getmtime, code))`.
  - `for n in ("C-tree", "W-tree"): assert "p_placebo" in T["noise"][n]`.
  - In `lw_chain3_real.sh`, noise mode, before the loop: `rm -f lw_out/oof_noise_co_* lw_out/oof_noise_pl*`, so every forced job really trains.

## Checked and right
- **In-fold g:** the outcome-free term is now exactly zero in every fold. The gamma spread of 0.35 to 1.86 shows the change was needed.
- **Placebo arm:** it is a flag, not a mode, so real outcomes are not scrambled. File names agree across train, need, gates and chain. The paired difference uses the same rows and block draws, and it can only remove passes.
- **Pass logic:** `open`, `ready`, `pass`, `information_only`, `failed_on` and `lw_need` match sections 15 and 17. Information-only now waits for both the rebuilt run and the placebo.
- **Preflight details:** `p > 0.05` for silent controls, `newest`, and `fomc_cut` are correct.
- **Calibration:** it answers my question; the bootstrap SD is right.
- **The −2.8 SD result:** noise labels are exchangeable across days within a fold given the scores, so your reshuffle is the exact null for that file. A −2.8 SD result is therefore a 1-in-400 draw, not a bias, and it is on the safe side. Section 17 omits it; add the sentence.

## Minor (none changes a verdict)
- **`LW_SMOKE` inherited:** if it is exported in the launching shell, the real chain writes `REAL_RUN_STARTED`, the first training asserts, and the trap consumes the permission with nothing run. Add `unset LW_SMOKE` at the top of `lw_chain3_real.sh`; the noise branch re-exports it.
- **`co:B2` still unrehearsed:** add it to the noise job set in `lw_need` and assert `"C_co" in T["noise"]["C-tree"]`. Otherwise B2 columns from `lw_out_co` are first read in the real run.
- **Weak control regime not shown:** section 17 calls it "the regime where a baseline is fitted imperfectly", but nothing printed shows that. Print the correlation between B0's score and the planted term on SPY push moments. If it is near 1, the control is no harder than the old step; say which in the text. Also wrap the term in `np.nan_to_num`, because a NaN distance now makes y NaN.
- **`planted_x` is not mirror-consistent:** `dr_ * rsi15` should be `dr_ * (rsi15 - 50)`. As coded it carries a wick main effect, so it supports no statement about interaction-only effects. Keep it out of the pre-registration until fixed.
- **`underpowered` flag:** the noise SDs are 30 to 45 times below the 0.0009 floor, so the flag is always False and means nothing. Do not quote it.
- **Condition (2) is an effect-size floor:** this follows from the same SDs. Scaling section 15's planted figures by the square of the effect, W-tree reaches the floor near 0.10u and C-tree near 0.075u, at even odds. Withdrawing the 0.075u and 0.09u claims was right.
- **Trip-wire:** the absolute R² check looks only at the larger model. Use `max(r2_big, r2_small)`.
- **`dress` mode:** no script shown calls it and preflight does not ask for it. Either run it and assert its JSON, or accept that the real-only branches (S-tree gate, Gate 2 gate, None to True) first run for real.
- **Unchanged items:** none of the three can alter this run's verdict. Section 10 must be rewritten around C before any forward outcome is read.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+152391 cache write, 0 cache read) out 55407 | $3.7402 | total $36.05 of $199.00 | saved /home/replay/fable/out/lwamend_02.md
