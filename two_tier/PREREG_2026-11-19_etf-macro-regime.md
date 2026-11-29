# Pre-Registration: Low-Turnover ETF & Macro-Regime Strategies (`2018-2023`)

- **Date:** 2026-11-19 (AEST)
- **Script:** `D:\0dte\two_tier\ml\etf_macro_regime.py`
- **Log:** `D:\0dte\two_tier\ml\etf_macro_regime.log`
- **Data Lock:** Strictly `2018-01-01 .. 2023-12-31` (`2016-2017` used only for `SMA200` / `rv20` warm-up; `2024-2025` NEVER read). Zero new downloads.
- **Reuse Disclosure:** `2022-2023` SPY has been seen in earlier batches; any PASS here must be confirmed via live forward paper tracking (or a single owner-approved holdout opening).
- **Cash Account / `$2,000` Constraints:** Long-only ETFs + Cash (`FedFunds`), zero leverage, zero shorting, zero multi-leg option fees. Execution at next-session `09:30 ET` open; cost = `0.5 bp` RT per dollar traded (also stress-tested at `2.0 bp` RT).
- **Dividend Hygiene:** `SPY` returns are 100% dividend-adjusted via `spy_dividends.csv`; `GLD` and `SVXY` pay zero dividends; uninvested cash earns daily `FedFunds / 252`.

## Pre-Registered Strategies (4 Total)
1. **`M1_VOL_MANAGED_SPY` (Moreira & Muir, JF 2017):** Weekly Friday close rebalance (exec Monday open). `w_spy = clip(0.12 / rv20, 0.20, 1.00)`, remainder in `FedFunds` cash.
2. **`M2_VIX_TERM_SPY` (VIX Term Structure Contango Filter):** Daily close check (exec next open) with 2-day confirmation hysteresis. `100% SPY` when `VIX / VIX3M < 1.00`, `100% Cash` when `>= 1.00`.
3. **`M3_TREND_VOL_ROTATION` (`SPY / GLD / Cash` Macro Rotation):** Weekly Friday close rebalance (exec Monday open). `100% SPY` if `SPY > SMA200` and `VIX / VIX3M < 1.00`; else `50% GLD / 50% Cash` if `GLD > SMA200`; else `100% Cash`.
4. **`M4_VIX_CONTANGO_SVXY` (Low-Turnover VRP via `-0.5x` `SVXY`, strictly `2018-04-01 .. 2023-12-31` post-Volmageddon):** Daily close check (exec next open). `25% SVXY / 75% Cash` when `VIX / VIX3M < 0.92` AND `VIX < 25.0`; else `100% Cash`.

## Pass Bar (`2018-2021` Discovery -> `2022-2023` Validation)
Benchmarked directly against **Buy-and-Hold `SPY` (dividend-adjusted)**:
1. Discovery (`2018-2021`): Net Sharpe `>= SPY Sharpe - 0.05` (with MaxDD cut by `>= 35%`, OR strictly `> SPY Sharpe`), AND excess return over `FedFunds` has month-clustered `t >= 2.00`.
2. Validation (`2022-2023`): Net Sharpe **strictly `> SPY Sharpe`** AND `MaxDD < SPY MaxDD`.
3. Full-sample (`2018-2023`): Positive CAGR in both eras AND `MaxDD < 20%` (`< $400` on `$2,000` paper account).

## Results (Executed 2026-11-19 ~00:01 AEST, Runtime 108.6s)

**VERDICT: `0 / 4` PASS.**

> **Data Hygiene Note on `M4_VIX_CONTANGO_SVXY`:** The `+75.3%` return and `38.4%` vol in `2018` are a **1-for-4 reverse-split artifact** (`2018-09-18`) in the unadjusted `svxy_stock_1m` file. Excluding `2018`, `M4` returned `2019: +5.7%`, `2020: -0.9%`, `2021: +3.2%`, `2022: -2.7%`, `2023: +15.6%` (Discovery `2019-2021` avg ~`+2.7%/yr`, still FAIL).

```text
Low-Turnover ETF & Macro-Regime Strategies (2018-2023, 2024+ LOCKED) | $2,000 Paper Account | 0.5bp RT ETF Cost
BENCHMARK SPY B&H (div-adj): Disc(18-21) CAGR +17.5% Vol 19.0% Sh +0.89 DD 32.1% | Val(22-23) CAGR +1.6% Vol 19.6% Sh +0.01 DD 26.3% | Full CAGR +12.0% Sh +0.59 DD 32.1% ($2k->$3934)

=== M1_VOL_MANAGED_SPY -> FAIL ===
  Disc(18-21): CAGR +11.0% Vol 12.4% Sharpe +0.81 (t_ex=+1.58) MaxDD 17.9% (SPY Sh +0.89 DD 32.1%)
  Val (22-23): CAGR +2.8% Vol 12.3% Sharpe +0.01 (t_ex=+0.02) MaxDD 16.7% (SPY Sh +0.01 DD 26.3%)
  Full(18-23): CAGR +8.2% Vol 12.4% Sharpe +0.55 MaxDD 17.9% | $2k -> $3205 | turn 1.3x/yr | 2bp-cost Sh +0.55
  By year: 2018:-4.4%  2019:+24.2%  2020:+4.9%  2021:+21.9%  2022:-12.4%  2023:+20.6%

=== M2_VIX_TERM_SPY -> FAIL ===
  Disc(18-21): CAGR +14.9% Vol 14.2% Sharpe +0.97 (t_ex=+1.96) MaxDD 14.1% (SPY Sh +0.89 DD 32.1%)
  Val (22-23): CAGR -3.6% Vol 18.7% Sharpe -0.28 (t_ex=-0.40) MaxDD 30.6% (SPY Sh +0.01 DD 26.3%)
  Full(18-23): CAGR +8.4% Vol 15.8% Sharpe +0.47 MaxDD 30.6% | $2k -> $3239 | turn 2.7x/yr | 2bp-cost Sh +0.47
  By year: 2018:-8.1%  2019:+22.4%  2020:+20.5%  2021:+28.6%  2022:-26.1%  2023:+25.9%

=== M3_TREND_VOL_ROTATION -> FAIL ===
  Disc(18-21): CAGR +9.5% Vol 13.6% Sharpe +0.65 (t_ex=+1.46) MaxDD 16.1% (SPY Sh +0.89 DD 32.1%)
  Val (22-23): CAGR -2.1% Vol 10.5% Sharpe -0.46 (t_ex=-0.57) MaxDD 19.5% (SPY Sh +0.01 DD 26.3%)
  Full(18-23): CAGR +5.5% Vol 12.7% Sharpe +0.34 MaxDD 19.5% | $2k -> $2757 | turn 4.6x/yr | 2bp-cost Sh +0.34
  By year: 2018:-0.1%  2019:+13.7%  2020:-1.7%  2021:+28.6%  2022:-16.2%  2023:+14.5%

=== M4_VIX_CONTANGO_SVXY -> FAIL ===
  Disc(18-21): CAGR +18.6% Vol 38.4% Sharpe +0.55 (t_ex=+1.04) MaxDD 6.2% (SPY Sh +0.97 DD 32.1%)
  Val (22-23): CAGR +6.1% Vol 5.3% Sharpe +0.52 (t_ex=+0.71) MaxDD 6.1% (SPY Sh +0.01 DD 26.3%)
  Full(18-23): CAGR +14.1% Vol 31.2% Sharpe +0.47 MaxDD 6.3% | $2k -> $4266 | turn 3.1x/yr | 2bp-cost Sh +0.47
  By year: 2018:+75.3%  2019:+5.7%  2020:-0.9%  2021:+3.2%  2022:-2.7%  2023:+15.6%

OVERALL PASSED: none (0 of 4)
```

