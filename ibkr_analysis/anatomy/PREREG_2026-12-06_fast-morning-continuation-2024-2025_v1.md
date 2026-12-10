# PREREG 6 Dec 2026: fast-morning continuation, the chosen rule unchanged, on 2 Jan 2024 - 19 Nov 2025 with option trade bars at worst prices (written before any result)

Follows `PREREG_2026-12-06_fast-morning-continuation_v1.md` (near-miss: +2.1% build 2016-2020, +11.1% check 2022-2023, bound -1.7%). 2024 - 19 Nov 2025 has never been
used for this rule. Same-day books (cbbo) are not on file for these years; SPY option 1-minute TRADE bars are (`~/mm/in/hf_spy_options_<year>.parquet`, all strikes,
START-labelled), so fills are taken at the worst traded price of the minute.

## Rule (unchanged)
- T = 11:00. FAST morning: movement (root of summed squared 1-minute log returns of SPY closes from 09:31 to T) at least 1.5x its median at T over the previous 20
  sessions (within 40 calendar days). Direction = sign of SPY's 11:00 close minus its 09:31 close: up -> call, down -> put.
- Contract: same-day expiry, the strike of that right nearest SPY's close at T among strikes that traded in the 10 minutes before T (bars starting T-10 .. T-1).
- Entry: the HIGH of that contract's first trade bar starting T+1 .. T+5 (no trade: no entry, counted). Exit 30 minutes after the entry bar: the LOW of the first trade
  bar starting at or after entry + 30 (within 15 minutes; else dropped and counted, $0 bound reported). Commission $0.65 a contract a side.
- Half days (13:00 close) are skipped. NORMAL mornings reported as a control.
## Read (fixed now)
PASS: return per dollar above 0 with a day-clustered 95% bound above 0 (4,000 draws). Reported: by year and side, winners, the NORMAL control, FAST minus NORMAL.
A pass on these worst-price fills makes the rule a candidate for a forward paper record (the owner's decision for any money); a fail closes it at this form.
## Checks
Independent review before the result is read; look-ahead test (state and direction rebuilt with randomised later prices; strike unchanged with fake later strikes).

## Amendment 1 (6 Dec 2026, after the independent review: rule, timing, fills, costs, dates correct, no look-ahead; a first run's output is unread)
Added: FAST minus NORMAL with a bootstrap range (each group's days drawn separately), year x side, and an assert of one bar per contract and minute. The PASS line is
unchanged. The lottery test's chosen cell on these years was FOMC afternoons, not FAST mornings, so this rule has not been read here.

## RESULT (6 Dec 2026, after Amendment 1; train2 `qms/fmc2425_result_v1.json`): FAIL
- 395 trade days (91 FAST, 304 NORMAL), none dropped; look-ahead 0.
- FAST mornings at worst trade prices: -11.8% of premium a trade (95% -22.9 to -0.4), winners 31%; 2024 -8.9%, 2025 -13.6%; calls -17.2%, puts -8.7%
  (2024 calls +0.6%, 2025 calls -29.6%). NORMAL -14.1%; FAST minus NORMAL +2.4 points (95% -9.0 to +14.2).
- Fill calibration (after the result, a measurement of the fill method, not the rule; `fmc_calib_2223_v1.py`): the same worst-trade-price method on the 34 FAST
  days of 2022-2023 gives -0.4% where real bid / ask gave +11.1% (mean cost a contract $165 vs $155): worst-trade fills cost about 11-12 points a trade. On that
  scale, 2024-2025 was about break-even at real prices - the 2022-2023 gain did not repeat.
- Reading: fast-morning continuation is not shown; at best break-even outside 2022-2023. Not a trading candidate; a forward paper record at real quotes would be the
  only further test (small paid quotes; the owner's decision).
