# Pre-registration: layer 1, overnight rise into monthly expiry Friday (19 Nov 2026, before any number)

Owner: "keep improving", layer 2 approved. Source: Baltussen, Terstegge & Whelan ("The Derivative Payoff Bias", AFA
2024 WP) as reported by Gemini (report 4 digest, `research/RESEARCH_2026-11-19_gemini-direction-signals-4_digest.md`):
S&P 500 rises from Thursday's close to the Friday opening settlement on monthly expiry days, +18.5 bp raw (t > 4.5;
24-hour equivalent +25.4 bp, t 4.65), 64% up, 225 expiries 2003-2021. The paper text was NOT read by us. Its other leg
(Friday open -> close down) is our E4 (failed 19 Nov); this test is the overnight leg only, which has not been tested.

**Power check (new rule).** At the paper's t 4.65 on 225 expiries, our 96 expiries (2016-2023) give an expected t of
about 4.65 x sqrt(96 / 225) = 3.0. One test, so the bar is t >= 2.0.

**Rule.** Expiry day = 3rd Friday of each month (the Thursday before if Friday is a holiday). Entry = SPY price at
15:55 on the trading day before the expiry day (close of the 15:54 bar); exit = SPY price at 09:35 on the expiry day
(close of the 09:34 bar; options can be traded then). Direction up. Data: SPY 1-minute bars 2016-2023 (2024 locked).

**Measure.** For every pair of consecutive full sessions: ret_bp = (price 09:35 day t / price 15:55 day t-1 - 1) x 1e4;
regression ret_bp = a + b * dir, dir = 1 on expiry pairs, 0 otherwise (the intercept removes SPY's normal overnight
drift); standard errors clustered by week.

**PASS (all five):** b > 0 with t >= 2.0; b > 0 in both halves (2016-2019, 2020-2023); b > 0 in at least 5 of 8 years;
b > 0 in 2022-2023 (after the paper's sample and after daily SPX expiries began); b >= 4 bp. FAIL otherwise; no variants.
Reported beside: quarterly (triple-witching) expiries only; 2022-2023 alone with its t.

**Layer 2 if it passes (approved; pre-registered separately before any option number):** buy the at-the-money call
expiring that Friday at Thursday 15:55, sell at Friday 09:35, calibrated costs, the agreed pass checks, compared with
buying the same call on every other Thursday.

## Amendment (19 Nov 2026, after the first run, data fix only)
First run (`ml/l1_expiry_overnight.log`, kept): b -16.4 bp, t -2.70, quarterly expiries -47.4 bp (t -5.4). Cause: SPY
bars are NOT dividend-adjusted and SPY's quarterly ex-dividend date is the 3rd Friday of Mar/Jun/Sep/Dec, so the
Thu 15:55 -> Fri 09:35 return on those nights includes the dividend drop (0.35-0.45% of price). This is a data error,
not a rule change. Fix: add the dividend back (amount / Thursday 15:55 price) on ex-dividend nights, amounts from
`market_data/hf_gemini/batch3/spy_dividends.csv` (SSGA, 2018-2023). The file has no 2016-2017 amounts, so the 8
ex-dividend nights of 2016-2017 are dropped (no other change). Rule, windows, pass bar unchanged; power now 88 expiries,
expected t about 2.9. The same artifact touches E2 / E3 of batch 3 (close-to-close returns over ex-dividend days); they
are re-run with the fix for information only (their verdicts stand: FAIL).

## Results after the data fix (`ml/l1_expiry_overnight_divfix.log`)
**VERDICT: FAIL.** b -1.7 bp (t -0.28); halves -3.0 / -0.7; 2022-23 -4.2; 4 of 8 years; up on 50% of expiry nights vs
56% on other nights; quarterly expiries -3.9 (t -0.3). With an expected t of about 2.9 if the paper's effect held, a
real effect of that size would very likely have shown: in our years (2016-2023) and at a tradable 09:35 exit, it is
absent. (Caveat: the paper measures to the 09:30 opening settlement; 09:35 may already include some of its reversal.)
Batch 3 re-run with dividends added back (`ml/l1_batch3_divfix.log`, information only): E2 t 1.72, E3 t 2.19, as before.
