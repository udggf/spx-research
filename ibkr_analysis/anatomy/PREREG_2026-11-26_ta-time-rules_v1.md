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

## Forward recorder installed (26 Nov 2026 16:40 AEST, clock-read 06:39 UTC)
train2 `~/fwdTT/fwd_ta_time_v1.py` (shared formulas `ta_time_rules_lib.py`, same file as the history check), cron
`40 21,22,23 * * 1-5` UTC (crontab backup `~/fwdTT/crontab_before_v1.txt`). First forward day 27 Nov 2026 (an early close, so skipped by
rule; first full day 30 Nov). Dry run on 16-25 Nov (to a temp folder, deleted) computed every value and price as intended. Writes
`days.csv` / `trades.csv`, also the no-condition comparison rows. Free; no AI; no orders.

## Amendment 1: rule R3 added (26 Nov 2026 16:53 AEST, clock-read 06:52 UTC, BEFORE R3 was scored)
From `PREREG_2026-11-26_ta-by-state_v1.md` (below-200-day / VIX 20-25: intraday trend carries to the close; chosen after seeing it).
**R3, "stress-day trend to the close".** Stress day = previous close below its 200-day EMA OR previous VIX close >= 20. At 12:00 New York,
EMA stack (8 / 20 / 60 / 120 / 250) of completed 5-minute bars (continuous across days) = +4 -> LONG to 15:55; -4 -> SHORT to 15:55.
Scored like R1 / R2 (history descriptive only; comparison = the same rule on non-stress days and on all days). Forward: added to the same
recorder; read after 40 trades with the same pass rule. One try; no changes before its reading.

### R3 history result (26 Nov 2026 16:53 AEST, clock-read 06:52 UTC; `ta_time_r3_hist_v1.py` -> `optB_out_v1\ta_time_r3_hist_v1.json`): FAILS AS A MONEY RULE
| R3 | 2016-19 | 2020-23 | 2024-25 | All |
|---|---|---|---|---|
| stress days | 55 trades, hit 64%, +5.9 bp | 308, 53%, -3.7 | 44, 59%, **-14.1** | 407, 55%, **-3.5 bp** (median +6.1) [90%: -11.4, +4.2] |
| non-stress days | 327, 53%, +1.8 | 197, 57%, -0.1 | 175, 55%, +2.0 | 699, 55%, +1.3 |
| all days | 382, 54%, +2.4 | 505, 55%, -2.3 | 219, 56%, -1.2 | 1,106, 55%, -0.5 |
The median stress-day trade wins (+6 bp) but the mean loses: a few violent reversals on stressed days (2021 -18 bp a trade, 2025 -26 bp)
outweigh many small wins. Added to the forward recorder anyway, as planned (dry run 16-25 Nov: one day alone was -235 bp).
**Pattern across R1-R3:** the conditions raise the hit rate, but the losing trades are larger than the winners, so following the trend
pays about nothing on average; on stressed days the tail is worst.

## Amendment 2: rule R4 added (26 Nov 2026 18:05 AEST, clock-read 08:05 UTC, BEFORE R4 was scored)
From `PREREG_2026-11-26_overnight-es_v1.md` (the pre-open hour continues into the day; chosen after seeing it).
**R4, "pre-open hour sets the day".** PRE = ES 08:29 -> 09:29 New York return. PRE > 0 -> LONG SPY 09:31 -> 15:55; PRE < 0 -> SHORT.
Also with a size floor |PRE| >= 10 bp (one variant, fixed now). History: descriptive (2016-07 .. 2025-10, 3 periods), mean bp, hit,
median, 90% bootstrap. Forward: the recorder logs ES=F 1-minute (Yahoo) 08:29 / 09:29 and SPY 09:31 / 15:55; read after 60 trades
with the same pass rule (beat zero with the 90% lower bound above zero).

### R4 history result (26 Nov 2026 18:06 AEST, clock-read 08:05 UTC; `ta_time_r4_hist_v1.py` -> `optB_out_v1\ta_time_r4_hist_v1.json`)
| R4 (SPY 09:31 -> 15:55, before costs) | 2016-19 | 2020-23 | 2024-25 | All |
|---|---|---|---|---|
| sign of the pre-open hour | 803 days, hit 53%, +2.6 bp | 962, 50%, -2.2 | 441, 53%, +2.5 | 2,206, 52%, +0.5 [90%: -2.3, +3.2] |
| only when the pre-open hour moved >= 10 bp | 301, 53%, -0.5 | 556, 52%, **+5.9** | 222, 57%, **+6.6** | 1,079, 53%, **+4.3** [-0.8, +9.4] |
| always long (comparison) | 803, 55%, +1.1 | 962, 53%, +1.9 | 441, 54%, +2.3 | 2,206, 54%, +1.7 |
The plain sign adds nothing (below always-long). With the 10 bp floor (fixed before scoring) it is the best plain rule today: +4.3 bp a
day, positive in 2020-23 and 2024-25 and 7 of 10 years, not clear of zero. Added to the forward recorder (ES=F 1-minute from Yahoo; dry
run on 16-25 Nov computed every value). Read after 60 forward trades.
