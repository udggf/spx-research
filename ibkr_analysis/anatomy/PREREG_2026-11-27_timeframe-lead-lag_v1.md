# PREREG 2026-11-27: lower timeframe turns while the higher one is still one big candle (v1)

Filed 2026-11-27 15:14 AEST, before any result. Script: `timeframe_lead_lag_v1.py` (train2 `~/mm/`). Research only.

## The owner's reading (27 Nov, his words, shortened)
He reads candle formation on every timeframe, then weighs them: "on the 5 minute candle you might already have two upwards
candles, but on the 15 minute it's still one big down candle, because it's latent for the 30 minute or 1 hour one."
So a turn shows first on the lower timeframe while the higher one still shows the old move; he reads that as a possible reversal.

## Data and decision points
- SPY 1-minute bars (`hf_spy_stock_1m.parquet`, start-stamped), regular hours, full days only (same filter as the desks).
  Missing minutes inside a day are filled flat at the last close.
- A decision is checked only at the moment a lower-timeframe candle finishes, 10:00-15:00 New York, using finished candles only.
- Splits: find 2016-19, confirm 2020-23, final 2024-25 (read only for cells that pass find and confirm).

## Definitions (fixed now)
- Candles are cut from 09:30: 5m, 15m, 30m, 1h (the last 1h candle is 15:30-16:00).
- White = close > open, black = close < open.
- Long black (high timeframe) = black, body >= 60% of its range, and range >= the average range of the 20 candles before it on that timeframe
  (across days). Long white is the mirror.
- **Lower timeframe turned up** = the last two finished lower-timeframe candles are white and the one before them is black, all the same day.
  Turned down is the mirror.
- **Arm B (the owner's case)**: lower timeframe turned up AND the last finished higher-timeframe candle is long black, and the two white
  candles started no earlier than that black candle. Expect UP. Mirror: turned down while the last higher candle is long white; expect DOWN.
- **Arm A (comparison)**: the lower-timeframe turn alone, whatever the higher timeframe shows.
- One signal per pair, arm and direction per 30 minutes in a day (the first one counts).
- Pairs (lower -> higher): 1m -> 5m, 5m -> 15m, 5m -> 30m, 15m -> 1h. Horizons: 15, 30, 60 minutes.

## Measure
- Signed move in the expected direction, in basis points (100 bp = 1%), from the close at the decision to the close h minutes later.
- Drift-adjusted: minus the direction times the average h-minute move of all 10:00-15:00 minutes in that split.
- Significance on day means (signals on one day count as one observation), one-sided t-test.

## Pass rules
- 12 cells for arm B (4 pairs x 3 horizons, both directions pooled).
- **Find 2016-19**: drift-adjusted mean > 0, p < 0.05 / 12, more than half right.
- **Confirm 2020-23**: drift-adjusted mean > 0, p < 0.05.
- **Final 2024-25** read once, only for cells that pass both.
- B minus A (does weighing the higher timeframe add anything over the lower-timeframe turn alone) is reported for every cell, not gating.
- A money test (options) only if the call is right >= 60% of the time in find AND confirm (the owner's AUC 0.60 gate for a yes / no call).
- If arm B is significantly NEGATIVE in find (p < 0.05 / 12) and confirm (p < 0.05), it is recorded as "the higher timeframe wins"
  (continuation), an observation, read once on 2024-25 the same way.

## Already known (not re-tested here)
Mechanical multi-timeframe rules built on my indicators (Stage 5 Wave 3, Stage 6, R_mtf) and Nison patterns on single timeframes
(`PLAN_2026-11-26_patterns-as-trades_v1.md`, 0 / 30) all failed. This is the first test of the owner's lower-turns-first reading.

## Results (run 27 Nov 2026 ~15:30 AEST, train2; cells in `~/mm/timeframe_lead_lag_v1_cells.csv`)
**0 / 12 pass. 2024-25 not opened.** No cell reaches the find bar (best find p = 0.27), and no call is right more than 56% of the time.

| Pair, horizon | Find 2016-19: right / bp | Confirm 2020-23: right / bp | B minus A (find / confirm) |
|---|---|---|---|
| 1m > 5m, 15 / 30 / 60 min | 51% / +0.4 bp | 48-50% / -0.4 to -1.0 bp | +0.4 to +0.5 / -0.3 to -0.9 |
| 5m > 15m, 15 min | 52% / +0.1 | 50% / -0.6 | +0.4 / -0.2 |
| 5m > 15m, 30 min | 54% / +0.9 | 51% / +0.8 | +1.1 / +1.0 |
| 5m > 15m, 60 min | 56% / +1.5 | 51% / +0.9 | +1.7 / +1.0 |
| 5m > 30m, 15 / 30 / 60 min | 48-51% / -0.5 to -1.3 | 48-50% / -1.1 to 0.0 | negative mostly |
| 15m > 1h, 15 / 30 / 60 min | 46-50% / -0.3 to +0.2 | 46-48% / -0.7 to -1.5 | negative |

(100 bp = 1%; +1 bp on SPY at $600 is 6 cents.) Signals: 370-4,500 per split per pair.
- The only consistent sign is 5m > 15m at 30-60 minutes: about +1 bp, and better than the 5m turn alone in both periods, but
  not significant and far below the 60% gate. Recorded as an observation, not a lead.
- The higher timeframe does not "win" either (no significant negative cell): the outcome is a coin toss.
- Arm A (the lower-timeframe turn alone: two white after a black) is 48-50% right everywhere.
**Verdict: FAIL.** This mechanical version of the reading has no direction edge. What remains untested is the owner's own judgement
of which candles matter; the desks' per-timeframe trend grid records that.
