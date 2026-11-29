# Layer 4 IDENTIFICATION part 4 - Tharp (1998) and Bulkowski 3rd ed. (2021) (written 22 Nov 2026 BEFORE running)
Source extracts: research\books2\BOOKS2_L4_setups.md, methods 4B.40-4B.45 (Antigravity, arrived 22 Nov 12:36-12:45 AEST).
Same question as parts 1-3: does each setup identify what it claims, against every bar? Design 2016-19, confirm 2020-23.
- Data: the one-source SPY 1m panel (frozen Layer 0), bars built by context_lib.Panel.bars (daily, 4h, 1h, 15m).
  Prices are unadjusted, as in Layer 0.
- Pivots: frozen Layer 1 (N 3 daily, 3 4h, 4 1h, 5 15m). Patterns use only pivots already KNOWN at the signal bar, compressed
  to an alternating high / low sequence (two in a row of one kind: keep the more extreme).
- ATR = Wilder ATR(14) of that timeframe. Valid bars: index >= 210 and at least 12 bars before the end.

## Truths (same as parts 1-3)
- TOP / BOTTOM: a Layer 1 swing high / low on the signal bar or the next 3. [info] after a 3-bar move.
- TREND (continues / resumes / begins) in direction d: within 10 bars, the first close beyond the signal bar's high / low by
  0.5 ATR is in direction d. Baseline: every bar, the same direction.
- NEXT OPEN (Tharp trend-day claim): the next day opens beyond this day's close in the close's direction. Baseline: every day.

## Tharp, Trade Your Way to Financial Freedom (daily and 1h; the book is daily, 1h is its suggested intraday port)
- T1 Volatility compression + volatility breakout. Range(5)/Range(50) <= 0.60 on any of the last 5 bars, trend = close vs SMA50, trigger
  close > prior close + 0.8 ATR(10) (short: mirror). Claim TREND in the breakout's direction. [info] every 0.8 ATR(10) breakout in trend
  without the compression (the book's own ablation).
- T2 TRIN / TICK extremes: no breadth data in the panel -> NOT TESTED.
- T3 Trend day (open in the bottom 20% of the range, close in the top 20%; down mirror), daily only:
  (a) claim NEXT OPEN beyond the close (book: 70-80%);
  (b) follow-through test: next day opens beyond day 1's close and closes back across it -> claim TOP (up) / BOTTOM (down) on day 2.
- T4 Trend-aligned retracement: close > SMA200, Wilder RSI(14) < 40 on any of the last 10 bars, trigger = first close above the
  latest known Layer 1 swing high (short: mirror, RSI > 60, swing low). Claim TREND resumes. [info] every such close above the latest
  swing high with close > SMA200 (no pullback condition). RSI 40 / 60 fixed here (the author leaves it open).
- K1 Kaufman AMA (ER 10, fast 2, slow 30, squared SC), equity filter k = 1.00 x StdDev(20) of AMA changes: long when AMA rises by the
  filter above its trough in the down move; short mirror. Claim TREND in the signal's direction.
- K2 Efficiency ratio ER(10) > 0.60. Claim TREND continues in the 10-bar direction. [info] every bar, same 10-bar direction.
- K3 Wilder / LeBeau-Lucas ADX(18): (1) +DI crosses -DI and the bar trades beyond the prior bar's extreme; (2) ADX up > 4 in 2 bars;
  (3) ADX at a 10-bar high. (2) and (3) take the direction of +DI vs -DI. Claim TREND.
- K4 LeBeau-Lucas rule "oscillators work only when ADX is falling": RSI(14) < 30 with ADX falling -> BOTTOM; RSI(14) > 70 with ADX
  falling -> TOP. [info] the same with ADX rising.
- V1 Velocity V = (C - C[20]) / 20, acceleration A = (V - V[5]) / 5: (a) retracement: V > 0 and A turns from < 0 to >= 0 -> long
  (short mirror); (b) V crosses zero -> trend begins. Claim TREND.
- Coin-flip baseline and the LeBeau-Lucas multi-horizon test are benchmarks, not setups: NOT APPLICABLE here (A100 end).

## Bulkowski, Encyclopedia of Chart Patterns 3rd ed. (daily, 4h, 1h, 15m)
- B1 Harmonics, strictly causal (X, A, B, C known; D projected): Bat, Butterfly, Crab, Gartley with the book's ratio sets and its
  bar-range tolerance (a ratio counts if the pivot bar's range spans it); signal = the first bar whose range reaches D and whose
  CD/BC extension on that bar spans an allowed value; void if price passes C first or after 130 bars. Claim TOP (bearish) / BOTTOM
  (bullish) at D. AB=CD (first touch of the first allowed extension) as the book's own control (it says 32-38% turn at D).
- B2 Wolfe wave: pivots 1-5 alternating, 3 beyond 1, 4 beyond 2, lines 1-3 and 2-4 converging ahead; signal when pivot 5 is known.
  Claim TREND in the reversal direction. [info] every swing low (high) at the bar it becomes known.
- B3 Big W / Big M: launch pivot, two bottoms (tops) within 0.5 ATR, launch leg >= 1.0 x pattern height; signal = first close beyond
  the centre peak (valley) within 40 bars, void on a close beyond the bottoms (tops). Claim TREND. [info] same without the launch leg.
- B4 V-bottom / V-top scaled to SPY: swing leg >= 5 ATR within 60 bars (book: >= 15% on stocks); signal = first close back 38.2% of
  the leg within 40 bars of the pivot being known. Claim TREND. [info] same with any leg size.
- B5 Busted breakouts (3rd-ed. definition, bust cap scaled to 2 ATR as the extract suggests for SPY): box = latest known swing high and
  low. Bull regime (close > SMA200): first close below the low, then a close above the high within 40 bars without going 2 ATR beyond
  the low -> long, claim TREND up. Bear regime mirror -> short. [info] ordinary breakouts above the high (bull) / below the low (bear).
- Not tested: Extended V (covered by B4), Diving Board, Cloudbank, Pothole, Flat-top veto (weekly / monthly, a handful on SPY
  2016-23), Roof, Three Peaks (book: no statistics), 30-year decay audit (no identification claim).

## PASS (unchanged)
Rate above the baseline in DESIGN and CONFIRM with z >= 2 in each; above the baseline in >= 75% of years with >= 5 cases;
>= 30 cases per half, else TOO RARE. Passes join LAYER4_IDENTIFICATION_PASSES_v1.md (A100-eligible); fails MANUAL_REVIEW_LIST.md.
