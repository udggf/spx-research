# PREREG: DIX HIGH / other as a regime label on the two busy-hour signals we hold (v1)

Written 9 Dec 2026 00:20 AEST, before any number. Follows the DIX runs of tonight (shares: HOLDS by the letter; calls: break-even on HIGH
days, -8 to -20% on others). A regime label read, in its own file: nothing in Model V1 or the part 5 candidate is changed by it.

## Signals, as filed (frame and code of wv11_train2_v2.period: five :35 decisions, in at t+1, out t+61, SPY shares)
BUY = busy hour and the card's net points 1 or more (part 4 at its 1-point bar). SELL = busy hour and the hourly RSI vote down (part 5 candidate).
Label: yesterday's DIX in the top third of its previous 250 kept values = HIGH; else OTHER. Known before the open.

## Reading (2 tries)
For each signal: signed move after 9c cost on HIGH days against OTHER days. DIFFERENT: gap of 2 standard errors (day-unit) with the same
sign in at least two of the three periods, 40+ trades on each side. Otherwise SAME.
Expectation written first: BUY better on HIGH days, SELL better on OTHER days, neither by 2 standard errors (SAME twice).
Use if DIFFERENT: a label noted beside the forward records, and a proposal to the owner; never a change by me.

## Files
`dxr_train2_v1.py` (one run; refuses if `dxr_result_v1.json` exists; result read-only).
