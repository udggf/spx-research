# A100 learner - validation split (owner's written choice, 22 Nov 2026 ~19:50 AEST, BEFORE any result is scored)
Owner's answer to "Which validation split should the A100 learner use?": **"Purged CPCV 2016-23"** (the recommended option).

**Data:**
- the audited minute matrix, 1,000 features x 783,992 rows (2016-01-04 .. 2023-12-29);
- Claude blocks `minute_matrix\v1\` plus Antigravity's `wave1b_v1\` and `wave1b_extra_v1\`.

The 2024-25 lockbox and the Massive holdout stay sealed until the owner opens each, once.

## 1. Split (fixed now; not tuned later)
**Groups and splits:**
- N = 8 groups = the 8 calendar years 2016 .. 2023 (each test group is a whole year);
- k = 2 test groups per split, so C(8,2) = 28 splits and 7 out-of-sample backtest paths.

**Purge:** every training sample whose label window [t0, t1] (entry to exit, in bars) overlaps a test group is removed.

**Embargo:** training samples that start within E bars after the end of a test group are removed. E = max(1 session, the longest
holding period in the design data). The owner's option said a 1-day gap; it is widened automatically when a label lasts longer.

**Sample weights:** AFML average uniqueness, computed on each split's TRAINING samples only.

**Everything that learns from outcomes is part of the fit, inside each split's training groups only:**
- feature pruning or importance (MDA, clustering);
- hyperparameter choice;
- the HMM regime fit;
- probability calibration;
- ensemble weights.

Nothing is chosen on all years and then scored on the same folds. Mechanical, outcome-free steps (dropping all-NaN columns) may
use all training rows.

## 2. What is scored, and the gates
The out-of-sample predictions of the 28 splits form 7 full 2016-23 paths. Each sleeve or model is scored with the fixed costs and
$100k rails of the replay engine (decisions at row m fill from bar m+1).

**Gates (all must pass):**
1. Path consistency:
   - the mean net per trade > 0 on at least 5 of the 7 paths;
   - the pooled out-of-sample one-sided day-clustered p passes Holm-Bonferroni at 5% across all sleeves / models scored.
2. Random benchmark, 8,000 runs, matched on the same events, the same share kept per year, the same sizing and governor:
   - for a filter (meta-label) model: random keep / skip;
   - for a minute model: random entry minutes with the same count per year and the same direction mix.

   Gate: the model's 2016-23 out-of-sample net beats at least 90% of the runs.
3. Monte Carlo: 2,500 bootstrap resamples of the pooled out-of-sample daily P&L; P(total < 0) < 5%.

**Reported, not gates** (as in `PREREG_2026-11-22_a100-search-v1.md` addendum 1):
- PBO (CSCV across every configuration tried);
- Deflated Sharpe with N = the full trial ledger (strict N 428,546 so far, plus every new configuration);
- the HHI of positive and negative days, and the total without the 2 best days;
- Carver cost speed (flag > 0.13);
- trades a year, expectancy x trades a day;
- the look-ahead check;
- the first 10 trades.

## 3. Freeze and holdouts
1. **The final model:** the same pipeline and settings, refit once on all of 2016-23 with frozen hyperparameters. It is saved
   with a hash, and its settings are printed BEFORE any holdout is opened.
2. **Lockbox 2024-25, opened only on the owner's word, once:**
   - the 2024-25 minute matrix is built with the same frozen scripts (causal refits continue forward);
   - the frozen model is scored once;
   - pass = mean net > 0;
   - the result is reported as it falls and nothing is re-chosen after it.
3. **The Massive holdout (2025-11-03 .. 2026-07-09):** the same procedure, again only on the owner's word.

Real money stays the owner's switch whatever these say.

## 4. Scope note for the owner (not decided here)
The Wave 1 runner (`antigravity_replay\a100_run_wave1.py`) is currently:
- a meta-labeling filter on the Playbook B / E trade lists;
- reading one matrix row a day at one decision minute;
- with CPCV on 2016-19 and confirmation on 2020-23.

The owner's stated target is a minute-by-minute model that decides every minute through Layers 1-9 and journals each decision.
Whichever the owner picks, this validation split applies to it, and the runner must be changed from 2016-19 CPCV to this split
before anything is scored.

## ADDENDUM 1 - owner decisions (22 Nov 2026 ~20:50 AEST, BEFORE any result is scored)
Owner's answers:
- Scope: **"B/E filter first (Recommended)"**.
- Level columns: **"Leave the 74 out (Recommended)"**.

### A. Learner inputs
- **926 columns:** the 1,000 audited features minus the 74 absolute price-level, raw-volume and day-index columns listed in
  `LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv` (63 price levels, 10 volume levels, `B_day_index`).
- The rule is set by what each column measures, never by results.
- The 74 stay in the matrix for the engine (fills, stops) and the journal.
- The fit-time column drop is the runner's rule: more than 40% NaN or zero variance within the training years. It is
  outcome-free.

### B. Stage 1 = Playbook B / E meta-label filter (fixed now)
**Events:**
- **B:** every session whose row 958 (asof 15:59) has `L4_B_signal_now = 1`. That is the MOC-decidable version of the frozen
  base rule (cumulative RSI2 < 35 AND above SMA200). The official-close signal is known only after 16:00, so it is not used to
  pick events.
- **E:** every session whose row 958 has `L4_E_fire = 1` (238 sessions, the frozen base rule).

**Trade per event:** as frozen in v2.1, replayed by Antigravity's calibrated engine with fixed costs.
- B BASE: MOC entry at the official close, no stop, exit at the close when the close is above SMA5.
- E BASE: MOC entry, exit at the next 09:30 open, side = -sign(r10).
- Overlapping B events are allowed as candidates. The replay enforces one position at a time, as the playbook does.

**Model inputs and label:**
- Features = the 926 learner columns on row 958 of the event's date.
- Label = 1 if the unit-size net return of the trade (after commission, slippage, borrow and dividends) > 0. Labels are learning
  targets only.

**Decision:** keep the trade if the calibrated probability >= the threshold chosen inside the training years (grid 0.45 / 0.50 /
0.55 / 0.60); otherwise skip.

**Sleeves and counting:**
- Two sleeves are scored (B, E). Holm runs across both, plus any model added later.
- Trial ledger: each sleeve counts 4 configurations (the threshold grid), plus every rerun or added setting. DSR uses
  N = 428,546 + all of them.

**Random benchmark:** random keep / skip over the same events, with the same kept count per year, replayed through the same
engine, 8,000 runs.

### C. Before the A100 run
1. **Write the end-to-end driver,** which today does not exist. It must:
   - build the events and labels;
   - fit the 28 nested splits;
   - assemble the 7 OOS paths;
   - replay each path in the engine;
   - compute the gates and reports;
   - write the trial ledger;
   - freeze the model.
2. **Pass explicit input paths;** no laptop defaults.
3. **Make the early-close flat time session-aware.**
4. **Claude audits the driver,** and the owner gives the word to launch. Nothing is scored before both.

The minute-by-minute L1-L9 model is the next stage. Its target and sampling will be pre-registered separately before it is built.

### ADDENDUM 1 - CORRECTION (22 Nov 2026 ~20:25 AEST, BEFORE any result is scored; Claude's audit)
B exit: decided at row 958 when `L4_B_exit_now = 1`, filled at the official close (MOC). The earlier wording, "exit at the close
when the close is above SMA5", copied the frozen exit, which uses the official close to decide an order at that same close (a
one-minute look-ahead, the same one removed from the entry). Labels and replay both use the row-958 decision. Nothing else changes.
