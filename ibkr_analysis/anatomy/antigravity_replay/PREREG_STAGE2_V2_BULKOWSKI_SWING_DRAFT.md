# Stage 2 v2 Draft Preregistration — Bulkowski Daily-Swing L1–L9 Learner (Anti-Overfit Redesign)

> [!IMPORTANT]
> **DRAFT FOR OWNER & CLAUDE AUDIT BEFORE ANY SCORING.**
> Strictly follows `PREREG_2026-11-22_a100-minute-learner-validation_v1.md` (Purged Calendar-Year CPCV `2016–23`, `N = 8, k = 2 -> 28 splits -> 7 paths`).
> Both the `2024–25` lockbox and the `2025–26` Massive holdout stay **100% SEALED** (`cut = "2023-12-31"` enforced at load).
> Because `2016–23` has been observed across Stages 1–2, every parameter, feature, pattern, and gate below is **fixed before any Stage 2 v2 run**, and all trials are added to the strict cumulative ledger.

---

## 1. Why Stage 2 v2 Exists (Every Change Tied to an Audited Stage 2 v1 Failure)

| Audited Stage 2 v1 Root Cause | Stage 2 v2 Design Fix |
|---|---|
| **60-min `12.4 bp` noise & `89.9%` time exits** on every 5th minute (`149,957` overlapping rows) | **Daily / multi-day swing (`H = 8` trading days)** matching Bulkowski's empirical `6–10` bar trend duration (`3%–6%` moves vs `0.009%` SPY round-trip cost) and `MinuteReplayEngine` MOC execution + minute-by-minute intraday stops. |
| **Day-fingerprinting features (`926` cols with raw `*_age` counters + outcome-based `top_k=48` selection)** let trees/MLP memorize training sessions | **ZERO outcome-based feature selection** and **ZERO raw `*_age` counters or price levels**. Fixed compact set of **`32` stationary daily features** (+ `4` causal per-split HMM regime features = **`36` total**), explicitly listed in Section 2 before any run. |
| **Over-parameterized nonlinear memorization** (`lgbm` `0.64` / `cpu_resmlp` `0.67` in-sample -> `0.496 / 0.491` OOS) | **Drop ResMLP entirely.** Strictly regularized shallow ensemble: **`L2 LogisticRegression(C=0.05)`** + **shallow `LightGBM(max_depth=2, num_leaves=4, min_child_samples=120, reg_alpha=2.0, reg_lambda=15.0)`** with **inner purged early stopping** (`early_stopping_rounds=15`, `n_estimators <= 150`). Every leaf must cover `>= 120` trading days (~half a trading year). |
| **Missing Bulkowski (*Encyclopedia of Candlestick Charts*, 2008) empirical drivers & 12 textbook-inverted patterns in `L3b`** | Embed all **8 Bulkowski conditioning drivers (`3B.5`)** + **25 non-rare Investment-Grade & Top-15 daily candlestick patterns (`4B.54`)** signed by **actual empirical direction** (inverting textbook traps like *Inverted Hammer*, *Hanging Man*, *Deliberation*, *Doji Star*, *Matching Low*, *Stick Sandwich*, *Thrusting*), plus **82% opening-gap confirmation (`5B.37`)** and **91% heavy breakout-bar volume**. |
| **`__main__` pickle bug** (`FROZEN_*.pkl` failed plain `pickle.load()`) | Define all pickled model/policy/HMM classes in the importable module `antigravity_replay/stage2_v2_models.py` and verify plain `pickle.load()` inside a fresh child Python process in `--verify-v2`. |

---

## 2. Fixed Compact Feature Set (`32` Daily Features + `4` Per-Split Causal HMM = `36` Total)

**Strict rules:** Zero outcome-based selection; zero absolute price levels; zero raw volume levels; zero unbounded `*_age` counters; **100% strictly causal** (verified by `2020-12-31` truncation check: `max |diff| == 0.0` across all 32 features). All daily OHLC features use forward-adjusted `ao, ah, al, ac` (using only dividends paid by day `t`, zero hindsight) and prior-day VIX (`W.vix_prev`, zero same-day VIX leak).

### Group A — Bulkowski Continuous Candle Geometry & Climax (`3B.5`, 7 features)
1. `BK_range_ratio_22`: `(ah - al) / median_22(ah - al, shift=1)`, clipped `[0, 5]` (Bulkowski #1 driver: `96% vs 4%` tall vs short).
2. `BK_body_ratio_22`: `|ac - ao| / median_22(|ac - ao|, shift=1)`, clipped `[0, 5]`.
3. `BK_climax_146_hi`: `1.0` if `(ah - al) > 1.46 * mean_22(ah - al, shift=1)` and `ah > max(ah[t-1..t-3])` else `0.0` (`67%` peak turn within `±1` bar).
4. `BK_climax_146_lo`: `1.0` if `(ah - al) > 1.46 * mean_22(ah - al, shift=1)` and `al < min(al[t-1..t-3])` else `0.0` (`72%` valley turn within `±1` bar).
5. `BK_ushadow_ratio_6`: `(ah - max(ao, ac)) / mean_6(ushadow, shift=1)`, clipped `[0, 5]` (`87%` upper-shadow edge).
6. `BK_lshadow_ratio_6`: `(min(ao, ac) - al) / mean_6(lshadow, shift=1)`, clipped `[0, 5]` (`88%` lower-shadow edge).
7. `BK_bar_clv`: `(ac - al) / max(ah - al, 1e-8)` — closing position third (`40%` low / `32%` mid / `28%` high).

### Group B — Bulkowski Trend, 252-Day Range & Confirmation (`3B.5` + `5B.37`, 7 features)
8. `BK_dist_ema50_atr`: `(ac - EMA50(ac)) / atr14_adj`, clipped `[-6, 6]` (`86%` below-50-EMA edge).
9. `BK_below_ema50`: `1.0` if `ac < EMA50(ac)` else `0.0`.
10. `BK_pos_252d`: `(ac - min_252(al)) / max(max_252(ah) - min_252(al), 1e-8)` (`84%` lowest third; reversals `45%/43%` at extremes vs `12%` mid).
11. `BK_in_low_third_252d`: `1.0` if `BK_pos_252d < 1/3` else `0.0`.
12. `BK_rvol_21`: `v_file / mean_21(v_file, shift=1)`, clipped `[0, 5]` (`91%` heavy breakout volume).
13. `BK_gap_atr`: `(o_eff[t] - c_official[t-1]) / (atr14_adj[t-1] / fac[t-1])`, clipped `[-4, 4]`.
14. `BK_primary_x_pullback`: `sign(ac - SMA200(ac)) * (-ret_5d / max(atr14_frac, 1e-4))`, clipped `[-6, 6]` (Bulkowski Findings #16–#17: secondary pullback aligned with primary trend).

### Group C — Bulkowski Empirical-Direction Investment-Grade & Top-15 Patterns (`4B.54`, 6 composite features)
Computed from **25 non-rare daily candlestick patterns** coded to Bulkowski's `Table X.1` rules and signed strictly by **actual empirical bull-market direction** (NOT inverted textbook theory):
- **10 newly added Investment-Grade / Top-15 patterns missing from `L3b`:** *Three Outside Up* (`+1, 75%`), *Three Outside Down* (`-1, 69%`), *Two Black Gapping Candles* (`-1, 68%`), *Above the Stomach* (`+1, 66%`), *Last Engulfing Bottom* (`-1, 65%`), *Last Engulfing Top* (`+1, 68%`), *Deliberation* (`+1, 77%`, empirically bullish continuation), *Matching Low* (`-1, 61%`, empirically bearish continuation), *Stick Sandwich* (`-1, 62%`, empirically bearish continuation), *Thrusting* (`+1, 57%`, empirically bullish reversal).
- **15 empirical-direction-verified core patterns:** *Hammer* (`+1, 60%`), *Inverted Hammer* (`-1, 65%`, empirically bearish continuation), *Hanging Man* (`+1, 59%`, empirically bullish continuation), *Bullish Engulfing* (`+1, 63%`), *Bearish Engulfing* (`-1, 79%`), *Piercing* (`+1, 64%`), *Dark Cloud Cover* (`-1, 60%`), *Morning Star* (`+1, 78%`), *Evening Star* (`-1, 72%`), *Three Black Crows* (`-1, 78%`), *Three White Soldiers* (`+1, 82%`), *Doji Star Bullish* (`-1, 64%`, empirically bearish continuation), *Doji Star Bearish* (`+1, 69%`, empirically bullish continuation), *Falling Window* (`-1, 67%`), *Rising Window* (`+1, 65%`).

Aggregated into **6 dense stationary features** (avoiding sparse binary-dummy tree overfitting):
15. `BK_pat_bull_score`: sum of `(acc - 0.50)` over firing bullish-empirical patterns on day `t`, clipped `[0, 1.5]`.
16. `BK_pat_bear_score`: sum of `(acc - 0.50)` over firing bearish-empirical patterns on day `t`, clipped `[0, 1.5]`.
17. `BK_pat_net_dir`: `BK_pat_bull_score - BK_pat_bear_score`.
18. `BK_pat_height_atr`: pattern envelope height `[max(H_pat) - min(L_pat)] / atr14_adj` when any pattern fires (`0.0` otherwise), clipped `[0, 5]`.
19. `BK_gap_conf_82`: `sign(BK_pat_net_dir[t-1]) * clip(BK_gap_atr[t], -2.0, 2.0)` — **82% opening-gap confirmation** on day `t` of day `t-1`'s pattern.
20. `BK_brk_vol_conf_91`: `+1.0` if `ac[t] > max(ah[t-3..t-1]) & BK_rvol_21[t] > 1.0`, `-1.0` if `ac[t] < min(al[t-3..t-1]) & BK_rvol_21[t] > 1.0`, else `0.0` — **91% heavy breakout-bar volume confirmation**.

### Group D — Core L1/L2/L3/L4 Daily Swing Context (12 stationary features)
21. `L1_above_sma200`: `1.0` if `ac > SMA200(ac)` else `0.0`.
22. `L1_dist_sma200_atr`: `(ac - SMA200(ac)) / atr14_adj`, clipped `[-10, 10]`.
23. `L1_dist_sma5_atr`: `(ac - SMA5(ac)) / atr14_adj`, clipped `[-5, 5]`.
24. `L1_ret_1d_atr`: `(ac / ac[t-1] - 1) / atr14_frac`, clipped `[-5, 5]`.
25. `L1_ret_5d_atr`: `(ac / ac[t-5] - 1) / (atr14_frac * sqrt(5))`, clipped `[-5, 5]`.
26. `L1_ret_20d_atr`: `(ac / ac[t-20] - 1) / (atr14_frac * sqrt(20))`, clipped `[-5, 5]`.
27. `L1_atr14_pct_rank_252`: causal rolling 252-day percentile rank of `atr14_frac`.
28. `L1_rv_ratio_5_20`: `std_5(rtr) / max(std_20(rtr), 1e-6)`, clipped `[0, 4]`.
29. `L4_vix_prev`: prior-day VIX close (`W.vix_prev`).
30. `L4_vix_pct252_prev`: causal rolling 252-day percentile rank of `W.vix_prev`.
31. `L4_cum_rsi2`: Connors 2-day cumulative Wilder `RSI(2)` (`(RSI2[t] + RSI2[t-1]) / 2`).
32. `L3_cs_spread_rel`: Corwin–Schultz daily high-low spread divided by rolling 60-day median, clipped `[0, 5]`.

Plus **4 per-split CausalStickyHMM features** (`HMM_P0, HMM_P1, HMM_P2, HMM_ENTROPY`) fitted strictly on each split's 6 training years using `[L4_vix_prev, L4_vix_pct252_prev, L1_rv_ratio_5_20, L1_kaufman_er_10]` and causally forward-filtered (`alpha_t`).

---

## 3. Frozen Swing Execution, Triple-Barrier Labels & Exact Replay Parity

| Constant | Frozen Value | Role |
|---|---|---|
| Decision & Entry Cadence | Daily `16:00` MOC (`c_official[t]`) | Exact `MinuteReplayEngine` MOC fill (`$0` slippage, `$0.0045/sh` entry comm) |
| `horizon_days` (`H`) | `8` trading days | Matches Bulkowski's empirical `6–10` bar trend end |
| `k_sl` | `1.5` ATR(14) | Hard intraday protective stop: `stop_adj = ac[t] - side * 1.5 * atr14_adj[t]` |
| `k_tp` | `2.0` ATR(14) | MOC take-profit target: `side * (ac[t+k] - ac[t]) >= 2.0 * atr14_adj[t]` (`1.33:1` R:R) |
| `embargo_days` (`E`) | `5` trading days | Purged `[t0, t1]` overlap + 5-session embargo after every test year |
| `DIR_MARGIN` | `0.04` | Minimum directional probability gap `|p_long - p_short|` |
| `THR_GRID` | `(0.52, 0.55, 0.58, 0.62)` | 4-value inner-OOF threshold grid (`+4` ledger trials) |

- **Exact 1-to-1 Label vs `MinuteReplayEngine` Parity (verified on 100% of test events in `--verify-v2`):**
  - Entry at Day `t` `16:00` MOC (`entry_px = c_official[t]`, `stop_adj = ac[t] - side * k_sl * atr14_adj[t]`).
  - For each holding day `d = t + 1 .. min(t + H, n - 1)`:
    1. Accrue real SSGA dividends (`W.div[d]`) and short borrow (`0.30%/yr` calendar nights).
    2. Check overnight gap-through stop at `09:30` MOO (`open_px <= stop_px_d` long / `>=` short -> fill at `open_px` with `$0.01/sh` stop slippage).
    3. Walk every 1-minute bar `09:30..15:59` (or synthetic half-day bar): if `low <= stop_px_d` (long) / `high >= stop_px_d` (short), stop fills at `min(bar_o, stop_px_d)` / `max(bar_o, stop_px_d)` with `$0.01/sh` stop slippage.
    4. At `16:00` MOC (if still open): if `side * (ac[d] - ac[t]) >= k_tp * atr14_adj[t]` (`target_moc`), OR `d - t >= H` (`time_moc`), OR `d == n - 1` (`end of data`), exit at `c_official[d]` (`$0` slippage, `$0.0045/sh` exit comm).
  - Binary targets: `y_long = (long_net_ret > 0)`, `y_short = (short_net_ret > 0)` strictly net of commission, stop slippage, dividends, and short borrow.

---

## 4. Model Architecture & Anti-Overfitting Controls

Inside each of the **28 Purged CPCV splits** (6 training years; purge overlapping `[t0, t1]` intervals + `E = 5` trading-day embargo):
1. Compute daily AFML average uniqueness weights (`avgU`) strictly on the 6 training years' `[entry_day_idx, exit_day_idx]` intervals.
2. Fit training-only median imputation + standardization (`mu_, sd_`) strictly on each training split (and strictly inside each inner training fold during inner CV!).
3. **Two Strictly Regularized Members (NO ResMLP, NO feature selection):**
   - `l2_logreg`: `LogisticRegression(C=0.05, penalty="l2", max_iter=1000, random_state=seed)`.
   - `lgbm_d2`: `LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=120, learning_rate=0.03, n_estimators=150, subsample=0.75, subsample_freq=1, colsample_bytree=0.75, reg_alpha=2.0, reg_lambda=15.0, random_state=seed)` with **inner early stopping** (`early_stopping_rounds=15` on inner purged validation folds; final full-split fit uses the median best iteration clipped to `[10, 150]`).
4. **Disjoint Inner CV (6 training years -> 3 early-stop folds + 3 calibration/threshold folds):**
   - Inverse-logloss weights across `[l2_logreg, lgbm_d2]` + Platt calibration (`_NumpyL2LogReg(l2=1.0)`) + `thr ∈ THR_GRID` selected strictly on disjoint inner `cal_splits`.
5. **Action Selection:** `side = +1 if p_long >= p_short else -1`; emit `ENTER(side)` iff `max(p_long, p_short) >= thr` AND `|p_long - p_short| >= 0.04`; otherwise `CASH`.
6. **Mandatory Overfit Telemetry:** Automatically compute and report **both OOS AUC and In-Sample AUC** for `l2_logreg`, `lgbm_d2`, and the combined ensemble (`overfit_gap = auc_is - auc_oos`).

---

## 5. Two-Phase Gate Structure & Trial Ledger

### Phase A — Fast Signal & Overfit Gate (`--phase fast_gate`, cheap CPU, no P&L peeking)
- Average each day's 7 OOS path predictions (`p_long`, `p_short`).
- Compute pooled OOS AUC with a **97.5% day-block bootstrap CI** (`2,000` resamples, 5-day blocks; Bonferroni-adjusted for 2 directional heads), per-year OOS AUC (`2016–23`), and full-data in-sample AUC per member.
- **Fast-Gate PASS (on at least one directional head):**
  - Pooled OOS AUC `>= 0.53`, **AND**
  - Lower bound of 97.5% block-bootstrap CI `> 0.50`, **AND**
  - `>= 6/8` calendar years with OOS AUC `> 0.50`.

### Phase B — Full Replay & 3 Economic Gates (`--phase full`, run only after Fast-Gate PASS or explicit owner approval)
- Replay all 7 CPCV paths through `MinuteReplayEngine` (`$100k` fixed Layer 6 rails, full dividends/borrow/intraday stops, `record_all_decisions=True`).
- **Gate 1 (Paths + Joint Holm–Bonferroni `m = 4`):** `>= 5/7` paths with `mean net per trade > 0`, **AND** pooled day-clustered one-sided `p` passes **Holm–Bonferroni at `alpha = 0.05`** across `{Stage1_B, Stage1_E, Stage2_Minute, Stage2_V2_BulkowskiSwing}` (plus any completed Stage 3 p-values if `--extra-holm-p` is provided).
- **Gate 2 (Matched 8,000 Random Swing Benchmark):** Beat `>= 90%` of `8,000` random entry-day runs matching exact trade count per year AND exact long/short direction mix, replayed through exact single-position + `$100k` Layer 6 rails + dividends + borrow + intraday stops.
- **Gate 3 (Bootstrap):** `2,500`-resample bootstrap of pooled OOS daily P&L: `P(total < 0) < 5%`.
- **Diagnostics & Freeze:** `PBO`, strict-ledger `DSR` (`strict_N = 428,558 + 2 (Phase A heads) + 4 (Phase B thr grid) = 428,564`, or `+4` higher if Stage 3 runs first), `HHI`, `ex_2best`, Carver cost speed, full L1–L9 Path-0 journal, all-7-paths blotters & decision log, frozen model bundle (`stage2_v2_models.py` classes, fresh-process `pickle.load()` verified) + SHA-256.

---

## Owner Sign-Off Checklist (Required Before Scoring)
1. Approve `PREREG_STAGE2_V2_BULKOWSKI_SWING_DRAFT.md` (fixed 32 features + 4 HMM, `H = 8d`, `k_sl = 1.5`, `k_tp = 2.0`, shallow `L2 + depth-2 LGBM`, Phase A + Phase B gates, Holm `m = 4`).
2. Confirm `--verify-v2` passes all 6 mechanical & zero-lookahead tests cleanly.
3. Authorize running `--phase fast_gate` first on `train2` (and `--phase full` only if Phase A passes).
