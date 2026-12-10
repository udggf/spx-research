# Gemini Deep Research, 3 Dec 2026: what predicts short-term reversal vs continuation on SPY / SPX (1-15 min). Condensed record with claim status

Source: the owner pasted the full report into the session on 3 Dec 2026 (prompt `PROMPT_2026-12-03_gemini-deepresearch-short-timeframe-reversal-features_v1.md`). This file keeps its substance and our status for each claim. **Every number below is Gemini's report of a source and is UNVERIFIED until checked against the paper.** Several cited papers are dated 2025-2026 and could not yet be checked; treat them with extra care.

## Main claims
1. Bar shape and oscillators cannot tell a liquidity shock (reverts) from an information shock (continues), nor see whether option dealers dampen or amplify the push. Consistent with ours (36 checks at chance; R1, R2 reversal scorecards NO PASS; N6's best and worst trades look alike at entry).
2. Three mechanisms separate snap-back from continuation: catalyst origin (no-news and scheduled-macro jumps revert over 15-60 min; unscheduled headlines continue); dealer gamma (positive dampens, negative amplifies); cross-asset / flow confirmation (a real repricing moves QQQ, IWM, sectors and option flow together; an isolated push does not).
3. Unconditional intraday autocorrelation is negative from 1 to 60 minutes, deepest at 15 minutes (Baule, Schlie, Zhou 2025): reversal is the default, continuation needs a state.
4. Recommended use: a meta-label veto / exit filter around the existing continuation entries, not a standalone reversal trader. Multiple-testing bar t >= 3.0 (Harvey, Liu, Zhu 2016); session-clustered errors; purged CV; deflated Sharpe.

## Top five to test first (Gemini's ranking; all from data we hold)
| # | Feature | Claimed evidence | Our status |
|---|---|---|---|
| 1 | Jump / drift-burst statistic (periodicity-filtered, Lee-Mykland; Christensen-Oomen-Reno) x scheduled-macro flags (FOMC 13:55-15:20, CPI / NFP 8:30 then the open, ISM 10:00) | Xiao, Yin, Zhao 2020 (205 ETFs): no-news and scheduled jumps revert, unscheduled continue; Bondarenko-Muravyev 2023 post-FOMC reversal | Untested. Our worst N6 trades include Fed days (4 May 2022, 15 Jun 2022) and tariff days |
| 2 | Cross-ETF lead-lag and co-jump: SPY moving alone vs with QQQ / IWM / DIA / sectors | Aleti, Bollerslev, Siggaard 2025 (Mgmt Sci): 15-min SPY OOS R2 0.21%, net intraday Sharpe 1.37 (claimed) | N2 used 42 cross-market columns and memorised days; a co-jump / isolated-push flag at the push extreme is untested |
| 3 | 5-min same-sign streak + wick-vs-body burst (OKV - WV) + failed breakout with range re-entry and dominant wick (LDC) | Zarattini-Pagani 2026 (practitioner): streaks revert, negative net alone, useful as entry delay; Perdomo et al. 2026: LDC lowers continuation 12-24 points (NQ futures, 4 months) | Close relatives in R1 (rejection tail, stall) did not work at the extreme; LDC as defined (re-entry + wick) untested |
| 4 | Noise Area (14-day same-minute move band) + VWAP cross-back trailing stop | Zarattini, Aziz, Barbon 2025 (SSRN): SPY Sharpe 1.24 net (claimed); independent replication weaker after 2022 | Zarattini's SPY intraday momentum was tested as Playbook H1 on 24 Nov: FAIL on 2016-23. As an EXIT for N6 trades: untested |
| 5 | Delta-weighted SPY option order imbalance (Lee-Ready signed) and 0DTE flow volatility | Hu 2014 (JFE, single stocks, daily / 30-min) | Untested; data owned (trades with bid / ask 2016-2023, 1-min option bars 2022-2025) |

## Other claims recorded (status: unverified, untested unless noted)
- Time of day x rest-of-day return: last half hour continues (Gao, Han, Li, Zhou 2018; Baltussen et al. 2021), weaker under positive 0DTE gamma. Our round 3 (26 Nov) tested the intraday-momentum papers: part of the 7 passes was the plain overnight drift; recheck the log before retesting.
- Extreme 1-minute down move: about 31% reverses next minute (Rif and Utz 2021); next-minute 50% reversals fell from 24% (2000-09) to 14.9% (2020-26) (Boucher 2026, unverified).
- Overnight gap x prior-day VIX: weak for intraday index fades net of cost.
- Dealer net gamma: positive -> reversal and lower volatility; negative -> continuation (Adams et al. 2026; Barbon-Buraschi 2021). True measure needs Cboe Open-Close data (about $3,000 a month): not to be bought. Proxy from owned option trades only.
- Expiring 0DTE delta unwinding into the close: +17 bps high-minus-low 15:30-16:00 (Amaya et al. 2026, unverified).
- Level-1 order-flow imbalance and micro-price: predictive only for seconds; spread shock and depth withdrawal precede jumps (Boudt-Petitjean 2014). Our 1-second quotes cover parts of 2026 only (the reserved year).
- Signed trade imbalance matters only when spreads are wide (Chordia, Roll, Subrahmanyam 2008).
- Round numbers and 0DTE strike walls: intraday SPY effect not reported.
- Does NOT work: standalone candlesticks (Duvinage et al. 2013, Marshall et al. 2006, Fock et al. 2005), Bollinger rules after 2001 (Fang, Jacobsen, Qin 2014), RSI / MFI filters on candles (Tharavanij et al. 2017), 7,846 rules out of sample (Bajgrowicz-Scaillet 2012), technical-only ML net of cost (Gaona et al. 2026), VPIN (Andersen-Bondarenko), pivot points, TICK fades, CVD, ES-SPY lead-lag at minutes. Consistent with all our results.
- On the owner's reversal reads: the engulfing + follow-through + mid-band break sequence confirms a turn after it has happened; Gemini suggests it as an EXIT rule for continuation trades rather than a reversal entry. Matches R2 (confirmed fade lost -38.8 cents after cost in 2022-2024).
- Paid data: buy nothing until a feature clears t >= 3 on owned data. If option flow works, ThetaData ($80 a month) is the cheapest way to extend option quotes past 2023 (unverified price).
