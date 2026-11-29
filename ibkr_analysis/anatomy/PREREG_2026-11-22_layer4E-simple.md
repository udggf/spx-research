# Layer 4 group E - simple quantitative setups (written 22 Nov 2026 BEFORE running; owner: auto while asleep)

## E1 Pivot-point setup (4.1, levels 2.1)
- Levels from the previous day: C = (H + L + Close) / 3, R = 2C - L, S = 2C - H.
- Bullish state: C < close < R. Bearish state: S < close < C.
- Timeframes: 15m and 1h candles. Outcome: direction over the next 6 candles (15m same day) minus the drift baseline.
- Selection:
  - DESIGN 2016-2019: edge >= +3 points, day-level t >= 2.
  - CONFIRM 2020-2023: edge >= +3, t >= z(0.05 / number selected), positive in >= 3 of 4 years.

## E2 FOMC pre-announcement drift (4.31 leg 1, Lucca & Moench via Sinclair)
- Trade: long SPY from the close 2 trading days before each SCHEDULED FOMC rate decision until 14:00 on the decision day.
- Dates: market_data\hf_gemini\us_events_2018_2024.csv, FOMC_RATE rows with unscheduled = 0.
- Comparison: the same window shape (close of day t-2 to 14:00 of day t) on all non-FOMC days.
- Only 2018-2023 has dates (48 meetings), too few to split, so it is ONE pre-stated test on all of 2018-2023:
  - FOMC-window mean minus non-FOMC mean > 0 with t >= 2;
  - FOMC mean positive in >= 4 of 6 years.

## Not built (book gives no number for SPY) -> manual review
- 4.2 Donchian (no lookback T given).
- 4.3 IBS on a single ETF (book gives only cross-sectional deciles).
- 4.31 leg 2 (short VIX futures / options after the release): instrument layer.
