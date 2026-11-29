# Pre-registration: two-tier option buyer, standalone screen of each tier (18 Nov 2026, written before any result)

Owner's idea (18 Nov): two tiers, one on option pricing, one on the underlying's trend; buy only when both pass.
This file fixes the rules and the pass bars BEFORE anything is computed. Research only: no orders, nothing wired to the workbench.

## Data
- The 50 "discovery" nights of D:/0dte/factors.csv only (2025-11-03 to 2026-01-14). The 120 check nights and the 79 sealed
  nights (after 2026-07-09) are not read by the script (hard date cap 2026-01-14).
- Option quotes from D:/0dte/databento/databento.db, read-only. Buy at ask, sell at bid, $0.65 a contract each way.
  A quote older than 120 s at entry or exit = the sample is unpriced and dropped (count reported). No intrinsic fallback.
- Samples: every 15 minutes from 10:15 to 14:45 ET (19 a night). Hold 45 minutes (primary); 60 minutes reported only.
- Known before writing: an earlier audit saw only aggregate results on these nights for other rules (single options bought at
  the first "event" of a night). Nothing about straddles or the two rules below has been looked at.
- Limit, stated now: 50 nights can screen an idea OUT. It cannot prove one. A pass only earns the next step.

## Tier 1: option pricing (tested with no view on direction)
- R = atm_iv / rv_30m, where rv_30m = standard deviation of the last 30 one-minute log returns of SPY, annualised by
  sqrt(252 x 390), floor 0.05.
- CHEAP when R is below the median of R on all EARLIER nights in the same half-hour of the day (at least 5 earlier nights);
  otherwise EXPENSIVE. No tuned number.
- Test: buy the at-the-money straddle (call + put, strike = round(SPY)), sell both 45 minutes later. Return = P&L / cost.
- PASS only if: mean return of CHEAP minus EXPENSIVE is above 0 with night-bootstrap P < 0.10 (4000 resamples, seed 7),
  AND the difference is above 0 in both halves of the nights, AND the CHEAP mean is above the mean of all samples by at
  least 2 points. Otherwise FAIL.

## Tier 2: underlying trend (tested with no options)
- UP when trend_15m_up = 1 and trend_1h_up = 1 and above_open = 1. DOWN when trend_15m_down = 1 and trend_1h_down = 1 and
  below_open = 1. Otherwise no call. (Columns as they stand in factors.csv; nothing fitted.)
- Test: SPY move over the next 45 minutes, signed by the call.
- PASS only if: at least 20% of samples get a call; the hit rate is above 50%; the mean signed move is above 0 with
  night-bootstrap P < 0.10; and the mean signed move is above 0 in both halves of the nights. Otherwise FAIL.

## What happens next
- Both PASS: report the combined rule (CHEAP and a trend call: buy the call or the put) on these 50 nights as a description
  only, and propose to the owner how to test it on untouched data.
- Either FAILS: that tier, as written, is closed. No variants are tried on these nights; a different rule needs a new
  pre-registration and the owner's go.
