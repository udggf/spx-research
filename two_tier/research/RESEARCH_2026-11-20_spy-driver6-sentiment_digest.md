# Digest: SPY direction driver 6 - sentiment and positioning (Claude deep-research workflow, 20 Nov 2026)

Run: workflow wf_1ae6ecb4-323 (22 sources fetched, 25 claims verified by 3-vote adversarial check, 20 confirmed, 5 killed).
Raw result: RESEARCH_2026-11-20_spy-driver6-sentiment_claude-deepresearch.json (same folder).

## Headline
Sentiment mostly EXPLAINS same-period moves. It PREDICTS only weakly, only at monthly or longer horizons, and always
contrarian (high sentiment -> lower returns). At 1 minute, 15 minutes, 1 hour and 1 day there is NO verified study that
predicts SPY/index direction from sentiment; at 5 days the evidence is null or near-null. Nothing verified covers SPY
direction after 2022, so "still predicts after 2018" is unproven for every measure, and the post-2018 evidence that exists
points to decay.

## Confirmed claims
| Claim | Source | Note for us |
|---|---|---|
| Composite indices (Baker-Wurgler, PLS, manager sentiment): 1-month OOS R2 ~1-2%; BW ~-80 bp/month per SD (t -3.1, 1998-2022); a 10,000-draw bootstrap finds NO measure with 1-month predictability (1980-2022) | Kazemi 2025 JMP; Huang-Jiang-Tu-Zhou RFS 2015; Jiang et al. JFE 2019 | Monthly, ~12 trades a year: t = 2 needs 17-33 years. BW published with long lag |
| AAII / Michigan / Conference Board explain same-month returns, predict ~nothing (AAII 1-month beta -0.000, t -0.02) | Kazemi; Jiang et al. | Dead for direction |
| Manager-sentiment (text tone of calls/filings) -126 bp next month per SD, OOS R2 8.4% (2003-2014) but only 1.8% in a longer window | Jiang-Lee-Martin-Zhou JFE 2019; Kazemi | Fragile (2008-09 dominated) |
| Aggregate retail order flow does NOT predict the market or SPY 1-12 weeks ahead (2010-2015); stock-level signal halved after 2016 | Boehmer-Jones-Zhang JF 2021; Ardia et al. 2025 | Dead for SPY |
| Robinhood herding stocks -4.7% over 20 days (single stocks); crowd timing did fine 2018-20 | Barber-Huang-Odean-Schwarz JF 2022; Welch JF 2022 | Single-stock; data feed gone |
| LLM-scored firm news: ~34 bp/day long-short before costs (Oct 2021-May 2024), unprofitable at 20 bp round trip, Sharpe 6.5 -> 1.2 by 2024 | Lopez-Lira and Tang | Cross-sectional stocks, not SPY direction; fading |
| LLM-scored WSJ headlines: good-news share predicts S&P 500 1-6 months (+0.53%/SD, OOS R2 1.17%, 1996-2022); bad-news share only explains | Chen et al. (arXiv) | Monthly; model-dependent (fails with DeepSeek-R1) |
| CFTC COT positioning: <= ~1.9% 1-week OOS R2 (2013-14, 104 weeks), ~none at 1 month; in-sample direction claims refuted 0-3 | Smales 2016 | Weak; sign unsettled |
| VIX term structure predicts VOLATILITY-product returns (variance swaps, VIX futures, straddles), not SPY direction | (vol term-structure literature) | Consistent with our size-not-direction finding |

## No verified evidence at all
Put/call ratios, fund-manager surveys (BofA FMS), any sentiment signal at 1 minute / 15 minutes / 1 hour, VIX backwardation
as a SPY direction filter.

## Testability on OUR data
- Rule 1 offered (weekly COT extremes, 5-day hold): ~280-400 signal weeks needed for t = 2 (~15-20 years); sign itself
  unsettled. 2018-23 gives ~120 signal weeks: expected t well below 2 -> not runnable as a pass/fail test.
- Rule 2 (monthly BW/PLS contrarian): 200-400 months needed; impossible on our window.
- Untested candidate (not verified): VIX/VIX3M backwardation as a 1-5 day direction filter; needs ~1,900 in-state days at a
  5 bp/day effect. Our predictability map already found VIX predicts SIZE strongly, direction ~nil.
- Verdict: driver 6 offers nothing testable with power on our data.
