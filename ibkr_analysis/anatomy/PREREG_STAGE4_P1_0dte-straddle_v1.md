# Stage 4 P1 — Synchronized 0DTE ATM Straddle Mispricing (`RV vs Straddle IV` / VRP Timing)

**Author:** Antigravity  
**Date:** 23 Nov 2026  
**Approval / Scope:** Owner approved ("Gi") per `PROMPT_ANTIGRAVITY_2026-11-23_P1-build-P2-audit_v1.md`. **Fixed BEFORE any outcome is touched.** Claude audits code and outcome-free dry run before any real-outcome run is permitted.

---

## 1. Hypothesis & Motivation

- Our layer diagnostic (`DIAG_2026-11-23_layer-by-layer_v1.md`) proved that L1–L4 predict next-hour SPY volatility at **0.813 OOS AUC** (`8/8` years), while direction stalls at `0.50–0.55`.
- Market-maker implied volatility already prices most of the slow VIX level, so raw volatility predictability does not automatically translate into options profit. However, **intraday implied volatility** exhibits both (i) a structural **Variance Risk Premium** (`IV > RV` in calm and post-spike regimes) and (ii) **short-horizon repricing lag** relative to fast intraday realized volatility (`L1_rv60_bp`, `R_volratio`), options aggressor activity (`F_spy_act_15m`, `F_qqq_act_15m`), and the CBOE volatility curve (`VIX9D/VIX`, `VIX/VIX3M`, `VVIX`, `SKEW`).
- Pricing a **strictly 0DTE ATM straddle** with synchronized call+put prints, exact `16:00` cash intrinsic settlement (zero exit-bar noise), and an explicit spread haircut directly tests whether our 0.81 volatility state beats the options market's own implied move — with a mandatory 1-minute-delayed entry kill test to rule out stale trade-bar artifacts.

---

## 2. Data & Hard Seals

- **Window:** `2016-01-01` through `2023-12-31` ONLY. **Hard seal:** every file read filters both `trade_date <= "2023-12-31"` and `expiry <= "2023-12-31"`. The 2024–25 lockbox and Massive holdout (from 2025-11-03) are **never** opened or read.
- **SPY option trade bars (free, on disk):** `train2:~/spy_opts/{2016..2023}.parquet` (`ts`, `expiry`, `right`, `strike`, `open`, `high`, `low`, `close`, `volume`). 1-minute bar timestamps `ts` are converted from UTC to `America/New_York` (`hm = hour * 60 + minute`, bar START convention matching `spy_1m_2016_2023_panel.parquet`). Only rows with `trade_date == expiry` (0DTE) are retained.
- **SPY 1-minute panel & daily official close:** `mm/in/spy_1m_2016_2023_panel.parquet`, `mm/in/spy_daily_to2023.csv` (`close` = unadjusted official 16:00 SPY close), `mm/in/VIX_History_to2023.csv`, `mm/in/spy_dividends_to2023.csv`.
- **SPY audited minute matrix:** `mm/out/full/{base,L1,L3a,L4}/{2016..2023}.parquet`.
- **5-minute options aggressor flow:** `mm/in/options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet` (hard-cut `<= 2023-12-31`, consumed via `l3f_orderflow_v1.FlowState` + decomposed call/put/QQQ-activity columns).
- **CBOE daily volatility curve (free, hard-cut `<= 2023-12-31`):** `mm/in/cboe_vol_daily_to2023_v1.parquet` built strictly from `cboe_{vix,vix3m,vix9d,vvix,skew}_daily_pre20251103.csv` filtered to `date <= "2023-12-31"`.

---

## 3. Sessions, Rows, Strike, Entry, Exit, Haircut, and Labels

- **Eligible sessions:** Full trading days `t` in `2016-01-01 .. 2023-12-31` (`W.is_full_day[t]`, `t >= W.start_idx`) on which at least one listed SPY option in `spy_opts/` has `expiry == date[t]` (`0DTE`).
- **Decision rows:** `m in {599, 689, 779}` (`10:00`, `11:30`, `13:00` ET decision times) on full sessions; `m in {599, 689}` on the 15 scheduled NYSE early closes (`NYSE_EARLY_CLOSES`). Rows with `B_ffill == 1` at bar `m` or bar `m + 1` are skipped (and for Kill Test (a), also if `B_ffill == 1` at bar `m + 2`).
- **Strike selection (locked at bar `m`):** Let `S_m = B_close[m]` and let `KS_d` be the sorted ascending list of strikes that have both a Call and a Put listed in `spy_opts` for expiry `d` on date `d`. Select `K = argmin_{k in KS_d} |k - S_m|` (with exact ties broken to the **lower** strike). `K` is **locked at bar `m`** and is never re-selected at bar `m + 1` or `m + 2`.
- **Synchronized-print filter (zero forward-filling):**
  - **Bar `m` (input quote):** Both the 0DTE Call and 0DTE Put at strike `K` must have a trade bar at `hm == m` with `volume >= 5` **each**. Causal implied move input:
    $$\text{IM}_m = \frac{C_{\text{close}}[m] + P_{\text{close}}[m]}{S_m}$$
  - **Bar `m + 1` (entry fill):** Both the 0DTE Call and 0DTE Put at the same locked strike `K` must have a trade bar at `hm == m + 1` with `volume >= 5` **each**. Entry price (first prints of bar `m + 1`, **no delta adjustment**):
    $$P_{\text{ent}} = C_{\text{open}}[m + 1] + P_{\text{open}}[m + 1]$$
  - Rows failing either bar `m` or bar `m + 1` are **dropped**. An option price is **never** forward-filled.
  - **Kill Test (a) delayed entry (`m + 2`):** On the same locked strike `K`, additionally require both Call and Put to have a trade bar at `hm == m + 2` with `volume >= 5` **each**, with delayed entry fill $P_{\text{ent},m+2} = C_{\text{open}}[m+2] + P_{\text{open}}[m+2]$.
- **Exit (exact expiry intrinsic):**
  $$V_{\text{exp}} = |S_{\text{close}} - K|$$
  where $S_{\text{close}}$ is SPY's official 16:00 close from `in/spy_daily_to2023.csv` (unadjusted dollar close).
- **Conservative spread + fee haircut:**
  - Primary: $H = \max(\$0.06,\; 0.025 \times P_{\text{ent}})$
  - Kill Test (a) (2x haircut): $H_{2\times} = \max(\$0.12,\; 0.050 \times P_{\text{ent},m+2})$
- **Two heads (binary labels):**
  - **Short-vol head:** $y_{\text{short\_vol}} = \mathbf{1}(P_{\text{ent}} - V_{\text{exp}} - H > 0)$, with net return $r_{\text{sv}} = (P_{\text{ent}} - V_{\text{exp}} - H) / P_{\text{ent}}$.
  - **Long-vol head:** $y_{\text{long\_vol}} = \mathbf{1}(V_{\text{exp}} - P_{\text{ent}} - H > 0)$, with net return $r_{\text{lv}} = (V_{\text{exp}} - P_{\text{ent}} - H) / P_{\text{ent}}$.

---

## 4. Exact 28 Causal Inputs (All Known at Close of Bar `m`; Zero HMM)

Let $\text{rem\_min} = (779 \text{ if early close else } 959) - m + 1$ be the remaining minutes until official settlement (`360, 270, 180` on full sessions; `180, 90` on early closes). All 5-minute options flow buckets obey strict causality `stamp + 5 <= m + 1` (`n = (m - 570 + 1) // 5`, exact `0`-minute lag at `m in {599, 689, 779}`). All CBOE daily series use strictly the previous trading day's close (`date < d`, last available).

| # | Group | Input | Exact Causal Definition |
|---|---|---|---|
| 1 | Implied vs RV | `IM_m` | $(C_{\text{close}}[m] + P_{\text{close}}[m]) / S_m$ |
| 2 | Implied vs RV | `IM_vs_rv60` | $\text{IM}_m / (L1\_rv60\_bp \times 10^{-4} \times \sqrt{\text{rem\_min}/60})$ |
| 3 | Implied vs RV | `IM_vs_atr` | $\text{IM}_m / (L1\_atr\_bp\_daily \times 10^{-4} \times \sqrt{\text{rem\_min}/390})$ |
| 4 | Implied vs RV | `vix_vix3m_prev` | $\log(\text{VIX}_{t-1} / \text{VIX3M}_{t-1})$ |
| 5 | Implied vs RV | `vix9d_vix_prev` | $\log(\text{VIX9D}_{t-1} / \text{VIX}_{t-1})$ |
| 6 | Implied vs RV | `vvix_prev` | $\text{VVIX}_{t-1}$ |
| 7 | Implied vs RV | `skew_prev` | $\text{SKEW}_{t-1}$ |
| 8 | Implied vs RV | `R_volratio` | `L1_rv60_bp` / median of `L1_rv60_bp` at same minute `m` over prior 20 trading sessions (`shift(1).rolling(20, min_periods=20).median()`) |
| 9 | Regime/Context | `L1_rv60_bp` | Audited L1 60-min realized vol (bp) at bar `m` |
| 10 | Regime/Context | `L1_atr_bp_daily` | Audited L1 previous-day daily ATR14 (bp) |
| 11 | Regime/Context | `L4_vix_prev` | Previous-day VIX close |
| 12 | Regime/Context | `L4_vix_pct252_prev` | Previous-day VIX 252-day percentile rank |
| 13 | Regime/Context | `L3a_rvol_15m` | Audited L3a 15-min relative volume |
| 14 | Regime/Context | `L3a_rvol_1h` | Audited L3a 60-min relative volume |
| 15 | Regime/Context | `abs_gap_atr` | $|B\_gap\_bp| / L1\_atr\_bp\_daily$ |
| 16 | Regime/Context | `R_er_30` | 30-min close-to-close efficiency ratio at bar `m`: $|c_k - c_{k-30}| / \sum_{j=k-29}^{k} |c_j - c_{j-1}|$ (`0` if denom `== 0`) |
| 17 | Regime/Context | `R_er_60` | 60-min close-to-close efficiency ratio at bar `m` |
| 18 | Regime/Context | `range_pos_dist` | $|R\_range\_pos - 0.5|$ where $R\_range\_pos = (B\_close - B\_lo\_sofar) / (B\_hi\_sofar - B\_lo\_sofar)$ (`0.5` if range `== 0`) |
| 19 | Regime/Context | `B_minutes_to_close` | Remaining minutes in session at bar `m` |
| 20 | Regime/Context | `L4_dow` | Day of week (`0 = Mon .. 4 = Fri`) |
| 21 | Flow/Activity | `F_spy_act_15m` | SPY total option volume in last 3 completed 5m buckets / prior 20-session median at same bucket index (exact `FlowState`) |
| 22 | Flow/Activity | `abs_F_spy_np_15m` | $|F\_spy\_np\_15m|$ (magnitude of 15m SPY net aggressor premium ratio) |
| 23 | Flow/Activity | `abs_F_spy_np_sess` | $|F\_spy\_np\_sess|$ (magnitude of session-so-far SPY net aggressor premium ratio) |
| 24 | Flow/Activity | `F_spy_pc_sess` | $\log((\text{put\_vol}_{\text{sess}} + 1) / (\text{call\_vol}_{\text{sess}} + 1))$ |
| 25 | Flow/Activity | `F_spy_call_aggr_15m` | $\sum_{3}(\text{call\_ask\_prem} - \text{call\_bid\_prem}) / \sum_{3}(\text{call\_prem})$ (`0` if denom `== 0`, NaN on missing day) |
| 26 | Flow/Activity | `F_spy_put_aggr_15m` | $\sum_{3}(\text{put\_ask\_prem} - \text{put\_bid\_prem}) / \sum_{3}(\text{put\_prem})$ (`0` if denom `== 0`, NaN on missing day) |
| 27 | Flow/Activity | `F_spy_aggr_share_15m` | $\sum_{3}(\text{call\_ask\_vol} + \text{call\_bid\_vol} + \text{put\_ask\_vol} + \text{put\_bid\_vol}) / \sum_{3}(\text{call\_vol} + \text{put\_vol})$ (`0` if denom `== 0`, NaN on missing day) |
| 28 | Flow/Activity | `F_qqq_act_15m` | QQQ total option volume (`call_vol + put_vol`) in last 3 completed 5m buckets / prior 20-session rolling median (`shift(1).rolling(20, min_periods=20).median()`) at same bucket index (exact `F_spy_act_15m` formula applied to QQQ) |

*(Note: If `L1_atr_bp_daily` or `L1_rv60_bp` is `<= 0` or `NaN` on any row, ratio features `#2, #3, #15` stay `NaN` and are imputed to `0.0` — the training median — inside `robust()` per split.)*

---

## 5. Model, Scaling, Weights, and Validation (A1–A4 Fixes)

- **Scaling (per split, training rows only):** Robust standardization `z = clip((x - med_tr) / iqr_tr, -4, +4)` with `iqr_tr = q75 - q25` (fallback `1.0` if `<= 1e-12`), `NaN -> 0.0`.
- **Sample weights (per split, training rows only — equal per calendar year, equal per row-time, AND explicitly class-balanced):**
  - Base weight: `w_0 = np.ones(len(tri))` (uniform base per row before balancing, so no single outlier return skews small 2016–17 year counts).
  - Iterative proportional fitting (raking, 20 iterations) over three marginals strictly on training rows `tri`:
    1. Equal total weight per **calendar year** present in `tri` (so 2023 with 250 0DTE days does **not** dominate 2016 with 72 0DTE days);
    2. Equal total weight per **row-time** (`599, 689, 779`);
    3. Equal total weight per **class** (`sum(w[y == 1]) == sum(w[y == 0])`).
  - Final weights rescaled to mean `1.0`. Both `LogisticRegression` and `LGBMClassifier` are fitted with `class_weight=None` and `sample_weight=w`, avoiding LightGBM's known `class_weight="balanced"` + `sample_weight` imbalance mismatch and ensuring both members have identical exact 50/50 weighted class mass on every split!
- **Ensemble (50/50 mean probability):**
  - `LogisticRegression(C=0.01, max_iter=2000)`
  - `LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=max(50, int(0.04 * len(tri))), n_estimators=100, learning_rate=0.03, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=25.0, random_state=42 + split_idx, verbose=-1)`
- **Validation:** Exact purged calendar-year CPCV (`N = 8`, `k = 2`, `28` splits, `7` paths, `calendar_year_cpcv_masks` with 1-session embargo). Every row receives 7 OOS predictions averaged via `np.nanmean(preds, axis=1)`.

---

## 6. Report, Kill Tests, Pass Rule, and Ledger

- **Reported per head (primary and Kill Test (a)):**
  - Pooled OOS AUC with **97.5% day-block bootstrap interval** (`2,000` resamples);
  - Mean per-year OOS AUC, per-year AUCs (`2016..2023`), count of years `> 0.50` and `> 0.53`;
  - Half-sample AUCs separately: **`2016–2019`** and **`2020–2023`**;
  - In-sample AUC and in-sample–OOS gap;
  - Rows per year after the synchronized-print filter;
  - Top/bottom decile win rates and input-group contribution shares (`Implied vs RV`, `Regime/Context`, `Flow/Activity`).
- **Kill Tests (mandatory, run as part of the fast gate):**
  - **(a) Stale-print & spread stress test:** Entry delayed 1 full minute to bar `m + 2` (`C_open[m+2] + P_open[m+2]`, requiring synchronized `volume >= 5` on both legs in bar `m + 2`) with **2x haircut** `max($0.12, 5.0% * P_ent_m2)`. **KILLED** if pooled OOS AUC drops `> 0.03` vs primary OR falls `< 0.58`.
  - **(b) Temporal-regime stability test:** Each half (`2016–2019` and `2020–2023`) must independently achieve OOS AUC `>= 0.58`.
- **PASS rule (per head — ALL required):**
  1. Pooled OOS AUC `>= 0.60`;
  2. 97.5% day-block CI lower bound `> 0.54`;
  3. At least `6 / 8` calendar years `> 0.53`;
  4. Kill Test (a) survived (drop `<= 0.03` AND stressed AUC `>= 0.58`);
  5. Kill Test (b) survived (`AUC(2016-19) >= 0.58` AND `AUC(2020-23) >= 0.58`).
- **Caveat for full money test:** Even if a head passes this fast gate at `>= 0.60`, any live/money test requires real **OPRA bid/ask quotes** (paid data, owner's decision) because trade bars + haircut are a first-look screen only.
- **Ledger:** `2` primary heads (`short_vol`, `long_vol`) + `2` Kill Test (a) stressed heads = **`4` trials**.

## RESULT (Claude, 23 Nov 2026, run 14:56-15:02 AEST on train2 after Claude's audit PASS; `stage4_P1_out_v1/`): FAIL both heads
| Head | Base win | OOS AUC [97.5%] | Mean per-year | Years > 0.53 | 2016-19 / 2020-23 | In-sample | m+2 + 2x haircut | PASS |
|---|---|---|---|---|---|---|---|---|
| short-vol | 60.6% | **0.497** [0.469, 0.525] | 0.497 | 1 / 8 | 0.481 / 0.503 | 0.608 | 0.487 | no |
| long-vol | 35.8% | **0.525** [0.496, 0.554] | 0.513 | 1 / 8 | 0.530 / 0.512 | 0.606 | 0.538 | no |

**Reading:**
- Selling a synchronized 0DTE ATM straddle at 10:00 / 11:30 / 13:00 and holding to expiry won 60.6% of the time after the haircut (a
  descriptive base rate, not a money result; losses are larger than wins).
- But the layers' strong next-hour volatility knowledge (0.81) does NOT tell which straddles are mispriced: about 0.50 out of sample.
  The options market's same-day price already contains it.
- Ledger +4 -> strict N 428,617 (with P2).
