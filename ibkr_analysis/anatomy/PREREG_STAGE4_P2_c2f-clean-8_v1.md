# Stage 4 P2 - "C2f-Clean-8": method-fixed order-flow direction model at 8 times (Claude, 23 Nov 2026; owner "Gi")
**Source:** Antigravity's Proposal 2 (`PROPOSALS_ANTIGRAVITY_2026-11-23_improve-auc_v1.md`), with Claude's audit change: ALL 8 decision
times, not "13:00-15:00 only" (that choice was made after seeing results).

**Fixed BEFORE any outcome is touched.** Antigravity audits the code before the run.

## Rows and label
- **Rows:** 599, 629, 689, 719, 779, 809, 869, 899 (10:00, 10:30, 11:30, 12:00, 13:00, 13:30, 14:30, 15:00) on full sessions; 599, 629,
  689, 719 on early closes. Rows with a forward-filled minute at m or m + 1 are skipped. 2016-2023.
- **Label:** exactly C2. Entry at the next-bar open, exit at the flat-bar open (958 / 778), $0.029 / share; y_long = long net > 0,
  y_short = short net > 0. Two heads.

## Inputs (25; all causal at row m; flow from completed 5-minute buckets, stamp + 5 <= decision time)
| # | Input | Definition |
|---|---|---|
| 1-3 | `F_spy_np_{15m,60m,sess}` | SPY net aggressor premium ratio (as L3f) |
| 4-5 | `F_spy_nf_{15m,sess}` | SPY net aggressor volume ratio (as L3f) |
| 6-7 | `F_spy_call_aggr_{15m,sess}` | sum(call_ask_prem - call_bid_prem) / sum(call_prem) |
| 8-9 | `F_spy_put_aggr_{15m,sess}` | sum(put_ask_prem - put_bid_prem) / sum(put_prem) |
| 10 | `F_spy_aggr_share_15m` | sum(call_ask_vol + call_bid_vol + put_ask_vol + put_bid_vol) / sum(call_vol + put_vol) |
| 11 | `F_spy_pc_sess` | log((put_vol + 1) / (call_vol + 1)), session |
| 12 | `F_spy_act_15m` | as L3f |
| 13-14 | `F_qqq_np_sess`, `F_iwm_np_sess` | as L3f |
| 15 | `F_megacap_np_sess` | (AAPL + TSLA) net aggressor premium / (AAPL + TSLA) total premium, session |
| 16-17 | `F_spy_np_prevday`, `F_spy_pc_prevday` | the same as #1 (session) and #11 over the PREVIOUS session's buckets |
| 18 | `D_np15_resid` | `F_spy_np_15m` minus its OLS fit on r15 = SPY 15-minute return / (daily ATR fraction x sqrt(15 / 390)). The OLS is fitted on the split's TRAINING rows only |
| 19 | `D_npsess_resid` | the same for `F_spy_np_sess` on rsess = SPY return since 09:30 / daily ATR fraction |
| 20 | `B_minutes_to_close` | |
| 21 | `gap_atr` | `B_gap_bp` / `L1_atr_bp_daily` |
| 22 | `vwap_h` | (close - `B_vwap_hlc3`) in bp / (`L1_atr_bp_daily` x sqrt(60 / 390)) |
| 23 | `R_range_pos` | (close - session low) / (session high - session low) |
| 24 | `rv_atr` | `L1_rv60_bp` / `L1_atr_bp_daily` |
| 25 | `L4_vix_pct252_prev` | |

No HMM; none of the 45-column pool.

## Model, scaling, weights (Antigravity's A1-A4 fixes)
- **Scaling:** per split, robust: (x - training median) / training IQR, clipped to [-4, +4]; missing -> 0 (the median).
- **Weights:**
  - w = min(abs(net return) / daily ATR fraction, 3), on the head's own net return;
  - then rescaled so that each of the 8 times has the same mean weight;
  - plus `class_weight = "balanced"` in both members.
- **Members:**
  - LogisticRegression(C = 0.005, class_weight balanced, max_iter 2000);
  - LightGBM(max_depth 2, num_leaves 4, min_child_samples 150, n_estimators 100, learning_rate 0.03, subsample 0.8, subsample_freq 1,
    colsample_bytree 0.8, reg_lambda 25, class_weight balanced, seed 42 + split);
  - the mean of the two probabilities.
- **Validation:** the same purged calendar-year CPCV (28 splits, 7 paths); each row's 7 out-of-sample predictions are averaged.

## Report and pass rule (per head; at 97.5% as for C2)
**Reported:**
- the pooled out-of-sample AUC with a 97.5% day-block interval (2,000 resamples);
- the mean per-year AUC;
- years above 0.50;
- the in-sample AUC and the gap;
- top / bottom decile win rates;
- the share of the order-flow inputs (1-19) in the absolute contributions.

**PASS (the owner's bar + Antigravity's falsification):**
- pooled AUC >= 0.60;
- the interval's lower end > 0.50;
- >= 7 of 8 years above 0.50;
- in-sample minus out-of-sample <= 0.05.

**Reading:**
- A pass makes it a full-test candidate (own short pre-registration, the owner's word).
- Antigravity's median expectation is about 0.58. Landing at 0.57-0.59 says share direction on free data tops out just below the bar;
  P3 (activity-gated) would then be the last free direction test.

## Ledger
Strict N 428,609 -> 428,611 (two heads).

## AMENDMENT 1 (23 Nov 2026 ~14:55 AEST, BEFORE any run): Antigravity's audit fixes (`AUDIT_ANTIGRAVITY_2026-11-23_stage4-P2_v1.md`)
- **M1:** the daily ATR is NaN on 2016-01-04 (all 8 rows), which would make every training weight NaN. ATR for weights and scaling now
  falls back to the training-period median when it is missing.
- **M2:** `class_weight="balanced"` combined with return-magnitude sample weights left LightGBM unbalanced. Now:
  - the weights are raked (20 passes) so each time of day AND each class has equal weighted mass;
  - `class_weight=None` in both members.
- **S1:** the session-return regressor for `D_npsess_resid` is scaled by sqrt(elapsed minutes / 390).
- **S2:** both residual regressors are clipped to [-4, 4].
- **S3:** dead variables removed.

Nothing else changes: rows, label, inputs, model settings, validation and the pass rule are as above.
**Code sha after the fixes:** d65064cf6394e4e1...

## RESULT (23 Nov 2026, 14:56-14:58 AEST; train2, 86 s; `stage4_P2_out_v1/`): FAIL (below 0.60)
| Head | OOS AUC [97.5%] | Mean per-year | Years > 0.5 | In-sample (gap) | Top-decile win vs base | Flow share (lr / gb) |
|---|---|---|---|---|---|---|
| long | 0.536 [0.514, 0.557] | 0.541 | 7 / 8 | 0.573 (0.037) | 56.2% vs 51.4% | 0.73 / 0.74 |
| short | 0.548 [0.525, 0.568] | 0.545 | 7 / 8 | 0.580 (0.032) | 52.4% vs 46.1% | 0.72 / 0.72 |

**By year (long / short):**
- 2016: 0.483 / 0.483
- 2017: 0.530 / 0.545
- 2018: 0.542 / 0.546
- 2019: 0.550 / 0.547
- 2020: 0.556 / 0.555
- 2021: 0.544 / 0.545
- 2022: 0.550 / 0.564
- 2023: 0.572 / 0.575

**Reading:**
- The method fixes cut overfitting (in-sample 0.63 -> 0.57-0.58), and the flow now carries about 72% of the model.
- But out-of-sample direction stays about 0.54-0.55, the same ceiling as C2f. Antigravity's median expectation (0.58) was not
  reached.
- Under Antigravity's own rule, P3 (activity-gated) is not triggered (P2 < 0.57).
- **Observation, not a test:** the per-year AUC rises over time (2023 the highest at 0.57). Every 2016 is below 0.5.

**Ledger:** +2.
