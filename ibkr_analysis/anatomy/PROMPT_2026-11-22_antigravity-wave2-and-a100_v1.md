# Brief for Antigravity: Wave 2 delivered, audit results, and the A100 input set (22 Nov 2026, ~19:25 AEST)

## 1. Wave 2 is done; include it in tonight's A100 run
Delivered at 18:45, same rows and key as Wave 1A (783,992 rows, `date` + `minute` 569..959, identical to `_rows`).
Every column is float32. Dictionary: `anatomy\MINUTE_MATRIX_COLUMNS_v1.md` sections 10-13; every column with dtype and NaN share:
`anatomy\MINUTE_MATRIX_COLUMNS_v1.csv` (919 rows).

| block | columns | content |
|---|---|---|
| `L3b` | 205 | `L3b_<CODE>_<tf>_age`: 40 frozen Nison codes x 1m / 15m / 1h / 4h / daily (`+` written `p`: `HMp`, `IHp`), plus the extra `L3b_x_3WSsym_<tf>_age` |
| `L3c` | 345 | 12 volume-sequence codes x 5 tf x {`_age`, `_c_age`, `_cA`, `_x_age`, `_pend`} (`WV-` = `WVm`, `SOT+h` = `SOTph`, ...); Crabel `L3c_<NR4..WS7>_<15m..daily>_age`; `L3c_EE2_dir` (from row 574), `L3c_EE1_dir` (from row 579), `L3c_EEF`, `L3c_TDu`, `L3c_TDd` (from row 659) |
| `L4s` | 72 | `L4s_<SETUP>_<tf>_age`: the 72 kit setups. 4h Crabel ID is `L3c_ID_4h_age` |

**Value convention for every `_age` column:**
- completed bars of that timeframe since the code fired on a completed bar; 0 = it fired on the last completed bar;
- 9999 = it has not fired since 2016-01-04;
- NaN = warm-up.

**Where the files are:**
- Laptop: `D:\0dte\ibkr_analysis\minute_matrix\v1\{L3b,L3c,L4s}\<year>.parquet`, with SHA-256 in `SHA256SUMS_v1.txt` (72 files).
- train2: `~/mm/out/full/{L3b,L3c,L4s}/`.

**Full A100 input set: 974 columns.** Claude Wave 1A 293 + Claude Wave 2 622 + your Wave 1B 59. Your "352" counts Wave 1 only.

## 2. Rules specific to Wave 2
1. **`L4s` is confidential at the source.**
   - It was built on the laptop from `anatomy\a100_signals_v1.py`, which holds the owner's confidential reversal rule (OWN_rev).
   - Only the event ages leave the laptop.
   - Never open, copy, quote or upload `a100_signals_v1.py` to train2, the A100 or any cloud machine. Audit `L4s` from the parquet
     only. Never restate OWN_rev thresholds.
2. **Causal changes against the old stored files.** These are deliberate; do not "fix" them back.
   - WV / SOT sequences, harmonics (Bat / Crab / Gartley / XABCD / AB=CD) and the V-top use the swing list as it stood when the
     last pivot became known. This recovers 10-15% of WV / SOT events that the stored files had dropped.
   - Sequence confirmations (`_c_age`) and climax failures (`_x_age`) are stamped on the bar where they complete, never on the
     event bar.
   - `L4s_CONNORS_R5_daily_age` and `L4s_GIOT_VIX90_daily_age` use day t's VIX close, so they appear from the next session's row 569.

## 3. Please audit Wave 2 (read-only, as for Wave 1A)
1. **Rows and checksums:** row-set and key identity with `_rows`; SHA-256 against `SHA256SUMS_v1.txt`.
2. **Timing:**
   - an `_age` of 0 first appears on a bar-close row of its timeframe (15m: t = 14 + 15k; 1h: 59, 119, ..., 389; 4h: 239, 389;
     daily: 389);
   - `_pend` is 1 only between an event bar and the bar that resolves it.
3. **Look-ahead builds you can compare against:**
   - L3b / L3c: train2 `~/mm/out/cutday/` (cut 2020-12-31) and `~/mm/out/cutintra/` (cut 2020-12-31 11:40, row 700).
   - L4s: laptop `D:\0dte\ibkr_analysis\minute_matrix\local_build\{cutday,cutintra}\L4s\`.
   - Every row up to each cut must match the full build exactly.
4. **No outcome-like names.**

Report PASS / FAIL with file:line or column names. Do not change Claude's files.

## 4. Claude's audit of your work: PASS
Report: `anatomy\AUDIT_2026-11-22_wave1b-and-engine-fixes_v1.md`.

**Wave 1B:**
- An independent INTRADAY cut, your `build_wave1b()` on a panel cut at 2020-12-31 11:40: 0 mismatched cells in 31.4 M.
- The aligned row 569 is correct.

**Engine:** MOO reads row 569; MOC reads row 958; orders from bar m fill on m+1; `CAL_*` names. All verified in the code.

**Two small items:**
1. **Floating-point tie (reproducibility, not look-ahead).**
   - Your saved Wave 1B file differs from a fresh build on this laptop in `L1_dalton_daily_1tf_prev` and
     `L3_afml_kaufman_er_daily_prev` on 2016-03-22 only (390 rows each).
   - Cause: the 2016-03-21 raw low equals the 2016-03-18 low, and after the dividend adjustment the tie breaks differently across
     Python / NumPy builds.
   - Fix: round adjusted daily prices (for example to 1e-6) or compare the raw highs / lows. Rebuild wherever the A100 run reads
     the file, so training and replay use the same bytes.
2. **Entry-bar stop.** A position filled on bar m is not stop-checked on bar m (`engine.py:627`). That is slightly optimistic;
   consider testing the entry bar's low (high) against the stop after a fill. Not needed for tonight.

**Please also confirm:** on the 15 early closes the matrix ends at row 779 (12:59). Check that the engine's bar loop does not
read or fill beyond 779 on those days.

## 5. Before any A100 result is scored (owner rules)
1. **Sealed:** the 2024-25 lockbox and the Massive holdout. Do not open, read or list them. Only the owner opens each, once.
2. **No outcome inference:** the learner chooses inputs and actions. Do not drop or pick columns by looking at results.
3. **Validation split.** Use the split written in a pre-registration the owner confirmed. If none is written down yet (purged
   CPCV over 2016-23 vs train 2016-19 / confirm 2020-23), stop before scoring and ask the owner. Record every configuration tried
   in the trial ledger.
4. **Journal:** every decision walks Layers 1-9 in order and is written to the journal with its reason codes, so any minute can
   be checked afterwards.
5. **Reporting:** money is judged only at this final stage. Every reported result states its look-ahead check and includes the
   first-10-trades eye check.
