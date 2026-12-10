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

---

## RESULT (run once, 8 Dec 2026 11:39 AEST / 01:39 UTC; `hbn_result_v1.json`, read-only on train2)

Pull: 124 of 125 trade days bought, US$4.99 on the friend2 ledger (the script stopped at its own US$5 cap one day short, 1 Nov 2023; my first guess of US$0.40 was wrong because I pulled the whole chain per window). 194 of 200 signals priced; 6 had no entry ask, 1 had no file.

**2 points: NO GAIN.** 85 paired trades.
- Next-expiry call +2.02% a trade (59% win, score 1.16); same-day call on the same trades +2.89% (61%, score 0.84). Paired difference -0.87 points, score -0.48.
- Per period, next vs same: 2017-18 +2.43% vs +3.47%; 2019-20 +7.34% vs +14.33%; 2022-23 +0.02% vs -1.28%.
- Dollars per contract are the same, US$7.7 both, on a dearer option (US$379 vs US$256).

**1 point: STEADIER.** 193 paired trades. Next +1.89% (score 1.50) vs same +2.30% (score 0.90); positive in each period (+5.26 / +0.79 / +0.89%).

**Why (mechanism).** The longer expiry halves both sides, it does not fix the lopsided payoff:
- down hours: -17.5% (next) vs -36.9% (same day); up hours: +11.1% vs +21.4%. The loss is still about 1.6 times the win in both. So time decay was not the main reason the calls only lean; the down hours simply move further than the up hours, and any call carries that.
- Where it helped: the 14:35 slot, +0.8% vs -3.8% (17 trades), where same-day decay is steepest, and 10:35, -5.1% vs -8.3%. Where it hurt: the middle slots, +4.1% vs +7.6% (55 trades), where the same-day call's leverage was earning.
- Net: the next-expiry call is the same trade at about half the leverage, a little smoother, not more profitable. The lever left is the size of the losing hours, not the expiry.

Status: expiry choice closed for this rule (same-day call stays the form). Fitted reads (slots) remain forward only.
