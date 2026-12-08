# PREREG: a 1-minute / 5-minute scorecard on the crypto trades, built like the SPY hourly card (8 Dec 2026, ~10:45 AEST, Claude) - written before any data is read

**Owner, 8 Dec:** "1m 5m as part of scorecard backtest scorecard idea it worked in spx spy". The SPY hourly card (`HANDOVER_2026-12-07_hourly-card-step4_v1.md`):
votes read from the market's own bars (RSI turn, Bollinger turn, contraction breakout, solid candle, hourly turn, heavy volume), added with fixed points.

## What is known before the test
- The live pilot's M2 model is already a scorecard blend; its inputs include 1-, 5-, 15- and 60-minute moves, RSI and volume ratios (as numbers,
  not as the card's turn / band / breakout votes). The 574 trades (16 Nov - 4 Dec): HOLD +76.2, Sharpe 12.0, worst day -13.4, drop 18.5.
- None of the votes below has been computed on crypto before.

## Data
- Binance 1-second files on train2 (`~/mm/crypto1s/{coin}/{day}.parquet`: ts, high, low, volume; price = (high + low) / 2). Bars are aligned to END
  at the decision time (5 s before each window opens), so every vote uses only seconds before the decision.
- Label for building the points: the new rule's result by our proxy (average price of the window's last 60 s >= average of its first 60 s), which
  agreed with the official result in 933 of 936 markets.
- Build: BTC and ETH, every 15-minute window of 2025 (points fitted here). Check: BTC and ETH, Jan - Oct 2026 (not fitted). Not used: 2021 - 2022
  (reserved), 2024 (sealed), Nov - Dec 2026 except the 574 trades.

## The votes (each +1 Up, -1 Down, 0 none), fixed now
1. RSI turn (5-minute bars, RSI 14): the previous bar's RSI below 30 and this bar's higher: +1; above 70 and lower: -1.
2. Bollinger turn (5-minute bars, 20 bars, 2 standard deviations): the previous close outside the band and this close back inside: +1 from below, -1 from above.
3. Contraction breakout: the last 60 minutes' range in the lowest fifth of the coin's 60-minute ranges over the previous 24 hours, and the last
   5-minute close above the high of the 55 minutes before it: +1; below their low: -1.
4. Solid 5-minute candle: body at least 70% of the bar's range: the body's sign.
5. Hour turn: the last 60 minutes moved the opposite way to the 60 minutes before: the last 60 minutes' sign.
6. Heavy volume: the last 5-minute bar's volume at least twice the average of the 12 before it: the bar's sign.
7. 1-minute run: the last three 1-minute bars all moved the same way: that way.

## Points and score
- Points = a logistic regression of the label on the seven votes, fitted on the build year, rounded to 0.1 (as the SPY card's fixed points).
- Score S = sum of points x votes. For a trade, s = S if it bought Up, -S if Down. T = the 80th percentile of |S| over build windows with S != 0.
- Reported first: the card's hit rate on the check months (Jan - Oct 2026) when |S| >= T, and the share of windows it acts on. If that hit rate is
  at or below 50.5%, the card is recorded as having no direction information, and C1 / C2 are still scored and reported.

## Rules on the 574 trades
- C1: skip a trade when the card disagrees strongly (s <= -T).
- C2: stake 1.5 when the card agrees strongly (s >= T), 0.5 when it disagrees strongly, else 1; rescaled to an average stake of 1.

## Reading
- C1 by the loss-cut bar used today: Sharpe at least 1.0 above HOLD's; total at least 90% of HOLD's; worst drop no larger; better in two of three
  weeks; beats 95% of 2,000 random skips of the same size. C2: Sharpe at least 1.0 above HOLD's at equal average stake, total at least 90%, two of
  three weeks. A pass goes to the 14 Dec forward read; nothing in the pilot changes without the owner.

## Expected, written first
- The 15-minute direction is hard to call; the card's check-month hit rate 50 - 52%. The models already hold most of what the votes say. Chance C1 or
  C2 passes ~10%.
