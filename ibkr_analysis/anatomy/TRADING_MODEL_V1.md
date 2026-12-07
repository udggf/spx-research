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
- Evidence re-read, 7 Dec 2026, with the event calendar a trader could really have had (scheduled Fed days only; CPI / jobs eves vetoed in 2016-2020 too, as
  the forward recorder does): 76 trades, 79% winners, +64.0 bp a trade (t 3.87), 7 of 8 years positive. The rule STANDS. Four 2016-2020 trades leave, one enters
  (20 Mar 2020, +606 bp); the other 75 average +56.7 bp. `PREREG_2026-12-07_exhaustion-close-knowable-calendar_v1.md`. The first figures above stay for the record.
- Tagged beside the record, free, shares only (owner 7 Dec: "Yes"): the two kinds of night the rule removes (calm downtrend; event eve). No rule change.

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
