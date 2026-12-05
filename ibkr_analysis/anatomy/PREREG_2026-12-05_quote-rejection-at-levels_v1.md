# Can second-by-second quotes tell a real rejection at a price level from a break? (5 Dec 2026; written before any quote feature or outcome is computed)

**Owner, 5 Dec:** agreed to test Antigravity's idea (rejections caught while they form, not after the candle closes) and set up free Alpaca historical quotes for it.

## Data
- SPY full-market best bid / ask and trades (Alpaca, SIP), kept days only (`holdout_2021.keep`: 2021 and 20 Nov 2025 on stay closed; the code refuses them).
- **Development = first 60% of kept sessions** (1 Nov 2018 - 3 Jul 2023, 897 sessions). **The last 40% (5 Jul 2023 - 19 Nov 2025) is sealed:** its quotes are not downloaded until the model and its threshold are frozen, then read once.
- SPY prices of these years were seen in earlier tests; the quote inputs were not.

## Events (counted: 15,948 in development, half-day afternoons removed)
- From 09:47 to 15:31, the first minute whose high (low) reaches the nearest not-yet-passed level above (below) the prior close: prior-day high / low, first-15-minute high / low, or the day's high / low at least 15 minutes old. At least 5 minutes between events on the same side.
- **Touch time t0:** first second in that minute when the bid-ask midpoint reaches the level. No such second: dropped and counted.
- **Decision time:** t0 + 5 seconds. Only quotes, trades and finished 1-minute bars up to then are used. Entry: the midpoint 1 second later.

## Outcome
- Move from the entry midpoint to the close of the minute ending 10 minutes after the decision, in the direction AWAY from the level, divided by u10 (typical 10-minute move), clipped at 4. Positive = rejected.

## Inputs
- **P (price only):** level type and side, distance and speed of the approach (1, 5, 15, 30 minutes), run length, RSI and distance from the EMAs (finished bars), volatility, clock, earlier touches today, and how far price has already come back at the decision.
- **Q = P plus quotes and trades in the 10 seconds around the touch:** size at the bid and ask and how it changes, how often the size at the peak price is refilled, spread, midpoint against size-weighted price, number of quote updates, buyer / seller trade imbalance, volume traded at the level, seconds spent at the peak.

## Test (development)
- LightGBM, 5 calendar folds with 5 sessions purged, 5 seeds, fixed settings (num_leaves 15, min 150 rows, learning rate 0.03, at most 800 trees, early stopping on the last 15% of training days). Inputs above are fixed before any outcome is read; no search.
- **Information:** out-of-fold C(Q, P) (the statistic of the learned-wick test, same-fold g): C > 0, p < 0.01 (5-session blocks, 20,000 draws, seed 20261206), positive in both eras (Nov 2018 - Dec 2020 and 2022 on). The same with quote inputs taken from another event of the same level type, half-hour and era must give p > 0.05.
- **Size for trading:** the 15% of events with the highest predicted rejection average at least +0.25u10. That is roughly 10 - 15 SPY cents, about 5 - 7 cents of an at-the-money option before the 9-cent round trip, so by itself it is not yet profitable; it is the first step.
- Pass: both. Then the model, inputs and the 15% cut are frozen and the sealed 40% is read ONCE: the same two conditions at p < 0.05.
- If it fails: reported as is; quotes at levels do not show it at this size. No re-tuning on the same events.
- Independent audit of the feature code before any outcome is computed.

## Files
`qr_events_train2_v1.py`, `qr_download_train2_v1.py`, `qr_features_train2_v1.py`, `qr_test_train2_v1.py`, `alp_lib.py`. The data key is never printed or stored in the repository.

## Amendment 2 (5 Dec 2026, about 11:45 AEST; from Gemini's answer to the owner's brief; no real outcome read)
- **Shown only:** the same test with a 3-minute move instead of 10 minutes (the quickest rejections). It cannot pass or fail the test.
