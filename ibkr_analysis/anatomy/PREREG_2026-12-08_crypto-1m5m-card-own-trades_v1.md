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

## RESULT (8 Dec 2026, ~11:50 AEST): FAILS - at the real asks the card loses money
`crypto_1m5m_card_own_trades_v1.py` (train2; one fix after the first run: the combined-Sharpe line read a table the loader had renamed; the
per-rule figures were already printed and did not change). 6,964 windows; the card acts on 9.2%; 585 with an ask at or under 0.60.
- The card's own hit rate on these windows against the ACTUAL result: 51.5% (641), not the 56% it showed on the new-rule proxy in Jan - Oct 2026.
- C3: 585 trades, won 49.6%, mean ask 0.510, -6.2% a trade, -36.5, Sharpe -7.1. C3b (windows the models did not trade): 504, won 48.0%, -9.3%,
  -46.9, t -1.96, Sharpe -9.5; at the published fee -7.2%. C4 (ask <= 0.50): 246, won 44.7%, -5.4%. By coin (C3b): BTC +1.7% (137, t 0.2),
  ETH -8.0%, SOL -26.1%, XRP -6.5%. HOLD + C3b: Sharpe 12.0 -> 4.0. Bar not met on any line.
- Against what was written first: worse than expected (mean expected 0 to +4%).
- Reading: two things differ from the check months. (1) These 16 Nov - 4 Dec markets settled on the OLD rule (a single price at the open and the
  close), while the card's points and its 56% came from the NEW rule's 60-second averages; a reversal that starts in the first minute counts
  differently under the two. (2) At about 0.51 a share, 51.5% does not cover the price and fee. **Next, written before those rows are read:** on
  the new-rule forward rows (5 Dec on; the pilot records both books for every coin and window), C3 is read again at the 14 Dec read with the
  same frozen card and the same bar. Until then the card is not a trade source.

## RERUN WITH THE CORRECTED CARD (8 Dec 2026, ~17:00 AEST): still FAILS
`crypto_1m5m_card_own_trades_v2.py` (card v2 points, T = 0.10). Card right 52.9% where it acts (2,068). C3 1,870 trades, won 51.9% at 0.526, -4.2% a
trade; C3b 1,681, -3.5% (published fee -1.3%), t -1.25; C4 (ask <= 0.50) +0.5%. No line meets the bar. The 14 Dec read uses the v2 card (changed
before any forward row is read). The busy-hour gate test used the v1 card and is superseded by this; the card line is closed unless the 14 Dec read
says otherwise.
