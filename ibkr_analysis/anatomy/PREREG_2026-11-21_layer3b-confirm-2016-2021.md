# Layer 3 step 3b - independent check on 2016-2021 (written 21 Nov 2026 BEFORE running; owner: "Sure ... if this pass go to next one")

## Question
Do wide candles on HIGH volume continue more than wide candles on NORMAL volume?

This was the only lean seen in 2022-23:
- 15m +1.6 / +3.4 pts;
- 1h +6.8 / +0.5;
- 4h +14.5 / +8.5.

## Test (identical to PREREG_2026-11-21_layer3b-candle-volume.md, nothing tuned)
- V = body >= 1.3x typical (median of the last 20 periods at that time slot) and volume >= 1.5x normal.
- WN = the same body and normal volume (between 0.7x and 1.5x).
- Outcome: % of cases where price moved in the candle's direction over the next 3 bars.
  - 15m stays within the day.
  - 1h and 4h may run into the next session.
- Day-level Welch t on % continuation, V minus WN.

## Data
- market_data\hf_spy_stock_1m_pre20251103.parquet, SPY 1-minute.
- Converted to New York time, 9:30-16:00 full days only, years 2016-2021.
- Never used in any test before.

## Pass rule (per timeframe; 3 timeframes tested, so t >= 2.4, i.e. 0.05 / 3 one-sided)
- Pooled 2016-2021: V minus WN >= +3 pts with t >= 2.4.
- AND positive in at least 4 of the 6 years.

If any timeframe passes, the "high volume makes a wide candle continue" reading is kept for that timeframe and we move to step 3c.
If none passes, it is recorded as "does not hold".
