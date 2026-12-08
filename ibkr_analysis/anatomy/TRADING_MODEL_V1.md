# Trading Model V1 (named by the owner, 6 Dec 2026)

Owner, 6 Dec 2026: "save f1 and setup 1 name Trading Model V1". Owner, 7 Dec 2026: the exhaustion close joins as part 3 ("Yes, add it to V1"). Paper only. Nothing here is traded with money; each part is judged on its own forward record.
Not financial advice: these are rules measured on past data, written down so they can be checked on new days.

## What it is
Three rare daily signals on SPY, each bought as a call at 16:01 on the signal day and sold the next session. Most days: no trade.
About 22 trade days a year with part 3 (parts 1 and 2: about 17 a year; part 3 adds about 5.5 days a year that neither of them trades).
Parts 1 and 2 alone: about 17 trade days a year together (Feb 2023 - Nov 2025: F1 38 days, setup 1 15 days, 6 shared = 47 days in about 2.75 years); about 12-14 separate dips a year,
because F1 signals can come several days in a row.

## Part 1: F1 (frozen 2 Dec 2026, CYCLE_LOG_0dte_v1.md "F1 forward paper: the frozen rule")
- Signal: dip-buy v2.0 triggers A / B / C on SPY at the daily close, exactly as `~/fwdV/fwd_v20_tracker_v1.py` computes them (deep dip / fear days in an uptrend).
- Trade: SPY call of the next listed expiry, at the money by put-call parity, bought at the 16:01 ask on the signal day (13:01 on an early close); sold at the 15:55 bid
  of the next session (12:55 on an early close). Missing or zero bid = $0. $1.40 a contract round trip. About $240 a contract. SPX recorded beside it.
- Evidence: cycle 29 (SPX 2022-26) about +43% a trade on 63 signals; cycle 30 (SPY 2016 - Apr 2022) out of period; QQQ / DIA extension handled in the F1 session.
- Forward record: train2 `~/fwdQ/fwd_f1_recorder_v1.py`, counts from 2 Dec 2026; first look at 10 signals.

## Part 2: Setup 1 (frozen 6 Dec 2026, PREREG_2026-12-06_setup1-forward-paper_v1.md)
- Signal, at SPY's close on day 3: three lower closes in a row (day 1 below the day before, day 2 below day 1, day 3 below day 2), AND day 3 opened at least
  0.5 x the standard deviation of the previous 20 daily returns below day 2's close (about a 0.4-0.6% gap down). Both must hold.
- Trade: call expiring the next session, at the money by parity, bought at the 16:01 ask on day 3; sold at the 10:30 bid the next morning. Headline book SPX
  ($2.60 a contract round trip); the SPY book (about a tenth of the price, the size a $5k account can hold) recorded beside it.
- Evidence: found by the rare-setup scoreboard (PREREG_2026-12-06_rare-setup-scoreboard_v1.md, a lead seen after a NOT FOUND result); reserved 2021 read PASS
  (62% vs 49% bounce-first, SPY 6 of 7); options 2022-2025: 15:55 exit FAIL (+7.9%), 10:30 exit +48% a trade, 13 of 17 winners (10:30 chosen after the fact).
- Forward record: train2 `~/fwdQ/fwd_s1_recorder_v1.py`, counts from 7 Dec 2026; first look at 10 signals (about 18 months).

## Part 3: Exhaustion close (frozen 7 Dec 2026, PREREG_2026-12-07_exhaustion-close-forward-paper_v1.md; joined Model V1 on the owner's word, 7 Dec 2026)
- Signal, at 15:56 ET: SPY above its 200-day average (or VIX previous close > 28); the 15:56 price in the bottom 15% of the day's range; and (below yesterday's low
  and at least 0.75% down on the day) or the lowest close of 7 sessions. No trade if a Fed decision, CPI or jobs report is due the next session.
- Trade: call expiring the next session, at the money by parity, bought at the 16:01 ask; SPX and SPY books recorded with exits at 09:36, 10:30, 12:00 and 15:55 the
  next day. The option exit is NOT frozen yet: the past record cannot choose it honestly (09:36 +23% a trade, 15:55 +58%, 37 trades, seen). Until the forward
  review the reported figure is the 09:36 exit (the lowest of the four on past data).
- Evidence: SPY 2016 - Nov 2025, the rule as the owner's playbook states it: 79 trades, 77% winners, +52.8 bp a trade (t 3.55), 7 of 8 years positive; 49 of the 79
  on days parts 1 and 2 do not trade (+50 bp, 80% winners).
- Forward record: train2 `~/fwdQ/fwd_ecr_recorder_v1.py`, counts from 7 Dec 2026; first look at 10 signals.

## Part 4: Busy-hour buy (rule frozen 8 Dec 2026 in `hb_frozen_v1.json`; joined Model V1 on the owner's word, 8 Dec 2026: "Freeze this as part of v1")
- Unlike parts 1-3 this is an intraday trade: bought and sold the same session.
- Signal, at 10:35, 11:35, 12:35, 13:35 or 14:35 ET: the hour is "busy" (SPY's last-60-minute volatility above the frozen cut for that slot) AND the hourly card
  (`hc_frozen_v1.json`) reads 2 points or more up. The 1-point reading is recorded beside it, not traded.
- Trade: SPY same-day call, strike 2 below the nearest, bought at the first ask in the next 1-3 minutes, held 60 minutes, sold at the bid. No stop.
  $1.30 a contract both ways. About $256 a contract.
- Evidence (past data, out-of-period points, 2017-18, 2019-20, 2022-23; 2021 not read): shares +40c a trade (153 trades, positive in each period); as calls
  +4.1% a trade (91 calls, 63% winners, about $11 a contract; +2.4 / +16.1 / +0.8% by period). This is a LEAN, not a pass: a losing hour costs about 37%
  against about 22% for a winning one. Tested and closed on 8 Dec: next-expiry call (no gain), four exit stops (all worse than holding).
  The 10:35 and 14:35 slots lost as calls and the middle slots carried it; that split was seen after the fact, so all five slots stay in the frozen rule
  and the middle-slot reading is recorded beside it.
- About 13 trade days a year (about 24 trades); 4 days in 2019, 21 in 2022. Days shared with parts 1-3 not yet counted.
- Forward record: train2 `hb_fwd_record_train2_v1.py` (shares; counts from the New York session of 8 Dec 2026; first look at 15 trades, verdict at 45).
  Forward option quotes are not recorded yet: no budget has been approved for them.
- **Status, 8 Dec 2026 (added on the owner's word, "yes"; no rule changed):** on its only unseen option read, SPX same-day calls on 2 Jan 2024 - 19 Nov 2025 with
  points fitted on 2017-20, the 2-point rule LOST: 23 calls, -3.2% a trade, 39% winners (SPY rose in 52% of the hours). The 1-point reading on the same days made
  +9.0% a trade on 44 calls (`PREREG_2026-12-08_busy-hour-buy-spx-calls-2024-25_v1.md`). Small samples.
- **Forward option book (8 Dec 2026, owner: "Yes 10 dollar approved"):** each forward trade hour (2 points and 1 point) is priced after the fact as the SPY call above,
  `ob_fwd_options_train2_v1.py`, own cap US$1.00; first look at 15 part-4 calls, verdict at 45. This replaces the line above about no quote budget.

- **RULE CHANGE, 8 Dec 2026, 14:57 AEST (owner: "If you deem its best i agree", on the recommendation to move the bar): the traded bar is 1 point or more, not 2.**
  Everything else in part 4 is unchanged (busy hour, five slots, SPY same-day call 2 strikes in the money, 60 minutes, no stop). The lines above describe the 2-point
  rule as it was frozen and are left as written; this line governs. The 2-point reading is recorded beside it, with its own first look and verdict as first written.
  Why: more points did not pick better hours in four of five reads (shares with out-of-period points: 1 point +58c on 380 trades, score 3.40, against 2 points +40c
  on 153, 2.03; DIA; DIA-only hours as SPY calls; SPX calls 2024-25: +9.0% on 44 against -3.2% on 23). Only the 2017-2023 SPY call read had 2 points ahead
  (+4.1% on 91 against +2.8% on 200, score 1.10), and that read is where the 2-point bar came from. Still a LEAN, not a pass.
  About 22 trade days a year (about 49 trades) in place of 13. No recorder is changed: `hb_fwd_record_train2_v1.py` already stores every 1-point trade.
  Forward readings at 1 point: `ADDENDUM_2026-12-08_part4-bar-1-point_v1.md` (written before the first forward session).

## How the parts fit
- Same day for both: 6 of setup 1's 17 days (2023-2025) were also F1 days (5 of 6 won at 10:30, +64% average); setup 1's own 11 days: 8 won, +40% average.
- On a shared day the model takes one trade, not two, unless a later written rule says otherwise (6 shared cases are too few to set a size rule).
  Order on a shared day: setup 1's exit (10:30) if setup 1 fired, else F1's (15:55), else part 3's.
- Part 3 overlaps the others on 30 of its 79 days (within one session: F1 25, setup 1 15).
- Exits differ by part (F1 15:55, setup 1 10:30) because each was frozen on its own evidence; neither is changed before its forward review.

## Size and risk (to be decided by the owner before any money)
- Each call can expire worthless: 4 of setup 1's 17 calls lost 44-62% at 10:30, and held to the close 6 of 17 went to zero.
- Earlier sizing work (cycle 40): 10% of the account a trade grew the record; 50% and 100% a trade ruined it. Use the SPY contract.

## Status
- All three parts on forward paper on train2. Model V1 is judged as a whole once each part has 10 forward trades.
- Goal check on days already seen (`INFO_2026-12-07_goal-case-v1-plus-ecr_v1.md`, information only): $5,000 at 10% a trade, May 2022 - Nov 2025 -> about $107k
  with part 3 (about $45k without), worst drop -33% (SPX percentages). In the SPY contract with whole contracts: about $100k (about $40k
  without), worst drop -28%.
- 8 Dec 2026: part 4 (busy-hour buy) added on the owner's word. It is an intraday part with its own forward record; with it the model has about 22 + 13 trade
  days a year at most (shared days not yet counted). The goal check above does not include part 4.
- 8 Dec 2026, days counted (`v1cov_train2_v1.py`, counts only, 2 May 2022 - 18 Nov 2025): parts 1-3 trade on about 26 days a year, part 4 on about 11,
  all four on about 36 days a year (129 days in 3.55 years). Shared: 2 of part 4's 40 days are also a parts 1-3 signal day, 1 is the day after one, none while
  an F1 call is still open. By year, parts 1-3 / part 4 / together: 2022 (from May) 12 / 22 / 33; 2023 32 / 6 / 37; 2024 26 / 5 / 31; 2025 (to 18 Nov) 21 / 7 / 28.
