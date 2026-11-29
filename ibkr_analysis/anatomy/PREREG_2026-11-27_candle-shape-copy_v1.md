# PREREG 2026-11-27: can a model learn the owner's direction from candle SHAPES (last 30 candles, every timeframe)? (v1)

Filed 2026-11-27 23:51 AEST (Python zoneinfo clock), before any result. Owner: "yep what you suggest, or maybe 30 for all". Laptop only.

## Examples (his direction calls; holds are not used)
- Replay Desk Buy / Sell calls (98, `replay_desk_answers`).
- Real US-hours SPX / SPY long-option entries, call = buy, put = sell (`owner_real_trades_decompose_v1.csv`, zone "US hours": moomoo + IBKR).
- Only examples with full candles available (full trading days; entries 09:31-15:59).

## Inputs
For each timeframe, the last 30 candles known at the decision: 1m / 5m / 15m / 1h finished; 4h / D ending with today's candle so far.
Each candle's open / high / low / close is taken minus the last close, divided by the mean high-low range of those 30 candles (shape, not
price): 30 x 4 x 6 = 720 numbers.
Source: SPY 1m, moomoo through `spy_clean_wicks_v1.clean` from 2018-11-20; `hf_spy_stock_1m_clean.parquet` before that.

## Models and evaluation (fixed now)
- **Primary:** logistic regression, standardised inputs, L2 = 1.0, all 720 inputs.
- Secondary: the same after PCA to 50 components (fitted inside each training fold).
- Comparison on the SAME examples and folds: the v1 64-number copy model (`owner_copy_model_v1.py` inputs), and "always his more common call".
- 10-fold cross-validation grouped by date (no day in both train and test).

## Pass rule
Primary agreement with his call on held-out examples > 78% AND at least 5 points above the 64-number model.
- Pass -> the next step is pricing the shape model's calls on real options against random calls.
- Fail -> his direction is not recoverable from the candles alone with this much data; stop building the copy.
Also reported: agreement by source (desk / moomoo / IBKR).

## RESULT (2026-11-28 ~00:05 AEST; `candle_shape_copy_v1.py` -> `.out`, `candle_shape_copy_v1_preds.csv`)
470 examples (98 desk, 286 moomoo, 86 IBKR; 54.5% buys). Held-out agreement (10 folds by day): **shape (720 inputs) 51.1%**,
shape PCA-50 54.9%, v1 64-number model 63.8% (moomoo 69.6%, desk 58.2%, IBKR 51.2%), always-buy 54.5%. **FAIL**: the raw candle shapes
do worse than guessing; with ~470 examples a 720-number input only learns noise. The 64-number summary is the better reader.
