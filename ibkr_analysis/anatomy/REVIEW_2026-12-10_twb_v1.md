# REVIEW 10 Dec 2026: the trend-workbench Chan port and its one-run test (v1)

Independent code review of `twb_port_v1.py`, `twb_train2_v1.py` (with `rb1_train2_v1.py`, `holdout_2021.py`) against
`PREREG_2026-12-10_trend-workbench-chan-method_v1.md` and `AUDIT_2026-12-09_methodology_v1.md` section 5. `run` was NOT executed.
Nothing was edited or committed. Local and train2 copies are byte-identical (md5 of all four files match).

## Verdict: GO

No defect found that changes a call, a plan, an outcome, a statistic or a word. Two small items below (D1, D2) are real but
cannot move any judged word; fix them before the run only if you want the record exact (each is one line, and `selftest` must be
re-run after). Nothing found requires a rules change.

## Defects

**D1 (minor, code). Half-day time exit one minute late.** `twb_train2_v1.py:391` `cap_min = (205 if D[cap_day]["half"] else CAP_MIN)`.
`CAP_MIN = 384` is the 15:54 bar (close 15:55, 5 minutes before the bell); the same rule on a 13:00 half day is index 204 (12:54 bar,
close 12:55), which is also what `rb1` uses (`close_at(a, 775)` = index 204). 205 exits at the 12:56 close.
Demonstration: `review_twb/diag_madeup.py` prints `half-day cap 205 -> bar starts (12, 55) | rb1 ... -> index 204`.
Distorts: reading 3, 1h only, plans whose time exit falls on a half day (cap day = the session after entry; about 3 days a year),
by one extra minute of exposure. Effect on mean R is negligible; no word can change. Fix: `204 if D[cap_day]["half"] else CAP_MIN`.

**D2 (minor, reporting). Reading 3 lacks the "one judged year carries more than half" flag.** The rules (Words: "flagged, not failed,
when one judged year carries more than half the excess") apply to both judged readings; `shuffle_stat` (lines 296-305) computes it for
reading 2, `reading3` / `plan_stats` (lines 416-453) do not. The per-year `mean_R` and `n` are written, so the flag can be computed
by hand afterwards. Distorts: nothing in the words (the flag is not a gate). Fix: in `reading3`, add
`one_year_carries_over_half = tot > 0 and any(n_y*mean_y > 0.5*tot)` with `tot = sum(n_y*mean_y)` over judged years.

## Notes (not defects)

- **Stop-first vs the workbench's "opens at target".** `forecast-validation.ts` exits at target 2 when a bar *opens* at or past
  target 2 even if it later touches the stop; `simulate_exit` (lines 328-334) takes the stop when both touch in a minute. This is the
  pre-registered rule ("stop first when both touch in one minute"), conservative, and on 1-minute bars rare. Listed as a departure
  for the record, not a fix.
- **2024 / 2025 are kept out by `rb1.YEARS` and the `run` assert (line 671), not by `holdout_2021.keep`**: `keep(20240102)` is True
  (it only drops 23 Dec 2020 - 7 Jan 2022 and 20 Nov 2025 on). Safe as written because `run` asserts the loaded years equal
  train + judged exactly; do not reuse `keep` alone as a 2024-25 guard elsewhere.
- **Rehearsal coverage.** `rehearse` runs the same `engine()` as `run` (bars, calls, readings 1-3, shuffles, words), so it does test
  the run path. Its made-up days have no half days, no holidays and no >4-day break; those branches were exercised only by the
  train-year `power` run (series, calls, matrices, plans) and by my checks below. `run` adds only `R1.load()`, `HO.refuse`, the
  year assert and the JSON dump (the dump path ran in `rehearse`). A crash in `run` would write no result file, so it could not
  record a wrong number.

## What I checked and found sound

**1. Faithfulness (line by line against the TS source, read as text into a new scratch folder; none of it run).**
- `chan.ts`: `mergeIndexed` (incl. the left-edge close rule), `findFractals` (confirmedAt = third merged bar's endIndex),
  `canFormPen` new/old, `buildPens` (same-type replacement, confirmed = not last pivot, confirmedAt of the next pivot),
  `confirmedRuns`, `constituentRange`, `buildSegments` (bootstrapping and `first`, the initial-overlap test, feature-sequence turns
  case 1 / gap case 2 with `reverseFeatureConfirm` and the breach test, lesson-71 three-pen break with the running max/min of
  earlier prices, candidate sort by (known, end), the "next" filter, `developing`), `buildCenters`, MACD 12/26/9 seeded at the first
  close, the score (18 / 12 / 7 / round(clamp(hist/price x 15000, +-10)); 50 under 35 bars; JS `Math.round` reproduced). The
  `findIndex(k > start && from.index == pivot.index)` lookup is replaced by a dict; equivalent because from-indices strictly increase
  in a connected run.
- `confluence.ts`: MACD state (last 3 earlier hist, tolerance max(price x 1e-5, eps)), same-slot relative volume (bar start minute,
  earlier dates, one per date, last 20, needs 5, zero volume -> insufficient, 1.2 / 0.8), higher direction (first three factors,
  +-7), `assessConfluenceSide` (opposed = MACD opposed AND higher opposed, with volume not insufficient), staleness by
  `elapsedTradingMinutes` (weekdays only, 570-960, 370-day cap) > 2 higher bars, 15-minute delay on both sides.
- `timeframe-context.ts`: US map 5m->15m, 15m->1h, 1h->4h; 4h windows end 13:30 / close (half day 13:00) - port keys match;
  `breakout-vwap.ts` continuity (adjacent slots, last-to-first across sessions only when the days between are closed) - port's
  `adjacent` uses consecutive data days, equivalent because the data has no missing session (checked below).
- `forecast.ts`: ATR14 with the previous close, buffer max(0.2%, min(ATR, 8%)), `confirmedLevels` (point validity, 160-bar
  activity, center checks incl. extension and latest-touch anchor, preference then newest, dedupe by price), near 0.15-3 buffers,
  volatility mode, call >= 60 / short >= 60, `assessTimeframes`, the veto (opposed + countertrend), `readySide` (retest 1.5 buffers,
  zones, triggers, stops, targets 0.3 / 8 / 0.25 buffers, 1.5R / 2.5R fallbacks), `validGeometry` on both sides.
- `forecast-validation.ts` pre-entry rule (stop kills, ambiguous, missed, triggered, expired at 12) and `enforceSinglePosition`
  (earliest entry, busy until exit). `direction-scorecard.ts` outcome / baseline / tally / paired interval (z 2.2414).
- No divergence on the decision path that changes a call. Fixture self-test: 59 checks pass on train2 (re-run in `review_twb`).

**2. Causality (train2, TRAIN years 2016 + 2018 only, `review_twb/diag_causal.py`).** 25 random 2018 decision bars per bar length
(41 of 75 with a call). For each: (a) history truncated at the decision bar's close (later days dropped, rest of the day blanked),
series rebuilt; (b) every minute after the decision close replaced by an unrelated random walk. Full record (ready, call, score,
mode, veto, higher-ready, buffer, zone, trigger, stop, T1, T2, rule) identical in 75 / 75 for (a) and 75 / 75 for (b). The repainting
risk of fractals / pens is handled because each call is computed only on the closed prefix (rolling 800-bar window), and the higher
bar is the last one whose end is at or before the decision close (`hlast`, partial higher bars never selected).

**3. Timing and fills (made-up data, `review_twb/diag_madeup.py`; plus the script's own selftest).** 5m: confirmation on the bar
after the call, entry at the next bar's first-minute open + 1 cent (100.21), a minute touching both stop and target 2 exits at the
stop - 1 cent (99.54, R -1.015); a confirming bar that also touches the stop is "ambiguous-confirmation"; no touch -> 15:55 close
- 1 cent. 1h: call at the bar ending 15:30, confirmation on the next session's 09:30 bar, entry 10:30, time exit at 15:55 of the
session after entry, hours 18.42 = (390 - 60 + 385) / 60 + 6.5 as the rule says. Reading 2 move = close at min(T + 12 bars, 15:55)
for 5m / 15m, 12 adjacent bars for 1h; reading 1 = sign(close of bar t+12 - open of bar t+1), baseline over 13 adjacent bars.
Data: every skipped weekday in all seven open years is an NYSE holiday (incl. 5 Dec 2018, Juneteenth 2022); no session has a missing
minute; half days are exactly the NYSE early closes (date / row-count read only for 2017 / 2019 / 2022).

**4. Holdout.** `R1.load()` reads only 2016-2020, 2022, 2023 and applies `keep` (drops 23 Dec 2020 - 7 Jan 2022 and 20 Nov 2025 on),
then `refuse`; `run` asserts the year set; `power` sets train years and asserts them. Nothing reaches 2021, 2024, 2025. The 2020/2022
break (> 4 days) restarts the series, so no window, outcome, plan or higher bar spans it (checked: adjacency and `cap_day` seg test).

**5. Statistics and words.** Shuffle: within year, whole days, slot for slot, calls fixed, 2,000 shuffles, seed 1210 + bar minutes,
p = (1 + #shuffle >= observed) / 2,001, excess = mean - shuffle mean, range = excess +- 1.96 x week-clustered SE. Reading 3: mean R
of single-position plans, week-clustered normal p, edge = mean of 2(0.8 + 0.9 h)/risk bp over the judged plans. K = 6,
alpha 0.0083, z 2.394. FAIL = hi95 < edge; PASS = not FAIL, excess > 0, p <= alpha; else NOT RESOLVED; years shown with "scored"
at 100. Week clustering is not too narrow: on 2016 + 2018 (SE ratios only, no means printed) 2-week / week = 0.88 (1h), 0.90 (15m), 0.89 (5m),
month / week = 0.86 / 0.88 / 0.65, so the week SE is the wider one, including for 1h outcomes that cross a weekend. Power and rehearsal
JSONs match the figures in the rules file.

Review scripts (train2, `~/mm/ag_work/review_twb/`, read-only): `diag_days.py`, `diag_causal.py`, `diag_madeup.py`, `diag_se.py`.
