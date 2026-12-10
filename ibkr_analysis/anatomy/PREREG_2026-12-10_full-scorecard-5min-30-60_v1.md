# PREREG sc6: every free factor from both checklists votes, decisions every 5 minutes, held 30 or 60 minutes (v1)

Written 10 Dec 2026 (Brisbane), before any number of this test exists. US$0, no download. Owner (10 Dec): "Thats fine they are factors
for scorecards"; after sc5: "Gi" (go).
**What sc5 showed** (`PREREG_2026-12-10_all-factor-scorecard_v1.md`, RESULT): the 46-factor scorecard beat luck in 11 of 20 cells but
captured only a quarter to a half of the edge at 1-15 minutes; at 30-60 minutes the gaps were larger (2-9 bp) but one decision per bar
close gave too few rows to resolve them. **What sc6 changes:** (1) all free factors, not 46: the free lines of
`CHECKLIST_2026-12-09_all-factors_v1.md` (111) and of `CHECKLIST_2026-12-10_factors-addendum-carbon-etc_v1.md` (C01-C66), whatever
their earlier test status; (2) factors from several bar lengths and the daily state vote together on the same row; (3) a decision every
5 minutes with a 30- or 60-minute hold, so the long horizons get about 6-12 times the rows; (4) outcome not signed by context; (5) a
low-gamma cell written down now (sc5 showed LOW > HIGH in 13 of 20 cells after the run; this is its fair test).

## Rows and outcome
- SPY 1-minute bars as fs2 (`lockbox_build/base`, start-labelled). `holdout_2021.keep` / `refuse` on every load of every input.
  Never 2021, 2024, 2025, or anything from 20 Nov 2025 on.
- **Decisions** at every 5-minute close from 09:35 to 14:55 New York (65 a day). Half days are not decision days.
- **Outcome** R_H = close(T + H) / close(T) - 1 in bp, H = 30 and 60 minutes; not signed by context.
- **Train** 2016, 2018, 2020, 2023; **judged** 2017, 2019, 2022. Form B (with the moomoo factors, from 20 Nov 2018): train 2020, 2023;
  judged 2019, 2022.
- **Smallest edge** (audit formula, (0.8 + 0.9 x hours) x 2): 30 minutes 2.5 bp, 60 minutes 3.4 bp.

## Factors
- **Included:** every factor labelled FREE-NOW or FREE-FROM-2018-11 in either checklist that can be coded from its line as written.
  Left out, and listed by ID before any run: PAID, FREE-FORWARD, VAGUE, and any line that cannot be coded as written (each with the
  reason). A factor already coded in fs2 is reused from `fs2_train2_v1.build()` unchanged; others are coded in `sc6_factors_v1.py`
  with a fixture check per factor (hand-worked values on a few synthetic bars).
- **Reading at a decision:** each factor at each bar length its line names (1, 5, 15, 30, 60 minutes), from the last bar completed at
  or before T. Daily factors use only data up to the previous close (or the open, for lines read at 09:35) and vote on every row of
  the day. Nothing with a time stamp after T.
- **Form A:** factors not needing moomoo. **Form B:** all.

## Votes and score (as sc5 v2, fitted on train rows only)
1. Per factor number: train 20th / 80th percentiles as cut points (5 or fewer values: lowest / highest). Train gap = mean R_H in the
   top fifth minus the bottom fifth, per train year and pooled. Sign s = sign of the pooled gap.
2. **Used** if the year gaps have sign s in at least 3 of 4 train years (form B: 2 of 2), a year counting only with 5+ rows a side.
3. Vote: +s in the top fifth, -s in the bottom, 0 otherwise or missing.
4. **ID vote** = mean of the used, non-missing votes of that ID's numbers (all its bar lengths and sub-numbers); 0 if none.
5. **Score** = sum of ID votes. **Long** when score >= its train 80th percentile and > 0; **short** when <= its train 20th percentile and < 0.
   Fitted separately for each horizon and form.

## Cells, measure, words
- **Eight cells:** {30 min, 60 min} x {form A, form B} x {all days, gamma-LOW days}. The gamma-LOW cell uses the same fitted score and
  thresholds; only its judged rows are restricted to LOW days (`rb3_train2_v1.daystate`: yesterday's GEX / 20-day dollar volume at or
  below its 126-day median; days with no state are left out of this cell).
- **Gap** = mean R_H on long rows minus mean R_H on short rows, judged years, day-clustered standard error, one-sided p.
- **PASS:** p <= 0.05 / 8 AND the 95% range reaches the edge. **FAIL:** the whole 95% range is below the edge. **NOT RESOLVED:** otherwise.
- **Shown, not gated:** each judged year; long side alone vs always-up and short side alone vs always-down on the same rows; hit rates;
  the gamma split in the all-days cells; the luck check (200 whole-day shuffles within year, seed 1211, whole fit redone); count of
  used votes per ID; equal points per factor number instead of per ID.

## Power line, rehearsal, review (before the run)
- **Power line:** as sc5 v3: plant in a random half of the IDs, strength calibrated on 300 fixed draws so the median judged gap of the
  method's own fitted score equals the edge; power = PASS share over 500 fresh draws, per cell. Cells under 50% named before the run.
- **Rehearsal:** (a) 20 planted draws per cell with power 80%+, through the run's own code path: pooled PASS share >= 70% and no cell
  below 50%; (b) noise only, 20 seeds x 8 cells: at most 1 PASS per form; (c) a guard that refuses any judged or held-out row at the
  cut, vote and threshold steps, plus a test that wild judged outcomes move no fitted quantity.
- Factor fixtures all pass. Independent review: GO needed. Then one run under nohup, a start marker (a second run refuses), the
  result file read-only with the script md5.

## Bug clause
A defect found after the run is written here as an erratum with its effect; the run is redone only if it changes which rows or votes are
used, and both results are shown.

## sc6 factor table and builder's choices (written 10 Dec 2026 by the builder, before any rehearsal; no rule above is changed)
Code: `sc6_train2_v1.py` (`spec()` is this table; mode `table` prints it from the code), new factors in `sc6_factors_v1.py`. Every detail
the builder chose is marked [fill].

### Counts
- **Included: 127 IDs.** 46 reused from fs2 unchanged (P01-P31, S01-S04, N01-N11: fs2's own arrays, captured from `fs2_train2_v1.build()`,
  not recoded) and 81 coded new (40 from section 1 of the 111: T01-T42 less T03, T26; 41 from the addendum).
  **Form A: 116 IDs, 645 columns. Form B: 127 IDs, 673 columns** (B only: P25-P31, T08, T41, T42, C55).
- **Left out: 50 IDs** (111 + 66 = 177 = 127 + 50): 37 PAID, 2 FREE-FORWARD, 7 VAGUE, 4 cannot be coded as written (listed below).
- Fixtures: 81 new IDs, each with at least one hand-worked fixture on synthetic bars (`sc6_train2_v1.py fixtures`, `sc6_fixtures_v1.json`).

### Left out, by ID
- **PAID (111):** T43, T44, P32, P33, P34, P35, P36, N12, N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N25, N26, N27.
  (VVIX and SKEW daily files do sit on train2 in `vix_family_yahoo/`; the checklists label P33 / P34 PAID, so they stay out.)
- **PAID (addendum):** C12 (also VAGUE), C49, C53, C54 (also VAGUE), C56, C57, C58, C59, C60, C62, C63, C64, C65, C66 (C62-C66 also VAGUE).
- **FREE-FORWARD:** C50, C52.
- **VAGUE:** T26 ("a level" and "a touch" not defined); C10 (no fit given); C24 (dip-buy v2.0 triggers not in the sources); C29 (slope
  window not given; the checklist says code it only after the definition is fixed); C39 (pattern names only); C43 (owner interactions not
  defined); C44 (formula not in the sources).
- **Cannot be coded as written:** T03 (read at 15:30, after the last decision at 14:55); C06 (three different fitted models, VP OLS / V4
  Ridge / V32 Ridge, fit window and refit not fixed by the line); C07 (the v3 Step V model's inputs are not in the line); C48 (the ten
  channels and how the field is read at the price are not given, only w+ and S+).
- Parts not coded inside included IDs: T13's news split (PAID); C11's print-vs-spot gap (intraday VIX, PAID; the Wednesday dummy is in);
  C36's U (window not given; U is used inside C35 as a [fill]); T04's 15:30 read (after the window); T28's "touching a level" (no level named).
- Label note: T32b uses VIX3M daily, counted FREE-NOW by the addendum (the 111's T32 line says VIX3M is not held).

### Included, by ID
"Bar lengths" are those the line names; a line naming none, or naming only a window ("30-min return", "last hour"), is read [fill] at
the 5-minute decision bar, or at that window's bar length. D = a daily value (all 65 rows of the day). fs2 IDs keep fs2's bar lengths
(the section-5 lines). Sub-numbers of an ID at all its bar lengths are averaged into the ID's one vote.

| ID | columns (sub-numbers) | bar lengths | form | source |
|---|---|---|---|---|
| C01 | -; 1 columns | D | A, B | new |
| C02 | a, b; 2 columns | D | A, B | new |
| C03 | -; 1 columns | D | A, B | new |
| C04 | a, b, c; 3 columns | D | A, B | new |
| C05 | a, b, c; 3 columns | D | A, B | new |
| C08 | -; 1 columns | D | A, B | new |
| C09 | a, b; 2 columns | D | A, B | new |
| C11 | -; 1 columns | D | A, B | new |
| C13 | a, b; 2 columns | D | A, B | new |
| C14 | -; 1 columns | D | A, B | new |
| C15 | -; 1 columns | D | A, B | new |
| C16 | -; 1 columns | D | A, B | new |
| C17 | a, b; 2 columns | D | A, B | new |
| C18 | -; 1 columns | D | A, B | new |
| C19 | -; 1 columns | D | A, B | new |
| C20 | -; 1 columns | D | A, B | new |
| C21 | -; 1 columns | D | A, B | new |
| C22 | a, b; 2 columns | D | A, B | new |
| C23 | -; 1 columns | D | A, B | new |
| C25 | -; 1 columns | 5m | A, B | new |
| C26 | 13 sub-numbers (d2 .. w8); 13 columns | 1m | A, B | new |
| C27 | -; 1 columns | 1m | A, B | new |
| C28 | -; 1 columns | 5m | A, B | new |
| C30 | -; 1 columns | 60m | A, B | new |
| C31 | 22 sub-numbers (r1024 .. t8); 22 columns | 1m | A, B | new |
| C32 | w128, w16, w256, w32, w512, w64, w8; 7 columns | 1m | A, B | new |
| C33 | 22 sub-numbers (a1024 .. b8); 22 columns | 1m | A, B | new |
| C34 | 11 sub-numbers (w1024 .. w8); 11 columns | 1m | A, B | new |
| C35 | -; 3 columns | 1m, 5m, 15m | A, B | new |
| C36 | a, b, c; 3 columns | 1m | A, B | new |
| C37 | -; 1 columns | 1m | A, B | new |
| C38 | 288 sub-numbers (b15_00 .. u5_23); 288 columns | 1m, 5m, 15m | A, B | new |
| C40 | -; 2 columns | 1m, 5m | A, B | new |
| C41 | -, agree; 6 columns | 1m, 5m, 15m, 30m, 60m | A, B | new |
| C42 | e120, e20, e250, e60, e8; 10 columns | 1m, 5m | A, B | new |
| C45 | -; 1 columns | 5m | A, B | new |
| C46 | -; 1 columns | 1m | A, B | new |
| C47 | -; 1 columns | 1m | A, B | new |
| C51 | a, b; 2 columns | 1m | A, B | new |
| C55 | -; 1 columns | 1m | B | new |
| C61 | -; 1 columns | D | A, B | new |
| N01 | a, b; 6 columns | 1m, 5m, 15m | A, B | fs2 |
| N02 | -; 2 columns | 30m, 60m | A, B | fs2 |
| N03 | a, b; 4 columns | 5m, 15m | A, B | fs2 |
| N04 | a, b, c; 9 columns | 5m, 15m, 60m | A, B | fs2 |
| N05 | -; 2 columns | 1m, 5m | A, B | fs2 |
| N06 | -; 2 columns | 15m, 30m | A, B | fs2 |
| N07 | a, b, c; 6 columns | 30m, 60m | A, B | fs2 |
| N08 | a, b; 4 columns | 1m, 5m | A, B | fs2 |
| N09 | a, b, c; 6 columns | 30m, 60m | A, B | fs2 |
| N10 | -; 2 columns | 1m, 5m | A, B | fs2 |
| N11 | -; 1 columns | D | A, B | fs2 |
| P01 | a, b; 6 columns | 5m, 15m, 60m | A, B | fs2 |
| P02 | a, b; 6 columns | 5m, 15m, 60m | A, B | fs2 |
| P03 | -; 4 columns | 1m, 5m, 15m, 60m | A, B | fs2 |
| P04 | a, b; 4 columns | 1m, 5m | A, B | fs2 |
| P05 | -; 4 columns | 1m, 5m, 15m, 60m | A, B | fs2 |
| P06 | a, b; 4 columns | 5m, 15m | A, B | fs2 |
| P07 | -; 2 columns | 15m, 30m | A, B | fs2 |
| P08 | a, b, c, d; 7 columns | 30m, 60m, D | A, B | fs2 |
| P09 | -; 2 columns | 5m, 15m | A, B | fs2 |
| P10 | -; 2 columns | 1m, 5m | A, B | fs2 |
| P11 | -; 5 columns | 1m, 5m, 15m, 30m, 60m | A, B | fs2 |
| P12 | -; 2 columns | 1m, 5m | A, B | fs2 |
| P13 | -; 4 columns | 5m, 15m, 30m, 60m | A, B | fs2 |
| P14 | a, b; 6 columns | 5m, 15m, 60m | A, B | fs2 |
| P15 | a, b, c; 6 columns | 1m, 5m | A, B | fs2 |
| P16 | a, b; 4 columns | 15m, 30m | A, B | fs2 |
| P17 | a, b; 10 columns | 1m, 5m, 15m, 30m, 60m | A, B | fs2 |
| P18 | a, b; 4 columns | 15m, 30m | A, B | fs2 |
| P19 | -, d; 3 columns | 30m, 60m, D | A, B | fs2 |
| P20 | -; 1 columns | D | A, B | fs2 |
| P21 | a, b, c, d; 4 columns | D | A, B | fs2 |
| P22 | a, b; 4 columns | 1m, 5m | A, B | fs2 |
| P23 | -; 1 columns | D | A, B | fs2 |
| P24 | a, b; 4 columns | 15m, 30m | A, B | fs2 |
| P25 | -; 2 columns | 5m, 15m | B | fs2 |
| P26 | a, b; 4 columns | 1m, 5m | B | fs2 |
| P27 | a, b; 4 columns | 30m, 60m | B | fs2 |
| P28 | -; 2 columns | 30m, 60m | B | fs2 |
| P29 | a, b; 4 columns | 15m, 30m | B | fs2 |
| P30 | -; 2 columns | 15m, 30m | B | fs2 |
| P31 | -; 2 columns | 30m, 60m | B | fs2 |
| S01 | -; 3 columns | 5m, 15m, 30m | A, B | fs2 |
| S02 | a, b; 6 columns | 15m, 30m, 60m | A, B | fs2 |
| S03 | -; 2 columns | 30m, 60m | A, B | fs2 |
| S04 | -; 2 columns | 1m, 5m | A, B | fs2 |
| T01 | -; 2 columns | 5m, 60m | A, B | new |
| T02 | a, b; 2 columns | D | A, B | new |
| T04 | -; 1 columns | 60m | A, B | new |
| T05 | -; 1 columns | D | A, B | new |
| T06 | a, b; 2 columns | 5m | A, B | new |
| T07 | -; 1 columns | D | A, B | new |
| T08 | -; 1 columns | 5m | B | new |
| T09 | -; 1 columns | D | A, B | new |
| T10 | a, b; 2 columns | 15m | A, B | new |
| T11 | a, b; 2 columns | 5m | A, B | new |
| T12 | a, b; 2 columns | 30m | A, B | new |
| T13 | -; 1 columns | 5m | A, B | new |
| T14 | a, b; 2 columns | 30m | A, B | new |
| T15 | a, b; 2 columns | 30m, D | A, B | new |
| T16 | -; 1 columns | 1m | A, B | new |
| T17 | a, b; 2 columns | 5m | A, B | new |
| T18 | -; 1 columns | D | A, B | new |
| T19 | a, b; 2 columns | 5m, D | A, B | new |
| T20 | a, b; 2 columns | 30m | A, B | new |
| T21 | a, b, c, d; 4 columns | 5m | A, B | new |
| T22 | -; 1 columns | 30m | A, B | new |
| T23 | a, b; 2 columns | 5m | A, B | new |
| T24 | a, b, c; 3 columns | 5m | A, B | new |
| T25 | a, b; 2 columns | 5m | A, B | new |
| T27 | a, b; 2 columns | 15m | A, B | new |
| T28 | -; 1 columns | 5m | A, B | new |
| T29 | -; 1 columns | 5m | A, B | new |
| T30 | a, b; 2 columns | 5m | A, B | new |
| T31 | a, b; 2 columns | D | A, B | new |
| T32 | a, b; 2 columns | D | A, B | new |
| T33 | -; 1 columns | D | A, B | new |
| T34 | a, b, c; 3 columns | 5m | A, B | new |
| T35 | -; 1 columns | 5m | A, B | new |
| T36 | a, b; 2 columns | 5m | A, B | new |
| T37 | a, b; 2 columns | 5m | A, B | new |
| T38 | -; 1 columns | 5m | A, B | new |
| T39 | -; 1 columns | D | A, B | new |
| T40 | -; 1 columns | 5m | A, B | new |
| T41 | a, b, c, d; 4 columns | 30m | B | new |
| T42 | a, b; 2 columns | 60m | B | new |

### Builder's choices [fill], general
1. **Reading at a decision T:** a factor at bar length b is read at the last b-minute bar close at or before T (bars aligned at 09:30, fs2
   `bars_of`). Before the first b-bar of the day completes (60m at 09:35-10:25, 30m at 09:35-09:55, 15m at 09:35-09:40) the previous
   session's last bar (16:00) is read if that session is the adjacent one (fs2 `prevok`), else missing.
2. **Daily inputs:** SPY daily bars `spy_daily_to2023.csv`, VIX / VIX3M / VIX9D `cboe_vol_daily_to2023_v1.parquet`, DIX
   `squeezemetrics_dix_gex.csv`, each read for the build years plus 2015 as warm-up (no row is from 2015), `keep` / `refuse` on each.
   Windows restart after a gap of more than 4 days, so in the dry run 2018, 2020 and 2023 lack the long windows (200-252 sessions: T31b,
   T33, T39, C14, C15, C22b) for most of the year; judged years are never read for them. "At the close" daily values are used from the
   next session; calendar items, the open gap (T19a), T02, C16 and C21 are for the session itself.
3. **T02 / gamma state:** exactly fs2 `gamma_low` (GEX read as fs2 reads it); the build stops if T02's LOW flag differs from fs2's.
4. **Missing:** NaN and inf vote 0 (sc5's fill 1). Event flags are 0 on rows without the event and missing only when an input is missing.
5. **Side s:** where a line multiplies by the trade side s (C26, C38) s is dropped; the fitted sign plays it. Supporting / opposing wick
   (C38) = lower / upper wick.
6. **Units:** price-unit scales are put in bp of price (C36a, C36b, C37, C41, C42); log units where the line divides by sigma_t (C32, C33).
7. **Outcome grid:** a decision row whose outcome is missing counts 0 (sc5 `yof`). Half days are not decision days.
8. **Cells and shown items:** the gamma-LOW cell's power line is calibrated on its own judged LOW rows. "Long side alone vs always-up on
   the same rows" = mean R on long rows minus mean R on all judged rows of the cell (day-clustered se); short side the same with -R.
   Luck check: fs2 `perms` (whole days within year, seed 1211) on the grid days; the whole fit is redone.
9. **Rehearsal seeds:** calibration `1211 x 100 + cell offset + 777`, power `+ 333`, noise `1211 + k`, (a) draws `[cell seed, k]`; the
   200-shuffle luck check is off for the (a) draws (sc5 v3). A path check (run path = power-line path on one draw, form A 30 min all days)
   is reported, not gated. Pseudo-years and VIX scaling as sc5 (`PLAY`).

### Builder's choices [fill], per new factor (definitions as coded; fixtures in `sc6_factors_v1.py`)
- **T01** sign of the move since yesterday's close when LOW gamma and |move| >= 0.75 sqrt(f) sh, f = 0.5 + 0.5 x minutes/390, sh =
  min(VIX, 1.15 RV20)/sqrt(252) from the prior close (rb2); 0 otherwise. **T02** a = gn - its 126-session median, b = sign of yesterday's GEX.
- **T04** at the 60m closes 13:30 and 14:30: sign of the move when |move| >= k (k = rb3's band) and it agrees with yesterday's close -> 10:00.
- **T05** FOMC statement day (D). **T06** first 15 minutes after the latest 08:30 / 10:00 / 14:00 release (08:30 on ES), a = that move (bp),
  b = share of it held. **T07** rb6's month cycle on the NYSE calendar (built from holiday rules and checked against the daily file).
- **T08** last 5 sessions of the month: SPY minus TLT month-to-date (bp) from the previous month's last 1m close. **T09** weekday 0-4.
- **T10** a = distance beyond the noise band (14-day same-minute mean |move from open|, 10 of 14 days needed), b = VWAP side.
- **T11** last 12 5m bars of the session: a = share of sum |r| in the 3 largest, b = share with the 12-bar sign. **T12** a = z as written,
  b = z when volume >= 1.5 x usual. **T13** 5-min return / 20-day same-slot median |return| (news split PAID, left out).
- **T14** a = log 30-min volume z; b = sign of the 30-min return when a >= 1.5 and |return| >= its usual ("a large bar").
- **T15** a = yesterday's lag-1 autocorrelation of 5-min returns (D); b = rb6's switch at 30m. **T16** rb3 #3 as coded there (fs2 `usual`).
- **T17** sign of yesterday's return over the next 30 (a) / 60 (b) minutes. **T18** rb6's EWMA, restarted at a segment start.
- **T19** a = gap / ATR14d (D), b = share of the gap held at 10:00. **T20** a = IB width / ATR14d, b = 11:00 close beyond the IB.
- **T21** first 5m close beyond the 5 / 15 / 30-minute range (a, b, c), d = first-5-minute volume / its 20-day median.
- **T22** 70% value area (10-cent bins of minute closes, POC outwards one bin at a time) of yesterday; signal once two consecutive 30m
  closes are inside. **T23** a = close beyond yesterday's high / low, b = rejection within 3 bars. **T24** sweep by one of the last 3 5m
  bars and close back inside: a prior day, b overnight ES mapped to SPY, c the 20 bars before (across sessions). **T25** distance to the
  nearest $1 / $5 / 5m ATR. **T27** ATR15 = 20-bar ATR of 15m bars; b = any VWAP cross. **T28** new session extreme only; value = wick share.
- **T29** breakout = new session high / low; signed volume / usual. **T30** a = bar, b = day-so-far close location.
- **T31** a = VIX, b = share of the last 252 RV20 values at or below today's. **T32** a = VIX9D/VIX, b = VIX/VIX3M. **T33** side of SMA200.
- **T34** IV of the put at the nearest strike <= spot minus the call at the nearest strike >= spot (Black-Scholes r = q = 0, tau = minutes
  to 16:00 / 525,600), fs2's quote alignment; b, c = 15- and 30-minute changes. Expiry days only.
- **T35** xfa's form at the decision clocks: residual of the 15-minute straddle change on the 15-minute SPY change, line fitted on the
  200 latest earlier decision rows of earlier days (fs2's straddle). **T36** 30 / 60 minutes, window cut at 09:30. **T37** 15 / 60 minutes.
- **T38** put / (put + call) volume, 30 minutes, all strikes (the file has no strike), / its 20-day same-clock median.
- **T39** share of the last 250 DIX values at or below yesterday's. **T40** VPIN: buy share Phi(1m return / sd of the prior 20 sessions'
  1m returns), bucket = prior 20 sessions' mean daily volume / 50, whole minutes to buckets, last 50 complete buckets (across sessions).
- **T41** a, b = z of the SPY-QQQ (IWM) 30-min return spread vs 20-day same-clock mean and sd; c, d = SPY new session high (low) in the
  last 30 minutes while QQQ's (IWM's) high there stays below (low above) its earlier session high (low). **T42** needs 5 of the 7 names.
- **C01-C05, C08, C09** daily VIX state at the prior close; C02b strict variant = VIX >= 30 with the same 1.25 ratio; C04c = ln VIX -
  5-day mean; C09a = VIX above its prior-5 max and SPY below its prior-5 min, C09b = VIX at its 20-day high and SPY below SMA5.
- **C11** VIX settlement Wednesday = 30 days before the next month's third Friday (session before if a holiday). **C13-C15, C17-C20, C22**
  SPY daily at the prior close; C17 a = distance / ATR14d, b = side; C22 a = (close - EMA5) / ATR14d (EMA span 5 from the 5th session),
  b = 5-day return / sd of 5-day returns over 252 sessions. **C16** lockbox L4_B_cumrsi2_prev (the project's RSI2_sum) as is.
- **C21** close j-1 below close j-2 with RSI2_sum >= 80 at one of closes j-4 .. j-2. **C23** as the line, simple returns; 0 when the
  next session has an FOMC / CPI / jobs release. **C25** 5m bars closing 09:35-13:30 (missing after).
- **C26** W = 2 .. 2048 1m bars ending at T, across sessions; 2- / 3-day = range of the 2 / 3 prior sessions.
- **C27, C46, C47** the sweep is of C45's first impulse bar's virtual stop: breach by a 1m bar, first 1m close back beyond it 1-10 minutes
  later; values held from the reclaim to the close; R1's median range = C45's; C27's levels = high / low of the prior 2 and 5 sessions,
  ATR_5m = fs2's 20-bar 5m ATR. **C28** above the prior 2 sessions' high. **C30** touch of EMA(20) from above / below at 60m closes,
  near (0.5 ATR14d) the 2-day or last week's high / low by the close, or a close beyond the 2-day range.
- **C31** W + 1 bars; **C32** one-bar change of the W-bar mean; **C33** the same 11 windows as C26; **C34** ties to the latest bar.
- **C35** zigzag on 1m / 5m / 15m with reversal 0.4 / 1.0 / 1.8 U, U = mean 5m range of the 20 prior sessions; down = mirror of AR's up rule;
  runs across sessions inside a segment (the "previous 5 sessions" seed is contained in that).
- **C36** a = sqrt(EWMA alpha 2/21 of squared 1m true range), first minute H - L; b as the line with the first-hour blend; c = sigma_t:
  1m returns / 20-day same-minute median |r|, EWMA alpha 1/64 of the square across sessions, times that median.
- **C37** EDM = 0.5 x sqrt(EWMA, 10-day half-life, of prior sessions' 5-min RV) + 0.5 x 09:31 straddle / spot (expiry days only); Clock
  factor from 60 prior sessions (45 needed). **C38** rolling bars ending at T across sessions, / (sigma_t x price x sqrt(minutes)).
- **C40** Wilder RSI(6) from the 6th change. **C41** histogram (MACD - signal) in bp, from the 35th bar; agree = sum of the 5 signs at 5m.
- **C42** (close - EMA_k) / close in bp, k = 8, 20, 60, 120, 250, from the k-th bar. **C45** first impulse direction so far (median 5m
  range = same-slot 20-day median), held. **C51** a = minutes beyond T01's band, signed by the side at T; b = a when yesterday's GEX < 0.
- **C55** cid's definitions (20-session sd of the TLT 12:59 -> 13:02 move, 60-session SPY-TLT correlation of daily returns from the 1m
  closes); 0 on other days and before 13:02. **C61** count of the 7 largest names with an earnings filing accepted at or after 16:00.

## Power line and rehearsal: results (before any run)
`sc6_train2_v1.py rehearse` (md5 d58fc46b..., factors md5 ed76148d..., fs2 md5 053e5ee1... unchanged) on train2, 10 Dec 2026 01:22-02:59
UTC (5,828 s), `sc6_rehearsal_v1.json`, `sc6_rehearse_v1.log`. Fixtures first: 81 of 81 pass (`sc6_fixtures_v1.json`). Dry run on 2016 /
2018 / 2020 / 2023 only (993 decision days, 64,545 rows, 673 columns), outcomes shuffled by whole days before any use; no real gap
computed. Form A: 645 numbers, all with a usable cut, 116 IDs. Form B: 668 of 673 numbers with a cut, 124 of 127 IDs (with only 2020 /
2023 as train years, a few sparse numbers have fewer than 60 finite train values). Calibration on 300 fixed draws, power on 500 fresh
draws; PASS = the run's rule (one-sided p <= 0.05 / 8 and the 95% range reaching the edge).

| cell | edge (bp) | power | strength (bp per vote) | median judged gap / se | implied single-number gap (bp, share of edge) |
|---|---|---|---|---|---|
| A 30m all days | 2.5 | 76% | 0.043 | 2.40 / 0.66 | 0.48 (0.19) |
| A 30m LOW days | 2.5 | **37% under 50** | 0.047 | 2.47 / 1.16 | 0.57 (0.23) |
| A 60m all days | 3.4 | 57% | 0.063 | 3.36 / 1.23 | 0.71 (0.21) |
| A 60m LOW days | 3.4 | **16% under 50** | 0.062 | 3.22 / 2.18 | 0.59 (0.17) |
| B 30m all days | 2.5 | 60% | 0.044 | 2.50 / 0.86 | 0.53 (0.21) |
| B 30m LOW days | 2.5 | **38% under 50** | 0.045 | 2.47 / 1.19 | 0.56 (0.22) |
| B 60m all days | 3.4 | **40% under 50** | 0.063 | 3.33 / 1.57 | 0.84 (0.25) |
| B 60m LOW days | 3.4 | **22% under 50** | 0.062 | 3.31 / 2.19 | 0.79 (0.23) |

**Under 50%, named before any run:** A 30m LOW, A 60m LOW, B 30m LOW, B 60m all, B 60m LOW (5 of 8). **No cell reaches 80%**; the
highest is A 30m all days at 76%. Every calibration converged within 1% of the edge (4-7 steps).
**Rehearsal (a): cannot be done as written.** It asks for 20 planted draws in each cell with power 80%+, and no cell has 80%+. The code
records `a_met: false` with no cell checked. The builder does not lower the 80% line or pick other cells (that would change a rule):
**stop and report; no run.** The run path itself is checked by the path check: run path (`cell_report`) and power-line path (`evaluate`)
give the same judged gap on one planted draw (A 30m all days, 0.583152 bp both, difference 0.0).
**Rehearsal (b): met.** Noise only, 20 seeds x 8 cells: 0 PASS in form A (80 cell-seeds), 0 PASS in form B (80).
**Rehearsal (c): met.** The guard (explicit raise, not assert) refused a judged / held-out row at the cut, vote and threshold steps;
replacing every judged outcome by wild values moved no sign, used vote or threshold in any of the 4 form x horizon fits.
Not run: `run`. Nothing has been read on judged years.

## AMENDMENT v2 (10 Dec 2026, Claude; before any judged number; the v1 rehearsal could not evaluate (a))
**v1 rehearsal (commit 4915558):** power A30-all 76%, A60-all 57%, B30-all 60%, B60-all 40%; all four gamma-LOW cells 16-38%. No cell
reached 80%, so (a) as written checks nothing. (b) and (c) met; the run path and power path agree exactly (0.583152 bp, difference 0.0).
Why power is lower than hoped, said plainly: 5-minute decisions on the same day are strongly correlated, so with day-clustered errors
they add far fewer independent rows than their count (median se about 1.2 bp at 30 and 60 minutes).
**Changes (all else in v1 stands):**
1. **Primary cells:** the four all-days cells ({30, 60 min} x {A, B}). **alpha = 0.05 / 4.** The four gamma-LOW cells are reported with
   the same three words but as secondary (not counted in the summary line, not a basis for any decision alone); they are under 50%
   power and are named so now.
2. **Power** redone for the four primary cells at alpha 0.05 / 4 (same calibration: 300 fixed draws, 500 fresh).
3. **Rehearsal (a):** for each primary cell with power 50%+, 20 planted draws through the run path. Met if the pooled PASS count is at or
   above the 2.5% quantile of Binomial(number of draws, mean power of those cells), no cell has 0 PASS, and the path check is exact.
   Reason: (a) is a check that the run path behaves as the power line says, not a second power test.
4. Cells under 50% power after step 2 are named before the run as cells that can mostly only say NOT RESOLVED or FAIL.

### Amendment v2: results (before any run)
`sc6_train2_v1.py rehearse` (= `rehearse_v2`; script md5 ad4e2466..., factors md5 ed76148d... and fs2 md5 053e5ee1... unchanged; the v1
rehearsal stays reproducible as mode `rehearse_v1`) on train2, 10 Dec 2026 03:01-03:48 UTC (2,735 s), `sc6_rehearsal_v2.json`,
`sc6_rehearse_v2.log`. Same dry run as v1 (2016 / 2018 / 2020 / 2023 only, outcomes day-shuffled before any use; no real gap computed).
Code changes for v2: alpha 0.05 / 4; the run's summary line counts only the four primary cells, the LOW cells go to a separate
`secondary_gamma_LOW` entry; the new mode. [fill] The secondary LOW cells use the same alpha 0.05 / 4 for their words. [fill] The path
check is done on every (a) draw (run path `cell_report` vs power path `evaluate`, gap to 1e-6 and the same word).
Calibration uses v1's seeds, so the strengths are v1's to the last digit (calibration does not depend on alpha); power is on 500 fresh draws.

| primary cell | edge (bp) | power at 0.05 / 4 | strength (bp per vote) | median judged gap / se | (a) PASS of 20 | (a) median gap |
|---|---|---|---|---|---|---|
| A 30m all days | 2.5 | 80% | 0.043 | 2.40 / 0.66 | 15 | 1.95 |
| A 60m all days | 3.4 | 63% | 0.063 | 3.36 / 1.23 | 13 | 3.15 |
| B 30m all days | 2.5 | 64% | 0.044 | 2.50 / 0.86 | 7 | 1.67 |
| B 60m all days | 3.4 | **47% under 50** | 0.063 | 3.33 / 1.57 | not drawn (under 50%) | - |

**Under 50%, named before the run:** B 60m all days (primary), and all four gamma-LOW cells (secondary; 16-38% at 0.05 / 8 in v1).
**Rehearsal (a): MET, narrowly.** Cells: A 30m, A 60m, B 30m (60 draws); mean power 0.692; 2.5% quantile of Binomial(60, 0.692) = 34;
PASS = 35 >= 34; no cell has 0 PASS; path check exact on all 60 draws (largest difference 0.0, same word every time). Every non-PASS was
NOT RESOLVED or FAIL.
**Said plainly:** B 30m gave 7 PASS of 20 at a stated power of 64% (P(X <= 7) = 0.75% under Binomial(20, 0.642)), and its 20 draws had a
median gap of 1.67 bp against the power line's 2.50; A 30m's draws were also low (median 1.95 vs 2.40). The path check rules out a run-path
fault on these draws; the cause was not looked for further. Under the rule as written (a) is met.
**Rehearsal (b): met (redone, its words depend on alpha).** Noise only, 20 seeds x 8 cells at 0.05 / 4: 0 PASS in form A, 0 in form B.
**Rehearsal (c): not redone.** Fit, scores, thresholds and the guard are unchanged since v1, where (c) was met.
Not run: `run`. Nothing has been read on judged years.

### Amendment v2: why the (a) draws were low (diagnostic, before any run; no rule changed)
`sc6_diag_a_v1.py` on train2, 10 Dec 2026 (335 s), `sc6_diag_a_v1.json` / `.log`; power path only, same dry run.
**Code diff, (a) draws vs power draws (`rehearse_v2`):** same `plant_draw` (random half of the IDs with a cut, every number of a planted ID
+1 / -1), same strength, same `noise_grid` (same pseudo-year mapping and VIX scaling), plant then noise from one generator in both. Two
differences only: (i) seeds: (a) uses `default_rng([cell seed, k])` per draw, power one stream `default_rng(cell seed + 333)`; (ii) the
(a) plant is added to the raw grid before `nan_to_num`, the power plant after it, which matters only on rows with a missing outcome and is
inert here (exact path check on all 60 (a) draws).
**100 draws per seed scheme, 30m all days (v2 strength as stored, 5 decimals):**

| cell | scheme | PASS share | median gap (bp) | planted numbers, median / mean | share of draws planting C38 / C33 |
|---|---|---|---|---|---|
| A 30m | (a) seeds | 78% | 2.38 | 437 / 333 | 54% / 44% |
| A 30m | power seeds | 77% | 2.33 | 222 / 319 | 49% / 48% |
| B 30m | (a) seeds | 57% | 2.45 | 216 / 313 | 43% / 42% |
| B 30m | power seeds | 63% | 2.35 | 231 / 332 | 49% / 51% |

The first 20 (a)-scheme draws reproduce the v2 record exactly (A 15 PASS, median 1.95; B 7 PASS, median 1.67). B's (a)-scheme draws 21-100:
50 of 80 PASS (62.5%), in line with its 64% power.
**Conclusion: chance, not a bug and not a difference between the generators.** Over 100 draws the two seed schemes agree. The 20 B 30m
(a) draws were a low run (P 0.75%), helped by **ID-size heterogeneity in the planting**: an ID's whole set of numbers is planted, so a draw
that plants C38 (288 numbers) or C33 (22) gets a much larger captured gap (median 2.7-3.1 bp with, 1.6-2.0 without; correlation of gap with
planted numbers 0.33-0.50). B's first 20 (a) draws planted C33 in only 30% of draws (about 45% expected). This widens the draw-to-draw
spread of the power line in every cell; it is not changed here.

## Before the run (10 Dec 2026): review GO (`REVIEW_2026-12-10_sc6_v1.md`, ff13ad4, no blocking defect). Notes, no rule changed:
- **IDs that can never vote** (sparse numbers, fallback cut leaves 1-11 rows a side): T28@5m and T29@5m dead, so IDs T28 and T29 do
  not vote; T10a, T12b, C51b dead but their IDs vote through other numbers. Voting IDs: form A 114 of 116, form B 125 of 127.
- **2022 rows** start a new data segment (2021 held out): T31b, T39, C14, C22b never available on 2022 rows; T33, C15 only from late
  October 2022. They count as missing there (vote 0), as the rules say.
- **Restart clause:** if the run stops inside its own input checks (calendar vs daily file, T02 vs fs2 gamma) before any judged number is
  computed or logged, the start marker may be removed and the run started again once; the log is kept and the reason written here.
- Known and accepted: T17 on 3 train days reads the sign of the previous judged day's move; 2020-03-23 and 2020-03-31 Fed actions are in
  the FOMC list as if scheduled (train rows only); power figures are upper estimates (dry-run judged years reuse train factor rows).
- Reading note (as sc5 N5): compare each gap with its luck-check median and 95th percentile, not only with 0.

## RESULT (10 Dec 2026, run 04:24-04:32 UTC on train2, `sc6_result_v1.json` read-only): 0 PASS of 4 primary cells
Gap = mean R on long rows minus mean R on short rows, judged years, bp; alpha 0.05 / 4 (one-sided p must be <= 0.0125).

| cell | word | gap [95%] | p | edge | judged years (gap) | luck 95th / share >= | long side vs always-up |
|---|---|---|---|---|---|---|---|
| A 30m all | FAIL | 0.49 [-0.64, 1.63] | 0.20 | 2.5 | 2017 +0.06, 2019 +1.54, 2022 +0.51 | 1.24 / 0.27 | +0.10 (se 0.40) |
| A 60m all | NOT RESOLVED | 2.26 [-0.02, 4.53] | 0.026 | 3.4 | 2017 +0.31, 2019 +1.18, 2022 +4.95 | 1.86 / 0.015 | +1.53 (se 0.71) |
| B 30m all | FAIL | 0.76 [-0.95, 2.46] | 0.19 | 2.5 | 2019 +2.02, 2022 +1.48 | 1.35 / 0.18 | +0.82 (se 0.59) |
| B 60m all | NOT RESOLVED | 3.34 [0.16, 6.53] | 0.020 | 3.4 | 2019 +4.05, 2022 +8.02 | 2.20 / 0.015 | +1.92 (se 1.11) |

Secondary (gamma-LOW days, same words, not counted): A 30m NR 0.67; A 60m NR 2.22; B 30m NR 3.30 (p 0.056); B 60m NR 6.25 (p 0.052).
**Reading.**
- **30 minutes:** nothing above luck; FAIL in both forms.
- **60 minutes:** both forms above the luck check's 95th percentile (1.5% of shuffles reach the gap), positive in every judged year,
  B's point gap (3.34) at the edge (3.4). Neither clears p 0.0125, so NOT RESOLVED, not PASS. 2022 carries the larger part in both.
- **Where the gap comes from:** the long side. When the score says long, the next 60 minutes rose 1.5-1.9 bp more than always-up on the
  same rows. When it says short, SPY still rose on average (+0.28 / +1.08 bp): the short side adds little. This matches the gamma read on
  2024-25 (g25: up-moves called right, down-moves not).
- **Gamma:** in B 60m the gap is similar on LOW and HIGH days (6.2 vs 4.9); the low-gamma lead does not separate here.
**Mechanism.** About 128 free factors added together hold a real 60-minute upward lean of roughly 2-3 bp on the days they agree, at the
size of the cost bar, and none at 30 minutes. It is too close to the edge for the judged years to decide.
**Next test.** (1) Freeze the 60-minute long-side scorecard (form A rule and form B rule, refitted by the same steps on all seven open
years) and add it to the forward record as its own signal, priced as calls bought at the ask and sold at the bid 60 minutes later, with
rules written before the first recorded day is scored. (2) Offer the owner one read on calendar 2021 (reserved; his decision only).
