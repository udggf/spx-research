# PREREG: busy-hour RSI-down put held to the close instead of 60 minutes (v1)

Written 8 Dec 2026 15:22 AEST, before any number. Script `rdh_train2_v1.py`, ONE run, result `rdh_result_v1.json`. Seen data: at most a candidate; it cannot raise the label of the put result.

## Why (from the failure analysis)
The review checks found the hour after the signal does fall on shares even in ordinary months (2022-23: 44c), but the 60-minute put about breaks even there: the fall is too small to pay for the put.
If the fall carries on after the hour, the same put held to the close collects a larger move for the same entry cost. If it fades, holding only adds decay. Owner: a call / put may be held to 15:55.

## Rule (fixed now)
- Signals: the filed ones (`rdp_trades_v1.csv`: busy hour, 1-hour RSI vote down; SPY 2017-23, SPX 2024-25). Nothing re-selected. 2021 and 20 Nov 2025 onward refused.
- MAIN: the first signal of the day. Same put, same entry as filed (SPY 2 strikes in, SPX 0.5% in; first valid ask at t+1..t+3). Sold at the first quote in 15:55-15:58 (bid; none = sold at zero in the harsh line).
- Parity: the 60-minute exit priced by this script must reproduce the filed returns exactly, or the run stops.

## Bar
- PASS: 60+ puts, every period with 10+ puts positive, day-unit score 2.0+. LEAN: mean above zero, 3 of 4 periods positive, score 1.0+. Otherwise FAIL. Under 40: TOO FEW.
- Hold tag, paired on the same trades (held-to-close minus 60-minute return): BETTER HOLD if the mean difference is above zero with a day-unit score of 1.5+; otherwise NOT BETTER.
- If NOT BETTER, the 60-minute hold stays the candidate's exit and holding longer is closed for this signal.

## Reported beside
Every signal held to the close; the first signal at 60 minutes; by period, year, slot, prior-day VIX above / at-or-below 20, the May 2022 - Dec 2023 puts apart;
the share move from t+1 to 15:55 beside the 60-minute move; how often the fall continued after the hour.

## Expectation, written first
About the same mean as 60 minutes with wider swings and a lower score: NOT BETTER. Earlier work found hourly moves bounce more often than they run. I would be glad to be wrong.

## RESULT (15:23 AEST, `rdh_result_v1.json`): LEAN, and NOT BETTER than 60 minutes by the paired tag. Holding longer is closed as a general exit for this signal.
Parity exact on 335. Main (first signal of the day, 152 puts, 152 days):
- Held to 15:55: +12.77% a put, 51% winners, score 1.75. Periods +10.7% (15) / +16.4% (35) / +5.4% (56) / +19.7% (46): all positive. No missing exits.
- Same puts at 60 minutes: +7.75%, score 1.67. Paired difference +5.02%, score 0.98: under the 1.5 written, so NOT BETTER. Median put does worse held (-7.7 points); a few big days make the mean.
- Every signal held to close: +9.77%, score 1.46 (60 minutes: +5.87%, 2.13).

**Where it won and lost (the mechanism).** The answer depends on fear, exactly as the review checks pointed to:
- Prior-day VIX above 20 (75 puts): the fall carries on. Shares -86c in the hour, -238c by the close. Put +24.9% held (score 2.06) against +9.0% at 60 minutes; difference +15.9, score 1.84.
- VIX 20 or below (77 puts): the fall fades. Shares -49c in the hour, only -32c by the close. Put +1.0% held against +6.5% at 60 minutes; difference -5.6.
- By year: 2020 +24.8% held (60 min +1.1%), 2022 +39.7% (+20.4%), 2025 +31.1% (+22.9%); 2023 -28.9% (-16.1%), 2024 +0.2% (+20.0%). The ordinary stretch May 2022 - Dec 2023: -7.1% held, -3.5% at 60 minutes: it loses either way.
- After a falling hour the fall continued to the close 64% of the time; after a rising hour the rise continued 62%. The hour's direction tends to persist; the size only does in high-fear markets.
- 10:35 signals are flat either way (-2.0% held, 0.0% at 60 min, 37 puts): the edge is from 11:35 on.

**Reading.** Not a better exit in general, so the candidate's exit stays 60 minutes. But both today's put tests say the same thing from two sides:
this signal is a sell-off tool. With the prior-day VIX above 20 it pays and is worth holding; at 20 or below it is about nothing after cost.
That VIX line was looked at on seen data twice now, so it is a hypothesis, not a rule. Only new days can test it.
**Next (written before any forward trade exists):** addition 3 in `PREREG_2026-12-08_card-v3-simple-and-forward-reads_v1.md`: forward shares reading of the first RSI-down signal of the day, at 60 minutes and at 15:55, split by prior-day VIX 20.
