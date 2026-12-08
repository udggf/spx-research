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
