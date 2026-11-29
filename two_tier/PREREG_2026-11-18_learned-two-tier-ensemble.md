# Pre-registration: a learned two-tier ensemble ("let it decide"), ONE run (18 Nov 2026, written before the data set is built)

Owner, 18 Nov 2026: "Yes train ensemble let it decide" (after the fixed-rule two-tier screen failed and System B failed its sealed
test). Owner also: "No live". Research only; nothing is wired to the workbench; no orders.

## Honest position before the run
Two models on this data have already shown no edge. Every night in the option database (249 nights, 2025-11-03 to 2026-10-29) has
been looked at by some earlier test, so the only protection left is procedure: the whole specification is fixed here, it is run
ONCE, and nothing is changed afterwards on these nights. A pass earns a forward PAPER run only.

## AMENDMENT before any data was built or any result seen (owner, 18 Nov 2026: "Train new model, no use sealed")
The sealed nights (2026-07-10 to 2026-10-29) are NOT read, for training or testing. The data set is the 170 development nights
(2025-11-03 to 2026-07-09), hard cap in `build_dataset.py`. Walk-forward: the first 60 nights train only; refit every 20 nights on
every earlier night; test nights = night 61 to 170 (110 nights). Wherever the text below says 249 nights, 80 nights or 81 to 249,
this amendment replaces it. Everything else stands. A PASS earns a proposal to the owner; the sealed nights are touched only on the
owner's explicit go. (An earlier build that had started on 249 nights was stopped by the owner before it finished; its partial log
held no results and no model was fitted.)

## Data set (`build_dataset.py`), built only from D:/0dte/databento/databento.db (factors.csv is not used)
Samples every 5 minutes from 10:15 to 14:45 ET, one row per side (call, put). Strike = round(SPY). Label = return on cost of buying
that option at the ask and selling at the bid 45 minutes later, $0.65 a contract each way, quotes at most 120 s old (else dropped).
Features, all from data at or before the sample minute:
- pricing tier: minutes since the open; straddle price as % of SPY; realised volatility of the last 30 minutes and of the day so far;
  straddle / the move that 30-minute volatility implies for the time left; straddle / the average absolute 45-minute SPY move at this
  time of day on the previous 10 nights; the option's spread as % of its ask; how far the strike is from SPY in the trade's favour;
  the day's range so far as % of SPY.
- trend tier, signed by the side: SPY return over 5, 15, 30 and 60 minutes and since the open; position in the day's range; distance
  from a 20-minute moving average; the opening gap; the previous day's return; call or put.

## Model (no tuning; these numbers are final)
Three members predict the label clipped to [-100, +150]: ridge regression (alpha 100, standardised inputs, missing = 0), a
HistGradientBoosting regressor (depth 3, learning rate 0.05, 200 rounds, min leaf 100, L2 10) and an XGBoost regressor (depth 3,
eta 0.05, 200 rounds, min child weight 100, subsample 0.7, colsample 0.7, lambda 10, seed 7, 4 threads). Score = their average.
Walk-forward: the first 80 nights train only; then refit every 20 nights on every earlier night; test nights = night 81 to 249.
Trade rule: threshold = the 90th percentile of the score on the TRAINING nights measured out-of-fold (5 folds by night), and the
score must also be above 0. Each test night: the first sample time with a score at or above the threshold; if both sides qualify,
the higher score; at most one trade a night.

## Verdicts
1. Ranking skill (all test rows): Spearman correlation of score with the realised return, night-bootstrap (4000, seed 7).
   Skill = correlation above 0 with P < 0.05.
2. Trades (primary): mean return on cost per trade.
   PASS: mean > 0 with bootstrap one-sided P < 0.05 (10,000, seed 7), AND mean without the best 2 trades > 0, AND mean > 0 in both
   halves of the test nights, AND the one-contract dollar total > 0, AND ranking skill shown in (1).
   FAIL: mean <= 0. INCONCLUSIVE: anything else. Invalid: fewer than 30 trades.
Reported with it: blind call / put on the same test rows, calls vs puts taken, t-statistic, median, win rate, nightly Sharpe with zeros.

## After the run
PASS: propose a forward paper run of this frozen model. INCONCLUSIVE or FAIL: learned ensembles on this data set are closed; the
next evidence can only come from new nights. No second specification is run on these nights.
