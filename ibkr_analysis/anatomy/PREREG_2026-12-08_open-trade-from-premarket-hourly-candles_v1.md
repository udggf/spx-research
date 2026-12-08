# PREREG: a trade at the 09:30 open read from pre-market hourly candles (v1)

Written 8 Dec 2026 22:00 AEST, before any number. Owner, 8 Dec: "So early window dont help 930?" / "Test anyqay".

## Why the card cannot be read at 09:30 today (found reading the builder, no returns)
The card's two strongest votes, "NEW0 1-hour turns high" and "RSI 1-hour turns low", read the last COMPLETED hourly candle. Regular-session
hourly candles only: until 10:00 that candle is yesterday's last hour, so neither vote can turn before 10:05, and decision rows start at 09:45.
This test gives those two votes pre-market hourly candles, so they can turn on the candle that closes at 09:30.

## Data
SPY, moomoo 1-minute bars, 04:31-16:00. 2019-20 and 10 Jan 2022 - 19 Nov 2025 (2017-18 has no pre-market bars; no 2021, nothing later; guard
in the script). Each period's series is built on its own bars only (no bar from a kept-back year enters a rolling value).

## Inputs, fixed
- Hourly candles: pre-market 04:31-05:30 .. 08:31-09:30 (five; one with under 30 one-minute bars is dropped), then the regular-session candles
  exactly as the card's builder (09:31-10:00, 10:01-11:00 .. 15:01-16:00). No after-hours bars.
- NEW0 and RSI(14) on that series with the builder's own functions (`ag_a12_prep_train2_v1.calc_new0`, `calc_rsi`).
- Cuts by the card's recipe: upper third of NEW0 and lower third of RSI, measured on the 09:30 reads of 2022-25. No returns used.
- BUY signal: NEW0 through the 08:31-09:30 candle is above its cut and was not above it one candle earlier (turns high).
- SELL signal: RSI through the 08:31-09:30 candle is below its cut and was not below it one candle earlier (turns low).
- Busy: movement of the last 60 one-minute bars to 09:30 (at least 50 present) above its 2/3 cut (2019-20 and 2022-23 days, the frozen recipe).
- Trade: decided at 09:30; in at the close of the 09:31 bar, out at the close of the 10:31 bar; cents per $680, 9c cost. One trade a day.

## Readings (main: busy + signal; BUY and SELL each)
ADDS: after cost above zero in both periods, 60 or more trades, day-unit score 2.0 or more. LEANS: above zero in both, score 1.0 or more.
TOO FEW: under 40. NO otherwise. An ADDS or LEANS is a screen on used data with a NEW input (the cuts are measured on these years): it would go
to a forward record, not into Model V1.
Expectation written first: NO or a weak LEAN. The window 09:45-10:25 showed no edge of its own in 2022-25, and the first hour has the widest noise.

## Also reported (description)
The signal without the busy condition; entry five minutes later (09:36 to 10:36); NEW0 high / RSI low as a state without the turn; the
08:31-09:30 candle's own direction (up / down, and solid = body at least 60% of its range); by year; every day and every busy day as baselines.

## Files
`pmo_train2_v1.py` (one run; refuses if `pmo_result_v1.json` exists; result read-only).

---

## RESULT (run once, 8 Dec 2026 22:01 AEST; `pmo_result_v1.json`, read-only on train2). 1,469 days, all with a return.

**BUY (NEW0 turns high on the 08:31-09:30 candle, busy pre-market): TOO FEW.** 4 trades in 5.8 years (all four won, +382c). The turn on that one
candle is rare, and requiring a busy pre-market as well leaves almost nothing.
**SELL (RSI turns low on that candle, busy pre-market): TOO FEW, and it loses.** 30 trades, -79.7c, 33% right (2019-20 +38c on 5; 2022-25 -103c on 25).
Five minutes later (09:36): -106.0c.

**Description (no verdict; about a dozen cells were looked at, so a single good one is weak evidence).**
- BUY without the busy condition: 24 trades (4 a year), +126.8c, 62% right, score 2.52; 2019-20 +104.7c (11), 2022-25 +145.5c (13). The one cell with something in it.
- SELL without the busy condition: 63 trades, -41.5c.
- NEW0 merely high at 09:30 (no turn): 500 days, -4.1c. RSI merely low: 462 days, -14.5c as a sell.
- The 08:31-09:30 candle itself: up then buy +3.0c (728); solid up then buy +23.0c (231, score 1.29); solid down then sell -24.8c (235).
- Baselines 09:31 -> 10:31: buy every day -0.8c; sell every day -17.2c; buy every busy-pre-market day +8.8c.

**Why (mechanism).**
- The sell fails because the first regular-session hour buys pre-market weakness back: selling every day loses 17c, and selling after a pre-market
  RSI roll-over loses more. The RSI-down vote works in the regular session, where a roll-over in a busy hour continues; before the open, it is a dip
  that the opening hour tends to reverse.
- The buy has no weight of evidence either way: NEW0 crossing its cut exactly on the last pre-market candle happens about 4 times a year.
- A level without a turn (NEW0 high, RSI low) carries nothing at the open, as in the regular session: the card's votes are turns.

**Status.** A 09:30 trade from pre-market hourly candles: no rule. Sell side closed (wrong sign). Buy side: a thin lead only (24 trades, +127c,
without the busy condition), fitted on seen years with a new input.
