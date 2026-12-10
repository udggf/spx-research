# PREREG: busy-hour buy on jobs-report, CPI and Fed days (v1)

Written 8 Dec 2026 12:40 AEST (02:40 UTC), before any number. Owner, 8 Dec: "Should we try to avoid job reports" (after one DIA trade on 3 Feb 2023, a jobs day, lost 560c).

## Question
Do the busy-hour buys do worse on scheduled-event days than on other days? One trade cannot say; the whole record can.

## Data
The trades already filed in `xf_trades_v1.csv`: SPY and DIA, busy hours, net >= 1 point (and >= 2), 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 19 Nov 2025, shares after 9c. No new data, no kept-back year.
Calendar: the one part 3 uses (`ecrk_train2_v1.py`: BLS jobs and CPI release dates 2016-2020, scheduled Fed days, and the macro file for 2021-2025). Day kinds: JOBS, CPI, FED (decision day), OTHER.

## Reading, per kind (1 point, the larger sample; 2 points beside)
- AVOID: at least 20 trades of that kind in each fund, and their after-cost mean is below zero in both SPY and DIA and in both periods pooled per fund.
- WORSE BUT PAYS: mean below the OTHER days in both funds, yet above zero.
- NO DIFFERENCE: otherwise. TOO FEW: fewer than 20 trades of that kind in a fund.
Whatever the word, the frozen rules are not changed. An AVOID becomes a flag recorded beside the forward records and is judged there.

## Also reported
Trades and days per kind, right %, the 10:35 slot apart (the jobs and CPI reports come out at 08:30, so the first slot is the nearest), and the day after each kind.

## Files
`ev_train2_v1.py` (one run; refuses if `ev_result_v1.json` exists; result read-only).

---

## RESULT (run once, 8 Dec 2026 12:40 AEST / 02:40 UTC; `ev_result_v1.json`, read-only on train2)

**Every kind: TOO FEW** (fewer than 20 trades of the kind in a fund). The busy-hour buy rarely fires on event days at all. What the few trades show, 1 point, after cost:
- JOBS days: SPY 10 trades on 9 days, -206c, 3 of 10 right (2019-20: 5 trades -196c; 2022-25: 5 trades -216c). DIA 9 trades on 6 days, +22c, 5 of 9 right.
- CPI days: SPY 17 trades, +94c; DIA 16 trades, +238c, 13 of 16 right. No sign of harm; if anything better than other days.
- FED days: SPY 9 trades, -11c (median +129c, 7 of 9 right); DIA 14 trades, -12c (median +87c, 10 of 14 right). Most trades win, a few large losses around the 14:00 decision pull the mean to zero.
- OTHER days: SPY 253 trades, +81c (score 3.86); DIA 239 trades, +79c (score 2.67).

**Why / what it means.**
- Jobs days are the only kind that looks bad, and only in SPY: wrong 7 times in 10, in both periods. Ten trades cannot carry a rule, and DIA on the same kind of day is flat, not bad.
- Removing the event days would not change the picture: the OTHER days alone hold the whole edge in both funds. The event days are 36 of 289 SPY trades.
- The mechanism that would make jobs days different is plausible (the 08:30 report sets a one-way day and a dip keeps going), but this record cannot confirm it.

Status: no rule change. A jobs-day flag is worth recording beside the forward records (about 12 days a year), to be read at their verdicts.
