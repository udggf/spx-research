# Pre-Registration: SPY Flow Mechanisms Batch (2018-2023)

- **Date:** 2026-11-19 (AEST)
- **Author:** Antigravity (owner-approved batch of 3 academic/practitioner SPY flow mechanisms)
- **Script:** `D:\0dte\two_tier\ml\spy_flow_mechanisms.py`
- **Log:** `D:\0dte\two_tier\ml\spy_flow_mechanisms.log`
- **Data Lock Compliance:** Strictly `2018-01-01` through `2023-12-31`. `2024-2025` SPY stock & options and `2026+` HF data are NEVER read.
- **Reuse Disclosure:** `2022-2023` SPY has been seen in earlier SPY batches (`l1_direction_batch`, `intraday_ta_spy`, `ensemble_direction`). Any test passing here is NOT a clean OOS confirmation and must be validated via live forward paper tracking or a single pre-registered holdout opening.

## Data Inputs
1. `D:\0dte\two_tier\ml\spy_stock_to2023.parquet` (SPY 1m RTH bars, `2018-2023`, full sessions `>= 380` bars)
2. `D:\0dte\market_data\hf_gemini\batch3\spy_dividends.csv` (SSGA official SPY ex-dates & cash dividends, used to dividend-adjust all close-to-open returns)
3. `D:\0dte\market_data\hf_gemini\{spxl,tqqq,sqqq}_stock_1m_pre20251103.parquet` (filtered strictly `< 2024-01-01`, RTH dollar volume)
4. `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` (filtered strictly `< 2024-01-01`; `open_interest` on row `D` is known before open `D`, `implied_volatility` taken from `D-1`, standard assumed dealer sign: `+1` calls, `-1` puts, `dte <= 60`, `0.90*S0 < K < 1.10*S0`)
5. `D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv` (filtered strictly `< 2024-01-01`, `VIX_open_D - VIX_close_{D-1}`)

## Pre-Registered Tests (6 Total)

### Family 1: Overnight Drift & Inventory Risk (NY Fed; Lou, Polk & Skouras, JFE 2019)
- **F1A — Asymmetric Post-Selloff Overnight Reversal:** Go LONG SPY `16:00 ET -> next 09:30 ET` (div-adjusted) when today's RTH return (`09:30 open -> 16:00 close`) is `<= -50 bp`. Scored on BOTH standalone trade mean (`bp`) AND excess return over unconditional overnight drift (`b` from `ret_ov = a + b * I(rth <= -50bp)`).
- **F1B — Intraday-to-Overnight Reversal (`|RTH| >= 30 bp`):** Trade `-sign(rth_ret_today)` from `16:00 ET -> next 09:30 ET` (div-adjusted) on days where `|rth_ret_today| >= 30 bp`.

### Family 2: Dollar-Scaled Leveraged ETF (LETF) EOD Rebalancing (Barbon & Beckmeyer, SSRN 3925725)
- **LETF Rebalancing Demand Proxy:** At `15:30 ET`, compute `DV_ratio = rolling_20d_median((DV_spxl + DV_tqqq + DV_sqqq) / DV_spy)` using strictly past sessions (`t-20 .. t-1`), then `LETF_Demand_t = r_spy(prev_close_divadj -> 15:30) * DV_ratio`. Trigger days: `|LETF_Demand_t| >= rolling_60d_Q75(|LETF_Demand|)` (strictly past-only, min 20 obs).
- **F2A — LETF EOD Momentum (`15:30 -> 16:00 ET`):** Trade `sign(r_spy_prev_to_1530)` from `15:30` to `16:00 ET` on trigger days.
- **F2B — LETF Post-Rebalance Overnight Reversal (`16:00 -> next 09:30 ET`):** Trade `-sign(r_spy_prev_to_1530)` from `16:00 ET` to next `09:30 ET` open (div-adjusted) on trigger days.

### Family 3: Dealer Second-Order Greeks — Vanna & Charm Opening Flow Proxy
- At `09:30 ET` open (`S0`, `tau = (dte + (960-570)/1440)/365`, `iv` from `D-1`, `r=q=0`):
  - `Vanna_i = -phi(d1) * d2 / iv`, `NetVanna_0 = sum(cp_i * OI_i * 100 * S0 * Vanna_i)`.
  - `VannaHedgeFlow_0 = -NetVanna_0 * ((VIX_open_D - VIX_close_{D-1}) / 100)`.
  - `Charm_i = +phi(d1) * d2 / (2 * tau)`, `CharmHedgeFlow_0 = -sum(cp_i * OI_i * 100 * S0 * Charm_i * (1/365))`.
- **F3A — Dealer Vanna Opening Flow (`09:35 -> 10:30 ET`):** Trade `sign(VannaHedgeFlow_0)` from `09:35` to `10:30 ET` on days where `|VIX_open_D - VIX_close_{D-1}| >= 0.50` vol points.
- **F3B — Dealer Charm Intraday Drift (`09:35 -> 15:30 ET`):** Trade `sign(CharmHedgeFlow_0)` from `09:35` to `15:30 ET` on days where `|CharmHedgeFlow_0| >= rolling_60d_median(|CharmHedgeFlow|)` (strictly past-only).

## Pass Bar & Power Check
- **Split:** Discovery = `2018-2021`, Validation = `2022-2023`.
- **Inference:** Week-clustered (`ISO year-week`) standard errors and `t`-statistics.
- **Pass criteria (all 4 required):**
  1. Discovery (`2018-2021`): mean trade return `> 0` AND week-clustered `t >= 2.50` (for `F1A`, excess over unconditional overnight drift must ALSO have `t >= 2.50`).
  2. Validation (`2022-2023`): mean trade return `> 0` AND week-clustered `t >= 1.50`.
  3. Stability: positive mean in `>= 4 / 6` calendar years (`2018-2023`).
  4. Cost survival: full-sample (`2018-2023`) net mean `> 0` after `0.5 bp` RT SPY ETF cost (also report `2.0 bp` RT MES cost for reference).
- **Power check:** With `N = 200-700` Discovery trades and `40-80 bp` trade std, a genuine `10-15 bp` flow edge achieves expected `t ~ 2.8-4.0 >= 2.50 + 0.30`.

## Results (Executed 2026-11-19 ~22:06 AEST, Runtime 170.1s)

**VERDICT: `0 / 6` PASS.**

```text
SPY Flow Mechanisms Batch (2018-2023, 2024+ LOCKED) | full sessions=1493 (2018-01-02 .. 2023-12-29)
Options Vanna/Charm coverage: 99.8% (1490 days)
Baseline: Unconditional SPY Overnight (16:00->09:30, div-adj) | Disc +5.53bp (t=+1.99, n=995) | Val -1.52bp (t=-0.52, n=497) | Full +3.18bp (t=+1.52)

=== F1A_PostSelloff_Overnight -> FAIL ===
  Disc(18-21): +4.19bp (t=+0.59, n=191) | Val(22-23): -0.21bp (t=-0.03, n=141) | Full: +2.32bp (t=+0.46, n=332, win=53.3%)
  Net full: SPY(-0.5bp) +1.82bp | MES(-2.0bp) +0.32bp | pos_yrs=4/6 | Excess vs Always-Long OV: Disc -1.66bp (t=-0.23), Val +1.82bp (t=+0.23), Full -1.11bp (t=-0.21)
  By year: 2018:+10.3(n=54)  2019:+4.3(n=32)  2020:-2.4(n=65)  2021:+6.6(n=40)  2022:-5.6(n=90)  2023:+9.4(n=51)
=== F1B_IntradayToOvernight_Rev -> FAIL ===
  Disc(18-21): -0.94bp (t=-0.26, n=584) | Val(22-23): +2.97bp (t=+0.78, n=369) | Full: +0.57bp (t=+0.21, n=953, win=48.4%)
  Net full: SPY(-0.5bp) +0.07bp | MES(-2.0bp) -1.43bp | pos_yrs=3/6
  By year: 2018:+2.9(n=149)  2019:-0.2(n=112)  2020:-3.8(n=176)  2021:-2.0(n=147)  2022:+2.4(n=211)  2023:+3.7(n=158)
=== F2A_LETF_EOD_Mom_1530_1600 -> FAIL ===
  Disc(18-21): -3.47bp (t=-1.03, n=301) | Val(22-23): +4.44bp (t=+1.66, n=117) | Full: -1.25bp (t=-0.49, n=418, win=49.5%)
  Net full: SPY(-0.5bp) -1.75bp | MES(-2.0bp) -3.25bp | pos_yrs=3/6
  By year: 2018:+8.0(n=86)  2019:+0.4(n=62)  2020:-17.6(n=76)  2021:-5.4(n=77)  2022:+8.0(n=68)  2023:-0.4(n=49)
=== F2B_LETF_Overnight_Rev -> FAIL ===
  Disc(18-21): -8.59bp (t=-1.15, n=301) | Val(22-23): -0.66bp (t=-0.09, n=117) | Full: -6.37bp (t=-1.11, n=418, win=49.3%)
  Net full: SPY(-0.5bp) -6.87bp | MES(-2.0bp) -8.37bp | pos_yrs=3/6
  By year: 2018:+3.7(n=86)  2019:+6.2(n=62)  2020:-40.7(n=76)  2021:-2.6(n=77)  2022:+2.1(n=68)  2023:-4.5(n=49)
=== F3A_Vanna_OpenFlow_935_1030 -> FAIL ===
  Disc(18-21): +4.94bp (t=+2.13, n=367) | Val(22-23): +0.07bp (t=+0.02, n=156) | Full: +3.49bp (t=+1.73, n=523, win=50.5%)
  Net full: SPY(-0.5bp) +2.99bp | MES(-2.0bp) +1.49bp | pos_yrs=5/6
  By year: 2018:+2.7(n=82)  2019:+5.7(n=54)  2020:+5.5(n=126)  2021:+5.6(n=105)  2022:-4.6(n=101)  2023:+8.6(n=55)
=== F3B_Charm_Drift_935_1530 -> FAIL ===
  Disc(18-21): +3.11bp (t=+0.87, n=530) | Val(22-23): +1.58bp (t=+0.26, n=253) | Full: +2.62bp (t=+0.84, n=783, win=54.3%)
  Net full: SPY(-0.5bp) +2.12bp | MES(-2.0bp) +0.62bp | pos_yrs=4/6
  By year: 2018:-8.3(n=128)  2019:+8.3(n=131)  2020:+4.7(n=135)  2021:+7.3(n=136)  2022:-2.0(n=125)  2023:+5.1(n=128)

OVERALL PASSED: none (0 of 6)
```

