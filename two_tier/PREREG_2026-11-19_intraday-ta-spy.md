# Pre-registration: Intraday Technical Indicators Directly on SPY (15m / 1h, No Options)

**Pre-registered:** 2026-11-19 ~19:06 AEST (before computing ANY signal return or P&L).  
**Owner Approval:** Explicitly requested/approved on 2026-11-19 ("All recommendation taken" -> Recommendation `1`). Paper-only (`USD 2,000` capital benchmark).

## 1. Motivation & Scope
- Earlier checks on SPY price alone tested **daily** `RSI(14) < 30` (`n = 14` episodes), **daily** 1-bar `IBS`, fixed `VWAP` distance, and **`1m`** band reversals — whereas `build_ta.py`'s `15m / 1h` RSI, Stochastics, and trend features were only ever fed into decaying 0DTE/weekly **option** models.
- Here we test **textbook `15m` and `1h` technical setups directly on SPY price** (`no options`), comparing fixed `60m` holds against dynamic price/VWAP/oscillator exits with `0.50%` risk stops.

## 2. Data & Strict Split
- **Source:** `D:\0dte\two_tier\ml\spy_stock_to2023.parquet` (`< 2024-01-01` asserted on load), regular sessions (`09:30–15:59 ET`), full sessions only (`>= 380` 1-minute bars), bar-start `America/New_York` stamps. Warm-up bars from `2016–2017` initialize `RSI(14)`, `Slow Stoch(14,3,3)`, and `EMA(50)`.
- **Splits:**
  - **Discovery:** `2018-01-01 .. 2021-12-31`
  - **Validation:** `2022-01-01 .. 2023-12-31`
  - **2024–2025 SPY remains LOCKED and untouched.**
- **Execution & Costs (Strict Causal Simulation):**
  - Regular-session completed buckets aligned from `09:30 ET` (`15m`: ending `09:45 .. 15:45`; `1h`: ending `10:30, 11:30, 12:30, 13:30, 14:30`).
  - Decision evaluated on completed bar ending at `m` (`10:00 <= m <= 15:00 ET`); entry fills at **bar `m` 1-minute `open`** (no same-bar lookahead).
  - At most **1 open position at a time** (non-overlapping trades); all open positions flatten at `15:55 ET` (`open` of minute `955`). Therefore **no trade ever spans an overnight cash dividend**.
  - Intra-bar `0.50%` stop checked conservatively on every 1-minute bar high/low (`gap through stop` fills at `min(bar_open, stop_px)` for longs, `max(bar_open, stop_px)` for shorts).
  - **Costs:** Primary hurdle **`2.0 bp` round-trip** (representative MES execution: `0.25 pt/side` + `$1.24` RT at ES `4,000–5,000`). Direct SPY share spread (`0.5 bp` RT, ~`1c` in/out at `$400`) reported beside for `$2,000` cash-equity context.

## 3. Pre-Registered Setups (`M = 8`) & Power Screen
- All parameters use **standard textbook defaults** (Wilder `RSI(14)` `alpha=1/14`, Slow `Stoch(14,3,3)` `%K/%D` SMA smoothing, `EMA(50)`).
- Power calculation performed on **non-overlapping trigger counts ONLY (zero return peeking)** against unconditional `60m` SPY bar SD (`33.5 bp`, conservative `35 bp` for dynamic holds) at a plausible `4.0 bp` (`~0.114–0.119 SD`) gross intraday edge:
  - `M = 8` family two-sided 5% Bonferroni discovery bar: **`t >= 2.75`** -> minimum run power bar **`expected t >= 3.05`** (`bar + 0.3`).
  - **Screened OUT before testing (`expected t < 3.05`):** `60m StochCross(<20/>80)` (`N_disc = 374`, `exp_t = 2.31`), `60m EMA50+Stoch` (`N_disc = 330`, `exp_t = 2.17`), `60m RSI_VWAP` (`N_disc = 428`, `exp_t = 2.43`), `60m Stoch_K50` (`N_disc = 286`, `exp_t = 1.99`), `EMA50+RSI<40/>60` (`N_disc = 8 / 3`).

| ID | TF | Setup & Signal | Exit Rule | Discovery `N` | Expected `t` (`@ 4 bp`) |
|---|---|---|---|---:|---:|
| `T1` | `15m` | **RSI(14) Reversion:** `RSI < 30` Long, `RSI > 70` Short | Fixed `60m` (`4` bars) or `15:55` | `1,174` | **`4.09`** |
| `T2` | `15m` | **RSI(14) Reversion + VWAP Exit:** `RSI < 30` Long, `> 70` Short | Bar closes across session `VWAP`, `0.50%` stop, or `15:55` | `882` | **`3.39`** (`@35bp`) |
| `T3` | `15m` | **Slow Stoch(14,3,3) Cross:** `%K` crosses above `%D` w/ `%K < 20` Long; below `%D` w/ `%K > 80` Short | Fixed `60m` (`4` bars) or `15:55` | `1,451` | **`4.55`** |
| `T4` | `15m` | **Slow Stoch(14,3,3) Cross + Neutral Exit:** same entry | `%K >= 50` (Long) / `%K <= 50` (Short), `0.50%` stop, or `15:55` | `1,041` | **`3.69`** (`@35bp`) |
| `T5` | `15m` | **Trend Pullback (`EMA50 + Stoch`):** `C > EMA50 & %K < 30` Long; `C < EMA50 & %K > 70` Short | Fixed `60m` (`4` bars) or `15:55` | `710` | **`3.18`** |
| `T6` | `15m` | **VWAP + RSI Momentum:** `C > VWAP & RSI > 60` Long; `C < VWAP & RSI < 40` Short | Bar closes back across `VWAP`, `0.50%` stop, or `15:55` | `1,570` | **`4.74`** (`@35bp`) |
| `T7` | `60m` | **RSI(14) Reversion:** `RSI < 30` Long, `RSI > 70` Short | Fixed `60m` (`1` bar) or `15:55` | `848` | **`3.48`** |
| `T8` | `60m` | **VWAP + RSI Momentum:** `C > VWAP & RSI > 60` Long; `C < VWAP & RSI < 40` Short | Bar closes back across `VWAP`, `0.50%` stop, or `15:55` | `809` | **`3.25`** (`@35bp`) |

## 4. PASS / FAIL Criteria
All four required (`t` computed with Liang-Zeger **day-clustered SEs**):
1. **Discovery (`2018–2021`):** Gross mean `> 0` with day-clustered **`t >= 2.75`**;
2. **Validation (`2022–2023`):** Gross mean `> 0` with day-clustered **`t >= 1.50`**;
3. **Stability:** Positive gross mean in **both halves (`2018–2020`, `2021–2023`)** and **>= 4 of 6 years (`2018..2023`)**;
4. **Cost survival:** Validation **net mean after `2.0 bp` RT > `0.0 bp`** (i.e., gross validation mean `> +2.0 bp`).

Otherwise **FAIL**; no post-hoc parameter tuning on `2018–2023` afterward. Diagnostic splits (`Long vs Short`, `VIX_prev >= 14 vs < 14`, year-by-year gross bp, SPY `0.5 bp` share return vs MES `2.0 bp`) are printed beside for interpretation only.

## Results (run 2026-11-19 ~19:06 AEST, `ml/intraday_ta_spy.py`, `ml/intraday_ta_spy.log`)

**VERDICT: 0 of 8 PASS** (all 8 failed the pre-registered Discovery `2018–2021` `t >= 2.75` bar; no post-hoc variants will be run on `2018–2023`).

```
Intraday TA Directly on SPY (2018-2021 Discovery, 2022-2023 Validation; 2024+ locked). Day-clustered t.
=== T1: 15m RSI(14) <30/>70 -> Fixed 60m hold ===
  DISC (2018-21): n=1174 ( 489d) | gross=-0.77bp (t=-0.85) | win=46.8% | net_MES=-2.77bp
  VAL  (2022-23): n= 593 ( 248d) | gross=-1.35bp (t=-1.04) | win=43.8% | net_MES=-3.35bp | net_SPY=-1.85bp
  HALVES 18-20 / 21-23: -1.02bp / -0.91bp | YEARS +: 2/6 -> 2018 -1.2; 2019 +0.1; 2020 -2.2; 2021 +0.0; 2022 -1.5; 2023 -1.1
  BESIDE: long n=686 -0.38bp | short n=1081 -1.34bp | val VIX>=14 n=530 -1.16bp, VIX<14 n=63 -2.95bp | exits={'TIME': 1692, 'EOD': 75}
  CHECKS [disc t>=2.75: False, val t>=1.5: False, halves&4/6yr: False, val_net>0: False] -> FAIL
=== T2: 15m RSI(14) <30/>70 -> Dynamic VWAP cross / 0.5% stop ===
  DISC (2018-21): n= 939 ( 489d) | gross=-1.28bp (t=-1.08) | win=54.1% | net_MES=-3.28bp
  VAL  (2022-23): n= 459 ( 248d) | gross=-1.99bp (t=-1.12) | win=50.3% | net_MES=-3.99bp | net_SPY=-2.49bp
  HALVES 18-20 / 21-23: -1.10bp / -1.96bp | YEARS +: 1/6 -> 2018 -2.8; 2019 -1.0; 2020 +0.3; 2021 -1.9; 2022 -1.1; 2023 -3.1
  BESIDE: long n=648 -1.52bp | short n=750 -1.51bp | val VIX>=14 n=409 -1.71bp, VIX<14 n=50 -4.29bp | exits={'DYN': 773, 'STOP': 367, 'EOD': 258}
  CHECKS [disc t>=2.75: False, val t>=1.5: False, halves&4/6yr: False, val_net>0: False] -> FAIL
=== T3: 15m Slow Stoch(14,3,3) Cross <20/>80 -> Fixed 60m hold ===
  DISC (2018-21): n=1451 ( 819d) | gross=-0.94bp (t=-1.26) | win=46.9% | net_MES=-2.94bp
  VAL  (2022-23): n= 748 ( 424d) | gross=+0.50bp (t=+0.39) | win=47.6% | net_MES=-1.50bp | net_SPY=-0.00bp
  HALVES 18-20 / 21-23: -1.08bp / +0.15bp | YEARS +: 1/6 -> 2018 -2.3; 2019 -0.3; 2020 -0.5; 2021 -0.6; 2022 -0.3; 2023 +1.3
  BESIDE: long n=800 -0.21bp | short n=1399 -0.59bp | val VIX>=14 n=658 +0.40bp, VIX<14 n=90 +1.21bp | exits={'TIME': 2092, 'EOD': 107}
  CHECKS [disc t>=2.75: False, val t>=1.5: False, halves&4/6yr: False, val_net>0: False] -> FAIL
=== T4: 15m Slow Stoch(14,3,3) Cross <20/>80 -> Dynamic K=50 / 0.5% stop ===
  DISC (2018-21): n=1078 ( 819d) | gross=-2.32bp (t=-2.00) | win=51.4% | net_MES=-4.32bp
  VAL  (2022-23): n= 573 ( 424d) | gross=+0.20bp (t=+0.10) | win=50.4% | net_MES=-1.80bp | net_SPY=-0.30bp
  HALVES 18-20 / 21-23: -3.02bp / +0.10bp | YEARS +: 2/6 -> 2018 -3.2; 2019 +0.5; 2020 -5.9; 2021 -0.1; 2022 -2.4; 2023 +3.3
  BESIDE: long n=686 -1.52bp | short n=965 -1.40bp | val VIX>=14 n=515 -0.04bp, VIX<14 n=58 +2.25bp | exits={'DYN': 786, 'STOP': 457, 'EOD': 408}
  CHECKS [disc t>=2.75: False, val t>=1.5: False, halves&4/6yr: False, val_net>0: False] -> FAIL
=== T5: 15m EMA(50) Trend + Stoch <30/>70 -> Fixed 60m hold ===
  DISC (2018-21): n= 710 ( 481d) | gross=+1.22bp (t=+0.91) | win=51.3% | net_MES=-0.78bp
  VAL  (2022-23): n= 345 ( 242d) | gross=+4.75bp (t=+2.29) | win=54.2% | net_MES=+2.75bp | net_SPY=+4.25bp
  HALVES 18-20 / 21-23: +1.35bp / +3.46bp | YEARS +: 6/6 -> 2018 +1.9; 2019 +0.5; 2020 +1.6; 2021 +0.8; 2022 +7.3; 2023 +2.3
  BESIDE: long n=535 +0.96bp | short n=520 +3.84bp | val VIX>=14 n=309 +5.35bp, VIX<14 n=36 -0.43bp | exits={'TIME': 986, 'EOD': 69}
  CHECKS [disc t>=2.75: False, val t>=1.5: True, halves&4/6yr: True, val_net>0: True] -> FAIL
=== T6: 15m VWAP + RSI(>60/<40) Mom -> Dynamic VWAP stop / 0.5% stop ===
  DISC (2018-21): n=1597 ( 920d) | gross=+1.46bp (t=+1.37) | win=33.3% | net_MES=-0.54bp
  VAL  (2022-23): n= 867 ( 475d) | gross=-0.68bp (t=-0.44) | win=34.7% | net_MES=-2.68bp | net_SPY=-1.18bp
  HALVES 18-20 / 21-23: +1.09bp / +0.33bp | YEARS +: 3/6 -> 2018 +5.0; 2019 -1.2; 2020 -0.5; 2021 +2.7; 2022 -1.4; 2023 +0.1
  BESIDE: long n=1363 +2.10bp | short n=1101 -1.02bp | val VIX>=14 n=762 -0.80bp, VIX<14 n=105 +0.22bp | exits={'DYN': 1450, 'EOD': 734, 'STOP': 280}
  CHECKS [disc t>=2.75: False, val t>=1.5: False, halves&4/6yr: False, val_net>0: False] -> FAIL
=== T7: 60m RSI(14) <30/>70 -> Fixed 60m hold ===
  DISC (2018-21): n= 848 ( 268d) | gross=+0.08bp (t=+0.08) | win=46.5% | net_MES=-1.92bp
  VAL  (2022-23): n= 388 ( 138d) | gross=+5.46bp (t=+3.19) | win=50.5% | net_MES=+3.46bp | net_SPY=+4.96bp
  HALVES 18-20 / 21-23: -0.34bp / +4.09bp | YEARS +: 5/6 -> 2018 -2.9; 2019 +0.8; 2020 +1.5; 2021 +1.4; 2022 +9.4; 2023 +1.9
  BESIDE: long n=411 +5.33bp | short n=825 -0.01bp | val VIX>=14 n=329 +6.89bp, VIX<14 n=59 -2.52bp | exits={'TIME': 1236}
  CHECKS [disc t>=2.75: False, val t>=1.5: True, halves&4/6yr: False, val_net>0: True] -> FAIL
=== T8: 60m VWAP + RSI(>60/<40) Mom -> Dynamic VWAP stop / 0.5% stop ===
  DISC (2018-21): n= 828 ( 675d) | gross=+2.02bp (t=+1.26) | win=38.9% | net_MES=+0.02bp
  VAL  (2022-23): n= 424 ( 323d) | gross=-4.00bp (t=-1.81) | win=37.0% | net_MES=-6.00bp | net_SPY=-4.50bp
  HALVES 18-20 / 21-23: +2.42bp / -2.49bp | YEARS +: 3/6 -> 2018 +5.9; 2019 -1.0; 2020 +2.4; 2021 +0.7; 2022 -5.1; 2023 -2.8
  BESIDE: long n=777 +0.08bp | short n=475 -0.19bp | val VIX>=14 n=377 -4.60bp, VIX<14 n=47 +0.87bp | exits={'EOD': 522, 'DYN': 489, 'STOP': 241}
  CHECKS [disc t>=2.75: False, val t>=1.5: False, halves&4/6yr: False, val_net>0: False] -> FAIL
```

Diagnostic takeaways (for interpretation / future fresh-data pre-registration only, NOT second chances on `2018–2023`):
- Pure `15m` mean-reversion oscillators (`T1–T4`, both RSI and Slow Stoch) lost money before costs across `2018–2021` (`-0.77` to `-2.32 bp`) and failed validation; dynamic exits did not rescue `15m` oscillators.
- `15m EMA(50) + Slow Stoch <30/>70` (`T5`) and `60m RSI(14) <30/>70` (`T7`) both showed genuine `2022–2023` net-of-cost strength (`T5: +4.75 bp gross, t=+2.29, 6/6 yrs +`; `T7: +5.46 bp gross, t=+3.19, long side +5.33 bp vs short -0.01 bp`), but neither cleared Discovery `t >= 2.75` (`+0.91` and `+0.08` in `2018–2021`) and therefore remain **FAIL** on `2018–2023`.

