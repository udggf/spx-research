# ERRATUM and v2 rule sheet: the Williams engine's dimension count (bwf, fb2, wv11)

Written 8 Dec 2026 23:24 AEST, after the three v1 results were seen and before any v2 number.

## The fault (mine)
In bwf_train2_v1.py and wv11_train2_v1.py the five dimensions were added as true / false values; in numpy true + true is "true", not 2,
so the count never exceeded 1. Effects: (1) LONG trades were right (their exit needs a count of 0). (2) SHORT trades never took the
"five magic bullets" exit; they left only by stop or at the day's end. (3) The vote "D five up" never fired (n = 0 in wv11 v1).
Found from that n = 0. The driftless-path check could not see it (a missing exit adds no bias).
Second fault, in the wv11 v1 rule sheet: the control asked the card's NEW0 vote to be VALID in busy hours, where it has only 74 votes
(score 2.24); that vote was validated on all hours (score 3.30 through this code). So v1 came out VOID by its own letter. v1 files stay as
filed, marked superseded; their numbers are seen.

## v2, fixed before running
Same rules, files and readings as the three v1 rule sheets, with: the count done on integers; wv11's control = "RSI 1-hour turns low" VALID
in busy hours (v1: 441 votes, score 4.18, the filed figure) AND "NEW0 1-hour turns high" score 2.5+ on all hours. Nothing else changes.
Label of every v2 number: SEEN-DATA RERUN AFTER A CODE FIX.
Expectation written first: long side identical; short side a little different; votes still not valid.

## Files
bwf_train2_v2.py -> bwf_result_v2.json; fb2_train2_v2.py -> fb2_result_v2.json; wv11_train2_v2.py -> wv11_result_v2.json (one run each).

## RESULTS v2 (8 Dec 23:26 AEST, one run each): every reading unchanged
bwf v2 (system as written): same 2 PASS and 2 LEAN, all LONG. Daily long +1,395c (+2.05%) a unit, SPY over the same days +1,223c;
15-minute long across days +51.9c (+0.076%), score 2.60, SPY over the same bars +60.4c. Shorts with the bullets exit now working:
15-minute across days -63.8c (v1 -75.5c), daily -1,364c (v1 -908c), 15-minute same-day +13.3c (v1 +13.2c). 15-minute same-day both sides
+20.5c (+0.030%), score 2.24, periods +29.6 / -1.9 / +26.6c.
fb2 v2 (step 2, one unit, 15-minute same-day): PARTLY again. 2,193 trades, +18.2c (+0.027%), score 1.96 (bar 2.5), periods +26.7 / +7.8 /
+18.9c; long +24.1c, short +10.8c; chance p 0.001; 10 / 20 / 30-minute +12.0 / +14.3 / +14.4c; RSI-down days +123.8c (230), other days +5.8c (1,963).
wv11 v2 (four readings as card votes, busy hours; run valid: RSI-down control 441 votes score 4.18, NEW0 all hours 3.30): 0 of 8 VALID.
A fractal up +5.5c (score 0.50, 4 of 7 years) / down +8.2c (0.85, 4 of 7); B balance up +10.4c (0.88) / down +10.6c (1.09);
C momentum up +2.2c (0.13) / down +18.7c (1.56, 5 of 7); D five up +1.3c (0.07) / down +18.0c (1.40, 5 of 7).
Where the card does not already agree, every reading is NEGATIVE: A down -43.3c (score -2.97, wrong in 7 of 7 years), B down -36.2c,
D down -41.2c, C down -34.8c, A up -18.8c. Mechanism: these are slow trend-state readings; in a busy hour their little excess sits entirely on
hours the card already calls, and where they stand alone against it the card's side wins. They carry no information the card lacks.
