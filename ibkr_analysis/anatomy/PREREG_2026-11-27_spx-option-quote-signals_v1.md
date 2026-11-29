# Do SPX same-day option quotes predict the next 15 / 30 minutes? (filed 2026-11-27 02:14 AEST, clock-read, BEFORE any result)
Owner 27 Nov: "Go" (line 1 of PROMPT_ANTIGRAVITY_2026-11-27_intraday-edge-search_v1.md, run by Claude). Research, not advice.
Data (already paid): SPXW same-day calls / puts, every 5-point strike from the day's low - 10 to high + 10, cbbo-1m, 2 Jan 2024 - 31 Oct 2025
(`paper_bots/spx_quotes/<date>.parquet`; a row stamped T = the quote at T, usable at decisions >= T; quotes carried forward <= 3 min).
SPY 1-minute bars (`market_data/hf_spy_stock_1m.parquet`, start-stamped) for the target: price at decision t = close of the bar starting t-1.
Decisions every 5 minutes 09:45 - 15:30 New York. Per minute, from mid prices:
- S_syn = K + C_mid - P_mid at the strike where |C_mid - P_mid| is smallest (put-call parity, same-day expiry).
- F1 / F2: change over 5 / 15 min of the vol gauge V = (C_mid + P_mid at that strike) / S_syn / sqrt(minutes to 16:00 / 390).
- F3: skew level ln(P_mid at the strike nearest 0.995 x S_syn / C_mid at the strike nearest 1.005 x S_syn); F4: its 15-min change.
- F5: options moving first = 5-min % change of S_syn minus 5-min % change of SPY.
- F6: relative spread of the at-the-money call, (ask - bid) / mid, minus that day's median so far.
Target: SPY up or down over the next 15 and 30 minutes (from t to t + h).
Build = 2024; check = Jan - Oct 2025 (never used to choose anything). Each input alone: its sign (higher -> up or down) is chosen on the build
year, then AUC on the check period with that sign; also a 6-input logistic fitted on 2024. 14 lines (6 inputs x 2 horizons + 2 models).
Gate (owner's rule): check AUC >= 0.60, day-block bootstrap 95% interval above 0.50, >= 2/3 of check months above 0.50. Only a line that
passes goes to a money test on the real quotes (designed then, filed before it is run). Below the gate: report and close the line.

## RESULT, direction (2026-11-27 02:20 AEST, clock-read; `spx_option_quote_signals_v1.py`): ONE INPUT PASSES THE GATE
32,270 decisions, 461 days (252 build 2024 / 209 check 2025). Check-period AUC (sign from 2024):
- F3 skew level, next 30 min: **0.617 [0.599, 0.634], 10 / 10 months > 0.5 -> PASS**; next 15 min 0.584 [0.570, 0.598] (below 0.60). Build year 0.642 / 0.606.
- 6-input logistic: 30 min 0.618 (PASS, carried by F3); 15 min 0.585. All other inputs 0.496-0.518 (closed: vol-gauge changes, skew change,
  options-move-first, spread).
- Sign: higher skew (put 0.5% below priced high against the call 0.5% above) -> SPY more often UP over the next 30 min.
**Audit** (`spx_option_quote_audit_v1.py`, check year): quotes 1 min staler 0.609; target starting 1 min later 0.613; SPY past-15 / 30-min
reversal alone 0.487 / 0.496 (corr with F3 -0.09 / -0.10); F3 net of past 15 min 0.612; predicting the options' own S&P level 0.609;
interpolated exact +/-0.5% strikes 0.611; time of day alone 0.495; F3 minus its 2024 time-of-day mean 0.615; within every hour 0.58-0.71.
Day-level part: the day's first reading 0.572; corr(first F3, share of up 30-min windows that day) 0.49.

## MONEY TEST (filed 2026-11-27 02:20 AEST, clock-read, BEFORE it is run)
Check period only (Jan - Oct 2025); thresholds from 2024: CALL when F3 > its 2024 80th percentile, PUT when F3 < its 2024 20th percentile,
at the 5-minute decisions 09:45-15:30. Contract: the at-the-money strike (the parity strike) SPXW same-day option of that type. Buy at the
ASK of the quote stamped at the decision minute, sell at the BID 30 minutes later (15:55 at the latest). One position at a time; next
signal only after the exit. Two versions: M1 every signal; M2 at most 2 trades a day. 1 contract.
Control: for every trade, 200 random entries at the same decision minute on random OTHER check days, same option type, same 30-min hold.
Pass: mean % of premium > 0 at ask / bid AND above the control's 95th percentile, AND positive in >= 6 of 10 months. Reported also at mid,
by side (calls / puts), and without the best 3 trades. A pass goes to forward paper (a 6th paper book), never straight to money.

## MONEY TEST RESULT + LEAK FOUND (2026-11-27 02:25 AEST, clock-read)
As filed (`spx_skew_money_test_v1.py`): M1 1,520 trades +9.1% a trade ($+132k for 1 contract, 10/10 months); M2 408 trades +14.7%; both
"PASS". Execution audit (`spx_skew_money_audit_v1.py`): unchanged with fresh quotes only and entry 1-2 min later (2025 +13.7-14.8%; 2024 +18.6-19.6%).
**LOOK-AHEAD LEAK (found by Claude, 27 Nov):** the quote download kept strikes from the day's EVENTUAL low - 10 to high + 10. F3 uses strikes
0.5% (~35 points) from the price; when the price is within ~25 points of the day's eventual low (or high), the wanted strike is outside the
downloaded range and the nearest strike kept is closer to the money -> F3 reads high (low) exactly when the day's low (high) is already in,
i.e. the future. **The F3 pass, the audit and the money test above are INVALID.**
**Amendment (before the re-run):** F3' = ln(P_mid at the strike nearest S_syn - 10 / C_mid at the strike nearest S_syn + 10), strikes within
10 points, which are inside the downloaded range at every minute whatever the day does later (the range always covers low - 10 .. high + 10
and the price is always inside low .. high). Same gate, same money test (M2, fresh quotes, entry at t), thresholds from 2024.

## CORRECTED RESULT (2026-11-27 02:27 AEST, clock-read; `spx_skew_fixed_v2.py`): NO PASS - LINE CLOSED
F3' (leak-free strikes S-10..S-5 / S+5..S+10, available on 99.5% of decisions): check AUC 0.491 [0.480, 0.502] (15 min, 2/10 months) and
0.512 [0.501, 0.523] (30 min, 8/10 months): a coin flip. Money test M2 (fresh quotes, entry at t): 2024 +0.8% (500 trades), 2025 **-3.8%**
(395 trades, 41% winners) vs same-day random -1.3% / other-day random -2.8%.
The earlier F3 "pass" (AUC 0.617, +9% to +15% a trade) came entirely from the download range leak. Option-quote line closed: vol-gauge
changes, skew level and change, options-move-first, spread: none predicts the next 15 / 30 min. Not affected: the v3 book backtest and the
paper bots (they use the at-the-money strike, always inside the range).
LESSON: never let a download range chosen from the day's own high / low decide which strikes a feature can use.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
