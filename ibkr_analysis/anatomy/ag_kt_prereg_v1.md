# PREREG: Peer Review Audits & Knowledge-Transfer Learning Curve (`ag_kt_`)

- **Logged at (system clock, AEST):** `2026-11-27 23:51:31 +10:00`
- **Author:** Antigravity (executing Claude brief of `2026-11-27 23:44 AEST`)
- **Status:** Pre-registered BEFORE running any new computation. All work strictly local on this laptop; zero edits to existing files; owner trade records never leave this laptop.
- **Data Rule:** Clean SPY files only (`D:\0dte\market_data\hf_spy_stock_1m_clean.parquet`, moomoo 1m via `spy_clean_wicks_v1.clean`).

---

## Part A: Peer Review Recomputations & Diagnostic Audits (`ag_kt_audit_v1.py`)

1. **Full Reproducibility Check (Steps 1–9):** Independently recompute key numbers for Steps 1, 2, 3, 4, 5, 6, 7, 8, and 9 (re-scoring `agent_blind_trade\agent_calls.json`, which already exists as of `23:44:50`, against `agent_blind_trade_MAPPING_do_not_share.json` without writing anything inside `agent_blind_trade\`).
2. **Step 7 Specific Audit (Exit Skill & Trade Grouping & Sub-Minute Leakage):**
   - Check how many moomoo `code` groups in `moomoo_deals_v2.csv` contain `> 1` flat-to-flat round-trip merged by `groupby("code")`, and recompute moomoo exit vs shuffle splitting flat-to-flat positions cleanly.
   - Check sub-minute pre-entry leakage: compare `m - 1` (`m:00`, before entry second) vs `m` (`m+1:00`, strictly after entry minute) on moomoo and IBKR.
   - Check multiple-testing impact across all `5` slices × `6` statistics (`30` tests, `15` directional/exit p-values) and de-drifted optional-stopping check (subtracting each trade's same-day drift).
3. **Step 8 Specific Audit (Exit-Bot Calibration — DIAGNOSTIC ONLY, does not overturn PREREG):**
   - Inspect why `exit_bot_v1.py` binary search produced `med = 3 min` on train / `1 min` on test (decreasing hazard `w["logheld"] < 0`).
   - Run two clean diagnostics on moomoo → IBKR (`n = 86`) and random entries (`n = 2,000`):
     - **D1:** Drop `logheld` from the logistic model (`L2 = 0.01`, chart/P&L features only) and calibrate `tau` via exact grid search so train median hold `≈ 12 min`.
     - **D2:** Cumulative-hazard stopping rule (`1 - prod_{j<=k}(1 - p_j) >= c`) calibrated on train so train median hold `≈ 12 min`.
4. **Step 2 Specific Audit (1-Minute Entry Delay & SPY-Before-2024 Bias):**
   - Measure `t` vs `t + 1` quote change on `extract_quotes_v1.parquet` (how much 1-min delay costs on 5m vs 60m holds).
   - Compare SPY (`2018–2023`, `n = 49`) vs SPX (`2024–2025`, `n = 25`) entry spreads and 5m/60m returns, and estimate realistic commission drag (`$1.30` RT on SPY / `$2.50` RT on SPX).
5. **Step 6 Specific Audit (Core Temporal Overlap):**
   - Report exact date distribution of the 120 Replay Desk calls across `2016–19`, `2020–23`, and `2024–25`.
   - Re-fit `CORE` strictly excluding `2020–23` calls (and also strictly `<= 2019` calls) and re-score Confirm `2020–23` to quantify temporal overlap bias.

---

## Part B: Knowledge-Transfer Efficiency Computations (`ag_kt_learn_curve_v1.py`)

1. **Learning Curve on Existing 120 Calls (`owner_copy_model_v1_features.csv`):**
   - Exact `L2 ∈ {0.2, 1.0}` multinomial logistic regression refitted at sample sizes `n ∈ {30, 60, 90, 120}` (50 stratified random subsamples per `n < 120`, exact LOO at `n = 120`) for 3-class (`Buy / Hold / Sell`) AND at `n ∈ {30, 50, 75, 98}` for 2-class (`Buy vs Sell`).
   - Fit power-law / log-saturation projection to estimate labels required for `75%` LOO agreement (and diagnose whether labels or the 64 summary features are the bottleneck).
2. **Input-Representation Ablation (Cheap Test on Existing 120 Calls):**
   - Compare LOO agreement of: (a) baseline `64` summary features, (b) `64` features + multi-candle sequence shape features (last 5–10 candle bodies/wicks/higher-highs/lower-lows across `1m / 5m / 15m / 1h` from `hf_spy_stock_1m_clean.parquet`), and (c) top-12 feature subset (reduced variance for small `n = 120`).
3. **Option-P&L Sample Size Power Math:**
   - Measure exact return `sd` on `owner_calls_priced_v1.csv` (all 74 and `m069–m119` later calls) and compute exact `N` needed for `80%` power (one-sided and two-sided `alpha = 0.05`) to distinguish true mean `+5%, +10%, +12%, +15%, +20%` per trade from `0%` and from random-spread baseline (`-3%`).
