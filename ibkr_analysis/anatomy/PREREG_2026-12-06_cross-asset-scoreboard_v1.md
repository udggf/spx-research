# PREREG 6 Dec 2026: daily scoreboard with cross-asset stress conditions (credit, bonds, gold): new information

Owner, 6 Dec 2026 overnight: "keep working on improving, all approved"; "if those fail keep trying, if they hold freeze them". Written and committed before any rate.
Same machinery, bars and luck check as the VIX-curve scoreboard (`PREREG_2026-12-06_vix-curve-scoreboard_v1.md` + Amendment 1, `rssb_train2_v1.py` pattern).

## New conditions (6; moomoo daily qfq closes of HYG, TLT, GLD, that day; sd = sd of the 20 daily returns before the day)
- X1 HYG return <= -1.0 sd (credit selling); X2 HYG return >= +1.0 sd (credit relief); X3 TLT return >= +1.0 sd (flight to safety); X4 TLT return <= -1.0 sd;
  X5 HYG close is its lowest of the last 20 sessions; X6 GLD return >= +1.0 sd.
- Contradictory: X1/X2, X3/X4. Days without all inputs are left out (HYG daily starts Jan 2012). A day's return needs the previous row to be the previous session.

## Search
- Combinations of the daily scoreboard's 32 conditions plus these 6 that hold at least one X and no contradictory pair; UP and DOWN.
- Discovery SPY 2012 - 2017 (halves 2012-2014 / 2015-2017; the rule's D_MID moves to 31 Dec 2014); confirmation 2018 - 19 Nov 2025 on the eight funds; the daily
  scoreboard's bars; 20 shifted runs; FOUND only above the largest. A survivor is frozen (rule file + forward paper) and checked for overlap with Model V1.

## Expected, written first
- Credit selling with an equity dip may mark forced selling (bounce); most such days are already F1 days. FOUND about one time in five.

## Amendment 1 (in-session review, before any rate)
- No must-fix. A fund row on a date missing from the session calendar no longer passes the previous-session test. The overlap of any survivor with Model V1 days is
  computed after the result by a separate script (as for the daily scoreboard).

## RESULT (6 Dec 2026, after Amendment 1; train2 `rss/rssx_result_v1.json`): NOT FOUND
- 3,543 combinations with at least one credit / bond / gold condition. Discovery (SPY Feb 2012 - Dec 2017, 1,368 days): 0 passes. Shifted runs: 0 in 19 of 20, 6 in one
  (discovery passes; 0 survivors). Nothing reached 70%: HYG / TLT / GLD stress on the day adds no strong setup on this menu.
