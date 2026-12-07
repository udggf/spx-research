# PREREG 7 Dec 2026: the exhaustion close rule (part 3) on the stretch it has never been run on

Owner, 7 Dec 2026, to "Part 3 has never been run on 23 Dec 2020 - 7 Jan 2022 ... It bypasses the reserved-data loader, so I will not do it
without your word. Shall I run it?": **"Go try not to modify finalised v1 parts"**. Written and committed before any number.

## What is read, and what is not
- Read once: SPY 1-minute bars of 23 Dec 2020 - 7 Jan 2022 (calendar 2021 and its margins, `holdout_2021.py`). Calendar 2021 was opened once
  before, on 6 Dec, for setup 1 only. Part 3 has never been run on it.
- Never read: everything from 20 Nov 2025 on (the second reserved year and its margin). The script keeps only days before 20 Nov 2025 and
  asserts it.
- Nothing finalised changes. The rule, the forward recorder, `holdout_2021.py`, `hss_train2_v1.py`, `ecrx / ecrg / ecrk_train2_v1.py` and
  `TRADING_MODEL_V1.md` are not edited. The read swaps the loader's day filter in memory, inside its own process only.
- Whatever the result, the rule is not changed by this file. A change to a Model V1 part is the owner's decision.

## The rule (frozen, unchanged)
`ecrx_train2_v1.run("SPY")` with calendar K of `PREREG_2026-12-07_exhaustion-close-knowable-calendar_v1.md` (scheduled Fed days; CPI and jobs
days; a release on a market holiday does not veto). Shares, entry at the 15:57 close, the frozen exit, one trade at a time. 2021 and 2022
Fed / CPI / jobs days come from the same macro file the forward recorder reads (8 / 12 / 12 a year, asserted).

## Why two blocks appear
The old runs dropped the reserved stretch, so the 200-day average restarted after it and the rule could not trade until about Oct 2022.
With the stretch read, the average is continuous. Two blocks of nights are therefore new to this rule:
- **V, the verdict block:** signal days 23 Dec 2020 - 7 Jan 2022. This is what the owner approved.
- **W, information:** signal days 10 Jan 2022 up to the day before the old run's first eligible day after the gap. These days are not
  reserved, but the rule could not be run on them without the 2021 closes.
- V + W together is also reported, as information.

## Reading, fixed now (the rule's own bars; unrounded values)
For a block with n trades, winners share w, mean m (bp a trade), t:
- **CONFIRMS:** w >= 65%, m >= +20 bp, t >= 2.
- **IN LINE:** w >= 65% and m >= +20 bp, t below 2 (the size is right, the sample is too small to prove it).
- **AGAINST:** m <= 0, or w < 50%.
- **MIXED:** anything else.
- Fewer than 5 trades: "too few", no reading.
The year bar of the rule (positive in 60% of years with 3 trades) cannot be applied to one year and is left out. No "without the best N"
figure is computed or reported (owner, 7 Dec).
Expected before the read: about 8 a year, so about 8-10 trades in V. At the seen spread of results (about 144 bp a trade) ten trades at the
seen mean would give t near 1.4, so IN LINE is the likely label even if the rule is real. That is stated now so it is not read as a
disappointment afterwards.

## Regime context (information, labelled at decision time)
- Each new trade: above the 200-day average, or the VIX > 28 leg; stretch A / B; exit kind; hold.
- The block's benchmark: the mean close-to-close return of every eligible night in the block, times the trades' mean hold.
- The new trades against the 76 seen trades: difference of means and Welch t.
- The two removed-night tags (calm downtrend; event eve) on the new nights, built exactly as `ecrk_train2_v1.cells` builds them.
  F1 days cover 2021-2022 in `~/dipq/plan.json`; setup 1 days exist only from Nov 2022 (disclosed, as before).
- No option figures: SPX quotes on train2 start May 2022 and pricing W's later trades is a separate test.

## Self-checks (all must hold or the script stops before writing)
1. On the usual day filter the script reproduces the K result: 76 trades, same figures per year (`ecrk_result_v1.json`).
2. On the continuous series: no day from 20 Nov 2025; no gap over 10 calendar days from 2016 on; at least 97% of the non-half-day sessions
   of the stretch are loaded (missing days are listed).
3. Before the stretch, every old trade whose 5-session exit window ends before the gap is reproduced exactly.
4. After the stretch, from the first trade the two runs share, the trade lists are identical (differences before it are listed).
5. Dividends: 4 SPY ex-dates in 2021 and 4 in 2022 in the file.

## Rehearsal before the read
The same script runs first with `REHEARSAL=1`, on seen data only: it hides 1 Jun 2018 - 15 Jun 2019 from the "old" run and treats the usual
filter as the "new" run. Every block, label and check runs on days already seen; the "new" run must equal the 76 K trades and the tag cells
must equal 11 and 7. The rehearsal file is `ecr21_rehearsal_v1.json`. The read itself needs `HOLDOUT_READ=1`, writes `ecr21_result_v1.json`
once and refuses to run again if that file exists. An independent reviewer reads the script before either run.

## What follows from each label
- CONFIRMS or IN LINE: part 3 stays as it is; the forward paper record continues.
- MIXED or AGAINST: reported to the owner plainly with the trades. The paper record continues unchanged (it costs nothing to keep); my
  registered advice would be that part 3 needs its forward record to pass on its own before any real money. The owner decides.
- In every case the next test is named in the same report.

Script: `ecr21_train2_v1.py`. train2: `cd ~/mm/ag_work && REHEARSAL=1 nice -n 10 ~/mm/venv/bin/python -I ecr21_train2_v1.py`, then the same
with `HOLDOUT_READ=1`.

## Amendment 1 (7 Dec 2026, after the independent review, before the rehearsal and before the read)
The reviewer read `ecr21_train2_v1.py` without running it and found two faults that only the real read would have hit. Both are fixed; no number existed yet.
1. **The tag cells would have crashed the read.** `ecrg_train2_v1.loop` asserts the usual day filter on its trades, and the script built the tag cells after
   putting the filter back. The cells are now built under the read's filter (`run_with(keep_new, ...)`).
2. **24 Dec 2020 was a 13:00 close and is not in the loader's half-day list** (it sat inside the dropped stretch, so it never mattered). Read as a full day it
   would have given a "15:57" entry on a closed market. The read's filter now drops it, as the loader drops every other half day; the session count excludes it.
   No other half day is missing in 2021 - Oct 2022 (26 Nov 2021 is listed). The loader itself is not edited.
3. Added check: yesterday's VIX close must exist for every new night (a missing value would silently switch off the VIX > 28 leg).
4. The result is serialised before the file is created and written with exclusive-create, so a failure cannot leave a half file that blocks the read.
5. Labels only: the join lists are named `old` / `new`; `per_year` in a block is named `per_252_eligible_nights` (trades per 252 eligible nights).
Trades entered in the last sessions before 23 Dec 2020 that exit inside the stretch are in no block (V is by signal day); they are listed under the join.
