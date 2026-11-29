# Antigravity Audit of Stage 4 P2 (`C2f-Clean-8`)

**Auditor:** Antigravity  
**Date:** 23 Nov 2026  
**Audited Files:**
- `anatomy/PREREG_STAGE4_P2_c2f-clean-8_v1.md`
- `anatomy/stage4_P2_c2f_clean8_v1.py` — **SHA-256 verified identical local & `train2`:** `0ae0f1a791e4346cb886b599c6f5bec0410b4150c47ca9153026441c0872c45b`
- `anatomy/l3f_orderflow_v1.py` — **SHA-256 verified identical local & `train2`:** `21faefddf00b955ff21f9fcbda048047d504d6fe51da5be4ce0b05c8886e1176`
- `options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet` (`train2:/home/replay/mm/in/`)

**Method:** Static line-by-line audit + strictly outcome-free input/extract & synthetic model-API checks (zero real 2016–23 outcomes touched; zero 2024–25 reads).

**Overall Verdict:** **DO NOT RUN AS-IS — 2 MUST-FIX BUGS** (one guaranteed hard runtime crash on Split 0; one silent LightGBM class-imbalance bug that re-introduces cross-split intercept drift and distorts the 50/50 ensemble). All seals, causality rules, and prereg definitions are otherwise **CLEAN**.

---

## Must-Fix Items (Blocking Real Run)

### M1. Guaranteed Hard Crash on Split 0: `L1_atr_bp_daily` Is `NaN` on `2016-01-04` -> All Training Weights Become `NaN`
- **Where:** `stage4_P2_c2f_clean8_v1.py:62-64, 135, 185-190, 220`
- **Exact mechanism verified on `train2` (outcome-free check):**
  - `W.start_idx = 252` (`W.dates[252] = "2016-01-04"`, `W.is_full_day[252] = True`), so all 8 rows of `2016-01-04` are included in `E` (`t = 252 != 0`).
  - In `/home/replay/mm/out/full/L1/2016.parquet`, `L1_atr_bp_daily` is **`NaN` on all 8 rows of `2016-01-04`** (`8` NaNs total across `2016–2023`).
  - Inside `train_weights(net, mins, af)` (`lines 185-190`):
    ```python
    w = np.minimum(np.abs(net) / af, 3.0)
    for m in np.unique(mins):
        k = mins == m; out[k] = w[k] / max(w[k].mean(), 1e-12)
    ```
    On every split where `2016` is in training (`21 / 28` splits, starting at `s_i = 0`), `af` has `NaN` on `2016-01-04` -> `w` has `NaN` in all 8 minute buckets -> `w[k].mean()` returns `NaN` -> `max(NaN, 1e-12)` returns `NaN` -> **`out` becomes 100% `NaN` for the entire training split**, crashing `LogisticRegression.fit(..., sample_weight=w)` with `ValueError: Input sample_weight contains NaN`.
- **Fix:** Inside `train_weights(net, mins, af)`, fill non-finite/non-positive `af` strictly from the training split's median (`af_safe = np.where(np.isfinite(af) & (af > 1e-8), af, np.nanmedian(af))`) and guard with `np.nanmean` (or set `w = np.where(np.isfinite(w), w, 1.0)`).

### M2. `class_weight="balanced"` + Asymmetric `sample_weight=w` Leaves LightGBM Heavily Unbalanced (Distorts 50/50 Blend & Re-Introduces A4 Intercept Drift)
- **Where:** `stage4_P2_c2f_clean8_v1.py:173-177, 185-190`
- **Exact mechanism verified on `train2`'s venv (`sklearn` + `lightgbm`, synthetic test):**
  - When `y` has `55%` positives and `sample_weight=w` has asymmetric magnitude (`0.8` on `y=1`, `1.4` on `y=0`, mimicking SPY's negative skewness `E[|down|] > E[|up|]`):
    - `LogisticRegression(C=0.005, class_weight="balanced").fit(X, y, sample_weight=w)` -> `mean(p_lr) = 0.5002`
    - `LGBMClassifier(..., class_weight="balanced").fit(X, y, sample_weight=w)` -> **`mean(p_gb) = 0.3651`**!
  - Because `LGBMClassifier` computes `class_weight="balanced"` from unweighted class counts rather than equalizing the weighted sample mass `sum(w[y == c])`, SPY's larger down-move magnitudes shift LightGBM's baseline probabilities well away from `0.50` — **and by different amounts across splits** (e.g., splits containing 2020/2022 crashes vs calm bull years), re-introducing A4 cross-split intercept drift and skewing `0.5 * (p_lr + p_gb)` (`line 177`).
- **Fix:** Balance the **actual weighted class mass** explicitly inside `train_weights(net, y, mins, af)` (after equalizing per-minute means, or via 20-step raking across `{minute, class}`):
  ```python
  for c in (0, 1):
      mc = (y == c)
      out[mc] *= (len(y) / 2.0) / max(out[mc].sum(), 1e-12)
  ```
  and set `class_weight=None` in **both** `LogisticRegression` and `LGBMClassifier`. Verified on `train2` synthetic test: gives exact **`LR = 0.5002`**, **`GB = 0.5003`**.

---

## Should-Fix Items (Non-Blocking, Improves Statistical Hygiene)

### S1. `rsess` Is Not Scaled by Elapsed Session Time Inside Pooled OLS `with_resid`
- **Where:** `stage4_P2_c2f_clean8_v1.py:139, 158-161`
- **Issue:** `r15` is properly scaled by `sqrt(15 / 390)`, but `rsess = (cls / o930 - 1) / atr_frac` has **no** `sqrt(elapsed_min / 390)` factor. Across the 8 times (`10:00` = 30 min elapsed vs `15:00` = 330 min elapsed), `Var(rsess)` increases by **~11x**, while `F_spy_np_sess` remains bounded in `[-1, +1]`. Pooled OLS (`line 160`) therefore fits a slope dominated by `14:30/15:00` and under-orthogonalizes `10:00/10:30`.
- **Fix:** Scale `rsess = (cls / o930 - 1) / (atr_frac * np.sqrt((E.minute.values - 569.0) / 390.0))` (or fit per-minute OLS inside `with_resid`).

### S2. Unclipped `r15` / `rsess` Outliers Inside `np.polyfit`
- **Where:** `stage4_P2_c2f_clean8_v1.py:159-161`
- **Issue:** A handful of March 2020 `±8σ` intraday return bars exert high leverage on the OLS slope `b` in `np.polyfit(r_tr[ok], f_tr[ok], 1)` (`line 160`). Clipping `r_tr` to `[-4, 4]` (or winsorizing at training 1st/99th percentiles) before fitting `b` makes `D_np15_resid` and `D_npsess_resid` much more stable across splits.

### S3. Dead Unused Variables `g0`, `g1`
- **Where:** `stage4_P2_c2f_clean8_v1.py:210`
- **Issue:** `g0` and `g1` are computed on line 210 and never used anywhere (remove for clarity).

---

## Verified Clean (Passed Audit)

| Check | Status | Evidence |
|---|---|---|
| **Hard seal (`<= 2023-12-31`)** | **PASS** | `load_market_world(cut="2023-12-31")` (`line 48`); `FlowState` enforces `<= 2023-12-31` (`l3f_orderflow_v1.py:18-19`); `assert FL.date.max() <= "2023-12-31"` (`line 82`); extract verified `min=2015-06-01`, `max=2023-12-29`. |
| **5-symbol flow extract integrity** | **PASS** | `860,869 x 15`, `0` duplicates, `0` non-5m buckets (`mod in [570, 970]`), `2,012 / 2,012` trading days present for ALL 5 symbols (`SPY, QQQ, IWM, AAPL, TSLA`), `0` non-SPY days in `FS.days`. |
| **Flow bucket causality** | **PASS** | `n = (m - 570 + 1) // 5` (`line 99`, `l3f_orderflow_v1.py:49`); all 8 decision times satisfy `(m - 569) % 5 == 0` -> exact `0`-min lag, strictly completed buckets (`stamp + 5 <= m + 1`). Decomposed SPY net premium asserted exact `< 1e-9` vs `FlowState` (`line 132`). |
| **Previous-day flow causality & embargo** | **PASS** | `dprev = di - 1` (`line 120`) resolves to `2015-12-31` on `2016-01-04` (`0` missing prevdays); `calendar_year_cpcv_masks` (`line 216`) enforces `embargo_days = 1`, purging the first trading day after each held-out year from training so no held-out-year prevday leaks into train. |
| **Residual OLS, scaling, & weights nesting** | **PASS** | `with_resid` (`lines 155-162, 218`), `robust` (`lines 165-169, 219`), and `train_weights` (`line 220`) fit strictly on `tri` only (zero test-row leakage). |
| **Pre-registration agreement** | **PASS** | Exact match to `PREREG_STAGE4_P2_c2f-clean-8_v1.md`: 8 full / 4 early rows, 25 inputs, C2 labels, hyperparameters, 97.5% day-block bootstrap, PASS bar, and ledger (`428,609 -> 428,611`). |
| **Zero forbidden imports** | **PASS** | No import from `run_stage2_v2_swing.py`. |
