# Lean model + R1-R4 + overnight ES: one combined history run, then a frozen forward record (plan fixed before results)

Filed 2026-11-26 22:04 AEST (clock-read: 12:03 UTC), BEFORE any result. Owner, 26 Nov 2026: "why can't we combine that with lean model" ->
"go". Research, not advice; paper only, no orders.

## Part 1: combined history run (biased upward; stated now)
R1-R4 and the pre-open input were all chosen after looking at 2016-2025, 2024-25 included, so any 2024-25 score here flatters the
combination. It is the 6th model look at 2024-25. Fit 2016-23, read 2024-25, the lean runner's M1 (logistic C 0.005 + LightGBM depth 2,
100 trees), same decision grid, targets 15 min / 60 min / to 15:55.
- **FULL** = lean 18 + overnight ES 7 + R1-R4 flags (each rule's signal at the decision minute: +1 / -1 / 0, evaluated at EVERY decision,
  not only at the rule's own times).
- **LITE** = only inputs that can be computed live from free data (minute bars, daily bars, VIX close, ES 1-minute): distance from yesterday's
  high / low / close, from the opening-range high / low (09:30-10:00), opening gap, VIX 1-year rank, last-60-min volatility, minutes to the
  close, path efficiency since 09:31, 2-day RSI(2) sum, 15m and 5m EMA stacks, 15m RSI(14), R1-R4 flags, ES overnight return, ES pre-open
  hour (20 inputs; `combo_lib_v1.py`, the same code for history and forward).
Reported: AUC [day-block 95%] by horizon and year, next to the lean 18 (0.509 / 0.515 / 0.510) and lean 18 + overnight 7 (0.514 / 0.522 / 0.518).
PASS = the owner's bar (2024-25 AUC >= 0.60, interval above 0.50, both years above 0.50); not expected.

## Part 2: frozen forward record (the real test)
LITE refitted on all of 2016-07 .. 2025-10, frozen (`combo_lite_frozen_v1.pkl`: scaler + both members for each horizon), and scored every
5 minutes 10:00-15:00 on each new US day by the existing daily recorder (train2 `~/fwdTT`), from Yahoo bars, logging the up-probability and
the realised move. **Forward reading after 60 trading days:** AUC per horizon on the forward days; PASS = AUC >= 0.60 with a day-block 95%
interval above 0.50. One try; no refits before that reading.

---

## RESULT Part 1 (26 Nov 2026 22:07 AEST, clock-read 12:07 UTC; train2 `~/fwdTT/combo`, `combo_lite_v1.py`, `combo_full_runner_v1.py`): NO PASS (6th look at 2024-25)
| Model, read 2024-25 | 15 min | 60 min | To 15:55 |
|---|---|---|---|
| lean 18 (run 1) | 0.509 | 0.515 | 0.510 |
| lean 18 + overnight 7 | 0.514 | 0.522 | 0.518 |
| **FULL** = lean 18 + overnight 7 + R1-R4 | 0.514 [0.503, 0.524] | **0.524** [0.503, 0.544] | 0.517 [0.474, 0.554] |
| **LITE** (20 live inputs) | 0.517 [0.507, 0.530] | 0.520 [0.503, 0.539] | 0.519 [0.475, 0.560] |
- The R flags add ~0.002 at 60 min (used mostly through R2 on the 60-min and close heads); everything stays 0.51-0.52.
- LITE is as good as FULL with only free live inputs; strongest: distance from yesterday's close / high / low, VIX rank, 2-day RSI sum, gap,
  overnight ES. 2020-23 check of LITE: 0.515 / 0.528 / 0.542.

## Part 2 installed (26 Nov 2026 22:08 AEST)
LITE refitted on 2016-07-01 .. 2025-10-31 (140,207 decisions, 2,329 days) and frozen: train2 `~/fwdTT/combo/combo_lite_frozen_v1.pkl`.
The daily recorder `~/fwdTT/fwd_ta_time_v1.py` (cron 21:40-23:40 UTC weekdays) now scores it every 5 minutes 10:00-15:00 from Yahoo bars and
appends `~/fwdTT/combo_forward.csv` (up-probability for 15 min / 60 min / close, the realised move in bp, all 20 inputs). Dry run on 16-25 Nov
(temp folder, deleted): 488 rows on 8 days, every input computed. First forward day 30 Nov (27 Nov is an early close, skipped).
Reading after 60 trading days as planned.

## DISCARDED (2026-11-27 13:06 AEST, zone-aware clock)
Owner 27 Nov 2026: "The inputs we are using i dont see how this is right hmm ok discard it". Lean / LITE model discarded. train2 `~/fwdTT/fwd_ta_time_v1.py`:
`LITE_ON = False` (backup `fwd_ta_time_v1.py.bak_20261127_lite`); R1-R4 forward records unchanged; the grand book records LITE as no trade from now on.
No forward reading will be made. Rows already in `~/fwdTT/combo_forward.csv` are kept, not used.
