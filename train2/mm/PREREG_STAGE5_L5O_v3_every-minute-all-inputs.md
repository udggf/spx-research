# Pre-registration: Stage 5 L5-O v3, every minute with ALL layer inputs (same-day-expiry SPY options)

**Written 24 Nov 2026, about 00:09 AEST (uploaded to train2 at 00:10).** At this time no result of any option test exists: the quote download is at
about 800 of 1,207 days and neither L5-O v1 nor v2 has started. Nothing here was chosen after seeing an outcome.

**Owner's decision, about 00:05 AEST:** "I think this is oversimplification. Having those indicators is useful. I would
like the minute run to have all."

Everything not listed below is exactly `PREREG_STAGE5_L5O_v2_every-minute.md` with its Amendment 1 (every-minute
decisions 10:00 to 15:00, the 208 trade types, real bid / ask one minute after the decision, $0.70 a contract a side,
the bar per trade type, policies S / T1 / T2 for all trade types and for single calls / puts only, the controls, the
money verdict rule).

## 1. What changes: the inputs

- **All usable columns of the full minute matrix: 926** (Layer 1 regime, Layer 2 levels, Layer 3 volume, candles,
  volume sequences, contraction and momentum readings, Layer 4 daily context and setups, the base columns, and
  Antigravity's additions), plus the time index, the 12 option order-flow inputs, the 4 intraday regime inputs and the 12
  option-quote inputs: about 955 inputs.
- **Still left out: the 74 columns that give away the date** (raw price levels, raw volume levels, the day counter;
  `LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv`). With them a model can memorise periods instead of learning.
- Model unchanged: logistic regression (C 0.005) + LightGBM (depth 2, 4 leaves, min child 150, 100 trees, rate 0.03,
  lambda 25), averaged.

## 2. Two technical choices, fixed now, for computing time only

- **Training rows:** each training day contributes one minute in five (a 5-minute grid whose offset rotates by day), about
  60 rows a day. The model is still scored, and the policies still act, on EVERY minute of the test years.
  Neighbouring minutes are near-copies, so little training information is lost; it makes 955 inputs feasible overnight.
- **Scaling:** medians and IQRs come from the training rows of each split (all trade types share them), clipped to +/- 4.

## 3. Does "all" beat the 69? A matched comparison

The 24 single-option time-exit trade types (6 single calls / puts x 4 holds) are also fitted on the 69 inputs of v2 with
exactly the same training rows and scaling. Reported: mean out-of-sample AUC with all inputs, with the 69, and the
difference with a day-block 95% interval. (v2 itself, trained on every minute with the 69 inputs, still runs afterwards as
the second comparison.)

## 4. Judging

Unchanged: per trade type AUC >= 0.60, bootstrap interval above 0.50, 7 of 8 years above 0.50, in-sample minus
out-of-sample AUC <= 0.05. Policies and money verdict rule as v2 + Amendment 1. Singles-only view reported first.

## 5. Known risk, stated before the run

Stage 2 fed the same 926 columns to an every-minute model on SPY shares and overfitted (0.67 in-sample, 0.50 out of
sample). Differences here, all fixed before any result: the regularised P2 model (Stage 2 also used a neural network),
option trades at real bid / ask, the model may stay out. Condition 4 of the bar is the check on the same failure, and
section 3 measures directly whether the extra indicators add information.

## 6. Run order and counting

Run order tonight: v1 (30-minute), then v3 (this test, the owner's priority), then v2.
Strict trial ledger: this test adds 208 trade types + 24 matched fits + 3 policies + 1 sensitivity + 3 singles policies =
239. With v1 (428,991) and v2 (+ 215) the ledger ends at **429,445** whatever the order.
Nothing here is changed after results are seen. Playbooks B and E stay parked.

## Amendment 1 (24 Nov 2026, 00:48 AEST, before any result exists)

Owner, about 00:30 AEST: "We never included Bollinger band?" Correct: the full matrix has no price Bollinger columns
(only the owner's own 15-minute reversal rule, which uses a band internally, and a band on one volume indicator).

- **Added: 15 Bollinger inputs**, the same definition as in OPT-1: 20 bars on 1m, 5m, 15m, 1h and daily, completed bars
  only; price against the band (z), band width, and width against its own 100-bar median. Inputs: 955 -> 970.
- At this time L5-O v1 is running (no result read) and v3 has not started. Nothing else changes.
