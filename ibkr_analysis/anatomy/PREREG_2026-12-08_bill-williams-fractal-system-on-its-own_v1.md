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

## RESULT (8 Dec 23:09 AEST, one run): 2 PASS and 2 LEAN by the letter, all four on the LONG side; read as below
Simulator check before the run (no market data): on 40 driftless paths built from fine steps the system averages -0.005% a trade (se 0.006):
no built-in bias. (My first made-up bars, with wicks drawn too small, gave +0.05%: a fault of those bars, not of the code.)
PASS default long daily, held across days: 114 unit trades, +1,367c after cost (+2.0%), 54% right, 25 days held, score 4.24, periods
+374 / +1,840 / +1,791c. SPY itself over the same held days: +1,190c. Short side daily: 53 trades, -908c.
PASS default long 15-minute, held across days: 2,768 trades, +54.5c (+0.080%), score 2.73, periods +57 / +77 / +40c, 21 bars held.
SPY itself over the same bars: +63.9c against the system's +63.5c before cost. Short side: -75.5c.
LEAN all-five-agree long 15-minute: across days +61.0c (score 2.47); same-day +31.9c (score 2.28, periods +20 / +2 / +54c).
Same-day, default, 15-minute: long +27.1c (+0.040%, 2,560 trades, score 2.48, 2019-20 -3.5c: NO by one period); short +13.2c (score 0.84);
both sides +20.9c (+0.031%, 4,612 trades, score 2.28, periods +30 / -2 / +27c). 5-minute same-day both sides +4.1c; 60-minute -5.0c.
Reading, by the filed line "a long system must beat simply being long for the same time": the 15-minute pass does not (63.5 vs 63.9c), and
its short side loses 75c: held across days it is SPY's own rise, mostly overnight, with a trend label on it. The daily pass beats holding the
same days by about 190c a unit, but it holds 25 days, its units overlap (up to 6 on one move), and it is not a same-day or next-day trade.
What is new: on 15-minute bars closed the same day, going with a fractal break is positive after cost on BOTH sides (+0.031%), where
every fade tested today lost. It is under the bar and flat in 2019-20, and its units overlap.

## SUPERSEDED on the short side (8 Dec 23:24 AEST): see ERRATUM_2026-12-08_williams-engine-dimension-count_v2.md. Long-side numbers stand.
