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
