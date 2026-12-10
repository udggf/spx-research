# PREREG: scorecard blend and candle model on SOL / XRP - the independent sample (7 Dec 2026, ~14:42 AEST, Claude) - written before any SOL / XRP row is scored with them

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

## RESULT (7 Dec 2026, ~14:50 AEST): M2 SCORECARD BLEND PASSES BOTH LINES; the candle model fails
Both rebuilt models gave the walk-forward's own BTC / ETH chances exactly (largest difference 0.0). 3,482 SOL / XRP windows, actual settlements,
recorded asks, fee 0.07 p (1 - p); "published fee" = 0.05 BTC, 0.01 other coins.
- **SOL + XRP, margin 0.03**
  - S1-base: 259 trades, 58.7% won, +11.8% a trade (t 2.00); weeks +3.4% / +29.0% / +3.1%; logloss 0.68840.
  - M2 scorecard blend: 164 trades, 60.4% won at ask 0.494, **+17.7% a trade (t 2.36)**; SOL +16.3% (77), XRP +19.0% (87); weeks +11.1% / +27.4% /
    +19.3%; logloss 0.68828; published fee +21.3%.
  - S1-candle: 265 trades, 56.6% won, +8.7% (t 1.47); weeks +7.9% / +25.3% / -9.3%; logloss 0.68862 (worse than S1-base here).
- **Four coins, margin 0.03**
  - S1-base: 500 trades (27.6 a day), +11.2% (t 2.65); counting each window once +7.7% (t 1.62).
  - M2: 277 trades (15.3 a day), 61.4% won, **+18.2% (t 3.21); each window once +12.2% (t 1.97)**; published fee +21.2% (t 3.63).
  - S1-candle: 531 trades, +11.0%; each window once +6.4% (t 1.39).
- **By the rule:** M2 passes (a) (164 trades >= 80, +17.7% >= +4% and >= +11.8%) and (b) (+18.2% is 7 points above +11.2%; by-window t 1.97 >= 1.5).
  S1-candle fails (a) and (b). **M2 replaces S1-base in the dry run's order rule; S1-base stays logged on every row.**
- **Against what was written first:** M2 expected +8 to +15% on SOL / XRP, came in above (+17.7%); candle expected about equal, came in lower.
- **Cautions, as they are:**
  - M2's return does not rise with the margin the way S1-base's does. SOL + XRP: margin 0.04 83 trades +7.6% (t 0.69), 0.05 35 trades -2.3%;
    four coins 0.05: 56 trades +11.7% (t 0.89). Its chances are pulled toward the mechanical chance, so few trades clear 4c and those samples are small;
    the pass rests on the margin written as deciding (0.03), and margin 0.02 agrees (+13.4%, 272 trades).
  - About half the trades of S1-base (15 a day against 28), so less money turned over a day at the same stake.
  - Still old-rule windows (16 Nov - 4 Dec) with the new-rule outcome equal to the actual settlement on about 99%; the forward windows decide.
- **Next:** M2 forward snapshot (trained 2023 - 6 Dec 2026, as the S1-base snapshot) into the dry-run order rule after a parity check of the live
  inputs and chance; the forward real-ask read scores M2 and S1-base side by side from the recorded rows (both chances and both books are on every row).

## Addition (7 Dec 2026, ~14:50 AEST): M2's tested trades at larger fills, the exact order rule, and the snapshot checks (descriptive, no new decision)
- `crypto_realask_m2_fills_v1.py`, four coins, margin 0.03, 277 trades, median $11 on offer at the best ask:
  - best ask +18.2% (t 3.21); $10 fill +17.4%; $50 fill +14.2% (t 2.59); $100 fill +11.4% (t 2.12). Published fee: +21.2% / +20.3% / +16.9% / +13.9%.
  - Exact order-path rule (cap from the largest fee, rounded down, ceiling 0.60): 269 trades (14.8 a day), 61.0% won at 0.499, +17.9% (t 3.09),
    each window once +12.0% (t 1.91). By coin: BTC +17.2% (71), ETH +24.5% (36), SOL +15.5% (76), XRP +18.0% (86).
- Forward snapshot (`crypto_newrule_m2_snapshot_v1.py`, 275,698 training rows to 6 Dec): the live module `newrule_m2.py` gives the research formula's
  chance exactly (20,000 rows, difference 0.0); live inputs against the tested inputs on 476 windows of 1 - 4 Dec, four coins: difference 0.0.

## Addition (7 Dec 2026, ~15:20 AEST): independent review, owner's test is total profit - the swap to M2 ALONE is withdrawn
- `REVIEW_2026-12-07_m2-scorecard-blend-independent_v1.md`: the result reproduces, no leakage; but in total S1-base made +55.9 units against M2's +50.5
  at the best ask (level at $50 fills, M2 ahead at $100), and the trades M2 drops made +26.0 units. The rule above judged profit per trade.
- The dry run's order rule becomes "either model clears" (`PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md`), which keeps both groups.
