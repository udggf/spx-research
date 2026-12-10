# PREREG: market breadth (share of S&P 500 stocks above their 50- / 200-day averages) as a daily state for SPY (v1)

Written 10 Dec 2026 ~00:00 AEST, before any of these numbers is computed. Owner, 9 Dec: "Go Pproved" (check the free breadth file from
tradermonty/claude-trading-skills and test it). Data: `train2:~/mm/in/breadth/market_breadth_data_20261209.csv` (public CSV,
https://tradermonty.github.io/market-breadth-analysis/market_breadth_data.csv, fetched 9 Dec), daily from 9 Dec 2016. Method per the audit.
US$0.

## Inputs (causal)
Only `Breadth_Index_Raw` (share above the 200-day average) and `Breadth_50_Index_Raw` (share above the 50-day). Day d uses day d-1's
values (they are computed after the close). From them, recomputed here day by day: the 8-day EMA of the 50-day share and its 1-day change.
NOT used: Is_Peak / Is_Trough / Bearish flags (found with hindsight over the whole series). Caution written first: early coverage is 92%
of today's members, so the history may lean on today's index (survivorship); a result here is judged with that in mind.
Every row through `holdout_2021.keep` / `refuse` (2021 and 20 Nov 2025 on dropped); 2024-25 not read.

## Readings (two factors x two horizons; each day one row)
Factors: **B200** = 200-day share (d-1); **B50M** = change of the 8-day EMA of the 50-day share (d-1).
Horizons: **INTRA** = SPY 09:35 -> 15:55 on day d; **NEXT** = 15:55 day d -> 15:55 next trading day (within 4 calendar days).
Cut points (fifths) from train years 2018, 2020, 2023 (2017 is the first full year; 2016 has 15 days). Judged 2017, 2019, 2022.
**Primary:** mean move (bp) in the top fifth minus the bottom fifth, judged years, two-sided p <= 0.05 / 4.
**Smallest edge worth having** (the full screen's cost rule, about 0.8 bp + 0.9 bp an hour held, doubled): INTRA 13 bp, NEXT 25 bp.
**Power line, written first:** about 750 judged days, 150 a fifth, day-to-day spread about 80 bp (INTRA) and 110 bp (NEXT): the gap's
se is about 9 / 13 bp, so the chance to detect the smallest edge is only about 30% / 25%. These are therefore LARGE-EDGE readings:
**PASS** (p rule met and the gap on the train sign) or **NOT RESOLVED**; no FAIL word.
**Shown, not judged:** the 2024-25-free gamma rule (`rb2` calls) split by B200 above / below 0.5 on the judged years. Those calls were
seen in `rb2` and `g25`, so this split is a reading, not a test.

## Rehearsal (before the run)
Made-up daily series in the same shape: a planted factor with a 40 bp gap must PASS; noise must not PASS (50 tries).

## Expectation, written first
NOT RESOLVED on all four: daily state effects in an index are a few bp, far under what these readings can see.

## Files
`brd_train2_v1.py` (modes `rehearse` / `run`; `run` refuses if `brd_result_v1.json` exists; result read-only).

## Before the run
Rehearsal (made-up data): noise gave 1 PASS in 200 readings (the alpha level allows about that); a planted 40 bp gap PASSed (measured
23.9 bp, p 0.011). The "shown" split of the `rb2` calls by breadth is dropped (not coded; it was never a test).

## Erratum 1 (code, not rule; before any number was seen)
The first `run` stopped with a division by zero in the per-year breakdown (a judged year with no day in one fifth) before writing or
printing anything. Fix: a year with fewer than 2 days in a fifth shows no gap. Rules unchanged; run once more.

## RESULT (10 Dec 2026 ~00:20 AEST, one run after erratum 1, `brd_result_v1.json`): NOT RESOLVED on all four (as expected)
1,499 days. Judged 2017 / 2019 / 2022, top fifth minus bottom fifth:
- B200 (share above the 200-day), same day 09:35-15:55: -6.8 bp (se 10.0, p 0.50); train -25.0 bp. 2017 had no day in the bottom fifth
  (breadth stayed high all year); 2019 -28.9, 2022 -62.7.
- B200, next day: -4.7 bp (se 12.6, p 0.71); train -17.7. 2019 -41.7, 2022 +54.3.
- B50M (change of the 8-day average of the 50-day share), same day: -7.7 bp (se 11.8, p 0.51); train -10.7; years -17.7 / -15.6 / -4.7.
- B50M, next day: +9.1 bp (se 15.3, p 0.55); train +12.6; years -24.5 / +10.0 / +14.0.
**Reading (not tested).** The same-day gaps lean the same way on train and judged years (high breadth -> slightly weaker day, a mild
contrarian lean), but at 7-25 bp they sit well inside what these readings can resolve (se 10-15 bp), and the breadth file's history may
lean on today's index members. Nothing here can be used; a breadth effect, if any, is smaller than these tests can see.
**Next.** Breadth goes in as one input of any later daily-state screen, not as a rule.
