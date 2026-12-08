# PREREG: busy-hour buy as a same-day call, four exit rules against holding 60 minutes (v1)

Written 8 Dec 2026 11:51 AEST (01:51 UTC), before any number. Owner: "Sure" to "cut the losing hours with an exit rule on the same trades".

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

---

## RESULT (run once, 8 Dec 2026 11:52 AEST / 01:52 UTC; `hbx_result_v1.json`, read-only on train2)

HOLD reproduced the filed result exactly (assert passed). Time label of this plan corrected to the server clock (11:51 AEST); the plan was committed (cf5fd82) before the run.

**All four rules: NO HELP, at 2 points and at 1 point.**

2 points, 91 trades, HOLD +4.09% a trade:
- X1 share stop, half: +1.88% (difference -2.21). Stops 31; those made -22.2% held, -28.7% stopped; 8 would have finished up.
- X2 share stop, full: +2.27% (-1.82). Stops 13; -36.5% held, -49.2% stopped.
- X3 time check at +20: +1.48% (-2.61, score -1.51). Stops 28; -7.4% held, -15.9% stopped; 12 would have finished up.
- X4 option stop at 70%: +2.18% (-1.91). Stops 26; -27.0% held, -33.7% stopped.

1 point, 200 trades, HOLD +2.80%: X1 +2.72%, X2 +2.06%, X3 +1.21%, X4 +3.21% (difference +0.41, score 0.32: noise).

**Why (mechanism).** Every stop sells lower than the trade ends:
- The stopped trades finish, on average, better held than stopped, in all four rules at 2 points. The stop fires near the low of the hour and the price then comes part of the way back. This is a buy-the-dip card: an adverse move inside the hour tends to revert, so a stop sells the dip the card exists to buy.
- Losers cannot be told from winners early: at +20 minutes, 47% of final losers are below entry, but so are 21% of final winners (2 points); 12 of the 28 trades the time check sells would have finished up.
- The only places a stop did not hurt are the edge slots (10:35 time check +4.1 points on 14 trades; 14:35 at 1 point +2 points), which are the slots that lose anyway.

Status: exit stops closed for this rule. What the breakdown points to instead: the dip inside the hour is a better price than the first minute (stopped trades recover from the trigger to the end), so the next lever is the ENTRY price, not the exit.
