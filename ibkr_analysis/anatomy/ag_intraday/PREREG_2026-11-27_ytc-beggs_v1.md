# PREREG: Lance Beggs YTC Price Action Trader — Intraday (`30m/3m/1m`) & Swing (`Weekly/Daily`) on SPY

- **Logged at (system clock, AEST):** `2026-11-27 17:44:34 +10:00`
- **Source Extract:** [YTC_BEGGS_EXTRACT_2026-11-27.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/YTC_BEGGS_EXTRACT_2026-11-27.md) (Lance Beggs, *YTC Price Action Trader*, Volumes 1–6).
- **Status:** Pre-registered BEFORE running any backtest, win rate, or R-multiple calculation.
- **Scope:** Research only. No orders, no live trading, no edits to `paper_bots/`, `guardrails/`, or `train2` cron jobs.

---

## 1. Two Pre-Registered Cases (Beggs' Exact E-mini & SPY ETF Plans)

### Case A — Intraday YTC (`HTF = 30m`, `TTF = 3m`, `LTF = 1m`, Ch. 6.3 p. 464)
- **Data:** `D:\0dte\market_data\hf_spy_stock_1m.parquet` (`2016-01-04 .. 2025-12-31`, SHA-256 `47fc08162f6597e77dec0312d8d1ef1d2ee769a22a5ef62c61ab817f2d0efc5f`).
- **Splits:** Build `2016–2021` (6 yrs) | Check `2022–2024` (3 yrs) | Holdout `2025` (1 yr).
- **Timeframes:**
  - `HTF`: completed 30-minute RTH bars (`09:30–10:00`, ..., `15:30–16:00 NY`) + prior completed trading day's High & Low.
  - `TTF`: completed 3-minute RTH bars (`09:30–09:33`, ..., `15:57–16:00 NY`). Active signal window: `09:45 .. 15:24 NY`.
  - `LTF`: 1-minute RTH bars for exact wholesale entry (`open_1m` immediately after `TTF` turnaround bar closes) and minute-by-minute stop / `T1` / `T2` / `15:55 NY` execution.
- **Cost:** `$0.02/share` round-trip (`$0.01/share` per side).

### Case B — Swing YTC (`HTF = Weekly`, `TTF = Daily`, Ch. 6.4 p. 471)
- **Data:** `D:\0dte\market_data\moomoo\daily\SPY_qfq.parquet` (`2010-01-04 .. 2026-11-25`, 4,230 daily bars, SHA-256 `818fa5ab6147ca3ed8c203a8c7e7ffb7830bbc18d5b129c1401ebb9dac475eda`).
- **Splits:** Build `2010–2019` (10 yrs) | Check `2020–2023` (4 yrs) | Holdout `2024–2026` (~2.9 yrs).
- **Timeframes:**
  - `HTF`: completed Weekly bars (Fri-close aggregated; strictly prior completed weeks only — NEVER current partial week!).
  - `TTF`: completed Daily bars. Entry at next trading day's `open`, holding up to `max 20 trading days` (conservative stop-first tie-break if both stop and target hit on the same day).
- **Cost:** `$0.02/share` round-trip (`$0.01/share` per side).

---

## 2. Strictly Causal HTF S&R & Market Structure Definitions (Zero Look-Ahead)

- **Fractal Swing Pivots (`k = 2` confirmation lag):**
  - A swing high at bar `p` (`high[p] > high[p-2..p-1]` and `high[p] >= high[p+1..p+2]`) is **added to the active S&R bank ONLY after bar `p + 2` completes** (never before!). Identical mirror for swing lows.
  - Active `HTF` S&R bank at decision time `T`: rolling last 12 confirmed `HTF` swing highs and 12 confirmed `HTF` swing lows (plus prior day High/Low for Case A).
  - Active `TTF` swing bank: rolling last 8 confirmed `TTF` swing highs and 8 confirmed `TTF` swing lows.
- **S&R Zone Tolerance:** `zone = 0.35 * atr14_ttf` (where `atr14_ttf` is causal 14-bar ATR on `TTF`).
- **Trend Bias (`ema20` on `TTF`):**
  - Uptrend (`+1`): `ema20[i] > ema20[i-6]` and at least 4 of last 6 closes `> ema20`.
  - Downtrend (`-1`): `ema20[i] < ema20[i-6]` and at least 4 of last 6 closes `< ema20`.

---

## 3. Five Pre-Registered YTC Setups (Mirrored Long & Short)

1. **`TST` (Test of HTF S&R Expected to Hold):**
   - For Long: an active `HTF` support level `S` lies in `[low[i] - 0.5*zone, low[i] + zone]` (price touches support zone without decisively breaking below `S - 0.5*zone`).
   - Rejection / weakness into S&R: bar `i` closes back above `S` (`close[i] > S`) with rejection tail/turnaround `(close[i] - low[i]) >= 0.45 * range[i]` and `close[i] >= open[i]`.
   - Structural Stop: `min(low[i-1:i+1]) - 0.15 * atr14`. (Mirror for Short at HTF resistance `R`.)
2. **`BOF` (Breakout Failure at HTF S&R):**
   - For Long: within `i-4 .. i-1`, price broke below an active `HTF` support `S` (`min_low < S - 0.35 * atr14`), trapping breakout shorts.
   - Within `1..4` bars, bar `i` snaps back and closes **above `S`** (`close[i] > S`) with bullish close (`close[i] > open[i]`).
   - Structural Stop: `min(low[i-4:i+1]) - 0.15 * atr14`. (Mirror for Short.)
3. **`BPB` (Breakout Pullback — "Failed BOF"):**
   - For Long: within `i-8 .. i-2`, price broke cleanly above an active `HTF` resistance `R` (`max_close > R + 0.50 * atr14`), then pulled back weakly to retest `R` (`min(low[i-1:i+1])` within `[R - 0.35*atr14, R + 0.35*atr14]`), holding `close[i] > R` with bullish turnaround bar `close[i] >= open[i]`.
   - Structural Stop: `min(low[i-2:i+1]) - 0.15 * atr14`. (Mirror for Short.)
4. **`PB` (Simple Single-Leg Pullback in Trend):**
   - Active `TTF` uptrend (`trend == +1`). Single-leg pullback (`2..6` bars since local high) testing prior `TTF` swing level or `ema20` (`min(low[i-1:i+1]) <= ema20[i] + 0.35 * atr14` and `close[i] >= ema20[i] - 0.35 * atr14`) with bullish turnaround bar (`close[i] > open[i]` and `(close[i] - low[i]) >= 0.55 * range[i]`).
   - Structural Stop: `min(low[i-2:i+1]) - 0.15 * atr14`. (Mirror for Short.)
5. **`CPB` (Complex 3-Swing Pullback — Trapped Reversal Traders):**
   - Active `TTF` uptrend (`trend == +1`). Within `i-14 .. i-1`, pullback forms swing-1 low `L_A`, bounce high `H_B` (at least 2 bars after `L_A`), then swing-3 breaks below `L_A` (`L_C < L_A - 0.05 * atr14`, trapping reversal shorts).
   - Bar `i` reverses and closes **back above `L_A`** (`close[i] > L_A` and `close[i] > open[i]`).
   - Structural Stop: `L_C - 0.15 * atr14`. (Mirror for Short.)

---

## 4. Two-Part Structural Targets (`T1` / `T2`) & Minimum R:R Filter

- **Wholesale Entry:** Immediate `open` of bar `i+1` (first 1-minute bar of `i+1` for Case A; next trading day open for Case B).
- **Stop Distance Floor/Cap:** Require `0.40 * atr14 <= stop_dist <= 2.50 * atr14` (skips micro-noise stops and giant climactic stops).
- **Part 1 Target (`T1`, 50% size):** Nearest opposing active `TTF` swing extreme (or `HTF` S&R if closer) above entry (Long) / below entry (Short), minus `0.15 * atr14` front-run buffer. **Mandatory R:R Gate (Beggs p. 225):** Skip trade if `T1_dist < 1.0 * stop_dist` (no room before opposing orderflow).
- **Part 2 Target (`T2`, 50% size):** Next active `HTF` S&R level beyond `T1` (if none exists within `4.0 * stop_dist`, default `T2 = entry + 2.5 * stop_dist`).
- **Breakeven Rule (Beggs p. 321):** Once `T1` is filled (banking 50%), move Part 2's stop to **breakeven (`entry_px`)**!
- **Combined Net `R`:** `0.5 * R_part1 + 0.5 * R_part2` (each leg net of `$0.02/share` round-trip cost).

---

## 5. Variant Count (`N = 12`) & Mandatory Pass Gates

- **Variants (`N = 12`):** `TST, BOF, BPB, PB, CPB, ALL_YTC` × 2 Cases (`Case A Intraday 30m/3m/1m` + `Case B Swing Weekly/Daily`) = **`12` variants**.
- **Gate 1 (Check Period: `2022–2024` Intraday; `2020–2023` Swing):**
  1. Mean net `R` per trade **`> 0`** after spread.
  2. Strictly above the **95th percentile** of **200 matched forward-safe random trials** (exact same direction, same `stop_dist / T1_dist / T2_dist`, random entry strictly in **`[entry_t .. entry_t + 60m]`** on the same day for Case A or **`[day .. day + 10d]`** for Case B — forward-only window avoids backward trend-selection bias!).
  3. Day/trade-block bootstrap (1,000 resamples) lower bound **`> 0`** at both 95% and Bonferroni `5% / 12`.
  4. Positive net `R` in `>= 2/3` Check years (`2/3` Intraday; `3/4` Swing).
- **Gate 2 (Real Option Quotes):** Only run on setups passing Gate 1 on Check!
- **Look-Ahead Audit:** Any win rate `> 75%` or profit factor `> 5` triggers immediate audit.
