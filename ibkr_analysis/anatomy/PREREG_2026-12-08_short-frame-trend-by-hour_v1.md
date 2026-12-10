# DESCRIPTION + step 1: 5-minute / 15-minute / 1-hour trend against the next hour, by time of day (written 8 Dec 2026 ~08:55 AEST, before any number)

Owner, 8 Dec 2026: "how does 15m 5m trend affect 1 hour is this assessed? Also on hourly each hour of time can be vastly different
depending on when like 930". Assessed so far only in pieces (15-minute trend stage in the wide screen; short frames against the hour at
5-minute moments on 2 Dec); never as hourly states by time of day, and the card has no 09:35 decision.

## Rule, fixed now
- Years: screening only (2 Jan 2019 - 22 Dec 2020, 10 Jan 2022 - 29 Dec 2023).
- Decision minutes: 09:35 (new), 10:35, 11:35, 12:35, 13:35, 14:35. Outcome: close t+1 to close t+61, cents per $680, minus the
  period's mean for that slot.
- Trend of a frame (5m, 15m, 1h; session-anchored bars, earlier days included): UP = price above the 20-bar average AND that average
  above the 20-bar average of 3 bars earlier; DOWN = the mirror; else FLAT.
- Tries (direction = with the trend unless said): each frame UP, each frame DOWN (6); all three UP, all three DOWN (2); 5m and 15m UP
  while 1h DOWN -> UP, and the mirror -> DOWN (short frames turn first; 2); 5m against 15m and 1h -> with the two longer (pullback; 2).
  12 tries pooled over the six slots; every try also shown slot by slot and in busy hours (description).
- Bars: goes to step 2 (2017-18, own prereg) = same sign in both periods and pooled score >= 2.5 in size, either direction (a
  consistent wrong-way result is a vote too). A single slot counts only as description.

## RESULT (8 Dec 2026 ~08:55 AEST, one run, `tt_result_v1.json`): nothing goes on (bar 2.5); two combinations lean the same way
Screening years, cents with the stated direction, 2019-20 / 2022-23:
- Each frame alone says nothing about the next hour: 5m up -3.0 / +5.7 (score 0.28); 5m down -7.7 / -1.2; 15m up +3.0 / +0.5; 15m down
  +8.4 / +1.7; 1h up +4.0 / -0.3; 1h down +1.9 / -1.2. All three up -0.7 / -2.4; all three down +7.5 / -12.7.
- 5m down while 15m and 1h are up -> UP: +29.5 / +21.2c (127 / 97), score 2.18; busy hours +62.4c (49). Right in both periods.
- 5m and 15m down while 1h is up -> stated DOWN: -26.4 / -47.1c (123 / 90), score -2.35: the next hour went UP (+26 / +47c). Busy +56c up.
- 5m and 15m up while 1h is down -> up: +15.7 / -15.6 (nothing). 5m up while 15m and 1h down -> down: +46.7 / +2.1 (1.15).
- Reading: the short frames do not lead the hour. When they dip against a rising hour, the hour wins and the dip is bought over the
  next 60 minutes. The mirror (short frames up against a falling hour) is weaker.
Time of day: the typical one-hour move is 164c from 09:35, 121c from 10:35, and 92-97c from 11:35 to 14:35. No trend state has the same
sign at 09:35 in both periods (5m up -16.5 / +28.8; 1h down -28.5 / +10.9): the first hour is the largest and the least readable.
Slot-by-slot figures flip between periods for every single-frame state, so separate weights per hour are not supported by these states.
Next: one stated form, "short frames (5m) down while the 1-hour trend is up -> up", written first, screening years then 2017-18.
