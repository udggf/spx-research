# Pre-registration: SPY direction rebuild, 15m and 60m, one shot on locked 2024-2025 (19 Nov 2026 ~22:30 AEST)

Owner, 19 Nov 2026: "60-minute direction model properly, with settings fixed in advance. Then test it once on the
locked 2024-25 SPY data ... Do same 15m". Written before any 2024-2025 file is opened. Paper only.

Why a rebuild: the planted-signal diagnostic (`ml/diag_planted_signal.py`, `.log`) showed the current pipeline recovers
76-92% of a planted 15m direction signal but only 33-77% at 60m (overlapping rows). So settings are chosen here on
PLANTED signals only, never on real SPY direction, then frozen, then scored once on data no model has seen.

## Stage 1 - design and freeze (2018-2023 only; the lock stays closed)

**Data.** Full SPY sessions 2018-01-02 .. 2023-12-29 (>= 380 1m bars), dividends added back, bar-START stamps.
**Features.** Only features that can be rebuilt IDENTICALLY for 2024-2025: SPY 1m bars, the cross-asset 1m ETF files,
daily VIX / VIX9D / VVIX / SKEW, SqueezeMetrics GEX / DIX, CBOE put/call, FOMC calendar. Whether a source covers
2024-2025 is decided from file names / file metadata (date range in the name, file listing), NEVER by reading 2024+
rows. Any feature whose source does not cover 2024-2025 is dropped (e.g. 0DTE option-flow columns if their 2024-2025
files are not on disk). Daily inputs published after the close are lagged one session. The final feature list is
written to `ml/rebuild_features.txt`.
**Targets.** Entry at open(T), exit at open(T + h) (last close at 16:00), in bp.
- 15m: decision times 10:00, 10:15 ... 15:00 (21 a day; non-overlapping already).
- 60m: decision times 10:00, 11:00 ... 15:00 (6 a day, NON-overlapping).
**Model family (fixed).** XGBoost, average of 5 seeds (7, 11, 23, 41, 59).
**Menu (chosen by planted-signal recovery only, separately for 15m and 60m):**
| id | target form | settings |
|---|---|---|
| R1 | vol-scaled regression y / rv_local, clipped at train 1% / 99% | depth 2, lr 0.03, 400 trees, colsample 0.4, lambda 20, min_child_weight 50 |
| R2 | same | depth 2, lr 0.015, 800 trees, colsample 0.3, lambda 40, min_child_weight 200 |
| R3 | same, on ~40 features pruned at abs(corr) >= 0.70 (pruned on 2018-2021 only) | R1 settings |
| C1 | classifier y > 0, score P - 0.5 | R1 settings |
| C2 | classifier y > 0 | R2 settings |
| C3 | classifier y > 0, pruned ~40 features | R1 settings |
**Selection rule.** Train 2018-2021, score 2022-2023, on planted targets y + c * sd * z for: linear plants on 3 features
picked by a fixed random seed (c = 0.03 and 0.05) and 2 interaction plants sign(f1) * f2 (c = 0.05). Score = mean
(model IC / oracle IC) over all plants. Highest score wins; within 0.02 of the best, the simpler (fewer trees, then fewer
features) wins. The real-direction IC of any menu item is NOT computed or printed in Stage 1.
**Final model.** The winning item, retrained on ALL of 2018-2023.
**Confident calls.** abs(prediction) above the 80th percentile of abs(prediction) over the previous 60 test sessions
(causal); the first 60 test sessions use the final model's predictions on the last 60 sessions of 2023.
**Freeze.** Write sha256 of: the feature-build script(s), `rebuild_features.txt`, the scoring script, and the saved
model files. Report Stage 1 to the owner (winning item per horizon, recovery table, hashes). STOP.

## Stage 2 - one shot (only after the owner writes "open the lock" after reading the Stage 1 report)

Build the 2024-2025 features with the frozen build script (no edits; a crash is fixed only for loading, as disclosed
in the results), predict with the frozen models, score once. No re-run with changed anything.
**Test data.** All full SPY sessions in the locked 2024-2025 file (through its last date, expected ~2025-11-03;
~460 sessions). Never 2026+.

**PASS, per horizon (M = 2 -> two-sided 5% Bonferroni t 2.24; t clustered by day):**
- L1 "direction is predictable": pooled Spearman IC > 0 with t >= 2.24, and IC > 0 in 2024 and in 2025 separately.
- L2 "it makes money": confident calls, one position at a time, mean net return after the MES round trip
  (gross - 2.0 bp) > 0 with t >= 2.24, positive in 2024 and in 2025, and above the matched always-long return.
Reported beside, not pass/fail: net after SPY shares (gross - 0.5 bp), long vs short, USD on 1 MES ($3.74 a round trip)
and on USD 2,000 of SPY shares, number of trades.

**Power (stated now; owner's run rule: expected t >= bar + 0.3 = 2.54).**
- 15m L1: ~9,700 rows. Expected t 2.5 at IC 0.025, 2.9 at IC 0.03 (2022-2023 real model IC 0.025-0.034). Meets the rule at IC >= ~0.026.
- 60m L1: ~2,800 rows. Expected t 2.1 at IC 0.04, 2.6 at IC 0.05. Meets the rule only at IC >= ~0.048 (2022-2023
  model ICs 0.026-0.040): BELOW the rule at the plausible effect. Run on the owner's explicit choice.
- L2 at both horizons: expected gross edge of the confident calls ~ IC x sd x 1.4 = ~0.7 bp (15m) and ~1.8 bp (60m),
  i.e. NEGATIVE after the 2 bp MES round trip. L2 is not expected to pass even if L1 does; after SPY-share costs
  (0.5 bp) it could be slightly positive (cents per trade on USD 2,000).
**Meaning of outcomes.** L1 pass + L2 fail: direction is weakly predictable out of sample but not tradeable at these costs.
Both fail: direction is not predictable from these inputs; the lock is spent and the direction question is closed.

## Stage 1 report (done by Claude, 19 Nov 2026 ~22:00-22:20 AEST; 2024-2025 lock still CLOSED)
**Inputs.** New self-contained builder `ml/rebuild_build.py` (one code path for any date range; every 1m file read with
a pyarrow filter ts < last_day + 1, daily files cut to <= last_day on load). 91 features (`ml/rebuild_features.txt`):
SPY returns 1-60 min, since open, gap, VWAP distance, range position, 30-min and session realised vol, volume ratio,
price vs previous-day close / high / low and 20-day high / low, QQQ / IWM / TLT / HYG / GLD / VIXY returns (since open, 15,
60 min) and QQQ / IWM minus SPY, previous-day VIX, VIX9D/VIX, VIX/VIX3M, VVIX, SKEW, GEX, DIX, put/call, VRP, 10y change,
10y-2y, FOMC days since / to / cycle sign, weekday, time of day, previous-day / 5-day / 20-day returns, RV5, RV22,
previous-day range; RSI(6), RSI(14), slow Stoch(14,3,3) K/D, EMA20/EMA50 distance, Bollinger %B and width, ATR(14), MACD
histogram on continuous 5m, 15m and 60m bars; 1m RSI(6) and RSI(14). Nothing dropped for coverage: every source
runs to 2025-10-31 (checked from parquet row-group metadata and from the CSV date column only, no 2024+ value read).
Not included: 0DTE option-flow columns (not rebuilt here), the old 158-column TA file.
**Disclosures / deviations from the plan text.**
1. FOMC calendar: `us_events_2018_2024.csv` ends 2024; 2017-12-13 and the 2025 scheduled decisions (Fed calendar,
   published in advance) are hard-coded in the builder. Days since / to FOMC are business-day counts.
2. Test ends 2025-10-31 (last session in the locked file), not 2025-11-03.
3. Selection fits used one seed (7); the final models average 5 seeds. Planted features were drawn (seed 2026) among
   features with >= 50 distinct values: linear b15_ema20_dist, gld_60, vs_yclose; interactions vvix x r30m, rv22 x vwap.
4. Recovery = IC against the planted target, which also contains the real return; any real 2022-2023 signal a menu item
   picks up therefore counts too (why some 15m ratios exceed 100%). Small, same for all items, disclosed.
5. The 60m choice is fragile: the vvix x r30m plant had oracle IC only 0.020 (ratios 128-253%, noise); without that plant
   R3 (pruned features) would have been chosen. The rule as written picks C2 and is kept.
**Checks.** 15m targets equal the earlier `ens_dir` targets (31,353 rows, corr 0.999999; 1 row differs by 2 bp); 60m
identical. Identity check: 2023-H2 rebuilt from a Feb-2023 warm-up equals the main build (max relative diff 7e-6).
Dry run of `ml/rebuild_score.py --dry` on 2023-H2 (no outcomes printed): 15m 2,604 rows, 500 confident calls; 60m 744
rows, 136 calls; no feature's missing-value share moved > 10 points.
**Selection (`ml/rebuild_select.log`), mean recovery of planted signals:**
| item | 15m | 60m |
|---|---|---|
| R1 vol-scaled regression, 400 trees | 102.1% | 72.8% |
| R2 vol-scaled regression, 800 trees, stronger regularisation | **104.5% (winner)** | 85.2% |
| R3 regression, pruned (46 / 47 features) | 88.6% | 87.4% |
| C1 classifier, 400 trees | 77.7% | 79.9% |
| C2 classifier, 800 trees, stronger regularisation | 79.6% | **92.3% (winner)** |
| C3 classifier, pruned | 68.9% | 56.3% |
Final models: 15m R2 and 60m C2, 91 features each, retrained on all 2018-2023 (15m 31,353 rows; 60m 8,958 rows), 5 seeds.
**Frozen files (sha256 in `ml/rebuild_hashes.sha256`):** rebuild_build.py a74340ed..., rebuild_features.txt b847a52d...,
rebuild_select.py 726f2c44..., rebuild_score.py 3483ae00..., rebuild_plan.json 5af7372e..., 10 model files.
**Stage 2 command (only after the owner writes "open the lock"):**
`python -I ml/rebuild_score.py --open-lock-owner-approved` -> `ml/rebuild_score.log`, then results appended here.

## Stage 2 results - ONE SHOT on locked 2024-01-02 .. 2025-10-31 (owner "Approval given", 19 Nov 2026 ~22:35 AEST)
All 16 frozen files verified against `ml/rebuild_hashes.sha256` before the run; `ml/rebuild_score.py --open-lock-owner-approved`
ran once, no code change, log `ml/rebuild_score.log`. 457 test sessions; no feature's missing-value share moved > 10 points.
| horizon | L1 IC (day-clustered t) | IC 2024 / 2025 | L1 | confident calls | gross / net MES (t) | always-long same rows | L2 |
|---|---|---|---|---|---|---|---|
| 15m (R2) | +0.0242 (+2.28) | +0.040 / +0.008 | **PASS** (bar 2.24, barely) | 1,942 (1,455 long) | +0.84 / -1.16 bp (t -2.47) | +0.51 bp | FAIL |
| 60m (C2) | +0.0082 (+0.43) | +0.035 / -0.021 | FAIL | 569 (490 long) | +0.74 / -1.26 bp (t -0.70) | -0.14 bp | FAIL |
Beside: 15m net after SPY-share costs +0.34 bp a trade: 1 MES -$1.54 a trade (-$2,982 total); USD 2,000 of SPY shares
+$0.067 a trade (+$130 over 22 months). 60m: 1 MES -$2.34 a trade (-$1,333); USD 2,000 SPY +$27.
**Reading.** As predicted before opening: at 15 minutes SPY direction is weakly predictable on unseen data (IC 0.024,
matching 2022-2023's 0.025), but the edge (+0.8 bp) is below the MES round trip and is fading (2025 IC 0.008). At 60 minutes
nothing held. No strategy passes. The SPY 2024-2025 lock is now SPENT for direction work; no re-runs or variants on it.
