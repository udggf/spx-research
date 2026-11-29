# Layer 4 group A - candle patterns in context (written 22 Nov 2026 BEFORE running; owner: "you can perform auto when I sleep")

## Setup (Nison ch. 4-8 patterns as frozen in nison_patterns.py; context per Nison ch. 9, 10, 12, 13, 15 + owner caution rule)
- Timeframes: 15m, 1h, 4h, daily. SPY 2016-2023, one source.
- Pattern = any frozen Nison pattern with a direction.
  - Bullish codes: HAM, IH+, BE, PRC, MS, DJS_B, HAR_B, HX_B, TWB, BH_B, CA_B, DD, DJ_S, TS_B, 3WS.
  - Bearish codes: HM+, SE, DCC, ES, DJS_T, SS, HAR_S, HX_S, TWT, BH_S, CA_S, GD, DJ_N, TS_T, UG2C, 3BC.
  - Continuation patterns (windows, three methods, separating lines) are excluded here; they are not reversal setups.
  - The trend context is already part of each pattern.
- AT A LEVEL (ch. 10 / 12 / 13: patterns matter at support / resistance):
  - the pattern's last candle LOW (bullish) / HIGH (bearish) is within 0.1 x ATR(14) of that timeframe (the same [op] "near"
    default as the recorder) of an active frozen Layer 2 level known at that time.
  - Levels: PDH / PDL / PDC, ORH / ORL (intraday, from 10:00), PWH / PWL, PMH / PML, daily and weekly POC / VAH / VAL, and
    swing levels of the same and higher timeframes (active from confirmation until a close of their timeframe beyond them).
- WITH VOLUME (ch. 15):
  - two- / three-candle patterns: the last candle has heavier relative volume than the first;
  - single-candle patterns: relative volume >= 1.5 (spike).
  - Relative volume = frozen step 3a.
- CONFIRMED (owner's caution rule): within 3 candles, a close beyond the pattern's opposite extreme (bullish: close above the
  pattern's highest high). 15m stays within the day.
- CLUSTER (ch. 10): at least 2 different patterns of the same direction completing within the last 3 candles, both at a level.

## Variants compared (per timeframe; bullish and bearish pooled with their own direction)
- a. pattern alone (comparison);
- b. at a level;
- c. at a level + volume;
- d. at a level + volume + confirmed (entry = the confirming candle's close);
- e. cluster at a level.

## Outcome (from the entry candle's close; for d, the confirming candle)
- Direction over the next 3 / 6 / 12 candles of the same timeframe (15m within the day).
- "Edge" = % in the expected direction minus SPY's drift baseline for that direction, timeframe and years, as in the engulfing test.
- The verdict horizon is 6 candles. 3 and 12 are information only.
- Also reported: share of cases reaching +1 ATR(14) in the expected direction before -1 ATR (information).

## Choosing and confirming
- DESIGN 2016-2019: a (timeframe, variant b-e) is selected if edge >= +3 points with day-level t >= 2 AND it beats variant a on
  the same timeframe by >= 2 points.
- CONFIRM 2020-2023, selected combinations only:
  - edge >= +3;
  - t >= z(0.05 / number selected), one-sided;
  - positive in >= 3 of 4 years.
- 2024-2025 stays locked. Nothing is tuned.
