# What determines SPY's direction: running scoreboard (owner 20 Nov 2026, "tackle 1 by 1")

Prompts: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md. One row per driver; updated as each report comes in.
"Explains" = moves with SPY at the same time. "Predicts" = known before, after costs, still alive after 2018.

| # | Driver | Explains | Predicts (after 2018, after costs) | Testable on our data? | Digest |
|---|---|---|---|---|---|
| 1 | Macro news and the Fed | Strong (CPI dominant since 2021; press conference > statement) | Weak. Release-second edge gone; pre-FOMC drift and even-week cycle faded. Left: pre-release overnight premium (~+9 bps, NFP/ISM/GDP) and post-FOMC reversals (intraday ~+18 bps, next day ~-31 bps) | Rule 1 t ~1.8 on 2018-23 if the effect held (needs pre-market for NFP/GDP; needs ordinary-overnight control). Rule 2 t ~1.3: forward only | RESEARCH_2026-11-20_spy-driver1-macro-fed_digest.md |
| 2 | Rates, dollar, credit | Strong, sign-unstable (stock-bond corr flipped positive after 2021; dollar = risk-off since GFC) | Almost none at 1m-5d: futures-cash leads ~4 ms; credit does NOT lead equities (equities lead credit 1-10 days); FOMC anomalies faded. Only monthly T-bill rate survives | Rule 1 (corr-gated rate shock, 1 day) is the report's own invention, prior 0 bp, ~400 trades 2016-23. Rule 2 unpowered. Our 364/91-input direction models already contained TLT/HYG/rates: IC 0.024 | RESEARCH_2026-11-20_spy-driver2-rates-dollar-credit_digest.md |
| 3 | Mega-cap earnings, concentration | Strong (top 10 ~40% of index; Mag 7 ~half of daily variance, estimate) | Weak. Leaders do not lead SPY; after-hours news priced by the open; drift gone. Left: pre-announcement PM earnings-cluster rally (+34 bps, 1999-2018, never tested after) | Rule 1 cheap on our data: 2019-23 ~60 trades, expected t ~2.0 at full effect, ~1.0 at half. Rule 2 = variant of our failed intraday-momentum test (D1): forward only | RESEARCH_2026-11-20_spy-driver3-megacap-earnings_digest.md |
| 4 | Mechanical flows | Strong (inelastic market, ~5x multiplier); governs volatility | Weak. LETF, index adds, OPEX, CTA short-term trend, buyback blackout: dead or unverified. Left: 60/40 rebalancing (-17 bps next day, 1997-2023; ours t 1.7-2.2) and expiring-delta unwind (17 bps, needs PAID data) | Nothing new: both rules offered are variants of our D3 (failed) and our 60/40 tests (seen). 60/40 already in forward record ~/fwd6040 | RESEARCH_2026-11-20_spy-driver4-mechanical-flows_digest.md |
| 5 | Overnight / global | Strong (ES = SPY from 1 min; overnight carries ~60% of the premium, old samples) | Weak. 2-3 am drift dead after costs and ~0 since 2021; Europe/Asia not shown to lead; GHLZ first-half-hour has negative OOS R2. Left: prior close -> 15:30 sign predicts last half hour (~2.7 bp/day gross, negative-gamma days only, to 2020) | No: our D1 and D3 (same rules, 2018-23) FAILED; forward only. Gap fill/continuation unsettled (our D5 gap fade failed) | RESEARCH_2026-11-20_spy-driver5-overnight_digest.md |
| 6 | Sentiment / positioning | Yes, same-period (surveys, bad-news share) | Weak, monthly+ only, contrarian (1-month OOS R2 ~1-2%; bootstrap: none significant). Nothing verified at 1m-1d; retail flow and COT ~null at 5 days; LLM news = single stocks, fading | No: every rule needs 15-30+ years for t = 2 | RESEARCH_2026-11-20_spy-driver6-sentiment_digest.md |
| 7 | Calendar | Weak (< 1% of daily variance) | Mostly dead/reversed in SPY (Monday, January, pre-FOMC, FOMC even weeks, Halloween, Santa). Left: mechanical settlement flows: 3rd-Friday a.m. settlement spike + reversal (+24 bp net, 2003-21) and settlement-adjusted month-end "dash for cash" reversal (+25-36 bp, 1995-2013) | Both borderline: Rule 1 2022-25 ~46 events, expected t ~1.5; Rule 2 2014-25 ~70 conditional trades, expected t ~1.9 | RESEARCH_2026-11-20_spy-driver7-calendar_digest.md |
| 8 | Order flow / microstructure | Strong (OFI ~65% of same-30-min variance; daily imbalance 28-33% same day) | Sliver: next-day R2 ~0.8%; book signals last milliseconds; ours IC 0.024 = ~0.3 bp vs 1-2 bp costs. Left: slow forced flows (EOD hedging, 0DTE unwind = paid data, 1-3 day sell-off reversal) | No: Rule 1 = gated variant of failed D3; Rule 2 (sell-off reversal) ~120-200 trades since 2016, expected t ~1.0 | RESEARCH_2026-11-20_spy-driver8-orderflow_digest.md |
| 9 | Sectors / industries (added by owner) | Strong (IT ~35% weight, ~41-46% of variance; top 10 ~45-54%) | SPY leads sector ETFs; standalone sector ETFs, breadth, RSP/SPY, XLY/XLP: no 1-5 day edge; direct HTV industry lead failed OOS. Left: 1-hour industry+factor ML in high vol (Aleti-Bollerslev-Siggaard, to 2020) and MONTHLY sum-of-the-parts industry repricing (OOS R2 1.24%, 2001-24) | Rule 1 needs sector-ETF intraday bars (check HF on train2), ~1,000 trades 2016-23, borderline; our 60-min rebuild already failed. Rule 2 monthly: replicable on free French industry data 1946-2023 | RESEARCH_2026-11-20_spy-driver9-sectors_digest.md |

## Tests run (20 Nov 2026, owner "get the points that can be tested started"; one shot each, logs two_tier/ml/spy_driver_tests_2026-11-20.log)
- Driver 1, pre-release overnight drift (NFP, GDP advance, ISM), 2018-06..2023: **FAIL narrowly**, +12.4 bp a release,
  t 1.96 vs bar 2.0 (expected 1.5-1.8); 2021-23 +21 bp (t 3.2), 2018-20 +2 bp. Best result so far; forward record only.
- Driver 3, afternoon earnings-cluster rally, 2019-2023: **FAIL**, +0.7 bp, t 0.06. Closed.
- Driver 1, AFTER the release (owner: "test A shd do after not befor"; follow the first reaction to the close),
  2018-06..2023: **FAIL**, +4.4 bp, t 0.63 (PREREG_2026-11-20_spy-postrelease-follow.md). Closed.
- Driver 1 pre-release drift, one-shot 2025-01..10 (owner "try for one time 2025"): **INCONSISTENT**, -25 bp a release
  (n 21, t -1.27). The near-miss of 2018-23 did not carry into 2025.
- Driver 2, correlation-gated rate shock -> next-day SPY (owner "rule1 check"), 2003-2023: **FAIL, wrong sign**, -7.9 bp,
  t -1.89 (n 1,212); likely plain next-day reversal after big days. Closed (PREREG_2026-11-20_spy-rate-shock-gated.md).
- Driver 9, 1-hour sector-ETF ridge, high-vol gated, 2017-2023: **FAIL narrowly**, +2.8 bp gross (t 1.83, hit 54%), +0.8 bp
  net of 2 bp; IC +0.027 like our own models (PREREG_2026-11-20_spy-sector-1h-ridge.md).
- Driver 9, monthly sum-of-the-parts with lagged industries (1966-2023): **FAIL** on the full-period bar, but 2001-2023
  shows industries adding +0.87% OOS R2 over plain SOP (32/49 significant), matching the paper; a market/T-bill switch on it
  did not beat buy-and-hold (Sharpe 0.38 vs 0.39) (PREREG_2026-11-20_industry-sop-monthly.md).

## Switched to sector RELATIVE to the market (owner "Maybe switch?" / "Go", 20 Nov)
- R1a 12-month industry momentum (top 5 of 49 French industries vs market, monthly), 1999-2023: **PASS**, +0.73%/month,
  t 2.85 (2012-23 +0.42%, t 1.57). First pass of the whole SPY programme. Not yet tradable (French industries).
- R1b 1-month industry momentum FAIL; R2a 21-day / R2b 5-day SPDR sector momentum vs SPY FAIL (PREREG_2026-11-20_sector-relative-momentum.md).
- Driver 7 C1 option-expiry Friday 2022-25: **FAIL** +4.4 bp (t 0.30); existed 2013-21 (+18.9 bp, t 1.85), faded.
- Driver 7 C2 month-end dash for cash 2014-25: **FAIL** +26 bp (t 0.97); 2020-25 ~0.
- R1a on new data 2024-01..2026-09: **INCONSISTENT** -0.84%/month (2024 -27%); tradable SPDR version 2000-23 **FAIL** (+0.08%, t 0.52).
  (PREREG_2026-11-20_calendar-and-momentum-checks.md)

## Programme verdict (20 Nov 2026)
16 pre-registered tests across 9 drivers and the relative switch: 1 pass (R1a industry momentum, 1999-2023), which then failed
on new data and as a tradable ETF rule. Effects that were real in their papers' samples (option-expiry spike, dash for cash,
pre-release drift) faded after publication. Recommendation: close SPY direction / sector work; keep only the existing
forward records.
