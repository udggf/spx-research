# RESULT 2026-12-12 - 15m in-window IMPROVEMENT 2 (in-window features + 10-seed ensemble) - **GATE 1 FAIL -> v2 dropped**

PREREG imp2-features-ensemble + amendment 1 (comparator = v1 10-seed ensemble, gain >= 0.0005). Verdict computed by `iw15_imp2_gates_v1.py`
(first run crashed writing JSON - numpy bools - after the numbers were computed; fixed and re-run, same inputs). Logs `train2_results/imp2_{run,val}_v1.log`, `imp2_gates_v1.json`.

## Gate 1 - Binance validation 1 Sep - 11 Nov 2026 (163,120 rows), models cut 1 Sep
| logloss | v1 | v1 10-seed | v2 seed 0 | v2 10-seed |
|---|---|---|---|---|
| all tau | 0.43415 | **0.43408** | 0.43412 | **0.43411** |
| tau 600-871 | 0.60684 | 0.60681 | 0.60683 | 0.60682 |
| tau 300-600 | 0.46424 | 0.46415 | 0.46420 | 0.46419 |
Paired day-clustered (71 days) v2 ens - v1 ens, tau 300-871: +0.000025 [-0.000027, +0.000077] -> v2 is not better (needed <= -0.0005). Slopes 0.98-0.99 both.
## Gate 2 (spent PMData, WF-M, diagnostic): v2 +1.93c (1,147 fills, b 0.33) vs v1 +1.30c (1,166, b 0.25) -> pass, but irrelevant once Gate 1 fails.
## Why it failed
The new inputs (lock share, sd left, D in sd, 5m strike gap) restate what the fair value P_fair / z already contains (Fable's warning); the trees find nothing new in them.
The ensemble alone gains ~0.0001 (noise-sized). Better probabilities from Binance alone are exhausted; the remaining question is information beyond the Polymarket price.
## Consequence
v2 not taken to the judge or live. Item 3 runs on v1 (WF-M grid), as the driver did.
