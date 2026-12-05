# PREREG: T's past trades with the owner's reversal exit (5 Dec 2026, written before any run)

Owner, 5 Dec 2026 (after T's 4 Dec trade went $3 against before winning): "when i entered a trade holding we switch for exit and so reversal signs or direction against us is then focus"; to "rerun only the exits with your reversal rule vs T's own exits, in option money": "yep sounds good". Claude. A check of an exit rule on trades that already exist: no model is fitted or tuned.

## Trades
Book T (frozen A-line tree, `ag_a16_score_train2_v1.py` arm T, SPY, the same selection that gave +12.78 cents a trade): its trades in folds 1-4, 1 Jan 2022 - 31 Oct 2025 (inside allowed dates; nothing from 2021 or after 19 Nov 2025; `holdout_2021.keep` applied). Entry unchanged: SPY close of the END-labelled bar `ent_m`; option bought in the option bar that starts at clock minute `ent_m` (`mi = ent_m - 570`), strike by `v3_opt.pick` (contracts that printed in the 15 minutes before; calls at or just below SPY, puts at or just above). Same-day expiry option minute bars (`su_out/opt`, trade prices, no quotes). Trades on days without an option file, or with no print in the entry minute, are dropped from all exits alike and counted.

## Exits compared (the same trades, the same entry fill)
- **A (T's own):** SPY decision at the close of bar `ex_m`; option sold in bar `mi = ex_m - 570`.
- **B (owner's reversal, primary):** from the first bar after entry, at each bar close k a **reversal sign against the position** = (1) the 1-minute close is on the wrong side of the 1-minute middle line (mean of the last 20 closes of the day, at least 10 available), AND (2) among bars max(ent_m + 1, k - 4) .. k there is a candle against the position whose body is at least 2x the average body of the 20 bars before it (the "fast break" of the 3 Dec definition). Exit at the first sign; option sold in bar `mi = k - 570`. Also exit if the option's last print before the decision is at or below 50% of the entry price (loss cap), or at 15:55 (bar 955) at the latest.
- **C (shown, not judged):** A or the reversal sign, whichever comes first (no cap).
Not included from the 3 Dec definition: the stretch-at-the-band condition before the break and the "hold" confirmation (they are entry conditions or cost time; noted, not tested).

## Fills and money
Option result = (exit - entry - 0.015) / entry. Pessimistic: buy at the bar's high, sell at the bar's low. Fair: both at the bar's open. Exit with no later print that day: worth at expiry from the SPY close. SPY result for every trade in basis points (A and B) beside it.

## Judged
Paired difference B - A per trade (percentage points of premium). **B is better if** the mean difference is above 0 with a day-clustered bootstrap 95% lower bound above 0 at BOTH fill assumptions, and the difference has the same sign in at least 3 of 2022, 2023, 2024, 2025. Otherwise: "not shown". Also reported: how often the sign fires, median hold A vs B, exit reasons for B, B and A means by year, C.

## Checks before the result is read
A look-ahead test inside the script (signs recomputed with all prices after the decision minute spoiled, 300 random cases, must match 300 of 300); the SPY move of exit A recomputed from bars must match T's own `mv_c`; Qwen and Kimi read the code before the result is opened.
