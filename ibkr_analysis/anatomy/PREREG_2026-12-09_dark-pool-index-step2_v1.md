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

## RESULT (9 Dec 00:18 AEST, one run): HOLDS by the letter, 4 of 4. Read with the weak points said first
1. EARLIER YEARS (30 Apr 2012 - 4 Oct 2016, untouched before): HIGH long 391 trades, +24.8c after cost (+0.036%), 53% right, score 0.95;
   other days +2.5c; above them by only 0.75 standard errors. Years: 2012 +42, 2013 -26, 2014 +125, 2015 +18, 2016 +44c. Right sign,
   about half the size of 2016-25, and NOT significant by itself. This is the honest size of the evidence.
2. NOT THE DIP-BUY: after a down day HIGH +69.6c against -35.3c for other days (z 2.06); after an up day +17.8c against -16.6c (z 0.91).
   "Yesterday closed down" as a signal by itself: +7.5c, nothing. HIGH follows a down day 51% of the time (all days 45%): DIX is not a
   down-day marker. The expectation written first (that this check fails) was wrong.
3. NEIGHBOURS: 6 of 6 above zero and above their other days: +44c to +70c (+0.065% to +0.103%), z 2.2 to 2.7; the top quarter is
   stronger than the top third at every window (+65 to +70c).
4. HALVES, before cost: HIGH days +13.1c to 12:30 and +39.8c after; other days +2.1c and -17.3c. Most of it is the afternoon.
Mechanism as far as the breakdown shows: on days after heavy short-marked dark-pool volume, SPY rises through the session, mainly after
midday, and it is not explained by the day before being down. On all other days the session from the open is flat to slightly negative
(SPY's long-run rise in these years is overnight plus these days).
What it is NOT yet: a tradeable result. +0.064% (about 44c on US$680) from open to close is smaller than what a same-day call costs
to hold all day; the score is 1.65-2.2, under the 2.5 bar; the earlier years are weak; and whether the publisher revised past values is unknown.
Next (rules first): the HIGH-DIX day on the real same-day SPY call quotes already on train2 (no new pull), entry near midday because
the afternoon carries the move, against the same calls on other days.
