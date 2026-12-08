# PREREG: cutting losses when a coin keeps going one way (8 Dec 2026, 21:00 AEST by the VPS clock, Claude) - written before any streak is computed

**Owner, 8 Dec:** "i dont want profit i want cut loss especially when direction is you know continuous down".

## What is known before the test
- Splits by the size and sign of the 15-minute / 60-minute / 4-hour move and by the 15-minute candle structure did NOT separate losers (against-trend
  trades won 60%, as the rest). Pauses after our own losses across all coins and sides removed two wins for each loss.
- NOT tried: (a) counting how many 15-minute WINDOWS in a row the coin has settled the same way (a run), and (b) a stop that is specific to one
  coin and one side (the owner's case: buying SOL Up again and again while SOL keeps settling Down).

## Data: the 574 live-rule trades (16 Nov - 4 Dec, recorded asks, published fee), actual settlements; every coin's settled windows from the same files.

## Rules (fixed now)
- Run against us = the number of the coin's most recent windows in a row that went against the side we want to buy: the window now ending (by the
  sign of the coin's last-15-minute move at the decision) and then the settled windows before it.
  - C2 / C3 / C4: skip the trade when the run against us is at least 2 / 3 / 4 windows.
- Coin-and-side stop:
  - L1: after ONE settled loss on a coin and side (say SOL Up), no more trades on that coin and side until one of that coin's windows settles our way.
  - L2: the same after TWO settled losses in a row on that coin and side.
  (A trade's result counts once its window has closed, i.e. for decisions at least 15 minutes later.)

## Reading and bars
- For each rule: trades, losses and wins removed, total, Sharpe, worst day, worst drop, longest losing run (trades in a row), weeks.
- **A LOSS CUT by the owner's word** (he asked for smaller losses, not more profit): it removes at least as many losing trades as winning trades,
  the worst drop AND the worst day are smaller than flat's, and the total is at least 75% of flat's.
- The stricter bar used all day (Sharpe + 1.0, total >= 90%, two of three weeks, beats 95% of random skips) is reported beside it.
- A rule that is a loss cut goes to the 14 Dec forward read unchanged; a live change is the owner's call.

## Expected, written first
- Runs of 3 - 4 windows against us are rare (about 1 window in 8 - 16); a 15-minute result says little about the next. C rules remove few trades,
  wins and losses alike. L1 / L2 remove few trades. Chance one is a loss cut by the owner's word ~25%; by the strict bar ~8%.
