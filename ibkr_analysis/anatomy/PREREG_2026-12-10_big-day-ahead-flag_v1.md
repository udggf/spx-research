# PREREG: a morning "big day ahead" flag from same-day option volatility against VIX, as a predictor of the rest-of-day range (v1)

Written 10 Dec 2026 (Brisbane), before any number of this test exists. Owner: "All approved" (10 Dec, to the plan that named this test).
**Why.** N6's after-cost result lives on volatile days (gate: calm / normal / volatile days at option trade prices -2.0% / +2.4% / +6.2%
of premium; S1 slice u >= 1.3). `RESEARCH_2026-12-10_deep-research_gamma-formulas-plain-text_v1.md` reports, from a data vendor (Tradytics,
unverified), that at 10:30 the ratio of same-day-expiry implied volatility to 30-day implied volatility predicts the rest of the day's range
strongly (t about +18). A flag defined from outside evidence, not from N6's trades, can be a fair filter for N6 on new data. This test asks
only whether the flag predicts the range on our own data; it does not touch N6.

## Rows and data (US$0, no download)
- SPY sessions with a same-day expiry in `~/mm/in/opra_0dte` (best bid / ask a minute, near-the-money contracts), years 2016-2020, 2022,
  2023 only; `holdout_2021` guard on every load; never 2021, 2024, 2025 or from 20 Nov 2025 on. Half days left out.
- **Train** 2016, 2018, 2020, 2023 (shown); **judged** 2017, 2019, 2022 (one run).

## The flag (known at 10:30 New York)
- **IV0:** the implied volatility of the at-the-money same-day call and put (strike nearest the SPY close of the 10:29-10:30 bar), each
  from the mid of the last quote at or before 10:30 within 3 minutes, by Black-Scholes with rate and dividend 0 and T = minutes to 16:00 /
  (365 x 1,440); IV0 = mean of the call and put IV (one if the other is missing; none if both are missing).
- **IV30:** VIX close of the previous session / 100 (the 30-day implied volatility; the research's own suggested proxy).
- **Ratio R = IV0 / IV30.**

## Outcome
- **Rest-of-day range:** (highest high - lowest low of SPY 1-minute bars from 10:30 to 15:59) / close at 10:30, in bp.

## Measures and words
- **Primary:** on judged days, the partial rank correlation of R with the rest-of-day range, controlling for log VIX(d-1) and the
  09:30-10:30 range / open (so the flag must add something beyond what VIX and the first hour already show). Day-level rows; p one-sided
  (positive) from 2,000 within-year day shuffles of R.
- **PASS:** partial rank correlation >= 0.10 and p <= 0.01, and positive in each judged year. **FAIL:** partial correlation <= 0.03 or
  negative. **NOT RESOLVED:** otherwise.
- **Shown:** plain rank correlation of R with the range; mean range in the top and bottom fifth of R (cut points from train); the same for
  VIX alone and the first-hour range alone; by year; the share of days with IV0 available.

## Before the run
- A check that IV0 reproduces a hand-worked Black-Scholes inversion on three made-up quotes; a check on 5 train days that the 10:30 quote
  times and the SPY bar times line up (shift found as in the N6 option re-pricing, must be the expected one).
- Power line: day-shuffled outcomes with a planted partial correlation of 0.15: share of 1,000 draws that PASS.
- One run; result file read-only.

## Use, if PASS (written now)
A forward-only shown slice for N6 (trades on flagged days vs others) and for the gamma forward record, defined with the train cut point
and frozen before any forward day is read. No change to any running rule.

## RESULT (18:09 AEST 10 Dec 2026, 08:08 UTC by the train2 clock)
Script `bigday_train2_v1.py`, mode `check`, then mode `run` once (start marker `bigday_run_started_v1.marker`, 08:08:31 UTC). Files:
`bigday_check_v1.json` / `.log`, `bigday_result_v1.json` (read-only; every day row listed) / `bigday_run_v1.log`.

**Checks (all passed before the run).**
- IV inversion on three made-up quotes (T = 330 / (365 x 1,440), r = q = 0), worked independently in a Wolfram kernel (FindRoot, 30 digits):
  call S 400.00 K 400 mid 0.80 -> 0.2000742018; put S 271.35 K 271 mid 0.42 -> 0.2133077017; call S 452.10 K 450 mid 2.55 -> 0.2714618325.
  Script differences 1e-15 to 2e-14 (tolerance 1e-6).
- Timing, 5 train days (2016-01-08, 2018-08-03, 2020-07-29, 2023-05-17, 2023-12-29): correlation of one-minute changes of the at-the-money call
  mid (quote minute label m) with SPY close changes of the bar ending at m + shift: shift -1 / 0 / +1 / +2 = 0.009 / **0.852** / -0.023 / -0.008.
  Best shift 0, the expected one: the quote labelled 10:30 is the book at 10:30:00 and goes with the close of the 10:29-10:30 bar.
- Power line: planted partial rank correlation 0.15, day-shuffled outcomes, judged-size rows (103 / 153 / 166): **PASS in 65.8% of 1,000 draws**
  (NOT RESOLVED 33.1%, FAIL 1.1%; realised partial mean 0.143, 5-95% 0.064 to 0.223).

**Rows.** IV0 available on every eligible day (both call and put): 2016 70, 2018 145, 2020 153, 2023 246 (train 614); 2017 103, 2019 153,
2022 166 (judged 422). Every quote used was the 10:30 book itself (age 0 on all 1,036 days).

**Primary (judged 2017, 2019, 2022): partial rank correlation of R with the rest-of-day range, net of log VIX(d-1) and the first-hour range:
+0.461, p = 0.0005 (the floor with 2,000 shuffles: no shuffle reached it). By year +0.304 / +0.493 / +0.430. WORD: PASS.**

| | partial (net of VIX, first hour) | plain rank corr: R / VIX / first hour | mean range bp, top fifth of R (n) | bottom fifth of R (n) | all |
|---|---|---|---|---|---|
| **judged pooled** | **+0.461** (p 0.0005) | 0.763 / 0.818 / 0.774 | 175.6 (93) | 42.7 (125) | 96.5 |
| 2017 | +0.304 | 0.352 / 0.428 / 0.402 | 98.0 (5) | 39.5 (68) | 43.4 |
| 2019 | +0.493 | 0.704 / 0.569 / 0.538 | 124.2 (28) | 45.3 (55) | 69.2 |
| 2022 | +0.430 | 0.555 / 0.547 / 0.401 | 206.1 (60) | 82.8 (2) | 154.7 |
| train pooled (shown) | +0.410 (p 0.0005) | 0.552 / 0.646 / 0.652 | 196.4 (123) | 71.3 (123) | 109.4 |
| 2016 / 2018 / 2020 / 2023 | +0.401 / +0.325 / +0.253 / +0.353 | 0.641 / 0.722 / 0.635 / 0.504 (R) | 145 / 177 / 314 / 133 | 50 / 46 / 88 / 79 | 75 / 109 / 154 / 92 |

- Shown, VIX alone (train cut points 13.46 / 24.15): judged top fifth 182.0 bp (95 days), bottom 42.6 (138). First-hour range alone (cut points
  30.6 / 74.4 bp): top 158.2 (122), bottom 43.5 (124). R cut points from train: 1.128 / 1.648. By-year fifths for all three are in the json.
- The train cut points sort whole years: 2017 has 5 days in R's top fifth and none in VIX's; 2022 has 2 in R's bottom fifth and none in VIX's.

**Reading.** The flag passes clearly: at 10:30 the same-day option price, measured against yesterday's VIX, tells a lot about the rest of the
day's range beyond what VIX and the first hour show (same sign and similar size in all seven years). Two cautions, both from the shown rows:
(1) the highest R days in the judged years are scheduled-event days (2022-12-14, 2022-09-21, 2022-11-02, 2019-06-19, 2022-06-15: all Fed
decision days), so the flag is largely an event-day marker; (2) IV0 itself ranks with the range at 0.87 on judged days: the option market is
pricing the bigger move, so this is a forecast of range, not by itself a profit for an option buyer on flagged days. Per the rules above, the
use is a forward-only shown slice for N6 and the gamma record, with the train cut point frozen before any forward day is read.

**[fill] choices made in the script (not written in the rules):**
- ATM strike: the listed same-day strike nearest the 10:30 SPY close among all same-day contracts in the day's quote file (either right);
  the lower strike on a tie. Call and put both at that strike.
- "Last quote at or before 10:30 within 3 minutes": the last valid book with New York minute label 10:27 to 10:30 (the N6 re-pricing window);
  valid = bid > 0, ask > 0, ask >= bid (invalid books skipped). IV none if the mid is not above intrinsic or no root in 0.0001 to 20 (never happened).
- Rest-of-day range: bars starting 10:30 to 15:59; first-hour range: bars starting 09:30 to 10:29, over the 09:30 bar's open. Close at 10:30 =
  close of the bar starting 10:29 (`close_at(a, 630)`). Every row had all 330 bars after 10:30.
- Eligible days: a quote file exists, the day is not a half day (SPY bar flag), and `holdout_2021.keep` holds (so 23 Dec 2020 to 7 Jan 2022
  are out as well as 2021).
- Partial rank correlation: ranks (average ties) of R, range, log VIX and first-hour range over the pooled judged rows; Pearson correlation of
  the residuals of rank R and rank range on [1, rank log VIX, rank first hour]. By-year values use ranks within the year. p = (1 + shuffles
  >= observed) / 2,001, shuffling R across days within each year (seed 20261211). "Positive in each year" = by-year partial > 0.
- Fifths: top = at or above the train 80th percentile, bottom = at or below the train 20th percentile (pooled train rows).
- Timing check days: 5 evenly spaced through the train day list; ATM call = strike nearest the 10:00 SPY close; shifts -1 to +2 tried.
- Power: train rows resampled with replacement into three pseudo-years sized as the judged full-day quote files times the train IV0 share;
  outcome shuffled within pseudo-year; latent outcome = 0.15 x z(residual rank R) + sqrt(1 - 0.15^2) x z(residual rank shuffled outcome);
  the full PASS rule applied with 2,000 shuffles (seed 20261210).

**Process notes.** The first `check` attempt stopped on a coding error in the power line (an undefined variable) after printing the IV and
timing checks; nothing was written; fixed and re-run (same IV and timing numbers). `check` read quotes and outcomes of train years only; it
loaded all years' SPY bars and VIX through the shared loaders but used the judged years only for their half-day flags (to count rows).
