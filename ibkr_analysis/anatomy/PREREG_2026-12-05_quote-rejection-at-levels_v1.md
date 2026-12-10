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

## Amendment 1 (WRITTEN DOWN 5 Dec 2026, about 13:15 AEST; the changes were made in the code at about 10:45 after Fable's first audit, but a failed copy command kept this text out of the file until now. No real outcome has been read, except that the first smoke run printed the average outcome of 904 early events, +0.06)
- **Events (4,953 in development; the 15,948 above counted re-touches and levels already passed):** the first minute in which SPY trades at a level it had not reached in the previous 15 finished minutes. Levels: prior-day high / low, first-15-minute high / low, the day's high / low so far; nearest one, ties in that order. Half-days and the day after a half-day are dropped.
- **Touch time t0:** the first regular trade at or beyond the level inside the touch minute (late, average-price and extended-hours prints ignored). Decision t0 + 5 s; entry midpoint: last quote at or before t0 + 6 s.
- **Typical move u10:** 20 sessions at the same clock minute, at least 15 of them available.
- **Inputs:** `side` joins the price inputs. The bar inputs merged from the 5-minute feature file use only closes up to 6 minutes before the touch minute's end.
- **Placebo:** the quote inputs of another touch on the same day. The quote model must beat it (C > 0, p < 0.01).
- **Bars:** "information" = C(Q, P) > 0, p < 0.01, positive in both eras, and the placebo condition. **"Tradable" = the 15% of touches with the highest predicted rejection average at least +0.50 u10, and the 5% lower bound of that average (5-session blocks) is at least +0.40 u10.** The earlier +0.25 u10 would lose money after an option's 9-cent round trip. A pass needs both; information alone is a lead.
- **Extra rehearsal `dayflip`:** each day's outcomes get one random sign, to test the bootstrap. The real run needs a permission file, refuses to run twice, and needs rehearsals made with the same code and data.

## Amendment 2 (5 Dec 2026, about 11:45 AEST; from Gemini's answer to the owner's brief; no real outcome read)
- **Shown only:** the same test with a 3-minute move instead of 10 minutes (the quickest rejections). It cannot pass or fail the test.


## Amendment 3 (5 Dec 2026, about 13:15 AEST; after Fable's second review; before any real outcome)
- **Freeze, written in advance:** after a development PASS the same run fits final P, Q and placebo models on the sessions before the last 15% (stopped on that 15%), sets the trading cut at the 85th percentile of the Q predictions on those days, and writes `FROZEN.json`. A sealed test (`sealed` mode of `qr_test_train2_v1.py`) then scores the last 40% once: C(Q, P) > 0 at p < 0.05, positive in both halves, the same against the placebo, and touches above the frozen cut averaging at least +0.50 u10 with a lower bound of at least +0.40.
- **Look-ahead check of the merged bar inputs:** 150 random touches, the 11 columns rebuilt from bars cut at the touch's last finished 5-minute close; result below.
- **Results of the checks (no real outcome read):** merged bar inputs rebuilt from cut data for 150 random touches: largest difference 0, no missing-value mismatch. First full-lot print more than 5 s after the touch time used: 70 of 4,813 (1.5%); first print of any size late or missing: 3 (0.06%). Fable's line was 1% for full lots; the touch time is kept, because it counts odd-lot prints, which are real trades at the level, and every touch has one within 5 s except 3. Entries dropped for a stale or bad quote: 1. Rehearsals with the final code: noise C -0.0002 (p 0.90); planted +0.30: C +0.044 (p < 0.0001); day-flip C +0.0002 (p 0.24); planted +0.60: full pass and freeze; sealed-mode rehearsal: works, 15.1% selected.

## RESULT (5 Dec 2026, the one real run, 4,812 touches on 850 days): FAIL
- Quotes against price only: C +0.000002, p 0.50 (first years +0.0007, later years -0.0009). Against the placebo quotes: C -0.0005, p 0.71.
- The 15% of touches with the highest predicted rejection averaged -0.002 typical moves (needed +0.50). All touches: +0.011, a coin flip.
- 3-minute version (shown only): C +0.0002, p 0.40; top 15% +0.08, and the price-only model's top 15% +0.10.
- **Why:** in the 5 seconds after a level is touched, the size waiting, the refill and the buying and selling carry no information about the next 3 to 10 minutes. Any rejection that quotes show is over before a decision can be made. The planted +0.30 effect was found at C +0.044, so the test could see one.
- The sealed 40% stays closed. Nothing is frozen.
