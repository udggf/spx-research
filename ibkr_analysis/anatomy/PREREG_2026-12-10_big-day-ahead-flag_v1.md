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
