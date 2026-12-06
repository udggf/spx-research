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

## Amendment 1 (6 Dec 2026, before any run; owner's refinement this morning and the Qwen audit)
Owner: "i like to sell as i head for take profit but i may hold other times say if no sign of more than 2 opposing action candle at a row and
making lower low" / "two opposite candle or 1 big bullish engulfing for puts". Added (1m bars, decided at a bar's close, sold at the next open):
- Reversal sign at bar j: bars j-1 and j both closed against the position (green for a put, red for a call), or bar j is the big engulfing
  against the position defined for XE.
- XR (shown): OWN, or earlier at the first reversal sign after entry.
- XBR (co-primary): OWN, or earlier at the first reversal sign after the trade has been in profit at a bar that reached the outer band in its
  favour (the XB condition arms it; it then holds until a reversal sign). This is the closest coding of his description.
- Pass rule for XB and XBR each: mean paired difference above 0, day-clustered bound above 0 at 1.25% (two primaries), above 0 in 2019 and 2020.
Audit fixes (Qwen): early exits counted only when the exit minute is strictly before OWN's; the engulfing warm-up starts at j >= 20; the
trade set is checked against the stored training rate at c_A (trades per session within 1% of `rate_at_cA` = 2.405).

## Amendment 2 (6 Dec 2026, before any result was read; the first run's output was not opened and is overwritten)
Owner: "thats for takeprofit, for entered in loss or similar maybe 3 check the wick of those as well cause after 3m it starts dropping".
- XW (shown): OWN, or earlier at the close of bar j when (a) the trade is in profit at j (1m close beyond the entry in its favour) and a
  reversal sign shows (two opposing candles in a row, or the big engulfing against), or (b) it is not in profit and bars j-2, j-1, j are three
  "solid" opposing candles in a row (closed against the position, with the wick toward the trade, i.e. the upper wick of a green candle for a
  put and the lower wick of a red candle for a call, smaller than the body), or the big engulfing against. Sold at the next open.
- The wick definition is Claude's working reading, to be confirmed by the owner. XB and XBR stay the primaries.

## Result (6 Dec 2026 ~11:45 AEST; `fr_exit_v1.py`, `fr_out/exit_2019_2020.json`; audits Qwen RUN x3, Kimi RUN): neither primary passes
1,200 arm A trades on 442 of 499 days (2.405 a session, equal to the calibrated rate; OWN reproduces the book exactly). OWN mean -0.69 bp.
Paired difference against OWN (bp; day-clustered 2.5% bound; 2019 / 2020):
- XB band profit-take (primary): +0.65 (-0.06; 1.25% bound -0.15), 2019 -0.30, 2020 +1.66. Exits early on 51% of trades, hold 3.5 vs 6.9 min. Book -0.03 bp. FAIL (bound, 2019).
- XBR band then reversal sign (primary): +0.02 (1.25% bound -0.49). FAIL.
- Shown: XE big engulfing +0.00; XBE +0.57 (-0.17); XR two opposing candles -0.17 (-0.68); XW profit / loss split with the wick check +0.07 (-0.45).
Reading: taking profit at the band is the only exit that moves the book materially (from -0.69 to -0.03 bp a trade) and it is not shown on both
years; holding past the band for a reversal sign gives the gain back. No exit turns these entries positive: the entries carry no direction.
