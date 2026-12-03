# Gemini Deep Research (Chinese), 3 Dec 2026: multi-timeframe momentum divergence and reversals. Condensed record with claim status

Owner paste, 3 Dec 2026 (broad prompt, any market). Numbers are Gemini's report of its sources: UNVERIFIED until checked.

## Main points
1. **Our result is the normal one.** A lower timeframe moving against the higher one is usually a pullback that resumes. Returns mean-revert from minutes to a few hours (deepest at about 15 minutes) and trend from hours to a year (Safari-Schmidhuber 2025; Baule et al. 2025). Goulding, Harvey, Mazzoleni 2023 (JFE, US stocks 1969-2018): when the 12-month trend is up and the 1-month move is down, the market resumes up in 61% of months; volatility and left skew rise in that state.
2. **Classic RSI / MACD divergence fails as a stand-alone signal** (Biondo et al. 2013, about 50% hit rate on four indices; Zatwarnicki et al. 2023, crypto; Marshall et al. 2008, 0 of 7,846 rules at 5 minutes). Bearish divergences in trending assets were followed by further gains. Consistent with ours.
3. **Conditions that DO precede a higher-timeframe turn (all unverified; markets differ from ours):**
   - (C1) Counter-direction realised semivariance: 20-day trend up, but the 5-minute downside semivariance over the last 5 days above its 80th percentile of 250 days -> next-day returns turn negative (Liu, Lu, Li, Wang 2023, 31 Chinese commodity futures; Sharpe 1.37 -> 1.78).
   - (C2) Overextension: continuation peaks at a trend t-statistic of about 1.0 and turns negative above about 1.74 (Schmidhuber 2021, 24 futures 1990-2020; Baz et al. 2015 response function peaking at 1.41).
   - (C3) Asymmetry: rebounds in a bear market with high volatility are the strong reversals (Daniel-Moskowitz 2016; Goulding et al.); short-term reversal pays more when VIX is high (Nagel 2012). Close to our working daily dip-buy.
   - (C4) Online change-point detection (Wood, Roberts, Zohren 2022).
   - (C5) Moves without news reverse, moves with news drift (Savor 2012); crowded high-turnover winners reverse first (Lee-Swaminathan 2000).
   - (C6) Dealer gamma; round-number take-profit clusters reverse, breaks of them run (Osler 2003, FX).
   - (C7) Index late-day momentum then reverses over the next 1-3 days (Baltussen et al. 2021, index futures); single stocks reverse in the last half hour.
4. Method warnings: higher-timeframe bars must be complete at decision time; pivot-based divergence must be traded after the confirming bar; multiple testing (deflated Sharpe, t > 3).

## Status against our work
| item | status |
|---|---|
| Lower vs higher timeframe divergence as reversal | tested 3 Dec (`PREREG_2026-12-03_timeframe-momentum-divergence_v1.md`): NO PASS, the opposite way, as the literature says |
| C1 semivariance x 20-day trend -> next day | untested; computable from our 1-minute bars; daily / next-day horizon |
| C2 overextension t-statistic -> next days | untested on SPY daily |
| C3 bear + high volatility rebound | close to the daily dip-buy (works); VIX-level split untested |
| C7 late-day index momentum reverses over 1-3 days | check round 3 of 26 Nov (intraday-momentum papers) before testing |
| C5 news vs no news | partly: R3 Fed window (no pass); needs a news calendar |
| C6 round numbers on SPY | untested |
