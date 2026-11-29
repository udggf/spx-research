# PREREG 2026-11-28: give the copy bot the owner's long 1-minute view (v1)

Filed 2026-11-28 19:38 AEST (Python zoneinfo clock), before any result. Owner, with a screenshot of ~140 one-minute candles (12:00-14:20):
"see how i actually look quite far even on minute allow bot to see those as well". Laptop only.

## Why
The copy bot's 1m inputs only describe the last candle and a 20-candle band (band position, slope, RSI 6, NEW0, body / wicks, 3-bar move).
What he sees on 1m is ~2.5 hours: the range, levels tested more than once, squeezes and breakouts, swing structure.

## New inputs (last 150 finished 1m candles before the decision, yesterday's bars used when early in the day; all known at t)
H, L = high / low of the 150; sd = 20-candle sd of closes; pivot = a candle whose high (low) is the highest (lowest) of the 5 either side.
1. `pos150`: (close - L) / (H - L).
2. `to_hi150`, `to_lo150`: (H - close) / sd and (close - L) / sd, capped at 10.
3. `tests_hi`, `tests_lo`: number of pivot highs (lows) within 15% of the range from H (L): a level tested again and again.
4. `squeeze`: 20-candle band width now / its median over the 150.
5. `slope150`: least-squares slope of the 150 closes x 150 / (H - L) (net drift in range units).
6. `chop60`: crossings of the 20-candle middle line in the last 60 candles.
7. `struct`: sign(last pivot low - previous pivot low) + sign(last pivot high - previous pivot high), -2 .. +2 (higher lows / highs = up).
8. `brk_up15`, `brk_dn15`: last close above (below) the high (low) of candles 150..16 back, in sd (how far it broke out of the earlier range).
11 inputs.

## Test A: direction (same 470 examples and 10 day-grouped folds as PREREG_2026-11-27_candle-shape-copy_v1 / v2-rules)
Models: v1 (60 inputs) | v1 + long view (71) | v1 + his rules + long view (81); the v1 logistic with L2 0.2.
**Pass: held-out agreement >= 68.8%** (the same bar as the v2-rules test: v1 63.8% + 5 points). Desk-only agreement reported beside it.

## Test B: holding time on his Desk trades (all 98 Buy / Sell calls; full-screen subset reported)
Target: he chose 60 min (1) vs less (0). Leave-one-out logistic (L2 1.0): v1 inputs vs v1 + long view.
**Pass: v1 + long view beats always-majority AND beats v1 inputs by >= 5 points.**

## Limits stated now
470 / 98 examples; 11 new inputs are small but a +5 point gain at n = 98 is within noise (one example = 1 point). A pass is a lead for the
80-moment SPX desk, not a result.

## RESULT (2026-11-28 ~19:45 AEST; `long_1m_view_v1.py` -> `.out`)
- Test A: held-out agreement v1 63.8% | v1 + long view 64.0% (desk 58.2 -> 60.2) | v1 + rules + long view 63.6%. **FAIL** (bar 68.8%).
  None of the 11 long-view inputs differs between his buys and sells by more than noise (e.g. range position 0.52 vs 0.49).
- Test B: 60 min vs less on 98 Desk trades: majority 53.1% | v1 69.4% | v1 + long view 69.4%. **FAIL** (no gain).
  Check after the result (not a test): the 69% is almost all trade direction. "Buy = 60 min, sell = shorter" alone gives 68.4%
  (60 min on 37 of 59 buys, 9 of 39 sells); time of day alone 53%.
