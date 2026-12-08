# PREREG: the old backtest dates re-scored with NEW-rule results, by coin, A / B / C (8 Dec 2026, ~19:20 AEST, Claude) - written before the re-score

**Owner, 8 Dec:** "do the new rule on old dates" (after: live SOL is losing; M3 helped on new-rule BTC / ETH windows).

## Data and method
- Windows 16 Nov - 4 Dec, four coins, recorded pre-open asks (as `crypto_cap_real_fee_v1.py`); model chances as there (S1-base p1, M2 p2) and the
  frozen M3 (`m3_structure_v1.json`).
- Result = the NEW rule by our proxy (average of the window's last 60 s >= average of the 60 s before the open, Binance 1-second; agreed with 933 of
  936 official new-rule results) instead of the old-rule settlement.
- Limit, written first: those asks were set by traders pricing the OLD rule; this re-score tests the rules under new-rule outcomes, not new-rule prices.
- Rules: A = S1-base + M2 (live form, cap with 1.75c + 3c, ceiling 0.60); B = A + M3; C = M3 alone. Published fee.

## Reading
- Per coin and in total: trades, won, mean a trade, total; Sharpe for the total. Descriptive: nothing changes from it; it informs the owner's SOL
  decision and the 14 Dec read.

## Expected, written first
- The models were built for the new rule, so A does at least as well as on the old-rule results; SOL near its old-rule figure. M3 adds more under the
  new-rule results than under the old.

## RESULT (8 Dec 2026, ~19:35 AEST)
`crypto_newrule_labels_old_dates_v1.py` (train2). 6,964 coin-windows. **The new-rule result differs from the old-rule settlement in only 0.9% of
windows**, so the "old rule" caveat used on several backtests today matters far less than stated: the backtest results are close to new-rule results.
- A now: 566 trades, won 60.1%, +17.5% a trade, total +99.0, Sharpe 14.5. BTC +11.8% (176), ETH +27.7% (88), SOL +24.1% (146), XRP +12.0% (156).
- B + M3: 1,247 trades, won 54.7%, +10.9%, total +136.3 (138% of A), Sharpe 13.2, drop 26.9. BTC +6.2%, ETH +15.9%, SOL +9.8%, XRP +13.6%.
- C M3 alone: 831 trades, won 51.5%, +7.6%, total +63.1, Sharpe 7.4. SOL +1.5% (195), XRP +14.0% (193).
- Reading: (1) SOL under the new-rule results is one of the best coins for the live rule (+24.1% a trade on 146 trades); the live SOL run (4 of 10) is
  most likely bad luck so far. (2) M3 adds 38% to the total at a lower Sharpe (13.2 vs 14.5) and a larger worst drop - on these dates the extra M3
  trades are weaker a trade (unlike 4 - 6 Dec BTC / ETH). By the owner's highest-Sharpe rule, A stays until the 14 Dec read; M3 gains least on SOL.
