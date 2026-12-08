# PREREG: step 2 on the 15-minute same-day fractal break (Bill Williams default system), as a strategy (v1)

Written 8 Dec 2026 23:22 AEST, before any step-2 number. Owner: "Go do it if not pass test four as scores".
Seen: the filed table only (15-minute same-day, default, both sides +20.9c, score 2.28, periods +30 / -2 / +27c, units overlapping).
Label: SEEN-DATA LEAD.

## Signal, fixed
The system as filed in bwf_train2_v1.py, default version, 15-minute regular-session bars, same-day form (no new order after 15:30, flat at
the last bar), ONE unit at a time (no adds). SPY shares, three periods, cents per US$680, 9c cost.

## Checks (the word needs all four)
1. ONE UNIT: both sides together 60+ trades, after cost above zero in each period, day-unit score 2.5+; and each side alone above zero.
2. YEARS: both sides together above zero after cost in at least 5 of the counted years (50+ trades).
3. CHANCE: 2,000 draws; each trade replaced by a random 15-minute bar of the same year, same side, same bars held (cut at the day's end),
   entered at that bar's close; p for the mean being this high under 0.01.
4. NEIGHBOURS: the same system on 10-, 20- and 30-minute bars: after cost above zero on at least 2 of 3.
Word: HOLDS (all four) -> option step named with a dollar figure; PARTLY (three); NO otherwise. Reported beside: by side, by entry hour,
share of trades on days with a filed RSI-down signal. If the word is not HOLDS, the four readings go to the score test (own file).
Expectation written first: PARTLY or NO.

## Files
`fb2_train2_v1.py` (one run; refuses if `fb2_result_v1.json` exists; result read-only).
