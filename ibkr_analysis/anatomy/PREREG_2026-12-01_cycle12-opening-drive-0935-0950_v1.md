# Pre-registration: Cycle 12 — First-15-Minutes (`09:35–09:50`) Opening-Drive Breakout + Multi-TA/Trend/VIX-Term-Structure + Free-Spread Scaling on Real 0DTE Quotes

Filed: **2026-12-01 10:39 AEST** (before writing or running any Cycle 12 code).

---

## 1. Untested Gaps Addressed (`ZDTE_INVENTORY_2026-11-26.md` §5)
Every earlier Cycle (`1–10`) started at `09:45` or `10:00` (`e >= 585`). Three gaps in §5 have NEVER been tested on real 0DTE quotes:
1. **First-15-minutes opening drive (`09:35–09:50` NY):** early opening-range breaks (`5m` OR at `09:35`, `10m` OR at `09:40`, `15m` OR at `09:45`) where momentum is sharpest and day-range expansion starts.
2. **VIX term structure (`VIX9D / VIX3M` prior close) + multi-TA/trend/pattern confluence:** combining overnight gap + prior-day trend (`EMA 8/20/60`, daily RSI2) + strong opening candle body/volume surge + VIX term-structure regime (contango `< 0.95` vs backwardation `> 1.00`).
3. **Scaling into a vertical debit spread on winners (`LOCK_SPREAD`):** when a long ATM option gains `+25%` (or `+40%`), sell the `$1` OTM leg (`$5` on SPX) at the bid to harvest decay and lock in upside, plus the **10-minute clock exit** (cut at `t + 10m` if not green, let winners run to `60m` or `15:55`).

---

## 2. Data & Strict Two-Stage Firewall (Zero Paid Pulls, Zero Touch of 2025–26 SPY!)
- **Stage 1 (FIND / TUNE, `train2`):** `~/mm/in/opra_0dte/*.parquet` (**1,204 SPY 0DTE expiry days**, `2016-01-08 .. 2023-12-29`, quotes from `09:31:00` NY) + `~/mm/in/spy_1m_2016_2023_panel.parquet` + `VIX9D_daily.csv` / `VIX3M_daily.csv` / `VIX_daily.csv` (strictly prior close, lagged 1 trading day).
- **Stage 2 (CONFIRM, read ONCE only if Stage 1 clears bar):** Real SPXW 0DTE quotes `paper_bots/spx_quotes/*.parquet` (**461 days**, `2024-01-02 .. 2025-10-31`, quotes from `09:31:00` NY).
- **Sealed `2025-11-03 .. 2026-10-30` SPY stays 100% UNTOUCHED.**

---

## 3. Signal & Execution Rules (Strictly Causal, Full Crossing + Commission)
- **Entry stamps:** `e in {576 (09:36), 581 (09:41), 586 (09:46)}` NY — deciding after the 5m (`09:30–09:34`), 10m (`09:30–09:39`), or 15m (`09:30–09:44`) opening bar closes, with **1-minute execution delay** (`e = close_minute + 1`, matching `ZDTE_INVENTORY` Rule 7!).
- **Multi-TA + Pattern + Trend Opening-Drive Confluence (no single-indicator rules!):**
  - **Opening drive (pattern + volume):** price breaks above opening-range high (`CALL`) or below opening-range low (`PUT`) with a solid directional opening bar (`|close - open| / range >= 0.55`) and above-normal opening volume (`vol_open >= 1.0x` 20-day median at same minute).
  - **Trend confirmation:** gap + prior-day trend alignment (`SPY > prior 20-day EMA` for calls, `<` for puts; plus aligned with overnight gap direction).
  - **Regime splits tested:** `ALL`, `CONTANGO (VIX9D/VIX3M < 0.95)`, `BACKWARDATION (VIX9D/VIX3M >= 1.00)`, `HIGH_VIX (VIX >= 20)`.
- **Fills & Costs:** Buy ATM option at **ask** at `e`, sell at **bid** at exit (`NaN` bid = `\$0`), commission `\$0.70`/leg each way (`\$1.40` single option; `\$2.10` if short wing added at `LOCK_SPREAD`).
- **Four Exits Tested:**
  1. `TIME_30M`: exit at `e + 30` bid.
  2. `TIME_60M`: exit at `e + 60` bid.
  3. `CLOCK_10M_RUN60`: at `e + 10`, if `bid <= ask0` (not in profit), cut immediately; otherwise hold to `e + 60` (or `-15%` trailing stop from peak).
  4. `LOCK_SPREAD_25`: if long leg bid reaches `+25%` above `ask0`, sell the `$1` OTM strike (call `K+1`, put `K-1`) at its bid and hold the resulting `$1` debit spread to `15:55` (closed at bids/asks, clipped to `[0, 1]`). If `+25%` never hits, exit at `e + 60` bid.

---

## 4. Pre-Set Stage 1 PASS Bar (`2016–2023`, Earns ONE Confirmation Read on `2024–2025` SPX)
1. `n >= 80` trades (`>= 30` per half);
2. Mean return **`> +3.0%`** after full crossing + commissions;
3. Positive in **both halves** (`2016–19` AND `2020–23`) AND **`>= 6 of 8` years positive**;
4. Positive **without the 2 best days per year** (`wo2yr > 0%`);
5. One-sided 95% day-bootstrap lower bound **`> 0%`** (4,000 draws, seed 11);
6. **Beats random-side control** at the exact same opening minutes on the exact same days by **`>= +3.0%`**.

---

## 5. Results — Stage 1 (`2016–2023` SPY 0DTE, 2026-12-01 10:41 AEST, `train2:~/mm/z15/ag_cycle12_opening_drive_v1.py`): **FAIL — CLOSED**

1,204 SPY 0DTE expiry days (`2016–2023`), 1-minute execution delay (`09:36 / 09:41 / 09:46` NY), full crossing + `\$0.70`/leg commission. **2024–2025 SPX and 2025–2026 SPY NOT touched.**

- **0 of 96 cells pass the Stage 1 bar.**
- **Random baseline (`09:36 / 09:41 / 09:46`):** `-5.0%` to `-7.3%` (`TIME_30M / 60M`), `-4.7%` to `-5.8%` (`CLOCK_10M_RUN60`), and **`-9.1%` to `-11.6%`** (`LOCK_SPREAD_25` — capping right-tail winners at `$1` + extra leg crossing makes returns much worse).
- **Best cell (`15m` opening drive `09:46`, `DRIVE_RAW CONTANGO TIME_60M`):** `n = 183`, **`+1.05%`** (`+8.39` vs random), **`b95 = -6.23%`**, **`wo2 = -10.02%`**, **`H1/H2 = -5.34% / +5.49%`**, only `3/8` years positive -> **FAIL**.
- **Verdict:** **CLOSED.** Early-morning opening-drive breakouts with ATM 0DTE options cannot overcome morning spread + variance premium (`-5%` to `-7%` base), and locking winners into `$1` spreads hurts convexity.

