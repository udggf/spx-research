# Stage 3 L3f - options order flow as new direction information (Claude, 23 Nov 2026; fixed BEFORE any outcome is touched)
Owner, 23 Nov 2026: "I would like to fix spy model first". Plan accepted with "Sounds good go":
1. C1 / C2 full tests as approved;
2. add order flow as a new input layer: identification check, then a paired fast gate;
3. only if the flow adds, rebuild the exits around the predicted move size.

This document fixes step 2 before it runs.

## Why
- The layer-by-layer diagnostic (`DIAG_2026-11-23_layer-by-layer_v1.md`) found that L1-L4 hold almost no hour-ahead DIRECTION
  information (0.50-0.52) while describing the SIZE of the move well (0.81).
- All L1-L4 inputs come from SPY's own price and volume. Options order flow is the one independent source on disk.
- In L3e, SPY's flow agreed with SPY's move in the same 5 minutes 68-85% of the time, by year. Whether it LEADS has never been
  tested.

## Data (free, on disk; lockbox sealed)
- **File:** `D:\0dte\market_data\hf_gemini\options_flow_5m_universe_pre20251103.parquet`. Every read keeps New York dates <=
  2023-12-31 only; 2024-25 is never read.
- **Symbols:** SPY, QQQ, IWM, the only index ETFs with all of 2016-23. The others start in Oct 2021.
- **Fields:** call / put volume and premium, split into trades at the ask and at the bid. There are 81 five-minute buckets a day,
  stamped 09:30 .. 16:10 New York time.
- **Causality:** a bucket stamped S is used at decision row m only if S + 5 <= m + 1 (the decision time). This rule is safe whether
  the stamp marks the bucket's start or its end. The identification step also reports which convention fits the data.

## The L3f inputs (12, fixed)
**Conventions:**
- Windows count only completed buckets: last 3 (15 minutes), last 12 (60 minutes), and the session so far.
- A window with no option volume gives 0 for the ratios. A missing day stays NaN (the training median is imputed, as for every
  input).

| # | Input | Definition |
|---|---|---|
| 3 | `F_spy_nf_{15m,60m,sess}` | SPY net aggressor volume ratio = sum[(call_ask - call_bid) - (put_ask - put_bid)] / sum(call_vol + put_vol) |
| 3 | `F_spy_np_{15m,60m,sess}` | The same with premiums (dollar-weighted) |
| 1 | `F_spy_pc_sess` | log((put_vol + 1) / (call_vol + 1)), session so far |
| 1 | `F_spy_act_15m` | SPY total option volume in the last 3 buckets / median of the same window over the previous 20 sessions (non-directional) |
| 2 | `F_qqq_np_{15m,sess}` | QQQ net aggressor premium ratio |
| 2 | `F_iwm_np_{15m,sess}` | IWM net aggressor premium ratio |

- **C1 (trigger decisions, direction s):** every directional input is multiplied by s, as for C1b. `F_spy_act_15m` is not aligned.
- **C2 (fixed times, long and short heads):** raw values.

## Step A - identification (inputs and the SAME-window SPY move only; no forward outcome)
- **Claim:** net aggressor flow describes buying vs selling pressure over its own window.
- **Yardstick:** the SPY price change over the same window (the L3e rule).
- **PASS:** balanced accuracy >= 65% in every year 2016-23 for `F_spy_nf_15m` and `F_spy_np_15m`.
- **Reported only:** QQQ / IWM against the same SPY window, and the bucket-convention check (agreement with the SPY bar starting vs
  ending at the stamp).
- **A failure here stops the test:** the layer would not measure what it claims.

## Step B - paired fast gate (only if step A passes)
**Rows, model and validation** are exactly the approved C1 and C2 fast gate (`stage3_fastgate_v1.py`):
- C1 = 58,240 trigger decisions, 41 fixed inputs + direction + 13 family flags.
- C2 = rows 599 / 689 / 779 / 869, long and short heads, 41 fixed inputs.
- Same model (L2 logistic C = 0.1 + depth-2 LightGBM, mean of the two), 28 purged calendar-year splits, per-split HMM (seed 42 +
  split), uniqueness weights.

**Sanity:** the baselines must reproduce the fast gate within 0.0005 (C1 0.5308, C2 long 0.5337, C2 short 0.5339), or the run stops.

| Candidate | Inputs |
|---|---|
| C1f | C1 + the 12 aligned L3f inputs |
| C2f long / short | C2 + the 12 raw L3f inputs |

**Pass rules (C1f at 95%; C2f heads at 97.5%, the Bonferroni levels used for C2):**
- **Q1 gate:** pooled out-of-sample AUC >= 0.53, the interval excludes 0.50, and at least 6 of 8 years are above 0.50.
- **Q2 flow adds:** the paired AUC(with flow) - AUC(baseline) on the same rows, from 2,000 day-block resamples. The interval must
  exclude 0, and the difference must be positive in at least 5 of 8 years.
- **Going further:** only Q1 AND Q2 sends a candidate to a full test, which needs its own short pre-registration and the owner's
  word.

**Reported, never used to choose:**
- the in-sample vs out-of-sample gap;
- the decile win rates;
- the mean absolute contribution of the order-flow inputs (logistic coefficient x standardised value; LightGBM `pred_contrib`).

## Ledger and honest prior
- **Strict N:** 428,590 -> 428,593 (C1f, C2f long, C2f short). The baselines are reproductions of trials already counted.
- **Prior:** this is the only untested input that is not built from SPY's own price and volume. Contemporaneous agreement (68-85%)
  does not imply that it leads, and a lead of minutes may be gone by the decision. It may well fail.
- **If it fails:** the free information for SPY direction is used up; the remaining choices are paid data or stopping.

## RESULT (23 Nov 2026, 11:45-12:01 AEST; train2, 925 s; `stage3_L3F_out_v1/`)
**Step A (identification): PASS.** SPY net option flow agrees with SPY's move over the same 15 minutes in every year:
- volume-weighted: 74.3-86.4%;
- premium-weighted: 72.6-82.9%.

The bucket stamp is the bucket START (79% agreement vs 60% for the end convention), so the causality rule (stamp + 5 <= decision
time) is exact.

**Step B (paired fast gate).** The baselines reproduced the approved fast gate exactly: C1 0.5308, C2 long 0.5337, C2 short 0.5339.

| Candidate | Baseline AUC | With flow AUC [interval] | Years > 0.5 | Delta AUC [interval] | Delta > 0 years | Q1 | Q2 | Go |
|---|---|---|---|---|---|---|---|---|
| C2f long (97.5%) | 0.5337 | **0.5489** [0.5286, 0.5695] | 8 / 8 | **+0.0152** [+0.0027, +0.0283] | 6 / 8 | PASS | PASS | **YES** |
| C2f short (97.5%) | 0.5339 | **0.5539** [0.5317, 0.5755] | 8 / 8 | **+0.0199** [+0.0065, +0.0342] | 6 / 8 | PASS | PASS | **YES** |
| C1f (95%) | 0.5308 | 0.5326 [0.5239, 0.5414] | 8 / 8 | +0.0018 [-0.0027, +0.0063] | 5 / 8 | PASS | FAIL | no |

**Reported only:**
- The flow inputs carry about 16% (logistic) and 20% (LightGBM) of the C2 models' total absolute contribution.
- Both C2 heads lose ground in 2016 and 2021 and gain most in 2020.
- Top-decile win rate: C2 long 60.1% (vs 59.0% without flow); C2 short 54.3% (vs 50.3%).
- The in-sample gap is unchanged (0.627 -> 0.631).

**Conclusion (as pre-registered):**
- Order flow adds direction information to the fixed-time-to-close decisions (C2): the first independent source that does.
- It does not add at the trigger events (C1).
- C2f may go to a full test; that needs its own short pre-registration and the owner's word.
- The C1 full test stays as pre-registered, without flow.
- **Ledger:** strict N 428,593.
