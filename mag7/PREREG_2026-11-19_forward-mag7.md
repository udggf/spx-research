# Pre-registration: Mag 7 forward paper record (19 Nov 2026, before the first record)

Owner, 19 Nov 2026: "1" (forward record for Mag 7). Why forward: 2022-23 option history is too short for event tests
(about 42 earnings in the train period; expected t below 1 at the published effect), and ordinary weeks in 2022-23 went
against the published edge (`NOTE_2026-11-19_decay-ordinary-weeks.md`). Paper only: no broker, no orders, no keys.

**Where / how.** train2, `~/fwdmag7/fwdmag7.py`, cron Mon-Fri; acts only 16:00-16:20 ET on a US trading day. One
snapshot a day of the CBOE delayed chains (about 15 minutes late, so about 15:45-15:50 quotes) for AAPL, MSFT, NVDA,
AMZN, GOOGL, META, TSLA; raw snapshots kept. Upcoming earnings dates from the Nasdaq public calendar (next 21 days,
refreshed daily, with before-open / after-close flag); daily closes from Yahoo.

**Event day.** For a release after the close on date D, the event day E = D; for a release before the open on D,
E = the trading day before D. The release falls between E's close and the next trading day's open.

**Line R, pre-earnings run-up (the judged rule; Gao, Xing & Zhang 2018, JFQA, exit before the release).** On the
trading day 3 trading days before E, buy the at-the-money straddle (strike nearest the snapshot share price) in the
nearest expiry AFTER E. Sell it at the snapshot on E (before the release). If the date moves, exit at the snapshot on the
new E (logged); if the release is cancelled or E passes unseen, exit at the next snapshot (logged).

**Line O, ordinary days (information: real-quote cost and regime).** Each trading day and stock with no release
between today's close and the next trading day's open, buy the at-the-money straddle in the nearest expiry at least 1
business day out; value it (a) at the next trading day's snapshot and (b) at the expiry close (intrinsic from Yahoo's
close), with (b) flagged when a release falls before expiry.

**Prices.** Entry at the ask, exit at the bid (floored at intrinsic; intrinsic if missing), $0.65 a contract each way;
the last-trade version (last +- $0.01) is recorded beside, as in the backtests.

**Judgment (R).** Per-event net return on the straddle cost: mean > 0 with t >= 2 (events clustered by calendar week),
mean > 0 in each half of the record. **Power, stated now:** about 28 events a year; at the paper's +1.8% (large firms,
longer options) and a per-event SD near 12%, t = 2 needs about 180 events, i.e. 6+ years. So this record mainly measures
real costs and whether the run-up exists at all in 0-7 day Mag 7 options; reviews at the 28 Nov - 5 Dec checkpoint
(health), then quarterly. No rule changes after the first record; a broken feed may be fixed (logged), not the rule.
