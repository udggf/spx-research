# PREREG 7 Dec 2026: Exhaustion Close Reversal, forward paper record (frozen after a PASS). Part 3 of Trading Model V1 (owner, 7 Dec 2026: "Yes, add it to V1").

## Frozen rule (exactly `PREREG_2026-12-07_exhaustion-close-reversal_v1.md`)
- At 15:56 ET: SPY above its 200-day average (or VIX previous close > 28); IBS (to 15:56) <= 0.15; and (below the previous low and <= -0.75% on the day) or the lowest
  close of 7 sessions; no FOMC / CPI / jobs report the next session.
- SPY trade (headline for the rule): buy the 15:57 close; sell at the next 09:31 open if >= +0.35%, else at the 15:57 close of the first session whose 15:56 price is
  above the previous high or whose IBS > 0.75; at most 5 sessions.
- Options (recorded beside it, as Model V1's parts): SPX and SPY calls expiring the next session, 16:01 ask; exits 09:36, 10:30, 12:00, 15:55 next day.
## Machinery
- `~/fwdQ/fwd_ecr_recorder_v1.py` (copy of the setup-1 recorder; signal from Yahoo 1-minute regular-session bars of the day, Yahoo daily closes for the 200-day
  average and previous closes, ^VIX daily; macro veto from `~/mm/gex/cal/macro_2021_2026.json`). Counts from 7 Dec 2026. Review with Model V1 after 10 signals.
- Known limit: Yahoo 1-minute history covers only the last few days, so a parity check against the 2016-2025 backtest is not possible; the rule code is copied.
- Live 7 Dec 2026 (AEST): cron 21:18 / 22:18 UTC on weekdays (after the US close, while the day's 1-minute bars are in Yahoo's window) and 12:18 / 14:18 UTC daily
  (to price the next morning's exits). Dry run clean; no signal in the last 7 sessions.

## Amendment 1 (7 Dec 2026, before any signal was recorded): the event calendar ended in November 2026
- Found while reading the recorder for Amendment 2: `~/mm/gex/cal/macro_2021_2026.json` holds Fed dates to Nov 2027 but **no CPI or jobs date after Nov 2026**. From
  December the frozen veto would have fired on Fed days only, and the record could have paid for nights the rule excludes (first case: the eve of the 10 Dec CPI).
- Fix: `macro_fwd_add_v1.json` beside the recorder adds the BLS release dates of Dec 2026 - Dec 2027 (13 jobs reports, 13 CPI), read 7 Dec 2026 from
  bls.gov/schedule/news_release/empsit.htm and cpi.htm. The recorder reads both files. The old file is not changed (the backtests read it).
- Fail closed: a signal whose next session lies after the calendar's end (`CAL_END` = the earliest of the last CPI, jobs and Fed dates on file, now 2027-11-17) is not
  recorded and the log says so, until the file is extended.
- The Fed page (read 7 Dec 2026) lists 7 meetings for 2027 plus "Monetary Policy Strategy Meeting, November 16-17" and no December meeting. 17 Nov 2027 stays in the
  veto list (the stricter reading). Check the page again when the Fed confirms its late-2027 dates.
- Nothing was lost: the record was empty and the first counted day is 7 Dec. This restores the frozen rule; it does not change it.

## Amendment 2 (7 Dec 2026, owner: "Yes"): the two kinds of removed night are tagged beside the record, free, shares only
- What is tagged (cells exactly as tested in `PREREG_2026-12-07_exhaustion-close-removed-nights_v1.md`): the frozen IBS <= 0.15 and stretch (A or B) at 15:56, and
  (a) **calm downtrend**: SPY at or below its 200-day average AND yesterday's VIX close <= 28, no Fed / CPI / jobs day the next session;
  (b) **event eve**: the frozen regime, and the next session IS a Fed / CPI / jobs day.
- Trade measured: SPY shares, buy the 15:57 close, the frozen exit (next 09:30 open if >= +0.35%, else the 15:57 close of the first session whose 15:56 price is above the
  previous high or whose IBS > 0.75, at most 5 sessions), dividends added, one trade at a time in each cell.
- Not counted (status `blocked`, reason recorded), all known at the close of D: a frozen-rule trade open over the night of D; a frozen signal (before its veto) on D-1;
  a Model V1 day (F1 trigger A / B / C or setup 1, from those recorders' own signal code) on D-1 or D; or no stored row for D-1.
- Counts from signal day 7 Dec 2026. Read once, at the part 3 review (10 frozen signals) or 12 months, whichever is first. The bars are the test's own: at least 10 trades,
  65% winners, mean >= +20 bp, t >= 2. Below 10 trades the answer is "not enough nights", not a pass.
- **No rule change and no cost.** Nothing here is traded, added to Model V1 or priced in options. `~/fwdQ/fwd_ecr_tags_v1.py` uses free Yahoo data only (SPY 1-minute and
  daily bars with dividends, ^VIX), never imports the option client (asserted at the end of every run), never reads the key or the spend ledger, holds its own lock and
  writes only `out/ecr/ecr_tag_days.csv`, `ecr_tags.csv`, `ecr_tags_summary.json`. The paid recorder does not read those files; its only change is Amendment 1.
- How it works: one row of facts per session is stored once (after the next session exists, so the event eve is a fact) and never changed; tags, exits and the frozen
  rule's own share trades are derived from the stored rows again on every run by one pure function, `derive()`.
- Differences from the backtest, stated: (1) the backtest had no early-close days in its data, so it took no night within 7 sessions after one; forward, as in the
  frozen recorder, an early-close day is an ordinary day for the look-backs but cannot be a signal day, and a trade whose hold meets one is dropped
  (`dropped_no_full_session`). (2) Prices are Yahoo's (daily bars for the 200-day average, previous low / high / close and the 7-session low), not the minute archive.
  (3) If the job misses a session (Yahoo keeps about 7 days of minute bars), the hole is recorded, nights that need the missing row are blocked and trades across it dropped.
- Checks: `fwd_ecr_tags_parity_v1.py` runs `derive()` in the backtest's convention on the 2016-2025 arrays and reproduces the record exactly: 79 frozen trades,
  11 calm-downtrend trades, 5 event-eve trades, the same blocked and dropped counts (PASS, 7 Dec 2026). Every run also compares the frozen signal days derived here with
  the paid recorder's own `signal_days()` on the days still in Yahoo's window; a mismatch is logged and the run exits non-zero.
- Cron: 22:22 and 23:22 UTC on weekdays (after the US close in both clock seasons), log `out/ecr/tags_cron.log`.

## Amendment 3 (7 Dec 2026, after the independent review, before the install)
The reviewer found no way for the tag script to spend money or touch the frozen record, and the paid recorder's edit minimal and correct. Fixed before the install:
- Fact file round trip: train2 runs pandas 3.1, where an empty number would have come back as "" and crashed every later run from the first early-close row
  (24 Dec). Every cell is now written as a plain string and read back safely; tested with an early-close row.
- Dividends: Yahoo can post a dividend after the row is stored. The stored amount now follows Yahoo's on every run and the log says when it changed. This is the
  one fact that may change after it is written.
- Holes: a frozen trade entered on a missing session could stay open four more nights, so every night within 4 sessions after a hole (and the first 4 rows of the
  record) is blocked, reason `rows_missing_within_4_sessions`. The first row is 25 Nov, so 7 Dec is past that.
- No silent stall: if the Model V1 daily file, the event calendar or the minute bars stop a row from being stored, the run logs why and exits non-zero.
- An early close is stored as such only when the bars AND the exchange calendar (`HALF_DAYS` of the recorder) agree; otherwise the run waits and says so.
- The in-run check now compares the recorder's signals with `derive()`'s own, not with a third copy of the rule.
- The parity test now also requires the blocked / skipped / dropped counts to match (they do). A second test, `fwd_ecr_tags_selftest_v1.py`, covers what parity cannot
  reach with hand-built rows: start date, each block reason, own trade open, an early close inside a hold, a hole, a trade still open, the event eve, the gap-open exit
  with a dividend, and the save / reload of the fact file (PASS).
- `macro_fwd_add_v1.json` is now tracked in git (it was hidden by the ignore rule).
Stated, not changed:
- A Model V1 day on D is fixed at the 16:00 close, three minutes after the 15:57 entry (as in the test).
- Frozen signals and trades before 7 Dec in the stored rows still block (closer to real life than the backtest, which starts flat). None existed 25 Nov - 3 Dec.
- A frozen trade that is later dropped (early close or hole inside its hold) stops blocking, so a tag row can change status between runs in that one case.
- The per-year bar of the test is not used forward (one year cannot show it). The summary file shows running figures; the read is once, at the review.
- "Writes only three files" was loose: also a lock file, and the recorder's own log line in `out/real.log` if its calendar guard fires.
- "Next 09:31 open" (line 6) and "09:30 open" are the same price: the open of the first regular minute.
- Installed 7 Dec 2026 03:02 UTC: recorder dry run clean (`CAL_END` 2027-11-17, 10 Dec CPI in the veto), tags first run stored 25 Nov - 3 Dec (6 rows, no tag nights),
  nothing spent. Previous recorder kept as `fwd_ecr_recorder_v1.py.bak_20261207`; crontab before the change in `crontab_before_ecrtags.txt`.
