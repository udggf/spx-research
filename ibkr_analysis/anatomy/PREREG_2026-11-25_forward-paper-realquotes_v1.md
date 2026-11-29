# Real closing quotes for the forward paper call trades (amendment to the two forward-paper plans)

Filed 2026-11-25 23:05 AEST (clock-read), BEFORE any real quote of a forward trade was pulled or seen.
Owner 25 Nov 2026: "Approved pull" (to: a small daily Databento pull of real closing quotes for only the contracts the paper books
hold, hard cap US$1 in total).

Amends: `PREREG_2026-11-25_forward-paper-feardip_v1.md` (fear-dip calls) and `PREREG_2026-11-25_forward-paper-dipbuy_v1.md`
(the call plan of books "SPY v1.1" and "SPY v1.2"). Nothing in the signals, the contracts' rules, the sizes or the review dates changes.

## Why
Both paper records price their calls with a Black-Scholes formula because no free option quote exists. A formula can be wrong by
tens of percent on a single option (skew, the bid-ask spread). With real quotes the forward record becomes a record of prices that
could have been traded.

## What is recorded (fixed now)
- **Contracts:** each paper call trade's own contract: the strike and expiry the tracker wrote. If that exact contract is not listed
  on the entry day, the nearest listed one is used, searched in this fixed order: the same strike at the next expiry dates (up to 7
  calendar days later), then strikes $1, $2, ... $5 away (lower first) at each of those expiries. The choice is made once, on the
  first run that sees the trade, from listings only (no price is looked at), and is never changed.
- **Quotes:** Databento OPRA `cbbo-1m` (consolidated best bid / ask), the minutes 15:55-16:05 New York on every session from the entry
  day to the exit day (12:55-13:05 on a half day). The closing quote is the first valid quote stamped 16:00 or later in that window,
  else the last valid one before it. Valid = bid and ask present, ask > 0, bid >= 0, bid <= ask.
- **Real result of a trade:** bought at the entry day's closing ASK, sold at the exit day's closing BID, $0.007 a share each way:
  (exit bid - entry ask - 0.014) / entry ask. Open trades are marked at the latest closing bid.
- **Size:** unchanged (fear 10% of the paper account; dip-buy call plan 10% of $10,000), with whole contracts at the real ask.

## How the reviews read it (fixed now)
- Where a trade has both real quotes (entry and exit), the REAL result is the one the review reads. The formula estimate stays in the
  record beside it.
- A trade with a missing real quote (contract not listed within the search, or no valid quote in the window) is read at the
  estimate and counted as "estimate only".
- The keep rules are unchanged: fear-dip, at >= 8 forward trades, winners >= 55% and mean > 0; dip-buy books, their own plan.
- The difference between estimate and real quote is reported for every trade (it also tells how far the 1994-2013 estimates can be trusted).

## Cost and safety (fixed now)
- Script `fwd_realquotes_v1.py`, train2 `~/fwdQ/`, one run a day by cron. It reads the trackers' output files; it never writes to them.
- Before every paid request: the free symbol check and the free cost check. A ledger (`~/fwdQ/out/spend.json`) adds every paid request.
  **Hard cap US$1.00 in total, for the life of the record**; also at most US$0.05 a run. The request that would cross either is not sent.
  Expected cost: about US$0.0001 per contract-day.
- The key is read from `~/.databento_key` (the owner's file, mode 600) and is never printed, logged or copied.
- No orders, no brokerage. Research record only; not advice.

## Operating rules added after two script reviews (25 Nov 2026 23:37 AEST, clock-read; still before any real quote was pulled or seen)
- **A call that expires before the tracker's exit day** is sold at its last day's closing bid (the rule of every backtest here).
- **Half days** are taken from a fixed list (27 Nov 2026, 24 Dec 2026, 26 Nov 2027; extended once a year), never guessed from an
  empty reply. A 13:00 quote is never used on a full day.
- **Contract choice** waits until the entry day's data is published. "Not listed" becomes final only after 3 different days of trying.
- **No quote on a published day:** tried again on up to 3 different days (a holiday ends this way), then final. Rows that came back
  with no valid quote are final at once (they would only be bought again).
- **A paid request that fails** is still counted in the ledger. No further paid request is sent in that run. The same contract-day is
  left alone after failing on 5 different days and is shown as "needs a look"; it is never turned into "estimate only" by a fault.
- **Estimate against real quote** is reported only when the exact contract the tracker named was listed.
- **A trade is "pending"** until its quotes are pulled; "estimate only" is used only when a real quote cannot exist.
- **Dip-buy trades have no estimated exit** (the tracker does not compute one), so a dip-buy trade without a real exit quote has no
  result and is counted as "without a result", left out of that book's mean.
- **Summary is per book.** "SPY v1.1" and "SPY v1.2" often hold the same contract and are never added together.
- A dry run sends only free calls and writes nothing but the log. A missing ledger stops the run.
- Tested offline with a fake data source before the first run: `test_fwd_realquotes_v1.py`, 24 checks.
