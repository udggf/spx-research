# PREREG: cutting losses by pausing after losses, and by model agreement (8 Dec 2026, ~10:30 AEST, Claude) - written before any rule is scored

**Owner, 8 Dec:** "No need we need ways to cut loss not fees."

## What is known before the test
- The 574 either-model trades (16 Nov - 4 Dec), flat stake, fee 0.07 as all earlier tests: HOLD +76.2, Sharpe 12.0, worst day -13.4, worst drop 18.5.
- Already failed as loss cuts: stops inside the window, early exits, confirm-then-enter, skip by predicted loss, side, higher edge floor, smaller
  stakes in shared windows. Seen (so not scored here): windows with 3 - 4 coins clearing did far better than lone coins (queued for 14 Dec).
- Which model cleared: S1 only 298, both 201, M2 only 75 (counted before this was written; no returns looked at by this split).
- Whether losses cluster in time (streaks, bad days) has NOT been measured on these trades.

## Rules, fixed now
- **D. Pause after losses** (trades in time order; a trade's result counts once its window has closed, i.e. only for windows that open 15 min or more later):
  D1 after 2 losses in a row, skip the next 60 minutes; D2 after 3 losses in a row, skip the next 60 minutes; D3 stop for the rest of the UTC day once
  the day's closed net is -3 or worse (per $1 trades, about 3 losses more than wins); D4 the same at -5.
- **A. Model agreement:** A1 trade only when both models clear (skip S1-only and M2-only); A2 skip M2-only; A3 skip S1-only.

## Reading
- Total, Sharpe, worst day, worst drop, weeks; for each rule, how many losses and how many wins it removed.
- WORTH THE FORWARD READ only if all hold: Sharpe at least 1.0 above HOLD's; total at least 90% of HOLD's; worst drop no larger than HOLD's; better than
  HOLD in at least two of the three weeks; and its Sharpe beats at least 95% of 2,000 random skips of the same number of trades (seed 0).
- Best by Sharpe is named; read again on the forward rows on 14 Dec; nothing changes in the pilot without the owner. None: recorded, next idea named.
- Seven rules on one sample: the best will look better than it is.

## Expected, written first
- D: results of 15-minute windows barely depend on the last few, so pausing skips winners and losers alike; no D rule qualifies (chance ~10%).
- A: trades where both models clear do somewhat better a trade, but dropping the others cuts the total below 90%; chance one qualifies ~20%.

## RESULT (8 Dec 2026, ~10:40 AEST): NONE OF THE SEVEN QUALIFIES
`crypto_loss_cut_day_agree_v1.py` (train2). HOLD +76.2, Sharpe 12.0, worst day -13.4, worst drop 18.5, weeks [19.3, 42.8, 14.2].
- D1 (2 losses in a row -> skip 60 min): +54.5 (71%), Sharpe 12.8, worst day -8.7, drop 14.2; removed 46 losses and 75 wins; 1/3 weeks; 81% of random.
- D2 (3 in a row): +68.7 (90%), 12.1, -10.7, 15.8; removed 25 losses, 37 wins; 1/3; 67%.
- D3 (stop the day at -3 per $1): +49.6 (65%), 9.1, worst day -3.9, drop 9.1; removed 37 losses, 69 wins; 1/3; 10%.
- D4 (stop the day at -5): +56.1 (74%), 9.1, -5.9, 11.0; removed 24 losses, 49 wins; 1/3; 4%.
- A1 (both models only): +30.9 (41%), 9.1; A2 (skip M2-only): +56.9 (75%), 9.6; A3 (skip S1-only): +50.3 (66%), 12.0, worst day -7.0, drop 9.0.
- By who cleared (descriptive): both 201 trades, won 60%, +15.4% a trade; S1 only 298, 58%, +8.7%; M2 only 75, 64%, +25.8%. Every group earns.
- Against what was written first: D as expected (pauses remove about two wins for each loss); A as expected (every group earns, so dropping one cuts
  the total).
- Reading: the losses do not bunch in time and no group of trades loses, so skipping trades removes more profit than loss. A day stop does what it
  says to the worst day (D3: -13.4 -> -3.9, drop 18.5 -> 9.1) at the cost of a third of the total and Sharpe 12.0 -> 9.1. The live pilot's daily
  stop ($15 at a $3 stake = 5 stakes, with open orders counted at full cost) sits between D3 and D4: in this backtest it costs about a quarter
  of the profit for a smaller worst day. That trade-off is the owner's call, not a finding to act on.
  **Next:** the only loss-side lever left that did not cost profit here is the k >= 3 / :00 pair already queued for the 14 Dec forward read; and a
  stake rule that leans on M2-only and both-model trades (the higher-return groups) is written below for the same read, before those rows are read:
  A4 stake 1 for S1-only, 1.5 for both and for M2-only, scored by Sharpe at equal average stake against flat.
