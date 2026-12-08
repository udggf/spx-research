# Plan: the crypto bot's mechanistic model as a fair-value engine across the same-day chain (v1), written 18:09 AEST 8 Dec 2026 before any number

Owner, 8 Dec: "the crypto bot had a mechanisric model i think we could leverage with some tqeaking".
My reading (to be corrected by him): the head-start / finish-probability model: the chance the price finishes past a level, from where it is now, the time left and a volatility forecast.
What does not carry over: the head start itself. Crypto markets settle on a 60-second average, so a partly formed average gives a known lead; SPX and SPY same-day options settle on one closing price. (The crypto notes say the same of fixed-strike markets: "head start does not apply".)
What does carry over, and is new here: the probability engine applied to EVERY strike at once. Closed already: the at-the-money straddle against the realised move on average (realised 0.55-0.81 of the price) and by morning state; 1-5 cent tickets with no model (-52% to -58%). Never run: a model value per strike against that strike's ask, buying only where the model says the ask is cheap.

- Data: SPX same-day option quotes 2 May 2022 - 29 Dec 2023 (design block) from the stored files; SPX level from the quotes' own parity forward. 2024 - 19 Nov 2025 is the check block, read only if the design block passes, in its own run. Nothing from 2 Dec 2025 on.
- Decision times: 10:00, 11:00, 12:00, 13:00, 14:00, 15:00.
- Model (the tweak for an index): the remaining move to the close = today's speed x a shape. Speed = realised 1-minute volatility of the last 60 minutes, scaled to the time left by the usual time-of-day profile of the previous 60 sessions. Shape = the actual standardised remaining moves from the same decision time over the previous 250 sessions (no bell curve assumed, so fat tails are the market's own). Model value of a call or put at a strike = the average payoff over those 250 shapes. Everything uses only earlier sessions and earlier minutes.
- Trade: at each decision time, among calls and puts from at the money to 1.5% out with an ask of at least $0.50, buy the ONE option with the highest model value / (ask + commission), if that ratio is 1.25 or more. Hold to cash settlement (no exit cost). One option per decision time.
- Result per trade: (settlement payoff - ask - commission) / ask.
- Bar on the design block: 150+ trades, mean above 0, day-unit score 2.0 or more, positive in both 2022 and 2023. Else FAIL, with where it won and lost (by time, by call / put, by distance, by ratio band) and whether the model's ratio ranks outcomes at all (ratio thirds).
- Power: up to 6 trades a day; the trade count and edge / noise are printed for the power screen whatever the verdict.
- One run, `mfv_train2_v1.py`, result `mfv_result_v1.json`.

## Addition 1, 18:10 AEST, coding details fixed before the run
- Speed and shape come from SPY minute bars (scale-free): speed = root mean square of the last up to 60 one-minute returns (at least 25); shape z = (log move from the decision minute to the 16:00 close) / speed, same decision time, from up to 250 previous sessions, at least 60, none from 2021 (bars start 10 Jan 2022, so the first trade days have fewer shapes). Using the same decision time makes the time-of-day scaling part of the shape; no separate profile.
- Ranking uses the ask at the decision minute; the fill is the first valid ask of the chosen contract in minutes t+1..t+3 (none = no trade, counted). SPX level = parity level at the decision minute; settlement = parity level at the last quoted minute 15:58-16:00 (stated as an approximation of the official close, within about a point). Commission US$2.60 a contract charged in full although there is no exit.
