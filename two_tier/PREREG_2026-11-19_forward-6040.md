# Pre-registration: forward paper record, 60/40 rebalancing option trade (19 Nov 2026, before the first record)

Owner, 19 Nov 2026: "Go" (forward record + Antigravity search; locked 2024 stays closed). Backtest:
`PREREG_2026-11-19_layer2-6040-rebalancing.md` (FAIL, -$0.29 a trade; short-gamma days +$29.08, t 1.5, n 267, found by
looking, so it can only be judged on new data). Paper only: no orders, no broker, no keys.

**Where / how.** train2, `~/fwd6040/fwd6040.py`, cron Mon-Fri; the script acts only between 16:05 and 16:25 ET on a US
trading day. Data: CBOE delayed option chains (free, about 15 minutes late, so a 16:10 ET snapshot shows about 15:55
quotes) for SPY and TLT; Yahoo daily closes and dividends (SPY, TLT) for the signal history. Raw snapshots are kept.

**Signal (same as the backtest, constants fixed).** 60/40 SPY / TLT Threshold (average over delta 0.0-2.5%) and Calendar
signals, dividends added back for both funds, history from Yahoo closes (state starts at 60% on 2025-11-03, one year of
warm-up before the first record), today's leg from yesterday's close to the snapshot price. zT = Threshold / 0.00385,
zC = Calendar / 0.01014 (the 2016-2017 SDs used in the backtest); s = zT + zC x week4 (last 5 trading days of the month).
Dealer gamma at today's open, as `ml/build_gex.py`: contracts expiring within 60 days, strikes within 10% of the open,
open interest from today's snapshot (known before the open), implied volatility from the previous snapshot, dealers long
calls and short puts; short gamma = net < 0.

**Trades (one contract each, paper).** When |s| >= 1: s >= 1 buy the at-the-money put, s <= -1 the call; strike = snapshot
SPY price rounded to the dollar; expiry = nearest at least 1 business day out. Entry at the ask + $0.65; exit at the next
trading day's snapshot at the bid - $0.65 (floored at intrinsic; intrinsic if the contract is missing). Also recorded:
the last-trade version (last + / - $0.01), as in the backtest.
- **R2 (the candidate):** trades on short-gamma days only.
- **R1 (cost check):** every |s| >= 1 trade.

**Judgment.** R2 passes when, on the quote prices: mean $ a trade > 0 with t >= 2 (week-clustered), mean > 0 in each half
of the record, and the mean beats buying the call on the same days. **Power (stated now): about 40 R2 trades a year; at
the backtest's +$29 (likely optimistic) and a per-trade SD near $200, t = 2 needs about 190 trades, i.e. 4-5 years.** So
this record will mostly measure real costs (quotes vs last trades) and early drift; it cannot confirm R2 quickly.
Reviews: a health check at the 28 Nov - 5 Dec checkpoint (records written, no gaps), then quarterly. No rule changes
after the first record; a broken data feed may be fixed (logged), not the rule.

## Amendment 1 (19 Nov 2026, owner "Go", before the first real record)
Two extra paper lines on the same trade days (R1 / R2 split kept), for information; R2 above stays the judged rule:
- **L-stock (no option costs):** a position in SPY in the trade's direction from the entry snapshot price to the next
  trading day's snapshot price, dividends added back (paid when short). Recorded in bp and in $ per 100 shares; no fees.
  Shows the edge before any option cost.
- **L-spread (debit vertical, $5 wide):** call side buys the K call and sells the K+5 call; put side buys the K put and
  sells the K-5 put; same expiry as the single option. Entry: long leg at the ask, short leg at the bid; exit: long leg at
  the bid, short leg at the ask (each floored / capped at intrinsic; intrinsic if missing); $0.65 per leg each way
  ($2.60 a round trip). Width fixed at $5 now; no other widths will be tested on this record.

## Amendment 2 (19 Nov 2026, owner "do it", before the first real record)
- **L-long (6-10 day option):** on the same trade days, the same side and strike (at the money), but the nearest expiry with
  6 to 10 business days left; same 1-day hold, ask in / bid out (bid floored at intrinsic; intrinsic if missing), $0.65 a
  contract each way. Information only, beside the judged R2 single option. Motivation (`ml/decay_1to10.log`, 2022-23,
  descriptive): per-day decay is lower for 6-10 day options, but they cost about 2.5x a 1-day option per contract.

## Amendment 3 (2026-11-19, owner approved)
- Added separate additive paper line **E1 (Fed press-conference reversal)** in `~/fwd6040/e1_fomc.csv` on scheduled FOMC
  rate-decision days (`14:29 -> 15:20 ET`, SPY/MES direction only, no options), governed by its dedicated
  pre-registration `PREREG_2026-11-19_forward-e1-fomc.md`. Existing 60/40 `signals.csv` / `trades.csv` and cron schedule
  remain unchanged.
