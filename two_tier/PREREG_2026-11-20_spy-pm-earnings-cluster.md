# Pre-registration: SPY rally before afternoon earnings clusters (20 Nov 2026, before any result)

Owner 20 Nov 2026: "get the points that can be tested started" (driver 3 of the SPY direction scoreboard,
research/RESEARCH_2026-11-20_spy-driver3-megacap-earnings_digest.md). Source effect: Chen, Cohen and Wang (2021 WP),
1999-2018: on the 3 days per earnings month (Jan, Apr, Jul, Oct) with the most prominent S&P 500 AFTER-CLOSE reports, the
market earned +34 bp close-to-close that day (t 4.0); morning clusters showed nothing; ~30 bp reversed over 3 days.
2019 onward is out of sample for the paper. We have never tested this rule.

## Data (all already on disk, nothing downloaded)
- SPY daily closes from `two_tier/ml/spy_stock_to2023.parquet` (16:00 close = close of the last regular-hours bar);
  dividends added back on ex-dates (`market_data/hf_gemini/batch3/spy_dividends.csv`, 2018-2023; 2016-17 ex-dates dropped).
- Earnings: `mag7/data/earnings_broad.csv`, 178 large US stocks, SEC 8-K item 2.02, kind = earnings, timing from the SEC
  acceptance time; report day = the ET date of acceptance (`accepted_et`).
- Prominence (our stated replacement for the paper's media counts): each stock's mean daily dollar volume
  (close x volume, `mag7/data/univ178_daily_2015_2023.parquet`) over the 63 trading days before the earnings month starts.
- Stated limits: the universe is our 178 stocks, not the full S&P 500; report dates are the actual filing dates (these firms
  announce dates weeks ahead, so they are known in advance, but this was not checked per report).

## Rule
- For each Jan / Apr / Jul / Oct and each trading day t in it: score(t) = sum of prominence of stocks reporting AFTER the
  close on t, divided by the universe total.
- The 3 highest-scoring days of the month (score > 0; ties: earlier day) are cluster days.
- Trade: long SPY from the 16:00 close of t-1 to the 16:00 close of t. 12 trades a year.
- Excess return = trade return minus the mean close-to-close return of all non-cluster trading days of the same year.

## Test (one shot, no variants after the result)
- Period: 2019-01-01 .. 2023-12-29 (60 trades).
- PRIMARY statistic: mean excess return, one-sided t (excess sd / sqrt(n)).
- PASS only if all: (a) t >= 2.0; (b) mean excess > 0 in 2019-2021 and in 2022-2023.
- Beside, not judged: 2016-2018 (inside the paper's sample); the morning-cluster placebo (same scoring on before-open
  reports, window close t-2 -> close t-1); the reversal close t -> close t+3; costs (~1-2 bp a trade).
- **Expected t at the paper's effect (+34 bp, sd ~132 bp, n 60): about 2.0; at half the effect about 1.0.**

Script: `two_tier/ml/spy_driver_tests.py` (test B). Run on train2 (`~/opt_lab/two_tier/ml`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/spy_driver_tests_2026-11-20.log)
**FAIL.** Mean excess +0.7 bp (n 60, sd 99.3), t +0.06; 2019-2021 +4.6 bp, 2022-2023 -5.1 bp. Inside the paper's sample
(2016-2018, our proxy) only +14.5 bp (t 1.02), so our dollar-volume proxy may not reproduce the paper's clusters well, but
out of sample there is nothing. Reversal t -> t+3 +26.7 bp (t 1.11, wrong sign for the paper's story). AM placebo +3.5 bp.
Closed; no variants.
