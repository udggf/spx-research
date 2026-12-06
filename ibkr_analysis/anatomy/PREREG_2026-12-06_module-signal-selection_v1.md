# PREREG 6 Dec 2026: module test 3, which signals to take (selection by expected move size), real same-day bid / ask (written before any result is computed)

Owner, 6 Dec: three modules on top of v2, "all approved". Modules 1 (entry / hold) and 2 (exits) FAILED: no timing or exit turns the push positive at real bid / ask.
The last piece: does a subset of signals, chosen by information known at the signal, have moves big enough to clear the option cost?

## Fixed parts
Push signals from the quote-path table v2 (build 2016-2020, check 2022-2023), entry at w = 1 (fresh ask), exit at v2's OWN exit minute (no choice from modules 1-2),
module 1 / 2 quote rules (exit book up to 15 minutes; no bid = $0; missing or crossed book = dropped and counted; $0 bound reported); fee $1.40.
## Selectors (each known at the signal; fixed now)
- S1 time of day: the signal at or before 13:00 New York (tm <= 780) / after.
- S2 push size: the signal's score (|5-minute push| / dec_vol, the push rule's own score) at or above the median score of the previous 60 push signals / below
  (causal; signals with fewer than 30 earlier signals have no value and are left out of S2).
- S3 fear: the previous session's VIX close at or above 20 / below (CBOE VIX history, `~/mm/oos/VIX_History_ext.csv`).
Six subsets (3 selectors x 2 sides).
## Choice and read (fixed now)
- On BUILD, the subset with the highest return on premium among those with at least 100 trades is chosen (one choice among six).
- PASS: on CHECK (2022-2023, read once) the chosen subset's return on premium is above 0 with a 95% bound above 0, above 0 in 2022 and in 2023, and above all push
  signals with the same exit on the check years. Then it is the selection module for the blend.
- FAIL otherwise. Expectation written now: low. The volatile-day split (a fear-like selector) failed on 2016-2018; v2's time-of-day split (11:00-13:00 best) was
  found on its own 2022-2025 trades.
## Checks
Independent code review before the run; unrounded figures decide.
- Note added before the script was written (no result seen): the push score's scale differs by data era (dec_vol sources: about 12,600 in 2016-2018, 11,300 in
  2019-2020, 5,800 in 2022), so S2's rolling median of the previous 60 signals restarts in each era (2016-2018, 2019-2020, 2022-2023), with at least 30 earlier signals.

## Amendment 1 (6 Dec 2026, after the independent code review: no look-ahead, no reserved date; before any run)
1. S2's median of "the previous 60 push signals" is computed over ALL push signals (with or without a same-day quote file), then only signals with a quoted strike
   are traded. Eras follow the dec_vol source: to 19 Nov 2018 (panel build), 20 Dec 2018 - 2020 (v2's dataset), 2022-2023.
2. The VIX lookup checks unique dates, a previous close within 5 calendar days, and a finite value.
3. If no subset reaches 100 build trades, the result is recorded as FAIL (no crash). 4. The score merge asserts one score per signal.
5. Reported also: whether the choice is the same with dropped exits booked at $0.

## RESULT (6 Dec 2026, after Amendment 1; train2 `qpath/mod3_result.json`): FAIL
- Build 2016-2020 (627 push signals, v2's exit): all -1.68%; before 13:00 +0.68% (376; 95% -4.2 to +5.2); after 13:00 -6.53% (251); bigger push -0.94%; smaller
  push -1.98%; VIX >= 20 -0.74% (132); VIX < 20 -2.33%. Chosen: before 13:00 (same with dropped exits at $0).
- Check 2022-2023 (read once): before 13:00 +1.05% (291; 95% -4.3 to +6.6), 2022 +0.63%, 2023 +1.51%, but BELOW all push signals (+2.34%) and the bound is below 0.
  After the choice, reported only: after 13:00 +4.56% (205), bigger push +4.28%, VIX >= 20 +3.62%: the build-period ordering did not carry over.
- Reading: no selector known at the signal carries over between periods. With modules 1 and 2, the three-module test of v2's signals at real same-day bid / ask
  is complete: nothing turns them reliably positive.
