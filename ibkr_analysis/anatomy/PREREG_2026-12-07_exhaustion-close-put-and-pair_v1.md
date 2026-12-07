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

## RESULT (7 Dec 2026): the call is the instrument in both legs. Puts lose; the pair is about zero after costs in the ordinary leg. The real-put read does not open.
Script at the amendment 1 commit (`93c7035`), run once (`ecrpp_result_v1.json`, md5 f826f515..., read-only on train2). Call figures and cost model identical to
the first-session result (asserted). All figures are modelled, in % of the price paid; the put is priced like the call (assumption, see above).

**Verdict cell 1, ordinary leg, 2008-2025 (175 nights): label SIZE OF MOVE, but too small to trade as a pair.**
- Call +17.6% (t 1.64, 41% winners); every night -4.1%; difference +21.7, Welch t 1.99. LEAN (as before).
- Put -6.8% (t -0.5, 27% winners); every night -16.7%; difference +9.9, Welch t 0.73. DOES NOT PAY. It loses less than a put on any night, and that is all.
- Pair +5.4% (t 0.83, 47% winners); every night -10.4%; difference +15.8, Welch t 2.39. LEAN.
- The pair's +5.4% is about zero after the 5 to 8 points the model is kind by. The +10% bar for the real-put read is not met: **not run.**
- By era: 1993-99 call +0.4 / put -19.6 / pair -9.6 (UNCLEAR); 2000-07 +27.7 / -20.2 / +3.7 (DIRECTION); 2008-15 +13.4 / -15.1 / -0.9 (DIRECTION);
  2016-25 +21.9 / +1.9 / +11.9 (SIZE OF MOVE; the pair's Welch t against its control 2.19). All years: +16.1 / -13.2 / +1.5.
- So before 2016 the gain was direction only. Since 2016 the day after a signal has also been larger than priced, both ways, but the put on its own still
  makes nothing (+1.9%) and the call takes the whole gain.

**Verdict cell 2, VIX > 28 leg, all years (74 nights): label SIZE OF MOVE by the written rule; in substance it is the call.**
- Call +49.8% (t 2.47). PAYS (as before). Put -7.3% (t -0.44); every night -14.6%; difference +7.3, Welch t 0.44. DOES NOT PAY.
- Pair +21.2% (t 2.46, 59% winners); every night -8.8%; Welch t 3.46. PAYS. 2008-2025: call +72.9, put -11.8, pair +30.6 (t 2.62, 67% winners).
- The label turns on "the put is above its own control". It is, by 7 points with a Welch t of 0.44: no evidence at all. The pair gains because half of it is
  the call. A pair pays half as much per dollar as the call alone (+21% against +50%).

**Against what was written first:** ordinary leg as expected (put about -3% written, -6.8% came; pair about +7% written, +5.4% came; SIZE OF MOVE; pair not
worth trading; call the better instrument). VIX leg: I wrote put about -24% and DIRECTION; the put came -7.3% and the label SIZE OF MOVE. My arithmetic for
that leg was wrong (I had not allowed for how large the falls are on the losing nights), and the label rests on a margin that means nothing.

**What it says, plainly:**
- Buy the call, not the put and not the pair, on these nights. That is what part 3 already does on paper. Nothing changes.
- The first-session result said "the call gains because the next day is bigger than priced". That is half right. The day is bigger than priced since 2016,
  but a put cannot collect on it; the gain is on the up side. Before 2016 it was plain direction.
- A point for every later test: 1993-99 had the largest share gain (+42 bp a trade over the hold) and no call gain (+0.4%); 2016-25 had half the share gain
  and a +22% call. **Share results and one-day call results do not rank nights the same way.** Every daily screen so far (cycle 32 and after) ranked by shares.

**What follows, by the branches fixed above:** the real-put read is not run. Model V1 is not changed by this file.

**Next test, named now:** the cycle 32 end-of-day events, scored on the one-day call instead of the share move. Today's cost model (checked against real
quotes, correlation 0.95) prices a one-day call on every night since 1993, which no earlier screen could do: cycle 32 ranked its 34 event pairs by the share
move, and its stage 2 priced only the share-chosen days on 3.5 years of quotes (negative). Same fixed event list, same walk-forward qualifying and shuffles,
outcome = modelled call (low events) or put (high events) against the every-night control; anything that qualifies goes to the real quotes of 2022-2025 as
the confirming read before any forward record. Free. Odds stated first in its plan.
