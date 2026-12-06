# PREREG 6 Dec 2026: daily scoreboard with VIX-curve (fear term structure) conditions: new information, not new chart shapes

Owner, 6 Dec 2026: approved the VIX-curve test ("Go approved"; overnight "keep working on improving, all approved"). Written and committed before any rate.
Same machinery, bars, data and luck check as the daily scoreboard (`PREREG_2026-12-06_rare-setup-scoreboard_v1.md` + Amendments 1-2, `rss_train2_v1.py`).

## Why
- Chart-only combinations are exhausted (daily, hourly, 4-hour). The edges that hold are fear dips (Model V1). The VIX curve says how scared the market is in the
  short run against the longer run: a curve inverted at the front (near-term fear above longer-term) marks forced, panicky selling.

## New conditions (6; Cboe daily closes, `~/mm/in/vix_family_yahoo`, the day's close, known at 16:15 as the existing V conditions)
- B1 VIX / VIX3M >= 1.00 (backwardation); B2 VIX / VIX3M <= 0.85 (steep contango, calm); B3 VIX9D / VIX >= 1.05 (front-end spike);
  B4 VIX / VIX3M up by >= 0.05 on the day; B5 VVIX >= 110; B6 VIX3M / VIX6M >= 1.00 (whole curve inverted).
- B1 / B2 contradictory. Days without all six inputs are left out (VIX9D starts 2011).

## Search (only combinations holding at least one B condition)
- Every B single, every pair and triple of the 38 conditions (the daily scoreboard's 32 + 6) that holds at least one B and no contradictory pair. UP and DOWN.
- Discovery: SPY 2011 - 2017 (as available); confirmation 2018 - 19 Nov 2025 on the eight funds; outcome +-0.5 ATR20 within 2 sessions; the daily scoreboard's bars
  (>= 40 cases, >= 70%, halves >= 60% with >= 10; halves now 2011-2013 / 2014-2017); 20 shifted runs, FOUND only above the largest.
- Information only: the repeat check (>= 10 points above base early, >= 5 later) real against shifted; overlap with Model V1 days.

## Expected, written first
- Some B1 / B3 combinations with dips will look strong; most overlap F1 (fear dips). FOUND about one time in four; a new non-V1 day count is unlikely to be large.

## Review
- In-session reviewer agent reads this file and `rssb_train2_v1.py` before the run.

## Amendment 1 (in-session review, before any rate)
- Discovery keeps the 2010 warm-up so it starts in January 2011 (the override that started it in October 2011 is removed; the August 2011 backwardation is in);
  asserted. B4's "previous session" uses the VIX session calendar. The two confirmation segments are asserted aligned across funds.
- The information lines (repeat check, overlap with Model V1) are computed after the result by a separate script, as for the daily scoreboard.
