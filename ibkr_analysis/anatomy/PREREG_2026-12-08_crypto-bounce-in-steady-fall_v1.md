# PREREG: buying the bounce inside a steady fall (or the dip inside a steady rise) (8 Dec 2026, ~17:30 AEST, Claude) - written before any trade is split by it

**Owner, 8 Dec:** after live SOL losses overnight and the 17:15 ETH / SOL UP orders, "Why did it buy those when 1m candle showed no rebound".
Claude had said this rule would be written for the 14 Dec read and had not written it; this file is that rule, written now, before the backtest
split or any forward row is looked at for it.

## The case
- A reversal trade: the side bought is against the coin's last 15 minutes (Up after a 15-minute fall, Down after a rise).
- In a steady move: the last 60 minutes moved the same way as the last 15, and the last 15 minutes moved at least 40 bp.

## Rules (fixed now)
- B1: skip such trades.
- B2: such trades need 2c more edge (their cap 2c lower); other trades unchanged.

## Reading
- Backtest (574 live-rule trades, published fee): the case's trades, won, mean a trade, against the rest; B1 / B2 by the loss-cut bar (Sharpe +1.0,
  total >= 90%, drop no larger, two of three weeks, 95% of random skips). This backtest look is a first look only.
- The judge is the 14 Dec forward read on the new-rule rows: confirmed only if the case's trades earn less a trade than the rest AND B1 or B2 has a
  higher Sharpe than the live rule there. Nothing changes in the pilot without the owner.

## Expected, written first
- Most of the models' trades are reversals and they earn; the steady-move subset may be weaker, but the backtest showed reversals earn in both
  regimes. Chance B1 or B2 qualifies on the backtest ~15%; confirmed forward ~20%.

## BACKTEST FIRST LOOK (8 Dec 2026, ~17:40 AEST): the case is NOT a weak spot - it did better than the rest
`crypto_bounce_steady_fall_v1.py` (train2). The case: 177 of 574 trades, won 63%, +19.2% a trade, total +34.1; the rest 397, won 58%, +14.5%.
By coin in the case: BTC 53 +23.1%, ETH 23 +35.6%, SOL 46 +26.8%, XRP 55 +2.3%.
- B1 (skip the case): +57.5 (63%), Sharpe 11.4 vs 13.7, removed 65 losses and 112 wins; 0/3 weeks. B2 (2c more edge): +66.8 (73%), 10.9. Neither qualifies.
- Against what was written first: as expected for the rules; the case itself is stronger than expected. Reading: buying the bounce after a steady
  fall is where the models earn most, SOL included; last night's SOL losses and the 17:15 pair are the normal losing side of it.
  The 14 Dec forward read still checks B1 / B2 (unchanged) on the new-rule rows; the read script and the row export gain r15m / r60m for it.
