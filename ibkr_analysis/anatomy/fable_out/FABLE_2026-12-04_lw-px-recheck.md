[fable] thread lwrecheck | input 61238 tokens | this call up to about $3.01 | spent $20.18 of $199.00 cap
FIX BEFORE RUN: N1 Gate 2 verdict is written for pairs that failed Gate 1; N2 trip-wires do not hold a pass or stop Gate 2; N3 `lw_chain3_real.sh` has no pre-flight and its closes-only branch may first execute after outcomes are read; N4 the 52 reviewed entries are never counted; N5 the PREREG still lacks the values and deviations that must be written before any outcome (rest of F8)

I found no look-ahead, sign, label, pairing or bootstrap error. All five blocking items are small. The files carry no line numbers, so I cite function or statement.

## 1. F1-F8

| | Status | Note |
|---|---|---|
| F1 | Fixed in code | `prev_i` uses `searchsorted`; `one()` builds with `with_seq=True` and compares the sequence at 1e-3. Not visible: `lw_trunc_v1.json` (500 checked, 0 mismatched, after the F5/F6 rebuild), `set -euo pipefail` in chain1/2, the git sync. New: FOMC is not cut (minor m3). |
| F2 | Fixed | mu/sd come from rows plus mirrors, so partners share sd and have equal or opposite mu; `mirror_c` is exact; validation uses both copies. No new defect. |
| F3 | Fixed | `build(closes_only=True)` rebuilds 1-minute and daily highs/lows; `--co` goes through features, trees, nets and gates. Labels, population and s stay real. New: nothing checks that `lw_out_co` exists or is current (N3). |
| F4 | Fixed, with two new defects | Bootstrap, pass logic, 10%/25% and SPY-day blocks are correct. New: N1 and N4. The empty-E1 rule is not in the PREREG (N5). |
| F5 | Fixed | `V60` is a true 60-minute sum; NaN only before 10:30. |
| F6 | Fixed | First 15m/1h bar uses close minus open (`slot == 0`). |
| F7 | Fixed | Strata are fixed from full SPY and passed to every subset; SPY-day blocks; missing-minute filter; dry used share; N6 shown item. New: minor m1. |
| F8 | Code fixed, document not | The assert, the R² filter, the reserved asserts and the derangement are in. The PREREG I was given has none of the constants (N5). |

## 2. Blocking

**N1. `lw_gates_train2_v1.py`, final loop `for name, (big, small) in PAIRS.items()`.**
- Wrong: it writes `gate2_pass` for any pair whose two rungs are in `RES["gate2"]`, whether or not that pair passed Gate 1.
- Case: C-tree passes, W-tree fails, S-tree passes. All three rungs are then present, so W-tree gets a `gate2_pass` that can be True. The same happens to a failed C-tree when W-tree and C-net (small = B0) pass.
- Fix: add to the `continue` condition `or (MODE == "real" and t.get("pass") is not True)`.

**N2. `lw_gates_train2_v1.py`, `test()`, after `trip_bucket`.**
- Wrong: the trip-wires are computed but change nothing. Section 8 says a tripped result is look-ahead until an audit clears it.
- Case: a leak gives an R² gain of 0.8% and a bucket at -0.4u. C-tree shows `pass: true`, S-tree gating proceeds, and Gate 2 runs on real N6 results.
- Fix: `if o["pass"] is True and (o["trip_r2"] or o["trip_bucket"]): o["pass"] = "HELD"`. S-tree gating, `G2R` and the chain's `need` all then ignore it.

**N3. `lw_chain3_real.sh`, before `REAL_RUN_STARTED` is written.**
- Wrong: there are no input checks, and the closes-only retrain runs only after the first real gates pass. I cannot see chain2, so I cannot tell whether the `--co` path, the bash loop or the inline Python has ever been executed.
- Case 1: `lw_out_co/feat_SPY.parquet` is missing. The script dies with C-tree at `pass: null`, outcomes already read, and the guard blocks a restart.
- Case 2: `lw_out_co` was built before the F5/F6 fixes. There is no crash; `diff_co` is silently computed on old feature definitions.
- Fix, all before the guard is written:
  - Require non-empty `feat_<S>.parquet` and `seq_<S>.npy` in both `lw_out` and `lw_out_co` for all 17 symbols, with identical `(di, m)` and matching sequence length.
  - Require `px_dry_v1.json`, the N6 file, `key.csv`, and `lw_trunc_v1.json` with `checked == 500` and `mismatched_rows == 0`.
  - Require `gates_planted.json` to show cond1 and cond2 true for C-tree and W-tree, and `gates_planted_shuf.json` to show cond2 false.
  - Require that no `oof_real*`, `gates_real*` or `px_results_v1.json` exists.
  - Require that no `*.py` or feature/sequence file is newer than `REAL_RUN_ALLOWED`.
  - Add `MODE=${1:-real}`, with the guards applying only to `real`, and run the script once with `MODE=noise`.
  - Run `lw_train_train2_v1.py noise folds B0 B2 --co` once, then the noise gates, and confirm `diff_co` appears.
  - At the end, and on failure via `trap`, `mv lw_out/REAL_RUN_ALLOWED lw_out/REAL_RUN_USED`. Today the Python scripts accept `real` by hand any number of times.

**N4. `lw_gates_train2_v1.py`, after `g6["rev"] = ...`.**
- Wrong: nothing checks that 52 entries match.
- Case: `key.csv` uses another minute convention, so 12 match instead of 52. The "without reviewed entries" condition then runs on 895 trades and nearly repeats the overall check, with no error.
- Fix: `assert len(g6) == 907 and int(g6["rev"].sum()) == 52`, plus an assert on the expected `action` coding. This reads no outcome; run it now in noise mode.

**N5. PREREG document.** Section 8 requires these to be written before any outcome, and they are absent from the file I was given:
- **Missing values:** the planted c, the PX1/PX5 terciles with used strata and share, the null SD with the under-powered statement, and the projected N2 hours.
- **Missing Gate 2 figures:** the scored share from the corrected dry run, and the detectable gap. The earlier audit reports 46.93 cents, which is above 20, so "large effect only" must be stated.
- **Unrecorded deviations:** N6 has no E1 entries and the code treats that check as met; FOMC is not cut in the truncation test; z-scoring uses rows plus mirrors; Dropout 0.1; network walk-forward runs unconditionally.

## 3. Minor

- **m1, `px_train2_v1.py`:** `used = used_strata(spy, cut)` is recomputed after rows without an outcome are dropped. It can differ from the dry-run set, and so can the 80% rule. Fix: `used = dry[name]["used_strata"]`.
- **m2, chain3:** network walk-forward runs always, while the PREREG says only if C-net meets (1) and (2). It cannot create a pass. Log it or reorder.
- **m3, `lw_dry_train2_v1.py` `one()`:** section 8.2 says FOMC is cut. Fix: set `LF.FOMC` to dates `<= d` before `build`.
- **m4, shown-only items not produced:** FiLM, binary heads, H = 30/60, and G for GLD/TLT. Record this.
- **m5, block calendars:** Gate 1 blocks come from feature days of SPY plus the seven stocks; Gate 2 and PX use SPY data days. There is no bias. Record which is used.
- **m6, VIX:** `b0_vix` is NaN on 3 Nov 2025 although the prior close exists. Harmless.
- **m7, chain3 ordering:** PX runs last, so an LW crash strands it. Move the PX line to directly after the guard.
- **m8, chain3 guard:** create it with `set -o noclobber`, and write `sha256sum *.py` into the log.

## 4. `lw_chain3_real.sh`

- **Registered run:** yes, apart from m2 and m4. Trees and nets run on folds and walk-forward; the closes-only retrain runs only for pairs at `pass: null`; then the final gates and PX.
- **Loop:** three passes are enough. C-tree, W-tree and C-net resolve by pass 2; S-tree can open in pass 2 and resolves in pass 3; the final gates call covers the rest.
- **Once:** enforced only inside this script (see N3).
- **False pass:** apart from N1 and N2, none found. A missing walk-forward gives False, a missing closes-only run gives None, NaN gives False, and PX and Gate 2 report-only rules are enforced.

## 5. What I could not see

- `wm_run_train2_v1.py`, so I could not confirm the minimum counts of 300/150, `hiv = v >= 1`, or the regime used in the closes-only check.
- The N6 file's meaning of `action`, `score_c`, `tm` and the 9-cent cost.
- `key.csv`, chain1/2, every output file, `lw_out_co`, and the LightGBM version.
- Whether the dry run, truncation test and rehearsals were re-run after the F5/F6 rebuild.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+61234 cache write, 0 cache read) out 102718 | $4.7211 | total $24.90 of $199.00 | saved /home/replay/fable/out/lwrecheck_01.md
