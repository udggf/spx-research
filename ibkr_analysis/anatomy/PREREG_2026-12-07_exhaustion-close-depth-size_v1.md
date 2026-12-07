# PREREG 7 Dec 2026: depth of the exhaustion close as a SIZE rule (one split)

Follows today's two results (other funds add no edge; a looser close has none; the edge stops at the 0.15 limit). Not new nights: a rule for when to trade
larger on the nights Model V1 part 3 already trades. Free: data held, option quotes already on train2 (no paid request). Written and committed before any number.
Record check: the depth of the close inside the frozen rule has not been split before (on file: stretch A / B, above / below the 200-day average, exit type).

## Split (fixed now)
- The frozen rule's trades, by the close position in the day's range at 15:56 (IBS): DEEP = at or under 0.075, SHALLOW = above 0.075 up to 0.15.
- Three sets, same split: (1) SPY's 79 trades 2016-25, shares, the frozen exit; (2) QQQ's 64 trades 2019-25 from today's fund test, shares, QQQ's own IBS;
  (3) the 37 priced SPX next-day calls 2022-25 (bought 16:01, sold 15:55 next day, cycle 38 pricing), split by SPY's IBS.

## Reading (fixed now; no "without the best N" bar)
- **SIZE LEAD:** on SPY shares DEEP beats SHALLOW by +30 bp or more with a two-sample t >= 2, AND QQQ's DEEP beats its SHALLOW by +15 bp or more, AND the SPX
  call's DEEP mean is above its SHALLOW mean. Then the split is recorded beside the forward record of part 3 (which already stores each night); it changes no
  rule and no size. Size is the owner's decision, after forward nights.
- NO SIZE RULE otherwise: closed; flat size stays.
- Shown: count, mean, winners per cell and per set; the SPY split by year group (2016-20, 2023-25).
- Caveat stated now: these are seen trades. A lead here is a hypothesis for the forward record, not evidence of its own.

## Expected, written first
- DEEP a little better than SHALLOW on SPY (under +20 bp), mixed on the other two. SIZE LEAD about one in five.

## Amendment 1 (independent review of `ecrd_train2_v1.py`, before any number)
- No defect found. Added: the whole-set figures beside each split; the SPY check is on the trade dates, not only the count; QQQ's count is pinned at 64.

## RESULT (7 Dec 2026, after Amendment 1; train2 `ecrd_result_v1.json`): NO SIZE RULE
- Self-checks passed (SPY's 79 trade dates, QQQ's 64 trades, the 37 priced calls and their stored mean).
- **SPY shares: DEEP +55.5 bp (47 trades, 77% winners), SHALLOW +48.8 bp (32, 78%): difference +6.7 bp, t 0.23 (bar +30 with t >= 2: FAILS).**
  By period the sign flips: 2016-20 DEEP +28.9 (23) against SHALLOW +75.1 (19); 2023-25 DEEP +81.0 (24) against SHALLOW +10.4 (13), t 1.8.
- QQQ shares: DEEP +94.5 bp (34), SHALLOW +52.2 (30): +42.3 bp, t 0.99 (meets its +15 bar, not significant).
- SPX next-day call sold 15:55: DEEP +75.4% (24, 58% winners), SHALLOW +26.7% (13, 54%): +48.7 points, t 1.0. Sold 09:36 (information): DEEP +19.7%, SHALLOW +29.2%.
- Against the expectation written first (a little better, under +20 bp, mixed elsewhere): as expected on SPY; QQQ and the call lean the same way since 2022 but none
  of it is significant and SPY's early years point the other way.
- Closed: both halves of the rule's range pay; depth does not sort them. Flat size stays. Nothing is added to the forward record.
