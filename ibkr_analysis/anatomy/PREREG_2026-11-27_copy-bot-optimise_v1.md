# PREREG 2026-11-27: copy bot, scaled up and optimised (v1)

Filed 2026-11-27 23:08 AEST (Python zoneinfo clock), before any result. Owner: "can it learn those and run an optimisation because my strategy
ain't perfect but it has learnt the core essence". Research only; his decisions stay on the laptop.

## The core (fixed, not re-fitted on outcomes)
The copy model v1 (`owner_copy_model_v1.py`): multinomial logistic, L2 0.2, 64 inputs, fitted on all 120 of his Replay Desk calls.
For any moment it gives P(Buy), P(Hold), P(Sell). "Bot lean" = P(Buy) - P(Sell); the bot calls Buy if lean > 0, Sell if < 0.

## Moments
Every 10-minute mark 10:00-15:00 New York on full trading days 2016-2025 (clean SPY file `hf_spy_stock_1m_clean.parquet`, data to Jan 2026),
EXCEPT the 258 dates used by any desk (Desk 1, teach-back rounds 1-2, the 80-moment SPX desk): `paper_bots\excluded_desk_dates.json`.
Inputs computed exactly as in the copy model (finished 1m / 5m / 15m / 1h candles; 4h and D with today's candle so far).

## What is optimised (a fixed, small grid; nothing added after results)
- Confidence: trade only the top 50% / 30% / 15% of moments by |lean| (cut-offs set on the build years).
- Higher-timeframe agreement: off, or only when the daily middle-line slope agrees with the call.
- Holding time: 30 or 60 min.
12 settings in all. Measure: SPY move in the bot's direction at the holding time (close to close), % right and mean.

## Splits and gates
- Build 2016-2019: pick the best setting by mean move (ties: fewer trades loses).
- Confirm 2020-2023: the chosen setting must be right >= 55% AND mean > 0 AND beat 95% of random-direction placebos on the same moments.
  (The owner's 0.60 bar is for a stand-alone direction model; this is a filter of his own read, so 55% is the bar for going on to options;
  stated here before results.)
- Final, only if confirm passes: real SPXW same-day options, Apr 2023 - Oct 2026 minus the desk dates, ask in / bid out at the holding time
  (method of PREREG_2026-11-27_owner-calls-real-options_v1), with the 4-rule pass of the SPX desk (amended: >= 40 trades, mean > 0,
  > placebo 95th pct, > 0 after the symmetric trim).
Also reported: the plain copy (every moment, lean sign, no filters) in each split, so the gain from optimising is visible.
Caveat stated now: the core was fitted on 120 calls spread over 2018-2025, so build / confirm are not fully independent of the core
(desk dates themselves are excluded).

## RESULT stage 1 (2026-11-27 ~23:12 AEST; `copy_bot_scale_v1.py` -> `copy_bot_scale_v1_marks.parquet`, `copy_bot_grid_v1.py` -> `.out`)
63,054 marks on 2,034 days (desk dates out); the fast inputs matched the original copy-model code on 8 of 8 random marks (identical lean).
Plain copy: right 50.0-51.3%, mean +0.000% to +0.005% (build / confirm, 30 / 60 min).
Chosen on build: top 30% by lean + daily-slope agreement, 60 min (build 51.3%, +0.0065%).
Confirm 2020-23: 4,079 calls, right 54.5% (bar 55%), mean +0.0089% (placebo 3.2%); by year 53% / 56% / 50% / 58%.
**FAIL** (below 55%; and +0.009% an hour is about 6 cents on SPY, far below what a same-day option needs). Options stage not run.
Reading: the copy of his 120 desk calls carries his habits, not his profitable part; scaled up it is a coin with a slight trend tilt.
