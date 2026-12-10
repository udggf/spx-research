# AUDIT 9 Dec 2026: is the way the tests are run and judged sound? (v1)

Independent read, 9 Dec 2026. Scope: the evening tests of 9 Dec (btr, btk, wht, wbp, dxn, rb1 to rb6, fs1, gmt, the forward
record) and the shared code they use.

What I did and did not do. My scripts are on train2 in `~/mm/ag_work/audit_20261209/` (a01 to a18 read data, s01 to s05 use
made-up data only). Nothing else there was touched. No test script was rerun or changed. Every load went through
`holdout_2021.keep`; no 2021, no 2024-25, no row from 20 Nov 2025 on. On 2017 / 2019 / 2022 I only rebuilt numbers that are
already in a result json, regrouped filed trades (means and standard errors), counted rows, and measured the share of flat bars.
No rule variant was scored on those years. No paid call. Nothing committed.

## 1. Verdict

1. The code does what the rules files say. I rebuilt rb2, gmt, eight reads of rb3 / rb6 and the fs1 row counts from the rules
   text alone; every number matched the filed json to the last digit. No lookahead found. No bug that changes a verdict.
2. The flaw is the yardstick. The PASS bar counts how often the direction is right, which is not what pays an option buyer. It
   gives "up" calls no credit. A read that is truly 55% right fails it 50 to 90% of the time.
3. Most FAILs are real all the same: 37 of the 52 judged cells of rb1-rb6 sit at a coin (whole 95% range under 55%). The method
   did not turn good reads into FAILs wholesale.
4. But FAIL is used for three different things. 12 cells are "not resolved". One lead (rb2, with its cousin LETF-ROD) holds on
   both halves and was filed FAIL. The factor search, the money test and the forward record could not have passed an edge of
   realistic size.
5. The search goes on with a better ruler. Section 5 gives the changes and the next tests.

## 2. Confirmed flaws, most serious first

### 2.1 The bar measures how often, not how much

Where: `rb1_train2_v1.py` line 37 (a call is right if the sign matches; the size of the move is dropped) and lines 49-50 (the
PASS rule). Used by rb1 to rb6.

What is wrong: an option buyer is paid on the size of the move against the price of the option, not on the count of right calls.

Shown by:
- gmt: the rb2 calls were right 55.9% of the time. Only 41% of the at-the-money options made money (judged), 44% (train).
- `btk_result_v1.json`, read A_G4, train half: right 53.6%, mean signed move minus 4.9 basis points. Right more often than
  wrong, and losing.
- rb1, 5-minute read, train years (a11): right 48.2%, mean signed move minus 0.04 bp (t minus 0.2). Right calls average 7.1 bp,
  wrong calls 6.7 bp. The filed text says such pushes "REVERSE". In money there is nothing either way.
- rb2, train years (a11): next hour plus 3.4 bp a call (t 2.7); next four hours plus 12.2 bp (t 3.2). The hit rates (55.8% and
  58.4%) look alike. The money differs 3.6 times. Only the one-hour hold was sent to the money test.
- A rough fit on the train trades (a18): the one-hour at-the-money option breaks even at about 55% right after commission and
  needs about 60% to make 5% a trade. One dollar in the money: about 57% and 65%. So 55% is not "too strict" for money. In this
  form it is break-even. The bar cannot see that, and it cannot see that another form of the same read may be far better.

What it changes: no verdict flips. But every FAIL and every "+4 points" is a statement about direction only, and the queue was
steered toward one-hour direction.

Fix: judge the mean signed move (basis points, clustered t), then the option result after ask, bid and commission. Keep the hit
rate as a shown number.

### 2.2 The bar fails true edges most of the time, and cannot be met by an edge that lives in some years only

Where: `rb1_train2_v1.py` lines 49-50. Five gates at once: 55.0% right, plus 2.0 over always-up, lower bound above 52%, 53% in
each of three years, 10% coverage.

Shown by simulation (s01: made-up calls, the real call counts per judged year, the same true rate on both sides and in every
year):
- rb2's shape (838 calls): truly 55% right passes in 30% of runs. Truly 56%: 50%. An 80% chance needs a true 57.8%.
- 15-minute and 5-minute shapes (1,390 and 2,588 calls): truly 55% passes 40% and 45%.
- Day-level reads (157 to 318 calls): truly 55% passes 11 to 14%. A 50% chance needs a true 58 to 60%; 80% needs 61 to 64%.
- A coin passes 0.00 to 0.46% of the time. The bar almost never passes luck. It mostly fails skill of the size that exists.
- For scale: the strongest published figure quoted in the research report (R-squared 3.58% on negative-gamma days) is worth
  about 56% right as a direction call. The bar gives that a coin-flip chance.
- The year floor is the gate that bites. All 52 judged cells failed it. rb2 next hour failed it alone. With rb2's counts, a read
  that is truly 58% in two years and 52% in one calm year passes 31% of the time.
- A year with no calls counts as a failed year (`(v["right"] or 0) >= 0.53`, line 50). rb6 read 2 made no call in 2017 and
  could not pass whatever it did elsewhere.
- rb2 in 2017: yesterday's GEX was below zero on 2 days of 251, and 1 of the 202 calls fell on such a day (a17). "Low gamma"
  there means "the lower half of a high year". The mechanism was not present to be judged, yet 2017 decided the verdict. A rule
  that stood aside in 2017 would have failed on "no calls" instead. Either way FAIL.
- Flat bars count as wrong. At 1-minute bars 7.6% of outcomes in 2017 are flat (5.4% in 2016, 1.3% in 2022; a07). A coin then
  scores 46% in 2017 and the 53% floor asks for 57.4% of the bars that move. At one hour the flat share is 1.1% in 2017.

The outside research report said most of this before the tests ran (its section on the always-up algebra, the 57 to 60% needed
at one hour, the flat bars of 2017). The tests ran under the bar anyway and the words were taken at face value.

What it changes: rb2 next hour (FAIL on 2017 only) is a positive direction lead. 12 cells are not resolved. False passes: none
to fear.

Fix: section 5, points 2 to 5.

### 2.3 "Plus 2 points over always-up on the same bars" gives no credit to up calls

Where: `rb1_train2_v1.py` lines 41-42 and 49.

What is wrong: where the read says "up", always-up says the same, so the two tie by construction. The excess is exactly
(share of down calls) x (down calls right minus down calls wrong). Choosing WHEN to call up earns nothing.

Shown by:
- rb2 train half (a10): right minus always-up = 4.06 points. Down-call share x (right minus wrong on down calls) = 4.06 points.
  The 603 up calls were right 56.7% against 52.4% for all one-hour bars. They add nothing to the gate.
- The filed `score()` on made-up rows (s05): an up-only read that is 70% right gets excess 0.0 and the word FAIL.
- s01: up-only at 62% right passes 0% of runs. Up calls 62% right with down calls 50% right: 19.5%.

What it changes: reads whose worth is in timing a call cannot pass. The rb3 rules file says so itself (line 41: up-only
calendar reads "cannot beat always-up by construction and are left out"). So the bar also decided what was never tested. The
"Next" line of btk asks exactly the timing question this gate cannot score.

Fix: compare with the same calls on shuffled days (section 5, point 2).

### 2.4 FAIL is one word for three outcomes, and the unresolved ones are written up as findings

Where: the RESULT sections and `HANDOVER_2026-12-09_evening-search_v1.md`.

Shown by the filed numbers (52 judged cells = 26 reads and shown variants of rb1-rb6, two horizons each):
- 37 cells: the whole 95% range is under 55%. Real negatives. They would fail any sensible bar.
- 12 cells: the range holds both 50% and 55%. Not resolved. They are: LETF-ROD to 15:55; last half hour on low-gamma days
  (51.6%, range 46.1 to 57.1, 318 calls; both horizons are the same cell); IB C-period next hour; small gap fade next hour;
  Monday morning 30 minutes; 15M-GEX-VOL-EXP 60 minutes; the FOMC fade (16 days, two cells); overnight tug (two cells);
  month-end to 15:55.
- 3 cells: lower bound above 50%: rb2 next hour, rb2 next four hours, LETF-ROD next hour.

Over-read examples:
- rb1 rules file line 52: "clean pushes REVERSE at the next bar". At 15 minutes: continued 49.1%, reversed about 49.8%, flat
  about 1%. A coin. At 5 minutes: continued 47.1%, reversed about 51%, flat about 2%; reversals are more frequent but smaller,
  and the mean move is zero on the train years (2.1).
- rb3 read 2: "no stable last-half-hour effect". 318 and 396 calls cannot say that.
- rb5 read 4: the 80% rule is "the opposite of the rule" on 157 calls. That is 1.9 standard errors, among 52 cells.
- Hand-over line 16: "Factors add nothing inside a state" (see 2.5).

Also unused evidence: rb1 to rb6 took their constants from the outside report. Nothing was fitted. For such rules the "train"
years are as unseen as the judged years, yet the verdict uses 3 of 7 years. Both halves together, from filed numbers: rb2 is
55.8% right on 1,921 calls, standard error 1.14 points, five standard errors above a coin. LETF-ROD is 54.1% on 1,746 calls,
3.5 standard errors. No other cell of the 52 is above 3.3 on the up side.

Fix: three words (section 5, point 5); use all open years for rules with nothing fitted.

### 2.5 The factor search (fs1) could not pass in five of its twelve cells, and had little power in the rest

Where: `fs1_train2_v1.py` line 156 (20+ rows a side in each of the four train years), with line 88 (a row needs a gamma state,
and the state starts on 2 Aug 2016).

Shown by:
- Row counts (a08; they match the filed train rows of all 12 cells exactly): 2016 has 39 to 63 rows in the four 1-hour UP / DOWN
  cells and 79 in 30m DOWN LOW. A fifth of that is 8 to 16 rows. The rule needs 20.
- Simulation s02 with those counts: in those five cells a factor with a TRUE 15-point gap passes 0.0 to 0.7% of the time. The
  filed json agrees: shuffle median 0, 95th percentile 0 to 1, passing factors 0.
- In the seven live cells: a factor with no effect passes 8 to 12% of the time; a true 5-point gap 14 to 44%; a true 10-point
  gap 32 to 84%. The cell rule (more passes than the shuffle's 95th percentile) calls a cell REAL in 1 to 15% of runs when
  three factors truly have 5-point gaps, and in 7 to 56% when five factors truly have 10-point gaps.

What it changes: "11 of 12 cells not above luck" and "factors add nothing inside a state" are not supported. Five cells were
never testable, and they include the rb2 cells. The other seven: not resolved. The cell base rates and the judged miss of the
one REAL cell stand as filed.

Fix: one pooled test with the year as a block instead of four same-sign years; size the screen by simulation before the run.

### 2.6 The money test and the forward record cannot detect an edge of realistic size; "mornings best" is noise; no commission

Where: `gmt_train2_v1.py` lines 96-97 (PASS) and line 101 (by-hour table for the judged half only);
`PREREG_2026-12-09_forward-gamma-gate-record_v1.md` lines 20-22 and 30; `PREREG_2026-12-09_gamma-gate-money-test_v1.md` line 15.

Shown by:
- Power (s03; train trades as the noise, a chosen true mean added): a true +3% of premium a trade passes gmt's rule 9% of the
  time (ATM); +5%: 23%; +8%: 55%.
- Forward rule A at its first reading (about 40 trades): true +3%: 7%; +5%: 12%; +10%: 38%. At about 80 trades: +5%: 21%. A
  true +5% needs about 400 trades for a 72% chance. That is about three years of mornings.
- The by-hour table that chose "10:30 to 12:30" is the judged half only. The train half, same table (a16), ATM: 10:30 minus
  2.6%, 11:30 minus 1.9%, 12:30 plus 3.5%, 13:30 minus 0.5%, 14:30 plus 11.8%, 15:30 minus 3.0%. The best judged hour (11:30,
  plus 11.1%) is negative in train. The worst judged hours (14:30 and 15:30) are plus 11.8% and minus 3.0% in train.
- ITM1, the strike rule A uses: mornings train minus 0.1%, judged plus 1.8%; afternoons train plus 0.8%, judged minus 5.6%.
  All seven years: mornings plus 0.6% (se 1.5), afternoons minus 1.7% (se 1.9). The gap is 2.2 points with a standard error of
  2.4.
- All seven years at the filed fills: ATM minus 1.4% a trade (se 1.9), ITM1 minus 0.5% (se 1.2). Choosing the side by the rule
  beats always-call on the same bars by 4.6 points (ATM, t 1.9) and 3.8 points (ITM1, t 2.2).
- Commission is in neither gmt nor the forward rule. The project's own figure (US$0.013 a share round trip, used in dxn) is
  1.5% of a US$0.85 premium and 0.7% of US$1.90. The fill is at the same stamp as the signal; one minute later costs another
  1.0 point (ATM, train years).

What it changes: "FAIL; the edge is real but smaller than the option's hourly cost" should read "the one-hour form shows no
profit: about minus 3% (ATM) and minus 1% (ITM1) a trade after commission, give or take 2 to 4; not resolved". The forward
record's day-60 reading will almost surely say FAIL whatever is true. Rule A's morning-only cut halves its sample on a pattern
the other half of the data contradicts.

Fix: section 5, points 10 and 11.

### 2.7 Nine reads were dead on coverage before they ran; there is no dry run

Where: `rb1_train2_v1.py` lines 96-100 and the same block in rb3 to rb6: the train and judged halves are scored in one go.

Shown by: 18 of the 52 judged cells (9 reads) had under 10% coverage: 15M-NB-PATH about 7.5%, 5M-META-STEADY 4.6%,
15M-GEX-VOL-EXP 7.0%, 5M-GEX-LOOP 4.3%, jump fade 5.2%, drift burst 6.5%, high-volume reversal about 7.5%, sweep and reclaim
0.9%, round numbers 8.9%. Each was under 10% on the train half too, which the rules allow to be looked at first.

The floor itself is a share of bars. It asks a 1-minute read for 38 calls a day and a 1-hour read for 0.6. That has no link to
what an option buyer needs or to statistical power.

What it changes: those nine spent their one judged run with no chance. As it happens all nine are also near a coin.

Fix: a train-years dry run first; replace the floor by a minimum number of calls and active days (section 5, points 6 and 7).

### 2.8 Words copied between tests without checking that they can be reached

- wht (US$34.63 paid): `wht_train2_v1.py` line 44. PASS needs the heavy half to end lower 58%+. The base rate is 47.7%, so the
  other half would have to be 37.6%: a 20-point gap, with a standard error of 2.2. Not reachable. LEAN (5 points, z 1.5) had
  about an even chance against a true 5-point gap. wbp copied the words (`wbp_train2_v1.py` line 46).
- The 16 put gates of the morning: about 335 puts. From the filed TURN line (65 puts at plus 13.0% against 233 at plus 4.8%,
  z 1.01) the standard error of a gap is 8 points of premium. LEAN needs 12 points, IMPROVES needs 19.5. A gate that truly
  adds 5 points reads SAME 80% of the time.

What it changes: these SAMEs mean "could not tell", not "no effect".

Fix: a power line in every rules file (section 5, point 6).

### 2.9 The two model tests memorised the train years

Where: `btr_train2_v1.py` line 76 and `btk_train2_v1.py` line 76: one fit on all train rows of a 5-minute grid whose outcomes
overlap within the day, no day-grouped check, no early stop.

Shown by filed numbers: right on the train half 85.2% (btr) and 97.8% (btk); judged AUC 0.509 and 0.500.

What it changes: these FAILs say the fit was bad. They do not say the 24 inputs carry nothing.

Fix: day-grouped cross-validation inside the train years, stop when held-out days stop improving.

### 2.10 Process: seconds, not review; later rules written after earlier judged results; no way to fix a bug

Shown by git and the file times on train2:
- rb2: rules committed 18:23:14 AEST, result file written 18:23:19, result and its "mechanism" committed 18:23:42. rb3: rules
  19:33:27, result file 19:33:58, write-up committed 19:34:17. Six tests (fs1, gmt, rb3, rb4, rb5, wbp) were committed, run
  and written up between 19:25 and 19:39.
- "Rules committed before any number" holds, by seconds. But no script was run on made-up data, or on the train years alone,
  before its one run. Of the audited tests only dxn records an independent reader.
- rb4's rules (committed 71 seconds after rb3's write-up) cite rb3's judged result under "Expectation, written first". Later
  designs were shaped by earlier looks at 2017 / 2019 / 2022. After 52 cells in one evening those years are spent for any idea
  drawn from today's results.
- "One run, never rerun" has no clause for a code defect: `assert not os.path.exists(RES)` plus a read-only file. A coding
  slip would stand as FAIL for good.
- The clock times written inside the rules files are wrong (rb3 says "~21:10 AEST"; git says 19:33:27). Git is the record.

What it changes: nothing today, because the code held up. That was not secured by the process.

### 2.11 Small code defects (none changes a verdict)

- `rb4_train2_v1.py` lines 26 and 53-55: the 10:00 drift-burst decision can never fire. The first minute's squared return is
  set to missing, so the 30-minute window at 10:00 is always rejected. The rules file counts 10:00 as a decision. One slot in 71.
- `rb6_train2_v1.py` lines 21-23 and 51; `fs1_train2_v1.py` lines 69-72: month-end flags count the days present in the data.
  The 2021 gap makes 10, 11 and 12 Jan 2022 "the first three days of the month" (3 wrong calls of 143 in judged 2022) and
  turns 10 to 22 Dec 2020 into a false month-end (9 days, train).
- `rb2_train2_v1.py` line 39 (also `rb3_train2_v1.py` lines 65, 71 and 93, `fs1_train2_v1.py` line 93, `gmt_train2_v1.py`
  line 39, and the forward rules): "move since yesterday's close" is not adjusted on ex-dividend days (0.46% of price on
  average, 28 such days). rb2 made 32 calls on 6 of them, all "down"; 16 would not exist with the dividend added back (a15).
- `rb3_train2_v1.py` line 57 and `rb4_train2_v1.py` line 31: half-day afternoons enter the 20-day volume medians as zero
  instead of missing.
- `D:\0dte\gex_live\opt_snap_recorder_v1.py` lines 67-69: the option chain is asked for once a day. If that call fails the day
  is still marked done and no snapshot is taken. One network slip loses a forward day. Line 14 lists 24 Dec 2027 as a half
  day; the market is shut that day.

### Results that should no longer be read as filed

- rb2 "FAIL": read it as a direction lead on both halves, not yet confirmed on unseen years.
- gmt "FAIL; edge smaller than the cost; mornings best": read it as "the one-hour form shows no profit; not resolved; the hour
  pattern is noise".
- fs1 "factors add nothing inside a state": five cells not testable, seven not resolved.
- rb1 "clean pushes reverse": a coin at 15 minutes; zero in money at 5 minutes.
- The 12 not-resolved cells listed in 2.4.
- wht and wbp SAME, and the 16 put-gate SAMEs: could not tell.
- btr / btk model FAILs: a bad fit, not empty inputs.
- The forward record's day-60 word, whatever it turns out to be.
Still good: the 37 near-coin cells. The public 1-minute to 30-minute reads tested today do not give SPY direction in 2016-2023.

## 3. Suspected, not confirmed, and the check that would settle each

1. rb2's 2022 number leans on stale windows. 254 of the 379 calls of 2022 fall in the first 126 sessions, where the "126-day
   median" still holds 2020 values. That median is 0.20; 2022's own GEX_norm has a median of 0.016, so 94 of 119 days from
   January to June read "low". 50 calls fall in the first 20 sessions, where RV20 is from December 2020 (threshold built on
   about 11 to 12% a year against a VIX of 18 to 20). Direction unknown; probably small, since 2021's level was like 2020's.
   Check: with the owner's yes, load only the 2021 `gex` column and 2021 daily dollar volume and daily closes (no intraday
   outcomes), rebuild the 2022 state, and count how many 2022 call rows change before looking at any outcome.
2. The GEX file is one download (file time 26 Nov 2026). Whether the vendor restates old rows, and at what clock time a day's
   row appears, cannot be seen from the file. Check: keep every hand download of the forward record as a dated copy, compare
   overlapping rows after a month, and note the download time.
3. Day clusters understate the error when calls bunch in weeks. rb2, train half (a10): standard error 1.53 points by day, 1.66
   by week, 1.84 by month. If the judged half behaves alike, its lower bound is about 51.8%, not 52.5%. Check: recompute the
   filed judged standard error with week and month clusters. I left it undone because it is a new number on judged years.
4. The fs1 shuffle swaps single days. Links that last weeks (VIX level, VIX9D / VIX, month-end flags, the overnight average)
   survive less well in real data than the shuffle assumes, so slow factors pass too easily. Direction: toward a false REAL,
   not a false FAIL. Check: a shuffle in blocks of 20 sessions, tried first on made-up data with a planted slow factor.
5. wht and wbp take their turns from `lbl_labels_v1.csv`; I did not audit how turns are found. `fat_train2_v1.side` (lines
   34-37) treats the heavy and the other group as independent although both hold turns of the same days. If outcomes inside a
   day move together, z is too small (toward SAME). Check: a paired day-level difference.
6. btr and btk use the `L1_state_*` columns of the build; I did not trace how they are made. Each reader alone scores 49 to
   51.5%, so there is no sign of lookahead. Check: rebuild one state column from bars up to the minute only.
7. Same-stamp fills in gmt were measured on the train years only (1.0 point, ATM). Check: a next-minute fill as a pre-written
   line in any later money test.
8. SPY's own Tuesday and Thursday expiries start on 14 Nov 2022. 2023 is the only full year of daily same-day options in the
   data. Whether rb2 holds in that regime rests on 2023 (55.9%, 202 calls) and on the unread 2024-25.
9. 2024-25 is sealed for the rb line only. dxn priced 2024-25 days this morning and the put line treats 2024-25 as open
   years. For rb2's rule those years are still unseen; they stay worth something only if nothing gamma-shaped touches them
   before the one read.

## 4. What I checked and found sound

- Bar times. `asof` minus `minute` is 1 on every row of every allowed year: bars are start-labelled, and `close_at(a, T)`
  returns the last price known at clock minute T (a02).
- Bars. 1,749 days, no missing regular-session close, 99 forward-filled minutes in all. 13 half days, each a known early close,
  each ending with the 12:59 bar. The 12:55 cap in rb1 / rb2 is right; rb3 to rb6 skip half days as decision days.
- Previous close. `B_prev_close` equals the previous day's last bar close on every day (difference 0.00), also on 10 Jan 2022
  (466.12, from 7 Jan 2022), so the 2021 gap makes no fake return. Prices are not dividend-adjusted, so option strikes line up.
- VIX. `L4_vix_prev` equals the VIX close of the previous session on all 1,748 days that can be checked, is constant within a
  day, and the base and L4 files align row for row (a03).
- GEX. One row per trading day, none missing in the seven years, row date = trade date (the price column is that day's S&P
  close). The scripts take the latest row strictly before the day.
- Option flow. Bars are start-stamped (first stamp 09:30 with the day's largest volume, last 16:10). The scripts use a bar only
  after it has ended (a13).
- Option quotes. `opra_0dte` rows are stamped at the end of the minute. By put-call parity, a row stamped T matches the SPY
  price at T to 1.4 cents, against 10 to 16 cents for T-1 and T+1 (a05, 80 train days). On every train trade the ATM strike is
  within US$0.50 of SPY, SPY is inside the listed strikes, and the entry and exit rows are the exact minute.
- Rebuilds from the rules text (a06, a09, a12, a08): rb2 (both halves, both horizons, every year), gmt (all eight cells and the
  by-hour table), LETF-ROD, last half hour low and high gamma, IB C-period, small gap fade, daily IBS, Monday morning, same
  half hour (32 cells), and the fs1 train rows of 12 cells. All exact.
- The lower bound. On made-up day-clustered data the true rate sits above the bound of `score()` in 96.5 to 98% of runs, and
  the reported standard error matches the real spread (s04).
- The fs1 shuffle keeps a day's outcomes together and swaps them slot for slot inside the year: it keeps within-day dependence
  and breaks the factor-to-outcome link, as intended (caveat: section 3, point 4).
- Result texts match their json files: every headline number in rb1 to rb6, fs1, gmt, wht, wbp, btr, btk.
- Order and custody. Every rules file was committed before its result file existed. Result files are read-only. Scripts refuse
  a second run. Local and train2 copies of every script and result are byte-identical. Every script filters with `keep` and
  guards with `refuse`.
- The lead itself. rb2 on the train half alone beats a day-shuffle (same calls, other days' outcomes, same year, same slot) by
  3.7 standard errors; 0 of 5,000 shuffles reach it. LETF-ROD, the same idea without the gamma gate, leans the same way on
  both halves.

## 5. Changes to the method, each with its reason

1. Judge money, show the hit rate. Step one: mean signed move in basis points per call, with a t clustered by week. Step two:
   the option result after ask in, bid out, commission, and a next-minute fill. Reason: 2.1.
2. Baseline = the same calls on shuffled days (within the year, slot for slot, 2,000+ shuffles). Reason: it credits both
   sides and the timing, and one-sided reads become testable (2.3).
3. One test in place of five gates. For a rule with nothing fitted, use all open years, and PASS when the result beats the
   shuffle at p <= 0.05 divided by the number of reads in the batch. With rb2's 1,921 calls a truly 55% read then passes about
   89% of the time, and a batch of 50 reads raises a false alarm about 5% of the time. Today the figures are 30% and near zero.
4. Years are shown, not gates. A year with fewer than a written number of calls is "not scored". Flag, do not fail, when one
   year carries more than half of the edge. Reason: 2.2.
5. Three words. PASS. FAIL: the whole 95% range is under the smallest edge worth having, which the rules file names in
   advance. NOT RESOLVED: the range holds both. "Mechanism" notes are marked "reading, not tested". Reason: 2.4.
6. A power line in every rules file, before the run: the number of calls expected (from the train years) and the chance of
   PASS at the smallest edge worth having, from a simulation. Under 50%: redesign, do not run. This alone would have stopped
   the nine coverage-dead reads, fs1's dead cells, wht's PASS word, the 16 put gates and the forward reading at day 60.
7. Two rehearsals before the one run. A planted-signal run: the script must PASS made-up data with a planted edge and FAIL a
   coin (a few minutes; it catches a dead slot, a dead cell, a gate no read can meet). A train-years dry run for counts and
   missing values. An independent reader for any paid or judged run, as dxn had.
8. A bug clause. A defect in the code, not in the rule, gets an erratum: filed, fixed, rerun once, both results kept, a reader
   confirms it is code and not rule. Reason: 2.10.
9. Treat 2017 / 2019 / 2022 as spent for anything drawn from today's results. Confirmation comes from 2024-25 or forward.
10. Money tests carry commission (US$0.013 a share round trip, the project's figure) and a next-minute fill, and the form is
    chosen by cost per unit of move before the test, not after. Reason: 2.1 and 2.6.
11. The forward record is read by trade count, not day count: about 400 trades for a true +5% a trade, about 800 for +3%
    (s03). Judge all six recorded hours; the morning cut is not supported (2.6). Keep each day's DIX.csv as a dated copy. Give
    the chain request a retry. Subtract the dividend on ex-dividend days. These are proposals: I changed nothing in the
    recorder or its rules file, and a change to rule A needs a new rules file.

Next concrete tests, in order:
- (a) rb2 direction, one read on 2 Jan 2024 to 19 Nov 2025, rules unchanged, PASS = above the day-shuffle at one-sided 5%.
  About 520 calls expected; if the true rate is the 55.8% seen so far, the chance of PASS is about 80%. It needs only bars,
  GEX and VIX already on disk. The present rule opens 2024-25 only after a PASS that the present bar cannot give; whether to
  open it on this basis is the owner's decision.
- (b) rb2 as money in a form that pays one spread for a larger move: hold to 15:55, strike deeper in the money. The same calls
  carry 12 bp over four hours against 3.4 bp over one on the train years. Rules first, planted-signal rehearsal, power line.
  The 2016-2023 quotes are on disk but those years are seen for direction, so they can only rehearse it; the judged reading
  is the forward record or 2024-25 quotes (a paid pull needs the owner's yes to a figure).
- (c) the factor search again with a pooled, year-blocked screen sized by simulation, only for factors inside the rb2 state.
