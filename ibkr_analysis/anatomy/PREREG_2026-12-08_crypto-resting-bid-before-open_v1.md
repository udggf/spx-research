# PREREG: a resting (maker) buy before the open, then cross if not filled (8 Dec 2026, ~11:55 AEST, Claude) - written before any book is read for this

**Owner, 8 Dec:** "Go" (option 2: a cheaper buy order resting before the open).

## Known before the test
- Makers pay no fee (docs.polymarket.com/trading/fees, read 8 Dec). The taker fee is 0.05 x p (1 - p) on BTC, 0.01 x p (1 - p) on the others.
- Only the pilot's own records hold books at two times before the open for these markets: decision books (about -4.7 s) and -20 s books since
  7 Dec 12:15 AEST, after-books at -3.5 / -2.5 / -1.5 s since 7 Dec. 356 decisions, 47 with an order by the rule (dry run and live). Small.
- A resting bid can be filled only if a seller comes down to it; fills are likelier when the price moves against the side (adverse selection).

## Rules (fixed now; same side and limit (cap) as the live rule's decision)
- E0 (now): buy at the decision-time best ask, taker fee.
- E1 (realistic timing): at the decision, rest a bid at (best ask - 1c), or at the best bid if that is higher than (ask - 1c) would allow;
  FILLED if the best ask on that side is at or below the bid at -3.5 or -2.5 s; filled at the bid, no fee. Not filled by -2.5 s: buy at the -2.5 s
  best ask if it is at or under the cap (taker fee), else no trade.
- E2 (upper bound, NOT realistic: assumes the decision were known 15 s earlier): rest at (the -20 s best ask - 1c); filled if the best ask at the
  decision book, -3.5 or -2.5 s is at or below it; else as E1's fallback.
- Results: the settled outcome from the pilot's outcomes file; orders whose window has not settled are left out.

## Reading
- Fill rate, average price paid, fee paid, mean return a trade and total for E0 / E1 / E2 on the same orders; win rate of filled against unfilled.
- E1 is PROPOSED for a small live trial (owner's call, live order path) only if: fill rate at least 20%, mean return a trade at least 1 point above
  E0's, and filled orders' win rate no more than 10 points below unfilled ones'. With under 50 orders this is indicative only; the trial itself
  would be the test.

## Expected, written first
- Asks rarely drop 1c within 1 - 2 s: E1 fill rate 5 - 15%, gain under 1 point. E2 fills more (20 - 35%) but with adverse selection.
  Chance E1 meets the bar ~15%.

## RESULT (8 Dec 2026, ~12:05 AEST): E1 DOES NOT MEET THE BAR - resting before the open costs more than it saves
`crypto_resting_bid_v1.py` (VPS, read-only). 23 settled order decisions (22 with after-books): far too few to be sure of anything.
- E0 (now): mean ask 0.505, won 61%, +21.6% a trade, total +4.96.
- E1 (rest at ask - 1c from the decision, cross at -2.5 s): filled 3 of 23 (13%), crossed 15, NO TRADE 5 (the ask had moved above the limit by
  -2.5 s); +22.5% a trade on 18 traded against E0's +22.7% on the same orders; total +4.06 against +4.96. Filled won 1 of 3; not filled 65%.
- E2 (upper bound, rest from -20 s): filled 13 of 23 (57%), +16.4% a trade against E0's +20.8% on the same orders; filled won 54%, not filled 70%.
- Against what was written first: as expected (fill 13%, no gain). Reading: waiting costs more than the fee saved - in 5 of 23 orders the ask moved
  away within two seconds, and the orders that do fill at a lower price are the ones where the price was turning against us (adverse selection,
  plain in E2). Taking the ask at the decision, as the pilot does, is the better form. **Next:** stake by coin (option 3), rule written first.
