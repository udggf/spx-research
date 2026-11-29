# Layer 4 group D - Crabel opening-range breakout (written 22 Nov 2026 BEFORE running; owner: auto while asleep)

## Rules (exact numbers from Crabel: methods 2.11, 3.41, 4.36 tactic A, 4.37, 4.38)
- Stretch = average over the previous 10 days of min(High - Open, Open - Low).
- ORB levels = Open +- 1.0 x Stretch.
- Fill and exit:
  - The first level touched (1-minute highs / lows from 09:31) is the entry, filled at the level.
  - The opposite level is the stop.
  - Otherwise exit at the 16:00 close.
- Result in Stretch units, in the trade's direction. WIN = result > 0. No costs (this measures the pattern, not a trade).
- One trade a day at most. Days with no touch: no trade.

## Claims tested (day = unit; DESIGN 2016-2019 selects, CONFIRM 2020-2023 checks)
- D1 (3.41): after a contraction day (previous day NR4, NR7, IDNR4, 2NR or 3NR), ORB wins more than on all days (control):
  win rate >= control + 3 points.
- D2 (3.41): after an expansion day (WS4 or WS7), ORB wins LESS than control (book: flips into a fade): win rate <= control - 3.
- D3 (4.37): an ORB in the direction of the opening gap wins more than an ORB against it.
  - Gap = Open - previous close, at least 0.5 x Stretch [op].
  - Claim: with-gap win rate >= against-gap + 3.
- D4 (4.38): hooks.
  - Bear hook: previous day opened below the low of the day before, closed above the previous close, with a narrower range.
  - Bull hook: the mirror.
  - Claim: the hook-side ORB (down after a bear hook, up after a bull hook) wins more than the same-side ORB on all days
    (>= +3 points).

## Statistics and pass rule
- Each claim: two-proportion difference with a day-level standard error.
- Selected on DESIGN if the difference is in the claimed direction, >= 3 points, |t| >= 2.
- CONFIRMED on 2020-2023 if:
  - the same holds with |t| >= z(0.05 / number selected);
  - and it is in the claimed direction in >= 3 of 4 years.
- 2024-2025 stays locked.

## Clarification before running (D4 comparison made exact)
D4 is run as two sub-claims:
- D4a: down ORB after a bear hook vs ALL down ORBs;
- D4b: up ORB after a bull hook vs ALL up ORBs.
"Same-side ORB on all days", as written above.
