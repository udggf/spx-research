# NOTE: sc6 60-minute long rows traded as MES futures and SPY shares, a LOOK on already-seen years (v1)

Written 10 Dec 2026 before any number of this look exists. Owner: "I dont mind multihour but need win". The options look
(`NOTE_2026-12-10_sc6-long-rows-option-price-look_v1.md`) lost 2-6% a trade; MES futures and SPY shares cost far less per trade, so this
asks whether the sc6 long lean survives realistic costs there. **A look, not a test:** 2017, 2019, 2022 were already read by sc6, sc7 and
the option look. If positive, the clean confirmation is a forward paper record (and, only if the owner says so, a 2021 read).
US$0; no new data; 2021, 2024, 2025 and anything from 20 Nov 2025 on stay closed. Research only: the workbench's v1 release trades SPY
options only (CLAUDE.md); any futures or shares trading would be a separate owner decision.

## Rows and trades (same as the option look)
- sc6 forms A and B, H = 60, all days: the long rows on the judged years from sc6's own train-only fit; count check A 7,796, B 7,423
  before any price is read (stop if different).
- **One at a time:** the first long row of the day enters; exit 60 minutes later; the next long row at or after the exit may enter.
  All judged days (no same-day-expiry restriction). Also shown: every long row (overlapping), mean only.
- **Baseline:** the same one-at-a-time rule on every decision row (always long), same costs.

## Prices and costs (fixed now)
- **SPY shares:** entry at sc6's clock close at T, exit at the close at T + 60 (the prices sc6's R_60 uses). Cost per round trip:
  one cent of spread ($0.01 per share in total, half each side) plus $0.005 per share commission each way = $0.02 per share, as bp of
  the entry price. Net bp = R_60 - cost.
- **MES futures:** ES 1-minute closes from `~/mm/in/es/es_futures_1m_pre20251103.parquet` (front contract as in fs2's `load_es`) at the
  same clock times; return in bp. Cost per round trip: one tick of slippage in total (0.25 index points) plus $0.62 commission per side
  ($5 per point, so $1.24 = 0.248 points); cost in bp = (0.25 + 0.248) / entry price x 10,000. Dollar result per trade on 1 MES contract
  = (points moved - 0.498) x $5. A row with no ES price within 10 minutes of either time is dropped and counted.
- Roll days and half days as in sc6 (half days are not decision days).

## Readout and words
- Per instrument x form: trades, days, mean net bp per trade, day-clustered t and 95% range, win %, median, by year; the same for the
  baseline; long minus baseline with se. For MES also: mean $ per trade on 1 contract, trades per year, $ per year on 1 contract, worst
  day, worst 20-trade run.
- **POSITIVE:** the 95% range of mean net bp per trade wholly above 0. **NEGATIVE:** wholly below 0. **UNCLEAR:** otherwise.
- **Decision fixed now:** if form A on MES is POSITIVE, the next step is a pre-registered forward paper record of this rule on MES,
  written and rehearsed before any live day, and the 2021 read offered to the owner. If not, the sc6 lean is too small to trade even at
  futures costs, and that is said plainly.

## RESULT (10 Dec 2026, `sc6_futlook_v1.py`, md5 e4eefce62e6bebc173d2b91acefd1c77; `sc6_futlook_v1.json` md5 f8fa203a..., `sc6_futlook_v1.log`)
Run once on train2 (06:58-07:02 UTC, 233 s). sc6's build / prep / fit / scores / classify re-used unchanged (its `run` not called;
sc6_result_v1.json md5 26cc398f... before and after; sc6 and sc7 result files and `.started` markers untouched). **Count check passed:
A 7,796, B 7,423 judged long rows**, thresholds equal to the run's, so prices were read. Holdout guard on every load; only 2017, 2019,
2022 reached pricing. Schedule fixed by the rows before any price: one at a time, A 1,224 trades on 411 days (baseline 4,458 on 743
days), B 1,072 on 284 days (baseline 2,964 on 494 days). MES: one scheduled trade per form had no ES price within 10 minutes and is
dropped (A long 1, B long 1, baseline 1 each; overlapping A 1, B 2). No trade had a contract roll inside its hour (diagnostic).
Fills made explicit in the script: trades per year and $ per year divide by the form's number of judged years; worst 20-trade run =
lowest sum of 20 consecutive trades in time order. Net bp per trade; t, se and 95% range day-clustered.

| instrument | form | trades | days | mean net bp | t | 95% range bp | win % | median bp | mean cost bp (median) | baseline mean bp (n), t | long - baseline bp (se) | overlapping all long rows mean bp (n) | WORD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY shares | A | 1,224 | 411 | +0.58 | 0.71 | -1.01 .. +2.16 | 54.5 | +1.55 | 0.68 | -0.21 (4,458), -0.44 | +0.79 (0.69) | +1.34 (7,796) | UNCLEAR |
| MES | A | 1,223 | 411 | -0.50 | -0.62 | -2.09 .. +1.09 | 51.8 | +0.01 | 1.69 | -1.22 (4,457), -2.59 | +0.72 (0.69) | +0.39 (7,795) | UNCLEAR |
| SPY shares | B | 1,072 | 284 | +1.68 | 1.30 | -0.86 .. +4.22 | 54.0 | +3.31 | 0.53 | -0.19 (2,964), -0.28 | +1.87 (0.95) | +1.70 (7,423) | UNCLEAR |
| MES | B | 1,071 | 284 | +0.74 | 0.57 | -1.81 .. +3.29 | 53.4 | +2.54 | 1.30 | -1.10 (2,963), -1.59 | +1.84 (0.96) | +0.83 (7,421) | UNCLEAR |

Baseline words: SPY A UNCLEAR, MES A **NEGATIVE** (-2.15 .. -0.30), SPY B UNCLEAR, MES B UNCLEAR.
Gross mean before cost: SPY A +1.22, MES A +1.11, SPY B +2.25, MES B +2.16 bp. The ES cost of 0.498 points is 1.3-2.1 bp of the
index level (larger in 2017, when ES was near 2,400), about two to three times the SPY share cost of $0.02 (0.5-0.7 bp); so MES is
the dearer of the two per trade in bp here, not the cheaper.

By year, mean net bp (n, t):

| instrument | form | 2017 | 2019 | 2022 | baseline 2017 / 2019 / 2022 |
|---|---|---|---|---|---|
| SPY shares | A | -0.16 (289, -0.27) | +0.79 (454, 0.82) | +0.81 (481, 0.45) | -0.25 / +0.21 / -0.60 |
| MES | A | -1.60 (289, -2.69) | -0.28 (454, -0.29) | -0.05 (480, -0.03) | -1.46 / -0.82 / -1.38 |
| SPY shares | B | - | +2.20 (361, 1.63) | +1.42 (711, 0.77) | - / +0.21 / -0.60 |
| MES | B | - | +1.08 (361, 0.79) | +0.57 (710, 0.31) | - / -0.82 / -1.38 |

Overlapping all long rows by year (mean net bp): SPY A 2017 +0.18, 2019 +0.91, 2022 +2.31; MES A -1.08, -0.11, +1.56;
SPY B 2019 +3.78, 2022 +0.72; MES B 2019 +2.70, 2022 -0.05.

MES dollars on 1 contract ($5 a point, after 0.498 points a round trip):

| form | mean $ / trade (95% range) | trades / year | $ / year | $ by year | worst day | worst 20-trade run | baseline $ / trade, $ / year |
|---|---|---|---|---|---|---|---|
| A | -0.78 (-3.79 .. +2.24) | 407.7 | -316 | 2017 -560, 2019 -287, 2022 -101 | 2022-12-13, -$435 (4 trades) | -$877 (2022-12-08 .. 12-28) | -2.07, -3,069 |
| B | +1.05 (-3.90 .. +6.00) | 535.5 | +563 | 2019 +505, 2022 +621 | 2022-10-14, -$524 (4 trades) | -$1,010 (2022-01-20 .. 01-28) | -2.20, -3,256 |

Worst day and worst 20-trade run in bp: SPY A -208 / -420, MES A -213 / -437, SPY B -282 / -441, MES B -286 / -457.
Overlapping all long rows, mean $ per row on 1 MES: A +0.80, B +0.93.

**WORDS: SPY A UNCLEAR, MES A UNCLEAR, SPY B UNCLEAR, MES B UNCLEAR.**

**DECISION (as fixed above): form A on MES is not POSITIVE, so the sc6 lean is too small to trade even at futures costs.** Form A on
MES loses 0.50 bp (78 cents) a trade on these years, -$316 a year on one contract, and is negative in every judged year. The long rows
do beat the always-long baseline by about 0.7-1.9 bp a trade (t 1.0-2.0), and on SPY shares the point means are positive (A +0.58,
B +1.68 bp), but no 95% range clears zero. These are already-seen years, so even form B's +$563 a year on MES is a look, not
evidence. No forward paper record is started and the 2021 read is not offered on this rule.
