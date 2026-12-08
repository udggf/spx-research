# PREREG: weather a35 - filters on the overnight bets, and the overnight weight by Sharpe (8 Dec 2026, 22:12 AEST by the VPS clock, Claude) - written before any filter is computed

**Owner, 8 Dec:** a35's win rate (29%) is too low; "1. Do it 2 work on it 3 test it" for: (1) drop near-zero-price bets,
(2) overnight bets only when the model is clearly more sure than the price, (3) choose the overnight weight properly.

## What is known before the test
- a35 = strict v2 paper book with the overnight (stage A, same-day, before observations) model weight 0.35 instead of 0.20.
  Decision chance = (1 - w) x ask + w x model.
- Full-year minute replay (`train:/home/replay/r12.tar.zst`, arms R12_PAPER_EXACT_HOLD = 0.20, R12A_PE_A35_FULL, R12A_PE_A50_FULL;
  target dates 2025-12-01 .. 2026-09-10, EGLC <= 2025-12-10 excluded): on 14 Nov both 0.35 and 0.50 passed against 0.20 and the
  rule then chose 0.35. That replay was never scored on Sharpe and never with filters.
- a35 paper, 15 Nov - 7 Dec (bot's own scoring): 177 settled, 51 won (29%), +$284; overnight 123 trades +$126.

## Data and rules (fixed now)
- Replay: the a35 arm's ledger (`report_ledger.csv`), trades = shares > 0, net = pnl - fee_market_np, by target date.
- A filter removes the arm's STAGE-A (same-day, pre-observation) trades that fail it; every other trade is kept unchanged.
  (Removing a trade can change later stake or event-cap choices in a true rerun; this is ignored and stated.)
  - F10: skip a stage-A buy priced under 10c.
  - R1.5: skip a stage-A buy unless the model's own chance (`model_prob`) is at least 1.5 x the ask.
  - F10+R1.5: both.
  - Shown beside, not chosen from: R1.25 and R2.0.
- Weight: daily Sharpe (net by target day, all days in the window, x sqrt(365)) of the 0.20, 0.35 and 0.50 arms.

## Bars
- A filter PASSES the replay if: Sharpe higher than unfiltered a35, total net at least 90% of unfiltered, and the removed
  trades lost money in BOTH halves (Dec - May, Jun - 10 Sep).
- Among passing filters, the one with the highest Sharpe is chosen (owner rule: choose by Sharpe). None passing: no filter.
- Weight: the arm with the highest Sharpe is named; a change from 0.35 is proposed only if it is also higher in both halves.
- Then the chosen filter is CHECKED on a35's paper trades 15 Nov - 7 Dec (not used to choose): confirmed if the removed
  overnight trades lost money and the kept trades' win rate is higher than now. Win rate is reported for every row.
- Nothing changes in the weather bot: a confirmed filter becomes a proposal for a new paper book, the owner's decision.

## Caveats stated now
- The replay arm is the 13 Nov paper-exact setup, not today's v2 strict book; the paper check covers today's book.
- Replay fills at the quoted ask; overnight depth was checked on 14 Nov (about $6 at the best level, fine at a35's stakes).
- Expected: F10 removes few trades (the pre-observation longshot guard already limits cheap overnight buys). R1.5 removes
  many stage-A trades; chance it passes ~30%.
