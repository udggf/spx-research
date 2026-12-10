# The option-money tree: learn which moments are worth an option trade (5 Dec 2026; written before any option result of this dataset is computed)

**Owner, 5 Dec:** no hardcoded rules; momentum, wick, indicators and pattern judged together; few inputs, about the present only; the tree learns the plan from how trades turn out; keep what the earlier tree learned ("transfer what you can"). Designs: Fable (`fable_out/FABLE_2026-12-05_learn-the-plan.md`) and Gemini (`research/GEMINI_2026-12-05_plan-design_FULL.md`), asked separately.

## Data
- SPY same-day-expiry option trades by minute (call and put, 10 Jan 2022 - 19 Nov 2025, 891 usable days). Calendar 2021 and 20 Nov 2025 on stay closed (dates are filtered before anything else is read).
- Decision minutes: every 5 minutes, 09:50 - 15:00 New York time. Strike: nearest to SPY that traded in the last 3 minutes, same strike for call and put.
- Entry one minute after the decision, at the option's trade price; exit 15 or 45 minutes later (last trade within 3 minutes). **Net result = (exit - entry - 3.0 cents) / entry**: 1.5 cents spread (measured on 405 trades) and 1.4 cents fees, rounded up. Four plans: call or put, 15 or 45 minutes. Nothing else is tried.

## Inputs (12, known at the decision; signed inputs flip for a put, so one tree serves both sides)
1. price of movement: call + put, over SPY; 2. the last 30 minutes' movement against that price; 3. minutes to the close; 4. the day's move so far; 5. the last 5 minutes' move; 6. last finished 5-minute candle: lower wick minus upper wick over its range; 7. its range against a typical one; 8. distance to the nearest price level ahead; 9. RSI(6), centred; 10. NEW0 (the owner's indicator, middle line, centred); 11. Bollinger band position; 12. N6's own read for that side (walk-forward: each year scored only by a model trained on earlier years). Signed ones are in typical-move units.

## Model
- One LightGBM regression on (state, plan) pairs; target the net result, clipped at +-100%. At most 3 levels deep, at least 300 rows from 60 days in a leaf, 600 trees, learning rate 0.03, 5 seeds. No search. Trained per year walk-forward: 2022-2023 -> 2024; 2022-2024 -> 2025; test years are never in training.

## Test (walk-forward 2024 and 2025, each year only by a model trained on earlier days; 5 sessions purged)
- **Decisions:** for each minute the model scores the four plans; it "trades" the best one when its predicted net result is in the highest 5% of the previous 60 days' scores, at most one open position.
- **Pass, all of:** mean net result per trade at least +3% of the premium; the 5% lower bound (day-clustered, 20,000 draws, seed 20261207) above 0; positive in 2024 and in 2025; at least 200 trades; the same model with the outcomes shuffled between days does not reach the result in more than 5% of 200 refits; results still positive at 5 cents cost instead of 3.
- Also reported: buying the same plans at random at the same minutes (what any option buyer made), and the effect of removing N6's input.
- **What a pass earns:** the model and threshold are frozen and the reserved year is asked for with the owner's go; nothing is traded.
- **Expected:** about 5 to 10% to pass. If it fails, the reason is reported (which of the checks), and the design is not tuned on the same days.

## Files
`om_build_train2_v1.py`, `om_test_train2_v1.py`, `n6_wf_score_train2_v1.py`. Independent audit before any result is read.

## Amendment 1 (5 Dec 2026, before any option result is computed; owner: "held doesnt have to be 15 or 45m can be shorter")
- **Plans:** call or put, held 5, 15 or 45 minutes (six plans instead of four). Nothing else changes. The same costs apply to the 5-minute plan, and the permutation check covers the larger choice.

## Amendment 2 (5 Dec 2026, before any option result is computed; owner: "ideally every minute", "and longer timeframe hourly, 4 hourly until day end")
- **Decisions every minute** from 09:50 to 15:00. The 5-minute inputs (RSI(6), NEW0, Bollinger, wick, range) come from the last finished 5-minute bar. Training uses every 5th minute, so near-identical moments do not count five times; scoring and trading use every minute.
- **Plans:** call or put, held 5, 15, 60 or 240 minutes, or to 15:55 (ten plans). A plan whose exit falls after 15:55 is not offered at that minute.
- The permutation check repeats the whole process, including the choice among ten plans. Because the menu is larger, a pass also needs the same result on the median of the five seeds.

## Amendment 3 (5 Dec 2026, about 13:35 AEST; before any option result is read)
- **Reserved-year slip, recorded:** while looking at the format of the 2022 option file, 5 rows of December 2021 option trades were displayed. Nothing was computed from them, and the builder drops reserved dates before anything else.
- **Dataset:** `om_out/om_v1.parquet`, built 5 Dec; only counts and missing shares were printed.
- **Rows for the tree:** one per (moment, plan). For a put every signed input is flipped (day, mom5, rsi6, new0, bb, wick) and the two level distances and the two N6 reads swap places. The hold length in minutes is an input (to-close = minutes to 15:55).
- **Trading rule made exact:** each minute's score = the best predicted net result over the plans offered. Trade when no position is open and the score is above the 95th percentile of all minute scores of the previous 60 sessions **of the same test year's model** (for the first 60 sessions of a test year, the scores that model gives to the last 60 sessions of its training years, which it has seen; so those sessions are only used to set the cut, never as results). The position is closed at the plan's exit; the next trade can start the minute after.
- **The 200 shuffled refits:** whole days' results are exchanged between days of the same year (all plans and minutes together), then the tree is trained, scored and traded again.
- **Five seeds:** the trade list comes from the average of five seeds; the median of the five single-seed results must also be at least +3%.

## Amendment 4 (5 Dec 2026, about 13:50 AEST; before any option result is read; owner: wick, momentum, pattern and indicators "are treated in the same timeframe, and often look back as well")
- **The inputs now sit on their own timeframes.** Bigger picture: price against the 1-hour 20-EMA; the 15-minute RSI(14), centred. Right now: the wick of the last finished 1-minute candle and of the last finished 5-minute candle; the bodies of the last two 5-minute candles (the pattern); the last 5 minutes' move; RSI(6) and NEW0 on 5 minutes as before.
- **Removed:** Bollinger position (20 candles of history) and N6's read of the other side. 18 inputs with the hold length (premium, movement against premium, time left, candle range, the day's move, room to the next level ahead and behind, N6's own-side read, and the above).
- **Leaf size:** at least 3,000 training rows in a leaf (LightGBM cannot require a number of days; 300 rows could be a single day). Depth 3 as before.
- **An exit without an option trade near the time** is booked at what the option is worth if exercised, so a worthless option is never dropped from the results. A plan whose entry minute had no trade is no fill.
- **Order of work:** the 200 shuffled refits run only when every other condition has passed.

## Amendment 5 (5 Dec 2026, about 14:25 AEST; before any option result is read; owner: look back "whole day" on 1m and 5m, "at least 2 days" on 1h and 4h, "a week" on daily, because "looking back means you can find break support resistance")
- Amendment 4 had cut the look-back; that was a misreading. **Each timeframe now has its own window:** 1m and 5m = today so far; 1h = two sessions before plus today; 4h = three sessions before plus today; daily = five sessions before.
- **In each window the tree gets three numbers:** `place` (price against the window's earlier high and low: -1 at support, +1 at resistance, beyond = a break), `trend` (net move over the sum of candle moves) and `rej` (lower wicks at the bottom of the range minus upper wicks at the top). 1m and 5m share one window, so place and trend appear once for the day and `rej` once for each candle size.
- They replace the day's move, the two level distances, the 1-hour EMA distance and the 15-minute RSI of Amendment 4. Kept: the last 5 minutes' move, RSI(6), NEW0, the last 1m and 5m wicks, the last two 5m bodies, N6's read, and the option-price inputs. 26 inputs. The list is closed: nothing is added or removed after the first result.

## Amendment 6 (5 Dec 2026, about 15:00 AEST; before any option result is read; owner asked for research on EMA levels and how to apply them)
- **Source:** `research/GEMINI_2026-12-05_ema-levels_FULL.md`. What it says matters is how price behaves around its averages, not the plain distance: time spent on one side, the first return after a long run, a wick through the average that closes back, how far the fast and slow averages are apart, and VWAP as the intraday anchor.
- **Six inputs added (5-minute candles unless said):** price against the 20 EMA; how many candles in a row stayed wholly on one side of it (up to the candle before the last, so a first touch after a long run is visible); 8 EMA minus 250 EMA (the owner's 8 / 20 / 60 / 120 / 250 set: order and spread in one number); the last candle's wick through the 20 EMA when it closed back; price against the 1-hour 20 EMA; price against today's VWAP. All in typical-move units, flipped for a put.
- **32 inputs. The list is now closed:** nothing is added or removed after the first real result.
- **Half-days** (early close, known from the calendar) are not traded or trained on.
- **Second outside audit** (`fable_out/GEMINI_2026-12-05_option-money-audit2.md`) applied: the permission file is removed only when the result is about to be printed; the air-pocket script is part of the code check; guards for empty windows.
- **Look-ahead test of the look-back and EMA inputs:** every 40th day has all prices after a random minute spoiled; rows up to that minute must come out the same. Result below.

## Amendment 7 (5 Dec 2026, about 16:10 AEST; before any option result is read; after Fable's final review, `fable_out/FABLE_2026-12-05_option-money-final-review.md`: no proven leak, three things to fix first)
- **Owner: volume is a key input.** Two added, not flipped for a put: the last finished 5 minutes' volume and the day's volume so far, each against the median of the same clock time on the previous 20 sessions (log). 34 inputs. Closed.
- **Older inputs checked for look-ahead (review B1):** 5-minute candles carry the END minute (first label 575, close equal to the 1-minute close at 575); the typical-move unit uses the same minute of the previous 20 sessions only; the minute file holds no reserved date (0 rows of 2021, 0 after 19 Nov 2025); the frozen tree's read uses candles closed at its decision minute (its own no-hindsight test: 0 of 200 rows differ).
- **Half-days by the calendar:** 25 Nov 2022, 3 Jul and 24 Nov 2023, 3 Jul, 29 Nov and 24 Dec 2024, 3 Jul 2025.
- **The result is saved the moment it is computed;** the "without the frozen tree's read" line is also run in rehearsals; the code check covers the shared library files.
- **Written down, already in the code:** plans under 5 cents of premium at the decision are not offered; each tree uses 70% of rows and of inputs; the shuffled-refit rule is (1 + count) / 201 <= 5%, the code governs. Air pockets: "better than without" counts only together with its 1% bound.
- **Checks on the final code (no real result read):** look-ahead test of the 24 added inputs: 2,806 rows on 22 spoiled days, largest difference 6.5e-9 (the 250 EMA's memory of a spoiled day 40 sessions earlier), no missing-value mismatch. Rehearsals: shuffled days -3.4% a trade, no pass (air-pocket version -3.0%, no pass); planted +25% effect found, +21.7% a trade, pass (air-pocket version +21.6%, pass). 7 half-days dropped; one full day (5 Aug 2024) has no priced rows after 14:50 and is kept.

## RESULT (5 Dec 2026, about 16:45 AEST, the one real run): FAIL
- 1,048 trades in 2024 and 2025: **-1.5% of the premium a trade** after 3 cents (2024 -1.8% on 587; 2025 -1.2% on 461); lower bound -2.8%; at 5 cents -3.3%; median of five seeds -2.0%; 41% winners. Needed +3%, both years positive. The shuffled refits were not run (they are only for a result that passed everything else).
- **What it did achieve:** buying any plan at the same minutes lost -5.2%; before costs the tree's trades made +1.2%. It finds better moments than chance, by about 3.7 points, and that is still under the cost.
- It chose the 5-minute hold in 96% of trades. Without the frozen tree's read: -2.3%.
- **Shown only, on days now read (`om_out/om_read.json`):** every plan loses for the average buyer in both years (5-minute -3% to -4%, to-close -6% to -14%). Share of what the tree used: look-back levels, trend and past wicks 50% (rejection wicks on the weekly window 16%, 1-hour trend 8%, 4-hour rejection wicks 7%), hold length and option price 43%, EMAs 4%, volume 2%, last candles and wicks 0%, RSI / NEW0 / 5-minute move 0.4%, the frozen tree's read 0.3%. By hour: 09:50-10:00 +4.4% (110 trades), 13:00-15:00 about zero, 10:00-13:00 -3%. The 33 four-hour calls made +6.7%.
