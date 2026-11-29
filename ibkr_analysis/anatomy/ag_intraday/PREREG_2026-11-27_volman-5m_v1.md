# PREREG: Bob Volman 5-Minute Price Action Setups on SPY (`2016–2025`)

- **Logged at (system clock, AEST):** `2026-11-27 17:02:30 +10:00`
- **Source Extract:** [VOLMAN_5M_EXTRACT_2026-11-27.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/VOLMAN_5M_EXTRACT_2026-11-27.md) (extracted directly from Bob Volman, *Understanding Price Action: Practical Analysis of the 5-Minute Time Frame*, 2014).
- **Status:** Pre-registered BEFORE running any backtest, win rate, or R-multiple calculation.
- **Scope:** Research only. No orders, no live trading, no edits to `paper_bots/`, `guardrails/`, or `train2` cron jobs.

---

## 1. Data, Splits & Exact 1-Minute Execution (Zero Look-Ahead)

- **Data:** `D:\0dte\market_data\hf_spy_stock_1m.parquet` (SHA-256 `47fc08162f6597e77dec0312d8d1ef1d2ee769a22a5ef62c61ab817f2d0efc5f`), RTH 1-minute bars (`09:30–16:00 NY`; `ts` is UTC bar-START, so bar-END is `ts + 1 min`).
- **Splits (strictly chronological, never shuffled):**
  - **Build:** `2016-01-04 .. 2021-12-31` (6 years)
  - **Check:** `2022-01-03 .. 2024-12-31` (3 years)
  - **Holdout (Report):** `2025-01-02 .. 2025-12-31` (1 year)
- **5-Minute Construction & Trigger Mechanics:**
  - Aggregate completed RTH 1-minute bars into 5-minute bars (`09:30–09:35`, ..., `15:55–16:00 NY`).
  - All indicators (`25-EMA` continuous across RTH 5m closes, `ATR(14)`, 20-day prior rolling median ATR, S&R barriers, buildup squeezes) are computed strictly on completed 5-minute bars `<= i`.
  - **Entry Execution (1-minute precision):** If bar `i` qualifies as a signal bar, place a stop-entry trigger at `trigger = high[i] + $0.01` (Long) or `low[i] - $0.01` (Short) valid ONLY during the immediately following 5-minute bar `i+1`. Scan the 5 constituent 1-minute bars of bar `i+1` chronologically; if triggered in minute `m`, fill at `max(open_1m[m], trigger)` (Long) or `min(open_1m[m], trigger)` (Short) with **`$0.01/share` slippage/spread per side (`$0.02/share` round trip)**.
  - **Bracket Execution (1-minute precision):** Walk forward minute-by-minute from `m` through `15:55 NY` (no overnight holds). Exit on whichever hits first: `Stop (-1R)` or `Target (+2R)` (or `15:55 NY` close). **Conservative tie-break:** if both Stop and Target are touched inside the same 1-minute bar, count **Stop hit first**.
  - **One position at a time** (no overlapping pyramiding within the same setup).

---

## 2. Shared Indicators & Volman's Skip Filters

- **Active window:** Signal bar `i` completes between `09:50 NY` and `15:15 NY`.
- **Dominant pressure (`dom`):**
  - Bull (`+1`): `ema25[i] > ema25[i-5]` AND at least 4 of last 6 closes `> ema25`.
  - Bear (`-1`): `ema25[i] < ema25[i-5]` AND at least 4 of last 6 closes `< ema25`.
- **Volatility & Bar-Span Filters (Skip Rules #4, #5):**
  - `0.40 * med_atr20 <= atr14[i] <= 2.20 * med_atr20` (where `med_atr20` is strictly prior 20-day median 5m ATR).
  - Signal bar range `<= 1.80 * atr14[i]`.
  - Proximity to `25-EMA`: `|close[i] - ema25[i]| <= 1.50 * atr14[i]`.
- **Signal Bar Direction Filter (Ch. 5, p. 81):**
  - Long: bar `i` is NOT a strong bearish bar (`(open[i] - close[i]) <= 0.35 * range[i]`).
  - Short: bar `i` is NOT a strong bullish bar (`(close[i] - open[i]) <= 0.35 * range[i]`).

---

## 3. Five Pre-Registered Volman Setups (Mirrored Long & Short)

1. **`PB` (Pattern Break — Buildup Squeeze at Multi-Touch Horizontal S&R + 25-EMA):**
   - Lookback `i-24 .. i-4`: horizontal barrier `B = max(high)` (Long) with `>= 2` distinct touches within `0.15 * atr14` of `B` separated by `>= 2` bars.
   - Pre-breakout buildup over `i-3 .. i`: `max(high) <= B + 0.15 * atr14`, `min(low) >= B - 1.50 * atr14`, total 4-bar span `<= 1.75 * atr14`.
   - Dominant pressure `dom == +1`, `ema25[i] <= B + 0.20 * atr14` and `B - ema25[i] <= 1.40 * atr14`.
   - Signal bar `i` closes pressed against barrier (`B - close[i] <= 0.50 * atr14`). Trigger: `max(high[i], B) + 0.01`.
2. **`PBP` (Pattern Break Pullback — Post-Break Ceiling Test):**
   - Horizontal barrier `B` (`>= 2` touches in `i-28 .. i-8`) broken cleanly (`close > B + 0.25 * atr14`) during `i-7 .. i-2` with `dom == +1`.
   - Pullback touches/tests `B` during `i-1 .. i` (`min(low[i-1:i+1]) <= B + 0.25 * atr14` and `>= B - 0.40 * atr14`) and holds near/above `25-EMA` (`min(low[i-1:i+1]) >= ema25[i] - 0.40 * atr14`).
   - Signal bar `i` closes back above `B` (`close[i] > B`). Trigger: `high[i] + 0.01`.
3. **`PBC` (Pattern Break Combi — Powerbar + Inside Bar at S&R / 25-EMA):**
   - Dominant pressure `dom == +1`.
   - Bar `i-1` is a bullish Powerbar: `(close - open) >= 0.60 * range`, `range >= 0.90 * atr14`, pressing/breaking 12-bar high (`high[i-1] >= max(high[i-13:i-1]) - 0.25 * atr14`).
   - Bar `i` is an Inside Bar (`high[i] <= high[i-1] + 0.02`, `low[i] >= low[i-1] - 0.02`, `range[i] <= 0.70 * range[i-1]`) closing in the upper half of bar `i-1` (`close[i] >= 0.5 * (high[i-1] + low[i-1])`). Trigger: `high[i] + 0.01`.
4. **`PR` (Pullback Reversal — 40%–60% Orderly Diagonal Pullback to 25-EMA):**
   - Dominant pressure `dom == +1`. Fresh impulse leg from local low `L0` to swing high `H1` (`H1 - L0 >= 2.0 * atr14`, `H1` occurred `3..10` bars ago).
   - Pullback from `H1` to bar `i` retraces `35%..68%` of `(H1 - L0)`, reaches/pierces `25-EMA` (`min(low[i-2:i+1]) <= ema25[i] + 0.25 * atr14` and `close[i] >= ema25[i] - 0.35 * atr14`), and obeys Volman's Harmony Rule (mean pullback bar range `<= 1.15 *` mean impulse bar range). Trigger: `high[i] + 0.01`.
5. **`BFF` (Break for Failure — Counter-Trend Box Break Trapped Against Trending 25-EMA):**
   - Strong bullish trend (`dom == +1` AND `ema25[i] > ema25[i-8]`).
   - Prior 8-bar mini-box (`i-10 .. i-3`) has support `S_box = min(low[i-10:i-2])` situated above `ema25[i] - 0.20 * atr14`.
   - Within `i-2 .. i`, bears break below `S_box` (`min_low < S_box - 0.05 * atr14`) into `25-EMA` support (`min_low >= ema25[i] - 0.55 * atr14`).
   - Mandatory failure confirmation (Volman p. 181): signal bar `i` is bullish/doji AND `high[i] >= S_box`. Trigger: `high[i] + 0.01`.

---

## 4. Two Pre-Registered `1:2` Brackets & Variant Count (`N = 12`)

- **Bracket A (`ATR_1_2`):** `Stop = 1.0 * atr14[i]`, `Target = 2.0 * atr14[i]` (Volman's fixed volatility-scaled `1:2` bracket).
- **Bracket B (`STRUCT_1_2`):** Structural buildup stop (`entry - min(low[i-3:i+1]) + $0.02` for Long, floored at `0.75 * atr14[i]` and capped at `1.50 * atr14[i]`), `Target = 2.0 * Stop`.
- **Total Variants (`N = 12`):** `5 setups + 1 pooled ALL_VOLMAN` × `2 brackets` = **`12` variants**.

---

## 5. Mandatory Pass Gates

- **Gate 1 (Underlying SPY Edge on Check `2022–2024`):**
  1. Mean net `R` per trade **`> 0`** (after `$0.02/share` round-trip spread/slippage).
  2. Strictly above the **95th percentile** of **200 matched random trials** (exact same trading day, same direction, same stop/target `$` distances, random entry minute within `+/-60 min` inside `09:50..15:15 NY`).
  3. Day-block bootstrap (1,000 resamples by day) lower bound **`> 0`** at both 95% and Bonferroni `5% / 12`.
  4. Positive net `R` in at least **`2/3` of Check years** (`2022, 2023, 2024`).
- **Gate 2 (Real 0DTE Option Money Test — ONLY if Gate 1 passes):**
  - Run passing setup(s) on real **SPX 0DTE ATM quotes** (`train2:~/spxday/quotes/`, strictly ATM `|K - S| <= 10` pts, `2024–2025`), buying at `ask_px_00` and selling at `bid_px_00`, vs. 200 matched random 0DTE entries.
- **Look-Ahead Red Flag:** Any win rate `> 75%` (on a `1:2` bracket!) or profit factor `> 5` triggers an immediate audit.
