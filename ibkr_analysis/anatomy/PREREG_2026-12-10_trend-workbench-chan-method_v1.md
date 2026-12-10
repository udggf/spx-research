# PREREG: the trend-workbench Chan method (third party, Apache-2.0) on SPY 5m / 15m / 1h, judged in basis points (v1)

Written 10 Dec 2026 (Brisbane), before any judged number exists. Coordinator's brief (10 Dec): port the method, keep its constants,
pre-register a test of it on SPY by the method of `AUDIT_2026-12-09_methodology_v1.md` section 5 (money-type measure first, shuffle
baseline, power line before the run, rehearsal, three words, years shown not gated). Build and rehearse only: `run` has NOT been
executed. US$0, no paid data. [fill] = my choice where the method or the brief is open.

## Source and port
- GitHub `nhovongoc0-max/trend-workbench` (public, Apache-2.0), `work/chan-market/lib`, read as plain text on 10 Dec 2026; none of
  its code or build scripts was run. README: a Chan-theory (缠论) workbench: fractals, strokes (笔), segments (线段), segment centers
  (中枢), a direction call (long / short / unclear) scored from the structure, MACD, relative volume and the higher timeframe,
  long / short plans (entry zone, trigger, stop, two targets), and its own check ("方向成绩单": record the call, verify after the 12th
  completed bar against "the prior move continues", with sample counts).
- `twb_port_v1.py`: Python port of `chan.ts` (inclusion merge, fractals, new-pen rule, segments by feature sequence incl. the gap
  case and the "lesson 71" three-pen break, segment centers, MACD 12/26/9, the bias score), `confluence.ts` (MACD state, same-slot
  relative volume, higher-timeframe structural direction, the side assessment), `forecast.ts` (confirmed levels, support /
  resistance, the call, the veto, both plans and their geometry check), `direction-scorecard.ts` (the 12-bar check, its baseline, the
  paired interval) and the pre-entry rule of `forecast-validation.ts`. Constants unchanged. Apache-2.0 header names the files.
- **Fixture reproduction** (`python twb_port_v1.py`, also run by `twb_train2_v1.py selftest`): 59 checks pass on train2 (57 on
  Windows, where the two time-zone fixtures need a tz database). Reproduced: chan.test.ts 12 of 15 tests, chan-centers.test.ts 15 of
  15, confluence.test.ts 8 of 15, direction-scorecard.test.ts 5 of 5, forecast.test.ts 18 of 30 (two chan tests and one confluence test only in part; the list is in `SELFTEST_NOTES`).
  Not reproduced, by design: historical calibration, scenarios and watch setups (not part of the call or the plan); feed / provider /
  symbol / adjustment identity, live unclosed quotes, China and Eastmoney time labels, display copy and the market-regime shadow
  filter (metadata, display and a filter the workbench itself marks "research only"); `trade-plans.ts` and its tests (the legacy
  plan chain; the workbench's current plan is the forecast's, and its own validation says "legacy tradePlans disabled").

## The call, as ported (at each bar close, from bars up to and including that bar)
1. Window: the last **800** closed bars of the bar length (the workbench's default candle request), carried across sessions and
   years; restarted only after a break of more than 4 calendar days (data start Jan 2016; the 2021 hole) [fill]. Same 800 for the
   higher timeframe.
2. Structure on the window: inclusion merge, fractals, pens (new rule), segments, centers. Score `long` = 50 + 18 x (close above /
   below the last center, else 0) + 12 x (last confirmed segment up / down) + 7 x (last confirmed pen up / down) + round(clamp(MACD
   histogram / close x 15000, -10, 10)), clamped to 10..90; 50 with fewer than 35 bars. This score is the method's "score".
3. Levels: confirmed fractals, confirmed pen ends and center bounds (center bounds only from three confirmed connected segments),
   active within the last 160 bars. Buffer = max(0.2% of price, min(ATR14, 8% of price)). Support / resistance = nearest level 0.15-3
   buffers away; if neither exists the mode is "volatility" and the call is unclear.
4. Call: long if score >= 60, short if <= 40, else unclear; at least 35 bars. **Veto**: a long (short) becomes unclear when the higher
   timeframe's structure is short (long) AND MACD is ready and short (long) AND relative volume is ready (the conjunction
   `opposed` + `countertrend`). Higher timeframe (their US map): **5m -> 15m, 15m -> 1h, 1h -> 4h** (4h = 09:30-13:30 and 13:30-16:00,
   their US four-hour windows), built from the same SPY minutes, only bars completed by the decision bar's close; direction = +-7 cut
   on its center / segment / pen terms; needs 35 bars; "stale" by their weekday trading-minute rule (two higher bars). Relative volume
   = this bar's volume / mean of the same clock slot on up to 20 earlier dates inside the window (needs 5; ratio >= 1.2 expanded).
5. Plan of the called side (their `readySide`): retest (pullback / rebound) when the call's own level is real and within 1.5 buffers,
   zone = level +- 0.12 buffer, trigger = the level, stop = level -+ 0.55 buffer; otherwise breakout / breakdown beyond the opposite
   level, zone 0.10-0.35 buffer past it, stop 0.45 buffer back. Target 1 = the next real level beyond the zone by 0.3 buffer (within 8
   buffers), else 1.5R (at least one buffer); target 2 = the next level 0.25 buffer further, else 2.5R (at least one buffer past T1).
   Both sides must pass their geometry check or there is no call at all.
6. Bars: regular session, start-labelled; 1h bars are 09:30, 10:30, ... 15:30 (the last is 30 minutes, their slot rule); half days
   are history only, not decision days [fill].
7. **One deliberate departure:** their US feed is 15 minutes delayed, and their own validation therefore never enters a US intraday
   plan. Our feed is real time: a call is known at its bar's close, their check's 12 bars start with the next bar, and a plan enters at
   the next bar's open.

## Data
SPY 1-minute bars on train2 (`rb1_train2_v1.load()`, start-labelled, minute 570 = the 09:30 bar), every load through
`holdout_2021.keep` / `refuse`. Years 2016-2020, 2022, 2023 only; **train 2016 / 2018 / 2020 / 2023 shown, judged 2017 / 2019 /
2022**. Never 2021, 2024, 2025 or anything from 20 Nov 2025.

## Readings
**Reading 1, their own check (shown, no word).** At every full-session bar close with a ready call (all slots, including after 15:50):
outcome = sign(close of the 12th bar after the anchor - open of the 1st bar after it); hit = call equals outcome (a flat outcome is a
miss); their baseline "the prior move continues" = sign(anchor close - close 12 bars earlier), only when those 13 bars are adjacent;
flat baselines leave the pair. 12 bars = 1 hour (5m), 3 hours (15m), about 1.7 sessions (1h). Windows cross sessions for all three
lengths, as their continuity rule allows (the last bar of a session is adjacent to the first of the next); a missing bar or the 2021
hole is a gap. Shown: calls, hit rate, the always-up hit rate on the same calls, paired hit vs baseline hit, separate (non-overlapping)
pairs with their paired interval (two 97.5% Wilson bounds), abstentions, by year.

**Reading 2, primary (judged): mean signed move per call, basis points.** Anchors: 5m closes 09:35-15:50 (76 a day), 15m 09:45-15:45
(25), 1h 10:30-15:30 (6). Move = call sign x (close 12 bars later / anchor close - 1); for 5m and 15m capped at the 15:55 close (house
rule, as `rb1`) [fill]; for 1h the 12 bars cross one or two sessions and the overnight gaps are part of the move (a held option carries
them; ex-dividend drops are not added back, a small effect shared by the baseline). Baseline: **within-year whole-day shuffle, slot for
slot, 2,000 shuffles** (seed 1210 + bar minutes); excess = mean - shuffle mean; one-sided p = (1 + shuffles >= observed) / 2,001; 95%
range = excess +- 1.96 x the standard error clustered by calendar week. Shown: always-up on the same bars (excess over it), hit rate,
up and down calls apart, years.

**Reading 3, their plans (judged): mean R per plan on 1-minute bars.** Every call in the reading-2 anchor set freezes the plan of its own
side. Pre-entry (their `simulateFrozenForecast`, on the bar length): on each later closed bar, a touch of the stop kills it; a close that
confirms the trigger rule ("close-above / below" = crosses the trigger from the other side; "touch-then-close" = touches the zone and
closes past the trigger) while also touching the stop or target 1 is ambiguous (no trade); confirmation outside the zone, or target 1
first, is missed; 12 bars without confirmation expire. For 5m and 15m confirmation must come by the bar closing 15:50 / 15:45 [fill].
Entry: the next bar's first minute open **plus 1 cent (minus for shorts)**, which must lie inside the zone (else skipped). Exit on
1-minute bars from the entry minute: a later minute opening through the stop exits at that open; a stop touch exits at the stop; a
target-2 touch exits at target 2 (their rule: no partial at target 1, no gap improvement on the target); **stop first when both touch
in one minute**; otherwise at the 15:55 close (5m, 15m) or the 15:55 close of the session after the entry session (1h) [fill: their
validation has no time exit]; exit fills **minus 1 cent**. R = signed (exit - entry) / |entry - stop|. One position at a time per bar
length (their `enforceSinglePosition`: earliest entry wins). Shown: share reaching target 1 before the stop (stop first in a shared
minute), target-2 / stop / time shares, cents a share, hours held, longs and shorts, all candidates without the one-position rule.

## Smallest edge worth having (named now)
House cost of a 0.70-delta SPY option per unit of delta (`RESEARCH_2026-12-09_deep-research_small-edge-option-buyer_v1.md`, 1DTE,
half-spread limit orders, plus US$0.013 a share commission): about **0.8 bp + 0.9 bp per hour held**, an overnight counted as 6.5 hours
(as `PREREG_2026-12-09_full-free-factor-screen_v1.md`); doubled, so that the edge at least pays its own cost again.
- Reading 2: **5m 3.4 bp** (1 hour), **15m 7.0 bp** (3 hours), **1h 41 bp** (12 bars average 11.1 session hours plus 1.67 nights
  = 21.9 hours). Holds capped at 15:55 are shorter, so the 5m / 15m figures are cautious. The 1h figure is large because a 1DTE decay
  rate is charged for a two-day hold; it is the house rule, written down, not tuned.
- Reading 3, in R: the mean over the judged plans of 2 x (0.8 + 0.9 x hours held) / (plan risk in bp of the entry). Formula fixed
  now; the number comes from the judged plans' own holds and stops.

## Words (K = 6 judged reads: 3 bar lengths x readings 2 and 3; alpha = 0.05 / 6 = 0.0083 one-sided)
- **FAIL**: the 95% range lies wholly under the smallest edge (this includes a real but too-small edge).
- **PASS**: not FAIL, excess (mean R) above zero, and one-sided p <= 0.0083 (reading 2: the shuffle p; reading 3: week-clustered
  normal p against zero).
- **NOT RESOLVED**: otherwise.
- Years are shown, not gates; a year with fewer than 100 calls (reading 3: entries) is "not scored"; flagged, not failed, when one
  judged year carries more than half the excess. Reading 1 carries no word. "Mechanism" lines in the result are "reading, not tested".

## Power line (before the run; `twb_train2_v1.py power`, train years only, `twb_power_v1.json`)
Run 10 Dec 2026 on 2016 / 2018 / 2020 / 2023 only (993 days; `rb1_train2_v1.YEARS` set to the train years, so the judged years were
not read), 6 minutes. **Calls (the real counts):** 5m 47,502 long / short of 77,454 full-session bar closes (long 58%), about 11,600
judged-type anchor calls a year; 15m 16,198 of 25,818 (long 59%), about 3,900 a year; 1h 4,217 of 6,951 (long 68%), about 900 a
year. Ready (geometry passed) 99.3-99.9%; higher timeframe ready 92% (1h, warm-up of the 4h window) to 99%. Missing outcomes: none
for 5m / 15m, 40 of 5,958 1h cells (the 12 bars reach a data break). Dropped bars: none. The veto (higher + MACD against) and the
volatility mode are counted in the run.
**Reading 2:** real call layout of 3 random train years (the judged size), outcomes shuffled by whole days within year (no real link
left), the edge planted on the calls, the full judged statistic with 300 shuffles, 120 repeats:

| Bar | edge | PASS at 0 (false alarm) | FAIL at 0 | PASS at the edge | PASS at 1.5x |
|---|---|---|---|---|---|
| 5m | 3.4 bp | 0% | 100% | **98%** | 100% |
| 15m | 7.0 bp | 0% | 100% | **98%** | 100% |
| 1h | 41 bp | 0% | 100% | **89%** | 100% |

**Reading 3:** plans entered under the one-position rule, week-clustered standard error scaled to three years, normal approximation:

| Bar | entries a year | sd of R | se (3 yrs) | edge in R (hours held, median risk) | PASS at the edge | FAIL if true 0 |
|---|---|---|---|---|---|---|
| 5m | 555-707 | 1.27 | 0.028 | 0.23R (0.7 h, 12.5 bp) | **100%** | 100% |
| 15m | 164-222 | 1.28 | 0.055 | 0.24R (1.0 h, 13.1 bp) | **97%** | 99% |
| 1h | 27-42 | 1.88 | 0.175 | 0.46R (5.4 h, 28 bp) | **59%** | 75% |

All six cells are at 50% or more, so the design runs as written. Said plainly: **1h plans are the weak cell** (about 100 judged
entries; 59% power, and each judged year will be "not scored" under 100 entries). Most plans never enter: of 46,296 5m plans in the
train years, 26,498 were "missed" (target 1 first, or a confirming close beyond the zone), 5,970 stopped before entry, 5,608 ambiguous,
5,753 entered (2,585 after the one-position rule); 15m 1,090 of 15,554 entered, 1h 160 of 3,608. This is their rule, not a defect.
The train-year means were not looked at; only counts, spreads and holds were read.

## Rehearsal (made-up data only; `twb_train2_v1.py rehearse`, `twb_rehearsal_v1.json`)
Run 10 Dec 2026, about 20 minutes. Made-up minute bars: 420 contiguous weekdays, 60 per year label (judged labels 2017 / 2019 / 2022 =
180 days), minute sd 3 bp, overnight sd 40 bp, prices in cents, lognormal volume. Every case runs the full engine (bars, calls,
readings 1-3, shuffles, words).
- **Random walks (seeds 7 and 11), must not PASS:** no PASS in 12 judged cells. Reading 2: FAIL in all six (excess -5.4 to +14.9 bp;
  the largest, 1h seed 11, p 0.011 and still under its 41 bp edge). Reading 3: 5m FAIL twice (-0.12R, -0.09R), 15m and 1h NOT
  RESOLVED (15m -0.02 / -0.04R on 67 / 101 plans; 1h +0.20 / +0.26R on 17 plans each). Reading 1 hit rates 48-59% against baselines
  47-52%.
- **Planted continuation, must PASS:** for one bar length at a time, every minute after a call drifts 0.2 bp in the call's direction
  until the next bar close (the calls made online by the same `decide()` while the data is generated). The planted bar length PASSes
  both judged readings each time: 5m +6.3 bp (p 0.0005), +0.23R on 457 plans; 15m +10.7 bp (p 0.0005), +0.54R on 88 plans; 1h +82.8 bp
  (p 0.0005), +1.74R on 11 plans (few plans; see the power line). The other bar lengths, not planted, do not PASS.
- **Causality check:** for each planted case the calls made bar by bar while the data was still being generated (no later bar in
  existence) equal, field for field, the calls computed afterwards on the finished data: true in all three.
- Nothing had to be fixed after the rehearsal. (Before it, a smoke run on 70 made-up days only timed the engine.)

## Expectation, written first
FAIL or NOT RESOLVED on all six. The call is a trend-following structural score (where the close sits against the last center, the
last confirmed segment and pen, the MACD sign); trend continuation over 5 minutes to 1 hour in SPY 2016-2023 has been near zero or
slightly negative in the earlier reads here (`rb1`, `fs2` contexts), and the workbench itself says its score "is not a win rate". Their
plans are breakout / pullback entries with 1.5-2.5R targets and a tight structural stop, the shape the ORB test found to lose to SPY's
minute noise. Their own check (reading 1) is likely to sit near the "prior move continues" baseline.

## Files
- `twb_port_v1.py` (the port and its fixture self-test), `twb_train2_v1.py` (modes `selftest`, `power`, `rehearse`, `run`; `run`
  refuses if `twb_result_v1.json` exists and makes the result read-only). Local `D:\0dte\ibkr_analysis\anatomy\` and train2
  `~/mm/ag_work/`, identical.
- `twb_power_v1.json`, `twb_rehearsal_v1.json` (train2, copied locally).
- Source text read only, kept outside the project: the brief's scratch folder `trendwb_src\`.

## RESULT
Not run. The owner runs `twb_train2_v1.py run` once, after review.

## Before the run: review GO (`REVIEW_2026-12-10_twb_v1.md`)
Fixed D1 (half-day time exit at minute 204 = 12:55, as `rb1`, was 205); D2 noted (reading 3 has no "one year carries over half the
excess" flag; per-year numbers are written, so it is read from them in the result note). Selftest rerun after the fix.

## RESULT (10 Dec 2026 ~01:30 AEST, one run after review GO, `twb_result_v1.json`): FAIL on every judged reading
Judged 2017 / 2019 / 2022:
- **Their own 12-bar check:** right 50.3% (5m, 35,954 calls), 53.3% (15m, 12,638), 51.2% (1h, 2,918). Their baseline "the prior move
  continues" scores 48.9% / 51.7% / 46.8%, so the method beats ITS baseline by 1.4-4.4 points, but "always up" on the same bars scores
  52.8% / 55.2% / 56.2%, above the method on every bar length.
- **Signed move per call (primary):** 5m -0.17 bp (95% range -1.13 to +0.41; smallest edge worth having 3.4 bp) FAIL; 15m +0.81 bp
  (-1.82 to +2.54; edge 7.0) FAIL; 1h -1.82 bp (-20.4 to +7.2; edge 41) FAIL. Train the same: -0.06 / +1.40 / -6.19 bp.
- **Their trade plans (entry zone, stop, two targets, 1-minute fills, 1 cent each way):** 5m -0.040R (1,823 plans; first target before
  the stop 49.6%), 15m -0.029R (633; 42.7%), 1h -0.488R (98; 41.8%; significantly negative). All FAIL (95% ranges under the edge).
**Reading (not tested).** The workbench's own scorecard flatters it: "the prior move continues" is a weak baseline in SPY, because short
moves step back (as `rb1` found), so a method only needs to be near a coin to beat it. Against always-up, or in money, the Chan calls
and plans give nothing at 5 minutes to 1 hour; the 1-hour plans lose about half a stop a trade. Review D2 check: no single judged year
carries the 15m result (2017 +0.47, 2019 -0.45, 2022 +1.32 bp excess).
