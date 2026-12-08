# The DIA 1-point busy-hour buy priced as single SPY calls, on hours SPY's own signal does not show (written 8 Dec 2026, 14:33 AEST, before any number)

Owner: "All approved" (more trade days), "Go". Free: quotes already on train2 (`~/mm/in/opra_0dte`, 2019-20 and 2022-23). One run (`dxc_train2_v1.py`, result read-only).

## Question

The DIA 1-point signal carried on DIA shares (+82c, 278 trades) and is on a paper record since today. The owner trades single SPY / XSP options, and there is no
budget for DIA option quotes. Does the DIA signal pay when the trade is the SPY same-day call for that hour?

## Rows

- Signal: DIA's decision row is busy (DIA's own cut) with card net >= 1 point (SPY points fitted without the tested period, as in the other-funds test).
- **Verdict rows = NEW hours only:** (day, minute) pairs where SPY's own row is NOT a busy 1-point buy. Those SPY calls have never been priced.
  Shared hours were priced this morning (`hbq`) and are shown beside, no verdict.
- Days with SPY quotes on disk, half days out, 2019-20 and 10 Jan 2022 - 29 Dec 2023.
- Trade: SPY same-day call two strikes in the money, bought at the ask after minute t+1, sold at the bid after t+61, commission included (the filed pricing code
  `svs9_train2_v1.day`, unchanged).

## Words (fixed now)

On the new hours: **PASS**: both periods positive, 15 or more priced trades in each, day-unit score >= 2.0. **LEAN**: both periods positive, score >= 1.0. Otherwise **FAIL**.
Beside, no verdict: DIA at 2 points; shared hours; year, slot (10:35 and 14:35 lost as options on SPY's own signal), SPY-up against SPY-down hours, cheaper against dearer
half, SPY and DIA share moves on the same hours, trades and new days a year.
My expectation, written first: FAIL or a thin LEAN. SPY's own 1-point signal made +2.8% as calls (score 1.10); on hours where SPY's card is silent the SPY move should
be smaller than DIA's.

A PASS would be a candidate for a paper reading of the DIA record with SPY call quotes (which needs the owner's yes to a quote budget). A LEAN is recorded. A FAIL
closes "DIA signal, SPY option" and says where it lost.
