# PREREG: the frozen models fed Chainlink prices instead of Binance prices (8 Dec 2026, ~15:00 AEST, Claude) - written before any Chainlink-fed input is computed

**Owner, 8 Dec:** "Switch to chainlink for the model maybe".

## Why and what is possible
- The markets settle on Chainlink; every model input is Binance. Chainlink seconds exist only from 16 Nov (VPS `data/rtds`, to 30 Nov 13:48 UTC) and
  1 Dec 12:05 UTC on (train2 AG-1 ticks) - about three weeks, too little to retrain. So the test keeps the frozen models (S1-base, M2) and swaps
  the PRICE inputs only.

## Inputs (as `newrule_feats.py`, the live code)
- Binance-fed (now): seconds = Binance 1-second bars; minute closes = Binance 1-minute closes; volume and taker share = Binance.
- Chainlink-fed: seconds = Chainlink spot each second (mid = high = low = the price); minute closes = the Chainlink price at each minute's last
  second; volume and taker share stay Binance (Chainlink has none); the other coin's inputs (x_H60, x_r5m) from the other coin's Chainlink prices.
- Windows: every 15-minute window of the four coins from 16 Nov to 4 Dec 2026 with Chainlink seconds for t0 - 90 to t0 - 6 and minute prices for the
  previous 5 hours; recorded asks and actual results as `crypto_cap_real_fee_v1.py`.

## Reading
- (a) Log loss and AUC of each model on the actual result, Binance-fed against Chainlink-fed, same windows.
- (b) The live rule (either model clears 3c over ask + fee 0.07; buy at the ask; published fee scored) on the same windows: trades, won, mean a trade,
  total, Sharpe, worst day, drop.
- CHAINLINK-FED IS WORTH THE FORWARD READ only if both hold: log loss lower than Binance-fed for at least one model, AND the live rule's Sharpe
  higher than Binance-fed's by at least 1.0 with total at least 90%. The forward read (new-rule rows from 7 Dec, Chainlink from the AG-1 ticks) is
  the judge; a switch in the pilot needs a live Chainlink feed on the VPS and the owner.

## Expected, written first
- The models were fitted on Binance inputs; Chainlink lags Binance by about a second and is smoother, so second-level inputs (H30 / H60 / last5)
  shift. Expect slightly WORSE log loss (inputs off the training distribution) and a similar or lower Sharpe. Chance it is worth the read ~15%.
