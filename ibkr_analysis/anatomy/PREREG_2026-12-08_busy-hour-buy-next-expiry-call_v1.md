# PREREG: the busy-hour buy as a NEXT-EXPIRY call instead of a same-day call (written 8 Dec 2026 ~09:59 AEST, before any quote is bought or read)

Owner, 8 Dec 2026: "Approved 50 dollars" (for the next-day-expiry quote pull I priced at about US$0.40). Ceiling US$50; the script's
own cap is US$5 and it stops before a request that would cross it.

## Why
With out-of-period weights the 2-point call was right in direction (69% up-hours) but a losing hour cost -37% of the premium against
+22% for a winning hour; the last slot lost most. A call that expires on a later day loses less to the clock.

## Pull (paid, Databento OPRA `cbbo-1m`, the second friend's key through `friend2_db_key_v1.py`, never printed)
- Trades: the 200 rows of `hbq_trades_v1.csv` (net >= 1 with out-of-period weights, busy hour, option days of 2018, 2019-20, 2022-23).
- For each trade the whole SPY option chain (parent symbol, so no strike is chosen with later knowledge) for the stamps t .. t+3 and
  t+61 .. t+64 only. Each request is priced first (free) and reserved in a ledger and in the friend's shared ledger before the paid call.
- Files `~/mm/in/opra_spy_nextexp_busy/<day>.parquet`. Nothing else is requested; no day of 2021 or after 19 Nov 2025.

## Test
- The call: SPY, the first expiry AFTER the trade day (one to three trading days out; daily expiries exist only from late 2022).
  At-the-money strike K = the listed strike nearest SPY's close at minute t; main = K - 2 (in the money), at the money beside.
  Buy at the first valid ask in t+1 .. t+3, sell at the first bid in t+61 .. t+64 (no bid = 0), commission US$1.30 a contract both ways.
- Compared trade by trade with the same-day in-the-money call already filed for the same rows.
- Main form: 2 points (91 trades). Beside: 1 point (200), the middle slots, 14:35 alone, dollars a contract, loss on a losing hour.
- Said now: the later call costs more, so its wins and losses are smaller in percent. What can improve is steadiness.

## Words (2 points)
- BETTER: next-expiry mean return above zero in each of the three periods, AND the paired difference (next-expiry minus same-day, per
  trade, day as the unit) above zero with a score of at least 1.5.
- STEADIER: above zero in each period and its own day-unit score at least 0.5 above the same-day call's on the same trades, without the
  paired difference reaching 1.5.
- NO GAIN: otherwise. Fewer than 60 of the 91 priced: TOO FEW.

## What follows
BETTER or STEADIER: the forward record's calls are priced at the next expiry beside the same-day one (rule first). NO GAIN: the same-day
in-the-money call at the middle slots stays the form, and the option-side lever left is the dear / cheap split on forward trades.
