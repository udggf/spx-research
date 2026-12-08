# PREREG: the Donchian channel rule of *151 Trading Strategies* (section 3.15), traded as written, both ways (v1)

Written 8 Dec 2026 23:30 AEST, before any number. Owner sent arxiv.org/pdf/1912.04492 = the Spanish edition of Kakushadze & Serur,
*151 Trading Strategies*. The English edition is Book #1 on file (BOOKS_INDEX.md; extracts in BOOKS_L3 / BOOKS_L4). Of its nine extracted
setups, eight were already tested or are outside our rules (pivot point: Layer 4 E1 FAIL; close position in the day's range (IBS): the
exhaustion close of Model V1 and its near-miss / depth tests; announcement days: cycle 41 and later; month-end rebalancing: forward paper;
pairs, same-index fund arbitrage, futures open interest, short volatility: not single SPY options). One was parked and never run because the
book gives no look-back: the Donchian channel (MANUAL_REVIEW_LIST.md row 4.2). This runs it. Standing word: outside ideas are assessed
individually, on their own entries and exits. Label: IDEA / SCREEN on seen years.

## Rule (book p. 55, Eq. 3.66 and the prose under it)
Channel: highest high and lowest low of the previous T bars (the current bar not included). Book version A (reversal): buy at the lower
edge, sell at the upper edge. Book version B (breakout): buy above the upper edge, sell below the lower edge. The book adds that a rise in
volume makes the signal stronger. A and B are opposite trades on the same bar, so one measurement gives both.

## Trade, fixed
SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (holdout guard on), regular-session bars. Signal = a bar CLOSES beyond the edge.
15-minute: T = 10, 20, 55 bars (the channel runs across days). First up-break and first down-break of each day, none after 15:30;
entry at that bar's close, exit at the day's last close.
Daily: T = 5, 10, 20, 55 days. Entry at the signal day's close, exit at the next day's close (the next-day option frame).
Volume version: bar volume above 1.5 x its average (15-minute: the same clock bar over the previous 20 sessions; daily: previous 20 days).
Breakout result = side x move; reversal result = the mirror. Cents per US$680 share (68c = 0.1%), 9c cost a trade, charged on both.

## Reading: 28 cells (12 on 15-minute, 16 daily), each read as breakout and as reversal = 56 tries
PASS: 60+ trades, after cost above zero in each period, day-unit score 2.5+. LEAN: each period above zero, score 1.5+. TOO FEW under 60.
Also reported: all days' next-day move (a long daily trade must beat simply holding), right %, per period.
Expectation written first: 15-minute breakout a little above zero before cost, as the fractal break was (+0.03%), under the bar; daily
"buy the low edge" positive (the known dip-buy) but not clearly above holding; shorts lose.

## Files
`don_train2_v1.py` (one run; refuses if `don_result_v1.json` exists; result read-only; look-ahead check by cutting the data short).

## RESULT (8 Dec 23:30 AEST, one run): 0 PASS, 0 LEAN. 54 NO, 6 TOO FEW, 10 under 20 trades
Count note: the script also printed a "both sides" row per look-back, so 70 rows were read, not the 56 written above; none passes either way.
15-minute, same day, both sides together: breakout -1.9c / -1.5c / -0.4c after cost (T 10 / 20 / 55), i.e. about +7c = +0.01% before cost;
reversal -16c to -18c (-0.025%). Volume surge changes nothing (best row: up-break T55 with surge, 96 trades, +50.8c, 2019-20 -59c, score 1.19).
Daily, next-day exit: buying a close above the T-day high +5c to +15c after cost against +20 / +52 / +27c for simply holding the next day:
worse than holding. Buying a close below the T-day low (book version A) +90c to +185c (+0.13% to +0.27%), but all of it is 2019-20
(+336c to +904c, the March 2020 rebounds); 2022-25 is -18c to -114c. Score about 1.0. Shorting either edge loses.
Mechanism: a bar that closes beyond the channel has already made the move; from that close to the day's end SPY is a coin flip (50-51% right)
and the average is under the 9c cost. The fractal break earlier tonight showed +0.03% because it filled AT the level by a resting stop and
ran with a trailing stop; waiting for the close gives that part away. Fading the edge loses for the same reason every fade lost today.
Closed: Donchian channel as a signal, both versions, with or without volume. Row 4.2 of MANUAL_REVIEW_LIST.md is now answered (list not edited).
