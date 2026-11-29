# "Morning flush, then trend up": the plain-rule version of the sweep's signal, checked on 2024 - Jul 2026 (pre-registered)

Filed 2026-11-26 10:42 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Go" to (1) a plain rule and (2) a check on data never used
for this signal. Source: `ANATOMY_2026-11-26_wvp-trend-day-signal.md`. Direction research only. Research, not advice.

## Data
SPY 1-minute open / high / low / close / volume, 2016-01-04 .. 2026-07-09 (`minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet`).
Full trading days only (no early closes). 2024-01 .. 2026-07 prices were opened before for other questions, never for this signal.

## The plain rule (fixed; every part readable on a chart, known at the decision minute)
At a decision minute t (every 5th minute from 10:00 to 15:00, as before):
- **A. Up since the open:** SPY's close now is above the 09:31 close.
- **B. Trending day:** path efficiency since 09:31 (|now - 09:31| / sum of minute-by-minute moves) in its top third; cut point from 2016-2019.
- **C. A morning flush that is over:** the day's low so far was at least 20 bp below the 09:31 close, and was made at least 60 minutes before t.
- **D. Selling dried up into the low:** average 1-minute volume over the 30 minutes ending at the low was lower than over the 30 minutes before that.
**Signal = A and B and C and D.**

## Outcome and comparison
One trade a day: the first signal minute of the day, held to the 15:55 close (SPY's own move, no costs; this is a direction test).
Comparison days: days where A and B hold at some minute but C-and-D never do; their first A-and-B minute, held to 15:55.
Also reported: A+B+C without D (does the volume part matter?), and every signal minute.

## Reading (fixed)
- **Plain rule carries the effect (2016-2023):** signal days beat comparison days in up-to-close hit rate in 2016-19 AND in 2020-23.
- **CONFIRMED on unseen data** only if, on 2024-01-02 .. 2026-07-09: signal days are up to the close on at least 55% of days, with a mean
  move above zero, AND beat comparison days by at least 5 points; with at least 60 signal days. Reported with a day bootstrap interval.
- Confirmation earns a pre-registered option money test (owner's rule); failing it closes the signal.

---

## RESULT of the plain rule (26 Nov 2026 10:42 AEST; `flush_then_trend_day_v1.py` -> `optB_out_v1\flush_trend\`): CARRIES ON 2016-23, NOT CONFIRMED ON 2024-26
| One trade a day, first signal minute -> 15:55 | 2016-19 | 2020-23 | 2024 - Jul 2026 (unseen) |
|---|---|---|---|
| Plain rule A+B+C+D | 13 days, up 76.9%, +29.0 bp | 31 days, 61.3%, +6.7 bp | **17 days, 47.1%, median -0.9 bp** (mean +21.2, skewed) |
| Comparison (up-trending day, no flush) | 536 days, 49.6%, -1.5 bp | 537 days, 56.4%, +1.1 bp | 350 days, 54.9%, -0.2 bp |
| A+B+C, any volume | 54 days, 61.1% | 115 days, 54.8% | 72 days, 48.6% |
- The plain rule fires on far fewer days than the flag (13-31 a period against ~240): it looks only at TODAY's low, while the flag carries the
  last confirmed event, often from earlier sessions. It is too rare to test, and on the unseen years it fails (fewer than 60 days, below 55%).
- The plain "morning flush, then trend up" shape without the volume part is no better than ordinary up-trending days in 2020-23 and 2024-26.
**Reading.** The plain-rule version does not hold. The anatomy's "morning flush" story is not what carries the flag.

## Amendment (filed 2026-11-26 10:44 AEST, clock-read, BEFORE it is read): the EXACT flag on 2024-01-02 .. 2025-10-31
The earlier holdout build (`minute_matrix\holdout_work_lockbox\build\full`, built 24 Nov with the frozen code, history from 2016) holds
`L3c_WVp_1m_cA` for 2024-25. It has never been read for this signal. Rule exactly as the sweep found it: decision minutes every 5th minute
10:00-15:00; signal = `L3c_WVp_1m_cA` = 1 on a trending day (path efficiency since 09:31 in its 2016-19 top third, computed from this build's
own closes); call = SPY up to 15:55. **CONFIRMED** only if on 2024-25: hit rate >= 0.58 with a day-block 95% interval above 0.50, signal
minutes beat trending-day minutes without the signal with the difference interval above zero, and both 2024 and 2025 are above 0.55.
Also reported (no verdict): one trade a day at the first signal minute; the anatomy's "up since the open" slice; and a check that this
build's 2016-23 values reproduce the sweep (59.7% / 61.8%).

### RESULT of the exact flag (26 Nov 2026 10:44 AEST, clock-read; `wvp_exact_2024_25_v1.py` -> `optB_out_v1\flush_trend\wvp_exact_2024_25_result.json`): NOT CONFIRMED; CLOSED
Reproduction check: this build gives exactly the sweep's figures on 2016-19 (59.7%, 229 days) and 2020-23 (61.8%, 242 days).

| Signal on a trending day, SPY up to 15:55 | 2016-19 | 2020-23 | **2024-25 (unseen)** |
|---|---|---|---|
| Right (every signal minute) | 59.7% | 61.8% | **50.1%** [40.6, 59.9] |
| Trending day without the signal | 54.6% | 53.6% | **56.6%** |
| Difference interval | -2.9 .. +12.7 | +0.9 .. +15.4 | **-16.8 .. +4.3** |
| One vote per day | 58.1% | 58.3% | 57.9% |
| One trade a day, first signal minute | 52.4%, -2.4 bp | 60.3%, +14.4 bp | 55.1%, +10.7 bp (107 days) |
| "Up since the open" slice (the anatomy's best) | 62.4% vs 53.5% | 70.6% vs 57.1% | **45.3% vs 60.3%** (reversed) |
| By year | 67 / 55 / 52 / 63% | 67 / 69 / 60 / 54% | **2024 45.5%, 2025 56.5%** |
**Reading.** On the two unseen years the signal is no better than a coin flip and worse than trending-day minutes without it; the
"up since the open" slice reversed. Its 2016-23 record was the best of 7,776 cells, and it did not carry forward. Closed. The one-trade-a-day
figure (55%, +10.7 bp) is a by-product, not the rule, and is not pursued.
