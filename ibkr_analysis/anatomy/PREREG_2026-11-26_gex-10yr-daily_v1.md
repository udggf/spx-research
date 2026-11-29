# Does today's GEX finding hold over 10 years? SqueezeMetrics daily SPX GEX vs SPY's next move (plan fixed before results)

Filed 2026-11-26 21:38 AEST (clock-read: 11:37 UTC), BEFORE any result. Owner, 26 Nov 2026: "could we get gex data to continue test" ->
my suggestion: the free 10-year check first, the paid 2016-22 open interest (~US$8.30) only if this holds. Research, not advice.

## Hypotheses (from `PREREG_2026-11-26_spy-gex-intraday_v1.md`, one year, SPY strike-level GEX)
H1 direction: higher dealer GEX -> SPY more often UP over the next 60 minutes (read-half AUC 0.540 for the GEX level alone).
H2 movement: negative GEX -> larger moves (60-min absolute move x1.4-1.5, also within VIX terciles).

## Data
SqueezeMetrics daily `gex` (SPX, from open interest; `D:\0dte\market_data\hf_gemini\batch4\squeezemetrics_dix_gex.csv`, to 2026-01-14).
The value dated D is known only after D's close, so day D+1 uses the value dated D. SPY minutes: lockbox build 2016-01-04 .. 2025-10-31.
Decision grid as always (every 5th minute 10:00-15:00, full days). VIX previous close from `VIX_History.csv`.
**GEXN** = gex / median |gex| over the previous 252 values (scale-free; the level of SPX GEX has grown with the market).

## Reading (fixed; the sign is fixed by H1: higher GEXN -> up)
Per period 2016-19 / 2020-23 / 2024-25:
- **H1 holds** if the AUC of GEXN for "SPY up over the next 60 minutes" is >= 0.52 in all three periods AND the mean AUC within VIX
  terciles (VIX tercile cut-offs per period) is >= 0.51 in all three (so it is not just the VIX level, which we know leans the same way).
  Also reported: 15 min, to 15:55, open -> close (one per day), and a two-input logistic (VIX rank + GEXN) vs VIX rank alone (fit 2016-19,
  read 2020-23 and 2024-25).
- **H2 holds** if mean |60-min move| on GEX < 0 days / GEX > 0 days is >= 1.10 within each VIX tercile in all three periods.
- If H1 or H2 holds, the paid 2016-22 strike-level open interest (~US$8.30, needs the owner's yes) becomes worth buying.

---

## RESULT (26 Nov 2026 21:38 AEST, clock-read 11:38 UTC; train2 `~/mm/gex/gex_10yr_daily_v1.py` -> `optB_out_v1\gex_10yr_daily_v1.json`)
147,726 decisions, 2,454 days. corr(GEXN, previous VIX) = -0.43.
**H1 (direction) does NOT hold.** AUC of the daily GEX level for SPY up over the next 60 min: 0.504 / 0.507 / 0.503 (2016-19 / 2020-23 /
2024-25); within VIX terciles mean 0.498 / 0.509 / 0.511. 15 min 0.505-0.506; to 15:55 0.498-0.501; open -> close 0.500 / 0.489 / 0.478.
VIX rank + GEXN vs VIX rank alone: 60 min 0.508 vs 0.510 (2020-23), 0.510 vs 0.510 (2024-25); to the close 0.506 vs 0.508, 0.538 vs 0.521.
The one-year strike-level result (0.540) does not show up in ten years of the daily SPX number.
**H2 (movement) holds where it can be measured, but fails the rule as written.** Negative-GEX days have much bigger 60-min moves:
x2.59 / x2.19 / x4.09 overall; within the top VIX tercile x1.66 / x1.68 / x2.99; in 2020-23 all three terciles x1.35 / x1.23 / x1.68.
The rule needed every VIX tercile in every period, but the daily SPX GEX was negative on only 7.9% (2016-19) and 2.2% (2024-25) of
moments, all of them in high-VIX regimes, so the low / middle terciles have too few negative days to measure (n/a).
**Reading.** Daily GEX says nothing about direction; negative GEX marks bigger moves beyond what VIX alone says, which is the size /
volatility use, not the direction use. Paid 2016-22 strike-level open interest (~US$8.30): not justified for direction by this result.
