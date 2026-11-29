# Pre-registration: Forward Paper Tracker for Intraday SPY Technical Rules (`T5` & `T7_RSI6`)

**Pre-registered:** 2026-11-19 ~19:20 AEST (before first scored session `2026-11-19` close at `2026-11-20 ~07:00 AEST`).  
**Owner Approval:** Explicitly chosen on 2026-11-19 (`A2`: keep `2024–2025` SPY locked; `"rsi use 6 per period"`). Paper only; no live orders, no broker, no options.

## 1. Frozen Rules & Implementation
- **Frozen Script:** `D:\0dte\two_tier\fwdta\fwdta.py` -> `train2:~/fwdta/fwdta.py`, `sha256`: `78fd7f18f7e95d4b4426d711f87ccb8b8c862fefea775eac07d257f2fa2a2e7c`.
- **Execution Schedule:** Cron Mon–Fri on `train2` (`16:30–17:30 ET` = `07:30–08:30 AEST` Tue–Sat morning US close in Nov–Mar EST; `06:30–07:30 AEST` in Mar–Nov EDT) using `$HOME/optvenv/bin/python`.
- **Data:** Yahoo Finance free `SPY` 1-minute regular-session bars (`09:30–15:59 ET`, bar-start timestamps), cached daily under `~/fwdta/bars/<YYYY-MM-DD>.csv` so indicator history grows past Yahoo's rolling window. Full sessions (`>= 380` 1m bars) only; requires `>= 8` prior full sessions for warm-up (`~18` prior full sessions fetched on day 1 -> `~468` 15m bars / `~126` 60m bars).
- **Two Frozen Rules (max 1 open position per rule at a time; entry window `10:00–15:00 ET` = `01:00–06:00 AEST`, fill at `open(end_m)`, exit after `60m` or `15:55 ET` at `open(exit_m)`):**
  1. **`T5_EMA50_STOCH` (`15m` Trend Pullback):** Continuous regular-session `15m` bars (`09:30`-aligned). Long (`+1`) when `Close > EMA(50)` and `Slow Stoch(14,3,3) %K < 30`; Short (`-1`) when `Close < EMA(50)` and `%K > 70`.
  2. **`T7_60M_RSI6` (`60m` Wilder `RSI(6)` Reversion — updated per owner instruction `"rsi use 6 per period"`):** Continuous regular-session `60m` bars (`09:30`-aligned). Wilder `RSI(6)` (`alpha = 1/6, adjust = False`). Long (`+1`) when `RSI(6) < 30`; Short (`-1`) when `RSI(6) > 70`.

## 2. Costs, Capital Context (`USD 2,000`), & Power
- **Costs Logged Per Trade:**
  - `net_spy_bp = gross_bp - 0.5 bp` (direct SPY ETF spread `~1c` in/out at `$400–$700`)
  - `net_mes_bp = gross_bp - 2.0 bp` (`0.25 pt/side` slip + `$1.24` RT at ES)
  - `usd_2000_spy = 2000.0 * net_spy_bp / 1e4` (benchmark `$2,000` cash allocation) and `mes_net_usd` (`1 MES` contract scaled at `10 * SPY`, less `$3.74` RT) reported beside.
- **Expected Trade Rate (from `2018–2023` non-overlapping trigger counts ONLY, zero outcome peeking on `RSI(6)`):**
  - `T5_EMA50_STOCH`: `~173` trades/yr (`345` in `2022–23`).
  - `T7_60M_RSI6`: `~312` trades/yr (`1,870` across `2018–2023`: `~118` Longs/yr + `~194` Shorts/yr).
- **Power (at plausible `4.0 bp` gross / `SD ~ 35 bp` -> per-trade SNR `~0.114`):**
  - **`T7_60M_RSI6`:** `expected t ~ 2.02` in **1 year** (`~312` trades), **`~2.85` in 2 years** (`~624` trades).
  - **`T5_EMA50_STOCH`:** `expected t ~ 1.51` in **1 year** (`~175` trades), **`~2.14` in 2 years** (`~350` trades; or `~2.54` at `4.75 bp`).
- **2024–2025 SPY Lock Preserved:** Zero locked `2024–2025` SPY files were read.

## 3. Judgment Criteria (Zero Rule Changes Once Scored Days Start `2026-11-19`)
Evaluated separately per rule (`T5_EMA50_STOCH` and `T7_60M_RSI6`), with **day-clustered SEs** (`t_day`):
1. **Statistical threshold (after `n >= 250` forward trades per rule):** Mean `gross_bp > 0` with day-clustered **`t >= 2.25`** (`M = 2` forward rules two-sided 5% Bonferroni).
2. **Consistency:** Positive mean in both chronological halves of accumulated forward trades.
3. **Cost survival:** Positive mean **`net_spy_bp > 0`** AND **`net_mes_bp > 0`** (`gross_bp > +2.0 bp`).
- Side breakdown (`Long` vs `Short`, e.g. `T7_60M_RSI6` Longs vs Shorts) logged beside for interpretation only, not a second pass/fail gate.
- Health check at **`28 Nov – 5 Dec 2026`**: verify `days.csv` / `bars/` rows written with `380+` RTH bars/day and zero cron errors.

## Deployment & Dry-Run Verification (2026-11-19 ~19:21 AEST)
- Deployed [fwdta.py](file:///D:/0dte/two_tier/fwdta/fwdta.py) (`sha256`: `78fd7f18f7e95d4b4426d711f87ccb8b8c862fefea775eac07d257f2fa2a2e7c`) to `train2:~/fwdta/fwdta.py`.
- Verified `py_compile` and `--dry` replays on un-scored warm-up sessions (`2026-11-18`: `390` RTH bars, `warm=16`, `1 T5` + `1 T7_RSI6`; `2026-11-17`: `390` RTH bars, `warm=15`, `0 T5` + `5 T7_RSI6`).
- Scheduled Mon–Fri cron on `train2` (`30,45 20,21,22 * * 1-5`, `16:30–17:30 ET` / `07:30–08:30 AEST` Tue–Sat morning US close in EST); `days.csv` / `trades.csv` remain empty ahead of tonight's first scored session (`2026-11-19`, logged tomorrow `2026-11-20 ~07:30 AEST`).

## Amendment 1 (2026-11-19 ~21:29 AEST, before first scored session — Claude review notes)
Write-up amendment only; `fwdta.py` and its frozen `sha256` (`78fd7f18f7e95d4b4426d711f87ccb8b8c862fefea775eac07d257f2fa2a2e7c`) are unchanged:
1. **One fixed look, not "after `n >= 250`":** At `250` trades, `T7_60M_RSI6` has expected `t ~ 1.8`, which is below the run bar (`2.25 + 0.3 = 2.55`). Therefore, **`T7_60M_RSI6` will be scored ONCE at `624` forward trades** (expected `t ~ 2.85`, ~2 years). **`T5_EMA50_STOCH`** does not reach `2.55` within 2 years (`expected t ~ 2.14` at `~350` trades) and is hereby marked **DESCRIPTIVE ONLY (no pass/fail verdict)**. All interim reviews (`28 Nov – 5 Dec 2026` and quarterly) are **health checks only — no early verdicts**.
2. **Test `net_mes_bp`, not `gross_bp`:** The primary day-clustered `t`-test (`t >= 2.25`) is run directly on **`net_mes_bp = gross_bp - 2.0 bp`** (and consistency across both chronological halves is checked on `net_mes_bp`), rather than on `gross_bp`.
3. **Prior-evidence disclosure for `RSI(6)`:** **`RSI(6)` was never scored on `2018–2023`** (only its non-overlapping trigger count, `1,870` trades / `311.7/yr`, was measured). The `4.0 bp` planning effect used for power math is borrowed from `60m RSI(14)` (`T7` in `PREREG_2026-11-19_intraday-ta-spy.md`), whose `2018–2021` Discovery edge was **`+0.08 bp`** (`t = +0.08`; `2022–2023` Validation `+5.46 bp`, `t = +3.19`).
