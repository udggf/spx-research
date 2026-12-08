# PREREG: the SqueezeMetrics dark pool index (DIX) as a next-day signal for SPY (v1)

Written 9 Dec 2026 00:16 AEST, before any number. Own idea while the owner sleeps (his word: "feel free to test them"). The data has been on
hand since November (inventory row 48: "never tested"); the GEX column of the same file was used and failed as a direction signal. Free.
Label: IDEA / SCREEN on seen years.

## Idea
DIX = the share of off-exchange (dark pool) volume in S&P 500 stocks that is marked short, which its publisher reads as market makers
filling BUYERS. The publisher's claim: high DIX is followed by higher returns (shown by them at one to three months). Here: does it say
anything at the horizon we trade, the next day?

## Trade, fixed
DIX of day D-1 is published after that day's close. Rank = its position among the previous 250 kept DIX values (strictly earlier; days
the holdout guard removes are dropped from the file at load, with the price column, before anything else). HIGH = top third, LOW = bottom third.
SPY from the regular-session minute bars, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025, guard on. On day D: (a) 09:31 open to the close of D;
(b) 09:31 open of D to the close of D+1. HIGH = long, LOW = short. Cents per US$680 (68c = 0.1%), 9c cost. The first day of each period is skipped.

## Reading: 2 signals x 2 holds = 4 tries
PASS: 60+ trades, after cost above zero in each period, day-unit score 2.5+, AND the signal days beat all other days (signed) by 2 standard
errors: a long that only collects SPY's ordinary rise does not count. LEAN: each period above zero, score 1.5+, above other days. Else NO.
Also shown: the middle third, and each year.
Expectation written first: HIGH long positive but not above other days by 2 se at one day; LOW short loses.

## Files
`dix_train2_v1.py` (one run; refuses if `dix_result_v1.json` exists; result read-only).

## RESULT (9 Dec 00:17 AEST, one run): 2 LEAN (both the HIGH long), 2 NO (the LOW short)
2,055 days: HIGH 739, MID 674, LOW 642 (the "early" bars begin in late 2016, so a few 2016 days are in).
HIGH long, 09:31 open to the close: +43.7c after cost (+0.064%), 57% right, periods +17 / +71 / +40c, score 1.65; all other days
-24.6c (-0.036%); HIGH above other days by 2.19 standard errors. Years: 2016 -109, 2017 +35, 2018 +81, 2019 +56, 2020 +53, 2022 -38,
2023 +50, 2024 +8, 2025 +158c.
HIGH long, open to the next day's close: +93.4c (+0.137%), score 2.34, periods +53 / +224 / +36c; other days -3.4c; z 2.02.
LOW short: +6.6c (score 0.29) same day, -50.4c to the next close: no. MID days long: -24.6c / -37.6c.
Reading: a LEAN, under the 2.5 bar. What is unusual is that SPY's whole open-to-close rise in these years sits on the HIGH third of days.
Open questions before it means anything (step 2, written next, before any further number): is HIGH DIX just "yesterday was a down day"
(the dip-buy already in Model V1)? Does it hold on 2012-2016, which this run did not touch? Does it survive other windows and cuts?
Caution: the file is the publisher's history as downloaded; whether past values were ever revised is not known.
