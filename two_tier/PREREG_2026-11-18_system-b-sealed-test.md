# Pre-registration: one-shot test of System B (`ensemble_spy`) on the 79 sealed nights (18 Nov 2026, before any sealed data is read)

Owner: "Go all approved" (18 Nov 2026) to the plan: verify the pieces, write the pass bar, run the sealed test once.
Research only. Nothing is armed; `agent/rule.yaml` keeps `name: stand_aside`. A pass does NOT mean live trading.

## What is frozen
- Model: `agent/ensemble_spy.json`, SHA-256 `655e2e5a2aa59f3fae9462e7bfff48a11df96c26f9970cc527bb36f597d3c691` (8 features, fitted on the
  165 development nights to 2026-07-09). No refit.
- Rule: the `ensemble_spy` block of `agent/rule.yaml` on branch `fix/audit-2026-11-18` as it stands: min_score 0.4259, entries
  10:15-14:45 ET, at most 1 trade a night, strike round(spot), plain 45-minute hold, no stop, no target, candlestick veto off.
- Harness: `D:/0dte/two_tier/sealed_test.py` (real `EnsembleSpy.decide`; buy at the ask, sell at the bid 45 minutes later, quotes at
  most 120 s old, $0.65 a contract each way). It is validated first on the development nights (`sealed_test.py dev`): if its entries
  and returns do not agree with the research event file there, the sealed run does not happen until that is explained.

## Data
The 79 nights 2026-07-10 to 2026-10-29 in `D:/0dte/databento/databento.db`. Known contamination, stated: `backtest_spy_real_opra.py`
(a different, rule-based test) computed on these nights on 17 Nov; no model, threshold or setting of System B was chosen from them.

## Honest power, stated before the run
About 45-55 trades are expected; per-trade returns have a standard deviation near 75 points. So the test can detect an average of
about +22% a trade (the old claim) roughly two times in three, and an average of +12% only about one time in three. A true small
edge will most likely come out INCONCLUSIVE. The test is good at one thing: showing whether the claimed size of edge is there.

## Statistic and verdicts (primary: return on cost per trade, all priced trades)
- PASS: mean > 0 with bootstrap one-sided P < 0.05 (10,000 resamples, seed 7), AND the mean without the best 2 trades > 0, AND the
  mean > 0 in both halves of the nights, AND the one-contract dollar total > 0.
- FAIL: mean <= 0.
- INCONCLUSIVE: anything else.
- Invalid run (no verdict, report only): fewer than 20 priced trades, or more than 5% of entries unpriced.
Reported with it: t-statistic, median, win rate, calls vs puts, one-contract dollars, nightly Sharpe with zeros, SPY's drift over the period.

## What each verdict earns
- PASS: a proposal to the owner for a forward PAPER run of the frozen rule. Not live trading.
- INCONCLUSIVE: System B stays unproven; only forward paper data could settle it, if the owner wants that.
- FAIL: System B is closed.
In every case: no re-run with changed settings on these nights, no second model on them. They are spent after this run.
