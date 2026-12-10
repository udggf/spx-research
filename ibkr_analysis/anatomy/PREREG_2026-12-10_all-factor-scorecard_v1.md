# PREREG sc5: every free factor votes, no factor has to pass alone; equal points per family; judged in basis points (v1)

Written 10 Dec 2026 (Brisbane), before any number of this test exists. US$0, no download.
**Owner (10 Dec), on the factor screen's result:** "Thats fine they are factors for scorecards."
**Why this is a new test, not a repeat.** In the full free-factor screen (`PREREG_2026-12-09_full-free-factor-screen_v1.md`, fs2) a
factor entered a scorecard only after passing alone (|t| >= 3 on train). Its own power line says a single factor cannot pass at 5m H4,
15m, 30m or 1h with seven years, so no scorecard was ever built at those bar lengths. The hand-picked scorecards S1-S4 used 3-8 votes
chosen by hand. Here every coded free factor votes with its train sign, nothing is screened by size, and votes are averaged inside a
family first so one family seen many ways (the lesson of NB-D and S1) cannot outvote the rest.

## Rows, years, outcome: exactly fs2
- The rows, bar lengths (1m, 5m, 15m, 30m, 1h), decision times, context (UP / DOWN / SIDE), outcome R (bp, signed by context,
  capped at 15:55), horizons H = 1 and 4 bars, and the smallest edge per cell (`EDGE` in `fs2_train2_v1.py`) are those of fs2,
  built by fs2's own `build()`; no factor is recoded. Daily cells (D0935, D1555) are left out: about 1,000 days cannot see their edges.
- `holdout_2021.keep` / `refuse` on every load. Never 2021, 2024, 2025, or anything from 20 Nov 2025 on.
- **Primary form (A):** factors that exist from 2016 (no (M) factor). Train 2016, 2018, 2020, 2023; judged 2017, 2019, 2022.
- **Second form (B), shown with its own words:** all factors including (M). Train 2020, 2023; judged 2019, 2022.
- Contexts pooled (one scorecard per bar length x horizon); context and gamma LOW / HIGH (`rb3.daystate`) shown as splits, not gated.

## The votes (fixed on train only)
1. For each factor number in a cell: cut points at its train 20th / 80th percentiles (factors with 5 or fewer values: lowest /
   highest value, as fs2). Gap = mean R in the top fifth minus the bottom fifth, per train year.
2. **Sign s** = the sign of the pooled train gap. **The vote is used** if its year gaps have sign s in at least 3 of the 4 train years
   (form B: 2 of 2), counting a year only with 5+ rows a side. No t, no size threshold. A factor with no usable cut votes 0 always.
3. Vote at a row: +s in the top fifth, -s in the bottom fifth, 0 otherwise or when the factor is missing.
4. **Family score** = mean of the used votes of that family that are non-missing at the row (0 if none). Families are the section
   headings of `CHECKLIST_2026-12-09_all-factors_v1.md`; the factor-to-family table is filled in below before any run and not changed.
5. **Score** = sum of family scores. Acts **with** the context: score >= its train 80th percentile and > 0; **against**: score <= its
   train 20th percentile and < 0. Percentiles from the train rows of the cell.

## Measure and words (audit method)
- **Gap** = mean R on "with" rows minus mean R on "against" rows, judged years, day-clustered standard error, one-sided p in the
  train direction (positive).
- **PASS:** p <= 0.05 / 10 (ten primary cells: 5 bar lengths x 2 horizons) AND the 95% range reaches the cell's smallest edge.
  **FAIL:** the whole 95% range is below the smallest edge. **NOT RESOLVED:** otherwise. Form B: same words, 0.05 / 10, separate.
- Shown, not gated: each judged year; hit rate; the context and gamma splits; the count of used votes per family; the same scorecard
  with equal points per factor (no family averaging); the "with" side alone against always-up on the same rows.
- **Luck check (shown):** 200 shuffles (seed 1210), within each year whole days swap outcomes slot for slot; the whole build (signs,
  kept votes, cut points) is redone on shuffled train; the judged gap's shuffle 95th percentile per cell.

## Power line and rehearsal (before the run)
- **Power line:** on dry-run rows with day-shuffled outcomes, plant a true gap equal to the cell's smallest edge, spread as many weak
  factor effects (each factor alone about a quarter of the edge, in half the families); report the share of 500 draws that PASS per cell.
  Cells under 50% are said plainly before the run.
- **Rehearsal:** (a) planted edge as above must PASS in the cells the power line says can see it; (b) noise (shuffled outcomes, no plant)
  must give no PASS in any cell, over 20 seeds at most 1 cell-seed PASS in total; (c) a check that no judged-year row reaches the vote,
  cut or percentile step (assert on the year of every row used in fitting).
- Independent review before the run; one run; the result file is made read-only.

## Factor-to-family table [filled by the builder from the checklist headings, committed before any run]
Rule used: a factor's family is the checklist heading its ID line sits under (sections 2-4 of
`CHECKLIST_2026-12-09_all-factors_v1.md`). [fill] Sections 3 and 4 have no theme subheading, so their factors form one family each
("3. IN-SCREEN-ONLY": S01-S04; "4. NOT-TESTED, Free": N01-N11). These two are status groups, not themes: N08 (ES lead), N05 (Kyle's
lambda), N01-N04 (pullback / levels) and N09-N10 (releases) share one family vote. Written as found; not regrouped.
Used: the 69 intraday factor numbers of fs2 (`FACTORS`); the daily ones (P19d, P20, P21a-d, P23, N11, P08d) are not, as the daily cells
are left out. Form A uses the 59 without (M); form B all 69. Code: `family()` in `sc5_train2_v1.py`.

| ID | fs2 column | family | bar lengths | forms |
|---|---|---|---|---|
| P01 | P01a, P01b | Pullbacks and bar structure (free) | 5m 15m 60m | A, B |
| P02 | P02a, P02b | Pullbacks and bar structure (free) | 5m 15m 60m | A, B |
| P03 | P03 | Pullbacks and bar structure (free) | 1m 5m 15m 60m | A, B |
| P04 | P04a, P04b | Pullbacks and bar structure (free) | 1m 5m | A, B |
| P05 | P05 | Pullbacks and bar structure (free) | 1m 5m 15m 60m | A, B |
| P06 | P06a, P06b | Pullbacks and bar structure (free) | 5m 15m | A, B |
| P07 | P07 | Pullbacks and bar structure (free) | 15m 30m | A, B |
| P08 | P08a, P08b, P08c | Pullbacks and bar structure (free) | 30m 60m | A, B |
| P09 | P09 | Pullbacks and bar structure (free) | 5m 15m | A, B |
| P10 | P10 | Pullbacks and bar structure (free) | 1m 5m | A, B |
| P11 | P11 | Pullbacks and bar structure (free) | all five | A, B |
| P12 | P12 | Pullbacks and bar structure (free) | 1m 5m | A, B |
| P13 | P13 | Pullbacks and bar structure (free) | 5m 15m 30m 60m | A, B |
| P14 | P14a, P14b | Pullbacks and bar structure (free) | 5m 15m 60m | A, B |
| P15 | P15a, P15b, P15c | Pullbacks and bar structure (free) | 1m 5m | A, B |
| P16 | P16a, P16b | Pullbacks and bar structure (free) | 15m 30m | A, B |
| P17 | P17a, P17b | Time, volatility and option-market (free) | all five | A, B |
| P18 | P18a, P18b | Time, volatility and option-market (free) | 15m 30m | A, B |
| P19 | P19 | Time, volatility and option-market (free) | 30m 60m | A, B |
| P22 | P22a, P22b | Time, volatility and option-market (free) | 1m 5m | A, B |
| P24 | P24a, P24b | Time, volatility and option-market (free) | 15m 30m | A, B |
| P25 | P25 | Cross-market (moomoo, from Nov 2018) | 5m 15m | B |
| P26 | P26a, P26b | Cross-market (moomoo, from Nov 2018) | 1m 5m | B |
| P27 | P27a, P27b | Cross-market (moomoo, from Nov 2018) | 30m 60m | B |
| P28 | P28 | Cross-market (moomoo, from Nov 2018) | 30m 60m | B |
| P29 | P29a, P29b | Cross-market (moomoo, from Nov 2018) | 15m 30m | B |
| P30 | P30 | Cross-market (moomoo, from Nov 2018) | 15m 30m | B |
| P31 | P31 | Cross-market (moomoo, from Nov 2018) | 30m 60m | B |
| S01 | S01 | 3. IN-SCREEN-ONLY | 5m 15m 30m | A, B |
| S02 | S02a, S02b | 3. IN-SCREEN-ONLY | 15m 30m 60m | A, B |
| S03 | S03 | 3. IN-SCREEN-ONLY | 30m 60m | A, B |
| S04 | S04 | 3. IN-SCREEN-ONLY | 1m 5m | A, B |
| N01 | N01a, N01b | 4. NOT-TESTED, Free | 1m 5m 15m | A, B |
| N02 | N02 | 4. NOT-TESTED, Free | 30m 60m | A, B |
| N03 | N03a, N03b | 4. NOT-TESTED, Free | 5m 15m | A, B |
| N04 | N04a, N04b, N04c | 4. NOT-TESTED, Free | 5m 15m 60m | A, B |
| N05 | N05 | 4. NOT-TESTED, Free | 1m 5m | A, B |
| N06 | N06 | 4. NOT-TESTED, Free | 15m 30m | A, B |
| N07 | N07a, N07b, N07c | 4. NOT-TESTED, Free | 30m 60m | A, B |
| N08 | N08a, N08b | 4. NOT-TESTED, Free | 1m 5m | A, B |
| N09 | N09a, N09b, N09c | 4. NOT-TESTED, Free | 30m 60m | A, B |
| N10 | N10 | 4. NOT-TESTED, Free | 1m 5m | A, B |

Factor numbers per family in each scorecard (before the train sign rule drops any):

| bar | form | Pullbacks | Time / vol / option | Cross-market (M) | In-screen-only | Not-tested free | total | families |
|---|---|---|---|---|---|---|---|---|
| 1m | A | 10 | 4 | - | 1 | 6 | 21 | 4 |
| 5m | A | 20 | 4 | - | 2 | 11 | 37 | 4 |
| 15m | A | 16 | 6 | - | 3 | 8 | 33 | 4 |
| 30m | A | 8 | 7 | - | 4 | 8 | 27 | 4 |
| 60m | A | 13 | 3 | - | 3 | 10 | 29 | 4 |
| 1m | B | 10 | 4 | 2 | 1 | 6 | 23 | 5 |
| 5m | B | 20 | 4 | 3 | 2 | 11 | 40 | 5 |
| 15m | B | 16 | 6 | 4 | 3 | 8 | 37 | 5 |
| 30m | B | 8 | 7 | 7 | 4 | 8 | 34 | 5 |
| 60m | B | 13 | 3 | 4 | 3 | 10 | 33 | 5 |

## Builder's choices [fill] (sc5_train2_v1.py; nothing else in the rules above is changed)
1. A factor value that is NaN or infinite is missing: it votes 0 and is not counted in its family's mean (fs2 put +inf of P12 / P02a in
   the top fifth on train but dropped it on judged; here both sides treat it alike).
2. Cut points, train gaps and the 3-of-4 rule reuse fs2's `cutmask` / `apply_cut` (so a factor with fewer than 60 finite train values
   has no usable cut and votes 0) and `MIN_YEAR` = 5. The pooled train gap is over all train rows (not the mean of the year gaps).
3. Scores are rounded to 6 decimals before the percentile step, so equal scores compare equal.
4. Luck check: fs2's `perms` (whole days swap slot for slot within each year, seed 1210) on the outcome grid; a shuffled slot with no
   outcome counts 0 (as fs2); the shuffle redoes signs, kept votes and score percentiles (cut points depend on factor values only,
   so they do not change). Shown per cell: shuffle median, 95th percentile, share of shuffles at or above the judged gap.
5. "With side alone against always-up": on judged "with" rows, mean signed R, mean unsigned R (always up), and their difference with a
   day-clustered se. Hit rate: share of R > 0 (signed) on "with" rows and on "against" rows. Gamma split also shows "unknown" days.
6. Power line and rehearsal rows: fs2's `build` on the four train years 2016, 2018, 2020, 2023 only (the dry run; form B needs the
   (M) bars of 2020 / 2023). Each judged year is played by a train year's factor rows with freshly day-shuffled outcomes scaled by
   the ratio of mean prior-day VIX (fs2's `year_info`, date and VIX columns only): form A 2017 <- 2016, 2019 <- 2018, 2022 <- 2020;
   form B 2019 <- 2023, 2022 <- 2020. Train years play themselves with their own shuffled outcomes.
7. Planted edge: each draw picks at random half of the families of the cell (rounded down, at least 1); every usable factor in them gets
   +delta in its top fifth and -delta in its bottom fifth (sign +; the fitted sign does not know this); delta is set so that the
   scorecard of planted votes only (true signs, family-averaged, train percentiles) has a true judged gap equal to the edge. The
   resulting single-factor gap is reported (the rules say "about a quarter of the edge"; it is what the calibration gives, see below).
8. Rehearsal (a): one planted draw per cell through the run's own `cell_report` (words, splits, 200-shuffle luck check); "cells the power
   line says can see it" = power 80% or more. (b): 20 noise seeds per cell, judged per form (at most 1 cell-seed PASS in each form's
   200). (c): the guard `only_train` raises on any non-train or judged row at the cut, vote and percentile steps (not an `assert`,
   so it survives `python -O`); the rehearsal also feeds it a judged row (must raise) and replaces every judged outcome by wild values
   (signs, kept votes and thresholds must not move).

## Power line and rehearsal: results (before any run)
`sc5_train2_v1.py rehearse` on train2, 10 Dec 2026 08:21-08:44 Brisbane (1,407 s), `sc5_rehearsal_v1.json` (train2 `~/mm/ag_work/`
and a local copy). Dry run on 2016 / 2018 / 2020 / 2023 only (rows 1m 381,232; 5m 75,388; 15m 24,745; 30m 11,840; 60m 5,886), outcomes
shuffled by whole days before any use; no real gap was computed. 500 draws per cell; PASS = the run's rule (one-sided p <= 0.005 and
the 95% range reaching the edge). "Judged gap" = median over draws of the fitted scorecard's judged gap; "one factor" = median
single-factor top-minus-bottom gap of the planted factors, as a share of the edge.

| cell | edge (bp) | A: power | A: judged gap / se | A: planted factors, one factor | B: power | B: judged gap / se | B: planted factors, one factor |
|---|---|---|---|---|---|---|---|
| 1m H1 | 1.6 | **32%** | 1.32 / 0.03 | 10, 0.61 | **11%** | 1.16 / 0.04 | 8, 0.57 |
| 1m H4 | 1.7 | **32%** | 1.39 / 0.07 | 10, 0.61 | **30%** | 1.25 / 0.10 | 8, 0.57 |
| 5m H1 | 1.8 | 50% | 1.54 / 0.14 | 15, 0.36 | **49%** | 1.43 / 0.19 | 15, 0.44 |
| 5m H4 | 2.2 | 76% | 1.80 / 0.39 | 22, 0.40 | 68% | 1.67 / 0.49 | 15, 0.44 |
| 15m H1 | 2.1 | 87% | 1.74 / 0.40 | 19, 0.40 | 63% | 1.61 / 0.53 | 12, 0.37 |
| 15m H4 | 3.4 | **42%** | 2.81 / 1.19 | 14, 0.40 | **18%** | 2.45 / 1.49 | 14, 0.40 |
| 30m H1 | 2.5 | **38%** | 1.75 / 0.77 | 12, 0.42 | **15%** | 1.45 / 1.05 | 15, 0.39 |
| 30m H4 | 5.2 | **19%** | 3.46 / 2.03 | 15, 0.42 | **7%** | 2.93 / 2.59 | 14, 0.39 |
| 60m H1 | 3.4 | **19%** | 2.39 / 1.48 | 16, 0.40 | **6%** | 1.90 / 1.96 | 13, 0.45 |
| 60m H4 | 8.8 | **30%** | 6.98 / 3.38 | 16, 0.40 | **9%** | 5.00 / 4.21 | 14, 0.38 |

**Under 50%, said plainly.** Form A: 1m H1, 1m H4, 15m H4, 30m H1, 30m H4, 60m H1, 60m H4 (7 of 10; 5m H1 is exactly 50%). Form B:
every cell except 5m H4 and 15m H1 (8 of 10). Only form A 15m H1 reaches 80%.
**Why 1m is low although its standard error is tiny:** the fitted scorecard recovers about 75-85% of the planted gap (median judged gap
1.32 against a true 1.6 at 1m H1), because the families without a planted effect still vote, with their own fitted signs, and dilute
the score that picks the "with" and "against" rows. At 1m the 95% range is only about +/-0.06 bp wide, so a recovered 1.32 bp cannot
reach a 1.6 bp edge: those draws are FAIL, not NOT RESOLVED. At 15m-60m the shortfall plus wide ranges give NOT RESOLVED.
**Single-factor gaps** come out at 0.36-0.61 of the edge, not the "about a quarter" the rules describe: with 4-5 families, half of
them planted, the true scorecard gap equals the edge only if each planted factor is that strong (builder's choice 7).

**Rehearsal (a), planted edge through the run path (one draw per cell, same family pick in every cell: form A "Pullbacks" + "4.
NOT-TESTED, Free"; form B "Cross-market" + "4. NOT-TESTED, Free"):** the only cell the power line says can see it (power 80%+, form A
15m H1) gave **FAIL** (judged gap 1.23 bp, range 0.43 to 2.04, edge 2.1). **(a) is not met as written.** Other cells: form A 0 PASS
(1m-15m FAIL with judged gaps 0.74-1.23 bp, i.e. 45-60% of the planted edge; 30m H1, 30m H4, 60m H4 NOT RESOLVED; 60m H1 FAIL);
form B PASS at 5m H1 (1.59 bp), 15m H1 (1.88), 30m H1 (2.69); 1m H1 and H4 FAIL; the rest NOT RESOLVED. This draw recovered less
of the planted gap than the median draw in every form A cell, so the family pick it used is a hard one; the run path itself executed
every branch (words, years, contexts, gamma, hit rates, family vote counts, equal points per factor, always-up, 200-shuffle luck check).
**Rehearsal (b), noise, 20 seeds x 10 cells:** form A 0 PASS in 200 cell-seeds; form B 1 PASS (5m H4, seed 6) in 200. **Met** (at most 1).
**Rehearsal (c):** the guard checked the year of every row used at the cut, vote and percentile steps (all calls, all cells, both
forms) and raised when fed a judged row; replacing every judged outcome by wild values moved no sign, kept vote or threshold in any
of the 10 bar x form tables. **Met.**
Not run: `run`. Nothing has been read on judged years.

## Bug clause
A defect found after the run is written here as an erratum with its effect; the run is redone only if the defect changes which rows or
votes are used, and both results are shown.

## AMENDMENT v2 (10 Dec 2026, Claude; before any judged number; the rehearsal under v1 failed its own check)
**What v1's rehearsal showed (`sc5_rehearsal_v1.json`, dry-run rows only):** power under 50% in 7 of 10 form A cells and 8 of 10 form B
cells; rehearsal (a) failed (form A 15m H1, the only 80% cell, gave FAIL on a planted edge). Cause found by the builder: only 4-5
families, two of them status groups rather than themes (S01-S04 one vote; N01-N11, i.e. ES lead, Kyle's lambda, pullbacks, pivots and
release timing, one vote). The families without an effect vote with fitted noise signs and dilute the score; the method recovered
about 75-85% of the planted gap. v1 is not run.
**Changes (everything else in v1 stands):**
1. **Family = checklist ID.** Each factor ID (P01 ... N10) is one vote: its sub-numbers (e.g. P15a/b/c) are averaged as in v1 step 4,
   then the IDs are summed. 21-40 votes per cell instead of 4-5. No hand grouping by theme (it would be a judgment made with the
   factor list in view); the 3-of-4 train-year sign rule stays per factor number. The v1 family table is kept for reference only.
2. **Power is measured on what the scorecard captures.** Planting as v1 [fill 7] but in a random half of the IDs, and the planted
   strength is set so that the median judged gap of the method's own fitted scorecard (fitted signs, kept votes, train percentiles)
   equals the cell's edge. Power = share of 500 draws that PASS. Reason: PASS asks whether the scorecard as built earns the edge; v1
   asked about an ideal scorecard the method cannot see. The single-factor gap this implies is reported per cell.
3. **Cells run:** all 10 in each form, words as v1, alpha 0.05 / 10. Cells under 50% power are named before the run as cells that can
   mostly only say NOT RESOLVED or FAIL.
4. Rehearsal (a): every cell with v2 power 80%+ must PASS on its planted draw; if any does not, stop and report (no run). (b), (c) as v1.

### Amendment v2: builder's choices [fill] (`sc5_train2_v1.py`, md5 1cfd3279...)
- v1 code path kept: `rehearse_v1` mode (heading families, v1 planting), output `sc5_rehearsal_v1.json`. `rehearse` and `run` are v2;
  `run` writes `sc5_result_v2.json` (refuses if it exists, made read-only).
- Planting: every usable factor of a random half of the usable IDs (rounded down, at least 1) gets +s in its top fifth and -s in its
  bottom fifth; s (bp per vote) is one number per cell.
- Calibration: 100 fixed draws (noise and planted IDs held fixed at every step); start s = edge / 8; ratio steps until bracketed, then
  bisection on log s; stop when the median judged gap of the fitted scorecard is within 1% of the edge (at most 14 steps; all cells
  converged in 2-8). Power then uses 500 fresh draws at that s. Single-factor gap = median over planted factors of its top-minus-bottom
  planted gap on judged rows, median over the first 50 power draws.
- Rehearsal (a): one planted draw per cell at the calibrated s, through `cell_report` (the run's own path, 200-shuffle luck check);
  the draw's seed differs per cell (in v1 every cell used the same seed and so the same family positions).

### Amendment v2: power line and rehearsal, results (before any run)
`rehearse` on train2, 10 Dec 2026 08:49-09:18 Brisbane (1,742 s), `sc5_rehearsal_v2.json`, `sc5_rehearse_v2.log`. Same dry run as v1
(train years only, outcomes day-shuffled before any use; no real gap computed). Columns: power (500 draws), planted strength s
(bp per vote), median judged gap over the 500 power draws / median se, IDs in the cell, implied single-factor gap (bp, share of edge).

| cell | edge | A power | A s | A gap / se | A IDs | A one factor | B power | B s | B gap / se | B IDs | B one factor |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1m H1 | 1.6 | 66% | 0.45 | 1.68 / 0.03 | 14 | 1.13 (0.70) | 58% | 0.42 | 1.57 / 0.04 | 15 | 1.02 (0.64) |
| 1m H4 | 1.7 | 71% | 0.46 | 1.71 / 0.08 | 14 | 1.14 (0.67) | 78% | 0.46 | 1.73 / 0.10 | 15 | 1.11 (0.65) |
| 5m H1 | 1.8 | **80%** | 0.29 | 1.85 / 0.13 | 23 | 0.79 (0.44) | **81%** | 0.29 | 1.81 / 0.18 | 25 | 0.71 (0.39) |
| 5m H4 | 2.2 | **89%** | 0.35 | 2.20 / 0.38 | 23 | 1.00 (0.45) | **89%** | 0.38 | 2.21 / 0.49 | 25 | 0.91 (0.41) |
| 15m H1 | 2.1 | **89%** | 0.33 | 2.07 / 0.38 | 20 | 0.81 (0.39) | **87%** | 0.33 | 2.13 / 0.50 | 23 | 0.77 (0.37) |
| 15m H4 | 3.4 | 65% | 0.53 | 3.39 / 1.10 | 20 | 1.30 (0.38) | 32% under 50 | 0.50 | 2.91 / 1.40 | 23 | 1.13 (0.33) |
| 30m H1 | 2.5 | 72% | 0.45 | 2.54 / 0.76 | 16 | 1.30 (0.52) | 53% | 0.51 | 2.67 / 1.00 | 21 | 1.27 (0.51) |
| 30m H4 | 5.2 | 53% | 1.06 | 5.32 / 2.01 | 16 | 3.25 (0.63) | 36% under 50 | 1.10 | 5.52 / 2.53 | 21 | 2.59 (0.50) |
| 60m H1 | 3.4 | 46% under 50 | 0.56 | 3.58 / 1.45 | 16 | 1.80 (0.53) | 28% under 50 | 0.70 | 3.51 / 1.91 | 19 | 2.19 (0.65) |
| 60m H4 | 8.8 | 59% | 1.52 | 10.00 / 3.41 | 16 | 4.98 (0.57) | 27% under 50 | 1.47 | 7.83 / 4.21 | 19 | 4.32 (0.49) |

**Under 50%, named before any run (cells that can mostly only say NOT RESOLVED or FAIL):** form A 60m H1; form B 15m H4, 30m H4,
60m H1, 60m H4. **80% or more:** A 5m H1, 5m H4, 15m H1; B 5m H1, 5m H4, 15m H1.
At 1m the range is about +/-0.06-0.2 bp, so power there is the share of draws whose captured gap lands at or above the edge (the
spread comes from which IDs are planted, not from noise): 58-78% by construction of the median rule.
The implied single-factor gap is 0.33-0.70 of the edge (about 0.4 at 5m-15m, 0.65-0.70 at 1m), not a quarter.
**Calibration drift (shown):** the median judged gap on the 500 fresh draws differs from the 100-draw calibration median by up to
about +/-14% in the cells with wide ranges (A 60m H4 10.0 vs 8.74; B 15m H4 2.91 vs 3.40; B 60m H4 7.83 vs 8.80); within 3% at 1m-15m H1.

**Rehearsal (a): NOT MET. Stop: no run.** Of the six cells at 80%+, five gave PASS on their planted draw (A 5m H1 1.97 bp, A 5m H4
1.65, B 5m H1 1.89, B 5m H4 1.76, B 15m H1 1.77); **form A 15m H1 (power 89%) gave FAIL**: judged gap 0.67 bp, range 0.004 to 1.34,
edge 2.1 (planted IDs N01, P02, P03, P05, P06, P09, P14, P18, P24, S01; 16 factors; 20 votes kept). Other cells, shown: A 1m H1, 15m
H4, 30m H1, 60m H1, 60m H4 PASS; A 1m H4 FAIL (1.53, range to 1.68 vs 1.7); A 30m H4 NOT RESOLVED; B 1m H1 / H4 FAIL (1.47, 1.36);
B 30m H1, 60m H1 PASS; B 15m H4, 30m H4, 60m H4 NOT RESOLVED. 5 of 6 at an expected ~87% each is a plausible draw (about 1 in 3 for
at least one miss), but the rule says every such cell must PASS, so it is not met.
**Rehearsal (b): met.** Noise, 20 seeds x 10 cells: form A 0 PASS in 200; form B 1 PASS in 200 (60m H1, seed 17).
**Rehearsal (c): met.** The guard checked every row at the cut, vote and percentile steps and refused a judged row; wild judged
outcomes moved no sign, kept vote or threshold in any of the 10 bar x form tables.
Not run: `run`. Nothing has been read on judged years.

## AMENDMENT v3 (10 Dec 2026, Claude; before any judged number; fake-data rehearsal only so far)
**v2 rehearsal (commit 422dd3f):** five of six 80%+ cells PASS on their one planted draw; form A 15m H1 (power 89%) FAIL (0.67 bp,
edge 2.1). Stopped as written. **The v2 rule (a) was badly designed, said plainly:** with six cells at about 87% power, all six pass a
single draw only about 0.87^6 = 43% of the time, so the rule fails a correct method more often than not. It is replaced; the failed draw
is not waved away but checked for a bug first:
1. **Path check (bug test):** the failed draw (same seed, same planted IDs, same noise) is rerun through the power-line path; its gap
   must equal the run path's 0.67 bp to 1e-6. Same for one passing draw. If not equal, that is a bug: fix, record, rehearse again.
2. **Tail check:** the share of the cell's 500 power draws with a gap at or below 0.67 bp is reported.
3. **New (a):** 20 planted draws per 80%+ cell through the run's own code path (the 200-shuffle luck check off for these draws only).
   Met if the pooled PASS share over these cells is at least 70% AND no cell is below 50%.
4. **Calibration** on 300 fixed draws instead of 100 (the drift of up to 14% seen in wide cells), then power redone on 500 fresh draws.
(b), (c) and all run rules as v2.

### Amendment v3: results (before any run)
`sc5_train2_v1.py` (md5 05a79568...; modes `rehearse` = v3, `pathcheck`, `rehearse_v2`, `rehearse_v1`, `run`). `rehearse` on train2, 10 Dec
2026 09:24-10:07 Brisbane (2,539 s), `sc5_rehearsal_v3.json`, `sc5_rehearse_v3.log`. Same dry run (train years only, outcomes
day-shuffled before any use; no real gap computed). [fill] Power draws use a seed apart from the calibration draws (fresh); the v3 (a)
draws use seeds (cell, k), k = 0..19; the 200-shuffle luck check is off for those draws only.
**1. Path check: no bug.** The v2 failed draw (form A 15m H1; v2 calibration redone exactly on its 100 draws, strength 0.331612 bp per
vote; same seed, planted IDs N01, P02, P03, P05, P06, P09, P14, P18, P24, S01, same noise): run path (`cell_report`) 0.670496090 bp, FAIL;
power-line path (`evaluate` on noise + plant) 0.670496090 bp, FAIL; difference 0.0. A passing draw (form A 5m H1): both paths
1.973712389 bp, PASS; difference 0.0. No noise value was missing at any planted row (the one place the two paths could differ). v2's
500 power draws redone give the same power (89%, 80%). No erratum.
**2. Tail check:** the failed draw's 0.67 bp is at the far low end: 0.8% of v2's 500 draws (v2 strength) and 0.4% of v3's 500 fresh
draws (v3 strength) have a gap at or below it (v2 draws: 1st percentile 0.76, 5th 1.08, median 2.07 bp). A rare draw, not a path fault.
**3. Power (calibration on 300 fixed draws, 500 fresh draws):** power; strength s (bp per vote); median judged gap / se over the
500 fresh draws; implied single-factor gap (bp, share of edge).

| cell | edge | A power | A s | A gap / se | A one factor | B power | B s | B gap / se | B one factor |
|---|---|---|---|---|---|---|---|---|---|
| 1m H1 | 1.6 | 55% | 0.43 | 1.59 / 0.03 | 1.14 (0.71) | 60% | 0.43 | 1.60 / 0.04 | 1.04 (0.65) |
| 1m H4 | 1.7 | 64% | 0.45 | 1.67 / 0.08 | 1.16 (0.68) | 69% | 0.44 | 1.65 / 0.10 | 1.07 (0.63) |
| 5m H1 | 1.8 | **81%** | 0.30 | 1.82 / 0.13 | 0.74 (0.41) | **82%** | 0.30 | 1.78 / 0.18 | 0.72 (0.40) |
| 5m H4 | 2.2 | **88%** | 0.35 | 2.15 / 0.38 | 0.92 (0.42) | **89%** | 0.39 | 2.26 / 0.50 | 0.92 (0.42) |
| 15m H1 | 2.1 | **90%** | 0.34 | 2.20 / 0.38 | 0.78 (0.37) | **85%** | 0.34 | 2.13 / 0.50 | 0.72 (0.35) |
| 15m H4 | 3.4 | 65% | 0.55 | 3.34 / 1.11 | 1.36 (0.40) | 41% under 50 | 0.54 | 3.33 / 1.42 | 1.40 (0.41) |
| 30m H1 | 2.5 | 69% | 0.45 | 2.39 / 0.76 | 1.38 (0.55) | 49% under 50 | 0.50 | 2.59 / 1.00 | 1.30 (0.52) |
| 30m H4 | 5.2 | 48% under 50 | 1.02 | 5.08 / 2.00 | 2.84 (0.55) | 37% under 50 | 1.13 | 5.55 / 2.52 | 3.08 (0.59) |
| 60m H1 | 3.4 | 40% under 50 | 0.55 | 3.26 / 1.44 | 1.93 (0.57) | 27% under 50 | 0.69 | 3.36 / 1.90 | 1.95 (0.57) |
| 60m H4 | 8.8 | 50% | 1.41 | 8.64 / 3.41 | 4.42 (0.50) | 31% under 50 | 1.60 | 8.88 / 4.24 | 4.71 (0.54) |

**Under 50%, named before any run (can mostly only say NOT RESOLVED or FAIL):** form A 30m H4, 60m H1; form B 15m H4, 30m H1, 30m H4,
60m H1, 60m H4. **80% or more:** A and B 5m H1, 5m H4, 15m H1. Calibration drift (median on fresh draws vs the 300-draw target) is now
within about +/-7% (largest B 30m H4 +7%, A 15m H1 +5%, A 30m H1 -5%); it was up to +/-14% with 100 draws.
**4. Rehearsal (a): MET.** 20 planted draws per 80%+ cell through `cell_report`: A 5m H1 18/20, A 5m H4 19/20, A 15m H1 18/20, B 5m H1
15/20, B 5m H4 20/20, B 15m H1 16/20; pooled 106/120 = 88% (rule: at least 70%), lowest cell 75% (rule: no cell below 50%). Every
non-PASS was FAIL.
**Rehearsal (b): met.** Form A 0 PASS in 200 cell-seeds; form B 1 (60m H1, seed 17; the same one as v2).
**Rehearsal (c): met.** Guard checked every row at the cut, vote and percentile steps and refused a judged row; wild judged outcomes
moved no sign, kept vote or threshold in any of the 10 tables.
Not run: `run`. Nothing has been read on judged years.

## Before the run (10 Dec 2026): review GO (`REVIEW_2026-12-10_sc5_v1.md`, no blocking defect). Fixed before the run, no rule changed:
N1 a start marker (`sc5_result_v2.json.started`, created once; a second `run` refuses even if the first died part-way); N2 the result
file records the script md5, the rule version and the start time. Run under nohup, output to `sc5_run_v1.log`, HOLDOUT_READ unset.
Reading note from the review (N5): compare each gap with its luck-check median / 95th percentile and its context split, not with 0.

## RESULT (10 Dec 2026, run 00:32-00:38 UTC on train2, `sc5_result_v2.json` read-only, script md5 ea7dc701...): 0 PASS
**Form A:** 0 PASS, 9 FAIL, 1 NOT RESOLVED. **Form B:** 0 PASS, 6 FAIL, 4 NOT RESOLVED. Gap = with minus against, judged years, bp.

| cell | A word | A gap [95%] | B word | B gap [95%] | edge |
|---|---|---|---|---|---|
| 1m H1 | FAIL | 0.05 [0.01, 0.09] | FAIL | 0.07 [0.01, 0.13] | 1.6 |
| 1m H4 | FAIL | 0.11 [-0.02, 0.24] | FAIL | 0.29 [0.13, 0.45] | 1.7 |
| 5m H1 | FAIL | 0.21 [-0.01, 0.44] | FAIL | 0.22 [-0.09, 0.54] | 1.8 |
| 5m H4 | FAIL | 0.17 [-0.45, 0.78] | FAIL | 0.05 [-0.86, 0.96] | 2.2 |
| 15m H1 | FAIL | 0.77 [0.14, 1.40] | FAIL | 1.00 [0.12, 1.89] | 2.1 |
| 15m H4 | FAIL | 0.75 [-0.86, 2.36] | FAIL | 0.00 [-2.66, 2.67] | 3.4 |
| 30m H1 | FAIL | 0.30 [-0.94, 1.54] | NOT RESOLVED | 1.27 [-0.51, 3.05] | 2.5 |
| 30m H4 | FAIL | -1.54 [-5.13, 2.06] | NOT RESOLVED | 1.58 [-3.75, 6.91] | 5.2 |
| 60m H1 | NOT RESOLVED | 2.32 [-0.26, 4.90] | NOT RESOLVED | 3.66 [0.17, 7.15] | 3.4 |
| 60m H4 | FAIL | 3.62 [-0.92, 8.15] | NOT RESOLVED | 9.10 [0.92, 17.27] | 8.8 |

**Shown, not gated.**
- Luck check: 11 of 20 cells are above their shuffle 95th percentile (all four 1m, A 5m H1, both 15m H1, B 30m H1, A and B 60m H1,
  B 60m H4). The combined factors carry real information, but at 1m-15m it is a quarter to a half of the edge.
- The "with" side alone does not beat always-up at 1m-15m (differences -0.03 to +0.11 bp); the gap comes mostly from the "against"
  side. At 60m the gaps lean on 2022 (A 60m H4: 2017 +1.7, 2019 -1.9, 2022 +12.1; B 60m H4: 2019 -3.6, 2022 +21.9).
- Gamma split: LOW > HIGH in 13 of 20 cells, by a lot at 15m-60m (A 15m H1 1.35 vs 0.28; A 60m H1 4.16 vs 0.39; B 30m H1 2.38 vs 0.27;
  B 60m H4 13.3 vs 5.4). Seen after the run; not evidence.
- Equal points per factor (no ID averaging): same words except B 60m H1 PASS (4.64 bp [1.37, 7.92]); shown only, not the rule.
**Mechanism.** Adding every free factor gives a real but small lean: it beats luck in about half the cells, but nothing like the 2 bp
an option needs at 5m-15m, and at 30m-60m there are too few decision rows (one per bar close) to tell a 2-9 bp edge from noise.
**Next test (sc6, rules first).** (1) All factors: these 46, the 44 tested before 9 Dec, and the 38 free untested ones from
`CHECKLIST_2026-12-10_factors-addendum-carbon-etc_v1.md`, with daily-state factors voting on every intraday row and factors of
several bar lengths voting together. (2) Decisions every 5 minutes with 30- and 60-minute horizons (overlapping, day-clustered), so the
long horizons, where the gaps are larger, get about 6-12 times the rows. (3) Gamma LOW as a pre-registered split cell, written before
the run. Power line and rehearsal first, as here.
