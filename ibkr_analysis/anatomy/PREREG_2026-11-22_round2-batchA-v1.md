# Round 2 batch A - calendar, VIX and Davey daily rules on SPY (written 22 Nov 2026 BEFORE running; owner "sure")
Source: Antigravity research\books2\BOOKS2_L4_setups.md methods 4B.1, 4B.2, 4B.3, 4B.7, 4B.37, 4B.39 (numbers from the papers / book).
4B.38 (Davey intraday fades) goes to the A100 range sheet: its dollar stops and ranges are for euro futures.

## Data
- SPY daily, ext\spy_daily.csv, 2016-2023 (2024-25 locked).
- Dividend fix: SPY goes ex-dividend on the 3rd Friday of Mar / Jun / Sep / Dec. Prices before each such day are back-adjusted by 0.40%
  (SPY's usual quarterly dividend: an approximation, within about +/-0.1%).
- VIX close: VIX_History.csv.
- Event dates: market_data\hf_gemini\us_events_2018_2024.csv. It has no PPI, so CPI + NFP only, 2018-2023.
- Cost: 2 x ($0.0035 + $0.001) per share per round trip.

## Measure
- Per trade, one position at a time: excess = side x (trade return - days held x that year's average SPY day) - cost.
- t over trades.

## PASS (8 hypotheses)
- excess > 0 in DESIGN 2016-19 and CONFIRM 2020-23;
- pooled t >= 2.50 (one-sided 0.05 / 8);
- excess > 0 in >= 5 of the 8 years (H4: >= 4 of 6, and its DESIGN is 2018-19);
- >= 20 trades in each half, else "too rare".

## Hypotheses
- **H1 Turn of the month (McConnell & Xu):** buy the close of the 2nd-to-last trading day of the month, sell the close of the 3rd
  trading day of the next month.
- **H2 OpEx week (Stivers & Sun):** buy the close of the last trading day before the expiry week, sell the close of the expiry day
  (3rd Friday, or the trading day before it if it is a holiday).
- **H3 OpEx minus the week after:** per month, the OpEx-week return minus the next 5 trading days' return. Claim > 0. Drift cancels;
  cost x 2.
- **H4 Macro days (Savor & Wilson):** buy the close before each CPI or NFP day, sell that day's close. Days that are also FOMC rate
  days are dropped (FOMC was tested before).
- **H5 VIX extreme, 5 days (Giot):** VIX close >= the 90th percentile of the previous 504 trading days -> buy the close, hold 5 days.
- **H6 VIX extreme, 20 days:** the same signal, hold 20 days.
- **H7 Davey 48-bar breakout:**
  - Signal: close = highest close of 48 days AND RSI(30) > 50 -> long; lowest close AND RSI(30) < 50 -> short.
  - Cooldown: 5 days after a losing trade, 20 after a winner.
  - Entry at the next open. The book leaves the exits open (Y, Z multipliers), so this tests the SIGNAL: hold 20 days, exit at the
    open.
- **H8 Davey 2-bar benchmark:**
  - Two lower closes -> long at the next open; two higher closes -> short at the next open.
  - Stop and reverse on the opposite signal. Stop 0.75 x ATR(14) from entry (the value most used in his walk-forward table).
  - Checked on the daily high / low, filled at the stop or at a worse open. After a stop: flat until the next signal.
- **[info, not gated]:** H2 on non-quarterly months only (no dividend in the window); H8 without the stop; H4 split CPI / NFP;
  H7 at 5 and 10 days.
