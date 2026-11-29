# Layer 4 F - reversals: earlier entries, momentum / trend support, combined 1h + 4h, owner's reversal rule
(written 22 Nov 2026 BEFORE running; owner: "1. test earlier 2. Go 3. Yes - reversal needs confirmation, they are almost an early
indicator but need other stronger momentum and trend to support")

## Reversal setups (families)
- R-A: Nison reversal patterns (the group A bullish / bearish lists).
- R-B: reversal volume sequences:
  - stopping / topping-out volume;
  - failed tests STx / DTx;
  - wave volume divergence WV+ / WV-;
  - shortening of the thrust.
- R-O: the owner's reversal rule (local, confidential), 15m only, as implemented before (spy_bt\test_full_rule_new0.py):
  - bearish: close above the upper Bollinger band (20, 2) with RSI(6) > 80, NEW0 mid > 80, last hourly RSI(6) > 80;
  - bullish: the mirror, with 25 / 20 / 25.
- Timeframes: R-A and R-B on 15m, 1h, 4h and the combined 1h + 4h pool. R-O on 15m.

## Entry timing (owner: test earlier)
- E0: at the signal candle's close (earliest).
- E1: early confirmation = the first of the next 3 candles that closes in the reversal direction vs the previous close.
- E2: full confirmation = the first of the next 3 candles that closes beyond the signal's opposite extreme (last night's rule).
- 15m stays inside the day.

## Support (owner: reversals need stronger momentum and trend behind them), checked at the entry candle
- S0: none.
- S1: trend support = the frozen Layer 1 state of the next bigger timeframe points the reversal's way (15m -> 1h, 1h -> 4h,
  4h -> daily).
- S2: momentum support = the frozen MACD 12/26/9 histogram of the same timeframe points the reversal's way.
- S3: S1 and S2 together.

## Outcome and pass rule
- Direction over the next 6 candles (15m same day) minus the drift baseline; day-level t.
- DESIGN 2016-2019: a (family, timeframe, entry, support) is selected if:
  - edge >= +3 and t >= 2;
  - at least 30 cases;
  - beats the same family / timeframe at E0-S0 by >= 2 points.
- CONFIRM 2020-2023:
  - edge >= +3;
  - t >= z(0.05 / number selected), one-sided;
  - positive in >= 3 of 4 years.
- 2024-2025 stays locked.

## EXTRA check added AFTER seeing the DESIGN results (not part of the pre-registered selection)
The rule "beats E0-S0 by 2 points" makes E0-S0 itself unselectable. The owner's rule at E0-S0 had DESIGN edge +3.0 (t 2.3), so it
gets ONE labelled extra check on 2020-2023: edge >= +3, t >= 2, positive in >= 3 of 4 years.
