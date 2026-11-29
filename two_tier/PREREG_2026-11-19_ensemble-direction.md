# Pre-registration: Ensemble Boost SPY Direction Model (`15m`, `60m`, `D1`)

**Pre-registered:** 2026-11-19 ~19:30 AEST (before building dataset or fitting/scoring any model).  
**Owner Request:** *"Now, using the new model or the new ensemble boost method, let's try to predict SPY movement. Train the new model."* Paper-only research (`USD 2,000` benchmark; no options; `2024–2025` SPY LOCKED).

## 1. Why This Differs From Earlier `direction_model.py` (`0 / 8` FAIL)
- [PREREG_2026-11-19_direction-model.md](file:///D:/0dte/two_tier/PREREG_2026-11-19_direction-model.md) used only single un-bagged `XGBoost (depth=3, Huber)` and `Ridge` on `~40` simple return/macro columns — omitting `ta_2018_2023.parquet` (`158` multi-timeframe TA/candle/pattern cols), `context_2018_2023.parquet` (`39` streak/volume/range cols), `clean/extra_2018_2023.parquet` (`95` options-flow, GEX walls/flip, smile, macro events), and `15m Slow Stoch(14,3,3)` / `60m Wilder RSI(6)`.
- Because predicting raw `bp` let volatile crisis/late-day swings dominate gradients, `60m xgb` achieved `IC +0.141` mostly from time-of-day/volatility structure while confident traded edge stayed `+0.35 bp`.
- Here we deploy the repo's **5-seed 3-model Ensemble Boost (`m0`: strongly regularized `XGBoost` + `HistGradientBoosting` + `ExtraTrees`, seeds `(7, 11, 23, 41, 59)`)** with **two direction-focused objectives** across the **full ~330-feature leak-free stack**.

## 2. Data, Strict Splits, & Targets
- **Sessions:** All full regular SPY sessions `2018-01-02 .. 2023-12-29` (`>= 380` 1m bars/day, `1,493` sessions). **Strict `< 2024-01-01` filter & assert on every input.** Zero `2024+` files read or copied to `train2`.
- **Leak Check Enforced:** Uses `clean/extra_2018_2023.parquet` (`vi_1d_open_gap` removed; verified `0` flat OHLC rows in `VIX` and `VIX9D` across `2018–2023`). Left-joined cleanly onto all `1,493` sessions (`NaN` on pre-2022 non-0DTE Tue/Thu days handled natively by trees / training-median imputed for `ExtraTrees`).
- **Execution-Realistic Targets (Pure SPY Spot, Dividend-Adjusted):**
  - **`15m` & `60m`:** Decision times `T = 600, 615, ..., 900` ET (`01:00..06:00 AEST` in Nov–Mar EST; `21` marks/day). Entry at `open(T)`, exit at `open(T + h)` (or last close at `959` when `T + h = 960`), return in `bp`.
  - **`D1`:** Decision at daily close (`15:59`), return to next session close with `spy_dividends.csv` dividends added back, in `bp`.
  - *Note:* `D5` is excluded from pass/fail because `~100` non-overlapping 5-day weeks in 2022–2023 fails the `expected t >= 2.80` power floor (`max expected t ~ 2.0` even at `IC = 0.20`).
- **Walk-Forward Split:**
  - **Discovery OOF:** Expanding walk-forward (`2018 -> 2019`, `2018–19 -> 2020`, `2018–20 -> 2021`).
  - **Validation (held out once):** Train `2018–2021` -> predict `2022–2023`.

## 3. Models Tested (`M = 6`: `2 Methods x 3 Horizons`)
Shared hyperparameters matching repo `m0` ensemble boost (`depth=2, lr=0.03, n_estimators=400, colsample/max_features=0.4/0.5, reg_lambda=20.0, ExtraTrees=200`, averaged over seeds `(7, 11, 23, 41, 59)`), with ex-ante sample-size leaf scaling `leaf = max(20, int(300 * min(1.0, len(tr) / 60000)))` (`ExtraTrees min_samples_leaf = max(10, leaf // 2)`):
1. **`Ens_Cls` (Classifier Ensemble Boost):** `XGBClassifier` + `HistGradientBoostingClassifier` + `ExtraTreesClassifier` predicting **`P(y > 0) - 0.5`** directly on binary up/down direction (`y_bp > 0`), eliminating high-vol gradient distortion.
2. **`Ens_VolReg` (Vol-Normalized Regressor Ensemble Boost):** `XGBRegressor` + `HistGradientBoostingRegressor` + `ExtraTreesRegressor` predicting **`y_bp / rv_local`** (clipped at training `[0.01, 0.99]` quantiles), weighting calm and turbulent regimes equally in Sharpe units.

## 4. Power & PASS Criteria
- `M = 6` family `5%` bar **`t >= 2.50`** -> minimum run power **`expected t >= 2.80`**:
  - `15m` (`~10,500` val rows, `~500` days): detecting `IC >= 0.03` (`expected t_IC > 5.0`) or `2.5 bp` confident edge (`expected t_edge ~ 4.7`).
  - `60m` (`~10,500` val rows, `~500` days): detecting `IC >= 0.04` (`expected t_IC > 5.0`) or `4.5 bp` confident edge (`expected t_edge ~ 3.2`).
  - `D1` (`~497` val days): detecting `IC >= 0.13` (`expected t_IC ~ 2.9`).
- **PASS (ALL 4 required per cell; SEs clustered by day for `15m/60m` and by month for `D1`):**
  1. Discovery OOF `IC > 0` AND Validation `IC > 0` with clustered **`t_IC >= 2.50`**;
  2. Strictly causal **`OOF-q80`** confident-call Validation edge (trades where `|p| >= quantile(|oof_p|, 0.80)`) **`>= +2.0 bp`** (beats `MES` `0.25 pt/side + $1.24` hurdle) with clustered **`t_edge >= 2.00`**;
  3. Validation confident-call edge beats the matched unconditional `"Always Long SPY"` benchmark;
  4. Positive confident-call edge in **both** `2022` and `2023` individually (`mean_2022 > 0` and `mean_2023 > 0`).
- Reported beside (descriptive only, not second pass/fail): non-overlapping 1-position-at-a-time trade simulation, `USD 2,000` SPY share P&L (`0.5 bp` spread), `1-MES` P&L (`$3.74` RT), `Long` vs `Short` breakdown, and top feature importances (`base / TA / context / extra`).

## Pre-Run Review Amendments (2026-11-19 ~20:19 AEST, before any result is read)
Added from independent review prior to scoring (the initial background run was cancelled and its log deleted unread):
1. **Re-used `2022–2023` Validation Disclosure:** `2022–2023` was already scored by `direction_model.py` (`PREREG_2026-11-19_direction-model.md`) and its findings (e.g., `60m xgb` within-day IC vs flat edge) motivated this ensemble/objective design. Therefore, any `PASS` here is **not** a clean out-of-sample confirmation and **must be confirmed once on locked `2024–2025` SPY data, only on the owner's explicit word**.
2. **`D1` Look-Ahead Fix:** Decision at `15:59` close with same-day `16:15` VIX close and `16:00` EOD features would be look-ahead. **Fix applied before scoring:** keep all `16:00 / 16:15` EOD inputs from session `t` and change the `D1` target to **enter at the next session's `09:30` open -> next session's `16:00` close** (`(CLOSE[t+1] / OPEN[t+1] - 1) * 1e4`; zero overnight dividend span, all inputs known ~17 hours before entry).
3. **Pooled Intraday IC Reported Beside Within-Day IC:** Because intraday IC is computed within each day across the 21 decision times (which can reward within-day time-of-day ranking without cross-day directional skill), we also report the **pooled Spearman IC across all intraday rows** beside the within-day average IC for both Discovery OOF and Validation.

## Results (run 2026-11-19 ~20:26–20:43 AEST, `ml/ensemble_direction.py`, `ml/ensemble_direction.log`)

**VERDICT: 0 of 6 PASS** (`1,044.0s` on `train2`; zero post-hoc tuning on `2018–2023`; `2024–2025` SPY remains LOCKED).

| Horizon | Method | Disc OOF IC (`t` / pooled) | Val IC (`t` / pooled) | Val Conf `OOF-q80` (`n`, edge, `t`) | Always Long (conf) | `2022` / `2023` (bp) | Non-Ovlp Gross / Net MES / Net SPY | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `15m` | `Ens_Cls` | `+0.0557` (`+6.79` / `+0.0354`) | `+0.0339` (`+3.26` / `+0.0325`) | `1,487` / `+0.17 bp` (`+0.41`) | `-0.00 bp` | `+0.87` / `-0.44` | `+0.17` / `-1.83` / `-0.33 bp` | **FAIL** |
| `15m` | `Ens_VolReg` | `+0.0302` (`+3.70` / `+0.0359`) | `-0.0095` (`-0.97` / `+0.0321`) | `825` / `+1.19 bp` (`+1.94`) | `-0.33 bp` | `+1.76` / `+0.57` | `+1.19` / `-0.81` / `+0.69 bp` | **FAIL** |
| `60m` | `Ens_Cls` | `+0.1638` (`+13.71` / `+0.0385`) | `+0.0930` (`+5.79` / `+0.0262`) | `1,073` / `+0.72 bp` (`+0.40`) | `+0.96 bp` | `-1.46` / `+3.90` | `+1.85` / `-0.15` / `+1.35 bp` | **FAIL** |
| `60m` | `Ens_VolReg` | `+0.0951` (`+7.63` / `+0.0318`) | `+0.0149` (`+0.94` / `+0.0400`) | `243` / `+2.21 bp` (`+0.80`) | `+3.11 bp` | `-5.19` / `+4.69` | `+4.24` / `+2.24` / `+3.74 bp` | **FAIL** |
| `D1` *(next open->close)* | `Ens_Cls` | `-0.0531` (`-1.22`) | `-0.0140` (`+0.20`) | `133` / `+5.09 bp` (`+0.72`) | `+5.09 bp` | `+9.66` / `-0.48` | `+5.09` / `+3.09` / `+4.59 bp` | **FAIL** |
| `D1` *(next open->close)* | `Ens_VolReg` | `-0.0382` (`-1.22`) | `-0.0938` (`-1.55`) | `59` / `-5.73 bp` (`-0.52`) | `+1.21 bp` | `-7.66` / `-0.95` | `-5.73` / `-7.73` / `-6.23 bp` | **FAIL** |

- **Interpretation:** Upgrading from single `XGB/Ridge` (`40` features) to the 5-seed 3-model ensemble boost (`XGBoost + HistGradientBoosting + ExtraTrees`, `350` TA + flow + GEX + context + cross-asset features) did **not** produce a tradeable SPY directional edge. Pooled intraday ICs stayed around `+0.026..+0.040`, confident edges on `60m` and `D1` lost to or matched passive `"Always Long SPY"`, and the cleanest intraday cell (`15m Ens_VolReg`, `+1.19 bp`, `t = +1.94`, `55.8%` win) stayed below the `2.0 bp` MES cost hurdle (`-0.81 bp` net). No variants or tuning on `2018–2023`; `2024–2025` SPY remains locked.
