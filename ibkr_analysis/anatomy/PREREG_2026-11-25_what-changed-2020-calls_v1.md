# What changed around 2020 for call buyers, and can a measure known at the time tell the periods apart?
Written 25 Nov 2026 10:10 AEST (clock-read), BEFORE any number below was computed. Owner: "Yes" to "look into what changed around
2020; start with how far SPY actually moves against what options price, year by year".

## Background (known before writing)
- Daily dip-buy calls (Parts AH, AN; SPY EOD option quotes): lose in 2014-19, win in 2020-25.
- The owner's reversal rule as 0DTE calls (`PREREG_2026-11-25_reversal-0dte-quotes_v1.md`): lose in 2016-19, win in 2020-23, in
  every subset.

## Part A - descriptive, by year (no verdict)
1. **Same day (0DTE quotes 2016-2023, `rev0_mm\`):**
   - the ATM straddle mid at the quote stamped 10:00;
   - SPY's absolute move from the 10:00 minute close to 15:55;
   - the ratio of the yearly means (realised / priced);
   - the mean net return of the ATM call bought at the 10:00 ask and sold at the 15:55 bid.
2. **Daily (1994-2026):**
   - the yearly mean of RV20 (20-day close-to-close volatility of SPY's dividend-adjusted close, annualised, %);
   - the yearly mean of the VIX close;
   - the yearly mean of their ratio.
3. **Dip-buy calls (Part AN trades, lines "v1.1 | all" and "v1.2 | all", both contracts):**
   - the mean SPY move from signal close to exit close;
   - the mean premium at the ask as % of spot;
   - their ratio, by year.

## Part B - test (fixed now)
**Measure, known at the signal close:** M = RV20 / VIX close, both at the signal day's close.
- **Cut:** the median of M over every trading day 1994-01-03 .. 2013-12-31. This is a period before any option data used here, so the cut is not fitted to the test samples.
- **"Cheap" signals:** M >= cut (recent movement is large compared with what options charge). **"Dear":** M < cut.

**Samples, five cells:**
- dip-buy calls v1.1 and v1.2, at 1.00 x >= 7 d and 0.99 x >= 21 d (Part AN trades, 2014-2025; halves 2014-19 / 2020-25);
- the owner's reversal calls, R_main ATM E1, calls only (Part 1 trades 2016-2023; halves 2016-19 / 2020-23). Each trade takes M of its signal day's PREVIOUS close, because an intraday signal cannot know that day's close.

**Reading, fixed now:**
- In a cell, the measure SEPARATES if the cheap group's mean call return is above the dear group's in BOTH halves.
- **CONFIRMED** only if it separates in at least 4 of the 5 cells AND the cheap group's mean is above 0 in both halves in at least 3 of the 5 cells.
- Group sizes are reported for every cell; a group of fewer than 8 trades in a half counts as not separating there.
- Also reported (no verdict): the share of signals that are "cheap", by year.

Everything is on used data. A CONFIRMED result would be a candidate for forward paper, not a trading rule.

## RESULT (25 Nov 2026 ~10:25 AEST; `what_changed_2020_v1.py` -> `optB_out_v1\what_changed_2020_run.log`, `what_changed_2020_result_v1.json`): NOT CONFIRMED (separates in 0 of 5 cells)
- **Cut** = 0.769 (median RV20 / VIX, 1994-2013).
- **A2, daily:** options did NOT get cheaper after 2020. RV20 / VIX by year: 2014-19 between 0.61 and 0.86, 2020-25 between 0.64 and 0.93. There is no break at 2020; 2017 (0.61) and 2021 (0.64) are the dearest years.
- **A1, same day:** the ATM 0DTE straddle at 10:00 priced more than SPY then moved in 7 of 8 years (realised / priced 0.70-0.96, 2018 1.11). An ATM call bought at 10:00 and held to 15:55 lost money in EVERY year, 2016-2023 (-1.9% to -21.5%). Nothing changed in 2020 for plain same-day calls.
- **A3, dip-buy calls:** the premium stays about 0.8-1.0% of spot every year (1.4% in 2020). What moves the call result is the size of the SPY bounce itself:
  - winning years have bounces of +0.7% to +1.25% (2017, 2021, 2023-25);
  - losing years have a flat or negative average bounce (2014 +0.07%, 2016, 2018 -1.0% to -1.9%, 2022 -2.3% to -5.1%), each pulled down by one or two large losers.
- **B:** cheap vs dear (RV20 / VIX at the signal) separates in 0 of 5 cells. For v1.1 the cheap signals were better in 2014-19 and much worse in 2020-25; for the reversal calls the dear group was better in 2020-23.
- **Reading:**
  - No measure of option price explains the 2020 split.
  - Dip-buy calls simply amplify the share trade's year-to-year luck: a premium of about 0.9% of spot needs a bounce of about that size, while the dip-buy's average bounce is about 0.7%. So calls win in years with bigger bounces and few large losers, and lose otherwise.
  - Same-day calls lose in every year: the option is priced above the move.
