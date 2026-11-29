# Layer 4 IDENTIFICATION part 2 - daily book rules (Connors & Alvarez, Chan, Davey, Giot) (written 22 Nov 2026 BEFORE running)
Same rule as part 1: does each rule identify what it claims, against every day, choosing on 2016-19 and confirming on 2020-23?
- Data: SPY daily, dividend-adjusted (as round2_batchA_v1).
- Truth pivots: frozen Layer 1, daily, N = 3, computed on that series.
- Intraday truths: the 1-minute panel.

## Claims and truths
- **Short-term BOTTOM -> a daily swing low on the signal day or the next 3 days:**
  - Connors R1 RSI2 < 5, R2 cumulative RSI2 < 35, R3 Double 7's, R4 VIX stretch, R5 VIX RSI, R6 10-day low above SMA200, R9 10-day low
    (each as in connors_test_v1, without the exits);
  - Davey 2-bar reversal LONG side (2 lower closes);
  - Giot VIX >= 90th percentile of 504 days (contrarian "panic low").
- **Short-term TOP -> a daily swing high on the signal day or the next 3 days:**
  - Connors R8 (below SMA200, 4 up closes);
  - Davey 2-bar SHORT side (2 higher closes).
- **TREND CONTINUES -> within 10 days, the first close beyond the signal day's extreme by 0.5 ATR(14) is in the signal's direction:**
  - Davey 48-bar breakout + RSI(30);
  - Chan C4 momentum 40 + pullback 30.
- **GAP CONTINUES (Chan C2: gap beyond the prior high / low by 0.1 sigma90, VIX(t-1) <= 35):** the day closes beyond its 09:31 price in
  the gap's direction.
  - Baseline: every day, the same direction.
  - [info] Also against every day that gaps beyond the prior high / low (no sigma filter).
- **LATE-DAY CONTINUATION (Chan C3: prior close -> 15:45 beyond +/-2%):** the 16:00 close is beyond the 15:45 price in that direction.
  - Baseline: every day.
- **Not applicable** (they claim only a return, nothing to identify): turn of the month, OpEx week, macro days, FOMC drift, Connors R7
  end of month, Chan C1 (6 cases).

## PASS
- Rate above the baseline in DESIGN and CONFIRM with z >= 2 in each;
- above the baseline in >= 75% of the years with >= 5 cases;
- >= 30 cases per half, else too rare.

## Part 3 (added BEFORE running, 22 Nov): Crabel upthrust / spring and Shannon AVWAP cross
- **Upthrust (bearish) / spring (bullish), detection as layer4B2.py, on 15m / 1h / 4h / daily:**
  - claim = the poke beyond the old pivot was the top / bottom;
  - truth = a Layer 1 swing high / low on the signal bar or the next 3.
  - Baseline: every bar. [info] After a 3-bar move.
- **AVWAP cross entry B (layer4C.py, 15m / 1h, daily stage filter):**
  - claim = the pullback is over and the trend resumes;
  - truth = within 10 bars, the first close 0.5 ATR beyond the signal bar is in the trend's direction.
  - Baseline: every bar, the same direction. [info] Entry A (the book's rejected buy-the-dip).
- Opening-range breakout (layer4D) was already an identification test (does the breakout continue, no costs): its FAIL stands.
- Pivot-point state (layer4E E1) claims levels -> already covered by frozen Layer 2.
- Same PASS rule.
