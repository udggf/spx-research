# DESCRIPTION (no verdict): busy-hour sell and buy signals by market regime (written 8 Dec 2026 ~08:23 AEST, before any number)

Owner, 8 Dec 2026: "Thats another insigbt the sell ones dont work under certain conditions" (after D3 failed in 2017-18 and the two largest
sell votes were seen to fail in that rising market).

## What is described
D3 (busy hour, card net <= -3, sell) and U2 (busy hour, net >= 2, buy), shares close t+1 to t+61 after 9c, split by a regime known before
the session, labels fixed now:
- TREND: SPY's previous close above / below its 200-day average of closes.
- FEAR: VIX previous close above / below 20.
Four periods: 2017-18, 2019-20, 2022-23, 2 Jan 2024 - 19 Nov 2025 (2021 and 20 Nov 2025 on closed). Daily closes: `spy_daily_to2023.csv` to
2023; for 2024-25 the 16:00 close of the minute bars (200-day average from bars alone, so no adjusted / unadjusted mix). VIX: `R.daily`
to 2023; 2024-25 FEAR split left out if no VIX file covers it.

## Why no verdict
The idea comes from seeing 2017-18 fail, and all four periods have been read for D3. Any split found here is a hypothesis; only new days
(a forward record) or a year not yet read can test it. Nothing is tuned: two labels, both fixed above.

## What follows
If the sell side is positive in one regime in all periods that have trades there: a sell-side form "D3 only in that regime" is written as
its own prereg and goes to the forward paper record beside U2 (puts priced at real quotes first, on file to 2023).
