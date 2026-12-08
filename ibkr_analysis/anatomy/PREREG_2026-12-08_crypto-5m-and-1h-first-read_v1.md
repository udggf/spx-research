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
