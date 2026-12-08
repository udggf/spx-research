# PREREG: the opening-range breakout of github.com/Jakeschincariol/day-trader-skill, traded as written (v1)

Written 8 Dec 2026 23:37 AEST, before any number, under `BRIEF_github-repo-assessment_v1.md`. Label: IDEA / SCREEN on seen years.

## Step 1: what the repository is (read as text, not run; MIT licence)
Eleven Claude skills for day trading stocks from Yahoo data (scanner, news, entry timer, exit planner, a Monte Carlo "time machine", risk,
budget, broker ticket, alerts, earnings reader, Congress-trade reader). It reports no results of its own (one worked example: TSLA,
19 Oct 2026). Sorted:
- **STRATEGY: the opening-range breakout** (`trader-entry/entry.py` + `trader-exit/exit.py`). Longs only in v2.
- **SCORE CANDIDATES** (daily closes, `trader-scanner/scan.py`, no exit): breakout_20d, bull_flag, reclaim_ma20, oversold (RSI 14 < 30),
  oversold_bounce. To be tested as card votes in a separate prereg (step 2b), not here.
- NEITHER: news, analyst, Congress trades (data we do not hold), time machine, risk, budget, broker, alerts.
Already covered: an opening-range break was one of the 17 indicator events of an earlier cycle, Crabel's ORB was in Layer 4 (identification
not confirmed), and the v4-B opening drive (09:30-09:35 direction, opening-range stop, 11:30 exit) failed on 2018-20. None used this rule
(close above the 15-minute high, midpoint stop, R-multiple target, flat 15:55), so it is run on its own terms.

## Rule, as the source has it (no look-ahead found: the trigger is a COMPLETED bar's close; re-coded on closed bars only)
- 5-minute bars. Opening range = high and low of the first 15 minutes (the 9:30, 9:35, 9:40 bars).
- Entry: the first completed 5-minute bar after the range that CLOSES above the range high, at that close; no entry before 9:45 or after
  15:30 (bar close time). One trade a day.
- Stop: the range midpoint (default for this entry). Target: 2R (default; the worked example uses 1R), R = entry - stop. A risk under
  0.05% of the price is refused (no trade). Flat at 15:55 either way.
- Settings the source leaves open, fixed now: range 15 or 30 minutes; stop range midpoint or range low; target 1R or 2R. 8 settings.
- Short side: the source plans longs only; the mirror (close below the range low, stop midpoint or range high) is reported apart.

## Trade, fixed (brief step 2a)
SPY, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (holdout guard on), regular session. After entry the 1-minute bars are walked: the stop or
the target fills at its level, or at the bar's open if the bar opens beyond it; if one 1-minute bar touches both, the stop is taken first
(conservative). Otherwise out at the 15:55 close. Cents per US$680 share, 9c cost a trade.

## Reading: 8 settings x 2 sides = 16 cells
PASS: 60+ trades, after cost above zero in each period, day-unit score (`svs8 H.score`) 2.5+. LEAN: each period above zero, score 1.5+.
TOO FEW under 60. Same-day only (the rule is flat by the close), so no buy-and-hold comparison is needed.
Checks before the real run: the signal on the first two thirds of the days equals the full run's; the fill engine on driftless synthetic
days (1-minute bars from 200 fine steps each) must average zero.

## Expected, written first
Tonight's Donchian and fractal runs: a close beyond a level has already made the move, and from there SPY is a coin flip. Expect the long
side about 0 to +0.02% before cost, under the 9c cost after; 0 PASS, at most one LEAN. Shorts lose.

## Files
`dts_orb_train2_v1.py` (one run; refuses if `dts_orb_result_v1.json` exists; result read-only).
