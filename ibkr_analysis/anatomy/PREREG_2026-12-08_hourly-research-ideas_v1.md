# Hourly card: the outside research ideas that need no new data (written 8 Dec 2026 ~01:12 AEST = 7 Dec 15:12 UTC, before any number)

Source: `RESEARCH_2026-12-07_next-hour-predictors_claims_v1.md` (reply 1 ideas 3, 5, 1, 2; reply 3 ideas A, C, B). One prereg and one run for all
seven, so the number of tries is counted once. Frozen forward record NOT touched. Reply 3 ideas D and E are separate (other slots, few cases).

## Rows, years, outcome
As the wide screen: every session, decisions 10:35 .. 14:35, in at the close of t+1, out at the close of t+61, cents per $680, excess over the
period's slot mean, day as the unit (`svs8_train2_v1.score`). **Screened: 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023 only.** Bars are
loaded from the first screened day, so measures with a look-back have no value on the first days of each period. 2017-2018 and 2 Jan 2024 - 19 Nov
2025 stay unread and held out; calendar 2021 and 20 Nov 2025 on stay closed. VIX and VIX3M: the last daily close before the day (within 5 days).

## Tries (14, each with the direction the source claims; a try counts only in that direction)
- **3. Same hour, earlier days.** (a) yesterday's move in the same hour; (b) the mean of the same hour on the last three sessions. Top third (cuts
  per slot) -> up; bottom third -> down. 4 tries.
- **5. Sharp move on heavy volume reverses when VIX is high.** Last 30 minutes' move beyond the top third of its size for that slot, volume of
  those 30 minutes in the top third against its 20-day mean for that window, VIX 20 or more. Sharp fall -> up; sharp rise -> down. 2 tries.
- **1. The day's move continues late.** At 14:35 only: price against yesterday's close, top third -> up, bottom third -> down. 2 tries.
- **A. Outside the usual range and beyond VWAP.** Usual range = the mean size of the move from the open at that minute over the last 14 sessions,
  around the higher (upper side) or lower (lower side) of today's open and yesterday's close. Above the upper edge and above session VWAP -> up;
  below both -> down. 2 tries. (The same band as a whole-day trading rule failed on 24 Nov, playbook H1; this is the hourly-vote form.)
- **C. Signed jumps.** Over the last 120 minutes (from the open at 10:35): squared 1-minute up-moves minus squared down-moves, over their sum,
  with the part explained by the plain 120-minute move taken out (one straight-line fit per slot on the screened rows). Top third -> up; bottom
  third -> down. 2 tries.
- **B. VIX / VIX3M as a switch.** Top third of the ratio -> the last 60 minutes' direction continues; bottom third -> it reverses. 2 tries.

## Bars
**PASS:** claimed direction, positive mean in both periods, score 3.3 or more (about 0.007 passes by chance in 14 tries). **LEAN:** 2.5 or more
(about 0.09 by chance). Needs 40 rows in each period.

## Reading
**AN IDEA PASSES** if any try passes; else **NO NEW VOTE**. A pass is a lead: not added to the card tonight, and the held-out years are read only
on the owner's word.

## Beside the verdict (description, no verdict)
- Every try by slot and by year (the breakdown a fail needs).
- Idea 5 with VIX under 20; idea 1 at the other four slots.
- **Idea 2 (size, not direction):** rank correlation of the size of the next hour's move with (i) the last 60 minutes' realised movement, (ii) the
  same against its 20-day mean for that slot, (iii) yesterday's VIX close; and the mean size of the next hour by thirds of (i). Use: option
  choice, not a vote.

## One run
`hri_train2_v1.py`, result `hri_result_v1.json` (read-only, refuses a second run).

## Expected (before the run)
A PASS 12%; a LEAN 35%. Most likely place: idea 1 at 14:35 or idea A, both forms of same-day continuation, which our own record shows mildly.
