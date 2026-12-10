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

---

## RESULT (run once, 8 Dec 2026 12:10 AEST / 02:10 UTC; `xf_result_v1.json`, read-only on train2)

SPY reference on these two periods (2 points, busy): +48.3c after cost, 113 trades, 69 days (11.8 a year), score 1.95.

**Main form (2 points, the fund's own busy cut):**
- QQQ: NO. -49.0c a trade (91 trades; check -90.0c, build -35.1c).
- IWM: NO. -63.5c (107 trades; -68.3c, -60.6c).
- DIA: LEANS. +50.8c (109 trades, 64% right, score 1.24; check +93.1c, build +27.1c). New days (no SPY trade): 44 days, 7.5 a year, +46.6c (score 0.72; +15.7c / +63.3c).
- Three funds together at 2 points: -18.6c (307 trades). Only DIA's new days count: about 7.5 a year, as a lean.

**Beside (1 point, own cut), not the main form:** QQQ LEANS +56.6c (241 trades, score 1.64; +70.0 / +43.5); IWM LEANS +40.4c (276, 1.16; +29.1 / +55.3); DIA CARRIES +82.1c (278, score 2.96; +86.3 / +76.5), with 151 new days (25.8 a year) at +59.9c (score 1.74). SPY's cut in place of the own cut gives the same words everywhere.

**Why (mechanism).**
- The card itself carries: in all three funds the plain baseline (every busy hour, no card) loses 5-11c and the card at 1 point earns 40-82c. So the votes read the same thing in other funds.
- The 2-point bar does not carry to QQQ and IWM. There the trades between 1 and 2 points earn well and the trades at 2 or more lose, the reverse of the ranking the points imply. The points were sized on SPY; the big-point votes (the ones that lift a trade to 2) are the SPY-specific part. DIA, the fund most like SPY, keeps the ranking.
- Slots: 12:35 is the strongest in every fund (QQQ +308c, IWM +162c, DIA +191c at 1 point); 13:35 is flat or negative in all three.
- The 12 readings here (3 funds x 2 bars x 2 cuts) are a screen. The funds move with SPY on the same dates, so this is support for the card, not a second proof.

Status: at the frozen 2-point rule, only DIA adds days (about 7.5 a year, a lean). The 1-point reading in DIA is the stronger lead (about 26 new days a year) but it is a beside-reading: it goes to a forward record, not to Model V1, unless the owner says otherwise.
