# PREREG 7 Dec 2026: direction, or size of move? The put and the call + put pair on the exhaustion close nights

Owner, 7 Dec 2026: "All approved". Written and committed before any number. Free. Own files only; no finalised Model V1 part and no reviewed script is edited.

Why: the one-day call after these signals gained on the model (`PREREG_2026-12-07_exhaustion-close-first-session-call_v1.md`), yet in the ordinary leg the
average rise to the next close is only +8 bp against +5 bp on any night. So is the call paid for the direction, or because the day after a signal moves
more than its price allowed for? If it is the size of the move, the put should beat its own control too and the pair is the honest form of the trade.

## What is run
- The same 415 nights, the same eligibility, the same cost model and the same every-night control as the first-session test. The script's lines up to the
  era loop are a copy of the reviewed `ecrfs_train2_v1.py`; the call figures must come out identical to its result file (asserted).
- Three modelled one-day at-the-money options held to the next close, result in % of the price paid: the **call** (again), the **put** (pay-off = the fall
  if any), the **pair** (pay-off = the move either way, price = twice one option).
- The put is priced like the call: at the forward strike the two cost the same at mid. Real put asks are not in the calibration file; this is an
  assumption and is said in the result.

## Reading, fixed now
Each instrument gets the labels of the first-session test (PAYS / LEAN / DOES NOT PAY against its own every-night control; under 10 nights "too few").
Then, for a leg in an era:
- **SIZE OF MOVE:** the pair is LEAN or PAYS, and the put is above its own control.
- **DIRECTION:** the call is above its control and the put is not above its own.
- **UNCLEAR:** anything else.
Verdict cells as before: ordinary leg 2008-2025; VIX > 28 leg all years. The other eras are information. No "without the best N" figure.

## Expected, written first (worked out from the means already published, since averages add up)
- Ordinary leg 2008-2025: put about -3% against a control put near -17%; pair about +7% against a control pair near -10%. Reading: SIZE OF MOVE.
  But +7% modelled is about zero after the 5 to 8 points the model is kind by, so I expect the pair NOT to be worth trading and the call to remain the
  better instrument: the nights are bigger than priced AND lean up a little, and the call takes both.
- VIX > 28 leg, all years: put about -24% against a control near -17%; pair about +13%. Reading: DIRECTION.
The run checks this night by night and adds the t-values the arithmetic cannot give.

## What follows
- **The confirming read on real put quotes (2022-2025 nights, SPX files on train2) opens only if** the ordinary leg 2008-2025 reads SIZE OF MOVE and its
  modelled pair is at least +10% (enough to survive the model's kindness). Otherwise it is not run: a pair that is about zero after costs is not a trade.
- DIRECTION in a leg: the call is the right instrument for it, which is what part 3 already trades on paper.
- Model V1 does not change on this file. The next test is named in the result.

Script: `ecrpp_train2_v1.py`, reviewed by an independent agent before the run. train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrpp_train2_v1.py`.

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
No fault found. Small changes before any number: "above its control" and the +10% bar are tested on unrounded means; the cost model must also come out
identical to the first-session result (asserted); the put-price assumption is written into the result file.
