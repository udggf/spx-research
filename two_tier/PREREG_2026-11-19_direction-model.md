# Pre-registration: SPY direction model, 4 horizons (19 Nov 2026, before any number)

Owner, 19 Nov 2026: "Train a model to predict direction of SPY". Map the same day (`PREREG_2026-11-19_predictability-map.md`):
no single public predictor works; a model may combine weak ones, and adds cross-asset inputs never used before.
Earlier System A (200 features, 0DTE nights) had AUC 0.49; this model is a new design (all sessions, SPY bars,
cross-asset, fixed hyperparameters, walk-forward).

**Targets.** SPY return in bp over: 15 min and 60 min (decision times 10:00, 10:15 ... 15:00, as in the map); D1 (close
-> next close) and D5 (close -> close 5 sessions later), dividends added back. Full sessions 2018-2023 only.

**Inputs (known at the decision time; daily items from the previous day when published after the close).**
SPY: returns over 1, 5, 15, 30, 60 minutes, since the open, overnight gap, VWAP distance, position in the day's range so
far, 30-minute and session realised vol, volume ratio of the last 15 minutes vs the same window over 20 sessions, time
of day, weekday, previous-day / 5-day / 20-day returns, RV5, RV22. Cross-asset (1-minute files): QQQ, IWM, TLT, HYG, GLD,
VIXY returns over 15 and 60 minutes and since the open; QQQ - SPY and IWM - SPY since the open. Daily: VIX, ln(VIX9D/VIX),
ln(VIX/VIX3M), VVIX, SKEW, GEX, DIX, put/call, VRP (VIX^2 - RV20^2), 10-year yield change, 10y - 2y, sessions to / since
the last scheduled FOMC decision, FOMC even-week sign. Daily targets use the same set at the close (intraday items
replaced by the day's return, IBS and gap).

**Models (fixed, not tuned).** (1) XGBoost regression, max_depth 3, 300 trees, learning rate 0.03, subsample 0.7,
colsample 0.7, pseudo-Huber loss, target winsorised at the training 1st / 99th percentiles; (2) ridge regression
(alpha 10, inputs standardised and missing values filled with training medians). 2 models x 4 horizons = 8 cells.

**Walk-forward.** Discovery out-of-fold: train 2018 -> predict 2019; 2018-19 -> 2020; 2018-20 -> 2021. Validation, once:
train 2018-2021 -> predict 2022-2023. 2024-2025 not read.

**Measure.** Rank correlation (IC) of prediction with the realised return; t clustered by day (intraday) or month
(daily). Traded edge: mean of sign(prediction) x return, and the same on the 20% of rows with the largest |prediction|
(the confident calls), in bp.
**PASS (per cell):** discovery OOF IC > 0; validation IC > 0 with t >= 2.5 (8 cells); validation confident-call edge
>= 2 bp (about one MES round trip). Options need more (~3-4 bp, reported beside).

**Power.** Intraday ~1,000 validation-period rows per decision time x 21 (h = 15 nearly independent: t 2.5 needs IC about
0.015; h = 60: about 0.03). D1 ~500 validation sessions: IC about 0.11; D5: about 0.25. Daily cells can only find large
effects. No tuning or feature changes after the run.

## Results (run 19 Nov 2026, `ml/direction_model.py`, `ml/direction_model.log`)
Two load fixes before any score printed: VVIX / SKEW CSVs name their value column VVIX / SKEW (not CLOSE); ridge
filled training medians that were missing (all-NaN columns) with 0.
**VERDICT: 0 of 8 cells pass** (every cell fails the >= 2 bp confident-call edge; daily cells also fail IC).
| cell | discovery OOF IC (t) | validation IC (t) | validation edge all / confident (bp) |
|---|---|---|---|
| 15m xgb | +0.039 (4.7) | +0.071 (7.2) | +0.11 / +0.89 |
| 15m ridge | -0.002 (-0.3) | +0.001 (0.1) | +0.56 / +1.47 |
| 60m xgb | +0.126 (11.5) | +0.141 (10.1) | -0.56 / +0.35 |
| 60m ridge | -0.057 (-5.1) | -0.050 (-4.0) | +0.65 / +2.25 |
| D1 xgb | +0.001 (0.8) | -0.055 (-0.3) | -0.52 / -15.6 |
| D1 ridge | +0.044 (1.0) | -0.075 (-1.4) | -4.43 / -27.9 |
| D5 xgb | +0.108 (2.7) | -0.050 (1.2) | +7.6 / +28.1 |
| D5 ridge | +0.114 (2.8) | -0.022 (1.3) | +11.5 / -14.0 |
Reading: intraday IC is computed within each day across the 21 decision times, so the large xgb ICs mean the model
ranks WHICH times of a day do better (time-of-day / path structure), stable across both periods, but that does not
give the trade's direction: the traded edge stays under 1 bp (MES round trip ~2 bp). Daily cells do not hold up in
2022-23. No tuning or feature changes afterwards.
