# PREREG: the owner labels the chart state at a cut-off; do his labels split the next hour? (v1)

Written 9 Dec 2026 ~17:00 AEST, before any chart is built or labelled. Owner, 9 Dec: "One label per chart" (label what the chart is
doing up to the cut-off; no prediction asked of him).

## Charts
200 charts, one per day, from the judged-half years 2017, 2019, 2022 (`holdout_2021.keep`; 2021 never loaded; 2024-25 not used).
Days drawn at random (seed 1209) from non-early-close days; the cut-off is a random minute on the `btr` 5-minute grid (build minutes
600-900, i.e. 10:00-15:00 bars). Each chart shows that day's 5-minute candles from 09:30 to the cut-off (the last bar complete at the
cut-off), the previous close as a dashed line, the price axis in % from the previous close, no date, no price level, no volume.
Order shuffled (same seed). The page holds no outcome; outcomes stay on train2 in `lbq_key_v1.json` and are read only by the scorer.

## Labels (owner)
Up / Down / Sideways / Not sure, one per chart, by what the chart is doing at the cut-off.

## Outcome (as `btr`)
r = close at build minute m+60 / close at m - 1, same day (m = the cut-off's build minute).

## Reading
For each label: n, share of charts where SPY was higher an hour later, mean r in bp.
Calls: Up = up, Down = down. Right % on Up + Down charts; always-up right % on the same charts; day-clustered 95% bound (each chart is
its own day, so a plain bootstrap over charts, 2,000 draws, seed 9).
**PASS**: right 55%+ on 100+ calls, 2+ points above always-up on the same charts, lower bound above 50%.
**LEAN**: right 53%+ and 1+ point above always-up. **FAIL** otherwise.
Also: Down vs Sideways share ending lower (the down-move question), and Up vs Sideways share ending higher.

## Expectation, written first
FAIL or LEAN. The machine readers got 49-52% alone, G4 54%; past copies of the owner's read did not carry. 100-150 calls gives
about +/- 8-10 points, so only a large edge can PASS on this sample.

## What follows
PASS or LEAN: a model is trained to copy his labels from the visible chart (learnable, the label is in the picture) and run on every
open-year hour; then the next-hour test at scale, rules first. FAIL: we look at which labels went wrong, by time of day.

## Files
`lbq_build_train2_v1.py` (charts + key; writes `lbq_charts_v1.json` with no outcome), `LABEL_2026-12-09_chart-states_v1.html` (page),
`lbq_score_train2_v1.py` (scorer, committed before the labels come back; one run; refuses if `lbq_result_v1.json` exists).
Page: https://claude.ai/artifact/CyfgozNDbiMgwk8jBefMKH (slug 60fe0488-a27b-4416-b9a8-2ab247176b74), built from lbq_charts_v1.json (200 charts, 7,109 candles, no outcome). Scorer committed with this file, before any label.

## CLOSED (9 Dec 2026 ~17:20 AEST): not run
Owner: "I am not doing it makes no sense" (a trend he marks need not continue; the machine reads already show seeing the trend is not the hard part). No labels, no score; `lbq_key_v1.json` stays unread on train2.
