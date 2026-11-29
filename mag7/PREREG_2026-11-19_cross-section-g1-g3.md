# Pre-registration: option pricing across 178 stocks, G1-G3 (19 Nov 2026, before any of these numbers is computed)

Owner, 19 Nov 2026: "we should use buy or sell strategies at different time with different triggers, try that"; then
"Claude keep saying tried failed" (= run new tests). Sources: Goyal & Saretto (2009, JFE), Vasquez (2017, JFQA),
de Silva, Smith & So ("Losing is Optional"); agent digest `two_tier/research/RESEARCH_2026-11-19_8-option-hypotheses_digest.md`.

**Data.** `market_data/hf_gemini/raw/options_1m/<TICKER>_<year>.parquet` (1-minute last-trade bars, bar-start UTC),
universe `data/universe_200.csv` (178), earnings `data/earnings_broad.csv`. Train: entries 2021-10-01 .. 2023-06-30.
Validation 2023-07-01 .. 2023-12-28 run once, only for a test that passes train. 2024+ locked (not downloaded).
No stock bars are needed: the price is the option-implied forward F = K + C - P at the parity at-the-money strike K
(strike with smallest |C - P| among strikes with both legs traded) - split-proof for prices; returns of F across a
stock split are dropped (|daily log change| > 0.35).

**Common pieces.** "Price at 15:45" = last trade in 15:40-15:44 ET. Straddle at K: C + P. Implied vol of an expiry:
IV = (C + P) / (0.798 * F * sqrt(T)), T in years (calendar days / 365). Realised vol RV20: daily log changes of the
15:45 forward (nearest expiry with >= 7 days) over the previous 20 trading days, x sqrt(252), needs >= 15 changes.

## G1 / G2: weekly cross-section (layer 1 = does the trigger rank straddle returns; layer 2 = the switch trade)
Entry every Wednesday 15:45 (Tuesday if Wednesday is not a trading day). For each ticker: short expiry = the nearest
with 7-14 calendar days; long expiry = the nearest with 40-100 days. Ticker-week dropped if earnings (E per the run-up
rule) fall in [entry, short expiry], if either straddle is missing, or if the hold crosses a split.
- **G1 trigger** x1 = ln(RV20 / IV_short). Goyal-Saretto: high RV vs IV -> options cheap -> straddle buyers gain (b > 0).
- **G2 trigger** x2 = IV_long - IV_short. Vasquez: upward slope -> higher short-dated straddle returns (b > 0).
- **Outcome** R = straddle buyer's return, short expiry, entry 15:45 Wednesday -> 15:45 next Wednesday (last trade
  15:00-15:44 that day; if none, 09:30-15:44; if none, dropped and counted). Gross, last-trade prices.
- **Layer 1 PASS (each):** weekly Spearman rank correlation of x with R; mean over weeks > 0 with t >= 2.5 (2 tests);
  > 0 in both halves of the weeks by date.
- **Layer 2, run for a layer-1 pass, same script:** each week buy straddles on the top fifth of x and sell on the
  bottom fifth; per straddle net of costs: last +/- $0.02 a leg and $0.65 a leg each way (beside: +/- 5% of price).
  Sell side measured as a short straddle (the defined-risk version is a later step). PASS: mean net of the
  long-minus-short weekly average > 0 with t >= 2.0 over weeks, both halves > 0.
- **Power, stated now.** About 85 train weeks x ~100 usable stocks. With ~100 names, one week's rank correlation has
  SD about 0.10, so t 2.5 needs a mean correlation of about 0.027. Goyal-Saretto's decile spreads are large (reported
  as tens of % a month); a correlation of 0.05 gives expected t about 4.6, 0.03 about 2.8. The binding question is layer 2
  (single-stock costs), not layer 1.

## G3: sell the earnings straddle through the release
Events as in the run-up test (`kind == earnings`, after-close -> E = filing day; before-open -> E = previous trading day),
train E <= 2023-06-30. Entry E 15:45 at the parity at-the-money strike of the nearest expiry strictly after E+1 trading day
with <= 14 days. Exit E+1 at 10:00 (last trade 09:45-09:59; else 10:00-10:29; else dropped, counted).
- **Measure** r = seller's net return on the credit: sell at last - $0.02, buy back at last + $0.02, $0.65 a leg each way.
  Also a defined-risk iron fly: wings at the strikes nearest K +/- the straddle price, both legs traded at entry (beside).
- **PASS:** mean r > 0 with t >= 2.5 (clustered by week of E), both halves > 0. Beside: Mag 7, top 50, after-close vs
  before-open, implied move / last 8 realised moves.
- **Power.** ~900-1,200 events with both prices; per-event SD of a short earnings straddle about 60-80% of credit;
  de Silva et al. report option buyers lose ~5-9% around announcements -> expected t about 2.0-3.5. Borderline; run.

No variants after a FAIL. Results appended below, failures included.

## Results (run 19 Nov 2026, `ml/xs_build.py` -> `ml/xs_agg/`, `ml/xs_test.py`, `ml/xs_test.log`)
**G1 FAIL, G2 FAIL, G3 FAIL.**
- Power far below plan: 8,333 ticker-weeks had data, but 6,156 lacked a 7-14 day AND a 40-100 day straddle with both legs
  traded at 15:40-15:44 (the pre-registered drop rule applies to both tests). Left: 1,507 ticker-weeks, 80 tickers, and
  only 28 weeks with >= 20 names (planned ~85 weeks x ~100). Design cost: the long-expiry requirement was needed only for G2.
- G1 ln(RV/IV): mean weekly rank corr +0.036 (t 0.85), both halves > 0; gross straddle return by fifth (low..high RV/IV):
  -4.0% -8.9% -10.0% -4.3% +4.2% (right direction, Goyal-Saretto sign). Layer 1 FAIL -> layer 2 not run.
- G2 IV slope: +0.006 (t 0.16). FAIL.
- G3 earnings sell-through (E 15:45 -> E+1 ~10:00): 839 events, 155 tickers, median credit $442. Seller net -2.90%
  (t -1.61), median +9.7%, win 60%, SD 47%; gross +0.8% (earnings straddles about fairly priced 2021-23); 5% slippage
  -10.4%. Iron fly (wings +/- straddle) -$35.49 a fly (t -2.73). By year 2021 -14.5%, 2022 -1.1%, 2023 H1 -0.8%.
No variants on train. A G1-only version without the long-expiry filter would be a new design; it could be judged only
on unseen data (validation 2023-H2 ~26 weeks, expected t ~1.8 even at the observed correlation -> below 2.3), so not run.
