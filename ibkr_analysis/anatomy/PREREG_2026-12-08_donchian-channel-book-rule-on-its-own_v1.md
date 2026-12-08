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
