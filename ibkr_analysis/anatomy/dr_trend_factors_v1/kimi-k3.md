# kimi-k3 answer to PROMPT_2026-12-09_deep-research_trend-type-factors_v1.md
(settings {"reasoning_effort": "high", "max_tokens": 32768}; no web search; sources must be checked; usage {"prompt_tokens": 1239, "total_tokens": 33006, "completion_tokens": 31767, "prompt_tokens_details": {"cached_tokens": 0, "text_tokens": 1239}, "completion_tokens_details": {"reasoning_tokens": 20205}}; reasoning 76953 chars; finish stop)

# Candidate Factors for Intraday Trend Continuation/Reversal in US Index Markets

**Honesty notes before the list (please read):**

- I cannot browse, so I give citations as author/title/year/journal — no URLs. All works cited are real to the best of my knowledge, but **verify each before relying on it**; I flag the few I'm less than fully certain about.
- Effect sizes are given only where the literature reports them, and are approximate from memory. Where no data exists, I say so explicitly.
- Ratings: **strong** = peer-reviewed, multiple markets/periods, some out-of-sample; **moderate** = peer-reviewed but single market/period or mostly in-sample; **weak** = practitioner work with at least a counted sample (e.g., Bulkowski); **anecdotal** = no data behind the claim at all.
- Data cost key: **free** (delayed exchange data, free APIs), **cheap** (Polygon/Databento/IEX-class), **paid** (OPRA full feed, Cboe DataShop, L2 book, NYSE/Nasdaq imbalance feeds).
- Two structural changes to keep in mind while testing 2016–2025: (a) 0DTE went from negligible to roughly 40–50% of SPX option volume (Cboe, 2023) — any options/dealer factor likely has a structural break ~2021–22; (b) closing-auction share of consolidated volume roughly doubled over the decade — time-of-day factors drift.

---

## A. The factor list (66 factors, by family)

### Family 1 — How the move was made (bar anatomy)

**F1. Pullback volume ratio**
Types: ↑2, ↑6 (low ratio → resumption more likely, reversal less). TF: 1m–1h, claimed multi-TF.
Rule: RV_pull = median volume of counter-trend bars since swing extreme / median volume of trend bars in the leg. RV_pull < 0.7 → resumption; > 1.3 → reversal risk.
Data: minute OHLCV (free). Evidence: core claim of Edwards & Magee (1948) and all volume-price-analysis literature; indirect academic support from Llorente, Michaely, Saar & Wang (2002, RFS, "Dynamic volume-return relation of individual stocks") — high-volume moves tend to continue, low-volume moves reverse (daily, individual stocks). Rating: **moderate** for the volume–continuation link, **weak** for the specific pullback ratio. Decay: none known.

**F2. Pullback depth in ATR / of leg**
Types: ↑2 vs ↑4 (shallow → continue; deep > 61.8% → reversal). TF: 5m–1h mainly.
Rule: depth = |swing high − current| / leg size; bucket into <38.2%, 38.2–61.8%, >61.8%. Also normalize by rolling 14-bar ATR.
Data: OHLCV (free). Evidence: Bulkowski, *Encyclopedia of Chart Patterns* (2000/2005) — counted samples (hundreds to low thousands of US equity patterns) on pullback/throwback behavior; chartist methodology, not peer-reviewed. Note: the 38.2/61.8 Fibonacci levels specifically were **tested and rejected** by Batchelor & Ramyar (2005, "Magic numbers in the Dow," working paper) — use depth buckets as continuous variables, not magic ratios. Rating: **weak**. Decay: n/a.

**F3. Pullback speed (counter-move slope ratio)**
Types: fast pullback → ↑4/↑8; slow grind → ↑2/↑6. TF: 1m–1h.
Rule: slope ratio = |mean bar return of pullback| / |mean bar return of trend leg|. < 0.5 → resumption; > 1.5 → reversal.
Data: OHLCV (free). Evidence: Al Brooks, *Reading Price Charts Bar by Bar* (2009) — practitioner canon, no counted sample. Rating: **anecdotal**. Include because it's cheap to compute and orthogonal to depth.

**F4. Two-legged pullback completion ("ABC," "second entry")**
Types: ↑2, ↑6 on completion; ↑4/↑8 if the second leg exceeds the first by > x. TF: 1m–15m.
Rule: identify two counter-legs separated by a failed counter-extreme; resumption trigger = close beyond the start of leg 1 within N bars of leg-2 extreme.
Data: OHLCV (free). Evidence: Brooks (2009); Wyckoff lineage. No data. Rating: **anecdotal** — included because it's precisely codifiable and distinct from single-pullback factors.

**F5. Move concentration (share from few large bars)**
Types: high concentration → impulse → ↑1/↑5 (some practitioners claim the opposite — climax → ↑3/↑4; test both signs). TF: 5m–1h.
Rule: C = Σ(3 largest |bar returns| in leg) / Σ(|bar returns| in leg). C > 0.6 = concentrated.
Data: OHLCV (free). Evidence: "sign of strength" concept (Wyckoff; Coulling, *A Complete Guide to Volume Price Analysis*, 2013). No rigorous sample. Rating: **anecdotal**, with genuine ambiguity about the sign — good scorecard candidate precisely because it's untested.

**F6. Rejection wick at swing point**
Types: long counter-wick at pullback extreme → ↑2/↑6/↑8. TF: 1m–15m.
Rule: wick share = (min(O,C) − Low) / (High − Low) on the extreme bar > 0.5, conditioned on the bar being at the pullback low and near a level (F31–F36).
Data: OHLCV (free). Evidence: candlestick canon; **but** Marshall, Young & Rose (2006, J. Banking & Finance) found no value in candlestick signals standalone on US stocks, and you already found this — the *refinement* worth testing is the conditioning on location, which the candlestick literature did not test. Rating: **weak**.

**F7. Close-location value (CLV) accumulation during pullback**
Types: mean CLV of pullback bars > 0 → ↑2 (buyers absorbing). TF: 1m–15m.
Rule: CLV = ((C−L) − (H−C)) / (H−L) per bar; average over pullback bars.
Data: OHLCV (free). Evidence: Achelis technical-analysis canon; no academic test found. Rating: **anecdotal**.

**F8. Bar-overlap ratio (distinct from efficiency ratio)**
Types: high overlap → ↑3/↑7/↑9 (stall/range); low overlap → ↑1/↑5. TF: 1m–15m.
Rule: overlap = Σ overlap(consecutive bar ranges) / Σ bar ranges over last k bars.
Data: OHLCV (free). Evidence: related to "choppiness index" (practitioner); no peer-reviewed test found. You tested efficiency ratio — overlap is correlated but not identical (captures retracement within the path, not net path length). Rating: **weak**.

**F9. One-time framing**
Types: ↑1/↑5 continuation while unbroken; break of the streak → ↑3/↑7. TF: classically 30m, claimed 15m–1h.
Rule: count consecutive 30m bars making higher lows (uptrend) / lower highs (downtrend). ≥ 4 bars = trending auction; first violation = warning.
Data: OHLCV (free). Evidence: Dalton, *Mind Over Markets* (1990). No counted sample. Rating: **anecdotal** — trivially codifiable, worth including as a state variable.

**F10. Measured-move completion (leg symmetry)**
Types: leg2 ≈ leg1 in points → ↑3/↑7 (stall at target). TF: 15m–1h.
Rule: |len(leg2) − len(leg1)| / len(leg1) < 10% at current price → stall probability up.
Data: OHLCV (free). Evidence: Bulkowski's "measured move up/down" statistics (counted chartist samples, US stocks). Rating: **weak**.

### Family 2 — Volume and order flow

**F11. Volume progression across pushes**
Types: volume expanding on each new extreme → ↑1/↑5; contracting → ↑3/↑4/↑7/↑8. TF: 5m–1h.
Rule: regress bar volume on cumulative leg progress over the last 3 pushes; slope sign.
Data: OHLCV (free). Evidence: Wyckoff "effort vs. result"; Karpoff (1987, JFQA) documents volume–|return| relation but not direction. Rating: **weak**.

**F12. Volume dry-up at pullback extreme**
Types: → ↑2/↑6. TF: 1m–15m.
Rule: pullback bar volume < 0.5 × trailing 20-bar mean volume at the swing point.
Data: OHLCV (free). Evidence: VPA canon (Coulling 2013); no data. Rating: **anecdotal** — but cheap, and interacts with F1.

**F13. Exhaustion volume climax**
Types: huge counter-trend volume spike at a new extreme → ↑4/↑8. TF: 1m–15m.
Rule: volume > 3 × trailing 20-bar mean AND bar closes against the trend at the leg's extreme.
Data: OHLCV (free). Evidence: VPA canon; conceptually related to volume–reversal link in Llorente et al. (2002) (high-volume *against* prior move → reversal). Rating: **weak**.

**F14. Relative volume (RVOL) conditioning**
Types: high RVOL trending move → ↑1/↑5; low RVOL move → ↑3. TF: all; also a regime factor.
Rule: RVOL = cumulative volume today / mean cumulative volume at same time-of-day over past 20 days.
Data: OHLCV (free). Evidence: volume as amplifier of continuation (Llorente et al. 2002, daily stocks); intraday index application untested. Rating: **moderate → weak** (by horizon).

**F15. Aggressor imbalance (signed volume)**
Types: signed flow aligned with trend → ↑1/↑5; aligned against → ↑4/↑8. TF: 1m–15m.
Rule: classify trades buy/sell-initiated via Lee–Ready (1991, JF) tick rule; imbalance = (V_buy − V_sell)/(V_buy + V_sell) over rolling k minutes.
Data: tick trades (cheap: Polygon/Databento). Evidence: Chordia, Roll & Subrahmanyam (2002, JFE) and Chordia & Subrahmanyam (2004) — daily order imbalance predicts returns; the intraday version is the OFI result (F16). Rating: **strong** at short horizons, decays with aggregation.

**F16. Order-flow imbalance (OFI) price impact**
Types: positive OFI → ↑1; negative → ↑5; OFI against price → ↑4/↑8. TF: seconds–15m; R² decays with horizon.
Rule: Cont, Kukanov & Stoikov (2014, J. Financial Econometrics, "The price impact of order book events"): regress ΔP on OFI constructed from quote/trade events; use residual price moves (price up with flat OFI) as fragility signal.
Data: needs trades + quotes (cheap for trades; quotes paid for full depth; top-of-book OK). Evidence: **strong** — linear model R² often > 50% at seconds-to-minutes, replicated across equities/futures; multi-period. Decay: relationship is structural (mechanical impact), not an anomaly — persists, but the *predictive* (not contemporaneous) content is small beyond minutes.

**F17. Cumulative volume delta (CVD) divergence**
Types: price new low with CVD above its prior low → ↑8/↑2; mirror → ↑4. TF: 1m–15m.
Rule: CVD = Σ signed volume since open; compare CVD at current price extreme vs CVD at previous price extreme.
Data: tick trades (cheap). Evidence: futures "footprint" practitioner literature; academic basis only indirect (order-sign persistence, F18). Rating: **weak**.

**F18. Trade-sign autocorrelation (order splitting)**
Types: high persistence of signed flow → ↑1/↑5 (institutional parent order working). TF: sub-minute–5m.
Rule: autocorrelation of trade sign at lags 1–50 trades.
Data: tick trades (cheap). Evidence: Lillo, Mike & Farmer (2005, Phys. Rev. E); Bouchaud et al., *Trades, Quotes and Prices* (2018). **Strong** as a microstructure fact; the *predictive* use at 1m+ bars is weak because the signal is mostly contemporaneous. Rating: **strong (existence) / weak (tradable horizon)**.

**F19. Large-trade share ("stealth" vs block)**
Types: move driven by mid/large trades → ↑1/↑5. TF: 1m–15m.
Rule: share of leg volume in trades above the 95th percentile size; alternatively share in mid-size trades.
Data: tick trades (cheap). Evidence: Barclay & Warner (1993, JFE, "Stealth trading and volatility") — informed traders use medium sizes; price moves concentrate there. Rating: **moderate** (equities, pre-HFT sample; direction of modern effect unclear). Decay: HFT slicing changed the size distribution.

**F20. Top-of-book depth imbalance (futures)**
Types: → ↑1/↑5 short horizon. TF: seconds–1m only.
Rule: (bid depth − ask depth)/(bid + ask depth), top 1–5 levels of ES.
Data: L2 book (paid: CME Market Data/Databento). Evidence: Cont et al. (2014); Cartea, Jaimungal & Penalva, *Algorithmic and High-Frequency Trading* (2015). Rating: **strong** at micro-horizon, **useless beyond ~1 min** — include only if your data supports it.

### Family 3 — Options and dealers

**F21. Buyer-initiated, opening-transaction put/call ratio** ← *this is the refinement of the factor you found useless*
Types: high open-buy put/call ratio → ↑4/↑8 next day and next hours (bearish informed flow). TF: next-day primarily.
Rule: puts opened on buy side / calls opened on buy side, using trade-side and open/close flags (OPRA origin codes or ISE-style classification); decile vs own history.
Data: paid (Cboe DataShop, OptionMetrics; OPRA for full granularity). Evidence: Pan & Poteshman (2006, RFS, "The information in option volume for future stock prices") — open-buy put volume predicts **negative** subsequent stock returns, magnitude on the order of tens of bps over following days, cross-section of optioned stocks 1990–2001, with held-out logic via portfolio sorts. Index-level application is a leap — rating: **moderate (stocks) / untested (SPY)**. The point: *side and open/close* are what carry information; total put/call does not (Billingsley & Chance, late-1980s JPM study, found total PCR not useful — verify exact cite). Decay: pre-0DTE sample; informed flow may have migrated.

**F22. Net signed option delta flow (intraday)**
Types: net delta bought aligned with spot trend → ↑1/↑5. TF: 5m–1h.
Rule: Σ sign(side) × delta × contracts, rolling 30m, for SPY/SPX options.
Data: paid (trade-side flags needed). Evidence: SpotGamma/SqueezeMetrics practitioner work; academic support only for informed option flow generally (Easley, O'Hara & Srinivas 1998, JF; Chakravarty, Gulen & Mayhew 2004, JF). Rating: **weak**.

**F23. Dealer gamma regime (GEX) and gamma-flip distance**
Types: spot below estimated flip → trending regime (↑1/↑5, ↑10/↑11); above → mean-reverting (↑9, ↑3/↑7). TF: regime variable, all intraday TFs.
Rule: GEX = Σ_strikes OI × Γ(S,K,T) × (calls: +1, puts: −1) × S² × 0.01, assuming dealers long calls/short puts (standard assumption — contestable). Flip = S where GEX = 0.
Data: OI by strike (free daily delayed from Cboe; intraday paid); IVs for Γ (cheap).
Evidence: Barbon & Buraschi (2021, "Gamma fragility," working paper — US index, links negative dealer gamma to intraday crash amplification); Garleanu, Pedersen & Poteshman (2009, RFS) — dealer net positions affect option prices. SqueezeMetrics' GEX white paper (~2020) is the practitioner version — no rigorous OOS test. Rating: **moderate (academic direction) / anecdotal (specific levels)**. Decay: the 0DTE shift changes the relevant maturity bucket — see F24.

**F24. 0DTE gamma concentration at nearby strikes**
Types: large 0DTE gamma strike within 0.3 ATR → ↑3/↑7/↑9 (pinning/suppression); break of it → ↑10/↑11 (release). TF: 15m–1h, expiry days (i.e., every day now for SPX).
Rule: same as F23 but T = 0; find strike with max |0DTE GEX| within ±1 ATR.
Data: intraday 0DTE OI (paid — Cboe DataShop; live OI is the hard part). Evidence: Cboe research notes (2023) document 0DTE volume share; academic evidence on 0DTE price effects is **emerging and mixed** — no settled paper as of my knowledge. JPM (Kolanovic, 2023) claimed tail risk; Cboe published rebuttals. Rating: **weak/anecdotal**, high priority to test yourself because the data barely existed before 2022.

**F25. Expiration-day strike pinning**
Types: → ↑3/↑7/↑9 near the strike into close. TF: 1h–close, expiry days.
Rule: distance(spot, max combined-OI strike) / ATR < 0.3 in last 2 hours on expiry day.
Data: OI by strike (free daily). Evidence: Ni, Pearson & Poteshman (2005, JFE, "Stock price clustering on option expiration dates") — statistically real clustering for optioned stocks, **modest magnitude**; the popular "max pain" trading claim is not supported (see Contradictions). Rating: **moderate** (existence), **negative** (popular version).

**F26. Intraday skew change (25Δ risk-reversal slope)**
Types: put skew steepening while spot falls → ↑5 (fear confirmation); skew flattening into spot weakness → ↑7/↑8. TF: 30m–1h.
Rule: ΔRR25 = RR25(now) − RR25(open), from SPY option quotes.
Data: quotes (cheap-to-paid). Evidence: Doran, Peterson & Tarrant (2007) and related skew-information papers — mixed results on directional content. Rating: **weak**. (You found IV *level* useless; this is the *change* and the *slope*, which is different information.)

**F27. IV term-structure inversion (0DTE ATM IV vs 1M)**
Types: ratio > ~1.3 → stress regime → ↑5/↑11 continuation, ↑3/↑9 otherwise. TF: regime.
Rule: IV_0DTE_ATM / IV_1M_ATM.
Data: quotes (cheap). Evidence: vol term-structure literature (e.g., mix of Cboe research and vol-strategy literature) predicts *vol*, directional content weak. Rating: **weak** — use as regime input, not signal.

**F28. Charm/vanna decay flow into the close**
Types: large estimated positive vanna with falling IV → ↑1 into close; negative → ↑5. TF: last 2 hours.
Rule: dealer flow ≈ −(net vanna × dσ/dt) − (net charm × dT), from OI by strike.
Data: OI + IV surface (paid for intraday). Evidence: **anecdotal** — SpotGamma research notes only; no peer-reviewed or counted sample exists. Marked clearly: no data behind this claim.

**F29. Post-OPEX "gamma unclench"**
Types: Monday after monthly OPEX → higher trend-day propensity (regime for ↑1/↑5/↑10/↑11). TF: day-level regime.
Rule: binary regime variable. Data: calendar (free). Evidence: practitioner (SpotGamma) only. Rating: **anecdotal**.

**F30. JPM collar / large structured-product roll dates**
Types: quarterly roll → claimed directional and pinning effects (direction contested). TF: day-level.
Rule: calendar of JHEQX quarterly rolls. Data: public fund filings (free). Evidence: press/sell-side only. Rating: **anecdotal**.

### Family 4 — Levels and location

**F31. Anchored VWAP hold**
Types: pullback holds above aVWAP from day low / event bar → ↑2; loss → ↑4. TF: 1m–1h, claimed multi-TF.
Rule: aVWAP anchored at swing origin or at a known event (release time, gap open); test = pullback low vs aVWAP ± 0.1 ATR band.
Data: OHLCV (free). Evidence: Shannon, *Technical Analysis Using Multiple Timeframes* (2008); no academic test. Rating: **anecdotal** — but extremely widely used, so the level may be self-fulfilling at short horizon; worth testing precisely for that reason.

**F32. Session VWAP z-score extension**
Types: |z| > 2 → ↑3/↑7 (stall), ↑4/↑8 (revert). TF: 5m–1h.
Rule: z = (P − session VWAP) / σ(VWAP), σ from rolling same-time-of-day deviations.
Data: OHLCV (free). Evidence: VWAP is the institutional execution benchmark, creating genuine mean-reverting flow pressure (execution literature: Berkowitz, Logue & Noser 1988 for the benchmark; Cartea & Jaimungal for flow dynamics). Rating: **weak-moderate** (mechanism real, published predictive tests lacking).

**F33. Prior day high/low/close reaction**
Types: first-touch rejection → ↑9/↑7; break-and-retest-hold → ↑10/↑11/↑1/↑5. TF: 5m–1h.
Rule: categorize touch outcome: (a) rejection bar closing back inside, (b) clean break + retest holds, (c) slice-through.
Data: OHLCV (free). Evidence: universal practitioner canon; Osler (2003, JF — currency orders cluster at S/R, supporting the mechanism); no clean equity-index sample. Rating: **weak**.

**F34. Overnight (Globex) high/low**
Same structure as F33, using the ETH session extremes. Data: ES 24h data (cheap). Evidence: practitioner only. Rating: **anecdotal**.

**F35. Opening gap size and fill behavior**
Types: gap > 0.5 ATR unfilled after 60 min → ↑1/↑5 (trend day); gap filled quickly → ↑9 or ↑4/↑8 (gap fade). TF: 5m–1h, morning only.
Rule: gap = (open − prev close)/ATR_d; fill status at 10:30.
Data: OHLCV (free). Evidence: Crabel, *Day Trading with Short Term Price Patterns* (1990) — counted samples on 1980s futures; Bulkowski's gap statistics (fill probability varies strongly by gap type/size — area gaps fill ~often, continuation gaps don't; see Contradictions on "all gaps fill"). Rating: **weak**. Decay: sample predates electronic markets.

**F36. Round numbers / big strikes as barriers and magnets**
Types: within 0.1 ATR of SPX 50/100 level or large-OI strike → ↑3/↑7/↑9. TF: all.
Rule: distance to nearest round in ATR units.
Data: free. Evidence: Donaldson & Kim (1993, JFQA) — DJIA round-number barriers; Osler (2003, JF) — order clustering at round numbers in FX (stop/take-profit clustering documented directly). Equity-index intraday extension untested. Rating: **moderate → weak**.

**F37. Prior-day value-area re-entry ("80% rule")**
Types: re-entry through VAH/VAL with acceptance → traverse to opposite value extreme (→ ↑10/↑11 or ↑1/↑5); rejection → ↑9. TF: 15m–1h.
Rule: build prior-day volume profile (or TPO), define VA (70%), condition on re-entry + two closes inside.
Data: OHLCV (free). Evidence: Dalton (1990). The "80%" figure has **no published sample** — pure practitioner lore. Rating: **anecdotal**.

**F38. Volume-profile node behavior (HVN stall / LVN traverse)**
Types: at HVN → ↑3/↑7/↑9; in LVN → fast traverse, ↑1/↑5. TF: 15m–1h.
Rule: session volume-at-price distribution; classify current price's node density percentile.
Data: OHLCV (free). Evidence: market-profile practitioner literature only. Rating: **anecdotal**.

**F39. Level touch count**
Types: 3rd+ touch of same level without break → break more likely (↑10/↑11/↑1/↑5). TF: 15m–1h.
Rule: count touches within tolerance band of a swing level.
Data: free. Evidence: Osler (2003) — stops accumulate beyond obvious levels, so breaks accelerate; Brock, Lakonishok & LeBaron (1992, JF) found S/R signals predictive pre-1990s but this **decayed** (Sullivan, Timmermann & White 1999, JF). Rating: **weak-moderate**, with documented decay.

**F40. Busted breakout / failed breakdown**
Types: break of swing low by < 0.15 ATR then close back above within 3 bars → ↑8 (and failed upside break → ↑4). TF: 5m–1h.
Rule: penetration depth and re-entry time as above.
Data: free. Evidence: Bulkowski's "busted pattern" statistics — his samples show failed patterns outperform successful ones in the opposite direction (chartist samples, US stocks). Consistent with Osler's stop-cluster mechanism. Rating: **weak** — one of the more promising chartist claims because it has a mechanism.

### Family 5 — Cross-market

**F41. ES–SPY basis dislocation**
Types: |z(basis)| > 2 → SPY converges to futures-implied fair value (direction of convergence). TF: 1m–5m.
Rule: basis = ES_fair − SPY×(1 + carry); z-score vs rolling window.
Data: ES + SPY minute (cheap). Evidence: Hasbrouck (2003, JF) — futures dominate price discovery for the index. **Decay: severe** — Kawaller, Koch & Koch (1987, JF) documented 20–45 min futures lead; Budish, Cramton & Shim (2015, QJE) show the arb is now a millisecond race. At 1-min bars expect ~nothing; include to confirm the decay on your data. Rating: **strong historically / decayed**.

**F42. QQQ–SPY leadership divergence**
Types: SPY trend with QQQ lagging/diverging → ↑3/↑4/↑7/↑8; confirming → ↑1/↑5. TF: 5m–1h.
Rule: 30m return spread z-score (QQQ − SPY), conditioned on SPY trend state.
Data: free. Evidence: practitioner "narrow leadership" argument; no direct test. Pollet & Wilson (2010, JFE) — market returns relate to changes in average correlation (daily horizon) — is the closest academic anchor. Rating: **weak**.

**F43. IWM confirmation**
Same construction with IWM as the risk-appetite leg. Rating: **anecdotal**.

**F44. Sector breadth agreement**
Types: < 60% of sector ETFs same-sign with SPY's move → ↑3/↑4/↑7/↑8. TF: 15m–1h.
Rule: fraction of 11 SPDR sector ETFs with same-sign 30m return as SPY.
Data: free-ish. Evidence: practitioner; Pollet & Wilson (2010) again the nearest academic anchor. Rating: **weak**.

**F45. NYSE TICK extremes**
Types: TICK > +1000 → short-term fade (↑4/↑9); < −1000 → bounce (↑8/↑9). TF: 1m–15m.
Rule: threshold crossings of NYSE TICK; optionally TICK cumulative.
Data: cheap (most feeds). Evidence: **no peer-reviewed or counted sample exists** — practitioner only (Raschke and others). Rating: **anecdotal**. Included because it's orthogonal to price data.

**F46. Intraday advance/decline divergence**
Types: SPY new low with AD-line above its prior low → ↑8. TF: 15m–1h.
Rule: divergence of intraday AD line vs price at swing extremes.
Data: cheap (exchange breadth feeds). Evidence: practitioner; daily breadth-thrust literature (Zweig) is a different horizon. Rating: **anecdotal**.

**F47. Stock–bond confirmation**
Types: SPY down + ZN/TLT up (risk-off confirmation) → ↑5; SPY down + ZN down (2022-style correlation stress) → continuation but crash-prone; divergence → ↑7. TF: 15m–1h.
Rule: sign agreement of 30m returns, conditioned on the prevailing stock–bond correlation regime.
Data: cheap. Evidence: Baele, Bekaert & Inghelbrecht (2010, RFS) — stock–bond comovement regimes are real and switch with inflation/monetary regime; **intraday directional use untested**. Rating: **moderate (regime) / weak (signal)**.

**F48. Dollar (DXY) confirmation**
Same construction with DXY. Evidence: weak even at daily horizon. Rating: **anecdotal** for intraday.

**F49. VIX intraday change confirmation**
Types: SPY new low + VIX not making new high ("vol divergence") → ↑7/↑8; confirming VIX spike → ↑5. TF: 15m–1h.
Rule: divergence of VIX intraday extremes vs SPY extremes.
Data: free. Evidence: practitioner; note VIX is mechanical from SPX option quotes, so this is really a re-statement of skew/term-structure info (F26–F27) — test for redundancy. Rating: **weak**.

**F50. VIX futures term-structure regime**
Types: backwardation (VX1 < VX2) → downtrend-continuation regime (↑5, ↑11). TF: day-level regime input.
Rule: VX1 − VX2 spread sign and percentile.
Data: free (delayed). Evidence: large vol-trading literature on term structure (predicts vol and VIX-futures returns strongly; spot direction weakly). Rating: **moderate** as regime, **weak** as direction.

### Family 6 — Time and calendar

**F51. First-half-hour momentum (the flagship)**
Types: sign(R 9:30–10:00) predicts sign of last-half-hour return → ↑1/↑5 into close; counter-positioning → ↑4/↑8. TF: built on 30m bars; check 5m/15m robustness.
Rule: literally sign of first-30m return as predictor of 15:30–16:00 return.
Data: free. Evidence: Gao, Han, Li & Zhou (2018, "Intraday momentum: The first half-hour return predicts the last half-hour return") — SPY and international ETFs, ~40+ years in some series, OOS and subperiod robust; Baltussen, Da, Lammers & Martens (2021, JFE) explain it via intraday hedging demand and find it robust; multiple international replications (e.g., Zhang, Ma & Liao 2019). Effect size: modest per day (a few bps), statistically strong. Rating: **strong** — the best-documented factor on this list. Decay: heavily cited since 2015; some practitioners report attenuation post-2018 — test post-2018 and post-2020 subsamples separately.

**F52. First-half-hour momentum conditioned on vol/macro days**
Same as F51 interacted with F64/F63 conditions — the original papers report the effect is **stronger on high-volatility days and macro announcement days**. Rating: **strong** (same sources).

**F53. Same-time-of-day return periodicity**
Types: yesterday's return in time-slot k predicts today's slot-k return → continuation of that slot's sign (↑1/↑5 at slot level). TF: half-hour slots.
Rule: corr(R(slot k, d), R(slot k, d−1)); trade sign alignment.
Data: free. Evidence: Heston, Korajczyk & Sadka (2010, JF, "Intraday patterns in the cross-section of stock returns") — periodicity at daily lags of intraday returns, individual stocks; index-level version less tested. Rating: **moderate**. Decay: unknown; HFT-era replication thin.

**F54. Overnight vs intraday return decomposition ("tug of war")**
Types: yesterday's **intraday** return positively predicts today's intraday return; overnight returns predict overnight returns; cross-terms negative. So: strong overnight gap up → intraday fade pressure (↑4); strong prior intraday trend → ↑1/↑5 today.
Rule: decompose returns into overnight/intraday; lagged cross-prediction.
Data: free. Evidence: Lou, Polk & Skouras (2019, JFE, "A tug of war"); Branch & Ma (2012, J. Financial Markets) — overnight return reverses intraday; Aboody et al. (2018, JFQA) — overnight returns as sentiment. Mostly stock cross-section; index version testable directly. Rating: **moderate-strong (stocks) / moderate (index)**.

**F55. Leveraged-ETF end-of-day rebalancing flow**
Types: |R_day to 15:00| > 1% → last hour continues same direction (↑1/↑5 into close). TF: last hour.
Rule: flow estimate ≈ (leverage − 1) × AUM_LETF × R_day, compare to typical last-hour volume; condition on large |R_day|.
Data: free (day return; AUM from issuer sites). Evidence: Cheng & Madhavan (2009, J. of Investment Management) — LETF rebalancing mechanically amplifies late-day moves; Tuzun (2014, working paper) quantifies. Rating: **moderate-strong**, and plausibly *stronger* now as LETF AUM and the closing auction have grown. This interacts with F51 — test jointly.

**F56. Closing-auction (MOC) imbalance**
Types: imbalance sign after ~15:50 → drift into 16:00 (↑1/↑5 continuation or reversal against a stalling trend). TF: last 10–20 min only.
Rule: sign and $ size of published imbalance.
Data: NYSE/Nasdaq imbalance feeds (paid; some brokers surface free). Evidence: Cushing & Madhavan (2000, J. Financial Markets) — returns at the close relate to imbalances; the imbalance feed exists precisely because it's informative. Rating: **strong (mechanism)** — but the window is short and the data costs money.

**F57. Last-30-minute return → overnight/next-day**
Types: strong close → overnight continuation (relevant to your next-day options). TF: next-day.
Rule: R(15:30–16:00) as predictor of R(close→open) or R(next day).
Data: free. Evidence: Bogousslavsky (2016, JF, "Infrequent rebalancing...") — end-of-day returns positively predict subsequent returns in the cross-section; also the closing-auction institutional-flow story. Index-level weaker. Rating: **moderate**.

**F58. Time-of-day failure filter (lunch lull)**
Types: breakouts initiated 12:00–13:30 ET → ↑9 (fail more); breakouts 9:45–11:00 and 14:00–15:30 → ↑10/↑11/↑1/↑5. TF: filter for all types.
Rule: time-bucket dummies interacted with your breakout/continuation events.
Data: free. Evidence: Jain & Joh (1988, JFQA) and McInish & Wood (1992, JF) — U-shaped volume/spreads (vol and liquidity facts, not direction); directional failure-rate claim is practitioner. Rating: **moderate (vol/liquidity) / anecdotal (direction)**. Decay: lunch lull has flattened somewhat with electronic trading and the 2020s retail/0DTE flow.

**F59. 10:00 ET release window**
Types: moves into 10:00 → partial retracement 10:00–10:30 (↑3/↑4/↑7/↑8); post-release drift directionally with surprise (↑1/↑5). TF: 5m–15m around 10:00.
Rule: event dummy for 10:00 data (ISM, consumer confidence, home sales); interact 9:30–10:00 return with post-10:00 return.
Data: free (calendar). Evidence: Andersen, Bollerslev, Diebold & Vega (2003, AER; 2007, JIE) — prices react to macro surprises within minutes with some drift; vol persists ~1h (Ederington & Lee 1993, JF). Rating: **moderate-strong** for the drift-with-surprise part, **weak** for the mechanical 10am-reversal lore.

**F60. FOMC pre-announcement drift (next-day factor)**
Types: ↑1/↑10 tendency in the 24h before scheduled FOMC announcements (i.e., into the day before the 2pm announcement). TF: next-day.
Rule: calendar dummy; Lucca & Moench measure 2pm-to-2pm.
Data: free. Evidence: Lucca & Moench (2015, JF, "The pre-FOMC announcement drift") — large average drift (~0.3–0.5% per event window, 1994–2011), robust, survives OOS checks; Savor & Wilson (2013, JFE) document announcement-day premia broadly. Rating: **strong**. Decay: post-2011 attenuation debated; also note the drift accrues in the *pre*-announcement window, not after — the intraday "FOMC trend day" after 2pm is a different, weaker claim.

**F61. Turn-of-month**
Types: ↑1/↑10 tendency from last trading day through +3rd day. TF: next-day/multi-day.
Rule: calendar dummy.
Data: free. Evidence: Lakonishok & Smidt (1988, RFS); McConnell & Xu (2008, FAJ) — robust through 2005, concentrated in TOM window. Rating: **moderate**. Decay: Schwert (2003) documents anomaly decay generally; test 2016–2025 specifically — several replications find it weakened but not dead.

**F62. Month-end pension/rebalancing flow**
Types: equities strongly outperforming bonds MTD → month-end equity selling pressure into close (↑4/↑11 on last day); and vice versa. TF: last day, last hour.
Rule: (SPX MTD return − AGG MTD return) × assumed 60/40 AUM → flow sign.
Data: free. Evidence: sell-side estimates only (JPM, GS flow desks); no peer-reviewed sample. Rating: **anecdotal** — but it's a clean, signable, testable hypothesis.

**F63. Macro-surprise post-release drift**
Types: sign(8:30 5m reaction) → drift continues 30–60 min (↑1/↑5; reversal of counter-moves ↑4/↑8). TF: 1m–1h around releases.
Rule: signed surprise (actual − consensus)/σ × initial reaction; trade only on release mornings.
Data: free (calendar; consensus data cheap-to-paid). Evidence: Andersen, Bollerslev, Diebold & Vega (2003/2007) for FX/futures; Ederington & Lee (1993). Rating: **moderate-strong** in futures around releases; equity-index-specific drift weaker.

### Family 7 — Regime

**F64. Realized-vol level/percentile as momentum conditioner**
Types: RV(1d) percentile > 80% → all continuation factors stronger (↑1/↑5/↑10/↑11); low RV → ↑9. TF: regime, all.
Rule: 20d percentile of daily RV.
Data: free. Evidence: Gao et al. (2018) and Baltussen et al. (2021) — intraday momentum markedly stronger on high-vol days. Rating: **strong** (as conditioner).

**F65. HAR vol forecast (trend-day propensity)**
Types: high/rising forecast vol → trend days more likely. TF: day-level.
Rule: Corsi (2009, JFE) HAR regression on daily/weekly/monthly RV → tomorrow's RV forecast; rising forecast = expansion regime.
Data: free. Evidence: vol clustering is among the most robust facts in finance. Predicts **vol, not direction** — use only as a regime weight. Rating: **strong (vol) / n/a (direction)**.

**F66. Above/below 200-dma regime interaction**
Types: below 200dma/high-VIX regime → intraday momentum stronger but crash-prone; above → mean reversion relatively stronger. TF: regime.
Rule: binary + VIX level interaction.
Data: free. Evidence: closest academic anchor is Daniel & Moskowitz (2016, JFE, "Momentum crashes") at monthly horizon — momentum has regime-dependent tail behavior. Intraday-specific evidence: **weak** — mostly the Gao et al. vol-conditioning result restated. Rating: **moderate (as vol proxy) / weak (as independent signal)**.

**F67. Vol-of-vol (VVIX)**
Types: VVIX high → regime instability, ↑4/↑8 (trend interruptions). TF: regime.
Rule: VVIX level/percentile. Data: free. Evidence: no settled academic directional result. Rating: **weak**.

**F68. Downside semivariance share**
Types: high RS⁻/RV today → fear regime → next-day continuation of weakness (↑5) or capitulation bounce (↑8) — sign genuinely contested, test both. TF: next-day.
Rule: RS⁻/RV from intraday returns (Bollerslev, Li & Zhao 2020, RFS, "Good volatility, bad volatility").
Data: free (your minute data). Evidence: strong for cross-sectional stock returns; **index-level directional claim weak**. Rating: **weak** for your use — include as a regime input.

**F69. Overnight-drift tendency (for your next-day options)**
Types: baseline upward overnight drift (affects next-day positioning, not intraday types). TF: overnight.
Rule: trivially computable: mean overnight vs intraday return.
Data: free. Evidence: Cliff, Cooper & Gulen (2008, working paper) — US equity returns accrue disproportionately overnight; Lou, Polk & Skouras (2019) related. Rating: **moderate-strong** as a stylized fact; it's a prior, not a signal.

---

## B. Factors with genuine multi-timeframe evidence

Honest summary: **very few** rules have been formally tested across 1m/5m/15m/1h. The ones with real multi-horizon support:

1. **Intraday momentum (F51/F52):** the original result is on 30m bars but survives perturbations of the window (15m/30m/60m variants) and replicates across SPY, ES, global index ETFs, and subperiods (Gao et al.; Baltussen et al.; Zhang, Ma & Liao). This is the strongest multi-timeframe case.
2. **Order-flow imbalance (F15/F16):** Cont et al. and replications show the OFI–price relation from seconds to ~10–15 min, decaying smoothly. Robust, but the *predictive* (lagged) content shrinks fast.
3. **Volatility clustering / HAR (F64/F65):** robust at every horizon ever tested (Corsi 2009 and the entire RV literature). Direction-neutral.
4. **Volume–continuation link (F1/F14):** documented daily (Llorente et al.); intraday replication thin — treat multi-TF claims as untested.
5. **Level effects (F36, F39, F40):** mechanism (order clustering at rounds/S-R) is documented in FX tick data (Osler) and equities daily data (Donaldson & Kim); intraday equity evidence is practitioner-only. The mechanism plausibly scales, but no one has shown it.
6. Everything from the market-profile/VPA canon (F9, F31, F37, F38) is *claimed* to be fractal ("works on all timeframes") with **zero** published multi-TF testing. That claim itself is a red flag worth your shuffle test.

## C. Conditions where continuation is more predictable in general

- **High realized-vol days** — the single best-documented conditioner: intraday momentum is materially stronger on high-RV days (Gao et al.; Baltussen et al.). High vol = hedging-demand-driven flows that persist.
- **Macro announcement days (esp. FOMC)** — momentum and drift effects strengthen (Gao et al.; Lucca & Moench; Savor & Wilson). Scheduled-info days behave differently from quiet days.
- **High-volume days** — high-volume moves continue, low-volume moves reverse (Llorente et al., daily stocks; the intraday analog is your F14 test).
- **Late day > midday** — institutional/hedging flow concentrates near the close (Bogousslavsky; Cushing & Madhavan; the F51/F55/F56 cluster). Signals after ~14:00 should outscore signals at 12:30 in your tests; if they don't, something's off.
- **Negative dealer-gamma regimes** — claimed vol amplification and trendiness (Barbon & Buraschi mechanism; practitioner GEX work unproven). Treat as hypothesis, not fact; the 0DTE era makes this the most important regime break to handle (pre/post ~2021).
- **Low-liquidity windows (lunch, half-days, holidays)** — microstructure noise dominates; expect all factors to degrade.

## D. Evidence *against* popular claims

1. **VPIN does not work out of sample.** Easley, López de Prado & O'Hara (2012, RFS) proposed VPIN as a toxicity/flash-crash predictor; Andersen & Bondarenko (2014, J. Financial Markets) showed the specific metric fails OOS and mislabels the flash crash; a public rebuttal exchange followed, but the debunk largely stands. Skip VPIN.
2. **Candlestick patterns have no standalone edge.** Marshall, Young & Rose (2006, JBF, DJIA stocks); Fock, Klein & Zwergel (2005, DAX). Consistent with your own result — location-conditioning (F6) is the only untested refinement.
3. **Fibonacci ratios specifically rejected.** Batchelor & Ramyar (2005) tested retracement levels on the Dow and found nothing beyond chance. Use continuous depth buckets (F2), not 38.2/61.8 levels.
4. **Classic S/R and filter rules decayed.** Brock, Lakonishok & LeBaron (1992) results fail data-snooping adjustment and later samples (Sullivan, Timmermann & White 1999, JF; Bajgrowicz & Scaillet 2012, JFE — most technical-rule "discoveries" are false positives after costs).
5. **"Gaps always fill" is false.** Bulkowski's counted stats show fill probability depends sharply on gap type and size; continuation gaps can stay open for months. Test F35 by bucket, not as a universal.
6. **"Max pain" as a trading signal: unsupported.** Ni, Pearson & Poteshman (2005, JFE) find real but *modest* expiration-day clustering; the popular claim that price is systematically pulled to the max-pain strike has no supporting evidence with economic significance.
7. **SKEW index is a poor crash/direction predictor.** Multiple analyses (including Cboe's own education materials) find high SKEW does not predict negative returns; it's largely a mechanical function of the OTM put smile. Don't use level; F26 (change in skew) is the only defensible version.
8. **Total (unsigned) put/call ratio: dead, as you found.** Billingsley & Chance (late-1980s, J. Portfolio Management — verify exact cite) found PCR not useful for timing; Pan & Poteshman (2006) show the information is specifically in *buyer-initiated, opening* volume (F21).
9. **Futures-lead-cash at tradeable horizons: decayed away.** Kawaller, Koch & Koch (1987, JF): 20–45 min lead. Hasbrouck (2003): futures dominate price discovery. Budish, Cramton & Shim (2015, QJE): the cross-venue arb now lives at milliseconds. At 1-min bars this should be dead — a good sanity check that your pipeline can detect decay.
10. **Day-of-week and weekend effects: decayed.** Schwert (2003, Handbook of the Economics of Finance) documents disappearance post-publication. Exclude from your scorecard except as a null control.
11. **"Volume precedes price" (Granville/OBV lore):** Karpoff's (1987) survey finds volume relates to |returns| and continuation/reversal asymmetrically — there is no robust standalone OBV directional edge. F1/F11/F12 keep only the *conditional* claims.
12. **0DTE catastrophe claims are contested.** JPM's 2023 "volmageddon" warning vs. Cboe's published rebuttals — neither side has produced peer-reviewed evidence of a directional intraday edge from 0DTE positioning. Treat all 0DTE-flow factors (F24, F28) as hypotheses.

---

### Final practical notes (factual, not advice)

- **Data sourcing for the option factors:** OI by strike is free daily from Cboe; *intraday* OI and trade-side classification are the paid bottleneck (Cboe DataShop, OptionMetrics, or OPRA via a vendor). F21, F22, F24, F28 are gated on this.
- **Expected structural breaks in your 2016–2025 panel:** 2018 (vol-control/LETF growth, post-Volmageddon), Feb–Mar 2020 (regime outlier — consider excluding or flagging), 2021–22 (0DTE ramp), late-2022 (daily expiries complete on SPX). Your held-out years will catch most of this; the shuffle check should be done *within* regimes or calendar effects will leak.
- The three factors with the best prior odds of surviving your protocol, based purely on published evidence quality: **F51/F52 (first-half-hour momentum), F15/F16 (signed flow), F55 (late-day rebalancing amplification)** — note F51 and F55 are correlated in what they capture, so treat them as one family in the scorecard.