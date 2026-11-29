# Pre-Registration: John Carter TTM Squeeze on SPY (`30m` & `D1`, `2018-2023`)

- **Date:** 2026-11-19 (AEST)
- **Script:** `D:\0dte\two_tier\ml\ttm_squeeze_spy.py`
- **Log:** `D:\0dte\two_tier\ml\ttm_squeeze_spy.log`
- **Data Lock:** Strictly `2018-01-01 .. 2023-12-31` (`spy_stock_to2023.parquet` + `spy_dividends.csv`). `2024-2025` NEVER touched.
- **Reuse Disclosure:** `2022-2023` SPY has been seen in prior batches; any PASS requires live forward paper confirmation.

## Indicator Definition (Standard TTM Squeeze, Zero Parameter Tuning)
- **Bollinger Bands:** `SMA(20) +/- 2.0 * STD(20)`
- **Keltner Channels:** `EMA(20) +/- 1.5 * ATR(20)` (SMA of True Range)
- **Squeeze ON:** `BB_upper < KC_upper` AND `BB_lower > KC_lower`
- **Squeeze FIRE:** `Squeeze_ON[t-1] == True` AND `Squeeze_ON[t] == False`
- **Direction Filter:** `sign(close[t] - EMA21[t])`

## Pre-Registered Tests (4 Total)
1. **`SQ_30M_DIR`:** Native `30m` RTH bars (`09:30..15:30 ET`). On Squeeze FIRE (entry at `t <= 13:30 ET` so full 2h hold stays intra-session), trade `sign(close - EMA21)` from next bar open `open(T)` to `open(T + 120m)`.
2. **`SQ_30M_SIZE`:** Does `30m` Squeeze FIRE predict larger subsequent `2h` absolute move `|ret_2h|` than non-fire bars? (Difference in mean `|ret_2h|`, week-clustered `t`).
3. **`SQ_D1_DIR`:** Daily SPY bars. On Squeeze FIRE at close `t`, trade `sign(close - EMA21)` from `open[t+1]` to `close[t+5]` (5 trading days, dividend-adjusted).
4. **`SQ_D1_SIZE`:** Does Daily Squeeze FIRE predict larger subsequent `5d` absolute move `|ret_5d|` than non-fire days?

## Pass Bar (`2018-2021` Discovery -> `2022-2023` Validation)
- Discovery (`2018-2021`): mean `> 0`, week-clustered `t >= 2.50`.
- Validation (`2022-2023`): mean `> 0`, week-clustered `t >= 1.50`.
- Stability (directional tests): positive in `>= 4 / 6` calendar years, net `> 0` after `0.5 bp` RT SPY ETF cost.

## Results (Executed 2026-11-19 ~22:35 AEST, Runtime 25.0s)

**VERDICT: `0 / 4` PASS.**

```text
TTM Squeeze on SPY (2018-2023, 2024+ LOCKED) | 30m eligible bars=11944 | D1 eligible days=1488

=== SQ_30M_DIR -> FAIL ===
  Disc(18-21): +5.23bp (t=+1.83, n=146) | Val(22-23): +5.50bp (t=+1.16, n=62) | Full: +5.31bp (t=+2.17, n=208, win=56.7%)
  Net SPY(-0.5bp): +4.81bp | pos_yrs=5/6 | 2018:+11.1(n=36) 2019:+8.1(n=42) 2020:-5.6(n=29) 2021:+4.7(n=39) 2022:+6.9(n=27) 2023:+4.4(n=35)
=== SQ_30M_SIZE (Extra Move Size vs Non-Fire baseline 29.7bp) -> FAIL ===
  Disc(18-21): -2.08bp (t=-0.94) | Val(22-23): -4.69bp (t=-1.45) | Full: -3.16bp (t=-1.72)

=== SQ_D1_DIR -> FAIL ===
  Disc(18-21): +nanbp (t=+nan, n=4) | Val(22-23): +nanbp (t=+nan, n=1) | Full: -84.50bp (t=-1.50, n=5, win=20.0%)
  Net SPY(-0.5bp): -85.00bp | pos_yrs=1/6 | 2018:-140.4(n=2) 2019:na(n=0) 2020:+48.1(n=1) 2021:-58.0(n=1) 2022:na(n=0) 2023:-131.9(n=1)
=== SQ_D1_SIZE (Extra Move Size vs Non-Fire baseline 180.6bp) -> FAIL ===
  Disc(18-21): -73.89bp (t=-1.39) | Val(22-23): -68.75bp (t=-6.53) | Full: -76.81bp (t=-1.78)

OVERALL PASSED: none (0 of 4)
```

