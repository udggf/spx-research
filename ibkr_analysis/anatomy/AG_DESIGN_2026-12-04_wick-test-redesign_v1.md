FIX AND RUN

## 1. Why the rehearsal failed (section 12)

Neither the feature store nor the LightGBM trees failed. On the noiseless planted signal (`+-0.15u` when the closed 5m wick is `>= 0.45 ATR5` and exceeds the opposite wick, `lw_diag_oracle_train2_v1.py`), a perfect oracle gets `G = -0.1691u` and `B2` trees get `-0.1672u` (`98.9%` of the oracle; correlation `0.954`, `R^2 = 89.2%` across all SPY rows). Three test-design flaws caused the rehearsal failure:

1. **Collinearity of a single-bar wick with `B0` and `B1` put the `-0.05u` difference bar at or beyond the theoretical ceiling.**
   - `B0` (no explicit candles) already scored `-0.1178u` (`70%` of the oracle) on the pure plant (`r = 0.498` on all SPY rows). Push moments sit near 6-bar extremes, where `b0_dist_hi = (max_{t-5..t} h - c_t) / ATR5`, `b0_dayhi`, and `b0_ret5` algebraically reconstruct most of an against-push wick whenever bar `t` sets the recent extreme.
   - `B1` scored `-0.1335u` (`79%` of the oracle; `r = 0.696`). Every bar in `B1` has both `rng = (h - l) / ATR` and `body = (c - o) / ATR`, so `rng - |body| = (uw + lw) / ATR` (total wick length is already in `B1`), and `b1_m1_0..7` (the last eight 1-minute bodies and returns) trace the intra-5m spike and pullback inside bar `t`.
   - Subtracting those baselines left a noiseless ceiling of `-0.0513u` for `C-tree` (`B2 - B0`) and **`-0.0356u` for `W-tree` (`B2 - B1`)**. For `W-tree`, `-0.0356u` is strictly weaker than `-0.0500u`, so `W-tree` was **mathematically impossible to pass even with infinite data and zero noise**. Also, `planted_shuf` (`lw_train_train2_v1.py:56`) only shuffled `B2` columns while leaving `B1` unshuffled, so `C-tree` (`B2 vs B0`) was never tested against its true null (`B1 + B2` shuffled).

2. **The Gate 1 statistic (`G(big) - G(small)`) discarded both continuous forecast information and the with-push tail (`null SD = 0.0307u`).**
   - Turning continuous predictions into two binary 15% buckets on `27,070` overlapping SPY push moments left `SD = 0.0307u` under noise and `0.0179u` under the plant. In the single rehearsal draw, `B2`'s bucket caught `+0.0138u` of background noise while `B0`'s caught `-0.0049u` (`+0.0187u` headwind), pulling `-0.0494u` down to `-0.0307u` (`p = 0.043`).
   - Comparing only the bottom 15% against the remaining 85% also threw away `B2`'s largest advantage over `B0`: **with-push continuation wicks (top 15%)**. On an up push (`run >= 2 ATR5`), `b0_dist_lo` sits 6 bars back at the start of the rally, so `B0` is blind to bar `t`'s lower wick while faking its upper wick. Measuring `bot15 - top15` on the exact same `27,070` SPY push moments jumps from `-0.0307u` (`z = -1.73`) to **`-0.1502u` (`z = -5.83`)** for `C-tree` and `-0.0734u` (`z = -3.86`) for `W-tree`.
   - **Warning on raw squared-error gain (`lw_diag_power_train2_v1.py`):** `(y - s_small)^2 - (y - s_big)^2 = 2 y (s_big - s_small) + (s_small^2 - s_big^2)` **must not be used raw**. Because `min_trees = 100` (`lw_train_train2_v1.py:86`) overfits slightly more on `69` `B0` features than on `198` `B1` or `337` `B2` features under `feature_fraction = 0.5`, the variance-penalty term `s_small^2 - s_big^2` is positive under pure scrambled noise at **`z = +8.97` across all 15 symbols (`z = +5.79` on SPY)**, causing the `z = +3.01` false alarm on `noise B1 vs B0` SPY noted in section 12.

3. **Networks (`N0`, `N2`) failed as wick readers.**
   - On the noiseless plant, `N2` scored `-0.1183u` vs `B0`'s `-0.1178u` (zero incremental wick capture; `+0.0072u` wrong sign with noise). Half-grid training (`m % 10 == 0`), 3-layer time-averaged convolutions, and `float16` smoothing blurred sharp single-bar wick thresholds. Drop `N0`, `N2`, and `C-net` before any real run.

---

## 2. Verdict at SPY option trading costs: FIX AND RUN (trees only, one run)

Judge by the 9-cent option round-trip cost and N6's 907 trades (`+9.0` cents net, `+18.0` cents gross, `SD = 201.8` cents, median N6 `u = 71` SPY cents; SPY push `u15` median `60` cents since 2022, `36` cents in 2018-2020):

- **Standalone wick trading is dead at 9-cent costs.** Clearing a 9-cent option round-trip plus margin requires `~13+` option cents gross (`~26-30` SPY cents, or `0.45u-0.50u` in 15 minutes). Both the hardcoded wick map (`WM`, all 9 tests `|D| <= 0.03u` on 5m SPY) and re-entry breakouts (`PX`, `+0.018u` and `+0.020u`) showed standalone OHLCV wick moves are nowhere near that bar.
- **Skipping bad N6 entries does NOT pay the 9-cent spread — it saves it.** If a learned wick-plus-context model flags a worst 15% of N6 entries that merely average `-8` to `-15` cents net (`+1` to `-6` cents gross, i.e. `17` to `24` option cents worse than kept trades, or `~0.15u-0.25u` total / `~0.07u-0.10u` incremental on SPY), skipping them raises N6 value per opportunity from `+9.0` cents to **`+11.5` to `+12.6` cents (`+28%` to `+40%` more net profit)**.
- **Why `FIX AND RUN` beats both `DROP` and `REPLACE` right now:**
  1. Both feature stores (`lw_out/` and `lw_out_co/`, 337 features across 17 symbols) are **already built and audited**, **zero real outcomes have been read**, and one 3-rung tree run takes **1.5 to 2 hours**.
  2. Dropping now would leave the owner's core question (*can a model learn how candle wicks interact with RSI, EMAs, levels, and multi-timeframe momentum without hardcoded rules?*) unanswered solely because our own rehearsal used an impossible `-0.05u` collinear bucket hurdle.
  3. If the fixed tree test fails (still ~80-85% likely), section 9 closes OHLCV candle shape cleanly and permanently with zero doubt about statistical power. Note up front that Gate 2 on 907 trades (`46.9`-cent 80%-power detectable gap) can only confirm a **large** N6 filter effect in sample (`~31` cents for 50% power).

---

## 3. Exact replacement text for `PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md`

Replace the network lines of **Section 3**, **Section 5**, **Section 8 (steps 3-4)**, and **Section 9** with the text below (Sections 0-2, 4, 6, and 10 stay unchanged):

> **Section 3 (Models — amendment before any real outcome):**
> Run the LightGBM tree rungs `B0`, `B1`, `B2` exactly as registered. Networks (`N0`, `N2`, `C-net`, FiLM) are dropped before any real outcome because `N2` failed to read the noiseless planted wick in rehearsal (`-0.1183u` vs `B0` `-0.1178u`).
>
> **Section 5 (Gate 1, information — replacement before any real outcome):**
> - **Rows:** SPY's `27,070` registered 5m push moments (`z = 1.25`), scored out of fold (`assert` all `27,070` have a finite score).
> - **Named tests (`p < 0.01` each):** **C-tree:** `B2` vs `B0`. **W-tree:** `B2` vs `B1`. **Gated S-tree** (tested only if `C-tree` passes and `W-tree` fails): `B1` vs `B0`.
> - **Statistics:**
>   1. Skip-bucket gap `G(larger)` (unchanged): within each test fold, flag the lowest-scoring 15% of push moments on `s * f(x)` (ties broken by `seed 20261204`); `G` = mean `s * y` of the bucket minus the remaining 85%.
>   2. Out-of-fold orthogonalized forecast covariance `C(larger, smaller)`: for each moment `i` in fold `k`, let `s_big,i` and `s_small,i` be the out-of-fold raw scores `f(x)` and fit the score projection `gamma_{-k} = max(0, sum_{j != k} s_big,j * s_small,j / max(sum_{j != k} s_small,j^2, 1e-12))` strictly on the other five folds (`j != k`, using scores only, never `y`). Define `c_i = (y_i - s_small,i) * (s_big,i - gamma_{-k} * s_small,i)`, `C = mean_i(c_i)`, and `Delta_rms = sign(C) * sqrt(|C|)` (root-mean-square incremental forecast in units of `u15`). Under both pure noise (`E[y | X] = 0`) and any composite null where the extra columns add no true signal (`E[y | X_big] = E[y | X_small]`), `E[c_i] <= 0` with zero overfit-variance bias. (`Tail15 = mean(bot 15%) - mean(top 15%)` is reported alongside as shown-only.)
> - **Pass rule, all three required per test:**
>   1. `G(larger) <= -0.10u` (overall 15% skip bucket trails the rest by at least `0.10u`).
>   2. `C(larger, smaller) >= +0.0009` (`Delta_rms >= +0.030u`) **and one-sided `p < 0.01`** from `20,000` within-era multinomial resamples of fixed 5-session blocks (`ALLD` of SPY + seven stocks, `seed 20261204`, `c_i` fixed per moment, `p = (1 + resamples with C* <= 0) / 20,001`).
>   3. **Replication (`C > 0` in all five):** `E1` (`era == 1` moments), `E2` (`era == 2` moments), the **seven stocks' push moments pooled** (`186,396` moments, `gamma_{-k}` across folds `1..6`), **walk-forward** (`SPY` push moments in scored years `2022-2025`, `gamma_{-k}` across folds `3..6`), and the **rebuilt-highs-and-lows run** (`lw_out_co`: every intraday and non-reserved daily high/low rebuilt from 1-minute opens and closes; both models of the pair retrained; population, `s`, and `y` unchanged).
>
> **Section 8.3-8.4 (Rehearsals required before `REAL_RUN_ALLOWED`):**
> - **Noise rehearsal (`oof_noise_*`):** `C-tree`, `W-tree`, and `S-tree` must all fail condition (2), and `0.0009` must exceed `2.5` bootstrap null SDs. *(Verified on existing `oof_noise_folds_*`: `C-tree` `C = -0.000026, SD = 0.000035, p = 0.769`; `W-tree` `C = -0.000066, SD = 0.000025, p = 0.996`; `S-tree` `C = +0.000037, SD = 0.000027, p = 0.089`; `0.0009` is `25.7` and `36.0` null SDs.)*
> - **Planted rehearsal (`c = 0.45`, `+-0.15u` on 5m wick, `oof_planted_*`):** `C-tree` and `W-tree` must both pass conditions (1) and (2) and have `C > 0` in `E1`, `E2`, and `R7`. *(Verified on existing `oof_planted_folds_*`: `C-tree` `G = -0.1533u`, `C = +0.003565, Delta_rms = +0.0597u, p = 0.00005`; `W-tree` `G = -0.1533u`, `C = +0.002047, Delta_rms = +0.0452u, p = 0.00005`; all `E1/E2/R7 > +0.0020`.)*
> - **Matched shuffled-column controls:** With `B2`-only columns swapped across days (`planted_shuf`, already run), **`W-tree` must fail condition (2)** *(verified: `C = +0.000013, Delta_rms = +0.0036u, p = 0.345`)*. With `B1 + B2` columns swapped across days (`planted_shuf_b12`, one 30-minute `B2` folds run still to execute before `REAL_RUN_ALLOWED`), **`C-tree` must fail condition (2)**.
>
> **What each outcome of the one real run means:**
> - **Both `C-tree` and `W-tree` fail Gate 1:** Learned candle shape and wicks on OHLCV bars carry no material 15-minute directional edge beyond momentum, EMAs, and levels; **the OHLCV candle-shape line closes permanently** (section 9).
> - **`C-tree` passes, `W-tree` fails, `S-tree` passes:** Multi-timeframe bar bodies/ranges (`B1`), not wick asymmetry (`B2`), add the signal.
> - **Gate 1 passes AND Gate 2 passes:** Real learned wick/candle signal that beats N6's `9`-cent cost and `202`-cent variance in sample; freeze model, run the one forward Gate 1 check on reserved data (section 10), and shadow-log N6 skips (`30`-skip drop rule).
> - **Gate 1 passes AND Gate 2 fails:** Real equity wick effect (`>= 0.033u` RMS), too small or noisy on N6's 907 trades (`46.9`-cent MDE) to filter live N6; N6 stays unchanged.

### Smallest true effect reliably detected (80% power)
- **Gate 1 (`p < 0.01` + `C >= 0.0009` + `G <= -0.10u` on `27,070` SPY push moments):** Across all push moments, `SE(C) approx 0.0064 * Delta_rms`, so clearing both `p < 0.01` (`3.17 SE`) and `C >= 0.0009` with 80% power requires **`Delta_rms >= 0.033u`** (`2.0` SPY cents since 2022; `1.2` SPY cents in 2018-2020). Concentrated on the `~30%` of push moments with an active wick (`15%` against-push, `15%` with-push), that is **`0.060u` of unique non-collinear wick shift** (`3.6` SPY cents since 2022; `2.2` cents in 2018-2020). Accounting for the measured `25%` (`B0`) and `45%` (`B1`) variance overlap with momentum and 1-minute bars, the smallest **raw** active-wick shift reliably detected is **`0.075u` for `C-tree` (`4.5` SPY cents since 2022, `2.7` cents in 2018-2020; `~2.2` ATM option cents)** and **`0.090u` for `W-tree` (`5.4` SPY cents since 2022, `3.2` cents in 2018-2020; `~2.7` ATM option cents)**, paired with true `G(B2) <= -0.115u` (`6.9` SPY cents since 2022).
- **Gate 2 (`p < 0.05` on `907` N6 trades, `SD = 201.8` cents):** **`46.9` option cents** between skipped 15% and kept 85% (`~0.66u` of N6's `71`-cent median `u`; `30.9` option cents at 50% power).

---

## 4. Note if Gate 1 fails (where wicks could matter next, without repeating closed OHLCV lines)

Do not replace LW with another OHLCV bar test: hardcoded multi-timeframe wicks (`WM` H1/H2/S5/I1/I15/I60/ID/T1/T15), re-entry breakouts (`PX1`/`PX5`), and OHLCV reversal scorecards (`R1-R7`) are already closed, and N6's `907` trades are too few to train an in-trade OHLCV exit learner. If LW's single real tree run fails, candle wicks reopen **only** with non-OHLCV microstructure or option quotes (section 9): specifically **quote-confirmed rejection** (whether a 5m wick coincides with 1-second BBO bid/ask size collapse or option IV expansion relative to realized ATR). Keep that closed until this 1.5-hour tree run finishes.