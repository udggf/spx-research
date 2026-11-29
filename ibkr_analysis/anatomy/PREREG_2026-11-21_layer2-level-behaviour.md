# Layer 2 - how price behaves at each level (written 21 Nov 2026 BEFORE running; owner "go")

## In plain words
Every time SPY comes to a level, record what happens next: it HOLDS (turns away), BREAKS (goes through and keeps going), or
does NOTHING CLEAR. Compare with random price levels, so we know whether a level really matters.

## Data and levels
- SPY 1-minute bars, 2022 and 2023, reported separately. 2024 onward stays locked.
- Levels: exactly as approved by eye (levels_v2.py):
  - Day levels:
    - PDH / PDL / PDC;
    - ORH / ORL (from 10:00);
    - PWH / PWL, PMH / PML;
    - POC / VAH / VAL;
    - wPOC / wVAH / wVAL.
    These are active all day.
  - Swing levels from Layer 1 (15m, 1h, 4h, daily):
    - active from the moment the swing is CONFIRMED (N bars after it), until a close of that timeframe goes through it;
    - only levels within 3% of the day's open are checked.
- Random levels: 200 a day, uniform within +-1.5% of the day's open, active all day.

## Normal-sized move (from Layer 1)
- M60 = expected size of the next 60-minute move = realized move of the last 60 minutes x time-of-day profile x one scale
  factor. The scale factor makes the median of M60 equal the median actual 60-minute move in 2022.
- M30 = M60 x sqrt(1/2).

## Touch
- A touch happens when the previous 1-minute close was outside the band around the level, and this bar reaches into it.
  The band is +-0.1 x M60.
  - From above: a test of support.
  - From below: a test of resistance.
- Touches are counted from 10:00 to 15:00.
- After a touch, the same level is not counted again for 30 minutes.

## Outcome at each horizon (30 and 60 minutes), using 1-minute closes
- HOLD: price closes M_H away from the level on the side it came from, before closing M_H through it.
- BREAK: price closes M_H through the level first.
- NOTHING CLEAR: neither happens within the horizon.

## Reported for each level type, and for swing levels by timeframe and by R / S
- Number of touches.
- Percent hold / break / nothing clear.
- Difference from random levels, with a day-level t (per day: type rate minus that day's random rate).
- For each year, and fresh (first touch of that level) vs tested (touched before).

## A level type "matters" only if both hold
- Its hold rate, or its break rate, differs from random by at least 3 points.
- Day-level t >= 2, in the SAME direction, in BOTH 2022 and 2023.
- Holds more than random = acts as support / resistance. Breaks more than random = a break-and-go level.

## Also produced
A few example charts of real touches (hold, break, nothing clear), for the owner to see.
This describes level behaviour only. It is not a trading test.
