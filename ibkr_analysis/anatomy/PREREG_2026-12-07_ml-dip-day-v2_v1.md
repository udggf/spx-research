# PREREG 7 Dec 2026: ML version 2, "which weak closes bounce" (meta-labeling on the dip family, daily + minute inputs). Stage 1 = ranking only, no money.

Owner, 7 Dec 2026: "Yes please use the minute by minute part that worked as well" (to: write the rules for the dip-day ML version 2). Read as: the model gets the
minute-data inputs of the dip day (how the day traded into the close) beside the daily inputs. Written before any number. Method = stage 1 (`mls_train2_v1.py`,
FAIL on intraday breakouts, AUC 0.536): same model settings, no tuning.

## Events (the primary signal: a wide net on the family that holds)
- Funds: SPY, QQQ, DIA, IWM, SMH, XLK, XLF, XLE (moomoo 1-minute, regular session, early closes dropped, wicks clamped; `css_train2_v1.load_min_v`).
- Window 4 Jan 2016 - 19 Nov 2025 for SPY; the other funds from their first minute bar; `holdout_2021.keep` applied (2021 and everything from 20 Nov 2025 out).
- Decision time 15:56 ET (as the exhaustion close). Event = a fund-day whose 15:56 price sits in the bottom 30% of the day's range to 15:56
  (IBS = (P - Low) / (High - Low) <= 0.30), with at least 60 earlier sessions in the same data segment and the next session present.
- Entry price P1 = the 15:57 close.
## Label (event outcome, not a fixed clock)
- y = 1 if, from the next session's first bar on, the price touches P1 + 0.5 x ATR20 before P1 - 0.5 x ATR20 (1-minute highs / lows; ATR20 = mean true range of the
  20 sessions before the event day; both in one bar = 0; neither within 2 sessions = sign of the last close against P1). Overnight gaps count: the first bar's
  open beyond a level is a touch. Secondary label (information): next session's 15:55 close > P1.
## Inputs (all known at 15:56 of the event day; no input from 15:57 or later)
- Daily (today's "close" = the 15:56 price): distance from SMA20 / SMA50 / SMA200 of prior closes; returns over 1, 3, 5, 10, 20 sessions; number of lower closes in
  a row; today's opening gap in units of the 20-day sd of daily returns; ATR20 as % of price; RSI(2) and RSI(14); yesterday's IBS; lowest-of-7 flag; below
  yesterday's low flag; day of week; sessions to month end; VIX previous close and its 1-day and 5-day change; FOMC decision next session (official list).
- Minute ("how the day traded"): IBS at 15:56; open -> 15:56 return; returns over the last 30 / 60 / 120 minutes; minute of the day's low (0-1); share of the
  day's range made after 15:00; 15:56 price vs session VWAP in ATR20 units; volume of the last 30 minutes and of the day vs the 20-session median of the same span;
  realized volatility of the day (1-minute) vs its 20-session median; first-hour return; drop from the day's high in ATR20 units; RSI(6) on 5-minute closes and on
  15-minute closes at 15:55; count of 5-minute bars closing lower in the last hour.
- Market context for the non-SPY funds: SPY's open -> 15:56 return and SPY's IBS at 15:56 that day. Fund as a category.
## Model and validation (fixed now)
- LightGBM, stage 1's parameters unchanged (300 trees, learning rate 0.03, 15 leaves, min 50 a leaf, 0.8 row / column sampling, seed 7).
- Expanding walk-forward by calendar year, test years 2019, 2020, 2022, 2023, 2024, 2025; training = all earlier events, with the last 5 sessions before each test
  year purged (labels run up to 2 sessions).
- Luck check: the same walk with training labels shuffled, 5 seeds. Date-clustered bootstrap (1,000 resamples of event dates) for the pooled AUC interval.
- Reported by regime (label at decision time): above / below SMA200; VIX previous close < 18, 18-25, > 25; and for SPY events alone.
## Reading
- PASS: pooled out-of-sample AUC >= 0.60 (owner's rule) AND >= 5 of the 6 years >= 0.55 AND shuffled mean < 0.53 AND SPY-only AUC >= 0.57.
  A PASS only opens a separately pre-registered money test (next-day calls on the top-ranked events, real quotes). No money number in this stage.
- Information either way: single-input AUCs (IBS, 5-day return, VIX) to show what the model adds; top and bottom decile bounce rates; whether the model's score
  ranks the Model V1 days (F1, setup 1, exhaustion close) among the SPY events.
- Expected, written first: AUC 0.52-0.56; PASS about one in ten. These years were seen by the daily scoreboard and tonight's tests: a PASS would still need the
  forward record.

## Amendment 1 (owner, 7 Dec 2026: "Add 3.2 inputs like floor ceilings"; written before any number)
v3.2's floors and ceilings (`fr_engine_train2_v1.py`: a level is a price tested more than once with spaced tests; it is broken by a close through it) are added as
inputs, in a simplified form that works at 15:56 on daily + today's bars (the engine itself reads one intraday chart at a time; not ported). All known at 15:56;
P = the 15:56 price; distances in ATR20 units; "previous sessions" never include today's bars after 15:56.
- Day levels: distance from P to yesterday's low and high; to the lowest low and highest high of the previous 2, 5 and 20 sessions (the owner's look-back windows:
  two days, a week, a month).
- Daily floors and ceilings: a swing low (a daily low below the lows of the 2 sessions each side, confirmed before today) in the previous 20 sessions is a floor;
  a swing high likewise a ceiling. Inputs: distance from P down to the nearest floor at or below P; distance up to the nearest ceiling above P; the number of the
  previous 20 sessions whose low came within 0.25 ATR of that nearest floor (its tests); the number of floors broken today (floor between P and yesterday's close).
- Today's floor: distance from P to today's low (to 15:56); the number of spaced tests of today's low (5-minute bars, at least 3 bars apart, whose low is within
  0.10 ATR of the day's low); whether today's low sits on a floor (number of the previous 5 sessions whose low is within 0.25 ATR of today's low).
- Break or hold: P below the lowest low of the previous 2 sessions (flag); below the previous 5 (flag); the day's low went below yesterday's low but P is back
  above it (a failed break, flag).
Everything else in the rules is unchanged. The tolerances (0.25 and 0.10 ATR, 2 sessions each side, 3 bars apart) are fixed here and not searched.

## Amendment 2 (owner, 7 Dec 2026: "Add it in dont tell to use it. Let it decide and optimise"; before any number)
- The floor / ceiling inputs go in as raw measurements only: no rule, veto or filter is built from them; the model finds its own cut-offs (or ignores them).
- So that the tolerance is the model's choice too, every "test count" is given at three tolerances instead of one: 0.10, 0.25 and 0.50 ATR (tests of the nearest
  daily floor; today's low on a floor of the previous 5 sessions; spaced 5-minute tests of today's low at 0.05, 0.10 and 0.20 ATR).
- The model's own settings stay fixed (stage 1's): they are not searched on these seen years. Information line added: the pooled AUC with and without the
  floor / ceiling inputs (same walk), to show what they add.

## Amendment 3 (reviewer, before any number)
- FOMC flag: scheduled decisions only (five unscheduled statement dates removed: not knowable the day before).
- The 15:56 bar enters by its body (open / close), because the wick cleaner looks one minute ahead. A day's wick clamp uses that day's median 1-minute range (the
  four bars after 15:56 enter that median: negligible, stated).
- A within-fund overnight move of 25% or more is treated as an unadjusted split: a new data segment starts there (60-session warm-up again); listed in the result.
- An event whose first next session does not resolve and whose second session is missing is dropped and counted (no one-session fallback label).
- SPY volume inputs are blank for the 20 sessions after the 20 Nov 2018 source switch if the units changed. The 15-minute RSI uses bars to 15:45 (stated).
- Missing 200-day averages (first 200 sessions of a segment, e.g. most of 2022) are reported by year; the model sees them as missing.

## Amendment 4 (second reviewer, before any number)
- Labels and day highs / lows use the real bars; only the event day's own inputs see the 15:56 bar by its body.
- The SPY volume mask covers exactly the 20 sessions after the source switch. The three largest overnight moves of each fund are printed (split check).
- Reading note: the with / without floor-ceiling AUC difference is one seed; gaps under about 0.005 are noise.

## RESULT (7 Dec 2026, after Amendments 1-4; train2 `mld/mld_result_v1.json`): FAIL
- 3,159 weak-close events on 945 dates (SPY 516, the other seven funds 348-425 each); base rate 55.4% bounce first; 134 not resolved within 2 sessions (sign of the
  close), 2 dropped. Out-of-sample events 2,998.
- Out-of-sample AUC pooled 0.520 (needs 0.60); date-bootstrap 5-95%: 0.491 - 0.548; shuffled labels 0.475 - 0.525 (mean 0.500): not separable from luck.
  By year: 2019 0.506, 2020 0.507, 2022 0.579, 2023 0.546, 2024 0.481, 2025 0.501 (1 of 6 >= 0.55; needs 5). SPY alone 0.501 (needs 0.57).
  By fund: SMH 0.567, XLK 0.545, IWM 0.542, QQQ 0.520, XLE 0.515, DIA 0.505, SPY 0.501, XLF 0.467. Next-close label: 0.496.
- Floor / ceiling inputs (owner): pooled 0.520 with them, 0.512 without: +0.008, inside the noise of one seed. None of them is among the 15 most-used inputs
  (those are SPY's own position in its range, VIX and its changes, SPY's day return, days to month end, distance from the 200-day average).
- Regime: below the 200-day average 0.557, above it 0.491; VIX under 18 0.488, 18-25 0.548, over 25 0.547. Single inputs: RSI(2) 0.540, open-to-15:56 return 0.540.
- Top tenth of scores bounced 65.0% (300), bottom tenth 57.5% (299); SPY top fifth 63.5% (74).
- Model V1's days among the SPY events: 86 days, 68.6% bounce first, against 54.6% for the other 269 SPY weak closes; the model ranks them at the 45th percentile
  on average: the hand-written rules find the good dips, the learner does not.
- Data notes: SMH split 5 May 2023 caught by the guard; the 10 Jan 2022 entries are the 2021 hole. No other move of 25% or more.
- Reading: a tree model on 64 daily + minute + level inputs cannot rank weak closes on unseen years; whatever edge exists is concentrated in the few rare
  conditions Model V1 already names. Closed; no stage 2, no money test.
