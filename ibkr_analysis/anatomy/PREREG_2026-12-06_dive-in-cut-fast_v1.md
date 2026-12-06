# PREREG 6 Dec 2026: dive in at the second of the reclaim, cut the moment it fails (screen, 2019-2020, 1-second data)

Written before any number below is computed. Owner, 6 Dec: "you dont wait confirmation you dive straight in". The 1-second screen
(`PREREG_2026-12-06_second-trigger-at-level_v1.md`) dove in and found the triggers split: confirmed about +2.0 bp at 5 minutes, failed
about -2.6 bp, net 0. His own record made money on quick exits. This screen keeps the same dive-in entry and adds the owner's quick exit
on failure, and asks whether cutting the failures at the line leaves the net positive.

## Entries (unchanged from that screen)
The SECOND events of the 1-second screen (`fr_out/sec_events_2019_2020.parquet`): armed setup at a level with a lost line (1m Bollinger
mid, EMA 9 or VWAP at minute m-1), entry at the next priced second after the first second whose close crosses the target line; one event
per day and side per 10 minutes. 2019-2020 only.

## Exit (all on 1-second closes, stray seconds dropped as before)
- FAIL-CUT: exit at the next priced second after the first second, after entry, whose close is back on the wrong side of the target line
  (for a call, close < target; for a put, close > target). No buffer, no wait.
- Otherwise held; TAKE-PROFIT (shown variant): exit when, in profit, the 1-second price reaches the outer 1m Bollinger band in the trade's
  favour (band taken at the last completed minute); otherwise HOLD-END at the first of +5 minutes (primary) / +15 minutes (shown).
- Outcome: SPY move in the trade's direction from the entry price to the exit price (bp).

## Reading (decided now)
- Primary: FAIL-CUT with HOLD-END +5 minutes: mean above 0 with a day-clustered 2.5% bound above 0, above 0 in 2019 and in 2020, and above
  the same events held to +5 minutes without the cut (paired per event, bound above 0).
- Shown: with take-profit; +15 minutes; share cut and their mean loss and seconds to the cut; the uncut events' mean; calls vs puts; the
  share of means above 4 bp; a cost line: each round trip also pays the SPY spread (about 1 cent, ~0.3 bp at SPY 300-400) which is shown
  as a deduction, and the option spread is not modelled.
- Expected, written first: the cut shrinks the failed group's loss to about -1 bp but also cuts many later winners that dip back through
  the line first; net about 0 to +0.5 bp, not significant. Fail about 3 in 4.
- A pass leads to a written plan for forward paper days and the 2022-2025 1-second data is NOT used (this read's years are spent).
