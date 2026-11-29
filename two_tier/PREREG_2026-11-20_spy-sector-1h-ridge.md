# Pre-registration: 1-hour sector-ETF ridge forecast of SPY, high-volatility gated (20 Nov 2026, before any result)

Owner 20 Nov 2026: "All alproved" (driver 9, research/RESEARCH_2026-11-20_spy-driver9-sectors_digest.md, Rule 1). Basis:
Aleti, Bollerslev and Siggaard (2025, Management Science): industry portfolios matter most at the 1-hour lag, strongest in
high volatility (OOS 2004-2020). The rule below is Gemini's free-data version (12 sector / industry ETFs, not 48 industries
plus factors). Disclosed: our 91-input 60-minute direction rebuild (19 Nov, no sector ETFs) failed; 2016-2023 SPY bars have
been used in many earlier tests, but no sector-ETF model was ever fitted on them.

## Data (train2, HF syncster-data stocks/1m, downloaded 20 Nov; rows >= 2024-01-01 dropped right after loading)
SPY, SMH, XLK, XLF, XLV, XLY, XLI, XLP, XLE, XLU, XLB, XLRE 1-minute bars, 2016-01-04 .. 2023-12-29. XLC excluded (starts
2018-06). Hourly price at hh:00 = close of the last bar at or before hh:59 of the previous hour (within 5 minutes; else missing).

## Rule
- Six regular-session hourly bars a day: 9:59->10:59, ..., 14:59->15:59 (bar k = log return from the price at its start to
  its end; the first bar starts at the 09:59 close, so the 09:30-10:00 opening half hour is excluded). Bars 1-5 of a day
  predict bars 2-6 of the same day; nothing is held overnight.
- Features: the 12 ETFs' returns in bar k, each divided by its trailing 20-day sd of hourly returns (causal).
- Target: SPY's return in bar k+1.
- At each month end: ridge regression on the last 12 months of (feature, target) pairs; penalty chosen from
  {0.1, 1, 10, 100, 1000} by fitting on months -12..-4 and scoring MSE on months -3..-1; then refit on all 12 months with that
  penalty; predict every bar of the next month.
- Gate: trade only if (a) the mean daily realised variance of SPY (sum of squared hourly returns) over the 5 previous trading
  days exceeds the median of that 5-day figure over the 60 previous trading days, and (b) |prediction| exceeds the 80th
  percentile of |prediction| over the 60 previous trading days (all bars).
- Trade: SPY in the sign of the prediction for the next hourly bar. Trade return = sign x SPY bar return.

## Test (one shot, no variants after the result)
- Period: 2017-01 .. 2023-12 (2016 = first training year). Unit = trade.
- PASS only if all: (a) gross mean > 0 with one-sided t >= 2.0; (b) mean net of 2 bp a round trip > 0; (c) gross mean > 0 in
  2017-2020 and in 2021-2023.
- Beside, not judged: ungated (all bars); gate (a) only; gate (b) only; hit rate; by bar of day; IC of the prediction;
  always-long same-gated bars (drift reference); chosen penalties.
- Expected (report's planning figures, not a published result): +3-5 bp gross, ~1,000 gated trades, sd ~40 bp -> t ~2-4 if
  real. The published ABS result (IC ~0.046 at 15 minutes) would give much less; our own 60-minute rebuild found nothing.

Script: `two_tier/ml/spy_sector_1h_test.py`. Run on train2 (`~/opt_lab/sectors`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/spy_sector_1h_2026-11-20.log)
**FAIL, narrowly.** 800 gated trades 2017-2023 (114 a year): +2.78 bp gross (sd 42.9), t +1.83, hit 54.1%; net of 2 bp
+0.78 bp; 2017-20 +3.30 bp (t 1.72), 2021-23 +2.06 bp (t 0.83). Ungated all bars +0.32 bp (IC +0.027, the same as our
19 Nov models); the gates do the work (|prediction| gate alone +1.26 bp). Always-long on the same bars +0.15 bp, so it is
not drift. By bar of day one cell stands out (predicting 13:00-14:00: +10.9 bp, t 3.3, n 144) but that is one of five
post-hoc cells and is not a result. Penalties mostly 1000 (heavy shrinkage). No variants on 2016-2023.
