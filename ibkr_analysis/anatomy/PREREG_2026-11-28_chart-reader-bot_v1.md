# PREREG 2026-11-28: give the copy bot a chart reader (100+ candles, candle patterns, levels, gaps, volume) (v1)

Filed 2026-11-28 21:19 AEST (Python zoneinfo clock), before any result. Owner: "yes build it and retest at least hundred of candle out, ability
interpret candle patterns, volume all those". Laptop only. Follows the audit of 28 Nov: the bot's candles match the desk screen to $0.005,
but it read ~10 numbers per chart, mostly the last candle; his notes cite trend (61%), Bollinger (37%), earlier highs / lows and breaks
(23%), gaps / opens (21%), candle patterns (16%).

## The chart reader: per timeframe (1m, 5m, 15m, 1h, 4h, D), from the last 120 finished candles (1m: 150), forming 4h / D as on screen
ATR = mean high-low of the last 20 candles. Pivot = a high (low) that is the highest (lowest) of the 5 candles either side.
1. **Candle patterns** (Nison detector `candle_metrics.py` of the japanese-candlestick skill, default settings, unmodified): signals whose
   last candle is among the last 3 and whose prior-trend context is satisfied: `pat_bull`, `pat_bear` (counts of bullish / bearish
   reversal or continuation signals), `pat_indec` (doji / spinning top / high wave), `pat_window` (+1 rising window, -1 falling).
2. **Earlier levels** (last 100 candles): `to_res` / `to_sup` = distance to the nearest pivot high above / pivot low below, in ATR (10 if none);
   `res_tests` / `sup_tests` = pivots within 0.25 ATR of that level; `brk_up` / `brk_dn` = a close in the last 5 candles crossed the most
   recent earlier pivot high (low).
3. **Swing structure**: `struct` = sign(last pivot low - previous) + sign(last pivot high - previous).
4. **Trend**: `slope100` (least-squares slope x 100 / ATR), `r2_100`, `vs_sma50` ((close - SMA50) / ATR).
5. **Band history**: band position 1 and 5 candles ago; `reclaim_mid` / `lost_mid` (close crossed the 20-candle middle line within the last
   5 candles and is still on that side); `squeeze` (band width / its 100-candle median).
6. **Opens and gaps**: `gap_last` (last candle open - previous close, ATR); `gap_max10` (largest absolute gap in the last 10 candles, signed).
7. **Volume**: `vol_last` (last candle / median of 20), `vol_3` (mean of last 3 / median of 20), `upvol20` (share of volume on up candles, 20).
About 26 inputs per timeframe, ~156 in all. Volume source: hf file before 2018-11-20, moomoo after (same as the candles).

## Tests (models: the v1 logistic `fit`; L2 1.0 for the reader sets, fixed now; L2 0.2 reported beside it)
- **A. Direction, same 470 examples and 10 day-grouped folds** as the candle-shape / v2-rules tests: v1 (60) | reader only | v1 + rules + reader.
  **Pass: held-out agreement >= 68.8%.** (v1 63.8%.)
- **B. Full-screen moments, 3-class Buy / Hold / Sell, leave-one-out** on the 96 of PREREG_2026-11-28_bot-rerun-clarif5-7 (Replay m069-m119 +
  SPX s000-s044, labels as clicked): v1 + rules (kappa +0.238 there) vs v1 + rules + reader. **Pass: kappa >= +0.338.**
- **C. Money (report only):** the B bot's Buy / Sell calls on real option quotes, fixed 60, with random direction under the same calls (10,000).
- Descriptive: the 10 reader inputs that differ most between his buys and sells (470 examples), in plain words.

## Limits stated now
~156 inputs on 470 / 96 examples is a lot: overfitting would show as a lower held-out score, not a higher one. A pass is a lead for the
35 unanswered SPX desk moments, not a result.

## RESULT (2026-11-28 ~21:40 AEST; `chart_reader_bot_v1.py` -> `.out`, inputs of the 96 in `chart_reader_bot_v1_inputs96.csv`)
- A (470, 10 folds): v1 63.8% | reader only 61.9% | v1 + rules + reader 62.1% (L2 0.2: 64.3%). **FAIL** (bar 68.8%).
- B (96 full-screen, 3-class LOO): v1 + rules kappa +0.249 | + reader +0.148 | reader only +0.099. **FAIL** (bar +0.338): more inputs made it worse.
- C: reader bot 80 priced calls, fixed 60 +1.3% a trade, above 94% of random-direction runs (report only).
- Largest buy-vs-sell differences are still the LAST candles: 1m candle colour (+0.60 sd) and 1m band position (+0.38); then 15m below its
  50 average on buys; 4h / D band position and candle colour. No candle-pattern, level or volume input is in the top 10.
Reading: the information is now on the inputs, but ~100-470 labels cannot fit ~226 inputs; the bottleneck is now the number of his calls.

## CORRECTION - NaN-bid fix (28 Nov ~22:15 AEST, bug found by Antigravity: a missing bid now counts as $0; old outputs kept as *.pre_nanfix.out):
Test C reader bot: +1.3% (beats 94% of random) -> -1.1% (82 calls, beats 66%). Verdict unchanged.
