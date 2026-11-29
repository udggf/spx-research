# Gemini report 3 digest: multi-day SPY direction signals for 0-5 DTE option buyers (pasted by the owner, 19 Nov 2026)

This run answered the widened prompt (0-5 days to expiry, holds up to 5 days). Status: Gemini's labels kept; **checked by
us** only where stated.

| Rank | Signal | Gemini's claim | Our status / view |
|---|---|---|---|
| 1 | 60/40 rebalancing (Harvey, Mazzoleni & Melone, NBER w33554): Threshold + Calendar x week4, quarter-ends strongest, pressure builds to day 4 | Equity-only slopes -0.3302 (SE 0.1062) and -0.2667 (SE 0.0758), about 16-17 bp per SD next day, 1997-2023; quarter-end slopes -0.5845 / -0.3400 | **CHECKED in the paper text (Table 3, Table 2 Panel B): numbers match.** Our batch 3 test (E2 / E3) is consistent with them but underpowered (see below). Quarter-end-only, tail-only and 2-4 day holds are variants: not testable on 2016-2023 after the fail. |
| 2 | 0DTE upside variance risk premium (Almeida, Freire & Hizmeri) | Survives after May 2022, R2 0.4-0.9% | Skip (needs quotes; says options are overpriced). |
| 3 | Fed press-conference reversal (Narain & Sangani) | corr -0.48 after Mar 2022 | Tested 19 Nov (E1): +22.6 bp, t 1.40, 30 meetings. |
| 4 | Pre-NFP / ISM / GDP overnight drift (Hu, Pan, Wang & Zhu) | +7 bp (t 2.3) 2012-2018; 2020+ unknown | Skip: overnight, small, before event option prices. |
| 5 | VIX term structure (VIX/VIX3M, VIX9D/VIX) | Predicts spread of outcomes, not direction | Not a direction signal; possible size filter. |
| 6 | RSI(2) < 10 above 200-day average, 2-4 day hold | Practitioner win rates 70-81%; Harvey Table D.10: 5-day reversal 1.1 bp per SD, not significant after rebalancing control | Skip as a separate test (subsumed by rebalancing); buys after drops at high IV. |
| 7 | Expiry Friday -> Monday call-roll pressure (NFA 2025) | Non-expiring calls -0.43% Fri->Mon, to Aug 2023 | Not a direction signal; **use as a layer-2 rule: avoid holding long 2-5 day calls over expiry Fri -> Mon.** |
| 8 | Month-end liquidity (Etula et al. "Dash for Cash") | 2-4 bp a day | Skip (below hurdle; overlaps rebalancing). |
| 9 | Index IV spread / SKEW / VVIX | No 2020+ replication; Almeida finds no skew predictability | Skip. |
| 10 | LETF / dealer-gamma end-of-day reversal | Decayed by 2019; needs signed flow | Skip. |
| Dead | Overnight drift (NY Fed 2026: about zero since 2021), FOMC even weeks, index inclusion, SqueezeMetrics DIX/GEX, volatility-managed timing | | Do not test. |

Other claims (not checked by us): Martin & Nagel 2022 and Goyal, Welch & Zafirov 2024 on in-sample predictability that
fails out of sample; Coval & Shumway about -3% a week on zero-beta index straddles; VIX1D history starts May 2022.

## What we take from it
- No new direction family beyond what batch 3 already covered; the 60/40 rebalancing family is the best-supported
  multi-day lead in the literature and in our own data.
- **Power lesson:** at the paper's own effect, 8 years of data give an expected t of about 1.7 (Threshold) to 2.0
  (Calendar x week4): 3.1 and 3.5 over 25.5 years, times sqrt(8 / 25.5). The batch 3 bar of t 2.5 was out of reach even
  if the effect is exactly as published. Our results (t 2.17 and 1.70, both right-signed, size close to the paper's) are
  what a real effect of that size would produce. Future pre-registrations must include an expected-t check before the run.
