# Pre-registration: Intraday Exit Model for "Dip-buy calls v2.0" (SPY Options)

- **Written:** 2026-11-25 13:31 AEST (clock-read via `Get-Date`, BEFORE fitting any model)
- **Author:** Antigravity (following `PROMPT_ANTIGRAVITY_2026-11-25_dip-buy-exit-model_v1.md` and owner's 13:29 AEST addendum to also check every 15 minutes intraday)
- **Workspace:** `D:\0dte\ibkr_analysis\anatomy` (research only; new files prefixed `ag_exit_` plus named PREREG/REPORT; zero edits to existing files)
- **Confidentiality boundary:** Never open, read, or use `trading_strategy_v1.txt`, `layer4_identify_owner_v1.py`, `layer58_owner.py`, `reversal_0dte_quotes_v*.py`, or `optB_partAV_reversal_exit_v1.py`.

---

## 1. Step 0 Verification (Already Reproduced Unchanged)

Running `optB_partBE_exit_model_v1.py` unchanged reproduced every Step 0 figure to the exact digit:
- `A+B (2014–2025, n=45)`: mean `+45.8% -> +50.3%`, winners `67% -> 38%`, money a year `+11.50 -> +4.69` (`2014–19`) ; `+17.75 -> +15.12` (`2020–25`).
- `C (2014–2025, n=55)`: mean `+10.1% -> +25.7%`, winners `62% -> 49%`, money a year `-10.65 -> -4.62` (`2014–19`) ; `+17.72 -> +22.66` (`2020–25`).

Reusing `entries`, `build_real`, `sell_value`, and `base_k` directly from `optB_partBE_exit_model_v1.py` over the minute-data window `2016-01-04 .. 2025-12-23` gives **85 trades (`0` dropped)**, with 100% minute-bar coverage across all 522 holding days (`0` missing dates, `0` zero-volume days; 8 half-days handled cleanly):
- **Primary Baseline `A+B` (`n=39`: 11 in `2016–19`, 28 in `2020–25`):** winners `69.2%`, mean `+51.4%`, days `3.72`, money a year at 10% sizing: **`+16.49%` (`2016–19`, 4 yrs) / `+17.75%` (`2020–25`, 6 yrs) / `+17.25%` (`2016–25`, 10 yrs)**, largest drop at 10%: `21.1%`.
- **Baseline `A` (`n=18`):** winners `72.2%`, mean `+45.9%`, days `5.00`, money/yr `+2.06% / +11.11%` (all `+7.49%`).
- **Baseline `B` (`n=21`):** winners `66.7%`, mean `+56.1%`, days `2.62`, money/yr `+14.43% / +6.64%` (all `+9.76%`).
- **Baseline `C` (`n=46`):** winners `65.2%`, mean `+17.7%`, days `2.54`, money/yr `-9.14% / +17.72%` (all `+6.98%`).

---

## 2. Two-Track Structure (Keeping the Verdict Honest)

Because local real option quotes are **end-of-day only** (no real intraday option bids exist):
- **Track 1 — Daily Close Decision Using Intraday Behaviour (OFFICIAL VERDICT — 100% REAL QUOTES):** Decides HOLD or SELL at each holding close `t` (`1 <= t < L`) using that day's 1-minute SPY bars (`m <= 959`) plus EOD state. Every SELL is filled at that close's real parquet BID (`sell_value`). **Only Track 1 counts toward the CONFIRMED / NOT CONFIRMED verdict.**
- **Track 2 — Every-15-Minute Intraday Check (OWNER ADDENDUM — `ESTIMATE ONLY`, NEVER COUNTS TOWARD VERDICT):** Decides HOLD or SELL at every 15-minute bar close (`09:45, 10:00, ..., 16:00 ET`) across holding days `t = 1 .. L`. Intraday sales (`m < m_last`) are priced by Black-Scholes using implied volatility inverted strictly from the **prior close's real option bid** (zero look-ahead; exact real close bid is used whenever exiting at `m_last`). Calibration error of that formula on real closes is reported explicitly.

---

## 3. Track 1 Specification (Official Verdict — Real Close Bids Only)

### 3.1 Exact 8 Inputs at Close of Holding Day `t` (`j = i + t`, zero look-ahead)
Let `bars` be day `d[j]`'s 1-minute SPY bars with `570 <= m <= 959`, last bar minute `m_last` (handles half-days automatically). Let `O_day = bars.open[0]`, `C_day = bars.close[-1]`, `H_day = bars.high.max()`, `L_day = bars.low.min()`, `C_first1h` = close of last bar with `m <= 629` (fallback `C_day`), `O_last1h` = open of first bar with `m >= max(m_last - 59, 570)`, `VWAP_day = sum(((H+L+C)/3)*vol) / sum(vol)`. Let `ATR20_pct(j)` = trailing 20-day mean of `(high - low)/close` over `[j-20 .. j-1]` (strictly prior days).

**EOD Trade State (3 inputs — NOT shuffled in placebo):**
1. `eod_u_now`: current 10%-sizing log-utility `ln(max(1 + 0.10 * (val_t - 1), 0.05))`, where `val_t = (bid_t - 2 * 0.007) / paid`.
2. `eod_vs_sma5`: `ac[j] / sma5[j] - 1` (adjusted close vs 5-day average).
3. `eod_days_held`: `t / 10.0` (trading days held so far; strictly known at `t`, zero dependence on future entry date `nxt`).

**Intraday Day-`t` Behaviour (5 inputs — ALL shuffled together as a row-vector across trade-days in the 300 placebo runs):**
4. `intra_close_pos`: `(C_day - L_day) / max(H_day - L_day, 1e-6)` (where the close sits in today's range, `[0, 1]`).
5. `intra_last_hour`: `C_day / O_last1h - 1` (last 60 minutes return into the close).
6. `intra_first_hour`: `C_first1h / O_day - 1` (first 60 minutes return from open).
7. `intra_vs_vwap`: `C_day / VWAP_day - 1` (close vs day's VWAP).
8. `intra_range_rel`: `((H_day - L_day) / C_day) / max(ATR20_pct(j), 1e-4)` (intraday range vs prior 20-day average range).

### 3.2 Exactly Three Model Families (All Pure NumPy; Fit Strictly Inside 9 Training Years)
All models are evaluated via **leave-one-year-out (LOYO)** over the 10 calendar years `2016..2025`: for each held-out year `Y`, fit ONLY on trades with entry year `!= Y` (standardization `mu, sd` computed on the 9 training years only), predict exits on held-out year `Y`, stitch all 10 years, and score. A day with `NaN` bid cannot be sold on; forced exit at `L` uses `sell_value(p, L)`.

1. **Family 1 (`EOD-F1_optstop`) — Log-Utility Optimal Stopping by Ridge Regression:**
   - Fits on all training trades (`A+B+C`) decision days `1 <= t < L` with finite `val_t`.
   - Policy iteration (6 rounds, initialized at "hold to `L`"): regresses realized continuation log-utility `u(sell_value(p, e_next))` on the 8 standardized inputs with Ridge penalty `lam = 20.0` (intercept unpenalized).
   - Decision at close `t`: SELL if `eod_u_now >= pred_u_cont`, else HOLD (exit at `L`).

2. **Family 2 (`EOD-F2_logit`) — Logistic "Bounce Is Over" Classifier:**
   - Binary training label on each training decision day `1 <= t < L`: `y_t = 1` if `u(val_t) >= mean_{s in t+1..L, valid} u(val_s)`, else `0` (selling today beats the average remaining holding-day log-utility).
   - L2-regularized logistic regression (Newton-IRLS, 25 iterations, `lam = 20.0`, intercept unpenalized) on all training `A+B+C` decision days.
   - Decision threshold `tau` selected from `{0.45, 0.50, 0.55, 0.60, 0.65}` strictly inside the 9 training years by maximizing training `A+B` 10%-sizing log-growth subject to training `A+B` win rate `>= base_train_win - 10 pp` (fallback `tau = 0.55` if none meet the win floor).
   - Decision at close `t`: SELL at first `t` with `P(sell | x_t) >= tau`, else at `L`.

3. **Family 3 (`EOD-F3_rules`) — Baseline-Anchored Intraday Override Rule List (2 override conditions + baseline default):**
   - **Rule 1 (Early Profit-Lock on Intraday Fade, `t < kb`):** SELL early if `eod_u_now > 0` AND `intra_close_pos <= q_fade` AND `intra_last_hour <= 0`, with `q_fade` in `{-0.01 (off), 0.25, 0.35, 0.45}`.
   - **Rule 2 (Strong-Close Hold Extension, `t >= kb` and `t < L`):** HOLD past baseline exit `kb` if `intra_close_pos >= q_strong` AND `intra_vs_vwap >= 0`, with `q_strong` in `{0.70, 0.80, 0.90, 1.01 (off)}`.
   - **Rule 3 (Default):** Follow baseline exit `kb` (SELL at `t >= kb`, HOLD when `t < kb`).
   - Pair `(q_fade, q_strong)` (16 options) chosen strictly inside the 9 training years to maximize training `A+B` 10%-sizing log-growth (tie-break toward fewer overrides / baseline `(-0.01, 1.01)`).

### 3.3 Fixed Judging Rules & 300-Run Placebo Test (Track 1)
- **Score:** Money a year at 10% sizing = `sum(ln(max(1 + 0.10 * r, 1e-9))) / years * 100` (`years = 4.0` for `2016–2019`, `6.0` for `2020–2025`, `10.0` for `2016–2025`).
- **Primary line: `A + B` together (`n = 39`).** A model family is **CONFIRMED** (forward paper candidate only) iff ALL THREE hold:
  1. Stitched `A+B` money a year at 10% sizing strictly beats baseline in BOTH `2016–2019` (`> +16.49%`) AND `2020–2025` (`> +17.75%`);
  2. Stitched `A+B` win rate is within 10 percentage points of baseline (`>= 59.2%`);
  3. Stitched `A+B` 2016–2025 money a year beats **at least 98.3%** (`>= 295 / 300`) of **300 placebo runs**.
- **Placebo (`seed = 20261125`):** In each of 300 runs, randomly permute the 5-element intraday vector `[intra_close_pos, intra_last_hour, intra_first_hour, intra_vs_vwap, intra_range_rel]` across all valid decision trade-days (leaving EOD inputs, returns, `kb`, `L`, and labels untouched) and rerun the exact identical 10-fold LOYO fit + stitch.
- **Additional diagnostics (no verdict):** Trigger A alone, B alone, C alone, A+B without the 2 best trades, largest drop at 10% sizing, days held vs baseline, % sold earlier / later, and the 3 most influential inputs (by average absolute standardized weight across the 10 LOYO folds, or trigger frequency for F3).

---

## 4. Track 2 Specification — Every-15-Minute Intraday Exit Check (`ESTIMATE ONLY`, Never Counts Toward Verdict)

Per the owner's 13:29 AEST addendum ("check every 15m as opportunity, don't wait until end of day"), we also test every-15-minute exit checks (`m = 584, 599, 614, ..., m_last`, up to 26 checkpoints/day across holding days `t = 1 .. L`).

### 4.1 Zero-Look-Ahead Intraday Option Pricing (`ESTIMATE ONLY`)
- At each prior close `j - 1` (entry close `i` for `t = 1`, or close `i + t - 1` for `t >= 2`), invert the contract's implied volatility `iv_prev` from the **real parquet close bid** at `(d[j-1], expiry, K)` via 40-step bisection on Black-Scholes (`r = 0.02`, `iv in [0.03, 3.00]`; if real bid is missing or `<= intrinsic + 0.01`, fall back to `vix[j-1]/100 * skew(c[j-1], K, vix[j-1])`).
- At 15-minute checkpoint `b` (minute `m < m_last`) on holding day `t` (`j = i + t`), compute remaining time `T_rem = max((cal_left_at_close + (m_last - m) / max(m_last - 570, 1)) / 365.0, 1e-6)` and estimate the sellable bid as `bid_est(b) = bs_call(S_b, K, T_rem, iv_prev)`, net value `val_b = (bid_est(b) - 2 * 0.007) / paid`.
- At the close checkpoint (`m == m_last`), use the **exact real parquet close bid** whenever available (`sell_value`).
- **Calibration audit:** Report median & mean absolute pricing error of `bs_call(S_close, K, T_close, iv_prev)` against actual real close bids across all holding days.

### 4.2 Exact 8 Inputs at 15-Minute Checkpoint `(t, b)` (Zero Look-Ahead)
**State / EOD-Anchored (3 inputs — NOT shuffled in placebo):**
1. `u_now_15m`: `ln(max(1 + 0.10 * (val_b - 1), 0.05))`.
2. `vs_sma5_15m`: `S_b / live_sma5(j, S_b) - 1` (using 4 prior daily closes + current `S_b`).
3. `time_held_15m`: `(t - 1 + (m - 570) / max(m_last - 570, 1)) / 10.0`.

**Pure Intraday 15-Minute Dynamics (5 inputs — shuffled across checkpoints in 300 placebo runs):**
4. `bar_pos_in_day`: `(S_b - L_sofar) / max(H_sofar - L_sofar, 1e-6)` (position in today's running range up to minute `m`).
5. `ret_last_15m`: return over the last 15-minute bar (`S_b / O_bar15 - 1`).
6. `ret_last_60m`: return over the last 60 minutes up to `m` (`S_b / O_60m_ago - 1`).
7. `fade_from_high`: `(H_sofar - S_b) / max(S_b, 1e-6)` (pullback from today's running high up to `m`).
8. `vs_vwap_sofar`: `S_b / VWAP_sofar - 1` (running VWAP from 09:30 up to `m`).

### 4.3 Three Matching 15-Minute Families (LOYO 2016–2025 + 300 Placebos, `ESTIMATE ONLY`)
1. **`15m-F1_optstop`:** Log-utility Ridge optimal stopping (6 policy-iteration rounds, `lam = 50.0` scaled for ~10x more checkpoints) over all 15-minute checkpoints.
2. **`15m-F2_logit`:** Logistic "bounce is over" classifier (`y = 1[u_now_15m >= mean future remaining checkpoints]`, `lam = 50.0`, `tau in {0.55, 0.60, 0.65, 0.70, 0.75}` chosen inside 9 training years).
3. **`15m-F3_rules`:** Baseline-anchored 15-minute intraday fade profit-lock (2 conditions + baseline default):
   - **Rule 1:** On any 15m checkpoint while `t <= kb`, SELL immediately if `val_b >= tp_mult` (`tp_mult` in `{1.25, 1.50, 1.75, 2.00, 99.0 (off)}`) AND intraday bounce stalled (`ret_last_15m <= 0` AND `fade_from_high >= q_fade`, `q_fade` in `{0.001, 0.002, 0.004}`).
   - **Rule 2 (Default):** Otherwise exit at baseline `kb` close (real close bid).
   - Pair `(tp_mult, q_fade)` chosen strictly inside the 9 training years to maximize training `A+B` 10%-sizing log-growth.

Track 2 is reported clearly separated as **`ESTIMATE ONLY`** and **never counts toward the official real-quote verdict**.
