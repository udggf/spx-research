# PREREG: the day-trader-skill opening-range breakout, entered by a resting stop order at the range edge (v1)

Written 8 Dec 2026 23:57 AEST (VPS clock), before any number. Owner: "Go" (the test named after the Lens vote result). Label: IDEA / SCREEN
on seen years. Variant of `PREREG_2026-12-08_day-trader-skill-orb-on-its-own_v1.md` (0 PASS 0 LEAN; as designed -0.005% after cost).

## Why
Tonight, every rule that waited for a bar to CLOSE beyond a level lost the move it was after (opening range, Donchian, fractal on closes),
while the fractal break filled AT the level by a resting stop showed +0.03%. This changes only the entry: a buy stop resting at the
opening-range high (sell stop at the low for the short), not the first 5-minute close above it.

## Rule, fixed (everything else as the as-designed run)
- Opening range = high and low of the first 15 or 30 minutes (9:30-9:45 / 10:15).
- Entry: from the end of the range until 15:30, the first 1-minute bar whose high reaches the range high (long) fills at the range high,
  or at the bar's open if it opens above it. One trade a day per side; long and short tested apart (each as if alone).
- Stop: range midpoint or range low (long; mirror for short). Target 1R or 2R (R = entry - stop; risk under 0.05% of price: no trade).
  On the fill bar itself only the stop counts (if that bar's low reaches the stop, the trade is stopped there; a target touched in the
  fill bar is not counted). After that: stop first if one bar touches both; a gap fills at the open. Flat at 15:55.
- 8 settings x 2 sides = 16 cells. SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025, holdout guard on. 9c cost a trade per $680 share.

## Reading (brief step 2a)
PASS: 60+ trades, after cost above zero in each period, score (svs8 H.score) 2.5+. LEAN: each period above zero, score 1.5+.
Checks: driftless synthetic days must average zero; signals on the first two thirds of the days equal the full run's.
A PASS or LEAN goes to step 2 (years, chance p < 0.01, neighbours, RSI-down overlap).

## Expected, written first
The resting stop buys at the level instead of a few cents above it, worth about +5c a trade against the close entry; the 15-minute
range long with the range-low stop and 2R (+4.5c after cost on closes) could reach LEAN. Most cells stay under the cost. Shorts lose.
Expect 0 PASS, 0-2 LEAN.

## Files
`orbstop_train2_v1.py` (one run; refuses if `orbstop_result_v1.json` exists; result read-only).
