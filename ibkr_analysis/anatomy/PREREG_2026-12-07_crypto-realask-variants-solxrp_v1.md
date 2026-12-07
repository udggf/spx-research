# PREREG: scorecard blend and candle model on SOL / XRP - the independent sample (7 Dec 2026, ~04:42 AEST, Claude) - written before any SOL / XRP row is scored with them

**Owner, 7 Dec:** "Go". Follows `PREREG_2026-12-07_crypto-realask-variants_v1.md` (BTC / ETH: both candidates better than S1-base, each missed one line).

## Data and models
- The 3,482 SOL / XRP windows already built (`realask_solxrp_rows_v1.parquet`: inputs from the unchanged panel code, recorded t0-5 s books, ACTUAL
  settlements). S1-base's result on them is known (+11.8% at margin 0.03, 259 trades); the two candidates have never been run on them.
- S1-candle: the 22 inputs + 15 candle-shape inputs (`crypto_newrule_extra_v2.candle`, unchanged, from SOL / XRP 1-minute candles), November and
  December walk-forward models trained on BTC / ETH only, as the walk-forward made them.
- M2 scorecard blend: as `crypto_newrule_mech_v1.py` (mechanical chance from the head start as the starting point, a depth-4 model and a depth-1
  scorecard on top, half-and-half in log-odds), November and December models, BTC / ETH training only.
- Check before scoring: each rebuilt model must give the walk-forward's own BTC / ETH chances (difference below 1e-5), or the run stops.

## Rule and reading
- Same rule: buy the likelier side at the recorded ask if p_side >= ask + fee + margin (fee 0.07 p (1 - p)); actual settlement. Margin 0.03 decides;
  0.02 / 0.04 / 0.05, coins, weeks and the published-fee return are shown.
- A candidate goes into the dry run's order rule in place of S1-base only if BOTH hold:
  (a) SOL + XRP at margin 0.03: at least 80 trades, mean at least +4% a trade, and not below S1-base's SOL + XRP mean (+11.8%);
  (b) four coins together at margin 0.03: mean at least 2 points above S1-base's four-coin mean (+11.2%), counting each window once t at least 1.5.
- If both candidates pass: the one with the higher by-window t on four coins. If neither: S1-base stays in the order rule; the candidates are scored
  on the forward windows afterwards from the recorded inputs (no deployment needed).

## Expected, written first
- M2: same direction, fewer trades, about +8 to +15% on SOL / XRP; candle: about equal to S1-base. Chance that one passes both lines: about 35%.
