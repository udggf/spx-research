# PREREG 6 Dec 2026: intraday capitulation scoreboard on 5- and 15-minute bars (forced-selling moments, event outcome, overnight allowed)

Owner, 6 Dec 2026: "We need to look for that in hourly maybe or 15m 5m" (the forced-selling / fear idea at intraday scale); "Go" (go for this fitted search).
Written and committed before any rate of this search is computed. Same machinery as `PREREG_2026-12-06_hourly-4h-scoreboard_v1.md` (+ its Amendment 1:
early closes dropped, one SPY source a day, wick clamp, next-session check, luck check on outcomes only), imported from `hss_train2_v1.py`.

## Nearest earlier test, and why this differs
- Cycle 24 (1 Dec): "stressed" 1-minute marks with a 5-minute drop, fixed 15-60 minute holds: +3 to +12 cents of SPY, under the 6-7 cent option cost; closed as a
  15-60 minute idea. This differs: (1) the outcome is a bounce of 0.5 daily ATR before an equal drop, no clock, the overnight allowed (the structure that clears
  the cost in Model V1); (2) capitulation is a combination of signs (volume spike, size of the day's drop, distance below VWAP, new low, oversold 5m / 15m, fear),
  searched as combinations, not one stress number.

## Bars, decisions, outcome
- Regular session 1-minute bars as the hourly scoreboard (SPY 2016 on; funds from Nov 2018). 5-minute and 15-minute bars from them.
- Decisions: the close of each 15-minute bar, 09:45 ... 16:00 (26 a day). Only bars completed at the decision are used; daily values from days before.
- Outcome as the hourly scoreboard: +-0.5 x daily ATR20 first touch from the decision price within the next 390 session minutes (overnight included); a minute
  crossing both = miss; one case a day per combination (its first firing).

## Conditions (53)
- On 5-minute (prefix M) and 15-minute (prefix Q) bars, the hourly scoreboard's 20 per-frame conditions unchanged (T1-T4 trend, S1-S10 stretch incl. RSI6 20/80,
  Bollinger 20/2, KDJ J 0/100, NEW0 15/85, three lower / higher closes, C1-C6 candles).
- Day so far: P1 price at least 0.5 x ATR20 below the previous close; P2 at least 1.0 x ATR20 below; P3 price at least 0.3 x ATR20 below the session VWAP (from
  09:31); P4 a new low of the day made within the last 15 minutes.
- Volume: V1 the last 15 minutes' volume >= 2 x the median of the same 15-minute slot over the 20 sessions before; V2 >= 3 x.
- Context: D1 previous close > SMA200; D2 < SMA200; X1 VIX previous close >= 25.
- Time: K1 09:45-11:00; K2 11:15-13:00; K3 13:15-14:45; K4 15:00-16:00.
- Combinations: singles, pairs and triples without a contradictory pair (the hourly scoreboard's frame pairs for M and Q, D1/D2, any two K). UP and DOWN.

## Data, bars, luck check, reading
- Discovery SPY 2016 - 22 Dec 2020 (halves 2016-18 / 2019-20); confirmation 2022 - 19 Nov 2025 on the eight funds; reserved rows dropped by `holdout_2021.keep`;
  bars exactly as the hourly scoreboard (>= 40 case days, >= 70%, halves >= 60% with >= 10; pooled >= 60%, lower bound (2.5th percentile, 2,000 date draws) >= base + 5,
  SPY >= 15 cases and >= 55%, >= 5 of 8 funds above base); 20 shifted runs, FOUND only above the largest. Information: the repeat check and the overlap with Model V1.
- FOUND -> option pricing (overnight call if the survivors are late-day) and the overlap check. NOT FOUND -> intraday capitulation combinations do not beat luck.

## Expected, written first
- A few discovery passes, mostly late-day (K4) flushes in an uptrend that overlap Model V1; FOUND about one time in four.

## Review
- In-session reviewer agent reads this file and `css_train2_v1.py` before the run; fixes go in as amendments before any rate is read.

## Amendment 1 (6 Dec 2026, in-session review, before any rate; dry runs print data spans and condition shares only)
- Must-fix: P4 (a new low of the day in the last 15 minutes) is never true at 09:45 (it was always true there, making P4 a copy of the 09:45 time slot).
- The previous close, the daily ATR, SMA200 and VIX are used only when the previous array day is the previous exchange session (else the decision has no valid
  features). SPY volume units are compared across the source switch (20 Nov 2018): if the median daily volume of the 20 sessions after over the 20 before is outside
  0.67-1.5, those 20 sessions get no valid features. The re-attached volume is asserted complete; clamped wick counts are printed.
- Noted: P1 with P2 equals P2 and V1 with V2 equals V2 (about 100 duplicate combinations); they appear in real and shifted runs alike, so FOUND is unaffected.

## RESULT (6 Dec 2026, after Amendment 1; train2 `css/css_result_v1.json`): NOT FOUND
- 23,461 combinations at 26 decision times a day. Discovery (SPY 2016-2020, 1,243 days): 0 passes; shifted runs 0. No combination of intraday capitulation signs
  (day's drop, VWAP distance, new low, volume spike, 5m / 15m oversold, wick, fear, time of day) reached 70% for a 0.5-ATR bounce first, even with the overnight allowed.
