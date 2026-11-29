# Lean-list direction model checked once on unseen 2024-25 (pre-registered runner; baseline = today's 18 inputs)

Filed 2026-11-26 11:19 AEST (clock-read), BEFORE any 2024-25 result. Owner, 26 Nov 2026: "Sure" to "one model on a short list, checked on
the 2024-25 build, rather than more sweeps". Direction research only. Research, not advice.

## Data
The holdout build (`minute_matrix\holdout_work_lockbox\build\full`, frozen code, 2016-01-04 .. 2025-10-31; copied to train2
`~/mm/in/lockbox_build`). Option order flow rebuilt for 2016-2025 from `options_flow_5m_universe_pre20251103.parquet` (SPY / QQQ / IWM, 5-minute
bars) with the same `FlowState` arithmetic. Same decision moments as before (every 5th minute 10:00-15:00, full days).
2024-25 minute prices were opened before for other questions; no direction MODEL has been read on them.

## Runner (`lean_direction_holdout_v1.py`)
- Inputs: a list given on the command line (the baseline run uses today's 18: the 16 of the explorer + the trend signal's recent record +
  the day's path efficiency).
- Targets: SPY up over the next 15 minutes, the next 60 minutes, and to 15:55.
- Model: M1 only (logistic C 0.005 + LightGBM depth 2, 100 trees, averaged; inputs scaled by the fitting years' median / IQR; classes balanced).
- **Fit on 2016-2023, read on 2024-01-02 .. 2025-10-31.** Also printed: fit 2016-19 / read 2020-23, which should be close to the earlier lean
  run (0.514 / 0.523 / 0.530); a large gap means the rebuilt inputs differ.

## Reading (fixed, for this and every later input list)
A target **PASSES** only if on 2024-25: AUC >= 0.60, day-block 95% interval above 0.50, and both 2024 and 2025 above 0.50 (owner's bar).
A pass earns a money test, filed separately. Every input list run on 2024-25 is listed here with its result, so the number of looks is
counted: each extra list is one more look at the same two years.

| Run | Inputs | 15 min | 60 min | To close | Pass |
|---|---|---|---|---|---|
| 1 | baseline 18 | | | | |
