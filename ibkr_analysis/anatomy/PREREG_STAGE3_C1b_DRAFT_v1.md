# Stage 3 C1b - DRAFT pre-registration: model-led confirmation (Claude, 23 Nov 2026; for owner approval BEFORE anything is run)

Owner, 23 Nov 2026: some indicators "should not work by themselves ... they should only work with others when confirmed. But that
needs to be led by the model, not by us." Owner answer to the proposal: "Yes".

## 0. Why (facts already in the record; no new results used)
- **Owner rules on context:**
  - Single Nison patterns are supporting evidence, not standalone signals (21 Nov).
  - Volume reversals are to be treated with caution (22 Nov).
  - Layer 3 (3a-3e) is frozen as context (22 Nov).
  - "Prepare information; the model learns which to use" (22 Nov).
- **Stage 2 broke these rules:**
  - It decided every 5 minutes with no trigger.
  - Any input could act alone.
  - 19 of the final model's 48 inputs per head were candle (L3b) or volume-sequence (L3c) counters.
- **Confirmations were too rare to learn in Stage 2:**
  - "15m bullish engulfing within 15 bp above support on 1.5x volume" occurred in about 119 decision rows (about 40 events) out of
    112,804 training rows.
  - The tree model's minimum leaf was about 564 rows, so that combination could never get a leaf of its own.
- **C1 (fast gate PASS, AUC 0.531) has two gaps:**
  - It decides only at triggers, but its fixed 41 inputs contain no candle, volume-sequence, momentum or flow context.
  - It also treats 15 kit Nison setups and 2 kit volume-sequence setups (10,809 of 83,413 raw events) as triggers, against the
    21 Nov rule.

## 1. The structural rule (set by the owner) and what the model decides
- **Triggers** can start a trade. **Context** can only raise or lower the model's confidence in a trigger.
- The model is asked ONLY at trigger events. No row exists without a trigger, so context cannot trade alone by construction.
- **We decide:** the roles (section 2) and how context is shown relative to the trade's direction (section 3).
- **The model decides:** which context matters, how much, and in which combination with which trigger family. Nothing is selected
  or weighted by hand.

## 2. Roles
**Triggers** (as C1, section A of `PREREG_STAGE3_DRAFT_v1.md`):
- the Layer 4 kit setups;
- the Layer 2 level tests (15 day levels and 4 swing timeframes; side +1 = long, -1 = short).

**Context:**

| Family | Source | Role in C1b |
|---|---|---|
| Trend structure | L1 state and Rule A per timeframe | context |
| Location | L2 level distances | context |
| Participation | L3a relative volume | context |
| Candles | L3b, 41 Nison codes x 5 timeframes | context |
| Volume sequences and contraction | L3c, including confirmations and climax failures | context |
| Momentum | L3d (Antigravity Wave 1B) | context |
| Volume flow | L3e (Antigravity Wave 1B) | context |
| Daily backdrop | L4 VIX, cumRSI2, 200-day | context |

**Owner decision D1:** the 15 kit Nison setups (`L4s_NISON_*`) and the 2 kit sequence setups (`L4s_SEQ_*`).
- **Option A (recommended, follows the 21 Nov rule):** they become context only. They are removed as triggers, and their patterns
  stay visible to the model through the L3b / L3c context block. C1b then has its own event set, so the comparison baseline
  (C1b-base, section 5) is refitted on the same events.
- **Option B:** keep C1's event set exactly. The baseline is C1 itself (already fitted, no extra trial).

## 3. The context block CX (41 inputs, computed at the decision row; s = +1 long, -1 short)
**Conventions:**
- "Agree" = the book direction of the code equals s.
- Recency window W = 3 completed bars of the code's own timeframe (age <= 2). This is an operational choice fixed now; it will not
  be tuned.
- A missing value (warm-up) gives 0 for the aligned inputs and 5 for the room / backing inputs.
- Book directions: `nison_patterns.py` CODES and `sequences_v2.py` CODES. Contraction codes are non-directional.
- **Symmetry assumption (stated):** aligning by s assumes long and short mirror each other. C1's raw columns and the direction input
  stay in, so the model can still learn an asymmetry.

| # | Inputs | Definition |
|---|---|---|
| 5 | `CX_trend_{1m,15m,1h,4h,daily}` | s x L1_state_tf (-2..+2) |
| 4 | `CX_ruleA_{15m,1h,4h,daily}` | s x L1_ruleA_tf (-1, 0, +1) |
| 1 | `CX_room_atr` | Distance to the nearest level AGAINST the trade (above a long, below a short), in hourly ATR units, capped [0, 5] (see below) |
| 1 | `CX_backing_atr` | The same for the nearest level BEHIND the trade (below a long), capped [0, 5] |
| 2 | `CX_volbar_{15m,1h}` | s x sign(close - open of the last completed 15m / 1h bar) x min(L3a_rvol_tf, 5) |
| 10 | `CX_candle_agree_{tf}`, `CX_candle_against_{tf}` (5 timeframes) | Count of L3b codes with age <= 2 whose book direction is s / -s |
| 4 | `CX_seq_agree_{short,long}`, `CX_seq_against_{short,long}` | Count of directional L3c events (age <= 2); a climax failure (x_age <= 2) counts with its direction flipped. short = 1m + 15m, long = 1h + 4h + daily |
| 4 | `CX_seqconf_agree_{short,long}`, `CX_seqconf_against_{short,long}` | The same for confirmations (c_age <= 2) |
| 2 | `CX_contract`, `CX_widest` | Count of NR4 / NR7 / ID / IDNR4 / 2NR / 3NR / 4NR / 8NR (resp. WS4 / WS7) at age 0 on 15m and 1h |
| 3 | `CX_rsi_1m`, `CX_rsi_4h`, `CX_vwapz` | s x (L3d_rsi14_1m - 50) / 50; s x (L3d_rsi14_4h - 50) / 50; s x L3d_vwap_z_1m |
| 3 | `CX_cmf_1m`, `CX_cmf_4h`, `CX_weis_1m` | s x L3e_cmf20_1m; s x L3e_cmf20_4h; s x L3e_weis_wave_dir_1m |
| 2 | `CX_above200`, `CX_cumrsi2` | s x (2 x L4_B_above200_prev - 1); s x (L4_B_cumrsi2_prev - 100) / 100 |

**Room and backing:**
- Levels = the 15 day levels plus the nearest swing level up / down on 15m, 1h, 4h and daily (`*_d_bp` columns; d > 0 = the level
  is below price).
- One hourly ATR in bp = L1_atr_bp_daily x sqrt(60 / 390). This is the same scale as the C1 stop.

**Pre-run descriptive check (inputs only, no labels):**
- For each CX input, report the share of training events where it is non-zero.
- An input non-zero in fewer than 1,000 training events is REPORTED, not dropped. It can still act through the logistic member.

## 4. Everything else is C1, unchanged
- **Same decision row and label:** the first labelled row at or after the event; triple barrier with SL = TP = 1.0 x H_atr, H = 60,
  next-bar-open entry, stop first, $0.029 / share; events with the same (date, row, direction) merge.
- **Same model:**
  - L2 logistic regression (C = 0.1);
  - LightGBM (depth 2, 4 leaves, min_child_samples 1,000, 200 trees, learning rate 0.05, subsample and colsample 0.8,
    reg_lambda 10);
  - the mean of the 2 probabilities.
- **Same validation:** HMM per split, AFML uniqueness weights, purged calendar-year CPCV (28 splits, 7 paths, purge + 1-session
  embargo), 2,000 day-block bootstrap resamples.
- **What the model can and cannot represent:**
  - Depth-2 trees can combine two inputs per tree: a trigger family with one context input, or two context inputs at a trigger.
  - The model is deliberately left unchanged, so C1b differs from its baseline only in the context.
- **Inputs:**
  - C1b-base = C1's 41 fixed columns + 4 HMM + direction + the trigger family flags (11 under option A, 13 under option B).
  - C1b = C1b-base + the 41 CX inputs.

## 5. Questions and pass rules (fast gate; Claude runs it on train2; no replay, no P&L)
1. **Q1, C1b passes the standard gate:** pooled out-of-sample AUC >= 0.53, the 95% interval excludes 0.50, and at least 6 of 8
   years are above 0.50.
2. **Q2, the context adds:**
   - Paired on the same events: AUC(C1b) - AUC(C1b-base).
   - The 95% day-block bootstrap interval must exclude 0, AND the difference must be positive in at least 5 of 8 years.
3. **Reported but never used to choose:**
   - the in-sample vs out-of-sample gap;
   - win rate by decile;
   - mean contribution by family (section 6).
4. **Going further:** only Q1 AND Q2 sends C1b to the full test. If the context does not add, the owner's confirmation idea is
   answered (no) for this design, and the plan continues with C1 / C2 as approved.

## 6. Explanation logging ("which input was used")
**Fast gate** (Claude), for every out-of-sample prediction:
- each member's probability;
- the logistic contribution of each input (coefficient x standardised value, in log-odds) and LightGBM's own per-input
  contributions (`pred_contrib`, log-odds);
- both summed into 12 families: trigger, time, trend, location, participation, candles, volume sequences, contraction, momentum,
  flow, daily, volatility / regime;
- plus the top 5 inputs by absolute contribution for each member.

**Per split:**
- the logistic coefficients and LightGBM gain for every input;
- the fitted models, with their classes in an importable module and a fresh-process load test.

**Full test** (Antigravity's engine; also for C1 and C2): the same fields for every decision on all 7 paths, taken or skipped, and
the full per-input matrix for path 0.

The decision explorer then shows, for each trigger:
- the trigger;
- the context that agreed and disagreed;
- how much each family pushed the model's probability up or down.

## 7. Ledger and multiple testing
- **Strict N:**
  - Option A: 428,562 -> 428,564 (C1b-base and C1b);
  - Option B: 428,562 -> 428,563.
- **Full test, if reached:** Holm across every model scored goes from m = 5 to m = 6 (B, E, Stage 2, C1, C2, C1b). DSR uses the
  full ledger.

## 8. Honest prior
- Confirmation as FIXED rules did not hold in Layer 4: chosen on 2016-19, not confirmed on 2020-23, and waiting for confirmation made
  entries late.
- C1's best fifth won 50.0% against a 47.4% base.
- C1b is the fair model-led test of the idea. It may well fail Q2.
- Context that arrives AFTER the trigger is not used here, because the decision is made at the trigger. A "re-score at +5 / +10 /
  +15 minutes" variant would be a separate trial, only if Q2 passes.

## OWNER APPROVAL (23 Nov 2026, before anything was built or run)
- **D1:** "Context only (Recommended)" = **Option A**. The 15 kit Nison and 2 kit sequence setups are no longer triggers. C1b-base is
  refitted on the C1b events. Strict N 428,562 -> 428,564.
- **D2:** "Last 3 bars (Recommended)" = **W = 3** completed bars of the code's own timeframe (age <= 2).
- **D3:** "Approve, run fast gate" = **sections 3-7 approved as written**.

Implementation: `stage3_C1b_fastgate_v1.py`, which reuses `stage3_fastgate_v1.py`'s model, CPCV and judge code verbatim. Input
order: `STAGE3_INPUT_FAMILIES_v1.csv` rows `C1b_base_optA` and `C1b_optA`.

## RESULT (23 Nov 2026, 10:22 AEST = 00:22 UTC; train2, 657 s; `stage3_C1b_out_v1/`): C1b FAILS both questions, so there is no full test
- **Events:** 50,509 trigger decisions (base win rate 47.7%). 55 kit setups + 19 level-test columns; 17 NISON / SEQ setups removed
  (option A).
- **Pre-run check:** every CX input was non-zero in >= 1,000 training events in every split.
- **Fresh-process load test of a saved split model:** PASS.

| | out-of-sample AUC | 95% interval | years > 0.50 | in-sample AUC | Gate |
|---|---|---|---|---|---|
| C1b (with context) | 0.5203 | [0.5119, 0.5286] | 7 / 8 | 0.5568 | **FAIL** (Q1) |
| C1b-base (no context, same events) | 0.5265 | [0.5182, 0.5348] | 7 / 8 | 0.5495 | below 0.53 (reference only) |

- **Q2, the context adds: FAIL.**
  - AUC(C1b) - AUC(C1b-base) = **-0.0062**, 95% interval [-0.0106, -0.0020]: the context made it WORSE.
  - It was positive in 1 of 8 years (2016 only).
- **Reported only, never used to choose:**
  - Top-decile win rate: 48.9% with context vs 50.8% without.
  - The overfit gap widened from 0.023 to 0.037.
- **Descriptive (all 2016-23, already-seen years, nothing chosen):**
  - With a 3-bar window over all 41 Nison codes, an "agreeing candle" is present at 96% of triggers. Frequent minor codes
    (tweezers, doji, belt-hold, separating lines) make the candle counts almost constant.
  - The largest single context effects are 1-3 win-rate points: daily or 1h trend confirmed in the trade's direction +1.4 / +1.1
    in both halves; the last 15m bar moving our way on >= 1.5x volume +2.8 (0.8 in 2016-19, 4.9 in 2020-23).
- **Conclusion (as pre-registered):** for this design, model-led confirmation does not add. The plan continues with the C1 / C2
  full tests. Part 2 of `PROMPT_ANTIGRAVITY_2026-11-23_explanation-logging-and-C1b_v1.md` is void; Part 1 (logging) stands.
- Any narrower candle definition chosen now would be chosen after seeing this result: a new counted trial, weaker evidence, and
  the 2024-25 lockbox would be its only clean test.
- **Ledger:** strict N 428,564.
