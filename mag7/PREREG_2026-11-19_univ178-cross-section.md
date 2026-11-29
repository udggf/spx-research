# Pre-Registration: 178-Stock Daily Cross-Sectional Reversal & Momentum (`2016-2023`)

- **Date:** 2026-11-19 (AEST)
- **Download Script:** `D:\0dte\mag7\ml\fetch_univ178_daily.py` -> `D:\0dte\mag7\data\univ178_daily_2015_2023.parquet` (owner-approved, Yahoo Finance public chart API, strictly `2015-01-01 .. 2023-12-31`, `2024+` NOT downloaded).
- **Test Script:** `D:\0dte\mag7\ml\univ178_cross_section.py`
- **Log:** `D:\0dte\mag7\ml\univ178_cross_section.log`
- **Universe:** `D:\0dte\mag7\data\universe_200.csv` (178 liquid US stocks). Because selection uses 2022 options liquidity, all strategies are **dollar-neutral Long-Short (Top 20% minus Bottom 20%)**, and Validation (`2022-2023`) is contemporaneous.

## Pre-Registered Signals (4 Dollar-Neutral Portfolios)
All returns computed on split- and dividend-adjusted prices (`adjclose` close-to-close, plus `open->close` check on `XS_REV1D` to rule out closing-auction bounce artifacts). Portfolio return = `0.5 * (mean(Long_Q5) - mean(Short_Q1))` per period (return on gross capital = `1.0x` long + `1.0x` short, or equivalently `mean(Long) - mean(Short)` on `\$1` long / `\$1` short; we report `0.5*(L - S)` i.e. per-dollar-deployed basis).
Transaction cost: **`2.0 bp` RT per side** (`2.0 bp` per full rebalance of `0.5*(L-S)`, scaled by actual portfolio turnover; also report gross).

1. **`XS_REV1D`:** Rank by `-ret_1d` at close `t`; hold `t -> t+1` (daily rebalance). Also report `open[t+1] -> close[t+1]` execution check.
2. **`XS_REV5D`:** Rank by `-ret_5d` every Friday close; hold 5 trading days (weekly rebalance).
3. **`XS_VOLREV5D`:** Rank by `-ret_5d / rv20` every Friday close; hold 5 trading days (weekly rebalance).
4. **`XS_MOM12_1`:** Rank by `ret_{t-252 .. t-21}` at month-end close; hold 1 month (monthly rebalance).

## Pass Bar (`2016-2021` Discovery -> `2022-2023` Validation)
- Discovery (`2016-2021`): net L-S mean `> 0`, month-clustered `t >= 2.50`.
- Validation (`2022-2023`): net L-S mean `> 0`, month-clustered `t >= 1.50`.
- Positive net L-S return in **both `2022` and `2023`**.

## Results (Executed 2026-11-19 ~22:35 AEST, Fetch 19.7s + Test 13.5s)

**VERDICT: `0 / 4` PASS.** (`177/178` tickers fetched; `CORZ` unavailable on Yahoo; `7.17 MB`, `2015-01-02 .. 2023-12-29`).

```text
178-Stock Daily Cross-Sectional L-S (2016-2023, 2024+ LOCKED) | tickers=177 | dates=2015-01-02..2023-12-29
Basis: 0.5*(Top20% - Bot20%) equal-weight | Cost: 2.0 bp RT * turnover | Month-clustered t-stats

=== XS_REV1D (daily C->C) -> FAIL ===
  Disc(16-21, n=1511): gross +3.02bp (t=+1.35) | NET +1.51bp (t=+0.67, Sharpe +0.27)
  Val (22-23, n=500): gross -10.00bp (t=-2.27) | NET -11.51bp (t=-2.62, Sharpe -1.62) | 2022:-16.9 2023:-6.0
  Full(16-23, n=2011): gross -0.21bp | NET -1.72bp (t=-0.83) | avg_turn=0.76
  Net by year (bp/period): 2016:+2.5 2017:+2.8 2018:+22.9 2019:-3.8 2020:-15.2 2021:+0.1 2022:-16.9 2023:-6.0

=== XS_REV1D_OC (open->close check) -> CHECK ===
  Disc(16-21, n=1511): gross +4.89bp (t=+2.68) | NET +3.38bp (t=+1.86, Sharpe +0.71)
  Val (22-23, n=500): gross -9.23bp (t=-1.87) | NET -10.74bp (t=-2.17, Sharpe -1.73) | 2022:-21.9 2023:+0.5
  Full(16-23, n=2011): gross +1.38bp | NET -0.13bp (t=-0.07) | avg_turn=0.76
  Net by year (bp/period): 2016:-1.0 2017:+0.7 2018:+14.4 2019:-0.4 2020:+0.8 2021:+5.8 2022:-21.9 2023:+0.5

=== XS_REV5D (weekly Fri) -> FAIL ===
  Disc(16-21, n=313): gross -7.51bp (t=-0.53) | NET -8.99bp (t=-0.63, Sharpe -0.26)
  Val (22-23, n=103): gross +7.48bp (t=+0.28) | NET +5.97bp (t=+0.23, Sharpe +0.19) | 2022:+23.4 2023:-11.8
  Full(16-23, n=416): gross -3.80bp | NET -5.28bp (t=-0.42) | avg_turn=0.74
  Net by year (bp/period): 2016:-17.9 2017:-32.7 2018:+45.8 2019:+4.5 2020:+17.0 2021:-71.1 2022:+23.4 2023:-11.8

=== XS_VOLREV5D (weekly Fri) -> FAIL ===
  Disc(16-21, n=313): gross +3.20bp (t=+0.26) | NET +1.63bp (t=+0.13, Sharpe +0.05)
  Val (22-23, n=103): gross +10.52bp (t=+0.59) | NET +8.95bp (t=+0.50, Sharpe +0.38) | 2022:+14.5 2023:+3.3
  Full(16-23, n=416): gross +5.01bp | NET +3.44bp (t=+0.33) | avg_turn=0.78
  Net by year (bp/period): 2016:+1.0 2017:-25.8 2018:+59.4 2019:+4.3 2020:+21.1 2021:-50.5 2022:+14.5 2023:+3.3

=== XS_MOM12_1 (monthly) -> FAIL ===
  Disc(16-21, n=72): gross +118.16bp (t=+1.97) | NET +117.73bp (t=+1.97, Sharpe +0.80)
  Val (22-23, n=23): gross -4.92bp (t=-0.03) | NET -5.34bp (t=-0.04, Sharpe -0.03) | 2022:+12.4 2023:-24.7
  Full(16-23, n=95): gross +88.36bp | NET +87.93bp (t=+1.51) | avg_turn=0.22
  Net by year (bp/period): 2016:-99.2 2017:+183.2 2018:+132.1 2019:+116.7 2020:+399.5 2021:-26.0 2022:+12.4 2023:-24.7

OVERALL PASSED (4 main tests): none (0 of 4)
```

