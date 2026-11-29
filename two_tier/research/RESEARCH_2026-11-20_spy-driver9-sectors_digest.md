# Digest: SPY direction driver 9 - sectors and industries (Gemini Deep Research, pasted by owner 20 Nov 2026)

Owner 20 Nov: "its also determined by the sectors, i.e semiconductor, financial, software" -> prompt added as driver 9.
Claim status is MINE.

## Headline
Sectors EXPLAIN SPY (IT ~35% of weight and ~41-46% of daily variance by weight x beta arithmetic; top 10 ~45-54%; average
stock-to-stock correlation near century lows, 0.09 in Oct 2026). SPY LEADS sector ETFs, not the reverse (Hasbrouck 2003:
SPY ~80% of its own price discovery, XLK ~10%); same-sector tick lead-lag fell from seconds (2000-05) to < 10 ms (2021-22).
Standalone sector ETFs (SMH, IGV, XLF, XLE, KRE), breadth (0 of 93 indicators survive costs), RSP/SPY, XLY/XLP, XLU/SPY:
no verified 1-day / 5-day SPY edge. Two channels survive in peer-reviewed out-of-sample tests, neither a simple sector signal.

## Key claims and my status
| Claim | Source (as given) | My status |
|---|---|---|
| IT 35.5% of weight; ~41-46% of daily variance; top 10 ~45-54% | iShares / S&P DJI snapshots + weight x beta identity | Arithmetic estimate on snapshots (includes 2024-25); explains only |
| SPY leads sector ETFs (SPY 80% of own discovery, XLK 9.8%) | Hasbrouck 2003 JF (Mar-May 2000) | Known paper; old but direction consistent with drivers 5/8 |
| Hong-Torous-Valkanov "industries lead markets": 14/34 sig. monthly 1946-2002; FAILS out of sample (direct regressions OOS R2 -0.54% 2001-2024, 0/40 sig.) | HTV 2007 JFE; Tse 2015; Ellington-Pybis-Zheng 2026 | HTV known; the 2026 paper not checked. Accept "direct version dead" |
| **Sum-of-the-parts industry repricing: monthly OOS R2 +1.24% (38/40 industries sig., 2001-2024), survives 25 bp costs, CER +2.4-3.0%/yr** | Ellington-Pybis-Zheng 2026 IJFE (1946-2024, includes 2024) | NOT checked; single recent paper; MONTHLY only. Candidate |
| **Industry + factor high-frequency ML: 15-min OOS R2 0.21% (IC ~0.046), net Sharpe 1.37, industries matter most at the 1-HOUR lag, daily lags ~0, strongest in high volatility (OOS 2004-2020)** | Aleti-Bollerslev-Siggaard 2025 Mgmt Sci | Plausible (Bollerslev); not checked. ~0.7 bp gross a 15-min bar: same cost wall as ours. Candidate only at 1 hour, high-vol gated |
| Supply-chain / customer momentum decayed after publication | Cohen-Frazzini 2008; Menzly-Ozbas 2010; 2018 replication | Cross-sectional; SECONDARY |
| 0 of 93 breadth / technical indicators survive risk + costs | Jacobsen et al. SSRN 2449344 | Accept |
| avgcor (average pairwise correlation) predicts monthly / quarterly equity premium, survives GWZ audit | Pollet-Wilson 2010; Goyal-Welch-Zafirov 2024 | Known; monthly+ only |
| Perfect-foresight business-cycle sector rotation beats market by <= 2.3%/yr; XLU/SPY long-short loses | Stangl et al. 2009; Gray 2014 | Accept |
| Bellwether earnings spillover +0.48 bp in 15 min, zero drift over next 7 h | Ogneva-Xia-Ye 2024 | Same as driver 3 |
| NVDA earnings episodes 2024-26 | media, N small | Anecdote only (includes 2024-26) |

## Testability on OUR data
- Rule 1 (1-hour sector-ETF ridge/LASSO, high-vol gated): needs 1-minute (or hourly) bars of the 11 sector ETFs + SMH for
  2016-2023. Not on disk; the HF dataset may have them (check on train2). Expected 1-3 bp net a trade, needs ~700-1,600
  trades: 2016-23 gated gives ~1,000-1,200 -> borderline. Caution: our 91-input 60-min direction rebuild (19 Nov) already
  FAILED at 60 min (inputs QQQ/IWM/TLT/HYG/GLD/VIXY, no sector ETFs), and its planted-signal check showed the 60-min pipeline
  recovers only 33-77% of a real signal.
- Rule 2 (SOP industry repricing): the verified version is MONTHLY. Replicable on free Kenneth French industry data
  1946-2023 (~900 out-of-sample months, enough for t ~2). A replication, not new discovery; a monthly timing signal
  (~12 switches a year), not short-term direction. The 5-day version is the report's own extrapolation (unverified).
