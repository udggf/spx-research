# Pre-registration: owner's reversal rule on 15-minute bars WITH hourly confirmation (21 Nov 2026, before any result)

Owner 21 Nov 2026: "i used it for 15m but look at hourly for confirmation as well".

## Rule (E5)
- 15-minute bars of SPY (09:30-based, regular hours, indicators carried across days). Signal when it becomes true:
  PUT if close > upper Bollinger Band (20, 2) and RSI(6) > 80; CALL if close < lower band and RSI(6) < 25.
- Hourly confirmation, read from the last COMPLETED 1-hour bar (09:30-based) at the 15-minute signal:
  - **H-RSI (primary):** hourly RSI(6) > 80 for a put, < 25 for a call.
  - H-BB (reported): hourly close above the upper band for a put, below the lower band for a call.
  - none (= the earlier E4, for comparison).
- Signals between 10:00 and 15:00 New York. One position at a time, at most 2 trades a day, none after a loss that day.
- NEW0 is not included (formula unknown).

## Set A: 2022-01-03 .. 2025-10-31 (881 days; not used by any earlier test of this rule)
Outcome = the dataset's real 0 DTE SPY option result for buying the call / put one minute after the signal and holding
20 minutes (+25% target / -20% stop) or 60 minutes (+50% / -25%), at last-trade prices with $1.16 a contract round-trip
commission, per contract. Stress: extra $2 a contract a round trip for the bid / ask spread.
**PASS (primary: H-RSI + 20-minute hold):** mean per trade > 0 with day-level bootstrap P(mean > 0) >= 0.95, positive in at
least 3 of the 4 years (2022, 2023, 2024, 2025 to Oct), and mean > 0 after the spread stress.

## Set B: 2025-11-03 .. 2026-07-09 (real bid / ask; the 15-minute rule without confirmation was already seen here)
Same rule, exits 15 / 30 / 60 min; reported as a second look, not a clean test.

## RESULT (21 Nov 2026; hourly_confirm_report.txt)
**PRIMARY FAIL.** Set A (2022-25), 15-minute signal + hourly RSI confirmation + 20-minute hold: 90 trades, +$0.18 a contract
a trade (46% wins), P(mean > 0) 0.49, years +126 / -25 / +126 / -210, and -$1.82 a trade after the $2 spread stress.
Description: the hourly confirmation turned the losing 15-minute rule (-$2.48 a trade, 402 trades) into break-even by
cutting trades by ~80%; the band version (H-BB) was worse. Set B (real bid / ask, 2025-26): 14 confirmed trades, +$3 a trade
at a 15-minute hold but -$29 / -$57 at 30 / 60 minutes - too few to read. About 2 signals a month.
