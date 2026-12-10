# PREREG: the busy-hour buy read also on the half hours (v1)

Written 8 Dec 2026 12:12 AEST (02:12 UTC), before any number. Owner, 8 Dec: "All approved" (direction 2 to more trade days).

## Question
Part 4 reads the card at 10:35, 11:35, 12:35, 13:35, 14:35. Does the same rule read at 11:05, 12:05, 13:05 and 14:05 add trades that pay, without touching the frozen hourly trades?
(10:05 is left out: its last-60-minute window would start before the open. 15:05 is left out: a 60-minute hold runs past the close.)

## Data
SPY shares, the three periods (2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025). No 2021, nothing from 20 Nov 2025 on. Close t+1 to close t+61, cents per $680, 9c cost.

## Rule, fixed
- Votes, vote cuts and leave-one-period-out points: exactly as the hourly test (`hbo_train2_v1.py`); the points are fitted on hourly rows only and applied to the half-hour rows.
- Busy cut for each half-hour slot: by the frozen recipe (2/3 quantile of last-60-minute movement at that slot on 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023). No returns are used to set it.
- Buy at net >= 2 points in a busy half hour (main); >= 1 point beside.
- One position at a time, hourly first: a half-hour buy is taken only if no hourly part-4 trade starts within 60 minutes either side of it, and no earlier half-hour buy was taken within the last 60 minutes.

## Reading (the taken half-hour buys, 2 points)
- ADDS: after cost > 0 in each of the three periods, at least 60 trades, day-unit score >= 2.0.
- LEANS: > 0 in each period and score >= 1.0.
- NO: otherwise. TOO FEW: fewer than 40 trades.
An ADDS or LEANS is a screen on used data: it goes to a forward record beside part 4, not into the frozen rule.

## Also reported
All half-hour signals before the one-position rule; new trade days a year (days with no hourly trade); by slot, by year; every busy half hour without the card (baseline).

## Files
`hh_train2_v1.py` (one run; refuses if `hh_result_v1.json` exists; result read-only), `hh_trades_v1.csv`.

---

## RESULT (run once, 8 Dec 2026 12:12 AEST / 02:12 UTC; `hh_result_v1.json`, read-only on train2)

**2 points: TOO FEW (26 taken trades, 3.3 a year), and they lose: -158.4c after cost** (early +15.9c on 10, check -416.5c on 9, build -75.6c on 7). New days: 18 in 7.9 years (2.3 a year), -155.5c.
**1 point: NO.** 84 taken trades (10.7 a year), -58.9c (early -111.4c, check -304.8c, build +125.1c).

**Why (mechanism).**
- Before the one-position rule the half-hour signals look like the hourly ones: 123 signals at 2 points, +49.6c (hourly: 153, +40.1c). But 97 of those 123 sit within an hour of an hourly trade: they are the same move read 30 minutes off, not new trades.
- The 26 that stand alone, with no hourly signal within 60 minutes either side, lose. A card reading that shows on the half hour but not on the hour before or after is a reading that did not last, and readings that do not last do not pay. The same shows at 1 point (84 stand-alone trades, -58.9c against +57.8c for all 275).
- Baseline: every busy half hour without the card, -9.6c (1,962).

Status: half-hour slots closed. They add about 3 trades a year at 2 points, losing ones. What it teaches: persistence of the card reading matters (a lead for a filter, not for more days).
