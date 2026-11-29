# Independent Adversarial Audit — 0DTE SPY Options Pipeline (`D:\0dte\two_tier\ml\`)

**Audit Date:** 2026-11-18  
**Scope:** Full read-only verification on `2018–2023` data (`< 2024-01-01`). All `2024+` Hugging Face derived rows and `D:\0dte\databento\*.db` remained locked and unopened.  
**Audit Scripts:** [audit_00_inspect_meta.py](file:///D:/0dte/two_tier/audit_antigravity/audit_00_inspect_meta.py) through [audit_11_verify_headline_exact.py](file:///D:/0dte/two_tier/audit_antigravity/audit_11_verify_headline_exact.py) in `D:\0dte\two_tier\audit_antigravity\`.

---

## Executive Verdict

1. **The headline strategy (`side45 | all | m2 | exp | BUY | q=0.02`) is NOT a deployable edge.** While we reproduced its `112` trades (`mean = $17.79`, `t = 2.08`, `total = $1,992.40`) to `$0.00000000` from saved predictions, **only `1 / 3,418` (`0.03%`) variants in `scored_batch1.csv` cleared `t >= 2.0`** (whereas pure random noise across `3,418` independent tests expects **`~77.8` hits `>= 2.0`**, `E[max Z] = 3.58`), `0` variants met the pipeline's own `CAND` criteria (`t >= 3.0`, `n >= 100`, `max_dd < $500`, `4+` positive folds), and **`83.6%` of variants lost money** (median `t = -1.515`).
2. **Severe feature lookahead in `fs="all"` (`vi_1d_open_gap`):** For `222` trading days (`2022-05-13..2023-03-31`, `10,370` non-null rows across `extra_2018_2023.parquet`), Cboe's pre-launch backfill of `VIX1D` sets **`OPEN == HIGH == LOW == CLOSE` = EOD closing value**. Thus `build_extra.py:104` leaks day `D`'s **16:00 close-to-close VIX1D return (`r = 1.0000` with EOD VIX1D change)** into `10:05–15:00` intraday predictions throughout `2022H1`–`2023H1`.
3. **Under real IBKR single-contract economics (`$1.00` minimum per leg per order plus pass-through fees `~$2.08` RT vs `$1.30` modeled), `112` headline trades drop to `$17.01`–`$17.09` (`t = 1.99–2.00`), collapse to `t = 1.46–1.56` if the top 2 outlier trades (`35.0%` of profits) are removed (`t = 0.75` without top 5), and depend entirely on a fragile sliver of hyperparameter space.**
4. **Core intraday bar-alignment plumbing (`build_ml.py`, `build_ta.py`, `options_flow_5m`, `Kaggle OI`, `build_gex.py`, `build_events.py`) IS mostly causal and bug-free on timestamps/truncation**, despite real bugs in EOD fallback pricing (`stale_e`), credit-spread wing missingness/caps, `sweep3` target clipping, and `T = 600` omission.

---

## 1. Ranked Findings (CRITICAL / HIGH / MEDIUM / LOW)

### CRITICAL-1: `vi_1d_open_gap` Leaks Same-Day 16:00 EOD Close on 222 Days (`2022-05-13..2023-03-31`)
* **Location:** [build_extra.py:98-105](file:///D:/0dte/two_tier/ml/build_extra.py#L98-L105) (`d["vi_1d_open_gap"] = v1d.OPEN.reindex(days) / prev(v1d.CLOSE) - 1`), reading `D:\0dte\market_data\hf_gemini\cboe_vix1d_daily_pre20251103.csv`.
* **Root Cause:** Cboe launched live `VIX1D` in April 2023 and backfilled earlier historical rows (`2022-05-13` through `2023-03-31`) with synthetic EOD values where **`OPEN == HIGH == LOW == CLOSE`**. Calling `v1d.OPEN` on row `D` treats `16:00 ET` EOD `CLOSE(D)` as a morning opening print known before `10:00 ET`.
* **Self-Produced Evidence** ([audit_02](file:///D:/0dte/two_tier/audit_antigravity/audit_02_extra_flow_oi_events.py), [audit_09](file:///D:/0dte/two_tier/audit_antigravity/audit_09_complete_verification.py)):
  * In `2022-05-13..2023-03-31`, `222` of `222` `cboe_vix1d` rows satisfy `OPEN == HIGH == LOW == CLOSE`, affecting **`10,370` non-null rows** in `extra_2018_2023.parquet` (spanning Fold 1 tail, **100% of Fold 2 `2022H2`**, and Fold 3 `2023Q1` training & test).
  * Examples from `audit_02`: `2022-05-16` (`OPEN = 26.40 == CLOSE`, `prev_CLOSE = 33.63`, `vi_1d_open_gap = -0.2150`), `2022-05-18` (`OPEN = 30.96 == CLOSE`, `prev_CLOSE = 24.67`, `vi_1d_open_gap = +0.2550` — `10:05` already knew a `+25.5%` vol explosion!).
  * `corr(vi_1d_open_gap, VIX1D EOD return)` across `n = 173` ML nights (`2022-05-16..2023-03-31`) is **`1.0000`** (`corr` with `VIX` EOD change = `0.4242`), vs `0.4980` on live `VIX1D` (`2023-04-03..2023-12-29`, `n = 186`).
  * *Nuance (`audit_04` & `audit_07`):* On the `20,738` test rows of `side45__all__m2__exp` inside the backfill window, `corr(score, vi_1d_open_gap)` was only `0.0231`, and outside-window trades contributed `$1,822.40 / $1,992.40` (`82` trades, mean `$22.22`) vs `$170.00` (`30` trades, mean `$5.67`) inside the backfill window — yet removing `EX` (`base_ta` / `base_extra` / `base`) eliminates the headline result (`t = 1.45`, `-1.27`, `-2.74`), leaving the only `t >= 2.0` variant strictly dependent on the `all` feature set that includes leaked `vi_1d_open_gap`.

---

### CRITICAL-2: Multiple-Testing Illusion, Extreme Outlier & Parameter Fragility (`3,418` Variants)
* **Location:** [score_preds.py:40-73](file:///D:/0dte/two_tier/ml/score_preds.py#L40-L73), [scored_batch1.csv](file:///D:/0dte/two_tier/ml/scored_batch1.csv), [scored_batch1.txt:1-12](file:///D:/0dte/two_tier/ml/scored_batch1.txt#L1-L12).
* **Self-Produced Evidence** ([audit_04](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py), [audit_07](file:///D:/0dte/two_tier/audit_antigravity/audit_07_ml_truncation_and_ablation.py)):
  * **Zero Statistical Survival vs Noise Floor:** Across `3,418` scored rule variants (`270` models), **`83.6%` have `mean <= 0`** (`1,403` have `t <= -2.0`, `1,003` have `t <= -3.0`, median `t = -1.515`). Only **`1` variant (`0.03%`) clears `t >= 2.0`**, vs **`77.8` expected by chance** under $M = 3,418$ independent null tests (`E[max Z] = 3.58`; even at $M_{\text{eff}} = 50$ independent tests, `E[max Z] = 2.25`, `P(Z_max >= 2.08) = 61.7%`).
  * **Single-Fold & Top-Trade Dominance:** Fold 1 (`2022H1`) generates **`$1,553.60` (`78.0%` of total `$1,992.40`)** while Fold 3 (`2023H1`) loses **`-$501.70` (`-$55.74/trade`, `22.2%` win rate)**. Removing just the top **2** trades (`2022-02-11` `+$363.70`, `2022-02-25` `+$333.70`, `35.0%` of profit) drops `110` trades to **`mean = $11.77, t = 1.56`**. Removing the top **5** trades (`$1,459.50` = **`73.3%`** of total profit!) collapses the remaining `107` trades to **`mean = $4.98, t = 0.75`**.
  * **Hyperparameter & Window Cliff (`side45 | m2 | BUY`):** Holding model/rule fixed and changing only one axis destroys the result:
    * `q = 0.02 -> 0.05`: `mean = $17.79 (t=2.08)` -> **`$0.35 (t=0.07)`** (`q=0.10` -> `-$4.14`).
    * `window = exp -> ex2020`: flips to **`-$10.72/trade (t=-1.55, 0/5 folds)`**.
    * `window = exp -> roll3`: flips to **`-$1.26/trade (t=-0.19, 2/5 folds)`**.
    * `model = m2 -> m3`: drops to `$7.34/trade (t=1.00)`.
    * `fs = all -> base`: flips to **`-$21.43/trade (t=-2.74, 0/5 folds)`**.

---

### HIGH-3: Modeled Commissions (`$0.65`/leg) Ignore IBKR `$1.00` Order Minimum Per Leg and Pass-Through Fees
* **Location:** [build_ml.py:14,82,113](file:///D:/0dte/two_tier/ml/build_ml.py#L14), [sweep.py:22,35-43](file:///D:/0dte/two_tier/ml/sweep.py#L22), [score_preds.py:17,22-27](file:///D:/0dte/two_tier/ml/score_preds.py#L17), [hf_calibrate.py:11](file:///D:/0dte/two_tier/hf_calibrate.py#L11), vs verified official schedule in [broker_fees.md:36-99,226-297](file:///D:/0dte/market_data/hf_gemini/batch3/broker_fees.md#L36-L99).
* **Root Cause:** Pipeline deducts `$0.65` per leg each way (`$1.30` RT single option; `$2.60` RT 2-leg spread). On 1-contract orders, IBKR Fixed & Tiered charge a **`$1.00` minimum per order**, and IBKR explicitly states *"Order minimums will be applied to the individual legs of a COMBO order"* (`commissions-options.php`, quoted in `broker_fees.md:70`). Mandatory OCC (`$0.025`/leg), CAT (`$0.0003`), ORF (`~$0.008–$0.024`), and SEC Section 31 (`0.0000206 * sales`) bring actual minimum round-trip cash costs to **`~$2.08`** (`$2.05–$2.10` without exchange remove fees; up to `$3.05` removing liquidity on NYSE Arca) for 1 SPY option, and **`~$4.16`** for a 2-leg vertical spread (`up to $5.14`).
* **Self-Produced Evidence** ([audit_03](file:///D:/0dte/two_tier/audit_antigravity/audit_03_labels_costs_fills_gaps.py), [audit_04](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py)):
  * Adding only the `$1.00` commission minimum (`-$0.70`/trade RT) drops headline `side45|all|m2|exp|BUY|q=0.02` from **`mean=$17.79, total=$1,992.40, t=2.08, max_dd=$524.10`** to **`mean=$17.09, total=$1,914.00, t=2.00, max_dd=$529.00`** (and `$11.07, t=1.46` without top 2 trades). Including `$0.08` regulatory fees (`~$2.08` RT) lowers `mean` to **`$17.01, t = 1.99`**.
  * On 2-leg vertical spreads (`SELL1/2/3`), the real `$1.00`/leg minimum adds **`-$1.40`/trade** (`-$1.56` with pass-through fees), turning the best spread rule `sideEOD|base_extra|m2|ex2020|SELL2|q=0.02` (`$11.64`, `t=1.82`) down to **`$10.08–$10.24`**.

---

### HIGH-4: Fill Calibration (`hf_calibrate.py`) Cannot Justify `2018–2023` Equity-Option Fills, Wings, or Real Execution Latency
* **Location:** [hf_calibrate.py:41-125](file:///D:/0dte/two_tier/hf_calibrate.py#L41-L125) and [hf_calibrate.log:15-29](file:///D:/0dte/two_tier/hf_calibrate.log#L15-L29).
* **Self-Produced Evidence & Verification** ([hf_calibrate.log](file:///D:/0dte/two_tier/hf_calibrate.log), [audit_03](file:///D:/0dte/two_tier/audit_antigravity/audit_03_labels_costs_fills_gaps.py), [audit_07](file:///D:/0dte/two_tier/audit_antigravity/audit_07_ml_truncation_and_ablation.py)):
  1. **What `hf_calibrate.log` actually shows:** On `4,316` ATM (`K = round(spot)`, `ask >= $0.25`) samples across `41` nights in **Nov–Dec 2025**, `A1` (`prev_c + 1c` in, `xprev_c - 1c` out, `COMM = $0.65`) had mean return `-4.835%` vs real `ask/xbid` `-4.064%` (`model - real = -0.771 pts`, night `t = -8.5`, `sd = 1.96 pts`). So the `"within ~0.8 pts"` statement is numerically accurate *only* under exact `A1` conditions on that `2025` ATM sample.
  2. **Zero validity for `2018–2023` (especially `2018–2021`):** Nov–Dec 2025 had mean ATM bid-ask spread `$0.0117` (`99.91%` bar presence). By contrast (`audit_03`), `hf_0dte` ATM 1m median volume was **`57` in 2018** and **`66` in 2019** (vs `804` in 2023 — **12x–14x lower** than late-sample levels!), and `25%` of 5m ATM decision slots were missing or `<$0.25` in 2018–2019 (`44.3` of `60` slots/night). Applying a `$0.01`-spread 2025 proxy to 2018–2021 wide spreads/thin bars understates true entry/exit slippage (`~$0.02–$0.05+` spreads).
  3. **Invalid for spread wing strikes (`in_w1..3`, `x45_w1..3`):** `hf_calibrate.py:62-63` only checked ATM `K = round(spot)`. Wing strikes (`dist = 2`) in 2018–2019 had median volume **`15–19` contracts/min** (`10th percentile = 1–2 contracts/min`), median prices `$0.25–$0.48`, and `12.8%–15.4%` missing entry bars (`audit_07`).
  4. **Zero-latency assumption vs `B1`/`H`:** `A1` assumes the trader receives the `T-1` bar, computes `270+` features, and fills at `ask(T)` at exact instant `T` (`+0.00s` delay). Executing just 1 bar later (`B1`, `hf_calibrate.log:26`) blows up trade-by-trade tracking error from `sd = 1.96` to **`sd = 15.24 pts`** (`34.8%` of trades differ by `> 10 pts`), while `H` (`next_h`/`xnext_l`) drops returns by **`-11.25 pts`**.

---

### HIGH-5: `stale_e == 1` EOD Fallback Prices Expiring Worthless Options Hours Earlier (`build_ml.py:98-108`)
* **Location:** [build_ml.py:98-108](file:///D:/0dte/two_tier/ml/build_ml.py#L98-L108), [sweep.py:37-43](file:///D:/0dte/two_tier/ml/sweep.py#L37-L43), [score_preds.py:24-27](file:///D:/0dte/two_tier/ml/score_preds.py#L24-L27).
* **Root Cause:** When no trade occurs between `15:40–15:49` (`P(950, kk, rt, 10)`), `build_ml.py:103` scans backward `for t in range(939, T - 1, -1)` all the way to entry time `T` (`10:05+`), setting `stale_e = 1` (triggered if *any* of `xe` or `xe_w1..3` uses fallback). `sweep.py:38` (`sideEOD`) never filters out `stale_e == 1` and only marks `-100%` loss if `xe <= $0.02`.
* **Self-Produced Evidence** ([audit_01](file:///D:/0dte/two_tier/audit_antigravity/audit_01_bar_timing_and_truncation.py), [audit_05](file:///D:/0dte/two_tier/audit_antigravity/audit_05_edge_cases.py), [audit_09](file:///D:/0dte/two_tier/audit_antigravity/audit_09_complete_verification.py), [audit_10](file:///D:/0dte/two_tier/audit_antigravity/audit_10_ml_stateful_and_eod.py)):
  * **`10,671 / 112,840` (`9.46%`)** rows have `stale_e == 1` (`4,598` = **`35.2%`** in 2018; `4,474` = **`31.7%`** in 2019; `761` in 2020; `386` in 2021; `434` in 2022; `18` in 2023).
  * In 2018 (`170` ATM-stale rows), fallback lag from `15:49` had **median `23 min`, p75 `156 min` (2.6 hours early!), max `164 min`**.
  * Across `6,450` `sideEOD` rows with `stale_e == 1` and `xe > $0.02`, **`2,491` (`38.6%`) finished with `0.00` EOD intrinsic (`spot_close` OTM)** yet `ror_eod` exited them at a phantom **`mean xe = $0.113`**. On the #2 overall rule (`sideEOD | base_extra | m2 | roll3 | BUY | q=0.02`, `n=46`), `2` trades have `stale_e == 1` and actual EOD intrinsic PnL averages **`$50.00` vs modeled `$54.94`** (`audit_10`).

---

### HIGH-6: Missing-Exit Survivorship Bias, Hindsight Ordering Pattern, and Impossible Credit-Spread Payoffs
* **Location:** [build_ml.py:94-96,110-113](file:///D:/0dte/two_tier/ml/build_ml.py#L94-L96), [sweep.py:35-36,90,99-102](file:///D:/0dte/two_tier/ml/sweep.py#L35-L36), [score_preds.py:21-27,49-52](file:///D:/0dte/two_tier/ml/score_preds.py#L21-L27).
* **Self-Produced Evidence** ([audit_03](file:///D:/0dte/two_tier/audit_antigravity/audit_03_labels_costs_fills_gaps.py), [audit_04](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py), [audit_05](file:///D:/0dte/two_tier/audit_antigravity/audit_05_edge_cases.py), [audit_10](file:///D:/0dte/two_tier/audit_antigravity/audit_10_ml_stateful_and_eod.py)):
  1. **Unpriced Put Exits Are Disproportionately Losers:** `ror45` is `NaN` on `443` rows (`0.39%`; `2.32%` in 2018). For Put rows missing `x45` (`n=248`), SPY moved **against** the Put (`mean_signed_mv = -0.097%`, only `33.5%` favorable vs `53.6%` for non-missing Puts, `med c_in = $0.58`) — dropping `ror45.isna()` drops expiring OTM Put losers.
  2. **Missing Spread Wings (`x45_w2`) Drop Winning Credit Spreads:** `sell2_45` is missing on **`6,223 / 112,840` (`5.51%`)** rows (`15.4%` `in_w2` NaN in 2018; `12.8%` in 2019). On the `3,089` rows where ATM `x45` exists (`mean ror45 = -23.0%`, `mean x45 = $0.38`) but wing `x45_w2` is `NaN`, the short ATM leg lost value while the OTM wing went dead/worthless — dropping `sell2_45.isna()` discards winning credit spreads instead of marking worthless wings near `$0`.
  3. **Hindsight `first()` Ordering in Code (`score_preds.py:49,52`, `sweep.py:99,102`):** Filtering `~np.isnan(pay)` *before* `.groupby("night").first()` lets a trader who receives a signal at minute `T1` whose exit later turns out `NaN` skip `T1` via hindsight and take `T2 > T1` later that day (`0` days changed on headline `BUY` and `side45 SELL2` during `2021H2–2023H2` due to liquid 2021+ ATM bars, `audit_04`, but structurally lookahead-biased if used on 2018–2020 or illiquid contracts).
  4. **Impossible Spread Debits & Width Breaches (`sweep.py:35`, `score_preds.py:22`):** Because ATM exits use `back=2` (`T+43..44`) while wings use `back=5` (`T+40..44`) and **`deb` is neither floored at `0` nor capped at spread width `w` (`45m`/`60m`)**, `sell{w}_{45,60}` produces:
     * **Negative closing debits** (getting paid to buy back a credit spread!): **`4` rows in `sell2_45` (`min deb = -$2.02` on `2018-05-16 T=900 P273`: `x45=0.96, x45_w2=3.00`)**, `4` in `sell3_45`, `7` in `sell2_60`, `8` in `sell3_60`.
     * **Losses exceeding max spread width `$w*100`:** `6` rows in `sell1_45` (`min -$166.60`), `1` in `sell2_45` (`-$232.60` on `2022-01-26 T=880 P441`), `1` in `sell3_45` (`-$316.60`), plus `219`/`50`/`23` rows in `sell1/2/3_eod` up to **`-$398.60`** (on EOD, `sweep.py:42` caps debit at `w+0.02`, yet opening credit `< 0` minus `4*FEE` isn't lower-bounded at `-w*100` in `score_preds`/`sweep`).

---

### HIGH-7: `ev/` and `gx/` Ignored by `scored_batch1`; `sweep3.py` Target Clipping `[-100, 150]` Distorts Labels; `sweep4.py` Unfinished
* **Location:** [sweep.py:28,80](file:///D:/0dte/two_tier/ml/sweep.py#L28), [sweep3.py:20-25,40-41](file:///D:/0dte/two_tier/ml/sweep3.py#L20-L25), [sweep4.py:21-70](file:///D:/0dte/two_tier/ml/sweep4.py#L21-L70).
* **Self-Produced Evidence** ([audit_04](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py), [audit_06](file:///D:/0dte/two_tier/audit_antigravity/audit_06_sweep4_and_deepchecks.py)):
  * `sweep.py:28` loads `extra_2018_2023.parquet` (`56` cols), NOT `ml\ev\extra_2018_2023.parquet` (`69` cols) or `ml\gx\extra_2018_2023.parquet` (`90` cols). None of the event or GEX features entered `server_out\preds\` or `scored_batch1.csv`.
  * `preds34_snapshot.tgz` contains `435/480` incomplete `sweep3` targets (`c_*`, `d_*`); **`preds4/` (`sweep4.py` `bag5`) does not exist anywhere in `D:\0dte\two_tier\ml\`**.
  * `sweep3.py:40-41` calls `S.fit_predict`, which executes `sweep.py:80` (`y = np.clip(..., -100, 150)`). On `sell2_eod ($)`, **`13,183` rows (`12.13%`, min `-$320.60`)** are clipped at `-100`; on `ror45 (%)`, `1,656` rows (`1.47%`, max `1008.8%`) are clipped at `150`; on `c_mv45` (`mv45*100` in bps), any `45m` SPY move `> 1.50%` or `< -1.00%` is clipped.

---

### MEDIUM-8: `T = 600` (`10:00 ET`) Silently Excluded; Half-Days & 2020 Circuit-Breaker Days Dropped
* **Location:** [build_ml.py:29,50-52,80](file:///D:/0dte/two_tier/ml/build_ml.py#L29).
* **Self-Produced Evidence** ([audit_01](file:///D:/0dte/two_tier/audit_antigravity/audit_01_bar_timing_and_truncation.py), [audit_05](file:///D:/0dte/two_tier/audit_antigravity/audit_05_edge_cases.py), [audit_06](file:///D:/0dte/two_tier/audit_antigravity/audit_06_sweep4_and_deepchecks.py)):
  * `build_ml.py:50` starts `T = 600` (`10:00 ET`), but line 51 checks `any((T - j) not in cl for j in range(1, 32))`. For `T = 600`, `T - 31 = 569` (`09:29 ET`) never exists in regular-session stock bars (`570..959`), dropping **100% of `T = 600` rows across all `1,026` nights** (`T` actually starts at `605`, where **`25/112 = 22.3%`** of headline trades trigger!).
  * `build_ml.py:29` (`len(b) < 380`) drops all `16` short stock days in `2018–2023`, including early-close half-days (`max hm = 780`) AND all **`4` March 2020 COVID LULD market-wide halt days** (`2020-03-09, 12, 16, 18`, each `376` bars due to 14-min halts), selectively omitting extreme crash regimes.
  * `build_ml.py:80` (`a + 0.01 < 0.25`) filters by noisy `T-1` trade close (`c_in < 0.24`) rather than live ask (`hf_calibrate.py:102` used `ask >= 0.25`).

---

### MEDIUM-9: Calendar Desync in `Cboe shift(1)`, Unused Put/Call File, & Signal/Regime Clustering
* **Location:** [build_extra.py:98-105](file:///D:/0dte/two_tier/ml/build_extra.py#L98-L105), [score_preds.py:57-61](file:///D:/0dte/two_tier/ml/score_preds.py#L57-L61), `batch3\cboe_putcall_daily.csv`.
* **Self-Produced Evidence** ([audit_02](file:///D:/0dte/two_tier/audit_antigravity/audit_02_extra_flow_oi_events.py), [audit_04](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py), [audit_06](file:///D:/0dte/two_tier/audit_antigravity/audit_06_sweep4_and_deepchecks.py), [audit_08](file:///D:/0dte/two_tier/audit_antigravity/audit_08_ta20_ml_stateful_gex.py)):
  * `cboe_vix_daily_pre20251103.csv` contains **12 US market holidays** (`2022-05-30`, `2022-07-04`, `2023-06-19`, etc.) absent from `vix9d`/`vix3m`/`vvix`, so `s.shift(1).reindex(days)` (`build_extra.py:101`) mixes holiday VIX closes with prior equity-day VIX9D/VIX3M closes inside `vi_9d_over_vix` / `vi_vix_over_3m`; `cboe_skew` is missing `2018-12-03` and `2019-07-05`, producing `NaN` in `vi_skew`.
  * `cboe_putcall_daily.csv` is unused anywhere in `ml\extra_2018_2023.parquet`, `ev\`, or `gx\`.
  * The `112` headline trades cluster temporally and by side: **`60/111` consecutive trades occur within `<= 3` calendar days** (`17` on consecutive days, max `4` trades/week in `2023-W32` & `2023-W39`); **`50.9%` (`57/112`) fire by `10:30` (`25` at `10:05`, `15` at `10:30` when 1h TA bars first update!)**; and **Puts contribute `64.8%` of profits** (`64` trades, `$20.17/trade` vs Calls `48` trades, `$14.62/trade`). Week-clustered SE drops `t` from `2.08` -> **`2.02`**; month-clustered drops `t` -> **`1.98`**.

---

### LOW-10: Fragile Microsecond Timestamp Division, Hardcoded FOMC `14:00`, & Retail Frictions
* **Location:** [build_ta.py:67,72](file:///D:/0dte/two_tier/ml/build_ta.py#L72), [build_events.py:61-62](file:///D:/0dte/two_tier/ml/build_events.py#L61-L62), [build_gex.py:16](file:///D:/0dte/two_tier/ml/build_gex.py#L16), [broker_fees.md:180-220](file:///D:/0dte/market_data/hf_gemini/batch3/broker_fees.md#L180-L220), `batch3\spy_dividends.csv`.
* **Evidence:**
  * `build_ta.py:72` uses `(s.ts.astype("int64") // 1_000_000 + 60)` assuming `datetime64[us, UTC]`. Confirmed safe (`us`) in `audit_01`, yet changing pyarrow/pandas resolution to `ns` would silently break 5m/15m/1h aggregation by `1000x`.
  * `build_events.py:61-62` hardcodes `840` (`14:00`) for `ev_min_to_fomc` / `ev_min_to_fmin` rather than reading `tmin` — harmless only because all `47` scheduled FOMC and `48` FOMC-minutes rows `< 2024` in `us_events_2018_2024.csv` are at `14:00` (`audit_02`).
  * `build_ta.py:67`, `build_extra.py:25`, `build_events.py:9`, `build_gex.py:16` load `pre20251103`/`2024` files into memory before slicing `< 2024-01-01` (rather than parquet predicate pushdown), though saved output artifacts (`ml`, `ta`, `vix_feat`, `extra`, `ev`, `gx`) strictly end `<= 2023-12-29`.
  * **Retail IBKR constraints (`broker_fees.md`, `audit_06`):** Active weeks (`4` day trades in `2023-W32`, `2023-W39`) trigger **FINRA `$25,000` PDT NLV minimums** in margin accounts (`$2,000` Reg T otherwise); American-style SPY defined-risk spreads **require a Margin account** (forbidden in `Cash` / `IRA Cash`); `3` of `112` headline trades fall on SPY ex-dividend dates (`2022-06-17`, `2023-03-17`, `2023-09-15`) and `30` on major macro releases (`7` FOMC/minutes), where spreads/ITM positions face **IBKR pre-close 0DTE auto-liquidation** prior to `15:50 ET`.

---

## 2. Direct Answers to Audit Questions 1–12

1. **Bar Timing (`Q1`):** Confirmed from raw data ([audit_01](file:///D:/0dte/two_tier/audit_antigravity/audit_01_bar_timing_and_truncation.py)) that both SPY stock and 0DTE option bars are **START-stamped in UTC**: `2,012/2,012` stock days start at `09:30` (`hm=570`), `2,004` end at `15:59` (`hm=959`), `0` at `569` or `960`; option Put-Call parity matches stock `close` of the **same-minute label** (`MAE = $0.0200` in 2018, `$0.0143` in 2023) vs `+$0.050–$0.080` against `T-1` or `T+1` close. In `build_ml.py`: `spot = cl[T-1]`, `c_in = P(T, K, rt, 1)` = close of bar `T-1` (`519/519` matches on 6 sample days), `x45` uses `P(T+45, K, rt, 2)` (`T+44` or `T+43`: `29,499` at `T+44`, `9` at `T+43`, `1` `NaN` in 2023; `0` after `T+44`). No feature uses `>= T`. Exit fallback in `build_ml.py:103` (`xe` at EOD) searches backward (`<= 939`), never forward, though `stale_e == 1` (`9.46%`) grabs prices up to `164` minutes old.
2. **Truncation Tests (`Q2`):**
   * `build_ta.py`: Replicated ALL **`158 / 158`** columns against `ta_2018_2023.parquet` over `15,202` rows in 2023 (`0` diffs) and tested two arbitrary intraday cutoffs (`2023-11-13 T=914` and `2023-03-15 T=821`): **`0 / 158` leaking columns** ([audit_09](file:///D:/0dte/two_tier/audit_antigravity/audit_09_complete_verification.py)).
   * `build_ml.py`: Hand-verified intraday (`f_ret*`, `f_range_pct`, `f_pos_range`, `f_strad_pct`, `f_rv30`) on truncated `2023-08-17 T <= 750` and stateful features (`f_stockvol_rel`, `f_rvday`, `f_strad_vs_hist`) on `10` random `2023` rows -> `0.0` diffs ([audit_01](file:///D:/0dte/two_tier/audit_antigravity/audit_01_bar_timing_and_truncation.py), [audit_07](file:///D:/0dte/two_tier/audit_antigravity/audit_07_ml_truncation_and_ablation.py), [audit_10](file:///D:/0dte/two_tier/audit_antigravity/audit_10_ml_stateful_and_eod.py)).
   * `build_extra.py` / `build_events.py` / `build_gex.py`: Recomputed `20` random `(night, T)` rows across cross-assets `x_*`, flow `fl_*`, Cboe `vi_*`, SqueezeMetrics `sq_*`, events `ev_*`, and GEX `gx_*` using strictly `< T` / `< D` data -> **`0` mismatches across all checked columns** ([audit_02](file:///D:/0dte/two_tier/audit_antigravity/audit_02_extra_flow_oi_events.py), [audit_09](file:///D:/0dte/two_tier/audit_antigravity/audit_09_complete_verification.py)) (while flagging that `cboe_vix1d`'s `OPEN` value itself leaks EOD `CLOSE` on `2022-05-13..2023-03-31`).
3. **Order Flow Stamps (`Q3`):** Confirmed `options_flow_5m_universe_pre20251103.parquet` is **bar START** stamped (`09:30..16:10`, diff correlation vs `hf_0dte_2023` 5m volume = **`+0.7659`** at `lag=0` vs `-0.2405` at `-5m` and `-0.2467` at `+5m`, [audit_02](file:///D:/0dte/two_tier/audit_antigravity/audit_02_extra_flow_oi_events.py)). *If bars had been END-stamped*, `build_extra.py:72` (`m <= T - 5`) would **not leak** — it would simply lag by 5 minutes (using `[T-10, T-5)`).
4. **Open Interest Timing (`Q4`):** Tested on full `2020` and `2023` in `spy_oi_by_strike_kaggle.parquet` ([audit_02](file:///D:/0dte/two_tier/audit_antigravity/audit_02_extra_flow_oi_events.py)): newly listed contracts with `volume(D) > 0` show `OI(D) == 0` on **`99.83%`** (`2020`, `n=19,132`) and **`98.88%`** (`2023`, `n=28,547`), turning positive at `OI(D+1)` on `98.49%` / `98.02%`; triplet correlations confirm `|OI(D)-OI(D-1)|` aligns with `vol(D-1)` (`r=0.392` in 2020, `0.608` in 2023) vs `vol(D)` (`0.182` / `0.223`). `build_gex.py:37` uses strictly `OI(D)`, `implied_volatility(D-1)`, `open(09:30)`, and `hi_so_far`/`lo_so_far` at `T-1`; zero `D` prices/volume/greeks leak. SqueezeMetrics `sq_*` columns (`build_gex.py:73`) use `shift(1)`, `shift(2)`, `shift(6)` and align cleanly (`0` missing `ml` nights).
5. **Daily Inputs (`Q5`):** `vix_feat_2018_2023` (`v_prev_close`, `v_chg1`, `v_chg5`, `v_vs_ma20`, `v_prev_range`, `v_open_gap`) uses `D-1` close/high/low and `D` open (FINE). Live `VIX9D`/`VIX1D` `OPEN` (from `2023-04-03` onward for `VIX1D`, `2018+` for `VIX9D`) has `0%` `OHLC==CLOSE` anomalies; **HOWEVER, pre-launch `VIX1D` (`2022-05-13..2023-03-31`) sets `OPEN == CLOSE` (CRITICAL EOD LEAK)**. Put/Call CSV (`batch3\cboe_putcall_daily.csv`) was not used. `us_events_2018_2024.csv` `<2024` has `unscheduled == 1` gated by `T >= tmin` (`build_events.py:66`).
6. **Labels & Costs (`Q6`):** `200/200` random rows of `ml_2018_2023` match raw bars identically for `spot, strike, c_in, cost, x45, ror45, in_w2, x45_w2, xe` (`14` `stale_e` cases reflect wing fallbacks `xe_w1..3`, [audit_03](file:///D:/0dte/two_tier/audit_antigravity/audit_03_labels_costs_fills_gaps.py), [audit_05](file:///D:/0dte/two_tier/audit_antigravity/audit_05_edge_cases.py)). Real `$1.00`/leg minimum reduces 1-contract BUY PnL by `-$0.70`/trade (`-$78.40` on 112 trades: `$17.79 -> $17.09`, `t=2.00`) and 2-leg credit spreads by `-$1.40`/trade (or `-$0.78` / `-$1.56` including OCC/CAT/ORF/SEC pass-through fees). Spread debit formulas in `sweep.py:35` & `score_preds.py:22` omit `[0, w]` bounds (HIGH-6).
7. **Fold Logic (`Q7`):** Across all `5` folds (`2021H2..2023H2`) in `server_out\preds\`, training rows are strictly `night < lo` (`<= 2021-06-30`, etc.), so even EOD labels finish on or before the last training trading day (zero overlap into `[lo, hi)` test periods). Calibration `cut` is strictly the 80th percentile of training `nights` (`[2020-10-23, 2021-03-24, 2021-08-18, 2022-02-02, 2022-09-16]` for `exp`) and thresholds never touch test scores ([audit_04](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py), [audit_07](file:///D:/0dte/two_tier/audit_antigravity/audit_07_ml_truncation_and_ablation.py)). `sweep4.py:53-54` averages 5 seeds cleanly for both `cal_s` and `score`, but `sweep4.py` has no saved results in `ml\`, and `sweep3.py` triggers `sweep.py:80`'s `[-100, 150]` clipping bug (HIGH-7).
8. **Scoring & Headline Reproduction (`Q8`):** See Section 3 below for exact `$0.00000000` trade-by-trade reproduction. `score_preds.py:52` selects chronologically earliest `T` (ties broken by highest score, e.g. Call vs Put at same `T`), days without qualifying signals produce no trade, though `score_preds.py:49` applies `& ~np.isnan(pay)` *before* `first()` (HIGH-6).
9. **Statistics (`Q9`):** Week-clustered SE drops `t` from `2.08` to `2.02` (month-clustered `1.98`), top 2/5 outlier removal collapses `t` to `1.56` (`1.46` w/ `$1` fee) and `0.75`; Fold 1 = `78.0%` of profits; Puts = `64.8%` of profits; `1/3,418` variants `>= 2.0` is far below the null expectation (`~77.8` hits `>= 2.0`, `E[max Z] = 3.58` under 3,418 independent tests or `2.25` under 50 effective tests; see CRITICAL-2).
10. **Fill Realism (`Q10`):** Claim supported on Nov–Dec 2025 ATM sample (`A1 - real = -0.771 pts`) ONLY assuming zero execution latency; INVALID for 2018–2021 wide/thin options, INVALID for spread wings, and breaks under 1-bar latency (`B1 sd = 15.24 pts`) (HIGH-4).
11. **Data Gaps (`Q11`):** Missing Put exits skew to losers (`33.5%` favorable `mv45`); missing wing exits drop `sell2` winners (`3,089` rows where `mean ror45 = -23%`); `16` short/halt days in 2018–2023 (including 4 March 2020 LULD halts) dropped; `100%` of `T=600` (`10:00`) dropped (HIGH-6, MEDIUM-8).
12. **Other Real-World Frictions (`Q12`):** PDT `$25k` requirement (`4`-trade weeks), margin required for SPY spreads, IBKR pre-close 0DTE auto-liquidation (`15:50` EOD assumption), ex-dividend assignment (`3` headline trades), FOMC event concentration (`30/112` headline trades on macro event days), and 2018–2022 Mon/Wed/Fri expiry regime change vs 2023 daily 0DTE.

---

## 3. Headline Row Exact Reproduction (`side45 | all | m2 | exp | BUY | q=0.02`)

Reconstructed directly from `D:\0dte\two_tier\ml\server_out\preds\side45__all__m2__exp__{0..4}.{json,parquet}` + `ml_2018_2023.parquet` in [audit_04_folds_scoring_stats.py](file:///D:/0dte/two_tier/audit_antigravity/audit_04_folds_scoring_stats.py) and [audit_11_verify_headline_exact.py](file:///D:/0dte/two_tier/audit_antigravity/audit_11_verify_headline_exact.py):

| Metric | Saved `scored_batch1.csv` | Our Exact Repro (`$0.65`/leg) | Real Broker Min (`$1.00`/leg) | With Cboe Fees (`$2.08` RT) | Top-2 Dropped (`$1.00`/leg) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Trades (`n`)** | `112` | `112` (max diff `$0.00000000`) | `112` | `112` | `110` |
| **Mean PnL / Trade** | `$17.79` | `$17.79` | `$17.09` | `$17.01` | `$11.07` |
| **Total PnL** | `$1,992` | `$1,992.40` | `$1,914.00` | `$1,905.31` | `$1,218.00` |
| **t-statistic (naive / wk-cluster)** | `2.08` | `2.08` / `2.02` | `2.00` / `1.94` | `1.99` / `1.93` | `1.46` |
| **Win Rate / Worst Trade** | `0.54` / `-$158` | `53.6%` / `-$158.30` | `52.7%` / `-$159.00` | `52.7%` / `-$159.08` | `-$159.00` |
| **Max Drawdown** | `$524` | `$524.10` | `$529.00` | `$529.54` | — |
| **Positive Folds / Worst Fold** | `4` / `-$55.74` | `4/5` / `-$55.74` | `4/5` / `-$56.44` | `4/5` / `-$56.52` | — |

**Fold Breakdown (`$0.65`/leg):** Fold 0 (`2021H2`): `14` trades, `$38.06`, `$532.80` (`26.7%`); Fold 1 (`2022H1`): `48` trades, `$32.37`, **`$1,553.60` (`78.0%`)**; Fold 2 (`2022H2`): `9` trades, `$16.26`, `$146.30` (`7.3%`); Fold 3 (`2023H1`): `9` trades, **`-$55.74`**, **`-$501.70` (`-25.2%`)**; Fold 4 (`2023H2`): `32` trades, `$8.17`, `$261.40` (`13.1%`).

---

## 4. Checked and Found FINE

* **1-minute SPY stock & 0DTE option bar timestamps:** Strictly bar **START** in UTC; `ml_2018_2023` uses `T-1` close for both `spot` and `c_in`, and `x45`/`ror45` uses `<= T+44` (`audit_01`).
* **Technical Indicator Panel (`build_ta.py`, `updown_ta`, `updown_t4`, `updown_pat`):** All `158/158` columns match regular-session bars cleanly and passed two independent truncation cutoffs with `0/158` leaking columns (`audit_09`). `vix_feat_2018_2023` daily lag logic matches `vix_daily_pre20251103` (`0.0` diff, `audit_02`).
* **`build_ml.py` features & stateful rolling accumulators:** `today_abs` (`f_strad_vs_hist`), `volhist` (`f_stockvol_rel`), `optvolhist`, `f_rvday`, `f_rv30`, `f_gap`, `f_prev_range`, `f_ret*` are strictly `< T` and `< D` (`0.0` diff on causal checks, `audit_07`, `audit_09`, `audit_10`). `spot_close` matches SPY `15:59` close across all `1,026` nights (`0.0` diff, `audit_08`).
* **Order Flow 5-minute stamps (`build_extra.py`):** Empirically confirmed bar **START** (`r=0.7659` diff correlation at `lag=0`); `m <= T-5` is leak-free (`audit_02`).
* **Kaggle Open Interest & `build_gex.py` causality:** Independently confirmed on `2020` and `2023` that `OI(D)` is pre-open prior-close OI (`99.83%`/`98.88%` zero on listing day `D`), `implied_volatility` is strictly taken from `D-1`, `SqueezeMetrics` `sq_*` uses `shift(1,2,6)`, and `20/20` random `(night, T)` rows matched `0` diffs (`audit_02`, `audit_09`).
* **Fold & Calibration Splits in `sweep2.py` / `sweep4.py`:** Strict chronological train (`< lo`), internal 80/20 calibration (`cal_q`), zero test leakage into `cal_q`, and clean 5-seed averaging code in `sweep4.py:53-54` (`audit_04`, `audit_07`).

---

## 5. What Could Not Be Checked

1. **Historical OPRA bid-ask quotes (`2018–2023`) and `2025` `databento.db` raw calibration samples:** `D:\0dte\databento\*.db` was strictly off-limits, and historical 2018–2023 quote data was not present on disk, preventing direct empirical spread measurement prior to Nov 2025 (assessed via 2018–2023 trade volume & missingness instead).
2. **`2024–2025` OOS generalization:** Locked and untouched per audit rules.
3. **Exact contents/performance of `ev/` and `gx/` feature sets if executed on remote server:** `scored_batch1.csv` (`server_out/preds`) ran on `ml\extra_2018_2023.parquet` only (`sweep.py:28`); `preds34_snapshot.tgz` (`opt0dte_ev/preds`) lacks feature lists inside `.json` metadata (`435` incomplete `sweep3` runs), and `preds4/` (`sweep4.py`) has no saved outputs on disk.
4. **Full multi-year `2018–2023` brute truncation re-run of `build_ml.py` from raw year files end-to-end:** Verified instead via truncated intraday sub-window (`2023-08-17 T <= 750`), line-by-line code trace, and causal hand-reconstruction across `2018–2023` (`audit_01`, `audit_03`, `audit_07`, `audit_10`).
