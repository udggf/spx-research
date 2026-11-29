# Stage 4 S1: single-stock options flow → same-stock direction to the close (Claude, 23 Nov 2026, 17:05 AEST)
**Owner:** "keep improving" (Databento set aside). Fixed BEFORE any outcome is touched. Fast gate only: out-of-sample AUC.

## Why this test
- **Antigravity's second opinion:** free SPY direction tops out near 0.55-0.56 (`SECOND_OPINION_ANTIGRAVITY_2026-11-23_whats-failing_v1.md`).
- **Where the flow went into SPY tests:** SPY's own options flow was the only free source that added direction (L3f). AAPL and TSLA flow entered SPY only as one market-wide input (`F_megacap_np_sess` in P2).
- **What is untested:** whether a stock's OWN options flow predicts that stock's own direction.
- **Literature:** informed trading moves into single-stock options, much less into index options (Easley, O'Hara & Srinivas 1998; Pan & Poteshman 2006; Hu 2014, option order imbalance predicting stock returns). That is an economic reason to expect more information than on SPY.
- **Names:** AAPL and TSLA, the only stocks with their own 5-minute flow for all of 2016-2023 on disk. The other names start in 2021-22.

## Data (all cut to NY dates <= 2023-12-31; nothing later is read)
- **Bars:** `market_data\hf_gemini\{aapl,tsla,qqq}_stock_1m_pre20251103.parquet`.
  - Timestamps are true UTC: the open volume spike is at 14:30 UTC in winter and 13:30 UTC in summer. They are converted to New York time.
  - Regular hours only, minutes 570-959.
  - Prices are split-adjusted (TSLA 2016-01-04 = 15.57).
  - The extract is built by `build_S1_bars_v1.py` and refuses any date > 2023-12-31.
- **Flow:** `options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet` (last date 2023-12-29). The causal rule is the L3f one: a bucket stamped S is used only once S + 5 <= decision time.
- **VIX:** `cboe_vix_daily_pre20251103.csv`, the previous day's close, as a 252-day percentile.

## Rows and labels
- **Days:** 2016-2023 days with >= 300 regular-hours bars for the stock and a flow day.
  - Early closes (`NYSE_EARLY_CLOSES`) use times 599 / 629 / 689 / 719 and a flat bar at 777.
- **Decision minutes (P2's eight):** m in {599, 629, 689, 719, 779, 809, 869, 899}.
- **Prices:**
  - entry = open of bar m + 1;
  - exit = open of bar 958 (778 on early closes).
  - A row is skipped if either bar is missing.
- **Labels:**
  - long net = (exit - entry) / entry - 2 bp;
  - short net = (entry - exit) / entry - 2 bp;
  - y = net > 0.
- **Cost assumption:** the 2 bp round-trip cost is fixed now. SPY's $0.029 is about 1 bp, and single stocks are wider. AUC is barely sensitive to it.

## Inputs (25)
### Own-stock flow (16)
- **Twelve inputs from the audited L3f code** (`l3f_orderflow_v1.FlowState`), unchanged, applied to a renamed copy of the extract (own stock -> "SPY" slot, SPY -> "QQQ" slot, QQQ -> "IWM" slot):
  - own net flow: 15m, 60m, session;
  - own net premium: 15m, 60m, session;
  - own put / call log ratio, session;
  - own activity, 15m vs its 20-day median;
  - SPY net premium: 15m, session;
  - QQQ net premium: 15m, session.
- **Four decomposed inputs (P2 code):**
  - own call aggressor premium, session;
  - own put aggressor premium, session;
  - own previous-day net premium;
  - own previous-day put / call ratio.

### Price context (9)
- minutes to close;
- gap / ATR;
- return since 09:30 / (ATR x sqrt(elapsed / 390));
- 15-minute return / (ATR x sqrt(15 / 390));
- distance to session VWAP / (ATR x sqrt(60 / 390));
- position in the day's range;
- 60-minute realised volatility / ATR;
- QQQ return since 09:30 / (QQQ ATR x sqrt(elapsed / 390));
- VIX 252-day percentile (previous day).

**Definitions:**
- ATR = mean of the previous 20 sessions' true range / close, in bp, from prior days only.
- Returns are clipped to [-4, 4].

## Model and validation (P2's, unchanged)
- **Scaling and weights:**
  - robust median / IQR scaling, clipped to [-4, 4], NaN -> 0;
  - return-magnitude weights (capped at 3), raked to equal mass per time of day and per class.
- **Model:** logistic regression (C = 0.005) + LightGBM (depth 2, 4 leaves, min_child 150, 100 trees, learning rate 0.03, reg_lambda 25), averaged.
- **Validation:**
  - purged calendar-year CPCV, 8 years, 28 splits, seeds 42 + split;
  - each row's 7 out-of-sample predictions are averaged.
- **Fits:** per stock, two variants on identical splits, seeds and weights:
  - **FLOW**, all 25 inputs;
  - **PRICE**, only the 9 price-context inputs.

## Evaluation and the pass rule (owner's bar), per stock and head
- **Reported:**
  - pooled out-of-sample AUC with a **98.75%** day-block interval (Bonferroni over 4 heads, 2,000 resamples);
  - per-year AUC;
  - the in-sample minus out-of-sample gap;
  - top / bottom decile win rates;
  - the flow share of contributions;
  - AUC by decision time;
  - the paired Delta = FLOW - PRICE, with a day-block interval.
- **PASS only if all hold:**
  - FLOW AUC >= **0.60**;
  - interval lower end > 0.50;
  - >= 7 / 8 years > 0.50;
  - gap <= 0.05;
  - paired Delta interval lower end > 0 (the flow is the reason).
- **Otherwise:** report and stop. No input, time or threshold is tuned afterwards.

## Control (a null benchmark, not a chosen configuration)
- **SHUFFLE:** FLOW refitted with the 16 flow inputs permuted across days within the same year and decision minute (seed 11).
- **Expected:** AUC close to PRICE. If SHUFFLE scores well above PRICE, there is a leak, and the result is void.

## Ledger
- +8 (4 FLOW heads + 4 PRICE heads); strict N 428,619 -> 428,627. The control is not counted.

## Prior (before data)
- **Expected:** FLOW AUC 0.54-0.58, with TSLA (heavy retail flow) likelier above AAPL.
- **0.60:** possible but not likely.
- **On a pass:** this would be a single-stock model, not SPY. The 2024-25 lockbox stays sealed until the owner opens it.

## RESULT (23 Nov 2026, 17:20 AEST; train2, 548 s; `stage4_S1_out_v1/`): FAIL. TSLA's own flow adds real direction information, but no head reaches 0.60.
| Stock / head | FLOW AUC [98.75%] | Years | Gap | PRICE | Delta FLOW - PRICE [98.75%] | SHUFFLE (leak control) | Top-10% win vs base |
|---|---|---|---|---|---|---|---|
| AAPL long | 0.544 [0.522, 0.567] | 8 / 8 | 0.040 | 0.543 | +0.001 [-0.019, +0.019] | 0.540 | 0.549 vs 0.491 |
| AAPL short | 0.542 [0.519, 0.565] | 7 / 8 | 0.042 | 0.543 | -0.001 [-0.021, +0.018] | 0.540 | 0.527 vs 0.478 |
| TSLA long | 0.556 [0.534, 0.579] | 7 / 8 | 0.031 | 0.530 | **+0.026 [+0.006, +0.046]** | 0.530 | 0.564 vs 0.504 |
| TSLA short | 0.560 [0.538, 0.581] | 7 / 8 | 0.029 | 0.529 | **+0.031 [+0.011, +0.051]** | 0.529 | 0.556 vs 0.476 |

**Reading:**
- **No leak:** SHUFFLE equals PRICE, so the flow gain is real.
- **TSLA:** own flow adds +0.03, the same size as SPY's L3f gain.
  - By year: 0.48 in 2016 (like every SPY flow test), up to 0.62 in 2018.
  - By time: it rises through the day, 0.54 at 10:00 to 0.57 at 14:30.
- **AAPL:** own flow adds nothing. Price context alone gives 0.54.
- **Three instruments now converge:** SPY C2f 0.549 / 0.554, TSLA 0.556 / 0.560, AAPL 0.544 / 0.542. Free aggressor-signed flow carries about +0.02-0.03 of AUC, and the ceiling is about 0.56 at intraday-to-close horizons.

**Ledger:** +8 -> strict N 428,627.
