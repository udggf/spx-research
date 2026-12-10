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

## Builder's choices [fill] (written 10 Dec 2026 by the builder, before any rehearsal number; no rule above is changed)
Code: `sc7_train2_v1.py` (md5 b836db46...). It imports and reuses sc6's build, prep (cut points, -1 / 0 / +1 votes), yof, pseudo-years,
noise grid, planting, calibration, split, side_vs_all, perms, gapread, word and the `only_train` guard; nothing of sc6 is recoded.
1. **Features** = sc6 `prep`'s V (cut points from all train rows of the form). They are not recomputed inside the leave-one-year-out folds.
2. **n_train** in the lambda grid = all train rows of the form (dry run: A 64,545, B 32,110). The same 13 values are used in every fold
   and in the final refit (not rescaled to a fold's own row count).
3. In the lambda choice, "its 80th / 20th percentile" = the percentiles of the left-out year's own out-of-fold predictions at that lambda.
4. A left-out year's gap needs 2+ rows a side (`F2.gapread`'s floor). A lambda is eligible only if every left-out year has a gap. If no
   lambda is eligible, the fit stands aside: no long or short row, the cell reads NOT RESOLVED.
5. Ties = exactly equal mean gaps; the larger lambda wins.
6. A missing outcome counts 0 in the ridge, the lambda choice and the gap (sc6 [fill] 7).
7. "Above sc6" uses the written 2.26 (A) and 3.34 (B). sc6's exact gaps (2.2572, 3.3433, from `sc6_result_v1.json`) are recorded beside them.
8. The words of the power line, rehearsal (a) and (b) use the power-line rule (no "above sc6" clause); counts by the run's full rule are
   recorded too.
9. **Seeds** (sc6's scheme with 1212): cell seed 121200 (A) / 121250 (B) + 20; calibration + 777, power + 333, noise 1212 + k,
   (a) [cell seed, k]; the path check on every (a) draw; luck check `F2.perms` seed 1212.
10. **Solver:** ridge on the normal equations. X'X per train year (exact in float32 for -1 / 0 / +1), centred per fit, one
    eigendecomposition per fit (each fold and the full fit), outcome-free; X'y in float32. On synthetic data the weights matched a direct
    `np.linalg.solve` ridge to 1e-7, the intercept to 1e-8.
11. **Guard:** sc6's `only_train`, with two more steps, "ridge" and "lambda". Every fitting function checks the rows it actually reads
    (X'X and X'y per train year, the left-out year's predictions, the out-of-fold rows for the thresholds). Judged rows are only predicted.
12. **Option look:** `run` writes the gated result first (`sc7_result_v1.json`, read-only), then the option look to its own read-only
    `sc7_optlook_v1.json`, so a stop in the look cannot touch the result. sc6's pricing loop sits inside `sc6_optlook_v1.main()` and cannot
    be called, so it is copied unchanged; its `one_at_a_time`, `clstat`, `diff` and `word` are imported. The table is built once (sc6's
    `build_with_prices` technique, with the years as an argument).
13. **Smoke tests in the rehearsal, not gated:** the luck branch on 5 shuffles; the option-look pricing on the first five 2023 (train-year)
    expiry days of the dry build.

## Power line and rehearsal: results (before any run)
`sc7_train2_v1.py rehearse` (md5 b836db462904ffcceba248ea651fc585; sc6 ad4e2466..., factors ed76148d..., fs2 053e5ee1..., holdout bb6b34ff...,
optlook ce25b727..., all unchanged) on train2, 10 Dec 2026 05:48-06:11 UTC (1,340 s), `sc7_rehearsal_v1.json`, `sc7_rehearse_v1.log`.
Dry run on 2016 / 2018 / 2020 / 2023 only (993 days, 64,545 rows, 673 columns), outcomes shuffled by whole days within pseudo-years
before any use; no real gap computed. Form A: 645 numbers with a cut, 116 IDs. Form B: 668 of 673 numbers, 124 IDs.
Power rule: one-sided p <= 0.005 and the 95% range reaching 3.4 bp ("above sc6" left out).

| cell | power | strength (bp per vote) | calibration (steps, last median gap) | median judged gap / se, 500 draws | chosen lambda index, 500 draws |
|---|---|---|---|---|---|
| A 60m all days | **48.2% under 50** | 0.0508 | 10, 3.405 | 3.18 / 1.23 | 9 most often (236); 7-10: 444; 0-6: 56 |
| B 60m all days | **41.0% under 50** | 0.0600 | 9, 3.408 | 3.55 / 1.56 | 9 most often (197); 7-11: 403; 0-6: 97 |

**Under 50%, named before any run: both primary cells, A 60m and B 60m.** They can mostly only say NOT RESOLVED or FAIL.
The calibration's median gap does not rise smoothly with strength (A: 0.0505 -> 3.30, 0.0532 -> 3.57, 0.0518 -> 3.51), because the chosen
lambda jumps between grid values; every calibration still ended within 1% of 3.4.
**Rehearsal (a): not applicable.** It is drawn only in cells with power 50%+, and neither cell has it (`a_met: false` with no cell).
The path check (run path `cell_report7` = power path `evaluate7`, same gap to 1e-6 and same word) is run instead on 5 planted draws per
cell in the doubled-edge power line below.
**Rehearsal (b): met.** Noise only, 20 seeds x 2 cells: 0 PASS of 40 by the power rule, 0 by the run's full rule.
**Rehearsal (c): met.** In both forms every fitting step refused a judged row put into the rows it reads (cut, ridge X'X, ridge X'y,
lambda choice, thresholds), and the guard refused a 2021 row at each of the four steps. Replacing every judged outcome by wild values
(sd 10,000 bp) left the chosen lambda, the cross-validation curve, the weights, the intercept, the thresholds, the out-of-fold
predictions and the judged predictions bit-identical. Cut points take no outcome at all.
**Smoke tests:** the luck branch ran (5 shuffles); the option-look pricing priced 30 of 30 trades at ATM and ITM1 on five 2023 days.
**Run time estimate:** about 620 s (build 209 s, 402 fits at 0.57 s (A) / 0.28 s (B), option look about 240 s).
Not run: `run`. Nothing has been read on judged years.

### Extra power line at twice the edge (shown only, not a rule; coordinator's request, 10 Dec 2026)
`sc7_power2x_v1.py` (md5 cb0d2067...) on train2, 06:12-06:33 UTC (1,274 s), `sc7_power2x_v1.json` / `.log`. Same dry run and machinery as
the rehearsal; calibrated on 300 fixed draws to a median judged gap of 6.8 bp (the size options need), power on 500 fresh draws by the
same power rule (p <= 0.005 and the 95% range reaching 3.4 bp). [fill] seeds: calibration cell seed + 7770, power + 3330, path check
[cell seed, 1000 + k].

| cell | power at a 6.8 bp planted gap | strength (bp per vote) | median judged gap / se, 500 draws | path check (5 planted draws) |
|---|---|---|---|---|
| A 60m all days | 89.2% | 0.0976 | 7.17 / 1.23 | exact: same word, gap difference 0.0 |
| B 60m all days | 78.2% | 0.1081 | 6.77 / 1.47 | exact: same word, gap difference 0.0 |

## Before the run (10 Dec 2026): review GO (`REVIEW_2026-12-10_sc7_v1.md`, 116915c, no blocking defect). Notes, no rule changed:
- N1: the largest 3-4 lambdas can never be chosen (predictions collapse to the train mean, one side has under 2 rows); costs power only.
- N2: long / short shares on judged rows can differ from 20% (thresholds from fold fits), as rule 4 asks; already inside the power line.
- N3: the option look (shown only, written after the gated result) would stop if a form had no eligible lambda; the gated result is
  unaffected.
- Restart clause as sc6: a stop before the first cell line in the log may be restarted once by removing the marker; the log is kept.
- Power at 3.4 bp (48% / 41%) and at 6.8 bp (89% / 78%) are upper estimates.

## RESULT (10 Dec 2026, run 06:45-06:50 UTC on train2, `sc7_result_v1.json` and `sc7_optlook_v1.json` read-only): 0 PASS
| cell | word | gap [95%] | p | chosen lambda (index) | judged years | luck 95th / share >= | vs sc6 equal votes |
|---|---|---|---|---|---|---|---|
| A 60m all | NOT RESOLVED | 1.65 [-0.34, 3.65] | 0.052 | 20,411 (5) | 2017 +1.43, 2019 +1.05, 2022 +2.69 | 2.16 / 0.115 | lower (sc6 2.26) |
| B 60m all | FAIL | -1.06 [-5.34, 3.22] | 0.69 | 102 (1) | 2019 +1.17, 2022 -4.03 | 3.10 / 0.725 | lower (sc6 3.34) |

Option look (shown, same-day calls, one at a time, ask in / bid out minus $0.013): A ATM -5.38% a trade (CLEAR LOSS), A ITM1 -1.81%
(UNCLEAR, range to +0.41%), B ATM -6.04% (CLEAR LOSS), B ITM1 -3.71% (CLEAR LOSS). A ATM loses 2.9 points less than always-call (t 2.2).
**Reading.** Fitted weights did worse than equal votes in both forms: A kept a smaller gap (1.65 vs 2.26 bp) and is no longer above the
luck check's 95th percentile; B turned negative. The leave-one-year-out curves show why: A's left-out-year gaps disagree in sign
(2016 and 2023 negative at most lambdas, 2018 and 2020 strongly positive), and in B every lambda had a negative mean left-out gap, so
the "best" was a lightly shrunk fit to two years of noise. With ~650 weak, correlated features and 2-4 train years, weights fit
year-specific noise; equal votes average it out.
**Mechanism.** The lean is spread thinly and unevenly across years; no stable subset of factors carries it, so weighting cannot find one.
**Next.** Weighting is closed. The equal-vote sc6 score stays the best signal (2.3-3.3 bp at 60 minutes). The gap to money is in the
option form, not the signal: next is the research prompt on keeping a small directional edge through option structure and execution,
then a pre-registered structure test on the sc6 score.
