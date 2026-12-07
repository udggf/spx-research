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

## RESULT (8 Dec 2026 ~08:26 AEST, one run, `hbr_result_v1.json`): description, no verdict
Busy-hour SELL (D3), shares after cost, four periods in order 2017-18 / 2019-20 / 2022-23 / 2024-25:
- SPY above its 200-day average: +18.3c (35) / +49.3c (92) / +56.3c (39) / +35.8c (73). Positive in all four. 239 trades.
- VIX at or under 20: +51.3c (36) / +30.2c (47) / +36.7c (35) / +37.6c (63). Positive in all four. 181 trades.
- Both (above 200-day AND VIX <= 20): +54.6c (31) / +34.3c (45) / +36.7c (35) / +40.6c (62). 173 trades, 57% right. The steadiest cell.
- SPY below its 200-day average: -49.6c (25) / +132.3c (40) / +55.1c (102) / +139.5c (9). VIX above 20: -101.8c (24) / +98.8c / +61.7c / +79.1c.
  The whole 2017-18 failure sits here: 2018's fear days (Feb and Q4 2018), where a sell after a busy hour met a sharp bounce. In 2020 and
  2022 the same regime paid most. So the fear regime is large but not reliable; the calm regime is smaller and steady.
- Correction to what was said before this run: the sell side did NOT fail because the market was rising. In the calm uptrend it worked.
  It failed in 2018's panic regime. (2017 itself: 4 trades, -203c, too few to read.)
Busy-hour BUY (U2): positive in every regime cell and period (above 200-day +101 / +73 / +53 / +9c; below +39 / +158 / +42 / +35c;
VIX > 20 +55 / +119 / +42 / +30c). The buy side does not need a regime rule.
- Hypothesis for the forward record (not a tested result; every period here was already read): "sell after a busy hour only when the
  previous VIX close is at or under 20 and SPY is above its 200-day average", about 18 trades a year.
- Next: that form as single puts at real quotes (to 2023, description of the payoff), then recorded forward beside U2.
