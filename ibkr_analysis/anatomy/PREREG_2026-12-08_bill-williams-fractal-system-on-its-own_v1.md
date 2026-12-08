# PREREG: the public Bill Williams "Fractal Theory" strategy, traded as written (v1)

Written 8 Dec 2026 23:06 AEST, before any number. Owner sent github.com/mabdullahns007/BILL-WILLIAMS-FRACTAL-THEORY-INDICATOR (third link);
standing word: outside ideas are assessed individually, on their own entries and exits. Source read: bw-fractal-theory-strategy.pine and
its README (MIT licence). Rules re-coded. Label: IDEA / SCREEN on seen years.

## System, default settings of the source
Fractal: centre bar's high not exceeded by the two bars either side, strictly above at least one bar on each side (ties allowed); mirror for
lows; known two bars late. Entry: resting buy stop one cent above the latest unbroken up fractal (sell stop below the latest unbroken down
fractal), placed only while the level is beyond the close. Balance line: 13-bar smoothed average of (high+low)/2, read 8 bars back; longs
only with the close above it, shorts only below. Momentum: SMA5 - SMA34 of (high+low)/2; accelerator: momentum - its SMA5.
Adds: one unit per new fractal break in the same direction, up to 6. Stop: the further of the two latest opposite fractals if on the
protective side of the close, else the nearest valid one, else 2 x ATR(14); it only tightens. Exit: stop, or "five magic bullets" (all five
dimensions against the position) at the next bar's open. No reverse while a position is open. No target.
Second version, "all five agree": momentum, momentum direction and accelerator must also agree before an order rests (the source's opt-in filters).

## Trade, fixed
SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (holdout guard on), regular-session bars: 5, 15, 60 minutes and daily. Stop orders fill at
the level, or at the open when the bar opens beyond it; nothing rests on the bar an exit happens. Each unit is one trade from its fill to the
exit. Form A as designed (positions held across days). Form B same-day (no new order after 15:30, flat at the last bar's close; not for daily).
Cents per US$680 share (68c = 0.1%), 9c cost a unit.

## Reading: 2 versions x long / short x (4 bar sizes form A + 3 form B) = 28 tries
PASS: 60+ unit trades, after cost above zero in each period, day-unit score 2.5+. LEAN: each period above zero, score 1.5+. TOO FEW under 60.
Also reported: before cost, right %, bars held, long + short together, and for form A the plain move of SPY over the same held bars
(a long system must beat simply being long for the same time). Expectation written first: intraday near zero before cost; daily long positive but no better than holding.

## Files
`bwf_train2_v1.py` (one run; refuses if `bwf_result_v1.json` exists; result read-only).
