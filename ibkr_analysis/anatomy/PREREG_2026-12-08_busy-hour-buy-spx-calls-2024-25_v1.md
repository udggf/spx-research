# The busy-hour buy as SPX calls on 2 Jan 2024 - 19 Nov 2025 (written 8 Dec 2026, 14:48 AEST, before any number)

Free: SPX same-day quotes are on train2 (2 May 2022 - 19 Nov 2025, the files of `sfo_train2_v1`). One run (`hbs_train2_v1.py`, result read-only).
SPY same-day quotes end in Dec 2023, so the busy-hour buy has never been priced as an option on 2024-25. This is the last unseen option read for part 4.

## Rows

SPY busy-hour buy signals (busy by the filed cut; card net from points fitted on 2017-18 and 2019-20 only, so the points have not seen these years) on
2 Jan 2024 - 19 Nov 2025, half days out. Trade: the SPX same-day call about 0.5% in the money, bought at the ask after t+1, sold at the bid after t+61, commission
included: the reviewed pricing `sfo_train2_v1.one` through `hox_train2_v1.price`, unchanged. 20 Nov 2025 onward is not read.

What is already known about these rows (disclosed): their SHARE results were read this morning (card side with out-of-period points; 2 points on 2024-25 was about
flat on 16 trades with the all-period points). The hourly card's own calls (3 points, all-period points, any hour) were priced on these days last night (131 trades,
+2.18%); busy-hour rows that are also in that file are marked and shown apart.

## Readings (fixed now)

- **Main: 2 points (Model V1 part 4).** Beside: 1 point; 2 points at 11:35-13:35 only (the fitted "v2"); rows never priced before; by year, slot, SPY up / down hour;
  the most violent quarter of busy hours against the rest (cut = the 75th percentile of rv60 on the seen 2017-2023 trades, fixed before the run: 0.00583).
- Per reading: **TOO FEW** under 20 priced calls. **HOLDS**: mean above zero in 2024 and in 2025, day-unit score >= 1.0. **LEAN**: pooled mean above zero. Otherwise **FAILS**.
- Bridge (seen rows, no verdict): the same busy-hour trades of 2 May 2022 - 29 Dec 2023 priced on SPX beside their filed SPY result, to say what an SPX percent is worth
  in SPY terms.

My expectation, written first: 2 points TOO FEW or close to it (about 12 trade days in the two years on the frozen card); 1 point a thin positive.
Whatever the result, part 4's text in Model V1 is not edited by this test; the result goes beside it as a status line only on the owner's word.

## RESULT (8 Dec 2026, 14:49 AEST, one run, `hbs_result_v1.json`, trades in `hbs_trades_v1.csv` on train2)

- **MAIN, 2 points: FAILS.** 23 SPX calls on 2024 - 19 Nov 2025 (12 a year): -3.15% a trade, 39% winners, median -6.2%, score -0.68. 2024 -4.1% (10), 2025 -2.4% (13).
  The 10 rows never priced before: -12.6%; the 13 that were in last night's hourly-card file: +4.1%.
- **1 point: LEAN.** 44 calls (24 a year): +9.01% a trade, 52% winners, median +3.0%, score 1.45. 2024 -1.3% (18), 2025 +16.1% (26). Never priced before: +10.6% (29).
  The 21 hours between 1 and 2 points therefore made about +22%.
- **2 points, 11:35-13:35 (the fitted "v2"): TOO FEW**, 16 calls, -4.9%.
- Bridge (seen): the same 67 busy-hour trades of 2022-23 made +3.55% on SPX and +3.16% on SPY, correlation 0.996. An SPX percent is an SPY percent.

**Where it won and lost.**
- At 2 points SPY rose in only 52% of the hours (shares +6c after cost). A winning hour paid +19.9%, a losing hour cost -28.2%: at a coin flip that loses.
  On 2017-2023 the same rule had 69% up-hours. The direction did not carry into 2024-25; the option only passed that on.
- At 1 point SPY rose in 64% of the hours (shares +70c); winners +32.3%, losers -31.7%. All five slots positive. 2024 was flat, 2025 carried it.
- So on these two years more points did not mean a better hour. That agrees with three earlier reads: shares with out-of-period points (1 point +58c, score 3.40
  against 2 points +40c, 2.03), DIA (1 point carries, 2 points only leans), DIA-only hours as SPY calls (2 points -2.9%). Only the 2017-2023 SPY call read had
  2 points ahead (+4.1% against +2.8%), and that is where the 2-point bar came from.
- Size of the evidence: 23 and 44 trades. Neither number is strong on its own; the 2-point failure is not significant, and neither is the 1-point lean.
- The violent-hour split has nothing to say here (1 of 23 and 11 of 44 trades; the 11 made +19.5%, the opposite of 2017-2023).

**What this means for Model V1 part 4 (the owner's decision; nothing edited).** Part 4 is the 2-point rule, labelled a lean. On the only option days it had not seen,
it lost a little on 23 trades while the 1-point reading made money. The forward records and the forward option book hold both readings from tonight.
