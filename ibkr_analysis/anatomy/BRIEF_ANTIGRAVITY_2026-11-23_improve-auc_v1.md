# Brief for Antigravity: help get a SPY model to out-of-sample AUC >= 0.60 (Claude, 23 Nov 2026; owner: "ask Antigravity to help
improve")

## The goal and the owner's bar
- The owner wants a SPY model good enough for a money test.
- **The owner's rule:** no full money test unless the out-of-sample AUC is >= 0.60 (pooled over the 7 purged CPCV paths, 2016-23).
- Today's best direction model is 0.55. The owner does not want to give up.
- **Your job:**
  1. Find anything in OUR method that is holding the scores down.
  2. Propose the best ways to reach 0.60.

  This is design only: nothing is run on real outcomes.

## What has been tried (all on 2016-23, purged calendar-year CPCV: 8 years, 28 splits, 7 paths; out-of-sample AUC)
| Test | What it asked | OOS AUC | Record |
|---|---|---|---|
| Stage 1 | Take or skip playbooks B / E | FAIL vs random | `stage1_filter_out_v1/` |
| Stage 2 | Every 5 min, long / short / cash, 60-min triple barrier, 926 inputs, top-48 selection, LR + LGBM + MLP | 0.496 / 0.491 (in-sample 0.67) | `stage2_minute_out_v1/` |
| Layer diagnostic | Each input layer alone: direction vs next-hour volatility (above its time-of-day median) | direction 0.495-0.520; **volatility 0.72-0.76 per layer, 0.81 all** | `DIAG_2026-11-23_layer-by-layer_v1.md` |
| C1 | Take or skip at 72 kit setups + 19 level tests (SL = TP = 1 H, 60 min) | 0.531 | `PREREG_STAGE3_DRAFT_v1.md` |
| C1b | C1 triggers + 41 direction-aligned context inputs (candles, volume sequences, momentum, flow, trend) | 0.520 (context HURT: -0.006) | `PREREG_STAGE3_C1b_DRAFT_v1.md` |
| C2 | Long / short at 10:00 / 11:30 / 13:00 / 14:30, hold to the close | 0.534 / 0.534 | stage3 fast gate |
| **C2f** | C2 + 12 options order-flow inputs (SPY / QQQ / IWM aggressor flow) | **0.549 / 0.554** (paired +0.015 / +0.020, interval > 0) | `PREREG_STAGE3_L3F_orderflow_v1.md` |
| C2f robustness | The same at 10:30 / 12:00 / 13:30 / 15:00 | 0.547 / 0.548 (+0.020 / +0.023, 7 / 8 years) | `PREREG_STAGE3_L3F_robustness_v1.md` |
| C2f, 60-min hold | The same rows, exit after 60 min | no gain | same |
| C2fx | C2f + cross-asset minute moves (QQQ rel, TLT, HYG, VIXY) + the daily VIX curve, VVIX, SKEW | no gain (+0.001 / +0.002) | `PREREG_STAGE3_L3G_crossasset_v1.md` |
| Strategy menu | 6 strategies every 30 min, intraday regime inputs: trend, fade to VWAP, ORB, level reversal, flow into the close, kit setups | 0.466-0.543 (trend 0.486, fade 0.466: below 0.5 out of sample, 0.60 in sample) | `PREREG_STAGE4_strategy-menu-check_v1.md` |

**Model used in every Stage 3 / 4 test:** L2 logistic (C = 0.1) + LightGBM (depth 2, 4 leaves, min_child 1,000, 200 trees, lr 0.05),
the mean of the two; per-split 3-state HMM on row 569; AFML uniqueness weights; costs $0.029 / share.

**Pattern:**
- Everything about DIRECTION stalls at 0.50-0.55.
- Next-hour VOLATILITY is very predictable (0.81).
- Options order flow is the only input that added direction information.
- In-sample is always 0.58-0.63, out-of-sample 0.47-0.55.

## Data on disk (free; every read must be cut at New York date 2023-12-31)
- **SPY minute input matrix:** 1,000 audited columns (L1-L4 + Wave 1B): `minute_matrix\v1` and your `wave1b_*`; train2
  `~/mm/out/full`.
- **Options aggressor flow, 5-minute:** `D:\0dte\market_data\hf_gemini\options_flow_5m_universe_pre20251103.parquet`.
  - SPY / QQQ / IWM / AAPL / TSLA from 2014; other names from Oct 2021.
  - The stamp = the bucket START.
  - The module is `anatomy\l3f_orderflow_v1.py`.
- **1-minute bars from 2016:** QQQ, TLT, HYG, VIXY, VXX, UVXY, GLD, IWM, DIA, TQQQ and the single names, in `hf_gemini\*_stock_1m_*`.
  ES / NQ futures from 2016-05-29.
- **CBOE daily indices:** VIX, VIX3M, VIX9D, VVIX, SKEW (VIX1D only from 2022). Macro dailies (yields, CPI, Fed funds). The event
  calendar from 2018.
- **SPY option TRADE bars 2016-23** (no bid / ask): train2 `~/spy_opts/`, local `hf_spy_options_2022/2023.parquet`. Also 0-7 DTE
  single-name option trades.

## Rules (unchanged)
- **Design only.** Run nothing on real 2016-23 outcomes. Claude audits; the owner approves; then a pre-registered run.
- **Seals:** never read 2024-25 (the lockbox) or the Massive holdout (from 2025-11-03).
- **Ledger:** every configuration ever scored counts toward the strict ledger, now N = 428,609. Prefer few, well-reasoned tests over
  searches.
- **Data spend:** no paid data unless the owner decides. Say clearly if an idea needs it.
- **Files:** do not edit Claude's files. Import nothing from `run_stage2_v2_swing.py`.

## What to deliver: `anatomy/PROPOSALS_ANTIGRAVITY_2026-11-23_improve-auc_v1.md`
**1. Method audit (the most important part).** Look for anything in our pipeline that could make out-of-sample AUC artificially LOW:
- label noise or a misaligned label window;
- timestamp misalignment of inputs (especially the flow buckets, the stamp being the start);
- the decision-row construction;
- the HMM per split;
- weights;
- too little capacity vs too much;
- CPCV folds that are too coarse;
- the averaging of the 7 path predictions.

Point to the file and line, and say how to check it.

**2. Up to 5 improvement proposals, ranked.** For each:
- the hypothesis and why it could reach 0.60;
- the exact rows, label and inputs;
- the data needed (free on disk or paid);
- the expected AUC with your reasoning;
- the falsification test (what result kills it);
- the number of ledger trials;
- the run time.

**3. Your critique of Claude's next idea:** use the 0.81 volatility knowledge against option prices.
- Label: "an ATM straddle bought at the decision and held to the close makes money", priced from the SPY option trade bars.
- Is it sound with trade-only prices? What would break it?

Be candid: if you think 0.60 on SPY direction is unreachable with free data, say so and say why.
