# Engulfing (吞没) - does it do what the book says? (written 21 Nov 2026 BEFORE running; owner: "Yes")

## Definition (approved by the owner's eye; engulfing_v2.py; Nison chapter extracts ch. 4 + ch. 15)
- Two candles of opposite colour.
- The 2nd real body completely engulfs the 1st (2nd body high > 1st body high AND 2nd body low < 1st body low).
- BULLISH (BE) only if the frozen Layer 1 state of that timeframe, at the 1st candle, is DOWN.
- BEARISH (SE) only if it is UP.
- Volume (ch. 15): "+" = the 2nd candle has heavier relative volume than the 1st (time-of-day adjusted, step 3a).
- Timeframes 1m, 15m, 1h, 4h, daily.

## Data
- SPY 1-minute 2016-01-04 .. 2023-12-29, one source: market_data\hf_spy_stock_1m_pre20251103.parquet.
  It is identical to the 2022-23 file used so far: closes equal, volume ratio 1.000.
- DESIGN = 2016-2019 (used to choose). CONFIRM = 2020-2023 (looked at once).
- 2022-23 engulfing outcomes have NOT been looked at before. 2024 onward stays locked.

## Outcome
- Price change from the engulfing candle's close over the next 1, 3 and 6 candles of the same timeframe.
  - 1m and 15m stay inside the day.
  - 1h, 4h and daily may run into the next session.
- "Right" = moved in the engulfing direction (up for BE, down for SE). Zero = half.
- The verdict uses 3 candles.
- Baseline: the share of ALL candles of that timeframe and period followed by an up (for BE) or down (for SE) move over
  the same horizon. This removes SPY's upward drift.
- Edge = % right minus baseline, BE and SE pooled (each case against its own direction's baseline).

## Claims tested
- C1 (book: reversal pattern): engulfing edge > 0.
- C2 (ch. 15: heavier 2nd volume = more significant): % right with "+" minus % right without "+".
- C3 (information only, ch. 4: the trend is required): edge of the engulfing shape WITHOUT the required trend.

## Choosing and confirming
- DESIGN 2016-2019: a timeframe is SELECTED for a claim if the difference is >= +3 points with day-level t >= 2.
- CONFIRM 2020-2023, selected timeframes only:
  - same difference >= +3 points;
  - t >= 2.33 (one-sided 0.05 / 5 timeframes);
  - positive in at least 3 of the 4 years.
- A claim holds only if it is confirmed. If no timeframe is selected on DESIGN, the claim fails without a confirmation look.

This describes the pattern; it is not a trading test (no costs, entries or stops).
