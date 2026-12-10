# PREREG: Nebula v3 traded as its own system: its entries with its exits, all day (v1)

Written 8 Dec 2026 23:03 AEST, before any number. Owner: "No dont map those just to busy hour these are ideas assessed individually".
Pool 10 read each detector with my 60-minute clock inside 10:30-14:55 (all hours and busy hours; 111 of 112 NO). This file reads the
indicator the way its guide says to trade it. No busy-hour condition anywhere. Label: IDEA / SCREEN on seen years.

## Systems (each long and short apart, 1-minute and 5-minute bars = 16 tries)
S1 wave: enter on a Tidal Wave flip, exit on the opposite flip.
S2 strong: enter on a Strong signal (flip within 3 bars after an Ultimate signal), exit on the opposite flip.
S3 strong + take-profit: as S2, but exit at the first "take all profit" mark (points total 7+) if it comes before the opposite flip.
S4 add: enter on a Vodka Shot add signal, exit on the opposite flip.
Entries 09:35-15:30 at the close of the next 1-minute bar; exit at the close of the 1-minute bar after the exit bar, or 15:55; one position
per system and side at a time. SPY shares, three periods, cents per US$680 (68c = 0.1%), 9c cost. Detector code as filed in pool 10.

## Reading
PASS: 60+ trades, after cost above zero in each period, day-unit score 2.5+. LEAN: each period above zero, score 1.5+. NO otherwise.
Also reported: before-cost mean, median minutes held, long and short together. Expectation written first: before cost near zero, after cost negative.

## Files
`nes_train2_v1.py` (one run; refuses if `nes_result_v1.json` exists; result read-only).

## RESULT (8 Dec 23:04 AEST, one run): 0 PASS, 0 LEAN, 16 NO
Before cost every system is within a few cents of zero: S1 wave both sides 1-minute -1.3c (102,283 trades, held 6 minutes), 5-minute -2.2c
(20,860, held 25 minutes); S2 strong 5-minute -4.0c; S3 with the take-profit mark -5.6c (the mark exits no better than the flip);
S4 add long 5-minute +4.0c before cost, the only positive one, -5.0c after. After the 9c cost all are -5c to -16c, every period.
Right 35-41% of the time. Mechanism: the wave flip is a candle-sequence trend follower; on SPY minutes it has no drift before cost in either
direction, so the result is the cost times the trade count (about 13,000 flips a year on 1-minute bars). Its own exits do not rescue it.
