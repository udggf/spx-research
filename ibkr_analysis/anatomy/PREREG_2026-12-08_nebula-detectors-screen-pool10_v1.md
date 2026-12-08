# PREREG: public "Nebula v3" detectors screened on SPY, both sides, put side first (pool 10, v1)

Written 8 Dec 2026 22:54 AEST, before any number. Owner sent github.com/TraderOracle/TradingView after "We keep trying putones maybe screen more".
Source read: "Nebula v3.pine" (build 30) and its README. It is a 1-minute NQ chart indicator made of standard price / volume detectors. Our 58
measures do not hold these as written (wave flip, two-step RSI snap-back, trampoline, 9-count, squeeze turn, volume-spike add, divergence,
their points total), so this is a new screen, not a repeat of pool 9. The source code is not copied into this repository; the rules are re-coded.
Label: IDEA / SCREEN on seen years. A PASS is a lead for a second, separately filed step; it is not a rule and changes nothing in Model V1.

## Detectors (14, each with a SELL and a BUY side, parameters as in the source)
wave (Tidal Wave flip), ultimate (watch within 35 bars then RSI(32) trigger), strong (wave flip within 3 bars after an ultimate), trampoline
(close outside Bollinger 20/2 with RSI 14 at 72+ / 25-, then break of the prior bar), nine (9-count), engulf (engulfing after a 50-bar extreme),
squeeze (squeeze momentum turn), shark (RSI 14 outside its own 30-bar 2 SD band), wick (2.5 SD band wick rejection), vodka (volume spike + energy
ratio + triple WMA, with the wave), divergence (RSI 14 pivots 5 / 5, 5-60 bars apart, seen 5 bars late), early (vector candle after a fractal
break), conf5 / conf7 (points total 5+ / 7+ against the running wave; first bar).
Declared changes: (1) the squeeze rule's fixed "5 points" is an NQ price; here 0.02% of price. (2) vector candles re-coded from the public
description (volume 2x the prior 10-bar mean, or the largest spread x volume of the prior 10). (3) indicators run on regular-session bars only,
continuous across days inside each period; first 300 bars of a period dropped.

## Trade, fixed
SPY, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (holdout guard on). Bars: 1-minute, and 5-minute built from them. A detector firing on a bar
that closes at minute m, 10:30 <= m <= 14:55, is traded at the close of the next 1-minute bar and closed 60 minutes later; no new trade of the
same detector while one is open. Cents per US$680 share (68c = 0.1%), 9c cost. Read on all hours and on busy hours (last-60-minute movement
above the 2/3 cut for that minute, cut from 2019-20 and 2022-23 days).

## Reading: 14 x 2 sides x 2 bar sizes x 2 hour sets = 112 tries
PASS: 60+ trades, after cost above zero in each period, day-unit score 2.5+. LEAN: above zero in each period, score 1.5+. TOO FEW: under 60.
With 112 tries about one PASS is expected by chance, so a PASS goes to step 2 (trades outside the filed parts' hours, years, other grids).
Controls: a hindsight detector (fires before the worst tenth of hours) must PASS on the sell side or the run is void; random times are reported.
Expectation written first: no PASS that survives step 2; the reversal detectors lose on the sell side in busy hours.

## Files
`neb_train2_v1.py` (one run; refuses if `neb_result_v1.json` exists; result read-only).

## RESULT (8 Dec 22:56 AEST, one run): 1 PASS of 112, 0 LEAN, 111 NO. Run valid (hindsight control PASS, score 64; random times -9c = cost only)
PASS: "early" SELL on 5-minute bars in busy hours: 387 trades (about 49 a year), sold after cost +51.5c (+0.076%), 55% right, score 2.66;
periods +66.4 / +65.1 / +39.2c. It is a red high-volume 5-minute candle within three bars of a close below the last swing low: selling
WITH a break, not a reversal. Same detector: all hours +7.4c (score 1.19), 1-minute bars -2.9c in busy hours.
Everything else NO. Mechanism: the reversal detectors (9-count, squeeze turn, divergence, wick, engulfing, points total, ultimate, wave) make
about minus the cost on either side and worse in busy hours (points total 7+ sell on 1-minute -39.7c; divergence sell 5-minute -61.9c):
in a busy hour the move goes on, so fading it loses. Baseline: every busy 5-minute time sold -7.1c, bought -10.9c.
One PASS in 112 tries is what chance gives. Step 2 (own file): outside the filed RSI-down hours, years, chance, parameter neighbours.
