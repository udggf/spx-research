# Improvement queue, hourly card (owner 8 Dec 2026: "If anything fails understand why then queue later improvements")

Run only after the first pass through the night's queue; each is a NEW pre-written test (own prereg), never a re-run with a bar moved.

1. **Entry: bid, then buy anyway.** From `PREREG_2026-12-08_hourly-entry_v1.md` (FAIL). What failed and why: a resting bid 0.03% under bought 9-12
   cents better when filled but skipped 50-64% of trades, and the skipped ones paid +5 to +17c each. Change: bid 0.03% under for bars t+1..t+5;
   if not filled, buy at the close of t+6 (no trade is skipped). Why it should fix it: keeps the price improvement on dips and keeps the runaway
   trades at a slightly worse price. Risk said now: the runaway trades are bought 5 minutes later, after part of the move. Data: on file
   (`hen_trades_*_v1.csv` has the fill minutes). Years: the three periods of the entry test (shares) and its quote days (call). Variants of the
   entry idea tried so far: 3 (A, B, C); this is the 4th.
