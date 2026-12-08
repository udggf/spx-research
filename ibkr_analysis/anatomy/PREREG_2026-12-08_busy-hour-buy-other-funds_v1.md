# PREREG: the frozen busy-hour buy on QQQ, IWM and DIA shares, no refit (v1)

Written 8 Dec 2026 12:10 AEST (02:10 UTC), before any number. Owner, 8 Dec: "How can we bump it to 100 days any directions?" then "All approved" (direction 1: the same frozen rules on other funds).

## Question
Does part 4 of Model V1 (hourly card >= 2 points up in a busy hour, buy, hold 60 minutes) carry over to QQQ, IWM and DIA with nothing refitted, and how many NEW trade days a year does it add beyond SPY's own?

## Data (free, on train2)
- Minute bars `~/mm/in/moomoo/1m/<FUND>` and the decision rows `ag_a16_<FUND>.npz` (the SPY prep run on each fund). They start Nov 2018, so two periods only:
  check 2 Jan 2019 - 22 Dec 2020 and build 10 Jan 2022 - 19 Nov 2025. No 2021, nothing from 20 Nov 2025 on (the holdout guard stays on).
- Shares only: close t+1 to close t+61, in cents per $680 of the fund, 9c cost (the SPY figure, applied as is).

## Rule, fixed
- Votes and vote cuts: SPY's, as frozen (`hc_frozen_v1.json` cuts; same code path as the SPY tests).
- Points: SPY's leave-one-period-out points: a fund's check period uses SPY points fitted on SPY early + build; its build period uses SPY early + check. No fund data touches the points.
- Busy hour, MAIN: the fund's own cut, made by SPY's recipe (per slot, the 2/3 quantile of the fund's last-60-minute movement on the screening spans 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023). BESIDE: SPY's frozen absolute cut applied to the fund.
- Buy at net >= 2 points (main); >= 1 point beside.

## Reading, per fund (main form)
- CARRIES: after-cost mean > 0 in both periods, at least 60 trades, pooled day-unit score >= 2.0.
- LEANS: > 0 in both periods and score >= 1.0.
- NO: otherwise. TOO FEW: fewer than 40 trades.
The funds move with SPY on the same dates, so a CARRIES is support, not independent proof. The part that counts for coverage is the next block.

## New days (what the owner asked for)
For each fund and for the three together: trade days on which SPY's own part 4 (2 points, same leave-one-period-out points, SPY busy cut) had no trade; their count a year and their after-cost mean and score on their own. Also all-fund days a year, by year. A fund's new days count toward coverage only if the fund is at least LEANS AND its new-day trades are > 0 after cost.

## Also reported (mechanism)
Beside each fund: buying every busy hour without the card (the plain baseline); buys outside busy hours; by slot; by year.

## Files
`xf_train2_v1.py` (one run; refuses if `xf_result_v1.json` exists; result read-only), `xf_trades_v1.csv`.
