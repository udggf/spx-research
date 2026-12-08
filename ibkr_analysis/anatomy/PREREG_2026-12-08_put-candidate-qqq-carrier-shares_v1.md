# PREREG: the part 5 candidate's signal hours carried on QQQ instead of SPY, shares, paired (v1)

Written 8 Dec 2026 23:45 AEST, before any number. Named as the next free test in the cycle log. Label: SCREEN on seen years; no option
quotes, no paid data. The signal is unchanged (busy hour + RSI 1-hour vote down at the five :35 slots, `vbs_train2_v1.filed`); nothing in
Model V1 or the part 5 candidate files is edited.

## Trade, fixed
Each filed SPY signal hour: short from the close of minute t+1 to the close of minute t+61, once on SPY (as filed) and once on QQQ at the
same minutes. QQQ one-minute bars: the moomoo history on train2 (from November 2018), so the periods are 2019-20 and 10 Jan 2022 - 19 Nov
2025; 2017-18 cannot be read on QQQ and is left out for both. Holdout guard on. Missing minute: last close within 5 minutes, else dropped for both.

## Reading
A put on QQQ costs more because QQQ moves more. So the fair comparison is each move divided by that symbol's own ordinary hour:
k = QQQ's average absolute move over the same five clock hours on ALL days of the period, divided by SPY's. Scaled QQQ = QQQ short return / k.
Paired difference per signal hour = scaled QQQ - SPY.
QQQ CARRIES MORE: 60+ pairs, difference above zero in both periods, day-unit score of the difference 2.0+. LEANS: both periods above zero,
score 1.0+. Otherwise NO GAIN. Also reported: raw returns in percent on both, k, right %, per year, and the same for the raw (unscaled) difference.
Expectation written first: QQQ falls about k times as much as SPY in these hours, so scaled it is the same trade: NO GAIN.
Only on CARRIES MORE do I return to the owner with a dollar figure for QQQ put quotes. No pull without his yes.

## Files
`pqc_train2_v1.py` (one run; refuses if `pqc_result_v1.json` exists; result read-only).

## Note before the run (23:45 AEST, no number seen)
The first start stopped on the holdout guard inside the QQQ loader: the SPY day list of a period includes margin days next to the kept-back
years, which the guard will not load for another symbol. Fix: QQQ is loaded only for days the guard keeps; margin days have no QQQ price and
drop out of both the pairs and k. Nothing else changed.
