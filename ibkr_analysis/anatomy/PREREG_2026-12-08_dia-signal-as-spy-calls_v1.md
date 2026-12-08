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

## RESULT (8 Dec 2026, 14:34 AEST, one run, `dxc_result_v1.json`, trades in `dxc_trades_v1.csv` on train2)

- **NEW HOURS, 1 point: FAIL by the written bar (score 0.85, LEAN needed 1.0).** 65 SPY calls on 50 days (16.5 a year), +4.88% a trade, 51% win, median +4.3%,
  US$7.6 a contract on a US$246 call. 2019-20 +6.17% (38), 2022-23 +3.05% (27). Years +11.0 / +3.9 / +3.2 / +2.9%.
- Beside (no verdict): shared hours +5.38% (76, score 1.11); all DIA 1-point hours +5.15% (141, score 1.50; 2023 -2.2%); new hours at 2 points -2.87% (32);
  hours on days with no SPY signal at all +2.12% (50; 2022 -2.8%).

**Where it won and lost.**
- Direction is weak on the new hours: SPY rose in 54% of them (64% on shared hours). An up hour paid +37.0%, a down hour cost -32.6%; at 54% that leaves about +5% with wide noise.
- Slots: 11:35 +11.8%, 12:35 +9.3%, 14:35 +9.7%; 13:35 -7.9% (12 trades); 10:35 +1.4%.
- Price: the cheaper half of the calls made +8.6%, the dearer half +1.1% (the same split as on SPY's own signal: +9.0 / +1.8 on shared hours).
- SPY's card is silent on these hours (mean net +0.28), yet SPY shares still made +42.6c before cost against DIA's +49.8c: the DIA reading does carry over to SPY.
  What fails is steadiness: 65 trades at a 51% win rate do not clear a score of 1.0.
- DIA's 2-point hours without SPY are negative (-2.9% on 32): the higher DIA bar does not select better SPY hours, as in the share test.

By the rule above, "DIA signal, SPY call" is closed as a trade of its own on past quotes. The DIA share record continues unchanged.
Recurring description, seen three times now (SPY's own signal, shared hours, new hours): cheaper calls pay and dearer ones do not. No past option rows are left unseen
to test a price rule on, so it can only be written now and read on forward trades.
