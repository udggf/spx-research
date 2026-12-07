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
