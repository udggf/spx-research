# Layer 4 re-measured as IDENTIFICATION - owner's reversal rule first (written 22 Nov 2026 BEFORE running)
Owner 22 Nov: "why isn't layer 4 judged the same way" -> every layer is passed on "does it identify what it claims", not money.
The rule is confidential (layer58_owner.py, local only).

## What the rule claims to identify
- A bearish signal marks the TOP of a 15m swing; a bullish signal marks the BOTTOM.
- Owner's reversal rule (11 Nov): confirmation within 3 candles.
- Truth = frozen Layer 1, 15m, N = 5: a swing high (bearish) / swing low (bullish) whose pivot bar is the signal bar or one of the next
  3 bars (k .. k+3).
- The pivot is confirmed 5 bars later. That is fine for measuring; the bot cannot use it at signal time.

## Baselines
- **Primary:** every 15m bar (k .. k+3 window, same direction).
- **[info] matched:** bars that are only "stretched" (15m close beyond the Bollinger band 20, 2 on the same side). This shows whether the
  RSI / mid / hourly conditions add anything over being stretched.

## PASS
- hit rate above the primary baseline in DESIGN 2016-19 and CONFIRM 2020-23;
- two-proportion z >= 2 in each half;
- above the baseline in >= 6 of the 8 years;
- bearish and bullish judged separately (2 items).

## Also recorded (info)
- How far the true top / bottom was from the signal close, in ATR.
- How many bars later the pivot came.
- Hit rate by Layer 1 1h state.
