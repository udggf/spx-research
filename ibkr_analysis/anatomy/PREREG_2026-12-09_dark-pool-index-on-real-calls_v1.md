# PREREG: HIGH dark-pool-index days on real same-day SPY call quotes (v1)

Written 9 Dec 2026 00:19 AEST, before any option number. Follows `dix_result_v1.json` (LEAN) and `dix2_result_v1.json` (HOLDS 4/4 by the
letter on shares; earlier years weak). Seen: all share numbers of those two runs, including that the afternoon carries the move.
No new data: the same-day SPY option quotes already on train2 (`~/mm/in/opra_0dte`), spans 2017-18, 2019-20, 10 Jan 2022 - 29 Dec 2023
(the spans of the reviewed option runs; before 2022 only the days SPY had an expiry). Holdout guard as in those runs.

## Signal, unchanged
Yesterday's DIX in the top third of its previous 250 kept values = HIGH day.

## Trade, fixed (fill rule of the reviewed runs, `sfi.leg`)
Buy one same-day call at the first valid ask in the three minutes after the entry time; sell at the bid at 15:55 (bid missing or zero =
US$0; no exit row = US$0); commission as in the reviewed runs. Result = % of the price paid.
Entry 12:30 (main, because the afternoon carried the share move) and 09:35. Strike: nearest to the level implied by the quotes (ATM) and
US$2 in the money (the Model V1 convention). Main try: 12:30, US$2 in the money. 4 tries in all. No stop, no target, single calls only.

## Reading
PASS: 60+ HIGH trades, mean above zero in every span, t of the mean 2.5+, AND HIGH above the other days by 2 standard errors.
LEAN: mean above zero overall and in at least two spans, t 1.5+, HIGH above other days. Otherwise FAIL.
Also shown: median, share of winners, the same calls on other days, per year, and US$ per contract.
Expectation written first: FAIL. +0.064% on shares is about 44c on SPY; an at-the-money call bought at 12:30 costs more than that in
time value and spread, so the HIGH days should lose less than other days but still lose.

## Files
`dxo_train2_v1.py` (one run; refuses if `dxo_result_v1.json` exists; result read-only).
