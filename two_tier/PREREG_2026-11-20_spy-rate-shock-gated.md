# Pre-registration: correlation-gated Treasury rate shock -> next-day SPY (20 Nov 2026, before any result)

Owner 20 Nov 2026: "rule1 check" (driver 2, research/RESEARCH_2026-11-20_spy-driver2-rates-dollar-credit_digest.md).
The rule is Gemini's own construction, not a published finding; the literature prior is 0 bp (no verified 1-5 day lead from
rates to SPY). Never tested by us in this form (our ML models used TLT/rates inputs jointly; best IC 0.024).

## Data (downloaded on train2, free)
Daily dividend-adjusted closes of SPY and IEF (7-10 year Treasuries) from Yahoo's public chart endpoint, 2002-07 .. 2023-12.
2024-2025 are not used (2024-25 SPY lock spent; 2025 may be a later one-shot on the owner's word).

## Rule (exactly as in the report)
- r_SPY,t and r_IEF,t = daily log returns of adjusted closes.
- rho_t = Pearson correlation of r_SPY and r_IEF over days t-59..t; sigma_t = sd of r_IEF over t-59..t; z_t = r_IEF,t / sigma_t.
- Trade when |rho_t| >= 0.20 AND |z_t| >= 1.0: position = sign(rho_t) x sign(z_t) in SPY from the close of t to the close
  of t+1 (log return). Otherwise no trade.

## Test (one shot, no variants after the result)
- Period: 2003-01-01 .. 2023-12-29 (after a 60-day warm-up). Unit = trade (one per day).
- PRIMARY: mean signed next-day SPY return, one-sided t (sd / sqrt(n)).
- PASS only if all: (a) t >= 2.0; (b) mean > 0 in 2003-2012 and in 2013-2023.
- Beside, not judged: 2018-2023 alone; positive-rho vs negative-rho regimes; drift-neutral version (signed return minus
  sign x mean SPY daily return of that year); entry at the next open is NOT available from these data (closes only), so not
  run; net of 1.5 bp a trade; trade counts.
- Power: ~1,000+ trades, sd ~110 bp -> a PASS needs about +7 bp a trade. Expected t from the literature: ~0.

Script: `two_tier/ml/spy_rate_shock_test.py`. Run on train2 (`~/opt_lab/drivers`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/spy_rate_shock_2026-11-20.log)
**FAIL, and the wrong sign.** 1,212 trades 2003-2023: -7.9 bp a trade (sd 145.6), t -1.89; 2003-12 -8.6 bp, 2013-23 -7.3 bp;
2018-23 -14.0 bp (t -1.66); 2021-23 +5.9 bp (t 0.73); rho>0 regime -3.5 bp (n 136), rho<0 regime -8.4 bp (n 1,076);
drift-neutral identical. In the dominant rho<0 regime the rule CONTINUES SPY's same-day move on big bond days, so the
negative sign is most likely ordinary next-day SPY reversal on high-volatility days, not a rates signal. The mirror rule
(fade) is a variant after seeing this result: not allowed on 2003-2023; on 2025 alone (~60 trades) its expected t would be
~0.4, so no one-shot is worth it. Closed.
