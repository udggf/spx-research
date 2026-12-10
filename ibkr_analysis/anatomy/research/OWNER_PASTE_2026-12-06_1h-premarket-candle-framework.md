# Owner paste, 6 Dec 2026: "1-Hour Pre-Market Candlestick Trading Framework" (saved as given in substance; claim status added)

Source: pasted by the owner into the 0DTE session, 6 Dec 2026, no author named. Summary of its rules:
- Bias: the 09:00 ET 1-hour candle (pre-market) closes green -> longs only that day; red -> shorts only. Claimed mechanism: hourly candle colours persist.
- Trade only 09:30-11:00 ET, on 1-minute charts. Three entry types: (1) first 5-minute range break, then retest with rejection wicks; (2) "one candle rule": in an
  uptrend, retest of the highest down-close candle; (3) previous-day high (bullish bias): retest of PDH with lower wicks and a bullish close.
- Stops at structure (back inside the 5-minute range / below the down-close candle / below the low of day); targets HOD, LOD or round numbers; only take trades
  offering >= 2R. Three case studies (about 1.7R, 2.5R, 2.1R, risks about $1,600-2,200).

Claim status (Claude, 6 Dec 2026):
- "The 09:00 candle close, evaluated before the 09:30 open": INCONSISTENT as written. A 09:00-10:00 candle closes at 10:00, after the window opens. Tested as
  readable at 09:30: the 08:00-09:00 candle and the 09:00-09:30 part; and the full 09:00-10:00 candle for 10:00-11:00 (`PREREG_2026-12-06_premarket-candle-bias_v1.md`).
- "Hourly candle colours persist": FALSE on SPY 2019-2025 (51.5% same colour next hour). Bias rule: FALSE (49.9-51.0% right). See the prereg RESULT.
- "A 1-year backtest shows positive expectancy": UNVERIFIED (no data or method given). "A 3-year learning curve": opinion.
- Case studies: anecdotes (three winning trades), not evidence of an edge.
- Nearest earlier tests: early-morning entries with the move since 09:31 (-6.4% a trade as same-day options, 2022-23); fast-morning continuation; the release-day
  follow test; v3.2 by time of day (09:40-10:00 skill +0.8 bp). The pre-market candle itself was never tested.
