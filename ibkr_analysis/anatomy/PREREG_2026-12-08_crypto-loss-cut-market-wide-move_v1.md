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

## RESULT (8 Dec 2026, 21:10 AEST by the VPS clock) - `crypto_loss_cut_market_wide_v1.py` on train2. NONE is a loss cut, by either bar.
- Trades by BTC's run against us: 0: 136 trades, 57% won, +13.9% | 1: 201, 59%, +14.9% | 2: 109, 62%, +21.7% | 3: 55, 58%, +8.7% |
  4: 40, 60%, +16.6% | 5 or more: 33, 64%, +23.4%.
- Trades by whole-market windows against us (all four coins): 0: 208 trades, 54% won, +8.3% | 1: 236, 61%, +18.0% | 2: 88, 61%, +18.4% |
  3: 30, 73%, +38.9% | 4 or more: 12, 67%.

| rule | trades | losses removed | wins removed | total | Sharpe | worst day | worst drop |
|---|---|---|---|---|---|---|---|
| flat | 574 | | | +91.6 | 13.7 | -12.9 | 17.7 |
| B2 (BTC run >= 2) | 337 | 92 | 145 | +48.8 (53%) | 9.2 | -7.9 | 13.6 |
| B3 | 446 | 51 | 77 | +72.4 (79%) | 11.6 | -13.7 | 17.1 |
| B4 | 501 | 28 | 45 | +77.2 (84%) | 11.1 | -15.9 | 20.7 |
| A4 (two whole-market windows against us) | 444 | 46 | 84 | +59.7 (65%) | 11.2 | -3.9 | 12.4 |
| A4x3 (three) | 532 | 12 | 30 | +75.9 (83%) | 12.8 | -10.9 | 16.8 |

- Why it failed: in this record the market going one way against us is where the models win MOST (two or more whole-market windows against
  us: 130 trades, 84 won, 65%). Every rule removes about two wins for each loss. A4 does make the worst day and the drop much smaller
  (-3.9 and 12.4), but only by trading less and giving up a third of the total - smaller stake does the same thing with no rule.
- What the two tests show together: the weak trades are the OTHER end - buying when the window now ending is already going our way (coin's
  run 0: 120 trades, 55% won, +9.7%; whole market 0: 208 trades, 54%, +8.3%).
- W0, stated now and seen after the fact, so forward only: skip a trade when the coin's window now ending is going our way. On this record it
  would remove about 54 losses and 66 wins - not a loss cut here by the owner's bar. It is read on 14 Dec with the counts by run (added to
  `crypto_forward_read_1214_v1.py`, section CM); it is confirmed there only if the skipped trades earn less, and the Sharpe is higher and
  the drop smaller than holding.
- The live trades (18 settled by the evening of 8 Dec, SOL 4 of 10) are too few to say the backtest pattern has changed; the 14 Dec read is
  the first fair look.
