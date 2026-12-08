# PREREG: busy-hour buy as a same-day call, four exit rules against holding 60 minutes (v1)

Written 8 Dec 2026 11:55 AEST (01:55 UTC), before any number. Owner: "Sure" to "cut the losing hours with an exit rule on the same trades".

## Why
The busy-hour buy is right on direction (69% up-hours) but as a call a loss costs about 1.6 times a win, at either expiry (`PREREG_2026-12-08_busy-hour-buy-next-expiry-call_v1.md`). The question: can the losing hours be cut early without cutting the winners?

## Trades
The 200 filed trades in `hbq_trades_v1.csv` (out-of-period weights, busy hours, 2017-18, 2019-20, 2022-23; no 2021, nothing after 29 Dec 2023). Same call as filed: SPY same-day ITM call (strike 2 below the nearest), bought at the first ask in t+1..t+3, US$1.30 a contract both ways. Quotes: `~/mm/in/opra_0dte` (on disk, no cost). Share path: the 1-minute SPY closes of the period bars. No new data, no kept-back year.

## Rules (all fixed here)
- HOLD: filed exit, first bid in t+61..t+64. Must reproduce the filed result exactly (the script asserts it).
- X1 share stop, half: first minute m in t+4..t+56 where SPY close <= close(t) x (1 - 0.5 x rv60); sell at the first bid in m+1..m+4. rv60 is the trade's own last-hour volatility, known at t.
- X2 share stop, full: the same with 1.0 x rv60.
- X3 time check: if SPY close(t+20) < close(t), sell at the first bid in t+21..t+24.
- X4 option stop: first minute m in t+4..t+56 where the call's bid <= 70% of the entry ask; sell at the first bid in m+1..m+4.
No trigger: HOLD exit. Trigger but no bid in the sale window: HOLD exit, counted. Bid 0 or missing value counts as 0.

## Reading, per rule, for 2 points (main) and 1 point (beside)
- HELPS: rule mean > 0 in each of the three periods, AND paired difference (rule minus HOLD, same trades) > 0 pooled with day-unit score >= 1.5, AND difference > 0 in at least two periods.
- LEANS: rule mean > 0 in each period and pooled difference > 0 with score >= 1.0.
- NO HELP: otherwise. TOO FEW: fewer than 60 priced trades at 2 points.
Four rules are four tries: a HELPS here is a screen on used data, so it goes to the forward record only, not to a claim.

## Also reported (mechanism, whatever the word)
How many trades each rule stops; what the stopped trades made under HOLD against under the rule; how many stopped trades would have finished up; among final losers and final winners, the share already below entry at t+20; split by slot (10:35, middle, 14:35).

## Files
`hbx_train2_v1.py` (one run; refuses if `hbx_result_v1.json` exists; result read-only), `hbx_trades_v1.csv`.
