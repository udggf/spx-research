# PREREG sc6: every free factor from both checklists votes, decisions every 5 minutes, held 30 or 60 minutes (v1)

Written 10 Dec 2026 (Brisbane), before any number of this test exists. US$0, no download. Owner (10 Dec): "Thats fine they are factors
for scorecards"; after sc5: "Gi" (go).
**What sc5 showed** (`PREREG_2026-12-10_all-factor-scorecard_v1.md`, RESULT): the 46-factor scorecard beat luck in 11 of 20 cells but
captured only a quarter to a half of the edge at 1-15 minutes; at 30-60 minutes the gaps were larger (2-9 bp) but one decision per bar
close gave too few rows to resolve them. **What sc6 changes:** (1) all free factors, not 46: the free lines of
`CHECKLIST_2026-12-09_all-factors_v1.md` (111) and of `CHECKLIST_2026-12-10_factors-addendum-carbon-etc_v1.md` (C01-C66), whatever
their earlier test status; (2) factors from several bar lengths and the daily state vote together on the same row; (3) a decision every
5 minutes with a 30- or 60-minute hold, so the long horizons get about 6-12 times the rows; (4) outcome not signed by context; (5) a
low-gamma cell written down now (sc5 showed LOW > HIGH in 13 of 20 cells after the run; this is its fair test).

## Rows and outcome
- SPY 1-minute bars as fs2 (`lockbox_build/base`, start-labelled). `holdout_2021.keep` / `refuse` on every load of every input.
  Never 2021, 2024, 2025, or anything from 20 Nov 2025 on.
- **Decisions** at every 5-minute close from 09:35 to 14:55 New York (65 a day). Half days are not decision days.
- **Outcome** R_H = close(T + H) / close(T) - 1 in bp, H = 30 and 60 minutes; not signed by context.
- **Train** 2016, 2018, 2020, 2023; **judged** 2017, 2019, 2022. Form B (with the moomoo factors, from 20 Nov 2018): train 2020, 2023;
  judged 2019, 2022.
- **Smallest edge** (audit formula, (0.8 + 0.9 x hours) x 2): 30 minutes 2.5 bp, 60 minutes 3.4 bp.

## Factors
- **Included:** every factor labelled FREE-NOW or FREE-FROM-2018-11 in either checklist that can be coded from its line as written.
  Left out, and listed by ID before any run: PAID, FREE-FORWARD, VAGUE, and any line that cannot be coded as written (each with the
  reason). A factor already coded in fs2 is reused from `fs2_train2_v1.build()` unchanged; others are coded in `sc6_factors_v1.py`
  with a fixture check per factor (hand-worked values on a few synthetic bars).
- **Reading at a decision:** each factor at each bar length its line names (1, 5, 15, 30, 60 minutes), from the last bar completed at
  or before T. Daily factors use only data up to the previous close (or the open, for lines read at 09:35) and vote on every row of
  the day. Nothing with a time stamp after T.
- **Form A:** factors not needing moomoo. **Form B:** all.

## Votes and score (as sc5 v2, fitted on train rows only)
1. Per factor number: train 20th / 80th percentiles as cut points (5 or fewer values: lowest / highest). Train gap = mean R_H in the
   top fifth minus the bottom fifth, per train year and pooled. Sign s = sign of the pooled gap.
2. **Used** if the year gaps have sign s in at least 3 of 4 train years (form B: 2 of 2), a year counting only with 5+ rows a side.
3. Vote: +s in the top fifth, -s in the bottom, 0 otherwise or missing.
4. **ID vote** = mean of the used, non-missing votes of that ID's numbers (all its bar lengths and sub-numbers); 0 if none.
5. **Score** = sum of ID votes. **Long** when score >= its train 80th percentile and > 0; **short** when <= its train 20th percentile and < 0.
   Fitted separately for each horizon and form.

## Cells, measure, words
- **Eight cells:** {30 min, 60 min} x {form A, form B} x {all days, gamma-LOW days}. The gamma-LOW cell uses the same fitted score and
  thresholds; only its judged rows are restricted to LOW days (`rb3_train2_v1.daystate`: yesterday's GEX / 20-day dollar volume at or
  below its 126-day median; days with no state are left out of this cell).
- **Gap** = mean R_H on long rows minus mean R_H on short rows, judged years, day-clustered standard error, one-sided p.
- **PASS:** p <= 0.05 / 8 AND the 95% range reaches the edge. **FAIL:** the whole 95% range is below the edge. **NOT RESOLVED:** otherwise.
- **Shown, not gated:** each judged year; long side alone vs always-up and short side alone vs always-down on the same rows; hit rates;
  the gamma split in the all-days cells; the luck check (200 whole-day shuffles within year, seed 1211, whole fit redone); count of
  used votes per ID; equal points per factor number instead of per ID.

## Power line, rehearsal, review (before the run)
- **Power line:** as sc5 v3: plant in a random half of the IDs, strength calibrated on 300 fixed draws so the median judged gap of the
  method's own fitted score equals the edge; power = PASS share over 500 fresh draws, per cell. Cells under 50% named before the run.
- **Rehearsal:** (a) 20 planted draws per cell with power 80%+, through the run's own code path: pooled PASS share >= 70% and no cell
  below 50%; (b) noise only, 20 seeds x 8 cells: at most 1 PASS per form; (c) a guard that refuses any judged or held-out row at the
  cut, vote and threshold steps, plus a test that wild judged outcomes move no fitted quantity.
- Factor fixtures all pass. Independent review: GO needed. Then one run under nohup, a start marker (a second run refuses), the
  result file read-only with the script md5.

## Bug clause
A defect found after the run is written here as an erratum with its effect; the run is redone only if it changes which rows or votes are
used, and both results are shown.
