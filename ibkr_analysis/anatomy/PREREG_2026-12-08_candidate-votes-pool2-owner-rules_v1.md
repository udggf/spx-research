# PREREG: pool 2, the owner's rules as hourly states, step 1 (written 8 Dec 2026 ~08:55 AEST, before any number)

Plan: `PLAN_2026-12-08_candidate-votes-two-step_v1.md`. Owner, 8 Dec 2026: "Go also test my rules were thry valid and useful?"
Source of the reads: `OWNER_NOTES_CATALOGUE_2026-12-02_v1.md` (R1-R26). Years: screening only (2 Jan 2019 - 22 Dec 2020, 10 Jan 2022 -
29 Dec 2023). 2017-18 is read in step 2 only, for the reads that go on. 2021 and 20 Nov 2025 onward closed.

## Said first
These are MY codings of his reads from 1-minute bars; every number below is my choice, fixed now, not his. A read that fails here may
be a bad coding of a good read. Bollinger = 20 bars, 2 sd, on closes, with the current price as the newest point ("%B": 0 = lower band,
1 = upper). Frames are session-anchored (hour bars 09:30-10:30 ...; 4h = 09:30-13:30 and 13:30-16:00). "Now" = decision minute t
(10:35 .. 14:35). Outcome: close t+1 to close t+61, cents per $680, minus the period's mean for the slot.

## The reads (his direction for the next hour)
- R2a forming daily candle: opened at least 0.1% under yesterday's close and now above its open -> UP; mirror -> DOWN.
- R2b forming daily candle shape: session range at least 0.3%, lower tail at least half the range, body at most 0.3 of it -> UP; upper
  tail -> DOWN.
- R3 hourly colour change at an extreme: last finished hour green after a red one, and their low is the lowest of the last 14 finished
  hours -> UP; mirror at the highest high -> DOWN.
- R5 (with R1) higher frames stretched and the 5-minute turns: 1h %B under 0.1 and 4h %B under 0.3 and the last finished 5-minute bar
  green, closing above the previous bar's high -> UP; mirror (over 0.9 / over 0.7, red, under the previous low) -> DOWN.
- R6 pullback in a trend: price above its 20-day average and that average above its value 5 days ago; at least 0.3% off the session
  high; at or up to 0.2% above the 1-hour middle line -> UP; mirror -> DOWN.
- R10 middle line lost and not recovered (1-minute, 20-bar average): crossed below within the last 15 minutes (at least 3 minutes ago),
  at least two later bars touched it and closed under, still under -> DOWN; mirror -> UP.
- R11 middle line held after a dip: touched in the last 10 minutes, every close at or above it, now above, and above the price 30
  minutes ago -> UP; mirror -> DOWN.
- R13 all frames stretched: %B over 1 on at least 3 of 15m / 1h / 4h / daily -> DOWN (do not buy); under 0 on at least 3 -> UP.
- R15 oversold and still breaking down: 1h %B under 0.1 and a new session low within the last 15 minutes -> DOWN; 1h %B under 0.1 and
  the session low at least 30 minutes old (lower lows stopped) -> UP.
- R16 long-wick swing level: yesterday's lower wick at least 40% of its range; today's low within +0.1% / -0.3% of yesterday's low; price
  above it -> UP; mirror at yesterday's high -> DOWN.
- R17a broke the earlier intraday high and held: the last hour's high is above the high of the session before it, and the last 10
  closes are all above that earlier high -> UP; mirror at the low -> DOWN.
- R17b broke it and failed: the last hour's high is above the earlier high but price is back under it -> DOWN; mirror -> UP.
- R18 two or three rejections at one level: in the last 15 one-minute bars at least two highs within 0.03% of the window's high, each
  closing at least 0.04% under its high, and price at least 0.05% under that high -> DOWN; mirror at the low -> UP.
- R19 a dip inside a range: 1h and 4h %B both between 0.2 and 0.8, session range at least 0.2%; price in the bottom quarter of the
  session range -> UP; top quarter -> DOWN.
- R20 gaps: gap up of 0.5% or more and price at or above the open -> UP (big gap holds); gap up of 0.1% to 0.5% and price under the
  open -> DOWN.
- R22 stay with it: 5-minute %B over 1 and daily %B under 0.3 -> UP; 5-minute under 0 and daily over 0.7 -> DOWN.
Not coded: R4 NEW0 (already the card's largest vote), R25 candle patterns (in the layer tables, screened last night), R7 / R8 / R14 / R24
(tested alone before), R9 / R12 (entry filters, no direction), R21 (exit), R23 and R26 (not testable from price).

## Bars (each read, each side apart)
- VALID, goes to step 2: his direction in both periods, pooled day-unit score >= 2.0, at least 40 cases in each period.
  (2.0, not the plan's 2.5: these are stated beforehand by him, not picked from a screen. About 30 tries: about 0.5 pass by luck;
  step 2 is the guard.) At most 10 go on, the largest first.
- RIGHT SIGN: his direction in both periods, score under 2.0. WRONG: against him in both. MIXED: one each. TOO RARE: under 40 cases.
- USEFUL (description): the same read on rows where the card itself is silent (net under 1 for UP reads, over -1 for DOWN reads), and
  inside busy hours only.

## What follows
Step 2 for the VALID ones on 2017-18 (own prereg). Then pool 3.
