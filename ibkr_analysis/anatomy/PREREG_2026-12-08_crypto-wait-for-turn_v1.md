# PREREG: wait for the turn - (A) no bounce buy while the last minute still runs against us; (B) buy mid-window after a bottom shows (8 Dec 2026, ~17:50 AEST, Claude) - written before any split or print is scored

**Owner, 8 Dec:** "write up and test now ... You enter without knowing that the momentum of one minute is going down and it hasn't dropped to the
bottom, or say there's no sign yet."

## Known before the test
- 574 live-rule trades (published fee): +91.6, Sharpe 13.7. Bounce buys in a steady fall earn MORE than the rest (+19.2% vs +14.5%).
- Confirm-then-enter at minute 1 / 2 (never-ahead test, C1 - C4): avoided most never-ahead losses, kept 11 - 22% of the profit. That rule asked only
  "not behind at minute k"; it did not look for a bottom-and-turn in the coin's own price. Not tested: (A) and (B) below.

## (A) Before the open: the last minute's direction at the decision (574 trades, published fee)
- r1m = the coin's last 1-minute move at the decision (live input). "Still against us" = r1m < 0 for an Up buy, > 0 for a Down buy.
- A1: skip a trade when the last minute is still against us. A2: the same, only for reversal trades (side against the last 15 minutes).
- A3: skip when the last 30 s still run against us (H30 = price now minus its 30-second average, signed by side, < 0).
- Bar (loss-cut): Sharpe +1.0, total >= 90%, drop no larger, two of three weeks, 95% of random skips. Pass -> 14 Dec forward read.

## (B) In the window: buy after a bottom shows (real taker prints, actual results)
- Data: every taker print of the BTC / ETH 15-minute markets: new rule 4 - 6 Dec (`prints_dev_dec4_6_v1.json`, 442 windows; the judge) and old
  rule 16 Nov - 4 Dec (`prints_oldrule_nov16_dec4_v1.json`, 3,572 windows; second look). Binance 1-second prices for the coin.
- Start = the start average (new rule: mean of the 60 s before the open; old rule: price at the open). At check second s in {180, 300, 420}:
  fallen = price at s is at least 10 bp below the start; bounce = the last 60 s rose at least 3 bp and the last 10 s are up. (Mirror for a rise.)
- B1: when fallen AND bounce, buy UP (mirror: DOWN) at the first taker BUY print of that token in [s + 1, s + 15], price <= 0.90; hold to the
  result; one entry per window (the first check that fires). B0 (the comparison): fallen alone, no bounce, same entry.
- Return per $1 = won / (price + fee) - 1, fee 0.07 p (1 - p) and the published fee beside it. Windows are the unit (t over windows).
- WORTH A FORWARD DRY RUN only if, on the new-rule windows: B1 has at least 30 entries, mean at least +4% a trade, AND more a trade than B0; and the
  old-rule look is not negative. Nothing goes live from this.

## Expected, written first
- (A): buying the bounce early is how the edge is earned; waiting for the turn skips winners. Chance an A rule qualifies ~15%.
- (B): mid-window prices follow the coin within a second; a visible bottom is already in the price. Chance B1 is worth a dry run ~15%.

## RESULT (8 Dec 2026, ~18:05 AEST)
`crypto_wait_for_turn_v1.py` (train2).
**(A) Waiting for the 1-minute turn before the open is exactly wrong: the trades bought while the last minute still ran against us are the best ones.**
- Last minute still against us: 321 trades, won 64%, +24.9% a trade. Already turned our way: 253 trades, won 53%, +4.6%.
- A1 (skip while still against us): +11.6 (13% of the profit), Sharpe 3.6. A2 (only reversal trades): +32.2 (35%), 9.1. A3 (last 30 s): +40.5 (44%), 7.7.
  None qualifies. Reading: the price is cheapest while the selling is still going on; once the turn shows, the market has already moved the price.

**(B) Buying mid-window after a bottom shows: meets the written bar on the new-rule windows, but the evidence is weak.**
- New rule (4 - 6 Dec, 442 windows): B1 124 entries, won 26% at a mean price of 0.278 (buying the side that has fallen behind), +5.7% a trade at
  fee 0.07 (+8.3% published fee), t 0.24. B0 (fallen, no bounce) 403 entries, -6.2%. By check second B1: 180 s -16.7% (33), 300 s +14.3% (50),
  420 s +13.1% (41).
- Old rule (16 Nov - 4 Dec, 3,572 windows): B1 413 entries, won 25% at 0.242, +2.3% (t 0.19); B0 2,199 entries, -5.6% (t -1.37).
- By the written bar: MET (>= 30 entries, >= +4%, above B0; old rule not negative) -> WORTH A FORWARD DRY RUN. Honest size: t 0.24 on 124 entries
  is indistinguishable from zero; the bounce signal separates B1 from B0 by about 12 points a trade in both samples, which is the part worth
  checking. These are long-shot buys (won 1 in 4 at about 0.28): wide swings.
- **Next (written now):** the forward dry run needs no live code - the same rule, unchanged, read on the public taker prints of BTC / ETH windows from
  7 Dec on (fetched after the fact) with Binance 1-second prices, at the 15 Dec read. Confirmed only if B1 again earns more a trade than B0 and is
  above +4% on at least 100 entries.
