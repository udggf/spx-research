# Lean-list direction model: 16 inputs plus the two trend-record inputs (pre-registered)

Filed 2026-11-26 09:54 AEST (clock-read), BEFORE any result. Owner: a lean input list this time, not ~1,000 inputs; then "Yep" to adding
the trend-record inputs from `PREREG_2026-11-26_trend-when-it-works_v1.md`. Direction research only. Research, not advice.

## Inputs (18, fixed)
The 16 of the lean list shown in the explorer (https://claude.ai/artifact/V47JZWTrRSQJbMjd4uaAK9): prior-day high / low / close distances,
opening-range high / low distances, volume point of control distance, 15-minute swing high / low distances, 15- and 60-minute trend
states, last-hour volatility, VIX 1-year rank, opening gap, yesterday's 2-day RSI sum, SPY option flow over 15 minutes, minutes to the close;
plus **the 15-minute trend signal's recent record** (share of its last 20 calls that were right, outcomes known at the decision minute; the
60-minute version for the 60-minute and to-close targets, the 15-minute version for the 15-minute target) and **the day's efficiency since
09:31**.

## Rows, targets, models
Same 120,214 decision moments (every 5th minute 10:00-15:00, full days, 2016-2023). Targets: SPY up over the next 15 minutes, next 60
minutes, and to 15:55. Fit on 2016-2019, read on 2020-2023. Models: M1 = OPT-1's pair (logistic C 0.005 + LightGBM depth 2, 100 trees),
M2 = LightGBM depth 4, 400 trees, learning rate 0.03, 300 rows a leaf. Inputs scaled by 2016-19 median / IQR; classes balanced.

## Reading (fixed)
6 cells. A cell **PASSES** only if on 2020-2023: AUC >= 0.60, day-block 95% interval above 0.50, all 4 years above 0.50 (owner's bar).
Reported beside it, no verdict: the hit rate and mean SPY move of the model's most confident 10% of calls each way, and the importance of
each input. A pass earns a money test, filed separately.
