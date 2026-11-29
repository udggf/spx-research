# Brief for an outside factor analysis (3 November 2026)

For another assistant the owner asks to analyse the factor table. The task: find which simple conditions on SPY's
1-minute bars predict SPY's move over the next 15 to 60 minutes, robustly, so they can be traded as same-day option
setups. Read this whole page first; the last section lists what not to do.

## The file

The owner makes it on the laptop (nothing is sent anywhere by the bot):

    .venv\Scripts\python tools\factor_lab.py --spec config\bench-measure.yaml --export D:\0dte\factors.csv --with-iv

One row per minute of each **development night** (170 US sessions, 3 November 2025 to 9 July 2026), from the
owner's entry start to the no-new-entries time. **The 79 later nights (July to October 2026) are sealed and are not
in the file: never ask for them.** They are the owner's one final out-of-sample look.

| Column | Meaning |
|---|---|
| `night`, `time_et` | the session (ET date) and the minute's end, New York time |
| `set` | `discovery` (the first 50 nights) or `check` (the other 120) |
| `spy` | SPY's price at the minute's end (the bid-ask midpoint) |
| 39 factor columns | `1` holds, `0` does not, blank not known yet (the indicator is warming up); definitions below |
| `move_5m` ... `move_60m` | SPY's move in USD from this minute to 5, 15, 30, 60 minutes later: **the target, the future** |
| `atm_iv` | implied volatility (annualized) of the at-the-money option, the call's and put's average |
| `atm_iv_change_15m` | `atm_iv` now less 15 minutes ago |
| `skew_2_strikes` | the put's IV two strikes below the money less the call's IV two strikes above |

Prices are from Databento (SPY's quotes, and OPRA's for the options, one quote a minute), regular hours only.

## The factors (settings in `agent/factors.yaml`; the code in `core/factors.py`)

All are worked out from bars at or before the minute (no lookahead). 1-minute bars unless said otherwise.

- `bb_above_upper` / `bb_below_lower`: the close beyond the Bollinger band (20 bars, 2 standard deviations).
- `rsi_high` / `rsi_low`: RSI(6), moomoo's formula, above 80 / below 20. `rsi_rising` / `rsi_falling`: against 5 bars ago.
- `macd_above_signal` / `macd_below_signal`: MACD (12, 26, 9) line against its signal. `macd_hist_rising` / `_falling`.
- `ma_fast_above_slow` / `ma_fast_below_slow`: 10-bar average against the 50-bar. `ma_converging` / `ma_diverging`:
  their gap against 10 bars ago.
- `trend_15m_up` / `_down`, `trend_1h_up` / `_down`: support and resistance on 15-minute and 1-hour candles from the
  09:30 open: up once a candle closes above the last confirmed swing high, down once one closes below the last swing low.
- `adx_strong` / `adx_weak`: ADX(14) on 15-minute candles, 25 or more / below 20.
- `vol_rising` / `vol_falling`: NATR(14) against 10 bars ago.
- `daily_rsi_low` / `daily_rsi_high`: the previous days' RSI(6) below 30 / above 70. `daily_below_band` /
  `daily_above_band`: yesterday's close beyond the daily Bollinger band (20 days, 2). `prev_day_up` / `prev_day_down`.
- `above_open` / `below_open`: SPY against today's 09:30 open. `above_prev_close` / `below_prev_close`: against yesterday's close.
- `hour_10` ... `hour_14`: the hour the minute ends in.
- `bull_candle` / `bear_candle`: the last bar is a hammer or bullish engulfing / a shooting star or bearish engulfing.

## What is known already

The bot's own lab (discovery on the first 50 nights, check on the other 120) found one strong effect: **SPY below
today's open (or yesterday's close) tends to rise over the next 30 minutes**, about +0.5 USD against the average move,
t about 5 on the check nights; the mirror (above the open, falling) is weaker. Many "pairs" it found are this one
effect with a second factor that adds nothing. Earlier tests found simple breakouts and band reversals without a trend
filter worthless. The owner trades with about US$1,000 of test capital; a same-day option trade costs roughly
US$0.03 to 0.05 a share in commissions and spread, so a usable edge must move SPY clearly more than that over the hold.

## What the owner wants back

1. A ranked list of conditions, **one to three factors each** (from the columns above), with: the direction (SPY up
   or down), the horizon, the average excess move, its t value **with nights as the unit**, the number of nights it
   holds on, and the same measures on the `check` set, found on `discovery` only.
2. Whether `atm_iv`, its change and the skew add anything beyond the 39 factors (for example: does the below-the-open
   effect differ when IV is high or low?).
3. How often each condition fires (minutes and nights): a condition that fires on a few nights a year is not useful,
   however strong (idle money could earn 5% a year in the bank).
4. Anything new must be stated exactly (formula, every number) and causal, so it can be added to the library.

## How to keep it honest (please do not skip)

- **Nights, not minutes, are the unit.** Minutes in one night overlap and move together; average within each night,
  then test across nights.
- **Discover on `discovery`, confirm on `check`.** Choose conditions and numbers on discovery only; report check as it
  comes. Do not tune on check.
- **Many tests make some look strong by luck.** Report how many conditions were tried; expect 1 in 20 at |t| >= 2 by
  chance.
- **Subtract the drift and mind the time of day.** Compare against the average move at the same times of day, so a
  rising market or a time-of-day pattern does not pass as an edge.
- **The `move_*` columns are the future.** Never use them, or `set`, as inputs.
- Results go back to the owner, who pastes the winners into the bench as `factor_combo` setups (names from the factor
  columns), screens them (`tools/signal_screen.py`, against random trades) and benches them with real option prices.
