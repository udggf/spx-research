# Claude's audit of Antigravity's Wave 1B inputs and the Section 1 engine fixes (22 Nov 2026, ~19:20 AEST)
Read-only. Antigravity's files were not changed. Every run used `python -I -B`, so no cache files were written into
`antigravity_replay\`. Verdict: **PASS - Wave 1B and the engine fixes can go to the A100.** Two small notes follow.

## 1. Wave 1B look-ahead: an independent INTRADAY cut (Antigravity had checked a day cut only)
**Method:**
- Rebuilt Wave 1B with Antigravity's own `build_wave1b()` on a copy of the panel cut at 2020-12-31 11:40 (minute <= 700).
- Compared it with a fresh full build.

**Result:** 0 mismatched cells in 31,363,840 (every column, every row up to 2020-12-31 11:40). This also covers the forming
30-minute TPO, the 15m / 1h bars and the developing session values, which a day cut cannot catch.

## 2. Saved files vs a fresh build (reproducibility, not look-ahead)
Antigravity's saved `wave1b_dalton_afml_flow_v1.parquet` differs from a fresh build on this laptop in 2 columns, one day each
(390 rows each, 780 of ~46 M cells):

| column | date |
|---|---|
| `L1_dalton_daily_1tf_prev` | 2016-03-22 |
| `L3_afml_kaufman_er_daily_prev` | 2016-03-22 |

**Cause: a floating-point tie.**
- The 2016-03-21 raw low equals the 2016-03-18 low (203.80).
- After the forward dividend adjustment (ex-date 2016-03-18), whether the two adjusted lows are "equal" depends on the last bit of
  `tr / c`, which differs between Python / NumPy builds.

**Suggestion (not a blocker):** round adjusted daily prices (for example to 1e-6) before comparing them, or compare the raw
highs / lows. A rebuild on another machine will then give identical files.

## 3. Pre-open row 569 in the aligned files (`wave1b_v1\<year>.parquet`)
- Prior-session columns (previous value area, day type, lagged daily AFML / RSI2 / RV) are filled on 569.
- Continuous 1m / 15m / 1h series carry the previous session's last completed bar.
- Every column that needs today's 09:30 open is NaN on 569: open vs previous value area, RTH gap, overnight inventory, IB,
  half-back, 30-minute Dalton.

Correct.

## 4. Engine fixes (`engine.py`, `input_interface.py`)
1. **MOO** reads row 569 (`engine.py:489, 527`; `input_interface.py:104-106`).
2. **MOC** reads row 958 (`input_interface.py:108`).
3. **Intraday orders:** the decision at the close of bar m is queued and executed against bar m+1 (`engine.py:555-660`).
   - Market orders fill at m+1's open.
   - Limits need a 1-cent trade-through on m+1 or later.
   - Stops fill at the worse of the open and the stop.
4. **Calibration fields** are renamed `CAL_*` (`input_interface.py:214-251`).

**One minor point for later.** A position opened on bar m is not stop-checked on bar m itself (`engine.py:627`), so a stop
touched later in the entry bar is ignored. That is slightly optimistic, because the order of prints inside the minute is
unknown. A conservative option is to test the entry bar's low (high) against the stop after a fill.

## 5. For tonight's A100 run
**The full input set is 974 columns, all on the same 783,992 rows:**
- Claude Wave 1A: 293 columns;
- Claude Wave 2: 622 columns (L3b 205, L3c 345, L4s 72);
- Antigravity Wave 1B: 59 columns.

**Locations:**
- Claude: `D:\0dte\ibkr_analysis\minute_matrix\v1\` and train2 `~/mm/out/full/`.
- Antigravity: `antigravity_replay\wave1b_v1\`.

**Look-ahead:** every block passed with 0 mismatched cells at the day cut and at the intraday cut.

## 6. Addendum (~19:40 AEST): Wave 1B-Extra and PRIOR_TABLE_v1
**Wave 1B-Extra (`wave1b_extra_v1\`, 26 columns):** independent intraday-cut rebuild with Antigravity's own `build_extra()`
(panel cut at 2020-12-31 11:40): 0 mismatched cells in 12,740,780. PASS.

**`PRIOR_TABLE_v1.parquet` (160 rows):** contents are correct, but it cannot be joined to anything yet.
- Correct:
  - Bulkowski 3rd-edition book claims only, each row marked as the author's claim;
  - none of the in-sample own 2016-19 rates.
- The problem:
  - `code` is built from the CHAPTER NUMBER plus regime and direction (for example `2__bull__down`), because
    `build_prior_table.py` takes `df.columns[0]`, which is `chapter`, not `pattern`. It is unique, but unreadable.
  - The table has no link to our setup columns.

**Fix before the learner uses priors:**
- key on the pattern name;
- add `our_setup` / the matching `L4s_<SETUP>_<tf>_age` column from `anatomy\PATTERN_PRIORS_bulkowski_chart_v1.csv`. That file
  has 17 mapped rows, 9 setups: BULK_ABCD_bull / bear, BULK_Bat_bull / bear, BULK_Crab_bull, BULK_Gartley_bear, BULK_Vtop,
  BULK_flag_up / down.

Not a blocker for a run that does not read priors.

## 7. Audit of the revised runner `a100_run_wave1.py` (~20:40 AEST): components PASS, but it cannot run yet
**Passes:**
- **K8 paths:** `build_k8_paths` (lines 83-103) is a correct round-robin 1-factorization: 28 splits, 7 paths, each year tested
  once per path.
- **Purge and embargo:** `calendar_year_cpcv_masks` (106-142) purges [t0, t1] overlaps with each test year and embargoes
  (y_end, y_end + E] with E = max(1, the longest TRAINING hold).
- **Nesting:** `PlattCalibratedEnsemble.fit_nested` (276-374) fits everything on the training years only, with inner
  leave-one-year-out folds that are purged:
  - the mechanical column drop;
  - uniqueness weights;
  - correlation dedup and MDA pruning;
  - the ensemble;
  - Platt calibration;
  - the threshold.
- **Gate functions** (148-258) match PREREG section 2.
- **Fill timing:** `MinuteActionPolicy` queues on bar m; the self-check shows a 10:00 decision filled at 10:01.
- **Seal and outcomes:** the loader refuses dates after 2023, and outcome-like names are excluded.

**Blocking (must be fixed before any A100 run):**
1. **There is no end-to-end pipeline.** `main()` (637-653) only prints "ready" for `--mode minute|filter`. Nothing:
   - builds the events and labels;
   - loops over the 28 splits;
   - assembles the 7 OOS paths;
   - runs the engine per path;
   - computes the gates, PBO and DSR;
   - writes the trial ledger;
   - freezes the model.

   So nothing would run on the A100 tonight.
2. **The minute mode has no learning target.** `action_by_dm` expects (side, probability) per (date, minute), but nothing defines
   what a minute is labelled with, which minutes are sampled (783,992 rows), or how the side is chosen. That is the next design
   step for the minute model, and it needs the owner's choice before it is built.
3. **The HMM is not wired in.** `CausalStickyHMM` is imported, but the runner never uses it, although the docstring says it is
   fitted per split.
4. **Laptop paths.** `market_data.py:23-26` defaults to laptop paths, and `load_market_world` uses them. On train2 or the A100 the
   panel, daily, VIX and dividend paths must be passed in. The cut copies are on train2 at `~/mm/in/`.

**Recommended, mechanical (no outcomes looked at): keep 74 absolute-level / time-index columns out of the learner's inputs.**
- Prices: `B_open`..`B_close`, `B_F*_open/high/low`, `L1_lastH/lastL/prevH/prevL_*`, `L2_*_px`, `L2_dalton_prev_poc/vah/val`,
  `L2_dalton_ib_high/low`, `L4_B_sma5_prev`, previous / session closes, `B_vwap_hlc3`, highs / lows so far.
- Raw volumes: `B_volume`, `B_F*_volume`, `L3a_norm_now_*`.
- The day counter: `B_day_index`.

SPY ran from about 190 to 470 in 2016-23, so a price level (or the day index) tells the model which era a row belongs to. With
calendar-year CPCV, the training years around each test year then let it fill in that era's behaviour, which inflates the OOS
scores. Every one of these has a relative counterpart already in the matrix (bp distances, relative volume). They stay in the
matrix for the engine (stops, fills) and the journal.

**Minor (later):**
- The inner folds have a purge but no embargo.
- MDA pruning and the Platt / threshold step reuse the same inner folds. That makes the inner calibration slightly optimistic,
  but the outer test years are untouched.
- The column drop is ">40% NaN or zero variance" rather than "all-NaN". It is still outcome-free; document it as the rule.
- On the 15 early closes `MinuteActionPolicy` never reaches `flat_minute` 957 (rows end at 779), so intraday positions need a
  session-aware flat time.

**Sync done:** `~/mm/antigravity_replay/` on train2 (code + `wave1b_v1` + `wave1b_extra_v1`, without `__pycache__`); the
wave1b / extra checksum digest is identical on both sides. Claude's 915 columns are at `~/mm/out/full/`, for 1,000 in all on
train2.

## 8. Audit of the Stage-1 filter driver (`a100_run_wave1.py`, 1,361 lines; ~20:25 AEST): PASS after 2 fixes
**Checked and correct:**
- **Inputs and events:**
  - matrix slices at rows 569 and 958 only;
  - exactly 926 learner columns (verified on train2);
  - B events from `L4_B_signal_now = 1` and E events from `L4_E_fire = 1`, both at row 958.
- **Nested pipeline per split** (`NestedSplitPipeline`, lines 349-540):
  - the HMM is fitted on the training years' row 569 and applied as a forward filter, so it is causal;
  - the inner folds have both a purge and an embargo;
  - MDA uses inner folds disjoint from the Platt / threshold folds;
  - the threshold is picked from {0.45, 0.50, 0.55, 0.60} inside the training years.
- **Paths and gates:**
  - the 7 K8 paths are replayed in `MinuteReplayEngine` with the $100k rails;
  - the 8,000-run matched random benchmark goes through an exact fast replay (parity $0.0029 against the engine);
  - Holm runs across B and E;
  - the 2,500-resample bootstrap;
  - the trial ledger (428,546 + 8);
  - the frozen refit on all of 2016-23 with SHA-256.
- **Synthetic self-check on train2:** 6 / 6 PASS.

**Fix 1 (before launch): the B exit is decided with the official close.**
- `build_stage1_events_B` (lines 810-816) and `MatrixFilteredBPolicy` (line 560, via `CAL_playbook_B_exit_sma5`) exit at the
  close when the OFFICIAL close of that day is above SMA5.
- A market-on-close order must be sent before the close, so this is the same one-minute look-ahead already removed from the entry.
- Use the row-958 decidable `L4_B_exit_now = 1` (the current price at 15:59 vs SMA5 with that price included) for both the labels
  and the replay. The fill stays at the official close.
- ADDENDUM 1 B is corrected accordingly (Claude's wording had copied the frozen exit).

**Fix 2 (before launch): the launch command as given cannot run on train2.**
1. `python3` there is the system Python, without pandas.
2. `--data-dir ~/mm/in` expects `spy_daily.csv` / `VIX_History.csv` / `spy_dividends_2015_2023_v1.csv`, but the cut copies are
   named `*_to2023.csv`.
3. `context_lib.py` and `a100_features_v2.py` (imported by `input_interface.py`) were missing from `~/mm`.
4. `a100_venv` has no scikit-learn, which LightGBM's classifier needs.

Done by Claude:
- copied the two modules to `~/mm` (neither contains the confidential rule);
- created `~/mm/venv` with the same pins as `a100_venv` plus scikit-learn 1.9.1, leaving the shared `a100_venv` untouched;
- re-ran `--verify-prereg` there: 6 / 6 PASS.

Use explicit `--panel / --daily / --vix / --dividends` and `--no-gpu`; train2 has no CUDA.

**Optional, not blocking:**
- The gate-1 pooled p sums the same trade across the paths that kept it, per day, so days are weighted by how many paths kept
  them. A per-day mean across the 7 paths is the cleaner pool.
- PBO uses only the 4 threshold configurations on path 0. It is a weak diagnostic, as pre-registered (reported, not a gate).

## 9. Re-audit after the fixes (~20:38 AEST): PASS, ready to launch on the owner's word
- **B exit:** decided at row 958 (`L4_B_exit_now == 1`) in both `build_stage1_events_B` (lines 823-843) and
  `MatrixFilteredBPolicy` (line 587); the fill is at the official close. Antigravity reports 123 B candidates and 0 / 123 exits
  changed against the old rule.
- **Gate-1 pooled p** (lines 183-205): the sum per (path, day), then the mean per day over the paths that traded that day. That is
  a mean conditional on trading, not over all 7 paths with zeros. It is defensible and fixed before scoring, so it stays as
  implemented.
- **Sync:** `a100_run_wave1.py` is on train2 with the same SHA-256 prefix as the laptop (`aa4eef7da9f910e6`).
- **`--verify-prereg` on train2** (`~/mm/venv`): 6 / 6 PASS, 926 learner columns, nothing scored.
