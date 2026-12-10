# v3 step A: does this level hold, does this break hold (5 Dec 2026; written before any code or result)

Plan: `PLAN_2026-12-05_v3-tree_DRAFT_v1.md` (owner: "yep", 5 Dec). Step A is SPY price only; no option data. Its models become inputs to the short leg (v3) and to the daily level leg.

## Data
- Intraday: SPY 1-minute RTH, Nov 2018 - Dec 2020 and 10 Jan 2022 - 19 Nov 2025 (`lw_common.data`, which holds no reserved date), built into finished 5-minute candles (END labels).
- Daily: SPY daily 29 Jan 1993 - 19 Nov 2025 without calendar 2021 (`lw_out/daily_SPY.parquet`; rows flagged reserved are dropped). VIX daily close from the files on train2 (to 2 Nov 2025; later days missing = left empty).
- Reserved (calendar 2021, 20 Nov 2025 on) is never read.

## Levels (owner's windows: 1m / 5m = today, 1h / 4h = 2 to 3 days, daily = a week)
- **Intraday (5-minute):** today's high and low so far (left out: the last 30 minutes); prior session's high, low and close; the 2-session and 5-session high and low; the first 15 minutes' high and low.
- **Daily:** prior day's high and low; the prior 5 days' high and low; the prior 20 days' high and low.

## Events (finished candles only)
- **Touch (will it hold?):** a candle's high reaches within 0.1 u below a level above price (or its low within 0.1 u above a level below) or pierces it, and the candle **closes on the near side**; price was not within 0.1 u of that level in the previous 6 candles (30 minutes; daily: 5 days).
- **Break (will it hold?):** the first candle that **closes beyond** the level by at least 0.1 u; it had not closed beyond in the previous 6 candles (daily: 5 days).
- u = intraday: the typical 15-minute move (previous 20 sessions, same minute); daily: the 20-day average range. Several levels at one touch: the nearest counts, ties in the order listed.

## Outcomes (first passage on 1-minute prices from the candle's close; daily: on daily highs and lows, a day that hits both counts as against)
- **Hold = 1** if price reaches 0.5 u further away from the level (back toward the near side) before it reaches 0.5 u beyond the level, within 60 minutes (daily: 5 days); else 0.
- **Break holds = 1** if price reaches 1.0 u further beyond the level before a 1-minute close back 0.1 u inside it, within 60 minutes (daily: high / low reaches 1 u beyond before a daily close back inside, within 5 days); else 0.

## Inputs (12 a model; signs set so + = toward the level / in the break's direction)
level type; distance of the close from the level (u); minutes (daily: days) since the level was set; minutes (days) since price was last within 0.1 u of it; how many times price touched it in its window; rejection wicks into the level zone in its window (in candle ranges); trend of the window (net move over sum of moves); approach speed (last 30 minutes' move, daily: 5 days', in u); the event candle's wick into the level and its body (in u); volume against the same clock time of the last 20 sessions (daily: 20-day average); volatility (u against its 20-session median; daily: VIX and its 5-day change). Time of day (intraday only).

## Random-level control (the geometry trap: a fresh extreme "holds" more often at any price)
Each real level gets one twin at the same price shifted by a random 1 to 3 u, either side (seed 20261208). Twins go through the same event rules, outcomes and inputs; their "type" is the parent's. A twin that falls within 0.5 u of any real level is dropped.

## Model and test
- LightGBM classifier per question (hold, break) per scale (5-minute, daily): depth 3, at least 2% of training rows in a leaf, 400 trees, learning rate 0.03, 5 seeds averaged. No tuning.
- **Walk-forward, never scored on fitted years:** intraday test years 2023, 2024, 2025 (each fitted on all earlier usable years, last 5 sessions dropped). Daily: test blocks 2008-2014, 2015-2020, 2022-2025, each fitted on all earlier years.
- **Pass for a model (each of the four separately), all of:**
  - A1: pooled out-of-sample AUC at least **0.60**, and at least 0.57 in every test block (the standing rule: no money test below AUC 0.60);
  - A2: real-level AUC minus twin-level AUC at least **+0.02**, day-block bootstrap (5-session blocks, 20,000 draws, seed 20261208) one-sided p < 0.05.
- A model that passes A1 but not A2 may still be used in step C as a plain movement read, labelled "not level-specific". A model that fails A1 is dropped.
- **Rehearsals, same code, before the real run:** outcomes shuffled between days of the same year (every AUC about 0.5, no pass); planted (+0.15 added to the hold probability when the touch count is at least 2, drawn as Bernoulli): A1 must pass for the hold models.
- Look-ahead test: prices after a random minute spoiled on 20 days; inputs of earlier events must not change.
- Audit: an outside reviewer reads the code before the real run. One real run; results written here and in the cycle log.

**Expected:** an AUC around 0.55 to 0.58 for the intraday models (SPY's next hour is close to a coin flip) and somewhat higher for daily; the 0.60 bar may well fail, in which case v3 goes on without step A, as the plan says.

## Amendment 1 (5 Dec 2026, before any code has run)
- **Owner: "even if failed ... we pretrain those because we believe tree will find interaction of those with what we have."** The four models' answers go into step C **whatever A1 and A2 show**. A1 and A2 are still computed and reported, as a reading of what the answers carry on their own, but they no longer decide inclusion. The money test in step C decides.
- **Quiet window:** "not within 0.1 u in the previous 6 candles (daily: 5 days)" counts only candles / days **after the one that set the level** (otherwise the prior day's high could never be touched on the daily scale).
- **Planted rehearsal made strong enough to be found:** +0.15 to the hold probability gives an AUC of about 0.54 by arithmetic, below the 0.60 line it is meant to clear. The plant is instead: label set to 1 with probability 0.6 when the touch count is at least 2 (AUC about 0.66 by arithmetic).
- **Seeds:** each tree uses 80% of rows and of inputs (bagging), otherwise five seeds would be identical.
- **Two inputs defined exactly:** "volatility" = the typical 15-minute move at that minute against its median over the previous 20 sessions (daily: VIX and its 5-day change); time since last near = minutes (daily: days) since price was last within 0.1 u of the level before the event candle, searched over the 2 previous sessions and today (daily: 60 days).

## Amendment 2 (5 Dec 2026, before any real outcome is read; outside audit `fable_out/GEMINI_2026-12-05_v3-stepA-audit.md`, all items applied)
- Bootstrap blocks are one shared date map for real and twin (they were built separately and drifted out of step); AUC gives ties one half.
- Twins use a plain 6-candle (daily: 5-day) quiet window; the "after the setting candle" rule is for real levels only.
- A level exactly at the previous close is skipped (its side is undefined).
- **"Break holds" is measured 1 u further from the event candle's close**, not from the level, so a break candle that already closed 1 u beyond does not count as won before anything happens.
- Twins are shifted by the day's median typical move (prior sessions only), not the 09:50 value.
- The real run refuses unless the noise rehearsal passed nothing and the planted one passed A1 on both hold models. Shuffles keep touch and break apart and move whole days.
- Rehearsals and the look-ahead test are rerun on this code.
- **Checks on the final code (no real outcome read):** look-ahead test: 14 clean spoiled days (no other spoiled day in the previous 45 sessions, since the volatility ratio reaches back 40), largest difference 7e-15; daily: 6,070 events before the cut, difference 0. Rehearsals: noise passed nothing (AUC 0.48-0.51); planted found in both hold models (intraday 0.62, daily 0.64). **The daily twin control cannot be measured:** with the plain 5-day quiet window almost no twin is touched after 2008 (0 twin events in the three daily test blocks), so daily A2 is reported as "not measurable" (the code's diff against 0.5 is not a twin comparison).
- Event counts: intraday real 5,351 touches / 7,733 breaks, twins 3,052 / 3,858 (1,456 days); daily real 4,132 / 3,589 (1993-2025 without 2021).

## RESULT (5 Dec 2026, about 18:50 AEST, the one real run; answers saved in `va_out/va_scores.parquet` for step C)
- **5-minute, does the break hold: A1 PASS.** AUC 0.615 (2023 0.605, 2024 0.608, 2025 0.637), 3,918 breaks, 39% held. Fake levels: 0.603, difference +0.012 (p 0.22): **A2 fail**, so its skill is a movement read, not something special about the level.
- **5-minute, does the level hold: A1 fail.** AUC 0.568 (0.573 / 0.590 / 0.538), 2,797 touches, 60% held. Fake levels 0.551 (difference +0.017, p 0.16).
- **Daily, does the level hold:** AUC 0.552 (0.552 / 0.551 / 0.557), 2,160 touches. **Daily, does the break hold:** AUC 0.543 (0.511 / 0.565 / 0.587), 1,995 breaks. Both under 0.60. A2 not measurable (no fake-level events in the test years; the printed "A2 true" compares with 0.5, not with fake levels, and is ignored).
- **Reading:** all four carry some information (every AUC above 0.54 in every test block), the break model clearly, but none of it is specific to real levels where it can be measured: fake levels at the same distance behave nearly the same, as the outside research warned. By the owner's rule all four answers go into step C, which decides with option money.
