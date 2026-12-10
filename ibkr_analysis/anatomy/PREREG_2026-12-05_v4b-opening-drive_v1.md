# v4-B: the opening drive and the quick re-entry, held for the morning or the day (5 Dec 2026; Carbon design v4-B, stripped by Fable's review `fable_out/FABLE_2026-12-05_v4-review.md`; written before any code or result)

Why: the owner's record says his edge is the first trade of the day, the first minutes, and a quick re-entry after a failed call (76 re-entries within 10 minutes of a failed call: +$12,231, 58% winners; a third call after two failures loses). v3's open module FADED the first minutes and lost -0.24 R, which hints that going WITH the opening move may be the better side.

## Events (no levels, no learner)
- **Opening bar:** SPY minutes 09:30-09:34 (5 minutes). R5 = its high minus low; M = median R5 of the previous 20 sessions.
- **D (drive):** every day at 09:35, in the direction of the bar's close minus open (no trade if equal).
- **Risk unit:** R = R5 clamped to [0.5 M, 2 M].
- **T (re-entry, the owner's own habit, same side):** if D is stopped out before 10:15, one re-entry on the SAME side at the first 5-minute close within 10 minutes that is back beyond D's entry price in the trade's direction; at most one a day. (Counted separately; if fewer than 50 a year, reported but not part of the pass.)

## Exits
Stop: a 5-minute close beyond entry minus R (calls) / plus R (puts). Otherwise one time exit: 11:30 or 15:55 (12:55 on half days), **chosen on 2018-2020 SPY only** (the higher mean in R).

## Stage 1 - SPY only (no options)
- **Counts first** (no returns): D at least 230 a year.
- **2018-2020:** D mean at least +0.10 R with t >= 2; better than the same rule on the 12:00-12:05 bar (placebo clock) and than random direction (1,000 draws); positive in 2 of 3 years. **If not: stop, no option work.**
- **2021 (reserved):** a one-shot veto (mean above 0) **only with the owner's go**; otherwise skipped.

## Stage 2 - options, 2022 - 19 Nov 2025 (one run)
- **Option:** nearest expiry at least 1 trading day out (0DTE reported as a second line, not a second way to pass); strike in the money by 0.4 x (previous-close VIX / 16) % of SPY, nearest $1; one contract; if premium is above $500 step one strike toward the money, else skip (counted).
- **Fills (trade bars):** buy at the open of the first bar with a print 09:35-09:37 plus h plus $0.65 fee; sell likewise minus h; h = max($0.02, 0.75% of price); no exit print within 3 minutes -> exercise value minus $0.03 (logged). Stress case: 2h and the price moved halfway to the bar's extreme.
- **Controls:** buy both the in-the-money call and put every day (the option drag with no direction); random direction (1,000 draws); always-call; the 12:00 placebo clock; the same entries with no stop.
- **Pass, all of:** day-bootstrap 95% lower bound of the mean net return above 0 at base fills; mean above 0 at stress fills; at least 3 points better than random direction; positive in 3 of 4 years with no year above 60% of the profit.
- **Regimes reported (no gates):** year; VIX < 15 / 15-22 / > 22; overnight gap tercile; CPI / payrolls / Fed days; expiry weekday.
- On failure: no rescue variants; B is closed as a mechanical rule and Carbon is asked for the next design (owner's rule).

## Owner, 5 Dec 2026: "Sure" to the one-shot 2021 SPY veto in stage 1 (SPY prices only, no options, read once after the 2018-2020 gate passes).

## RESULT stage 1 (5 Dec 2026, SPY 2018-2020): FAIL - no option work, 2021 not opened
- Counts: about 225-248 drive days a year (gate met); re-entries only 0-10 a year (below 50: reported only).
- Drive (D), exit 11:30 (chosen, higher mean): **+0.05 R a day, t 0.6** (2019 +0.16, 2020 -0.03; 2018 only 6 days); exit 15:55: +0.00 R. Stopped out 52% of days.
- Placebo clock (the same rule on the 12:00 bar): -0.17 R (t -1.9): the opening bar does better than midday, but not well enough.
- Random direction: mean 0.00 R, 95th percentile +0.15 R; the drive's +0.05 is at p 0.24.
- Re-entry (T, shown): 13 cases, +0.80 R on average (2018-2020) - large but far too rare to count.
- Gate (+0.10 R, t >= 2, beats random direction, 2 of 3 years positive): failed on four of five. By the written rule B is closed as a mechanical rule; Carbon is asked for the next design (owner's rule).
