# Pre-registration: mechanical small-cap "gap and go" (Warrior Trading style), 2016-2023 (20 Nov 2026, before any result)

Owner 20 Nov 2026: "I would like to try it", then "37 gb on train sure just make sure we not over storage".
A simplified, mechanical version of the momentum day-trading style Ross Cameron / Warrior Trading teaches (public
descriptions only). No orders; research only. Not a recommendation to trade.

## KNOWN BIAS, stated before running
The free dataset (HF syncster-data stocks/1m, ~12,000 tickers) appears to contain only CURRENTLY listed tickers: 8 of 9
delisted names checked (SIVB, FRC, SPRT, TWTR, HMNY, TUP, CEI, ATVI) are missing; BBBY is present but the ticker was reused
in 2025. Small-cap runners that later collapsed are therefore missing -> results are an UPPER BOUND. Also: prices are
probably split-adjusted (reverse splits make past prices look higher), there is no pre-market, no float and no news data.
Reading: a FAIL means the rule fails even on flattering data; a PASS means "not ruled out" only (next step = paper trading).

## Rule (fixed)
- Bars: regular session 09:30-16:00 ET; rows on or after 2024-01-01 dropped at load. Daily close = last bar's close.
- Qualifying day d for a stock: open price (09:30 bar open) between $2 and $20; gap = open / previous close - 1 >= 10%;
  RVOL = volume of the 09:30-09:34 bars / mean of the same five-bar volume over the previous 20 trading days >= 5
  (needs 20 prior days with an opening bar).
- Opening range = high (ORH) and low (ORL) of the 09:30-09:34 bars.
- Entry: the first bar from 09:35 to 10:29 whose high >= ORH + $0.01; entry price = max(ORH + 0.01, that bar's open).
- Stop = ORL. Target = entry + 2 x (entry - stop). From the entry bar on, exit at the stop or target, whichever the bar
  touches first; if a bar touches both, the stop counts (conservative); if neither by the 10:59 bar, exit at its close.
- Skip if entry - stop <= 0. Trade return = exit / entry - 1.
- Costs: 1.0% per round trip (primary), 2.0% stress (beside).

## Test (one shot, no variants after the result)
- Period 2016-01 .. 2023-12. Unit for the t-stat = trading day (mean of that day's trades), to handle many trades a day.
- PASS (upper-bound sense) only if all: (a) mean net (1% cost) per day > 0 with one-sided t >= 2.0; (b) > 0 in 2016-2019
  and in 2020-2023.
- Beside: trade-level mean, hit rate, average win / loss, share hitting target / stop / time exit; 2% cost; gross; by price
  band ($2-5, $5-10, $10-20); by gap size; a cash-account simulation (one trade a day = the first trigger of the day, full
  $2,000, 1% cost, compounding off) with yearly P&L; number of qualifying days and trades a year.
- No expected t: no published figure exists for this mechanical rule.

Scripts: `two_tier/ml/gapgo_scan.py` (per-ticker scan, file deleted after use), `two_tier/ml/gapgo_eval.py`. train2
`~/opt_lab/gapgo`.
