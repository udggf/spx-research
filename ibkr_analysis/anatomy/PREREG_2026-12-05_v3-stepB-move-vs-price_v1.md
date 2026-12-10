# v3 step B: will the coming move be bigger than the option price says? (5 Dec 2026; written before any code or result)

Plan: `PLAN_2026-12-05_v3-tree_DRAFT_v1.md`. Research: `research/OWNER_2026-12-05_step-b-cheap-options_FULL.md`. Step B's answers go into step C whatever the bar below shows (same rule as step A, owner 5 Dec); the bar is reported as a reading.

## Data
SPY same-day option trades by minute (`om_out/om_v1.parquet`: at-the-money call and put at each decision minute, 10 Jan 2022 - 19 Nov 2025) and SPY 1-minute prices. Reserved dates never read.

## Target
At decision minute t (10:00-14:00, every 5th minute for fitting) and hold h in {60, 120, 240 minutes, to 15:55} (offered only if it ends by 15:55):
- implied move IM(t, h) = straddle price at t x sqrt( clock variance from t to t+h / clock variance from t to 16:00 ); the clock = median squared 1-minute return at each minute over the previous 63 sessions;
- realised move RM(t, h) = |SPY(t+h) - SPY(t)|;
- **y = log(RM / IM)** (floored at 1 cent); "the move was cheap" = y > 0.

## Inputs (12; known at t)
1. today's realised variance so far against the clock's expectation so far; 2. downside semivariance of the last 60 minutes against the implied variance of the next 60; 3. its quarticity ratio (realised quarticity over squared variance; low = smooth selling, high = one jump); 4. distance of price from the open in implied moves x position in the day's range (breakout / extremity score); 5. implied variance rate against the last 5 sessions' realised RTH variance; 6. overnight gap in typical moves; 7. first hour's range against its 20-session median (after 10:30; else empty); 8. yesterday's range against its 20-session median; 9. volume of the last 60 minutes against the same clock time of 20 sessions; 10. VIX prior close and its 5-day change (missing after 2 Nov 2025 = empty); 11. flags: FOMC day, minutes until 14:00 on FOMC days, first-Friday jobs day, Friday; 12. minutes left to the close and the hold h.

## Model and test
LightGBM regression on y, depth 3, at least 2% of rows in a leaf, 400 trees, learning rate 0.03, 80% bagging, 5 seeds. Walk-forward: fit 2022-2023, test 2024; fit 2022-2024 (last 5 sessions dropped), test 2025.
- **Reading bar (reported, not a gate):** AUC of the prediction for "y > 0" at least 0.60 in each test year; and the tenth of test moments with the highest prediction has mean RM / IM at least 1.15 (the move beat the price by 15%).
- **Side check (registered now):** FOMC days, straddle bought 10:00, sold 13:50, against non-FOMC Wednesdays of the same months: mean straddle value change after 9 cents a leg. Shown with its count (about 30 days); not a pass / fail.
- Rehearsals: outcomes shuffled between days of the same year (AUC about 0.5); planted (+0.4 to y when input 1 is in its top 30%): the bar must be reached. Look-ahead test: prices spoiled after a random minute on 20 days; inputs before the cut unchanged. Outside audit (Qwen) before the real run. One real run.

**Expected:** some skill (volatility clusters), AUC perhaps 0.55-0.60; whether the top tenth beats the price by 15% is the real question.

## Amendment 1 (5 Dec 2026, before any run)
- An extra fold (fit 2022, score 2023) gives out-of-sample answers for 2023 too, so step C's 60-session rank window has earlier answers to start from. The bar is still read on 2024 and 2025 only.
- The clock uses the median squared 1-minute return (robust to single jumps); ratios to the clock (inputs 1 and 5) carry a constant scale, which a tree ignores; implied moves use only ratios of clock sums, where it cancels.
- The implied move comes from the straddle price at the nearest traded strike through the normal model (straddle at strike K = s (2 phi(x) + x (2 Phi(x) - 1)), x = (S - K) / s), expected move to the close = s sqrt(2 / pi).
- Before 10:30, the "last 60 minutes" inputs use the minutes since the open.

## Amendment 2 (5 Dec 2026, before any result; outside audit by Qwen 4 Max, `fable_out/QWEN_2026-12-05_v3-stepB-audit.md`)
- VIX file sorted by date before lookup (it was read by position). Half-days dropped by the calendar list, not by "has a 15:50 price". Downside semivariance compared with the implied variance of the same number of minutes. The to-close hold is skipped when it equals a fixed hold (no duplicate rows); holds carry a kind label. Rehearsal shuffle never leaves a day with its own outcomes and prints rows lost. The FOMC side check is produced by a separate script after the real run (it needs 13:50 option prices).

## Amendment 3 (5 Dec 2026, after the rehearsals, before any real result)
- Look-ahead test: 4 clean spoiled days (no other spoiled day within 70 sessions, since the clock reaches back 63), 418 rows: every input identical.
- Noise rehearsal: AUC 0.49 / 0.50 / 0.50, top tenth no better than all, no pass: right. (It shows the shuffled outcomes' average, so the real base rate is now known: realised move averaged about 0.89 of the implied move, beaten 35% of the time.)
- Planted rehearsal (+0.4 to y on the top 30% of input 1): found (top tenth 1.33-1.39 of implied against about 1.0), but AUC only 0.55-0.57: **the plant was too small to reach the 0.60 line by arithmetic** (y's spread is about 1). Plant raised to +1.0 (AUC about 0.66 by arithmetic); both rehearsals rerun.
- Rerun rehearsals: noise unchanged (no pass); planted +1.0: AUC 0.61 / 0.66 / 0.67, top tenth 2.4-2.5 of implied, passes. Cleared for the one real run.

## RESULT (5 Dec 2026, the one real run): bar not reached
- **2024:** AUC 0.547 for "the move beats the price"; the tenth with the highest prediction moved 0.98 of the implied move (all moments 0.89; needed 1.15); 42% of the top tenth beat the price against 34% of all.
- **2025:** AUC 0.528; top tenth 0.97 of implied (all 0.91); 39% against 35%.
- 2023 fold (fitted on 2022 alone, warm-up only): AUC 0.50, top tenth 0.74: a model fitted on 2022's wild year alone was worse than nothing.
- By hold, the best was 4 hours: top tenth 1.03 (2024) and 1.03 (2025) of implied, still under 1.15.
- **Reading:** the inputs move the odds a little (42% vs 34%), but even the most promising tenth of moments only gets back to about the price. Options are not cheap in any group these inputs can find. Step B's answers still go into step C (owner's rule); the owner's follow-up rule now applies: Qwen 4 Max is asked for follow-up research.
