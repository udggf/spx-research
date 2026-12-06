# PREREG 6 Dec 2026: rare-setup scoreboard (combinations of daily conditions that strongly preceded a move, beyond luck)

Owner, 6 Dec 2026: "if we don't want to predict fixed time frames and we're passively waiting 90% of the time for the chance, what is it that we can trust? Can we use a
scoreboard that captures those specific combinations: 70% of the time it goes up. I'm sure it exists." Then: "Yes" (go for this fitted search, per the 2 Dec rule).
Written and committed before any number of this search is computed.

## Decision and outcome (no fixed clock)
- One decision a day, at the close of day t (waiting is the default: most days no combination fires).
- Outcome: X = 0.5 x ATR20 (20-day average true range, dividend-adjusted prices) from the close of t. UP hit = the price reaches close + X before close - X within the
  next 2 sessions; DOWN hit = the mirror. Order inside a day: an open beyond a barrier decides it; a day whose high and low both cross with the open between them is
  ambiguous and counts as a miss for both directions (conservative, counted). Not reached in 2 sessions = miss.
- Hit rate = hits / cases. The base rate (all eligible days) is reported beside every rate.

## Conditions (30, each true / false at the close of t, from data up to t only)
- Trend: T1 close > SMA200; T2 close < SMA200; T3 close > SMA50; T4 close < SMA50; T5 SMA50 > SMA200.
- Stretch: S1 RSI(2) < 10; S2 RSI(2) > 90; S3 lowest close of the last 5; S4 highest close of the last 5; S5 three lower closes in a row; S6 three higher closes in a
  row; S7 close below the lower Bollinger band (20, 2); S8 close above the upper band.
- Today's candle: C1 lower wick >= 2 x body and close in the upper half of the range; C2 the mirror (upper wick, lower half); C3 return <= -1.5 x the 20-day sd of
  daily returns (sd from the 20 returns before t); C4 return >= +1.5 sd; C5 close in the bottom 20% of the range; C6 top 20%; C7 open <= previous close - 0.5 sd;
  C8 open >= previous close + 0.5 sd; C9 inside day; C10 narrowest range of the last 7 days.
- Fear: V1 VIX close >= 25; V2 VIX <= 13; V3 VIX up >= 15% on the day; V4 VIX down >= 10%; V5 VIX >= 1.1 x its 10-day mean. (VIX for every market.)
- Calendar: D1 Friday; D2 last session of the month.
- Combinations: every single condition, pair and triple, except those holding a contradictory pair (T1/T2, T3/T4, S1/S2, S3/S4, S5/S6, S7/S8, C3/C4, C5/C6, C7/C8,
  V1/V2, V3/V4). Each is tested for UP and for DOWN.

## Data
- Discovery: SPY 29 Jan 1993 - 31 Dec 2015 only (train2 `~/mm/in/long_hist` 1993-2014 and `~/fwdD/data` 2015, dividend-adjusted with their dividend files).
- Confirmation: 1 Jan 2016 - 19 Nov 2025 on SPY and seven other funds (QQQ, DIA, IWM, XLE, XLF, XLK, SMH; moomoo daily, forward-adjusted, 2010 on for the warm-up).
- VIX: `~/mm/oos/VIX_History_ext.csv`. Reserved, never used: 23 Dec 2020 - 7 Jan 2022 and from 20 Nov 2025 (`holdout_2021.keep` on every row at load). Features are
  computed inside contiguous segments, so nothing after the gap uses a 2021 bar; a day is eligible only when all 30 inputs and its outcome exist.
- The condition menu was written by someone who knows the dip-buy results of 2016-2025 (dips in an uptrend with high fear). The search itself is mechanical.

## Bars (fixed now)
- Discovery (SPY 1993-2015): at least 40 cases, hit rate >= 70%, and >= 60% with at least 10 cases in each half (1993-2004, 2005-2015).
- Confirmation (2016-2025, eight funds): pooled by date (each date's value = the mean hit over the funds where it fired that day), rate >= 60%, date-bootstrap 95%
  lower bound (2,000 draws) >= the matching pooled base rate + 5 points; SPY alone at least 15 cases and >= 55%; at least 5 of the 8 funds with >= 5 cases each
  above their own base rate.
- Survivor = passes both. Luck check: the whole search (discovery and confirmation) is repeated 20 times with each fund's outcomes shifted in time inside each segment
  by a random offset of at least 250 sessions (features untouched, base rates and clustering kept). FOUND only if the real number of survivors is above the largest
  number in the 20 shifted runs.

## Reading
- FOUND: each survivor goes to its own prereg for pricing as 0DTE / 1DTE options on real quotes, then a forward paper record. Close relatives of F1 (dip days) are
  passed to the F1 session.
- NOT FOUND: no combination from this menu beats luck at the 70% level on the daily scale; that is reported plainly with the counts.

## Expected, written first
- Discovery: hundreds of 70% combinations on SPY (most luck). Survivors 0-6, mostly dip / fear forms for UP; shifted runs 0-3. FOUND about 4 times in 10.

## Review
- In-session reviewer agent reads this file and `rss_train2_v1.py` before the run; fixes go in as amendments before any number is read.

## Amendment 1 (6 Dec 2026, owner's changes and the in-session review, before any rate of this search was computed; only a data / feature dry run was made)
- Owner "no need pre 2010": discovery = SPY 4 Jan 2010 - 29 Dec 2017 (halves 2010-2013 / 2014-2017, same bars: >= 40 cases, >= 70%, >= 60% with >= 10 cases in
  each half). Confirmation = 2018 - 19 Nov 2025 (reserved gap and margins removed as before) on the same eight funds and bars. All prices from moomoo daily qfq (the
  Yahoo 1993-2015 files and the dividend adjustment are no longer used). Check made before the run: moomoo SPY raw daily bars equal Yahoo regular-session bars on
  2015-2019 (median ratio 1.00000; closes off by > 0.1% on 0.3% of days), and qfq / raw changes only on about 1.5% of days (ex-dividend days), i.e. multiplicative.
- Owner "RSI 30 daily": two conditions added, R1 Wilder RSI(14) < 30 and R2 RSI(14) > 70 (contradictory pair). 32 conditions.
- Review (must-fix): the luck check now draws ONE time offset per segment per shifted run, shared by all eight funds on a common date grid, so funds still move
  together on a date (separate offsets made luck pass the cross-fund bars too rarely and tilted the verdict toward FOUND).
- Review (should-fix / notes): empty-result guard on the output files; offsets asserted >= 250 sessions. VIX's daily close is at 16:15 New York, 15 minutes after
  the funds' 16:00 close, so V1-V5 hold up to 15 minutes of later information; a decision is taken as made at 16:15 (index and ETF options trade until 16:15), and
  any option-pricing prereg that follows must use the 16:15 prints. D2 (last session of the month) reads the trading calendar, known in advance.

## Amendment 2 (6 Dec 2026, re-review and data checks, before any rate was computed; dry runs print data spans only)
- Data holes found by the dry run: moomoo daily lacks 18-27 Jul 2011 for SPY (also DIA, XLE, XLF, before the confirmation start); SMH trades only sparsely before
  July 2013. SPY's 8 missing sessions are filled from the Yahoo raw daily file scaled by the qfq / raw ratio of 15 Jul 2011 (no ex-dividend date in between; the
  ratio on 28 Jul agrees within 0.1%, asserted). Discovery is now one segment: first eligible day 26 Oct 2010, last 27 Dec 2017, 1,769 days (halves: 26 Oct 2010 -
  31 Dec 2013 and 2014-2017).
- Confirmation funds all start on 1 Jul 2013 (one common start, so the shared-offset luck check has the same date grid for every fund); first eligible day about
  15 Apr 2014; the 2018-2025 window (1,517 days per fund) is unchanged. Segment spans are printed and asserted equal across funds, and the luck-check code is run
  once on the data, before any rate is computed.

## RESULT (6 Dec 2026, after Amendment 2; train2 `rss/rss_result_v1.json`, log `rss/rss_v1.log`): NOT FOUND
- 5,116 combinations x up / down. Discovery (SPY 26 Oct 2010 - 27 Dec 2017, 1,769 days; base rates UP 46.6%, DOWN 42.4%; 63 ambiguous days): **0** combinations
  passed (>= 40 cases, >= 70%, >= 60% in each half). Survivors 0. Shifted runs: discovery 0 in 18 of 20 and 1 in 2; survivors 0 in all 20. FOUND = no.
- Information only, computed after the result (`rss_info_v1.py`): 725 combinations had >= 40 cases; 74 UP and 11 DOWN reached 60%, 6 UP and 1 DOWN reached 65%, none
  70%. The six best UP combinations (65-67% on 2010-17) made 47-62% across the eight funds in 2018-2025 against a base of 50%; the best DOWN (67%) made 39% against 41%.
  One of them held: S5 + C7 (three lower closes, then a gap-down open): 65% on 40 SPY cases 2010-17, 62% on 351 fund-days 2018-2025 (SPY 77% on 39). It was picked out
  after the result from 12 printed lines, and 2018-2025 is the data that made it look good, so it is a lead for new days only, not a finding. It is a dip-buy relative
  (F1 family) and is passed to the F1 session's notes.
- Reading: with this menu, no combination of daily conditions called the next two days' 0.5-ATR move at 70%, and the ones near 65% mostly fell to a coin flip later.
- Information only, after the result (owner: "any repeatable ones above 50%", `rss_repeat_v1.py`): of 171 UP combinations at least 10 points above base on SPY
  2010-17 (>= 40 cases), 19 were also >= 5 points above base on the eight funds 2018-25 (>= 100 fund-days); five shifted runs gave 0-6 for UP. Early vs later edge
  correlation 0.32 (shifted -0.05 to 0.36). All 19 are one family: an uptrend (above SMA200 / SMA50 above SMA200) or below SMA50, plus a short-term dip (RSI2 < 10,
  below the lower band, gap-down open, VIX jump); later rates 55-62% against 50%. DOWN: 1 of 33 repeated; one shifted DOWN run gave 55 of 110, so the luck check is
  noisy and the UP count is suggestive, not proof. 2022-23 alone (`rss_show_v1.py`): the 67% combination T3+S3+C3 2 of 5 on SPY, 38% on the funds (dead); S5+C7 7 of 9
  on SPY, 62% on the funds.
- Information only (owner: "any other pattern above 55% consistency", `rss_consistency_v1.py`): per year 2018-2025 on the eight funds, setup 1 (S5+C7) was >= 55% in
  6 of 7 years, the most consistent of the 19 repeating UP combinations; the others 3-5 of 6-7. On SPY days that Trading Model V1 (F1 + setup 1) does NOT already
  trade, the other 18 combinations went up first 42-58% (mostly about 50%): the consistent part of the dip family is already in Model V1. Nothing new to add.
