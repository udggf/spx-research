# Power screen over the filed leads (arithmetic only, no new data), 16:33 AEST 8 Dec 2026

Rule (protocol step 31, written in REVIEW_RESPONSE_2026-12-08_round4_v1.md before this table): trades needed n* = 10.9 x past trades / past score^2; "not testable as designed" if n* takes more than 24 months at the lead's own trade rate.
Inputs are the figures already in CYCLE_LOG_0dte_v1.md. Every score here comes from seen data, so each n* is a best case. The tries ledger is NOT back-filled: this is the screen without that correction.

- card, any points, busy hours (shares, in-sample): 1379 trades, score 5.39 -> needs 517 trades = 3.0 years at 172 a year -> NOT testable in 24 months
- busy-hour buy 1 point U1, screening years (shares): 380 trades, score 3.20 -> needs 404 trades = 4.3 years at 95 a year -> NOT testable in 24 months
- busy-hour buy 1 point U1, kept-back years (shares): 180 trades, score 1.21 -> needs 1340 trades = 29.8 years at 45 a year -> NOT testable in 24 months
- busy-hour buy 2 points U2, screening years (shares): 136 trades, score 3.26 -> needs 139 trades = 4.1 years at 34 a year -> NOT testable in 24 months
- busy-hour buy 2 points U2, kept-back years (shares): 58 trades, score 2.11 -> needs 142 trades = 9.8 years at 14.5 a year -> NOT testable in 24 months
- busy-hour buy 2 points as SPY calls: 111 trades, score 2.25 -> needs 239 trades = 12.9 years at 18.5 a year -> NOT testable in 24 months
- card v3 BUY (shares, fitted): 268 trades, score 4.03 -> needs 180 trades = 5.3 years at 34 a year -> NOT testable in 24 months
- RSI-down vote, busy hours, QQQ shares: 382 trades, score 4.00 -> needs 260 trades = 4.7 years at 55 a year -> NOT testable in 24 months
- RSI-down vote, busy hours, DIA shares: 403 trades, score 2.81 -> needs 556 trades = 9.6 years at 58 a year -> NOT testable in 24 months
- RSI-down puts, 60 min: 335 trades, score 2.13 -> needs 805 trades = 19.2 years at 42 a year -> NOT testable in 24 months
- RSI-down put, first of day, held to close: 152 trades, score 1.75 -> needs 541 trades = 28.5 years at 19 a year -> NOT testable in 24 months

## Reading
- Nothing on file can be confirmed forward inside 24 months, even on its best-case score. The closest is the card in busy hours at any points (about 3 years), and that score is in-sample.
- Mechanism: every lead trades 15 to 170 times a year with an edge of 0.1 to 0.25 of its own noise per trade. At that ratio a verdict needs 250 to 1,300 trades.
- Trade rates are filed counts divided by the years they cover (rounded); they are not re-counted here.
- What a testable lead looks like: the same edge-to-noise at 300+ independent trades a year (several decisions a day, or several unrelated instruments), or twice the edge-to-noise at 80 a year.
- Next test: the chain recorder now stores every SPY / SPX same-day strike each minute; first design from it is a many-trades-a-day question (same-day option mispricing against the minute's own realised move), power screen first, rule written before any number.
