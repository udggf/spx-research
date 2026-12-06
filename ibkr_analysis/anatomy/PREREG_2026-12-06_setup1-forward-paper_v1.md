# PREREG 6 Dec 2026: setup 1 forward paper record (owner: "do it, so 6 signal only ok")

Written before the first counted signal day. Paper only; no order is ever placed.

## Frozen rule
- Signal day D: SPY closes lower three days in a row ending on D, and D opened at least 0.5 x the standard deviation of the 20 daily returns before D below the
  previous close (dividend-adjusted daily bars, the F1 tracker's file `~/fwdD/data/SPY_daily_current.csv`).
- HEADLINE trade: the SPXW call expiring on the next session X, at the money by put-call parity, bought at the 16:01 New York ask on D, sold at the 10:30 bid on X
  (first row within 3 minutes); $2.60 a contract round trip; missing / NaN / <= 0 bid = $0. Also recorded beside it: exits 09:36, 12:00, 15:55; the SPY book.
- Why 10:30: in the 2022-2025 test (`PREREG_2026-12-06_setup1-overnight-call_v1.md`) the 15:55 exit failed (+7.9%) and the 10:30 exit made +48% (76% winners), but
  10:30 was picked after seeing every exit. That is why it is judged only on new days.

## Machinery
- `~/fwdQ/fwd_s1_recorder_v1.py` (copy of the reviewed F1 recorder; only the signal, folder `out/s1` and the summary changed). Cron 12:03 and 14:03 UTC daily (after
  the next session's quotes are published). Paid quotes come from the existing ledger (US$1.00 for the life of all forward records, US$0.05 a run, US$0.01 a
  request; each trade costs about a fifth of a cent). Results: `~/fwdQ/out/s1/s1_record.csv`, `s1_summary.json`.
- Signal check before going live: the recorder's signal days for 2025 (7 Apr, 1 Aug, 25 Sep) equal the scoreboard backtest's. Disclosure: that check also printed
  setup-1 signal DATES inside the reserved year (Dec 2025 - Nov 2026); no price, quote or outcome of those days was computed or shown.

## Counting and review
- Counted: signal days from 7 Dec 2026. About 6 a year are expected, so a first look after 10 trades (about 18 months), unless the owner asks sooner.
- Judged then on the headline: mean > 0 and at least 6 of 10 winners for "keep"; mean < 0 closes it. Nothing is changed in between.
