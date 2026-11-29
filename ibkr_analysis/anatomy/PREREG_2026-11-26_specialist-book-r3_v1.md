# Specialist book, round 3: Antigravity's extract (Fisher, Williams, Carter, Raschke's Trading Sardines, overnight papers) (plan fixed before results)

Filed 2026-11-26 23:12 AEST (clock-read: 13:11 UTC), BEFORE any setup is coded or scored. Owner, 26 Nov 2026: forwarded Antigravity's report
(`SETUPS_EXTRACT_2026-11-26.md`, 132 setups; its suggested queue: Fisher ACD, Williams S&P rules, Carter, overnight hour-of-day rules).
Research, not advice; paper only.

## Procedure (fixed)
1. **Framework** `r3_framework.py` (written by me before any coding of setups): SPY regular-hours minutes 2016-01 .. 2025-10 (lockbox build,
   full days only), daily bars built from them, VIX previous close, ES 24-hour minutes with the roll guard, fill rules as round 2 (a stop fills at
   its level or the minute's open if gapped through), **1 bp a round trip** on every trade, trades booked on their entry day.
2. **Coding** by four reader-coders, one per source group (Fisher | Williams | Carter + Trading Sardines | papers), each into `r3_<group>.py`.
   Rules: code every setup of the group that our data can test in full or in its core form, exactly as the extract gives it (the book's direction,
   numbers and exits; index points converted to % of price as in round 2: S&P points / index level of the book's era, stated per setup); skip
   setups marked "needs data we lack" in their core, purely discretionary ones and exact duplicates of rounds 1-2 (listed with the reason);
   every inferred number noted. **Coders see trade counts only, never any P&L**, so nothing can be tuned.
3. **One run** `r3_run.py`, after all four files are in and the list of coded setups is appended here.

## Reading (fixed; as round 2)
Per setup: trades, net mean bp, hit, t per period (2016-19, 2020-23, 2024-25). **Setup passes** if net mean > 0 in 2016-19 AND 2020-23 with pooled
2016-23 t >= 2. **Luck check:** random sign flips per trade, 500 draws; the real pass count must beat the 95th draw. **Book** = passing setups,
equal weight, read once on 2024-25; **PASS** = 2024-25 mean a day > 0 with the 90% lower bound > 0 and both years > 0. Passing setups also go to
the grand book's next version (a separate plan) and to forward paper.

## Amendment 1 (2026-11-26 23:27 AEST, clock-read 13:27 UTC; nothing scored yet, coders have seen trade counts only)
1. **Williams point value:** my brief said $500 a point; the book's printouts use $250 a point (contract cut to $250 in Nov 1997). Corrected
   before any scoring: $X stop = X / 250 points at index 1,000 (so $2,000 = 0.80%). Only trade counts changed (wider stops, fewer re-entries).
2. **ES roll nights:** the framework's roll guard (40 bp basis jump) misses the 2016-21 Thursday-to-Friday roll nights (basis jumps 9-33 bp).
   `r3_papers.py` adds its own guard (night dropped if the 15:59 -> 09:31 ES/SPY basis moves > 8 bp within 10 days before a quarterly third
   Friday; 20 nights), set from the basis only. Other groups' night rules are checked for ES use before the run.
3. **Correlated rules:** the papers' plain-night rules (ON-01a/b, ON-06a, ON-09, ON-13, ON-28a) are largely one trade; ON-28c, ON-21a/b are
   subsets. Read as one family: if several pass, the report counts them as one finding.
4. **Early-close days** (added 23:29 AEST, clock-read 13:29 UTC; still nothing scored): the framework removes the 19 early-close sessions, so the next day's
   "previous session" is wrong. `r3_run.py` drops every setup's trades entered on the day after an early close (Fisher's module already did).

## Amendment 2: coded list frozen (23:34 AEST, clock-read 13:34 UTC; before the run, nothing scored)
Coded setups and every skip / inferred choice: r3_fisher_NOTES.md, r3_williams_NOTES.md, r3_carter_NOTES.md, r3_papers_NOTES.md.
- Fisher: 27 of 33 ids coded (29 setups), 6 skipped. Williams: 24 of 29 (31 setups, $250 a point), 5 skipped (T-bond). Carter + Sardines: 21 of 40 (25 setups), 19 skipped (internals, TTM, tape reading, Golf rules withheld). Papers: 15 of 30 (32 rules), 15 skipped (order flow, VX, stock panels, gamma, Treasuries, macro calendar).
- CARTER-15: the literal consolidation filter never re-arms (1 trade in 10 years); coder re-arms it on every same-direction 3-close run (broken reading, not results).
- Carter's 24-hour ES signals (13, 15-5m, 16, 17) fill at the SPY close of the same minute; they use the framework roll guard only.
- Frozen files (sha256):
  2d4d94f713a2d40cac83dec6e0e32786c4d807cfd2c9b11a3c66494f4bf74070 *r3_framework.py
  e4f30bac7e4b36232d304600e50a24adf7cbeb889abaaf3064c7b59d8939f072 *r3_run.py
  dbbc150efedd703dd148a67068ef9bfbf1e0859c037b05c8814c90e6bc422f44 *r3_fisher.py
  3930a05a10d2f5ff96d35bb7d1c8fff7ff0f50bfc467e510d8e9cf3d605d2f15 *r3_williams.py
  85f6e450ae14c095573f159852d5dcfdaf513968f2063ce4c7c3e3c0e0ef989e *r3_carter.py
  719fae856fd56ef105fbaa6993c68232ebac9c84b63b9af518e66a4231a57f81 *r3_papers.py

## Results (run 2026-11-26 ~23:40 AEST on train2; full table r3_out/r3_run.log, trades r3_out/r3_trades.csv)
- **Setups passing 2016-23: 7 of 116**; sign-flip null mean 2.5, 95th 5 -> beats luck as counted, but all 7 are overnight-paper rules
  and they are only 3 distinct findings (Amendment 1.3):
  1. **Plain overnight drift** (ON-13 16:00 -> 09:30-10:00 VWAP, ON-28a 16:00 -> 09:35): +3.6 / +3.3 / +2.1 bp a night (16-19 / 20-23 / 24-25).
     Already in the grand book as NIGHT; nothing new.
  2. **Pre-FOMC drift** (ON-20a, 20b, 21a, 28c; ~8 meetings a year): ON-20a long ES 13:45 the day before -> 13:45 FOMC day +6.9 / +34.6 / +17.8 bp
     (29 / 31 / 15 trades); VIX filter ON-21a +34 / +72 / +40 bp on 7 / 15 / 7 trades. Positive in every period, including 2024-25. New candidate.
  3. **Jump continuation** (ON-23a): +5.0 / +11.1 / -0.7 bp; fails 2024-25.
- **Fisher 0 of 28, Williams 0 of 31, Carter + Sardines 0 of 25.** Most intraday book rules lose after 1 bp (Carter squeeze / bricks / ping-pong,
  Fisher failed-A, Williams 15m 3-bar MA all t -5 to -9). Williams' long multi-day holds (29, 07 3-day, 28) are positive mostly from SPY's
  up-drift (long-only), t < 2.
- **Book (7 passing, equal weight) 2024-25: +0.97 bp a day, 90% lower bound -0.56, 2025 +0.28 -> BOOK PASS: False.**
- Verdict: the book setups (Fisher, Williams, Carter, Raschke) add nothing after costs; the only new candidate is the pre-FOMC drift (known in the
  literature: Lucca & Moench 2015). It goes to forward paper and to the pruning plan as a candidate sleeve, judged on the final out-of-sample set.
