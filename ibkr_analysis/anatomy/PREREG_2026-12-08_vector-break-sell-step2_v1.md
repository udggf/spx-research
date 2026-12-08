# PREREG: step 2 on the vector-candle break SELL (5-minute, busy hours), the one PASS of pool 10 (v1)

Written 8 Dec 2026 22:56 AEST, before any step-2 number. Seen so far: only the pool-10 table (387 trades, +51.5c, score 2.66).
Label: SEEN-DATA LEAD. Nothing here changes Model V1 or the part 5 candidate.

## Signal, fixed as run in pool 10
5-minute bar closing at m, 10:30-14:55, busy hour: red bar, volume 2x the mean of the prior 10 bars (or the largest spread x volume of the
prior 10), and a close below the last swing low on this bar or one of the three before. Sold at the next 1-minute close, bought back 60 minutes
later, no second trade while one is open. Cents per US$680 share, 9c cost.

## Checks (all reported; the word needs all four)
1. NEW: trades on days with no filed busy-hour RSI-down signal within 60 minutes either side (the part 5 candidate's five :35 slots).
   Holds if 60+ trades, after cost above zero, score 1.5+.
2. YEARS: after cost above zero in at least 5 of the 7 counted years (a year counts with 20+ trades).
3. CHANCE: 2,000 draws of the same number of busy 5-minute times per year, one-trade-at-a-time; p for the mean being this high under 0.01.
4. NEIGHBOURS: volume multiple 1.5 and 2.5, look-back 2 and 4 bars, hold 30 and 90 minutes: at least 5 of the 6 after cost above zero.
Word: HOLDS (all four) -> option step named with a dollar figure for put quotes; PARTLY (1 and 2 or 3); NOT INDEPENDENT (1 fails); NO otherwise.
Expectation written first: NOT INDEPENDENT or PARTLY.

## Files
`vbs_train2_v1.py` (one run; refuses if `vbs_result_v1.json` exists; result read-only).
