# PREREG: the buy limit with each coin's real fee (8 Dec 2026, ~11:30 AEST, Claude) - written before any variant is scored

**Owner, 8 Dec:** "Go" (to: set each coin's limit using its real fee, chosen by Sharpe). Earlier: pick the variant with the highest Sharpe.

## Known before the test
- The live rule and every backtest take the fee as 0.07 x p x (1 - p) on all coins (1.75c at 0.50). The exchange charges 0.05 on BTC and 0.01 on
  ETH / SOL / XRP (checked against the wallet to the cent on 8 Dec). So on ETH / SOL / XRP the rule asks for about 4.5c of edge, not 3c.
- Today 7 of 32 skipped decisions missed by 1c. The 574-trade set (assumed fee, 3c): +76.2, Sharpe 12.0. Re-costed at the published fee on 7 Dec:
  +13.7% a trade on the earlier 500-trade set. Variants with the real fee IN THE RULE have not been scored.

## Data and rule (as `crypto_exit_trades_v1.py`: all windows 16 Nov - 4 Dec, four coins, recorded asks, actual results)
- Each model (S1-base, M2) clears when its side chance - ask - fee(ask) >= margin; order when at least one clears and they do not clear opposite
  sides; buy at the recorded ask. Every variant is SCORED at the published fee (what is really paid).
- R0: fee 0.07 in the rule, margin 0.03 (the live rule). R1: the published fee in the rule, margin 0.03. R2: the published fee in the rule, margin 0.02.

## Reading
- Trades, won, mean a trade, total, Sharpe (daily, as before), worst day, worst drop, weeks, by coin.
- R1 or R2 is PROPOSED to the owner for the live rule only if its Sharpe is above R0's (scored the same way), its total is higher, and it is no
  worse than R0 in at least two of the three weeks. If both qualify, the higher Sharpe. Nothing in the pilot changes without the owner, and a
  change would be read again on the forward rows.

## Expected, written first
- R1 adds trades on ETH / SOL / XRP with 3 - 4.5c of edge; they earn less a trade. Total up, Sharpe about the same. Chance R1 qualifies ~40%;
  R2 ~25%.

## RESULT (8 Dec 2026, ~11:45 AEST): NEITHER QUALIFIES - keep the live rule (R0); the extra trades lose money
`crypto_cap_real_fee_v1.py` (train2). Check: the fee-0.07 rule reproduces 574 trades and +76.2. All scored at the published fee:
- R0 (live rule): 574 trades, won 59.4%, +16.0% a trade, total +91.6, Sharpe 13.7, worst day -12.9, drop 17.7, weeks [25.1, 48.2, 18.2].
  By coin: BTC +9.0% (180), ETH +25.2% (88), SOL +22.3% (148), XRP +12.7% (158).
- R1 (real fee in the rule, 3c): 1,062 trades, won 54.6%, +5.8%, total +61.6, Sharpe 6.3, worst day -19.3, drop 29.6. BTC -1.2%.
- R2 (real fee, 2c): 1,666 trades, won 54.4%, +4.4%, total +73.5, Sharpe 7.0, drop 32.1.
- The 488 trades R1 adds: won 49.0%, -6.1% a trade, total -29.9.
- Against what was written first: worse than expected (total DOWN, not up). Reading: the trades that sit between 3c and 4.5c of model edge lose
  money; the models' chances are too high there, and the over-stated fee in the rule works as a needed extra margin. The 1c near misses are
  trades the rule is right to skip. At the real fee the live rule earns +16.0% a trade in this backtest (Sharpe 13.7).
  **Next:** resting a cheaper buy order before the open (books at -20 s and -3.5 / -2.5 / -1.5 s are recorded): how often it would fill, and what it
  does to the result, with the rule written before the books are read.
