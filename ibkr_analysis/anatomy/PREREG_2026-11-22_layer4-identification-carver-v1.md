# Layer 4 IDENTIFICATION part 6 - Carver, Systematic Trading (2015) (written 22 Nov 2026 BEFORE running)
Antigravity added book 10 (BOOKS2 4B.46, 5B.26-5B.28, 8B.21) at 13:30 AEST. Same data, truths and PASS rule as parts 4-5.

## 4B.46 EWMAC forecasts (daily, 4h, 1h, 15m; bars used as Carver's days)
- f = clip(scalar x (EMA_fast - EMA_slow) / sigma_price, -20, 20); speeds 2:8, 4:16, 8:32, 16:64, 32:128, 64:256 with the book's
  scalars 10.6, 7.5, 5.3, 3.75, 2.65, 1.87; sigma_price = close x EW std of bar returns (span 36). Combined = mean of the six
  x 1.3 (forecast diversification multiplier, our choice, documented), capped at 20.
- Claim: a strong forecast identifies the coming direction. Signal = the bar f first reaches >= +10 (long) / <= -10 (short) after
  being below. Truth = TREND (first close 0.5 ATR beyond the signal bar within 10 bars is in the forecast's direction).
  Baseline every bar, same direction. [info] every bar with f > 0 (< 0).
- Carry: needs dividend-yield and funding series and claims a slow return only -> not tested here.
- 5B.26-5B.28 (validation, blending, cost speed limit) and 8B.21 (position buffer, X sigma trailing stop): A100 protocol notes, not
  identification items. Our v1 gates (Holm across setups, random-entry benchmark, net-of-cost results) are at least as strict as
  Carver's Sharpe cutoffs; trailing stops stay out of v1 (failed Layer 8).

## PASS
z >= 2 both halves, >= 75% of years, >= 30 cases a half. Passes join the A100 kit (re-export) before the search runs.
