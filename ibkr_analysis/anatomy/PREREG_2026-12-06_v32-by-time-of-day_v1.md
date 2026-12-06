# PREREG 6 Dec 2026: does v3.2 improve in the first two hours? v3.2's learned model split by time of day (written before any split is computed)

Owner, 6 Dec 2026: "lets experiment just trading on first two hours, does my v3.2 improve, also segment time". v3.2's best form (the learned model with order flow,
`PREREG_2026-12-06_learned-orderflow_v2.md` / `PREREG_2026-12-06_learned-v2-oos-2022-2025_v1.md`) was about +0.5 bp a trade at best, never split by time.

## Rows and predictions (reproduced, nothing re-tuned)
- Rows: `fr_out/learn_rows_v2_2019_2020.parquet` and `fr_out/learn_rows_v2_2022_2025.parquet` (5-minute grid 09:40-15:30, outcome = the owner's exits, call and put
  in bp; side picked by the sign of the prediction).
- Build 2019-2020: out-of-fold predictions exactly as `fr_learn_v2.py` (HistGradientBoosting max_depth 3, lr 0.05, 200 iterations, leaf 200, seed 0, 5 folds by day).
- Check 2022-2025: the frozen model (same settings, fitted on all 2019-2020 rows) as `fr_learn_v2_oos.py`. Top fifth = |prediction| at or above the period's 80th
  percentile (the judged design).
## Time segments (decision minute m, END-labelled)
S1 09:30-10:00 (m <= 600), S2 10:00-11:30 (600 < m <= 690), S3 11:30-13:30 (690 < m <= 810), S4 13:30-16:00 (m > 810). First two hours = S1 + S2.
## Measures
For all picks and the top fifth, per segment and for first-two-hours vs the rest: mean result a trade (bp), side skill ((own side - other side) / 2), day-clustered
bootstrap 95% bounds (4,000), counts, by year.
## Read (fixed now)
- PASS ("v3.2 improves in the first two hours"): on BUILD the top fifth's first-two-hours mean is above the rest-of-day mean, AND on CHECK (read once) its
  first-two-hours mean is above 0 with a 95% bound above 0 and above the rest-of-day mean.
- Cost bar stated now: a same-day at-the-money option needs about 4-5 bp of SPY move a trade over 15-30 minutes to break even (modules 1-2, A4); a pass below that
  is not yet money.
## Checks
Reproduction check: the check-period top-fifth totals must equal the judged run (+0.07 bp result, 14,362 rows, `fr_out/learn_v2_oos_2022_2025.json`) before any split.
An independent reviewer reads the code before the split is read.

## Run note (6 Dec 2026)
Reproduction check passed (14,362 top-fifth rows, +0.069595 bp, identical to the judged run). The run's last line, printed to show the reproduction, also showed the
overall verdict (PASS false) before the review returned; the segment figures were not read until the review.

## Amendment 1 (6 Dec 2026, after the independent review: no bug; the overall verdict FAIL had already been seen with the reproduction line)
Added as reporting (it can only add detail; a FAIL cannot become a PASS): the paired day difference first-two-hours minus rest with its bootstrap bound; side skill
and the result per segment; calls and puts apart; always-call per segment; per year; a flag for a mean at or above the 4 bp cost bar; the build top fifth reproduced
(7,086 rows, side skill +0.4675 bp). S1 is relabelled 09:40-10:00 (the grid has no decision before 09:40, so the owner's first-five-minute edge is not tested here).
Because 2022-2025 had already been read once for this model, this split is a second, subgroup read: any positive finding is exploratory and would need forward days.
