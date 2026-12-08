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

## RESULT (8 Dec 23:23 AEST, one run): PARTLY (years, chance, neighbours hold; the one-unit bar does not)
1. ONE UNIT: 2,181 trades (about 277 a year), +18.4c after cost (+0.027%), 48% right, score 1.97 (bar 2.5); periods +26.7 / +7.4 / +19.6c.
   Long +25.2c (score 2.23); short +10.0c (score 0.63; 2022-25 -5.9c).
2. YEARS: 6 of 9 counted years above zero, but only two carry it: 2018 +93.6c and 2022 +67.2c; the rest lie between -17c and +7c.
3. CHANCE: p 0.000 against random bars of the same year, side and holding time (draws mean -8.5c, 95th +4.0c).
4. NEIGHBOURS: 10 / 20 / 30-minute bars +10.1 / +14.5 / +14.0c, all positive, scores 1.2-1.4.
Beside: entries 12:00-13:00 +60.3c (338 trades, all periods positive); after 14:00 nothing. On days with a filed RSI-down signal +126.3c
(230 trades); on all other days +5.7c (1,951 trades, score 0.63); shorts on other days -39.7c. (The day split is hindsight: the RSI-down
signal may come after the trade.)
Mechanism: going with a 15-minute fractal break is real against random timing, but it pays only in the trending, volatile stretches (2018,
2022) and on the same days the RSI-down signal marks; elsewhere it earns about the cost. As a stand-alone strategy +0.027% a trade is too thin.
Not HOLDS, so by the owner's word the four readings go to the score test.

## SUPERSEDED on the short side (8 Dec 23:24 AEST): see ERRATUM_2026-12-08_williams-engine-dimension-count_v2.md. Long-side numbers stand.
