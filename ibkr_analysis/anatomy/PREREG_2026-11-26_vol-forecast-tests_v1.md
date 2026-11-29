# Two tests with a volatility forecast: the dip-buy option selector (v3) and same-day "forecast against implied" (pre-registered)

Filed 2026-11-26 08:38 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Go test those 2 ... don't we previously also have
volatility correlation 0.41, use that to help, was that layer 1-9 research". Research, not advice.

**What the owner remembers (checked):** move SIZE is predictable. VIX against the next day's absolute move: rank correlation 0.43
(predictability map, 19 Nov, 2018-23; RV5 0.37). Layers 1-9: whether the next hour's range is above the usual size, AUC 0.81 for all
layers together, 0.76 for layer 1's volatility inputs (`DIAG_2026-11-23_layer-by-layer_v1.md`). Direction was never predictable.
Both tests below use size only.

## Test 1: option selector v3, the dip-buy, with forecast move size and forecast volatility change
Everything as selector v2 (`PREREG_2026-11-26_option-selector_v1.md`: candidates, repricing, three selectors, real-quote pricing,
calibration factor chosen on 2014-19 from BASE only, read on 2020-25 only) except the scenarios:
- **Size model (fit on every trading day 1994-2013):** the absolute SPY return over the next 5 trading days, regressed (least squares on
  logs) on log VIX, log RV5, log RV20 (realised volatility of the last 5 / 20 days) and the 1-day absolute return. sigma_hat(t) = its fit.
- **Volatility-change model (same days):** log(VIX 5 days later / VIX today) on log(VIX / its 252-day mean), log VIX, RV5 / VIX.
- **Scenarios for a trade:** each past trade of the same trigger (1994-2013) gives z = its return / sigma_hat at its own entry, and its
  volatility residual (actual minus fitted change). Scenario return = z x sigma_hat(today); scenario VIX ratio = exp(fitted change today +
  residual). So each trade's outcomes are centred on today's forecast size and today's forecast volatility drop.
- Forecast quality reported first (on 2014-25: correlation of sigma_hat with the realised 5-day absolute move; of the fitted VIX change
  with the realised one).
- **Reading on 2020-2025 only**, as v2: a selector BEATS today's contracts only if the paired difference is > 0 with a 98.33% bound > 0,
  > 0 in 2020-22 and 2023-25, and > 0 without the 2 best.

## Test 2: same-day options, forecast volatility against implied volatility
Rows as in the full Greek check (`PREREG_2026-11-26_greek-edge-0dte_v1.md`, Part 1: 2016-23, stamps 10:00 / 12:00 / 14:00 / 15:00, ATM
straddle, Y1 hedged at mid, Y2 long straddle crossed, Y3 short $2 iron butterfly crossed).
- **Forecast (fit on 2016-19):** the realised volatility from t to 15:55 (from 1-minute SPY returns, annualised), regressed on logs of:
  the previous session's realised volatility, realised volatility since the open, of the last 30 minutes, prior VIX close, prior VIX9D close;
  plus the prior day's dealer-gamma z-score, Fed day, Monday, Friday and the stamp (the layer-1 style volatility inputs).
- **Signal:** E = log(forecast / implied volatility at t). High E = the option is cheap against the forecast movement.
- Forecast quality reported: on 2020-23, correlation with the realised volatility of the forecast AND of the implied volatility alone
  (does the forecast know anything the option price does not?).
- **Reading on 2020-2023 only:** LONG LEAD if the top fifth of E passes, for Y2 (long straddle crossed): mean > 0, one-sided 95% day
  bootstrap bound > 0, > 0 in 2020-21 and 2022-23, > 0 without the 2 best days. SHORT LEAD if the bottom fifth passes the same for Y3.

## Count of tries
Test 1: 3 selector cells (one calibration factor). Test 2: 2 leads. All reported.

---

## RESULTS (26 Nov 2026 08:38-08:39 AEST, clock-read)

### Test 2, same-day (`vol_forecast_0dte_v1.py` -> `optB_out_v1\greek_edge\vol_forecast_0dte.log`): NO LEAD; THE OPTION PRICE IS THE BETTER FORECAST
- Forecast of the rest-of-day volatility against what happened, 2020-23 (logs): **0.897**. Implied volatility alone: **0.923**. The option
  price already forecasts the day's movement better than the layer-1 style inputs do. What the forecast adds beyond the option price: 0.263.
- Realised / implied volatility: **0.81 on average**; by fifth of E (forecast minus implied): 0.73, 0.78, 0.82, 0.84, 0.87. Even the
  "cheapest" fifth moved less than its option price implied.
- LONG (top fifth, long straddle crossed): -6.8% (bound -12.3). SHORT (bottom fifth, $2 iron butterfly crossed): -19.6%. Neither passes.

### Test 1, dip-buy selector v3 (`option_selector_v3.py` -> `optB_out_v1\option_selector\option_selector_v3_*`): NONE BEATS TODAY'S CONTRACTS
- Size model on 2014-25: correlation with the realised 5-day move **0.472**, VIX alone **0.475** (the owner's "0.41-0.43": move size is
  predictable, and VIX already carries it). Fitted VIX change against the realised: 0.251.
- Calibration on 2014-19 (BASE only, realised +7.1%): forecast -48.4 / -31.0 / **-3.1 (a = 0.75)** / +39.7.

| 2020-2025 (56 trades) | Return | Winners | mean / sd (halves) | Picks | vs BASE |
|---|---|---|---|---|---|
| BASE (today) | **+44.5%** | 71% | 0.47 (0.42 / 0.60) | delta 0.44, 7 days | - |
| SEL-EV | +32.4% | 70% | 0.30 | delta 0.74, 7 days | -12.1 (bound -27.8) |
| SEL-SR | +15.9% | 86% | **0.57 (0.52 / 0.64)** | delta 0.89, 32 days | -28.5 |
| SEL-EV+S | +23.8% | 66% | 0.20 | spreads 75% | -20.7 |
- No selector BEATS. **SEL-SR is "steadier" by the fixed definition** (higher mean / sd in both halves): deep in-the-money 1-month
  calls, 86% winners, +15.9% a trade. To earn what BASE earns it would need about 2.8 times the premium per trade (fear trades at about
  40% of the account instead of 15%), which is inside the owner's 50% ceiling but a different risk. Reported, no verdict.

**Reading for both.** Move size is predictable, but the option market prices it at least as well as our forecasts do, so a forecast of
size cannot find cheap options, same-day or multi-day. The per-trade selector, now with the best size and volatility forecasts on hand,
still does not beat today's contracts on return. Its only distinct output is a steadier, lower-return choice (deep ITM, 1 month).
