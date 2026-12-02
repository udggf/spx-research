# PREREG S3: the scorecard built on the same-day-option era only, frozen, then read ONCE on the reserved year Dec 2025 to Nov 2026

**Status:** plan, committed before the build and before any reserved row is opened. Claude, 2 Dec 2026, about 23:55 AEST. Equal points, nothing fitted, no model. No book touched.
**Owner:** asked to say go for this test knowing it uses one reserved year; he then said to wait for two books, then: "Just do them, some issue with those books." Read as the go. Calendar 2021 is NOT used and stays reserved.

## The hypothesis (formed after seeing S1, S2 and the batches; that is why it gets a clean read)
Several intraday effects appear only in recent years (the hourly turn: nothing in 2019-2020, +18 cents from 2022; the VWAP reclaim: growing by period; the plain 15-minute fade: 2025 only). Hypothesis: they belong to the period since same-day options became a large part of trading (2022 on), and a scorecard built on that period alone holds on the following year.

## Step 1. Build, on allowed rows of the era only (10 Jan 2022 to 19 Nov 2025)
- Candidates: the eight votes of S2, coded exactly as in S2 (`PREREG_2026-12-02_scorecard-s2-more-families_v1.md`). No new vote. **The plain 15-minute fade is left out on purpose:** its result on May to Oct 2026 is already known from the sealed read, so it cannot be tested cleanly there.
- **A vote is kept if its mean (vote times the next 60-minute move) is above zero in the whole build period AND in each half of it** (2022-2023; 2024 to 19 Nov 2025). Stricter than S2's rule, so a vote carried by one half does not get in.
- **The frozen rule:** score = sum of the kept votes; act when the net count is 2 or more; side = the sign. Two is taken from S1 and S2, where the step from one vote to two was the only one that repeated. Written to `s3_frozen.json` with the kept votes; its hash goes in the log before the read.

## Step 2. A dry run of the read path on allowed data
The read needs the inputs for the reserved window, which no file holds yet. They are built by the same prep that built the allowed data (`ag_a12_prep_train2_v1.py`, copied with only its end date moved to 25 Nov 2026). Before any reserved number is looked at:
- every input on the days both files share must be identical (largest difference zero), and
- the frozen rule run through the read code on 2024 to 19 Nov 2025 must give the same figure as the build code does.
If either fails, the read does not happen.

## Step 3. The one read: 2 Dec 2025 to 25 Nov 2026, SPY, moomoo bars only
(The last four sessions of the reserved year stay unread, as fixed in the reserved-year plan.)
- **What is known about this window already, stated plainly:** the old models' results on it; the plain fade's result on May to Oct 2026; and one pooled figure that included its first five months (Batch A's hourly-candle check ran to 30 Apr 2026 before the year was reserved; no figure for those months alone was seen). None of the seven other votes, and no scorecard, has been computed on it.
- Reported: moments with 2 or more agreeing, their mean at 60 minutes (15 and 30 beside it), day-clustered t; the same for exactly 1; each kept vote alone; the count without the 2 best days; trades a day with one position at a time.

## The bar, written now
- **PASS, all three:** (1) the mean for 2 or more agreeing votes is above the 9-cent cost, with a day-clustered t of at least 2.0 against zero; (2) it is above the mean for exactly one vote; (3) it is still above the cost without its 2 best days.
- **FAIL:** that mean is at or below zero.
- **UNCLEAR:** anything else.

## What this read can and cannot show
- About 245 sessions and, at the rate seen so far, about 1,500 qualifying moments. Standard error near 8 cents. So a measured mean near 17 cents or more is needed for a t of 2.
- **If the truth is the 12 cents seen on the allowed years, the read passes about one time in four** and otherwise reads UNCLEAR. I expect UNCLEAR more than anything else.
- **Could a pass reach the goal?** Not by itself: an edge of 12 to 17 cents is close to an option's cost. A pass would show the intraday effects are real and persisting into a year they were not built on; it would be a reason to look for a cheaper way to trade them, not a strategy.
- After this read the window is spent for any scorecard of these votes. Calendar 2021 remains.
