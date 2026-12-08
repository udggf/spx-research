# PREREG: the first hour after a spent pre-market run, checked on QQQ / IWM / DIA (v1)

Written 8 Dec 2026 22:07 AEST, before any number on these funds. Owner: "Gogogo".
Where it comes from, and its weakness: on SPY, when 1-hour NEW0 had turned high two or three pre-market candles before the bell and was still high
at 09:30, the first hour fell (53 days, buy -132.5c; `pmo2_result_v1.json`). The sign was FOUND, not predicted, in a form chosen after the fact.
SPY's 53 days therefore prove nothing. This is the only check available without new years: the same rule on other funds' own candles.
The funds trade the same days, so they are not independent of SPY; the figure that counts is the days where SPY itself gave NO signal.

## Rule, fixed (nothing fitted on these funds)
Per fund, its own moomoo 1-minute bars, 2019-20 and 10 Jan 2022 - 19 Nov 2025; hourly candles with five pre-market candles and NEW0 exactly as
`pmo2_train2_v1.py`; cut 76.4502 (SPY's filed value; NEW0 is a 0-100 scale).
Signal: NEW0 above the cut at the 08:31-09:30 candle AND at the candle before it, AND not above it at the second or the third candle before.
Trade (shares, the put side's stand-in): sold at the close of the 09:31 bar, bought back at the close of the 10:31 bar; move as a return x 68,000
(68c = 0.1%), 9c cost (SPY's cost; the other funds' real spreads are wider, so their figures flatter slightly).

## Reading
CARRIES: sold after cost above zero in each of QQQ, IWM, DIA, AND on fund-days where SPY had no signal: 40 or more trades, mean above zero,
score 2.0 or more with the day as the unit. LEANS: those outside-SPY trades above zero with score 1.0 or more. NO otherwise.
A CARRIES or LEANS is still seen data in a hindsight form: it would go to a forward record as puts at most.
Expectation written first: NO more likely than not.

## Also reported
Each fund by period and year; days shared with SPY's signal; every day sold (baseline) per fund.

## Files
`pmf_train2_v1.py` (one run; refuses if `pmf_result_v1.json` exists; result read-only).
