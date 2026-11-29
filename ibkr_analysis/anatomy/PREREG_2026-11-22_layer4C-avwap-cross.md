# Layer 4 group C - Shannon AVWAP cross purchase / short sale (4.20) (written 22 Nov 2026 BEFORE running; owner asleep, auto)

## Rule (Shannon, as extracted; exact parts only)
- Context: daily Stage 2 for longs (previous day's close > its rising 50-day SMA AND frozen Layer 1 daily state up). Stage 4 for
  shorts is the mirror.
- Swing:
  - Long: a confirmed frozen Layer 1 swing HIGH on the trading timeframe (15m or 1h) starts a pullback.
  - Anchor an AVWAP (OHLC/4, volume-weighted) at that swing high.
- Entry A (the book's REJECTED "buy the dip"): the first close BELOW the swing-high AVWAP after the swing is confirmed.
- Entry B (the book's trigger): after that, the first close back ABOVE the swing-high AVWAP. A bar close is the only way to
  define a cross without inventing a number.
- Cancel if price makes a new high above the swing high first, or after 50 candles.
- Short setup: the mirror (swing LOW in Stage 4, AVWAP anchored there, entry B = first close back below it).

## Outcome and pass rule
- Direction over the next 6 candles (15m same day) minus the drift baseline; day-level t.
- Claim: entry B has a positive edge AND beats entry A.
- DESIGN 2016-2019 selects a timeframe if B edge >= +3, t >= 2, and B - A >= 2 points.
- CONFIRM 2020-2023:
  - B edge >= +3;
  - t >= z(0.05 / number selected);
  - positive in >= 3 of 4 years.

## Not built (book leaves key numbers open) -> manual review
- 4.21 pinch and 4.22 handoff: no tightness / handoff thresholds.
- 4.23 multi-day AVWAP: "closed at or near the high" is not given as a number.
- 4.24 gap playbook: gap classes not numeric.
