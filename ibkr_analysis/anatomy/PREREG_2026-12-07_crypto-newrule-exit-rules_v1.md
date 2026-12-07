# PREREG: getting out early - take-profit and stop-loss on the either-model trades (7 Dec 2026, ~20:09 AEST, Claude) - written before any in-window price of the 18 days is read

**Owner, 7 Dec:** "could we have saved any lost version" (read as: could the losing trades have been saved). Earlier: "The highest Sharpe ratio, like I always say."
Owner's standing order of work: loss-cutting after inputs and models; both models are now in the rule, and he asked.

## What is known before the test
- Today's six forward signals only (minute prices read to answer him): one loser traded at 0.91 before collapsing in the last minute; one winner
  traded at 0.23 before finishing at 1.00. Nothing else of the in-window prices has been looked at. The 18-day paths are unread.
- Late-window study (this morning): a side priced about 0.95 late in the window won 93.1% in the long run.

## Data
- The 574 either-model trades of the 18 days (16 Nov - 4 Dec, four coins, margin 0.03; `crypto_realask_either_drawdown_v1.py`), entry at the recorded
  ask, actual settlement.
- In-window prices: Polymarket's own minute price history of the bought token (`clob.polymarket.com/prices-history`, fidelity 1), minutes 1 to 14
  after the open. These are market prices by the minute, NOT recorded bids: an exit is charged 2c under the minute's price (the spread seen in the
  recorded books is about 2c, so the bid is about 1c under the mid; 2c is the harsh side) and the taker fee 0.07 p (1 - p) on the sale.
  A trade whose history is missing or has fewer than 10 of the 14 minutes is held to settlement in every rule (count reported).
- An exit happens at the first minute whose price meets the level, sold at that minute's price minus 2c (not at the level: no credit for gaps
  in our favour beyond the minute's own price; a stop is sold at the minute's price, which can be far below the level).

## Rules, fixed now (flat stake; return per $1 staked at entry = proceeds / cost - 1)
- HOLD: hold to settlement (the reference).
- Take-profit TP80, TP85, TP90, TP95: sell when the minute price is at or above 0.80 / 0.85 / 0.90 / 0.95.
- Late take-profit LTP90, LTP95: the same at 0.90 / 0.95 but only from minute 10 on.
- Stop-loss SL30, SL20: sell when the minute price is at or below 0.30 / 0.20.
- Both: TP90 + SL20.

## Reading (the owner's criterion)
- Annualised daily Sharpe as in the Sharpe addition of `PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md`, plus total, worst drop, worst day.
- An exit rule is WORTH A FORWARD TEST only if all hold: daily Sharpe at least 1.0 above HOLD's; total at least 90% of HOLD's; the same sign of
  improvement in at least two of the three weeks; and still ahead of HOLD on Sharpe when the exit is charged 4c under the minute's price.
- If one or more qualify, the single best by Sharpe is named; it is NOT put into the live pilot (owner's decision) and gets a forward read on the recorded
  rows first. If none qualifies: recorded as no gain, and the next idea is named.
- Nine rules are tried on one sample: the best will look better than it is. Minute prices are coarse: a real exit needs a bid at that moment.

## Expected, written first
- Stops lower both total and Sharpe (prices swing a lot inside 15 minutes). Take-profit at 0.90 - 0.95: total about the same or slightly lower,
  Sharpe up by 0.5 to 2. Chance that a rule qualifies: about 35%.
