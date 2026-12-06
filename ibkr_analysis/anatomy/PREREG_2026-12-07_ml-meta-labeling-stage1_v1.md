# PREREG 7 Dec 2026: ML meta-labeling, stage 1 (identification only): does a LightGBM meta-model tell winning from losing Noise-Area breakouts on SPY?

Owner, 7 Dec 2026: uploaded the ML meta-labeling playbook; "All go approved"; "Everything go if not tested or seem interesting". Written and committed before any run.
Stage 1 measures prediction only (out-of-sample AUC). No money test unless the bar below is met (standing rule: out-of-sample AUC 0.60 before any money test).

## Primary signal (the playbook's Framework A, as the meta-labeling "primary model")
- SPY regular-session 1-minute bars 2016 - 19 Nov 2025 (`hss_train2_v1.load_min`). Noise band at each half-hour close T (10:00 ... 15:30): sigma(T) = mean over the
  14 previous sessions of |close at T / 09:31 open - 1|; upper = max(open, previous close) x (1 + sigma); lower = min(open, previous close) x (1 - sigma).
- Event: the FIRST half-hour close of the day above the upper band (long) and the first below the lower band (short); at most one long and one short a day.
- Outcome (meta-label): enter at the next minute's close; exit at the first of: close below max(upper, session VWAP) for a long (above min(lower, VWAP) for a short),
  checked each minute; or 15:59. Label 1 if the exit return > 0 (before cost), else 0. The return (bp) is kept for stage 2.
## Features (computed at the event close, from data up to it; all stationary)
- Returns: 5, 15, 30, 60 min, since the open, overnight gap; distance to the band, to VWAP, to the day's high and low, all in units of sigma(T); 1-min realised vol
  over 30 and 60 min against the same clock time's 20-day median; volume of the last 30 min against the same slot's 20-day median; RSI(6) on 5-min and 15-min
  bars; time of day; side; daily: close vs SMA20 / SMA200 (days before), 5-day and 20-day returns, previous IBS, previous VIX close and its 1-day change; weekday.
## Model and validation
- LightGBM (binary, 300 trees, learning rate 0.03, 15 leaves, min 50 rows a leaf, subsample 0.8, colsample 0.8; fixed, not tuned).
- Expanding walk-forward by calendar year: train on all years before the test year (first test year 2018), with the last 5 sessions before the test year purged;
  test years 2018, 2019, 2020, 2022, 2023, 2024, 2025 (2021 and from 20 Nov 2025 dropped by `holdout_2021.keep`).
- Null check: the same pipeline with the training labels shuffled (5 seeds) must give AUC about 0.50.
## Reading (fixed now)
- PASS stage 1: pooled out-of-sample AUC >= 0.60 AND AUC >= 0.55 in at least 6 of the 7 test years AND the null's pooled AUC < 0.53. PASS -> stage 2 (money test at
  real option prices, its own prereg). FAIL -> the meta-model is closed for this primary signal.
- Information: the base win rate of the primary signal, top-decile win rate out of sample, feature gains.
- Expected, written first: AUC 0.52-0.56 (our earlier ML on SPY minute features: 0.51-0.56); PASS about one in ten.

## Amendment 1 (review, before any run)
- No must-fix. Events without a VIX value are counted (LightGBM treats them as missing). The purge removes the last 5 event days before each test year (labels resolve
  within the day, so nothing leaks). Top / bottom deciles are pooled over the test years (information only).

## RESULT (7 Dec 2026, after Amendment 1; train2 `mls/mls_result_v1.json`): FAIL
- 1,112 Noise-Area breakout events 2016 - Nov 2025 (base: 29.1% exit in profit, mean +2.5 bp before cost: the primary rule wins rarely and relies on a few long runs).
- Out-of-sample AUC pooled 0.536 (needs 0.60); by year 2018 0.567, 2019 0.544, 2020 0.611, 2022 0.417, 2023 0.488, 2024 0.583, 2025 0.494 (3 of 7 >= 0.55; needs 6).
  Shuffled-label null 0.497-0.522. Top decile (pooled) 38.7% winners, +4.3 bp; bottom decile 25.0%, -0.6 bp.
- Reading: the meta-model adds a little ranking (0.536 vs 0.51 null) but far below the bar and unstable by year; closed for this primary signal. No stage 2.
