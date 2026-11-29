# Pre-registration: sector / industry returns RELATIVE to the market (20 Nov 2026, before any result)

Owner 20 Nov 2026: "Maybe switch?" then "Go": move from predicting SPY's direction to predicting which sectors beat SPY.
Basis: Moskowitz and Grinblatt (1999, JF), industry momentum: past winning industries keep beating the market, strongest at
the 1-month lag (sample ended 1995, so 1999 onward is out of sample for them). Driver 9 digest (20 Nov).

## Tests (four signals, one family; the bar is raised for four tries)
- R1a: French 49 industries (value-weighted, monthly). At each month end rank industries by their return over the last 12
  months (t-11..t); hold the top 5 equally weighted for the next month. Excess = top-5 return - market return (Mkt-RF+RF).
- R1b: same with the last 1 month (t) as the ranking signal.
- R2a: 9 original SPDR sector ETFs (XLB XLE XLF XLI XLK XLP XLU XLV XLY), daily dividend-adjusted closes. At each month end
  (last trading day) rank by the last 21 trading days' return MINUS SPY's; hold the top 3 equally weighted for the next
  month. Excess = top-3 return - SPY return.
- R2b: same with the last 5 trading days, rebalanced every 5 trading days, held 5 days.
All are continuation (momentum) bets, signs fixed in advance.

## Test (one shot each, no variants after the result)
- Period: R1a/R1b 1999-01 .. 2023-12 (300 months; out of sample for MG). R2a/R2b 1999-02 .. 2023-12.
- PRIMARY per signal: mean excess return, one-sided t (sd / sqrt(n), non-overlapping periods).
- PASS for a signal only if: (a) t >= 2.5 (about a 5% family-wise one-sided level for four tests); (b) mean excess > 0 in
  both halves (1999-2011, 2012-2023).
- Beside, not judged: 1963-1998 for R1 (largely inside MG's sample); top minus bottom (long-short); hit rate; costs at 2 bp
  per ETF side times measured turnover (R2) and 5 bp per side for industries (R1, not directly tradable); worst year.
- Expected (my prior, not a published figure for this exact design): industry momentum faded after 2000 (momentum crash
  2009). At +0.3%/month and sd ~3%/month over 300 months, t ~1.7; a PASS needs about +0.45%/month (R1) or about +0.35%/month
  (R2a, sd ~2.5%). R2b weekly: sd ~1.3%, ~1,250 periods, needs about +0.09%/week.

## Data (train2)
French `49_Industry_Portfolios.csv` and F-F factors (downloaded 20 Nov, ~/opt_lab/sectors/monthly); SPDR ETFs and SPY daily
adjusted closes from Yahoo's public chart endpoint (downloaded at run time, 1998-12 .. 2023-12; nothing after 2023 used).

Script: `two_tier/ml/sector_relative_test.py`. Run on train2 (`~/opt_lab/sectors`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/sector_relative_2026-11-20.log)
- **R1a 12-month industry momentum: PASS.** 1999-2023, 300 months: top-5 of 49 industries beat the market by +0.73%/month
  (sd 4.41%, t +2.85, hit 55.7%); 1999-2011 +1.01% (t 2.39), 2012-2023 +0.42% (t 1.57, weaker); net of 5 bp a side +0.70%;
  top minus bottom +1.00% (t 2.32); worst year 2023 -13.6%, best 2000 +44.9%. Beside 1963-1998: +0.66%/month (t 4.49).
- R1b 1-month industry momentum: FAIL (+0.35%/month, t 1.59; 2012-2023 +0.01%).
- R2a 21-day SPDR sector-vs-SPY momentum: FAIL (-0.15%/month, t -1.08).
- R2b 5-day SPDR sector-vs-SPY momentum: FAIL (-0.04%/week, t -0.97; top minus bottom -0.12%, t -2.02, i.e. weak reversal).
Caveats on R1a: French industries are not directly tradable; the recent half is weaker; tracking error ~15%/yr vs the market.
