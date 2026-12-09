# PREREG: research batch 5, four free practitioner reads (morning VWAP hold, prior-day sweep and reclaim, round numbers, 80% rule) (v1)

Written 9 Dec 2026 ~22:00 AEST, before any of these numbers is computed. Owner, 9 Dec: "All approved ... Test one by one". Source:
`RESEARCH_2026-12-09_deep-research_trend-type-factors_72_v1.md` F10, F43, F18 / F44, F27 / F52 (rated moderate to anecdotal there).
US$0. [fill] = my choice where the source is open.

## Shared protocol
Exactly as batch 3 / 4 (data and guard, train shown, judged 2017/19/22 one run, ties wrong, coverage over legal bars, day-clustered
bound, PASS = 55.0%+, +2.0 over always-up, LCB above 52.0%, 53.0%+ each judged year, coverage 10.0%+).

## The reads
1. **MORNING VWAP HOLD** (F10): 5-minute decisions 09:45-11:30 (legal, 22 a day). Band = 0.3 x med20 of the 15-minute high-low range
   at that slot [fill, for 0.3 x ATR15m]. Up: the day's high so far is above VWAP, the 5-minute bar's low is within [VWAP, VWAP + band]
   and its close is at or above VWAP -> call up. Down: mirror (day's low below VWAP, bar high within [VWAP - band, VWAP], close at or
   below VWAP) -> call down. H1 15 minutes [fill], H2 60 minutes.
2. **PRIOR-DAY SWEEP AND RECLAIM** (F43): 5-minute decisions 09:40-15:50. Previous regular-session high / low (previous day in the data,
   at most 4 calendar days back). A bar trading below the previous low but closing back above it -> call up; above the previous high
   but closing back below it -> call down. Only the first such bar per side per day [fill]. H1 30 minutes, H2 60 minutes.
3. **ROUND NUMBERS** (F18 / F44): 5-minute decisions 09:40-15:50; N = whole dollar. Close within (N - 0.10, N) and up over the last 15
   minutes -> call down (stall under the number); close within (N, N + 0.10) and down over the last 15 minutes -> call up (support).
   H1 15 minutes, H2 60 minutes.
4. **80% RULE** (F27 / F52): previous day's value area = the price band holding 70% of the previous session's volume, built from
   1-minute volume at typical price in 10-cent bins, grown out from the busiest bin. Open above the previous VAH, then two 30-minute
   bars in a row close inside the value area -> call down at that second close (first time only); open below VAL, the same -> call up.
   H1 30 minutes, H2 to 15:55. Legal bars: one per day (days without a trigger count as one bar with no call).

## Expectation, written first
All FAIL: the source itself rates 1 moderate and 2-4 anecdotal; SPY's short-horizon reversal favours 2 and 3 slightly, 1 and 4 not.

## What follows
Any PASS: money test, rules first. All FAIL: the free tier-1 / tier-3 lists are done; the session report sums up what is left (paid
data: buyer/seller-signed option flow is now free on disk and goes into the next search; real dealer positioning is paid).

## Files
`rb5_train2_v1.py` (one run; refuses if `rb5_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~22:10 AEST, one run, `rb5_result_v1.json`): all four FAIL
Judged (right % vs always-up on the same bars):
1. Morning VWAP hold: 49.0% vs 52.0% (15 min), 49.8% vs 54.7% (60 min), 4,380 calls; holds above VWAP 51.3 / 54.4%, holds below 46.4 /
   44.5%. A morning pullback that holds VWAP does not continue more than the market's drift; one that holds under VWAP tends to recover.
2. Prior-day sweep and reclaim: 50.4% vs 55.3% (30 min) on 508 calls (0.9% coverage); reclaim of the low 55.6% (always-up level),
   rejection at the high 45.0%.
3. Round numbers: 49.5% vs 51.0% (15 min), 50.1% vs 50.6% (60 min). No whole-dollar effect in SPY.
4. 80% rule: 42.7% vs 49.0% (30 min, 157 calls), 44.6% vs 49.7% to 15:55: the price kept going the way it opened, the opposite of the rule.
**Mechanism.** The practitioner reads either equal the market's upward drift (every "up" variant lands near always-up) or lose on the
"down" side; none adds direction. Same pattern as batches 3 and 4: in SPY 2016-2023 only the dealer-gamma state has shown a real lean.
**Next.** The buyer-versus-seller test at down-turns, now free: the 5-minute option flow on train2 splits put volume at the ask
(buyer started it) from at the bid (seller), which is what `wht` lacked.
