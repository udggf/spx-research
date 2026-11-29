# Candle patterns only when they are needed: past-only gates on fresh 15-minute and 1-hour candle signals (pre-registered)

Filed 2026-11-26 10:07 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "can we do the same for candles, apply only when needed,
not every time". Same design as `PREREG_2026-11-26_trend-when-it-works_v1.md`. Direction research only. Research, not advice.

## Known before (disclosed)
Candles alone scored a coin flip (Layer 3, 2016-23). Layer 4 tested book setups "in context" (patterns after a prior move, at levels) and
they failed. New here: the "recent record" gate, the combination with levels and prior move as gates on fresh signals, and the reading
on 2020-23 after fixing cut points on 2016-19.

## Signal
Fresh = the pattern completed on the bar that just closed (`L3b_<code>_<tf>_age` = 0). Bullish codes: HAM, BE, PRC, MS, DJS_B, IH, HAR_B,
HX_B, TWB, BH_B, 3WS, CA_B, RW, R3M, SL_B, DD, TS_B. Bearish: HM, SE, DCC, ES, DJS_T, SS, HAR_S, HX_S, TWT, BH_S, UG2C, 3BC, CA_S, FW, F3M,
SL_S, GD, TS_T. Neutral and ambiguous codes (doji N / S, long-legged doji, HMp, IHp, x_3WSsym) are not used.
d = sign(number of fresh bullish - number of fresh bearish); 0 = no call. Families: 15-minute candles (horizons 15 and 60 minutes) and
1-hour candles (horizons 60 minutes and to 15:55). Same 120,214 decision moments.

## Gates (past-only)
- **G1 recent record:** share of the family's last 20 calls that were right, outcomes known at the decision minute; "on" = top third (2016-19 cut).
- **G2 at a level:** a bullish call with SPY between 10 bp below and 15 bp above a support (prior-day low, opening-range low, volume point
  of control, 15-minute swing low); a bearish call between 15 bp below and 10 bp above a resistance (prior-day high, opening-range high,
  point of control, 15-minute swing high).
- **G3 after a move (the book's rule):** a bullish call after SPY fell over the previous 60 minutes; a bearish call after it rose.
- **G4:** G2 and G3 (full book context). **G5:** G1 and G3.

## Reading (fixed)
Among candle calls only (d not 0): hit rate and mean signed move ON vs OFF, 2016-19 and 2020-23, and per test year. A cell is a **LEAD** only
if in 2020-23: at least 300 ON calls, ON hit rate >= 0.58 with a day-block 95% interval above 0.50, ON beats OFF with the difference interval
above zero, ON beats OFF in 2016-19 and in each of 2020, 2021, 2022, 2023. 20 cells (2 families x 2 horizons x 5 gates).
