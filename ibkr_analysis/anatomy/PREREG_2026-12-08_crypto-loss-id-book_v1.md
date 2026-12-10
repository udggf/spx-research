# PREREG: can the order book at entry pick out losing trades? (8 Dec 2026, ~13:00 AEST, Claude) - written before any book feature is scored

**Owner, 8 Dec:** "Active look ways to identify loses if possible".

## Known before the test
- 574 live-rule trades (16 Nov - 4 Dec, old-rule settlement), scored at the published fee: +91.6, Sharpe 13.7, worst day -12.9, drop 17.7.
- 23 market-price and model inputs could not tell losers from winners on unseen days (AUC 0.516). The ORDER BOOK at entry was not among them.
- Seen already: trades bought under 0.45 were weak (32 trades, 47% won).

## Book features (recorded about 4.5 s before the open, for the side bought and the other side)
spread of our side (ask - bid); dollars at our best ask (size x ask, log); slope (price to fill $100 - ask); overround (ask_up + ask_dn - 1); our side's
mid ((ask + bid) / 2); the other side's spread; size at our ask against size at the other side's ask (log ratio).

## Rules (fixed now)
- L1 / L2: logistic regression (C = 0.3, standardised) of LOSS on the seven features; scores only from fits that never saw that UTC day (GroupKFold 6
  by day); skip the top quarter (L1) / top half (L2) of predicted loss risk.
- L3: skip when our side's spread is 2c or more. L4: skip when the overround is 3c or more. L5: skip when less than $10 sits at our best ask.

## Reading and bar (as today's loss cuts)
- AUC of the out-of-day scores; for each rule: total, Sharpe, worst day, drop, weeks, losses and wins removed. WORTH THE FORWARD READ only if all hold:
  Sharpe at least 1.0 above flat's; total at least 90%; worst drop no larger; better in two of three weeks; Sharpe beats 95% of 2,000 random skips of
  the same size (seed 0). A pass is read on the new-rule forward rows (which also hold both books) before anything changes.

## Expected, written first
- The book is thin and similar from window to window; AUC 0.50 - 0.55. Chance a rule qualifies ~15%.

## RESULT (8 Dec 2026, ~13:10 AEST): NONE QUALIFIES - the book at entry says nothing about losses (AUC 0.495)
`crypto_loss_id_book_v1.py` (train2). 51 trades lacked book fields (medians used). Losers and winners have the same medians: spread 2c / 2c,
overround 2c / 2c, slope 1.9c / 1.9c, mid 0.490 / 0.500. Out-of-day AUC 0.495.
- L1 +61.7 (67%), Sharpe 11.5; L2 +32.9, 6.9; L3 (skip spread >= 2c) +34.0, 10.3, worst day -4.3; L4 (skip overround >= 3c) +58.8, 12.9, drop 10.6;
  L5 (skip < $10 at the ask) +33.2, 8.9. All better than flat in 0 of 3 weeks.
- Against what was written first: as expected. The books before the open look alike for winners and losers. **Next:** whether the two models
  leaning opposite ways (one clears, the other points the other side) marks the losers.
