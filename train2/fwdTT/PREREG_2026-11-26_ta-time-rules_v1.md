# Two plain TA-by-time rules: history check and forward paper record (plan fixed before results)

Filed 2026-11-26 16:38 AEST (clock-read: 06:37 UTC), BEFORE either rule was scored. Owner, 26 Nov 2026: "Go" (to: one plain rule for each
of the two TA-by-time clusters, scored one vote a day and in bp, then a forward paper record). Research, not advice; paper only, no orders.
Source: `PREREG_2026-11-26_ta-by-time_v1.md` (family 23.1% held vs luck 11.1% / 95th 18.8%).

## The rules (fixed now; thresholds are round numbers, not tuned)
**R1, "VIX 20-25 momentum to the close".** Day where the previous VIX close is >= 20 and < 25. At 12:00 New York, RSI(14) of completed
15-minute bars (Wilder, bars continuous across days, regular hours): above 60 -> LONG to 15:55; below 40 -> SHORT to 15:55; else no trade.
**R2, "Friday trend for the next hour".** Fridays only. At 11:00, 12:00, 13:00 and 14:00: EMA stack of completed 15-minute bars
(EMA 8 / 20 / 60 / 120 / 250, +1 for each neighbouring pair in up order) = +4 -> LONG for 60 minutes; -4 -> SHORT for 60 minutes.
Entry price = SPY at the decision minute; exit = SPY 60 min later (R2) or at 15:55 (R1). Early-close days skipped.

## History check (descriptive ONLY: these years chose the clusters, so this cannot confirm them)
Lockbox build 2016-01-04 .. 2025-10-31, per period (2016-19 / 2020-23 / 2024-25) and per year: trades, days, hit rate, mean and median
bp, day-block 90% interval of the mean. Beside each, the SAME rule without its time condition (R1 on every day, R2 on every weekday),
to show what the condition adds. Costs not included (SPY shares ~0.5-1 bp a side; options far more).

## Forward paper record (the real test)
train2, daily after the close: SPY 1-minute and 15-minute regular-hours bars and the VIX daily close from the public Yahoo chart
endpoint (the same source the existing `fwdta` recorder uses), indicators computed exactly as above, every signal and outcome appended
to a csv. Nothing is traded.
**Forward pass rule (fixed now):** R1 is read after 30 forward trades, R2 after 60. A rule PASSES if its mean is above zero with the
one-sided 90% day-block bootstrap bound above zero AND it beats the same rule without its time condition over the same days. Expected pace:
R1 ~15-30 trades a year (VIX must sit at 20-25), R2 ~50-100 a year. Each rule is one try; no threshold changes before its reading.

---

## HISTORY RESULT (26 Nov 2026 16:39 AEST, clock-read 06:38 UTC; train2 `~/fwdTT`, `ta_time_rules_hist_v1.py` -> `optB_out_v1\ta_time_rules_hist_v1.json`): WEAK AS MONEY RULES
| Rule | 2016-19 | 2020-23 | 2024-25 | All |
|---|---|---|---|---|
| R1 VIX 20-25, RSI 15m at 12:00 -> close | 38 trades, hit 55%, **-9.5 bp** | 124, 55%, +2.1 bp | 36, 61%, +5.6 bp | 198, 56%, +0.5 bp [90%: -6.2, +7.6] |
| R1 without the VIX condition | 494, 52%, +0.2 | 498, 57%, +2.6 | 226, 53%, +3.5 | 1,218, 54%, +1.8 [-0.8, +4.3] |
| R2 Friday EMA stack 15m, next 60 min | 376 (118 days), 54%, +1.3 bp | 412, 60%, +3.4 | 198, 57%, +0.7 | 986, 57%, +2.0 (day-mean -0.2 [-2.1, +1.6]) |
| R2 on every weekday | 1,862, 52%, +0.7 | 2,033, 54%, -0.1 | 913, 53%, -1.1 | 4,808, 53%, +0.0 (day-mean -2.4) |
- The time condition does raise the hit rate (R1 56% vs 54%; R2 57% vs 53%), as the AUC map said, but the losing trades are bigger than
  the winners, so the mean per trade stays within about +-3 bp of zero, below SPY share costs (~1-2 bp round trip) and far below options.
- R1 by year swings from -21 bp (2018, 2020) to +16 bp (2022): a handful of big days decide it.
- R2: Friday trades average +2.0 bp vs +0.0 on all weekdays; by day it is -0.2 bp (days with one trend signal lose, strong trend
  days with four signals win).
**Reading.** The TA-by-time effect is real as a sorting effect (more right than wrong) but does not become a money rule in plain form.
The forward record is set up as planned (free, no AI), so new days can say whether the hit-rate lift holds.
