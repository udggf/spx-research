# PREREG NB-C: the owner's reads, Batch C. The sequence reads, coded as events with memory and named levels

**Status:** plan, committed before the run. Claude, 2 Dec 2026, about 21:30 AEST (train2 clock). Identification checks ("is the read right?"). No model, no rule, no book touched.
**Owner:** "go" (after the Batch B report named Batch C as the next test). Catalogue: `OWNER_NOTES_CATALOGUE_2026-12-02_v1.md` (R10, R16, R17 / R29, R18, R22, R27, R28, R30, R31).
**Rules in force:** `PLAN_2026-12-02_next-design-mitigations_v1.md`. No decision row, outcome or price bar dated in either reserved year is loaded (`holdout_2021.refuse`). Decisions are the rows allowed by `keep`. The margin days (23-31 Dec 2020, 3-7 Jan 2022) are used only as lookback history for the daily series. No 2021 price is used even as lookback: daily averages are restarted on 3 Jan 2022 and a check that needs them starts after its warm-up.

## Data and statistic (as Batch B)
- SPY, every 5-minute decision 09:45 to 15:40: Dec 2018 to 22 Dec 2020, and 10 Jan 2022 to 19 Nov 2025.
- Outcome: SPY move from the next minute's close to 30 and 60 minutes later, and to 15:55, in cents at $680, signed by the side the read gives.
- Each read against a NAMED, MATCHED base. Difference of means over all rows of both groups, day-clustered standard error.
- **VALID READ:** |t| at least 2 at 60 minutes over all rows, the same sign in both periods, in the direction he states. |t| of 2 or more the other way with the same sign in both periods: OPPOSITE. Fewer than 50 moments or fewer than 30 days on the read side in all rows: TOO FEW. Otherwise NOT SHOWN. A read that shows only at 30 minutes is reported as such and is not a pass.
- **Nine judged checks.** No threshold is revisited after the result.

## Units
"1m range" = the average range of the last 20 one-minute bars. "Daily range" = the average range of the prior 14 days. "Midline" = the 20-bar average of one-minute closes; its "band" = 2 standard deviations.

## The checks, as coded (his words in quotes)
1. **R10 lost the middle line and could not recover it** ("1m loses the middle line and cannot recover it = sell / get out"; "attempt to claim mid band but getting squashed down").
   - Event: the most recent close-through of the 1-minute midline, 3 to 15 bars ago.
   - Read: since then price came back to within a quarter band of the midline at least once and no bar closed back across it. Base: it closed back across and is on the old side now. Side: the direction of the loss.
2. **R17 / R29 broke the earlier high and held, against failing there** ("continue if it breaks the previous high made at 14:03; if it fails there, get out"; "the 9:50 high was not reached").
   - Level: the session high made at least 30 minutes ago that then stood untouched for 20 minutes. Test: the last 10 bars came within one 1m range of it.
   - Read: the decision bar closes above the level. Base: it closes more than one 1m range below it. Side: up. The mirror at the session low, side down.
3. **R18 two or three rejections at one level** ("2-3 one-minute candles rejected at the same level = reversal confirmed").
   - In the last 15 bars: separate pushes into the top zone (within half a 1m range of the 15-bar high), the last of them within the last 6 bars, and the decision bar closing at least one 1m range below that high.
   - Read: two or more separate pushes. Base: exactly one. Side: down. The mirror at the 15-bar low, side up. If both ends qualify, the end touched more recently counts.
4. **R30 a failed breakdown** ("1m attempted to drop at 12:26 but regained the lower band").
   - Level: the low of the 30 bars that ended 10 bars ago. Event: the last 10 bars went below it.
   - Read: the decision bar closes back above it by at least half a 1m range. Base: it closes below it. Side: up. The mirror for a failed breakout, side down.
5. **R22 stay in when the short frames are stretched your way and the daily is low** ("hold past 30 minutes when 1m / 5m are stretched in my favour and the daily is low in its band").
   - Read: the 1-minute and 5-minute bands both at 0.85 or beyond upward and the daily band position at -0.3 or below. Base: the same short stretch with the daily above -0.3. Side: up. The mirror, side down.
6. **R27 a daily moving average holding** ("daily level MA 60 seem to be holding"; "MA support on daily level").
   - Levels: the prior day's 20-day and 60-day exponential averages (restarted in each period, used after 120 days).
   - A hold: the day opened more than 0.15 of a daily range above the level, the day's low came within 0.15 of a daily range of it, that low was made in the last 60 minutes, and price is above the level. Side: up. The mirror from below, side down.
   - Base: the same hold at a placebo level 0.7 of a daily range above or below each average (and not within 0.3 of a real one). So it asks what the AVERAGE adds to a bounce.
7. **R28 volume on the hourly bars** ("volume on hourly 11 and 10 are huge, suggesting many swapped hands, now pumping").
   - Huge: the last completed hourly bar's volume at least 1.5 times the median of that same hour over the prior 20 days. Direction: the forming hour has moved at least 0.15 of an hourly range from its open.
   - Read: that move after a huge hour. Base: the same move after an hour that was not huge. Side: the move. From the second hourly bar of the day.
8. **R31 the last daily candles** ("daily trend from the look of three candles looks good, rose from the lower band").
   - Read: the last three completed daily candles all closed above their opens and the close before them sat at -0.5 or lower in the daily band. Base: the same low start without three up candles. Side: up, for every decision of the day. The mirror from the upper band, side down.
9. **R16 the long-wick swing** ("the level that counts is yesterday's long-wick low, not the latest small pivot").
   - Level: yesterday's low. A hold as in check 6. Read: yesterday's candle had a lower tail of at least 40% of its range. Base: the same hold where yesterday's tail was shorter. Side: up. The mirror at yesterday's high with a long upper tail, side down.

## Known overlaps (stated before the result)
- Checks 2 and 4 are the same idea at two scales (the session extreme against a 30-minute extreme). Checks 6 and 9 share the "hold" definition. Layer 2 (Nov) found 23 kinds of level no different from random prices; checks 6 and 9 ask what the average and the long tail ADD, which Layer 2 did not.
- R10 was tested as an entry in cycle 31 (`mid_fail2`, about zero) with a looser coding; this is the event as he states it, against a matched base.

## What a result changes
As Batch B: a pass goes to Antigravity for audit and then to the list of reads to encode; a failure is not dressed up; a new wording from the owner is a new check with its own plan.

## RESULT (2 Dec 2026, about 21:50 AEST): no check passes; all nine NOT SHOWN
106,272 decisions on 1,476 days. Difference against the matched base at 60 minutes, cents.

| # | Check | Read moments (days) | Read | Base | Diff (t) | 2019-2020 / 2022-Nov 2025 | 30 min diff (t) | To close diff (t) | Reading |
|---|---|---|---|---|---|---|---|---|---|
| 1 | R10 lost the midline, failed to recover | 40,091 (1,476) | +1.0 | -0.3 | +1.3 (0.52) | -1.4 / +2.6 | -0.4 (-0.21) | +6.7 (1.58) | NOT SHOWN |
| 2 | R17 / R29 broke the earlier extreme and held, against failed | 3,450 (1,244) | +7.5 | +4.6 | +2.9 (0.46) | +6.6 / +1.3 | +0.1 (0.02) | -9.4 (-0.91) | NOT SHOWN |
| 3 | R18 two or more rejections, against one | 22,798 (1,476) | -0.9 | +0.1 | -1.0 (-0.43) | -1.4 / -0.8 | -1.4 (-0.85) | +0.5 (0.12) | NOT SHOWN |
| 4 | R30 failed breakdown / breakout | 19,392 (1,476) | -1.3 | -3.9 | +2.7 (1.05) | -8.6 / +8.4 | -0.5 (-0.29) | +5.1 (1.19) | NOT SHOWN |
| 5 | R22 short frames stretched your way, daily on the far side | 2,283 (881) | +12.3 | +1.2 | +11.1 (1.15) | +12.7 / +12.2 | +4.7 (0.72) | +24.5 (1.17) | NOT SHOWN (same sign and size in both periods, under the bar) |
| 6 | R27 hold at a daily average, against a placebo level | 3,250 (238) | -7.0 | -8.8 | +1.7 (0.12) | +14.0 / -2.6 | -0.2 (-0.03) | -5.7 (-0.15) | NOT SHOWN |
| 7 | R28 move after a huge-volume hour, against not huge | 9,464 (505) | +7.2 | +4.6 | +2.6 (0.27) | +14.0 / -3.9 | +3.9 (0.84) | +33.0 (1.58) | NOT SHOWN |
| 8 | R31 three daily candles off the band | 6,174 (98) | -8.9 | +2.1 | -11.0 (-0.97) | -8.6 / -11.7 | -6.8 (-1.24) | -63.2 (-1.60) | NOT SHOWN (leans the other way) |
| 9 | R16 hold at the long-tail extreme of yesterday, against a short tail | 2,594 (179) | -14.1 | -8.5 | -5.6 (-0.36) | -34.2 / +7.9 | -3.3 (-0.42) | -101.5 (-1.90) | NOT SHOWN (to the close it leans the other way) |

**Reading.**
- **Nothing passes.** The nearest is R22 (+11 cents, the same in both periods, t 1.15): too weak to count, and it is a hold rule, not an entry.
- **Two codings are too loose to be the event he means, and that is a fault of the coding, stated plainly:** check 1 fires on 43% of all moments and check 3 on 24%. A thing that is true almost half the time is not a signal. His R10 and R18 are rarer events seen in a context (after a call is already on, at a level he has named). The level-based checks (2, 4, 6, 9) and the daily ones (7, 8) are selective and still show nothing.
- **Count so far:** 29 checks of his reads taken one at a time (Batch A 10, Batch B 10, Batch C 9): 1 pass (the hourly candle turning up, weakened in Batch B), 1 opposite (the reversal read as coded). That is what chance alone gives. Taken one at a time, as conditions on the chart, his reads do not predict the next 30 to 60 minutes of SPY.
- **What this does not say:** that his method is empty. Step zero found that his rules TOGETHER pick better moments than random minutes on the same side (about 5 cents) and his exits beat a simple stop. The evidence is in the combination and the timing, not in any one read; and the size found there is below the cost of trading it.

**Audit (Antigravity, 2 Dec 2026): HOLDS WITH A LIMIT.** Holdout isolation clean. One seam: the hourly range used in check 7 (`hb["atr"]`) is not restarted at the 2021 gap, so the first two days of January 2022 borrow December 2020 hours. Negligible for check 7 (t 0.27); noted, not re-run.
