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

## RESULT (7 Dec 2026): IN LINE by the label fixed above, and only just
Script at commit `1dd8ba9`; rehearsal on seen days passed every check (it rebuilt the 76 known trades and the 11 / 7 tag cells). The read ran once;
`ecr21_result_v1.json` (md5 `59cf4cbd1adfbb8558b6b8f6fd1abda5`, read-only on train2). All five self-checks passed; 261 of 261 sessions loaded; nothing differed
at the joins (first shared trade 30 Jan 2023).

- **V, the verdict block (23 Dec 2020 - 7 Jan 2022): 13 trades, 9 won (69%), +22.5 bp a trade, t 1.17. Label: IN LINE** (bars 65% and +20 bp met; t under 2).
  - It clears both bars by little, and it is 41 bp under the seen mean of +64 (Welch t -1.64).
  - Simply holding SPY for the same number of sessions made +18.0 bp on an average eligible night of this block (2021 rose nearly every week). The rule's
    edge over that was about +4 bp. In the seen years holding made about +11 bp against the rule's +64.
  - 2021: 12 trades, +31.7 bp, 75% winners. The one Jan 2022 trade: -88.6 bp.
  - Every trade was on the "above the 200-day average" leg. Trades: 13 per 252 eligible nights (seen: 11).
- **W, information (10 Jan - 25 Oct 2022): 10 trades, 8 won, +37.5 bp, t 0.78. Label: IN LINE.** Holding lost 15.6 bp over the same holds.
  - Above the 200-day average (Jan - Apr 2022, as the market topped): 4 trades, 2 won, -94 bp (one 5-day time exit at -275 bp).
  - VIX > 28 leg: 6 trades, 6 won, +125 bp (t 4.8).
- **V + W: 23 trades, 17 won (74%), +29.0 bp, t 1.27. Label: IN LINE.** Holding: +1.7 bp.
- **By leg, new nights against seen nights (information):**
  - Above the 200-day average: new 17 trades, 65% winners, **-5.0 bp**; seen 71 trades, 77.5% winners, +40.9 bp (2016-20 +44.4, 2023-25 +37.6).
  - VIX > 28: new 6 of 6 won, +125 bp; seen 5 of 5 won, +391 bp. Eleven for eleven over all the data, about one a year.
- **Tags on the new nights (information):** calm downtrend (the nights the rule's gate removes): 12 trades, all in 2022, 6 won, -45.5 bp. The gate was right
  to remove them. Event eve: 1 trade (+11 bp). 8 of the 23 new trades were also F1 days.
- **What it says, plainly:** the rule did not fail on data it had never seen, and it did not prove itself there either. Its winners share held (74% against
  79%). Its size did not: the ordinary leg made nothing over 17 new trades, and the new trades' profit came from six high-VIX nights of 2022. 23 trades cannot
  tell "the ordinary leg is weaker than +41 bp" from "two bad trades at a market top".
- **Nothing changes in Model V1** (owner's rule: finalised parts are not modified; any change is his decision). The forward paper record continues.
- **Next test, named now:** the same frozen rule on SPY daily bars 1993 - 2015, read by leg, to see whether the ordinary leg's +41 bp is a 2016-2025 figure or
  a long-run one. Daily bars cannot see 15:56, so the daily form is first checked against the minute form on 2016-2025, and the pre-2016 read is made only
  if the two agree. Free; own files; no finalised part touched. `PREREG_2026-12-07_exhaustion-close-daily-1993-2015_v1.md`.
