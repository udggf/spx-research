# Buy again after a failed busy-hour buy: DIA, QQQ, IWM rows SPY has not shown (written 8 Dec 2026, 14:28 AEST, before any number)

Owner: "All approved" (more trade days), "Go". Shares, free, data on train2, one run (`re_train2_v1.py`, result read-only). Follows the down-side test of today:
on SPY, the hour after a failed busy-hour buy went up +42c before cost (106 rows, seen; not a result). The owner's own record says the same of his trades
(the quick re-entry after a failed call was his best money). This asks it on rows not yet looked at.

## Rule (one main try, two beside)

Fund f, decision minute t in 11:35 ... 14:35. All three known at t:
1. the previous slot (t-60) was busy for f (f's own cut, two-thirds point of its last-60-minute movement on the screening years, as in the other-funds test);
2. the card read on f's rows at t-60 gave net >= 1 point (SPY points fitted without the tested period, no refit on f);
3. f's close at t is below its close at t-59 (that buy is under water).
Then BUY f at the close of t+1, sell at the close of t+61, cents per US$680 of f, 9c cost.

- **Main: DIA.** Beside: QQQ, IWM. SPY is shown for reference only (its rows are seen).
- **The verdict is read on NEW rows only:** (day, minute) pairs where SPY's own failed-buy row did not occur. The funds move together, so a shared row is the SPY row again.
- Periods: 2019-20 and 2022 - 19 Nov 2025 (the fund files start Nov 2018). 2021 and 20 Nov 2025 onward are not read.

## Words (fixed now)

Per fund on its new rows: **TOO FEW** under 40. **CARRIES**: 60 or more, both periods positive after cost, day-unit score >= 2.0. **LEANS**: both periods positive, score >= 1.0.
Otherwise **NO**. Shown without verdict: all rows (new + shared), morning (11:35, 12:35) against afternoon (13:35, 14:35), size of the failed hour, year, trend x VIX,
whether minute t is itself a busy 1-point buy (then the DIA paper record already trades it) and how many trades and days a year are new to that record.
My expectation, written first: a lean at best; the SPY effect sat in two afternoon slots on 47 rows.

If DIA CARRIES: the rule is added as a reading of the DIA paper record's stored rows (no new recorder; own prereg). If not, it is closed with where it lost.

## RESULT (8 Dec 2026, 14:30 AEST, one run, `re_result_v1.json`)

- **DIA NO:** 41 new rows, +4.3c a trade after cost, 66% right, score 0.16; 2019-20 +12.5c (23), 2022-25 -6.2c (18). On the 35 rows it shares with SPY: +52.8c.
- **QQQ TOO FEW:** 39 new rows, -144.1c (38% right). **IWM NO:** 70 new rows, -53.6c, score -1.49 (2019-20 -100c, 2022-25 -10c).
- SPY reference (seen rows): 78, +52.3c, score 1.35.

**Where it lost, and why.** The bounce after a failed buy exists only on SPY's own rows; the funds show it only on the rows they share with SPY.
- On rows SPY did not show, DIA is flat in both halves of the day (morning -6c, afternoon +17c on 18) and negative in 2022 (-20c on 15).
- On QQQ and IWM a failed buy is followed by more falling, in every slot for QQQ and in 2019, 2020, 2024 and 2025 for IWM.
- So the SPY figure was those 78 hours (mostly 2020 and 2022 afternoons), not a general "second try pays" effect. Closed; the reverse on QQQ (sell after a failed buy,
  39 rows) is too few and now seen, and is not taken.
- One counter in the output is empty by construction ("days new to the 1-point record": a re-entry day always has the earlier buy on it) and is not used.
- Stand-alone re-entries would have added about 5 trades a year on DIA at -1c.
