# Pre-registration: a model reading the owner's indicators on all timeframes (21 Nov 2026, before any result)

Owner 21 Nov 2026: "the A100 runs were lacking" ... "even making decision every minute I would be looking at multiple
versions of the same indicator". Earlier GPU runs never started from the owner's indicators; this does. CPU only (free).

## Decisions and features (all known at the decision minute; completed bars only)
- Decision every 5 minutes, 10:00-15:00 New York, SPY, 2022-01-03 .. 2025-10-31.
- Per timeframe 1 / 5 / 15 / 60 / 240 min (09:30-based bars, indicators carried across days): Bollinger (20, 2) position
  %b and band width; RSI 6 / 12 / 24; NEW0 short / mid / long; close vs its 20-bar average. 45 features.
- Context: minutes since the open, return since the open, overnight gap, prior-day return, prior-day VIX, GEX, DIX.
- Targets: real 0 DTE SPY option result per contract MINUS $2 spread for: call 20 min (+25% / -20%), put 20 min,
  call 60 min (+50% / -25%), put 60 min.

## Model and trading (fixed now)
- XGBoost regressor per target (depth 4, 400 trees max, learning rate 0.03, early stopping on the last 3 months of the
  training window). Walk-forward by quarter: train on everything before the test quarter minus a 5-day gap; test quarters
  2023Q1 .. 2025Q4 (to 31 Oct 2025).
- At each decision: the action with the highest prediction, taken only if that prediction is above the 95th percentile of
  the same quantity on the training window. One position at a time, max 2 a day, none after a loss.

## PASS (all needed)
Walk-forward out-of-sample 2023-01 .. 2025-10: total > 0 after the spread charge; day-level t >= 2.5; positive in
2023-24 AND in 2025; >= 100 trades. Then the 2025-11 .. 2026-07 real bid / ask check and paper trading before any money.
Disclosure: 2024-25 was used by earlier rule tests (not by this model); the bid / ask check and paper are the clean tests.

## RESULT (21 Nov 2026; meta_model_report.txt, trades in meta_model_trades.csv) - FAIL on the bar, best result so far
Out of sample 2023-01 .. 2025-10 (walk-forward by quarter): 221 trades, +$495 in total, +$2.24 a contract a trade after the
$2 spread, 52% wins, day-level t +1.08 (bar 2.5). 2023-24 +$222 (186 trades), 2025 +$273 (35 trades); 8 of 12 quarters
positive. Mostly 20-minute calls (124, +$2.13) and puts (71, +$2.75). Not proven: t 1.08 is within chance. The real bid / ask
check (2025-11 .. 2026-07) was NOT run because the bar was not met.

## Version 2 (owner 21 Nov: "also daily and same for candle stick patterns"), written before running
Same model, decisions, targets, walk-forward, trading rule and PASS bar as version 1, with added features:
- Daily timeframe (regular-hours daily candles; only the last COMPLETED day): Bollinger %b / width, RSI 6 / 12 / 24,
  NEW0 short / mid / long, close vs 20-day average.
- Candlesticks on 5-min, 15-min, 1-hour, 4-hour and daily candles (last completed candle): body / range, upper and lower
  shadow / range, close location in the range, and patterns doji, hammer (after a 3-candle fall), shooting star (after a
  rise), bullish / bearish engulfing, morning / evening star.
Disclosure: second model on the same 2023-25 out-of-sample period; the real bid / ask months remain the clean check.

## Version 2 RESULT (21 Nov 2026; meta_model_v2_report.txt) - FAIL on the bar, better than version 1
Out of sample 2023-01 .. 2025-10: 219 trades, +$714, +$3.26 a contract a trade after the $2 spread, 56% wins, day t +1.52
(bar 2.5). 2023-24 +$258 (185 trades), 2025 +$456 (34 trades); 6 of 12 quarters positive (2025Q1-Q2 +$522 carry much of it).
Feature use (descriptive): daily RSI(12) / RSI(24) the largest single inputs; groups: intraday indicators 56%, daily 24%,
candlesticks 11%, context 10%. Two model versions have now been tried on this period.

## Deviation approved by the owner (21 Nov 2026: "Ok approved"), written before running
One-shot check of BOTH versions on the real bid / ask months 2025-11-03 .. 2026-07-09 although the bar was not met.
Models are refitted on all of 2022-01 .. 2025-10 (last 3 months for early stopping), threshold = 95th percentile on that
window, frozen, then run on the bid / ask months: entry at the option ASK two minutes after the decision minute, exits at
the BID (20 min with +25% / -20%, 60 min with +50% / -25%), $0.54 a contract a side, same trading rule.
Reading (fixed now): per-trade mean > 0 = "survives real fills" (not proof); day-level t <= -1.0 = the edge is not real -> stop.
Daily VIX / GEX / DIX for those months come from Cboe VIX_History.csv and SqueezeMetrics DIX.csv, checked against the
existing values on overlapping dates first.

## One-shot bid / ask RESULT (21 Nov 2026; meta_model_bidask_report.txt) - both SURVIVE real fills (not proof)
2025-11-03 .. 2026-07-09, frozen models, real ask in / bid out, $0.54 a side:
- v1: 24 trades, +$222, +$9.25 a contract a trade, 54% wins, day t +0.84 (20-min puts +$27 on 10; 20-min calls -$1 on 13).
- v2: 27 trades, +$153, +$5.66 a trade, 44% wins, day t +0.66; 5 of 8 months positive.
Neither hit the stop line (t <= -1). Too few trades to prove anything; forward (paper) trades are the next evidence.

## Forward paper test (owner "Go", 21 Nov 2026)
Frozen models (spy_bt/frozen, trained through 2025-10-31) run daily on train2 (~/spy_fwd, cron 22:30 UTC Mon-Fri) on free
Yahoo SPY bars: every completed session is replayed through the models with bars up to each decision minute only; trades
log the real SPY move and an ESTIMATED option P&L (lookup from 40,800 real bid / ask outcomes, Nov 2025 - Jul 2026). No
orders. Cboe delayed option quotes returned 403 from train2 and Yahoo options need a browser session: not worked around.
Summary pulled to the laptop by the Saturday task. First run: sessions 2026-11-12 .. 20 (v1 3 trades, v2 4 trades) -
far too few to read. Judge only after ~60 trades per version (several months at ~6 a month).

## Scorecard and exit comparison (21 Nov 2026; scorecard.txt) - descriptive
2023-25 out of sample: v1 52% wins, profit factor 1.20, $2.24 / trade, P(edge > 0) 86%, SPY moved the model's way 63%;
v2 56% wins, PF 1.32, $3.26 / trade, P 95%, direction right 66%, worst drawdown -$214, 62% of months profitable.
SAME entries with a 60-minute exit (+50% / -25%): 2023-25 v1 $9.87 / trade, v2 $13.27 / trade (chosen by looking at
2023-25, so in-sample as a choice); on the real bid / ask months, never used for that choice: v1 67% wins, +$50.88 / trade
(24 trades), v2 70% wins, +$54.70 / trade (23 trades). Mornings (10-12) carry most of the edge. A proper tuning study
(exits and threshold chosen inside each training window only) is the next step; nothing is decided from these numbers.

## CORRECTION 21 Nov 2026 (late): look-ahead bug - all results above are INVALID
Feature `prev_ret` was built as `np.r_[nan, close[1:,-1]/close[:-1,-1]-1][dd]`, which is TODAY's close-to-close return
(today's 16:00 close is in it), not yesterday's. It leaks the day's direction into every decision from 10:00 to 15:00.
Affected: meta_model.py (v1), meta_model_v2.py (v2), meta_model_bidask_check.py, scorecard.py figures, and the frozen
models in frozen\ (trained with the leaked column). Found by the Layer 8 test (anatomy\layer4_batch_report.txt, Test F:
90-min SPY-share win rate 86-92%, profit factor 17-148, which is impossible without look-ahead).
The forward logger (forward\spy_forward.py) computes prev_ret correctly (yesterday / day before), so live inputs differ
from training. Fix: meta_model_fixed.py / meta_model_v2_fixed.py (only that line and the output file name changed);
results in meta_model_fixed_report.txt / meta_model_v2_fixed_report.txt. The leaked files are kept unchanged for the record.
