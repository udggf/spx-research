# Layer 4 IDENTIFICATION part 5 - the rest of Antigravity's round 2 (written 22 Nov 2026 BEFORE running)
Source: research\books2\BOOKS2_L4_setups.md. Same method, truths, data and PASS rule as part 4
(PREREG_2026-11-22_layer4-identification-tharp-bulkowski3-v1.md): SPY 1m panel (D:\0dte\market_data\spy_1m_2016_2023_panel.parquet),
Layer 1 pivots known at the signal bar, design 2016-19 / confirm 2020-23, z >= 2 both halves, >= 75% of years, >= 30 cases a half.

## Status of all 45 round-2 L4 methods before this part
- Already judged: 4B.1-4B.5, 4B.7, 4B.8, 4B.26 (= Chan C2), 4B.37-4B.39 (round 2 batch A / part 2), 4B.40-4B.45 (part 4).
- Not testable here: 4B.17-4B.21, 4B.23-4B.25 (pairs, Kalman, constituents, PCA, cross-section, VX / ES futures: need other symbols'
  intraday data or futures), 4B.27-4B.30 (VIX-futures / option VRP trades: need VX, VXV and option chains; and they claim only a
  return), 4B.36 (earnings / corporate events: not SPY).
- Claim only a return (nothing to identify): 4B.9 clock seasonality.

## Items (truth TREND = first close 0.5 ATR beyond the signal bar within 10 bars is in direction d; TOP / BOTTOM = Layer 1 pivot on the
## signal bar or the next 3; O2C = close beyond the open in direction d; baseline every bar / every day)
Daily (gap and flow rules; O2C truth, baseline every day):
- 4B.6a gap continuation, gap from prior close 0.25-0.75% and >= 0.75%, up and down: claim O2C in the gap's direction.
- 4B.6b positive-gap reversal (Berkman): gap >= +0.25% and >= +0.75%: claim O2C DOWN; also first hour (09:30-10:30) down.
- 4B.22 Chan buy-on-gap: open < prior low x (1 - sigma90), open > SMA20 of closes to t-1: claim O2C UP. Short mirror (open > prior
  high x (1 + sigma90), open < SMA20): claim O2C DOWN. [info] without the SMA20 filter.
- 4B.10 LETF rebalancing flow: day's move open -> 15:00 beyond +/-1%: claim 15:00 -> 16:00 in the same direction. Baseline every day.
Grimes, Art and Science of Technical Analysis (15m, 1h, daily):
- 4B.11 failure test: high above the latest known swing high, close back below it on the same bar -> TOP; or the next bar closes back
  below after a close above -> TOP with truth window [probe bar, signal + 3] and baseline the same 5-bar window. Long mirrors.
- 4B.12 impulse-qualified pullback, trigger C (MACD 3/10/16 fast-line hook): fast line in its 40-bar top decile within the last 10 bars,
  no Keltner free bar in the last 10, slow line rising, fast line turns up after >= 2 falling bars -> TREND up. Short mirror.
  [info] the same hook without the impulse.
- 4B.13 the Anti: slow line turned up within the last 10 bars after falling, fast line hooks up after >= 2 falling bars -> TREND up.
  Short mirror. [info] same hook with the slow line rising but no recent turn.
- 4B.15 rule 2, pullback to the 20 EMA after a close outside the 2.25 ATR(14) Keltner band (no free bar in the 3 bars to that close):
  first touch of the EMA within 20 bars -> TREND resumes. [info] every EMA touch from above (below) with no band close in 20 bars.
- 4B.16 parabolic climax: >= 2 free bars above the band in the last 5 and a close in the top 20% of the bar -> claim the up move does NOT
  continue (hit = not TREND up; "with-trend entries fail"). Mirror. Baseline every bar, same definition.
- 4B.14 Template B (first pullback after a breakout) ~ 4B.12; Template C (failed breakout) ~ part 4 B5; Template A and three pushes:
  not separately tested.
Bulkowski 2nd ed. (daily, 4h, 1h, 15m):
- 4B.31 pipe bottom / top: two adjacent bars with ranges in the top 10% of the last 252 bars, overlap >= 65%, both lows (highs) below
  (above) both neighbours; signal = first close beyond the pair's highs (lows) within 3 bars, before a breach of the other side -> TREND.
  [info] two adjacent top-decile bars with the same trigger, no protrusion. Island reversal (daily only): gap up, then within 10 days a
  gap down below the island -> TREND down (and mirror).
- 4B.32 flag: pole >= 2.5 ATR in 3-15 bars, flag 3-15 bars retracing <= 50% of the pole, close above the pole's high -> TREND up (mirror).
  High-and-tight flag: pole >= 4 ATR in <= 20 bars, flag 5-25 bars retracing <= 35%. [info] every close above the prior 15-bar high.
- 4B.33 double bottom (top): swing lows 10-45 bars apart within 0.5 ATR, centre peak >= 2 ATR above, confirmed by a close above the
  centre peak within 40 bars -> TREND up (mirror). Head and shoulders bottom (top): three swing lows, head lowest, shoulders within
  1 ATR, neckline = the higher intervening peak, confirmed close above it -> TREND (mirror).
- 4B.34 rectangle (two highs and two lows each within 0.5 ATR) breaking either way; descending triangle (lower high, flat lows) breaking
  UP; ascending triangle (higher low, flat highs) breaking DOWN -> TREND in the breakout direction. [info] plain breaks of the latest
  swing high / low.

## Layer 5 / 8 book methods (5B.*, 8B.*): stops, exits, sizing and validation gates are not identification items. They go to
PARAM_RANGES_FOR_A100_v1.md (stops / exits as A100 settings) and the A100 protocol (validation gates). Sizing stays parked (Layer 6).
