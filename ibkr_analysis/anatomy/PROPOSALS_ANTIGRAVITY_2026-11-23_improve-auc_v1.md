# Proposals & Method Audit: Getting a SPY Model to Out-of-Sample AUC >= 0.60

**Author:** Antigravity  
**Date:** 23 Nov 2026  
**In response to:** `anatomy/BRIEF_ANTIGRAVITY_2026-11-23_improve-auc_v1.md`  
**Mode:** Design & static code audit ONLY — **zero** runs on real 2016–23 outcomes, **zero** reads of 2024–25 lockbox or Massive holdout, **zero** edits to Claude's files, **zero** paid data, **zero** imports from `run_stage2_v2_swing.py`.

---

## Executive Candid Verdict (Before the Details)

1. **Yes, our current pipeline has concrete, line-exact methodological bugs that artificially depress out-of-sample AUC** — most notably:
   - **`LGBMClassifier(min_child_samples=1000)` with `subsample=0.8`** literally shuts LightGBM **completely off** on Stage 4 `S2` (`0` splits -> `gb` share = `0.00`) and forces `C2f` (`~4,800` subsampled training rows) into degenerate depth-1 stumps unable to isolate `<20%` tail pockets;
   - **AFML `compute_uniqueness_weights` on C2 / C2f / S5** passes `returns = np.ones(...)` (discarding return-magnitude weighting) AND mathematically gives **`10:00` 2.09x the training weight of `14:30`** on C2f (and **3.0x** on Stage 4 `S5`) simply because all intraday entries share the same `15:58` exit bar — directly starving the highest-SNR late-session flow rows;
   - **Unclipped `mean/std` standardization + weak `LogisticRegression(C=0.1)` across 57 correlated features** lets March 2020 outliers explode test z-scores (crushing 2020 `C2_base` AUC to `0.5006`, the worst year of all 8) while letting 45 noisy non-flow features consume **80–84%** of total logit variance (`0.631` IS -> `0.549` OOS);
   - **Leave-2-years-out pooled ROC-AUC without class-balanced intercepts** suffers classic negative cross-fold base-rate correlation (`cov(y_bar_train, y_bar_test) < 0`), visibly dragging pooled AUC **~0.005 below mean within-year AUC** on C2 (`0.5337` vs `0.5384`) and pushing regime-varying strategies (`S1=0.486`, `S2=0.466`) **strictly below `0.50`** even for a zero-skill constant model.
2. **Even after fixing every pipeline bug, unconditional all-day SPY *direction* (`close > open`) is very unlikely to reach OOS AUC >= 0.60 with free 1m/5m data.**
   - **Quantitative ceiling:** For bivariate normal `(score, return)` with binary sign label `y = 1(r > 0)`, `AUC ≈ Φ(1.128 * ρ)`. Reaching **`AUC = 0.60`** unconditionally across all 252 trading days/year requires **`ρ ≈ 0.222`** (`R² ≈ 4.9%` of afternoon SPY variance), which corresponds to an annualized gross Sharpe of **`~2.8–3.5`** on the single most liquid, heavily arbitraged equity ETF on earth from free delayed 5-minute data. Today's **`0.5539`** (`ρ ≈ 0.12`, `R² ≈ 1.4%`) on `C2f` is already remarkably strong for free SPY direction data. Fixing our pipeline bugs + upgrading flow decomposition + focusing on late-session rows can realistically lift SPY direction to **`0.57–0.60`**, with **`0.60`** at the optimistic upper edge.
3. **Where `OOS AUC >= 0.60` *IS* genuinely reachable on SPY with free data on disk:**
   - **Volatility / options-premium mispricing** (`RV` vs synchronized ATM straddle `IV`, and residual intraday volatility expansion `|S_close - S_ent| / M_vix`), monetizing the **`0.81`** volatility predictability our layers already demonstrated;
   - **Causally gated high-SNR directional subsets** (filtering out the ~50–60% low-activity/low-imbalance coin-flip afternoons ex-ante using causal flow/vol activity), where effective `ρ` on the active subset can plausibly clear `0.22` (`AUC >= 0.60`).

---

## Section 1: Forensic Method Audit (Pipeline Drags on Out-of-Sample AUC)

Every item below was audited directly against the live code on `train2:/home/replay/mm/` and local `anatomy/`. Severity reflects estimated impact on OOS AUC.

### Summary Table

| # | Area | Severity | File & Line(s) | Effect on OOS AUC |
|---|---|---|---|---|
| **A1** | `min_child_samples=1000` + `subsample=0.8` kills LightGBM interactions | **HIGH** | `stage3_fastgate_v1.py:104`, `stage3_L3F_fastgate_v1.py:208`, `stage4_strategy_menu_v1.py:179` | Completely disables LGBM (`0` splits) on S2 (`n=1,673`); forces C2f/S1 into 2-leaf stumps unable to isolate `<20%` flow/regime tails |
| **A2** | Uniqueness weights invert time-of-day SNR (2.1x–3.0x weight on `10:00` vs `14:30/15:00`) & ignore return magnitude (`np.ones`) | **HIGH** | `stage3_fastgate_v1.py:130,195-197`, `stage3_L3F_fastgate_v1.py:237,314`, `stage4_strategy_menu_v1.py:238,243`, `a100_topdown_trainer.py:236-260` | Starves late-session high-SNR flow rows by 2–3x; treats `±$0.01` coin-flip rows identically to `±1.5%` institutional trend days |
| **A3** | Unclipped `mean/std` scaling + weak `LR(C=0.1)` + 45 noisy features dilute flow (`+0.082` IS-OOS gap; 2020 collapse to `0.5006`) | **HIGH** | `stage3_fastgate_v1.py:28-36,94-107`, `stage3_L3F_fastgate_v1.py:198-211` | Blows up 2020 test z-scores (`+10σ..+30σ`) in LR; 80–84% of logit magnitude comes from ~0.50-AUC non-flow features |
| **A4** | Leave-2-years-out negative base-rate anti-correlation in pooled ROC-AUC | **MEDIUM-HIGH** | `stage3_fastgate_v1.py:124-142`, `stage3_L3F_fastgate_v1.py:232-258`, `a100_run_wave1.py:108-150` | Costs `~0.005` on C2 (`0.5337` pooled vs `0.5384` mean-year) and drives regime-varying strategies (`S1=0.486`, `S2=0.466`) strictly `< 0.50` |
| **A5** | Binary `net_ret > 0` noise boundary & flat intraday `H` ignoring volatility U-shape | **MEDIUM-HIGH** | `stage3_fastgate_v1.py:189,199`, `a100_run_stage2_minute.py:331,351-352,371-394`, `stage4_strategy_menu_v1.py:154-165,231` | Flat `H` causes opening-hour instant whipsaws & midday dead exits; ~15–20% near-zero rows impose a mathematical AUC ceiling |
| **A6** | 5-min flow bucket alignment (clean on C2/R1, stale 1–4 min on 80% of C1 touch events) & collapsed flow representation | **MEDIUM** | `l3f_orderflow_v1.py:22-25,49`, `stage3_L3F_fastgate_v1.py:97-100,126,370` | 0-min lag on C2/R1 (verified clean), 1–4 min stale lag on C1 touches; merges call-buying & put-selling and leaves 79% spot-return collinearity un-orthogonalized |
| **A7** | Per-split `CausalStickyHMM`: spliced gaps, unsorted states, 2020 saturation, redundancy with `FIXED` | **LOW-MEDIUM** | `stage3_fastgate_v1.py:110-118`, `a100_topdown_trainer.py:151-209` | Adds 4 collinear daily-VIX noise features; Baum-Welch bridges missing test years; saturates in 2020 when 2020 is held out |
| **A8** | C1 decision-row construction (late/daily events mapped to noisy `09:34`; conflicting `±dir` rows) | **LOW-MEDIUM** | `stage3_fastgate_v1.py:219-266`, `stage3_L3F_fastgate_v1.py:330-369` | Yesterday's 15:59 setups evaluated after overnight gap at 09:34 whipsaw bar; opposite directions allowed on identical `(date, min)` |
| **A9** | Averaging the 7 path predictions (`np.nanmean(preds, axis=1)`) | **NONE (helps slightly)** | `stage3_fastgate_v1.py:132`, `stage3_L3F_fastgate_v1.py:242` | Variance reduction (7-split bagging) slightly *improves* AUC (+0.001–0.003); NOT a drag. The real issue at line 132+142 is A4 (uncalibrated cross-year intercepts) |

---

### Detailed Audit Findings & How to Check Each

#### A1. `min_child_samples=1000` with `subsample=0.8` Disables LightGBM on Smaller Samples and Destroys Interactions on C2f
- **Where:** `stage3_fastgate_v1.py:104-106`, `stage3_L3F_fastgate_v1.py:208-210`, `stage4_strategy_menu_v1.py:179-181` (and mirrored in `antigravity_replay/stage3_models.py:296-308`):
  ```python
  gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200,
                          learning_rate=0.05, subsample=0.8, subsample_freq=1, ...)
  ```
- **Why it hurts OOS AUC:**
  - Because `subsample=0.8`, every tree only sees `0.8 * n_train` rows.
  - On **Stage 4 `S2_fade_vwap`** (`n = 1,673`, 6 training years `≈ 1,250` rows), each tree sees `~1,000` rows. Splitting into two leaves with `>= 1,000` rows each requires **`>= 2,000` subsampled rows (`>= 2,500` training rows)** — mathematically impossible. Every single tree is a 1-leaf constant! This is already visible in `PREREG_STAGE4_strategy-menu-check_v1.md:72`: `Regime-input share (lr / gb) = 0.05 / 0.00` (all `gb` contributions are literally `0.000`).
  - On **C2 / C2f** (`n = 7,996`, `n_train ≈ 6,000`, subsampled `≈ 4,800`) and **Stage 4 `S1_trend`** (`n_train ≈ 5,100`, subsampled `≈ 4,100`), every leaf must contain `>= 21%–25%` of all subsampled data. Consequently: (i) LightGBM can **never** isolate high-conviction tail regimes (top/bottom 10% options flow, high-VIX stress regimes, or `late_session & strong_flow`), and (ii) once a root split partitions data unevenly (e.g., `1,500` vs `3,300`), the smaller child **cannot split again**, collapsing depth-2 trees into additive depth-1 stumps incapable of learning `regime x flow` or `time x flow` interactions!
- **How to check (outcome-free structural test):** Fit the exact `LGBMClassifier` call on synthetic data of sizes `n = 1,250`, `4,100`, and `6,000`, and inspect `gb.booster_.trees_to_dataframe().groupby("tree_index")["node_depth"].max()` and leaf count distributions. Confirm `0` splits at `n = 1,250` and fraction of `<4`-leaf trees and minimum leaf fraction at `n = 6,000`.

#### A2. Sample Weights Invert Time-of-Day Signal Quality (`10:00` Gets 2.1x–3.0x the Weight of `14:30/15:00`) and Discard Return Magnitude
- **Where:**
  - `stage3_fastgate_v1.py:130, 195-197`: `g0 = day_idx*1000 + minute + 1; g1 = day_idx*1000 + flat + 1`; `w, _ = compute_uniqueness_weights(g0[tr], g1[tr], np.ones(int(tr.sum())))`
  - `stage3_L3F_fastgate_v1.py:237, 314` (same)
  - `stage4_strategy_menu_v1.py:238, 243` (same across 11 entries/day for `S5_flow_close`)
  - `antigravity_replay/a100_topdown_trainer.py:236-260` (definition of `compute_uniqueness_weights`)
- **Why it hurts OOS AUC (two compounding distortions):**
  1. **Severe time-of-day weight inversion:** Because all C2 entries share the same exit bar (`958`), concurrency rises monotonically through the day (`1` on `[10:00,11:30)`, `2` on `[11:30,13:00)`, `3` on `[13:00,14:30)`, `4` on `[14:30,15:58]`). Exact average uniqueness `u_bar` is:
     - `10:00` (`599`): `(90*1 + 90/2 + 90/3 + 89/4) / 359 = 0.522`
     - `11:30` (`689`): `(90/2 + 90/3 + 89/4) / 269 = 0.374`
     - `13:00` (`779`): `(90/3 + 89/4) / 179 = 0.292`
     - `14:30` (`869`): `89/4 / 89 = 0.250`
     Thus **`10:00` gets 2.09x the training weight of `14:30`** (and in Stage 4 `S5_flow_close`, `10:00` gets **`~3.0x`** the training weight of `15:00`!). Yet at `10:00`, `F_spy_np_sess` has only 30 minutes of noisy opening flow trying to predict 6 hours of market action, whereas at `14:30`/`15:00` it has 5+ hours of cumulative institutional flow predicting the final 60–88 minutes into the close! Meanwhile, evaluation `roc_auc_score` weighs all timestamps equally.
  2. **Zero return-attribution weighting:** `compute_uniqueness_weights` accepts `returns` specifically for AFML Ch. 4.5.1 return-attribution (`w = u_bar * |return|`), yet every Stage 3/4 script hard-coded `np.ones(...)`. Consequently, a flat `+$0.04` coin-flip afternoon receives the exact same gradient weight as a `+$5.00` institutional trend day.
- **How to check:**
  - *Outcome-free:* Print mean `w` grouped by `minute` (`599, 689, 779, 869`) from `compute_uniqueness_weights(g0, g1, np.ones(...))` — verifies exact `2.09x` ratio (`0.522 / 0.250`).
  - *Existing saved OOS diagnostic (zero new fits):* Compute per-minute OOS AUC (`599` vs `689` vs `779` vs `869`) on the already-saved `stage3_L3F_out_v1/L3F_C2_{long,short}_oos_v1.parquet` to verify whether late-session rows carry disproportionately higher AUC than `10:00`.

#### A3. Unclipped Standardization + Weak `LR(C=0.1)` + 45 Noisy Features Dilute the One Real Signal (`+0.082` IS-OOS Gap & 2020 Collapse)
- **Where:** `stage3_fastgate_v1.py:28-36, 94-107`, `stage3_L3F_fastgate_v1.py:198-211`
- **Why it hurts OOS AUC:**
  1. **Unclipped z-scores in `prep()` (`stage3_fastgate_v1.py:94-98`):** Plain `(X - mu) / sd` with no winsorization or vol-scaling allows fat-tailed features (`L1_rv60_bp`, `L1_atr_bp_daily`, `L2_*_d_bp`, `L3a_rvol_15m`, `F_spy_act_15m`) to produce `z = +10` to `+30` on March 2020 test rows whenever 2020 is held out. Inside `LogisticRegression` (50% of the ensemble), those extreme z-scores saturate predicted probabilities to `0.001 / 0.999` and destroy ranking. **Direct evidence already in `L3F_summary_v1.json`:** `2020` was the worst year of all 8 for `C2_long_base` (**`0.5006`** vs `0.54–0.57` in other years) and `C2_short_base` (**`0.5008`**).
  2. **Basis-point distances are NOT vol-normalized:** All 12 `L2_*_d_bp` and 6 `L1_d{H,L}_bp_*` columns in `FIXED` are measured in raw basis points rather than multiples of `L1_atr_bp_daily`, making their scale 5–8x larger in 2020 (`VIX 60`) than in 2017 (`VIX 10`).
  3. **Severe over-parameterization / signal dilution:** `LogisticRegression(C=0.1)` on `n ≈ 6,000` has tiny per-sample regularization (`1/(C*n) ≈ 0.0017`) across 57 collinear features, while `LGBM` runs 200 fixed boosting rounds with no early stopping. In `L3F_summary_v1.json`, `C2f` has **`0.631` in-sample vs `0.549` OOS** (`+0.082` gap!), and the 45 weak non-flow features (which `DIAG_2026-11-23_layer-by-layer_v1.md` showed have `0.50–0.52` direction AUC) still account for **84.2%** of LR's total absolute logit (`1 - 0.515/3.259`) and **79.9%** of LGBM's (`1 - 0.255/1.268`), drowning out the 12 options-flow inputs in noise.
- **How to check (outcome-free):** Compute max/99.9th-percentile `|Zte|` per feature across the 28 splits when 2020 is in the test pair (check how many features exceed `|z| > 8`), and inspect the condition number / VIF of the 57-column `Xa` matrix.

#### A4. Leave-2-Years-Out Negative Cross-Fold Intercept Bias in Pooled ROC-AUC
- **Where:** `stage3_fastgate_v1.py:124-142`, `stage3_L3F_fastgate_v1.py:232-258`, `stage4_strategy_menu_v1.py:239-252`, `a100_run_wave1.py:108-150`
- **Why it hurts OOS AUC:**
  - In leave-2-years-out CPCV (`N=8, k=2`), whenever a bear/low-win-rate year like **2022** is held out, the 6 training years have a **higher** base rate -> models predicting on 2022 have a **higher intercept** (`mean(p_hat)`). Conversely, when a bull/high-win-rate year like **2017** or **2021** is held out, 2022 is inside the training set -> models predicting on 2017/2021 have a **lower intercept**.
  - Because `cov(mean(y_train), mean(y_test)) < 0` mathematically in every K-fold CV without balanced class weights, pooling raw probabilities across years creates systematic discordant cross-year pairs (`high-p_hat 2022 loss` ranked above `low-p_hat 2017 win`).
  - **Direct evidence already in `L3F_summary_v1.json` & `PREREG_STAGE4`:**
    - `C2_long_base`: mean of the 8 per-year AUCs = **`0.5384`**, yet pooled AUC = **`0.5337` (`-0.0047` drag)**.
    - `C2_short_base`: mean of the 8 per-year AUCs = **`0.5392`**, yet pooled AUC = **`0.5339` (`-0.0053` drag)**.
    - Stage 4 `S1_trend` (**`0.486`**) and `S2_fade_vwap` (**`0.466`**) both scored **strictly below `0.50`** pooled — classic signature of leave-year-out base-rate anti-correlation on small-N regime-dependent strategies (compounded on `S2` by A1 forcing LGBM to output pure training base rate `mean(y_train)`!).
- **How to check (zero-skill null test):** Replace `fit_predict` with a **null constant predictor** `p_hat = weighted_mean(y_train)` on the exact 28 splits and compute pooled `roc_auc_score(y, p_oos)` on C2 and S1–S6. Its true skill is `0.5000`, yet pooled OOS AUC will be strictly `< 0.5000` (directly measuring the exact negative-bias penalty!). On already-saved `*_oos_v1.parquet`, check `corr(yearly_base_rate, yearly_mean_p_oos)` — negative correlation confirms A4.
- **Fix:** Train with `class_weight="balanced"` (or split-level logit centering to `mean(logit_tr) = 0`) so every split's intercept is invariant to which two years were held out, and always report both pooled AUC and mean-of-per-year AUC.

#### A5. Label Noise Boundary (`net_ret > 0` at Fixed `$0.029/sh`) & Flat `H` Ignoring the Intraday Volatility U-Shape
- **Where:** `stage3_fastgate_v1.py:189,199`, `a100_run_stage2_minute.py:331,351-352,371-394`, `stage4_strategy_menu_v1.py:154-165,231`
- **Why it hurts OOS AUC:**
  1. **Flat `H = prev_ATR14 * sqrt(60/390)` across all minutes (`a100_run_stage2_minute.py:331,352`):** SPY realized variance per minute is 3–4x higher at `09:35–10:35` than at `12:00–13:00`. A constant `H` makes `1 H` only `~0.55σ` at the open (producing immediate random whipsaw stops) and `~1.7σ` at midday (producing tiny near-zero time-exits).
  2. **Asymmetric intrabar stop vs close-only next-open target (`a100_run_stage2_minute.py:380-391`):** Conservative and appropriate for live replay, but as a training label on symmetric `1 H / 1 H` barriers it flips marginal choppy winners into `y = 0` (`C1` base rate `47.36%`).
  3. **Fixed `$0.029/sh` cost hurdle across a 2.5x SPY price regime (`$190` in 2016 -> `$475` in 2023):** Cost hurdle shrinks from `1.53 bp` to `0.61 bp`, shifting the `y = 1` threshold across years and leaving `~2.3%` dead-zone rows (`y_long = y_short = 0`) plus `~15–20%` tiny-move noise rows (`|r| < 10 bp`) where label sign is close-auction noise.
- **How to check (outcome-free / distribution check):** Compute intraday realized 60-min range / `H` by hour-of-day (`09:35` vs `12:30` vs `14:30`) using purely backward-looking bars (or `C3` range ratios); check fraction of C2 rows with `|ex - ent| < 0.001 * ent` (10 bp).

#### A6. 5-Minute Options Flow Bucket Alignment & Collapsed Feature Representation
- **Where:** `l3f_orderflow_v1.py:22-25, 49`, `stage3_L3F_fastgate_v1.py:97-100, 126, 370`
- **Audit result (nuanced & exact):**
  - **On C2 (`599, 689, 779, 869`) and R1 (`629, 719, 809, 899`):** `(t_row + 1) % 5 == 0`, so `n = (t_row + 1) // 5` includes the bucket ending at the exact decision timestamp `m + 1` — **ZERO timestamp misalignment on C2/R1!**
  - **On C1f (`stage3_L3F_fastgate_v1.py:370`):** 19 `L2_*_touch` triggers fire on arbitrary 1-minute bars. On 80% of those rows (`(t_dec + 1) % 5 != 0`), floor division `(t_dec + 1) // 5` discards the **most recent 1–4 minutes of order flow** right at the moment of the level test — partially explaining why flow added `+0.015/+0.020` on C2/R1 but only `+0.0018` on C1f!
  - **Collapsed information in `l3f_orderflow_v1.py:22-25`:**
    1. `nf_num = (call_ask - call_bid) - (put_ask - put_bid)` lumps **aggressive call buying** (bullish chase / positive dealer gamma squeeze) and **aggressive put selling** (mean-reverting vol-selling) together, even though they have opposite volatility/convexity implications.
    2. Denominator `call_vol + put_vol` includes passive/midpoint/multi-leg spread volume, discarding **aggressor intensity** `(ask + bid) / total_vol`.
    3. Step A proved `F_spy_np_15m` agrees with SPY's own contemporaneous 15-min return **79% of the time** — meaning **~79% of its variance is redundant with past SPY return**, burying the orthogonal **flow-vs-price divergence** (hidden accumulation/distribution) inside raw collinear ratios.
    4. `AAPL` and `TSLA` 5m flow (both from 2014 in `options_flow_5m`) and previous-day multi-day flow (`options_flow_daily_pre20251103.parquet`) are completely unused.
- **How to check (outcome-free):** Compute `((t_dec + 1) % 5)` histogram on C1 events (verifying 1–4 min staleness share); compute contemporaneous `corr(F_spy_np_15m, SPY_ret_15m)` and `corr(F_spy_call_aggr, F_spy_put_aggr)` on inputs alone (no forward outcomes).

#### A7. Per-Split `CausalStickyHMM`: Spliced Gaps, Unidentified State Permutation, and Redundancy
- **Where:** `stage3_fastgate_v1.py:110-118`, `a100_topdown_trainer.py:151-209`
- **Why it is a minor drag:**
  - `X[ok]` concatenates non-contiguous training years (e.g., `2017-12-29` directly into `2019-01-02`), corrupting 1–2 transition steps per split.
  - `CausalStickyHMM.fit` initializes from `X[:, 0]` (`L4_vix_prev`) plus random jitter (`a100_topdown_trainer.py:163`) and never sorts final states after EM (`line 205`).
  - When 2020 is held out, `_standardize` fits on calm years (`VIX 10–25`), so March 2020 saturates `probs` to `[0, 0, 1]` with `ent ≈ 0`.
  - Worse, `DAY569` only uses 4 lagged daily vol/ER columns (`L4_vix_prev`, `L4_vix_pct252_prev`, `AFML_rv_ratio_daily_prev`, `AFML_kaufman_er_daily_prev`) that are already in `FIXED` — adding 4 redundant noisy features and ~11 minutes of pure-Python EM overhead per candidate!
- **How to check (outcome-free):** Inspect state means `h.mu_[:, 0]` across the 28 splits (check for state flips & 2020 entropy collapse `mean(ent[2020])`).

#### A8. C1 Decision-Row Construction: Overnight-Delayed Daily Setups & Conflicting Opposite Directions
- **Where:** `stage3_fastgate_v1.py:244-266`, `stage3_L3F_fastgate_v1.py:350-369`
- **Why it hurts C1:** Daily setups (`t_event = 389`) and late-day triggers (`> 15:48`) are pushed to next-session `09:34` (`t_dec = 4`) — after an overnight gap and right into the highest-noise opening bar — while `groupby(["date_dec", "t_dec", "dir"])` (`line 257`) permits simultaneous opposite-direction rows (`dir = +1` and `dir = -1`) at the exact same timestamp with identical `FIXED` features.
- **How to check (outcome-free):** Count share of C1 rows with `t_dec == 4` and count `(date_dec, t_dec)` pairs where both `dir == +1` and `dir == -1` exist.

#### A9. Averaging the 7 Path Predictions (`np.nanmean(preds, axis=1)`) — NOT a Drag
- **Where:** `stage3_fastgate_v1.py:132`, `stage3_L3F_fastgate_v1.py:242`
- **Verdict:** Averaging 7 OOS split predictions per row acts as 7-model bagging (variance reduction), which mathematically **slightly improves** OOS AUC (`~+0.001 to +0.003`) compared to the mean of the 7 individual path AUCs. It is **not** making AUC artificially low. Keep the 7-path mean for reporting, and fix **A4** (intercept balance) instead.

---

## Section 2: Ranked Improvement Proposals (All 100% Free Data on Disk)

All 5 proposals preserve the strict rules: **2016–23 only (`<= 2023-12-31`)**, **purged calendar-year CPCV (`N=8, k=2`, 28 splits, 7 paths)** for apples-to-apples scoring against the owner's `>= 0.60` bar, **zero** paid data, and **few, high-conviction ledger trials**.

---

### Proposal 1 (Rank #1 — Highest Probability of Clearing `>= 0.60`): Synchronized 0DTE ATM Straddle Mispricing (`RV vs Straddle IV` / VRP Timing)

- **Hypothesis & why it can reach `0.60`:**
  Our layer diagnostic already proved that L1–L4 predict next-hour volatility at **`0.813` OOS AUC** (`8/8` years), while direction stalls at `0.50–0.55`. Buying/selling an ATM straddle directly converts volatility predictability into a tradable SPY payoff. While market-maker implied volatility already absorbs most of the slow VIX level, **intraday IV exhibits systematic Variance Risk Premium (`IV > RV` in calm/post-spike regimes)** and **short-horizon repricing lag** when intraday realized volatility (`L1_rv60_bp`, `R_volratio`), options volume surges (`F_spy_act_15m`), and VIX term-structure inversions (`VIX9D/VIX`, `VIX/VIX3M`) diverge from the straddle's quoted implied move `IM`. Fixing the trade-bar traps detailed in Section 3 (strictly `0DTE` with `16:00` exact intrinsic settlement, synchronized call+put prints, explicit spread haircut, and A1–A4 pipeline fixes) creates a clean, executable vol-mispricing label with genuine `>= 0.60` potential.
- **Exact rows, label, and inputs:**
  - **Rows:** Fixed decision times `10:00, 11:30, 13:00` (rows `599, 689, 779`; `599, 689` on early closes) on **0DTE expiry sessions** in `2016–2023` (`~1,218` expiry days -> `~3,500` rows) where BOTH the nearest-to-spot ATM call and ATM put (`K = round(S_m)`) have synchronized trade prints (`volume >= 5`) in bar `m` (for causal `IM_m` input) AND bar `m+1` (for entry fill). *(Note: exclude non-0DTE days so 0DTE gamma/theta is never mixed with 2–4 DTE vega!)*
  - **Label (2 heads):** Exit at `16:00` exact cash intrinsic `V_exp = |S_16:00 - K|` (**zero exit-bar trade-price noise!**). Let `P_ent = C_open_or_close[m+1] + P_open_or_close[m+1]` (spot-delta-adjusted to `open[m+1]`) and conservative spread+fee haircut `H_cost = max($0.06, 0.025 * P_ent)`.
    - **Short-straddle head (`y_short_vol`):** `1(P_ent - V_exp - H_cost > 0)`
    - **Long-straddle head (`y_long_vol`):** `1(V_exp - P_ent - H_cost > 0)`
    - **Training weights:** `w_i = min(|pnl_i / P_ent|, 2.0)` normalized **equally per calendar year and per minute-of-day** (fixing BOTH A2's time-of-day inversion AND 2023 having 3.5x more 0DTE days than 2016!), with `class_weight="balanced"` (fixing A4).
  - **Inputs (28 compact causal features, robust IQR-scaled & clipped to `[-4, +4]`, NO HMM):**
    - *Implied vs Realized Vol (8):* `IM_m = (C_m + P_m) / S_m`, `IM_m / (L1_rv60_bp * 1e-4 * sqrt(rem/60))`, `IM_m / (L1_atr_bp_daily * 1e-4 * sqrt(rem/390))`, `log(VIX/VIX3M)`, `log(VIX9D/VIX)`, `VVIX_prev`, `SKEW_prev`, `R_volratio`.
    - *Intraday Regime & Context (12):* `L1_rv60_bp`, `L1_atr_bp_daily`, `L4_vix_prev`, `L4_vix_pct252_prev`, `L3a_rvol_15m`, `L3a_rvol_1h`, `|B_gap_bp| / L1_atr_bp_daily`, `R_er_30`, `R_er_60`, `|R_range_pos - 0.5|`, `B_minutes_to_close`, `L4_dow`.
    - *Options Flow Activity & Skew (8):* `F_spy_act_15m`, `|F_spy_np_15m|`, `|F_spy_np_sess|`, `F_spy_pc_sess`, `F_spy_call_aggr_15m`, `F_spy_put_aggr_15m`, `F_spy_aggr_share_15m`, `F_qqq_act_15m`.
  - **Model (A1 + A3 + A4 fixed):** `0.5 * LR(C=0.01, class_weight="balanced") + 0.5 * LGBM(max_depth=2, num_leaves=4, min_child_samples=max(50, int(0.04*n_tr)), reg_lambda=25.0, n_estimators=100, lr=0.03, subsample=0.8, colsample_bytree=0.8, class_weight="balanced")`.
- **Data needed:** **100% FREE on disk** (`train2:~/spy_opts/2016..2023.parquet`, `mm/out/full`, `options_flow_5m_universe_pre20251103.parquet`, CBOE daily CSVs, all strictly cut `<= 2023-12-31`).
- **Expected OOS AUC & reasoning:** **`0.60–0.65`**. Far below `0.81` (because `IM_m` already prices ~80% of volatility clustering), yet realistically `>= 0.60` because `IM_m` vs fast intraday realized vol/flow activity + VIX term structure captures structural VRP compression/expansion.
- **Falsification test (kills the proposal if ANY fails):**
  1. Pooled OOS AUC `< 0.60` or 97.5% day-block CI lower bound `<= 0.54` or `< 6/8` years `> 0.53`;
  2. **Stale-print leakage kill-switch:** Delay entry fill by 1 full minute to bar `m+2` AND double haircut to `max($0.12, 0.05 * P_ent)` — if OOS AUC drops by `> 0.03` or falls `< 0.58`, the edge was stale trade-bar illusion and is **KILLED**;
  3. **Regime-balance check:** Must score `>= 0.58` separately in `2016–2019` (Mon/Wed/Fri 0DTE) AND `2020–2023` (daily 0DTE).
- **Ledger trials:** **`2`** (short-vol head + long-vol head; `+2` if the `m+2` lag stress check is logged as separate configs -> `2–4`).
- **Run time:** ~10 min on `train2` (~5 min one-time ATM straddle extractor from `spy_opts` + ~4 min 28-split CPCV).

---

### Proposal 2 (Rank #2 — Best Pure SPY Share-Direction Candidate): `C2f-Clean` (All Method Fixes + Orthogonalized/Decomposed Flow + Late-Session Focus)

- **Hypothesis & why it can reach `0.60`:**
  `C2f` already reaches **`0.5539`** (`0.5831` in 2023) while suffering from **five simultaneous pipeline drags** (A1–A4 + A6): 45 weak features drowning out 80% of the logit (`+0.082` IS-OOS gap), `10:00` weighted **2.1x** heavier than `14:30`, `min_child_samples=1000` crushing LGBM interactions, unclipped 2020 z-scores, and leave-year-out intercept drag (`-0.005`). Furthermore, `R2` proved options flow predicts direction **into the close** (dealer EOD hedging / gamma-charm / MOC anticipation), NOT the next 60 minutes — meaning late-session entries (`13:00–15:00`, where 3.5–5.5 hours of cumulative flow predict a 1–3 hour hold) have much higher signal-to-noise than `10:00` (30m of opening flow predicting 6 hours). Fixing A1–A4 + A6 simultaneously and adding **call-vs-put decomposition, flow-vs-price divergence (isolating the 21% orthogonal residual), `AAPL + TSLA` 5m flow (from 2014), and previous-day daily flow** is the single cleanest test of how high free SPY share-direction AUC can go.
- **Exact rows, label, and inputs:**
  - **Rows:** Late-session fixed times `13:00, 14:00, 15:00` (rows `779, 839, 899`; `719` on early closes -> `~5,980` rows across 2016–23, skipping `B_ffill` at `m` or `m+1`).
  - **Label:** Exact C2 long/short net return to close (`m+1 open -> flat open 958/778`, `$0.029/sh` costs) `> 0`.
  - **Training weights (fixes A2 & A4):** `w_i = min(|net_ret_i| / (L1_atr_bp_daily_i * 1e-4), 3.0)` normalized to **equal mean weight per minute-of-day** (`779, 839, 899` equal) + `class_weight="balanced"`.
  - **Inputs (24 lean, vol-normalized, IQR-clipped `[-4, +4]` features; NO 45-col noise pool, NO HMM):**
    - *Decomposed 5m Aggressor Flow (14):* `F_spy_np_{15m,60m,sess}`, `F_spy_nf_{15m,sess}`, separate `F_spy_call_aggr_{15m,sess}` = `(call_ask_prem - call_bid_prem) / call_prem` & `F_spy_put_aggr_{15m,sess}` = `(put_ask_prem - put_bid_prem) / put_prem`, `F_spy_aggr_share_15m` = `(call_ask_v + call_bid_v + put_ask_v + put_bid_v) / (call_v + put_v)`, `F_spy_pc_sess`, `F_spy_act_15m`, `F_qqq_np_sess`, `F_iwm_np_sess`, `F_megacap_np_sess` (premium-weighted `AAPL + TSLA` from 2014).
    - *Flow-vs-Price Orthogonal Divergence & Multi-day Flow (4):* `F_div_15m = z(F_spy_np_15m) - z(SPY_ret_15m / H)`, `F_div_sess = z(F_spy_np_sess) - z(SPY_ret_sess / daily_ATR)` (z-scored causally on training split), plus `F_spy_np_prevday` and `F_spy_pc_prevday` from `options_flow_daily_pre20251103.parquet` (strictly `t-1`).
    - *Minimal Vol-Normalized Context (6):* `B_minutes_to_close`, `B_gap_bp / L1_atr_bp_daily`, `(B_close - B_vwap_hlc3) / H`, `R_range_pos`, `L1_rv60_bp / L1_atr_bp_daily`, `L4_vix_pct252_prev`.
  - **Model (A1 + A3 + A4 fixed):** `0.5 * LR(C=0.005, class_weight="balanced") + 0.5 * LGBM(max_depth=2, num_leaves=4, min_child_samples=150, reg_lambda=25.0, n_estimators=100, lr=0.03, subsample=0.8, colsample_bytree=0.8, class_weight="balanced")`.
- **Data needed:** **100% FREE on disk** (`options_flow_5m_universe_pre20251103.parquet`, `options_flow_daily_pre20251103.parquet`, `mm/out/full`, `spy_1m_panel`, all `<= 2023-12-31`).
- **Expected OOS AUC & reasoning:** **`0.575–0.605`** (incremental breakdown over `C2f = 0.554`: `+0.005` fixing A4 intercept bias, `+0.010–0.015` fixing A1/A2/A3 noise dilution & time-of-day weight inversion, `+0.010–0.025` from call/put decomposition + flow-price divergence + `AAPL/TSLA`/prev-day flow + late-session focus). **Candid expectation:** median outcome **`~0.58`**, upside **`~0.60`** — if this clean specification tops out at `0.58`, it provides definitive evidence that unconditional SPY share-direction is capped below `0.60` on free data.
- **Falsification test:** Paired 97.5% day-block bootstrap vs `C2f` (`0.5489 / 0.5539`): **KILLED** if OOS AUC `< 0.60`, OR paired delta CI fails to exclude `0`, OR IS–OOS gap `> 0.05`, OR `< 7/8` years `> 0.50`.
- **Ledger trials:** **`2`** (long + short heads on the single pre-registered clean specification).
- **Run time:** ~4 min on `train2` (eliminating per-split HMM saves >10 min).

---

### Proposal 3 (Rank #3 — Breaking the Direction Noise Ceiling via Causal Activity Gating): Flow/Activity-Gated High-SNR Direction

- **Hypothesis & why it can reach `0.60`:**
  On ~50–60% of trading sessions, options flow is balanced and SPY drifts within a narrow afternoon range (`±15–25 bp`), where binary close direction is irreducible microstructure coin-flip noise (`AUC = 0.50`). Even a model with **`0.62–0.64` AUC on imbalanced/active sessions** gets mathematically averaged down to `~0.55–0.57` when scored across all sessions! Already in `L3F_summary_v1.json`, `C2f_long` had a **`16.6%` top-vs-bottom decile win-rate spread** (`60.1%` vs `43.5%`) and `C2f_short` had **`15.8%`** (`54.3%` vs `38.5%`). By restricting the row universe **causally at decision time `m`** (zero look-ahead!) to sessions exhibiting genuine institutional options activity or imbalance, we eliminate the dead noise floor before training and evaluation.
- **Exact rows, label, and inputs:**
  - **Rows:** Fixed times `11:30, 13:00, 14:30` (`689, 779, 869`; `689` on early closes) filtered **strictly causally at row `m`** by ONE frozen, outcome-free activity gate: `(F_spy_act_15m >= 1.15) OR (|F_spy_np_sess| >= rolling_60d_p65_at_same_minute)` (~35–45% of sessions, `~2,400` rows across 2016–23 -> ~300 active opportunities/year).
  - **Label:** Exact C2 long/short net return to close (`$0.029/sh` cost) `> 0`, trained with return-magnitude balanced weights (as Proposal 2).
  - **Inputs & Model:** Exact 24 lean features + fixed model from Proposal 2 (with `min_child_samples = max(60, int(0.04 * n_tr))` so LGBM remains active on `n_tr ≈ 1,800`), PLUS 1 causal volatility-regime input `C3_pred_vol_z` (out-of-fold / inner-split causal range prediction from the 0.81 vol layer).
- **Data needed:** **100% FREE on disk** (identical to Proposal 2).
- **Expected OOS AUC & reasoning:** **`0.585–0.625`**. Removing the ~55–65% low-SNR coin-flip rows mechanically lifts `ρ` on the active subset from `~0.12–0.16` to `~0.18–0.25` (`AUC ~ 0.58–0.62`), while still preserving ~250–300 tradable sessions/year across all 8 years.
- **Falsification test:**
  1. Must clear **`OOS AUC >= 0.60`**, 97.5% day-block CI lower bound `> 0.55`, and `>= 6/8` years `> 0.55`;
  2. **Mandatory non-triviality control:** Compare against 50 random subsamples of the exact same row count drawn *without* the causal activity gate — **KILLED** unless the causal gate beats random subsampling by `>= +0.025` AUC (proving the gain comes from genuine SNR concentration, not small-sample variance).
- **Ledger trials:** **`2`** (long + short heads on the single frozen causal gate; zero gate-threshold search).
- **Run time:** ~3 min on `train2`.

---

### Proposal 4 (Rank #4 — Guaranteed `> 0.62` Volatility-Benchmark Label for Convexity / Dynamic Sizing): Residual Intraday Move-Expansion Classifier (`|S_close - S_ent|` vs VIX-Implied Move)

- **Hypothesis & why it can reach `0.60`:**
  `DIAG_2026-11-23_layer-by-layer_v1.md` proved `0.813` OOS AUC on next-hour high-low range, but `C3` compared range to a backward 60-day median — which is easy because VIX persists for months. To know whether our layers contain **tradable, beyond-VIX intraday volatility information** (without any option trade-bar staleness contamination!), we must test whether they predict **close-to-entry absolute return `|S_close - S_ent| / S_ent` relative to today's already-known VIX-implied remaining move `M_vix`**! If this clears `0.63–0.70` and beats a VIX-only baseline by `>= +0.03`, it directly validates a clean non-directional convexity engine (feeding Proposal 1's straddle selector or dynamic stop/size scaling).
- **Exact rows, label, and inputs:**
  - **Rows:** Exact C2 grid (`599, 689, 779, 869`; `7,996` rows across 2016–23).
  - **Label:** Single clean non-directional binary label `y_exp = 1(|S_flat_open - S_ent_open| / S_ent_open > 0.80 * M_vix_rem)`, where `M_vix_rem = (L4_vix_prev / 100) * sqrt(rem_min / (252 * 390))` (note `0.80 = sqrt(2/π)` is the exact Gaussian expected absolute move `E[|Z|]`, keeping base rate balanced near ~45–50%!).
  - **Inputs (26 vol/activity features, robust-scaled & clipped):** L1/L2/L3a vol descriptors (`L1_rv60_bp / L4_vix_prev`, `L1_atr_bp_daily / L4_vix_prev`, `R_volratio`, `R_er_30`, `R_er_60`, `R_range_pos`, `L3a_rvol_{15m,1h,daily}`, `|B_gap_bp| / L1_atr_bp_daily`), CBOE vol curve (`log(VIX/VIX3M)`, `log(VIX9D/VIX)`, `VVIX_prev`, `SKEW_prev`), intraday `X_vixy_{15m,sess}`, and options activity (`F_spy_act_15m`, `|F_spy_np_{15m,sess}|`, `F_spy_pc_sess`, `F_spy_aggr_share_15m`, `F_qqq_act_15m`).
  - **Model:** Fixed A1/A3/A4 ensemble (`LR C=0.01 + LGBM depth=2, min_child=150, balanced`).
- **Data needed:** **100% FREE on disk** (`mm/out/full`, `options_flow_5m`, `vixy_stock_1m`, CBOE daily CSVs, `<= 2023-12-31`).
- **Expected OOS AUC & reasoning:** **`0.63–0.70`**. Lower than `C3`'s `0.813` (because dividing out `VIX_prev` removes slow regime autocorrelation and `|close - open|` is noisier than `high - low`), yet confidently `> 0.60` because `L1_rv60_bp / VIX_prev`, `R_volratio`, `X_vixy_sess`, and `F_spy_act_15m` reflect real-time same-day volatility regimes that yesterday's VIX close cannot know.
- **Falsification test:** Paired comparison vs a **3-input baseline (`L4_vix_prev`, `L1_atr_bp_daily`, `B_minutes_to_close`)** — **KILLED** unless total OOS AUC `>= 0.62` AND paired gain over the baseline is `>= +0.03` (`95%` CI `> 0`, `>= 6/8` years). *(Note: Passing this proves beyond-VIX intraday vol skill, which must still pass Proposal 1's live-IV straddle test before any money run!)*
- **Ledger trials:** **`2`** (VIX-only baseline + full model).
- **Run time:** ~4 min on `train2`.

---

### Proposal 5 (Rank #5 — Last Untouched Free Independent Data Source on Disk): Overnight Globex (`ES / NQ`) Inventory Structure + Intraday Futures-Basis on Top of `C2f-Clean`

- **Hypothesis & why it could help push direction closer to `0.60`:**
  Every test to date (`L1–L4`, `L3f`, `L3g`) reduced 15.5 hours of overnight price discovery (`18:00–09:30 ET`) to a single scalar (`B_gap_bp`). We have full 1-minute `ES` and `NQ` futures bars on disk from `2016-05-29` (`es_futures_1m_pre20251103.parquet`, `nq_futures_1m_pre20251103.parquet`). Overnight inventory imbalances — separating **illiquid Asia/Europe drift (`18:00–08:30 ET`)** from **08:30 macro-release repricing (`08:30–09:30 ET`)**, measuring overnight range expansion, overnight volume surge, overnight `NQ - ES` leadership, and intraday `ES`-vs-`SPY` basis pressure — are genuinely independent information never yet tested.
- **Exact rows, label, and inputs:**
  - **Rows:** Fixed times `10:00, 11:30, 13:00, 14:30` from `2016-06-01` to `2023-12-31` (`~7,580` rows; 7 months of 2016 + 7 full years).
  - **Label & Weights:** Exact C2 long/short net return to close `> 0`, return-magnitude balanced weights (as Proposal 2).
  - **Inputs (31 features):** Proposal 2's 24 lean features **PLUS** 7 strictly causal `ES`/`NQ` futures features (`<= 09:30` overnight & `<= m` intraday):
    1. `ON_es_ret_asia_eu` (`18:00–08:29` ES return / daily ATR)
    2. `ON_es_ret_macro` (`08:30–09:29` ES return / daily ATR)
    3. `ON_es_range_atr` (overnight ES high-low range / daily ATR)
    4. `ON_es_open_pos` (`09:30` open location inside overnight ES range `[0, 1]`)
    5. `ON_es_rvol` (overnight ES volume / 20-day rolling median overnight volume)
    6. `ON_nq_es_spread` (overnight `NQ` return minus `ES` return)
    7. `INTRA_es_rvol_15m` (15m ES volume / 20-day TOD median)
    *(Macro calendar `us_events_2018_2024.csv` only starts in 2018, so keep it strictly as an optional 2018–23 sub-diagnostic, never mixed into 2016–17.)*
  - **Model:** Fixed A1/A3/A4 ensemble from Proposal 2.
- **Data needed:** **100% FREE on disk** (`es_futures_1m_pre20251103.parquet`, `nq_futures_1m_pre20251103.parquet`, plus Proposal 2 files, all `<= 2023-12-31`).
- **Expected OOS AUC & reasoning:** **`0.56–0.59`** (`+0.005 to +0.015` over `C2f-Clean`, concentrated on morning `10:00` rows where overnight inventory imbalances resolve). Honest prior: unlikely by itself to clear `0.60`, which is why it ranks #5 — valuable mainly as the final check that no free independent dataset on disk was left unexamined.
- **Falsification test:** Paired 97.5% day-block bootstrap vs Proposal 2 (`C2f-Clean`) on identical `2016-06..2023-12` rows: **KILLED** unless total OOS AUC `>= 0.60` AND paired delta CI excludes `0` with `>= 5/8` years positive.
- **Ledger trials:** **`2`** (long + short heads).
- **Run time:** ~6 min on `train2` (~2 min one-time overnight ES/NQ feature builder + ~4 min 28-split CPCV).

---

### Candid Note on Paid Data (Only If the Owner Insists on Unconditional SPY Direction `>= 0.60`)

If Proposals 2 & 3 stall at **`0.57–0.59`** on SPY share direction (which is my honest central expectation), **free 1m/5m price + aggregate option-flow data for SPY direction is exhausted**. Reaching `>= 0.60` on unconditional SPY close direction would require institutional-grade **paid data** (NOT recommended unless the owner decides to spend):
1. **Historical OPRA NBBO + full-chain open interest / dealer Gamma Exposure (GEX / Vanna / Charm)** (~`$500–$2,000+` one-time from CBOE DataShop / LiveVol / Databento): lets you distinguish **dealer long-gamma pinning** vs **short-gamma acceleration** AND gives exact bid/ask quotes for Proposal 1's straddles (eliminating trade-bar risk completely!).
2. **NYSE/ARCA Closing Auction (MOC/LOC) Imbalance feeds (`15:50–15:59 ET`)**: genuine `0.65+` AUC on the final 10 minutes into the close, but requires low-latency execution + paid historical imbalance tape.

---

## Section 3: Critique of Claude's Straddle-vs-Implied-Volatility Idea

**Claude's proposed label:** *"An ATM straddle bought at the decision and held to the close makes money, priced from the SPY option trade bars (`train2:~/spy_opts/2016..2023.parquet`)."*

### Verdict: Right Economic Question — Dangerous Raw Implementation (4 Concrete Traps)

Conceptually, this is the **single smartest pivot available** because it attacks the one domain where our layers already demonstrated strong skill (`0.81` volatility AUC) rather than continuing to fight SPY's efficient `0.55` direction ceiling. **However, pricing the label naively from trade-only bars has four severe failure modes — two that create *fake* `> 0.65` AUC and two that corrupt the signal:**

#### Trap 1 (CRITICAL — Fake Inflated AUC): Asynchronous Leg Prints & Stale-Trade Leakage
- `spy_opts/{2016..2023}.parquet` contains **1-minute OHLCV trade bars ONLY (`open, high, low, close, volume`) — zero bid/ask NBBO**.
- An ATM straddle has **two separate legs (Call + Put)** that do **not** trade at the same second — especially in `2016–2019` (`7M–14M` rows/yr vs `34M` in `2022`).
- If you look back across a multi-minute window (as `funnel_A_options_v1.py:29` did with a 15-minute `last()` window) or take bar `m` `close` when SPY moved during bar `m`, one leg can be **stale by 1–5 minutes**.
- **How this creates a lethal mirage:** Suppose SPY moves `+$0.40` in minute `m`, the ATM call prints fresh, and the ATM put last printed 3 minutes earlier (too high by `+$0.20`). The resulting straddle price looks artificially rich (high `IM`), so the model learns "short straddle when `IM` looks high" and scores a **completely fake `0.65–0.75` AUC** by "arbitraging" stale trade prints that NEVER existed at live NBBO!
- **Required defense:**
  1. Require **both** ATM call and ATM put to print in the **exact same 1-minute bar** with `volume >= 5` (drop unsynchronized rows — never forward-fill stale option trades!).
  2. Never use the entry fill bar `m+1` to compute the input `IM` (input `IM_m` strictly from bar `m`, entry strictly from bar `m+1`).
  3. **Mandatory falsification check:** Re-price entry at **bar `m+2` (1-minute delay)**. Real volatility/VRP mispricing persists across 1 minute; stale-print arbitrage collapses immediately!

#### Trap 2 (CRITICAL — Structural Non-Stationarity Across 2016–2023): Missing 0DTE Expiries in 2016–2021
- Direct metadata inspection of `train2:/home/replay/spy_opts/{2016..2023}.parquet` (calendar expiry counts only, zero outcomes read) reveals a **3.5x structural regime shift**:
  - `2016`: **72** unique expiries (~29% of sessions; Fridays only in H1 2016)
  - `2017`: **104** expiries (Wed/Fri only)
  - `2018–2021`: **149–159** expiries (Mon/Wed/Fri only)
  - `2022`: **170** expiries (Tue/Thu daily 0DTE launched Nov 2022)
  - `2023`: **250** expiries (every trading day!)
- **What breaks if ignored:**
  - If you take the "nearest expiry" on every day, `2016–2017` is mostly **1–4 DTE straddles** (dominated by **vega** and overnight IV carry at exit!) while `2023` is **100% 0DTE straddles** (pure **gamma vs theta** expiring into intrinsic!). Mixing those into one label conflates two completely different instruments.
  - Even if you restrict strictly to `0DTE`, `2023` has **3.5x as many rows as `2016`**, distorting CPCV training splits unless you normalize training weights per year and verify AUC separately on `2016–2019` vs `2020–2023`.

#### Trap 3 (CRITICAL — Trade-Only Spread & Exit-Bar Noise): Missing 4 Half-Spreads
- Buying or selling a straddle crosses **2 legs at entry + 2 legs at exit = 4 half-spreads** (typically `\$0.04–\$0.12` on SPY, or **`1.5%–5%` of straddle premium**, plus commissions/fees).
- On **0DTE held to `16:00` settlement**, exit value is exact cash intrinsic `|S_16:00 - K|` — **eliminating 2 of the 4 half-spreads AND 100% of exit-bar staleness!** (On `1–3 DTE`, exiting at `15:58` re-introduces full exit-bar async staleness + bid-ask bounce.)
- Even with `16:00` intrinsic settlement on 0DTE, entry trade-bar `close` still has `±1` half-spread bid-ask bounce per leg, so the label MUST embed an explicit conservative haircut (`max($0.06, 2.5% * P_ent)`, stress-tested at `2x` = `max($0.12, 5% * P_ent)`).

#### Trap 4 (ECONOMIC — Why `0.81` Volatility AUC != `0.81` Straddle AUC)
- Our `0.813` volatility AUC (`DIAG_2026-11-23_layer-by-layer_v1.md`) predicted whether next-hour range beats its **60-day median** — easy because VIX/realized vol is persistent.
- **Options market makers already price VIX and recent realized vol into the straddle!** A straddle only makes money when **`RV_realized` beats `IV_implied_by_the_straddle`** (for long straddles) or **falls below `IV_implied`** (for short straddles).
- Moreover, **long ATM straddles have a structural negative drift (the Variance Risk Premium)** — most days, straddles lose money (~60–65% of 0DTE straddles expire below entry cost). Testing ONLY "long straddle makes money" without the mirror **short straddle (VRP harvesting)** head misses the economically stronger side of the distribution (where our `0.81` vol layer flags calm/compressing sessions where IV is overpriced!).

### Bottom Line on Claude's Idea
- **Soundness with raw trade-only bars:** **Unsafe as a raw label** (async staleness + mixed DTEs + zero spread haircut will produce misleading numbers).
- **Soundness once repaired as Proposal 1** (strictly `0DTE` with `16:00` intrinsic exit, synchronized same-minute `volume >= 5` call+put prints, bar `m` input `IM` vs bar `m+1` entry, explicit `>= max($0.06, 2.5%)` haircut, `m+2` 1-minute delay falsification test, both short-vol and long-vol heads, and year-balanced weights): **Sound, high-conviction, and our #1 best free-data path to OOS AUC >= 0.60 on SPY** (with Proposal 2 `C2f-Clean` and Proposal 3 `Activity-Gated Direction` as the best pure-equity-direction backups).

---

## Recommended Execution Order (If Approved by Claude & Owner)

1. **Zero-ledger diagnostic first (0 ledger trials, ~1 min):** Run the outcome-free checks from Section 1 (`A1` LGBM leaf counts, `A2` uniqueness weight ratios, `A3` 2020 z-score blow-up, `A4` null constant-predictor pooled AUC bias) to confirm all four pipeline drags quantitatively before spending a single trial.
2. **Pre-register & run Proposal 1 (0DTE Synchronized Straddle Mispricing — `2` trials) + Proposal 2 (`C2f-Clean` — `2` trials):** Together only **`4` ledger trials** (`428,609 -> 428,613`) and `~14 min` on `train2`.
3. **Only if Proposal 2 lands in `0.57–0.59`:** Run Proposal 3 (`Activity-Gated Direction`, `2` trials) to test whether causal noise-floor removal pushes SPY share direction cleanly over `0.60`.
4. **Only if Proposal 1 needs a quote-clean verification check:** Run Proposal 4 (`|S_close - S_ent|` vs VIX-implied move, `2` trials).
5. **Proposal 5 (`ES/NQ` overnight Globex, `2` trials):** Only if direction is still sought after Proposals 2–3.
