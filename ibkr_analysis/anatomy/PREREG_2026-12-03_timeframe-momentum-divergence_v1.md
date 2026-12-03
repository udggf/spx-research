# PREREG: lower-timeframe momentum against the higher timeframe as a reversal sign (3 Dec 2026, before any run)

Owner: momentum on the lower timeframe running opposite to the higher timeframe (1 minute against the hour, 15 minutes against the day) may mark reversals. Claude (A-line). Nearest earlier test: the candle lead-lag test of 27 Nov (`PREREG_2026-11-27_timeframe-lead-lag_v1.md`, 0 of 12): candles, not momentum. No model fitted; SPY, allowed dates only; decisions every 5 minutes.

**Momentum** = return over the window divided by the day's volatility unit scaled to that window (prior 14-day mean daily range over the prior close, times the square root of window minutes over 390).
- **Pair A, 1 minute against the hour:** higher = the last 120 minutes of the day (decisions from 11:30); lower = the last 5 minutes. Outcome: the next 60 minutes.
- **Pair B, 15 minutes against the day:** higher = the 5 days to the previous close; lower = the last 45 minutes (decisions 10:15 - 15:00). Outcome: decision to the close.

**Groups**, among moments where the higher timeframe has momentum (|z| at least 1): **against** = the lower timeframe opposite with |z| at least 1.5; **with or quiet** = the rest. Outcome signed by the higher timeframe's direction (positive = its trend continued), cents of SPY scaled to $680.
**Pass, each pair:** on 2022-2024 the "against" group continues less than the rest (D below zero), weekly bootstrap one-sided p at most 0.025 (0.05 / 2), the same sign on 2019-2020. 2025 reported apart. A pass is a reversal SIGN, not yet a trade.

## RESULT (21:00 AEST 3 Dec 2026): NO PASS for both pairs
- Pair A (1 minute against the hour, next 60 minutes): "against" continued MORE than the rest in every period (2022-2024 +15.4 against +5.6; 2019-2020 -10.6 against -26.1; 2025 +139.8 against +27.0). Only 45 moments on 32 days in 2022-2024.
- Pair B (15 minutes against the day, to the close): 2022-2024 -66.5 +- 110.5 against -13.3 (p 0.30); 2019-2020 the other way (+15.3 against -71.1). Errors far larger than the differences.
- Momentum divergence between timeframes, as defined, is no reversal sign on SPY.
