# PREREG S1: the additive scorecard. Factors from different families vote; a decision only when enough agree

**Status:** plan, committed before the run. Claude, 2 Dec 2026, about 22:05 AEST (train2 clock was 21:37 at the last reading). Step 1 only: equal points, nothing fitted. No book touched. Both reserved years excluded (`holdout_2021`), no 2021 price.
**Owner (2 Dec):** "all the TA patterns, volume analysis are not wrong, they prove a segment; probability is additive by more factors as well, so why can't we build something that is additive and makes a decision only when a threshold is triggered" ... "go".
**Why the earlier additive attempts do not answer this:** the ten signs of NB-D were mostly one piece of evidence seen several ways (all say "price just moved hard"); the trees were additive but scored with the old loss. This is the first test with factors chosen to come from DIFFERENT kinds of information.

## The six factors. Each votes +1 (up), -1 (down) or 0 at every 5-minute decision, from bars up to the decision only
| # | Family | Vote | Lean measured before (cents, 60 min) |
|---|---|---|---|
| F1 | Hourly candle | +1 when the last hour closed down and the forming hour has turned up by 0.15 of an hourly range; -1 for the mirror (the models' flip flag) | up +12.2 (t 2.5), down +6.7 |
| F2 | 15-minute move | Against the last 15 minutes' move when its size is at or above the 90th percentile of the previous 60 sessions (none before 20 sessions): the plain benchmark's rule | about +12 on later months, at 15 minutes |
| F3 | 1-minute candle | With at least one higher frame stretched: a solid candle through the 1-minute mid band toward the reversal, in the last 3 bars (NB-D sign 8) | +5.5 (t 1.7) |
| F4 | Daily location | +1 when the 1-minute and 5-minute bands are both at +0.85 or beyond and the daily band is at -0.3 or below; -1 for the mirror | +11.1 (t 1.15) |
| F5 | Shape of the day | -1 when the day opened 0.2% or more above the prior close and price is 0.25 of a daily range or more below the open; +1 for the mirror | down side +14.2 (t 1.6), up side -1.2 |
| F6 | Volume | Against the largest-bodied candle of the last 5 bars when it traded at least twice the median volume ("hands are changing") | NB-D sign 5 leaned this way (3.3 cents, t 1.1) |
- Every factor votes in BOTH directions with one definition; no factor is cut down to the side that looked better.
- **Stated plainly:** these six were picked because they leaned the right way on data already seen. Some of that is luck. The test below is built around that.

## Two periods inside the allowed rows
- **Build:** Dec 2018 to 22 Dec 2020, and 10 Jan 2022 to 31 Dec 2023. Used for one thing only: **a factor is kept if its own votes made money on average there** (mean of vote times the next 60-minute move above zero). A factor that did not is dropped, not reversed.
- **Gate:** 2 Jan 2024 to 19 Nov 2025. Nothing is chosen on it.

## The score and the judged check
- **Score** = the sum of the kept factors' votes. Its sign is the side; its size is the number of net agreeing factors.
- Outcome: SPY move from the next minute's close to 60 minutes later, in cents at $680, signed by the side. 15 and 30 minutes shown beside it.
- **Judged, on the gate period only. S1 passes step 1 if both hold:**
  1. **More agreement, better result:** the mean for the high group minus the mean for size 1 is above zero with a day-clustered t of at least 2. The high group is the largest size L such that "size L or more" has at least 300 moments on at least 60 days in the gate period (decided on counts, before any outcome is looked at).
  2. **The means do not fall as the size rises** across the groups that have at least 50 moments on 30 days.
- Reported, not judged: the same on the build period; the mean of the high group against the 9-cent cost; each factor's own lean on both periods; how often the factors vote together (if two factors nearly always vote together they are one factor).

## What a result leads to
- **Pass:** step 2, a plan of its own: a small table of points per factor learned on the build period (still no tree), a threshold, one position at a time, the cost, then the gate again as a trade ledger. If that holds, S1 becomes a second candidate for the one read of the reserved years beside the tree N1; with two candidates in one read each needs a t of about 2.3 instead of 2.0, which changes the bar the owner approved and so needs his yes.
- **No pass:** the count of agreeing factors does not help at this level of evidence. The write-up says whether the factors failed alone on the gate (no lean to add) or leaned but did not add (not independent), because those two call for different next tests.

## Cost
A few minutes of train2 CPU. Nothing else.
