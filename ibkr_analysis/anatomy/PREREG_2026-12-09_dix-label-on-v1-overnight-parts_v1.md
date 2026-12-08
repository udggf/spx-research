# PREREG: DIX HIGH / other as a label on Model V1's overnight signal days (parts 1-3), shares (v1)

Written 9 Dec 2026 07:39 AEST, before any number. Named next in the cycle log; owner: "Go". Own file; nothing in Model V1 is changed.

## What is read
Signal days as filed: F1 (SPY rows of `~/dipq/plan.json`), setup 1 (`setup1_call_result_v1.json` signal_days), exhaustion close
(`ecr_result_v1.json` trade_list). Union of the three, kept days only (holdout guard), inside the SPY minute-bar periods
2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025. Move = SPY close of the signal day to the close of the next session, cents per US$680,
no cost taken (both sides pay the same). Label, known at the signal day's close: the DIX of the day BEFORE the signal day (the signal
day's own DIX is published in the evening, after the 16:01 entry) in the top third of its previous 250 kept values = HIGH.

## Power, said first
These signals are rare (about 20 days a year). With roughly 50-70 days on each side and a next-day spread of about 1%, the gap must be
around 0.4% (270c) or more to reach 2 standard errors. A smaller true difference will read SAME. So SAME here means "not shown", not "no effect".

## Reading (1 try, the union; each part shown beside it)
DIFFERENT: gap of 2 standard errors, 30+ days on each side. Otherwise SAME. Expectation written first: SAME.

## Files
`dxv_train2_v1.py` (one run; refuses if `dxv_result_v1.json` exists; result read-only).

## RESULT (9 Dec 07:39 AEST, one run): SAME (not shown; low power as said first)
184 signal days in the union (65 HIGH, 119 OTHER). Close to next close, SPY shares, no cost: HIGH +0.488% (58% up), OTHER +0.557%
(66% up); gap -0.27 standard errors. F1: HIGH +0.40% (38 days) against +0.70% (70 days), z -0.86. Exhaustion close: HIGH +0.67% (31)
against +0.29% (48), z 1.09. Setup 1: 5 HIGH days, too few. All days for reference: HIGH +0.076%, OTHER +0.032% close to close.
Mechanism: the overnight signals are already days of heavy selling into the close; their bounce (+0.5%) is seven times the size of the
DIX effect (+0.04% over other days), and it shows on both kinds of day. DIX adds nothing visible on top, and the parts point opposite ways.
Nothing in Model V1 changes. The DIX line stands as: a small all-day share lean on HIGH days, break-even on same-day calls, no label value
on the signals we hold.
