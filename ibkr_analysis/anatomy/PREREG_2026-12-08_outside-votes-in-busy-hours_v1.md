# Votes from other markets, read in busy hours only (pool 7) (written 8 Dec 2026, 19:32 AEST, before any run)

Owner, 8 Dec 2026 evening: is there any other vote we can include in the busy-hour card.
Correction to tonight's "next" line: other-market votes were already screened on 7 Dec over ALL hours (`PREREG_2026-12-07_hourly-outside-votes_v1.md`: 0 PASS, 1 LEAN).
What was not done: the same nine measures in busy hours only. The card's own votes earn only there, so the slice is a fair new question; it is also a second look at a
failed pool, so the bar is the pools' full bar and the count of tries is stated.

Label: IDEA, seen years. Nothing frozen is edited; Model V1 is not changed. No reserved read.

## Rule (`ovb_train2_v1.py`, one run)
- Measures: the nine of the 7 Dec screen, built by its own reviewed function (`hov_train2_v1.measures`): QQQ, IWM, biggest 7 stocks, SMH each against SPY over the last hour;
  QQQ and IWM against SPY since the open; HYG, TLT over the last hour; UVXY surprise (slope fitted on 2019-20 only here).
- Rows: busy hours (SPY's filed cut), 2019-20 and 2022-23 for step 1.
- Tries: each measure HIGH third and LOW third = 18. Thirds cut on the OTHER period's busy rows. Next hour's excess move in cents, signed by the pooled mean's direction.
- Step 1 qualifier: pooled day-unit score 2.5 or more in size, same sign in both periods, at least 40 rows in each. Chance gives about 0.2 from 18 tries.
- Step 2, qualifiers only: the same state on busy hours of 2 Jan 2024 - 19 Nov 2025 (cuts from all step-1 rows), one reading:
  VOTE if the mean has the step-1 sign and the score is 1.5 or more; else NO. No 2024-25 figure is computed for a non-qualifier.
- A VOTE here is a candidate for the forward readings (added beside, in its own file), not a change to the card.
