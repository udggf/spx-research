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
