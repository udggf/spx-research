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

---

## RESULT (26 Nov 2026 09:56 AEST, clock-read; `lean_direction_model_v1.py` -> `optB_out_v1\lean_direction_model_v1.json`): NO CELL PASSES
| Target | M1 AUC 2020-23 [95%] | by year 2020 / 21 / 22 / 23 | Most confident 10% "up" calls | M2 AUC |
|---|---|---|---|---|
| Next 15 min | **0.514** [0.508, 0.521] | 0.517 / 0.506 / 0.518 / 0.507 | up 54.8% (+0.8 bp), base 52.1% | 0.510 |
| Next 60 min | **0.523** [0.512, 0.535] | 0.517 / 0.503 / 0.541 / 0.518 | up 57.2% (+2.9 bp), base 53.7% | 0.508 |
| To the close | **0.530** [0.504, 0.557] | 0.500 / 0.537 / 0.545 / 0.544 | up 61.0% (+26.2 bp), base 52.8% | 0.511 |
- Lean inputs score where the ~1,000-input models did (0.51-0.53, OPT-1's 69 inputs 0.518 / 0.529 / 0.554): fewer inputs lost nothing, and
  the trend-record inputs added little (day efficiency 4% of the 60-minute model's weight, the recent record less).
- Strongest inputs: 15 min, swing-high distance and option flow; 60 min, distance from yesterday's close, swing high, opening gap, VIX rank;
  to the close, opening gap, VIX rank and yesterday's 2-day RSI. The to-close model's most confident 10% of "up" calls (61%, +26 bp) are
  driven by daily inputs that are the same for every moment of a day, so they come from a small number of days: the high-VIX, oversold
  days that the dip-buy and the fear-dip morning already use. Not a new short-term signal.
**Reading.** The owner's 0.60 bar is not met by the lean list either. Short-term direction stays at 0.51-0.53 with any input set tried.
