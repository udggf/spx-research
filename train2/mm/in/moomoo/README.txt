MOOMOO PRICE HISTORY PACKAGE (owner 26 Nov 2026: "take what you can take and package")
Source: moomoo OpenAPI through the owner's OpenD (read-only quote context), script D:\0dte\gex_live\moomoo_history_pull_v1.py.
Uses 20 of the account's 100 history tickers per 30 days.

TICKERS (20): SPY QQQ IWM DIA | AAPL MSFT GOOGL AMZN NVDA META TSLA | TLT HYG GLD | SMH XLF XLK XLE | VXX UVXY

FILES
  1m\<T>\<YYYY-MM>.parquet   1-minute bars, UNADJUSTED prices, EXTENDED hours (04:00-20:00 New York), from 20 Nov 2018 (the first minute
                             data moomoo has) to 25 Nov 2026. Columns: code, name, time_key (New York time, stamped at the bar's END),
                             open, close, high, low, pe_ratio, turnover_rate, volume, turnover, change_rate, last_close.
  daily\<T>_none.parquet     daily bars from 2010, unadjusted
  daily\<T>_qfq.parquet      daily bars from 2010, forward-adjusted for splits and dividends
  manifest.csv               every file with its row count, size and sha256 (written at the end of the pull)
  pull.log                   what was downloaded and when

NOTES
  - Regular hours = time_key 09:31 .. 16:00 (each minute bar is stamped at its END: extended hours start at 04:01, regular at 09:31,
    the last regular bar is 16:00). Check the stamp convention against our other minute files before joining them.
  - Option history is NOT here: moomoo has no expired contracts and no past open interest / implied volatility. Dealer gamma (GEX) going
    forward comes from D:\0dte\gex_live (live recorder); past GEX for SPY Nov 2025 - Oct 2026 is on train2 ~/mm/gex (Databento).
  - Not a fresh sample for 2018-2025 (our SPY minute data covers those years); 30 Oct - 25 Nov 2026 is new for every ticker.
