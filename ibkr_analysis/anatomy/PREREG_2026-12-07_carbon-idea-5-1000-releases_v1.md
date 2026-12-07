# PREREG 7 Dec 2026: Carbon's idea 5, the 10:00 data releases, share stage (SPY). Written and committed before any number. Owner: "Try now".

Source: `research/CARBON_2026-12-07_second-edge-ideas.md`, idea 5. Carbon's thresholds, frozen as written. Options only if this stage passes.

## Rule
- Release days, 10:00 New York:
  - JOLTS: the dates held in `official_calendar_2016_2025.json` (official list).
  - ISM Manufacturing: the first NYSE session of the month. ISM Services: the third NYSE session of the month. These two are built by rule because no
    official list is held; JANUARY is left out for both (the January release date moves between the first and third session from year to year), stated.
- At 10:05: r6 = SPY 10:05 / SPY 09:59 - 1 (end-labelled 1-minute closes). V = SPY volume of the five bars 10:01 .. 10:05.
  SIGNAL: |r6| >= 0.25% AND V above the 80th percentile of the same five-bar volume on the previous 20 sessions. Side = sign(r6).
- Outcome: side x (SPY 15:55 / SPY 10:06 - 1), bp: entry one minute after the reading (the project's standard delay; Carbon's 10:05 entry is shown as
  information). "Skip if Model V1 holds a call" is not applied at the share stage.
- Window 4 Jan 2016 - 19 Nov 2025, non-reserved days, full sessions only.
- Controls: (A) the same rule at the same clock on every non-release session. (B) release days that fail the gate, signed by the same r6.
  (C) a clock profile, after the lesson of idea 1: the same rule read at 10:35, 11:05, 11:35, 12:05, 13:05 and 14:05 on ALL sessions (r over the six
  minutes before, volume of the last five bars against its own 20-session history, exit 15:55), so that "a fast six minutes on heavy volume" can be
  told apart from "a data release".
- PASS: at least 18 signals a year (Carbon says 21); mean >= +21 bp (the level Carbon says its option needs) with t >= 2.3; mean > 0 on 2022-2025; and signal
  minus control (A) with Welch t >= 2. "Real but too rare": every bar but the count. Bars on unrounded values.
- Information: by release (JOLTS / ISM Manufacturing / ISM Services), by side, by year, without the best 3, entry at 10:05.
- Expected, written first: 3 to 8 signals a year (a 0.25% move in six minutes is rare); mean between -5 and +10 bp; PASS about 1 in 12.

## Reading
- PASS: option stage written as an amendment before any option price is read.
- FAIL: closed. Carbon's ideas are then all tested, repeated or untestable on data held; a new prompt goes to Carbon (it must not describe our own model).

## Amendment 1 (review, before any number)
- Review found no look-ahead and no blocking defect. One information line fixed (release-day counts by kind use the same sessions as the total). Noted: signals a year is about 1% high because early closes are dropped from the session count; it only matters within 1% of the bar.

## RESULT (7 Dec 2026, after Amendment 1; train2 `cid/cid5_result_v1.json`): FAIL, closed
- 2 Feb 2016 - 19 Nov 2025, 8.5 years, 273 release days (JOLTS 102, ISM Manufacturing 93, ISM Services 93). 36 signals, 4.2 a year (bar 18; Carbon said 21).
- Signal +25.8 bp (bar 21: met on the mean) but t 1.34 (bar 2.3), 56% winners, median +19.0, and +0.6 without the best 3. 2022-2025: +12.0 (23, t 0.88).
- The same fast six minutes on heavy volume at 10:05 on NON-release days: +21.8 bp (65). Difference +4.0 (t 0.13). The release adds nothing.
  Release days without the move: -1.1 bp (237).
- By release: JOLTS +69.5 (14, t 2.07, +28.0 without the best 3), ISM Manufacturing -1.6 (11), ISM Services +0.4 (13). Up moves +58.5 (17), down moves -3.6 (19).
  Years: 2016 -87 (1), 2018 -39 (2), 2019 -10.6 (6), 2020 +219.8 (4), 2022 -3.9 (10), 2023 +19.0 (6), 2024 +4.8 (4), 2025 +60.7 (3).
- Clock profile (same reading, all sessions): 10:05 +23.2 (101, t 1.47), 10:35 +2.4 (47), 11:05 +64.6 (49, t 2.43), 11:35 -42.5 (24), 12:05 +17.4 (32),
  13:05 -3.1 (36), 14:05 -21.5 (58). Scatter with no pattern by clock; a fast heavy six minutes does not reliably continue.
- Verdict: FAIL on count, t and the control. Closed. As expected (written first: 3 to 8 a year). Carbon's first list is now fully dealt with: ideas 1, 3, 5
  tested and failed; 6 a repeat; 2 and 4 variants of closed tests; 7 untestable on data held. A new prompt goes to Carbon (owner: do not describe our model).
