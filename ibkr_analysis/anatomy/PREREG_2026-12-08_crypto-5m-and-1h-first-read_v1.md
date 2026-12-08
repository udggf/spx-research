# PREREG: first read of the 5-minute and 1-hour Up/Down markets at the recorded asks (8 Dec 2026, ~12:25 AEST, Claude) - written before any return is computed

**Owner, 8 Dec:** "can we try for 5m do we have edge ? Or 1 hour".

## What exists (looked at for structure only, no returns)
- 5-minute: recorder `hs5m_v1.0` on the VPS since 20 Nov (BTC only): 5,173 decisions, 1,605 with a book read about 0.8 s before the open, its own
  paper ledger `data/hs5m_paper/paper_updown.csv`. Its model is the old head-start idea (the move already made before the open), built for the old
  single-price rule.
- 1-hour: recorder `hourly_rec_v1.1` since 25 Nov (BTC, ETH): 618 rows, 458 with books, the recorder's own chance `p_hat`, outcomes in
  `data/hourly_book/outcomes.jsonl`; fee rate 0.01. Its rules check says the hourly markets do NOT use the "greater than or equal to the price at the
  beginning" wording: a different rule from the 15-minute markets. The hourly model `hourly_hs_v1` was rejected on review on 25 Nov.

## Reads, fixed now
- R5: the 5-minute recorder's own paper ledger as it stands: trades, won, mean a trade, total, by week, and before / after 4 Dec (the rule change).
- R1h: the 15-minute real-ask rule applied to the hourly recorder's `p_hat`: buy the side p_hat favours when p_side >= ask + 0.01 ask (1 - ask) + 0.03
  and ask <= 0.60; hold to the recorded outcome. Trades, won, mean a trade, total, t, by coin.

## Reading
- Either line is WORTH BUILDING a proper model for (as the 15-minute model was built) only if it shows at least +4% a trade on at least 50 trades with
  t at least 1.5. Otherwise the answer is "no edge with what we have", and the next step is named: a model built for that horizon on the new rule,
  read at the recorded asks.

## Expected, written first
- Both recorders run older ideas (head start; a fair-value guess the review rejected). Chance either shows an edge ~15%.

## RESULT (8 Dec 2026, ~12:40 AEST): NO EDGE WITH WHAT WE HAVE on either horizon
`crypto_5m_1h_first_read_v1.py` (VPS, read-only; one fix after the first run: the hourly book is stored as books["D"]["up" / "dn"], the first run
found no book and made no trades).
- R5 (5-minute recorder's own paper ledger, BTC): 99 trades, won 47%, mean ask 0.535, -13.5% a trade, t -1.40. Before 4 Dec 93 trades -16.1%;
  from 4 Dec 6 trades +26.5% (too few). Weeks: -16.3% / -19.9% / -3.1%.
- R1h (real-ask rule on the hourly p_hat, decision-time book): 68 trades, won 43%, mean ask 0.463, -8.2% a trade, t -0.63; BTC 49 -11.8%, ETH 19 +1.3%.
  The hourly p_hat barely leaves 0.50 (median 0.508).
- Rules now (read from Gamma today): the 5-minute AND the 1-hour markets use the same rule as the 15-minute ones (Chainlink 60-second TWAP at the end
  >= at the start). The hourly recorder's rules check still looks for the old wording and marks them "lacks", which is out of date, not a block.
- Against what was written first: as expected (old ideas, no edge). **Next:** build a model for each horizon the way the 15-minute one was built
  (Binance 1-second proxy of the new rule, points / trees fitted on 2025, checked on unseen 2026 months), then read it at recorded asks: the hourly
  recorder already keeps a decision-time book for every BTC / ETH hour; the 5-minute recorder keeps books only when its own signal fires, so a
  book for every 5-minute window would need a recorder change (owner's call).
