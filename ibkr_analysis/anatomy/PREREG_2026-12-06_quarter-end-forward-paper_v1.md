# PREREG 6 Dec 2026: quarter-end rebalancing lead, forward paper record (frozen after a PASS; owner: "if they hold, freeze them"). NOT part of Trading Model V1.

## Frozen rule
- At a quarter's last session T: SPY quarter-to-date return minus TLT quarter-to-date return (closes, from the previous quarter's last close) >= 5 percentage points
  -> signal. Measure SPY close T -> close T+1 (headline, as in the test) and record the SPX call expiring the next session, bought at the 16:01 ask on T, with exits at
  09:36, 10:30, 12:00 and 15:55 on T+1 (information; the 2022-25 option results were weak).
- Machinery: `~/fwdQ/fwd_qe_recorder_v1.py` (copy of the setup-1 recorder: same option books, ledger and limits; signal from Yahoo daily closes of SPY and TLT).
  About 2-3 signals a year (half of quarter ends qualify in rising markets). Counts from the quarter ending 31 Dec 2026.
- Review: after 8 forward signals (about 3 years) or on the owner's request. It joins Model V1 only if its forward option record is positive.
- Live 6 Dec 2026: cron 12:13 and 14:13 UTC daily; parity check: its signals from Yahoo closes (24 Dec 2024 window on) are 31 Dec 2024, 30 Jun 2025, 30 Sep 2025,
  equal to the backtest's (nothing printed after 19 Nov 2025). Dry run clean.
