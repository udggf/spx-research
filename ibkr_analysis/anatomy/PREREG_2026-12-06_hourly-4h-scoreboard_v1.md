# PREREG 6 Dec 2026: hourly / 4-hour rare-setup scoreboard (combinations of 1h, 4h and daily conditions that strongly preceded a move, beyond luck)

Owner, 6 Dec 2026: "the question becomes other than daily, at 4-hourly and hourly, are there any patterns that may hold"; then "yep let's work on hourly 4 hour
scoreboard" (go for this fitted search). Written and committed before any rate of this search is computed. Same shape as the daily scoreboard
(`PREREG_2026-12-06_rare-setup-scoreboard_v1.md`), moved to intraday decisions.

## Bars, decisions, outcome (no fixed clock)
- Regular session only, 1-minute bars (end-labelled; SPY 2016 - 19 Nov 2018 from `~/mm/ag_work/v33_old/old/SPY`, later and all other funds from moomoo `~/mm/in/moomoo/1m`).
- 1-hour bars: 09:30-10:30, 10:30-11:30, 11:30-12:30, 12:30-13:30, 13:30-14:30, 14:30-15:30, 15:30-16:00. 4-hour bars: 09:30-13:30 and 13:30-16:00. Daily
  bars from the same minutes. Early-close days are left out.
- Decision points: the close of each 1-hour bar (10:30, 11:30, 12:30, 13:30, 14:30, 15:30, 16:00), 7 a day. Every condition uses only bars completed at the decision
  (a 4-hour bar counts only once it has closed; daily conditions use the days before).
- Outcome: X = 0.5 x daily ATR20 (the 20 days before). UP hit = the price reaches the decision price + X before - X, minute by minute, within the next 390 regular-
  session minutes (about one session, across the overnight gap); DOWN = the mirror. A minute that crosses both = ambiguous = miss for both (counted).
- One case a day per combination: only its first firing of the day counts (waiting is the default; no stacking of the same day).

## Conditions (48)
- For each of 1h (prefix H) and 4h (prefix F), on that frame's own bars: T1 close > EMA20; T2 close < EMA20; T3 EMA8 > EMA20 > EMA60; T4 EMA8 < EMA20 < EMA60;
  S1 RSI(6) < 20; S2 RSI(6) > 80; S3 close below the lower Bollinger band (20, 2); S4 above the upper; S5 KDJ(9,3,3) J < 0; S6 J > 100; S7 NEW0 pit (short RSV8 3/3,
  mid RSV21 5, long RSV55 5 all < 15); S8 NEW0 top (all > 85); S9 three lower closes in a row; S10 three higher closes; C1 lower wick >= 2 x body and close in the
  upper half; C2 the mirror; C3 bullish engulfing (up bar whose body covers the previous down bar's body); C4 bearish engulfing; C5 bar return <= -1.5 x the sd of the
  20 bar returns before it; C6 >= +1.5 sd.
- Daily (days before): D1 close > SMA200; D2 close < SMA200; D3 RSI(14) < 30; D4 RSI(14) > 70.
- Time of day: K1 decision at 10:30 or 11:30; K2 12:30 or 13:30; K3 14:30 or 15:30; K4 16:00.
- Combinations: every single, pair and triple without a contradictory pair (each T1/T2, T3/T4, S1/S2 ... C5/C6 within a frame, D1/D2, D3/D4, and any two K).
  Each tested for UP and DOWN.

## Data and bars (fixed now; same as the daily scoreboard)
- Discovery: SPY 4 Jan 2016 - 22 Dec 2020. Halves 2016-2018 / 2019-2020. Pass: >= 40 case days, >= 70%, >= 60% with >= 10 cases in each half.
- Confirmation: 10 Jan 2022 - 19 Nov 2025 on SPY, QQQ, DIA, IWM, XLE, XLF, XLK, SMH: pooled by date >= 60%, date-bootstrap lower bound >= pooled base + 5 points,
  SPY >= 15 cases and >= 55%, >= 5 of 8 funds (>= 5 cases) above their own base.
- Reserved: `holdout_2021.keep` on every row (drops 23 Dec 2020 - 7 Jan 2022 and from 20 Nov 2025). Indicators are computed inside contiguous segments.
- Luck check: the whole search repeated 20 times with outcomes shifted by whole days (at least 250 sessions) inside each segment, one shared offset per segment across
  funds. FOUND only if the real survivors outnumber the largest shifted run.
- Information only (cannot change the verdict): the repeat check of the daily search (>= 10 points above base in discovery and >= 5 points above in confirmation),
  real against shifted; and how many survivor days are not Trading Model V1 days.

## Reading
- FOUND: survivors go to their own option-pricing prereg and the overlap check with Model V1. NOT FOUND: hourly / 4-hour combinations of this menu do not beat luck at
  70%; reported with the counts.
- Cost note, written now: an intraday bounce of 0.5 daily ATR (about 0.5% of SPY) is enough to pay a 1DTE option; a smaller target would not be.

## Expected, written first
- Discovery: many 70% combinations (most luck). Survivors 0-4, mostly dip-in-uptrend shapes at the close (K4) that overlap Model V1. FOUND about 3 times in 10.

## Review
- In-session reviewer agent reads this file and `hss_train2_v1.py` before the run; fixes go in as amendments before any rate is read.

## Amendment 1 (6 Dec 2026, in-session review, before any rate was computed; dry runs print data spans only)
- Must-fix (luck check): the outcome of a decision no longer waits for the 200-day daily warm-up (only ATR20 is needed), so shifting outcomes by whole days does not
  move a block of missing outcomes onto valid days; base rates are computed on decisions with valid features and an outcome, as before.
- Must-fix (early closes): the NYSE 13:00 closes 2016-2025 are dropped by name (moomoo keeps after-hours prints, so those days passed the 16:00 check); asserted.
- SPY's two sources never mix within a day (moomoo SPY from 20 Nov 2018 only). Bad-print wicks are clamped with `spy_clean_wicks_v1.clean` on every fund (rule built
  on SPY; clamped bars: SPY 33, QQQ 9, DIA 5, IWM 7, XLE 14, XLF 6, XLK 3, SMH 14). A decision has no outcome when the next array day is not the next exchange session
  (moomoo SPY daily calendar): 10 such days in discovery, 7 per fund in confirmation.
- The confirmation lower bound is the 2.5th percentile of 2,000 date-bootstrap draws (as the daily scoreboard). Dry run after the fixes: discovery 1,243 days, 8,484
  decisions with an outcome; confirmation 963 days per fund.

## RESULT (6 Dec 2026, after Amendment 1; train2 `hss/hss_result_v1.json`, `hss/hss_detail_v1.csv`): NOT FOUND
- 17,164 combinations x up / down. Discovery (SPY 2016-2020, 1,243 days; base UP 38.9%): 3 passes, all one shape: 4-hour close below the lower Bollinger band AND
  4-hour KDJ J < 0, for UP (70.2% on 47 case days; the other two add "1h EMA stack down" or "4h close below EMA20", same days). The 20 shifted runs gave 0
  discovery passes each, so the shape is above luck in discovery.
- Confirmation 2022-2025 FAILED: pooled by date 39.4% against a base of 40.6% (133 dates); SPY alone 58.5% on 41 days (base 40.2%), XLF 55%, IWM 52%, QQQ 43%,
  DIA 42%, XLK 39%, XLE 30%, SMH 27%. Survivors 0 (shifted max 0). FOUND = no.
- Reading: no hourly / 4-hour combination of this menu held across funds. The one shape that beat luck in discovery (a 4-hour oversold extreme: below the lower band
  with J under 0) held on SPY alone later (58.5% against 40%) but not on the other funds. Information only: a SPY-only lead, close to the dip family, for new days.
- Information only, after the result (owner: overlap check, `h4_oversold_overlap_v1.py`): the 4-hour oversold shape on SPY fired on 47 days in 2016-20 (35 within one
  session of a Trading Model V1 day) and 41 in 2022-25 (26 near Model V1). New days: 12 in 2016-20 (75% up first) and 15 in 2022-25 (60%, base about 40%), about 2.4 and
  3.8 a year, but often in pairs (a 16:00 firing and the next day's 10:30 firing read the same 4-hour bar), so about 2 separate episodes a year. It fires at the
  4-hour closes: 10:30 (yesterday's bar) 43-49%, 13:30 about 29%, 16:00 about 25%. Mostly the dip family Model V1 already trades.
- Information only (owner: "no 4hr, 1hr only", `h1only_v1.py`): the 3,160 combinations built from 1-hour conditions (time of day and daily allowed, no 4-hour):
  779 had >= 40 SPY days in 2016-20; the best reached 61-62% (none 65%); UP base 39%, DOWN 34%. Later (2022-25, 8 funds) the best ones made 36-45% against bases of
  36-41%: nothing held. The best UP: 1h close below EMA20 + hammer wick at the 16:00 close (61% -> 44% vs 41%).
