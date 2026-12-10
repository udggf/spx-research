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

## RESULT (8 Dec 22:58 AEST): NOT INDEPENDENT (check 1 fails; years, chance, neighbours hold)
Run note: the first start stopped on its own identity check before any step-2 number (my trade lock ran on busy trades only: 425 trades,
+45.4c, score 2.54, seen). Lock matched to pool 10 (387, +51.5c), then the one run.
1. NEW (no filed RSI-down signal within 60 minutes): 289 trades, +23.5c (+0.035%), 51% right, score 1.01: under the 1.5 bar; 2022-25 +6.8c.
   Near a filed signal: 98 trades, +134.3c (+0.198%), 66% right, score 3.88, periods +141 / +109 / +152c.
2. YEARS: 5 of 6 counted years positive (2018 +68, 2019 +13, 2020 +78, 2022 +65, 2023 -33, 2025 +2.5c). 2023-25 together are thin.
3. CHANCE: p 0.0005 against the same number of busy 5-minute times per year (draws mean -6.7c, 95th +22.6c).
4. NEIGHBOURS: 6 of 6 positive (volume multiple 1.5 / 2.5: +34.6 / +48.2c; look-back 2 / 4: +57.3 / +54.8c; hold 30 / 90: +18.4 / +53.0c).
Mechanism: the break sell is real as a description but three quarters of its money sits where the RSI-down vote already fired; on its own
hours it pays a third of a cost-multiple and almost nothing since 2022. It is the same down move seen on a second gauge, not a second signal.
Lead for the next file: the 98 overlapping trades pay 2.5 times the put candidate's typical +0.08%. That split used breaks on EITHER side of
the signal (hindsight). Next: filed RSI-down signals split by a break in the 60 minutes BEFORE the decision only.
