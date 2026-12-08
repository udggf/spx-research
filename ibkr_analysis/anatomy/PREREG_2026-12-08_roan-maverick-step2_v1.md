# PREREG: step 2 on the three roan-maverick cells that passed or leaned (v1)

Written 8 Dec 2026 23:59 AEST, after the step-1 result (`PREREG_2026-12-08_roan-maverick-two-repos-on-their-own_v1.md`) and before any
step-2 number, under `BRIEF_github-repo-assessment_v1.md`. Same data, engines, costs and periods as step 1 (`rm_train2_v1.py`).

## Cells
- P1 AI Agent Lens LONG, 60-minute, as designed (PASS, score 2.57).
- L1 Donchian 55/20 + ADX, 15-minute, as designed (LEAN, 1.77).
- L2 AI Agent Lens SHORT, 60-minute, same-day (LEAN, 2.05).

## Tests (each cell alone; one position at a time, as step 1)
1. By calendar year: trades and after-cost mean; counted years = 10+ trades.
2. Chance: for every real trade, a random entry bar in the same calendar year on the same bar series, same side, held the same number
   of bars (same-day form: the random entry closes by 15:30 and the hold stays inside that day). Mean of the random set, 2,000 draws
   (seed 13); p = share of draws whose mean is at or above the real mean (both before cost).
3. Neighbour settings, one change at a time (6 each). Lens: score threshold 65 / 75, stop 1.25 / 1.75 ATR, target 2.5 / 3.5 R.
   Donchian: entry look-back 45 / 65, exit look-back 15 / 25, ADX bar 15 / 25.
4. Overlap: after-cost mean on entry days when the card's "RSI 1-hour turns low" fired at any decision vs the other days.

## Bar: a cell SURVIVES if p < 0.01, at least 5 of 6 neighbours are above zero after cost, and at least all but two counted years are
above zero. A surviving cell is reported with its overlap; trading it would be a new owner decision (it is not same-day for P1 / L1:
those are next-day-or-longer holds, which our 0DTE / 1DTE options frame can only partly carry).

## Expected, written first
P1 carries SPY's rise (33% right, 3R target, held ~2.5 days): the random same-hold longs will be close behind, p about 0.05, so it
does not survive. L1 the same. L2 short, same-day: positive in every period, but 173 trades; p about 0.02. Expect none survives.

## Files
`rm2_train2_v1.py` (one run; refuses if `rm2_result_v1.json` exists; result read-only).
