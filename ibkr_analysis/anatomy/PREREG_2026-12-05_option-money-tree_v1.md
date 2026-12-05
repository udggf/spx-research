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
