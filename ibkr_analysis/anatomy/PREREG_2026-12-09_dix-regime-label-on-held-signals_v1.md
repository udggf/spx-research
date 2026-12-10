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

## RESULT (9 Dec 00:21 AEST, one run): SAME twice
BUY (busy hour, net 1+): HIGH days +36.2c after cost (+0.053%, 252 trades, score 1.97); OTHER days +55.3c (+0.081%, 304 trades, score 2.76);
gap -0.7 standard errors, sign differs by period (+78 / -22, +20 / +143, +36 / +42c). No label.
SELL (busy hour, RSI down): HIGH days +29.9c (+0.044%, 188 trades, score 1.19); OTHER days +83.3c (+0.123%, 253 trades, score 3.64);
gap -1.57 standard errors, the same sign in all three periods (+10 / +25, +44 / +149, +25 / +65c). Under the 2.0 bar: SAME.
Mechanism: the busy-hour signals read the hour itself and do not need the day label. The one thing that leans: the RSI-down sell earns
about a third as much on HIGH-DIX days, which fits the share result (those are the days SPY rises through the afternoon). Not enough to
act on; worth watching in the forward put book as a noted label only.
Nothing in Model V1 or the part 5 candidate changes.
