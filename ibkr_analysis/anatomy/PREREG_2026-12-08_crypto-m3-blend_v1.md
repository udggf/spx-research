# PREREG: M3 blended into one chance, instead of a third vote (8 Dec 2026, ~20:10 AEST, Claude) - written before the blend is scored

**Owner, 8 Dec:** "How is m3 blend doing it" (M3 as a third vote doubled the trades and lowered Sharpe on 19 days; held up on 3 new-rule days).

## Rules (fixed now)
- D1: one chance = the average in log-odds of S1-base, M2 and M3 (equal weights); the live form on that one chance (cap = floor((side chance - 1.75c
  - 3c) x 100) / 100, at most 0.60; buy when the ask <= cap).
- D2: S1-base and M2 as now (either clears), but each model's chance is first averaged in log-odds with M3 (two blended chances, live form on each).
- Compared with A (now) and B (third vote).

## Data
- (i) 16 Nov - 4 Dec, four coins, recorded asks, results by the new rule (proxy) and by the actual settlement (they differ in 0.9% of windows).
- (ii) 4 - 6 Dec new-rule BTC / ETH windows at the last pre-open BUY print (as `crypto_m3_newrule_dec4_6_v1.py`).

## Reading
- Trades, won, mean a trade, total, Sharpe (i), t (ii). A blend is PUT TO THE 14 DEC READ as the M3 candidate (in place of B) if on (i) its Sharpe is at least
  A's and its total at least 90% of A's, and on (ii) its mean a trade is not below A's by more than 5 points. Otherwise B stays the candidate.

## Expected, written first
- D1 trades less than A (an average pulls chances toward each other), higher quality a trade; D2 between A and B. Chance a blend meets the line ~35%.
