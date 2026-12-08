# Forward paper reading R6: card buy with big tech not lagging, against lagging (written 8 Dec 2026, 21:00 AEST; 0 forward sessions stored)

Candidate from `PREREG_2026-12-08_big-tech-share-sort-stress-checks_v1.md` (shares: +124c against +31c, p 0.023, dose in order; calls: same direction, p 0.11). Seen-data, FITTED.
Read from rows already stored nightly (hourly-card votes, busy flag, `bt_fwd/bt_rows.csv`); no new recorder, no cost, nothing frozen edited. Look script `bt_fwd_look_r6_train2_v1.py` (new file).
- Signal: busy hour, card v3 BUY (an up vote of breakout / short stretch / NEW0 turns high / solid candle; none of the RSI, bigger-chart, Bollinger down votes). Bought at the close of t+1, sold at t+61, less 9c.
- **R6:** small zero or above (big tech not lagging). **R6b:** small below zero.
- First look when R6 has 15 trades; verdict on R6's first 45: VETO HOLDS if R6's after-cost mean is above zero with a day-unit score of 1.5 or more AND above R6b's mean over the same span
  (R6b needs 10 or more trades to compare; otherwise the comparison is reported as not readable). Else FAILS and the veto is dropped.
- Said now: about 20-25 R6 trades a year, so the verdict is about two years out; "feed unchecked" until the Yahoo-moomoo check of the eight symbols is done.

**Look script self-test (21:01 AEST, made-up rows in a scratch folder; no forward row exists).** First self-test caught a fault in my verdict line (a comparison that could never read "false", so the
veto would have passed with R6 no better than R6b). Fixed before any forward row; re-tested on three made-up cases: R6b equal -> FAILS, R6b worse -> VETO HOLDS, R6b better -> FAILS.
