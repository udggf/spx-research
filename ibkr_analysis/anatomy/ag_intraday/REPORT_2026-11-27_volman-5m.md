# Bob Volman 5-Minute Price Action Setups on SPY (`2016–2025`) — Backtest Report

- **Verdict:** **NO PASS — 0 of 12 pre-registered variants passed Gate 1 on underlying SPY.**
- **Gate 2 (0DTE Option Test):** **Skipped** (zero underlying edge even with `$0.02/share` SPY spread and zero option theta; cannot survive 0DTE option spreads + decay).
- **Pre-registration:** [PREREG_2026-11-27_volman-5m_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/PREREG_2026-11-27_volman-5m_v1.md) (logged `2026-11-27 17:02:30 +10:00` prior to running any numbers; zero amendments).
- **Book Extract:** [VOLMAN_5M_EXTRACT_2026-11-27.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/VOLMAN_5M_EXTRACT_2026-11-27.md) (Bob Volman, *Understanding Price Action: Practical Analysis of the 5-Minute Time Frame*, 2014).
- **Code & Results:** [volman_5m_backtest_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/volman_5m_backtest_v1.py), [volman_5m_results.json](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/volman_5m_results.json).
- **Data:** `D:\0dte\market_data\hf_spy_stock_1m.parquet` (`2,514` trading days, `977,970` 1-minute RTH bars, `195,485` complete 5-minute bars; SHA-256 `47fc08162f6597e77dec0312d8d1ef1d2ee769a22a5ef62c61ab817f2d0efc5f`).

---

## 1. Full Results Table (`N = 12` Pre-Registered Variants, 1-Minute Exact Bracket Execution)

All trades enter via 1-minute stop-entry break of the 5-minute signal bar inside the next 5-minute bar, walk forward minute-by-minute with conservative stop-first intrabar tie-breaking, exit by `15:55 NY` if neither bracket hits, and pay `$0.02/share` round-trip spread/slippage. On a `1:2` bracket, theoretical random-walk breakeven before spread is **`33.3%` win rate (`0.0000R`)**.

| Bracket | Setup | Trades (Build / Check / 2025) | Build `2016–21` Net `R` (Win%) | Check `2022–24` Net `R` (Win%, PF) | Check 95% Day-Boot CI | Bonf Lower (`5%/12`) | Check Yrs > 0 | 2025 Holdout Net `R` | Gate 1 Pass |
|---|---|---:|---:|---:|---|---:|---:|---:|---|
| `ATR_1_2` | `PB` (Pattern Break) | 79 / 52 / 17 | `-0.0798R` (34.2%) | `+0.0056R` (34.6%, PF 1.008) | `[-0.3608, +0.4112]` | `-0.4978` | `1/3` | `+0.0045R` | **FAIL** |
| `ATR_1_2` | `PBP` (Ceiling Test) | 178 / 103 / 29 | `-0.2477R` (27.0%) | `-0.0652R` (32.0%, PF 0.905) | `[-0.3410, +0.2070]` | `-0.4492` | `1/3` | `-0.0880R` | **FAIL** |
| `ATR_1_2` | `PBC` (Combi) | 107 / 34 / 11 | `-0.0664R` (34.6%) | `-0.1423R` (29.4%, PF 0.803) | `[-0.5839, +0.2992]` | `-0.7484` | `1/3` | `-0.4771R` | **FAIL** |
| `ATR_1_2` | `PR` (Pullback Rev) | 2,260 / 1,055 / 331 | `-0.1238R` (31.2%) | `-0.0311R` (33.7%, PF 0.954) | `[-0.1114, +0.0501]` | `-0.1480` | `0/3` | `+0.0891R` | **FAIL** |
| `ATR_1_2` | `BFF` (Break for Failure) | 630 / 306 / 99 | `-0.0947R` (32.5%) | `-0.0274R` (33.3%, PF 0.960) | `[-0.1912, +0.1300]` | `-0.2733` | `1/3` | `+0.2802R` | **FAIL** |
| `ATR_1_2` | `ALL_VOLMAN` | 2,633 / 1,277 / 407 | `-0.1264R` (31.2%) | `-0.0313R` (33.6%, PF 0.954) | `[-0.1079, +0.0535]` | `-0.1458` | `1/3` | `+0.0396R` | **FAIL** |
| `STRUCT_1_2` | `PB` (Pattern Break) | 78 / 52 / 16 | `+0.0767R` (39.7%) | `-0.0632R` (30.8%, PF 0.901) | `[-0.3869, +0.3049]` | `-0.5458` | `1/3` | `-0.1095R` | **FAIL** |
| `STRUCT_1_2` | `PBP` (Ceiling Test) | 176 / 102 / 28 | `-0.2234R` (29.5%) | `-0.0677R` (32.4%, PF 0.901) | `[-0.3305, +0.2041]` | `-0.4738` | `2/3` | `-0.1949R` | **FAIL** |
| `STRUCT_1_2` | `PBC` (Combi) | 105 / 34 / 11 | `+0.0469R` (40.0%) | `-0.2382R` (26.5%, PF 0.681) | `[-0.6567, +0.1896]` | `-0.7588` | `1/3` | `-0.5596R` | **FAIL** |
| `STRUCT_1_2` | `PR` (Pullback Rev) | 2,145 / 1,009 / 322 | `-0.1508R` (31.0%) | `+0.0148R` (35.9%, PF 1.023) | `[-0.0735, +0.1036]` | `-0.1002` | `2/3` | `+0.1119R` | **FAIL** |
| `STRUCT_1_2` | `BFF` (Break for Failure) | 650 / 308 / 98 | `-0.1585R` (30.5%) | `-0.0402R` (33.8%, PF 0.940) | `[-0.2015, +0.1194]` | `-0.2645` | `0/3` | `+0.4383R` | **FAIL** |
| `STRUCT_1_2` | `ALL_VOLMAN` | 2,516 / 1,226 / 386 | `-0.1437R` (31.3%) | `-0.0031R` (35.0%, PF 0.995) | `[-0.0846, +0.0812]` | `-0.1055` | `1/3` | `+0.1083R` | **FAIL** |

---

## 2. Plain-Language Findings & Audit Notes

1. **Right on the random-walk line minus spread:** Across `~4,000` non-overlapping pooled trades over 10 years (`ALL_VOLMAN`), win rates sat right at **`31.2%–35.0%`** (compared to `33.3%` pure coin-flip expectation for a `1:2` bracket), producing `-0.13R` to `-0.14R` in `2016–2021` and `-0.03R` to `0.00R` in `2022–2024`.
2. **Pre-breakout buildup (`PB` / `PBC`) did not hold out of sample:** Even the two setups that showed slight positive expectancy in `2016–2021` with structural stops (`PB +0.0767R`, `PBC +0.0469R`) flipped negative in both Check (`-0.0632R`, `-0.2382R`) and 2025 Holdout (`-0.1095R`, `-0.5596R`).
3. **Break for Failure (`BFF`) note:** `BFF` showed positive 2025 Holdout (`+0.28R` / `+0.44R`, `n = 98`), **but lost money across both the 6-year Build (`-0.095R` / `-0.159R`, `n = 630–650`) and 3-year Check (`-0.027R` / `-0.040R`, `n = 306–308`)**, confirming it is not a consistent edge.
4. **Audit note on `+/-60m` random control:** For trend-following setups (`PB`, `PBP`, `PR`), a `+/-60m` random control that preserves the trade's direction places half of its random entries *before* the impulse rally that created `dom == +1`, giving the random control an artificial `+0.09R` to `+0.40R` tailwind (and a `-0.17R` to `-0.21R` headwind on `BFF`). This does **not** affect any verdict here because **10 of 12 variants were negative against zero (`< 0.00R`) in Check**, and **all 12 of 12 had 95% and Bonferroni confidence intervals well below zero**.
5. **No look-ahead red flags:** All win rates (`26.5%–40.0%`) and profit factors (`0.68–1.02`) sit strictly within random-walk expectations.
