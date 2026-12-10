# PREREG 6 Dec 2026: 4-hour oversold lead, forward paper record (owner: "Go approved"). NOT part of Trading Model V1.

Written before the first counted signal day. Paper only; no order is ever placed.

## Frozen rule
- Signal day D: SPY's afternoon 4-hour bar (13:30-16:00 New York, regular session) closes below its lower Bollinger band (20 four-hour bars, 2 sd) AND its KDJ(9,3,3)
  J is below 0 (4-hour bars 09:30-13:30 and 13:30-16:00; early-close days have no afternoon bar). Built from Yahoo 60-minute bars.
- HEADLINE trade: the SPXW call expiring on the next session, at the money by parity, bought at the 16:01 ask on D, sold at the 10:30 bid on the next session.
  Exits 09:36, 12:00 and 15:55 and the SPY book recorded beside it.

## Why it is only a lead
- Hourly / 4-hour scoreboard (`PREREG_2026-12-06_hourly-4h-scoreboard_v1.md`): the only shape that beat luck in discovery (70% vs 39% bounce-first, SPY 2016-20),
  but it FAILED the across-fund confirmation (39% vs 41%); on SPY alone 2022-25 it held (58.5% vs 40%). About two-thirds of its days are Model V1 days; it adds about
  2 dips a year. It is recorded beside Model V1, not inside it.

## Machinery
- `~/fwdQ/fwd_h4_recorder_v1.py` (copy of the setup-1 recorder; only the signal, folder `out/h4` and the summary changed). Cron 12:08 and 14:08 UTC daily. Same
  paid-quote ledger and limits (about a fifth of a cent a trade). Parity check before going live: its 2025 signal days from Yahoo bars (24 Feb, 4 Apr, 1 Aug, 10 Oct)
  equal the scoreboard's from moomoo bars; the check printed nothing after 19 Nov 2025.
- Counted: signal days from 8 Dec 2026. A shared day with Model V1 is recorded here too and marked when judged.
- Review: with Model V1's, after 10 signals; it joins Model V1 only if its new (non-Model V1) days are positive on average.
