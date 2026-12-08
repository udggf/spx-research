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

## RESULT (8 Dec 22:58 AEST, one run): NO
With a break in the prior 60 minutes: 128 signals, +67.1c (+0.099%), score 2.57. Without: 313, +57.9c (+0.085%), score 2.86. Gap +9.2c,
shuffle p 0.39. Periods disagree (2017-18 with +78 vs without -19c; 2019-20 +32 vs +125c; 2022-25 +84 vs +35c). Dose flat (+58 / +66 / +71c).
First signal of the day: +39.1c with, +43.8c without.
Mechanism: the step-2 "+134c near a filed signal" came from breaks AFTER the RSI-down decision, which are the down move itself, not a
warning of it. A break before the decision tells nothing more than the vote already does. No filter, no sizing rule; the put candidate stands as filed.
