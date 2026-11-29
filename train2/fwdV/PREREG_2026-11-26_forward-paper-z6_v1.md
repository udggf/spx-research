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

Research record only; not advice.
