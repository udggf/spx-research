# Forward paper: the same-day call on the morning after a fear dip (lead Z6)

Filed 2026-11-26 00:43 AEST (clock-read). Owner 26 Nov 2026, before sleeping: keep trying, proceed on my recommendation.
Source: `PREREG_2026-11-26_zdte-search_v1.md`, sections Z6, Z6b, Z6c and "Count of tries".

## Why paper, and only paper
Z6 passed its pre-set rule on 15 real trades (2016-23, +63.9% of premium) and has 2 more real days (-100%, +381%). The estimate
for 1994-2015 is +26% and not clear of zero. Seven ideas were tried the same night, so one passing by luck has about a 30% chance.
Forward trades on real quotes are the only evidence that can settle it.

## Rule (fixed; identical to Z6's primary cell)
- **Signal (at the close of D):** SPY's 2-day RSI of the dividend-adjusted close, today plus yesterday, under 35, AND the VIX close
  at 30 or more. This is trigger A of Dip-buy calls v2.0 as computed by `~/fwdV/fwd_v20_tracker_v1.py`, on EVERY signal day (also
  while trigger A is holding). The tracker writes the list to `~/fwdV/out/v20_fear_signal_days.csv`.
- **Trade (on the next trading day N, if SPY has an option expiring on N):** at 09:35 New York, SPY's price from put-call parity on
  the same-day chain; the $1 strike nearest it. Buy that call at the ask stamped 09:36 (first valid quote 09:36-09:38).
  Sell at the bid stamped 15:55 (first valid quote 15:55-15:57). $0.007 a share each way.
- **Also recorded, no verdict:** the bid at 12:00 (the earlier exit that won more often in the test).
- **Size on paper:** one contract a trade; results are read as percent of the premium paid. (On a $5,000 account one contract has cost
  $100 to $400, 2-8% of the account.)
- No stop, no second entry, nothing else.

## Record
- Quotes: Databento OPRA cbbo-1m for the trade day, pulled after the fact by `~/fwdQ/fwd_z6_recorder_v1.py`, which uses the SAME
  spend ledger and limits as the closing-quote recorder (US$1.00 in total, US$0.05 a run, US$0.01 a request; the cost is written
  before each paid request). Expected cost: under US$0.001 a trade day.
- **The recorder is installed but NOT scheduled and has not been run.** Starting it is a new paid pull (cents), which I said I would
  leave for the owner's word. One line starts it (see the morning note).
- First day it would record: 23 Nov 2026 (the morning after the 20 Nov signal). SPY's rise on that day is already known, so that
  trade is marked "direction known" and does not count as forward. Forward = signal days from 26 Nov 2026.

## Reading (fixed now)
- Review after **10 forward trades** (several years at about five signal days a year, bunched). Kept if the mean return on premium
  is above zero AND at least 4 of the 10 win (the test had 8 of 15; half the trades are expected to lose most of the premium).
- Before that: each trade is only reported. No rule change, no money.
- If trigger A fails its own review first, this record stops with it: they are the same signal.

## Amendment 1 (2026-11-26 00:56 AEST, clock-read; before any forward trade exists)
A review of the recorder found four cases the rule above did not cover. Fixed now, all on the cautious side:
1. **13:00-close days** (27 Nov 2026, 24 Dec 2026, 26 Nov 2027): the exit is the bid stamped 12:55 (first valid quote 12:55-12:57).
2. **No valid exit quote at all:** the trade is counted as a total loss of the premium and flagged. (The backtest valued such a day
   at intrinsic; its one case was -101%.) A bid of zero is a valid quote and is recorded as it is.
3. **No price from put-call parity at 09:35, or no entry quote 09:36-09:38:** no trade that day, final. The 09:36 parity fallback
   in the first draft of the recorder is removed (the backtest used 09:35 only).
4. Whatever is bought is kept, so a failed step never buys the same quotes twice; at most 9 paid requests for one trade day.
Recorder after the review: `~/fwdQ/fwd_z6_recorder_v1.py` (24 offline checks pass, `test_fwd_z6_recorder_v1.py`). Still not
scheduled and never run with the key.

## What the other checks said (26 Nov, after this plan was filed)
Five other stock markets were checked for the same "session after a fear dip" rise (Z6d): the sign is right in the three with
usable opens, the size is a tenth to a quarter of SPY's, and it is not clear of zero. That lowers confidence in Z6. It changes
nothing here: forward trades decide.

Research record only; not advice.
