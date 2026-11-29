# moomoo 1-minute and daily history (pulled 26-27 Nov 2026)

- **Source:** moomoo OpenD, the `request_history_kline` quote API only. No trade context was opened.
- **Finished:** 2026-11-26 17:23 UTC.
- **Files:** 1,980 files, ~1.26 GB. `manifest.csv` lists each file's rows, bytes and sha256.
- **Layout:**
  - `1m/<TICKER>/<YYYY-MM>.parquet`
  - `daily/`

## Time stamp (checked 27 Nov 2026)
`time_key` is the **end** of the bar, in **New York local time**, with no time zone attached. For example, `09:31:00` is the
09:30-09:31 bar. To start-stamp it:

    t = pd.to_datetime(time_key).dt.tz_localize("America/New_York").dt.tz_convert("UTC") - pd.Timedelta(minutes=1)

Check against `D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet` (start-stamped, UTC). SPY, months 2019-03, 2022-07 and
2025-06, 09:30-16:00 ET, 23,790 minutes:

| | Close within 1 cent | Volume correlation |
|---|---|---|
| shifted back 1 minute | 98.5% | 0.954 |
| not shifted | 9.5% | 0.403 |

- Prices match the reference unadjusted series.
- Extended hours are included: the first bar of a day has `time_key` 04:01.

## Copies
train2 `~/mm/in/moomoo` (copied 27 Nov 2026).
