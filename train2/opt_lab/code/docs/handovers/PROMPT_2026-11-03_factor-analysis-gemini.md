# Factor analysis of SPY same-day option signals: task for an outside assistant

You are given `factors.csv` (attached). Please analyse it as described below and send back the shortlist in
section 10. Read the whole page first; the rules at the end matter as much as the topics.

## The data

- One row per minute of 170 US trading sessions ("development nights", 3 November 2025 to 9 July 2026), during the
  trading window only. A later 79 sessions are sealed for a final test and are deliberately not included: do not ask
  for them.
- `night`, `time_et`: the session date and the minute's end (New York time).
- `set`: `discovery` (the first 50 nights) or `check` (the other 120).
- `spy`: SPY's price at that minute (bid-ask midpoint).
- 39 factor columns: `1` = holds, `0` = does not, blank = not known yet. All use data at or before that minute only.
  - `bb_above_upper` / `bb_below_lower`: 1-minute close beyond the Bollinger band (20 bars, 2 standard deviations)
  - `rsi_high` / `rsi_low`: RSI(6), moomoo formula, above 80 / below 20; `rsi_rising` / `rsi_falling`: vs 5 bars ago
  - `macd_above_signal` / `macd_below_signal`: MACD(12,26,9) line vs signal; `macd_hist_rising` / `macd_hist_falling`
  - `ma_fast_above_slow` / `ma_fast_below_slow`: 10-bar vs 50-bar average; `ma_converging` / `ma_diverging`: their gap vs 10 bars ago
  - `trend_15m_up/down`, `trend_1h_up/down`: support and resistance on 15-minute and 1-hour candles (up after a close
    above the last swing high, down after a close below the last swing low)
  - `adx_strong` (ADX(14) on 15-minute candles >= 25) / `adx_weak` (< 20)
  - `vol_rising` / `vol_falling`: NATR(14) vs 10 bars ago
  - `daily_rsi_low` (previous days' RSI(6) < 30) / `daily_rsi_high` (> 70); `daily_below_band` / `daily_above_band`
    (yesterday's close beyond the daily Bollinger band, 20 days, 2); `prev_day_up` / `prev_day_down`
  - `above_open` / `below_open`: vs today's 09:30 open; `above_prev_close` / `below_prev_close`: vs yesterday's close
  - `hour_10` ... `hour_14`: the hour the minute ends in
  - `bull_candle` (hammer or bullish engulfing) / `bear_candle` (shooting star or bearish engulfing) on the last bar
- `move_5m`, `move_15m`, `move_30m`, `move_60m`: SPY's move in USD from this minute to 5/15/30/60 minutes later.
  **This is the target (the future).**
- `atm_iv`: implied volatility of the at-the-money option (call and put average); `atm_iv_change_15m`: vs 15 minutes
  ago; `skew_2_strikes`: put IV two strikes below the money minus call IV two strikes above.

## The topics

1. **Single factors.** Each of the 39 factors at 5, 15, 30 and 60 minutes ahead: direction, average move against
   the drift (the average of all minutes), t value with nights as the unit, number of nights it holds on.
2. **Combinations of 2-3 factors** that predict better than single ones. Find them on `discovery` only, confirm on
   `check`. Say how many combinations were tried.
3. **The "below today's open -> SPY rises" effect.** Is it real? Check it by month, weekday, time of day, and on
   big-move vs quiet days. Does the mirror (above the open -> SPY falls) work too? How big is the move compared with
   option trading costs of about US$0.03-0.05 per share?
4. **Implied volatility.** Do `atm_iv`, `atm_iv_change_15m` and `skew_2_strikes` predict SPY's move on their own? Do
   they strengthen or weaken other factors (for example, below-open when IV is high vs low)?
5. **Trend confirmation.** Do the 15-minute and 1-hour trend factors add to a signal? Is "the majority agrees"
   better than "all must agree"?
6. **Time of day.** Which hours work best for each signal? Could a time-of-day pattern fake an edge?
7. **Daily context.** Do yesterday's direction, the daily RSI and the daily Bollinger band change the intraday
   signals? (For reference: on 20 years of S&P 500 data, after daily RSI(6) <= 30 the next day rose about 60% of the
   time, against 53% on any day.)
8. **Frequency.** How often each condition fires: signals per month (21 sessions) and the longest stretch with none.
   A rare condition is not useful: idle money could earn 5% a year in the bank.
9. **More trades vs better trades.** Is the move per signal smaller when a condition fires many times a day?
10. **What to send back:** a ranked shortlist of 3-5 conditions, each with the exact factor names (from the column
    headers), the direction (SPY up = calls, down = puts), the holding time, the discovery and check results
    (average move, t, nights), and how often it fires. Anything new must have an exact formula and use no future data.

## Rules (please follow them)

- **Nights, not minutes, are the unit.** Minutes in one session overlap: average within each night, then test
  across nights.
- **Discover on `discovery`, confirm on `check`.** Do not tune anything on `check`.
- **Many tests make some look strong by luck:** expect about 1 in 20 at |t| >= 2 by chance; report how many you tried.
- **Subtract the drift and compare with the same times of day,** so a rising market or a daily pattern is not taken
  for an edge.
- **Never use `move_*` or `set` as inputs.**
- Keep the answer in plain English with tables; the reader's first language is not English.
