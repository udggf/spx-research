# PREREG: the busy-hour RSI-down sell read on every 5-minute grid (honest size of the part 5 candidate, v1)

Written 8 Dec 2026 22:29 AEST, before any number. Owner: "Go all apprpved" (put side). Same check that showed part 4's :35 grid flatters its size
(`ft5_result_v1.json`: :35 +58c, typical grid +39c). The put candidate's figures all come from the :35 grid; this asks what a typical grid pays.
No rule is changed by this run and nothing is fitted: it only restates the size and says whether the sign depends on the grid.

## Data, trade
SPY shares, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (no 2021, nothing later). Sold at the close of t+1, bought back at t+61, cents per
US$680 share (68c = 0.1%), 9c cost. 54 times, 10:30 .. 14:55; :35 slots keep the frozen busy cut, the others get theirs by the frozen recipe.

## Signal
Busy AND the vote "RSI 1-hour turns low" down (the filed rule of `rdp_train2_v1.py`; the card's total plays no part).

## Readings
Grid: on the 11 other hourly grids, sold after cost: ROBUST = at least 9 positive AND their median at least half of the :35 figure;
GRID-SPECIFIC = 5 or fewer positive, or median at or below zero; MIXED otherwise. The grids overlap heavily: a description, not 11 tests.
Extra trades, hourly first (taken only with no :35 signal within 60 minutes either side and no earlier taken one within 60 minutes):
ADDS = above zero in each period, 60 or more trades, day-unit score 2.0 or more; LEANS = above zero in each, score 1.0 or more; TOO FEW under 40; NO otherwise.

## Files
`rd5_train2_v1.py` (one run; refuses if `rd5_result_v1.json` exists; result read-only).

---

## RESULT (run once, 8 Dec 2026 22:30 AEST; `rd5_result_v1.json`, read-only on train2)

**Grid: ROBUST.** All 11 other hourly grids are positive sold after cost, +45.1c to +59.9c, median **+54.7c (+0.080% of price)**, against +60.6c
(+0.089%) on the filed :35 grid (441 trades, score 3.58). Scores on the other grids 2.70 to 3.57. Unlike part 4 (:35 +58c, typical +39c) the
put candidate's size barely depends on the grid: the :35 figure flatters by about a tenth.
Years positive (of 7 with 8 or more trades): :35 has 6; the other grids 4 or 5. So "6 of 7 years" is the top of the range; 5 of 7 is typical.
**Extra trades from other times: NO.** 40 trades, sold -44.1c, negative in each period. As with part 4, a reading that shows between grid times
with no :35 signal within an hour does not pay.
:35 by period: 2017-18 +19.6c (58, the weakest), 2019-20 +98.6c (140), 2022-25 +48.4c (243). Baseline, every busy slot sold: -8.1c (26,574).

**Why (mechanism).** An RSI roll-over in a busy hour stays on for a long stretch, so every grid meets the same falls a few minutes apart and
pays about the same. Part 4's buy votes are shorter-lived, which is why its size moved more with the grid.

**Status.** The part 5 candidate's share-side size is quoted from now on as about +0.08% a trade after cost (typical grid), 5 of 7 years.
The rule is unchanged; nothing is added.
