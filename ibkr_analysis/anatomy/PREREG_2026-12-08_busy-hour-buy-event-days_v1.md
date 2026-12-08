# PREREG: busy-hour buy on jobs-report, CPI and Fed days (v1)

Written 8 Dec 2026 12:41 AEST (02:41 UTC), before any number. Owner, 8 Dec: "Should we try to avoid job reports" (after one DIA trade on 3 Feb 2023, a jobs day, lost 560c).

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
