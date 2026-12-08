# PREREG: buying against the bigger trend - skip it? (8 Dec 2026, ~19:45 AEST, Claude) - written before any trade is split by these trends

**Owner, 8 Dec:** "No breakdown by coin we need to address the buying against trend issue".

## Known before the test
- Against the last 1 - 15 minutes, the models' trades did BETTER (still-falling bounce buys +24.9%; bounce in a steady fall +19.2%). The bigger trend
  (60 minutes, 4 hours, the 15-minute candle structure) has not been used to split the trades.

## Trades and results
- The 574 live-rule trades, 16 Nov - 4 Dec, recorded asks, published fee; results scored BOTH ways: actual settlement and the new-rule proxy (the two
  differ in 0.9% of windows). All coins together (no coin split, owner's word).

## "Against the trend" (fixed now)
- T1: the side bought is against the last 60 minutes' move (r60m), with |r60m| >= 20 bp.
- T2: against the last 4 hours' move (r240m), with |r240m| >= 40 bp.
- T3: against the 15-minute candle structure: for an Up buy, at least 2 of the last 3 fifteen-minute candles made lower lows AND at least 2 lower highs
  (mirror for a Down buy) - from M3's inputs.
- T4: against both T1 and T2.
For each: (a) trades against vs with; (b) skip the against trades, scored by the loss-cut bar (Sharpe +1.0, total >= 90%, drop no larger, two of three
weeks, 95% of random skips); (c) stake 0.5 on against trades and 1.5 on with-trend trades (equal average stake), Sharpe +1.0 and total >= 90%.

## Reading
- A pass goes to the 14 Dec forward read unchanged; nothing changes in the pilot without the owner. If none passes, the answer for the owner is
  what the against-trend trades earned, plainly.

## Expected, written first
- The models' edge is mostly bought against short moves; against the bigger trend may be weaker. Chance one rule passes ~25%.
