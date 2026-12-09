# PREREG: research batch 6, four free reads (same-half-hour periodicity, overnight tug-of-war, month-end cash cycle, autocorrelation regime) (v1)

Written 9 Dec 2026 ~21:00 AEST, before any of these numbers is computed. Owner, 9 Dec: "ok keep testing the next items". Source:
`RESEARCH_2026-12-09_deep-research_trend-type-factors_72_v1.md` F13 (Heston-Korajczyk-Sadka), F25 (Lou-Polk-Skouras), F64
(Etula et al., two-sided), F57 (Barbon-Buraschi autocorrelation persistence). Only the factor forms of 13 / 25 / 57 were in `fs1`,
never these calls. US$0. [fill] = my choice.

## Shared protocol
Exactly batches 3-5 (`rb3`): data and guard, train 2016/18/20/23 shown, judged 2017/19/22 one run, ties wrong, coverage over legal bars,
day-clustered bound, PASS = 55.0%+, +2.0 over always-up on the same bars, LCB above 52.0%, 53.0%+ each judged year, coverage 10.0%+.

## The reads
1. **SAME HALF-HOUR** (F13): 30-minute decisions 10:00-15:30 (legal 12 a day). Call the sign of yesterday's return over the NEXT
   half-hour slot (the slot about to start), if yesterday is a normal day at most 4 calendar days back. H1 = that next half hour,
   H2 = the next hour.
2. **OVERNIGHT TUG-OF-WAR** (F25): decision 09:35. E = EWMA (lambda 1/121) of daily overnight log returns up to and including today's
   gap. Cut points = the 20th / 80th percentiles of E on train days [fill]. E in the top fifth -> call down; bottom fifth -> call up.
   H1 = to 12:00 [fill], H2 = to 15:55.
3. **MONTH-END CASH CYCLE** (F64, both sides): decision 09:35. Trading days T-8 .. T-4 before the month's last trading day T -> call
   down; T-3 .. T and the first 3 trading days of the next month -> call up. H1 = to 12:00, H2 = to 15:55.
4. **AUTOCORRELATION REGIME** (F57): 30-minute decisions 10:00-15:30. rho = lag-1 autocorrelation of the previous normal day's 5-minute
   returns. rho > +0.10 -> call the sign of the last 30-minute bar (follow); rho < -0.10 -> call the opposite (fade). H1 30 minutes,
   H2 60 minutes.

## Expectation, written first
All FAIL. 3 is a calendar effect of a few basis points a day; 1 is a cross-section effect that is weak in one index; 2 is a
quarterly-horizon effect; 4 has the best mechanism but SPY's 30-minute sign is close to a coin.

## What follows
Any PASS: money test (`opra_0dte`), rules first. All FAIL: the free lists are spent; the forward gamma record is the live test, and the
next new input has to be data we do not yet hold (bonds / dollar minute data for the stock-bond state, real dealer positioning).

## Files
`rb6_train2_v1.py` (one run; refuses if `rb6_result_v1.json` exists; result read-only).
