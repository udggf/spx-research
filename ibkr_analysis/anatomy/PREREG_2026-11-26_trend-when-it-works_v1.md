# Trend only when it is working: three past-only gates on the 15-minute trend lean (pre-registered)

Filed 2026-11-26 09:42 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "So they do work, we only apply them when they are
going right?" ... "Yeah try". Direction research only. Research, not advice.

## Known before (disclosed)
On every 5th minute 10:00-15:00, 2016-2023, the 15-minute trend state (`L1_state_15m`) leans with the trend: confirmed-up states were
followed by SPY up 52.8% (next 15 min) / 54.0% (next 60 min), confirmed-down by 50.7% / 52.8%; stand-alone score 0.508-0.510 in both
periods. Base rates: SPY up 51.7% over 15 min, 53.3% over 60 min.

## Signal
d = the sign of the 15-minute trend state (+1 for states 1 and 2, -1 for -1 and -2). "Right" = SPY's next move has the same sign as d.
Signed move = d x SPY's change, in bp. Horizons 15 and 60 minutes. Same decision rows as the lean-input profile (120,214 moments).

## Gates (each uses only what is known at the decision minute)
- **G1 recent record:** the share of the trend signal's last 20 calls that were right, counting only calls whose outcome was already
  known at the decision minute (earlier days, and earlier the same day once the horizon has passed). "On" = top third.
- **G2 trending day:** efficiency of SPY's path since 09:30 = |price now - price at 09:31| / (sum of minute-by-minute absolute moves).
  1 = a straight line, near 0 = chop. "On" = top third.
- **G3 high volatility:** yesterday's VIX 1-year rank in its top third.
- **G4:** G1 and G2 both on.
Third-cut points come from 2016-2019 rows only and are applied unchanged to 2020-2023.

## Reading (fixed)
For each gate and horizon: hit rate and mean signed move when ON and when OFF, in 2016-19 and 2020-23, and per year 2020-23.
A gate is a **LEAD** only if, at one horizon: on 2020-2023 the ON hit rate is at least 0.58 with a day-block bootstrap 95% interval above
0.50; ON beats OFF in 2016-19 AND in 2020-23 (difference interval above zero in 2020-23); and ON beats OFF in each of 2020, 2021, 2022
and 2023. 8 cells (4 gates x 2 horizons). A lead earns a money test, filed separately (owner's rule: no money test below 0.60).

---

## RESULT (26 Nov 2026 09:43 AEST, clock-read; `trend_when_it_works_v1.py` -> `optB_out_v1\trend_when_it_works_v1.json`): NO LEAD; THE IDEA WORKS IN DIRECTION, TOO SMALL IN SIZE
Trend calls on all moments: right 50.3% / 50.8% (15 min) and 50.2% / 51.0% (60 min) in 2016-19 / 2020-23.

| Gate, next 60 minutes | 2016-19 ON vs OFF | 2020-23 ON [95%] vs OFF | ON minus OFF by year 2020 / 21 / 22 / 23 |
|---|---|---|---|
| G1 recent record | 51.7% vs 49.4% | 52.2% [50.4, 53.9] vs 50.3% | -2.2 / +1.3 / +2.9 / +5.3 |
| G2 trending day | 50.6% vs 50.0% | 52.2% [50.5, 54.0] vs 50.3% | -0.2 / +3.9 / +1.4 / +2.7 |
| G3 high volatility | 52.4% vs 49.1% | 51.9% [49.9, 53.8] vs 50.5% | +3.2 / -10.9 / -1.3 / +8.1 |
| **G4 record AND trending day** | **53.0% vs 49.8%** (+1.29 bp) | **53.8% [51.1, 56.2] vs 50.4%** (+1.17 bp a call) | **+0.4 / +4.3 / +3.5 / +4.8** |
At 15 minutes all gates are within 1.5 points of OFF; G2 and G4 pass the 2020-23 difference but G2 fails 2016-19.

- **G4 does what the owner described, consistently:** when the trend signal has been right lately AND the day is trending, trend calls are
  right about 53-54% of the time against 50% otherwise, in both periods and in every test year; the difference interval is above zero.
- **It fails only the size test:** 53.8% against the 58% needed, worth about +1.2 bp of SPY per call over an hour. Not tradable with
  options. Not a lead.
**Reading.** "Apply trend only when it is working" is real but small. It belongs in the lean-list model as an input (the recent record of
the trend signal and the day's efficiency), where it can add to the other steady leans; it does not stand on its own.

## Amendment (filed 2026-11-26 11:29 AEST, clock-read, BEFORE it is read): G4 on unseen 2024-25
The one gate that held in both periods and every test year, **G4 (recent record AND trending day), 60 minutes**, read once on the holdout
build (2024-01-02 .. 2025-10-31; `~/mm/in/lockbox_build`, frozen code), unchanged: same signal (sign of `L1_state_15m`), same 20-call record,
same third cut points from 2016-2019 rows of the same build. **CONFIRMED** only if on 2024-25: ON beats OFF with a day-block 95% difference
interval above zero and in both 2024 and 2025. (Its size, 53-54%, is already known to be below 0.58; this checks only whether the effect is real.)

### Amendment RESULT (26 Nov 2026 11:29 AEST, clock-read; `trend_when_it_works_holdout_v1.py` -> `optB_out_v1\trend_when_it_works_holdout_v1.json`): NOT CONFIRMED
(The script's printed column label still says "2020-23"; the figures are 2024-01-02 .. 2025-10-31.)
| G4 record and trending day, 60 min | ON | OFF | Difference [95%] | 2024 / 2025 |
|---|---|---|---|---|
| 2016-19 | 53.0% | 49.8% | | |
| 2020-23 | 53.8% | 50.4% | above zero | +0.4 / +4.3 / +3.5 / +4.8 |
| **2024-25 (unseen)** | **54.0%** | **51.3%** | **-1.5 .. +6.7** | **+6.2 / -1.4** |
- Same direction and about the same size as before (+2.7 points), but the interval now includes zero and 2025 went the other way: not
  confirmed by the fixed rule. The 15-minute recent-record gate (G1) was +1.7 points in both 2024 and 2025 (interval -0.1 .. +3.5).
- The high-volatility gate (G3), which helped in 2016-19, hurt in both unseen years.
**Reading.** "Trend only when it is working" stays a small, plausible lean (2-3 points), not a confirmed one. Nothing tradable.
