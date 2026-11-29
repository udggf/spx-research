# Stage 4 L5-G - dealer-gamma-conditioned last-half-hour momentum (Claude, 23 Nov 2026; owner "Go"). Fixed BEFORE any outcome is
touched.

**Source:** Baltussen, Da, Lammers & Martens (JFE 2021), from `research\papers\PAPERS_L5_forced_flows_2026-11-23.md` section 1:
- the return up to the last 30 minutes predicts the last 30 minutes;
- for the S&P 500, only when dealers are net SHORT gamma.

**Our record:** G2, the unconditional version, failed on 22 Nov. The gamma condition is new.

## Rows and label
- **Rows:** one per FULL session 2016-2023, at the decision row m = 929 (the 15:29 bar closes = 15:30). Early closes are excluded;
  rows with a forward-filled minute at 929 / 930 are skipped.
- **Label:** entry at the 15:30 bar open (930), exit at the 15:58 bar open (958, the flat bar); net = side x (exit - entry) - $0.029,
  divided by the entry.
- **Two heads:** y_long = long net > 0, y_short = short net > 0.

## Inputs (24; causal at 15:30)
| # | Input | Definition |
|---|---|---|
| 1 | `r_rod` | close(929) / previous close - 1 (Baltussen's "rest of day", prior close to 15:30) |
| 2-3 | `r_first30`, `r_mid` | close(599) / previous close - 1; close(929) / close(599) - 1 |
| 4-6 | `GP_today`, `GP_5d`, `GP_20d` | **Free flow-based dealer-gamma proxy:** -[sum(call_ask_vol - call_bid_vol) + sum(put_ask_vol - put_bid_vol)] / sum(call_vol + put_vol) for SPY options, over today's completed buckets / the previous 5 sessions + today / the previous 20 sessions + today. Customers net BUYING options (calls or puts) means dealers net SHORT gamma: a negative GP |
| 7-8 | `r_rod_x_GP5`, `r_rod_x_GP20` | r_rod x GP_5d, r_rod x GP_20d (the mechanism's interaction, explicit for the linear member) |
| 9-20 | the 12 L3f flow inputs at 15:30 | `l3f_orderflow_v1.FlowState` (completed buckets) |
| 21-24 | `rv_atr`, `gap_atr`, `vwap_h`, `L4_vix_pct252_prev` | as P2 |

## Model and validation (the P2 settings; one row per day, so no overlap weights)
- **Scaling:** robust per split (training median / IQR), clipped to [-4, 4].
- **Members:** LogisticRegression(C = 0.005, class_weight balanced) + LightGBM(depth 2, 4 leaves, min_child 150, 100 trees, lr 0.03,
  subsample 0.8, colsample 0.8, lambda 25, balanced); the mean of the two.
- **Validation:** purged calendar-year CPCV, 28 splits; each row's 7 out-of-sample predictions are averaged.

## Reported
**Per head:**
- pooled out-of-sample AUC with a 97.5% day-block interval;
- the mean per-year AUC;
- years > 0.5;
- the in-sample gap;
- the AUC on the negative-GP days (GP_5d in its lowest tercile, with tercile cut-offs from each split's training rows) vs the rest.

**Mechanism check (descriptive, also reported):** OLS slope of the last-28-minute return on r_rod, by GP_5d tercile (cut-offs over
2016-23), for all years and for 2016-19 / 2020-23. The paper predicts a positive slope that is largest in the negative-GP tercile.

## Pass rule
- **PASS, per head:** pooled AUC >= 0.60, the interval's lower end > 0.50, >= 6 of 8 years above 0.50.
- **If it is not met but the negative-GP-day AUC is >= 0.60** (an interval > 0.5 and >= 6 / 8 years computed on those days), a
  GATED follow-up (trade only negative-GP days) may be pre-registered separately. It is not decided here.

## Ledger and prior
- **Ledger:** +2 (two heads).
- **Prior:**
  - The published effect is strong historically, but its post-2015 decay is untested.
  - Our proxy is cruder than open-interest gamma: aggressor side is not the same as customer side, and there is no expiry or strike
    weighting.
  - Expected AUC 0.52-0.58 overall.

## RESULT (23 Nov 2026, 14:47-14:49 AEST; train2, 68 s; `stage4_L5G_out_v1/`): NOT PASS; no gated follow-up
**Run note:** the first launch stopped in the descriptive slope check because 1 session (0.05%) lacks a previous close (NaN). That
check now skips non-finite rows. No result had been produced; the rerun is identical otherwise.

**Mechanism check** (OLS slope of the last-28-minute return on the return from the prior close to 15:30, by GP_5d tercile):

| Period | Dealers short (neg GP) | Middle | Dealers long (pos GP) |
|---|---|---|---|
| 2016-23 | +0.016 (t 1.49, n 666) | **+0.039 (t 4.13)** | +0.000 (t 0.03) |
| 2016-19 | -0.002 (t -0.10) | +0.036 (t 2.46) | +0.001 (t 0.12) |
| 2020-23 | +0.020 (t 1.43) | +0.041 (t 3.40) | -0.001 (t -0.06) |

- **The last-half-hour momentum exists in our data** (2016-23, both halves). It vanishes on days our free proxy says dealers are LONG
  gamma, as the paper predicts.
- **It is not strongest on the most-negative-proxy days.** The proxy is cruder than open-interest gamma.
- **The effect is small:** about 4% of the day's move carries into the last 28 minutes.

**Model:**

| Head | OOS AUC [97.5%] | Mean per-year | Years > 0.5 | In-sample | Neg-GP days AUC |
|---|---|---|---|---|---|
| long | 0.531 [0.501, 0.562] | 0.537 | 7 / 8 | 0.636 | 0.522 [0.475, 0.571], 5 / 8 |
| short | 0.546 [0.516, 0.575] | 0.544 | 7 / 8 | 0.631 | 0.508 [0.459, 0.559], 3 / 8 |

**Verdict:** below the owner's 0.60 bar, and the negative-GP days are not better. The mechanism is real but too small to rank
28-minute direction at 0.60.

**Ledger:** strict N 428,611 (P1 / P2 not yet run).
