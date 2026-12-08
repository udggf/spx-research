# PREREG: do the frozen models call direction on DOGE, BNB and HYPE? (8 Dec 2026, ~15:40 AEST, Claude) - written before any new-coin data is scored

**Owner, 8 Dec:** "keep trying for new leads". Polymarket runs 15-minute Up / Down markets for DOGE, BNB and HYPE on the same Chainlink 60-second
TWAP rule (read from Gamma today); Binance has 1-second files for all three. More coins = more trades that do not move together.

## Data
- Binance 1-second and 1-minute files, 25 Oct - 6 Dec 2026 (fetched today). Windows from 1 Nov to 5 Dec; BTC alongside each window for the cross inputs
  (the live input code `newrule_feats.py` uses BTC for every non-BTC coin, as for SOL / XRP).
- Label: the new rule by our proxy (average price of the window's last 60 s >= of its first 60 s, Binance 1-second).
- Models: the live frozen S1-base and M2 (fitted on BTC / ETH only; never saw these coins). SOL and XRP run through the same pipeline as a reference.

## Reading
- Per coin: log loss against the base rate, AUC, and hit rate where the side chance >= 0.55, for S1-base and M2.
- A coin is WORTH ADDING TO THE RECORDED-ASK TEST only if, for at least one model: AUC >= 0.53 AND hit rate >= 54% where side chance >= 0.55 on at least
  300 windows. Its real-ask test then uses the recorder's books (ct-book5m1h v2 records DOGE / BNB / HYPE 15-minute books from 8 Dec 15:30 AEST) once
  7 days have built up; nothing goes into the pilot without that test and the owner.

## Expected, written first
- SOL / XRP carried the edge from BTC / ETH; DOGE and BNB are similar large coins (likely carry it); HYPE trades differently (it lives on Hyperliquid,
  its Binance market is younger and thinner). Chance DOGE passes ~55%, BNB ~50%, HYPE ~30%.
