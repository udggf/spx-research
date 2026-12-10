# PREREG 7 Dec 2026: JOLTS release shock, forward paper record (a LEAD, not a pass). Owner: "Go". NOT part of Trading Model V1.

## Why it is only a lead
- It comes from `PREREG_2026-12-07_carbon-idea-5-1000-releases_v1.md`, which FAILED as a whole (4 signals a year, same as non-release days). The JOLTS split was
  looked at after the result: 14 signals in 8.5 years (under 2 a year), SPY +69.5 bp to the close (t 2.07), 11 of 14 the right way. The two ISM releases: nothing.
- So this record is to see whether it repeats on new days. It costs nothing and takes no decision.

## Frozen rule (as tested)
- JOLTS release days at 10:00 New York, from the Bureau of Labor Statistics schedule (read 7 Dec 2026): 2027-01-05, 02-02, 03-09, 03-30, 05-04, 06-02, 06-29,
  08-03, 08-31, 10-05, 11-02, 12-01. The schedule can change; the list is re-read once a year and when a date is moved.
- At 10:05: r6 = SPY 10:05 / SPY 09:59 - 1. V = SPY volume of the five minutes 10:00-10:05. SIGNAL: |r6| >= 0.25% and V above the 80th percentile of the same
  five-minute volume on the previous 20 sessions. Side = sign of r6.
- Paper trade: SPY shares in the direction of the move, in at the 10:06 price, out at the 15:55 price. Full sessions only (no half days).
- Control, recorded the same way every day: the same reading on every session that is not a JOLTS day.

## Machinery
- train2 `~/fwdQ/fwd_jolts_recorder_v1.py`: Yahoo 1-minute SPY bars (bar-start labels: the 10:04 bar closes at 10:05), free. It keeps its own file of the
  daily five-minute volume so the 20-session history does not depend on Yahoo's short look-back. One row a session in `out/jolts/jolts_record.csv`.
- No option is recorded: the option leg would need paid quotes and is added only on the owner's yes to an amount.
- Known limit: Yahoo's volume is not the same feed as the test's; the rule ranks each day against its own previous 20 sessions on the same feed.
- Counts from 8 Dec 2026. First forward JOLTS day: 5 Jan 2027. First look: after 5 JOLTS signals or 24 months, whichever comes first, beside the control rows.

## Amendment 1 (review of the recorder, before it was installed)
- A row that holds only a note (a missing bar, short volume history) is retried on later runs instead of being final. The backfill reaches 29 days. The summary is written before the first signal. The 20 previous sessions are full sessions only (half days left out), as in the test. No look-ahead or bar-label error was found.

## Installed (7 Dec 2026, 01:40 UTC)
- train2 `~/fwdQ/fwd_jolts_recorder_v1.py`; cron at minute 28 of 21:00 and 22:00 UTC on weekdays and of 12:00 and 14:00 UTC daily (log `out/jolts/cron.log`).
- Backfill: 19 volume days (9 Nov - 4 Dec 2026), no rows; dry run clean. The first session with a full 20-session volume history is about 9 Dec, so 8 Dec will carry a note row, not a reading.
