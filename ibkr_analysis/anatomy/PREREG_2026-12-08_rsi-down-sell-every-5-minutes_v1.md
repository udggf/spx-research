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
