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
