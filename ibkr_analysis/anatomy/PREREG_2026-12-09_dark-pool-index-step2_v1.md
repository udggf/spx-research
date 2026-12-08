# PREREG: step 2 on the dark pool index lean (HIGH DIX yesterday = long SPY from the open to the close) (v1)

Written 9 Dec 2026 00:17 AEST, after step 1 (`dix_result_v1.json`: +0.064% a trade after cost, 739 trades, score 1.65, z 2.19 against
other days) and before any further number. Seen numbers: everything in step 1, including its years (7 of 9 above zero). The rule is
unchanged: rank of yesterday's DIX among the previous 250 kept values, HIGH = top third, long 09:31 open to the close, 9c cost.

## Four checks
1. EARLIER YEARS, not touched by step 1: from the first day a rank exists (about May 2012) to the day before step 1's first day (late
   2016). Daily open and close from the Yahoo daily files on train2 (a day's open-to-close ratio is not changed by dividend adjustment).
   Holds if HIGH long is above zero after cost AND above the other days of those years.
2. NOT THE DIP-BUY: on step 1's days, split by whether the day before closed down or up (close to close). Holds if HIGH beats the other
   days inside BOTH halves. Also shown: "yesterday closed down" as a signal by itself, same trade.
3. NEIGHBOURS: windows 125 / 250 / 500 days x top third / top quarter = 6 settings on step 1's days. Holds if at least 5 are above zero
   after cost and above their other days.
4. EACH HALF OF THE DAY: 09:31 to 12:30 and 12:30 to the close, both above zero before cost on HIGH days (a one-hour fluke would show in one half only).
HOLDS = 4 of 4. PARTLY = 3. Otherwise NO. Check 1 carries the most weight and is said first whatever the word.
Expectation written first: check 2 fails (DIX is high after down days, and that is the dip-buy we already hold); check 1 about zero.
If it HOLDS or is PARTLY with check 1 passed: next is the same signal on real 0DTE call quotes we already hold (no new pull), rules first.

## Files
`dix2_train2_v1.py` (one run; refuses if `dix2_result_v1.json` exists; result read-only). Kept-back years stay closed (guard at load).
