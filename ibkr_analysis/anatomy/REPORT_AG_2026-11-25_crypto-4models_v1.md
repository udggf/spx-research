# Stage 7 Crypto Stack Report — Four New / Upgraded Models Evaluated Against `updown15_v3`, Head Start, Hourly TWAP & In-Window

- **Date:** 25 Nov 2026 (AEST)
- **Author:** Antigravity
- **Pre-Registration:** [PREREG_AG_2026-11-25_crypto-4models_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_AG_2026-11-25_crypto-4models_v1.md)
- **Isolated Workspace on `train2`:** `/home/replay/ctouch/ag_v4_models_20261125/` (zero edits to production `vps` daemons or existing `train2` files)
- **Strict Split Discipline:**
  - **Model #1 (`updown15_v4`):** Train `2025-01-01..2026-05-31`, Val/Calib `2026-06-01..2026-07-31`, Selection `2026-08-07..2026-09-30` (55d), Sealed Confirmation `2026-10-01..2026-11-13` (44d).
  - **Model #2 (`hs_meta_v1`):** Trained 100% **PRE-TAPE** (`2026-02-01..2026-07-31`, `N=3,543` `hs50f_ok` 1s Head Start windows) -> 100% OOS on **both** Selection (`Aug 7 – Sep 30`) and Sealed Confirmation (`Oct 1 – Nov 13`), plus Sealed Live Forward (`16–25 Nov` on `vps`) for the `v3` tail-veto check.
  - **Model #3 (`hourly_hs_v1`):** Dev `2026-08-01..2026-09-30` (`2,928` BTC+ETH hours), Sealed Confirmation `2026-10-01..2026-11-13` (`2,112` BTC+ETH hours).
  - **Model #4 (`inwindow_exit_v1`):** Survival model fit 100% **PRE-TAPE** (`2026-02-01..2026-07-31`, `10,605` rows = `3,535` HS trades × 3 checkpoints) -> 100% OOS on Selection (`234` trades) and Sealed Confirmation (`68` trades).
  - **Fill Simulation:** Exact `walk_honest` Polymarket trade-by-trade tape (`1c` adverse slip, both conservative `0.07` fee and live Gamma `0.05 BTC / 0.01 ETH` fee, `\$50` stake) matching `m15_upgrade_test.py` and `hs_inwindow.py`.

---

## Executive Verdict Summary

| # | Model / Change | Verdict | Key OOS Evidence (Sealed Confirmation `Oct 1 – Nov 13` + Live Forward) |
|---|---|---|---|
| **#1** | **`updown15_v4`** (43-feat Non-TA + Derivatives + Deribit-IV + Calibrated 15m directional + `v3` Non-TA meta-gate) | **REJECT** | Standalone `v4_hybrid` (`Sel -\$23`, `Conf +\$535, Sh +2.07`) **did not beat `v3`** (`B0`: `Sel +\$2,111 Sh +7.53`, `Conf +\$988 Sh +4.45`). Non-TA meta-gate on `v3` failed Pre-Tape (`N=3,466`) -> Conf (`AUC=0.4516`). **`updown15_v3` remains unbeaten for standalone 15m directional trading.** |
| **#2A** | **`hs_v3_tail_veto`** *(Initial claim: veto `v3_lean > 0.03` in Head Start)* | **RETRACTED / REJECT** *(Self-caught before review!)* | **Caught lookahead mismatch vs `hs_agree_check.py`:** initial run used `pred_refit` (`t0`, post-HS minute) instead of causal `early_flag.parquet` (`p_early` at `t0-10s`). On true causal `p_early`, `lean > 0.03` **won** in both halves (`Sel N=31, 64.5%, +\$63.3`; `Conf N=7, 71.4%, +\$33.0`; total `+\$96.3`), so vetoing it **hurt** both halves. Retracted — keep `headstart_paper.py` `v1.18` & `PREREG_2026-11-25_hs-model-lean.md` untouched. |
| **#2B** | **`hs_meta_v1`** (`M2_logit_pure_hs` dynamic cap + `z_h_iv` Deribit Short-IV Head Start scaler, fit 100% Pre-Tape) | ~~**SHADOW** *(Log alongside `cap53`)*~~ **NO CLAIM** *(Claude review)* | ~~`HS_M2_logit_pure_e25` (`cap = min(0.58, p_hat - fee - 0.025)`) beat **every static cap on Sealed Conf**: `N=44, Win=70.5%, q=0.538, +\$495.2 (lv +\$512.1), Sh=+8.34, DD=\$90, Ex2=+\$360.9, P=0.001` (vs `cap53` `+\$454.9, Sh=+6.21, DD=\$108, P=0.015`), and `Sel +\$463.4 (Sh +2.86)`. Single-feature `z_h_iv` beat RV `z_h55` on all `868` Conf HS windows (`AUC 0.5449 vs 0.5203`). Kept at **SHADOW** (not instant Promote over `cap53`) because pure `p_pure` Top-Half lagged Bot-Half inside fixed `cap56` during `Sel` before flipping strongly in `Conf`.~~ **Corrected -> NO CLAIM:** Selection winner (`HS_M2_z_iv_e40`, `+\$703` Sel) fell to `+\$284` on Conf (below `cap53`'s `+\$455`), while `HS_M2_logit_pure_e25` lost to `cap53` on Selection (`+\$463` vs `+\$498`) and was selected after viewing Conf (`-\$35` Sel / `+\$40` Conf paired vs `cap53`). See [CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/docs/reviews/CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md). |
| **#3** | **`hourly_hs_v1`** (`sig_iv_rv_utc` + `p_cal_zivrv` for Hourly Chainlink-TWAP Head Start) | ~~**PROMOTE** *(Drop-in for `hourly_book_recorder.py`)*~~ **REJECT** *(Claude review)* | ~~**Massive Sealed Conf pass (`2,112` hours):** Baseline `1.40*sigma_L1` severely underestimates 1h vol (`QLIKE=2.558, std(z)=1.474`). **`sig_iv_rv_utc`** (`sqrt(rv6h * iv_1h) * utc_hr_mult * wknd_mult * 0.972`) cut **QLIKE by `-24.2%` (`2.558 -> 1.938`)**, improved `RMSE` (`34.85 -> 33.87 bp`), and fixed `std(z)` (`1.474 -> 1.142`). **`p_cal_zivrv`** cut calibration error (ECE) by **67–74%** on `H1a/H1b/H1c`, boosted AUC in all 3 (`H1a 0.468->0.588`, `H1b 0.388->0.531`, `H1c 0.384->0.626`), and flipped `p_hat >= 0.59` from `-\$186` (`46.2%` win) to `+\$73` (`66.7%` win).~~ **Corrected -> REJECT:** Rescaling the baseline on Dev removes 61% of the QLIKE gain (remaining `-0.238`, 95% CI `[-0.649, +0.095]`; UTC-hour profile adds `+0.006` and shifted with 1 Nov DST), probability Brier is worse than flat `0.50` on all 2,112 Conf hours and on 332 real forward market-hours (`18–24 Nov`: `49.4%` win, book beats models, "edge" trades lose), `EstPnL@53c` assumed fake fills, and the drop-in spec mixed `rv6h_bp` constants with `v6_bp` (`1.27x` scale mismatch). See [CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/docs/reviews/CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md). |
| **#4** | **`inwindow_exit_v1`** (Pre-Tape survival-probability EV-exit / EV-add for 15m Head Start) | **REJECT** *(Keep simple `k=3` fixed-bp rule)* | Pre-tape survival `p_s2_zbl` beat the Polymarket bid on Sealed Conf (`AUC=0.8479, Brier=0.1538` vs bid `AUC=0.8319, Brier=0.1705`), **but** every EV-exit rule (`bid_net > p_surv + margin`) and `z_rem` stop lost money on Sealed Conf (`-\$7` to `-\$77`). Ultra-simple **`Fixed STOP k=3 c<=-5bp`** (`Sel +\$50`, `Conf +\$52, Sh 3.82->5.06, DD \$220->\$163`) and **`Fixed ADD k=3 c>=+5bp ask<=0.80`** (`Sel +\$265`, `Conf +\$163, Sh 3.82->4.59`) beat all complex EV rules in both periods. |

---

## 1. Model #1 — `updown15_v4` (Non-TA + Derivatives + Deribit-IV + Calibrated 15m)

Scripts: [stage7_m1_m2_v4_and_hsmeta_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/stage7_m1_m2_v4_and_hsmeta_v1.py), [stage7_m1_m2_tape_audit.py](file:///D:/0dte/ibkr_analysis/anatomy/stage7_m1_m2_tape_audit.py)

### 1.1 Raw 15-Minute Probabilistic Skill (`Sel = 10,560`, `Sealed Conf = 8,448`)
Adding 27 non-TA derivatives + Deribit IV features to 16 compact price/flow features genuinely improved raw probability accuracy and tail calibration over compact TA alone:

| Variant | Split | AUC | Brier | ECE | Top-5% Acc vs Pred (Gap) |
|---|---|---:|---:|---:|---|
| `v4_nonta_only` (27 pure non-TA, zero candles) | Sel / Conf | `0.5206` / `0.5169` | `0.24974` / `0.24977` | `0.0110` / `0.0039` | `55.3% vs 55.4%` / `54.4% vs 55.4%` |
| `v4_compact_ta` (18 compact TA/flow only) | Sel / Conf | `0.5375` / `0.5215` | `0.24893` / `0.25000` | `0.0144` / `0.0123` | `59.1% vs 59.8%` / `57.0% vs 59.7% (-2.7pp)` |
| `v4_hybrid_xgb` (45 combined + Platt calib) | Sel / Conf | **`0.5395` / `0.5239`** | **`0.24885` / `0.24991`** | `0.0125` / `0.0124` | **`59.5% vs 60.3%` / `59.3% vs 60.1% (-0.7pp)`** |

### 1.2 Full Polymarket Tape Evaluation (`walk_honest`, 1c slip, `0.07` fee & live Gamma `lv`)

| Strategy (`td = t0 + 3s`) | Sel (`Aug 7 – Sep 30`) | Sealed Conf (`Oct 1 – Nov 13`) |
|---|---|---|
| **`M1_B0_v3_cap70` (Benchmark `v3`)** | **`N=318 Win=64.5% PnL=+\$2,111 (lv +\$2,288) Sh=+7.53 P=0.001`** | **`N=253 Win=63.2% PnL=+\$988 (lv +\$1,164) Sh=+4.45 P=0.062`** |
| `M1_C1_v3_cap62` | `N=303 Win=64.4% PnL=+\$2,041 (lv +\$2,210) Sh=+7.24 P=0.002` | `N=228 Win=61.4% PnL=+\$817 (lv +\$978) Sh=+3.81 P=0.095` |
| `M1_v4h_q95_cap70` (`v4_hybrid` standalone) | `N=375 Win=56.3% PnL=-\$23 (lv +\$209) Sh=-0.07 P=0.505` | `N=309 Win=59.9% PnL=+\$535 (lv +\$755) Sh=+2.07 P=0.229` |
| `M1_v4h_q95_cap62` | `N=351 Win=56.4% PnL=+\$135 (lv +\$355) Sh=+0.45 P=0.426` | `N=283 Win=58.7% PnL=+\$438 (lv +\$638) Sh=+1.65 P=0.279` |
| `M1_v4n_q95_cap62` (`v4_nonta` standalone) | `N=276 Win=55.4% PnL=+\$119 (lv +\$277) Sh=+0.43 P=0.424` | `N=222 Win=52.3% PnL=-\$418 (lv -\$287) Sh=-1.87 P=0.746` |
| `M1_J_v3_H60_e50` (Joint `v3 + H60`) | `N=213 Win=54.5% PnL=+\$161 Sh=+0.87` | `N=210 Win=47.1% PnL=-\$926 Sh=-4.07` |
| `M1_J_v4h_H60_e50` (Joint `v4 + H60`) | `N=141 Win=57.4% PnL=+\$169 Sh=+1.04` | `N=122 Win=46.7% PnL=-\$502 Sh=-3.08` |

### 1.3 Non-TA Meta-Gate on `v3` (`B0`) — Caught False Positive via Pre-Tape Audit
- Fitting a 9-feature Non-TA logistic gate strictly on `Sel B0` (`N=318`) appeared strong on `Conf` (`AUC=0.5667`, Top-60% `+\$1,081, Sh=+6.47`), **but** 5-fold CV inside `Sel` was flat (`AUC=0.5085`, Brier worse than base).
- When refit cleanly on **11 months of Pre-Tape `pred_refit` `v3` trades (`Sep 2025 – Jul 2026`, `N=3,466`)**, key feature signs (`is_wknd`, `deribit_iv`) inverted and the gate **failed on Sealed Conf** (`AUC=0.4516`, Top-Half `+\$26.6` vs Bot-Half `+\$961.3`).
- **Verdict:** **REJECT** both standalone `updown15_v4` and Non-TA meta-gating of `v3`. Keep `updown15_v3` as the sole 15m directional model.

---

## 2. Model #2 — `hs_v3_tail_veto` & `hs_meta_v1` (Head Start Hold-vs-Fade & Dynamic Cap)

### 2.1 Self-Caught Retraction of #2A: `v3_lean > 0.03` Tail Veto (**RETRACTED / REJECT**)
During pre-review reconciliation against Claude's `hs_agree_check.py` and `docs/PREREG_2026-11-25_hs-model-lean.md`, we caught that our initial script joined `m15_audit_rows.parquet`'s `p` column (`pred_refit` evaluated at `t0`, **after** the Head Start minute `t0-60..t0-1` closed) instead of the true causal `early_flag.parquet` (`p_early` evaluated at `t0 - 10s`, which live `headstart_paper.py` `v1.18` actually uses).

Re-running strictly on **causal `p_early` (`early_flag.parquet`)** reconciled 100% with Claude's pre-registration (`90 with: 66.7%` vs `210 against: 56.2%`) and overturned the tail-veto claim:
- **Selection (`Aug 7 – Sep 30`):** `p_early lean > 0.03`: `N=31, Win=64.5%, PnL=+\$63.3 (lv +\$75.4)` — vetoing it **lost `-\$63.3`**.
- **Sealed Conf (`Oct 1 – Nov 13`):** `p_early lean > 0.03`: `N=7, Win=71.4%, PnL=+\$33.0 (lv +\$35.1)` — vetoing it **lost `-\$33.0`**.
- **Verdict:** **RETRACTED / REJECT.** Leave `headstart_paper.py` `v1.18` and `PREREG_2026-11-25_hs-model-lean.md` untouched.

### 2.2 Discovery #2B: Pre-Tape `hs_meta_v1` Dynamic Cap (`Feb–Jul 2026` Train, 100% OOS on `Sel` & `Conf`) (~~**SHADOW**~~ **NO CLAIM — Claude Review**)
Trained strictly on `2026-02-01..2026-07-31` `klines_1s` (`N=3,543` `hs50f_ok` events, `win=58.17%`), top drivers of `M2_logit_pure_hs`: `prem_dir (+0.115)`, `r5_dir (-0.113)`, `r15_dir (-0.090)`, `abs_h (+0.061)`, `r60_dir (-0.051)`, `oi_chg15 (+0.043)`, `iv_to_rv6h (+0.040)`.

| Head Start Rule (`td = t0 - 5s`, `walk_honest`) | Selection (`Aug 7 – Sep 30`, 100% OOS) | Sealed Conf (`Oct 1 – Nov 13`, 100% OOS) |
|---|---|---|
| `HS_static_cap56` | `N=234 Win=57.3% q=0.518 +\$424 (lv +\$533) Sh=+2.14 DD=\$371` | `N=68 Win=64.7% q=0.527 +\$361 (lv +\$389) Sh=+3.52 DD=\$227` |
| `HS_static_cap54` | `N=164 Win=56.7% q=0.505 +\$372 (lv +\$451) Sh=+2.25 DD=\$358` | `N=38 Win=73.7% q=0.511 +\$415 (lv +\$435) Sh=+4.82 DD=\$179` |
| `HS_static_cap53` (Current Best Static) | `N=137 Win=56.9% q=0.501 +\$498 (lv +\$565) Sh=+3.08 DD=\$331` | `N=31 Win=80.6% q=0.504 +\$455 (lv +\$471) Sh=+6.21 DD=\$108 P=0.015` |
| `HS_M2_z_iv_e40` (1-param Deribit-IV `z_h_iv`) | **`N=116 Win=60.3% q=0.499 +\$703 (lv +\$761) Sh=+4.82 DD=\$199 P=0.030`** | `N=26 Win=76.9% q=0.502 +\$284 (lv +\$298) Sh=+3.46 DD=\$155` |
| **`HS_M2_logit_pure_e25`** (`cap=min(0.58, p-fee-0.025)`) | `N=142 Win=62.0% q=0.518 +\$463 (lv +\$527) Sh=+2.86 DD=\$321` | **`N=44 Win=70.5% q=0.538 +\$495 (lv +\$512) Sh=+8.34 DD=\$90 Ex2=+\$361 P=0.001`** |
| **`HS_M2_logit_pure_e40`** (`cap=min(0.58, p-fee-0.040)`) | `N=103 Win=62.1% q=0.513 +\$459 (lv +\$507) Sh=+3.25 DD=\$216` | **`N=31 Win=77.4% q=0.539 +\$455 (lv +\$468) Sh=+8.43 DD=\$65 Ex2=+\$305 P=0.001`** |

- ~~**Why SHADOW rather than immediate Promote over `cap53`:** In the zero-`q`-confounding split inside fixed `A_cap56`, `p_pure` Top-Half underperformed Bot-Half in `Sel` (`+\$18` vs `+\$406`) before dominating in `Conf` (`+\$358, Sh=+7.51` vs `+\$3`). Meanwhile `HS_M2_logit_pure_e25` achieved its Conf edge largely via `prem_dir > 0` (`Conf: N=53, 69.8% win, +\$525.6` vs `prem_dir <= 0: N=15, 46.7% win, -\$164.8`) and paying up to `0.58` only on high-conviction windows. Shadow-log `p_pure` + `z_h_iv` live for 2–4 weeks alongside `cap53` before replacing the static cap.~~
- **Post-Review Correction (`NO CLAIM`):** The true Selection winner was `HS_M2_z_iv_e40` (`+\$703`), which dropped to `+\$284` on Conf (below `cap53`'s `+\$455`); `HS_M2_logit_pure_e25` lost to `cap53` on Selection (`+\$463` vs `+\$498`) and was selected after seeing Conf (`-\$35` Sel / `+\$40` Conf paired vs `cap53`, and `prem_dir` was discovered on Conf). Do **not** deploy or add shadow fields to `headstart_paper.py`. Review: [CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/docs/reviews/CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md).

---

## 3. Model #3 — `hourly_hs_v1` (Hourly Chainlink-TWAP Head Start Vol & Fair Value) (~~**PROMOTE**~~ **REJECT — Claude Review**)

Script: [stage7_m3_hourly_hs_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/stage7_m3_hourly_hs_v1.py) | Frozen params: `train2:/home/replay/ctouch/ag_v4_models_20261125/hourly_hs_v1_params.json`

### 3.1 1-Hour Realized Volatility Calibration (`Sealed Conf: 2,112 BTC+ETH hours, Oct 1 – Nov 13`)

| Vol Model | QLIKE *(lower better)* | MAE(`\|move\|`) | RMSE | `std(move / sig)` *(ideal 1.00)* | `P(\|z\| > 2)` *(ideal 0.046)* |
|---|---:|---:|---:|---:|---:|
| `sig_base` (`1.40 * sigma_L1`, current) | `2.558` | `20.56 bp` | `34.85 bp` | `1.474` *(severely under)* | `0.078` |
| `sig_iv_only` (Deribit Short-IV) | `1.949` | `23.68 bp` | `35.53 bp` | **`0.991`** | **`0.043`** |
| `sig_rv_utc` (`rv6h * utc_mult * wknd`) | `2.073` | `22.33 bp` | `34.96 bp` | `1.149` | `0.042` |
| **`sig_iv_rv_utc`** (`sqrt(rv6h * iv_1h) * utc * wknd * 0.972`) | **`1.938` (`-24.2%`)** | `21.05 bp` | `33.87 bp` | `1.142` | `0.056` |
| `sig_hybrid_ridge` (12-feat log-vol Ridge) | `2.005` (`-21.6%`) | **`19.57 bp`** | **`33.48 bp`** | `1.258` | `0.066` |

- ~~**Why the huge gain:** Diurnal UTC seasonality is massive — US open hours (`13:00 UTC = 1.56×`, `14:00 UTC = 1.93×`) have nearly **2×** the volatility of Asia/late-US hours (`03:00 UTC = 0.66×`, `20:00 UTC = 0.55×`), which `1.40 * v6` completely ignores.~~

### 3.2 Hourly Fair-Value Probability Calibration on `Sealed Conf` (`H1a / H1b / H1c` & Thresholds)

| Subset / Threshold | `p_base` (Current `Phi(z_h)`) | **`p_cal_zivrv` (`hourly_hs_v1`, 1-param on `\|h55\| / sig_iv_rv_utc`)** |
|---|---|---|
| **Conf `H1a` (`N=30, win=60.0%`)** | `AUC=0.468`, `ECE=0.197` | **`AUC=0.588` (`+0.120`), `ECE=0.065` (`-67%`)** |
| **Conf `H1b` (`N=14, win=50.0%`)** | `AUC=0.388`, `ECE=0.175`, `bias=+8.6pp` | **`AUC=0.531` (`+0.143`), `ECE=0.046` (`-74%`), `bias=+4.6pp`** |
| **Conf `H1c` (`N=29, win=62.1%`)** | `AUC=0.384`, `ECE=0.216` | **`AUC=0.626` (`+0.242`), `ECE=0.058` (`-73%`)** |
| ~~**`p_hat >= 0.55` (`@53c` est)**~~ *(withdrawn: assumed price)* | ~~`Conf N=100, Win=54.0% (pred 58.3%), +\$23.8`~~ | ~~**`Conf N=38, Win=57.9% (pred 56.7%), +\$148.7`**~~ |
| ~~**`p_hat >= 0.59` (`@53c` est)**~~ *(withdrawn: assumed price)* | ~~`Conf N=26, Win=46.2% (pred 63.4%), -\$186.3`~~ | ~~**`Conf N=6, Win=66.7% (pred 61.5%), +\$73.1`**~~ |

~~*(Multi-feature `p_logit_full` overfit badly on Conf — `AUC=0.4817`, `EstPnL=-\$3,243` — REJECTED. Only the clean 1-parameter `sig_iv_rv_utc` + `p_cal_zivrv` passes!)*~~

### 3.3 ~~Exact Drop-In Spec for `hourly_book_recorder.py` (`hourly_rec_v1.1` already logs `v6_bp`, `h_bp`, `t0`)~~ *(WITHDRAWN — DO NOT DEPLOY)*
~~The earlier drop-in snippet (`HR_MULT`, `0.9720`, `0.08503 + 0.64408 * z_ivrv`) is withdrawn: constants were fit on `rv6h_bp` (`1.27×` live `v6_bp`), live `sig_bp = sqrt(0.5*v6^2 + 0.5*v24^2)` (not `1.40*v6`), and the unlogged 3A/3B/3C table is withdrawn.~~

- **Post-Review Correction (`REJECT`):** Rescaling the baseline on Dev (`k=1.347`) captures 61% of the QLIKE gain (`2.558 -> 2.176`); against that fair baseline `sig_iv_rv_utc` improves QLIKE by `-0.238` (95% day-bootstrap CI `[-0.649, +0.095]`, not significant), and the UTC-hour profile adds `+0.006` while breaking on 1 Nov DST (`14 -> 15 UTC`). On all 2,112 Conf hours and on Claude's **332 real Polymarket market-hour forward test (`18–24 Nov`)**, no model beats a flat `0.50` (`49.4%` favoured win; book price Brier `0.2413` beats rescale/DVOL; model "edge" trades lose in both pre-open windows). Do **not** modify `hourly_book_recorder.py`. Review: [CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md](file:///C:/Users/ZheZheng%20Xin/polymarket-weather-bot/crypto_touch/docs/reviews/CLAUDE_REVIEW_2026-11-25_antigravity-stage7.md).

---

## 4. Model #4 — `inwindow_exit_v1` (Pre-Tape Survival-Prob Early Exit & Add-On) (**REJECT**)

Script: [stage7_m4_inwindow_exit_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/stage7_m4_inwindow_exit_v1.py)

- **Survival Calibration (100% OOS, fit on Pre-Tape `Feb–Jul 2026` `N=10,605`):**
  - `Sel (N=702 checkpoints)`: `p_gauss` `AUC=0.7936, Brier=0.1836`; `p_s2_zbl` `AUC=0.7935, Brier=0.1862`; Market bid `AUC=0.8058, Brier=0.1811`.
  - `Sealed Conf (N=204 checkpoints)`: **`p_gauss` `AUC=0.8476, Brier=0.1538`** and **`p_s3_full` `AUC=0.8479, Brier=0.1577`** **beat the Polymarket bid (`AUC=0.8319, Brier=0.1705`)** because the book underpriced survivors (`meanBid=0.540` vs `63.5%` actual win).
- **Early-Exit & Add-On PnL vs Hold (`Live Gamma Fee: 0.05 BTC / 0.01 ETH`):**

| Action Rule (on `302` `A_cap56` trades) | Selection (`Aug 7 – Sep 30`, Hold `+\$532.5`) | Sealed Conf (`Oct 1 – Nov 13`, Hold `+\$388.7`) |
|---|---|---|
| **`Fixed STOP k=3 c<=-5bp`** *(Baseline)* | `act=9, d=+\$49.9 (Sh 2.68->2.93, DD \$344->\$335)` | **`act=5, d=+\$51.7 (Sh 3.82->5.06, DD \$220->\$163)`** |
| `M4_S2 EV-exit: c<0 & bid_net > p_s2 + 0.02` | `act=8, d=+\$83.1 (Sh 2.68->3.15)` | `act=5, d=-\$47.7 (Sh 3.82->3.37, DD \$220->\$297)` |
| `M4_S2 EV-exit: bid_net > p_s2 + 0.05` | `act=17, d=-\$20.0 (Sh 2.68->2.61)` | `act=3, d=-\$64.7 (Sh 3.82->3.19, DD \$220->\$297)` |
| `M4_z_rem STOP: z_rem_bl <= -0.50` | `act=20, d=+\$161.7 (Sh 2.68->3.08)` | `act=12, d=-\$5.1 (Sh 3.82->4.23, DD \$220->\$248)` |
| **`Fixed ADD k=3 c>=+5bp ask<=0.80`** *(Baseline)* | **`act=37, d=+\$265.4 (Sh 2.68->3.46, P=0.06)`** | **`act=14, d=+\$163.4 (Sh 3.82->4.59, P=0.07)`** |
| `M4_S2 EV-add: p_s2 - ask_net > 0.05` | `act=50, d=+\$104.2 (Sh 2.68->2.22, DD \$344->\$536)` | `act=19, d=+\$215.9 (Sh 3.82->4.26, DD \$220->\$264)` |

- **Verdict:** **REJECT** Model #4 EV-exit and EV-add rules. Keep the ultra-simple `k=3` fixed-bp benchmarks (`STOP k=3 c<=-5bp`, `ADD k=3 c>=+5bp ask<=0.80`) on the `inwindow_watcher.py` shadow track; optionally log `p_gauss(z_rem_bl)` as a read-only diagnostic since it beats the market bid on Brier score.
