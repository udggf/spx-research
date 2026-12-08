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
