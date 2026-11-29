# Layer 6 - risk governor: the book's 5-step lift protocol on the owner's real trades (written 22 Nov 2026 BEFORE running)
Owner: "Go". Data: the owner's IBKR fills (local only; nothing leaves this computer; only totals printed). Book: BOOKS_L6 5-step
protocol (Kaminski-Lo, Chekhlov et al., Martin, Politis-Romano).

## Governors (the owner's six rules, as in replay_rules.py)
- E: no adding.
- D: close by the end of the opening day.
- F: size cap 2x.
- C: no SPX outside US hours.
- A: stop for the day after a loss.
- B: max 2 positions a day.
Each is tested ALONE vs the actual trades, and ALL SIX together.

## The 5 steps
1. Streaks: lag-1 correlation of position P&L and of daily P&L in the actual record. Book: halting rules only add value when
   results cluster (positive correlation).
2. Stopping premium for the halting / blocking rules (C, A, B): average P&L of the positions the rule blocks. Negative = the rule
   removes losers. Split into Asia-hours and US-hours positions.
3. Downside: daily equity in $.
   - CDaR95 = average of the worst 5% drawdown days.
   - Ulcer index = root-mean-square drawdown.
   - Worst week.
4. Stationary bootstrap (Politis-Romano, mean block 10 days, 1,000 resamples of paired daily P&L): 95% interval for
   (a) the change in mean daily P&L and (b) the change in CDaR95.
5. Two-period gate (the record's halves Sep-Mar and Apr-Nov, in place of the book's 2022 / 2023).

## Accept a governor if BOTH hold
- Its CDaR95 is lower than the actual trades in BOTH halves.
- The bootstrap interval for the change in mean daily P&L is not entirely below zero (it does not cost money significantly).
Accepted governors are frozen as Layer 6. Others go to the review list with the reason.
