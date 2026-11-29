# Layer 5 + 8 - owner's reversal rule as a costed trade, SPY shares and MES (written 22 Nov 2026 BEFORE running; owner "Go")

## Signal and entry
- Owner's rule on 15m candles (as in layer4F.py). Bullish = buy, bearish = sell short.
- Entry: (i) the signal candle's close, or (ii) the next minute's open.
- No signal is taken in the day's last 15-minute candle.

## Exits (1-minute path after entry; book rules with numbers only)
- T30 / T60 / T90: time exits after 30 / 60 / 90 minutes. TCL: exit at the 16:00 close.
- STOP90: stop just beyond the signal candle's extreme (low for a buy, high for a sell), filled at the stop; otherwise exit after
  90 minutes (Coulling / Shannon structural stop; compared with T90 = Sinclair's "no stop" view).
- TRAIL: Shannon trailing stop.
  - Starts at the signal candle's extreme.
  - Raised to each new frozen 15m swing low confirmed after entry (lowered to each new swing high for a sell).
  - Exit at the stop or at 16:00.
- GETAWAY: Crabel's clock. If the trade is not in profit 10 minutes after entry, exit then; otherwise hold to 90 minutes.

## Costs and result
- SPY shares: 2 x ($0.0035 commission + $0.001 slippage) per share, as bp of price.
- MES: 0.71 bp round trip.
- Result per trade in bp of notional after costs.

## Choosing and confirming
- DESIGN 2016-2019: choose the single best (entry, exit) pair by mean net result on SPY-share costs, out of 2 x 7 = 14.
- CONFIRM 2020-2023 for that pair only. PASS needs all of:
  - mean net > 0 with day-level t >= 2;
  - above the 95th percentile of the placebo;
  - still > 0 at 2x costs;
  - positive in >= 3 of 4 years.
- MES is reported beside SPY for the same pair.
- Placebo: 200 draws. Each trade is moved to a random day of the same period, at the same minute and direction, with the same
  exit rule.
- Reported: win rate, average win and loss, profit factor, maximum drawdown (sum of bp), trades per month.
- 2024-2025 stays locked.
