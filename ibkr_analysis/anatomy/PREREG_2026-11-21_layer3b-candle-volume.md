# Layer 3 step 3b - one candle + its volume: does what happens next match the books? (written 21 Nov 2026 BEFORE running)

Owner: "Go", and use the Japanese candlestick file: V.01 Dashboard\agent-skills-hub\japanese-candlestick-agent\
scripts\analyze_ohlcv.py DEFAULT_CONFIG thresholds.

## Data
- SPY 1m / 15m / 1h / 4h / daily bars, 2022 and 2023 separately. 2024 onward stays locked.
- Volume class from frozen step 3a (median of the last 20 periods at the same time slot):
  - high: 1.5x or more (equals the dashboard volume_spike_ratio of 1.5);
  - low: 0.7x or less;
  - otherwise normal.
- Candle body is compared with the median body of the last 20 periods at the same time slot (time-of-day adjusted, as in 3a).

## Candle definitions (dashboard thresholds)
- Wide = body >= 1.30x typical (long_body_vs_median_min).
- Narrow = body <= 0.60x typical (small_body_vs_median_max).
- Hammer shape:
  - lower wick >= 2x body (long_shadow_to_body_min);
  - upper wick <= 10% of range (tiny_shadow_to_range_max);
  - body > 10% of range (otherwise it is a doji).
  - HAMMER = hammer shape in a Layer 1 DOWN state of that timeframe.
  - HANGING MAN = hammer shape in a Layer 1 UP state.
- Shooting star = mirror shape (upper wick >= 2x body, lower <= 10%) in a Layer 1 UP state.
- Doji: body <= 10% of range (dashboard).
  - Also reported: Crabel <= 20% of range; Coulling long-legged (<= 12%, both wicks >= 35%).
  - DOJI AT TOP = Layer 1 UP state; DOJI AT BOTTOM = Layer 1 DOWN state.
- Williams 4 states: from (range ratio / volume ratio) vs the previous bar (as in candles_v1.py).
- Strong close: close in the top 20% of range on high volume (Dormeier / Weis); weak close: bottom 20% on high volume.
- Layer 1 state = frozen combined state of the same timeframe (UP = new or confirmed up).

## What each book claims, turned into a direction d (+1 up, -1 down) to check
| Label | Book claim | Expected direction |
|---|---|---|
| V = wide + high volume | real move, continues | candle's own direction |
| F = wide + low volume | not backed, may reverse | opposite of the candle |
| A = narrow + high volume | absorption, turn warning | opposite of the Layer 1 state (skip if no trend) |
| Hammer | reversal up | +1 |
| Shooting star | reversal down | -1 |
| Hanging man | reversal down, only after confirmation | -1 |
| Doji at top | down / neutral | -1 |
| Doji at bottom | up / neutral | +1 |
| Strong close + high volume | continues up | +1 |
| Weak close + high volume | continues down | -1 |
| Williams green | trend continuation | candle's direction |
| Williams squat | breakout or reversal: no fixed direction | reported as move size only |

Hanging man confirmation (Nison): the NEXT bar closes below the hanging man's body. The outcome is measured from that
confirming bar's close, and only once it has closed.

## Outcome
- Move over the next 1, 3 and 6 bars of the same timeframe, from the signal bar's close.
  - Intraday: stays inside the same day (signals too close to 16:00 are skipped).
  - Daily: next days.
- "Right" = price moved in the expected direction.
- Reported: % right, and the average signed move in bp.

## Comparisons (the volume question)
- V vs WN (wide + NORMAL volume): does high volume make wide candles continue more?
- F vs WN: does low volume make wide candles continue less / reverse?
- A vs QN (narrow + normal volume, same Layer 1 context): does high volume on a stuck candle turn price more?
- Each wick pattern / doji on high volume vs the same shape on normal-or-low volume.
- Every label vs 50% (coin flip).

## Bar (same as before)
- A difference of at least 3 points in % right.
- t >= 2, with days as the unit.
- Same direction in BOTH 2022 and 2023.
- Groups with fewer than 30 cases in a year are marked "too few".

## "How wide is wide"
- Report V-vs-WN and F-vs-WN at wide cutoffs of 1.0x, 1.3x, 1.6x and 2.0x.
- The best cutoff is chosen on 2022 and checked on 2023.
- The 1.3x dashboard value stays the main definition unless another cutoff passes in both years.

This describes candle behaviour. It is not a trading test (no costs, no entries).

## Clarifications written before the run
- The verdict uses the 3-bar horizon. The 1- and 6-bar horizons are information only.
- A move of exactly zero counts as half right.
- Volume / size baselines need 20 prior periods, so the first 20 days of 2022 are skipped.
- CORRECTION (made after the first run, before any 4h result existed; 4h had 0 usable cases because a day has only two 4h bars):
  same-day-only outcomes apply to 1m and 15m. For 1h, 4h and daily the 1 / 3 / 6-bar outcome may run into the next session.
