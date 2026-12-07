# Hourly card: the outside research ideas that need no new data (written 8 Dec 2026 ~01:10 AEST = 7 Dec 15:10 UTC, before any number)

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

---
# RESULT (8 Dec 2026 ~01:14 AEST = 7 Dec 15:14 UTC; one run, `hri_result_v1.json`)

**NO NEW VOTE. 0 PASS, 0 LEAN in 14 tries.** Rows 2,495 (2019-20) and 2,480 (2022-23); last day read 29 Dec 2023. Largest score 1.48 (bar 3.3 / 2.5).

Scores, cents per $680 in the claimed direction, 2019-20 / 2022-23:
- 3 yesterday's same hour: high +0.83 (-0.4 / +10.9), low +0.55 (+1.5 / +5.1). Last three sessions: -0.25 and -0.53.
- 5 sharp move on heavy volume, VIX 20+: fall -0.17 (-64.1 / +42.8, 124 / 155 rows), rise -0.26 (-23.0 / +6.9).
- 1 day's move continues at 14:35: up +0.92 (+2.4 / +26.2), down +0.43 (+4.3 / +9.4).
- A outside the usual range and beyond VWAP: up +1.28 (+0.8 / +16.8, 692 rows), down +1.48 (+4.4 / +24.0, 603 rows).
- C signed jumps: high -0.20, low +0.98.
- B VIX / VIX3M switch: high-continues +0.72 (-1.4 / +13.7), low-reverses -0.52.

## Why each failed (from the slot and year breakdown)
- **Continuation (1 and A) is real in sign but too small and uneven.** Both sides of both ideas are positive in both periods, yet 2019-20 pays
  +1 to +4 cents and 2022-23 +10 to +26. By year, A-down is -16c in 2019, +25c in 2020, +42c in 2022, -1c in 2023; A-up is -3 / +4 / +23 / +12.
  It made its money in the trending bear year 2022 and in the afternoon slots (13:35 and 14:35: +17 to +33c) and lost at 11:35 (-6 / -14c).
  At the other four slots the day's move does NOT continue (+16 / -16c by period). It is the same mild trend-day effect the card's contraction-day
  breakout already holds, not a second thing.
- **Reversal after a sharp move (5) flips with the regime.** Sharp falls on heavy volume with VIX high kept falling in 2020 (-68c, 119 rows) and
  bounced in 2022 (+55c, 127 rows). One rule cannot hold both; with VIX under 20 there is nothing either (147 rows, about zero).
- **Same hour on earlier days (3)** is zero: +16c in 2019 and 2023, -12c in 2020; the three-session mean is slightly negative. The published effect
  is about half-hour returns in single stocks; it is not in the index at our slots.
- **Signed jumps (C)** and the **VIX term-structure switch (B)**: nothing in any year (all within +/-20c on about 1,650 rows each).

## Beside the verdict: size IS predictable (idea 2)
Rank correlation of the size of the next hour's move with the last 60 minutes' realised movement: 0.51 (2019-20), 0.39 (2022-23); with yesterday's
VIX 0.44 / 0.35; with movement against its 20-day mean 0.27 / 0.24. Mean size of the next hour by thirds of the last hour's movement: 72c / 128c /
280c (2019-20) and 91c / 131c / 237c (2022-23) per $680. Direction no, size yes: the reply's framing holds on our data.

## Queued (improvement queue; second looks, each its own prereg)
1. Size against the option's price: when the last hour's movement is in its top third, is the at-the-money call or put (bought alone, on a
   direction the card gives) cheap against what the next hour then does? On the SPY option days to 29 Dec 2023. This is the mispricing question,
   not a vote.
2. Continuation (A) at 13:35 and 14:35 only, as a vote. Chosen after seeing the slot breakdown, so the bar is 3.3 on those two slots alone and it
   is a second look.
