# PREREG 7 Dec 2026: SPY's near-miss exhaustion closes, share stage (one cell)

Follows the QQQ / DIA / IWM result of today (other funds add nights but not edge; more nights must come from SPY's own signal). Free: data held. Written and
committed before any number. Record check: no test of this cell is on file (the frozen rule's close-position limit of 0.15 was taken from the playbook as written
and never varied).

## Rule (one cell, fixed now)
- The frozen exhaustion close rule on SPY (`ecr_train2_v1.py`) with ONE change: the close position in the day's range (IBS at 15:56) is above 0.15 and at most
  0.30, instead of at most 0.15. Regime, stretch A or B, the FOMC / CPI / jobs veto, entry at the 15:57 close and the exit are unchanged.
- A near-miss night is taken only when, on what is known at the close of D: no frozen-rule trade is open over the night of D, the frozen rule did not signal on
  D-1, and no Trading Model V1 day (F1, setup 1 from Nov 2022) falls on D-1 or D. One near-miss trade at a time. So every trade here is a night Model V1 does not trade.
- Data: SPY 4 Jan 2016 - 19 Nov 2025, same loader, same reserved rows dropped. Self-check: the frozen rule is reproduced exactly first.

## Reading (fixed now; no "without the best N" bar)
- **PASS:** winners >= 65%, mean >= +20 bp, t >= 2, positive in >= 60% of the years with >= 3 trades, and at least 4 trades a year.
  A pass is a LEAD on seen years: it gets its own forward paper record and does not change part 3 of Trading Model V1 (that is the owner's decision).
- FAIL: closed; the 0.15 limit stays as the playbook wrote it.
- Information: the next ring (0.30 to 0.50) under the same conditions. If the far ring is as good as the near ring, the close position carries no signal and a
  near-ring pass is read as drift, not as the rule.
- Also shown: by year, by exit, stretch A / B, the ordinary hold of the same length.

## Expected, written first
- 6 to 10 trades a year, mean +10 to +25 bp, winners 60-65%. PASS about one in four.

## Amendment 1 (independent review of `ecrn_train2_v1.py`, before any number)
- The rule loop was found to carry only the two stated changes; the blocked nights use nothing after the close of D except one point: a Model V1 day on D is
  fixed at 16:00, three minutes after this entry at 15:57. The block is kept as written; the trades it alone removes are shown as information.
- Added before the run: the copied loop must reproduce the frozen rule's 79 trades (second self-check); an import-path fix; information on trades whose hold runs
  into a later frozen-rule entry or Model V1 day (the block applies on the entry night only, so "a night Model V1 does not trade" is true of the entry night).
- The 4-a-year bar is the average over the window, as in today's fund test.

## RESULT (7 Dec 2026, after Amendment 1; train2 `ecrn_result_v1.json`): FAIL
- Both self-checks passed (the frozen rule and the copied loop each reproduce the 79 trades). Window 18 Oct 2016 - 11 Nov 2025 less the reserved gap, 7.21 years.
- **Near ring (close position 0.15 to 0.30): 33 trades, 4.6 a year (bar 4: met), mean -5.8 bp (bar +20: FAILS), t -0.29, winners 70% (bar 65%: met), median +16.**
  Years with 3 or more: 2018 -86 (4), 2020 +7 (10), 2023 -9 (7), 2024 +54 (3), 2025 +49 (5): 3 of 5 positive. Ordinary hold of that length: +12.5 bp.
  By exit: next-morning gap up 8 (+76), strong close on day 1 or 2: 16 (+4), day 3 or 4: 9 (-96). 22 near-ring nights were blocked as Model V1 nights.
- Far ring (0.30 to 0.50, information): 26 trades, -42 bp, 62% winners (one trade -1,224 bp).
- The frozen rule in the same code: 79 trades, +52.8 bp, 77% winners.
- Information: the 5 extra trades if a Model V1 day on D did not block: +38 bp; holds that run into a later Model V1 entry 14 at -46 bp, holds clear of it 19 at +24 bp (t 1.3).
- Against the expectation written first (6 to 10 a year, +10 to +25 bp, 60-65% winners): fewer trades and a lower mean than expected.
- Reading: the edge stops at the playbook's limit. A close in the lowest 15% of the range bounces (+53 bp); the next step up does not (-6), and further up is
  worse (-42). The 0.15 limit carries signal and stays. Closed: the rule cannot be loosened for more nights.
