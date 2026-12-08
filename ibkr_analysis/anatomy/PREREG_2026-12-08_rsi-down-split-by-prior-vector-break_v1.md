# PREREG: filed busy-hour RSI-down signals split by a vector-candle break in the 60 minutes before the decision (v1)

Written 8 Dec 2026 22:58 AEST, before any number of this split. Seen: the step-2 hindsight split (breaks either side of the signal: 98 trades
+134c). Label: SEEN-DATA LEAD, a reading beside the part 5 candidate. The candidate's rule, recorder and verdict conditions do not change.

## Rule, fixed
The 441 filed signals (five :35 slots, busy by the frozen cut, 1-hour RSI vote down), SPY shares, sold at the close of t+1, bought back at
t+61, cents per US$680, 9c cost. BREAK = a vector-candle break (pool-10 definition, 5-minute bars) on a bar closing in [t-60, t]. Nothing
after t is read. No busy condition on the break bar itself.

## Reading (stress checks inside the bar, as the big-tech split taught)
CONFIRMS: 60+ signals with a break; with-break above without-break in each of the three periods; label-shuffle p (within year, 2,000) under
0.05; with-break after cost above zero in at least 4 of the counted years (15+ signals). LEANS: three of the four. TOO FEW: under 40 with a
break. NO otherwise. Also reported: by year, by slot, break count dose (0 / 1 / 2+), first signal of the day only.
Expectation written first: TOO FEW or LEANS.

## Files
`rvb_train2_v1.py` (one run; refuses if `rvb_result_v1.json` exists; result read-only).
