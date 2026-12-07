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
