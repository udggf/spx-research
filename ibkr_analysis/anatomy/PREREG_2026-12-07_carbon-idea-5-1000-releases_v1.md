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
