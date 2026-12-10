# PREREG: full screen of the 46 free factors on 1m / 5m / 15m / 30m / 1h bars and two daily reads, by trend context, judged in basis points (v1)

Written 9 Dec 2026 (Brisbane), before any judged number exists. Owner's design (9 Dec): every free factor not yet tested as defined
(`CHECKLIST_2026-12-09_all-factors_v1.md` section 5, 46 factors on 47 lines), the method of `AUDIT_2026-12-09_methodology_v1.md`
section 5 (money-type measure first, shuffle baseline, power line before the run, rehearsal, three words, years shown not gated).
Where the owner's design left a detail open, my choice is marked [fill]. US$0, no download. The owner runs `run` once, after review.

## Rows
- SPY 1-minute bars (`lockbox_build/base`, start-labelled, minute 570 = the 09:30 bar), years 2016-2020, 2022, 2023 only.
  `holdout_2021.keep` / `refuse` on every load: base, L4 VIX, ES, moomoo, same-day option quotes, option flow, GEX, calendars,
  dividends. 2021, 2024, 2025 and anything from 20 Nov 2025 on are never used.
- Bars of 1, 5, 15, 30, 60 minutes from 09:30. Decision at each bar close before 15:55: 1m 09:31-15:54 (384 a day), 5m 09:35-15:50
  (76), 15m 09:45-15:45 (25), 30m 10:00-15:30 (12), 1h 10:30-15:30 (6; the 15:30-16:00 half bar is history only).
  Daily: **D0935** (one row a day, read at 09:35) and **D1555** (read at 15:55, outcome in the next session).
- Half days are not decision days; they stay in histories with their afternoon missing (not zero).
- **Train** 2016, 2018, 2020, 2023. **Judged** 2017, 2019, 2022. Factors that need the moomoo bars (from 20 Nov 2018, marked (M)):
  train 2020, 2023; judged 2019, 2022.

## Context (owner's v2 prompt) and gamma
- 20 bars of the same length, across sessions (a break of more than 4 calendar days, i.e. the 2021 gap, restarts the count).
  Net move = close now minus close 20 bars back, in units of A = mean true range of the last 20 bars. Efficiency = |net move| / sum of
  |bar-to-bar close changes|. **UP**: net/A in the top third and efficiency in the top half; **DOWN**: bottom third and top half;
  **SIDE**: the rest. Cut points from the train rows of each bar length. Daily: 20 daily bars (D0935: up to yesterday; D1555: 19
  days plus today to 15:55).
- Dealer gamma LOW / HIGH exactly as `rb3_train2_v1.daystate` (yesterday's GEX / 20-day dollar volume vs its 126-day median). Shown
  as a split in the judged reading, not screened. No state for about the first 7 months of 2016 (rows still used).

## Outcome (the primary measure)
- R = (close at T + H bars, capped at 15:55) / close at T - 1, in basis points, signed by the row's context: UP +R, DOWN -R, SIDE +R.
  H = 1 and H = 4 bars, each its own cell.
- Daily [fill]: D0935 H1 = 09:35 to 10:35, H4 = 09:35 to 15:55. D1555 H1 = 15:55 to 10:00 next session ("next morning", a 1-day option
  held overnight), H4 = 15:55 to 15:55 next session; next session within 4 calendar days; the dividend is added back on ex-days.
- Shown, not judged: hit rate (share with R > 0) and the 11 outcome types of the v2 prompt (0.5 A over the same horizon).

## Smallest edge worth having (named now, per bar length)
Cost of a 1-day 0.70-delta SPY option per unit of delta, from `RESEARCH_2026-12-09_deep-research_small-edge-option-buyer_v1.md`
(normal volatility, 1DTE at 10:00, half-spread limit orders): spread 0.31% of a US$4.84 option = 0.43 bp of SPY per delta; time decay
net of gamma 0.63% an hour = 0.87 bp per hour (together the 1.30 bp/delta the report gives for one hour). Commission US$0.013 a share
round trip (the project's figure) = 0.37 bp per delta. So a trade costs about **0.8 + 0.9 x hours held** bp. Going with the context in
the top fifth and against it in the bottom fifth earns half the top-minus-bottom gap a trade, so the smallest gap worth having is
**2 x (0.8 + 0.9 x hours)** [fill]. Overnight counted as 6.5 hours of decay [fill, cautious].

| Bar | H1 hold | edge H1 (bp) | H4 hold | edge H4 (bp) |
|---|---|---|---|---|
| 1m | 1 min | 1.6 | 4 min | 1.7 |
| 5m | 5 min | 1.8 | 20 min | 2.2 |
| 15m | 15 min | 2.1 | 1 h | 3.4 |
| 30m | 30 min | 2.5 | 2 h | 5.2 |
| 1h | 1 h | 3.4 | 4 h | 8.8 |
| D0935 | 1 h | 3.4 | 6 h 20 | 13.0 |
| D1555 | overnight to 10:00 | 14.4 | to next 15:55 | 25.0 |

## Factors (all 47 lines implemented; 78 numbers, 69 intraday + 9 daily)
"ATR" = 20-bar mean true range of the same bar length. "usual" = the same quantity at the same clock minute over the 20 earlier
sessions, needing 15 of 20 [fill]. "d" = sign of the 20-bar net move (pullback factors are mirrored for d < 0). Swing window = the last
20 bars: swing high = highest high (latest if tied), leg = from the lowest low before it to it, pullback = bars after it.
1. P17a minutes since 09:30; P17b clock bucket 0-3 (to 11:00 / 13:30 / 15:00 / later, by the decision close). All lengths.
2. P11 volume since 09:30 / usual. All lengths.
3. P04a, P04b (close - VWAP anchored at the minute of the session low / high so far) / ATR. 1m, 5m.
4. P03 mean volume / usual of the pullback bars over that of the leg bars. 1m, 5m, 15m, 1h.
5. P10 bar volume / mean of the 20 previous bars x (1 - close location toward the new extreme); bars making a new session high or low only. 1m, 5m.
6. P12 (bar volume / median of 20 previous bars) / max(|close change| / ATR, 0.05 [fill]); only within 0.25 ATR of yesterday's high or
   low, the session high or low before the bar, or VWAP. 1m, 5m.
7. P15a, P15b (close - ES overnight high / low x SPY/ES at the 09:30 open) / ATR; P15c closes above that high minus closes below that low
   since 09:30. Overnight = ES bars from 18:00 the previous session. Rows to 11:00 only. 1m, 5m.
8. P22a 15-minute return / usual sd (from 09:45); P22b range of the last three 1-minute bars / usual [fill: two numbers]. 1m, 5m.
9. P26a VXX return over the last 5 bars / usual sd; P26b VXX last-bar return / usual sd. (M) 1m, 5m.
10. S04 Corwin-Schultz estimate from the bar and the one before (not across the open) / usual mean [fill: mean, the 1-minute estimate is
    often 0]. 1m, 5m.
11. N05 30-bar slope of bar return on signed volume V x (2 Phi(r / sd) - 1), z vs usual. 1m, 5m.
12. N08a ES minus SPY return over the last bar (bp); N08b (ES / (SPY x ES/SPY at 09:30) - 1), z vs usual. 1m, 5m.
13. N10 ES return from 30 to 1 minute before a release; rows from the release to 60 minutes after (08:30 releases: 09:31-10:30). 1m, 5m.
14. N01a flag: the bar is the second break of the prior bar's high inside the pullback, pullback low above the leg start [fill:
    "two overlapping counter-legs" read as two breaks]; N01b bars since that second break. 1m, 5m, 15m.
15. P01a pullback depth / ATR (0 if none yet); P01b depth / leg length. 5m, 15m, 1h.
16. P02a |mean bar change of the pullback| / |of the leg|; P02b pullback bars / leg bars. 5m, 15m, 1h.
17. P05 mean over the last 6 bars of the overlap with the bar before / ATR. 1m, 5m, 15m, 1h.
18. P06a bars since the latest new session extreme (direction d) / bars between it and the one before [fill reading]; P06b ROC5 minus
    ROC5 five bars earlier. 5m, 15m.
19. P09 (volume / usual of the latest push - of the third latest) / 2; pushes = bars making a new session extreme in direction d. 5m, 15m.
20. P13 (close / VWAP - 1) / usual sd. 5m, 15m, 30m, 1h.
21. P14a latest confirmed swing high in the window (two bars lower each side), broken by a close 0.5 ATR above: (bar low - level) / ATR;
    P14b close above the level (1/0); mirrored. 5m, 15m, 1h.
22. P25 on bars making a new SPY session high (low): (VXX now - VXX at the previous new high (low)) / VXX 20-bar ATR. (M) 5m, 15m.
23. S01 (RS+ - RS-) / (RS+ + RS-) of 5-minute returns over the last 60 minutes x sign of the move since yesterday's close. 5m, 15m, 30m.
24. N03a (close - top of the latest unfilled fair-value gap in the window) / ATR; N03b touched (1/0); mirrored. 5m, 15m.
25. N04a, N04b, N04c (close - yesterday's pivot / R1 / S1) / ATR. 5m, 15m, 1h.
26. P07 consecutive completed 30-minute bars holding the prior bar's low (+) or high (-), the longer run. 15m, 30m.
27. P16a session range so far / mean range of the 10 previous sessions; P16b (close - open) / the same. 15m, 30m.
28. P18a (close - session low) / session range; P18b (high since 15:00 - close) / ATR; closes after 15:00 only. 15m, 30m.
29. P24a ATM same-day straddle mid / (SPY x sqrt(minutes to 16:00)), its 30-minute relative change, z vs the 20 previous expiry days;
    P24b ((call + put premium at ask) - (at bid)) / total premium, SPY flow bars inside the last 30 minutes. Expiry days only. 15m, 30m.
30. P29a share of XLE, XLF, XLK, SMH, QQQ, IWM, DIA whose 30-minute return has SPY's sign; P29b share above own VWAP (5+ of 7). (M) 15m, 30m.
31. P30 sum of beta x (15-min return - beta x SPY's) / sum |beta| over XLE, XLF, XLK, SMH; beta from the 20 previous sessions. (M) 15m, 30m.
32. S02a share of today's 10-cent volume bins (minute closes) at or below the current bin; S02b (close - yesterday's point of control) /
    ATR. 15m, 30m, 1h.
33. N06 consecutive bar closes on one side of the session range midpoint, signed. 15m, 30m.
34. P08a bar range / usual; P08b NR4, P08c NR7 (range is the 4- / 7-bar minimum, across sessions). 30m, 1h. P08d yesterday's range /
    mean of the 20 sessions before: D0935.
35. P19 realised variance of the last 30 minutes / the 30 before (from 10:30). 30m, 1h.
36. P27a correlation of SPY and TLT 5-minute returns, last 24 (no overnight return); P27b TLT 30-minute return / usual sd. (M) 30m, 1h.
37. P28 60-minute change of log(HYG / SPY), z vs usual. (M) 30m, 1h.
38. P31 count of QQQ, DIA, IWM, -TLT with 60-minute return / usual sd of SPY's sign and above 1 (0-4). (M) 30m, 1h.
39. S03 mean |1-minute return| / dollar volume over the last 30 minutes, z vs usual. 30m, 1h.
40. N02 |leg - previous leg| / previous leg (swing window). 30m, 1h.
41. N07a, N07b (close - last calendar week's high / low) / ATR; N07c today's 15-minute closes above that high minus below that low. 30m, 1h.
42. N09a minutes to the release (FOMC 14:00; CPI and jobs 08:30 give negative numbers); N09b realised variance since 09:30 / usual;
    N09c volume since 09:30 / usual. FOMC, CPI and jobs days only. 30m, 1h.
43. P19d HAR forecast of today's realised variance: least squares on earlier days only (250+; none for most of 2016). D0935.
44. P20 (VIX(d-1) / 100)^2 / 252 minus the mean realised variance of the last 5 sessions. D0935.
45. P21a options-expiry day (third Friday; Thursday if Good Friday), P21b its Wed-Fri, P21c the next session, P21d quarterly expiry. D0935.
46. P23 SPY 15:30-15:55 return (bp) x 15:30-15:55 volume / usual. D1555.
47. N11 last trading day of the quarter and the next two sessions. D0935.

Release calendar for N09 / N10: CPI and jobs 2016-2020 from `ecrk_train2_v1.py`, 2022-23 from `~/mm/gex/cal/macro_2021_2026.json`;
JOLTS and new home sales (10:00) and FOMC (14:00) from `official_calendar_2016_2025.json`.

## Not implemented, or narrower than the checklist line (and why)
- P31: the ES stand-in from 2016 is not used (NQ, YM, RTY, ZN are not held; one ES series cannot give a four-market count). Moomoo form only.
- N10 / N09: only the releases in the held calendars (CPI, jobs, JOLTS, new home sales, FOMC). Retail sales, PPI, ISM, GDP have no held
  dates. For 08:30 releases the "3 h to 30 min before" window is before the open; only the session since 09:30 is measured.
- P25, P26: the moomoo package has no VXX bars for Feb-Apr 2019 (old VXX matured in Jan 2019), so judged 2019 misses those months plus a
  20-day warm-up. UVXY not substituted.
- ES file starts 29 May 2016: P15, N08, N10 are missing before that.
- P24: both parts on same-day-expiry days only, as the line says (about 40% of days in 2016-18, more later).
- Daily dummies (P21a, P21c, P21d, N11; also P19d, P21b in DOWN) have about 4-12 events a year: a fifth per context is below the
  floor, so these cells cannot select anything (see the power line). They are kept, and say so.

## Screen (train years only)
For each factor x bar length x context x horizon: top fifth vs bottom fifth of the factor (cut points from the train rows of that
context; a factor with 5 or fewer values: highest vs lowest value). Gap = mean R in the top minus mean R in the bottom, t clustered by
day. **SELECTED** if |t| >= 3, the gap has the same sign in at least 3 of the 4 train years (2 of 2 for (M)), and floors of 30 rows
and 20 days a side pooled; a year counts toward the sign rule only with 5+ rows a side [fill: the first rehearsal showed that 100
rows / 30 days / 30 rows a year make every daily cell untestable].
**Luck check**: 200 shuffles (seed 1209): within each year whole days swap their outcomes slot for slot (each row keeps its own context
and factor values); the screen is rerun; per cell the number selected vs the shuffle median, 95th percentile and maximum. Shown, not a
gate [fill]: it says how many of a cell's selections luck alone gives.

## Judged reading (one run)
- Each selected factor once, same cut points, judged rows of its context. **PASS**: the gap has the train sign with one-sided
  day-clustered p <= 0.05 / K (K = number selected in the whole screen) AND the 95% range reaches the smallest edge. **FAIL**: the whole
  95% range is below the smallest edge (this includes a real but too-small gap). **NOT RESOLVED**: otherwise.
- Shown for each: the judged years (gap, se, rows; not gated), the gamma LOW / HIGH split, the train numbers by year, hit rates and
  the 11 outcome types in the top and bottom fifths.
- **Scorecard** for every cell with 2+ selected factors: each votes +sign in its top fifth, -sign in its bottom fifth; score = sum. With
  the context: score >= the train 80th percentile and > 0; against: score <= the train 20th percentile and < 0. Measure = mean R with
  minus mean R against. Same three words with 0.05 / number of scorecards. Years follow the factors ((M) only: 2020/2023, 2019/2022).

## Power line (before the run; `fs2_rehearsal_v1.json`)
Method: on the 2016 + 2018 dry-run rows, outcomes first shuffled by whole days (no real link left, no real gap computed), the
day-clustered standard error of every factor x context x horizon gap is measured per year, scaled to each year by its trading days
and mean prior-day VIX (2017 11.1 ... 2020 29.4), then year gaps are drawn as normals around a true gap equal to the smallest edge;
selected AND PASS counted, K = 50 assumed. (M) factors borrow the median error of their cell (only ~8 usable days in 2018).
Median power over the factor x context cells; share of cells at 50%+; the gap with 80% power (about; steps of 1, 1.5, 2, 3, 4x the edge).

| Cell | edge | power, as designed | cells 50%+ | gap for 80% | power, contexts pooled | gap for 80%, pooled |
|---|---|---|---|---|---|---|
| 1m H1 | 1.6 | 98% | 100% | 1.6 | 98% | 1.6 |
| 1m H4 | 1.7 | 97% | 91% | 1.7 | 98% | 1.7 |
| 5m H1 | 1.8 | 97% | 87% | 1.8 | 98% | 1.8 |
| 5m H4 | 2.2 | **17%** | 26% | 4.4 | 96% | 2.2 |
| 15m H1 | 2.1 | **12%** | 23% | 4.2 | 96% | 2.1 |
| 15m H4 | 3.4 | **0%** | 0% | 10 | 13% | 7 |
| 30m H1 | 2.5 | **0%** | 1% | 7.5 | 23% | 4.4 |
| 30m H4 | 5.2 | **0%** | 2% | 21 | 3% | 16 |
| 1h H1 | 3.4 | **0%** | 0% | 14 | 3% | 7 |
| 1h H4 | 8.8 | **0%** | 1% | 35 | 2% | 26 |
| D0935 H1 / H4 | 3.4 / 13 | **0% / 0%** | 0% | 41 / 104 | 0% / 0% | 20 / 52 |
| D1555 H1 / H4 | 14.4 / 25 | **0% / 0%** | 0% | 58 / 75 | 2% / 4% | 43 / 50 |

**Under 50%, said plainly: 5m H4, 15m, 30m, 1h and both daily reads.** As designed, a factor with the smallest edge worth having
cannot be found there with seven years: the screen sees only gaps of 2 to 12 times that edge (1h H1 about 14 bp, daily 40-100 bp).
Only 1m (both horizons) and 5m H1 can find the named edge. If K is larger than 50 (likely: 1-minute rows make tiny gaps significant)
the judged bar rises (K = 200: z 3.48 instead of 2.88); 1m / 5m H1 barely change.
Cells that cannot select at all (no cut, or under 50% even at 16x the edge): P14b at 15m and 1h (the "0" side is tiny), N09b / N09c 30m
DOWN, P15c 5m SIDE, the daily dummies in every context.

**Proposed redesign (the owner decides before the run; the script implements the design as written):**
1. Pool the three contexts into one cell per bar length and horizon (R still signed by each row's own context; context shown as a
   split). This lifts 5m H4 and 15m H1 from 17% / 12% to 96%. It is a one-line change and a new rules file.
2. For 15m H4, 30m, 1h and daily even pooling stays at 0-23%. Either run them as large-edge screens with the detectable gaps above
   written in advance (then their FAIL / NOT RESOLVED says nothing about edges of the named size), or drop them from this screen and
   test them as single pre-written reads with all open years, as the audit proposes for rules with nothing fitted.
3. Daily dummies: test pooled across contexts as event reads (event days vs all other days), not as fifths.

## Rehearsal (run 9 Dec 2026, `fs2_train2_v1.py rehearse`, 73 s)
- **Made-up data in the real shape** (same slots, trading days per year, context shares from the dry run; noise outcomes with day-level
  volatility; 20 coin factors per table: 8 row-level, 6 drifting within the day, 4 day-constant, 2 calendar-like 0/1, 2 (M)-type):
  - Planted factor, top-minus-bottom gap of 3.2 / 3.6 / 5.3 / 10.7 / 20.9 / 50 / 125 bp (1m / 5m / 15m / 30m / 1h / D0935 / D1555;
    at least 2x the edge, t about 8+) in UP, H1: **selected and PASS in all seven tables** (judged gaps 3.18 / 3.57 / 5.26 / 12.1 /
    18.5 / 57.2 / 111.9). Not selected in any other context.
  - Planted factor at exactly the edge (DOWN, H1): selected and PASS at 1m and 5m, not selected at 15m, 30m, 1h, daily, as the power
    line says.
  - Coins: 7 selections in 42 cells (each cell 0-1; shuffle median 0, 95th 0-1, maximum 1-2); **every cell's coin count is within its
    shuffle maximum; no coin PASS.** In made-up totals: 24 selected, 16 PASS (all planted), 3 FAIL, 5 NOT RESOLVED.
  - The first rehearsal found two defects, fixed before this file: the floors (100 rows / 30 days / 30 rows a year) killed every
    daily cell; the 1m planted gap (0.35 bp) was below the 1m edge, so FAIL was the right word but a useless rehearsal.
- **Dry run on 2016 + 2018 only** (rows / days): 1m 191,576 / 499; 5m 37,884; 15m 12,435; 30m 5,950; 1h 2,958; D0935 457; D1555 453.
  Context UP / DOWN / SIDE: 26 / 24 / 50% (1m) to 30 / 20 / 50% (1h); daily 32 / 15 / 53%. Missing by design: N10 97%, P10 81-92%,
  P12 77-89%, P15 81%, P18 88-92%, N09 87%, N01b 71-78%, P14 73-76%, P24 57-64%, P19d 51%, N02 35%, P03 / P02a 27-31%; (M) factors
  95-98% in the dry run (data from 20 Nov 2018), 0-8% missing from 20 Dec 2018 (P25 65-77%: new-extreme bars only). Others 0-8%.
  Expected rows in the run, about: 1m 670,000; 5m 132,000; 15m 43,000; 30m 21,000; 1h 10,000; daily 1,600 each.
- **Run-path smoke test**: `run_engine` on the real 2016 + 2018 factor tables with outcomes shuffled by whole days and years relabelled,
  so every branch runs: 8 seconds, 2 selections out of about 1,060 tests, the result serialises. Expected full run: about 3 minutes.
- What the rehearsal read beyond 2016 / 2018: only the date list and the prior-day VIX of each year (for the power scaling), no prices.

## Amendment 1, before the run (coordinator's decision on the power line, 9 Dec 2026; replaces the cell design above where they differ)
Per the audit's "under 50%: redesign, do not run". Nothing has been run on judged years.
1. **1m H1, 1m H4, 5m H1**: per-context cells as built (UP / DOWN / SIDE), three words.
2. **5m H4, 15m H1**: the three contexts pooled into one cell per factor x bar length x horizon (R still signed by each row's own
   context; cut points from all train rows of the factor's train years). Three words. Contexts shown as a breakdown (gap per context) only.
3. **15m H4, 30m H1 / H4, 1h H1 / H4, D0935, D1555**: pooled the same way and run as **large-edge screens** with two words only:
   **PASS** (same rule as before: train sign, one-sided p <= 0.05 / K, 95% range reaching the named smallest edge) or **NOT RESOLVED**
   (never FAIL: they cannot resolve the named edge). Their power statement uses the smallest gap they detect with 50%+ power (below).
4. **Bonferroni**: K = the number of factors selected across the whole run (all tables, forms, contexts, horizons). Scorecards: 0.05 /
   number of scorecards. The form of each (bar, horizon) is `FORM` in `fs2_train2_v1.py`.

**New power line** (same method as above, K = 50; steps of 0.25 x the edge). Median over factor cells; share of cells at 50%+.

| Cell | form | edge (bp) | power at the edge | cells 50%+ | gap with 50% power | gap with 80% power |
|---|---|---|---|---|---|---|
| 1m H1 | context | 1.6 | 98% | 100% | 1.6 | 1.6 |
| 1m H4 | context | 1.7 | 97% | 91% | 1.7 | 1.7 |
| 5m H1 | context | 1.8 | 97% | 87% | 1.8 | 1.8 |
| 5m H4 | pooled | 2.2 | 96% | 78% | 2.2 | 2.2 |
| 15m H1 | pooled | 2.1 | 96% | 78% | 2.1 | 2.1 |
| 15m H4 | large | 3.4 | 12% | 14% | **5.1** | 6.0 |
| 30m H1 | large | 2.5 | 23% | 15% | **3.4** | 4.1 |
| 30m H4 | large | 5.2 | 3% | 9% | **9.8** | 11.7 |
| 1h H1 | large | 3.4 | 4% | 0% | **6.0** | 7.7 |
| 1h H4 | large | 8.8 | 2% | 12% | **17.6** | 22 |
| D0935 H1 / H4 | large | 3.4 / 13 | 0% / 0% | 0% | **17 / 46** | 20 / 52 |
| D1555 H1 / H4 | large | 14.4 / 25 | 2% / 4% | 0% | **29 / 44** | 32 / 50 |

The bold gaps are the large-edge cells' stated reach. A gap smaller than that is more likely missed than found, so their NOT
RESOLVED says nothing about edges between the named edge and that gap. Cells that cannot select at all are unchanged in kind (the
daily dummies; P14b where the "0" side is tiny).

**Rehearsal rerun** (9 Dec 2026, 135 s; `fs2_rehearsal_v1.json` replaced). Both planted factors now act in every context.
- Strong planted gap 3.4 / 4.4 / 12.2 / 25.6 / 50.3 / 144 / 371 bp (1m / 5m / 15m / 30m / 1h / D0935 / D1555; at least 2x the larger
  edge of the two horizons, t about 8+ per context at H4): **selected and PASS in all 20 cells** (9 per-context, 2 pooled, 9
  large-edge); judged gaps within 10% of the planted size.
- Weak planted gap = the H1 edge: PASS in all 1m and 5m H1 cells and 15m H1 pooled; FAIL in 5m H4 pooled (1.8 bp is below that
  cell's 2.2 bp edge, the right word); NOT RESOLVED where selected in a large-edge cell (D0935 H1); otherwise not selected.
- Coins: 2 selections in 20 cells (1m SIDE H1, 1m SIDE H4), each within its cell's shuffle maximum (shuffle median 0, 95th 0-1,
  maximum 1-2); **no coin PASS**. Large-edge cells never gave FAIL. Made-up totals: 34 selected (alpha 0.05 / 34), 30 PASS (all
  planted), 3 FAIL, 1 NOT RESOLVED; 12 scorecards PASS (built from planted factors).
- Dry run counts and missing values unchanged (section above). Script copies identical (md5 053e5ee1...), no result file, not run.

## Known small defects, written first
- "usual" windows, HAR and 10/20-session means reach across the 2021 gap into Dec 2020 for early 2022 (stale, not lookahead). The
  20-bar context and ATR restart at the gap.
- Intraday bars are not dividend-adjusted: on 4 ex-days a year the first bar's change in cross-session windows includes the dividend.
- The gamma split is missing for about the first 7 months of 2016.

## Expectation, written first
1m and 5m will select many factors (tens), mostly close-location, range and VWAP-distance effects of a few tenths of a bp: FAIL
(below 1.6-1.8 bp). 15m to daily: about as many selections as the shuffle gives, mostly NOT RESOLVED. Honest prior: 0 to 3 PASS, at
1m / 5m H1 if any.

## What follows
- PASS: a money test of that factor on open years with real option quotes (1-day 0.70 delta, ask in, bid out, commission, next-minute
  fill), rules first; 2024-25 only after a money PASS and the owner's yes.
- FAIL / NOT RESOLVED: the next test is the pooled-context screen for 5m H4 and 15m H1 (96% power at the named edge), rules first.
- Bug clause (audit point 8): a code defect gets an erratum, a fix, one rerun, both results kept, a reader confirms.

## Files
- `fs2_train2_v1.py` (local and train2 `~/mm/ag_work/`, identical). Modes `rehearse` and `run`. `run` refuses if
  `fs2_result_v1.json` exists and makes it read-only.
  `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fs2_train2_v1.py run`
- `fs2_rehearsal_v1.json` (train2 `~/mm/ag_work/` and local copy): dry-run counts, per-cell power, made-up checks.
- Inputs: `holdout_2021.py`, `official_calendar_2016_2025.json`, `ecrk_train2_v1.py` (read as text for its date lists),
  `~/mm/gex/cal/macro_2021_2026.json`, `~/mm/in/{lockbox_build, es, moomoo/1m, opra_0dte, squeezemetrics_dix_gex.csv, spy_dividends_to2023.csv}`.
- Not run: `run`. Not committed.

## RESULT (10 Dec 2026 ~00:35 AEST, one run after review GO, `fs2_result_v1.json`): no factor large enough to pay; one real but tiny lead
Rows: 1m 666,581; 5m 131,896; 15m 43,360; 30m 20,794; 60m 10,380; daily 1,694 / 1,681. 78 numbers from the 46 free factors.
**Selection (train) vs luck:** 9 selected in all. Above the shuffle 95th: 1m DOWN H1 (1 vs 0), 1m SIDE H1 (2 vs 1), 1m DOWN H4 (1 vs 0),
30m H1 (1 vs 0), 30m H4 (3 vs 0). Every other cell (5m, 15m, 60m, daily, 1m UP) selected 0. Bonferroni K = 9 (alpha 0.0056 each).
**Judged (2017 / 2019 / 2022):** 0 PASS, 5 FAIL, 4 NOT RESOLVED. Scorecards: 1 FAIL, 1 NOT RESOLVED.
- **N08a / N08b, ES leading SPY (1m, sideways context):** real and stable: next minute +0.19 bp top-minus-bottom fifth (95% range +0.13
  to +0.25, p 5e-11), +0.25 bp over 4 minutes, positive in all three judged years (2017 +0.09, 2019 +0.14, 2022 +0.45 bp). FAIL only
  because it is about a tenth of the smallest edge worth paying for at 1 minute (1.6 bp). The 2-factor scorecard: +0.18 bp, same word.
- N08a in a down context: flipped sign on judged (-0.13 bp vs +0.13 on train): FAIL.
- P26a (VXX lead, 1m down context, from 2018-11): -0.15 bp, range -0.42 to +0.71: FAIL (below the edge).
- 30m large-edge cells (P18b late dip, P13 VWAP gap vs its usual sd, P24b straddle change with net option premium): gaps -1.9 to +1.4 bp
  with 95% ranges of about +/-4-7 bp: NOT RESOLVED (these cells can only see gaps of about 3-10 bp). The 3-factor 30m H4 scorecard: +1.6
  bp (range -1.2 to +4.5): NOT RESOLVED.
**Reading (not tested).** Of the 46 free factors, nothing at 5, 15 or 60 minutes or daily got past selection, and the only effect that is
clearly real is ES futures moving a minute ahead of SPY: a known price-discovery lead worth about 0.1-0.3 bp, far below what any option
costs to hold. The cells that could have shown a payable edge (1m-15m) show none; the longer cells cannot resolve edges below 3-10 bp.
**Reviewer's small defects (noted before the run, none affects a word):** FOMC days treated as 14:00 releases including three morning
2020 releases and missing the 3 Mar 2020 cut (N09/N10, train only); P12 NaN floored to 0.05 on a handful of rows; inf values in P12 /
P02a land in the top fifth (45 rows); one stale gamma day (2022-01-10). The reviewer read only time / symbol columns of the ES file and
calendar dates outside the train years.
**Next.** The free factor lists are now screened with a method that can find a payable edge where one exists at 1-15 minutes; none did.
The live tests are the forward record (gamma rules, cheapest option form) and the dealer-gamma research (a better gamma measure).
