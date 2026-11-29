# Step 1 - Condition Map on SPY 2016-2023 (written 22 Nov 2026 BEFORE running; owner "begin")
Agreed order: condition map -> condition-to-strategy mapping (owner) -> one verified 1-minute replay (Antigravity builds, Claude
audits) -> sealed lockbox. This step reads CONDITIONS ONLY. No strategy, no money test. Both holdouts stay sealed.

## Labels (each known at the day's close, built from the frozen layers only)
- **L1 regime:** frozen Layer 1 Rule A at the close.
  - Primary label = the daily state: UP (last two confirmed swing highs AND lows higher), DOWN (both lower), SHAKING (mixed / not
    enough swings).
  - Sub-label: do the 4h and 1h Rule-A states (last bar of the day) agree with the daily state (ALIGNED / MIXED)? Reported as a split,
    not as extra cells.
- **L2 location:** frozen Layer 2 levels known at that day's OPEN:
  - prior day high / low; prior-week high / low; prior-month high / low;
  - prior-day POC / VAH / VAL; prior-week wPOC / wVAH / wVAL;
  - active frozen swing levels of the 1h, 4h and daily timeframes.
  - Not used: the prior close itself (it is the reference) and the opening range (it forms during the day).

  Frozen Layer 2 has no daily touch band, so no distance number is invented. Location is read from what price did at those levels:

  | Label | Condition (checked in this order) |
  |---|---|
  | BREAK UP | the close is above a level that was above the prior close |
  | BREAK DOWN | the close is below a level that was below the prior close |
  | AT SUPPORT | the day's low traded at or through a level below the prior close, and the close stayed above it |
  | AT RESISTANCE | the mirror |
  | MID | no level touched, or both sides touched |

- **L3 participation:** frozen Layer 3a relative volume = the day's volume / the median of the previous 20 days. LIGHT <= 0.7,
  HEAVY >= 1.5 (ultra >= 2.5 counted inside heavy, reported), else NORMAL.
- Cells: 3 x 5 x 3 = 45. VIX (2016-19 terciles) is reported beside them, not as cells.

## Two-phase discipline
- **Phase A:** label frequencies only, NO outcomes, so the location definition can be judged on balance alone.
- **Phase B:** outcomes. If phase A shows a degenerate label (e.g. a label on > 60% or < 3% of days), the definition is revised before
  phase B and the revision is recorded here.

## Outcomes (phase B), from the official closes with real dividends
- Horizons: overnight (close -> next 09:30 open, 1-minute open), next day, next 3 days, next 5 days.
- Each reported raw and as excess over SPY's trailing 252-day average for that window (causal).
- Statistics:
  - mean, up-share, days, t;
  - Newey-West t for the overlapping 3- and 5-day windows;
  - each period separately: 2016-19 and 2020-23.

## Separation tests (identification, not money)
1. **Permutation:** is the spread of next-day / overnight / 5-day excess across cells (day-weighted between-cell variance) larger than
   with labels shuffled across days? 2,000 shuffles per period.
2. **Stability:** Spearman rank correlation of the cell means, 2016-19 vs 2020-23 (cells with >= 20 days in both); permutation p.
3. **Ascending, one layer at a time (owner's order):** L1 alone, then L1 x L2, then L1 x L2 x L3. Each is tested as in 1-2, so it
   shows what each layer adds to the separation.

## Checks and outputs
- Look-ahead check: labels rebuilt on data cut at 2020-12-31 must be identical up to 2020-12-23.
- Outputs:
  - condition_map_daily_v1.csv: every day's labels, the level that set the location and its price, the per-timeframe Rule-A states,
    relative volume, VIX, and the outcomes;
  - 10 sample days printed for an eye check against a chart.
- Then STOP for the owner (who sets the condition-to-strategy mapping) and Antigravity's audit.

## REVISION 1 (22 Nov 2026, after phase A frequencies only - NO outcomes computed or seen)
**What phase A showed:** location was degenerate.
- BREAK UP + BREAK DOWN = 85-90% of days; AT SUPPORT 2-4%, below the 3% floor.
- The cause: ~142 levels in play per day, mostly 1h / 4h swing levels, so almost any close crosses one.

**Revision, taken from frozen definitions, not from data:**
1. Level set = the frozen Layer 2 near_level rule for the DAILY timeframe: day levels plus DAILY swing levels only (1h / 4h swings
   dropped; they belong to intraday decisions).
2. Only RANGE levels can be BROKEN:
   - prior-day high / low; prior-week high / low; prior-month high / low; daily swing highs / lows.
   - VALUE levels (prior-day POC / VAH / VAL, prior-week wPOC / wVAH / wVAL) lie inside the prior range: they count only as support /
     resistance TESTS (Dalton: range breakout vs value test).
   - Precedence otherwise unchanged: BREAK UP / BREAK DOWN on a range level, else a test of support / resistance on any level,
     else MID.

Phase A is re-run before phase B.

## OWNER INSTRUCTION (22 Nov 2026, before any outcome was computed): "do not infer results - we are prepping information, the model
## should learn itself which to use and what to do"
- Phase B outcome analysis is CANCELLED: the per-condition outcome tables, the separation tests, the stability tests and any
  hand-made condition -> strategy mapping. Claude does not summarise or interpret outcomes.
- Step 1 now delivers an INPUT DATASET for the A100 learner (condition_map_daily_v1.csv) with:
  - the frozen-layer labels AND their underlying numbers: Rule-A states per timeframe; nearest range / value level above and
    below the close, in ATR; levels touched; relative volume; VIX;
  - forward returns stored only as learning TARGETS (overnight, 1, 3, 5 days; raw and causal excess), not summarised.
- Kept: the phase A label-balance check, the look-ahead check on every input column, and 10 sample days for an eye check.
- The learner decides which inputs and which strategies to use. It is validated on 2016-19 / 2020-23; the lockbox and the Massive
  holdout are opened only on the owner's approval.
