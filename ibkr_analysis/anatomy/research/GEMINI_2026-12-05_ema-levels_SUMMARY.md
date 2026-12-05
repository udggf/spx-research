# EMA levels: what the research says and what we did with it (5 Dec 2026)

Full report: `GEMINI_2026-12-05_ema-levels_FULL.md` (Gemini Deep Research, asked by the owner).

## Main points
- No EMA period is special. 9 / 20 / 50 / 200 and 8 / 20 / 60 / 120 / 250 work as far as people watch them. (Convention, no evidence.)
- The same average is a different thing on each chart: the 5-minute 20 EMA covers about 1.6 hours, the 5-minute 60 EMA about one session, the 5-minute 250 EMA about three sessions.
- An EMA holds in a trend and is ignored in a range. The measure is net move over the sum of candle moves (our `trend` inputs). (Measured.)
- The first touch after a long run on one side holds most often; the second and later touches are all about equal. (One published backtest; Al Brooks' "20 gap bar" is convention.)
- Intraday, VWAP is the anchor institutions execute against; an EMA near VWAP matters more than one far from it. (Convention with some evidence.)
- Fast crossovers lose money intraday after costs. (Measured.) The 200-day rule cuts drawdowns but adds little return. (Measured.)

## Status of each idea here
- **Applied (option-money tree, Amendment 6, before any result):** time on one side of the 20 EMA, wick through it with a close back, 8 minus 250 EMA spread, price against the 1-hour 20 EMA, price against VWAP.
- **Already tested, failed:** plain EMA distance, slope and stack order for SPY's next 15 minutes (learned wick test and combination test, 5 Dec).
- **Not tested as rules of their own (the tree can find them):** H1 first touch after 20 candles above with ADX > 30; H2 EMA and VWAP together in the afternoon; H3 fade midday crosses of the 60 EMA in chop; H4 first touch with a rejection wick; H5 strong high-volume first hour held to the close.
- **Not used:** one-hot time-of-day blocks (minutes left is already an input), ADX (duplicates `trend`), optimising periods.
