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

## RESULT (9 Dec 2026, one run): 0 PASS, 0 LEAN, 16 NO - the resting-stop entry does not help
- Checks: driftless -4.0c (se 3.7): unbiased; look-ahead cut identical.
- Best cell again 15-minute range, range-low stop, 2R, long: 1,666 trades, +13.3c before / +4.3c after cost (+0.006%), score 0.52; 2017-18
  -4.7c. On closes it was +4.5c after: no gain.
- The default (midpoint stop, 2R, long) is WORSE than on closes: -9.8c after vs -3.2c. The resting stop fills on every touch of the edge,
  including the touches that fail at once (1,623 trades vs 1,517); with the stop at the midpoint those are stopped out (32% right).
- Shorts lose in every setting (-3c to -23c after cost).
- So tonight's "fill at the level" explanation is wrong for the opening range: the entry is not where the fractal break's +0.03% came
  from. What is left is its exit (a trailing stop that lets winners run past a fixed target). Next test: this opening range, entered by the
  resting stop, with the fractal system's trailing exit in place of the R target, rules first.
