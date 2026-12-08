# PREREG: the 1m / 5m reversal card as its own trade source, at the recorded asks (8 Dec 2026, ~11:35 AEST, Claude) - written before any ask is joined to the card

**Owner, 8 Dec:** "1m 5m as part of scorecard ... it worked in spx spy"; "keep trying". Follows `PREREG_2026-12-08_crypto-1m5m-scorecard_v1.md`.

## Fixed from the earlier test (no refit)
- Points: RSI turn +0.1, Bollinger turn +0.1, contraction breakout -0.1, solid 5-minute candle -0.1, hour turn 0, heavy volume -0.2, 1-minute run 0;
  T = 0.20. Acts when |S| >= T; side = Up if S > 0, else Down. Right 56.2% on 1,035 unseen Jan - Oct 2026 BTC / ETH windows (proxy label).

## Data
- Every 15-minute window, 16 Nov - 4 Dec 2026, four coins (1,741 each): recorded best asks about 4.5 s before the open and the actual settled
  result (`books_oldrule_rich_v1.json` BTC / ETH, `realask_solxrp_rows_v2.parquet` SOL / XRP). These markets were on the old single-price rule;
  the card's points came from the new-rule proxy. SOL / XRP were never in the card's build.
- Cost: ask + 0.07 ask (1 - ask) as all tests (the published fee, lower, shown beside). No buy above 0.60 (the live ceiling).

## Rules
- C3: buy the card's side at the recorded ask in every window where it acts.
- C3b: the same, only in windows (coin and time) where our models did NOT trade (the 574 trades are the models' set).
- C4: C3 only when the ask is at most 0.50.

## Reading
- Trades, won, mean a trade, total, t of the mean counting each 15-minute window once, Sharpe (daily, as before), weeks, by coin.
- A NEW TRADE SOURCE worth the forward read only if all hold for C3b: at least 100 trades; mean at least +4% a trade; t at least 2.0 counting each
  window once; positive in at least two of the three weeks; and HOLD + C3b together has a Sharpe no lower than HOLD alone. Nothing goes into the
  pilot without the owner; a pass is read again on the forward rows (5 Dec on) first.

## Expected, written first
- The market prices most of what 1 - 5 minute bars say: the card's side will usually cost more than 0.50, eating the 6-point edge. C3b mean
  0 to +4% a trade. Chance it passes ~15%.
