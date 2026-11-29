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
| 1 (26 Nov 11:20 AEST) | baseline 18 | 0.509 [0.499, 0.519] | 0.515 [0.495, 0.538] | 0.510 [0.466, 0.550] | no |

### Run 1 notes (baseline 18, 26 Nov 2026 11:20 AEST; optB_out_v1\lean_holdout_run1_baseline.json)
- The check reproduces the earlier lean run exactly (fit 2016-19, read 2020-23: 0.514 / 0.523 / 0.530), so the rebuilt inputs match.
- On 2024-25: 15 min 0.509 (2024 0.517, 2025 0.498), 60 min 0.515 (0.523 / 0.506), to the close 0.510 (0.497 / 0.526). The most confident
  10% of up calls were up 54% against a 52-55% base. Strongest inputs: distance from yesterday's close, prior-day high / low, VIX rank, gap.
- Reading: the baseline lean list keeps a faint lean (0.51-0.52) on unseen years, smaller than in 2020-23, and nowhere near 0.60. This is the
  number any added input has to improve on.

### Runs 2-4 planned (26 Nov 2026 16:04 AEST, clock-read 06:03 UTC, BEFORE running): patterns WITH inputs
Owner, 26 Nov 2026: "not closed, just we missing things, what if we add inputs to those" (patterns alone were luck-level in the
pattern atlas; the question is whether a pattern means something only in the right context). Runner `pattern_plus_inputs_v1.py`
= this runner plus the 664 pattern states of `pattern_atlas_v1.py` as 0/1 inputs, and a second, deeper model:
- **M1** as before (logistic C 0.005 + LightGBM depth 2, 100 trees).
- **M2** LightGBM depth 4 (16 leaves), 400 trees, learning rate 0.03, at least 300 moments a leaf, 30% of inputs a tree, L2 25:
  deep enough for "pattern x context x context" combinations.
- Run 2: baseline 18, M2 (does depth alone help?). Run 3: baseline 18 + patterns, M1. Run 4: baseline 18 + patterns, M2.
Fit 2016-23, read 2024-25, same pass rule. Also reported: AUC on the moments where at least one fresh / just-confirmed pattern on 15m,
1h or 4h bars is on (where a pattern exists to be read in context). Three more looks at 2024-25 (4 in total).

### Runs 2-4 RESULT (26 Nov 2026 16:12 AEST, clock-read 06:12 UTC; train2 `~/mm/route4`, `pattern_plus_inputs_v1.py` -> `optB_out_v1\pattern_plus_inputs_v1.json`): NO PASS, PATTERNS ADD NOTHING
| Run | Inputs / model | 15 min | 60 min | To close | Pass |
|---|---|---|---|---|---|
| 1 | baseline 18, M1 | 0.509 | 0.515 | 0.510 | no |
| 2 | baseline 18, M2 (deep) | 0.509 [0.499, 0.520] | 0.516 [0.496, 0.535] | 0.514 [0.472, 0.550] | no |
| 3 | 18 + 664 patterns, M1 | 0.502 [0.492, 0.514] | 0.514 [0.495, 0.534] | 0.514 [0.474, 0.551] | no |
| 4 | 18 + 664 patterns, M2 (deep) | 0.508 [0.498, 0.520] | 0.515 [0.495, 0.535] | 0.511 [0.471, 0.547] | no |
- The models did use the patterns (34-53% of the tree gain went to pattern inputs, e.g. 4h bearish harami, daily tweezer top, daily narrow
  ranges), but the AUC on 2024-25 did not move: the pattern splits fit 2016-23 and did not carry over.
- The "pattern moments" subset did not work as planned: 15m / 1h / 4h Crabel range states are almost always fresh somewhere, so the subset
  covered 100% of moments and equals the full AUC. Not re-run (it would be a fifth look).
**Reading.** Patterns in context (pattern x levels x VIX x trend x flow, up to 4-way splits) add nothing over the 18 lean inputs on unseen
years. Four looks at 2024-25 used.
