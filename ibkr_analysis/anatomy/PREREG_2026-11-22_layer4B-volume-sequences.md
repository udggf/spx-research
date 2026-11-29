# Layer 4 group B (part 1) - volume sequences as setups, with the owner's caution checks (written 22 Nov 2026 BEFORE running)

## Events
- Frozen step 3c part 1 events (sequences_events_<tf>.csv.gz, 2016-2023) on 15m, 1h, 4h:
  - stopping / topping-out volume;
  - tests of supply / demand and failed tests;
  - wave volume divergence;
  - shortening of the thrust.
- Each event has its book direction.

## Variants (the owner's caution rule, 22 Nov)
- a. every event, entry at the event candle (comparison);
- b. confirmed within 3 candles, entry at the confirming candle;
- c. confirmed AND not against a confirmed bigger-timeframe trend;
- d. as c AND no climax failure.

## Outcome and pass rule (same as group A)
- Direction over the next 6 candles (15m same day) minus the drift baseline; day-level t.
- DESIGN 2016-2019 selects (timeframe, variant b-d): edge >= +3, t >= 2, and beats variant a by >= 2 points.
- CONFIRM 2020-2023:
  - edge >= +3;
  - t >= z(0.05 / number selected);
  - positive in >= 3 of 4 years.
