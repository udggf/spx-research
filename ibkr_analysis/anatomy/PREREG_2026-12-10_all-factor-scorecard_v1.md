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
(to be filled)

## Bug clause
A defect found after the run is written here as an erratum with its effect; the run is redone only if the defect changes which rows or
votes are used, and both results are shown.
