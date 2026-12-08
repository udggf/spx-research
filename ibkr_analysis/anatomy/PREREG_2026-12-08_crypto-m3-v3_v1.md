# PREREG: M3 version 3 - chart structure TOGETHER WITH the settlement-side inputs, one model (8 Dec 2026, 20:17 AEST by the VPS clock, Claude) - written before v3 is fitted

**Owner, 8 Dec:** "V3 for m3" (after: M3 v2's win rate at real prices is too low - 53.5% - and asking it for more edge does not raise it).

## Why this design
- v2 reads direction (AUC 0.553 on the unseen Mar - Oct 2026) but the market already prices most of what candle structure shows. S1-base and M2 win
  more (58.6% / 61.4%) because their inputs include the settlement side: where the price sits against the 60 seconds that form the start average.
- On the same unseen months S1-base (walk-forward) has AUC 0.5575, log loss 0.68811; M2 0.5582 / 0.68805 (measured before this was written).
- v3 asks: does chart structure ADD to the settlement-side inputs when both are in one model? If yes, v3 is a better core model than S1-base, with
  S1-base's kind of win rate; if no, structure has nothing left to give beyond what the pilot already uses.

## Inputs and models (fixed now; XGBoost depth 3, 300 trees, rate 0.05, subsample 0.8; fit BTC + ETH 2025 with mirror training; nothing tuned on 2026)
- v3 = v2's 74 inputs + S1-base's 22 inputs (H30 / H60 / H90, late share, last 5 s, 60-second range, moves over 1 - 240 minutes, RSI, volatility,
  volume ratio, taker shares, the other coin's head start and 5-minute move, hour, weekday, coin flag), from the development panel.
- S1m (the fair comparison) = S1-base's 22 inputs alone, same fit year, same mirror training.
- Mirror for S1's inputs: head starts, last-5-s and all moves sign-flipped; RSI -> 100 - RSI; taker share -> 1 - share; the rest unchanged.

## Reading and bars
1. Unseen months Mar - Oct 2026 (BTC + ETH, 47,040 windows): log loss, AUC, right where side chance >= 0.55 and >= 0.60, share saying Up.
   **v3 is A BETTER CORE MODEL only if** AUC >= S1-base walk-forward's 0.5575 + 0.003 AND log loss < 0.68811 AND AUC >= S1m's + 0.003 (so the gain is
   from structure, not from the mirror or the fit year).
2. Alone at the recorded asks, 16 Nov - 4 Dec, four coins, actual settlement, the 7 Dec test (side chance >= ask + 0.07 p (1 - p) + 0.03):
   **v3 is a pilot candidate only if** bar 1 holds AND it passes the 7 Dec bar (>= 100 trades, >= +4%, t >= 1.5) AND wins at least 58.6% AND earns at
   least +11.2% a trade (S1-base's figures on the same test).
- Both: an independent review, then recorded-only, then the forward read, then the owner. Bar 1 only: recorded-only. Neither: the structure line
  is closed as "nothing beyond what S1-base and M2 already use", and the next test is named.

## Expected, written first
- Structure overlaps S1-base's inputs (v1 correlated 0.69 with S1-base). AUC gain over S1m +0.001 to +0.004. Chance bar 1 holds ~30%; both ~12%.
