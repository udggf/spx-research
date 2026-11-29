# Short-term direction where it already leans: high-volatility days and fresh downturns (route 1, pre-registered)

Filed 2026-11-26 09:03 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Stop looking at selling options and all that, focus on
directionality". Route 1 of the three proposed (the recommended one). Research, not advice.

## Known before (disclosed)
- Every general direction model scored 0.50-0.56 out of sample (owner's bar for a money test: 0.60).
- OPT-1 (24 Nov) found direction leaning most in two conditions, from models fitted on ALL rows: the top third of yesterday's VIX rank
  (direction targets 0.520 on average across indicator groups, best families 0.54-0.56) and the 1-hour state "new down" (code -1; 0.520).
  15 minutes was the best timeframe for most families.
- Never tried: a model FITTED ONLY on those conditions (all earlier models learned from every kind of day and were only read by condition).

## Data and rows
- SPY 1-minute panel and the full minute matrix 2016-2023 (`~/mm/out/full`: 926 usable columns after the audited exclusions, same
  loader as OPT-1) plus the 12 SPY / QQQ / IWM option order-flow inputs (`l3f_orderflow_v1.FlowState`). Option-quote inputs are not
  used (they exist only on option-expiry days).
- Decision rows: every full trading day (no early closes), one minute in five from 10:00 to 15:00 on OPT-1's rotating grid.
- **Conditions (fixed):** HV = yesterday's VIX 252-day percentile in its top third (cut point from 2016-2019 rows); ND = 1-hour state -1
  ("new down").
- **Targets:** SPY up or down over the next 15 minutes, the next 60 minutes, and to 15:55 (sign of the change in SPY's 1-minute close).

## Models (fixed, no tuning)
- M1: OPT-1's P2 pair (logistic regression C = 0.005 + LightGBM depth 2, 100 trees, averaged), inputs scaled by median / IQR from
  training rows, classes balanced.
- M2: a deeper LightGBM (depth 4, 31 leaves, 400 trees, learning rate 0.03, at least 300 rows a leaf, 80% rows and columns), same inputs.
- Fit on **2016-2019 rows of the condition only**; read on **2020-2023 rows of the same condition**. Beside each: the same model fitted on
  ALL 2016-19 rows and read on the same condition rows (does fitting on the condition help?).

## Reading (fixed)
12 cells (2 conditions x 3 targets x 2 models). A cell **PASSES** only if, on 2020-2023: AUC >= 0.60, the day-block bootstrap 95% interval
is above 0.50, and every one of the 4 years is above 0.50. A pass earns a money test, filed separately before it runs (owner's rule).
No pass: route 1 is closed, and the next step is the owner's choice between routes 2 and 3.

---

## PARTIAL RESULT, RUN STOPPED BY THE OWNER (26 Nov 2026 ~09:06 AEST; train2 `~/mm/out/DIRHV/run.out`)
Owner: "don't commit too much input this time, I will start with a lean input list". The run was stopped after 4 of 12 cells (all at 15 min):
| Condition, next 15 minutes | M1 (P2 pair) | M2 (deeper trees) | Fitted on all rows instead |
|---|---|---|---|
| High-VIX third (read on 20,945 rows) | 0.514 [0.503, 0.526], 4 of 4 years | 0.510 [0.500, 0.521] | 0.511 / 0.510 |
| New 1-hour downturn (12,900 rows) | 0.501 [0.487, 0.515] | 0.502 [0.489, 0.517] | 0.505 / 0.507 |
Far below the 0.60 bar; fitting on the condition did not help (within 0.004 of fitting on all rows). The 60-minute and to-close cells
were not run. Route 1 continues with a LEAN input list (owner), in a new file.
