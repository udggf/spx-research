# PREREG: opening-range breakout by resting stop, exited by the fractal system's trailing stop (v1)

Written 9 Dec 2026 00:01 AEST (VPS clock), before any number. Owner: "Go". Label: IDEA / SCREEN on seen years.
Follows `PREREG_2026-12-08_orb-resting-stop-entry_v1.md` (0 PASS 0 LEAN): the entry at the level did not help, so this tests the other half
of the fractal break's +0.03% (same-day, 15m): its exit, a trailing stop with no fixed target.

## Rule, fixed
- Entry exactly as the resting-stop run: opening range 15 or 30 minutes; buy stop at the range high (sell stop at the low for the short),
  filled on the first 1-minute bar that reaches it from the end of the range to 15:30, at the level or at the bar's open if beyond; one
  trade a day per side, long and short apart.
- Initial stop: range midpoint or range low (long; mirror for short). On the fill bar only the stop counts.
- Trailing, from the first 15-minute bar that closes after the fill, at each 15-minute close (bars on the continuous session series, as the
  fractal run `bwf_train2_v2.py`): base = `stop_from` of that run (the further of the two latest opposite fractals if on the protective side
  of the close, else the nearest one that is, else 2 x ATR 14 from the close); the stop only tightens (long: max of the old stop and base).
  Fractal definition and de-duplication as `bwf_train2_v2.frac` and its run loop; known two bars late.
- No target. The stop is checked on 1-minute bars (level, or the open if beyond). Flat at 15:55. The "five bullets" exit is not used.
- 2 range lengths x 2 initial stops x 2 sides = 8 cells. SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025, holdout guard on; 9c cost a trade.

## Reading (brief step 2a)
PASS: 60+ trades, after cost above zero in each period, svs8 score 2.5+. LEAN: each period above zero, score 1.5+.
Checks: driftless synthetic days average zero; the first-two-thirds cut gives identical trades.

## Expected, written first
Letting winners run on a trend day should lift the long side a little (the fractal break same-day long was +0.040%); the opening range has
shown no follow-through tonight, so expect about +0.01% after cost at best, 0 PASS, 0-1 LEAN. Shorts lose.

## Files
`orbtrail_train2_v1.py` (one run; refuses if `orbtrail_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026, one run): 0 PASS, 0 LEAN, 8 NO - the trailing exit does not rescue the opening range
- Checks: look-ahead cut identical. Driftless check +19.4c (se 10.2): inside the registered 3-se bound, but 1.9 se high; if it is a real
  engine bias it flatters the results below, so they are, if anything, better than reality.
- Best: 15-minute range, range-low initial stop, trailing, long: 1,595 trades, +15.8c before / +6.8c after cost (+0.010%), 38% right,
  periods +10.3 / +12.5 / +2.1c, score 0.75 (bar 1.5). Against the fixed 2R target (+4.3c): +2.5c better, nowhere near the bar.
- Midpoint stop long about zero after cost; shorts -15c to +2c.
- Reading: on SPY the opening-range break has no follow-through worth the cost whichever way it is entered or exited (close entry,
  resting stop, fixed target, trailing stop). The fractal break's small edge is not reproduced by the opening range. Closed.
