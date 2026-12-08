# PREREG: the busy-hour RSI-down sell in the last hour (decision 15:00, out 15:55), new trades only (v1)

Written 8 Dec 2026 22:37 AEST, before any number. Owner: "We keep trying putones". The part 5 candidate's last decision is 14:35; after that the
rule is silent, because a 60-minute hold no longer fits. This asks whether one later decision with a shorter hold adds paying put-side trades.
Record check: the last-half-hour momentum idea (15:30 on, no card vote) is closed (8 Dec 18:08); this is the card's RSI vote, a different signal.
Label: IDEA on seen years. A pass would be a reading beside the put record, not a rule change.

## Rule, fixed
SPY shares, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025. Decision 15:00: busy (last-60-minute movement above the 2/3 cut for that time, the
frozen recipe on 2019-20 and 2022-23 days) AND the vote "RSI 1-hour turns low" down. Sold at the close of the 15:01 bar, bought back at the
close of the 15:55 bar. Cents per US$680 share (68c = 0.1%), 9c cost. Half days have no 15:00 trade.
NEW trades = days with no busy RSI-down signal at 14:35 (that trade is still open until 15:36).

## Reading (new trades)
ADDS: 60 or more, sold after cost above zero in each period, day-unit score 2.0 or more. LEANS: above zero in each period, score 1.0 or more.
TOO FEW: under 40. NO otherwise. Expectation written first: TOO FEW or NO.

## Also reported
All 15:00 signals; by year; every busy 15:00 sold (baseline); days a year added.

## Files
`rdl_train2_v1.py` (one run; refuses if `rdl_result_v1.json` exists; result read-only).

## RESULT (8 Dec 22:39 AEST, one run): TOO FEW
New trades (no 14:35 signal): 5 in 7.9 years (2 lost, 3 won). All 15:00 signals: 112, sold after cost +50.4c (+0.074%), score 1.38, but 107 of
them already have the 14:35 trade open. Baseline every busy 15:00 sold: -3.0c.
Mechanism: the 1-hour RSI vote only changes when an hourly candle completes, so a 15:00 reading is the 14:35 reading again 25 minutes later.
A later decision time cannot add put trades; only a different signal or a different day type can.
