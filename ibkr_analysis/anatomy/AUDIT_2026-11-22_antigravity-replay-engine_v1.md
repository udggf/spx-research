# Claude's audit of Antigravity's minute replay engine (Task A3), 22 Nov 2026
Folder audited (read-only): `D:\0dte\ibkr_analysis\anatomy\antigravity_replay\`. Verdict: **PASS - the engine can be used.**

## What was checked
1. **Not circular.**
   - The engine computes every trade itself from raw prices: `engine.py` + `policies.py` + `market_data.py`, with signals built in
     `input_interface.py`.
   - The v2.1 reference blotters are read ONLY by `run_calibration.py:41-44, 262-266`, for the comparison. So "8/8 matched, 0.00000 bp"
     is a real reproduction, not a copy.
2. **Fill and cost rules match the agreed spec.**
   - Market-on-close = official close (`engine.py:7`, `market_data.py:123`).
   - Next open = 1-minute 09:30 open, the daily file only on half-days (`market_data.py:190`).
   - Forward dividend factor using dividends paid by day t only (`market_data.py:141-146`).
   - Commission $0.009 a share, slippage $0.01 on market / stop legs, 1-cent trade-through limits (`engine.py:597-622`).
   - Borrow 0.30% a year per calendar night (`engine.py:33, 479`).
   - Half-days as one synthetic session bar from the daily file (`engine.py:640-644`).
   - Bad-open days: 20, not Claude's 25. Its rule also requires the real open to differ by > 2 cents (`market_data.py:203`): consistent.
3. **Intraday 1-minute stops (the genuinely new part), recomputed independently from raw panel minutes for 6 stop exits** of the
   B BASE 1-ATR run:
   - 2 overnight gaps (2016-06-16, 2017-03-27) correctly filled at the 09:30 open below the stop.
   - 4 intraday stops at the exact first-touch minute.
   - One apparent 5-minute difference (2016-10-28 trade) was Claude's check using the ROUNDED stop 210.03. The exact stop is 210.0250;
     the 14:09 low was 210.0300 (not touched) and 14:14's low 209.96 was the first touch. The engine was right.
4. **MAE / MFE:** recomputed for 2 trades from 1-minute lows / highs after entry: identical (-0.354% / +1.029%; -1.187% / +0.897%).

## Not independently re-run here (accepted from Antigravity's report, spot-checkable later)
- The 16 look-ahead reruns.
- The full 9-layer trace files (trace_*_9layer_v1.csv).

## Next
The engine waits for the minute input matrix (Claude is building it) through `ParquetMinuteMatrixProvider` and
`MINUTE_MATRIX_COLUMNS_v1.md`.
