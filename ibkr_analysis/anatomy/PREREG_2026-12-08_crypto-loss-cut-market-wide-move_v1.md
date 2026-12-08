# PREREG: cutting losses when the WHOLE market keeps going one way (8 Dec 2026, 21:05 AEST by the VPS clock, Claude) - written before anything is computed

**Owner, 8 Dec:** "i dont want profit i want cut loss especially when direction is you know continuous down".
The one-coin version (`PREREG_2026-12-08_crypto-loss-cut-continuous-move_v1.md`) failed: the first 2 - 3 windows against us are where the
bounce pays best. Not yet tried: the move measured across the market, not on the coin being bought.

## Data: the same 574 live-rule trades (16 Nov - 4 Dec, recorded asks, published fee) and every coin's settled windows and last-15-minute move.

## Rules (fixed now)
- BTC run against us = the count of BTC's most recent windows in a row that went against the side we want to buy (BTC's window now ending by
  the sign of BTC's last-15-minute move, then BTC's settled windows), whatever coin we are buying.
  - B2 / B3 / B4: skip the trade when BTC's run against us is at least 2 / 3 / 4.
- Breadth = how many of the four coins' now-ending windows are going against our side (sign of each coin's last-15-minute move; a coin with
  no reading counts as not against; coverage is reported).
  - A4: skip when all four are against us AND all four of the just-settled windows before that were also against us (two full market-wide windows).
  - A4x3: the same with three market-wide windows.

## Reading and bars: exactly as in the one-coin prereg (owner's loss-cut bar: losses removed >= wins removed, worst drop AND worst day smaller,
total >= 75% of flat; the strict bar reported beside it). A pass goes to the 14 Dec forward read unchanged; a live change is the owner's call.

## Expected, written first
- The four coins move together at 15 minutes, so the BTC run will look like the coin's own run: B2 / B3 remove more wins than losses. A4 / A4x3
  fire on few trades. Chance one is a loss cut by the owner's bar ~15%; by the strict bar ~5%.
