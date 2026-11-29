# Pre-registration: monthly sum-of-the-parts market forecast with lagged industry returns (20 Nov 2026, before any result)

Owner 20 Nov 2026: "All alproved" (driver 9, Rule 2). Claim being checked: Ellington, Pybis and Zheng (2026, IJFE): lagged
industry returns fail as direct predictors of next month's market excess return, but predict it out of sample when used
only for the short-run "repricing" part of a sum-of-the-parts forecast (2001-2024 mean OOS R2 +1.24% vs the historical mean,
38/40 industries significant). Their paper text was NOT found (web search 20 Nov), so this is OUR implementation in the
spirit of their description, on the standard Ferreira and Santa-Clara (2011) sum-of-the-parts (SOP) design.

## The key question we add
SOP WITHOUT industries already beats the historical mean in the literature. So the test is whether the INDUSTRY part adds
anything over plain SOP, not only whether SOP-with-industries beats the historical mean.

## Data (free, downloaded on train2 20 Nov)
- Market: Kenneth French F-F factors, monthly Mkt-RF + RF (CRSP value-weighted, month end). r = log(1 + Mkt), rf = log(1 + RF).
- Industries: French 49 industry portfolios, value-weighted monthly returns (-99.99 = missing).
- Valuation: Shiller `ie_data.xls` monthly P (monthly average price), D and E (trailing 12-month dividends and earnings).
- Sample from 1946-01; ends where Shiller E is available (about 2023); nothing after 2023-12 is used.

## Definitions
- dp_t = log(1 + D_t / (12 P_t)); ge_t = log(E_t / E_{t-1}).
- Realised repricing (multiple growth): gm_{t+1} = r_{t+1} - ge_{t+1} - dp_{t+1}.
- Information lag: anything built from Shiller D, E or P is used with a 3-month lag (earnings are reported late).
- Plain SOP forecast of month t+1's excess return, made at the end of month t:
  F_plain = mean(ge over the 240 months ending t-3) + dp_{t-3} - rf_{t+1}.
- Industry SOP for industry i: F_i = F_plain + a_i + b_i x ind_{i,t}, with (a_i, b_i) from an expanding OLS of gm_{s+1} on
  ind_{i,s} using every pair whose gm is observable at t (s + 1 <= t - 3); at least 120 pairs required.
- Historical mean (HM): expanding mean of excess log returns through month t.
- OOS R2 vs a benchmark = 1 - SSE(model) / SSE(benchmark). Clark-West test (nested), one-sided.

## Test (one shot, no variants after the result)
- Out-of-sample months: 1966-01 .. last available. Primary window: 2001-01 .. last available.
- PASS only if all, in the primary window: (a) the mean across the 49 industries of OOS R2 of F_i versus F_plain is > 0;
  (b) at least 25 of 49 industries have a Clark-West p < 0.10 versus F_plain; (c) the same mean is > 0 over 1966 .. last.
- Beside, not judged: OOS R2 vs HM for F_plain and for F_i (the paper's statistic); the equal-weight combination of the 49 F_i;
  a long-market / T-bill switch on the combination (excess > 0 -> market) vs buy-and-hold, mean and Sharpe.
- Power: ~270 months in the primary window; a monthly OOS R2 of ~1% is roughly t ~1.6 on its own, so the 49-industry count
  matters more than any one industry.

Script: `two_tier/ml/industry_sop_monthly.py`. Run on train2 (`~/opt_lab/sectors/monthly`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/industry_sop_monthly_2026-11-20.log)
**FAIL (bar c).** Sample ends 2023-06 (last Shiller E).
- Primary 2001-01..2023-06 (270 months): industries DO add over plain SOP: mean OOS R2 +0.87% vs plain, 39/49 positive,
  32/49 Clark-West p < 0.10; equal-weight combination +1.36% vs plain (CW p 0.021), +1.16% vs HM. Plain SOP itself was
  -0.21% vs HM here. So bars (a) and (b) pass, in line with the paper's 2001-2024 claim.
- Full 1966-05..2023-06 (686 months): mean vs plain -0.11% (20/48 positive) -> bar (c) fails. (Combination +0.47%, CW p 0.08.)
- Trading value: the market / T-bill switch on the combination did NOT beat buy-and-hold in 2001-2023 (Sharpe 0.38 vs 0.39;
  in the market 94% of months). Statistically real-looking in the recent window, economically nothing at monthly timing.
No variants.
