# PREREG 6 Dec 2026: the owner's profit-taking exits on the full read's trades (screen, 2019-2020 only)

Written before any number below is computed. Owner, 6 Dec (Replay Fifteen case r01): "if i am already on profit and start heading to danger
zone like more oversold or really bottom band i usually sell to be safe" and "just had to exit 4m or 5m when the big bullish engulfing came".

## Trades
Arm A of the full read (engine `fr_engine_train2_v1.py` 059c7ca342e2c470, unchanged): clarity cut c_A = 0.67 from `fr_out/calib.json`, the
engine's own candidates (`cands.parquet`) and book rules, on 2019-01-01 to 2020-12-31 only. 2021 and 2022-2025 are not read.

## Exits compared (each trade, same entry at the open after the decision minute)
- OWN: the engine's exit (5m close past the stop, opposing-zone close back, 15 minutes, opposite signal, last bar).
- XB (primary): OWN, or earlier at the close of the first 1m bar after entry where the trade is in profit (1m close beyond the entry price in
  the trade's direction) and the bar reaches the outer Bollinger band in the trade's favour (low <= lower band for a put, high >= upper band
  for a call; band 20, 2 on 1m closes up to and including that bar); sold at the next minute's open.
- XE (shown): OWN, or earlier at the close of the first 1m bar after entry that is a big engulfing against the position (colour against the
  trade, body covers the previous bar's body, body >= 1.5 x the mean body of the 20 bars before it); sold at the next open.
- XBE (shown): the earlier of XB and XE.
- Outcome: SPY move in the trade's direction, entry open to exit open (bp). No option pricing.

## Reading (decided now)
- Paired per trade: XB minus OWN. XB is worth carrying forward only if the mean difference is above 0 with a day-clustered 2.5% bound
  above 0 and is above 0 in 2019 and in 2020. Shown: XE and XBE the same way, the share of trades that exit early, the mean hold, the
  results of early exits vs the trades' OWN results, calls vs puts.
- This is a screen on the years used to set the cut-off; a pass leads to a plan for forward days, never to 2022-2025.
- Expected, written first: XB slightly above OWN (it banks some of the moves OWN gives back), not significant; XE about zero, as the 5m
  engulfing exit was on T and N6 (5 Dec).
