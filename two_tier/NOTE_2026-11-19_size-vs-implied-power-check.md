# Size-vs-implied (open item b): power check (19 Nov 2026 ~21:45 AEST), owner "go"

Rule: a pass/fail test runs only if expected t >= bar + 0.3. Item b = forecast the 1-5 day SPY move size (HAR RV, VIX,
GEX) and compare with the 1-5 DTE ATM straddle's implied move; buy when forecast >> implied, sell defined-risk when <<.
No new numbers opened for this note: inputs are already-published figures.

- Layer 1 measure: R = |move to expiry| / straddle - 1 regressed on ln(forecast / implied). Slope t ~ rho * sqrt(n).
- n: ~1,000 days per DTE 2018-2023 (seller note: 927-1,028), validation 2022-2023 ~400-500 days. The five DTEs share
  the same SPY path (overlapping holds), so pooling them adds little independent information.
- Bar: 5 DTE cells -> two-sided 5% Bonferroni t ~2.6; run bar 2.9. Validation needs rho >= 2.9 / sqrt(500) ~ 0.13.
- Plausible rho: our own 0DTE version of this exact idea (Z1 VRP cheapness, PREREG_2026-11-19_layer1-size-vs-straddle.md)
  measured b +0.015, t +0.3 on ~1,000 days -> rho ~ 0.01, and it reversed in 2022-2023 (t -2.1). VIX's 0.43 rank corr with
  next-day |move| is the part the straddle already prices.
- Layer 2 would also have to clear costs of ~3-5% of premium a round trip ($0.01 + $0.65 a leg on a $3-6 straddle),
  against a per-trade SD of ~80% of premium (seller note).
- Expected t at rho 0.05 (generous): ~1.1 validation, ~1.6 discovery. Below 2.9 -> NOT run as a pass/fail test.
- The locked 2024-2025 SPY data would give ~500 days: expected t ~1.1 at rho 0.05, so spending the lock on it is not
  worth it either. Only a long forward record could judge it.
