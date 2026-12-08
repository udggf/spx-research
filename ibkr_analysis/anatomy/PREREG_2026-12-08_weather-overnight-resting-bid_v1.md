# PREREG: weather - buy overnight only, with a resting bid instead of paying the ask (8 Dec 2026, 22:38 AEST by the VPS clock, Claude)

**Owner, 8 Dec:** "Try all" (review item 2).

## Known before (disclosed)
- The independent review of 8 Dec read the replay's resting-bid ("maker") totals for ALL stages: weight 0.35 +$727 (Sharpe 3.0),
  weight 0.20 -$200; stage-A trades +$1,062 at 0.35, the daytime stages about -$335. So the all-stage totals are seen. The split
  by halves, by weight for stage A alone, and the paired test below have NOT been computed.

## Data and rules (fixed now)
- Replay ledgers (train ~/a35x, from /home/replay/r12.tar.zst): R12_PAPER_EXACT_HOLD (0.20), R12A_PE_A35_FULL (0.35), R12A_PE_A50_FULL
  (0.50). Window 2025-12-01 .. 2026-09-10, EGLC <= 2025-12-10 excluded.
- Book "overnight resting bid" (ORB): only stage-A rows; a buy at the row's `maker_price` that fills only on real trades strictly
  through the price (`maker_fill_shares_strict`, `maker_fill_cost_strict`; the replay's pessimistic band). P&L = filled shares x
  (1 if the bucket paid) - cost. No fee (resting orders pay none on Polymarket). Rows with no strict fill are no trade.
- Same with the optimistic band (`maker_fill_shares`, `maker_fill_cost`, at or through the price) reported beside.

## Bars
- ORB at 0.35 PASSES the replay if: net > 0 in both halves (Dec - May, Jun - 10 Sep); paired by day against ORB at 0.20, the
  95% day-bootstrap interval (4000 draws, seed 11) of the difference is above zero; and its daily Sharpe is at least that of
  a35 as it trades now restricted to tape-backed fills (4.06 by the review).
- 0.50 reported beside; chosen over 0.35 only if its paired difference to 0.35 is above zero.
- A pass makes ORB the candidate for a forward check on the real recorded books (from 14 Nov) and then a paper book (a change to
  the weather bot, the owner's decision). A fail: no resting-bid book.

## Expected, written first
- Strict fills are few overnight (thin trading), so ORB has far fewer trades than the taker book. The stage-A edge is in the
  replay already; chance ORB at 0.35 passes all three bars ~35% (the Sharpe bar is the hard one).

## RESULT, replay (8 Dec 2026, `weather_orb_replay_v1.py` on train ~/a35x): ORB at 0.35 PASSES all three bars

| ORB, strict fills | Trades | Won | Staked | Net | Sharpe | Drop | Halves |
|---|---|---|---|---|---|---|---|
| weight 0.20 | 82 | 43% | 316 | +128 (+40%) | 1.96 | 58 | +89 / +39 |
| **weight 0.35** | 602 | 38% | 2,486 | **+1,062 (+43%)** | **5.12** | 98 | **+539 / +523** |
| weight 0.50 | 1,007 | 35% | 4,434 | +977 (+22%) | 3.66 | 178 | +511 / +466 |

- 0.35 minus 0.20: +934 [+476, +1,399]: above zero. 0.50 minus 0.35: -85 [-552, +386]: 0.35 stays.
- Sharpe 5.12 vs 4.06 for a35 as it trades now on tape-backed fills: higher.
- Optimistic fills (shown): same picture (0.35: +1,051, Sharpe 5.01).
- Caveats: the 0.35 weight was chosen on this replay; the replay's model setup is the 13 Nov one; queue position is ignored
  (strict fills need a real trade THROUGH our price, which limits that).
- Next, per the rules: forward check on real recorded books and real trades from 14 Nov, then a paper book (owner's decision).

## RESULT, forward check on real books and real trades (8 Dec 2026, `weather_orb_forward_v1.py` on the VPS): CONSISTENT, small
- a35's paper overnight trades (local before 09:00, our 9 cities, 15 Nov - 2 Dec; the recorder stopped at the 2 Dec reboot):
  137; priced on a recorded book 105 (22 bucket labels not matched, 10 without a book).
- Bid = the bot's maker price on the recorder's book at the decision minute; filled only by real trades (data-api v2) strictly
  below it within 45 min; graded on Polymarket's results.

| | Trades | Won | Staked | P&L |
|---|---|---|---|---|
| a35 as traded (paying the ask), the 105 | 105 | 30% | | +29.71 |
| resting bid, filled | 32 (30%) | 31% | 144.51 | **+63.42 (+44%)** |
| the same 32 paying the ask | 32 | | | +3.52 |
| the 73 the bid would have missed, paying the ask | 73 | | | +26.19 |

- Same direction as the replay (+43% on stake there): fewer trades, better price, about twice a35's overnight P&L here.
- Small: 32 fills in 18 days; part of the gap to the ask is different share counts (fills capped by real print size), not price.
- No bar was set for this check (the rules named it a step before a paper book). Next: the paper book itself, a weather bot
  change and restart, the owner's decision.
