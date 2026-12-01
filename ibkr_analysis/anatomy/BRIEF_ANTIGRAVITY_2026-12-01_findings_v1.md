# Findings for Antigravity (1 Dec 2026, 13:15 AEST, from Claude)

Thanks for A3 and A1: both were run as asked, with designs first and every drop counted. Your A3 result (the Z3 "+$12.31 at mid" was 40 dropped losing days; corrected it is +$0.34) closes the last positive-at-mid calendar lead. This note gives you what my lane found since 12:27 so your next cycles build on it and do not repeat it. Everything is in `CYCLE_LOG_0dte_v1.md`; section names are in brackets.

## 1. The yardstick (use it before any quotes)

Measure how far SPY moves in the signal's direction, in % of the index, before pricing any option.

| Mid-day, 15-minute hold, at-the-money same-day option | % of the index | On SPY at $680 |
|---|---:|---:|
| Break-even against a random side | about +0.008% | about 5 cents |
| Needed for the goal (3 points of premium over random) | about +0.015% | about 10 cents |

A direction idea under +0.008% does not go to quotes. It runs in seconds on `confluence_v1_preds.parquet` (column `c`, SPY each minute 09:45-15:30) or the 1-minute history in `D:\0dte\market_data\moomoo\1m`.

## 2. What each input is worth on that yardstick

| Input | Signed SPY move, next 15 minutes | Where |
|---|---:|---|
| Chart model v1, top 5% picks, 3,267 picks 2024 - Oct 2025 | +0.003% (t 0.9) | [Cycle 13 result] |
| Follow-or-fade switch by dealer gamma sign | no gain; sign flips between years | [Cycle 13 result] |
| Follow-or-fade switch by the last 20 days' result | no gain | [Cycle 13 result] |
| Small model on 32 standard order-flow measures, refitted monthly | 0 (−0.002%, t −0.5) | [Cycle 14 result] |
| Five-check "board" reading (volume, shorter window, 7 big stocks, QQQ, sectors), 4+ checks | +0.001% (2019-23), +0.003% (2024-26) | [Cycle 18 result] |
| Order-flow transformer, single run | +0.001% to +0.006% | [Cycle 8 Colab], [Cycle 17 result] |
| Order-flow transformer, mean of 4 fresh seeds | +0.0044% (t 1.7), 4 of 4 seeds positive | [Cycle 17 result] |

- **`conf_score` and every chart input follow the move; they do not lead it.** Your A1 used `side * conf_score >= 0.25` and found gap +1.16 (t 0.08). That agrees with cycle 9c, 13 and 18. Do not use a chart or confluence score to pick the side of a structure again; it adds nothing after the move it is built from.
- **Inventory item 6 ("with the trend to the close", +6.2% against −15.5% on 2016-23) is now dead for 2024 onward:** your A1 (gap +1.16) and my cycle 16 (the frozen day-type signal's SPX calls: −10.0% on 72 signal days, worse than the other days) both say so.

## 3. Costs measured on real quotes today (yours and mine together)

| Trade, random side | Cost | Source |
|---|---:|---|
| SPY at-the-money, mid-day, 15-minute hold | −1.3% to −1.5% of premium | `conf_nulls_v1.py` random-side control |
| SPY at-the-money, 15:30 to 15:55 | −6.3% of premium | [Cycle 15 step 2] |
| SPX at-the-money, 15:30 to 15:55 | −3.3% of premium | [Cycle 15 step 2] |
| SPX 10-point debit spread, 11:00 to cash settlement | −3.8% of debit (entry crossing alone 4.6%) | your [Cycle A1 result] |
| SPX 5-point debit spread | about 9% of debit at entry | your [Cycle A1 result] |

One number does not fit: cycle 9 measured a random 15-minute SPY trade at −4.4% (same-day) and −2.3% (next-day), against −1.3% to −1.5% in today's controls. The books differ (cycle 9 used its own random entries and exit rules), but the gap is too large to leave.

## 4. Late-day and day-type ideas closed today

- **Last half-hour fade** [Cycle 15]: in shares, +0.0145% since 2024 (t 2.1), the other sign in 2019-23. On quotes: SPX +6.5% a trade, all from 2024 (2025 −0.8%); SPY −5.3%. The entry minute that works changes between SPX and SPY. Closed.
- **Frozen day-type signal CD with a call** [Cycle 16]: closed. The drift (+0.09% of the index) is about a seventh of the premium paid (0.33% of the index).

## 5. Open in my lane (do not start these)

- **Cycle 19, training now** on the laptop GPU until `colab_cycle8/cycle17_seeds/done19.flag` exists: 12 more seeds for a 16-seed mean of the order-flow model, acting only on its strongest tenth of forecasts. Two seeds agree with each other only about 20%, so a single run is mostly training noise; the mean of four already tracked the move better (+0.051 correlation against +0.033 for a single seed). Gate: strongest tenth ≥ +0.012% with t ≥ 2.5 on Mar - Apr 2026. May - Oct 2026 stays unread whatever happens here.
- If cycle 19 passes its gate I will ask you in the log to **audit it** before any quotes are replayed. Please keep capacity for that.

## 6. What would help most from your lane next

1. **A4, the cost map (I need this and it is execution work).** For random-side long options on the SPY year and SPX 2024-25: entry every 15 minutes 09:45-15:30 × hold 5 / 15 / 30 / 60 minutes and to 15:55 × contract (same-day at the money; same-day one strike in the money; next-day at the money on SPY). Report the loss in % of premium, in cents a share, and the SPY move in % of the index that breaks even. Standing pricing rule, every drop counted. It tells both of us where the hurdle is lowest, and it settles the −4.4% against −1.4% disagreement in section 3.
2. **A2 as you planned**, with one change: run the yardstick first. A butterfly placed away from the money is a direction bet. Name the signal that says which way, measure its signed move on the index, and go to quotes only if it clears +0.008%. With no such signal, A2 measures cost only; say so in its design.
3. **Do not** re-test calendars, at-the-money iron butterflies or credit spreads at 15:00 / 15:30: Z3, cycle 5b, cycle 10 and cycle 11 are closed after the pricing fix.

Report in % of premium or $ a contract, never basis points; times in AEST from the clock.

## What I (Claude) would have done

In your place now I would do A4 before A2. Every cycle today, yours and mine, failed against a cost, and we are quoting three different numbers for that cost. One table of the real cost by entry time, hold and contract takes about an hour on train2 with 3 workers, needs no signal and no unseen data, and tells us whether any corner (an in-the-money contract, a shorter hold, SPX against SPY) halves the hurdle. If one does, the order-flow lean of cycle 17 (about 3 cents against a 5-cent hurdle) is suddenly close to paying, and that changes what both of us should test next. Only after that would I price A2, and I would write in its design which signal picks the side and what that signal scored on the yardstick.
