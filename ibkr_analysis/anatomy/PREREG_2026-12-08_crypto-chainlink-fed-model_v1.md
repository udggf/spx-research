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

## RESULT (8 Dec 2026, ~15:30 AEST): NOT WORTH THE FORWARD READ - Chainlink prices make the same models worse
`crypto_chainlink_fed_model_v1.py` (train2; frozen models and `newrule_feats.py` copied from the VPS; one fix after the first run: the fee array
had the wrong length; the model figures printed before it did not change). 4,757 coin-windows with both feeds, asks and a result.
- Check: Binance-fed S1-base against the walk-forward file (BTC / ETH): correlation 0.974.
- S1-base: log loss 0.68158 Binance-fed, 0.68295 Chainlink-fed; AUC 0.588 / 0.581. M2: 0.68322 / 0.68433; AUC 0.580 / 0.575.
- Live rule: Binance-fed 413 trades, won 66.1%, +29.1% a trade, total +120.2, Sharpe 29.9; Chainlink-fed 420, won 61.4%, +20.3%, +85.1, Sharpe 20.4.
- CAUTION on the levels: these are the FORWARD SNAPSHOT models, fitted on data that may include these weeks (in-sample), so both feeds' levels
  are flattered (the walk-forward 574-trade set earns +16.0% a trade). The comparison between feeds uses the same models and windows.
- Against what was written first: as expected (worse). Reading: the models learned Binance's second-by-second shape; Chainlink's smoother,
  slightly late price throws the short-horizon inputs off. Switching the feed hurts. What may still help is Chainlink as an EXTRA input beside
  Binance (the gap, tested above, held on 1 - 4 Dec), which needs a model refit with Chainlink history - too short now (about three weeks);
  written for later: refit with the gap as an input once six weeks of Chainlink seconds exist (mid-January), judged walk-forward.
