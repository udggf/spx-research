# Specialist book, round 1: many narrow strategies, each with its own time, condition and trigger (plan fixed before results)

Filed 2026-11-26 22:14 AEST (clock-read: 12:13 UTC), BEFORE any result. Owner, 26 Nov 2026: "no model but a collective model with different
strategy that triggers at different time" -> "go". Research, not advice; paper only.

## Data
Lockbox build SPY minutes 2016-07-01 .. 2025-10-31 (full days), VIX previous close, overnight ES features (ON, PRE). Prices in bp; a trade's
result = side x (exit / entry - 1). **Cost: 1 bp a round trip** (SPY shares / ES); gross also reported.

## The specialist grid (fixed)
- **Entry times:** 09:31, 10:00, 10:30, 11:00, 12:00, 13:00, 14:00, 15:00, 15:30.
- **Holds:** 15 min, 30 min, 60 min, to 15:55 (only if the exit is at or before 15:55).
- **Triggers (side known at entry):** M1 follow the move since 09:31 (at 09:31: follow the gap) | M2 fade it | L1 follow the last 30 min |
  L2 fade it | E1 follow the 15m EMA stack when +-4 | E2 fade it | X1 fade 15m RSI(14) < 30 / > 70 | X2 follow it | O1 above opening-range high
  -> long, below low -> short (from 10:00) | O2 fade that | P1 above yesterday's high -> long, below yesterday's low -> short | P2 fade that |
  G1 fade the gap (|gap| >= 0.3%) | S1 follow the ES pre-open hour (|PRE| >= 10 bp) | A1 always long (drift).
- **Conditions:** all days | VIX < 15 | 15-20 | 20-25 | >= 25 | above / below the 200-day EMA | Monday | Friday | trending day (path efficiency in
  the top third, cut from 2016-19; from 10:00) | gap up > 0.3% | gap down < -0.3% | |PRE| >= 10 bp.
A specialist = time x hold x trigger x condition; it trades only on days its condition holds and its trigger gives a side.

## Selection (fixed) and the honest read
1. **Find** (2016-07 .. 2019): >= 40 trades, net mean > 0, day t-stat >= 2.0.
2. **Confirm** (2020-23): >= 40 trades, net mean > 0, t >= 1.0.
3. **Placebo:** the same Find -> Confirm pass with each day's trigger sides replaced by those of a random other day in the same period (20 draws). The
   number confirmed must beat the placebo's 95th draw, or the specialists are luck.
4. **Book:** confirmed specialists, de-duplicated greedily (best Find + Confirm t first; drop any whose 2016-23 daily P&L correlates > 0.5 with one
   already in), at most 15. Equal weight. **Read ONCE on 2024-25** (never used to choose anything here; seen before for other questions):
   daily net P&L, mean, Sharpe (annualised), hit rate, worst drawdown, by year, and each specialist's own 2024-25 result.
5. **Book PASS:** 2024-25 net mean per day > 0 with the day-block 90% lower bound > 0, and both 2024 and 2025 positive. A pass goes to a forward
   paper record; nothing trades.
Round 2 adds book setups (Fisher ACD, Raschke & Connors, Crabel) as further triggers, under a new plan.

---

## RESULT (26 Nov 2026 22:15 AEST, clock-read 12:15 UTC; train2 `~/fwdTT/book`, `specialist_book_v1.py` -> `optB_out_v1\book\`): FAIL (no more than luck)
6,155 specialists (2,329 days, 2016-07 .. 2025-10).
- **As planned (1 bp a round trip):** found 25 (t >= 2 in 2016-19), **confirmed 1** in 2020-23; placebo mean 2.4, 95th 6. Fewer than luck.
  The book is that one specialist (12:00, fade a gap >= 0.3% for 30 min, on VIX 20-25 days): 2024-25 +0.30 bp a day [90% low -0.09],
  36 active days. FAIL.
- **Descriptive gross view (no cost; run after the planned one, `SPEC_COST_BP=0`):** found 127, confirmed 24; placebo mean 15.7, 95th 27.1:
  still inside luck. Its 15-specialist book: 2016-19 +0.55 bp a day (Sharpe 3.9), 2020-23 +0.47 (2.2), **2024-25 +0.18 (1.3; 2024 +0.06,
  2025 +0.33)**. A cost of 1 bp a trade takes about 0.15-0.25 bp a day off a book this size, so net it is about zero.
- The one theme that recurs among the gross survivors: **break of yesterday's high / low continues** (P1 at 09:31, 12:00, 15:00; with a gap up or
  a trending day), the same information the lean model leans on most (distance from yesterday's high / low / close).
**Reading.** Generic triggers (move since open, last 30 min, EMA stack, RSI, opening range, yesterday's levels, gap, pre-open) split by time and
market state do not give specialists that beat luck after costs. Round 2 needs setups with more structure (book setups: Fisher ACD,
Raschke & Connors, Crabel), under a new plan.
