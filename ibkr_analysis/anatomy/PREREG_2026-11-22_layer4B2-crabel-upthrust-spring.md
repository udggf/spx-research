# Layer 4 group B part 2 - Crabel's strict 4-rule upthrust / spring (4.39) (written 22 Nov 2026 BEFORE running; owner asleep, auto)

## Rule (exact, Crabel 1990 via method 4.39)
UPTHRUST on candle t:
- The high trades above a pivot top (H_p > H_{p-1} and H_p > H_{p+1}) located 2-5 candles back (p from t-5 to t-2).
- AND the close is below both of the two prior closes.
- AND the close is below the pivot top.
- AND the close is below the open and below the candle's mid-range.
- AND the range is wider than the previous candle's.
SPRING: the exact mirror.

## Claims tested
- B2-1 (the book's recommended use, 1h candles): an upthrust is followed by a fall and a spring by a rise.
  - Outcome: direction over the next 6 candles minus the drift baseline; day-level t.
- B2-2 (the book's own S&P warning, daily candles): on S&P daily candles the pattern REVERSED (buying the close of an upthrust
  won 73%).
  - Claim: over the next 1 day, price moves AGAINST the pattern's direction.
  - Edge measured in that reversed direction.

## Pass rule
- DESIGN 2016-2019 selects a claim if:
  - edge >= +3 and t >= 2;
  - at least 30 cases (daily may be too rare: then it is reported, not tested).
- CONFIRM 2020-2023:
  - edge >= +3;
  - t >= z(0.05 / number selected);
  - positive in >= 3 of 4 years.
