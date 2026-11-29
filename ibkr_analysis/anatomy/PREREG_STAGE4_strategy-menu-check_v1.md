# Stage 4 step 1 - strategy menu check (Claude, 23 Nov 2026; owner "I agree but regime shd be assessed on every decision point
because it changes"). Fixed BEFORE any outcome is touched. Diagnostic, not a money test.

## Idea
- The layers know the REGIME (how busy the next hour will be: 0.74-0.81; whether a trend is confirmed), not the direction
  (0.50-0.52).
- Different strategies win in different regimes. A model that is asked "will THIS strategy win from here?" can use the regime
  knowledge even when direction alone is a coin flip.
- **Step 1** measures, strategy by strategy, how well the layers predict that.
- **Step 2** (the chooser + a full test) is allowed only for strategies whose out-of-sample AUC is >= 0.60 (the owner's bar).

## Decision points
- Every 30 minutes: rows 599, 629, ..., 899 (10:00 .. 15:00, 11 a day) on full sessions; 599 .. 719 on early closes.
- Rows with a forward-filled minute at m or m + 1 are skipped.
- Every strategy is evaluated at every decision point where it is ARMED (its condition holds at row m, using only data up to the
  close of bar m).

## The strategy menu (6; conditions and exits fixed now from the frozen layers; no tuning)
**Shared conventions:**
- H = the previous day's ATR(14) x sqrt(60 / 390), in dollars (the C1 / Stage 2 hourly unit).
- Entry at the open of bar m + 1.
- Stops are checked on every bar from the entry bar, stop first (a bar that opens beyond the stop fills at its open).
- A target is checked on the bar CLOSE and filled at the next bar's open.
- A time exit fills at the open of bar entry + 60, capped at the flat bar (958; 778 on early closes).
- Costs are $0.029 a share for the round trip.
- **Label** = the trade's net return > 0.

| # | Strategy | Armed when (at row m) | Direction | Exit |
|---|---|---|---|---|
| S1 | Trend continuation | `L1_state_1h` is +2 or -2 (a confirmed 1h trend) AND `L1_state_15m` has the same sign | the 1h trend | stop 1 H; time 60 min |
| S2 | Fade to VWAP | abs(close - `B_vwap_hlc3`) >= 1 H | towards VWAP | target = VWAP at the decision; stop 1 H; time 60 min |
| S3 | Opening-range breakout | m >= 629 and the close is above ORH (long) or below ORL (short) (`L2_ORH_d_bp` > 0 / `L2_ORL_d_bp` < 0) | the break | stop 1 H; time 60 min |
| S4 | Level reversal | a day-level or swing-level test (`L2_*_touch`, 19 columns) in rows m-29 .. m; the latest test's side | +1 support -> long, -1 resistance -> short | stop 1 H; time 60 min |
| S5 | Order flow into the close | `F_spy_np_sess` != 0 | sign of `F_spy_np_sess` | hold to the flat bar |
| S6 | Kit setups | at least one 15m / 1h `L4s` setup at age 0 at row m; the sum of their directions != 0 | sign of that sum | stop 1 H; target 1 H (on the close); time 60 min (C1's exit) |

## Inputs (the same for every strategy; all causal at row m)
- **C2f's inputs:** 41 fixed + 12 order flow (`l3f_orderflow_v1`) + the 4 daily HMM columns.
- **The strategy's direction**, plus the 4 directional flow ratios multiplied by it (so the model sees whether the flow agrees with
  the trade).
- **Intraday regime, refreshed at every decision point (the owner's point):**
  - `R_volratio` = `L1_rv60_bp` / its median at the same minute over the previous 20 sessions;
  - `R_er_30`, `R_er_60` = efficiency of the last 30 / 60 one-minute closes (abs(net move) / the sum of abs(1-minute moves));
  - `R_range_pos` = (close - session low so far) / (session high - session low so far).

## Model, validation, report
**Model:** exactly the fast gate (L2 logistic C = 0.1 + depth-2 LightGBM, the mean of the two; 28 purged calendar-year splits;
per-split HMM; uniqueness weights over [entry, exit]). One model per strategy.

**Reported per strategy:**
- the rows armed and the base win rate;
- the pooled out-of-sample AUC with a 95% day-block interval (2,000 resamples);
- years above 0.50 and the in-sample AUC;
- the top-decile win rate;
- the mean absolute contribution of the 4 intraday regime inputs (do they matter?).

**Step 2 eligibility (written now):** out-of-sample AUC >= 0.60 AND the interval's lower end > 0.50 AND >= 6 of 8 years above
0.50. Strategies below that are dropped from the chooser.

## Ledger and prior
- **Strict N:** 428,603 -> 428,609 (6 strategy models).
- **Prior:**
  - S2 (fade) and S1 (trend) depend most on the regime and have the best chance.
  - S5 is C2f-like (about 0.55 expected).
  - S3, S4 and S6 have failed as money tests before.
  - Reaching 0.60 is not guaranteed for any of them.

## RESULT (23 Nov 2026, 13:34-13:49 AEST; train2, 892 s; `stage4_menu_out_v1/`): NO strategy reaches 0.60, so there is no step 2
| Strategy | Rows armed | Base win | Mean net / trade | OOS AUC [95%] | Years > 0.5 | In-sample | Top-decile win | Regime-input share (lr / gb) |
|---|---|---|---|---|---|---|---|---|
| S1 trend continuation | 6,847 (31%) | 48.1% | -1.66 bp | **0.486** [0.469, 0.503] | 2 / 8 | 0.607 | 45.7% | 0.03 / 0.06 |
| S2 fade to VWAP | 1,673 (8%) | 44.3% | -2.81 bp | **0.466** [0.435, 0.496] | 3 / 8 | 0.603 | 36.9% | 0.05 / 0.00 |
| S3 opening-range breakout | 12,535 (57%) | 48.9% | -0.84 bp | 0.543 [0.531, 0.555] | 8 / 8 | 0.602 | 52.1% | 0.04 / 0.06 |
| S4 level reversal | 14,120 (64%) | 47.2% | -1.84 bp | 0.532 [0.522, 0.543] | 8 / 8 | 0.584 | 49.9% | 0.03 / 0.05 |
| S5 order flow into the close | 21,989 (100%) | 49.7% | -0.72 bp | 0.533 [0.515, 0.550] | 8 / 8 | 0.619 | 55.3% | 0.03 / 0.03 |
| S6 kit setups | 12,212 (56%) | 47.6% | -0.79 bp | 0.529 [0.518, 0.540] | 8 / 8 | 0.591 | 50.5% | 0.04 / 0.08 |

**Reading:**
- Every strategy loses money on its own after costs (-0.7 to -2.8 bp).
- None reaches the owner's 0.60 bar.
- The regime-dependent strategies (trend, fade) score BELOW 0.50 out of sample while fitting 0.60 in sample: overfitting, with no
  repeatable regime-strategy link.
- The intraday regime inputs carry only 3-8% of the models' weight.
- The steady ones (breakout, level reversal, flow, setups) sit at 0.53-0.54, the same ceiling as every direction label before.
- The regime knowledge (busy vs quiet) does not turn into knowing which share strategy will win.

**Ledger:** strict N 428,609.
