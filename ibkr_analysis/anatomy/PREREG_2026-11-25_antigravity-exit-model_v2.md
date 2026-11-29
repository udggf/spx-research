# Pre-registration (v2): Real-Quote Intraday Exit Model for "Dip-buy calls v2.0"

- **Written:** 2026-11-25 15:18 AEST (clock-read via `Get-Date`, BEFORE fitting any model)
- **Author:** Antigravity (following `PROMPT_ANTIGRAVITY_2026-11-25_dip-buy-exit-model_v2.md`, updated 15:10 AEST; replaces v1)
- **Workspace:** `D:\0dte\ibkr_analysis\anatomy` (research only; new files prefixed `ag_exit_` plus named PREREG/REPORT; zero edits to existing files)
- **Confidentiality boundary:** Never open, read, or use `trading_strategy_v1.txt`, `layer4_identify_owner_v1.py`, `layer58_owner.py`, `reversal_0dte_quotes_v*.py`, or `optB_partAV_reversal_exit_v1.py`.

---

## 1. Step 0 Verification (All Four Checks Completed & Passed)

1. **`optB_partBE_exit_model_v1.py` unchanged:** Reproduced exact test figures (`A+B n=45: +45.8% -> +50.3%, win 67% -> 38%, +11.50 -> +4.69 / +17.75 -> +15.12`; `C n=55: +10.1% -> +25.7%, win 62% -> 49%, -10.65 -> -4.62 / +17.72 -> +22.66`).
2. **OPRA intraday quote file reconciliation (`spy_intraday_calls_v2trades_v1.parquet` vs Kaggle EOD):**
   - `235,459` rows, `599` dates, `85` contracts (`minute 570..958`, `64` null bids, `38` contract-days with `bid==0`).
   - Across `490` holding contract-days (Kaggle bid > 0): signed median `-0.48%`, **median absolute `3.61%`** (`<= 5.0%` PASS), 90th pct `14.49%`, worst `2021-09-27` (`$0.01` vs `$0.07`, `+600%`).
   - Entry 15:59 ask vs `paid_ask_close` (`n=85`): signed median `0.00%`, median absolute `3.70%`, range `-10.18%` to `+15.09%`.
3. **Baseline exits on REAL last intraday bids (`2016–2025`, `n=85`, `0` dropped; `r = (sale_bid - paid - 0.014) / paid`):**
   - **Primary line to beat `A+B` (`n=39`: 11 in `16–19`, 28 in `20–25`):** winners `64.1%`, mean `+48.6%`, days `3.72`, money a year at 10% sizing: **`+16.08%` (`2016–19`, 4 yrs) / `+16.43%` (`2020–25`, 6 yrs) / `+16.29%` (all 10 yrs)**, largest drop `22.3%`.
   - `A` (`n=18`): winners `66.7%`, mean `+44.9%`, days `5.00`, money/yr `+1.58% / +11.13%` (all `+7.31%`).
   - `B` (`n=21`): winners `61.9%`, mean `+51.7%`, days `2.62`, money/yr `+14.50% / +5.29%` (all `+8.97%`).
   - `C` (`n=46`): winners `63.0%`, mean `+15.8%`, days `2.54`, money/yr `-9.81% / +16.79%` (all `+6.15%`).
4. **Best intraday bid strictly before baseline exit (descriptive only):**
   - `A+B` (`n=39`): median peak `+98.5%`, mean `+120.5%` (`92%` > 0, `74%` >= +50%, `49%` >= +100%); median giveback before baseline sale `+66.9 pp` (mean `+71.9 pp`); `6/14` losers were up `>= +25%` intraday.
   - Example `2021-09-30` (Trigger B, paid `$1.70`): peak real bid `$3.32` (`+94.5%`) on `2021-10-01` at minute `915` (`15:16 ET`); baseline sold day 3 at `$1.09` (`-36.7%`), giving back `+131.2 pp`.

---

## 2. Decision Timing, Fill Rules, and Zero Look-Ahead

- **Observation cadence:** Every **5 minutes** across holding days `t = 1 .. L` (decision bar indices `T = 574, 579, 584, ..., <= m_last_quote - 1`, i.e., `09:35, 09:40, ..., 15:55 ET` on regular days; stops cleanly before `m_last_quote` on half-days). No sale on entry day `t = 0`.
- **Exact quote timing (§2):**
  - At decision bar `T`, inputs use ONLY SPY 1-minute bars with `m <= T`, OPRA quotes for that contract with `minute <= T` (end of bar `T`), and daily history prior to day `j = i + t`.
  - A minute with missing or `<= 0` OPRA bid at `T` cannot trigger a sell decision.
  - A SELL decision at bar `T` is filled at the **first real OPRA quote of that contract (same session or next session if needed, never after `L`) with `minute >= T + 1` and `bid > 0`** (one full minute after the decision bar's close). Never filled at `T` or earlier.
  - **1-minute latency sensitivity (§4.7):** Identical decisions filled at the first real OPRA quote with `minute >= T + 2` and `bid > 0`.
  - **Forced exit:** A trade never sold earlier is sold at the last finite bid of its last allowed day `L` (or last prior finite bid if `L`'s close bid is null).
- **Return formula:** `r = (sale_bid - paid_ask_close - 0.014) / paid_ask_close`, using `paid_ask_close` from `spy_intraday_v2trades_plan_v1_trades.csv` and `CO = $0.007`/share each side.

---

## 3. Exact 8 Inputs at Decision Bar `T` on Holding Day `t` (`j = i + t`)

Let `S_T` be SPY close of 1-minute bar `T`, `bid_T` be the contract's OPRA bid at `minute <= T` (latest quote on day `j` with `minute <= T`; must be `> 0`), `best_bid_sofar` be the highest OPRA bid observed across days `1 .. t` up to `minute <= T`, `best_spy_sofar` be the highest SPY 1-minute `high` observed across days `1 .. t` up to `m <= T`, `O_30m` be the open of the bar 30 minutes prior (`max(570, T - 29)`), `VWAP_sofar` be cumulative typical-price VWAP of day `j` from `m = 570` through `T`, and `live_sma5 = (c[j-4] + c[j-3] + c[j-2] + c[j-1] + S_T) / 5.0`.

1. `call_u_now`: `ln(max(1 + 0.10 * ((bid_T - paid - 0.014) / paid), 0.05))` (current real call log-utility at 10% sizing).
2. `call_giveback`: `(best_bid_sofar - bid_T) / max(best_bid_sofar, 1e-6)` (drawdown from highest real call bid seen so far since entry).
3. `spy_vs_entry`: `S_T / c[i] - 1` (SPY gain since entry close).
4. `spy_giveback`: `(best_spy_sofar - S_T) / max(best_spy_sofar, 1e-6)` (SPY pullback from highest SPY price seen so far since entry).
5. `spy_vs_sma5`: `S_T / live_sma5 - 1` (live SPY distance vs 5-day average).
6. `spy_ret_30m`: `S_T / O_30m - 1` (last 30 minutes SPY return).
7. `spy_vs_vwap`: `S_T / VWAP_sofar - 1` (SPY vs today's running VWAP).
8. `time_held_days`: `((t - 1) + (T - 570) / 389.0) / 10.0` (continuous trading days held since entry close, scaled `/ 10`).

---

## 4. Exactly Three Model Families (Pure NumPy; Leave-One-Year-Out 2016–2025)

All settings, standardization (`mu, sd`), weights, and thresholds are fitted STRICTLY inside the 9 training years in each LOYO fold (`2016..2025`). Nothing is added after seeing results.

1. **Family 1 (`F1_optstop`) — Log-Utility Optimal Stopping by Ridge Regression:**
   - Pooled over all `A+B+C` training trades' valid 5-minute checkpoints.
   - Policy iteration (6 rounds, starting from "hold to `L`"): regresses realized continuation log-utility `u(r_next_exit)` on the 8 standardized inputs with strong Ridge penalty `lam = 200.0` (intercept unpenalized).
   - Decision at 5-minute bar `T`: SELL (fill `>= T + 1`) if `u(r_T) >= pred_u_cont`, else HOLD.

2. **Family 2 (`F2_logit`) — Logistic "The Bounce Is Over" Classifier:**
   - Binary training label at each valid 5-minute checkpoint `q`: `y_q = 1` if `u(r_fill_q) >= mean_{s > q, valid} u(r_fill_s)` (selling now beats the mean remaining holding-minute log-utility), else `0`.
   - L2-regularized logistic regression (Newton-IRLS, 20 iterations, `lam = 200.0`, intercept unpenalized) on all `A+B+C` training checkpoints.
   - Threshold `tau` chosen from `{0.50, 0.55, 0.60, 0.65, 0.70, 0.75}` strictly inside the 9 training years to maximize training `A+B` 10%-sizing log-growth subject to training `A+B` win rate `>= base_train_win - 10 pp` (fallback `tau = 0.60`).
   - Decision at 5-minute bar `T`: SELL (fill `>= T + 1`) at first checkpoint with `P(sell | x_T) >= tau`, else forced exit at `L`.

3. **Family 3 (`F3_rules`) — Intraday Profit-Lock on Giveback Rule List (2 conditions):**
   - **Rule 1 (Intraday Profit-Lock on SPY Giveback, strictly before baseline exit):** At any 5-minute bar `T` on days `1 .. kb` before baseline exit, SELL (fill `>= T + 1`) if:
     `(bid_T - paid - 0.014) / paid >= X` AND `spy_giveback >= Y`,
     with `(X, Y)` searched over `{(off)} U ({0.40, 0.60, 0.80, 1.00} x {0.002, 0.004, 0.006, 0.010})` (17 options total).
   - **Rule 2 (Default):** Otherwise sell at the baseline exit (last intraday bid of day `kb`).
   - Pair `(X, Y)` chosen strictly inside the 9 training years to maximize training `A+B` 10%-sizing log-growth (tie-break toward baseline `off`).

---

## 5. Fixed Judging Rules & 300-Run Shuffled-Holding-Time Placebo

- **Score:** Money a year at 10% sizing = `sum(ln(max(1 + 0.10 * r, 1e-9))) / years * 100` (`4.0` yrs for `2016–19`, `6.0` yrs for `2020–25`, `10.0` yrs for `2016–25`).
- **Primary line: `A + B` together (`n = 39`).** A family is **CONFIRMED** (forward paper candidate only) iff ALL THREE hold:
  1. Stitched `A+B` money a year strictly beats baseline in BOTH `2016–2019` (`> +16.08%`) AND `2020–2025` (`> +16.43%`);
  2. Stitched `A+B` win rate is within 10 percentage points of baseline (`>= 54.1%`);
  3. Stitched `A+B` 2016–2025 money a year beats **at least 98.3%** (`>= 295 / 300`) of 300 placebo runs.
- **Placebo (300 runs, `seed = 20261125` + family offset):**
  - Measure each `A+B` trade `k`'s realized holding time under the model in elapsed trading minutes from Day 1 09:30: `h_k = (exit_day - 1) * 389 + (exit_minute - 570)`.
  - In each of 300 runs, randomly permute `[h_1, ..., h_39]` across the 39 `A+B` trades; sell trade `k` at the first valid real OPRA quote (`bid > 0`) on trade `k` with elapsed trading minute `>= h_{\pi(k)}` (clamped to trade `k`'s last finite bid on day `L` if past the end).
  - Score stitched `A+B` 2016–2025 money a year and record the fraction of 300 runs beaten.
- **Additional diagnostics (no verdict):** Each trigger alone (`A`, `B`, `C`), `A+B` without the 2 best trades, largest drop at 10% sizing, exact 1-minute-later fill sensitivity (`minute >= T + 2`), what each model learned (time of day, day of trade, minutes held vs baseline, top 3 influential inputs), and the exact `2021-09-30` (1 Oct 2021) trade outcome.
- **Hand-audit rule:** If any family passes or looks unusually strong, check 5 individual trades by hand directly against the raw OPRA parquet file.
