# Pre-Registration: `v4` Part 3 — Fixed Guard Set (`W1–W8`) & Diagnostic Checks (`W6, W9`)

- **Filed:** `2026-11-30 22:46 AEST`
- **Script:** `D:\0dte\ibkr_analysis\anatomy\ag_v4_part3_guards_v1.py`
- **Labeling Rule (`BRIEF` §3):** Every measurement on `owner_real_trades_decompose_v2.csv` (`830` total entries: `641` US-hours, `187` pre-market, `2` `m==570`) is **explicitly labelled IN-SAMPLE** (measuring historical leak removal, NOT out-of-sample proof), and shown **three ways**:
  1. **Actual Dollars (`pnl`)**
  2. **Flat Size (`ret% / 100 * $2,305`, where `$2,305` is the owner's median US-hours trade cost)**
  3. **SPY Move His Way (`his` / `f5` / `f10` / `f15`)**
- **Privacy Rule:** Local laptop execution only; print and save **aggregate totals only**, zero individual trade rows.

## 1. Two Diagnostic Checks Requested in `REPORT` (`W6` & `W9`)
1. **`W6` Wednesday Scheduled-News Check (FOMC & US CPI days `Aug 2024 – Nov 2026`):**
   - Split Wednesdays (`n = 133` US-hours entries) into:
     - **FOMC Announcement Wednesdays** (`14:00` NY Fed rate decisions, and `>= 13:30` NY FOMC window vs morning);
     - **CPI Release Wednesdays** (`08:30` NY CPI releases landing on Wednesdays);
     - **Non-FOMC / Non-CPI Normal Wednesdays**.
   - Report Actual `$`, Flat `$2,305`, and `SPY %` on each to determine whether a `"no trading around scheduled FOMC/CPI"` guard explains `W6`.
2. **`W9` IBKR vs moomoo Account Check:**
   - Cross-tabulate `src` (`IBKR` vs `moomoo`) by **instrument (`et`)**, **quarter/period**, **median bet size**, **Actual `$`**, **Flat `$2,305`**, and **`SPY %`** to determine whether IBKR's `-$4,449` is instrument/size/period rather than broker execution.

## 2. Individual & Cumulative `v4` Fixed Guard Stack (`W1–W8`, Never Learned)
Measured both **one-at-a-time** (marginal impact vs raw baseline) and **cumulatively in fixed order** (`G0 -> G1 -> ... -> G8`) so there is zero double-counting:
- **`G0` (Raw All-830 Baseline):** All `830` entries (`+$97` actual).
- **`G1` (`W7` — No Pre-Market):** Keep US-hours `m > 570` only (`641` entries).
- **`G2` (`W1` — Hard Bet-Size Cap):** Cap every trade's dollar stake at **`1.0x` fixed unit (`$2,305`)** (also show `2.0x` cap = `min(actual_cost, $4,610)`).
- **`G3` (`W2` — Post-Win Size Discipline):** After a winning trade on the same day, size is `0.75x` unit (`$1,729`) if `G2` is `1x` (or capped at `<= previous_trade_cost` under `2x`-cap view).
- **`G4` (`W3` — Anti-Overtrading & 3rd-Call Rule):**
  - Max **`7` trades per day** (`nth <= 7`);
  - **10-minute fresh-setup pause after Trade #1** (`2nd` trade requires `m_2 - exm_1 >= 10` min, **EXCEPT** quick re-entry within 10 min after a *failed call* is explicitly **exempt/allowed** per `S5` / `BRIEF` line 31: *"Quick re-entry within 10 min of a failed call: +$12,231. Never penalise it"* — pause applies after a *winning* 1st trade or put!);
  - **3rd Call after 2 consecutive failed Calls on the same day:** capped at `0.5x` unit (`$1,152.50`); if that 3rd Call also loses, **no more Calls that day** (`0x`).
- **`G5` (`W5` — No Puts High in Day's Range):** Block `PUT` entries when `pos_in_day_range(t-1) > 2/3` (also show stricter `pos_in_day_range >= 1/3`, i.e., puts allowed only in bottom third `S3`).
- **`G6` (`W8` — Candidate No Calls After `12:00` NY Unless Clear Uptrend):** Block `CALL` entries at `m >= 720` (`12:00+` NY) unless SPY is in a clear intraday uptrend (`close[t-1] > VWAP[t-1]` AND `pos_in_day_range(t-1) > 2/3`).
- **`G7` (`W4` — Mechanical Time Stop `10–15 min`):** Replace SPY hold `> 15 min` on `SPY %` view (`min(hold, 15m)` via `f15` / `f10` / `f5` where option minute-by-minute repricing is only available on `2025-11-03+` Databento SPY 0DTE trades — we ALSO reprice covered `2025-11-03+` real SPY entries on exact Databento quotes at `f5`, `f10`, `f15`, and `E2_15` vs actual exit!).

---
## RESULTS (`ag_v4_part3_guards_v1.py`, `2026-11-30 23:00 AEST` — **ALL IN-SAMPLE ON OWNER TRADES, TOTALS ONLY**)

### 1. Resolved Open Diagnostics (`W6` Wednesdays & `W9` IBKR vs moomoo)
1. **`W6` (Wednesdays `-$10,605` actual / `-$6,201` flat) — NOT mainly FOMC/CPI:**
   - `FOMC + CPI Wednesdays` (`n = 24` across `3` days): Actual **`-$2,790`**, Flat **`-$1,503`**, `SPY -0.0064%` (`only 1` trade was in the `13:30+` FOMC rate-decision window and won `+$320`).
   - **`Normal Non-News Wednesdays` (`n = 109` across `18` days):** Actual **`-$7,815`**, Flat **`-$4,697`**, `SPY -0.0144%`, `54.1%` win.
   - `Non-Wednesdays (Mon/Tue/Thu/Fri)` (`n = 508` across `100` days): Actual **`+$18,737`**, Flat **`+$11,356`**, `SPY +0.0276%`, `60.6%` win.
   - **Conclusion:** `76%` of Wednesday losses happened on ordinary non-news Wednesdays; an FOMC/CPI blackout alone does not fix `W6`.
2. **`W9` (`IBKR -$4,449` vs `moomoo +$12,581`) — 100% TIME PERIOD (`W10`), NOT BROKER OR OVER-SIZING:**
   - `moomoo` (`2024-08..2025-11`, `n = 555`, median size `$2,520`): lost `-$10,633` (`-$12,593` flat) in `2024H2–2025H1`, made **`+$23,214` (`+$21,086` flat, `63.6%` win)** in `2025H2`, and had **0 trades in 2026**.
   - `IBKR` (`2025-10..2026-09`, `n = 86`, smaller median size `$1,234`): **MADE MONEY in `2025H2` too (`n = 27`, `+$2,502` actual / `+$5,740` flat, `SPY +0.0400%`, `63.0%` win)**, then lost **`-$6,951` (`-$9,078` flat, `SPY -0.0375%`) in `2026`**.

### 2. Marginal One-at-a-Time Guards (In-Sample vs US-Hours Baseline `n = 641`, Actual `+$8,132`, Flat `+$5,155`)

| Single Guard Applied Alone | `N` | Sim/Actual `$` | Flat `$` (`$2,305`) | SPY Move His Way | Win % |
|---|---:|---:|---:|---:|---:|
| `Base_All_830` *(incl. pre-market)* | 830 | `+$97` | `+$5,767` | `+0.0161%` | 59.4% |
| `W7` US-Hours Only (`m > 570`) | 641 | `+$8,132` | `+$5,155` | `+0.0192%` | 59.3% |
| `W1a` Fixed `1.0x` Unit (`$2,305`) | 641 | `+$5,155` | `+$5,155` | `+0.0192%` | 59.3% |
| `W1b` Hard `2.0x` Cap (`<= $4,610`) | 641 | **`+$18,589`** | `+$5,155` | `+0.0192%` | 59.3% |
| `W2` `0.75x` Unit After a Win | 641 | `+$6,065` | `+$6,065` | `+0.0192%` | 59.3% |
| `W3` Max `7`/day + `10m` Post-1st Pause *(ex failed-call quick re-entry)* + 3rd Call `0.5x` | 424 | **`+$11,099`** | **`+$7,753`** | `+0.0140%` | 59.7% |
| `W5a` No Puts in Top Third of Range | 563 | **`+$11,731`** | **`+$10,334`** | `+0.0212%` | 59.7% |
| `W5b` Puts in Bottom Third Only (`S3`) | 494 | **`+$16,911`** | **`+$7,812`** | `+0.0215%` | 59.7% |
| `W8` No Calls `>= 12:00` Unless Clear Uptrend | 620 | **`+$12,578`** | **`+$14,796`** | `+0.0204%` | 60.2% |

### 3. Cumulative `v4` Guard Stack (`G0 -> G6a`, In-Sample, `1x` Base Unit = `$2,305`)

| Cumulative Step | `N` | Simulated `$` (`1x` Unit Base) | Avg `$`/Trade | SPY Move | Win % |
|---|---:|---:|---:|---:|---:|
| `G0` Raw All-830 | 830 | `+$97` *(actual)* / `+$5,767` *(flat)* | `+$0.1` | `+0.0161%` | 59.4% |
| `G1` + No Pre-Market (`W7`) | 641 | `+$8,132` *(actual)* / `+$5,155` *(flat)* | `+$12.7` | `+0.0192%` | 59.3% |
| `G2` + Fixed `$2,305` Unit (`W1`) | 641 | `+$5,155` | `+$8.0` | `+0.0192%` | 59.3% |
| `G3` + `0.75x` After Win (`W2`) | 641 | `+$6,065` | `+$9.5` | `+0.0192%` | 59.3% |
| `G4` + Max `7`/d + `10m` Pause + 3rd Call `0.5x` (`W3`) | 426 | `+$6,584` | `+$15.5` | `+0.0153%` | 58.2% |
| `G5a` + No Puts Top 1/3 (`W5`) | 382 | `+$6,018` | `+$15.8` | `+0.0139%` | 57.1% |
| **`G6a` + No Calls `>= 12:00` Ex-Trend (`W8`)** | **366** | **`+$13,474`** | **`+$36.8`** | `+0.0153%` | **57.7%** |
| `G6b` *(Variant: Puts Bottom 1/3 Only)* | 329 | `+$10,023` | `+$30.5` | `+0.0161%` | 58.1% |

- **`W4` Real Databento 0DTE Time-Stop Check (`85` covered `2025-11-03+` entries, simulated ATM SPY 0DTE):**
  - Own hold: `-10.93%` (`-$21,414` flat) -> **`15m` cap: `-8.95%` (`-$17,544`, saves `+$3,870`)** -> **`10m` cap: `-8.74%` (`-$17,126`, saves `+$4,288`)** -> **`5m` cap: `-8.57%` (`-$16,784`, saves `+$4,630`)**.

