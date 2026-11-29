# Every remaining technical indicator, used only when it is working (pre-registered sweep)

Filed 2026-11-26 10:26 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Can we try check the same thing for all other TA
remaining". Same idea as the trend and candle tests: a signal is used only when a past-only gate says it should be. Direction research
only. Research, not advice.

## Indicators
Every usable column of the minute matrix (`~/mm/out/full` + the wave-1b extras, same audited exclusions as OPT-1) in these families:
momentum (RSI / MACD / VWAP), volume flow (OBV / CMF / Weis), volume vs normal, contraction, volume sequences, swing structure, swing
levels, prior-day / opening-range / weekly-monthly / volume-profile levels, market profile, setups, microstructure, daily context; plus
SPY option order flow (12 inputs) and Bollinger bands computed here on completed 15-minute and 1-hour bars (20 bars: position in the band
and band width). Not included: candles (tested), clock columns, option-quote columns.

## Turning each indicator into a call
For each indicator and horizon: call = +1 / -1 by whether its value is above or below its 2016-2019 median, with the sign chosen on
2016-2019 (the side that was right more often there); 0 when missing. Horizons: next 15 minutes, next 60 minutes, to 15:55. Same 120,214
decision moments.

## Gates (past-only; cut points from 2016-2019)
- **Ungated:** every call.
- **G1 recent record:** share of the indicator's last 20 calls that were right, counting only outcomes known at the decision minute
  (15 / 60 min: calls at least 3 / 12 rows earlier; to the close: earlier days only); "on" = top third.
- **G2 trending day:** efficiency of SPY's path since 09:31 in its top third.
- **G4:** G1 and G2.

## Reading (fixed)
A cell (indicator x horizon x gate) is a **LEAD** only if, in 2020-2023: ON hit rate >= 0.58 with a day-block 95% interval above 0.50, at
least 1,000 ON calls, ON beats OFF with the difference interval above zero, ON beats OFF in 2016-19 and in each of 2020, 2021, 2022, 2023.
About 1,000 indicators x 3 horizons x 3 gates are read, so a lone pass at this bar is still checked against the count of tries before
anything else is done. Reported for every family: its best cell on 2020-23 among cells that are stable (ON beats OFF in both periods and in
at least 3 of 4 test years), and the share of the family's gated cells that beat their ungated version.
