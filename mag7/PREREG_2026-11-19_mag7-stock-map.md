# Pre-registration: Mag 7 Pure-Stock Predictability Map (`15m`, `30m`, `60m`, `D1`)

**Pre-registered:** 2026-11-19 ~21:48 AEST (before computing any score on Mag 7 pure-stock returns).  
**Owner Approval:** Explicitly authorized on 2026-11-19 (`"go"` + `"what about hourly signals? all those indicators you created, do they auto apply to minute, 15m 30m 1h?"`). Paper-only (`USD 2,000` benchmark; pure shares, zero options; **`2024+` strictly LOCKED**).

## 1. Universe, Data, & Split
- **Universe (`7` liquid mega-cap stocks):** `AAPL`, `AMZN`, `GOOGL`, `META`, `MSFT`, `NVDA`, `TSLA`.
- **Data:** `D:\0dte\market_data\hf_gemini\{sym}_stock_1m_pre20251103.parquet`, loaded with strict PyArrow pushdown `ts < 2024-01-01 05:00:00+00:00` (`assert max_date < '2024-01-01'` on every file). Full regular sessions (`09:30–15:59 ET`, `>= 380` 1m bars/day) from `2018-01-02 .. 2023-12-29` (`2017-10..2017-12` warm-up).
- **Split- & Dividend-Safe Targets (Execution-Realistic Fills):**
  - **`15m`:** Decisions `10:00, 10:15, ..., 15:00 ET` (`01:00–06:00 AEST` in Nov–Mar EST); entry `open(T)` -> exit `open(T + 15)`.
  - **`30m`:** Decisions `10:00, 10:30, ..., 15:00 ET`; entry `open(T)` -> exit `open(T + 30)`.
  - **`60m` (`1h`):** Decisions `10:30, 11:30, 12:30, 13:30, 14:30 ET`; entry `open(T)` -> exit `open(T + 60)`.
  - **`D1`:** Decision at close (`15:59 ET`), entry **next session `09:30` open -> next session `16:00` close** (`(CLOSE[t+1] / OPEN[t+1] - 1) * 1e4`).
  - Because every hold stays strictly inside a single regular trading session, **zero trades ever span an overnight cash dividend or split date** (`LOCK_2026-11-19.md`).
- **Splits:** Discovery `2018-01-01 .. 2021-12-31`; Validation `2022-01-01 .. 2023-12-31`; **`2024+` LOCKED**.

## 2. Seven Indicators Computed Natively at Each Timeframe (`M = 28` Cells: `7 x 4`)
Every indicator is computed natively on each stock's completed `15m`, `30m`, `60m`, or daily bars (strictly `<= T`, zero lookahead):
1. `ret_same_h`: past return over the same horizon (`15m`, `30m`, `60m`, or prior `1d` open->close).
2. `since_open`: stock return since `09:30` open (`day_ret` on `D1`).
3. `vwap_dist`: distance from session VWAP (`IBS = (C - L)/(H - L)` on `D1`).
4. `rsi6`: Wilder `RSI(6)` (`alpha = 1/6`) natively on that timeframe.
5. `rsi14`: Wilder `RSI(14)` (`alpha = 1/14`) natively on that timeframe.
6. `stoch_k`: Slow `Stochastic(14, 3, 3) %K` natively on that timeframe.
7. `ema50_dist`: distance from `EMA(50)` natively on that timeframe.

## 3. Scoring, Power, & PASS Criteria
Evaluated two ways per `(horizon, indicator)` cell (both day-clustered SEs intraday, month-clustered SEs on `D1`):
- **Directional (Pooled across all 7 stocks):** Pooled Spearman IC + `t_IC`, plus mean directional return (`sign(z) * y`, aligned with Discovery sign).
- **Cross-Sectional Market-Neutral (`Top 2 minus Bottom 2` of the 7 stocks at the exact same timestamp `T`):** Strips out SPY market-wide noise; reports mean `L-S` return (in bp per leg average = `0.5 * (mean_top2 - mean_bot2)`), clustered `t_LS`, and `2022` vs `2023` split.
- **Power (`M = 28` cells, two-sided 5% Bonferroni bar `|t| >= 3.12`, power floor `>= 3.42`):**
  - Intraday (`15m/30m/60m`): `35,000–147,000` stock-slot rows in Discovery (`~1,000` days x `7` stocks) -> `IC = 0.025` clears `expected t > 4.0`.
  - Daily (`D1`): `~7,000` stock-days in Discovery -> `IC = 0.05` clears `expected t ~ 3.5`.
- **PASS (all 4 required for a cell, on EITHER Directional OR Cross-Sectional L-S):**
  1. Discovery `|t_IC| >= 3.12` (or `|t_LS| >= 3.12`);
  2. Validation same sign with `|t| >= 2.00`;
  3. Validation aligned traded edge **`>= +2.0 bp`** gross (clears `~1.0 bp` liquid mega-cap share spread / `2.0 bp` L-S spread) with clustered `t_edge >= 2.00`;
  4. Positive Validation edge in **both `2022` and `2023`**.

Otherwise **FAIL**; no post-hoc parameter tweaks on `2018–2023`. Move-size (`|y|`) IC for `rv` is also printed beside for comparison with SPY.


---

## Results (Executed 2026-11-19 ~22:01 AEST, Runtime 385.1s)

**VERDICT: `0 / 28` PASS.**

```text
Mag 7 Pure-Stock Predictability Map (AAPL, AMZN, GOOGL, META, MSFT, NVDA, TSLA) | 2018-2021 Disc -> 2022-2023 Val (2024+ LOCKED).
No options. All holds intra-session (15m/30m/60m open->open; D1 next_open->next_close): zero dividend/split distortion.
Pass bar: Disc |t| >= 3.12, Val same-sign |t| >= 2.00, Val aligned edge >= +2.0 bp (t >= 2.00), both 2022 & 2023 > 0.

================ HORIZON: 15m (disc=137,718, val=73,479 stock-slots | val move-size IC=+0.349, t=+37.8) ================
  indicator    |    Dir IC_d (t) |    Dir IC_v (t) |   Dir Val edge (t) |    L-S Disc (t) |     L-S Val (t) |    L-S 22/23 | verdict
  ret_same_h   | -0.0139 ( -3.3) | +0.0164 ( +2.5) |  -0.62bp ( -3.0) |  +0.30bp (+3.2) |  +0.05bp (+0.4) |  -0.2/ +0.3 | FAIL
  since_open   | +0.0102 ( +2.4) | +0.0179 ( +2.5) |  +0.48bp ( +2.0) |  +0.21bp (+2.3) |  +0.09bp (+0.6) |  +0.1/ +0.1 | FAIL
  vwap_dist    | +0.0022 ( +0.5) | +0.0141 ( +1.8) |  +0.39bp ( +1.6) |  +0.01bp (+0.1) |  +0.06bp (+0.5) |  +0.0/ +0.1 | FAIL
  rsi6         | +0.0005 ( +0.1) | +0.0122 ( +1.8) |  +0.25bp ( +1.1) |  +0.05bp (+0.6) |  +0.05bp (+0.4) |  +0.2/ -0.1 | FAIL
  rsi14        | +0.0086 ( +2.0) | +0.0169 ( +2.6) |  +0.38bp ( +1.7) |  +0.06bp (+0.7) |  -0.01bp (-0.1) |  +0.1/ -0.1 | FAIL
  stoch_k      | +0.0090 ( +2.2) | +0.0105 ( +1.6) |  +0.17bp ( +0.7) |  +0.15bp (+1.8) |  +0.23bp (+2.0) |  +0.3/ +0.1 | FAIL
  ema50_dist   | +0.0111 ( +2.4) | +0.0196 ( +3.0) |  +0.47bp ( +2.2) |  +0.04bp (+0.4) |  +0.11bp (+0.8) |  -0.2/ +0.4 | FAIL

================ HORIZON: 30m (disc=72,138, val=38,489 stock-slots | val move-size IC=+0.298, t=+26.7) ================
  indicator    |    Dir IC_d (t) |    Dir IC_v (t) |   Dir Val edge (t) |    L-S Disc (t) |     L-S Val (t) |    L-S 22/23 | verdict
  ret_same_h   | -0.0105 ( -1.7) | +0.0086 ( +0.9) |  -0.55bp ( -1.3) |  +0.36bp (+2.1) |  -0.18bp (-0.7) |  +0.2/ -0.6 | FAIL
  since_open   | +0.0147 ( +2.4) | +0.0285 ( +2.9) |  +0.91bp ( +2.0) |  +0.42bp (+2.3) |  +0.07bp (+0.3) |  +0.1/ +0.1 | FAIL
  vwap_dist    | +0.0083 ( +1.3) | +0.0225 ( +2.1) |  +0.56bp ( +1.1) |  +0.26bp (+1.5) |  +0.22bp (+0.9) |  +0.1/ +0.3 | FAIL
  rsi6         | +0.0103 ( +1.7) | +0.0206 ( +2.2) |  +0.35bp ( +0.8) |  +0.18bp (+1.1) |  +0.07bp (+0.3) |  +0.2/ -0.0 | FAIL
  rsi14        | +0.0112 ( +1.8) | +0.0231 ( +2.6) |  +0.79bp ( +1.9) |  +0.21bp (+1.2) |  -0.10bp (-0.4) |  +0.2/ -0.4 | FAIL
  stoch_k      | +0.0170 ( +2.9) | +0.0229 ( +2.5) |  +0.31bp ( +0.7) |  +0.34bp (+2.0) |  -0.27bp (-1.2) |  -0.3/ -0.3 | FAIL
  ema50_dist   | +0.0081 ( +1.3) | +0.0237 ( +2.6) |  +0.62bp ( +1.4) |  +0.15bp (+0.8) |  +0.16bp (+0.6) |  -0.3/ +0.6 | FAIL

================ HORIZON: 60m (disc=32,790, val=17,495 stock-slots | val move-size IC=+0.300, t=+24.1) ================
  indicator    |    Dir IC_d (t) |    Dir IC_v (t) |   Dir Val edge (t) |    L-S Disc (t) |     L-S Val (t) |    L-S 22/23 | verdict
  ret_same_h   | +0.0076 ( +0.8) | +0.0215 ( +1.5) |  +1.41bp ( +1.7) |  +0.53bp (+1.5) |  -0.21bp (-0.4) |  -0.4/ -0.1 | FAIL
  since_open   | +0.0292 ( +3.1) | +0.0336 ( +2.3) |  +1.44bp ( +1.7) |  +0.83bp (+2.3) |  -0.09bp (-0.2) |  +0.1/ -0.3 | FAIL
  vwap_dist    | +0.0198 ( +2.0) | +0.0269 ( +1.7) |  +1.16bp ( +1.2) |  +0.77bp (+2.2) |  -0.01bp (-0.0) |  -0.3/ +0.3 | FAIL
  rsi6         | +0.0190 ( +2.0) | +0.0271 ( +2.0) |  +1.31bp ( +1.5) |  +0.52bp (+1.6) |  -0.04bp (-0.1) |  +0.3/ -0.4 | FAIL
  rsi14        | +0.0051 ( +0.5) | +0.0256 ( +2.0) |  +1.01bp ( +1.2) |  +0.15bp (+0.4) |  +0.44bp (+1.0) |  -0.2/ +1.1 | FAIL
  stoch_k      | +0.0164 ( +1.8) | +0.0327 ( +2.5) |  +1.47bp ( +1.8) |  +0.13bp (+0.4) |  -0.54bp (-1.2) |  -0.6/ -0.5 | FAIL
  ema50_dist   | -0.0037 ( -0.4) | +0.0279 ( +2.0) |  -1.05bp ( -1.2) |  +0.46bp (+1.3) |  +0.41bp (+0.8) |  -0.5/ +1.3 | FAIL

================ HORIZON: D1 (disc=6,558, val=3,492 stock-slots | val move-size IC=+0.284, t=+9.6) ================
  indicator    |    Dir IC_d (t) |    Dir IC_v (t) |   Dir Val edge (t) |    L-S Disc (t) |     L-S Val (t) |    L-S 22/23 | verdict
  ret_same_h   | -0.0868 ( -3.6) | +0.0005 ( +0.0) |  -1.31bp ( -0.2) |  +7.13bp (+2.8) |  +5.65bp (+1.6) |  +1.8/ +9.6 | FAIL
  since_open   | -0.0868 ( -3.6) | +0.0005 ( +0.0) |  -1.31bp ( -0.2) |  +7.13bp (+2.8) |  +5.65bp (+1.6) |  +1.8/ +9.6 | FAIL
  vwap_dist    | -0.0530 ( -2.4) | +0.0071 ( +0.3) |  -5.19bp ( -0.8) |  +1.39bp (+0.5) |  -0.43bp (-0.1) |  -4.7/ +3.8 | FAIL
  rsi6         | -0.0510 ( -3.1) | +0.0169 ( +0.8) |  -6.10bp ( -1.1) |  +6.07bp (+2.9) |  -2.52bp (-0.5) | -11.9/ +6.9 | FAIL
  rsi14        | -0.0372 ( -2.2) | +0.0117 ( +0.6) |  -3.45bp ( -0.6) |  +2.43bp (+1.0) |  -2.06bp (-0.4) |  -9.2/ +5.1 | FAIL
  stoch_k      | -0.0351 ( -2.0) | +0.0080 ( +0.3) |  -3.73bp ( -0.6) |  +2.36bp (+1.1) |  -1.66bp (-0.5) |  -6.5/ +3.2 | FAIL
  ema50_dist   | -0.0360 ( -2.0) | +0.0026 ( +0.1) |  +0.06bp ( +0.0) |  +3.10bp (+1.1) |  +0.15bp (+0.0) |  -4.2/ +4.6 | FAIL

OVERALL PASSED: none (0 of 28)
```
