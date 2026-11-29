# Diagnostic: what each layer knows (Claude, 23 Nov 2026; owner: "Why are they so low, check layer by layer how they are doing
what they are intended to do"). Written BEFORE running. Diagnostic only: nothing is chosen, tuned or traded from it.

## Question
- The learners score about 0.52-0.53 AUC on direction.
- Is that because a layer is broken (it does not describe the market), or because the layers describe the market correctly but the
  present state says little about the next 60 minutes' DIRECTION?

## Design (fixed now)
- **Rows:** the 50,509 C1b trigger decisions (`stage3_C1b_out_v1/stage3_C1b_events_v1.parquet`). All 98 C1b inputs, grouped by
  layer with `STAGE3_INPUT_FAMILIES_v1.csv` (C1b_optA).
- **Two labels on the same rows:**
  - **DIRECTION:** the trigger's trade wins after costs (the C1b label);
  - **VOLATILITY (control):** the high-low range of the next 60 minutes after the entry bar, divided by the entry price, is above
    its median for the same minute of the day over the previous 60 sessions (C3's definition, at every minute). Rows without 60
    earlier sessions are dropped.
- **13 input groups:**

  | Group | Families |
  |---|---|
  | L1 trend structure | trend |
  | L1 volatility + regime | volatility_regime (rv60, ATR, VIX, the 4 HMM columns) |
  | L2 levels | location |
  | L3 all | the six families below |
  | L3a participation | participation |
  | L3b candles | candles |
  | L3c volume sequences | volume_sequences |
  | L3c contraction | contraction |
  | L3d momentum | momentum |
  | L3e flow | flow |
  | L4 setups + daily | trigger + daily |
  | Time of day | time |
  | All layers | all 98 |

- **Model and validation:** the fast-gate model unchanged (L2 logistic C = 0.1 + depth-2 LightGBM, the mean of the two), the same
  28 purged calendar-year splits, per-split HMM (seed 42 + split), uniqueness weights.
- **Reported per group and label:**
  - pooled out-of-sample AUC (mean of each row's 7 path predictions);
  - 95% day-block bootstrap interval (2,000 resamples);
  - years above 0.50;
  - in-sample AUC.

## How to read it
- **A layer that describes the market** should carry information about VOLATILITY (AUC well above 0.5).
- **DIRECTION AUC near 0.5** with a high VOLATILITY AUC means the layer works as a description, but the state it describes does
  not predict which way price goes next.
- **Both near 0.5** would point to a layer that is not informative at all, or is broken.
- **Not a candidate:** no group becomes a model.

## Ledger
26 diagnostic fits (13 groups x 2 labels): strict N 428,564 -> 428,590.

## RESULT (23 Nov 2026, finished 11:14 AEST; train2, 2,037 s; `stage3_layer_diag_out_v1/`)
**Sanity checks:**
- "All layers" on direction reproduces the C1b fast gate exactly (0.5203).
- "All layers" on volatility matches C3 (0.81).
- Time of day carries almost nothing on volatility (0.52), as it should: the label is already relative to the same minute's median.

| Group | Volatility AUC [95%] | Direction AUC [95%] | Years > 0.5 (vol / dir) |
|---|---|---|---|
| L1 trend structure | 0.744 [0.730, 0.759] | 0.510 [0.502, 0.519] | 8 / 5 |
| L1 volatility + regime | 0.759 [0.747, 0.771] | 0.509 [0.503, 0.513] | 8 / 5 |
| L2 levels | 0.733 [0.719, 0.747] | 0.502 [0.496, 0.507] | 8 / 5 |
| L3 all | 0.738 [0.725, 0.752] | 0.512 [0.504, 0.519] | 8 / 8 |
| L3a participation | 0.717 [0.703, 0.731] | 0.502 [0.496, 0.508] | 8 / 5 |
| L3b candles | 0.559 [0.543, 0.575] | 0.507 [0.499, 0.516] | 7 / 8 |
| L3c volume sequences | 0.485 [0.470, 0.499] | 0.500 [0.492, 0.508] | 6 / 5 |
| L3c contraction | 0.528 [0.518, 0.539] | 0.495 [0.490, 0.500] | 8 / 4 |
| L3d momentum | 0.548 [0.533, 0.562] | 0.512 [0.503, 0.520] | 7 / 7 |
| L3e flow | 0.528 [0.515, 0.541] | 0.505 [0.497, 0.514] | 8 / 6 |
| L4 setups + daily | 0.672 [0.656, 0.688] | 0.520 [0.510, 0.529] | 8 / 7 |
| Time of day | 0.521 [0.502, 0.538] | 0.503 [0.498, 0.508] | 8 / 5 |
| All layers | **0.813** [0.802, 0.823] | **0.520** [0.512, 0.529] | 8 / 7 |

**Reading (diagnostic only, nothing chosen):**
- The input layers describe the market well: L1, L2 and L3a each know a lot about HOW MUCH price will move in the next hour
  (0.72-0.76; all together 0.81).
- They know almost nothing about WHICH WAY (0.50-0.52).
- Part of the volatility information is scale: distances in bp and relative volume are larger when the market is busy. That is a
  real description of the state, not a bug.
- Candles, volume sequences, contraction, momentum and flow are weak on BOTH questions (volatility 0.49-0.56).

**Ledger:** strict N 428,564 -> 428,590.
