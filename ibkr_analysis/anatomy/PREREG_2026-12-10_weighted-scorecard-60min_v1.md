# PREREG sc7: the sc6 factors with fitted, shrunk weights instead of equal votes; 60-minute hold (v1)

Written 10 Dec 2026 (Brisbane), before any number of this test exists. US$0, no download. Owner (10 Dec): "Go".
**Why.** sc6 (`PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md`) found a real 60-minute upward lean of 2.3-3.3 bp from equal votes
of ~127 factor IDs, NOT RESOLVED, and the option look (`NOTE_2026-12-10_sc6-long-rows-option-price-look_v1.md`) lost 2-6% a trade on
every form. The signal needs to be about twice as strong. Hypothesis: equal votes let many weak IDs dilute the few that carry the
lean; weights fitted on train years, shrunk toward zero, should keep more of it.

## Rows, factors, outcome: exactly sc6
- sc6's build unchanged (`sc6_train2_v1.py`, `sc6_factors_v1.py`, md5 as in `sc6_result_v1.json`): same rows (decisions every 5 minutes
  09:35-14:55), same factor numbers, same forms (A: 2016-era factors, train 2016/2018/2020/2023, judged 2017/2019/2022; B: all factors,
  train 2020/2023, judged 2019/2022), `holdout_2021` guard on every load; never 2021, 2024, 2025 or from 20 Nov 2025 on.
- **Horizon 60 minutes only** (30 minutes showed nothing in sc6). Edge 3.4 bp.

## The model (fitted on train rows only)
1. **Features:** for every factor number, +1 in its train top fifth, -1 in its bottom fifth, 0 otherwise or missing (sc6's cut points;
   no sign fixed in advance). Numbers with no usable cut are dropped.
2. **Ridge regression** of R_60 (bp) on the features with an intercept; equal weight per row.
3. **Shrinkage chosen by leave-one-train-year-out:** lambda from a fixed grid of 13 values, 10^0 to 10^6 in half-decade steps, times
   the number of train rows / 1,000. For each lambda, fit on all train years but one, predict the left-out year, and compute that year's
   long-minus-short gap (long: out-of-fold prediction >= its 80th percentile and > 0; short: <= 20th percentile and < 0). The lambda
   with the highest mean gap over the left-out years is chosen (ties: the larger lambda).
4. **Final model:** refit on all train rows with the chosen lambda. **Thresholds:** the 80th / 20th percentiles of the out-of-fold
   predictions at the chosen lambda (not the in-sample ones, which overfit).
5. **Judged rows:** long when the prediction >= the threshold and > 0; short when <= the lower threshold and < 0.

## Measure and words (stricter than sc6, because the judged years have now been read by sc5, sc6 and the option look)
- **Two primary cells:** form A and form B, 60 minutes, all days.
- **Gap** = mean R_60 on long rows minus short rows, judged years, day-clustered standard error, one-sided p.
- **PASS:** p <= 0.005 (0.01 / 2) AND the 95% range reaches 3.4 bp AND the point gap is above sc6's equal-vote gap for the same form
  (A 2.26, B 3.34 bp). **FAIL:** the whole 95% range below 3.4 bp. **NOT RESOLVED:** otherwise.
- **Shown, not gated:** each judged year; the chosen lambda and the cross-validation curve; the 20 largest weights with their factor IDs;
  long side vs always-up; the gamma LOW / HIGH split; the luck check (200 whole-day shuffles within year, seed 1212, the whole fit
  including the lambda choice redone); and the option look as sc6's (same-day calls, ATM and ITM1, one at a time, ask in / bid out minus
  $0.013, against always-call).

## Power line, rehearsal, review (before the run)
- **Power line** as sc6 v2: plant an effect in a random half of the IDs, strength calibrated on 300 fixed draws so the median judged gap
  of this method's own fit equals 3.4 bp; power = PASS share (p <= 0.005 and range reaching 3.4; the "above sc6" clause is left out of the
  power line because it has no dry-run value) over 500 fresh draws. Cells under 50% named before the run.
- **Rehearsal:** (a) 20 planted draws per cell with power 50%+, through the run path: pooled PASS count at or above the 2.5% quantile of
  Binomial(n, mean power), no cell with 0 PASS, path check exact; (b) noise only, 20 seeds x 2 cells, at most 1 PASS in all; (c) the guard
  refuses judged and held-out rows at every fitting step (cuts, ridge, lambda choice, thresholds), and wild judged outcomes move no
  fitted quantity.
- Independent review GO. One run under nohup, start marker, result read-only with md5s.

## Bug clause
A defect found after the run is written here as an erratum with its effect; the run is redone only if it changes which rows or weights
are used, and both results are shown.
