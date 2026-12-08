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

## RESULT (8 Dec 2026, ~20:25 AEST): no blend becomes the M3 candidate; B (third vote) stays
`crypto_m3_blend_v1.py` (train2).
- (i) 16 Nov - 4 Dec, new-rule results: A 566 trades, +17.5%, total +99.0, Sharpe 14.5 | B 1,247, +10.9%, +136.3, 13.2 | D1 one blended chance 248,
  won 56.9%, +14.9%, +37.0, Sharpe 10.1, worst day -6.6, drop 10.0 | D2 413, +8.6%, +35.6, 7.8. (Actual settlement: the same order.)
- (ii) 4 - 6 Dec new-rule BTC / ETH: A 88, +15.9%, t 1.35 | B 115, +16.1%, t 1.55 | D1 35 trades, won 74.3%, +51.7% a trade, total +18.09, t 2.89 |
  D2 44, +20.8%.
- By the written line: D1 and D2 fail on (i) (Sharpe and total well below A). D1's 3-day result is striking (35 trades, 74% won) but the 19 days say
  it trades too little to keep the profit. Against what was written first: D1 trades much less than expected (248 vs 566).
- Reading: blending pulls the three chances together, so only windows where all three agree clear the price: fewer trades, smaller worst days, but a
  third of the profit. For the owner's goal (Sharpe and total) the current two-model rule is still best on 19 days; B stays the M3 candidate for the
  14 Dec read, and D1 is shown beside it there (its 3-day strength needs a forward check).
