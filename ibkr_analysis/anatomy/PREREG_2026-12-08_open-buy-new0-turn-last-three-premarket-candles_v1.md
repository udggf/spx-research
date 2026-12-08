# PREREG: buy the 09:30 open when 1-hour NEW0 turned high within the last three pre-market candles (v1)

Written 8 Dec 2026 22:05 AEST, before any number of THIS form. Owner: "Gogogo". Lead it follows (seen, description): NEW0 turning high on the last
pre-market candle alone, 24 trades, +126.8c, score 2.52 (`pmo_result_v1.json`). That lead was the best of about a dozen cells; this form was
chosen after seeing it, so the 24 old trades are inside it. The honest figure is the NEW trades only.

## Data, inputs, trade: exactly as `pmo_train2_v1.py`
SPY, 2019-20 and 10 Jan 2022 - 19 Nov 2025; hourly candles with five pre-market candles; NEW0 by the builder's function; cut 76.4502 (the filed
value, not re-measured). Decided at 09:30, in at the close of the 09:31 bar, out at the close of the 10:31 bar, cents per $680, 9c cost.

## Signal, fixed
NEW0 above the cut through the 08:31-09:30 candle AND not above it at one or more of the three candles before that. No busy condition.

## Reading
ADDS: 60 or more trades, after cost above zero in both periods, day-unit score 2.0 or more, AND the new trades (not among the 24) above zero with
p <= 0.05 against random days of the same years (10,000 draws, seed 8). LEANS: all trades above zero in both periods, score 1.0 or more, and the
new trades above zero. TOO FEW: under 40. NO otherwise. An ADDS or LEANS goes to a forward record at most; nothing joins Model V1.
Expectation written first: NO or TOO FEW more likely than not.

## Also reported
By which candle the turn fell on (last / second last / third last); by year; with a busy pre-market; entry 5 minutes later.

## Files
`pmo2_train2_v1.py` (one run; refuses if `pmo2_result_v1.json` exists; result read-only).
