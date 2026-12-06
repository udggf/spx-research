# PREREG 7 Dec 2026: month-end rebalancing lead, forward paper record (NOT part of Trading Model V1). Overnight grant ("everything go if not tested").

## Why forward, not a backtest
- The month-end line (SPY month-to-date return minus TLT month-to-date return >= 3 points -> SPY close T -> close T+1 +26.5 bp, 59 cases 2010-25, 68% up,
  t 2.21) was an information line in `PREREG_2026-12-06_quarter-end-rebalance_v1.md`: it has been seen, so its only honest test is forward.

## Frozen rule
- At a month's last session T: SPY month-to-date return minus TLT month-to-date return (closes, from the previous month's last close) >= 3 points -> signal.
  Headline: SPY close T -> close T+1. Recorded beside it: the SPX (and SPY) call expiring the next session, bought at the 16:01 ask on T, exits 09:36, 10:30,
  12:00 and 15:55 on T+1. Quarter ends that qualify are recorded here too (they overlap the quarter-end record; stated).
- Machinery: `~/fwdQ/fwd_me_recorder_v1.py` (copy of the quarter-end recorder; only the signal period, threshold, folder and summary differ; same spend ledger and
  limits). About 4-6 signals a year in rising markets. Counts from the month ending 31 Dec 2026.
- Review: after 12 forward signals or on the owner's request. A forward record is information; nothing joins Model V1 without the owner's word.
- Live 7 Dec 2026 00:40 AEST: cron 12:23 and 14:23 UTC daily. Parity: the recorder's signals from Yahoo closes (1 Jul 2024 - 19 Nov 2025) are 31 Oct 2024,
  29 Nov 2024, 31 Dec 2024, 30 May 2025, 31 Jul 2025, equal to the backtest's (moomoo closes); nothing after 19 Nov 2025 printed. Dry run clean.
