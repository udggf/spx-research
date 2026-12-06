# DESIGN 6 Dec 2026: the shared quote-path table for the entry / hold / exit modules (a data build; no result is judged here)

Owner, 6 Dec: split the short-term work into entry (type, timing, direction), hold (before and after entry) and exit, and blend what passes into v2.
Every module is judged in option money at real bid / ask, so one table serves them all: for every signal, the same-day option book minute by minute.

- Signals (side and decision minute tm, END-labelled SPY bar): the plain push (no fitting) 2016 - Nov 2018 (`v33_out/v33c5_trades.csv`), 2019-2020
  (`v33_out/v33p2_trades.csv`), 2022-2023 (`v33_out/v33s0_baseline_trades.csv`); and v2's (N6) walk-forward trades 2022-2023 (`n6_out/n6_gate_trades_v1.csv`).
  Calendar 2021 and anything from 2 Dec 2025 are not read. Quotes exist only on days with a same-day SPY expiry (Mon / Wed / Fri before Nov 2022, daily after).
- Book: OPRA `cbbo-1m` same-day expiry (`~/mm/in/opra_0dte`), the book at the END of each minute (`ts_recv`). Strikes: the one nearest SPY's close at tm and its
  two neighbours, for the signal's right (call for up, put for down). For k = 0..60 minutes after tm (to 15:59): the last book of that contract at or before tm + k,
  at most 3 minutes old; bid, ask. SPY's close at each minute beside it.
- Output: train2 `~/mm/ag_work/qpath/qpath_v1.parquet` (signal, k, strike offset, bid, ask, spy) and `qpath_signals_v1.csv`.
- Use: entry timing (buy at minute k after the signal), hold horizon (sell at minute h), exits (rules read along the path, decisions only from data up to each
  minute). Each module test gets its own prereg and audit; nothing is chosen from this table without one.

## Amendment 1 (6 Dec 2026, after the table review and the module-1 review; `qpath_build_train2_v2.py`, output `qpath_v2.parquet`)
Every minute to the session's last book (15:59, or 12:59 on a 13:00 close, from the day's last bar); each row carries the book's age (minutes, up to 15; -1 = no book)
and flags (no ask, crossed, valid), so a missing book is never booked as a zero bid; strikes need a quote with an ask > 0 in the 3 minutes up to the signal; ts_recv
asserted on whole minutes and no duplicate book per minute; no 2021 file opened; 2016-2018 bars filtered and de-duplicated; SPY carried forward within the day; a
reason is written for every signal without a strike; a side-signed moneyness column. Known limit: the signals were thinned by v2's own exit (no new signal while a
trade is open); a different exit is read on the same signal list.
