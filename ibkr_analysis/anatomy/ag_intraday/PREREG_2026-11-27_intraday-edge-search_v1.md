# PREREG: Intraday S&P 500 Edge Search (Unused Information Sources)

- **Logged at (system clock, AEST):** `2026-11-27 11:41:34 +10:00`
- **Author:** Antigravity (executing Claude brief `PROMPT_ANTIGRAVITY_2026-11-27_intraday-edge-search_v1.md`)
- **Status:** Pre-registered BEFORE computing any feature correlations, AUCs, win rates, or option P&Ls.
- **Scope:** Research only. No orders, no live trading, no paid data, no edits to `paper_bots/`, `guardrails/`, or `train2` cron jobs, no use of personal fills or private strategy files.

---

## 1. Mandatory Gates & Controls (Applied to Every Line)

1. **Strict Time Split (Never Shuffled):**
   - Feature orientation (sign), standardization (mean/std), and model weights are fitted **exclusively on the Build period** and applied frozen to Check (and Report where applicable).
   - **Zero Look-Ahead:**
     - `cbbo-1m` option quotes (`ts_recv` UTC): a row stamped `T` is usable ONLY at decisions `>= T`.
     - Moomoo 1-minute bars (`time_key` NY): `time_key` is the **END** of the bar (`09:31` = `09:30–09:31`). At decision time `T` (bar end), only bars with `time_key <= T` are visible; forward target is `close(T + h) / close(T) - 1`.
     - `hf_spy_stock_1m.parquet` (`ts` UTC): `ts` is the **START** of the bar (`14:30 UTC` = `09:30–09:31`, ending at `14:31 UTC`). Converted explicitly to bar-end `ts_end = ts + 1 min` before alignment so `ts_end <= T` strictly.
     - Any daily input uses strictly prior completed trading day (`date < trading_date`).
2. **Direction Gate (Owner's Rule):**
   - Out-of-sample **`AUC >= 0.60`** on the **Check** period (direction sign fixed from Build; never re-flipped on Check).
   - **Day-block bootstrap** (1,000 resamples by trading day): 95% confidence interval lower bound strictly **`> 0.50`**, AND Bonferroni-corrected `(1 - 0.05 / N)` lower bound strictly **`> 0.50`** where `N` is the exact variant count in that line (and also checked against total `N_all` across all lines).
   - **Consistency:** at least **`2/3` of Check calendar months** have `AUC > 0.50` (for sparse events like FOMC ~8/year, require `>= 3/4` Check years `> 0.50` and flag tiny sample size explicitly).
   - **Hard Stop Rule:** Any line failing `Check AUC >= 0.60` stops immediately — **NO money test**.
3. **Money Test (ONLY for signals passing the Direction Gate):**
   - Executed on real 0DTE option quotes (`cbbo-1m`), 1 contract: buy at `ask_px_00` of first quote with `ts_recv >= T` (plus `+1 min` sensitivity check), sell at `bid_px_00` at fixed exit `T + h`.
   - Nearest ATM strike (`|K - S|` minimized at `T`), Calls for bullish signal / Puts for bearish signal. Thresholds fixed on Build (top/bottom 10% and top/bottom 20% of Build scores, or sign of initial news shock for Line 2).
   - **Random Control:** 200 random entries per trade — same trading day, same option type (Call/Put), same ATM moneyness at random entry time `T_rand`, `T_rand` sampled uniformly within `+/-60 min` of `T` inside RTH (`09:35 .. 15:55 - h`), same fixed hold `h`.
   - **Pass Rule:** Mean net P&L `> $0` after bid/ask AND strictly above the **95th percentile** of the 200-run random control distribution on the Check period.
4. **Look-Ahead Red-Flag Audit:**
   - Any intraday win rate `> 75%` or profit factor `> 5` triggers a mandatory code & timestamp audit before reporting.

---

## 2. Line 1 — What 0DTE Option Quotes Say Each Minute

### Data & Splits
- **1A — Owner SPY 0DTE Chain:** `train2:~/mm/in/owner_spy_chain_20251103_20261030/options/<date>.parquet` (249 usable full days `2025-11-03 .. 2026-10-29`; `2026-10-30` ends at `09:26 NY` and is excluded) joined to `train2:~/mm/in/moomoo/1m/SPY/*.parquet` (end-stamped NY = `ts_recv` converted to NY).
  - *Contamination disclosure per README:* SPY minute prices for Nov 2025 – Jul 2026 and option chains were previously opened by other scripts; however, none of the per-minute quote-derived features below have ever been tested.
  - **Build:** `2025-11-03 .. 2026-04-30` (6 months)
  - **Check:** `2026-05-01 .. 2026-10-29` (6 months)
- **1B — SPX 0DTE Near-ATM Quotes:** `train2:~/spxday/quotes/<date>.parquet` joined to `train2:~/mm/in/moomoo/1m/SPY/*.parquet` (underlying benchmark return) and ATM parity forward `F = K + C_mid - P_mid`.
  - **Build:** `2024-01-02 .. 2024-12-31` (12 months)
  - **Check:** `2025-01-02 .. 2025-10-31` (10 months; uses all complete files available when Line 1B runs, exact count logged in report)

### Decision Window & Quote Filter
- Decision minutes: `09:46 .. 15:55 - h` NY (allows 15-minute lookback cleanly inside RTH and exit by `15:55 NY`).
- Valid quote filter: `bid_px_00 > 0`, `ask_px_00 >= bid_px_00`, `(ask - bid) / mid <= 0.50`, `mid = 0.5 * (bid + ask)`.
- Same-day 0DTE contracts only (`expiry == trading_date`), time to close `tau = max(16:00 NY - T, 1 min) / (365 * 1440)`, `r = 0.04`.

### Pre-Registered Inputs
1. `atm_iv`: Average Black-Scholes IV of nearest-ATM 0DTE Call and Put (using parity forward `F = K + C - P` or spot `S`).
2. `d_atm_iv_5m`: `atm_iv(T) - atm_iv(T - 5m)`.
3. `d_atm_iv_15m`: `atm_iv(T) - atm_iv(T - 15m)`.
4. `skew_1pct`: `IV(OTM Put nearest 0.99 * S) - IV(OTM Call nearest 1.01 * S)` (on SPX near-ATM grid, nearest symmetric pair within `0.4%..1.2%` of ATM).
5. `d_skew_5m`: `skew_1pct(T) - skew_1pct(T - 5m)`.
6. `d_skew_15m`: `skew_1pct(T) - skew_1pct(T - 15m)`.
7. `opt_lead_5m`: Fixed-strike 5-minute option-led parity residual using `K = K_atm(T - 5m)`: `[(C_mid(K,T) - P_mid(K,T)) - (C_mid(K,T-5m) - P_mid(K,T-5m))] / F(T-5m) - [SPY(T)/SPY(T-5m) - 1]`.
8. `opt_lead_1m`: Fixed-strike 1-minute option-led parity residual using `K = K_atm(T - 1m)`.
9. `atm_spread_rel`: Average relative spread `0.5 * ((ask_C - bid_C)/mid_C + (ask_P - bid_P)/mid_P)` at ATM.
10. `d_spread_5m`: `atm_spread_rel(T) - atm_spread_rel(T - 5m)`.
11. `d_spread_15m`: `atm_spread_rel(T) - atm_spread_rel(T - 15m)`.
12. `qimb_net` *(SPY 1A only — SPX file has no size columns)*: `[(bid_sz_C - ask_sz_C)/(bid_sz_C + ask_sz_C)] - [(bid_sz_P - ask_sz_P)/(bid_sz_P + ask_sz_P)]` at ATM.
13. `qimb_net_5m` *(SPY 1A only)*: 5-minute mean of `qimb_net` over `[T - 4m .. T]`.

### Targets & Modeling Order
- Horizons: `h in {5, 15, 30, 60}` minutes. Target `y_h = 1[SPY(T + h) > SPY(T)]` (excluding exact ties).
- Step A: Score each input ALONE on Build and Check (with Build-determined sign).
- Step B: Fit ONE 5-input L2-regularized logistic regression (`C = 0.1`, Build-standardized, top 5 single inputs by Build `|AUC - 0.5|`) per horizon.
- Step C (Early Stop): No boosted trees unless at least one single input passes `AUC >= 0.55` in BOTH Build and Check. If no single input reaches `0.56` in Build (and the 5-input logistic fails `0.60` in Check), stop Line 1 and close without money test.
- **Pre-registered Variant Count (Line 1):**
  - `1A (SPY)`: `13 * 4 + 4 = 56` variants.
  - `1B (SPX)`: `11 * 4 + 4 = 48` variants.
  - **Subtotal Line 1:** `104` variants.

---

## 3. Line 2 — Scheduled US Economic News Releases Inside RTH

### Data & Splits
- Price series: `D:\0dte\market_data\hf_spy_stock_1m.parquet` (`2016-01-04 .. 2026-01-14`, UTC start-stamped -> converted to NY bar-end `ts + 1 min`).
- Release dates from free official public sources only:
  - **14:00 NY FOMC Policy Statement & 14:30 NY Press Conference:** Federal Reserve FOMC calendars (`federalreserve.gov`, 2016–2025 scheduled meetings; exclude unscheduled weekend/emergency off-hours cuts outside RTH).
  - **10:00 NY Macro Releases (2016–2025):** official release dates from FRED / ALFRED / BLS / Census / ISM calendars for:
    1. ISM Manufacturing PMI (`10:00 NY`, first business day of month)
    2. ISM Services PMI (`10:00 NY`, third business day of month)
    3. JOLTS Job Openings (`10:00 NY`, BLS release dates)
    4. Conference Board Consumer Confidence (`10:00 NY`, last Tuesday of month)
    5. New Home Sales (`10:00 NY`, Census release dates)
- **Splits:**
  - **Build:** `2016-01-01 .. 2019-12-31`
  - **Check:** `2020-01-01 .. 2023-12-31`
  - **Report (Holdout):** `2024-01-01 .. 2025-12-31`

### Inputs & Targets
- For `10:00 NY` releases (each of the 5 series separately + 1 pooled set = 6 groups):
  - Inputs: `r_init_5m = SPY(10:05) / SPY(10:00) - 1` (decision `10:05`), `r_init_15m = SPY(10:15) / SPY(10:00) - 1` (decision `10:15`).
  - Targets: continuation `y_h = 1[SPY(T + h) > SPY(T)]` for `h in {30, 60, 120}` minutes.
- For `14:00 NY` FOMC statements:
  - Inputs: `r_init_5m = SPY(14:05) / SPY(14:00) - 1` (decision `14:05`), `r_init_15m = SPY(14:15) / SPY(14:00) - 1` (decision `14:15`).
  - Targets: `h in {30m, 60m, to-15:55 NY}`.
- For `14:30 NY` FOMC press conference:
  - Inputs: `r_pre_30m = SPY(14:30) / SPY(14:00) - 1` (decision `14:30`), `r_pc_15m = SPY(14:45) / SPY(14:30) - 1` (decision `14:45`).
  - Targets: `h in {30m, to-15:55 NY}`.
- **Pre-registered Variant Count (Line 2):**
  - `6 groups * 2 init * 3 horizons` (`36`) + FOMC 14:00 `2 * 3` (`6`) + FOMC 14:30 `2 * 2` (`4`) = **`46` variants**.
- **Special Note (FOMC Sample Size):** ~8 FOMC days/year (~32 Build, ~32 Check, ~16 Report). Even if FOMC passes the Direction Gate, it will be reported as a forward paper lead with explicit sample-size caveat, and tested on 2024–2025 SPX 0DTE quotes if it passes Check.

---

## 4. Line 3 — Cross-Asset 1–5 Minute Lead-Lag into SPY

### Data & Splits
- Data: `train2:~/mm/in/moomoo/1m/<TICKER>/*.parquet` (19 non-SPY tickers: `QQQ, IWM, DIA, SMH, XLK, XLF, XLE, TLT, HYG, GLD, UVXY, VXX, AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA`) predicting `SPY`.
- Decision window: `09:36 .. 15:55 - h` NY (`time_key` = bar END; strictly `<= T`).
- **Splits:**
  - **Build:** `2019-01-01 .. 2021-12-31`
  - **Check:** `2022-01-01 .. 2024-12-31`
  - **Report:** `2025-01-01 .. 2026-11-25`

### Inputs & Targets
- Per asset `A` (19 assets): `ret_A_1m`, `ret_A_5m`, `rel_A_5m = ret_A_5m - ret_SPY_5m` (`57` inputs).
- Composites (4 inputs): `MAG7_1m`, `MAG7_5m`, `MAG7_rel_5m` (equal-weight mean of `AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA`), and `RISK_5m` (`z(HYG_5m) + z(SMH_5m) - z(TLT_5m) - z(VXX_5m)`, z-scored on Build).
- Targets: next `h in {5, 15, 30}` minutes SPY direction `y_h = 1[SPY(T + h) > SPY(T)]`.
- **Pre-registered Variant Count (Line 3):** `61 * 3 = 183` variants.

---

## 5. Total Pre-Registered Variant Budget
- Line 1: `104` variants (`56` SPY + `48` SPX)
- Line 2: `46` variants
- Line 3: `183` variants
- **Total across all 3 lines:** `N_total = 333` variants (Bonferroni `alpha / N` checked both per-line and at `N_total = 333`).
