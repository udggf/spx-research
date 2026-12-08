# PREREG: busy-hour RSI-down put held to the close instead of 60 minutes (v1)

Written 8 Dec 2026 15:22 AEST, before any number. Script `rdh_train2_v1.py`, ONE run, result `rdh_result_v1.json`. Seen data: at most a candidate; it cannot raise the label of the put result.

## Why (from the failure analysis)
The review checks found the hour after the signal does fall on shares even in ordinary months (2022-23: 44c), but the 60-minute put about breaks even there: the fall is too small to pay for the put.
If the fall carries on after the hour, the same put held to the close collects a larger move for the same entry cost. If it fades, holding only adds decay. Owner: a call / put may be held to 15:55.

## Rule (fixed now)
- Signals: the filed ones (`rdp_trades_v1.csv`: busy hour, 1-hour RSI vote down; SPY 2017-23, SPX 2024-25). Nothing re-selected. 2021 and 20 Nov 2025 onward refused.
- MAIN: the first signal of the day. Same put, same entry as filed (SPY 2 strikes in, SPX 0.5% in; first valid ask at t+1..t+3). Sold at the first quote in 15:55-15:58 (bid; none = sold at zero in the harsh line).
- Parity: the 60-minute exit priced by this script must reproduce the filed returns exactly, or the run stops.

## Bar
- PASS: 60+ puts, every period with 10+ puts positive, day-unit score 2.0+. LEAN: mean above zero, 3 of 4 periods positive, score 1.0+. Otherwise FAIL. Under 40: TOO FEW.
- Hold tag, paired on the same trades (held-to-close minus 60-minute return): BETTER HOLD if the mean difference is above zero with a day-unit score of 1.5+; otherwise NOT BETTER.
- If NOT BETTER, the 60-minute hold stays the candidate's exit and holding longer is closed for this signal.

## Reported beside
Every signal held to the close; the first signal at 60 minutes; by period, year, slot, prior-day VIX above / at-or-below 20, the May 2022 - Dec 2023 puts apart;
the share move from t+1 to 15:55 beside the 60-minute move; how often the fall continued after the hour.

## Expectation, written first
About the same mean as 60 minutes with wider swings and a lower score: NOT BETTER. Earlier work found hourly moves bounce more often than they run. I would be glad to be wrong.
