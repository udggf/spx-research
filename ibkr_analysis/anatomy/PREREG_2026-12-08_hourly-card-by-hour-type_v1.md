# The frozen hourly card's trades by hour type (written 8 Dec 2026 ~01:16 AEST = 7 Dec 15:16 UTC, before any number)

**Description only, no verdict, nothing changes in the card or the record.** Follow-up to the size test: blind option buying loses least after a
busy hour. Are the card's own 3-point trades better in busy hours?

- Trades: the frozen card's 3-point trades as listed by the entry test (`hen_trades_check_v1.csv`, `hen_trades_build_v1.csv`), 2019-20 and 10 Jan
  2022 - 29 Dec 2023 only (the card's later trades are left out so this stays on the screening years).
- Split: quiet / mid / busy third of the last 60 minutes' movement, the same cuts as the size test.
- Shown: trades, shares cents after the 9c cost, share of hours right; the in-the-money call's % return where SPY quotes exist.
- If busy hours are clearly better in both periods, the next step is a prereg for "skip quiet hours" as a second look, judged on other years; it
  is not adopted from this table.
- One run: `hct_train2_v1.py`, `hct_result_v1.json`.

---
# RESULT (8 Dec 2026 ~01:17 AEST = 7 Dec 15:17 UTC; `hct_result_v1.json`) - description

Frozen card's 3-point trades by the last hour's movement (shares cents after cost, share right; in-the-money call % and count):
- 2019-20: QUIET 105 trades -7.5c, 50% right, call -0.60% (69). MID 56 trades -2.5c, 52%, call -0.41% (30). BUSY 25 trades +108.2c, 64%,
  call +16.79% (12).
- 10 Jan 2022 - 29 Dec 2023: QUIET 51 trades +24.1c, 75%, call +4.04% (51). MID 63 trades -2.3c, 70%, call -2.78% (56). BUSY 46 trades +44.6c,
  70%, call +4.43% (36).

## Reading (a lead, not a rule)
- Busy hours are the best bucket in both periods, in shares and in the call. Mid hours are about zero in both. Quiet hours disagree: a loss in
  2019-20, good in 2022-23.
- In 2019-20 ALL of the card's profit came from 25 busy-hour trades (186 trades made +9.6c on average; without the busy ones the rest lose). That
  is thin: 12 call trades, and busy hours in 2020 means March 2020.
- Why it could be real: the card buys an upturn; after a busy hour the next hour is 2-3 times larger, so a right call is paid more, while a
  quiet-hour signal is right about as often but moves too little to beat cost and time decay.
- Why it could be nothing: 25 and 46 trades; thirds chosen once, but the split was looked at after the size result.

## Next (queued; needs the owner's word because it reads held-out years)
"Busy hours only" or "skip mid and quiet" as a second look on the card's trades of 2017-18 and 2 Jan 2024 - 19 Nov 2025 (shares; SPX call quotes
exist for 2024-25). One prereg, bar written first. Not run tonight: those years are the reserve for exactly this.
