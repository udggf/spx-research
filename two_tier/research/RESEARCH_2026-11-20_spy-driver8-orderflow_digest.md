# Digest: SPY direction driver 8 - order flow and market microstructure (Gemini Deep Research, pasted by owner 20 Nov 2026)

Prompt: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md (driver 8). Claim status is MINE.

## Headline
Order flow EXPLAINS most short-term movement as it happens (order-flow imbalance ~65% of same-30-minute variance across 50
stocks; daily S&P 500 order imbalance 28-33% of same-day variance) but PREDICTS a sliver: next-day R2 from lagged imbalance
0.8% (1988-98); deep order-book signals last ~2 price changes (milliseconds on SPY); ES-SPY races last 5-15 microseconds
today. Our 15-minute IC +0.024 matches this "dead zone": ~0.3-0.4 bp gross a bar vs 1-2 bp costs; break-even would need
IC ~0.13. What survives non-colocated latency is slow, forced flow: end-of-day dealer / leveraged-ETF hedging, the 0DTE
SPXW hedge unwind (paid data), and 1-3 day reversals after forced sell-offs.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| OFI explains ~65% of same-30-min price change (50 stocks) | Cont-Kukanov-Stoikov 2014 | Known; explains only |
| Daily order imbalance: same-day R2 28-33%, next-day 0.8%; bottom-quintile sell-off days reverse next day (R2 ~10%) | Chordia-Roll-Subrahmanyam 2002 (1988-98) | Known paper; old sample |
| Deep-LOB predictive horizon ~2 price changes; SPY ~62 book events/s | Kolm-Turiel-Westray 2023; Shabashev 2026 | Plausible; not reachable at our latency |
| ES-SPY arbitrage 97 ms (2005) -> 7 ms (2011); races now 5-15 us | Budish-Cramton-Shim 2015; Aquilina-Budish-O'Neill 2022 | Known; same as drivers 2 and 5 |
| Tick rule mis-signs 25% of contracts in 1-min bars; BVC 36% | Andersen-Bondarenko 2015 | Plausible; matters for anyone signing flow from bars |
| VPIN has no directional content; its vol "prediction" is a classification artefact | Andersen-Bondarenko 2015 (contested by Easley et al.) | Accept for direction |
| 1-min cross-stock LASSO: OOS R2 +1.2 pt, net Sharpe 1.8, signals die within minutes (2005-12) | Chinco-Clark-Joseph-Ye 2019 JF | Known; single stocks, old |
| Isolated vs clustered trade imbalance, iso - nis-c 34.9%/yr gross (2017-20, 457 stocks, no costs) | Lu-Reinert-Cucuringu WP | Cross-sectional, needs ms TAQ (paid) |
| Last half hour from rest-of-day (Baltussen 2021): R2 3.3% SPX; faded unconditionally 2022-24 | Baltussen et al. JFE 2021; Risks 2024 (includes 2024) | **Ours D3 FAIL (2018-23)**; same as drivers 4/5 |
| 0DTE SPXW unwind 12.5-17.0 bp (Jul 2020-Jun 2023) | Amaya et al. | Needs PAID market-maker delta (same as driver 4) |
| 0DTE gamma regime: ~10 bp/hour momentum spread negative vs positive gamma | SSRN 4692190 (end date unclear) | UNCERTAIN; GEX layer-2 structure search (19 Nov) failed |
| 3rd-Friday SOQ +14 bp overnight spike reverting by noon (2019-21, Sharpe > 2) | unnamed secondary study | UNCERTAIN; driver 7 overlap (calendar) |

## Testability on OUR data
- Rule 1 (VIX-gated last-half-hour momentum, \|r_ROD\| >= 1 sd): a gated variant of our failed D3; forward only.
- Rule 2 (long SPY at the close after a high-volume sell-off day with a <= -0.5% last half hour, hold 1 day): not tested by
  us in this form, but our SPY intraday data start 2016 -> ~120-200 trades; at the report's planning effect (+8 bp, sd 95)
  the expected t is ~1.0, and it needs ~560-1,000 trades. Not runnable as pass/fail. Disclosed: today's rate-shock test
  (driver 2) lost -7.9 bp by continuing big-day moves, i.e. reversal showed up in seen 2003-23 data.
- Verdict: nothing new and powered.
