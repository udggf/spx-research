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

## RESULT (8 Dec 2026, ~16:20 AEST): ALL THREE NEW COINS WORTH THE RECORDED-ASK TEST (after a label fix)
`crypto_new_coins_v1.py` (train2). FIRST RUN USED THE WRONG LABEL: it took the start average from the 60 s AFTER the open. Checked against the
published Chainlink twap60 on 5 Dec (BTC, 40 opens): the value at t0 matches the mean of the 60 s BEFORE t0 (median gap 0.38 bp) and not the
60 s after (9.3 bp). The models' training label and the provisional Discord result already use the 60 s before. With the wrong label every coin,
SOL / XRP included, looked like noise (AUC 0.51 - 0.52). Rerun with the start = mean of [t0 - 60, t0), nothing else changed; 2,177 windows a coin:
- DOGE: S1-base AUC 0.550, side chance >= 0.55 999 windows right 57.0%; M2 0.549, 848 right 55.4%.
- BNB: S1-base AUC 0.567, 952 right 58.1%; M2 0.563, 793 right 58.8%. (the strongest of the five)
- HYPE: S1-base AUC 0.551, 1,016 right 56.5%; M2 0.550, 815 right 56.4%.
- Reference: SOL S1-base 0.550, 57.2%; XRP S1-base 0.551, 54.7% (M2 53.8%).
- Every model beats the base rate's log loss on every coin. Against what was written first: better than expected (HYPE too).
- **Next:** the real-ask read once the recorder (`ct-book5m1h` v2, DOGE / BNB / HYPE 15-minute books from 8 Dec 15:30 AEST) has 7 days: on or after
  15 Dec 16:00 AEST, the live rule unchanged (either model clears 3c over ask + 1.75c; ceiling 0.60), actual results, published fee. Bar as the
  SOL / XRP replication: at least 50 trades, mean at least +4% a trade, t at least 1.5.
- ERRATUM carried to other files today: the same wrong start window was used in `crypto_1m5m_scorecard_v1.py` (the card's 56% proxy hit rate),
  `crypto_5m_1h_models_v1.py` (5-minute / 1-hour models) and the 5-minute real-ask backtest's model. Those are being redone.
