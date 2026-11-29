# Pre-registration (Development / Diagnostic): Lean 12-Feature Rolling Two-Head SPY Model (Move Size x Direction)

**Pre-registered:** 2026-11-19 ~21:16 AEST (before training or scoring).  
**Owner Request:** Combine the lean 6-feature set + SPY move-size predictors + technical oscillators (`RSI(6)`, `Slow Stoch`), fixing the 350-feature bloat and stale `2018–2021` static split. Paper only (`USD 2,000` benchmark; no options; **`2024–2025` SPY remains LOCKED**).

## 1. Mandatory Disclosure (Not an Independent Out-of-Sample Pass)
- Several features below (`td_vs_ylow`, `b_qqq_open`, `ta15_ema50_dist`, `pd_range`, `b_vix`, `b_dix`, `b_gex`) were inspected in `ml/feature_ic_audit.log` on `2018–2023`.
- Therefore, **no result on `2018–2023` can be treated as a clean out-of-sample PASS**. This run is a **development & overfitting diagnostic** (measuring `train_IC` vs `OOF_IC` vs `val_IC`, testing whether rolling quarterly retraining + lean 12 features + a dedicated Move-Size head improves stability). Any viable rule must be confirmed on **live forward paper data** or **once on locked `2024–2025` SPY (owner's explicit word only)**.

## 2. Lean Feature Set (`12` Pure SPY/ETF/Vol/TA Features — Zero 0DTE/Smile `extra` Columns)
1. **Direction / Context (`4`):** `td_vs_ylow` (SPY vs yesterday's low), `b_qqq_open` (QQQ return since open), `b_dix` (prior-day DIX), `b_tod` (time of day).
2. **Technical (`3`):** `ta15_ema50_dist` (`15m` distance from `EMA(50)`), `ta15_stoch_k` (`15m` Slow `Stoch(14,3,3) %K`), `ta60_rsi6` (`60m` Wilder `RSI(6)`).
3. **Move Size / Volatility (`5`):** `b_vix` (prior-day VIX close), `b_rv5` (5d RV), `b_rv22` (22d RV), `b_gex` (prior-day GEX), `pd_range` (prior-day range %), plus `b_rv30` (30m realized vol) and `abs_r60m = |b_r60m|` (`14` total columns, zero `extra` / `sm_*` / `fl_*` / `gx_*` columns).

## 3. Architecture & Rolling Quarterly Walk-Forward (`15m` and `60m`)
- **Rolling Window (fixes stale `2018–2021` regime split):** For every test quarter `q` from `2020-Q1` through `2023-Q4` (`16` quarterly folds: `2020–2021` Discovery OOF, `2022–2023` Validation), train strictly on the **preceding 8 calendar quarters (2 rolling years)** (`t < q_start`).
- **Two-Head Ensemble (`3` seeds x `XGBoost + HistGradientBoosting`, `max_depth=2`, `lr=0.03`, `n_estimators=250`, `reg_lambda=20.0`, `min_leaf=100`, `colsample=0.8`):**
  - **Head 1 (`Size`):** Regresses `log1p(|y_bp|)` -> predicts `pred_size_bp = expm1(pred)` (expected move size in bp).
  - **Head 2 (`Direction`):** Classifies `y_bp > 0` -> predicts `p_dir = P(up) - 0.5`.
  - **Combined Score (`Expected Edge`):** `score = (2 * p_dir) * pred_size_bp` (trades only when *both* direction confidence and expected move size are large; causal top-20% threshold taken strictly from the prior 4 quarters' OOF `|score|`).
- **Diagnostics Printed:**
  - `train_IC` vs `OOF (2020–21) pooled_IC` vs `Val (2022–23) pooled_IC` (direct overfitting gauge for both Size and Direction heads!).
  - Non-overlapping 1-trade-at-a-time Validation (`2022–2023`) results on top-20% `Size x Direction` trades vs `"Always Long SPY"`, `2022` vs `2023` split, `MES 2.0 bp` net, `SPY 0.5 bp` net, `$2,000` cash P&L, and exact feature importance shares across the 14 features.

## Results (run 2026-11-19 ~21:19–21:20 AEST, `ml/lean_size_dir_spy.py`, `ml/lean_size_dir_spy.log`, `92.5s`)

**VERDICT: DIRECTION FAILS (`+0.14 bp` / `+0.78 bp`); MOVE SIZE HOLDS STRONGLY (`val_IC = +0.40..+0.41`).** (`2024–2025` SPY remains LOCKED.)

| Head | Horizon | `train_IC` | `disc_OOF (20–21)` | `val (22–23)` | Top Features |
|---|---|---:|---:|---:|---|
| **Move Size** (`\|y\|`) | `15m` | `+0.5266` | `+0.5276` | **`+0.4132`** | `b_rv30` (`47.8%`), `b_vix` (`22.0%`), `pd_range` (`12.9%`) |
| **Move Size** (`\|y\|`) | `60m` | `+0.5167` | `+0.4901` | **`+0.3973`** | `b_rv30` (`42.6%`), `b_vix` (`22.6%`), `pd_range` (`13.0%`), `b_gex` (`8.1%`) |
| **Direction** (`P(up)`) | `15m` | `+0.1286` | `+0.0294` | **`+0.0157`** | Flat uniform noise (`6.6%–8.2%` across all 14 features) |
| **Direction** (`P(up)`) | `60m` | `+0.2260` | `+0.0584` | **`+0.0304`** | Flat uniform noise (`5.7%–9.2%` across all 14 features) |

- **Combined `Dir x Size` Rolling-q80 Non-Overlapping Validation (`2022–2023`):**
  - `15m`: `n = 2,528`, gross `+0.14 bp` (`t = +0.28`, `53.2%` win), net MES `-1.86 bp`, net SPY `-0.36 bp` (**`-$181.7`** over 2 yrs on `$2,000` SPY cash).
  - `60m`: `n = 798`, gross `+0.78 bp` (`t = +0.45`, `53.1%` win; `2022 = -0.02 bp`, `2023 = +6.40 bp`), net MES `-1.22 bp`, net SPY `+0.28 bp` (**`+$45.3`** over 2 yrs on `$2,000` SPY cash).
