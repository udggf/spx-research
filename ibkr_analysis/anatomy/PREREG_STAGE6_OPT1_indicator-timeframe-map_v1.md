# Pre-registration: Stage 6 OPT-1, which indicator works at which timeframe (optimisation study, round 1)

**Written 24 Nov 2026, about 00:22 AEST (uploaded to train2 at 00:25).** At this time no result of any option test exists (the download is finishing;
L5-O v1, v3 and v2 have not started). Nothing here was chosen after seeing an outcome.

**Owner, about 00:19 AEST:** "After the minute run, if fail, I would like to conduct an optimisation study. My suspicion
is some indicators work better across a longer time period rather than short ones, i.e. candlestick charts I notice work
best over 15m plus or daily, meanwhile Bollinger works 15m, 1m regardless. Rather than discarding, we find the optimal
spot for when to use which indicator at what timeframe. You focus on optimising and keep doing it."

**Runs only if L5-O v3 (every minute, all inputs) fails:** no trade type passes the 0.60 bar and no policy is a money
result. If v3's summary is missing (a crash), this study still runs.

## 1. What is measured

- **Rows:** one decision minute in five, 10:00 to 15:00 (rotating offset by day), on the same-day-expiry days of the
  option data: about 72,000 decisions.
- **Indicator-by-timeframe groups (about 65):** every usable column of the full minute matrix is put in one group by
  indicator family and chart timeframe, e.g. Candles @1m / @15m / @1h / @4h / @daily, Momentum (RSI, MACD, VWAP) per
  timeframe, Volume sequences per timeframe, Contraction per timeframe, Swing structure per timeframe, Volume against
  normal per timeframe, Volume flow per timeframe, Setups per timeframe, the level families, market profile, daily
  context, playbook B and E inputs, order flow, intraday regime, option quotes, clock.
- **New inputs, built for this study: Bollinger bands on 1m, 5m, 15m, 1h and daily** (20 bars, completed bars only):
  where price is against the band (z), the band width, and the width against its own 100-bar median. The matrix had no
  Bollinger columns.
- **12 targets:** buying one at-the-money call, and one at-the-money put, held 15 / 30 / 60 / 120 minutes at real bid /
  ask with commission (8 option targets, win = profit after costs), and SPY up or down over the same 15 / 30 / 60 / 120
  minutes (4 direction targets, no costs: pure identification).

## 2. Step A: the map

For every group and every target, the P2 model (unchanged) is fitted on that group's columns ALONE, with the purged
calendar-year CPCV (28 splits, 7 paths). Reported: out-of-sample AUC with a day-block 95% interval and the number of years
above 0.50. This is the direct test of the owner's suspicion: each indicator's score by chart timeframe and by horizon.

Also reported from the same predictions (no extra fitting, exploratory, many cells): each group's AUC by time of day
(10:00-11:30, 11:30-13:30, 13:30-15:00), by yesterday's VIX rank (low / middle / high third) and by the 1-hour trend state.

## 3. Step B: the optimised input set, chosen without looking at the test year

For each target and each test year: a group is selected if, on the OTHER seven years only, its group-alone AUC averages at
least 0.515 and is above 0.50 in at least 5 of the 7 (those scores come from models that never saw the test year or the
year being scored). At most the 12 best groups are kept. The P2 model is then fitted on the seven years and scored on
the test year. Four input sets are compared under this identical leave-one-year-out scheme:

1. the 69 inputs (baseline);
2. all inputs (the 955 plus Bollinger);
3. the selected groups only;
4. **the 69 plus the selected groups (primary).**

## 4. What counts as "a good improvement" (fixed now)

Either of:
- over the 8 option targets, the primary set's mean out-of-sample AUC beats the 69-input baseline by at least 0.010, with
  a day-block 95% interval of the difference above zero; or
- any option target reaches AUC >= 0.60 with its 95% interval above 0.50 and at least 7 of 8 years above 0.50.

Money is NOT tested here. The owner's bar stands: no money test below 0.60. If the first condition is met without the
second, the result is an input-set improvement to carry into the next model test, not a trading result.

## 5. Outputs

`OPT1_map_v1.csv` (group x target scores), `OPT1_when_v1.csv` (the time-of-day / VIX / trend cells), `OPT1_selection_v1.csv`
(how often each group was selected), `OPT1_summary_v1.json`, and `PROMPT_CLAUDE_after_OPT1.md`: a ready prompt with the
numbers and the next step, written whether or not the improvement condition is met.

## 6. Next rounds (each pre-registered before it runs)

Round 2: "when to use it": turn the strongest cells of the when-map into conditional inputs and re-test with the same
nested scheme. Round 3: model depth (interactions between indicator groups). No round re-uses a test year to choose.

## 7. Counting and discipline

Strict trial ledger: every group x target fit and every Step B fit counts (about 780 + 48; the exact number is printed).
The 2024-25 lockbox and the Massive holdout stay sealed. Playbooks B and E are not part of this study and stay parked.


## Amendment 1 (24 Nov 2026, 01:27 AEST; AFTER L5-O v1's result was read, BEFORE OPT-1 or v3 produced anything)

What prompted it: L5-O v1 finished at 01:21 AEST. 80 of its 208 trade types passed the 0.60 AUC bar, yet every policy lost
money. The high AUCs came from structure, not edge: the model learned WHEN a trade is less hopeless after costs (higher
volatility, later in the day), which the option prices already charge for.

- **When OPT-1 runs:** unless a v3 policy is a "money result" under v3's written rule. (The first wording, "no trade type
  passes the 0.60 bar", would have skipped this study for the structural reason above. The owner's condition was "if the
  minute run fails".)
- **Added: a money check.** For each option target and each of the four input sets: the mean return per $ at risk, after
  real spread and commission, of the decisions that input set ranks in its top fifth (per test year), with a day-block 95%
  interval and the number of positive years, beside the "take every time" mean. A cell counts only with its interval above
  zero and at least 6 of 8 positive years.
- Unchanged: the map, the nested selection, the four input sets, the "good improvement" rule. An AUC improvement without a
  money cell is reported as an input-set improvement only.
- Disclosure: this amendment was made knowing v1's result. It adds a stricter test and loosens nothing.


## Amendment 2 (24 Nov 2026, 08:47 AEST; BEFORE OPT-1 ran; v3 still running at 153 of 208 trade types)

What prompted it: two owner decisions this morning, after the v1 result and its cost split were reported.

1. **Money gate for option trades** (owner: "Sounds good" to the proposal). For option trades the gate is money, not the 0.60 score:
   the top fifth of decisions must earn above zero BEFORE costs, with the 95% interval above zero and at least 6 of 8 positive years.
   A money result also needs the same after costs (Amendment 1's cells). The 0.60 bar stays for pure direction tests.
2. **Holding to the end of the day is allowed** (owner, by voice: "I'm very happy for you to hold it until the end of the day if that's
   indeed what the current trend continuation says"; exit "when theta starts to decay too hard or there's no more momentum"). This
   replaces "no hold to the close".

Changes to OPT-1:

- **Three targets added:** `CALL_close`, `PUT_close` (at-the-money single bought at the ask one minute after the decision, sold at the
  bid at the quote stamped 15:55, $0.70 a contract a side) and `SPYUP_close` (SPY from the entry minute to 15:55). They go through
  Step A (map and when-map) and Step B (nested selection, four input sets) exactly like the other targets.
- **Money check extended:** for each of the 10 option targets and each input set, the top-fifth decisions' return BEFORE costs (mid to
  mid, per $ at risk) with a day-block 95% interval and positive years, beside the after-costs figure. "Gate cells" = point 1 above.
- **Unchanged:** the "good improvement" rule and every registered mean (the mean over the option targets, the map's sort order, the
  difference against the 69 inputs, the 0.60 list) still use the 8 original option targets. The to-the-close targets are reported
  separately. Selection thresholds, input sets, model, weights and validation are unchanged.
- **Self-check added:** the new pricing function must reproduce the registered after-costs returns of the 8 original targets, or the
  run stops. A check mode (targets built, no fit) was added to run this on the real files first.
- Trials: + 66 x 3 group fits and + 3 x 4 input-set fits; the script counts them in the strict ledger.

Disclosure, what was known when this was written: v1's result; v1's cost split; v3's partial log (153 of 208 trade types scored, none
pass); and a descriptive hold-to-the-close table on v1's 30-minute decision rows (`diag_L5O_hold_to_close_v1.py`, no model): with the
move since the open and a strong move so far, at-the-money single held to 15:55: +6.2% before costs [-3.7%, +16.0%], -1.1% after costs
[-10.5%, +8.3%], 4 of 8 positive years. Nothing in it selects a group, a threshold or an input set of OPT-1. No OPT-1 outcome exists.

Tested before it replaced the queued script: (a) on made-up outcomes (smoke mode, 202 days): every score near 0.50, good improvement False, the new sections and the prompt print; (b) on the real files in check mode (no fit): the 15 targets build (CALL_close 71,749 rows, PUT_close 71,842, SPYUP_close 72,271) and the new pricing reproduces the registered after-costs returns of the 8 original targets. The first check run failed (the quote store was already released); fixed, re-run, passed. Queued script replaced at 08:47 AEST, before v3 ended.


## Amendment 3 (24 Nov 2026, 08:53 AEST; BEFORE OPT-1 ran)

Owner, 08:50 AEST: "Optimisation study is more important, pause minute by minute, no point."

- **OPT-1 starts now**, without waiting for v3 to end. Amendment 1's run condition ("unless a v3 policy is a money result") is replaced
  by the owner's instruction.
- **v3 is paused, not deleted** (its processes are stopped in place and can be continued). State when paused: 160 of 208 trade types
  scored, none pass the bar, all 96 single call / put trade types done; no policy, no like-for-like 69-against-970 comparison yet.
- **v2 (every minute, 69 inputs) is taken out of the queue** for the same reason; its pre-registration stands if the owner wants it later.
- Nothing in OPT-1's design changes: targets, groups, nested selection, input sets, rules and the money check are as written above
  (including Amendment 2).


## RESULT (24 Nov 2026, 10:20 AEST; train2 `~/mm/out/OPT1/`, copies of the CSV / JSON files in this folder; 72,271 decisions, 1,204 days, 88 minutes, 1,050 fits)

**By the pre-registered rule: no good improvement.** The indicators placed at their best timeframe do not beat the 69 inputs.

**Step B, four input sets (leave one year out, selection nested)**
- Mean out-of-sample AUC over the 8 registered option targets: the 69 inputs 0.564; all 970 inputs 0.519; selected groups 0.558;
  the 69 plus the selected groups (primary) 0.558.
- Difference against the 69 (day-block 95% interval): all 970 -0.045 [-0.056, -0.033]; selected -0.007 [-0.011, -0.002]; primary
  -0.006 [-0.010, -0.002]. Adding inputs lowers the score; adding all of them lowers it a lot (training-minus-test gap 0.16 against 0.03).
- No option target reaches 0.60. Best: put, 15 minutes, 0.584 (the 69).
- SPY direction, the 69: 15 / 30 / 60 / 120 minutes 0.518 / 0.520 / 0.529 / 0.537; to 15:55 0.554 [0.531, 0.578], 7 of 8 years.

**Money check (top fifth of decisions per year, at-the-money single option, per $ at risk)**
- Owner's gate (above zero BEFORE costs, interval above zero, at least 6 of 8 positive years) is passed by three cells:
  call 60 minutes with the 69 (+2.8% [+0.2%, +5.3%], 7 of 8) and with the primary set (+2.6% [+0.1%, +5.0%], 7 of 8), and
  **call held to 15:55 with the 69 (+18.9% [+6.0%, +31.7%], 7 of 8)**.
- AFTER costs no cell passes (interval above zero and at least 6 of 8 positive years). Closest: **call held to 15:55 with the 69:
  +10.6% [-1.9%, +22.9%], 5 of 8 positive years** (2016 -16%, 2017 +1%, 2018 +33%, 2019 -7%, 2020 +20%, 2021 +18%, 2022 -2%,
  2023 +17%), 41.7% winners, 14,352 decisions. Taking every decision: -3.9% before costs, -12.3% after.
- The same target with the other input sets is not positive after costs: primary -0.3%, selected -0.8%, all 970 -8.0%. So the
  result depends on the input set, and it is one cell out of 40. Puts held to 15:55: +0.1% before costs, -7.4% after (the 69).
- Calls by hold, the 69, top fifth after costs: 15 / 30 / 60 / 120 minutes -3.6% / -2.7% / -1.7% / -0.3%; to 15:55 +10.6%.
  Before costs: +0.2% / +1.4% / +2.8% / +5.1% / +18.9%. The longer the hold, the more the fixed cost is covered.

**Step A, the map (each group alone)**
- 516 of 990 group-by-target cells have the interval above 0.50 and at least 6 of 8 years (about 25 expected by chance); for SPY
  direction 143 of 330. The indicators carry information; each alone is small (best direction cell 0.553).
- By timeframe, SPY direction (mean of 15-120 minutes): swing structure 1m 0.510, 15m 0.527, 1h 0.521, 4h 0.519, daily 0.514;
  swing levels 15m 0.528, 1h 0.517, 4h 0.519, daily 0.521; Bollinger 1m 0.514, 5m 0.513, 15m 0.522, 1h 0.528, daily 0.519; momentum
  1m 0.513, 15m 0.525, 1h 0.517, 4h 0.514, daily 0.504; candlesticks 1m 0.493, 15m 0.508, 1h 0.506, 4h 0.504, daily 0.492; volume
  sequences 1m 0.500, 15m 0.512, 1h 0.489, 4h 0.492, daily 0.491.
- The owner's two suspicions: Bollinger works at every timeframe (yes: 0.51-0.53, best at 1h); candlesticks work better at 15m or
  longer (partly: 15m is their best, daily and 1m are below 0.50; alone they are the weakest family).
- To 15:55 (call / put / SPY): daily context 0.559 / 0.551 / 0.553; order flow 0.537 / 0.556 / 0.542; volume-profile levels
  0.525 / 0.548 / 0.538; swing structure 15m 0.528 / 0.544 / 0.530; Bollinger 15m 0.526 / 0.534 / 0.532.
- Most often chosen by the nested selection (of 64 cases): swing structure 15m 64, option quotes 59, swing levels 15m 53, prior-day
  levels 52, volume-profile levels 51, swing structure 1m 49, momentum 15m 48.

**When-map (exploratory, many cells), SPY direction, mean over all groups:** VIX-rank high third 0.520, middle 0.504, low 0.501;
1-hour state "new down" 0.520, confirmed down 0.505, new up 0.506, confirmed up 0.501; time of day 0.509 / 0.510 / 0.510. The better
families reach 0.54-0.56 in the high-VIX third and in "new down" (volume-profile levels 0.562, prior-day levels 0.556, swing
structure 15m 0.550, Bollinger 1h 0.548), and about 0.50 in the low-VIX third (order flow 0.520 is the exception).

**Reading**
1. More indicators are not the lever: the 69 inputs already hold what the others add, and the extra ones cost accuracy.
2. The map answers "which timeframe" (15 minutes for most families) and gives a first "when" (high volatility, a fresh 1-hour downturn).
3. The one place the top-ranked decisions are positive after costs is the call held to 15:55. It is not proven (interval reaches
   -1.9%, 5 of 8 years, one input set of four, calls in a rising market 2016-2023). L5-O v4 tests exactly this with a per-minute
   hold rule; it was pre-registered before this result and started at 10:22 AEST.

Strict ledger: + 1,050 fits. Playbooks B and E are with the owner's second session.


## EXPLORATION after the result (24 Nov 2026, 10:25-10:45 AEST; owner: "more exploratory if it helps"; NOT pre-registered)

Everything below was looked for after seeing that the call held to 15:55 was the closest cell to money. It is on data used many
times and involves many cuts. Scripts `explore_X1_call_close_v1.py`, `explore_X1b_spy_direction_v1.py`, `explore_X2_robustness_v1.py`,
`explore_X3_placebo_v1.py`; output `train2:~/mm/out/X1/` (`X1.log`, `X1b.log`, `X2.log`, `X3.log`, `X1_rows_v1.parquet`).
The refit reproduces OPT-1's cell exactly (+10.6% [-1.9%, +22.9%]).

**X1: what the call result is made of (at-the-money call, the 69 inputs, held to 15:55, after costs)**
- By tenth of the model's score: lowest -33.9%, then -20% to -3% for tenths 2 to 9, **top tenth +24.5% [+5.9%, +42.5%], 7 of 8
  years**. With the threshold taken from the training years (no look at the test year): +20.1% [+3.4%, +36.6%], 7 of 8, $17.91 a contract.
- Time of day does not matter (+9.9% / +9.7% / +13.4% for the top fifth in the three windows).
- Top fifth by state: VIX rank low third +22.6% [+0.9%, +44.5%], middle -5.7%, high +9.5%; 1-hour "new down" +18.8% (8 of 8 years),
  "new up" +19.1%, confirmed up -1.1%, confirmed down +3.5%; SPY down since the open +12.7%, flat +17.4%, up +5.2%.
- **Concentration:** the top fifth sits on 590 days; only 36% of those days are positive and the mean of the day means is -6.9%;
  without each year's two best days it is -19.6% (0 of 8 years). The profit is a few very large days.
- **One trade a day** (first signal of the day, median entry 10:03): above the training years' 80th percentile +0.8% [-9.3%, +10.1%],
  $1.29 a contract, 573 days, 3 of 8 years; above the 90th +8.7% [-4.3%, +21.4%], $4.06 a contract, 362 days, 6 of 8 years.
- Direction: SPY ends above the entry on 61.1% of top-fifth decisions, 54.5% of all, 45.3% of the lowest tenth.
- The model leans on: VIX rank and VIX level, distance to the 1-hour high, price against yesterday's close and high, the session's
  SPY option flow, the trading day of the month, daily range, the gap.
- Puts: no positive cell (top tenth -5.1%; lowest tenth -46.7%).

**X1b: the same signal in SPY's own move to 15:55 (no option costs; basis points)**
- Every decision +1.5 bp. Above the training 90th percentile +18.1 bp [+4.7, +32.0], right direction 63.8%, 7 of 8 years.
- **One a day, first signal above the 80th percentile: +9.6 bp [+2.9, +16.4], right 57.6%, 8 of 8 years, 573 days**; above the 90th:
  +13.4 bp [+4.3, +22.9], right 61.9%, 7 of 8 years, 362 days. Every day at 10:00, no model: +2.2 bp [-2.3, +6.4], right 54.4%.
- The put model's signals do not show in SPY (+1.9 bp in the put's direction, interval through zero).

**X2: robustness**
- Inputs removed (one a day above the 80th, SPY bp): without the calendar +7.5 [+0.6, +13.5]; without the 10 day-level inputs
  +4.8 [-2.0, +10.7]; day-level inputs only +12.6 [-0.4, +24.5] (233 days); without option flow +7.1 [-0.1, +13.4] (8 of 8 years);
  without option quotes +10.7 [+3.2, +17.7] (8 of 8). It is mostly a day-type signal; no single input group carries it.
- Placebo (8 runs; each day given another day's outcomes): one-a-day SPY move -2.2 to +8.7 bp against the real +9.6; call above the
  90th percentile -16.5% to +4.3% against the real +20.1%.
- Simple filters with no model, one trade at 10:00: VIX rank low third +5.2 bp [+0.3, +10.0]; first three trading days of the month
  +10.4 bp [-1.2, +22.7] (170 days); gap down -2.1 bp and calls -15.5%. None matches the model.

**X3:** 200 placebo runs for a proper probability; result appended below when it ends.

**Reading:** on about 70 days a year the call model marks days when SPY tends to rise into the close (about +7 bp more than an
ordinary day). That is the most consistent thing found so far (8 of 8 years in SPY terms) and it is moderate, exploratory evidence.
As one call a day it is about break-even after costs; the large option figures come from a handful of big days. It is a lead to
confirm on unseen data, not a result.


**X3 (11:02 AEST): 200 placebo runs** (the 69-input call model fitted and scored on outcomes of another day of the same year).
- One a day above the 80th percentile, SPY to 15:55: real +9.6 bp; placebo mean +3.1, sd 2.4, largest +10.3; 1 of 200 at or above
  the real value (p = 0.010). Above the 90th: real +13.4 bp, 0 of 200 (p = 0.005).
- The call after costs: one a day above the 80th +0.8% against placebo -6.2% (14 of 200, p = 0.075); above the 90th +8.7% (2 of
  200, p = 0.015); every decision above the 90th +20.1% (0 of 200, p = 0.005).
- These p-values do not allow for the search that found the rule (about 10 to 40 things looked at). Suggestive, not proven.

**X4 (11:01 AEST): out-of-the-money options and big days** (`explore_X4_otm_big_days_v1.py`; a big day = open-to-close move in the
largest fifth, at least 0.95%; 241 of 1,204 days, 117 up and 124 down).
- L5-O v1's own trades (the only test where it could choose out-of-the-money strikes; holds of at most 120 minutes): it traded on
  209 of 241 big days (87%) against 492 of 963 ordinary days (51%); 75% of its big-day picks were out of the money against 59%.
  Big days: at the money +22.9% a trade ($20.15), 1 strike out +18.0% ($15.27), 2 strikes out +3.9% (-$1.96); total +$12,583.
  Ordinary days: -10.6% / -16.7% / -13.3%; total -$27,737.
- The call signal, one call held to 15:55, same 395 days for every strike: 3 / 2 / 1 dollars in the money +1.1% / +2.0% / +2.3%
  ($3.08 / $3.90 / $2.73 a trade); at the money +0.9% (-$0.15); 1 / 2 / 3 strikes out -3.9% / -13.3% / -29.0%. On the 74 big up days:
  +78% to +115% in the money, +145% at the money, +181% / +224% / +244% out of the money, but fewer dollars the further out
  ($296 down to $100 a contract); on the other days -16% to -24% in the money, -32% at the money, -46% / -68% / -92% out.
- Signal days are big up days 14.5% of the time against 5.4% for other days (base 9.7%); big down days 9.2% against 11.3%.
- Reading: out-of-the-money calls pay the most per dollar on the big days, but the signal finds a big up day only about one day in
  six, which is not often enough for them. The best strike for this signal is 1 to 2 dollars in the money, and it is still about
  break-even.

**Freeze (11:05 AEST):** `freeze_CD_candidate_v1.py`, bundles `CD57_frozen_v1.joblib` and `CD45_frozen_v1.joblib`, lockbox candidate
`PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`. Leave-one-year-out, 57 inputs: signal days +10.7 bp [+3.2, +17.7], 8 of 8
years, 43.5% of days; days without a signal -6.2 bp [-11.4, -1.0]. 45 inputs (no order flow): +7.4 bp [-0.5, +14.1], 6 of 8.

**X5 (11:15 AEST; owner: "then we limit ordinary days or try to"): can the model skip ordinary days?** (`explore_X5_limit_ordinary_days_v1.py`, `~/mm/out/X1/X5.log`; the 69 inputs, leave one year out, options held to 15:55)
- A move to 15:55 bigger than the at-the-money straddle price: UP happens on 15.5% of decisions, AUC 0.577 [0.546, 0.607], 8 of 8 years, 10.8% in the lowest tenth of the score and 24.9% in the highest; DOWN 14.1%, AUC 0.577 [0.545, 0.612], 8 of 8, 9.4% to 17.9%; either way 29.6%, AUC 0.557, 25.9% to 38.0%.
- Each option bought only above its own model's 90th percentile (every such decision / one a day), after costs: call at the money +12.2% [-1.3, +26.4] / +2.0%; 1 strike out +5.6% [-15.3, +27.1] / +1.2%; 2 out +15.8% [-17.2, +48.9] / -2.4%; 3 out +42.2% [-11.6, +105.0] / +2.0%. Every decision without a filter: -12.3% / -26.2% / -33.6% / -39.0%. Without each year's 2 best days every filtered figure is negative (-11% to -38%).
- Puts stay negative even filtered (at the money +0.2%, 1 out -4.1%, 2 out -17.9%, 3 out -26.7%).
- A "will it at least double" model and the "big up" model for the 2-strikes-out call: +13.3% and +9.3% over every signal, -20.7% and -1.6% one a day.
- Reading: the filter removes most of the loss on out-of-the-money calls (from -26% to -39% up to about zero), but it lifts the rate of big moves only from about 15% to about 25%, which is not enough for a dependable profit; what is left rests on a few days a year.
