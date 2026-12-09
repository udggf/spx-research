# PREREG: broad factor search on 30-minute and 1-hour bars, by move type and dealer-gamma state (v1)

Written 9 Dec 2026 ~19:50 AEST, before any of these numbers is computed. Owner, 9 Dec: "yes write the rules" (a scorecard of many
weak factors, not one predictor; factors judged per trend type; a floor per factor, no ceiling). Factors from the tier-1 (free) list of
`RESEARCH_2026-12-09_deep-research_trend-type-factors_72_v1.md` and the five-model merge `dr_trend_factors_v1/MERGED_v1.md`, plus the
free 5-minute SPY / QQQ option flow with ask/bid split found on train2. US$0, no download.

## Rows
SPY 1-minute bars (`lockbox_build/base`), years 2016, 2017, 2018, 2019, 2020, 2022, 2023; `holdout_2021.keep` / `refuse` on every
load (minute bars, GEX file, flow file, VIX9D); 2021 never loaded; 2024-25 not read. Half days are used for histories but are not
decision rows. Decision closes: **30m** 10:00, 10:30 ... 15:30 (12 a day); **1h** 10:30, 11:30 ... 15:30 (6 a day). R = close at the
end of the next bar (capped at 15:55) minus close at the decision.
**Train** 2016, 2018, 2020, 2023 (all cut points, screens, votes, thresholds). **Judged** 2017, 2019, 2022 (one read).

## Cells (12 = 2 timeframes x 3 move types x 2 gamma states)
Move since yesterday's close m = close_t / previous close - 1; threshold k = 0.75 x sqrt(f) x sigma_hyb, f = 0.5 + 0.5 x minutes
since 09:30 / 390, sigma_hyb = min(VIX(d-1)/100, 1.15 x RV20(d-1)) / sqrt(252) (all as `rb2`).
**UP**: m >= k. **DOWN**: m <= -k. **SIDE**: otherwise. d = sign(m).
**Gamma**: LOW if yesterday's GEX / ADV20$ <= its 126-day median (as `rb2`), else HIGH.
**Target Y**: UP: next bar ends higher (R > 0); DOWN: next bar ends lower (R < 0); SIDE: next bar ends higher. R = 0 counts as 0.
Note written first: the 1h UP / DOWN LOW-gamma rows are exactly the `rb2` rows, whose judged hit rate (55.9%) is already known.
The scorecard is judged against its own cell's other rows, so that known base rate does not help it pass.

## Factors (25; "aligned" = multiplied by d so that high means "in the direction of the day's move")
F01 decision-bar return / sigma_hyb (aligned). F02 day range so far / ATR14 (daily). F03 first-hour range / ATR14 (rows from 10:30).
F04 10:30-11:00 close beyond the first-hour high (+1) / low (-1) / inside (0), aligned (rows from 11:00). F05 IBS of the decision bar
(aligned: 1 - IBS when d < 0). F06 IBS of the day so far (aligned). F07 (close - VWAP since 09:30) / close / sigma_hyb (aligned).
F08 opening gap / sigma_hyb (aligned). F09 EWMA (lambda 1/121) of daily overnight log returns, today's included (aligned).
F10 decision-bar volume / median of the same bar over the 20 earlier days. F11 volume since 09:30 / its 20-day same-time median.
F12 the largest 1-minute return in the decision bar (signed, aligned) / median |1-minute return| at that minute over 20 earlier days.
F13 (RS+ - RS-) / (RS+ + RS-) of 5-minute returns over the last 60 minutes (aligned). F14 VIX9D(d-1) / VIX(d-1). F15 VIX(d-1).
F16 Monday (0/1). F17 last 3 trading days of the month or first 3 of the next (0/1). F18 trading days 8 to 4 before month end (0/1).
F19 minutes since 09:30. F20 lag-1 autocorrelation of the previous day's 5-minute returns. F21 yesterday's return over the same bar
slot / sigma_hyb (aligned). F22 SPY option net premium flow over the last 60 minutes: ((call at ask - call at bid) - (put at ask - put
at bid)) / total premium (aligned). F23 the same for QQQ options (aligned). F24 SPY put volume at the ask / (at ask + at bid), last 60
minutes. F25 sum of squared 1-minute log returns over the last 60 minutes / its 20-day same-time median.
Flow bars are 5-minute, start-stamped: a bar starting at minute s is used only when s + 5 <= the decision minute.

## Screen (the floor), per cell and factor, train years only
Top fifth vs bottom fifth of the factor (cut points from the cell's train rows; a factor with 3 or fewer values: highest value vs
lowest). PASSES if: |share Y=1 in top - in bottom| >= 3.0 points pooled; the same sign in each of the 4 train years (20+ rows a side in
each year, else not the same); 100+ rows a side pooled. Its vote sign = the sign of that gap.

## Luck check
200 shuffles (seed 1209): within each year, whole days swap their next-bar returns (R) slot for slot; Y is recomputed with each row's
own move type; the screen is rerun. A cell counts as REAL only if its real number of passing factors is above the 95th percentile of
its shuffled counts AND at least 2.

## Scorecard (REAL cells only)
Vote per passing factor: +sign if the row is in the factor's top group, -sign if in its bottom group, 0 otherwise. Score = sum.
ON = score >= the 80th percentile of the cell's train scores and score > 0. Nothing fitted.

## Judged reading (2017, 2019, 2022; per REAL cell)
**PASS**: ON rows Y = 1 at 55.0%+; at least 5.0 points above the cell's OFF rows; ON ahead of OFF in each judged year (20+ ON rows
each); 100+ ON rows; day-clustered 95% lower bound of the ON rate above the cell's judged base rate. **LEAN**: ON at least 3.0 points
above OFF and ahead in 2 of 3 years. **FAIL** otherwise. Also shown: train numbers, the passing factors with gaps, shuffle median and
95th, and 2022 split at 1 May (before / after same-day options every weekday).

## Expectation, written first
Most cells not REAL (shuffles pass about as many factors as real data). If any cell is REAL, the most likely are the LOW-gamma UP/DOWN
cells (the `rb2` mechanism) and SIDE cells via volume / range factors. Honest prior: 0 or 1 PASS.

## What follows
PASS or LEAN: a money test on open years with real option quotes, rules first; 2024-25 one read only after a money PASS.
FAIL: the shuffle table and the factor gaps say which families carry anything; the next search drops the dead families and adds the
next free tier (scheduled-news jumps with a release calendar, closing-window clocks).

## Files
`fs1_train2_v1.py` (one run; refuses if `fs1_result_v1.json` exists; result read-only). Reuses `rb1_train2_v1.load` / `close_at`.

## Notes added before the run (code written, no numbers seen)
- The gamma state needs 126 earlier GEX_norm values from days in the minute data, which starts in 2016, so roughly the first seven
  months of 2016 have no gamma state and make no rows (train then has fewer 2016 rows). Same as `rb2`.
- The month-end flags count trading days inside the month from the days present in the data.

## RESULT (9 Dec 2026 ~20:30 AEST, one run, `fs1_result_v1.json`): FAIL. 11 of 12 cells not above luck; the one that was, failed judging
28,620 rows. Passing factors vs the shuffle 95th percentile, per cell:
- 30m UP LOW 6 vs 4.05: REAL (F13 up/down vol split +10.8, F20 previous-day autocorrelation +8.4, F19 time of day +7.1, F23 QQQ option
  flow +6.7, F16 Monday -5.4, F18 month-end selling window -3.2). Every other cell 0-2 passing, at or under its shuffle median (2) or 95th.
- 30m UP LOW scorecard: train ON 62.7% (295) vs OFF 52.5%: judged ON 55.5% (182) vs OFF 53.9%, only +1.6 points; years 2017 48.5% vs
  53.4% (behind), 2019 57.9 vs 53.0, 2022 56.2 vs 55.1; lower bound 48.6%. FAIL (needed +5 points, ahead every year).
- 2022 before May: ON 54.3% vs 53.6%; from May: 57.9% vs 56.1%. No sign of a regime split either way.
**Cell base rates (the move type and gamma state alone; the same in both halves):**
LOW gamma: up moves continue next bar 55.0 / 54.2% (30m, train / judged), 56.7 / 56.7% (1h); down moves continue 53.1 / 50.5% (30m),
54.3 / 54.7% (1h). HIGH gamma: up moves continue 55.4 / 54.5% (30m), 54.1 / 53.5% (1h); down moves continue only 47.1 / 46.1% (30m)
and 49.4 / 46.1% (1h), i.e. with dealers long gamma a down move is bounced more often than not.
**Mechanism.** What carries information is the state (which way the day has moved, and whether dealers are short or long gamma), not
the 25 factors read inside it: within a state they pass the floor about as often as shuffled data does. The one state where a few
passed (30m up-moves on low-gamma days) gave a train-half scorecard that did not hold on the judged years. The base rates line up with
the dealer-hedging mechanism: short gamma, moves both ways tend to continue; long gamma, falls tend to be bought.
**Not a finding yet:** the high-gamma bounce (down moves continue only 46% on the judged half) was seen here, not tested; it goes in
with rules first if pursued, judged on years not used for it.
**Next.** The money test of the `rb2` gamma gate (low gamma + move past expected volatility, next hour) on open years with real option
quotes, rules first: does +4 points of direction pay after the spread and decay of a same-day option?
