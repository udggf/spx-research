# PREREG 2026-11-28: screen every Nison pattern on fresh SPY days (find, then confirm on separate days) (v1)

Filed 2026-11-28 23:06 AEST (Python zoneinfo clock), before any result. Owner: "That's fine, do a screen for those patterns". Laptop only.

## Data
- 1,000 random trading days 2016-2026 (seed 20261129), from the unified clean 1m source, excluding every date of his moments (96 / 470 /
  teach-back / SPX desk incl. s045-s079 dates) and the 600 days of `nison_standouts_confirm_v1` (already used).
- Split by day: 500 FIND days, 500 CONFIRM days (random, fixed now).
- Decision points every 30 minutes 10:00-15:00 ET (11 a day). Outcomes: SPY move over the next 15 and 60 minutes (close vs last close before t).

## Signals
The skill's `candle_metrics.py` (unmodified) on the last 40 finished candles of 1m, 5m, 15m, 1h, 4h and D; a signal counts if its last
candle is among the last 3 and (for bullish / bearish ones) its prior-trend context is met. Each (pattern, direction, timeframe) is a cell,
tested twice: anywhere, and "at a level" (bullish within 1 15m-ATR of a major low below, bearish within 1 ATR of a major high above; levels as
in bot v3: yesterday's low / high + long-tail or twice-tested 15m swing points of 8 days). Indecision signals are not tested (no direction).

## Rule
- "Follows" = SPY moves in the pattern's direction. Effect = follow-rate after the signal minus the follow-rate at all points in the same
  half (so the up-drift is removed).
- FIND (500 days): a cell is a candidate if it has >= 40 signals, effect >= +5 points at 15 or 60 min, and survives a Benjamini-Hochberg
  10% false-discovery cut over all cells x 2 horizons (binomial test against the half's base rate).
- CONFIRM (other 500 days): a candidate passes if the same cell and horizon has >= 40 signals, effect >= +3 points, same sign, and a
  day-clustered bootstrap puts the effect above 0 in >= 95% of 10,000 resamples.
- A pass is only a lead for pricing on options (a separate prereg). If nothing passes, single Nison patterns are closed as SPY signals.

## AMENDMENT 1 (2026-11-28 23:10 AEST, before any result: the first run was stopped with an empty output file)
Owner: "don't need every year". Days = every trading day from 2022-01-01 to 2026-11-25 that is not a date of his moments (the 600 days of the
two-pattern test are allowed back in; that test only looked at piercing / bullish harami). Random half FIND / half CONFIRM (seed 20261129).
Everything else unchanged.

## RESULT (2026-11-28 ~23:20 AEST; `nison_pattern_screen_v1.py` -> `.out`, `_find.csv`, `_signals.csv`, `_points.csv`)
957 days (2022-01-03 .. 2026-11-25, his dates excluded), 10,527 decision points, 58,677 signals. FIND half: 398 cells (pattern x direction x
timeframe x anywhere / at level x 15 / 60 min) with >= 40 signals; **0 survive the 10% false-discovery cut** (smallest p 0.002 against a
needed ~0.0003). Several of the strongest raw effects point the WRONG way (15m shooting star: SPY up after it 68% vs 52%; daily bullish
engulfing at a level: up 35% vs 52%), which is what noise looks like. Nothing to confirm. **Single Nison patterns are closed as SPY signals.**
No v4; the three frozen bots stand.

## CORRECTIONS after Antigravity's recheck (2026-11-29; `ag_nison_recheck_v1.md`, verified by Claude)
- **Detector bug (confirmed in the skill's `candle_metrics.py`, piercing branch):** it never requires the white candle to open below the prior
  close / low, so most "piercing patterns" were not piercing lines (AG: 58.6% of 2,369). Corrected piercing on the 600 days: +3.6 points
  (315), still below the bar. Verdict unchanged. The plugin file is not edited; any future use must add `open < prior close`.
- Claude ignored each signal's `status` (confirmation) and `invalidation_price`; AG's Nison-proper re-tests (fresh, next-bar confirmed,
  not invalidated, at 1h / 4h levels, springs / upthrusts; ~2,100-2,500 signals per half) all fail too.
- **Power:** with ~400 FIND days and a 10% false-discovery cut over ~400 cells, the screen could only see effects of ~10-37 points. So the
  honest wording is "no large effect", not "nothing there".
- `levels()` limitation (bot v3): a major low is dropped as soon as price trades a cent below it (no "spring" back above). Noted for any v4;
  the frozen bots are unchanged.
- AG's "location gate" lead (his calls at active 1h / 4h level reactions did better whether or not the pattern agreed: 11 + 15 calls vs 36
  elsewhere) is post hoc on tiny samples; a hypothesis for blind data only.
