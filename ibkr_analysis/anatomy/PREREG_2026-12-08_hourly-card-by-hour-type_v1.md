# The frozen hourly card's trades by hour type (written 8 Dec 2026 ~01:18 AEST = 7 Dec 15:18 UTC, before any number)

**Description only, no verdict, nothing changes in the card or the record.** Follow-up to the size test: blind option buying loses least after a
busy hour. Are the card's own 3-point trades better in busy hours?

- Trades: the frozen card's 3-point trades as listed by the entry test (`hen_trades_check_v1.csv`, `hen_trades_build_v1.csv`), 2019-20 and 10 Jan
  2022 - 29 Dec 2023 only (the card's later trades are left out so this stays on the screening years).
- Split: quiet / mid / busy third of the last 60 minutes' movement, the same cuts as the size test.
- Shown: trades, shares cents after the 9c cost, share of hours right; the in-the-money call's % return where SPY quotes exist.
- If busy hours are clearly better in both periods, the next step is a prereg for "skip quiet hours" as a second look, judged on other years; it
  is not adopted from this table.
- One run: `hct_train2_v1.py`, `hct_result_v1.json`.
