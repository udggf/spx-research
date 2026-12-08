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
