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

## Amendment 1 (5 Dec 2026, after the Qwen and Kimi code audits `qwen_out/rx_audit_qwen.md`, `qwen_out/rx_audit_kimi.md`; before any result was read)
A first run of the unaudited script wrote `rx_out/rx_result.json`; it was not opened and is overwritten. Changes:
1. The 50% loss cap is computed separately for each fill: against the high paid (pessimistic leg) and against the open (fair leg); B's exit minute can therefore differ between the legs.
2. "Last print" = the last option bar's (high + low) / 2 known at the decision (a proxy: bars carry no close), searched back to the entry bar, not only 15 minutes.
3. The 20-bar body baseline needs all 20 bars before the candle (no signs from candles before 09:50); the middle line keeps "at least 10 of 20".
4. Trades are restricted to 1 Jan 2022 - 31 Oct 2025 explicitly; trades entered at or after 15:55, or with T's exit not after its entry, are dropped from all legs and counted.
5. The `mv_c` check must match on every trade (assert), else no result is written.
6. The look-ahead test is 300 random (trade, decision minute) pairs: every SPY price after the decision bar and every option bar from the decision's fill bar on is spoiled, and the whole decision (cap price and sign) must be identical: 300 of 300.
7. C scans for a sign up to T's own exit (no 15:55 limit). Reported also: the share of trades with a sign before T's exit, fill lags, and expiry-value fills.
8. The year rule needs all four years present, under each fill.

## RESULT (5 Dec 2026, after Amendment 1; `rx_result_v1.json`): B (owner's reversal exit) NOT SHOWN better than T's own exit
- 852 of T's 985 trades priced (130 on days with no same-day option file, 3 with no entry print); look-ahead 0 of 300; `mv_c` check 0 mismatches. Median premium $1.48.
- **Fair fills (opens):** A +0.18% of premium a trade, B +0.29%, C -0.29%. B - A +0.11 points, day-clustered 5% bound -2.86. By year B - A: 2022 -3.3, 2023 +4.9, 2024 +0.5, 2025 -0.7.
- **Pessimistic fills:** A -12.2%, B -11.2%, C -12.5%. B - A +0.98 points, bound -1.68. By year: 2022 -3.4, 2023 +4.9, 2024 +1.2, 2025 +1.1.
- B exits: 95% on the reversal sign, 3-5% on the 50% cap, 1.5% at 15:55; median hold 19 minutes for both A and B. A sign appeared before T's own exit in 48% of trades; exiting on it (C) was slightly worse than T's exit (-0.3 to -0.5 points).
- SPY move to the exit: A +1.39 bp a trade, B +0.42 bp.
- **Reading:** on T's entries, the owner's reversal exit and T's exit are worth about the same; neither turns the trades positive. The exit is not where T's money is lost: the entries carry no direction edge in the first minutes (see the direction assessment), so no exit rule can rescue them.
