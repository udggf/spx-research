# Final OOS Dataset Build Report (`2025-11-03` .. `2026-11-25`)

- **Built by:** Antigravity via `python -I D:\0dte\market_data\oos_2025_11\build_oos_v1.py` (2026-11-26)
- **Scope:** Moomoo SPY 1-minute RTH + extended-hours conversion, NYSE calendar verification, OLD-span (`2019–2025`) SPY vs. ES pre-open match audit, free ES post-`2025-11-03` search, and `vix_yahoo` date-coverage check. **Did not touch `D:\0dte\databento` or `train2`.**
- **Unseen-Span Compliance:** Zero trading rules, signals, daily returns, price levels, or P&L were computed or inspected on `2025-11-03 .. 2026-11-25`. Only structural data-quality counts and OLD-span overlap checks are reported below.
- **Freshness Disclosure:** This span is not fully fresh — SPY minutes `2025-11 .. 2026-07` were opened once on 24 Nov for playbooks B / E, and the old 0DTE bot was tested on the Databento option quotes. The toolkit sleeves ("grand book" + round-3 book setups) have never been run on this span.

---

## 1. Overlap Audit: Moomoo vs. Lockbox SPY (`2024-01-01` .. `2025-10-31`, OLD span)

Moomoo `time_key` is New York time stamped at the bar's **END** (`09:31:00` = `09:30–09:31` bar). Lockbox `minute` is bar **START** minutes from midnight (`570` = `09:30–09:31`). Shift check confirmed `minute = moomoo_tk_min - 1`: `shift=-1` matched `99.08%` of all `179,070` RTH minutes to `<$0.005` vs. `3.30%` for `shift=0` and `3.31%` for `shift=-2`.

| Slice (`2024-01 .. 2025-10`, `shift = -1`) | Joined Mins | Close `< $0.005` | Close `<= $0.01` | Median `|Diff|` | Worst `|Diff|` | Sum Vol Ratio (`moo/lb`) | Per-Min Median Vol Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| **All RTH (`570..959`)** | `179,070` | `99.08%` | `99.63%` | `$0.00001` | `$5.25000` | `1.0316` | `1.0000` |
| **Continuous RTH (`570..958`)** | `178,613` | **`99.32%`** | **`99.85%`** | `$0.00001` | `$0.10000` | `1.0029` | `1.0000` |
| **Opening bar (`minute = 570`)** | `461` | `99.13%` | `100.00%` | `$0.00001` | `$0.00998` | `0.9980` | `1.0000` |
| **Closing bar (`minute = 959`) vs. `B_close(959)`** | `457` | `5.25%` | `16.63%` | `$0.04001` | `$5.25000` | `1.7378` | `1.7206` |
| **Closing bar (`minute = 959`) vs. lockbox `B_prev_close_off`** | `456` | **`100.00%`** | **`100.00%`** | **`$0.00000`** | **`$0.00000`** | — | — |

- **Split / Dividend Adjustment:** Across all 22 months (`2024-01..2025-10`, spanning 7 SPY ex-dividend dates), monthly median signed diff (`moomoo - lockbox`) is **`0.00000` every month**. Both lockbox and moomoo `1m` are **unadjusted** — zero price adjustment applied.
- **Closing-Auction (`minute = 959`) Finding:** Moomoo's `16:00` bar (`minute = 959`) folds the official NYSE Arca Closing Auction (`MOC`) print and volume into `minute = 959`, matching lockbox's official close (`B_prev_close_off`) on **`100.00%` (`456/456`)** of days to `$0.0000` (e.g., `2025-04-09`: lockbox continuous `B_close(959) = 543.37`, lockbox official close `= 548.62`, moomoo `close(959) = 548.62`), while raising `minute = 959` volume to `1.74×` lockbox's continuous-book bar. The same auction effect explains the top 2 diffs in `570..958` (`$0.10` and `$0.08`, both at `minute = 779` on half-days `2024-11-29` and `2024-07-03`).
- **Missing / Extra Minutes on Overlap:** Lockbox-only RTH bars = **`0`**. Moomoo-only bars in `570..959` = `720` = exact `180` post-13:00 bars on the 4 half-days (`2024-07-03`, `2024-11-29`, `2024-12-24`, `2025-07-03`). Note lockbox also includes a `minute = 569` (`t = -1`, `B_open..B_volume = NaN`) pre-open row per day; per brief, `oos_2025_11/base/` keeps RTH `570..959` (`570..779` on early closes) only.

---

## 2. NYSE Calendar & OOS Structural Quality (`2025-11-03` .. `2026-11-25`)

Official source: `https://www.nyse.com/markets/hours-calendars` (checked 2026-11-26).

| Check | Result |
|---|---|
| Official NYSE holidays in span (10) | `2025-11-27`, `2025-12-25`, `2026-01-01`, `2026-01-19`, `2026-02-16`, `2026-04-03`, `2026-05-25`, `2026-06-19`, `2026-07-03` *(July 4 obs.)*, `2026-09-07` |
| Official NYSE 1:00 p.m. ET early closes in span (2) | `2025-11-28`, `2025-12-24` (written to `early_close.txt`). No 2026 early closes fall in span (`2026-07-02` is a full day; `2026-11-27` & `2026-12-24` are after `2026-11-25`). |
| Expected vs. observed NYSE sessions | **`268 / 268`** (`266` full + `2` early close); `0` missing sessions, `0` extra sessions |
| Full sessions missing any RTH minutes | **`0 / 266`** (all `266` full sessions have `390/390` bars `570..959`; both early closes have `210/210` bars `570..779`) |
| RTH `base/` structural errors (`104,160` rows) | `0` NaNs, `0` non-positive prices, `0` neg/zero volume, `0` OHLC invariant violations, `0` bars with unsigned 1m range `> 3.0%` |
| Extended `premarket/` structural audit (`152,760` rows) | `268/268` days have `570` extended bars (`240..569` + `960..1199`; on early closes `240..569` + `780..1019`, matching NYSE Arca 5:00 p.m. close); `268/268` days have minutes `508, 509, 568, 569`; `0` NaNs/OHLC errors; `204` zero-volume bars (`0.13%`). **2 unsigned 1m bar-range `> 3.0%` prints (untouched, not smoothed):** `(2026-03-23, min 425, 3.301%)`, `(2026-11-20, min 240, 3.427%)`. |

---

## 3. Pre-Open Stand-In Check: SPY vs. ES (`2019-01-01` .. `2025-10-31`, OLD span ONLY)

Source: `D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet` (`ts` in UTC; verified bar-start convention via 09:30–10:00 1m return correlation `0.9362` at `shift=0` vs. `0.023` at `shift=-1`) vs. moomoo SPY `2019-01..2025-10` (bar-start `minute`).

| Pre-Open 60-Min Window (Bar-Start `minute`) | Matched Days | Correlation | Median `|SPY - ES|` | `p99 |Diff|` | `|ES| >= 10 bp` Days | Same-Sign Hit Rate (`|ES| >= 10 bp`) |
|---|---:|---:|---:|---:|---:|---:|
| **`508 -> 568`** (`08:29:00 -> 09:29:00` NY) | `1,711` | **`0.99930`** | `0.69 bp` | `3.86 bp` | `893` | **`100.00%` (`893 / 893`)** *(100% in every year 2019–2025)* |
| **`509 -> 569`** (`08:30:00 -> 09:30:00` NY) | `1,711` | `0.99659` | `1.28 bp` | `8.15 bp` | `902` | **`100.00%` (`902 / 902`)** *(100% in every year 2019–2025)* |

---

## 4. ES 24-Hour Post-`2025-11-03` Free-Source Search

No free, no-signup, research-licensed 1-minute 24-hour continuous ES feed covering `2025-11-03 .. 2026-11-25` was found; nothing downloaded into `oos_2025_11\es\`.

| Source Checked | Coverage / Span | Licence / Access | Cost | Status |
|---|---|---|---|---|
| Local `D:\0dte\market_data\hf_gemini\es_futures_1m_pre20251103.parquet` | `2016-05-29 .. 2025-11-02` | Local archive | Free | Ends `2025-11-02 23:59 UTC` |
| CME DataMine Free Tier | End-of-Day settlements / OI / specs only | CME account required; no free intraday 1m | Paid for 1m | No free intraday |
| Kaggle / public mirrors | Fragmented daily or stale expired contracts (no clean 2026 continuous 1m under CME licence) | Account/sign-up + unclear redistribution rights | Free | Not usable |
| Databento / broker feeds (Sierra/AMP/IBKR) | Full 24h 1m `GLBX.MDP3` | Commercial / sign-up required | Paid / signup credit | Skipped per rule |

---

## 5. VIX Daily Coverage (`D:\0dte\market_data\vix_yahoo`)

| File | Total Rows | First Date | Last Date | Nulls | Missing NYSE OOS Days | Extra Non-NYSE Dates (`>= 2025-11-03`) |
|---|---:|---|---|---:|---|---|
| `VIX_daily.csv` | `9,297` | `1990-01-02` | `2026-11-26` | `0` | `0` | `2026-05-25`, `2026-09-07`, `2026-11-26` *(CBOE holiday prints)* |
| `VIX9D_daily.csv` | `3,999` | `2011-01-03` | `2026-11-25` | `0` | `0` | `none` |
| `VIX3M_daily.csv` | `5,124` | `2006-07-17` | `2026-11-25` | `0` | `0` | `none` |
| `VIX6M_daily.csv` | `4,756` | `2008-01-02` | `2026-11-25` | `0` | `0` | `none` |
| `VIX1D_daily.csv` | `903` | `2023-04-24` | `2026-11-25` | `0` | `0` | `none` |
| `VVIX_daily.csv` | `4,998` | `2007-01-03` | `2026-11-25` | `0` | `0` | `none` |
| `SKEW_daily.csv` | `9,220` | `1990-01-02` | `2026-11-25` | `0` | `0` | `none` |

All 7 files already cover every NYSE session through `2026-11-25` (`0` missing days, `0` nulls); no Yahoo extension was needed.

---

## 6. Manifest Summary (`manifest.csv`)

| File | Rows | First Date | Last Date | SHA-256 (prefix) |
|---|---:|---|---|---|
| `base/2025.parquet` | `15,630` | `2025-11-03` | `2025-12-31` | `de150e84df77f799...` |
| `base/2026.parquet` | `88,530` | `2026-01-02` | `2026-11-25` | `3be4d5d488874493...` |
| `premarket/2025.parquet` | `23,370` | `2025-11-03` | `2025-12-31` | `e9b0f258cc05b145...` |
| `premarket/2026.parquet` | `129,390` | `2026-01-02` | `2026-11-25` | `70db2d9dad1e04df...` |
| `early_close.txt` | `2` | `2025-11-28` | `2025-12-24` | `06ffce6c67aabbee...` |

---

## 7. Choices Made & Open Questions

1. **Closing-bar (`minute = 959`) MOC auction inclusion:** Moomoo `B_close(959)` equals the official MOC close (`100.00%` match to lockbox `B_prev_close_off`) and carries `1.74×` lockbox's continuous-book `959` volume. **Question for Claude:** For strategies exiting at `15:59`/`16:00` or filtering on `minute = 959` volume, should the test harness align `minute = 959` against Claude's Databento continuous midpoint (`15:59:59`) vs. official MOC close?
2. **Early-close extended hours (`2025-11-28`, `2025-12-24`):** `base/` truncates early-close RTH at `minute = 779` (`13:00` NY, matching lockbox); `premarket/` retains `780..1019` (`13:00–17:00` NY) alongside `240..569` so no moomoo bar is dropped.
3. **Two wide extended-hours prints (`> 3.0%` 1m bar range):** `(2026-03-23, min 425, 3.301%)` and `(2026-11-20, min 240, 3.427%)` were left raw and untouched (never smoothed). Flagged here in case Claude cross-checks them or filters extreme premarket wicks before running any premarket rule.
4. **Holiday rows in `VIX_daily.csv`:** Contains 3 non-NYSE dates (`2026-05-25`, `2026-09-07`, `2026-11-26`); test code should inner-join VIX to the NYSE session calendar (`base`) so `shift(1)` uses the prior trading session rather than a holiday print.
5. **Lockbox `minute = 569` placeholder row:** Omitted from `oos_2025_11/base/` per brief (`570..959` only); if downstream lockbox loaders expect a `minute = 569` `NaN` sentinel row, confirm before running.
