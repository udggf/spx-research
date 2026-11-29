# Forward paper: dip-buy v1.1, v1.2 and the SPY / QQQ / DIA book (filed 25 Nov 2026 ~00:00 AEST, before the first forward session)

**Owner, 25 Nov 2026 (after the morning summary): "Yes all accept"** to:
1. paper-trade v1.2 beside v1.1;
2. paper-trade SPY + QQQ + DIA, one account, one position at a time;
3. call position size. The summary's figure was 10% of the account in premium a trade (drops 15-23% in the 2016-25 backtest; 25% roughly doubled them), so the paper call plan uses 10%.

Research only: nothing is traded, no order is placed, no broker or key is used.

## Rules (frozen; any change is a new version with its own file)
- **v1.1 (SPY):** buy at the close when the 2-day RSI (Wilder) of today + yesterday < 35 and the adjusted close > SMA200, unless the close broke two or more of the EMA 20 / 60 / 120 / 250 that day. Sell at the first later close > SMA5. One position at a time, no buy on an exit day.
- **v1.2 (SPY):** v1.1, also skipping a signal if an EMA20 or EMA60 rejection happened on the signal day or the 5 trading days before. A rejection = previous close below the EMA, the high reached it, the body (open and close) stayed at or below it.
- **3-ETF book:** v1.1 signals on SPY, QQQ and DIA, one position at a time across the three, 100% of the account. If several signal on the same day, take the lowest 2-day RSI sum. A market is never re-bought on its own exit day.
- **Prices:** Yahoo Finance free daily chart data (OHLCV + dividends), appended to the project files `~/mm/betf_out/{SPY,QQQ,DIA}_daily.csv` (to 23 Nov 2026), dividend-adjusted as in Part AA. Overlapping days are checked against the files and differences logged. $0.009 a share round trip.
- **Call plan (SPY v1.1 and v1.2 entries):**
  - Contract: first expiry at least 21 calendar days out (SPY lists daily expiries; the plan uses the first weekday on or after entry + 21 days); strike = 0.99 x close rounded to the nearest $1.
  - Size: 10% of a $10,000 paper account in premium (whole contracts).
  - **No free real-time option quote is available** (Yahoo's option endpoint returns 401, CBOE's 403). The tracker therefore records the contract and a Black-Scholes premium estimate with VIX / 100 as volatility and a 4% rate, labelled "estimate, not a quote".
  - Real call results are priced later from actual quotes (owner's broker records or a paid quote file, owner's choice). The share-based books are the official record.

## What counts
- **Forward = trades ENTERED on or after the session of Tue 24 Nov 2026** (the first session after tonight's tests, which used data to 23 Nov).
- Earlier trades in the history only set the starting state and are not scored.
- **Review:** a status line is written after every session. A first comparison of v1.2 against v1.1 and of the 3-ETF book against SPY v1.1 is made once each book has at least 15 forward trades, or on 25 Feb 2027 (three months), whichever is later. Until then no rule is changed and no result is called.
- **Fixed reading at the review:**
  - v1.2 replaces v1.1 if, on the same forward days, its total return is higher and its worst trade is no worse.
  - The 3-ETF book is adopted if its total return beats SPY v1.1's with a largest drop no more than 1.25 x SPY v1.1's.
  - Fewer than 15 trades in a book -> "not enough trades yet".

## Runs
`train2:~/fwdD/fwd_dipbuy_tracker_v1.py`, cron after the US close (21:25, 22:25, 23:25 UTC on weekdays). It acts once a session, after
16:05 ET, on a completed session. Outputs in `~/fwdD/out/`:
- `paper_daily.csv`: per session and book, the action and position;
- `paper_trades.csv`;
- `paper_calls.csv`;
- `paper_summary.json`;
- `fwd.log`.

It does not touch `~/fwdB` (the earlier session's v1.0 tracker).

## Sizing note (2026-11-25 10:24 AEST, owner "Go" to "decide the paper call size now"): unchanged at 10%, no change to the running tracker
- **Why 10%:**
  - Over 2014-25 the growth-maximising share for dip-buy calls was about 32% of the account, but about 0% in 2014-19 and well above 50% in 2020-25 (Parts AH, AN).
  - "What changed in 2020" found no measure known in advance that tells those periods apart.
  - So the paper size stays low enough to survive a 2014-19-like run (10% a trade: largest drop 15-30% in the backtests).
- If the stock-replacement calls (`PREREG_2026-11-25_stock-replacement-calls_v1.md`) pass on SPY and SPX, their own size will be set in their result. They use less leverage per dollar, so a larger share would carry similar risk.
