# The owner's profitable runs of weeks: what was different, and could they be luck? (filed 2026-11-26 23:57 AEST, clock-read, BEFORE it is run)
Owner 27 Nov: "There's weeks I was able to trade really consistent profit for weeks". LOCAL ONLY.
Positions: IBKR = the weekly check's flat-to-flat positions (all instruments, guardrails/weekly_check.py), moomoo = per-contract positions
from moomoo_deals_v2.csv (not closed by a deal = expired, full premium lost). Week = Monday-start week of the opening time (Brisbane).
1. Weekly P&L per broker; runs of consecutive profitable weeks; best runs listed with their P&L.
2. Behaviour in the weeks of runs of >= 3 profitable weeks vs all other weeks: positions a week, share SPX, share of options held >= 15 min,
   share held past the day, median size ($ notional, IBKR), share flagged by the weekly check (IBKR), win rate, average win / loss.
3. Luck: (a) the weekly P&L series shuffled 10,000 times: chance of a run of profitable weeks at least as long as the longest seen;
   (b) the same with the owner's own trades re-dealt at random into weeks (same number of trades a week). A long run that shuffling
   produces often is consistent with luck; one it rarely produces points to a real change in how the owner traded in those weeks.

## RESULT (2026-11-26 23:58 AEST, clock-read; `owner_good_weeks_v1.py`)
- **The runs are real.** moomoo: 8 profitable weeks from 23 Jun 2025 (+$15,739), 5 from 1 Sep 2025 (+$23,357), 8 from 29 Jan 2024 (+$2,934),
  4 from 30 Dec 2024 (+$3,944). IBKR: longest 3 weeks (from 30 Mar 2026, +$1,917); only 13 of 59 IBKR weeks profitable.
- **Luck test:** an 8-week run in the moomoo record appears by chance in 7% of week shuffles and 11% of re-dealings of the owner's own
  trades: unusual, not proof of skill (and not proof of luck).
- **What differed in the good weeks (moomoo):** win rate 71% vs 44%; more SPX (64% of positions vs 37%); fewer held past the day (25% vs 41%).
  Both brokers together: 6.9 positions a week vs 15.1 in other weeks, smaller average loss (-$552 vs -$620).
- **How the runs ended:** each was followed by one week that gave it all back, with bigger positions:
  after the Jun-Aug run, week of 18 Aug 2025: 19 positions, -$13,175, median size $10,400 vs $3,950 in the run; worst 3 trades -$23,630.
  After the Sep run, week of 6 Oct 2025: 15 positions, -$22,666, median size $6,960 vs $3,540; worst 3 trades -$25,610.
- Reading: the owner can trade well for weeks (fewer trades, SPX, same-day, smaller losses); the record's losses come from the week after,
  when size doubled and a few held trades went wrong. The weekly check already flags SIZE_JUMP (> 2x the usual size).

## FORWARD TEST (filed 2026-11-27 00:03 AEST, clock-read; owner 27 Nov "Yes")
Weekly check flag WEEK_LIMIT: a position opened after that week's closed losses passed the limit = half of the previous 4 weeks' profit,
or $1,000 (WEEK_LIMIT_FLOOR, operational default, owner may change) when those weeks made nothing. Back-check: IBKR 453 positions
-$65,057 (avg -$144, 48% winners); moomoo 105 positions -$30,041 while all other moomoo positions made +$5,462. In the two give-back weeks
it would have stopped 6 + 6 positions (-$4,990 / -$6,656) but not the first big losses (-$8,185 / -$16,010 before the limit was hit):
those are what SIZE_JUMP (> 2x usual size) addresses. Forward from 30 Nov 2026; review with the other flags at >= 30 forward SPX positions.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
