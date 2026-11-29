# Data audit, 27 Nov 2026 (owner: "make sure no inherent data issue")

Scripts: `data_audit_v1.py` (-> `.out`), `wick_flag_v1.py`, `spy_clean_wicks_v1.py`, `spx_quote_audit_v1.py` (train2 ~/mm/gex, -> `.out`, `_days.csv`).

| Source | Result |
|---|---|
| hf_spy_stock_1m.parquet (SPY 1m, 2016 - Jan 2026) | **Bad highs / lows** on ~320 minutes, ~140 days 2020-26 (none 2018-19); closes fine (98.7% within 1c of moomoo, 0 shifted days). Do not use its wicks. |
| moomoo SPY 1m (2018-11 - 2026-11) | 0 duplicates / NaN / OHLC errors, 2,014 full days, no missing minutes. 33 bad-print wicks on 25 days (wick > 0.4%, > 8x day median range, no neighbour follow-through), now clamped by `spy_clean_wicks_v1.clean`. Real news spikes (9 Apr 2025 13:18) are kept. Timestamps: time_key = bar end confirmed (shift 0 matches 98.7%, +-1 11%). Note: no half days in the file. |
| Teach-back data | rebuilt v2 (moomoo) -> v3 (+ clamp); 0 future bars; stored candles = moomoo; calls unchanged except t009 (buy -> hold, from v1). |
| Live Replay data | 0 future bars; stored candles = moomoo; 124 stored candles had a bad wick clamped (backup `live_replay_src_bak_wicks_20261127`); per-second bid / ask: 144,000 s, 0 crossed, 0 empty, 0 reversing spikes, median spread $0.03. |
| Replay Desk 1 (hf source, finished) | 0 future bars; 11 of 120 moments showed a bad-wick day on the decision day / day before; the owner's result is 60% without them vs 61% with. Left as is. |
| SPX/SPXW quotes (friend_spx, 898 days 2023-04-03 .. 2026-10-29) | 0 crossed quotes; every day has same-day SPXW; ATM call / put pair present every minute except half days (13:15 close), 2025-10-22 13:44-13:55 (feed gap, 12 min), 2025-04-09 (13 min) and 2026-08-25 (11 min one-sided). Implied-SPX reversing spikes only 7-10 Apr 2025 (real volatility). SPX left the +-5% strike band on 7-9 Apr 2025 (band too narrow those days: skip minutes with no ATM strike). Two days carry quotes outside 09:30-16:00 (2025-07-24 from 09:29, 2025-11-03 08:01-17:00): filter to regular hours. ATM spread % of mid: 2.4 (2023) -> 1.4 (2026). |

Rules from here: candles and anything using 1-minute highs / lows come from moomoo 1m passed through `spy_clean_wicks_v1.clean`; option tests
skip minutes without a two-sided ATM pair and stay inside 09:30-16:00. Earlier tests that used hf 1-minute highs / lows (wick, range, stop rules)
touched the bad minutes on ~140 of ~2,500 days; close-only tests are unaffected.

## Backtests rerun on clean data (27 Nov 2026 late; `make_spy_1m_clean_v1.py` -> `D:\0dte\market_data\hf_spy_stock_1m_clean.parquet`,
348 minutes on 165 days repaired, opens / closes / volumes identical; reruns in `rerun_clean_20261127\`)
| Test (uses 1-minute highs / lows) | Before | Clean data | Verdict |
|---|---|---|---|
| Replay Desk 120: NEW0 / daily-band splits | 1h 看底 buys 6/7 +0.36% etc. | identical | unchanged |
| Timeframe lead-lag (train2) | 0/12; best 5m>15m 60 min 56% / +1.5 bp, confirm 51% / +0.9 | 0/12; 55.7% / +1.49, 50.5% / +0.79 | FAIL unchanged |
| Open / close 30-min screen: NEW0, VWAP, candles, OR5, OR15, R30, day range | all FAIL | all FAIL, means move in the 4th decimal | unchanged |
| SPX v3 books on real SPX quotes | A -2.2%, B -3.4%, C -1.0%, D -0.7% (-$120), R -3.2% | A, B, C, R identical; D -0.4% (+$920) | no book passes (unchanged) |
| Owner trades chart tags | 441 trades | 0 tag cells differ | unchanged |
| Antigravity YTC (Beggs) / Volman 5m | 0/12 and 0/12 Gate 1 | 0/12 and 0/12; e.g. ALL_VOLMAN build -0.144R -> -0.141R | unchanged |
Close-only tests (Bollinger, RSI, MACD, EMA, volume, dip-buy daily work, option-quote signals) did not read the bad highs / lows.
From now on, backtests read `hf_spy_stock_1m_clean.parquet` (or moomoo 1m through `spy_clean_wicks_v1.clean`).
