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

---

## RESULT (run once, 8 Dec 2026 22:06 AEST; `pmo2_result_v1.json`, read-only on train2): NO

- All 77 trades (13 a year): -51.7c after cost, 47% right, score -1.59. 2019-20 +1.9c (28); 2022-25 -82.3c (49).
- **The 53 new trades: -132.5c, 40% right, score -3.65** (p = 0.9996 for "better than random days"). 2019-20 -64.7c (17); 2022-25 -164.6c (36).
- By the candle the turn fell on: last +126.8c (24, the old lead); second last -143.2c (24); third last -123.7c (29).
- Years: 2019 -87c, 2020 +91c, 2022 -241c, 2023 +25c, 2024 -93c, 2025 -36c. Busy pre-market: 19 at -147.1c. Entry 5 minutes later: -16.7c.

**Why (mechanism).** The lead was noise: moving the turn by one candle flips the sign, which a real effect would not do. What the wider form
shows instead is the opposite: when NEW0 has been high for an hour or two before the bell, the pre-market run is already spent and the first
regular-session hour gives some of it back. The 24 "last candle" trades are too few to separate from that.

**Status.** Buying the open on a pre-market NEW0 turn: closed. Seen in passing, hindsight only (53 trades, chosen after the fact, sign found
not predicted): an established pre-market NEW0 high followed by a weak first hour. It is a lead for a put-side test, nothing more.
