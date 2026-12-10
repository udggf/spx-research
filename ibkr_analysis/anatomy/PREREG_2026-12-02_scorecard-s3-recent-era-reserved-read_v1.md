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

## RESULT (2 Dec 2026, 22:56 AEST by the train2 clock; earlier stamps in this file ran about an hour ahead): the read FAILS
**Step 1, build (allowed rows 10 Jan 2022 to 19 Nov 2025; 69,840 decisions, 970 days).** Five votes kept: F1 hourly turn (+4.7 cents; halves +5.0 / +4.3), F3 solid candle (+4.5; +6.0 / +3.0), F4 short stretch with the daily on the far side (+24.3, t 2.2; +27.1 / +21.5), G2 contraction-day breakout (+8.9; +8.6 / +9.3), G3 with a heavy-volume candle (+6.8, t 2.7; +6.8 / +6.7). Dropped: G1 VWAP reclaim (-2.2 in 2022-2023), G4 quiet wide bar (too few in the first half), G5 pre-FOMC (-0.8). In the build period: one vote +4.2 cents, two +16.4 (t 3.5), three or more +28.3 (t 2.6), two or more +17.5 (t 3.7; 5,529 moments, about 6 a day). Frozen: `s3_frozen.json`, sha256 0ac7cff6d9011116, committed (`3b98f86`) before any reserved row was opened.
**Step 2, dry run:** the inputs rebuilt through 25 Nov 2026 are identical to the old file on every shared row (largest difference 0), and the read code gives the same figure as the build code on 2024 to 19 Nov 2025 (+13.86 cents on 2,765 moments, both paths). PASS.
**Step 3, the one read: 2 Dec 2025 to 25 Nov 2026, 17,856 decisions on 248 days.**

| | Moments (days) | Mean at 60 min | t |
|---|---|---|---|
| **Two or more votes agreeing (the frozen rule)** | 1,272 (233) | **-8.6 cents** | -1.23 |
| Exactly one vote | 6,801 (248) | -3.7 | -1.04 |
| One position at a time | 531 trades, 2.1 a day | -8.2 | -1.05 |
| Without its 2 best days | | -12.5 | |
| F1 hourly candle turn | 5,258 | +4.0 | 0.82 |
| F3 solid candle through mid | 1,037 | -13.9 | -1.60 |
| F4 short stretch, daily far side | 303 | -13.4 | -0.95 |
| G2 contraction-day breakout | 3,206 (72 days) | -14.4 | -1.69 |
| G3 with a heavy-volume candle | 2,050 | -3.5 | -1.14 |

- **By the written bar: FAIL** (the mean for two or more votes is below zero; none of the three pass conditions is met).
- **What it shows:** the scorecard read +17.5 cents with a t of 3.7 on the years it was built on and -8.6 on the year after. Four of the five votes turned negative; only the hourly turn kept its sign, at a third of its size. The leans were mostly selection: votes were picked because they leaned the right way, and a t near 2 on picked items does not survive a new year. The hypothesis that these effects belong to the period since 2022 and persist is not supported.
- **What the reserved year did:** it stopped a t of 3.7 from being believed. That is what it was kept for.
- **Spent:** 2 Dec 2025 to 25 Nov 2026 for any scorecard of these votes. **Untouched:** calendar 2021. The rebuilt input file held 2021 and reserved rows; it was deleted after the read.
- **Closed by this read:** the 5-minute additive scorecard on SPY. With the tree (gate, 2 Dec) and the 36 single checks, the 5-minute SPY-candle line has now failed its three cleanest tests.
