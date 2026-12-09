# qwen3.8-max answer to PROMPT_2026-12-09_deep-research_trend-type-factors_v1.md
(settings {"enable_thinking": true, "thinking_budget": 81920, "max_tokens": 32768}; no web search; sources must be checked; usage {"prompt_tokens": 1266, "total_tokens": 55631, "completion_tokens": 54365, "prompt_tokens_details": {"cached_tokens": 0, "text_tokens": 1266}, "completion_tokens_details": {"reasoning_tokens": 38067, "text_tokens": 54365}}; reasoning 136626 chars; finish stop)

Below are **66 computable candidate factors**, organized by factor family but tagged with your exact outcome numbers. For symmetric factors, the “up” version is stated; invert signs for downtrends. I avoided the standalone signals you already rejected; where a related idea appears, it is conditional or refined.

**Data / evidence caveat:** many intraday claims come from practitioner literature and are marked **anecdotal / weak**. Academic microstructure evidence is usually on stocks or futures, not necessarily SPY options, and often predates 0DTE. I mark where evidence is missing or contested. I give precise source titles; where I do not give a live URL, the citation is searchable by title.

---

## Common definitions used below

- Bar interval: `m ∈ {1,5,15,60}` minutes.  
- `P_t` = bar close or mid; `r_t = ln(P_t/P_{t-1})`.  
- `V_t` = volume. If aggressor side is available: `B_t` = buy-initiated volume, `S_t` = sell-initiated volume, `Delta_t = B_t - S_t`. If not, signed volume proxy: `SV_t = V_t * sign(r_t)`.  
- `ATR_N` = average true range over trailing `N` bars or daily bars; for intraday I use same-time-of-day normalization where possible.  
- `z(x)` = rolling z-score of `x`, usually trailing 20 trading days and same time-of-day where intraday seasonality matters.  
- VWAP from anchor `a`: `AVWAP_t = Σ_{s=a..t} TypicalPrice_s * V_s / Σ V_s`.  
- Order-flow imbalance, top-of-book approximation:  
  `OFI_t = I(b_t ≥ b_{t-1}) * q_{b,t} - I(b_t ≤ b_{t-1}) * q_{b,t-1} - I(a_t ≤ a_{t-1}) * q_{a,t} + I(a_t ≥ a_{t-1}) * q_{a,t-1}`  
  where `b,a` are best bid/ask and `q` sizes. For multi-level OFI, sum over levels.  
- Dealer gamma exposure convention used below:  
  `GEX = 100 * S^2 * 0.01 * Σ_i side_i * OI_i * Γ_i`, with `side_call = +1`, `side_put = -1`, assuming a standard dealer-short-customer-flow convention. This assumption is important and not universally correct.  
- Vanna flow: `VannaFlow_t = 100 * Σ_i side_i * OI_i * Vanna_i * ΔIV_i`.  
- Charm flow: `CharmFlow_t = 100 * Σ_i side_i * OI_i * Charm_i * Δt`.  
- RVOL: realized intraday vol over trailing 30 minutes divided by median realized vol for same time-of-day over trailing 20 days.  
- For option-side factors, “customer flow” requires buyer/seller or open/close side. Without side, put/call volume alone is not enough.

---

# A. Order flow and market microstructure

### 1. Order-book order-flow imbalance (OFI)
- **Trend types:** 1, 2, 5, 6, 10, 11.  
- **Direction:** Positive OFI makes up continuation / up breakout more likely; negative OFI makes down continuation / down breakout more likely. Opposite OFI makes stall/failure more likely.  
- **Timeframes:** Strongest at seconds to 5m; can be aggregated to 15m but weakens. Claimed multi-timeframe only if recomputed at each timeframe.  
- **Definition:** Use top-of-book or multi-level OFI formula above over the last `k` seconds/minutes; normalize by trailing average absolute OFI.  
- **Data:** L2 order book, tick data; usually paid.  
- **Claimed evidence / sample:** Cont, Kukanov, Stoikov show OFI explains short-horizon price changes better than signed volume; high event-scale explanatory power in Nasdaq stocks. Not a clean held-out OOS study by modern standards.  
- **Source / rating:** Cont, Kukanov, Stoikov, *The Price Impact of Order Book Events*, Journal of Financial Econometrics, 2014. **Strong** for short horizons.  
- **Decay risk:** HFT crowding, latency arms race, queue position, market-making changes; minute-bar version much weaker than event-level.

### 2. Trade-aggressor volume imbalance
- **Trend types:** 1, 2, 5, 6, 10, 11.  
- **Direction:** Buy-initiated imbalance increases up continuation; sell-initiated imbalance increases down continuation.  
- **Timeframes:** 1m–15m; claimed scalable but strongest at lower timeframes.  
- **Definition:** `TAI_t = (B_t - S_t) / (B_t + S_t)` over last `k` bars; use Lee-Ready, bulk volume classification, or exchange aggressor flags.  
- **Data:** Trades + quotes or aggressor side; usually paid for clean history.  
- **Claimed evidence / sample:** Microstructure literature finds order imbalance predicts short-term returns; effect is statistically significant but economically small after costs. Sample usually stocks/futures, multiple years.  
- **Source / rating:** Chordia, Roll, Subrahmanyam, order imbalance / liquidity papers; Cont et al. **Moderate to strong**.  
- **Decay risk:** Crowded HFT signals, side classification errors, fragmentation.

### 3. Large-trade imbalance
- **Trend types:** 1, 2, 5, 6, 10, 11.  
- **Direction:** Net large marketable buys predict continuation up; net large sells predict continuation down.  
- **Timeframes:** 1m–15m.  
- **Definition:** Classify trades above dollar threshold or top decile trade size; compute `(large_buy_vol - large_sell_vol) / total_large_vol`.  
- **Data:** Tick trades with size and side; paid.  
- **Claimed evidence / sample:** Easley & O’Hara and related work show trade size carries information; large trades have stronger price impact. Effects are old but concept robust.  
- **Source / rating:** Easley & O’Hara, *Price, Trade Size, and Information in Securities Markets*, 1987; Keim & Madhavan, 1995. **Moderate**.  
- **Decay risk:** Execution algos slice large orders; signal diluted since original studies.

### 4. Trend-bar volume vs counter-bar volume ratio
- **Trend types:** 1, 2, 5, 6.  
- **Direction:** Higher trend-bar volume relative to counter-bar volume increases continuation; lower ratio increases stall/reversal risk.  
- **Timeframes:** 5m, 15m, 1h; claimed multi-timeframe.  
- **Definition:** Over window `W`, let trend direction `d = sign(cumret_W)`. `TrendVol = Σ V_i * I(sign(r_i)=d)`, `CounterVol = Σ V_i * I(sign(r_i)=-d)`. Factor = `TrendVol / max(CounterVol, ε)`.  
- **Data:** Minute OHLCV; usually paid for full history.  
- **Claimed evidence / sample:** Campbell, Grossman, Wang show volume conditions return autocorrelation in daily stocks; Wyckoff/VSA literature applies intraday but without rigorous OOS.  
- **Source / rating:** Campbell, Grossman, Wang, QJE 1993; Wyckoff/VSA practitioner. **Moderate academic, weak intraday index evidence**.  
- **Decay risk:** Index volume fragmented across SPY, ES, QQQ, ETFs; volume alone less informative than aggressor flow.

### 5. Pullback volume ratio
- **Trend types:** 2, 6.  
- **Direction:** Lower volume on pullback/bounce relative to impulse increases resumption; higher volume increases failure/reversal.  
- **Timeframes:** 5m, 15m, 1h; claimed multi-timeframe.  
- **Definition:** Identify impulse leg and pullback leg using swing highs/lows or zigzag threshold. `PBVR = sum(volume_pullback) / sum(volume_impulse)`. Low PBVR = continuation more likely.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Wyckoff, Weinstein, Bulkowski-type pattern/volume literature; no clean peer-reviewed index OOS. Claimed hit rates vary, often not tradable after costs.  
- **Source / rating:** Wyckoff/VSA books; Bulkowski. **Anecdotal / weak**.  
- **Decay risk:** HFT noise, volume reporting changes, index volume migration.

### 6. Pullback depth in ATR
- **Trend types:** 2, 6 when shallow; 3, 4, 7, 8 when deep.  
- **Direction:** Shallow pullback (e.g., < 0.5 ATR) more likely resumes; deep pullback (e.g., > 0.8–1.0 ATR) more likely stalls/reverses.  
- **Timeframes:** 5m, 15m, 1h.  
- **Definition:** `PBDepth = |pullback_high - pullback_low| / ATR_N`. For uptrend pullback use low-to-high of correction; for downtrend bounce use high-to-low.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Technical / Market Profile / Bulkowski; no robust academic OOS for index intraday.  
- **Source / rating:** Bulkowski; Market Profile / price-action literature. **Anecdotal**.  
- **Decay risk:** Arbitrary thresholds; regime dependence; overfitting.

### 7. Pullback duration relative to impulse duration
- **Trend types:** 2, 6 when short; 3, 4, 7, 8 when long.  
- **Direction:** Short pullback relative to impulse more likely resumes; very long pullback more likely stalls or reverses.  
- **Timeframes:** 5m, 15m, 1h.  
- **Definition:** `PBTime = number of bars in pullback`; `ImpTime = number of bars in impulse`. Factor = `PBTime / ImpTime`.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Practitioner price-action / Elliott / Market Profile; no robust public OOS.  
- **Source / rating:** Price-action books, Market Profile. **Anecdotal**.  
- **Decay risk:** Time-of-day dependence; lunchtime chop distorts duration.

### 8. Pullback holds anchored VWAP
- **Trend types:** 2, 6.  
- **Direction:** In uptrend, pullback low above anchored VWAP from day low / trend start increases resumption. In downtrend, bounce high below anchored VWAP from day high / trend start increases continuation down.  
- **Timeframes:** 1m–1h; claimed multi-timeframe.  
- **Definition:** Anchor VWAP at trend start or day low/high. At decision moment, check whether pullback extreme stayed on trend-favorable side of AVWAP. Optionally require close back on trend side.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Practitioner VWAP / Wyckoff literature; no strong academic OOS. This is the exact type of refinement often claimed but rarely formally tested.  
- **Source / rating:** VWAP practitioner literature; Wyckoff/VSA. **Weak / anecdotal**.  
- **Decay risk:** VWAP benchmark crowding; algos fade obvious VWAP touches.

### 9. Distance from session VWAP / overextension
- **Trend types:** 3, 4, 7, 8, 9.  
- **Direction:** Far above/below VWAP increases stall / mean-reversion / range-hold probability; near VWAP reduces overextension risk.  
- **Timeframes:** 1m–1h.  
- **Definition:** `VWAPdist = (P_t - VWAP_t) / ATR_N` or `z(P - VWAP)`. Extreme positive/negative values predict reversion or stall.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Statistical arbitrage and mean-reversion literature; Gatev et al. pairs trading, Avellaneda & Lee PCA stat arb. Effects have decayed and are not specifically index trend continuation.  
- **Source / rating:** Avellaneda & Lee, 2010; Gatev, Goetzmann, Rouwenhorst, 2006. **Moderate for mean reversion, weak for trend outcome**.  
- **Decay risk:** Heavily arbitraged; post-2008 decay in simple stat arb.

### 10. VWAP slope alignment
- **Trend types:** 1, 2, 5, 6 if aligned; 3, 4 if divergent.  
- **Direction:** Price above rising VWAP with VWAP slope increasing supports up continuation; price below falling VWAP supports down continuation. Divergence increases stall risk.  
- **Timeframes:** 5m–1h.  
- **Definition:** Slope of VWAP over last `k` bars: `VWAPslope_t = VWAP_t - VWAP_{t-k}`. Signal = `sign(P - VWAP) == sign(VWAPslope)` and `|VWAPslope|` above threshold.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Practitioner; no robust academic OOS.  
- **Source / rating:** VWAP/institutional benchmark literature. **Weak / anecdotal**.  
- **Decay risk:** VWAP execution algos make simple VWAP rules crowded.

### 11. Bar overlap / choppiness index
- **Trend types:** 9 more likely; 1, 5 less likely when overlap high.  
- **Direction:** High bar overlap indicates range/chop; low overlap indicates cleaner trend.  
- **Timeframes:** 5m–1h.  
- **Definition:** Overlap between consecutive bars: `Overlap_t = max(0, min(H_t,H_{t-1}) - max(L_t,L_{t-1})) / ATR_N`; average over `k` bars.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Market Profile / auction theory / price action; no strong academic OOS.  
- **Source / rating:** Dalton, Steidlmayer, price-action literature. **Anecdotal**.  
- **Decay risk:** Time-of-day seasonality: lunchtime naturally increases overlap.

### 12. Impulse concentration: share of move from few large bars
- **Trend types:** 3, 4, 7, 8.  
- **Direction:** If most of the impulse came from one/two large bars, exhaustion/stall/reversal more likely. Broad participation across many bars supports continuation.  
- **Timeframes:** 1m–15m.  
- **Definition:** In impulse window, compute absolute bar returns. `Concentration = (sum top 2 absolute returns) / (sum all absolute returns)`. High concentration = fragile move.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Jump/exhaustion claims in practitioner literature; academic jump literature supports signed jumps matter but not directly this intraday trend rule.  
- **Source / rating:** Patton & Sheppard on signed jumps/vol; practitioner. **Weak**.  
- **Decay risk:** News jumps can continue despite concentration; false exhaustion signals common.

### 13. Move speed / velocity z-score
- **Trend types:** 3, 4, 7, 8.  
- **Direction:** Extremely fast moves more likely stall or revert short-term; moderate-speed moves more likely continue.  
- **Timeframes:** 1m–15m.  
- **Definition:** `Speed_z = z( Σ_{i=t-k+1..t} r_i / (k * realized_vol_or_ATR) )`. Extreme absolute values flag exhaustion.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Short-term reversal literature (Lehmann; Lo & MacKinlay) shows extreme returns often reverse, mostly daily/weekly stocks. Intraday index evidence weaker.  
- **Source / rating:** Lehmann 1990; Lo & MacKinlay 1990. **Moderate for reversal, weak for intraday index trend**.  
- **Decay risk:** HFT and liquidity can both accelerate and fade fast moves; regime dependent.

### 14. Wick / tail rejection with volume
- **Trend types:** 3, 4, 7, 8.  
- **Direction:** Long upper wick at new high with volume predicts up stall/reversal; long lower wick at new low predicts down stall/reversal.  
- **Timeframes:** 1m–15m.  
- **Definition:** Upper-wick ratio = `(H_t - max(O_t,C_t)) / (H_t - L_t)`. Require ratio > threshold, at new high/low, and volume > `x` median. This is not a standalone candlestick pattern; it is a location + volume + tail condition.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Price-action / order-flow literature; no robust academic OOS.  
- **Source / rating:** Wyckoff / order-flow practitioner. **Anecdotal**.  
- **Decay risk:** Similar to candlestick patterns; likely weak alone.

### 15. High-volume absorption at level
- **Trend types:** 7, 8; sometimes 2 if absorption occurs in pullback.  
- **Direction:** High volume with little price progress at support/resistance increases probability support/resistance holds at least temporarily.  
- **Timeframes:** 1m–15m.  
- **Definition:** At a level, require `V_t > 2 * median(V_20)` and `|r_t| < 0.25 * ATR_N` for one or more bars.  
- **Data:** Minute OHLCV; optionally order book.  
- **Claimed evidence / sample:** Order-flow / volume profile literature; no peer-reviewed index OOS.  
- **Source / rating:** Volume Profile / auction / order-flow practitioner. **Anecdotal**.  
- **Decay risk:** Hidden liquidity and iceberg orders make visible absorption noisy.

### 16. Cumulative delta divergence
- **Trend types:** 3, 4, 7, 8.  
- **Direction:** Price makes higher high while cumulative buy/sell delta makes lower high → up move less likely to continue. Lower low with higher delta → down move less likely.  
- **Timeframes:** 1m–15m.  
- **Definition:** `CumDelta_t = Σ_{i=t-k+1..t} Delta_i`. Detect divergence: `P_t > P_prior_high` but `CumDelta_t < CumDelta_prior_high`.  
- **Data:** Tick or minute aggressor volume; paid.  
- **Claimed evidence / sample:** Order-flow practitioner; no strong academic OOS.  
- **Source / rating:** Order-flow / footprint literature. **Anecdotal / weak**.  
- **Decay risk:** Delta classification errors; passive liquidity can dominate.

### 17. Delta acceleration
- **Trend types:** 1, 2, 5, 6.  
- **Direction:** Rising delta in trend direction supports continuation; falling delta suggests weakening.  
- **Timeframes:** 1m–15m.  
- **Definition:** Slope of cumulative delta over last `k` bars: `DeltaSlope_t = CumDelta_t - CumDelta_{t-k}`. Same sign as trend = continuation.  
- **Data:** Aggressor volume; paid.  
- **Claimed evidence / sample:** Practitioner order-flow; little formal evidence.  
- **Source / rating:** Order-flow literature. **Anecdotal**.  
- **Decay risk:** HFT order flow can create false acceleration.

### 18. Top-book depth imbalance
- **Trend types:** 1, 2, 5, 6, 10, 11.  
- **Direction:** More bid depth than ask depth supports up continuation; more ask depth supports down continuation.  
- **Timeframes:** Seconds–5m; weaker at 15m+.  
- **Definition:** `DIB_t = (Σ_bid_levels Q_b - Σ_ask_levels Q_a) / (Σ_bid_levels Q_b + Σ_ask_levels Q_a)` over top N levels.  
- **Data:** L2 order book; paid.  
- **Claimed evidence / sample:** Order book literature (Cont et al.; Biais et al.) finds depth imbalance predicts short-horizon moves. Strong at micro horizons.  
- **Source / rating:** Cont et al. 2014; Biais, Hillion, Spatt 1995. **Strong short-term, weak at higher timeframes**.  
- **Decay risk:** Spoofing/layering, iceberg orders, queue dynamics.

### 19. Depth-weighted book slope
- **Trend types:** 1, 2, 5, 6.  
- **Direction:** Depth-weighted bid pressure supports up; ask pressure supports down.  
- **Timeframes:** Seconds–5m.  
- **Definition:** Weight depth by distance from mid: `Slope = Σ price_distance * size_bid - Σ price_distance * size_ask`, normalized.  
- **Data:** L2/L3 order book; paid.  
- **Claimed evidence / sample:** Microstructure / algo trading textbooks; empirical evidence moderate at very short horizons.  
- **Source / rating:** Cartea, Jaimungal, Penalva, *Algorithmic and High-Frequency Trading*, 2015. **Moderate**.  
- **Decay risk:** Highly sensitive to data quality and latency.

### 20. Spread width z-score
- **Trend types:** 3, 4, 7, 8, 9.  
- **Direction:** Wide spreads indicate liquidity withdrawal; continuation less reliable, stall/reversal more likely. Tight spreads support clean continuation.  
- **Timeframes:** 1m–1h.  
- **Definition:** `Spread_z = z((ask_t - bid_t) / mid_t)`. Use trailing same time-of-day baseline.  
- **Data:** Quotes; paid for full history.  
- **Claimed evidence / sample:** Liquidity literature shows spreads predict volatility and transaction costs; not a strong directional predictor alone.  
- **Source / rating:** Amihud 2002; Corwin & Schultz 2012. **Moderate regime factor, weak directional factor**.  
- **Decay risk:** Decimalization and HFT compressed spreads; crisis/lunchtime effects remain.

### 21. Kyle lambda / intraday price impact
- **Trend types:** 1, 2, 5, 6 when signed flow persists; high lambda also flags fragility.  
- **Direction:** Rising price impact with signed flow can confirm informed flow, but also makes trend more fragile.  
- **Timeframes:** 1m–15m.  
- **Definition:** Rolling regression `r_t = α + λ * signed_volume_t + ε`; `λ` = slope. Use sign of flow and level/change of λ.  
- **Data:** Trades + volume; paid.  
- **Claimed evidence / sample:** Hasbrouck and related microstructure work show trade flow contains information; lambda is a standard information proxy.  
- **Source / rating:** Hasbrouck, 1991; Kyle framework. **Moderate**.  
- **Decay risk:** Lambda unstable in index markets with arbitrage and ETF flows.

### 22. Amihud intraday illiquidity
- **Trend types:** Regime factor affecting all 1–11.  
- **Direction:** High illiquidity makes trend outcomes less predictable; moves can be larger but noisier.  
- **Timeframes:** 1m–1h.  
- **Definition:** `Illiq_t = mean(|r_i| / dollar_volume_i)` over rolling window.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Amihud 2002 daily liquidity measure; intraday adaptations common.  
- **Source / rating:** Amihud, 2002. **Moderate as regime, weak as directional factor**.  
- **Decay risk:** Liquidity migrated across venues; index markets usually highly liquid except stress.

### 23. VPIN / volume-synchronized toxicity
- **Trend types:** 3, 4, 7, 8, 9.  
- **Direction:** High toxicity is claimed to raise reversal / chop / volatility risk.  
- **Timeframes:** 1m–15m.  
- **Definition:** Bucket trades into fixed volume buckets; classify buy/sell volume; compute toxicity as absolute imbalance averaged over buckets.  
- **Data:** Tick trades; paid.  
- **Claimed evidence / sample:** Easley, López de Prado, O’Hara claim VPIN predicted flash-crash toxicity. Andersen & Bondarenko contest this and find standard volatility measures do as well or better.  
- **Source / rating:** Easley et al. 2012; Andersen & Bondarenko 2014. **Weak / contested**.  
- **Decay risk:** Methodology-sensitive; heavily debated.

### 24. Opening auction imbalance
- **Trend types:** 1, 2, 5, 6, 10, 11 for first minutes.  
- **Direction:** Buy imbalance at open supports up continuation after open; sell imbalance supports down continuation.  
- **Timeframes:** 1m–15m after 09:30.  
- **Definition:** Exchange-published opening imbalance (buy not held vs sell not held) normalized by expected volume; sign predicts first-move direction.  
- **Data:** Exchange imbalance feeds; often paid.  
- **Claimed evidence / sample:** Exchange and practitioner studies; academic evidence mixed but positive for very short horizons.  
- **Source / rating:** Cboe/NYSE opening imbalance documentation; auction microstructure literature. **Moderate / weak**.  
- **Decay risk:** HFT anticipates imbalances; effect concentrated in first seconds/minutes.

### 25. MOC imbalance
- **Trend types:** 1, 5, 10, 11 into the close.  
- **Direction:** Buy MOC imbalance supports up pressure into close; sell MOC imbalance supports down pressure.  
- **Timeframes:** Last 30–60m.  
- **Definition:** Exchange-published Market-on-Close imbalance; z-score vs trailing 20 days.  
- **Data:** Exchange imbalance feeds; paid/delayed.  
- **Claimed evidence / sample:** Practitioner/exchange; effect strongest near close and on expiration days. Not strongly peer-reviewed.  
- **Source / rating:** NYSE/Cboe imbalance data; practitioner. **Moderate / weak**.  
- **Decay risk:** Market makers hedge/improve execution; effect may be arbitraged quickly.

### 26. Leveraged ETF expected rebalancing flow
- **Trend types:** 1, 5 into the close.  
- **Direction:** After an up day, leveraged long ETFs tend to buy more into close; after down day, sell. Inverse ETF flows can reinforce same-direction pressure via formula.  
- **Timeframes:** Last 30–60m.  
- **Definition:** For each leveraged ETF: `Trade_i ≈ AUM_i * L_i * (L_i - 1) * r_index_day`, positive = buy, negative = sell. Sum across SPX/SPY leveraged ETFs.  
- **Data:** ETF AUM, leverage, index return; mostly free/paid mixed.  
- **Claimed evidence / sample:** Hillert, Jacobs, Müller show leveraged ETF rebalancing affects near-close returns and liquidity; sample mainly 2005–2011.  
- **Source / rating:** Hillert, Jacobs, Müller, RFS 2016. **Moderate**.  
- **Decay risk:** Market makers anticipate flows; ETF ecosystem changed; effect may be smaller now.

---

# B. Options, dealer hedging, 0DTE flow

### 27. Dealer gamma exposure sign (GEX)
- **Trend types:** Positive GEX: 9 more likely, 1/5/10/11 less likely. Negative GEX: 1/5/10/11 more likely, 9 less likely.  
- **Direction:** Positive dealer gamma dampens moves and favors mean reversion; negative dealer gamma amplifies moves and favors trend continuation/breakouts.  
- **Timeframes:** 5m–1h; regime factor.  
- **Definition:** Compute GEX from SPX/SPY option chains using OI and gamma formula above. Classify positive/negative relative to threshold.  
- **Data:** Option OI, greeks, strikes/expiries; usually paid (ORATS, OptionMetrics, Cboe).  
- **Claimed evidence / sample:** Barbon & Buraschi show option hedging affects volatility/returns; SqueezeMetrics practitioner evidence. Sample mostly pre-0DTE or early 0DTE.  
- **Source / rating:** Barbon & Buraschi, *Gamma Fragility*; SqueezeMetrics GEX research. **Moderate but assumption-dependent**.  
- **Decay risk:** 0DTE changed OI/gamma dynamics; dealer-position assumptions may be wrong; crowding.

### 28. Distance to gamma flip
- **Trend types:** Near flip: 3, 4, 9 more likely. Far into negative gamma: 1, 5, 10, 11 more likely.  
- **Direction:** Near the price where GEX changes sign, chop/reversal risk rises; away from flip in negative gamma, trends can extend.  
- **Timeframes:** 15m–1h.  
- **Definition:** Recompute GEX across price grid; find nearest price where GEX = 0. Factor = `|spot - flip| / ATR_N`.  
- **Data:** Option OI/greeks; paid.  
- **Claimed evidence / sample:** Practitioner (SqueezeMetrics, dealers’ gamma maps); limited peer-reviewed OOS.  
- **Source / rating:** SqueezeMetrics / dealer research. **Weak / moderate**.  
- **Decay risk:** Flip levels crowded; intraday OI changes and 0DTE flows can move flip rapidly.

### 29. 0DTE net gamma
- **Trend types:** Negative 0DTE dealer gamma: 1, 5, 10, 11 more likely. Positive: 9 more likely.  
- **Direction:** Large near-term negative gamma can accelerate intraday moves; positive gamma can pin/chop.  
- **Timeframes:** 1m–1h, especially after 10:00 and into close.  
- **Definition:** Compute GEX using only options expiring today. Track sign and level relative to trailing distribution.  
- **Data:** 0DTE option OI, IV, greeks; paid.  
- **Claimed evidence / sample:** Recent papers/practitioner research on 0DTE find intraday effects, but sample is short (post-2020/2022) and OOS limited.  
- **Source / rating:** Dim, Eraker, Vilkov, *The Market for 0DTE Options*; Cboe 0DTE research. **Moderate early / weak OOS**.  
- **Decay risk:** Very new; market structure still adapting; OI intraday changes matter.

### 30. 0DTE customer buy/sell imbalance
- **Trend types:** 1, 2, 5, 6, 10, 11 depending on side and dealer positioning.  
- **Direction:** Net customer call buying, if dealers are likely short gamma, can support up continuation; net put buying can support down continuation. Opposite if dealers are long gamma.  
- **Timeframes:** 1m–1h.  
- **Definition:** Delta-adjusted option flow: `OptFlow = Σ side_i * delta_i * volume_i * 100`, where `side=+1` for customer buy, `-1` for customer sell. Separate calls/puts and 0DTE.  
- **Data:** Options prints with buyer/seller side or open/close; paid (Unusual Whales, S3, Cboe, etc.).  
- **Claimed evidence / sample:** Vendor and practitioner research; limited academic OOS.  
- **Source / rating:** Cboe / Unusual Whales / S3 research. **Weak / moderate**.  
- **Decay risk:** Side inference unreliable; dealers may be on other side; 0DTE flow can reverse quickly.

### 31. Strike open-interest pinning
- **Trend types:** 9 more likely; 3, 4 near strikes; 10, 11 less likely into expiration.  
- **Direction:** Large OI at nearby strikes increases pinning/range-hold probability, especially on expiration.  
- **Timeframes:** 15m–1h, expiry days.  
- **Definition:** `PinRatio = OI_nearest_strike / total_nearby_OI`; or distance of spot to largest OI strike in ATR units.  
- **Data:** Option OI; paid/free delayed.  
- **Claimed evidence / sample:** Ni, Pearson, Poteshman find stock prices cluster near option strikes around expiration; sample older, equities.  
- **Source / rating:** Ni, Pearson, Poteshman, JFE 2005. **Moderate but old**.  
- **Decay risk:** Weekly/0DTE options changed pinning; index pinning may differ from single stocks.

### 32. Short-dated skew change
- **Trend types:** Rising put skew: 5, 6 more likely, 7, 8 less likely. Falling put skew: 1, 2, 8 more likely.  
- **Direction:** Rapid steepening of put skew signals downside fear/hedging demand; supports down continuation or bounce failure. Flattening supports upside.  
- **Timeframes:** 5m–1h.  
- **Definition:** `Skew = IV_25Δ_put - IV_25Δ_call` for nearest/0DTE/1DTE. Factor = `ΔSkew` over last 15–30 minutes.  
- **Data:** Option quotes/IV; paid.  
- **Claimed evidence / sample:** Option skew literature shows skew contains crash-risk info, mostly daily. Intraday index evidence weak.  
- **Source / rating:** Golez; Kelly et al.; practitioner option research. **Weak / moderate**.  
- **Decay risk:** Skew moves can be liquidity/noise; 0DTE skew unstable.

### 33. IV surprise residual vs underlying move
- **Trend types:** Risk-off continuation: 4, 5, 6; support/reversal: 7, 8 depending sign.  
- **Direction:** If IV rises more than normal for a down move, downside pressure/bounce failure more likely. If IV falls on rally, rally may be fragile; if IV falls with rally strongly, can support continuation.  
- **Timeframes:** 5m–1h.  
- **Definition:** Regress `ΔIV` on `r_SPY` over trailing days; residual = actual `ΔIV - fitted`. Use z-score of residual.  
- **Data:** Option quotes/IV and SPY; paid.  
- **Claimed evidence / sample:** Practitioner vol-flow research; limited academic intraday OOS.  
- **Source / rating:** Rubner/vol-flow practitioner; dealer notes. **Weak**.  
- **Decay risk:** IV changes affected by supply/demand, not only directional fear.

### 34. Vanna flow
- **Trend types:** 7, 8 for support/reversal; opposite for downside.  
- **Direction:** Positive dealer vanna flow with falling IV can create dealer buying/support; negative vanna flow with rising IV can create dealer selling/pressure.  
- **Timeframes:** 15m–1h.  
- **Definition:** `VannaFlow_t = 100 * Σ side_i * OI_i * Vanna_i * ΔIV_i`.  
- **Data:** Option greeks, IV changes, OI; paid.  
- **Claimed evidence / sample:** Practitioner vanna/charm models; limited peer-reviewed evidence.  
- **Source / rating:** Rubner research; dealer hedging notes. **Weak / moderate**.  
- **Decay risk:** Assumption-heavy; OI changes and 0DTE complicate vanna estimates.

### 35. Charm flow into the close
- **Trend types:** 1, 5, 10, 11 depending on sign, especially last hour.  
- **Direction:** Charm-driven delta decay can create predictable buying or selling pressure near close, especially with 0DTE/short-dated options.  
- **Timeframes:** Last 1–2 hours.  
- **Definition:** `CharmFlow_t = 100 * Σ side_i * OI_i * Charm_i * Δt`. Positive/negative sign maps to dealer buy/sell pressure under assumption.  
- **Data:** Option greeks/OI; paid.  
- **Claimed evidence / sample:** Practitioner; little formal OOS.  
- **Source / rating:** Rubner; dealer flow research. **Weak**.  
- **Decay risk:** Very model-dependent; 0DTE charm is fast-moving.

### 36. Option customer flow net delta
- **Trend types:** 1, 2, 5, 6, 10, 11.  
- **Direction:** Net customer call buying / positive delta flow supports up continuation; net put buying supports down continuation, conditional on dealer positioning.  
- **Timeframes:** 5m–1h.  
- **Definition:** `NetOptDelta = Σ (buy_side_delta_volume - sell_side_delta_volume) * 100` across SPX/SPY options.  
- **Data:** Options trade prints with side; paid.  
- **Claimed evidence / sample:** Ni, Pearson, Poteshman, White find option activity can convey information about future stock returns; intraday index OOS limited.  
- **Source / rating:** Ni et al., *Does Option Trading Convey Stock Price Information?*, JFE 2021. **Moderate for daily, weak intraday**.  
- **Decay risk:** Side inference; option flow may hedge existing equity positions rather than directional view.

### 37. Put/call open-interest dealer delta regime
- **Trend types:** Regime: affects 1, 5, 9.  
- **Direction:** Net short put/call dealer delta regimes can change hedging pressure; generally, fragile positioning can increase trend or pin depending on gamma.  
- **Timeframes:** 1h/daily regime applied intraday.  
- **Definition:** Compute net delta from OI: `NetDeltaOI = Σ side_i * OI_i * delta_i * 100`. Use z-score.  
- **Data:** Option OI/greeks; paid.  
- **Claimed evidence / sample:** Practitioner positioning models; limited peer-reviewed OOS.  
- **Source / rating:** SqueezeMetrics / dealer research. **Weak**.  
- **Decay risk:** OI daily, not real-time; dealer side assumptions uncertain.

---

# C. Levels, location, gaps, auction structure

### 38. Prior-day high/low reaction
- **Trend types:** 3, 4, 7, 8 when rejected; 1, 5, 10, 11 when accepted.  
- **Direction:** Failure to make progress after touching PDH/PDL increases rejection; acceptance beyond level increases continuation.  
- **Timeframes:** 5m–1h.  
- **Definition:** Distance to prior day high/low in ATR units; after touch, require `n` bars closing back inside for rejection or `n` bars holding outside for acceptance.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Market Profile / support-resistance practitioner; Lo, Mamaysky, Wang support daily TA patterns but not specifically intraday index levels.  
- **Source / rating:** Lo et al. 2000 for daily patterns; Market Profile. **Weak intraday**.  
- **Decay risk:** Obvious levels hunted by algos; false breaks common.

### 39. Overnight high/low acceptance/rejection
- **Trend types:** Acceptance: 10, 11. Rejection: 3, 4, 7, 8.  
- **Direction:** Holding above overnight high or below overnight low supports breakout continuation; quick return inside supports fade.  
- **Timeframes:** 1m–15m around regular session open.  
- **Definition:** Overnight high/low from Globex/premarket. Define acceptance: price stays beyond level for `n` minutes or `n` bars. Rejection: close back inside within `n` bars.  
- **Data:** Futures or SPY premarket/overnight bars; often paid.  
- **Claimed evidence / sample:** Market Profile / auction theory; no strong academic OOS.  
- **Source / rating:** Dalton, Markets in Profile. **Anecdotal**.  
- **Decay risk:** Overnight session liquidity differs from RTH; false signals around news.

### 40. Opening gap size and fade tendency
- **Trend types:** 3, 4, 7, 8 for large-gap fade; 1, 5 for small gap + confirming flow.  
- **Direction:** Large gaps are more likely to partially fade early unless confirmed by news/order flow.  
- **Timeframes:** First 30–60m.  
- **Definition:** `Gap = (Open_t - PriorClose) / ATR_N`. Large absolute gap > threshold; test first-hour return opposite gap.  
- **Data:** Minute/daily OHLC.  
- **Claimed evidence / sample:** Asquith, Oman, Safaya reassess stock price gaps; gap filling exists but profitability weak after costs. Index evidence not strong.  
- **Source / rating:** Asquith et al., 2013. **Weak / moderate**.  
- **Decay risk:** Gaps increasingly driven by overnight news/futures; simple fade dangerous.

### 41. Round-number proximity
- **Trend types:** 3, 4, 7, 8, 9.  
- **Direction:** Near major round numbers, reactions/stalls/reversals more likely.  
- **Timeframes:** 1m–1h.  
- **Definition:** Distance to nearest 5/10/25/50 point level for SPY/SPX/ES, normalized by ATR.  
- **Data:** OHLC.  
- **Claimed evidence / sample:** Niederhoffer & Osborne and Osler show order clustering/psychological levels; effect is modest and market-specific.  
- **Source / rating:** Niederhoffer & Osborne 1966; Osler 2003. **Weak / moderate**.  
- **Decay risk:** Decimalization and algos reduced but did not eliminate clustering.

### 42. Prior-day value-area acceptance/rejection
- **Trend types:** Rejection: 9. Acceptance outside: 10, 11.  
- **Direction:** If price moves outside prior value area but returns inside, range hold more likely. If it accepts outside, break direction more likely.  
- **Timeframes:** 5m–1h.  
- **Definition:** Build prior-day volume profile; value area = 70% of volume around POC. Test acceptance/rejection rules.  
- **Data:** Minute price/volume; paid/free depending source.  
- **Claimed evidence / sample:** Market Profile / auction market theory; no robust academic OOS.  
- **Source / rating:** Dalton/Steidlmayer. **Anecdotal**.  
- **Decay risk:** Volume profile construction choices heavily affect signals.

### 43. Liquidity-pool stop-run / sweep
- **Trend types:** 3, 4, 7, 8; then opposite continuation.  
- **Direction:** A brief break of clustered swing highs/lows followed by fast return can precede reversal.  
- **Timeframes:** 1m–15m.  
- **Definition:** Identify clusters of swing highs/lows within tolerance. Sweep = price breaks level by < 0.25 ATR and closes back within `n` bars.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Price-action/stop-hunt literature; no academic OOS.  
- **Source / rating:** Practitioner. **Anecdotal**.  
- **Decay risk:** Many true breakouts initially look like sweeps.

### 44. False breakout failure
- **Trend types:** 10, 11 if true breakout; 3, 4, 7, 8 then opposite if failed breakout.  
- **Direction:** Breakout that fails back inside within a few bars raises probability of move opposite the breakout.  
- **Timeframes:** 5m–1h.  
- **Definition:** Range high/low over last `N` bars. Breakout = close beyond. Failure = close back inside within `M` bars.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Bulkowski pattern statistics; not peer-reviewed, survivorship/selection issues.  
- **Source / rating:** Bulkowski, Encyclopedia of Chart Patterns. **Weak / anecdotal**.  
- **Decay risk:** False-break rules crowded; HFT liquidity traps.

### 45. Range age / compression
- **Trend types:** 9 while range holds; 10, 11 magnitude after break.  
- **Direction:** Longer, tighter ranges increase breakout magnitude, not direction. Direction should come from flow/news/regime.  
- **Timeframes:** 15m–1h.  
- **Definition:** `RangeAge = bars since last expansion > 0.5 ATR`; `RangeWidth = (max_high - min_low) / ATR`. High age + low width = compression.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Volatility clustering and auction theory; evidence stronger for volatility magnitude than direction.  
- **Source / rating:** Admati & Pfleiderer 1988; Foster & Viswanathan 1990; practitioner. **Moderate for vol, weak for direction**.  
- **Decay risk:** Compression can persist longer than expected; false breakouts common.

### 46. Range midpoint control
- **Trend types:** 10, 11 direction; 9 while unresolved.  
- **Direction:** Side that holds above/below range midpoint for consecutive bars has higher break probability.  
- **Timeframes:** 5m–1h.  
- **Definition:** Range midpoint = `(range_high + range_low)/2`. Factor = sign of closes relative to midpoint for `k` bars.  
- **Data:** Minute OHLCV.  
- **Claimed evidence / sample:** Market Profile/practitioner; no strong OOS.  
- **Source / rating:** Auction theory. **Anecdotal**.  
- **Decay risk:** Midpoint rules can be noise in low-volume ranges.

---

# D. Cross-market, breadth, macro-asset signals

### 47. ES futures lead-lag vs SPY
- **Trend types:** 1, 2, 5, 6, 10, 11 at very short horizons.  
- **Direction:** If ES moves first and SPY has not yet moved, SPY is more likely to follow.  
- **Timeframes:** Seconds–5m; weak at 15m+.  
- **Definition:** Rolling cross-correlation or regression: `corr(ES_{t-Δ}, SPY_t)` vs `corr(SPY_{t-Δ}, ES_t)`. Use ES return as predictor when ES leads.  
- **Data:** ES and SPY tick/minute; paid for clean timestamps.  
- **Claimed evidence / sample:** Price discovery literature finds futures often lead cash/index ETFs; effect is small after costs and latency.  
- **Source / rating:** Hasbrouck, 1995; related price-discovery studies. **Strong micro, weak economically at minute bars**.  
- **Decay risk:** Arbitrage compressed leads; remaining edge requires low latency.

### 48. Futures-cash basis dislocation
- **Trend types:** 3, 4, 7, 8 when basis extreme; can support short-term convergence.  
- **Direction:** Rich futures premium may create selling/convergence pressure; deep discount may create buying/convergence pressure.  
- **Timeframes:** 1m–15m.  
- **Definition:** `Basis = F_t - S_t * exp((r - d) * τ)`. Use z-score vs trailing distribution.  
- **Data:** Futures, index/ETF, rates, dividend estimates; mostly paid.  
- **Claimed evidence / sample:** Index arbitrage literature; effects stronger pre-HFT, now small.  
- **Source / rating:** MacKinlay & Ramaswamy 1988; index arbitrage studies. **Weak / moderate**.  
- **Decay risk:** Arbitrage very fast; basis often reflects funding/dividend assumptions.

### 49. QQQ / IWM / RSP leadership divergence
- **Trend types:** 1, 2 if leadership confirms; 3, 4 if divergence.  
- **Direction:** SPY uptrend with QQQ/RSP confirming is more likely to continue; SPY high with laggards weakening increases stall risk.  
- **Timeframes:** 5m–1h.  
- **Definition:** Relative strength: `RS = P_QQQ / P_SPY` or `P_RSP / P_SPY`. Use slope/z-score over `k` bars.  
- **Data:** ETF minute bars; paid/free mixed.  
- **Claimed evidence / sample:** Breadth/leadership practitioner; academic evidence limited.  
- **Source / rating:** Market breadth literature. **Weak**.  
- **Decay risk:** Mega-cap concentration changes leadership relationships.

### 50. Sector breadth percentage
- **Trend types:** 1, 2, 5, 6 when confirming; 3, 4 when diverging.  
- **Direction:** High percent of sectors positive supports up continuation; low breadth at new high supports stall/reversal. Inverse for down.  
- **Timeframes:** 5m–1h.  
- **Definition:** Percent of S&P sectors or SPY components above their intraday VWAP or positive over last `k` bars.  
- **Data:** Sector ETFs or constituents; paid for constituents.  
- **Claimed evidence / sample:** Breadth indicators in practitioner research; weak formal evidence.  
- **Source / rating:** Breadth/Market Profile literature. **Weak**.  
- **Decay risk:** Index concentration reduces breadth usefulness.

### 51. NYSE TICK extremes
- **Trend types:** 3, 4, 7, 8.  
- **Direction:** Extreme positive TICK can mark short-term buying exhaustion; extreme negative TICK can mark selling exhaustion.  
- **Timeframes:** 1m–15m.  
- **Definition:** TICK = number of NYSE issues on uptick minus downtick. Use z-score or fixed thresholds (e.g., ±800/±1000).  
- **Data:** NYSE TICK; usually paid.  
- **Claimed evidence / sample:** Practitioner; no strong academic OOS.  
- **Source / rating:** Market internals literature. **Anecdotal / weak**.  
- **Decay risk:** Market composition changes; TICK less representative of SPX.

### 52. Advance-decline issues
- **Trend types:** 1, 2, 5, 6 when confirming; 3, 4 when diverging.  
- **Direction:** Rising advancing issues supports up continuation; rising declining issues supports down continuation.  
- **Timeframes:** 5m–1h.  
- **Definition:** `ADD = adv_issues - dec_issues`; use intraday level/change and z-score.  
- **Data:** Exchange breadth; paid.  
- **Claimed evidence / sample:** Practitioner; weak academic evidence.  
- **Source / rating:** Breadth literature. **Weak**.  
- **Decay risk:** Index concentration; fewer NYSE-listed names.

### 53. Arms Index / TRIN
- **Trend types:** 3, 4, 7, 8 as contrarian exhaustion.  
- **Direction:** Extreme low TRIN often interpreted as overbought; extreme high as oversold. Evidence weak.  
- **Timeframes:** 5m–1h.  
- **Definition:** `TRIN = (Adv/Dec issues) / (AdvVol/DecVol)`. Use extremes/z-score.  
- **Data:** Exchange breadth/volume; paid.  
- **Claimed evidence / sample:** Practitioner; little robust OOS.  
- **Source / rating:** Arms Index literature. **Anecdotal**.  
- **Decay risk:** Volume concentration and ETFs distort TRIN.

### 54. VIX / RVOL regime
- **Trend types:** Regime factor: high RVOL makes 3, 4, 7, 8 more likely and continuation less predictable; low RVOL can support cleaner 1, 5 or 9 depending gamma.  
- **Direction:** High realized vol relative to norm reduces predictability and increases reversal/chop risk.  
- **Timeframes:** 15m–1h regime; applied intraday.  
- **Definition:** `RVOL = realized_vol_30m / median_same_TOD_20d`. Combine with VIX z-score.  
- **Data:** Minute bars + VIX; mostly free/paid mixed.  
- **Claimed evidence / sample:** Volatility clustering literature; momentum crash literature shows high-vol regimes hurt trend strategies.  
- **Source / rating:** Engle/Bollerslev; Daniel & Moskowitz 2016. **Moderate regime factor**.  
- **Decay risk:** Regime thresholds unstable; vol compresses/expands structurally.

### 55. VIX futures curve shape
- **Trend types:** Regime: affects 3, 4, 7, 8, 9.  
- **Direction:** Backwardation/stress regimes increase fragility and reversal potential; contango usually calmer/range or trend depending gamma.  
- **Timeframes:** Intraday changes, daily regime.  
- **Definition:** `Curve = VIX_front_future / VIX_second_future - 1`. Backwardation if negative. Use z-score/change.  
- **Data:** VIX futures; delayed free or paid.  
- **Claimed evidence / sample:** Cboe/vol literature; mostly daily, weak intraday direction.  
- **Source / rating:** Whaley 2000; Cboe research. **Weak / moderate**.  
- **Decay risk:** Curve reacts to macro; not a clean intraday timing signal.

### 56. Extreme intraday VIX spike
- **Trend types:** 7, 8 after capitulation; also 3, 4 for trend stall.  
- **Direction:** Very large VIX spikes concurrent with index declines can mark short-term exhaustion/support; can also precede continued stress if accompanied by flow.  
- **Timeframes:** 5m–1h.  
- **Direction definition:** `ΔVIX_z = z(VIX_t - VIX_{t-k})`. Extreme positive values flag capitulation/reversal risk.  
- **Data:** VIX index; free delayed.  
- **Claimed evidence / sample:** Volatility literature; directional timing weak.  
- **Source / rating:** Whaley; Giot; practitioner. **Weak**.  
- **Decay risk:** VIX moves concurrent with SPY; lag/lead unstable.

### 57. Rates / dollar risk-off co-movement
- **Trend types:** Risk-off: 4, 5, 6. Risk-on: 1, 2, 8.  
- **Direction:** Sharp rise in 10Y yield or DXY with equity weakness supports down continuation/bounce failure; falling yields/dollar can support equity bounce.  
- **Timeframes:** 5m–1h, especially macro days.  
- **Definition:** `RatesShock = z(Δ10Y_yield_5m)`, `DXYShock = z(ΔDXY_5m)`. Combine sign with SPY direction.  
- **Data:** Treasury yields, DXY; free/paid mixed.  
- **Claimed evidence / sample:** Cross-asset macro research; effect unstable and regime dependent.  
- **Source / rating:** Macro cross-asset literature. **Weak**.  
- **Decay risk:** Rates-equity correlation flips by regime.

---

# E. Time, calendar, macro events

### 58. First-half intraday momentum
- **Trend types:** 1, 5 into the close.  
- **Direction:** Strong first 30 minutes tends to predict same-direction last 30 minutes, especially news-driven days.  
- **Timeframes:** 30m decision horizon; can adapt to first hour.  
- **Definition:** `r_first30 = return 09:30–10:00`; predict `r_last30` sign. For intraday trend: if first hour trend is strong and not overextended, continuation into close more likely.  
- **Data:** Minute index/ETF bars; paid/free.  
- **Claimed evidence / sample:** Gao, Han, Li, Zhou find first-half return predicts last-half return in US markets; sample 1990s–2010s; statistically significant but modest economically.  
- **Source / rating:** Gao et al., *Market Intraday Momentum*, JFE 2018. **Moderate / strong academic**.  
- **Decay risk:** Crowding; 0DTE and intraday macro may alter close dynamics.

### 59. Scheduled macro surprise
- **Trend types:** 1, 2, 5, 6, 10, 11 depending on surprise sign.  
- **Direction:** Positive equity-favorable surprise supports up continuation; negative supports down continuation. Initial jump can also fade if surprise small.  
- **Timeframes:** 1m–15m around release.  
- **Definition:** Signed standardized surprise for NFP, CPI, FOMC, etc.: `(actual - consensus) / historical_surprise_std`. Event window around release.  
- **Data:** Macro calendars, consensus, actuals; free/paid.  
- **Claimed evidence / sample:** Andersen, Bollerslev, Diebold, Vega show real-time macro news causes jumps/volatility in futures/FX; direction effect strongest for clear surprises.  
- **Source / rating:** Andersen et al., JFE 2007. **Strong for volatility, moderate for direction**.  
- **Decay risk:** HFT reacts in milliseconds; retail-scale testing difficult.

### 60. FOMC / pre-FOMC drift and post-statement behavior
- **Trend types:** Pre-FOMC: 1 often; post-statement: 3, 4, 7, 8 or continuation depending statement.  
- **Direction:** Equity markets have shown positive drift before FOMC announcements; post-statement reversals/drifts depend on surprise.  
- **Timeframes:** Daily regime applied to intraday last hour and statement hour.  
- **Definition:** FOMC day dummy; pre-FOMC 24h window; post-statement 30–60m window.  
- **Data:** FOMC calendar; free.  
- **Claimed evidence / sample:** Lucca & Moench document pre-FOMC drift; economically large historically, sample 1994–2011. Intraday post-statement effects less robust.  
- **Source / rating:** Lucca & Moench, JF 2015. **Moderate**.  
- **Decay risk:** Post-2015 changes in Fed communication; crowded knowledge.

### 61. Option expiration / triple-witching effects
- **Trend types:** 9 more likely near strikes; 3, 4 near expiration; 10, 11 less likely if pinned.  
- **Direction:** Expiration days can increase pinning, reversals near strikes, and late-day volume.  
- **Timeframes:** Last hour, expiry days.  
- **Definition:** Dummy for monthly/quarterly opex; distance to high-OI strikes; interaction with MOC imbalance.  
- **Data:** Option expirations/OI; free/paid.  
- **Claimed evidence / sample:** Stoll & Whaley document expiration effects; older sample, still conceptually relevant but changed by weeklies/0DTE.  
- **Source / rating:** Stoll & Whaley, 1987/1991. **Moderate old**.  
- **Decay risk:** Weeklies and 0DTE spread expiration effects across days.

### 62. Month-end / quarter-end rebalancing
- **Trend types:** 1 or 5 depending on flow; often claimed positive last-day/last-hour pressure.  
- **Direction:** Pension/rebalancing flows can create predictable end-of-month/quarter pressure, but sign varies.  
- **Timeframes:** Last 1–3 days, last hour.  
- **Definition:** Dummy for last 1–3 business days of month/quarter; interact with MOC imbalance and return.  
- **Data:** Calendar; free.  
- **Claimed evidence / sample:** Month-end effects in daily returns literature; intraday evidence weaker.  
- **Source / rating:** Lakonishok & Smidt; window-dressing literature. **Weak / moderate**.  
- **Decay risk:** Flows anticipated; timing shifts.

### 63. Day-of-week intraday seasonality
- **Trend types:** Weak effects on 1, 5, 9.  
- **Direction:** Historical claims: Monday weakness, Friday short-covering/positive close; mostly decayed.  
- **Timeframes:** Daily regime applied intraday.  
- **Definition:** Day-of-week dummies; interact with last hour or first hour.  
- **Data:** Calendar; free.  
- **Claimed evidence / sample:** Keim & Stambaugh and others document old weekend effects; largely disappeared or unstable.  
- **Source / rating:** Keim & Stambaugh 1984; Park & Irwin 2007 survey. **Weak / decayed**.  
- **Decay risk:** Crowding, market structure changes.

### 64. Overnight large-move fade
- **Trend types:** Large overnight up: 3, 4 first hour. Large overnight down: 7, 8 first hour.  
- **Direction:** Very large overnight moves without fresh intraday confirmation are more likely to fade partially.  
- **Timeframes:** First 30–60m.  
- **Definition:** Overnight return = futures or SPY premarket change vs prior close; `Overnight_z`. Large absolute values predict partial reversal unless opening flow/news confirms.  
- **Data:** Futures/premarket; paid/free mixed.  
- **Claimed evidence / sample:** Gap/overnight literature and practitioner gap-fade claims; academic OOS weak.  
- **Source / rating:** Asquith et al. gap paper; practitioner. **Weak**.  
- **Decay risk:** Overnight news can make gaps continue; dangerous standalone.

---

# F. Regime / trend-state interactions

### 65. Above/below 200-day MA as conditional regime
- **Trend types:** Above 200d: 2 more likely in uptrends; below: 6 more likely in downtrends.  
- **Direction:** Long-term regime can condition intraday pullback behavior, but MA stack alone is not enough.  
- **Timeframes:** Daily regime applied to intraday decisions.  
- **Definition:** `Regime = 1` if daily close > 200d MA, else 0. Use only as interaction with pullback/flow factors.  
- **Data:** Daily OHLC; free.  
- **Claimed evidence / sample:** Time-series momentum literature supports long-term regime effects; intraday conditional evidence weak.  
- **Source / rating:** Moskowitz, Ooi, Pedersen 2012; Daniel & Moskowitz 2016. **Moderate regime, weak standalone**.  
- **Decay risk:** MA rules crowded; regime changes slowly.

### 66. First-hour autocorrelation / trend-day regime
- **Trend types:** High persistence: 1, 5. Low persistence: 9, 3, 4.  
- **Direction:** If first-hour 5m returns persist with high signed autocorrelation, trend continuation more likely. If they alternate, range/chop more likely.  
- **Timeframes:** Decision after first hour; applies to rest of day.  
- **Definition:** Compute autocorrelation of signed 5m returns in first hour or count same-sign consecutive bars. Factor = persistence score.  
- **Data:** Minute bars; paid/free.  
- **Claimed evidence / sample:** Intraday momentum / autocorrelation literature; Gao et al. related; evidence modest.  
- **Source / rating:** Gao et al. 2018; practitioner trend-day classification. **Weak / moderate**.  
- **Decay risk:** Macro and 0DTE can change intraday persistence.

---

# 2. Factors with the best multi-timeframe candidacy

Very few factors are convincingly stable from 1m to 1h. The strongest candidates are:

1. **Order-flow imbalance / aggressor imbalance**  
   Works conceptually from seconds to minutes. Academic evidence is strongest at micro horizons. If aggregated to 5m/15m, it often still has signal but weaker. Not robust at 1h without additional context.

2. **Trend-bar volume vs counter-bar volume**  
   The idea is scalable: compare volume in direction vs against direction over any bar interval. Evidence is weaker than order-book OFI because volume lacks side, but it is easy to compute on 5m/15m/1h.

3. **Pullback volume + anchored VWAP hold**  
   Claimed to work on multiple intraday timeframes, but evidence is mostly practitioner. It is a good candidate for your scorecard because it is simple and conditional.

4. **VWAP distance / overextension**  
   Mean-reversion away from VWAP can be tested on 1m, 5m, 15m, 1h. It is more a stall/reversion factor than a continuation factor. Evidence is moderate for mean reversion generally, weak for index trend outcomes.

5. **Dealer gamma / 0DTE gamma regime**  
   Gamma regime is not timeframe-specific; it conditions all intraday bars. Evidence is newer and assumption-heavy, but it is one of the few structural factors not based purely on past price/volume.

6. **Time-of-day and macro-event regimes**  
   First-half momentum, macro releases, and close effects are defined on fixed clocks and can be tested across bar sizes, but they are not “same rule on all timeframes” in the same sense as OFI.

Important: for 1m bars, transaction costs, quote spread, and latency dominate. For 15m/1h, macro/regime and levels matter more, while microstructure factors lose edge.

---

# 3. Regimes where trend continuation is more or less predictable

## More predictable continuation
Evidence or plausible microstructure support exists for these regimes:

- **Low-to-moderate volatility, tight spreads, high liquidity**  
  Trends are less likely to be distorted by liquidity shocks. Source: Amihud; microstructure literature.

- **Negative dealer gamma / short-gamma regimes**  
  Dealer hedging can amplify directional moves, making breakouts/continuation more likely but also more violent. Source: Barbon & Buraschi; SqueezeMetrics; 0DTE research.

- **Strong first-hour persistence**  
  If early returns persist and macro/news supports the direction, intraday momentum is more likely. Source: Gao et al.

- **Order-flow confirmation**  
  Continuation is more credible when aggressor imbalance, large-trade imbalance, and depth imbalance align with price. Source: Cont et al.; Easley/O’Hara.

- **Long-term trending regime interacting with pullback factors**  
  Pullbacks in long-term uptrends may resume more often, but MA regime alone is weak. Source: time-series momentum literature.

## Less predictable continuation / more reversal or chop
- **High realized volatility / volatility shocks**  
  Signals become noisier; momentum strategies can crash. Source: Daniel & Moskowitz; volatility clustering literature.

- **Positive dealer gamma near large strikes**  
  Moves are more likely to fade; range hold/pin more likely. Source: GEX literature.

- **Macro release windows**  
  Direction can be strong if surprise is clear, but initial moves often overshoot. Source: Andersen et al.

- **Lunchtime / low liquidity**  
  Moves are less reliable and more prone to false breaks. Source: Admati & Pfleiderer; Foster & Viswanathan.

- **High spread / low depth / high toxicity**  
  Continuation less trustworthy; reversal/chop risk higher. Source: Amihud; Easley et al.; contested for VPIN.

---

# 4. Contradictions: popular claims with weak or negative evidence

1. **VPIN as a crash/reversal predictor**  
   - Claim: High VPIN predicts toxicity, crashes, reversals.  
   - Contradiction: Andersen & Bondarenko argue VPIN is not clearly superior to standard volatility measures and is sensitive to construction.  
   - Source: Easley, López de Prado, O’Hara 2012; Andersen & Bondarenko 2014.  
   - Rating: contested / weak.

2. **Simple gap-fill trading**  
   - Claim: Gaps usually fill, so fade them.  
   - Contradiction: Gaps may fill often in sample, but not reliably/profitably after costs; many gaps continue.  
   - Source: Asquith, Oman, Safaya, 2013.  
   - Rating: weak as standalone rule.

3. **Classic candlestick patterns**  
   - Claim: Candlestick reversal patterns predict intraday reversals.  
   - Contradiction: Broad TA profitability is mixed and often disappears after costs; pattern results sensitive to data mining.  
   - Source: Park & Irwin, *What Do We Know About the Profitability of Technical Analysis?*, 2007; Lo, Mamaysky, Wang 2000 gives nuanced evidence but not robust intraday edge.  
   - Rating: weak / mixed.

4. **Day-of-week effects**  
   - Claim: Monday down, Friday up, etc.  
   - Contradiction: Most calendar anomalies have decayed or are unstable.  
   - Source: Keim & Stambaugh; Park & Irwin survey.  
   - Rating: weak / decayed.

5. **Put/call ratio alone**  
   - Claim: High put/call = bullish contrarian or bearish signal.  
   - Contradiction: Without buyer/seller side, dealer positioning, and expiration context, put/call volume ratio has weak incremental predictive power.  
   - Source: Option flow literature; vendor claims often not OOS.  
   - Rating: weak.

6. **Moving averages / trend state alone**  
   - Claim: MA stack or trend state predicts continuation.  
   - Contradiction: Many simple TA rules decayed after publication and transaction costs; intraday MA signals are often weak.  
   - Source: Brock, Lakonishok, LeBaron 1992; Sullivan, Timmermann, White 1999; Park & Irwin 2007.  
   - Rating: weak standalone; may work only as interaction/regime.

7. **Opening-range breakout as a universal rule**  
   - Claim: Break of opening range predicts day direction.  
   - Contradiction: False breakouts and HFT anticipation reduce edge; your own tests agree. Literature on intraday breakouts is mixed and often cost-sensitive.  
   - Source: Practitioner studies; Park & Irwin for general TA skepticism.  
   - Rating: weak standalone.

---

## Practical testing notes for your scorecard

- Separate **directional factors** from **regime factors**. Many factors above are not predictors by themselves; they change the conditional probability of other factors.
- For every factor, test:
  1. Same-day in-sample,
  2. held-out years,
  3. sign shuffle,
  4. time shuffle preserving time-of-day,
  5. transaction-cost sensitivity, especially for 1m/5m.
- Be careful with option-side factors: OI is daily and may not reflect intraday positioning. 0DTE OI and gamma can change rapidly.
- For order-flow factors, use conservative trade classification and test with both aggressor flags and simple signed volume to see if the edge is data-dependent.