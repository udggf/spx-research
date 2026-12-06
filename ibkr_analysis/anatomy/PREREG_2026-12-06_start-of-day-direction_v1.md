# PREREG 6 Dec 2026: the owner's start-of-day read (trend type on 1h, 4h, daily) as the day's direction (screen 2019-2020; judged 2022-2025 only if it passes)

Written before any number below is computed. Owner's read, section 1: "start of day: background trend on 1h, 4h, daily ... it tells which
way trades are more likely to work"; his look-back windows: 1h and 4h over 2+ days, daily about a week. Owner 6 Dec: "do it" (replay first,
then this). Earlier related fail (21 Nov): 15m + 1h (+4h) agreement with a 5m trigger, 19 trades.

## Bars (SPY, regular session only, from the 1-minute file of the full-read engine; New York time)
Daily = one bar per session. 4h = 09:30-13:30 and 13:30-16:00. 1h = 09:30-10:30, ..., 14:30-15:30, 15:30-16:00. Only completed bars at the
decision count.

## Trend type (his section 2 and section 10.1, the method agreed on case 4)
Zigzag with a minimum reversal per timeframe: U_tf = mean high-low range of the previous 20 completed bars of that timeframe (no fixed number).
A swing is confirmed when price comes back from the running extreme by U_tf. Up = last two swing lows rising and last swing high above the
one before (tolerance 0.5 U_tf), down = mirror, else sideways (the engine's rule `Day.trend`, applied to these bars). Swings are drawn from
the last 60 completed bars of each timeframe (daily: about 3 months; 4h: about 30 sessions; 1h: about 9 sessions).

## Decision and trade
- Decision at 09:45 New York using daily bars to the previous session and 1h / 4h bars completed by 09:45 (the 09:30-10:30 bar is not yet
  complete, so the latest 1h bar is the previous session's last).
- Side: call when all three timeframes read up, put when all three read down; otherwise no trade.
- No entry when stretched (owner): the previous daily close beyond the outer daily Bollinger band (20, 2) in the trade's direction.
- Entry at the 09:46 open. Outcomes (SPY move in the trade's direction, bp): to 15:55 the same day (0DTE-style) and to the next session's
  15:55 (1DTE overnight hold).

## Reading (2019-2020 screen; decided now)
- Count first: fewer than 60 trade days means the screen cannot see 15 bp; say so.
- Primary (same-day, to 15:55): mean above 0 with a day-clustered (here: per-trade) 2.5% bound above 0, above 0 in 2019 and in 2020, and
  above "always call" on the same days (mean of side x move minus mean of move, bound above 0) so that SPY's upward drift does not count.
- Shown: the 1DTE horizon; calls and puts apart; each timeframe alone; two of three agreeing.
- A pass leads to one judged run on 2022-2025 with the same frozen rule, then 2021 and forward days. A fail is reported with the shown splits.
- Expected, written first: calls look positive from the drift and do not beat "always call"; puts few; fail about 4 in 5.

## Amendment 1 (before any run; Qwen audit and the owner's grading rule of 6 Dec)
- Trend rule is his written one, strictly: up = last two swing lows rising AND last swing high above the one before (tolerance 0.5 U_tf); down
  = mirror; else sideways (the engine's OR clause is not used).
- U_tf = mean range of the previous 20 completed bars of that timeframe, one value per decision (not re-derived per bar).
- Half-day sessions count as daily bars (any session with a close).
- Warm-up: the first 70 loaded sessions are skipped, so 2019 starts in April; the 2019 figure is labelled partial.
- The single-timeframe and two-of-three splits use the same stretch gate.
- Shown in addition (owner: judge by his exits): the call / put entered at 09:46 graded with his exits v1 (`fr_hisexit_v1.py`, frozen).

## Result (6 Dec 2026 afternoon; `fr_sod_v1.py`, `fr_out/sod_2019_2020.json`; Qwen fixes applied): FAIL (count first)
456 sessions screened (6 Mar 2019 - 31 Dec 2020; 2019 partial). All three timeframes agreed and not stretched on only 35 days (26 calls, 9
puts): fewer than the 60 needed. Same day to 15:55: -3.7 bp (bound -40.6); vs always-call on those days -16.5 bp. 1DTE: +36 bp (bound -20,
35 days). His exits from 09:46: -6.0 bp. Shown: two of three agreeing (201 days) -0.0 bp; daily trend alone +1.9 bp (260); 4h alone +1.1
(255); 1h alone -3.8 (220); always-call on all days +5.6 bp. Reading: the start-of-day trend read adds nothing beyond SPY's upward drift on
these years; the 1DTE figure rests on 35 days and a wide bound.
