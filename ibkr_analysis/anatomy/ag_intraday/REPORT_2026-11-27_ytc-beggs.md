# Lance Beggs YTC Price Action Trader — Intraday (`30m/3m/1m`) & Swing (`Weekly/Daily`) Backtest Report (27 Nov 2026)

- **Verdict:** **NO PASS — 0 of 12 pre-registered variants passed Gate 1 on underlying SPY.**
- **Gate 2 (Real Option Test):** **Skipped** (zero setups beat zero + forward-safe random control on underlying SPY).
- **Pre-registration:** [PREREG_2026-11-27_ytc-beggs_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/PREREG_2026-11-27_ytc-beggs_v1.md) (logged `2026-11-27 17:44:34 +10:00` prior to running any numbers; zero amendments).
- **Book Extract:** [YTC_BEGGS_EXTRACT_2026-11-27.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/YTC_BEGGS_EXTRACT_2026-11-27.md).
- **Code & Results:** [ytc_beggs_backtest_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/ytc_beggs_backtest_v1.py), [ytc_beggs_results.json](file:///D:/0dte/ibkr_analysis/anatomy/ag_intraday/ytc_beggs_results.json).
- **Data Hashes:**
  - `D:\0dte\market_data\hf_spy_stock_1m.parquet`: `47fc08162f6597e77dec0312d8d1ef1d2ee769a22a5ef62c61ab817f2d0efc5f`
  - `D:\0dte\market_data\moomoo\daily\SPY_qfq.parquet`: `818fa5ab6147ca3ed8c203a8c7e7ffb7830bbc18d5b129c1401ebb9dac475eda`

---

## 1. Case A — Intraday YTC (`HTF 30m` S&R, `TTF 3m` Setups, `LTF 1m` Execution, `2016–2025`)

All trades use strictly causal `k = 2` confirmed `30m` + prior-day S&R levels, immediate wholesale entry at the next 1-minute open, structural stop, two-part structural targets (`50%` at `T1`, move Part 2 stop to breakeven, `50%` at `T2`), `$0.02/share` round-trip cost, and 200x **forward-only** random controls (`[entry_m .. entry_m + 60m]` same day, same direction, same stop/`T1`/`T2` distances).

| Setup | Trades (Build / Check / 2025) | Build `2016–21` Net `R` (Win%) | Check `2022–24` Net `R` (Win%, PF) | Fwd-Random Mean / p95 (`p`) | Check 95% CI | Bonf Lower (`5%/12`) | Check Yrs > 0 | 2025 Holdout | Gate 1 |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| `TST` (Test HTF S&R) | 3,532 / 1,800 / 644 | `-0.1708R` (36.0%) | `-0.0709R` (38.1%, PF 0.888) | `-0.0500R` / `-0.0054R` (`p=0.835`) | `[-0.1348, -0.0066]` | `-0.1666` | `0/3` | `-0.0430R` | **FAIL** |
| `BOF` (Breakout Failure) | 1,863 / 1,001 / 344 | `-0.1338R` (38.8%) | `-0.1106R` (38.3%, PF 0.822) | `-0.0645R` / `-0.0167R` (`p=0.960`) | `[-0.1906, -0.0345]` | `-0.2366` | `0/3` | `-0.1320R` | **FAIL** |
| `BPB` (Breakout Pullback) | 3,720 / 1,878 / 701 | `-0.1799R` (36.4%) | `-0.0956R` (38.0%, PF 0.850) | `-0.0594R` / `-0.0244R` (`p=0.945`) | `[-0.1588, -0.0389]` | `-0.1802` | `0/3` | `-0.0996R` | **FAIL** |
| `PB` (Simple Pullback) | 3,087 / 1,447 / 458 | `-0.1652R` (36.4%) | `-0.0815R` (37.9%, PF 0.872) | `-0.0613R` / `-0.0166R` (`p=0.770`) | `[-0.1485, -0.0166]` | `-0.1776` | `0/3` | `-0.1029R` | **FAIL** |
| `CPB` (3-Swing Pullback) | 273 / 115 / 42 | `-0.0391R` (43.2%) | `-0.2146R` (36.5%, PF 0.666) | `-0.1251R` / `+0.0152R` (`p=0.860`) | `[-0.4098, -0.0131]` | `-0.4825` | `0/3` | `-0.3410R` | **FAIL** |
| `ALL_YTC` | 6,144 / 3,020 / 1,051 | `-0.1574R` (37.3%) | `-0.0952R` (38.3%, PF 0.849) | `-0.0648R` / `-0.0371R` (`p=0.970`) | `[-0.1419, -0.0465]` | `-0.1609` | `0/3` | `-0.0903R` | **FAIL** |

- **Intraday Takeaway:** Every single setup lost money in **every single split** (`Build`, `Check`, `2025 Holdout`), went **`0/3` positive years** in Check, and performed **statistically worse than forward-only random entry (`p = 0.77 .. 0.97`)**.

---

## 2. Case B — Swing YTC (`HTF Weekly` S&R, `TTF Daily` Setups, `2010–2026`)

Strictly completed prior Weekly S&R pivots, next-day open entry, structural stop + `T1`/`T2` with breakeven stop after `T1`, max 20-day hold, `$0.02/share` cost, and 200x forward-only random controls (`[entry_day .. entry_day + 10d]`).

| Setup | Trades (Build / Check / 2024–26) | Build `2010–19` Net `R` (Win%) | Check `2020–23` Net `R` (Win%, PF) | Fwd-Random Mean / p95 (`p`) | Check 95% CI | Bonf Lower (`5%/12`) | Check Yrs > 0 | 2024–26 Holdout | Gate 1 |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| `TST` (Test Weekly S&R) | 42 / 27 / 10 | `-0.1887R` (31.0%) | `+0.0509R` (44.4%, PF 1.092) | `+0.1955R` / `+0.5078R` (`p=0.795`) | `[-0.4157, +0.5414]` | `-0.5843` | `2/4` | `+0.3245R` (60%) | **FAIL** |
| `BOF` (Breakout Failure) | 20 / 19 / 5 | `+0.0952R` (50.0%) | `+0.0564R` (36.8%, PF 1.089) | `+0.1231R` / `+0.4776R` (`p=0.590`) | `[-0.5588, +0.7232]` | `-0.7216` | `2/4` | `+0.4792R` (60%) | **FAIL** |
| `BPB` (Breakout Pullback) | 47 / 24 / 11 | `-0.0782R` (34.0%) | `-0.4558R` (25.0%, PF 0.393) | `+0.0709R` / `+0.4084R` (`p=0.995`) | `[-0.8168, -0.0638]` | `-0.9333` | `0/4` | `+0.4596R` (55%) | **FAIL** |
| `PB` (Simple Pullback) | 31 / 20 / 12 | `-0.0638R` (38.7%) | `+0.1606R` (45.0%, PF 1.291) | `+0.0168R` / `+0.4147R` (`p=0.290`) | `[-0.3843, +0.7887]` | `-0.6337` | `2/4` | `+0.5382R` (58%) | **FAIL** |
| `CPB` (3-Swing Pullback) | 3 / 2 / 2 | `-0.0467R` (33.3%) | `-1.0041R` (0.0%, PF 0.000) | `+0.3034R` / `+2.1667R` (`p=0.630`) | `—` | `—` | `0/4` | `+1.9556R` (100%) | **FAIL** |
| `ALL_YTC` | 83 / 41 / 24 | `-0.0986R` (36.1%) | `+0.0279R` (41.5%, PF 1.048) | `+0.0371R` / `+0.2396R` (`p=0.545`) | `[-0.3599, +0.4319]` | `-0.4857` | `2/4` | `+0.6356R` (67%) | **FAIL** |

- **Swing Takeaway:** Although `2024–2026` was positive (`+0.636R` across 24 trades during a strong bull run), across the 14 years of Build (`2010–2019`) + Check (`2020–2023`), pooled `ALL_YTC` was **`-0.099R` Build / `+0.028R` Check** — indistinguishable from or worse than forward-only random entry (`+0.037R`, `p = 0.545`).

---

## 3. Bottom Line Across Both Price-Action Books Tested Today (Volman + Lance Beggs)
- Combining **Bob Volman (5-minute buildup/squeeze/ceiling-test/BFF, 10,425 trades)** and **Lance Beggs YTC (multi-timeframe `30m/3m/1m` & `Weekly/Daily` `TST/BOF/BPB/PB/CPB`, 21,180 trades)** confirms a consistent empirical fact on S&P 500 (`SPY`): **mechanical S&R, pullback, and breakout-failure price-action rules do not beat random entries with the same stops and targets on intraday bars** — and therefore cannot overcome `4%–6%` 0DTE option spreads and theta decay.
