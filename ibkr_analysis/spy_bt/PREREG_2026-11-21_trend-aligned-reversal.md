# Pre-registration: owner's reversal rule, taken ONLY in the direction of the bigger trend (21 Nov 2026, before results)

Owner 21 Nov 2026: "You work direction 1" (improve the current trading strategy). Previous tests: the reversal signal on its
own does not predict SPY direction (direction_diagnostic.txt). Idea tested here: a dip is bought only in an uptrend and a
spike sold only in a downtrend (the owner's Scenario 3: the 4-hour chart showed what the 15-minute chart missed).

## Base signal (unchanged from Trading Strategy V1, 15-minute bars, fires when it becomes true, 10:00-15:00 NY)
CALL when close < lower Bollinger Band (20, 2) and RSI(6) < 25 and NEW0 看底 (中线 < 20);
PUT when close > upper band and RSI(6) > 80 and NEW0 看顶 (中线 > 80).

## Trend filters (only these three)
- T1 daily: take a CALL only if yesterday's SPY close > its 50-day average; a PUT only if below.
- T2 4-hour: two bars a day (09:30-13:30, 13:30-16:00); take a CALL only if the last completed 4-hour close > its
  20-bar average; a PUT only if below.
- T3 both T1 and T2 agree.

## Stage 1 - does it predict direction? (no options, no costs)
Signed SPY move from one minute after the signal to +20 / +60 minutes, in basis points, in the trade's direction.
- Design years 2022-01-03 .. 2023-12-29: report T1, T2, T3 (and the unfiltered base for reference); CHOOSE the filter
  with the highest t-statistic at 60 minutes. If none has t >= 2.0 at 60 minutes, stop: no trend filter rescues the rule.
- Check years 2024-01-02 .. 2025-10-31, ONE look at the chosen filter only: PASS if the 60-minute mean is > 0 with
  t >= 1.5 and the share of signals that moved the right way is > 50%.

## Stage 2 - only if Stage 1 passes: option P&L on the check years
Dataset 0 DTE outcomes (60-minute hold, +50% / -25%), one position, max 2 a day, none after a loss, per contract, with the
$2 / contract spread stress. Reported, plus Set B (Nov 2025 - Jul 2026, real bid / ask) as a second look.

## Honesty
2022-25 has been looked at for this rule family twice already (but never with a trend filter). A PASS earns the owner's
free paper-account test, not money.

## RESULT (21 Nov 2026; trend_aligned_report.txt)
**STAGE 1 STOP.** Design years 2022-23, 60 minutes after the signal: base -1.9 bp (t -0.6); T1 daily -5.0 bp (t -1.1);
T2 4-hour -6.1 bp (t -1.3); T3 both -6.4 bp (t -1.1). No filter reached t >= 2.0; the trend filters made the 60-minute
direction slightly WORSE in the design years. No filter was chosen. The check years were printed for the record only
(all within t +0.4 .. +1.1, no decision). Stage 2 not run.
