# Stage 3 - DRAFT pre-registration (Claude, 23 Nov 2026; for owner approval BEFORE anything is run)
Owner: "Continue we will improve this."

**Starting point.** Stages 1 and 2 failed, and the Stage 2 failure was audited as genuine overfitting:
- out-of-sample AUC 0.50, in-sample 0.67;
- even the linear model reaches only 0.53 in-sample.

**The rule:** the 2016-23 results have been SEEN. Every Stage 3 choice below is fixed before running, and every configuration
is a counted trial (strict ledger 428,558 + Stage 3). The 2024-25 lockbox and the Massive holdout stay the only clean test.

## 1. What changes, and the diagnosed cause each change answers
| Diagnosed cause | Stage 3 rule |
|---|---|
| Nonlinear members memorised noise (LightGBM 0.64, MLP 0.67 in-sample) | Only (a) L2 logistic regression and (b) LightGBM with max_depth 2, num_leaves 4, min_child_samples 1,000, monotone constraints off. No neural network. |
| Choosing 48 of 926 features by importance inside training creates chance winners | A FIXED compact feature set, listed in section 3 before any run (about 40 columns, one per concept). No feature selection by outcome anywhere. |
| A decision every 5 minutes with 60-minute labels means about 12 overlapping labels per sample | Decisions only at the sampling points of each candidate (section 2), so samples are far more independent. |
| The 1.5x target was rarely reached (90% time exits) | Barriers that are reachable inside the horizon (section 2), or a horizon to the close. |

## 2. Candidates (each one a counted trial; the owner picks which run)
- **C1. Structural events.**
  - Decide only at the minute after a Layer 4 kit setup event (the 72 combinations, any timeframe) or a frozen Layer 2 touch.
  - Trade the setup's own direction (setups) or the reversal side (touches).
  - Label: triple barrier with SL = TP = 1.0 x H_atr, H = 60 minutes. The model decides take or skip.
- **C2. Fixed times to the close.**
  - Decide at 10:00, 11:30, 13:00 and 14:30 (rows 599, 689, 779, 869).
  - Label: net return from the next-bar open to the 15:58 flat time, long or short (the model picks the side or cash).
  - At most 4 decisions a day, so labels overlap far less.
- **C3. Volatility (diagnostic input, not a trading test).**
  - Same fixed times as C2. Label: the realised range of the next 60 minutes is above its own time-of-day median from the
    previous 60 sessions.
  - Expected to be predictable. Its use is sizing or a later options stage, never a share P&L claim by itself.

## 3. Fixed compact feature set (all already in the audited matrix; none chosen by outcome)
| Concept | Columns |
|---|---|
| Time | `t`, `B_minutes_to_close` |
| L1 structure | `L1_ruleA_{1m,15m,1h,4h,daily}`, `L1_state_{15m,1h,daily}`, `L1_dH_bp_{15m,1h,daily}`, `L1_dL_bp_{15m,1h,daily}` |
| Volatility | `L1_rv60_bp`, `L1_atr_bp_daily`, `L4_vix_prev`, `L4_vix_pct252_prev` |
| L2 levels | `L2_{PDH,PDL,PDC,ORH,ORL,POC,VAH,VAL}_d_bp`, `L2_sw15m_up1_d_bp`, `L2_sw15m_dn1_d_bp`, `L2_swdaily_up1_d_bp`, `L2_swdaily_dn1_d_bp` |
| L3a participation | `L3a_rvol_{15m,1h,daily}`, `L3a_xform_ratio_15m` |
| Session | `B_gap_bp` |
| L4 context | `L4_B_cumrsi2_prev`, `L4_B_above200_prev`, `L4_dow`, `L4_tdom` |

That is 39 columns, plus the 4 HMM regime probabilities fitted inside each training split as before.

## 4. Fast gate (cheap, CPU, minutes; no replay, no P&L)
- Same purged calendar-year CPCV (28 splits, 7 paths, nested), but only model fit and out-of-sample probabilities.
- Report per candidate: pooled out-of-sample AUC with a 95% day-block bootstrap interval; AUC per year; in-sample AUC (the
  overfit gap).
- **PASS** = pooled out-of-sample AUC >= 0.53 AND the 95% interval excludes 0.50 AND at least 6 of 8 years above 0.50.
- Only C1 / C2 candidates that pass go to step 5. C3 is reported, never traded.

## 5. Full test (only for fast-gate passes)
The Stage 2 machinery unchanged: replay with costs and rails, the three gates, Holm across every model scored, DSR on the full
ledger, the frozen model, PBO.
- Frozen-model classes are defined in an importable module.
- `pickle.load` is tested in a fresh process (standing rule from the Stage 2 audit).

## 6. Honest prior
- Hour-ahead SPY direction looked efficient in Stage 2 and in the earlier 0DTE work, so C1 / C2 may well fail the fast gate.
  That is a cheap, clean answer.
- C3 is likely to pass, but on its own it does not make money in shares.

## OWNER APPROVAL (23 Nov 2026, before anything is run)
**Owner's answers:**
- Candidates: **"C1 structural events, C2 fixed times to close, C3 volatility (input only)"**.
- Gate bar: **"Yes, use it"**.

The details below are fixed now, before any code runs.

### A. C1 events and inputs
**Events:**
- Kit setups: the 72 `L4s_*_age` columns. An event is the first row where the age becomes 0 (the setup's bar closed).
  Direction comes from `L4S_SETUP_DIRECTIONS_v1.csv` (37 long, 35 short; directions only, no thresholds).
- Layer 2 touches: every row where an `L2_<level>_touch` (15 day levels) or `L2_sw<tf>_touch` (4 timeframes) is not 0.
  Side +1 (support test from above) gives long; -1 gives short.

**Decision row:** the first labelled row (574 .. flat - 10, every minute) at or after the event row; if there is none that
day, row 574 of the next session. Daily and VIX-lagged setups therefore decide at 09:34. Events with the same (date, row,
direction) merge into one sample.

**Inputs:**
- the 39 fixed columns + the 4 HMM columns;
- the event direction;
- 13 event-family flags (several can be on at once): NISON, SEQ, BULK-harmonic (ABCD / XABCD / Bat / Crab / Gartley),
  BULK-chart (flag / HTflag / Vtop), GRIMES, CARVER, CRABEL, THARP, AVWAP, OWN_rev, DAILY rules (CONNORS / DAVEY / GIOT),
  L2-day touch, L2-swing touch.

**Label:** the Stage 2 triple-barrier builder with SL = TP = 1.0 x H_atr (H_atr = the previous day's ATR14 x sqrt(60 / 390)),
H = 60, entry at the next-bar open, stop first, $0.029 / share; y = net return in the event direction > 0.

### B. C2
**Rows:** 599, 689, 779, 869 on full sessions; 599 and 689 on early closes.

**Label:**
- entry = the open of m + 1; exit = the open of the flat bar (958, or 778 on early closes); no stop or target;
- net = side x (exit - entry) - $0.029, divided by entry;
- y_long = (long net > 0), y_short = (short net > 0).
- The long and short heads are 2 tests; each uses a 97.5% interval (Bonferroni).

### C. C3
**Rows:** as C2.

**Label:**
- the range = (max high - min low over bars m + 1 .. m + 60) / entry;
- y = range > the median of the same row's range over the previous 60 sessions (strictly earlier days); rows without 60
  earlier values are dropped.

### D. Model (every candidate)
Per split, on the training years only:
- **Data prep:** NaN -> the training median; standardised with training statistics.
- **Members:**
  - LogisticRegression(penalty L2, C = 0.1, max_iter 2000);
  - LightGBM(max_depth 2, num_leaves 4, min_child_samples 1000, n_estimators 200, learning_rate 0.05, subsample 0.8,
    subsample_freq 1, colsample_bytree 0.8, reg_lambda 10, seed = 42 + split).
- **Prediction:** the mean of the 2 probabilities.
- **Sample weights:** AFML average uniqueness over [entry, exit] in global minutes.
- **HMM:** CausalStickyHMM(3 states, kappa 10, 25 iterations) fitted on the training years' row 569, forward-filtered (as in
  Stage 2).
- **CPCV:** N = 8 years, k = 2, 28 splits; purge plus a 1-session embargo.

### E. Metrics
- Each event's 7 out-of-sample predictions (one per path) are averaged.
- **Pooled AUC** with a 95% interval (97.5% for the C2 heads) from 2,000 day-block bootstrap resamples.
- **AUC per year.**
- **In-sample AUC:** fitted once on all events.
- **PASS** as in section 4 (pooled AUC >= 0.53, interval excludes 0.50, at least 6 / 8 years > 0.50).

### F. Ledger
4 tests (C1, C2-long, C2-short, C3), so the strict N goes 428,558 -> 428,562.

### G. Count correction (before any run)
The section 3 list has **41** columns, not 39: time 2 + L1 structure 14 + volatility 4 + L2 12 + L3a 4 + session 1 + L4
context 4. The LIST is what is fixed; only the stated count was wrong. With the 4 HMM columns that makes 45 (C1 adds the
direction and 13 family flags).

### H. Clarification before the full test (23 Nov 2026, from the engine re-audit; nothing run)
**C1 tie rule:** when a long and a short trigger share a decision minute and both clear the threshold, the one with the higher
probability is taken. This is a mechanical necessity of the single-position engine and was not written above.

**Ledger at launch:** 428,593 + 4 per full-test candidate + 8 (the L3f robustness fits) = 428,613 for C1, C2 and C2f.
