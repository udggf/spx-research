# PREREG: make the 54% trend read better (next 60 minutes), train half vs judged half (v1)

Written 9 Dec 2026 ~15:00 AEST, before any of these numbers is computed. Owner, 9 Dec: "Well try make it better" (the 54% trend read:
G4 of `PREREG_2026-11-26_trend-when-it-works_v1.md`, the 15-minute trend state used only when its last 20 settled calls are in the top
third AND the day is running straight; right 53.0% / 53.8% / 54.0% in 2016-19 / 2020-23 / 2024-25, not confirmed).

## Question
Can a trend read call the direction of SPY over the next 60 minutes right 55%+ of the time it speaks, on years it was not built on?

## Rows (the G4 grid, as filed)
`~/mm/in/lockbox_build` base / L1 / L4, every row filtered by `holdout_2021.keep` (2021 never loaded). Build minutes 600-900 on the
filed 5-minute grid with the day offset, early-close days out, no forward-filled bars. Outcome r = close m+60 / close m - 1, same day.
**Train half**: 2016, 2018, 2020, 2023. **Judged half**: 2017, 2019, 2022 (the split of `dkm`, the owner's labelling plan). 2024-25 not read.
All cut points and the model come from the train half only. Records use only calls settled by the reading minute (causal).

## Readers (a sign at minute m; 0 = no call)
1-5. L1 state 1m / 15m / 1h / 4h / daily. 6. close vs VWAP (`B_vwap_hlc3`). 7. day so far (close m vs close 571).
8. last 60 minutes (close m vs m-60). 9. last 15 minutes (close m vs m-15).
Each reader keeps its own record: hit rate of its last 20 settled calls (as G4). Efficiency e = |close m - close 571| / sum of |minute
changes| 571..m (as G4).

## Three reads (one call per row or none)
- **A G4** (baseline, as filed): reader 2; ON when its record >= its train-half top-third cut AND e >= the train-half top-third cut.
- **B HOT READER**: among the 9 readers making a call, take the one with the highest record (ties: the lower reader number). ON when
  that record >= that reader's own train-half top-third cut AND e >= the e cut. The call is that reader's sign.
- **C MODEL**: LightGBM, inputs = the 9 signs, the 9 records, e, minute, VIX rank (`L4_vix_pct252_prev`), day-so-far bp, last-60 bp,
  last-15 bp, distance to VWAP bp (24 inputs). Target r > 0. Fixed settings: 300 trees, learning rate 0.03, 15 leaves, min 200 rows a
  leaf, row sample 0.8 each tree, seed 7. Fit once on the train half. It speaks on the judged rows whose |p - 0.5| is in the top 22%
  (G4's share on), side = sign(p - 0.5); the cut is set on the judged rows' p only (no outcomes).

## Reading (judged half)
Right % when it speaks, n, share of rows it speaks on, signed bp, day-clustered 95% bound (2,000 day draws, seed 9), by judged year.
Reference: "always up" right % on the same rows (how much is just the market rising).
**PASS** (per read B or C): right 55.0%+ pooled, speaks on 15%+ of rows, lower bound 52%+, beats A on the judged half by 1.5+ points,
53%+ in each of the 3 judged years. **LEAN**: 54%+ pooled, beats A by 1+ point, 53%+ in 2 of 3 years. **FAIL** otherwise.
Also shown: the train-half numbers (a big gap = overfit) and the model's top inputs.

## Expectation, written first
FAIL. G4 sits at 53-54%; every model of direction so far is AUC 0.53-0.55. Honest prior: B and C land at 52-54%.

## What follows
PASS or LEAN: one read on 2024-25 (seen for G4, not for this rule), then the put gate on open years, rules first. FAIL: the reason by
reader and year, and the owner's hand-judged read as the next input (his labels go in as reader 10, same test).

## Files
`btr_train2_v1.py` (one run; refuses if `btr_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~16:15 AEST, one run, `btr_result_v1.json`): FAIL on both; nothing beats the 54% read
104,504 grid rows. Judged half (2017, 2019, 2022):
- A G4 (baseline): right 54.4% on 6,736 calls (15% of rows), bound 51.3-57.4%, years 52.9 / 53.2 / 56.4%. Always-up on the same rows 53.0%.
- B HOT READER: right 52.5% on 12,367 (28%), years 50.4 / 50.4 / 56.0%, 1.9 points WORSE than G4. FAIL. It picked the 15-minute state
  41% of the time; the other readers' good records did not carry.
- C MODEL: right 54.8% on 9,808 (22%), bound 52.6-57.2%, years 56.0 / 53.2 / 55.1%, only +0.5 points over G4 (LEAN needed +1). FAIL.
  Train half 85.2% right (AUC 0.75) vs judged AUC 0.509: it memorised the train years. Always-up on its rows 54.4%: nearly all its
  "right" is the market rising. Top input VIX rank (23% of gain): calm market = call up.
Every reader alone on the judged half: 49.1-51.5%.
**Mechanism.** Over the next hour SPY is close to a coin; what a trend read gets right is mostly the drift up (always-up 51-59% by year).
G4 adds about 1.4 points over always-up on the same rows; picking the hottest reader adds noise (the records are mostly luck at n = 20);
a model learns the year's drift through VIX and does not carry. The 54% read is about as good as chart readers get on this target.
**Next.** The owner's hand-judged trend read goes in as reader 10 on the same grid and split (rules unchanged); a read of a different
target (direction to 15:55, the most predictable target in the index, 0.554) with the same three reads, rules first.
