# PREREG: a short-frame dip against a rising hour, and two busy-hour leads on the reserve slice (written 8 Dec 2026 ~08:58 AEST, before any number)

Owner, 8 Dec 2026: "Go all approved test those also minute before etc".

## Part A: "5-minute trend DOWN while the 1-hour trend is UP -> next hour UP"
- Trend as in `PREREG_2026-12-08_short-frame-trend-by-hour_v1.md` (price against the 20-bar average, and that average against its value
  3 bars earlier). Six decision minutes 09:35 .. 14:35. Outcome close t+1 to t+61, cents per $680, minus the period's slot mean.
- Step 1, screening years (2019-20, 2022-23): goes on if both periods positive and pooled score >= 2.5. Said now: this form is the
  union of two cells already seen positive there (+29 / +21c and +26 / +47c) plus the 15-minute-flat cell, so step 1 is expected to
  pass; it is a build check, not evidence.
- Step 2, 2017-18, only if step 1 goes on, form unchanged: PASS = positive, score >= 2.0, at least 30 cases; LEAN = score >= 1.5.
- Beside it on the screening years only (description, "the minute before"): the 1-minute trend alone (up / down); 1-minute down while
  the hour is up; 1-minute and 5-minute both down while the hour is up; 15-minute down while the hour is up; the mirror (5-minute up
  while the hour is down -> down). None of these is read on 2017-18.
- 2024 - 19 Nov 2025 stays unread for Part A.

## Part B: the two busy-hour leads from the owner's reads, on the reserve slice 2 Jan 2024 - 19 Nov 2025
- Owner's word: "all approved" (I had said opening this slice was his call). Only these two cells are computed there:
  B1 busy hour AND R2b long upper tail on the forming daily candle -> DOWN; B2 busy hour AND R20 big gap up holding -> UP.
  Codings unchanged (`cv2_train2_v1.build`); busy = rv60 above the frozen cutoffs; slots 10:35 .. 14:35.
- Past figures (seen): B1 +67.8c (screening), +60.8c (2017-18, 36 cases); B2 +67.9c, +56.4c (33 cases).
- Bars: PASS = his direction, score >= 1.5, at least 20 cases. LEAN = his direction and score >= 1.0. TOO FEW = under 20. FAIL else.
- This spends the 2024-25 slice for these two cells only.

## What follows
A pass in either part goes on the card v2 candidate list (the frozen card is not changed) and is priced as single options next.

## RESULT (8 Dec 2026 ~09:06 AEST; one run each; `tt2_result_screen_v1.json`, `cv2c_result_v1.json`)

### Part A, step 1 (screening years): DID NOT GO ON
- F1 "5-minute DOWN, 1-hour UP -> next hour up": 2022-23 +18.4c (379), 2019-20 +14.5c (305), score 1.94 (bar 2.5). Positive in all four
  years (2019 +12.3, 2020 +25.5, 2022 +30.9, 2023 +1.9). Step 2 was refused by the script: 2017-18 was NOT read for this form.
- Where it won: the 10:35 slot (+59.7c on 79) and busy hours (+27.2c on 153). Where it did not: 12:35 to 14:35 (+3.8 to +10.9c) and all of
  2023 (+1.9c). So it is mostly the busy-hour effect seen through another window, not a new one.
- "The minute before" (1-minute frame): nothing. 1-minute up +4.7 / +5.5c (1.17); 1-minute down 0.13; 1-minute down while the hour is up
  +0.3 / -1.6c; 1-minute and 5-minute both down while the hour is up -3.8 / +16.3c (0.49). A 1-minute dip does not carry into the next hour.
- 15-minute down while the hour is up +8.9 / +20.6c (1.35); mirror (5-minute up, hour down -> down) +12.6 / +2.8c (0.56); hour up with no
  5-minute dip -0.6 / -4.8c: a rising hour alone gives nothing, the dip is what carries the edge.

### Part B (2 Jan 2024 - 19 Nov 2025): BOTH FAIL
- B1 busy x long upper tail -> DOWN: 44 cases on 32 days, -50.8c, right 39%, score -1.16. 2024 -34.2c (14), 2025 -58.6c (30).
- B2 busy x big gap up holds -> UP: 28 cases on 13 days, -46.2c, right 57%, score -0.78. 2024 -21.4c (11), 2025 -62.2c (17).
- Mechanism: both were positive in three earlier periods (+56 to +68c) on 33-36 cases each, cells picked after seeing them; on the first
  clean slice they reversed. In 2024-25 a busy hour with a long upper tail kept rising (the tail was a pause, not a top), and a busy hour
  on a held gap-up day fell (right 57% of the time but the losers were large: 13 days carry it). Both are closed as votes.
- The 2024-25 slice is spent for these two cells only.

### Housekeeping
`tt_train2_v1.py` writes `tt_result_v1.json`, a name already used by a tracked file of an older test (third touch). The local tracked file was
overwritten by my copy and has been restored from git; the short-frame result is kept locally as `tt_result_shortframe_v1.json`. No older file
was overwritten on train2 (the script refuses to run if the result exists).
