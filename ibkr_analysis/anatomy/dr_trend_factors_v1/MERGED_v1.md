# Merged factor list: what predicts the next move of an intraday trend (v1, 9 Dec 2026)

Inputs: the prompt `PROMPT_2026-12-09_deep-research_trend-type-factors_v1.md` and five answers in this folder:
deepseek-v4-pro (DS), glm-5.4 (GLM, two parts), kimi-k3 (KM), qwen3.7-max (Q7), qwen3.8-max (Q8).
None of the five models could browse. Their citations were written from memory. A model's number after its name
(e.g. "KM F51", "Q8 #58") is that model's own factor number, so each claim can be traced back.

Trend types (from the prompt): uptrend 1 continues cleanly, 2 pulls back then resumes, 3 stalls, 4 reverses down;
downtrend 5 continues, 6 bounce fails, 7 support holds, 8 reverses up; range 9 holds, 10 breaks up, 11 breaks down.

## How to read this file

- **98 distinct factors** after merging the same idea under different names. 73 are named by two or more models;
  25 are named by one model only (listed in a short table in section 3).
- **Data labels** (against what we already hold, see the prompt brief):
  - **FREE-NOW**: computable today from SPY 1-minute OHLCV 2016-2025 (and its ~800 derived inputs), daily DIX/GEX,
    previous-day VIX close, VIX9D daily, QQQ/IWM minute data, or a public calendar.
  - **FREE-WITH-PROXY**: the factor as defined needs data we lack, but a stated proxy can be built from data we hold.
  - **PAID**: needs tick-level trade direction, order book, NYSE TICK / advance-decline, ES/NQ futures, intraday or
    strike-level open interest, or full-history option trade/quote data.
  - **NOT HELD**: needs data that is not in our store and not on the paid list (bonds, dollar, sector ETFs, VVIX,
    credit). Cost not checked; some of it is likely free.
- **Test marks**:
  - **TESTED-WEAK**: the factor is one we already tested on our data and found weak.
  - **RELATED-TESTED**: close to something we tested and found weak; the factor is a refinement, not a repeat.
  - **RELATED-GAMMA**: a dealer-gamma factor. Our best result so far is low dealer gamma (GEX at or below its 6-month
    median) plus a move past expected volatility, next hour: +4 points over always-up.
- **Ratings** are each model's own (strong / moderate / weak / anecdotal). They are not checked. Q7 gives a precise
  win rate (e.g. "54%", "58%") for almost every factor; none of those numbers could be traced to a source and they
  should be treated as invented.
- **Source check**: done by web search for the main cited work of every factor named by 2+ models and every work any
  model rated strong, as far as a budget of about 40 searches allowed (45 were used). Result per work:
  CONFIRMED / WRONG DETAILS (what) / NOT FOUND. "Not searched" means no search was spent on it. Only effect sizes
  stated in an abstract or official summary found in the search are called checked; every other number is a model's
  claim. Totals and a per-model note are in section 4.

---

## 1. Factors named by two or more models

### A. How the move was made (bar structure)

**M01 Pullback depth** - FREE-NOW - not tested
- Definition: depth = (swing high - pullback low) / ATR(14), or / length of the prior leg. Use as a continuous
  variable or buckets, not as Fibonacci levels.
- Types: shallow (below ~0.5 ATR or below ~0.4 of the leg) -> 2 (6 mirrored) more likely; deep (above ~0.8-1 ATR or
  above ~0.6 of the leg) -> 3, 4 (7, 8 mirrored) more likely.
- Timeframes: 5m, 15m, 1h.
- Models (5/5): DS #18, GLM F01, KM F2, Q7 #1, Q8 #6.
- Citations: Brooks, *Trading Price Action Trends*, 2011 (GLM); Bulkowski, *Encyclopedia of Chart Patterns*,
  2000/2005 (KM, Q7, Q8); "Prado (2018)" (Q7, no title); Batchelor & Ramyar, "Magic numbers in the Dow", 2005
  (KM, as evidence AGAINST Fibonacci levels).
- Ratings: DS weak; GLM anecdotal; KM weak; Q7 moderate (with an untraced 54% vs 48% figure); Q8 anecdotal.
- Source check: Batchelor & Ramyar CONFIRMED (Cass Business School discussion paper, repository dated 2006; finds
  Fibonacci/round ratios in Dow trend legs no more often than chance). Bulkowski, Brooks: not searched (books).

**M02 Pullback speed, duration and shape** - FREE-NOW - not tested
- Definition: slope ratio = |mean bar return of pullback| / |mean bar return of prior leg|; time ratio = pullback
  bars / leg bars; overlap and body size of the counter-trend bars.
- Types: slow, overlapping, short-in-price pullback -> 2/6; fast V-shaped pullback -> 4/8; very long pullback -> 3/7.
- Timeframes: 1m to 1h.
- Models (3/5): GLM F02, KM F3, Q8 #7.
- Citations: Brooks, *Reading Price Charts Bar by Bar*, 2009 (KM); Brooks 2011 and Dalton, *Mind Over Markets* (GLM).
- Ratings: anecdotal (all three).
- Source check: not searched (books).

**M03 Pullback completion trigger (two-leg pullback, follow-through bar)** - FREE-NOW - not tested
- Definition: two counter-legs separated by a failed counter-extreme; trigger = bar closing beyond the prior bar's
  high (uptrend case) within N bars of the second leg's extreme. No follow-through -> deeper correction.
- Types: 2, 6 on trigger; 4, 8 if the second leg is much longer than the first.
- Timeframes: 1m to 15m.
- Models (2/5): GLM F04, KM F4.
- Citations: Brooks 2009 / 2011; Wyckoff tradition.
- Ratings: anecdotal (both). Source check: not searched.

**M04 Bar overlap / choppiness** - FREE-NOW - RELATED-TESTED (trending-day efficiency)
- Definition: overlap_t = max(0, min(H_t, H_t-1) - max(L_t, L_t-1)) / ATR; mean over the last k bars. Q7 uses
  |close - open| / (high - low) < 0.3 on 3 bars. GLM's variant: 3 of the last 5 bars overlapping >50% with small
  bodies at a new extreme.
- Types: high overlap -> 3, 7, 9; low overlap -> 1, 5.
- Timeframes: 1m to 1h.
- Models (5/5): DS #6, GLM F06, KM F8, Q7 #4, Q8 #11.
- Citations: Kaufman, *Trading Systems and Methods*, 1995 (Q7); Dalton / Steidlmayer (Q8); Brooks 2011 (GLM).
- Ratings: DS anecdotal; GLM anecdotal; KM weak; Q7 moderate; Q8 anecdotal.
- Note: KM argues overlap measures retracement inside the path, which the tested efficiency ratio does not.
- Source check: not searched (book).

**M05 Move concentration (share of the leg from a few big bars)** - FREE-NOW - RELATED-TESTED
- Definition: C = sum of the 2-3 largest |bar returns| in the leg / sum of all |bar returns| in the leg.
- Types: the sign is disputed. GLM, Q8: high C -> 3, 4, 7, 8 (fragile, jump-like); even spread -> 1, 5. KM: high C
  may mean impulse -> 1, 5; test both signs.
- Timeframes: 1m to 1h.
- Models (3/5): GLM F05, KM F5, Q8 #12.
- Citations: Bollerslev-Law-Tauchen jump work (GLM, no title); Coulling, *A Complete Guide to Volume Price
  Analysis*, 2013 (KM); Patton & Sheppard on signed jumps (Q8, no title).
- Ratings: GLM weak/anecdotal; KM anecdotal; Q8 weak.
- Related test: our 15-minute noise-band break "with a steady path" and 5-minute "steady push" (both reversed
  slightly) are the low-concentration side of this factor.
- Source check: not searched (no titles given).

**M06 Speed / extension z-score and consecutive-bar exhaustion** - FREE-NOW - not tested
- Definition: z = trailing 30-minute return vs the 20-day distribution for the same clock time; |z| > 2.5-3 flags
  exhaustion. Q7 variant: 5 or more consecutive same-direction bars with growing size.
- Types: extreme z -> 3, 4 (7, 8 mirrored).
- Timeframes: 1m to 15m (use mid prices or 5m+ to avoid bid-ask bounce).
- Models (3/5): GLM F09, Q7 #6, Q8 #13.
- Citations: Jegadeesh 1990; Lehmann 1990; Nagel, RFS 2012 (GLM); Lo & MacKinlay 1990 (Q8); Chan 2006 (Q7).
- Ratings: GLM weak-moderate; Q7 moderate; Q8 moderate for reversal, weak for intraday index.
- Source check: not searched (daily single-stock reversal papers; none is an index-intraday test).

**M07 Acceleration / deceleration of new extremes** - FREE-NOW - not tested
- Definition: ROC(ROC(close, 5), 5) (Q7); or time between successive new session highs growing while price still
  rises (GLM).
- Types: accelerating -> 1, 5; decelerating -> 3, 7.
- Timeframes: 5m. Models (2/5): GLM F10, Q7 #9.
- Citations: Jegadeesh & Titman 1993 "adapted intraday" (Q7). Ratings: GLM anecdotal; Q7 moderate.
- Source check: not searched.

**M08 One-timeframing** - FREE-NOW - RELATED-TESTED (trend state alone)
- Definition: count consecutive 30m (or 15m) bars each holding the prior bar's low (uptrend); 4 or more = trending
  auction; the first violation is a warning.
- Types: unbroken -> 1, 5; first break -> 3, 7.
- Timeframes: 15m to 1h. Models (2/5): GLM F07, KM F9.
- Citations: Dalton, *Mind Over Markets*; Steidlmayer. Ratings: anecdotal (both).
- Source check: book year checked under M65.

**M09 Measured-move completion** - FREE-NOW - not tested
- Definition: |length(leg 2) - length(leg 1)| / length(leg 1) < 10% at the current price.
- Types: 3, 7 (stall at target). Timeframes: 15m to 1h. Models (2/5): GLM F11, KM F10.
- Citations: Brooks 2011; Wyckoff; Bulkowski "measured move" statistics. Ratings: GLM anecdotal; KM weak.
- Source check: not searched.

**M10 Range compression before expansion** - FREE-NOW - not tested
- Definition: prior-day range / 20-day average daily range < 0.7, or range age (bars since last 0.5 ATR expansion)
  high with range width / ATR low; small overnight range.
- Types: 10, 11 (break more likely, larger) vs 9 after wide days. Predicts size more than direction.
- Timeframes: 15m to 1h, day-level. Models (3/5): GLM F68, Q8 #45, DS regime note 5.
- Citations: Admati & Pfleiderer 1988; Foster & Viswanathan 1990 (Q8). Ratings: GLM weak; Q8 moderate for size,
  weak for direction; DS anecdotal.
- Source check: not searched.

**M12 Wick rejection at an extreme, with location and volume** - FREE-NOW - RELATED-TESTED (candlesticks)
- Definition: upper-wick share = (high - max(open, close)) / (high - low) > 0.5-0.6 on the bar that makes a new
  extreme or touches a level (prior-day high/low, VWAP), with volume > 1.5x the 20-bar mean.
- Types: 3, 4 at highs (7, 8 at lows); a long lower wick at a pullback low -> 2, 6.
- Timeframes: 1m to 15m. Models (4/5): DS #19/#24/#50, KM F6, Q7 #5, Q8 #14.
- Citations: Tom Williams, *Master the Markets* (DS); Marshall, Young & Rose 2006, JBF (KM, as evidence that plain
  candlesticks fail); Alvey 2021, *Order Flow Trading* (Q7).
- Ratings: DS weak; KM weak; Q7 weak/anecdotal; Q8 anecdotal.
- Note: KM's point is that the location condition is what was never tested in the candlestick literature.
- Source check: Marshall, Young & Rose CONFIRMED (*Candlestick technical trading strategies: Can they create value
  for investors?*, Journal of Banking & Finance 30(8), 2006; the authors conclude candlestick signals have no value).

### B. Volume and order flow

**M17 Counter-trend volume vs trend volume (pullback / bounce volume dry-up)** - FREE-NOW - not tested
- Definition (pullback form, the prompt's own example): PBVR = mean volume of pullback bars / mean volume of the
  preceding impulse bars, with volume z-scored against the same clock time. Rolling form: sum of volume on
  trend-direction bars / sum on counter bars over the last 10-20 bars.
- Types: PBVR < 0.7 -> 2, 6; PBVR > 1.3 -> 4, 8. Rolling ratio > 1.5 -> 1, 5; falling ratio -> 3.
- Timeframes: 1m to 1h; claimed to work on all.
- Models (5/5): DS #2/#12/#40, GLM F03, KM F1/F12, Q7 #2, Q8 #4/#5.
- Citations: Coulling, *A Complete Guide to Volume Price Analysis*, 2013 (GLM, KM; DS wrongly names "Coulling,
  Master the Markets", which is Tom Williams' book); Weis, *Trades About to Happen*, 2013 (Q7); Edwards & Magee 1948
  (KM); Lee & Swaminathan 2000 (DS); Campbell, Grossman & Wang, QJE 1993 (GLM, Q8); Llorente, Michaely, Saar & Wang,
  RFS 2002 (GLM, KM).
- Ratings: DS weak; GLM weak; KM moderate for the volume link, weak for the ratio; Q7 moderate; Q8 moderate
  academic / weak intraday, and anecdotal/weak for the pullback form.
- Source check: Llorente et al. CONFIRMED (*Dynamic volume-return relation of individual stocks*, RFS 15(4), 2002;
  daily NYSE/AMEX stocks; trades driven by information continue, hedging trades reverse). Note the academic sign is
  mixed: GLM points out Campbell-Grossman-Wang find high-volume moves reverse. Neither is an intraday index test.

**M18 Volume trend across successive pushes (effort vs result)** - FREE-NOW - RELATED-TESTED
- Definition: slope of bar volume across the last 3 pushes to new extremes; or last 3 up-bars' mean volume < 0.8x
  the mean of the last 10 up-bars.
- Types: growing -> 1, 5; shrinking -> 3, 4, 7, 8.
- Timeframes: 1m to 1h. Models (2/5): DS #19, KM F11.
- Citations: Wyckoff; Karpoff 1987, JFQA (KM). Ratings: weak (both).
- Related test: our 5-minute steady push with no volume climax reversed slightly.
- Source check: not searched.

**M19 Volume climax at the extreme** - FREE-NOW - RELATED-TESTED
- Definition: bar volume > 3x the 20-bar mean at the leg's extreme, bar closing against the trend.
- Types: 4, 8 (DS, KM); Q7 variant: climax breakout followed by a heavy counter bar -> failure, 3, 7.
- Timeframes: 1m to 15m. Models (3/5): DS #24, KM F13, Q7 #17.
- Citations: VPA canon; Krausz (Q7); Llorente et al. 2002 (KM). Ratings: DS weak; KM weak; Q7 moderate.
- Related test: its absence was tested (5-minute push with no climax, reversed slightly).
- Source check: Llorente confirmed under M17.

**M20 Breakout volume vs the same clock-minute baseline** - FREE-NOW - RELATED-TESTED (1-hour breakouts, ORB)
- Definition: breakout-bar volume / 20-day mean volume for the same minute; z > 2 -> follow-through (GLM). Q7
  disagrees: 5x-volume breakouts often reverse; moderate steady volume is better.
- Types: 10, 11 (and 1, 5) vs failure -> 9, 3, 7.
- Timeframes: 5m, 15m. Models (3/5): DS #59/#63, GLM F19, Q7 #17/#34 and its contradiction 1.
- Citations: Gervais, Kaniel & Mingelgrin, JF 2001 (GLM); Kaufman 2013 (DS); "Korajczyk & Sadka (2003) Information
  Content of Volume" (Q7).
- Ratings: DS moderate; GLM weak-moderate; Q7 moderate.
- Source check: not searched. The Korajczyk & Sadka title looks doubtful.

**M21 Relative volume (RVOL) and same-time-of-day normalisation** - FREE-NOW - not tested
- Definition: cumulative volume today / mean cumulative volume at the same clock time over 20 days. GLM treats
  same-time z-scoring as a method step for every volume or volatility factor.
- Types: high RVOL trend -> 1, 5; low RVOL (midday) -> 3, 7, 9.
- Timeframes: all; also a regime input. Models (3/5): GLM F23, KM F14, Q7 #20.
- Citations: Wood, McInish & Ord, JF 1985; Admati & Pfleiderer, RFS 1988 (GLM); Llorente 2002 (KM); "CME intraday
  volume studies" (Q7).
- Ratings: GLM strong (as seasonality); KM moderate to weak; Q7 strong.
- Source check: Wood, McInish & Ord CONFIRMED (*An investigation of transactions data for NYSE stocks*, JF 40(3),
  1985; high returns and volatility at the start and end of the day). It is about seasonality, not direction.

**M22 Absorption at a level (high volume, little progress)** - FREE-NOW (volume form) / PAID (delta form)
- Definition: at a level, volume > 2x the 20-bar median and |bar return| < 0.25 ATR, one or more bars.
- Types: 7, 8 (and 2 inside a pullback). Timeframes: 1m to 15m. Models (2/5): Q8 #15, DS #14/#46 (delta form).
- Citations: practitioner (John Grady / NOBS, DS). Ratings: anecdotal. Not tested. Source check: not searched.

**M23 Aggressor (signed) volume imbalance** - PAID; FREE-WITH-PROXY - not tested
- Definition: (buy-initiated - sell-initiated volume) / total over the last 10-30 minutes; variants: slope of
  cumulative delta (Q8 #17), delta share of the breakout bar plus 2 bars >= ~70% (GLM F18).
- Proxy from what we hold: bulk volume classification or tick-rule signing of SPY 1-minute bars (volume x sign or
  normal-CDF share of the bar return). Noisy; test the proxy against true side on any day where trade data exists.
- Types: aligned with the trend -> 1, 5, 10, 11; against it -> 4, 8.
- Timeframes: 1m to 15m, weakening with aggregation.
- Models (5/5): DS #5, GLM F16/F18, KM F15, Q7 #13, Q8 #2/#17.
- Citations: Chordia, Roll & Subrahmanyam 2002 (GLM says JF; KM says JFE); Chordia, Roll & Subrahmanyam 2008 JFE;
  Chordia & Subrahmanyam 2004; Lee & Ready 1991 JF (KM); Easley & O'Hara 1992 (Q7).
- Ratings: DS moderate; GLM moderate; KM strong at short horizons; Q7 strong; Q8 moderate to strong.
- Source check: Chordia, Roll & Subrahmanyam 2002 CONFIRMED in JFE 65(1), 2002 (WRONG DETAILS in GLM: not JF).
  Abstract: daily NYSE order imbalance moves same-day returns, but the paper finds no evidence that it predicts
  next-day market returns. That cuts against using it as a forward signal at daily horizon.

**M24 Cumulative delta divergence at extremes** - PAID; FREE-WITH-PROXY (via M23's proxy, weak) - not tested
- Definition: price makes a new high while cumulative session delta makes a lower high (or flattens).
- Types: 4 (8 mirrored); 3, 7 as early warning. Timeframes: 1m to 15m.
- Models (5/5): DS #20/#25/#51, GLM F17, KM F17, Q7 #11, Q8 #16.
- Citations: John Grady (DS, which also wrongly credits him with *Mind Over Markets*, Dalton's book); MarketDelta
  (GLM); Jigsaw Trading (Q7); Chordia 2004 (DS).
- Ratings: DS anecdotal; GLM anecdotal; KM weak; Q7 moderate (untraced 56%); Q8 anecdotal/weak.
- Source check: not searched (practitioner).

**M25 Order-flow imbalance from book events (OFI)** - PAID - not tested
- Definition: Cont-Kukanov-Stoikov OFI = net change in best-bid size minus best-ask size over the window.
- Types: 1, 5, 10, 11 at very short horizons. Timeframes: seconds to 5m; weak by 15m.
- Models (3/5): GLM F15, KM F16, Q8 #1.
- Citations: Cont, Kukanov & Stoikov, *The price impact of order book events* (GLM says J. Econometrics 2014; KM
  and Q8 J. Financial Econometrics 2014).
- Ratings: GLM strong (seconds-minutes) / weak (5-15m); KM strong; Q8 strong.
- Source check: CONFIRMED (J. Financial Econometrics 12(1), 47-88, 2014; 50 NYSE stocks; price changes are mainly
  driven by OFI, stable across time scales). WRONG DETAILS in GLM (journal name).

**M26 Book depth imbalance** - PAID - not tested
- Definition: (bid depth - ask depth) / (bid + ask depth), top 1-5 levels (ES or SPY).
- Types: 1, 5, 10, 11. Timeframes: seconds to 1m. Models (3/5): KM F20, Q7 #16, Q8 #18/#19.
- Citations: Cont et al. (Q7 dates it 2013, the online year); Biais, Hillion & Spatt 1995; Cartea, Jaimungal &
  Penalva 2015. Ratings: strong only below 1 minute (all three).
- Source check: Cont et al. as M25.

**M27 Trade-size share (large or medium trades)** - PAID - not tested
- Definition: share of leg volume in trades above the 95th-percentile size (or in medium sizes); or net large buys
  minus large sells.
- Types: 1, 5 (and 2, 6, 7 if rising at pullback lows). Timeframes: 1m to 15m.
- Models (4/5): GLM F20, KM F19, Q7 #14, Q8 #3.
- Citations: Barclay & Warner, *Stealth trading and volatility*, JFE 1993 (GLM, KM); Easley & O'Hara 1987 JFE and
  Keim & Madhavan 1995 (Q8); "CME Group order flow studies" (Q7).
- Ratings: GLM anecdotal-weak; KM moderate; Q7 moderate; Q8 moderate.
- Source check: Barclay & Warner CONFIRMED (JFE 34(3), 281-305, 1993). Its finding is that MEDIUM-size trades move
  prices (informed traders split orders), which supports KM's version, not Q7/Q8's "large trades" version.

**M30 VPIN (flow toxicity)** - FREE-WITH-PROXY (VPIN is built on bulk-classified bar volume) - not tested
- Definition: Easley-Lopez de Prado-O'Hara: equal-volume buckets, |buy - sell| / bucket volume, averaged.
- Types: claimed 3, 4, 7, 8, 9 (volatility, not direction). Timeframes: 1m to 15m.
- Models (3/5): GLM F24, Q8 #23, KM contradiction 1. All three call it weak or contested.
- Citations: Easley, Lopez de Prado & O'Hara, RFS 2012; Andersen & Bondarenko 2014 (GLM gives J. Econometrics in
  one place and J. Financial Markets in another).
- Source check: Andersen & Bondarenko CONFIRMED (*VPIN and the flash crash*, J. Financial Markets 17, 1-46, 2014):
  VPIN peaked after, not before, the flash crash; in their reply they find no added power for future volatility once
  volume and volatility are controlled. Worth testing only as a volatility input, if at all.

**M35 Closing-auction (MOC) imbalance** - PAID - not tested
- Definition: sign and size of the published market-on-close imbalance (~15:50), z-scored vs 20 days.
- Types: 1, 5 into the bell. Timeframes: last 10-20 minutes. Models (3/5): GLM F69, KM F56, Q8 #25.
- Citations: Cushing & Madhavan, J. Financial Markets 2000 (KM).
- Ratings: GLM moderate; KM strong (mechanism); Q8 moderate/weak. Source check: not searched.

**M36 Leveraged-ETF rebalancing flow into the close** - FREE-WITH-PROXY - not tested
- Definition: flow ~ sum over leveraged S&P funds of AUM_i x L_i x (L_i - 1) x day return so far. Proxy: SPY return
  09:30-15:00 times a fixed or yearly AUM schedule (the owner notes LETF flow can be estimated from SPY price alone).
- Types: large |day return| -> last hour continues in the same direction (1, 5). Timeframes: last 30-60 minutes.
- Models (2/5): KM F55, Q8 #26.
- Citations: Cheng & Madhavan, *The dynamics of leveraged and inverse exchange-traded funds*, J. Investment
  Management 2009 (KM); Tuzun 2014 working paper (KM); Hillert, Jacobs & Muller, RFS 2016 (Q8).
- Ratings: KM moderate-strong; Q8 moderate.
- Source check: Cheng & Madhavan CONFIRMED (JoIM 7(4), 2009; abstract says rebalancing can increase volatility
  towards the close). Hillert, Jacobs & Muller (LETF, RFS 2016) NOT FOUND: their RFS paper is on media and momentum;
  the closest real paper is Shum et al., *Intraday share price volatility and leveraged ETF rebalancing*, Review of
  Finance 2016. A skeptical paper also exists: Ivanov & Lenkey, *Do leveraged ETFs really amplify late-day returns
  and volatility?*, J. Financial Markets 2018 (title seen only; not read). Baltussen et al. 2021 (M84) name LETF
  hedging as one cause of intraday momentum.

### C. Options and dealers

**M37 Dealer gamma sign (GEX regime)** - FREE-NOW (daily SqueezeMetrics GEX) - RELATED-GAMMA
- Definition: GEX = sum over strikes of OI x gamma x S^2 x 0.01 (calls +, puts -, assuming dealers are short
  customer flow). With our data: daily GEX vs its trailing median or zero.
- Types: negative / low -> 1, 5, 10, 11 more likely (trends amplified); positive / high -> 9, and 3, 7 stalls.
- Timeframes: regime for all intraday bars.
- Models (5/5): DS #10/#17/#23/#35/#42/#47/#56, GLM F25, KM F23, Q7 #21, Q8 #27.
- Citations: SqueezeMetrics GEX white paper (GLM, KM, Q8); SpotGamma / Tier1 Alpha (Q7); "Dealer Gamma and Intraday
  Volatility", CME white paper 2022 (DS); Barbon & Buraschi, *Gamma fragility* (KM, Q8); Garleanu, Pedersen &
  Poteshman, RFS 2009 (KM).
- Ratings: DS moderate; GLM anecdotal-weak; KM moderate (direction) / anecdotal (levels); Q7 strong; Q8 moderate.
- Note: Q7's definition has the sign backwards ("SPX above the flip level = dealers short gamma").
- Source check: Barbon & Buraschi CONFIRMED as a working paper (*Gamma Fragility: Asset Pricing Implications of
  Delta-Hedging*, dated 2019/2020; links aggregate dealer gamma imbalance to intraday momentum and reversal, stronger
  in less liquid underlyings). CME white paper NOT FOUND. SqueezeMetrics paper: not searched.

**M38 Distance to the gamma flip** - PAID (needs strike-level OI; our daily GEX has no flip level) - RELATED-GAMMA
- Definition: price where recomputed GEX = 0; factor = |spot - flip| / ATR.
- Types: near the flip -> 3, 4, 9; far into negative gamma -> 1, 5, 10, 11.
- Timeframes: 15m to 1h. Models (3/5): KM F23, Q7 #21, Q8 #28.
- Citations: SqueezeMetrics, SpotGamma. Ratings: KM anecdotal; Q7 strong; Q8 weak/moderate. Source check: not searched.

**M39 0DTE gamma, 0DTE volume share, late-day gamma "cliff"** - PAID - RELATED-GAMMA
- Definition: GEX from same-day expiries only; or 0DTE share of SPX/SPY option volume; or time > 14:30 with 0DTE
  gamma falling to zero.
- Types: claimed both ways: high 0DTE share / positive 0DTE gamma -> 9, 3, 7 (pinning); negative -> 1, 5, 10, 11;
  gamma cliff -> late 3, 4, 7, 8.
- Timeframes: 15m to 1h, afternoons. Models (4/5): GLM F32, KM F24, Q7 #30, Q8 #29.
- Citations: Dim, Eraker & Vilkov, "The Market for 0DTE Options" (Q8); Cboe 0DTE research; JPMorgan (Kolanovic) 2023
  (KM, Q7).
- Ratings: GLM weak; KM weak/anecdotal; Q7 strong; Q8 moderate early / weak out of sample.
- Source check: Dim, Eraker & Vilkov WRONG DETAILS: the paper is *0DTEs: Trading, Gamma Risk and Volatility
  Propagation* (SSRN 2024). Per the author's seminar abstract, high 0DTE open-interest gamma does NOT propagate past
  volatility, which goes against the common "0DTE amplifies moves" claim.

**M40 Net signed option delta flow (including 0DTE call/put buying)** - PAID (partial proxy only on sampled
cbbo-1m days) - RELATED-TESTED (unsigned put share at the turn)
- Definition: sum of side x delta x contracts x 100 over the last 30 minutes, side = +1 customer buy, -1 sell.
- Types: aligned with spot -> 1, 5, 10, 11; a put-buying spike at the high -> 4; call-buying spike at the low -> 8.
- Timeframes: 5m to 1h. Models (4/5): DS #11/#27/#36/#54, KM F22, Q7 #22, Q8 #30/#36.
- Citations: Ni, Pearson, Poteshman & White, "Does option trading convey stock price information?", JFE 2021 (Q8);
  Easley, O'Hara & Srinivas 1998 JF and Chakravarty, Gulen & Mayhew 2004 JF (KM); "CBOE flow tracker papers 2020-23"
  and "Trade Alert studies 2018-21" (DS); Cboe / JPMorgan 2023 (Q7).
- Ratings: DS moderate; KM weak; Q7 strong; Q8 weak/moderate (and moderate daily / weak intraday).
- Source check: Q8's citation WRONG DETAILS: the real paper is *Does Option Trading Have a Pervasive Impact on
  Underlying Stock Prices?*, Review of Financial Studies 34(4), 2021, and it is about a non-informational hedging
  channel, not information in flow. DS's "CBOE flow tracker" and "Trade Alert" studies: not searched.

**M41 Buyer-initiated opening put/call ratio** - PAID - RELATED-TESTED (unsigned put share)
- Definition: puts bought to open / calls bought to open (needs trade side and open/close flags).
- Types: high -> 4, 8 next hours and next day (as informed bearish flow, or contrarian). Timeframes: hours to days.
- Models (4/5): GLM F28, KM F21, Q7 #29, DS #27.
- Citations: Pan & Poteshman, *The information in option volume for future stock prices*, RFS 2006 (GLM, KM).
- Ratings: GLM weak (contrarian overlay; says index flow carries little information); KM moderate for stocks,
  untested for SPY; Q7 moderate; DS moderate.
- Source check: CONFIRMED (RFS 19(3), 871-908, 2006). Single stocks; an early draft reports no evidence of informed
  trading in index options, which supports GLM's caution for SPY/SPX.

**M42 Unsigned put/call ratio extremes** - TESTED-WEAK - data: daily Cboe ratio (NOT HELD, free to download)
- Definition: total or equity put/call volume ratio, e.g. > 2.0 spike -> bounce; < 0.6 at 09:45 -> trend day.
- Types: 8 (spike), 1 (low ratio at the open). Models (3/5): DS #7/#53, KM contradiction 8, Q8 contradiction 5.
- Citations: Dennis & Mayhew 2002 (DS); Billingsley & Chance, J. Portfolio Management, late 1980s (KM, flagged by
  KM itself as unverified). Ratings: weak (all; KM and Q8 list it as contradicted). Source check: not searched.

**M43 Skew change (25-delta risk reversal)** - PAID; FREE-WITH-PROXY on sampled days with SPY cbbo-1m quotes -
RELATED-TESTED (IV fear at the turn was a level, this is a change)
- Definition: RR25 = IV(25-delta put) - IV(25-delta call) on 0-1DTE SPY/SPX; factor = change over the last 15-30
  minutes or since the open.
- Types: put skew steepening while spot falls -> 5, 6; flattening into weakness -> 7, 8; steepening into a rally -> 4.
- Timeframes: 15m to 1h. Models (5/5): DS #38, GLM F29, KM F26, Q7 #23, Q8 #32.
- Citations: Xing, Zhang & Zhao 2010 (GLM says RFS); Bali & Hovakimian 2009 (GLM says JFE); Cremers & Weinbaum 2010
  (GLM says RFS); Doran, Peterson & Tarrant 2007 (KM); Chen, Xu & Zhang 2018 (DS); Hull 2018 (Q7); Golez, Kelly
  (Q8, no titles).
- Ratings: DS moderate; GLM weak; KM weak; Q7 moderate; Q8 weak/moderate.
- Source check: Xing, Zhang & Zhao WRONG DETAILS in GLM: *What does the individual option volatility smirk tell us
  about future equity returns?* is in JFQA 45(3), 2010, not RFS. It is a cross-section-of-stocks result over months
  (steepest-smirk stocks underperform by 10.9% a year, per the abstract), not intraday index evidence. Bali &
  Hovakimian and Cremers & Weinbaum venues: not searched.

**M44 Volatility term structure regime** - FREE-WITH-PROXY (VIX9D daily / previous-day VIX close) - not tested
- Definition: VIX9D / VIX (proxy for short-end inversion); models also give VIX / VIX3M > 1, VX1 - VX2, 0DTE ATM IV /
  1-month ATM IV > ~1.3.
- Types: backwardation -> 5, 6, 11 (downtrends extend, bounces fail); steep contango -> 2, 9 (dips bought). Q7 adds
  intraday flip to backwardation -> 4.
- Timeframes: day-level regime. Models (5/5): DS #41, GLM F63, KM F27/F50, Q7 #28, Q8 #55.
- Citations: Bollerslev, Tauchen & Zhou, RFS 2009 (GLM; a variance risk premium paper); Whaley 2000 (Q8); "Cboe VIX
  white papers" (Q7); "VIX contango and market fragility" sell-side (DS).
- Ratings: DS moderate; GLM weak (intraday) / strong daily; KM weak and moderate (as regime); Q7 strong; Q8 weak/moderate.
- Source check: not searched.

**M45 Variance risk premium (implied minus realized)** - FREE-WITH-PROXY - not tested
- Definition: (previous-day VIX / 100)^2 / 252 vs trailing 5-day realized variance from SPY 1-minute returns.
- Types: high premium -> 9; low or negative -> 10, 11 (Q7); RV > IV -> 3, 4, 7, 8 (Q7 regime section).
- Timeframes: day-level. Models (2/5): Q7 #31, GLM F63.
- Citations: Chan, *Algorithmic Trading*, 2013 (Q7); Bollerslev, Tauchen & Zhou 2009 (GLM).
- Ratings: Q7 strong; GLM strong at daily horizon, weak intraday. Source check: not searched.

**M46 VIX divergence at price extremes** - PAID (no intraday VIX held; proxy only on sampled option-quote days) -
RELATED-TESTED (IV fear at the turn)
- Definition: SPX new session low while VIX makes a lower high than at the prior low; or VIX falls during a pullback.
- Types: 8 and 2 (calm VIX); mirror at highs -> 4. Timeframes: 5m to 1h.
- Models (4/5): DS #15/#52, GLM F30, KM F49, Q7 #46.
- Ratings: DS weak/moderate; GLM anecdotal; KM weak (and notes it largely restates skew/term-structure); Q7 moderate.
- Source check: no work cited.

**M47 Size of an intraday VIX spike** - PAID - RELATED-TESTED
- Definition: z of VIX change over k minutes; > 5% in 5 minutes at a session high (DS).
- Types: claimed both ways: reversal (4) or capitulation then support (7, 8); large spikes -> whipsaw (GLM).
- Timeframes: 5m to 1h. Models (3/5): DS #26/#37/#44/#66, GLM F31, Q8 #56.
- Citations: Whaley 2009 (DS). Ratings: DS moderate; GLM weak; Q8 weak. Source check: not searched.

**M49 Charm and vanna dealer flows (into the close; after a volatility crush)** - PAID - RELATED-GAMMA
- Definition: charm flow = sum of side x OI x charm x elapsed time; vanna flow = sum of side x OI x vanna x change in
  IV (dealer-side assumption needed).
- Types: falling IV with positive vanna -> 1 into the close; negative -> 5; charm on high-gamma days -> drift to or
  pin at strikes (9). GLM F33: day after a large IV crush, existing trend persists (1, 5).
- Timeframes: last 1-2 hours. Models (5/5): DS #71/#72, GLM F27/F33, KM F28, Q7 #24/#25, Q8 #34/#35.
- Citations: Avellaneda & Lipkin 2003, "A market-induced mechanism for stock PIN" (DS; the real title ends in
  "stock pinning", Quantitative Finance 2003); Derman 1999; Sinclair, *Volatility Trading* (DS); Nomura / Goldman
  Sachs volatility notes 2020 (Q7); Tier1 Alpha, SpotGamma, Rubner (GLM, KM, Q8).
- Ratings: DS anecdotal (charm) / moderate (vanna); GLM anecdotal; KM anecdotal ("no data behind this claim"); Q7
  strong (vanna) / moderate (charm); Q8 weak/moderate and weak.
- Source check: not searched.

**M50 Strike open-interest pinning, OI "walls", max pain** - PAID (strike-level OI not held; daily OI may be free
from OCC/Cboe) - RELATED-GAMMA
- Definition: distance from spot to the largest nearby OI strike, in ATR; a wall = strike with put/call OI above a
  threshold near price; max pain strike.
- Types: near a big strike -> 3, 7, 9; breach of a call/put wall -> 10, 11.
- Timeframes: 15m to 1h, expiry days. Models (5/5): DS #21/#48/#61/#65, GLM F26, KM F25, Q7 #26/#27, Q8 #31.
- Citations: Ni, Pearson & Poteshman, *Stock price clustering on option expiration dates* (GLM says JFE 2008; KM and
  Q8 say 2005); Avellaneda & Lipkin 2003; "OptionMetrics / academic studies on pinning" (Q7, for max pain);
  "Cboe Market Insights" (Q7); "CME research 2021" (DS).
- Ratings: DS moderate; GLM weak (index); KM moderate (existence) / negative (popular max-pain version); Q7 strong
  (max pain) and moderate; Q8 moderate but old.
- Source check: Ni, Pearson & Poteshman CONFIRMED (JFE 78(1), 49-87, 2005; WRONG DETAILS in GLM: year). Closing
  prices of optioned single stocks cluster at strikes on expiration dates. GLM and KM both say max pain itself has no
  support; Q7's "strong" rating for max pain has no traceable source.

**M51 Expiration calendar (OpEx day / week, Monday after OpEx)** - FREE-NOW - RELATED-GAMMA
- Definition: dummies for monthly/quarterly OpEx day, OpEx week (Wed-Fri), the Monday after.
- Types: OpEx week with low VIX -> 9 (fade breakouts); Monday after OpEx -> more trend days (1, 5, 10, 11).
- Timeframes: day-level, last hour. Models (4/5): GLM F56, KM F29, Q7 #56, Q8 #61.
- Citations: Stoll & Whaley 1987 / 1991, Financial Analysts Journal (Q8); Cboe (Q7); SpotGamma (KM).
- Ratings: GLM weak (index); KM anecdotal; Q7 strong; Q8 moderate but old. Source check: not searched.

### D. Levels and location

**M56 Anchored VWAP from the day's extreme or swing start** - FREE-NOW - not tested
- Definition: AVWAP_t = sum(typical price x volume) / sum(volume) from the session low (uptrend case) or the swing
  start; a pullback whose low stays above AVWAP (within 0.1 ATR) resumes; a decisive 15m close beyond it warns.
- Types: hold -> 2, 6; loss -> 3, 7 then 4, 8. Timeframes: 1m to 1h; claimed on all.
- Models (5/5): DS #4/#13/#30/#33, GLM F36, KM F31, Q7 #36, Q8 #8.
- Citations: Shannon, *Technical Analysis Using Multiple Timeframes*, 2008 (DS, KM; Q7 says 2019).
- Ratings: DS anecdotal; GLM anecdotal; KM anecdotal; Q7 moderate (untraced 55%); Q8 weak/anecdotal.
- Source check: WRONG DETAILS. Shannon's 2008 book exists (LifeVest Publishing), but his anchored-VWAP book is
  *Maximum Trading Gains with Anchored VWAP* (2023); nothing found shows the 2008 book covers anchored VWAP. Q7's
  2019 matches neither.

**M57 Session VWAP side, first reclaim, VWAP slope** - FREE-NOW - not tested (check whether among the ~800 inputs)
- Definition: hours above VWAP without a 15m close below (persistence); the first 15m close back through VWAP; sign
  of price - VWAP vs sign of VWAP slope over k bars.
- Types: persistence and aligned slope -> 1, 5 (2, 6); first reclaim or divergent slope -> 3, 7, then 4, 8.
- Timeframes: 5m to 1h. Models (4/5): DS #9/#55, GLM F14, Q7 #19, Q8 #10.
- Citations: practitioner; DS adds Moreira & Muir 2017 for the low-volatility condition.
- Ratings: DS moderate (with low vol) / anecdotal; GLM anecdotal-weak; Q7 weak; Q8 weak/anecdotal.
- Source check: nothing specific cited.

**M58 Distance from session VWAP (z-score / bands)** - FREE-NOW - RELATED-TESTED (Bollinger alone; 15-minute
noise-band break)
- Definition: z = (price - session VWAP) / rolling same-time deviation; or touches of VWAP +/- 2 standard deviations.
- Types: |z| > 2 -> 3, 7 (stall) or 4, 8 (revert), more so with falling volume; Q7 notes price can ride the band in
  negative gamma.
- Timeframes: 1m to 1h. Models (3/5): KM F32, Q7 #15, Q8 #9.
- Citations: Berkowitz, Logue & Noser 1988 (KM, VWAP as benchmark); Avellaneda & Lee 2010; Gatev, Goetzmann &
  Rouwenhorst 2006 (Q8, stat-arb, not index trends).
- Ratings: KM weak-moderate; Q7 strong (untraced 58%); Q8 moderate (mean reversion) / weak (trend outcome).
- Source check: not searched.

**M59 Prior-day high / low / close: acceptance vs rejection** - FREE-NOW - not tested
- Definition: after a touch of PDH/PDL/PDC: rejection = bar closes back inside within n bars; acceptance = 2
  consecutive 15m closes beyond with volume z > 1; also a pullback that holds above the prior close or prior-day
  midpoint (GLM F65).
- Types: acceptance -> 10, 11, 1, 5; rejection -> 9, 7, or 4, 8; hold of prior close -> 2, failure below it -> 6.
- Timeframes: 5m to 1h. Models (5/5): DS #43, GLM F34/F65, KM F33, Q7 #33, Q8 #38.
- Citations: Osler, FRBNY Economic Policy Review 2000 and JF 2003 (GLM, KM); Connors & Raschke, *Street Smarts*, 1995
  ("Turtle Soup", Q7); Lo, Mamaysky & Wang, JF 2000 (Q8).
- Ratings: DS anecdotal; GLM weak-anecdotal; KM weak; Q7 strong (untraced 58%); Q8 weak.
- Source check: Osler 2003 CONFIRMED (*Currency orders and exchange rate dynamics: an explanation for the predictive
  success of technical analysis*, JF 58(5), 2003): bank FX order data; take-profit orders cluster at round numbers
  (trends reverse there), stop-losses just beyond them (trends speed up after crossing). A mechanism in FX, not an
  index test. Street Smarts, Lo-Mamaysky-Wang: not searched.

**M60 Failed breakout / stop-run sweep / busted pattern** - FREE-NOW - not tested
- Definition: break of a range edge or clustered swing level by less than 0.15-0.25 ATR, then a close back inside
  within 1-3 bars.
- Types: failed upside break -> 4; failed downside break -> 8; then continuation opposite the break.
- Timeframes: 1m to 1h. Models (3/5): KM F40, Q7 #33, Q8 #43/#44.
- Citations: Bulkowski "busted pattern" statistics (KM, Q8); Connors & Raschke 1995 (Q7); Osler 2003 (KM).
- Ratings: KM weak ("one of the more promising chartist claims because it has a mechanism"); Q7 strong; Q8
  anecdotal and weak/anecdotal.
- Source check: Osler confirmed under M59; others not searched.

**M61 Break-and-retest of a broken level** - FREE-NOW - not tested
- Definition: after a swing low breaks by >= 0.5 ATR, a bounce reaching within 0.25 ATR of it from below that
  closes back under it.
- Types: 6 (mirror: 2 for a retest from above that holds). Timeframes: 5m to 1h.
- Models (3/5): GLM F66, KM F33 (break + retest outcome), DS #43 (bounce rolls over at yesterday's low).
- Citations: Wyckoff; Brooks 2011. Ratings: GLM anecdotal; KM weak; DS anecdotal. Source check: not searched.

**M62 Overnight (Globex / pre-market) high and low** - PAID (ES); FREE-WITH-PROXY only if our SPY file holds
extended-hours bars (to check) - not tested
- Definition: acceptance or rejection of the overnight high/low during the regular session; RTH open outside the
  overnight range then re-entry within 30 minutes (GLM F12).
- Types: acceptance -> 10, 11 (1, 5); rejection or re-entry -> 4, 8 (3, 7). Timeframes: 1m to 15m, morning.
- Models (4/5): GLM F12/F35, KM F34, Q7 #34, Q8 #39.
- Citations: Dalton, *Mind Over Markets* / *Markets in Profile*. Ratings: GLM anecdotal; KM anecdotal; Q7 moderate;
  Q8 anecdotal. Source check: see M65 for the book.

**M63 Opening gap: size, fill status, gap-and-go, open drive** - FREE-NOW - RELATED-TESTED (ORB tested weak; the
gap-day open-drive classifier is different)
- Definition: gap = (open - prior close) / daily ATR; at 10:00-10:30 record whether the gap filled and whether the
  opening print was ever recrossed; GLM F41: open above prior high / below prior low / inside.
- Types: large gap unfilled and opening print not recrossed -> 1, 5; small gap or quick fill -> 9 or 4, 8.
- Timeframes: first 30-60 minutes. Models (5/5): DS #8, GLM F13/F40/F41/F60, KM F35, Q7 #10, Q8 #40/#64.
- Citations: Butler, *The Gap*, 2009 (DS); Raschke in Schwager, *The New Market Wizards*, 1992 (GLM); Dalton (GLM);
  Crabel, *Day Trading with Short Term Price Patterns*, 1990 (KM); Bulkowski gap statistics (KM); "CME Group
  Research (2018), Gap Trading in the E-mini S&P 500" (Q7); Asquith, Oman & Safaya 2013 "reassess stock price gaps"
  (Q8).
- Ratings: DS anecdotal; GLM anecdotal and "no solid data; test it"; KM weak; Q7 strong; Q8 weak/moderate.
- Source check: CME 2018 gap paper NOT FOUND. Asquith, Oman & Safaya gap paper NOT FOUND (two searches). Butler,
  Crabel, Schwager: not searched. Found incidentally (not cited by any model): Plastun, Sibande, Gupta & Wohar,
  *Price Gap Anomaly in the US Stock Market: The Whole Story* (University of Pretoria working paper, 2019/2020):
  DJIA, S&P 500, Nasdaq 1928-2018; on the gap day prices tend to move in the gap direction, against the "gaps get
  filled" claim.

**M64 Initial balance (first-hour range): extension or fade** - FREE-NOW - RELATED-TESTED (ORB, 1-hour breakouts)
- Definition: IB = 09:30-10:30 range. Extension: break and hold beyond IB for 15 minutes; "IB double" = range reaches
  2x IB. Fade (Q7): IB break between 10:30 and 12:00 on below-average volume returns inside.
- Types: extension -> 1, 5, 10, 11; fade -> 9 (or 4, 8); repeated tests of the IB low -> 3.
- Timeframes: 1h. Models (3/5): GLM F38, Q7 #35, DS #69.
- Citations: Dalton 1990. Ratings: GLM anecdotal; Q7 moderate; DS anecdotal. Source check: see M65.

**M65 Prior-day value area (open location, acceptance, "80% rule")** - FREE-NOW (volume-at-price from 1m bars) -
not tested
- Definition: prior-day value area = price band holding 70% of prior-day volume around the point of control. Open
  inside VA -> rotation; open outside and holding -> extension; re-entry with two 15m closes inside -> claimed
  traverse to the other edge.
- Types: 9 (inside / rejection), 10, 11 (acceptance outside), failures -> 4, 8.
- Timeframes: 15m to 1h, day-level. Models (5/5): DS #57 and regime note 2, GLM F37/F41, KM F37, Q7 #18/#42, Q8 #42.
- Citations: Dalton, Jones & Dalton, *Mind Over Markets* (GLM says 1986; KM 1990; Q7 "Dalton (2002)" and "Dalton
  (1990), Steidlmayer on Markets").
- Ratings: DS anecdotal; GLM anecdotal (the 80% is book lore); KM anecdotal; Q7 strong (70-80% figures); Q8 anecdotal.
- Source check: *Mind Over Markets* CONFIRMED as Dalton, Jones & Dalton, first edition 1990 (Probus / McGraw-Hill),
  updated Wiley edition 2013. WRONG DETAILS: GLM's 1986, Q7's 2002, and Q7's "Steidlmayer on Markets" (a different
  book by Steidlmayer & Koy, not Dalton).

**M66 Volume-profile nodes (HVN stall, LVN traverse, point of control)** - FREE-NOW - not tested
- Definition: session or 5-day volume-by-price histogram; percentile of node density at the current price; prior-day
  POC as a level.
- Types: at an HVN -> 3, 7, 9; inside an LVN -> fast move (1, 5, 10, 11); POC hold on a pullback -> 2, 6.
- Timeframes: 15m to 1h. Models (4/5): DS #45/#60/#64, GLM F22, KM F38, Q7 #12/#38/#40.
- Citations: Trader Dale (DS); Dalton; "Futures Lab 2020, Volume Profile Trading in the E-mini" (DS, as evidence
  against).
- Ratings: DS weak / anecdotal; GLM anecdotal; KM anecdotal; Q7 moderate, moderate, strong.
- Source check: not searched (the "Futures Lab" study looks invented).

**M67 Round numbers** - FREE-NOW - not tested
- Definition: distance to the nearest SPX 50/100 or SPY 1/5/10 level, in ATR units.
- Types: near a round -> 3, 7, 9 (and 4, 8); a clean break -> 10, 11 acceleration.
- Timeframes: all. Models (4/5): GLM F39, KM F36, Q7 #37, Q8 #41.
- Citations: Harris 1991 (GLM says JF); Niederhoffer 1965/66; Niederhoffer & Osborne 1966 (Q8); Donaldson & Kim,
  JFQA 1993 (KM); Osler 2003 (GLM, KM, Q7, Q8).
- Ratings: GLM weak; KM moderate to weak; Q7 moderate; Q8 weak/moderate.
- Source check: Donaldson & Kim CONFIRMED (*Price barriers in the Dow Jones Industrial Average*, JFQA 28(3), 1993;
  daily DJIA 1952-1990; 100-levels act as support/resistance and moves are larger after a break; a later thesis
  replication disputes it). Osler confirmed under M59. Harris 1991: not searched.

### E. Cross-market

**M71 ES futures lead over SPY; futures-cash basis** - PAID (ES) - not tested
- Definition: lagged ES return as predictor of SPY; or z-score of ES - fair value from SPY.
- Types: 1, 2, 4, 5, 8, 10, 11 at very short horizons. Timeframes: seconds to 5m.
- Models (4/5): DS #67, GLM F42, KM F41, Q8 #47/#48.
- Citations: Kawaller, Koch & Koch, JF 1987 (DS, GLM, KM); Hasbrouck, JF 2003 (GLM, KM); Stoll & Whaley 1990 (GLM
  says JF); Hasbrouck 1995 (Q8); Budish, Cramton & Shim, QJE 2015 (KM); MacKinlay & Ramaswamy 1988 (Q8).
- Ratings: DS strong but small; GLM strong as microstructure fact (not alpha); KM strong historically / decayed; Q8
  strong micro / weak at minute bars. All agree the lead is now sub-second.
- Source check: Kawaller, Koch & Koch CONFIRMED (JF 42(5), 1987; 1984-85 minute data; futures led the index by about
  20-45 minutes then). Hasbrouck 2003 CONFIRMED (*Intraday price formation in U.S. equity index markets*, JF 58(6);
  most S&P 500 price discovery in the E-mini). Stoll & Whaley WRONG DETAILS in GLM: JFQA 25(4), 1990, not JF (5-minute
  data, futures led by about 5 minutes).

**M72 QQQ / IWM (and NQ) vs SPY divergence** - FREE-NOW - not tested
- Definition: SPY makes a higher high while QQQ (or IWM) makes a lower high; or z-score of the 30-minute return spread
  QQQ - beta x SPY; RS ratio slope.
- Types: divergence -> 3, 4 (7, 8 mirrored); confirmation -> 1, 2 (5, 6). GLM F43 also allows catch-up continuation.
- Timeframes: 5m to 1h. Models (5/5): DS #28, GLM F43, KM F42/F43, Q7 #45/#50, Q8 #49.
- Citations: Pollet & Wilson, JFE 2010 (KM, daily, nearest anchor); Murphy, intermarket analysis (Q7).
- Ratings: DS anecdotal; GLM weak-anecdotal; KM weak / anecdotal; Q7 weak / weak; Q8 weak. Source check: not searched.

**M73 Sector breadth** - FREE-WITH-PROXY (QQQ and IWM only); full sector set NOT HELD - not tested
- Definition: share of 11 SPDR sector ETFs with same-sign 30-minute return as SPY, or above their session VWAP.
- Types: broad -> 1, 2, 10 (5, 6 mirrored); narrow (< 40-60%) -> 3, 4. Q7: XLK down with XLF up = rotation, not
  reversal.
- Timeframes: 5m to 1h. Models (5/5): DS #16, GLM F44/F47, KM F44, Q7 #49, Q8 #50.
- Citations: Zweig-style breadth (GLM); Pollet & Wilson 2010 (KM). Ratings: DS anecdotal; GLM anecdotal; KM weak;
  Q7 moderate; Q8 weak. Source check: not searched.

**M74 NYSE TICK extremes and divergence** - PAID - not tested
- Definition: TICK > +800 / +1000 for several bars, or price new high with lower TICK high.
- Types: disputed: DS sustained extremes -> continuation 1, 5, 10, 11; GLM, KM, Q8 extremes -> fade 4, 8; Q7
  divergence -> 4. Timeframes: 1m to 15m.
- Models (5/5): DS #3/#32/#62, GLM F45, KM F45, Q7 #43, Q8 #51.
- Citations: Chordia, Roll & Subrahmanyam 2008 (DS); Wood 2005 (Q7). Ratings: DS moderate; GLM anecdotal; KM
  anecdotal ("no counted sample exists"); Q7 moderate; Q8 anecdotal/weak.
- Note: GLM claims the consolidated TICK was discontinued or redefined around 2017. Not checked; doubtful.

**M75 Advance-decline line** - PAID (weak proxy: IWM / SPY ratio) - not tested
- Definition: intraday NYSE ADD; divergence with price at swing extremes.
- Types: divergence -> 4, 8; confirmation -> 1, 2, 5, 6. Timeframes: 5m to 1h.
- Models (5/5): DS #68, GLM F46, KM F46, Q7 #44, Q8 #52. Citations: McClellan (Q7).
- Ratings: DS weak; GLM anecdotal; KM anecdotal; Q7 moderate; Q8 weak. Source check: not searched.

**M77 Bonds (TLT / ZN / 10-year yield)** - NOT HELD - not tested
- Definition: sign agreement of 30-minute SPY and bond returns, conditioned on the stock-bond correlation regime; or
  z of the 5-minute yield change on macro days.
- Types: risk-off confirmation -> 5, 6; both falling -> crash-prone continuation; divergence -> 7; Q7: SPX and yields
  both up fast -> 4. Timeframes: 5m to 1h.
- Models (5/5): DS #29, GLM F48, KM F47, Q7 #47, Q8 #57.
- Citations: Baele, Bekaert & Inghelbrecht, RFS 2010 (KM); Fleming & Remolona 1999 (GLM says RFS); Gurkaynak, Sack &
  Swanson 2005 (GLM).
- Ratings: DS weak; GLM weak; KM moderate (regime) / weak (signal); Q7 weak; Q8 weak. Source check: not searched.

**M78 Dollar (DXY)** - NOT HELD - not tested
- Definition: DXY 15-minute return > 0.2% (or > 0.5 daily ATR) while SPY falls.
- Types: 4, 5, 6. Timeframes: 15m. Models (4/5): DS #39, KM F48, Q7 #48, Q8 #57.
- Citations: "Equity-dollar link", MSCI 2017 (DS). Ratings: DS moderate; KM anecdotal; Q7 weak; Q8 weak.
- Source check: not searched.

### F. Time and calendar

**M84 Market intraday momentum (first half-hour and rest of day predict the last half-hour)** - FREE-NOW - not
tested - RELATED-GAMMA (via Baltussen et al.)
- Definition: predictors r(previous close to 10:00) and r(10:00 to 15:30); target sign of r(15:30 to 16:00).
  Variants: first hour (Q7), 15-minute version (DS), first-hour persistence (Q8 #66).
- Types: 1, 5 into the close. Timeframes: built on 30m; KM says it survives 15m / 30m / 60m windows.
- Models (5/5): DS #1, GLM F51, KM F51/F52, Q7 #3, Q8 #58.
- Citations: Gao, Han, Li & Zhou, *Market intraday momentum*, JFE 2018 (DS, GLM, KM, Q8); Baltussen, Da, Lammers &
  Martens, JFE 2021 (KM); Zhang, Ma & Liao 2019 (KM); "Heston et al. (2020), Intraday Momentum" (Q7).
- Ratings: DS moderate; GLM moderate-strong; KM strong ("the best-documented factor on this list"); Q7 strong; Q8
  moderate/strong.
- Source check: Gao et al. CONFIRMED (JFE 129(2), 394-414, 2018; SPY 1993-2013; first half-hour return predicts the
  last half-hour; also in ten other ETFs). WRONG DETAILS in DS ("15-minute return", "Fama-MacBeth t~2", "1993-2016").
  Baltussen et al. CONFIRMED (*Hedging demand and market intraday momentum*, JFE 142(1), 377-403, 2021; 60+ futures,
  1974-2020; the last 30 minutes are predicted by the rest-of-day return and the effect reverses over the next days;
  linked to gamma hedging by option market makers and leveraged ETFs; a secondary summary reports the effect is
  strong on negative net-gamma days and absent on positive ones). Q7's "Heston et al. 2020" NOT FOUND (looks like a
  mix of Gao et al. 2018 and Heston et al. 2010). Zhang, Ma & Liao: not searched.
- Note: Baltussen's gamma link connects this factor directly to our best result so far.

**M85 Same-time-of-day periodicity** - FREE-NOW - not tested
- Definition: return in half-hour slot k yesterday (and at lags of whole days) predicts slot k today.
- Types: 1, 5 at slot level. Timeframes: 30m. Models (2/5): GLM F52, KM F53.
- Citations: Heston, Korajczyk & Sadka, *Intraday patterns in the cross-section of stock returns* (GLM says JFE 2010;
  KM says JF 2010). Ratings: moderate (both, both noting it is cross-sectional).
- Source check: CONFIRMED in JF 65(4), 2010 (WRONG DETAILS in GLM: not JFE). Continuation at half-hour intervals that
  are exact multiples of a day, lasting about 40 days, across stocks; not a test on the index itself.

**M86 Overnight vs intraday return ("tug of war")** - FREE-NOW - not tested
- Definition: split each day into close-to-open and open-to-close; yesterday's intraday return predicts today's
  intraday return; a large overnight gap predicts intraday fade pressure; a strong last 30 minutes predicts a partial
  retrace next open (GLM F70).
- Types: strong prior intraday trend -> 1, 5 today; large overnight move -> 3, 4 (7, 8) in the first hour.
- Timeframes: day-level, first hour. Models (3/5): GLM F58/F70, KM F54/F57/F69, Q8 #64.
- Citations: Lou, Polk & Skouras, JFE 2019 (GLM, KM); Branch & Ma 2012; Aboody et al., JFQA 2018; Cliff, Cooper &
  Gulen 2008; Bogousslavsky, JF 2016 (KM); Asquith et al. (Q8).
- Ratings: GLM moderate (cross-sectional caveat); KM moderate-strong (stocks) / moderate (index); Q8 weak.
- Source check: Lou, Polk & Skouras CONFIRMED (*A tug of war: Overnight versus intraday expected returns*, JFE 134(1),
  192-213, 2019; firm-level continuation within each part of the day and reversal across them). Not an index test.

**M87 Time-of-day windows (U-shape, lunch lull, breakout reliability by clock time)** - FREE-NOW - not tested as a
conditioner
- Definition: clock-bucket dummies interacted with any breakout or continuation event; GLM F57: trailing 20-day
  autocorrelation map by clock bucket; GLM F61: named reversal windows (9:50-10:10, 11:15-11:45, 13:30-14:00,
  14:40-15:00).
- Types: 11:30-13:30 -> 3, 7, 9 (breakouts fail); first and last 90 minutes -> 10, 11, 1, 5.
- Timeframes: all. Models (5/5): DS #22/#58, GLM F53/F57/F61, KM F58, Q7 #53, Q8 (regime section).
- Citations: Harris, JFE 1986 (DS); Wood, McInish & Ord 1985; Admati & Pfleiderer 1988 (GLM, Q8); Jain & Joh, JFQA
  1988; McInish & Wood, JF 1992 (KM); Foster & Viswanathan 1990 (Q8); Brooks 2011 reversal times (GLM).
- Ratings: DS strong; GLM weak (breakouts) / anecdotal (named windows) / moderate (map); KM moderate (volume,
  liquidity) / anecdotal (direction); Q7 strong.
- Source check: Harris 1986 CONFIRMED (*A transaction data study of weekly and intradaily patterns in stock returns*,
  JFE 16(1), 99-117; NYSE 1981-83). Wood, McInish & Ord CONFIRMED (see M21). Both document volatility and return
  patterns by time of day, not trend continuation.

**M88 Last-hour drift ("power hour")** - FREE-NOW - not tested
- Definition: time > 15:00 with an established trend; DS: dips after 15:00 bought into the close.
- Types: 1, 5 into the close; 7 for late dips. Timeframes: 15m. Models (3/5): DS #49, Q7 #54, KM section C.
- Citations: Harris 1986 (DS); Bogousslavsky 2016 (KM); "CME / institutional MOC flow" (Q7).
- Ratings: DS strong; Q7 strong; KM (as a conditioner). Overlaps M84 and M36.
- Source check: Harris confirmed under M87 (not a trend-continuation result).

**M89 Macro-release window: drift or full retrace** - FREE-WITH-PROXY (release dates are public; consensus surprise
not held, use the first 5-minute reaction as a proxy) - not tested
- Definition: on 8:30 CPI/NFP/retail-sales and 10:00 / 14:00 releases, first 5-15 minute reaction and whether it
  extends or retraces >= 100% within 30 minutes; signed standardized surprise if consensus is obtained.
- Types: reaction holds 15 minutes -> 1, 5; reverses -> 4, 8; KM: moves into 10:00 partly retrace 10:00-10:30.
- Timeframes: 1m to 1h around releases. Models (4/5): GLM F54, KM F59/F63, Q7 #58, Q8 #59.
- Citations: Andersen, Bollerslev, Diebold & Vega, AER 2003 and J. International Economics 2007 (KM; Q8 says JFE
  2007); Ederington & Lee, JF 1993 (KM); Fleming & Remolona 1999; Gurkaynak, Sack & Swanson 2005 (GLM).
- Ratings: GLM moderate (size) / weak (direction); KM moderate-strong (drift) / weak (10:00 reversal); Q7 strong;
  Q8 strong (volatility) / moderate (direction).
- Source check: not searched (from general knowledge the 2007 Andersen et al. paper is in J. International
  Economics, so Q8's "JFE" is probably wrong; unverified here).

**M90 Pre-FOMC drift** - FREE-NOW (FOMC calendar) - not tested
- Definition: FOMC-day dummy; return from the morning (or 24 hours before) to 14:00.
- Types: 1 before the statement; post-statement behaviour is a separate, weaker claim. Timeframes: day-level, the
  afternoon. Models (3/5): GLM F55, KM F60, Q8 #60.
- Citations: Lucca & Moench, *The pre-FOMC announcement drift*, JF 2015 (all three); Savor & Wilson 2013 (KM says JFE).
- Ratings: GLM moderate-strong; KM strong; Q8 moderate.
- Source check: Lucca & Moench CONFIRMED (JF 70(1), 2015). Checked effect size: about +49 bp average S&P 500 return
  in the 24 hours before scheduled announcements, 1994-2011 (NY Fed staff report summary). A later BIS paper reports
  that after 2011 the drift moved to the second day before and shrank to about 22 bp. Savor & Wilson WRONG DETAILS in
  KM: JFQA 48(2), 2013, not JFE (higher market returns on scheduled macro-announcement days, 1958-2009).

**M91 Turn of the month** - FREE-NOW - not tested
- Definition: last trading day through the 3rd trading day of the month; intraday variant: last-hour strength on
  month-end days.
- Types: 1, 10 (upward drift). Timeframes: day-level, last hour. Models (4/5): GLM F59, KM F61, Q7 #57, Q8 #62.
- Citations: Lakonishok & Smidt 1988 (GLM says JF; KM says RFS); Ogden 1990 (GLM says JFQA); McConnell & Xu, FAJ 2008
  (KM); "modern updates" (Q7).
- Ratings: GLM moderate (daily) / weak (intraday); KM moderate; Q7 moderate; Q8 weak/moderate.
- Source check: Lakonishok & Smidt CONFIRMED (*Are seasonal anomalies real? A ninety-year perspective*, RFS 1(4),
  1988; WRONG DETAILS in GLM: not JF). 90 years of DJIA: anomalies around turns of the week, month, year and holidays.
  Ogden: not searched.

**M92 Month-end rebalancing flow** - FREE-WITH-PROXY (SPY month-to-date return; bond leg not held) - not tested
- Definition: (SPX month-to-date return - bond month-to-date return) x assumed 60/40 AUM -> flow sign on the last day.
- Types: equities strongly up -> 4, 11 on the last day (and the reverse). Timeframes: last day, last hour.
- Models (2/5): KM F62, Q8 #62. Citations: sell-side estimates (KM); window-dressing literature (Q8).
- Ratings: KM anecdotal; Q8 weak/moderate. Source check: not searched.

**M93 Day of week** - FREE-NOW - use only as a null control
- Definition: day-of-week dummies, interacted with first or last hour.
- Types: weak effects on 1, 5, 9; "Turnaround Tuesday", Friday fade (Q7). Models (3/5): Q7 #55, Q8 #63, KM
  contradiction 10 (all say decayed).
- Citations: Keim & Stambaugh, JF 1984 (Q8); Mehlum 2006 (Q7); Schwert 2003 (KM). Ratings: weak / decayed.
- Source check: not searched.

### G. Regime

**M94 Volatility level as a conditioner (realized-vol percentile, VIX level)** - FREE-NOW - RELATED-TESTED
- Definition: 20-day realized-vol percentile, or RV(20) / RV(60), or VIX percentile; interact with every continuation
  factor.
- Types: disputed. GLM, KM, Q7: high vol -> continuation and breakouts work better (1, 5, 10, 11); low vol -> 9.
  DS, Q8: low vol -> cleaner continuation; high vol -> reversals and chop (3, 4, 7, 8).
- Timeframes: regime. Models (5/5): DS #9 and regime note 1, GLM F62, KM F64/F66, Q7 #60, Q8 #54.
- Citations: Gao et al. 2018 (GLM, KM); Baltussen et al. 2021 (KM); Zarattini, Aziz & Barbon, SSRN "~2022-23" (GLM);
  Moreira & Muir, JF 2017 (DS); Daniel & Moskowitz, JFE 2016 (KM, Q8).
- Ratings: DS moderate; GLM moderate; KM strong (as a conditioner); Q7 strong; Q8 moderate.
- Related test: the Zarattini noise-band rule (a volatility-scaled break) is what we tested on 15-minute bars
  (reversed slightly); "move past expected volatility" is part of our best gamma result.
- Source check: Zarattini, Aziz & Barbon CONFIRMED but WRONG DETAILS in GLM (year): *Beat the Market: An Effective
  Intraday Momentum Strategy for S&P500 ETF (SPY)*, SSRN May 2024. Gao and Baltussen: see M84.

**M95 Intraday volatility expansion; HAR volatility forecast** - FREE-NOW (tick-variance variant PAID) - not tested
- Definition: RV(last 30 min) / RV(prior 30 min) > ~2 (GLM); HAR forecast of tomorrow's RV (KM); variance of tick
  returns inside a narrow range (Q7).
- Types: expansion mid-trend -> 3, 9 (chop); rising forecast -> more trend days; tick variance in a tight range ->
  10, 11. Predicts size more than direction.
- Timeframes: 1m to day-level. Models (3/5): GLM F64, KM F65, Q7 #8.
- Citations: Corsi 2009 (KM says JFE); Cont 2001 (Q7). Ratings: GLM weak/anecdotal; KM strong (volatility) / none
  (direction); Q7 strong.
- Source check: not searched (from general knowledge Corsi 2009 is in J. Financial Econometrics, and Cont 2001 is a
  stylized-facts survey that does not test this rule; both unverified here).

**M96 Return persistence regime (Hurst, first-hour autocorrelation, autocorrelation by clock time)** - FREE-NOW -
RELATED-TESTED (trend's own recent hit rate; trending-day efficiency)
- Definition: Hurst exponent over the last 100 bars (> 0.55 trend, < 0.45 revert); autocorrelation or same-sign run
  count of 5m returns in the first hour.
- Types: high persistence -> 1, 5; low -> 9, 3, 4. Timeframes: 1m, 5m; decision after the first hour.
- Models (3/5): GLM F57, Q7 #59, Q8 #66.
- Citations: Andersen-Bollerslev (GLM, FX); Mandelbrot (Q7); Gao et al. (Q8).
- Ratings: GLM moderate / weak; Q7 moderate; Q8 weak/moderate. Source check: not searched.

**M97 Long-term trend regime (above/below 200-day average), as an interaction only** - FREE-NOW - TESTED-WEAK
(as a standalone)
- Definition: daily close above the 200-day average, used only to condition pullback and flow factors.
- Types: above -> 2 more likely in uptrends; below -> 6 in downtrends; KM: below with high VIX -> momentum stronger
  but crash-prone.
- Models (3/5): DS regime note 4, KM F66, Q8 #65.
- Citations: Moskowitz, Ooi & Pedersen, JFE 2012 (DS, Q8); Daniel & Moskowitz 2016 (KM, Q8).
- Ratings: KM moderate (as a volatility proxy) / weak; Q8 moderate (regime) / weak (standalone). Source check: not searched.

**M98 Up/down asymmetry (leverage effect, downside semivariance)** - FREE-NOW - not tested
- Definition: downside semivariance / total realized variance from 1m returns; or simply separate thresholds for
  down-moves (types 5-8) and up-moves (1-4).
- Types: GLM: down-legs faster, bounces sharper, test 5-8 with their own thresholds; KM: high downside share -> 5 or 8
  (sign contested). Models (2/5): GLM F05 note and section 3, KM F68.
- Citations: Black 1976; French, Schwert & Stambaugh, JFE 1987 (GLM); Bollerslev, Li & Zhao 2020 (KM says RFS).
- Ratings: GLM strong (as a fact); KM weak (for this use). Source check: not searched.

---

## 2. Factors already tested or close to tested (summary of marks above)

- TESTED-WEAK: M42 unsigned put/call extremes; M97 200-day trend regime as a standalone; M52 DIX (section 3).
- RELATED-TESTED: M04 bar overlap (efficiency); M05 move concentration (steady-path tests); M08 one-timeframing
  (trend state); M12 wick rejection (candlesticks); M18, M19 volume trend and climax (5-minute push test); M20
  breakout volume (1-hour breakouts, ORB); M40, M41 signed option flow (put share at the turn); M43, M46, M47 skew,
  VIX divergence, VIX spike (IV fear at the turn); M58 VWAP bands (Bollinger, noise band); M63 gap / open drive and
  M64 initial balance (ORB); M94 volatility regime (noise-band test); M96 persistence (recent hit rate, efficiency).
- RELATED-GAMMA: M37 GEX sign, M38 flip distance, M39 0DTE gamma, M49 charm/vanna, M50 strike pinning, M51 OpEx
  calendar, and M84 intraday momentum through Baltussen et al.'s gamma link.

---

## 3. Factors named by one model only (not source-checked unless stated)

| No. | Factor (model) | Short definition | Types | Data | Mark |
|---|---|---|---|---|---|
| M11 | ADR exhaustion (GLM F08) | move from open / 10-day average range > 1 | 3, 7 | FREE-NOW | - |
| M13 | Close-location value in pullback (KM F7) | mean ((C-L)-(H-C))/(H-L) of pullback bars > 0 | 2 | FREE-NOW | - |
| M14 | Inside-bar breakout (Q7 #7, Bulkowski) | break of inside bar in trend direction | 1, 5, 10, 11 | FREE-NOW | - |
| M15 | Fair value gap (Q7 #39, ICT) | bar 1 high < bar 3 low; return to gap and bounce | 2, 6 | FREE-NOW | - |
| M16 | Classic floor pivots (Q7 #41) | (H+L+C)/3, R1/S1 holds | 2, 6, 3, 7 | FREE-NOW | Q7 itself rates weak |
| M28 | Trade-sign autocorrelation (KM F18; Lillo, Mike & Farmer 2005) | sign autocorrelation lags 1-50 trades | 1, 5 | PAID | - |
| M29 | Retail (odd-lot) imbalance, contrarian (GLM F21) | retail buy - sell over 30-60 min | 4, 8 | PAID | Boehmer, Jones, Zhang & Zhang, JF 2021: CONFIRMED (JF 76(5); GLM omits 4th author); abstract says aggregate retail flow does not predict market returns |
| M31 | Kyle's lambda (Q8 #21; Hasbrouck 1991) | rolling slope of return on signed volume | 1, 2, 5, 6 | FREE-WITH-PROXY | - |
| M32 | Amihud illiquidity (Q8 #22) | mean |r| / dollar volume | regime | FREE-NOW | - |
| M33 | Spread z-score (Q8 #20) | z of (ask - bid)/mid vs same time | 3, 4, 7, 8, 9 | FREE-WITH-PROXY (Corwin-Schultz high-low estimator) | - |
| M34 | Opening auction imbalance (Q8 #24) | published opening imbalance / expected volume | 1, 5, 10, 11 | PAID | - |
| M48 | IV surprise residual (Q8 #33) | change in IV minus fitted change given SPY move | 4-8 | PAID | RELATED-TESTED (IV at turn) |
| M52 | DIX (DS #70) | DS calls it "CBOE delta of SPX OI > 1.3"; this is wrong, DIX is SqueezeMetrics' dark-pool short-volume index | 1 | FREE-NOW | TESTED-WEAK |
| M53 | Structured-product (JPM collar) roll dates (KM F30) | quarterly roll calendar | 3, 9 / disputed | FREE-NOW (calendar) | RELATED-GAMMA |
| M54 | Net dealer delta from OI (Q8 #37) | sum side x OI x delta | 1, 5, 9 | PAID | RELATED-GAMMA |
| M55 | Option tail-risk skewness (Q7 #32) | high negative skew + rally -> top | 4 | PAID | Bollerslev & Todorov, *Tails, fears, and risk premia*, JF 2011: paper CONFIRMED, but it is about jump-tail risk premia and does not state Q7's claim (WRONG DETAILS: claim not in source) |
| M68 | Level touch count (KM F39) | 3rd+ touch without break -> break more likely | 10, 11, 1, 5 | FREE-NOW | KM cites Brock, Lakonishok & LeBaron 1992 and its decay (Sullivan, Timmermann & White 1999) |
| M69 | Range midpoint control (Q8 #46) | k closes on one side of range midpoint | 10, 11 | FREE-NOW | - |
| M70 | Prior-week high/low (GLM F67) | two 15m closes beyond -> follow-through | 1, 10, 11 | FREE-NOW | - |
| M76 | TRIN (Q8 #53) | (adv/dec issues)/(adv/dec volume) extremes | 3, 4, 7, 8 | PAID | - |
| M79 | Credit HYG/LQD (Q7 #51) | ratio falls intraday | 4 | NOT HELD | Q7 rates strong, no specific source |
| M80 | Copper/gold ratio (Q7 #52) | ratio rising -> risk on | 1, 5 / 4, 8 | NOT HELD | Q7 says too slow for intraday |
| M81 | Overnight global agreement (GLM F49) | Nikkei/DAX sign agrees with gap | 1, 5 at open | NOT HELD | - |
| M82 | Megacap / semiconductor leadership (GLM F50) | SOX/NVDA vs ES 15m dispersion | 4, 8, 1 | NOT HELD (QQQ as partial proxy) | era-specific |
| M83 | VVIX (KM F67) | VVIX percentile | 4, 8 | NOT HELD (free daily from Cboe) | - |

(M-numbers skip where a one-model idea was merged into a larger factor.)

---

## 4. Source check summary

Searches used: 45 (budget was about 40). 39 distinct works were checked.

| Result | Count | Works |
|---|---|---|
| CONFIRMED (at least one model's citation correct) | 26 | Gao et al. 2018; Baltussen et al. 2021; Barbon & Buraschi (WP); Cheng & Madhavan 2009; Cont, Kukanov & Stoikov 2014; Chordia, Roll & Subrahmanyam 2002; Ni, Pearson & Poteshman 2005; Pan & Poteshman 2006; Lucca & Moench 2015; Lou, Polk & Skouras 2019; Heston, Korajczyk & Sadka 2010; Andersen & Bondarenko 2014; Osler 2003; Llorente et al. 2002; Barclay & Warner 1993; Batchelor & Ramyar (2006 DP); Marshall, Young & Rose 2006; Kawaller, Koch & Koch 1987; Harris 1986; Hasbrouck 2003; Wood, McInish & Ord 1985; Donaldson & Kim 1993; Lakonishok & Smidt 1988; Dalton et al. *Mind Over Markets* 1990; Boehmer et al. 2021; Bollerslev & Todorov 2011 (exists, but see M55) |
| WRONG DETAILS (no model had it right) | 7 | Dim, Eraker & Vilkov (title); Zarattini, Aziz & Barbon (year); Shannon (anchored VWAP is in his 2023 book); Xing, Zhang & Zhao (JFQA, not RFS); Ni, Pearson, Poteshman & White 2021 (title, journal, content); Savor & Wilson (JFQA, not JFE); Stoll & Whaley 1990 (JFQA, not JF) |
| NOT FOUND | 6 | Hillert, Jacobs & Muller RFS 2016 on LETFs (Q8); Asquith, Oman & Safaya 2013 gap paper (Q8); CME "Dealer Gamma and Intraday Volatility" 2022 (DS); CME 2018 "Gap Trading in the E-mini S&P 500" (Q7, rated strong); "Heston et al. 2020, Intraday Momentum" (Q7, rated strong); QuantInsti "Breaking the ORB Myth" 2021 (DS) |

Wrong details inside otherwise-confirmed works (another model had them right): GLM gave the wrong journal or year
for Cont et al., Chordia et al., Ni-Pearson-Poteshman, Heston et al., Lakonishok & Smidt, Andersen & Bondarenko (in one
place) and *Mind Over Markets*; DS misdescribed Gao et al.'s design; Q7 misdated and misattributed Dalton.

Effect sizes actually checked against an abstract or official summary: Lucca & Moench (+49 bp, 24 h before FOMC,
1994-2011); Kawaller, Koch & Koch (futures led cash 20-45 minutes in 1984-85); Xing, Zhang & Zhao (10.9% a year, stock
cross-section). Every other number in the five answers is unchecked.

Findings from the checks that cut against model claims:
- Chordia, Roll & Subrahmanyam 2002: daily order imbalance did not predict next-day market returns.
- Dim, Eraker & Vilkov 2024: 0DTE open-interest gamma does not propagate volatility (against "0DTE amplifies moves").
- Andersen & Bondarenko 2014: VPIN adds nothing once volume and volatility are known.
- Boehmer et al. 2021: aggregate retail flow does not predict market returns.
- Barclay & Warner 1993: medium, not large, trades carry the price impact.
- Pan & Poteshman 2006: the option-volume result is for single stocks; no informed-trading evidence in index options
  (early draft).
- Plastun et al. (found incidentally): index gaps tend to run in the gap direction on the day, not fill.

Notes per model:
- **kimi-k3**: most reliable. Almost every citation checked was right; one wrong journal (Savor & Wilson). It flagged
  its own uncertain cites.
- **glm-5.4**: every work it named exists, but it often gave the wrong journal or year (about 9 cases). Treat its
  venues as unreliable, its authors and titles as mostly right.
- **qwen3.8-max**: real academic names, but 4 of its specific citations were wrong or not found (LETF paper, gap
  paper, 0DTE paper title, Ni et al. 2021 title and content).
- **deepseek-v4-pro**: the practitioner and "white paper" sources look invented (CME gamma paper, QuantInsti ORB
  study, "Futures Lab 2020", "CBOE flow tracker papers", "Trade Alert studies", "2022 CBOE working paper"); it
  misdescribed DIX and Gao et al.'s design and credited *Master the Markets* and *Mind Over Markets* to the wrong
  authors.
- **qwen3.7-max**: least reliable. It rates many factors "strong" on vague sources (SpotGamma, "CME research", "Cboe
  white papers"), two strong-rated sources were not found, one confirmed paper does not say what it claims
  (Bollerslev & Todorov), its gamma-flip definition has the sign backwards, and its precise win rates have no source.

---

## 5. Shortlist: first factors to test

Rules: FREE-NOW or FREE-WITH-PROXY; named by 2+ models or backed by a CONFIRMED strong source; not already tested.
Gamma-related items are included only as interactions that build on our best result, not as repeats of it.
Several definitions (VWAP, ATR, prior-day levels) may already exist among the ~800 derived inputs; check before
building.

1. **M84 Market intraday momentum, split by GEX** (5/5; Gao 2018 and Baltussen 2021 CONFIRMED). Rest-of-day return
   predicts the last half-hour; Baltussen ties it to negative dealer gamma, which is where our best result lives.
   Types 1, 5; 30m, last half-hour; also try 15m and 60m windows.
2. **M17 Pullback / bounce volume vs impulse volume** (5/5; the prompt's own example; volume link CONFIRMED only for
   daily stocks). Types 2, 6 vs 4, 8; 1m to 1h, same-time volume normalisation.
3. **M56 Anchored VWAP hold from the session extreme** (5/5; anecdotal, cheap). Types 2, 6 vs 3, 4, 7, 8; 5m, 15m.
   Test jointly with M17 (it is the second half of the prompt's example).
4. **M01 + M02 Pullback depth in ATR, speed and duration** (5/5 and 3/5). Types 2, 6 vs 3, 4, 7, 8; 5m to 1h; use
   continuous depth, not Fibonacci levels (Batchelor & Ramyar).
5. **M59 Prior-day high/low/close acceptance vs rejection** (5/5; mechanism CONFIRMED in FX by Osler). Types 10, 11,
   1, 5 vs 9, 4, 8; 5m to 1h.
6. **M60 Failed breakout / sweep and re-entry** (3/5; same Osler mechanism). Types 4, 8; 1m to 1h.
7. **M67 Round-number proximity** (4/5; Donaldson & Kim and Osler CONFIRMED). Types 3, 7, 9 near, 10, 11 after a
   clean break; all timeframes.
8. **M65 + M66 Prior-day value area and volume-profile nodes** (5/5 and 4/5; anecdotal but fully computable from
   1-minute volume). Types 9, 10, 11; 15m to 1h, day-level.
9. **M72 QQQ / IWM divergence from SPY** (5/5; data already held). Types 3, 4, 7, 8 vs 1, 2, 5, 6; 5m to 1h. Also
   serves as the breadth proxy (M73).
10. **M63 Opening gap size and fill status / open drive** (5/5). Types 1, 5 vs 4, 8, 9; first 30-60 minutes. Note the
    incidental Plastun et al. finding against gap-fill.
11. **M90 + M89 Pre-FOMC drift and macro-release windows** (3/5 and 4/5; Lucca & Moench CONFIRMED, +49 bp 1994-2011,
    smaller after 2011). Type 1 before 14:00 on FOMC days; release-window 1, 5 vs 4, 8 on 1m to 15m.
12. **M36 Leveraged-ETF rebalancing estimate into the close** (2/5; Cheng & Madhavan CONFIRMED; Baltussen names LETF
    hedging). Types 1, 5; last 30-60 minutes. Test jointly with M84, and note the skeptical Ivanov & Lenkey title.
13. **M87 Time-of-day conditioning and same-time RVOL (with M21)** (5/5 and 3/5; U-shape CONFIRMED by Harris and
    Wood-McInish-Ord). A conditioner for every other factor: types 9 midday vs 10, 11, 1, 5 near open and close.
14. **M44 VIX9D / VIX term-structure regime** (5/5; proxy from data held). Types 5, 6, 11 in inversion vs 2, 9 in
    steep contango; day-level regime.
15. **M23 Signed-volume proxy from 1-minute bars (and M24 delta divergence on the proxy)** (5/5 each; Chordia et al.
    CONFIRMED but found no next-day predictability). Types 1, 5, 10, 11 when aligned, 4, 8 when diverging; 1m to 15m.
    Lowest priority: the proxy may be too noisy.

Also worth a quick check alongside the list: M94 (volatility regime) as an interaction term, because the five models
disagree on its sign and it changes how every factor above should be read.
