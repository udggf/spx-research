# Digest: SPY direction driver 4 - mechanical flows (Gemini Deep Research, pasted by owner 20 Nov 2026)

Prompt: D:\0dte\PROMPT_2026-11-20_gemini-spy-direction-drivers.md (driver 4). Claim status is MINE.

## Headline
Flows EXPLAIN a lot (inelastic market, ~5x price multiplier, Gabaix-Koijen) and govern VOLATILITY, but almost none
predict DIRECTION after costs since 2018: transparent flows (leveraged-ETF close rebalancing, index additions, OPEX
calendars) are front-run and decayed; vol-control and buyback-blackout timing are unverified; short-term CTA trend broke
around 2009 with no recovery. Consistent with our own finding that dealer gamma predicts size, not direction.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| Gamma predicts size; direction only via GEX x rest-of-day return in the last half hour (slope 6.46% on negative-gamma days, t 3.04, 1996-2020), 1-3 day reversal after | Baltussen-Da-Lammers-Martens 2021 JFE | Known paper. **We tested it (D3 in PREREG_2026-11-19_layer1-direction-batch.md, short-gamma last half hour): FAIL on 2018-23.** The report's Rule 2 (\|r\| >= 1%, VIX/MA proxy) is a gated variant: forward only |
| 60/40 rebalancing: -17 bps next day when stocks overweight; threshold t -3.11, calendar week 4 t -3.51 (1997-Mar 2023), Sharpe 1.11, strong in high VIX | Harvey-Mazzoleni-Melone 2023 | Paper checked in batch 3 (19 Nov). **We tested both on 2018-23: calendar week 4 t 1.7 (2022-23 t 2.4), threshold t 2.17 (7 of 8 years); layer 2 (options) FAIL.** The report's "dual-trigger" Rule 1 combines two signals we already saw: forward only. **Already recorded forward: train2 ~/fwd6040 (since 19 Nov).** |
| Expiring SPXW delta unwind: 17.0 bps (3:30-4:00) / 12.5 bps (3:45-4:00) high-minus-low, Jul 2020-Jun 2023 | Amaya-Garcia-Ares-Pearson-Vasquez 2026 WP | Not checked. Largest post-2018 effect quoted, but needs signed dealer (trade-capacity) data, which is PAID (owner: no paid data). Not actionable |
| 0DTE lowers intraday vol (dealers net long gamma), -61 bps annualised 10-min RV | Adams-Dim-Eraker-Fontaine-Ornthanalai-Vilkov | Plausible; explains only |
| Leveraged-ETF close rebalance impact decayed even as flow rose $35B -> $85B (2012-19) | Barbon-Beckmeyer-Buraschi-Moerke 2022 | Plausible; accept as dead for SPY |
| Short-term trend following broke ~2009, no recovery after 2018 | Kurth-Eisler-Rej-Bouchaud 2026 (includes 2024-25) | Not checked; plausible. Accept as dead at 1m-5d |
| S&P 500 addition effect 7.4% (1990s) -> 0.3% (2010s) | Greenwood-Sammon 2025 JF | Known; accept |
| Buyback blackout does not hurt returns (10b5-1 plans keep buying) | Bartolini-Kaplanian 2019 (secondary) | SECONDARY; accept as no edge |
| OPEX / quad-witching weeks negative, the week after positive (2016-26) | FinLab blog (includes 2024-26) | Blog; UNCERTAIN; driver 7 overlap |
| Vanna / charm drifts | vendor blogs | No evidence; ignore |

## Testability on OUR data
Nothing new to test on 2018-23: the two rules offered are variants of our D3 (failed) and our 60/40 tests (seen).
The best flow signal (60/40 rebalancing) is already in the forward record (`~/fwd6040`, R1/R2 lines); it needs years.
