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

---

## RESULT (26 Nov 2026 10:32 AEST, clock-read; `all_ta_when_working_v1.py`, check `all_ta_verify_v1.py` -> `optB_out_v1\all_ta_cells.csv.gz`, `all_ta_summary.json`, `all_ta_verify.json`)
720 indicators loaded, 648 with enough data: 7,776 cells (x 3 horizons x 4 gate settings).
- **Do the gates help in general?** Share of indicators whose gated hit rate beats their ungated one on 2020-23: 15 min G1 51% / G2 49% /
  G4 61%; 60 min 61% / 50% / **67%**; to the close 20% / 53% / 30%. The "recent record and trending day" gate helps most indicators over
  15-60 minutes, as it did for the trend state; it does not help to the close.
- **19 cells reached 0.58 with every test year positive.** Checked by whole days (bootstrap of days, and one vote per day): 12 keep a day-block
  interval above 0.50, but for most the one-vote-per-day hit rate is 0.49-0.55: their rate comes from many correlated calls on a few days
  (to the close, every call of a day ends at the same price). With 7,776 cells read, about this many passes are expected from luck alone.
- **The one that holds up on every check:** `L3c_WVp_1m_cA` (a bullish "wide-volume up" sequence on the 1-minute chart, active) on a
  trending day (G2), SPY up to the close: right **59.7%** in 2016-19 (OFF 54.7%) and **61.8%** in 2020-23 (OFF 45.7%), 4,280 calls on
  **242 days**, one vote per day **60.1%**, day-block interval [55.3, 68.3], ON minus OFF +14 / +25 / +15 / +13 points in 2020 / 21 / 22 /
  23. Same signal over the next 60 minutes: 55.5% then 58.6% (day vote 59.3%). This is most likely the known trend-day continuation
  (an up-trending day with buying volume keeps going into the close), seen through a volume pattern.
- Also stable but weaker by day vote: prior-day-high touch count on trending days (58.0% / 57.9%), the Dalton initial-balance extension
  up on trending days (56.3% / 60.2%, day vote 53%), daily swing labels on trending days (57.7% / 58.1%, day vote 54.5%).
**Reading.** No cell passes once the number of cells read is taken into account. One candidate stands out on every check (bullish volume
sequence on a trending day, to the close, ~60% on 242 days in both periods), and it agrees with an effect already known. It cannot be
confirmed on unseen price data (the 2024-26 minute data has been opened); it goes to the lean list as an input and, if the owner wants,
to forward paper.
