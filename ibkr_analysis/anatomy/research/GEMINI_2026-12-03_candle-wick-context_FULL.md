# Intraday Candle & Wick Context: Research Findings & Experimental Protocol

---

# PART I: DEEP RESEARCH FINDINGS

## Executive Summary

* **Your intraday test findings align with the peer-reviewed record:** Across liquid developed markets (US equities, DAX/Bund futures, Japanese large caps, Swedish large caps), standalone single-candle patterns and simple oscillator filters fail to beat random benchmarks or buy-and-hold after transaction costs and data-snooping controls.
* **Wicks and ranges reliably predict volatility and liquidity, not directional reversals:** Range-based estimators using OHLC shadow/body geometry are mathematically minimal sufficient statistics for variance under zero-drift diffusion, outperform return-squared models for forecasting volatility, and coincide with temporary order-book liquidity pools rather than tradeable directional alpha.
* **Cross-sectional shadow anomalies exist mainly in daily, retail-heavy equities:** In Chinese A-shares (2009–2020), monthly factors built from daily upper-shadow volatility and upper/lower shadow composites show strong negative predictive power for next-month returns (ICIR down to $-2.47$ before costs); equivalent net-of-cost intraday evidence in liquid Western futures or FX has not been shown.
* **The "stall" outcome after a wick-heavy breakout has emerging intraday support, but profitability is untested:** A 2026 study on 1-minute NASDAQ-100 futures ($86,731$ bars) finds that local breakouts showing range re-entry, a dominant wick, and a reduced body suffer $11.78$ to $23.78$ percentage points lower directional continuity at $5$–$10$ minutes than matched breakouts—confirming your traders' first intuition qualitatively while leaving net profitability unestablished.
* **Discretionary "repeated-wick absorption" has not been shown from OHLC alone:** Order-book microstructure research shows short-horizon price dynamics are driven primarily by order flow imbalance (OFI explains $\approx 65\%$ of short-horizon mid-price variance), while raw volume and OHLC shapes are noisy projections that conflate passive absorption, liquidity vacuums, and mean-reverting noise.
* **Multi-candle sequences ($2$–$6$ bars) yield mixed daily results and weak intraday results:** Positive daily studies concentrate in emerging or earlier samples (e.g., Taiwan 50, S&P 500 1992–1996) and fail replication or collapse once transaction costs and multiple-testing adjustments are imposed.
* **Inside-the-bar data resolves key OHLC ambiguities:** Clock-time bars hide high-before-low sequencing and mix quiet with informed trading; volume-clock sampling, bar-close vs. bar-VWAP displacement, and order flow imbalance carry substantially higher signal-to-noise ratios than static candle geometry.
* **Pooled cross-asset pretraining beats single-instrument training at intraday horizons:** Universal deep models trained across hundreds of stocks or billions of multi-market K-lines (e.g., Sirignano & Cont, 2019; Jiang, Kelly, & Xiu, 2023; Kronos, 2025) consistently outperform single-asset models out of sample, though net-of-cost minute-horizon trading profitability remains unverified for foundation models.
* **Forcing models to prioritize candles over momentum lacks out-of-sample proof:** While conditioning architectures (FiLM, Gated Residual Networks, Temporal Fusion Transformers, tree interaction constraints) can cleanly make indicators modulate a candle encoder, no peer-reviewed study shows this constraint beats unconstrained regularized models out of sample—and complexity theory warns against overly rigid priors.
* **Honest validation requires path-aware labels and leakage-free resampling:** Triple-barrier labeling cleanly separates continue/stall/reverse states, while Combinatorial Purged Cross-Validation (CPCV), Deflated Sharpe Ratio (DSR), and Probability of Backtest Overfitting (PBO) are necessary once historical data has been reused across prior iterations.

---

## 1. Evidence on Wicks (Shadows) and Bodies as Predictors

### Academic Research

* **Intraday directional loss of continuity (wick + re-entry + small body):** [Castillo Perdomo et al. (2026)](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures) studied NASDAQ-100 futures from September 14 to December 11, 2025 ($86,731$ one-minute bars), testing outcomes at $5$- and $10$-minute horizons. They defined a "loss of directional continuity" (LDC) bar by three in-sample-calibrated conditions frozen out of sample: (1) local breakout followed by re-entry into the prior range, (2) reduced body, and (3) dominant wick in the breakout direction. Across $1,314$ out-of-sample matched pairs ($3,108$ total LDC events, $3.58\%$ of bars), directional continuity was **$11.78$ to $23.78$ percentage points lower** than for matched non-LDC breakouts, persisting under session-clustered logistic regression and non-overlapping windows. In component decomposition, re-entry and dominant wick drove the negative association with continuity, whereas reduced body alone had a smaller *positive* association. Trading profitability after costs was **not reported** (explicitly left unexamined).
* **Intraday DJIA single/multi-candle timing rules:** [Duvinage, Mazza, & Petitjean (2013)](https://www.researchgate.net/publication/256029886_The_Intraday_Performance_of_Market_Timing_Strategies_and_Trading_Systems_Based_on_Japanese_Candlesticks) evaluated $83$ Japanese candlestick market-timing rules on $5$-minute data for the $30$ DJIA constituents (exact sample years not reported in retrieved excerpts). Roughly one-third of rules showed gross apparent outperformance initially, but **zero rules beat buy-and-hold** once transaction costs and data-snooping corrections were applied (exact net bps not reported).
* **Intraday DAX and Bund futures with momentum filters:** [Fock, Klein, & Zwergel (2005)](https://www.pm-research.com/content/iijderiv/13/1/28) tested $5$-minute candlesticks on German DAX index futures and FGBL Bund futures (exact sample years not reported), both standalone and combined with momentum indicators. They found **no statistically significant predictive ability** for either standalone patterns or indicator-filtered patterns (exact return spreads not reported).
* **Daily developed-market equities (null findings):**
  * [Marshall, Young, & Rose (2006)](https://www.researchgate.net/publication/223853109_Candlestick_technical_trading_strategies_Can_they_create_value_for_investors) tested daily candlestick strategies conditioned on a $10$-day EMA trend on DJIA stocks (1992–2002) against an OHLC bootstrap and found **no value added** (exact spread not reported).
  * [Marshall, Young, & Cahan (2008)](https://www.researchgate.net/publication/5157791_Are_candlestick_technical_trading_strategies_profitable_in_the_Japanese_equity_market) applied the same daily framework to the $100$ largest Tokyo Stock Exchange stocks (1975–2004) and found **no positive abnormal returns** across the full $30$-year span, any $10$-year sub-period, or bull/bear regimes (exact spread not reported).
  * [Tharavanij, Siraprapasiri, & Rajchamaha (2017)](https://ideas.repec.org/a/sae/sagope/v7y2017i4p2158244017736799.html) tested daily reversal candlesticks on Thailand SET50 stocks (2006–2016) at $1$-, $3$-, $5$-, and $10$-day horizons under two exit methods and oscillator filters (%D, RSI, MFI). Most pattern returns were **statistically indistinguishable from zero**, binomial directional accuracy failed, and **adding RSI, %D, or MFI filters did not improve profitability or accuracy** (exact returns not reported).
  * A nonparametric daily test of Shooting Stars ($\text{body} \le 25\%$ of range, $\text{lower shadow} \le 5\%$) and Hammers ($\text{body} \le 25\%$, $\text{upper shadow} \le 5\%$) across $16,635$ trading days ([JIIBR, 2018](https://scholars.fhsu.edu/cgi/viewcontent.cgi?article=1101&context=jiibr)) found Shooting Stars coincided with local tops **$21.74\%$** of the time ($35/161$) vs. the unconditional base rate of **$21.40\%$** ($3,560/16,635$)—no meaningful lift.
* **Daily DJIA and emerging-market partial exceptions:** [Lu & Shiu (2016)](https://www.researchgate.net/publication/291557612_Can_1-day_candlestick_patterns_be_profitable_on_the_30_component_stocks_of_the_DJIA) reported that selected $1$-day patterns appeared profitable on daily DJIA stocks under bootstrap testing (sample years and exact net effect sizes not reported in retrieved excerpts). In Chinese A-shares (all Shanghai and Shenzhen stocks, 1999–2008, daily), [an empirical liquidity-stratified study](https://www.researchgate.net/publication/284069954_Are_candlestick_trading_strategies_effective_in_certain_stocks_with_distinct_features) found bearish harami and cross candles ($|C-O| < 0.20(H-L)$) predicted reversals mainly in **low-liquidity stocks** (optimal holding $5$ days bearish, $1$ day bullish; exact return spreads not reported).
* **Shadow-difference predictors on volatility indices and stock indices:** [Dai, Zhu, Chang, & Wen (2025)](https://ideas.repec.org/a/spr/fininn/v11y2025i1d10.1186_s40854-024-00682-8.html) defined monthly VIX upper shadow $US_t = H_t - \max(O_t, C_t)$, lower shadow $LS_t = \min(O_t, C_t) - L_t$, and their spread $ULD_t = US_t - LS_t$ to predict monthly S&P 500 excess returns (exact sample years not reported). Higher VIX $ULD$ predicted lower subsequent equity returns with in-sample $R^2$ up to **$2.531\%$** and out-of-sample $R^2_{OS}$ up to **$3.988\%$**. Earlier, Xie, Zhao, & Wang (2012) (cited in [Dai et al., 2025](https://www.researchgate.net/publication/387724513_Forecasting_stock_returns_the_role_of_VIX-based_upper_and_lower_shadow_of_Japanese_candlestick) and [JIIBR, 2018](https://scholars.fhsu.edu/cgi/viewcontent.cgi?article=1101&context=jiibr)) reported Granger causality from daily S&P 500 upper and lower shadows to stock returns (sample years and exact effect sizes not reported).
* **Range-based volatility and liquidity prediction (strongest academic domain):**
  * Under zero-drift Brownian motion, the triplet of body and shadow lengths $(|c|, \min(-l, h-c), \max(-l, h-c))$ is a minimal sufficient statistic for bar variance, motivating the [Garman & Klass (1980)](https://www.researchgate.net/publication/1742961_The_Garman-Klass_volatility_estimator_revisited) estimator.
  * [Alizadeh, Brandt, & Diebold (2002)](https://www.nber.org/papers/w8162) proved theoretically and empirically on daily FX rates that log price range is near-Gaussian, highly efficient, and robust to microstructure noise, uncovering two volatility factors (one persistent, one fast-reverting).
  * [Chou (2005)](https://muse.jhu.edu/pub/30/article/183856/pdf) introduced the Conditional Autoregressive Range (CARR) model, demonstrating that lagged OHLC ranges strongly forecast future volatility and render standard return-squared ARCH terms insignificant when included in GARCH variance equations (exact $R^2$ difference not reported in retrieved excerpt).
  * [Detollenaere & Mazza (2014)](https://ideas.repec.org/a/eee/jbfina/v48y2014icp386-395.html) and [Mazza (2015)](https://ideas.repec.org/a/eee/quaeco/v56y2015icp139-153.html) examined intraday OHLC candlestick configurations on NYSE Euronext equities ($15$-minute intervals in related Euronext work; exact sample years and spread bps not reported) and found that specific HLOC configurations predict **temporary order-book liquidity improvements** (better execution pools) rather than directional alpha.
* **Intraday body vs. overnight gap separation:** [Lou, Polk, & Skouras (2019)](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf) decomposed U.S. equity returns (excluding stocks under $\$5$ and bottom NYSE size quintile; intraday volume sample 1993–2013) into overnight (close-to-open) and intraday (open-to-close body) components aggregated monthly, finding strong same-period continuation and cross-period reversal (institutional momentum spread variation of $\approx 2\%$ per month, joint lagged $t$-statistics exceeding $20$).
* **Context dependence (bands, prior run, RSI, volume, time of day):** Conditioning on RSI/MFI/%D failed to rescue daily candlestick signals in Thailand, and momentum filters failed in $5$-minute DAX/Bund futures. Conditioning on **local breakout + range re-entry** did matter at $1$-minute NASDAQ-100 futures for *loss of continuity*. Systematic peer-reviewed tests of wick conditioning on Bollinger bands, exact prior-run length, or intraday time-of-day buckets across liquid futures/FX **have not been shown**.

### Serious Practitioner Research

* **Chinese A-share cross-sectional upper/lower shadow factors:** [Soochow Securities / 东吴证券 (2020)](https://www.scribd.com/document/840833881/20200619-%E4%B8%9C%E5%90%B4%E8%AF%81%E5%88%B8-%E6%8A%80%E6%9C%AF%E5%88%86%E6%9E%90%E6%8B%A5%E6%8A%B1%E9%80%89%E8%82%A1%E5%9B%A0%E5%AD%90-%E7%B3%BB%E5%88%97%E7%A0%94%E7%A9%B6-%E4%BA%8C-%E4%B8%8A%E4%B8%8B%E5%BD%B1%E7%BA%BF-%E8%9C%A1%E7%83%9B%E5%A5%BD%E8%BF%98%E6%98%AF%E5%A8%81%E5%BB%89%E5%A5%BD) backtested daily candlestick shadow factors aggregated monthly across all Chinese A-shares (January 1, 2009 – April 30, 2020). The upper-shadow standard-deviation factor (`蜡烛上_std`) delivered an annualized ICIR of **$-1.78$**, $5$-quintile long-short IR of **$1.64$**, and monthly win rate of **$68.38\%$**. Their composite upper/lower shadow factor (`UBL`) achieved a monthly mean IC of **$-0.034$**, annualized ICIR of **$-2.47$**, and gross $5$-quintile long-short annualized return of **$15.86\%$** (exact formula and net-of-cost return not reported in retrieved excerpts). Note that this is a slow, monthly cross-sectional short-term overreaction/retail-chasing anomaly in A-shares, not a $1$–$15$ minute directional reversal signal in liquid futures.
* **WorldQuant / Kakushadze formulaic OHLCV alphas:** [Kakushadze (2016)](https://arxiv.org/pdf/1601.00991) published $101$ production-style daily U.S. equity alphas (average holding period **$0.6$–$6.4$ days**, mean pairwise correlation **$15.9\%$**), several of which use normalized body-to-range ratios, upper/lower range position, and close-to-VWAP deviations; individual per-alpha Sharpe ratios are not reported in the paper.

**Verdict: `mixed`** (strongly `supported` for volatility forecasting, temporary order-book liquidity shifts, and daily cross-sectional A-share upper-shadow factors; `not supported` for standalone intraday directional reversals after costs).

---

## 2. Sequences, Not Single Candles

### Academic Research

* **Three-day S&P 500 sequences and replication failures:** [Caginalp & Laurent (1998)](https://ideas.repec.org/a/taf/apmtfi/v5y1998i3-4p181-205.html) tested eight $3$-day reversal patterns (e.g., Three Outside Up/Down) conditioned on a prior trend across daily S&P 500 stocks (1992–1996), claiming significant out-of-sample predictability and compounded annualized returns over $200\%$ after costs. Subsequent academic tests overturned this result: [Horton (2009)](https://www.researchgate.net/publication/223139330_Stars_crows_and_doji_The_use_of_candlesticks_in_stock_selection) examined $349$ U.S. stocks (daily; sample years not reported) and found **little value over buy-and-hold**, and [Hutton (2015)](https://open.uct.ac.za/bitstream/handle/11427/28975/thesis_com_2015_hutton_simon.pdf?sequence=1) found **no statistically significant predictive power** for Three Outside Up/Down patterns using the same binomial framework.
* **Two-day sequences in emerging markets:** [Lu, Shiu, & Liu (2012)](https://www.scribd.com/document/912699077/Profitable-Candlestick-Trading-Strategie) tested six $2$-day reversal patterns conditioned on a $5$-day moving-average trend on daily Taiwan 50 stocks (including 2002–2008 subperiods and 2009–2011 out-of-sample), entering at the next open and exiting on the opposite signal. After transaction costs, three bullish patterns were profitable: Piercing (**$13.25\%$** average return, $n=11$), Bullish Engulfing (**$4.41\%$**, up to $n=149$), and Bullish Harami (**$3.60\%$**), confirmed via $500$-run OHLC resampling bootstraps; bearish $2$-day patterns were not reliably profitable. Small event counts ($n=11$) and long holding windows limit generalization to minute horizons.
* **Multi-candle data-snooping controls:** Rigorous multiple-testing frameworks—White's Reality Check ([Sullivan, Timmermann, & White, 1999](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691)), Hansen's Superior Predictive Ability (SPA) test ([Duvinage et al., 2013](https://www.researchgate.net/publication/256029886_The_Intraday_Performance_of_Market_Timing_Strategies_and_Trading_Systems_Based_on_Japanese_Candlesticks)), and the False Discovery Rate ($FDR^{+/-}$) ([Bajgrowicz & Scaillet, 2012](https://ideas.repec.org/a/eee/jfinec/v106y2012i3p473-491.html))—consistently show that multi-bar candlestick and technical rules that look strong in isolation fail once the full search universe of rules is penalized. In [Duvinage et al. (2013)](https://www.researchgate.net/publication/256029886_The_Intraday_Performance_of_Market_Timing_Strategies_and_Trading_Systems_Based_on_Japanese_Candlesticks), $5$-minute multi-candle patterns in the $83$-rule library failed to beat buy-and-hold after bias correction and costs.
* **Specific $2$–$6$ bar discretionary sequences (repeated wicks against a push; shrinking bodies with growing wicks):** Formal peer-reviewed tests isolating *consecutive* $2$–$6$ bar repeated-wick "absorption" sequences or monotonic shrinking-body/growing-wick sequences at minute horizons **have not been shown**. The closest peer-reviewed evidence for multi-bar morphology comes from panel CNNs trained on $5$-, $20$-, and $60$-day OHLC image sequences ([Jiang, Kelly, & Xiu, 2023](https://www.aidf.nus.edu.sg/wp-content/uploads/2022/02/Xiu-Re-Imagining-Price-Trends.pdf)), which capture multi-bar price/volume shapes at daily horizons rather than hand-coded $2$–$6$ bar intraday patterns.
* **Why discretionary chart reads feel convincing in hindsight:** [Hasanhodzic, Lo, & Viola (2019)](https://www.researchgate.net/publication/267705407_Do_humans_perceive_temporal_order_in_asset_returns) documented that in an MIT Sloan pilot, human subjects scored **$55.6\%$** distinguishing real S&P 500 stock charts from synthetic random walks (statistically indistinguishable from random guessing). In their larger gamified experiment ($8,015$ guesses across $8$ datasets), subjects beat chance on $7$ of $8$ datasets when distinguishing real charts from randomly *permuted* returns—showing humans can perceive *temporal volatility clustering*, not forward directional predictability. This directly explains your blind-test outcome.

### Serious Practitioner Research

* Practitioner compilations (e.g., [Stick Stock's 2026 review](https://stick-stocks.com/blog/en/do-candlestick-patterns-work) synthesizing Marshall et al., Duvinage et al., Jönsson's 2016 Swedish OMXS30 thesis on $29$ stocks over 2007–2015, and Tharavanij et al.) confirm that classical multi-bar named patterns show no transferable win rate across assets or timeframes, and that apparent discretionary edge relies on hindsight-selected context rather than repeatable rule definitions.

**Verdict: `mixed`** (weak/mixed in daily emerging-market equities; `not supported` for intraday classical rules after costs and data-snooping controls; `not studied` formally for repeated-wick absorption and shrinking-body sequences at $1$–$15$m).

---

## 3. The "Stall" Outcome (Continue vs. Pause vs. Reverse)

### Academic Research

* **Intraday breakouts losing directional continuity:** [Castillo Perdomo et al. (2026)](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures) explicitly frame the post-push outcome around *loss of directional continuity* rather than binary reversal, showing that $1$-minute NASDAQ-100 futures breakouts (Sept–Dec 2025) exhibiting range re-entry plus a dominant wick suffer **$11.78$ to $23.78$ percentage points lower continuation** over the next $5$–$10$ minutes compared with matched breakouts.
* **Extreme $1$-minute moves mostly fail to immediately reverse:** Rif & Utz (2021) (cited in [Castillo Perdomo et al., 2026](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures)) found that among Nasdaq-100 constituent stocks at $1$-minute resolution (sample years not reported), only **$\approx 31\%$** of extreme downward moves reversed in the following minute, implying roughly **$\approx 69\%$** either continued or stalled.
* **Zero-return / stall intervals and order-book liquidity:** [Mazza (2015/2016)](https://shs.cairn.info/revue-finance-2015-2-page-7?lang=en) analyzed $15$-minute zero-return (flat/stall) bars on NYSE Euronext limit order books (exact sample years and effect sizes not reported), linking zero-return intervals directly to lower informed-trading intensity and specific bid-ask depth/slope states rather than illiquidity alone.
* **Range contraction and volatility clustering:** Range-based volatility models ([Chou, 2005](https://muse.jhu.edu/pub/30/article/183856/pdf); [Alizadeh, Brandt, & Diebold, 2002](https://www.nber.org/papers/w8162)) establish that volatility contains a fast-mean-reverting component alongside a persistent component—meaning range spikes (climactic bars) are statistically followed by mean reversion in bar range (narrower bars/consolidation), though predicting *directional breakout* after a stall is separate and far weaker.
* **Gap in the literature:** Formal academic three-class studies explicitly separating **continue vs. sideways stall vs. reverse** after sharp intraday pushes (defining stall via volatility-scaled excursion bands, time-to-barrier expiration, or range compression) **have not been shown** at $1$–$15$ minute horizons across liquid markets.

### Serious Practitioner Research

* **Narrow-range contraction (NR4 / NR7):** Toby Crabel's classic futures research (summarized in [StockCharts' NR7 technical specification](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/narrow-range-day-nr7)) defines range contraction via NR4/NR7 (narrowest high–low range in $4$ or $7$ bars) or narrowest $1$-period ATR. Practitioners emphasize that contraction signals **pending range expansion**, not directional bias—direction remains neutral without a breakout trigger. No peer-reviewed effect size is reported in this practitioner reference.
* **Three-class labeling in quant practice:** In quantitative ML, a "stall" is operationalized cleanly as the **vertical-barrier (timeout) class ($y = 0$)** in triple-barrier labeling—price fails to hit either the upper ($+k\sigma$) or lower ($-k\sigma$) volatility-scaled barrier within horizon $H$ ([arXiv:2404.01866v2, 2024](https://arxiv.org/html/2404.01866v2)).

**Verdict: `mixed`** (loss of directional continuity and range mean-reversion are `supported`, but explicit three-class continue/stall/reverse predictability after intraday pushes is largely `not studied` in peer-reviewed finance).

---

## 4. Inside-the-Bar Information

### Academic Research

* **Order flow imbalance (OFI) vs. raw volume:** [Cont, Kukanov, & Stoikov (2014)](https://arxiv.org/abs/1011.6402) analyzed high-frequency limit order book events across $50$ U.S. stocks (exact sample years not reported). Defining OFI as net liquidity additions minus cancellations and market-order executions at the best bid/ask, they found a linear relationship explaining an average **$R^2 = 65\%$** of contemporaneous short-horizon mid-price changes, with slope inversely proportional to book depth. Crucially, they found the relationship between price changes and raw trade volume is **noisy and far less robust** than OFI.
* **Multi-level deep OFI for forward alpha:** [Kolm, Turiel, & Westray (2023)](https://ideas.repec.org/a/bla/mathfi/v33y2023i4p1044-1081.html) extended OFI across multiple order-book depth levels using deep neural networks to forecast multi-horizon intraday returns (exact universe, years, and Sharpe/accuracy not reported in retrieved excerpt), confirming that inside-the-bar order-book event sequences carry directional information invisible in OHLC bars.
* **Volume-clock bars and bulk flow toxicity (VPIN):** [Easley, López de Prado, & O'Hara (2012)](https://www.stern.nyu.edu/sites/default/files/assets/documents/con_035928.pdf) studied E-mini S&P 500 futures (e.g., May 2010 averaging $2,650,391$ quote updates and $789,676$ trade-driven updates/day). They showed that fixed clock-time bars distort information arrival; sampling in **volume time** (constant volume buckets) and measuring standardized buy/sell volume imbalance (VPIN) isolates informed toxic flow from passive liquidity provision.
* **Bar VWAP vs. Close:** Quantitative alpha libraries ([Kakushadze, 2016](https://arxiv.org/pdf/1601.00991); [AlphaDiverse, 2026](https://arxiv.org/pdf/2609.29014)) routinely use close-minus-VWAP displacement scaled by range or price as a proxy for whether late-bar price moved away from the volume-weighted center of mass (a lightweight proxy for unabsorbed vs. absorbed excursion). However, peer-reviewed studies isolating **intraday bar-VWAP-vs-close specifically on long-wick bars** at $1$–$15$m horizons **have not been shown**.
* **Order of High and Low inside a bar, and volume concentrated at the wick:** Peer-reviewed empirical studies testing whether knowing *high-before-low vs. low-before-high* inside a $1$–$15$m bar predicts subsequent return or separates rejection from absorption **have not been shown** (though [Garman & Klass, 1980](https://www.researchgate.net/publication/1742961_The_Garman-Klass_volatility_estimator_revisited) note that under zero-drift diffusion, flipping path order leaves variance estimates unchanged, implying any directional signal from H/L ordering must arise from non-Markovian microstructure dynamics).

### Serious Practitioner Research

* **The bar-resolution indeterminacy problem:** [OHLCV.io (2026)](https://ohlcv.io/posts/backtesting-pitfalls/04-bar-resolution/) documents that OHLC bars destroy the intra-bar path (whether the high printed before or after the low), forcing naive backtesters to assume heuristics (e.g., low-before-high on up bars) that create severe stop/target simulation errors and conflate opposite intra-bar trajectories into identical candles.
* **Footprint / volume-at-price wick imbalances:** Institutional execution primers ([LabinatorSolutions institutional trading reference](https://github.com/LabinatorSolutions/awesome-institutional-trading/blob/main/README.md)) distinguish a **news/liquidity vacuum wick** (thin volume traded in the wick) from **absorption** (heavy aggressive volume executed at the wick extreme that fails to push price further, leaving close far below/above bar VWAP). While conceptually consistent with OFI/book-depth theory, quantitative out-of-sample effect sizes for wick-localized volume profiles across liquid futures **have not been published**.

**Verdict: `supported` for order-book/volume-clock microstructure (OFI, VPIN); `not studied` for H-before-L sequencing and wick-localized volume profiles as explicit predictors.**

---

## 5. How to Feed Candles to a Learning Model

### Academic Research

* **2-D Chart Images + Panel CNNs:** [Jiang, Kelly, & Xiu (2023)](https://www.aidf.nus.edu.sg/wp-content/uploads/2022/02/Xiu-Re-Imagining-Price-Trends.pdf) (*Journal of Finance*, 78(6), 3193–3249) represented U.S. stock OHLC + moving-average + volume histories (1993–2019, daily) as 2-D black-and-white pixel images over $5$-, $20$-, and $60$-day lookbacks (`I5`, `I20`, `I60`), normalized within each window so price levels are scale-invariant. A panel CNN trained jointly across all stocks predicted $5$-, $20$-, and $60$-day return direction (`R5`, `R20`, `R60`), producing positive out-of-sample equal-weight and value-weight long-short decile Sharpe ratios (exact Sharpe numbers not reported in retrieved excerpts). Crucially, models pretrained on U.S. equities transferred positively to **international markets** and **across timescales** (e.g., `I5/R5` transferred to `I20/R20`). Note: tested at daily/multi-day horizons, not $1$–$15$m futures.
* **Universal pooled intraday pretraining (LSTM on tick/LOB):** [Sirignano & Cont (2019)](http://rama.cont.perso.math.cnrs.fr/pdf/SirignanoCont2019.pdf) (*Quantitative Finance*, 19(9), 1449–1459) trained a $3$-layer LSTM ($50$ units/layer) on high-frequency order/trade records across $\approx 1,000$ NASDAQ stocks ($\approx 500$ train, $\approx 500$ unseen test; sub-second to multi-second intervals; exact years and accuracy percentages not reported, noting accuracy well above $50\%$ where even $+1\%$ is material). The **universal pooled model** beat $500$ stock-specific models and linear VAR out of sample—including on **completely unseen stocks**—and remained stationary one year out of sample.
* **Self-supervised K-line foundation models:** [Shi et al. (2025) — Kronos](https://arxiv.org/abs/2508.02739) (working paper) pretrained an autoregressive Transformer on **$12+$ billion OHLCV K-line records from $45$ global exchanges**. Rather than raw prices or ad-hoc ratios, Kronos uses **Binary Spherical Quantization (BSQ)** to map continuous OHLCV vectors into hierarchical coarse/fine discrete tokens, combined via cross-attention with historical embeddings. Zero-shot forecasting boosted **RankIC by $93\%$** over baseline time-series models (exact absolute RankIC, intraday-only net-of-cost Sharpe, and fine-tuning vs. zero-shot delta at $1$–$5$m not reported in retrieved excerpts).
* **Hand-built shape features vs. learned encoders & normalization:**
  * [Gu, Kelly, & Xiu (2020)](https://academic.oup.com/rfs/article/33/5/2223/5758276) ($\approx 30,000$ U.S. stocks, 1957–2016, monthly) showed trees and neural networks outperform linear models specifically because of nonlinear interactions across features; a bottom-up NN timing S&P 500 improved annualized OOS Sharpe by $0.26$ in their working paper.
  * [A 2024 Temporal Fusion Transformer (TFT) crypto study](https://arxiv.org/html/2412.14529v1) reported that grouping time series into behavioral subseries/categories before TFT training improved directional accuracy and trading returns over standard LSTM and vanilla TFT, while explicitly warning of a **key failure mode**: as timeframe/volatility extremes widen, extreme fluctuations degrade Transformer generalization.
  * Direct controlled benchmarks comparing **hand-built OHLC ratios vs. 1-D CNN vs. Transformer vs. 2-D chart images** on the *same* $1$–$15$m futures/FX dataset after realistic transaction costs **have not been shown**.
* **Documented failure modes of cross-instrument pretraining at intraday horizons:**
  * **Tick-size and microstructure heterogeneity:** Tick-to-volatility ratio (large-tick vs. small-tick assets) alters discrete wick quantization and queue dynamics; pooling without tick/ATR normalization leaks regime differences.
  * **Session/auction artifacts:** Equity open/close auctions vs. 24/7 crypto vs. FX fixings create non-stationary volume/wick spikes at fixed clock times.
  * **Volatility regime shifts:** Extreme tail volatility breaks fixed-window normalization and Transformer attention scaling ([arXiv:2412.14529v1, 2024](https://arxiv.org/html/2412.14529v1)).

### Serious Practitioner Research

* Practitioner pipelines converge on **log-return / ATR-scaled translation-invariant representations** (e.g., $\ln(H_t/O_t)/\text{ATR}_t$, $\ln(L_t/O_t)/\text{ATR}_t$, $\ln(C_t/O_t)/\text{ATR}_t$, plus relative log-volume z-scored by time-of-day bucket) rather than raw prices, ensuring scale invariance across instruments and volatility regimes. Multi-timeframe stacking (aligning higher-timeframe *completed* bars or causal rolling windows onto lower-timeframe rows) is standard practice, though its incremental lift over single-timeframe deep sequence models is rarely reported with proper leakage controls.

**Verdict: `supported` for pooled cross-instrument pretraining and scale-invariant learned representations at daily/tick horizons; `mixed` / `not studied` for head-to-head encoder comparisons and fine-tuned foundation models net of costs at $1$–$15$m.**

---

## 6. Letting the Model Weigh Candles Against Momentum Without Hard-Coding It

### Academic Research

* **Why standard models ignore candles when given momentum:** In unconstrained tabular models (GBDTs, MLPs), low-frequency smooth oscillators (RSI, z-score inside volatility bands, slope) have lower estimation variance and stronger univariate correlation with short-horizon continuation than noisy single-bar wick ratios—so greedy splits and L2-regularized weights allocate almost all capacity to momentum.
* **Conditioning architectures from machine learning (methodologically established, untested head-to-head for intraday candles):**
  * **Feature-wise Linear Modulation (FiLM):** [Perez et al. (2018)](https://arxiv.org/abs/1709.07871) introduced FiLM, where a conditioning vector $z$ (here: indicator/momentum state—RSI, band position, trend slope, ATR percentile) outputs affine scale and shift parameters $(\gamma(z), \beta(z))$ that modulate the intermediate channels $h$ of a primary encoder (here: a 1-D CNN or Transformer reading the raw normalized OHLCV candle sequence): $\text{FiLM}(h \mid z) = \gamma(z) \odot h + \beta(z)$. This forces the primary pathway to process candle structure while indicators act strictly as contextual modifiers.
  * **Gated Residual Networks & Variable Selection (TFT):** [Lim et al. (2021)](https://www.researchgate.net/publication/352448180_Temporal_Fusion_Transformers_for_interpretable_multi-horizon_time_series_forecasting) (*International Journal of Forecasting*, 37(4)) use static/regime context vectors to gate temporal attention and variable selection weights, allowing regime state (momentum/volatility) to re-weight specific lagged bars dynamically.
  * **Non-greedy / XOR interaction findings in finance:** Research cited alongside [Bailey & López de Prado (2014)](https://www.researchgate.net/publication/286121118_The_Deflated_Sharpe_RatioCorrecting_for_Selection_Bias_BacktestOverfitting_and_Non-Normality) notes that greedy tree algorithms struggle when technical indicators exhibit **XOR-like conditional interactions** (where a candle shape means opposite things depending on momentum regime), whereas non-greedy or explicitly interactive structures capture them better.
  * **Counter-evidence—the "Virtue of Complexity":** [Kelly, Malamud, & Zhou (2024)](https://economics.yale.edu/sites/default/files/2024-01/The%20Journal%20of%20Finance%20-%202023%20-%20KELLY%20-%20The%20Virtue%20of%20Complexity%20in%20Return%20Prediction%20(1).pdf) (*Journal of Finance*, 79(1), 459–503) proved theoretically and empirically on U.S. equity market timing that overparameterized models ($P > T$) paired with strong ridge shrinkage outperform parsimonious, heavily constrained models out of sample. This implies that **hard architectural constraints only help if the domain prior ("candles first, momentum as modifier") is genuinely true**; if momentum truly carries $95\%$ of the signal, forcing candle dominance will *degrade* out-of-sample Sharpe.
* **Critical gap:** No peer-reviewed empirical paper has tested whether a "candle-first, momentum-as-modifier" architecture (FiLM, gated cross-attention, or GBDT interaction/monotonic constraints) beats an unconstrained regularized model out of sample in liquid markets. **This has not been shown.**

### Serious Practitioner Research

* In GBDTs (LightGBM/XGBoost), practitioners implement soft inductive bias via **`interaction_constraints`** (grouping candle features with regime features so trees must branch on regime + candle pairs rather than deep momentum-only trees), **feature subsampling (`colsample_bytree`)** applied asymmetrically, or **two-stage residualization / meta-labeling** (stage 1 models momentum/regime baseline; stage 2 predicts *whether the baseline move stalls or reverses* using candle sequence + inside-the-bar features). Empirical public benchmarks proving out-of-sample superiority of these constraints over unconstrained GBDTs on intraday OHLCV are not reported.

**Verdict: `not studied`** (conditioning mechanisms like FiLM and TFT are well established in ML, but their out-of-sample superiority for forcing candle-first weighting over unconstrained models in financial markets has not been shown).

---

## 7. Labels and Honest Evaluation

### Academic Research

* **Triple-barrier labeling for continue / stall / reverse:** Introduced by López de Prado (2018) and empirically compared against fixed-horizon close labels in recent financial ML studies (e.g., [Supervised Autoencoder MLP, arXiv:2404.01866v2, 2024](https://arxiv.org/html/2404.01866v2)), triple-barrier labeling sets two horizontal barriers scaled by rolling volatility ($\pm k \cdot \sigma_t$, where $\sigma_t$ is causal EWMA/ATR volatility) and a vertical timeout barrier at horizon $H$:
  * Upper barrier hit first $\rightarrow +1$ (continuation if aligned with prior push, or reversal if opposite).
  * Lower barrier hit first $\rightarrow -1$.
  * Vertical barrier hit first $\rightarrow 0$ (**stall / consolidation**).
  * *Critical intraday caveat:* Evaluating triple barriers strictly on OHLC bars suffers from the **bar-resolution problem** whenever both upper and lower barriers lie inside the same bar's $[L, H]$ range ([OHLCV.io, 2026](https://ohlcv.io/posts/backtesting-pitfalls/04-bar-resolution/)); tick or $1$-second trade data should resolve first-touch timestamps whenever possible.
* **Purging, embargo, and Combinatorial Purged Cross-Validation (CPCV):** Overlapping multi-bar labels (e.g., $10$-minute horizons evaluated on $1$-minute bars) leak future information across adjacent train/validation boundaries. [Arian, Norouzi, & Seco (2024)](https://www.researchgate.net/publication/412275861_Backtest_Overfitting_in_the_Machine_Learning_Era_A_Comparison_of_Out-of-Sample_Testing_Methods_in_a_Synthetic_Controlled_Environment) benchmarked Walk-Forward, standard K-Fold, Purged K-Fold, and **CPCV** in synthetic financial environments with non-stationarity, autocorrelation, and regime shifts. CPCV delivered the **lowest Probability of Backtest Overfitting (PBO)** and **superior Deflated Sharpe Ratio (DSR)**, markedly outperforming Walk-Forward and standard K-Fold (exact numeric PBO/DSR margins not reported in retrieved excerpts). Notice also that [Castillo Perdomo et al. (2026)](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures) explicitly verified robustness using **non-overlapping evaluation windows** and session-clustered standard errors.
* **Judging a new model after exhausting historical data:**
  * **Deflated Sharpe Ratio (DSR):** [Bailey & López de Prado (2014)](https://www.researchgate.net/publication/286121118_The_Deflated_Sharpe_RatioCorrecting_for_Selection_Bias_BacktestOverfitting_and_Non-Normality) (*Journal of Portfolio Management*, 40(5), 94–107) adjusts the observed Sharpe ratio for non-normality (skewness, excess kurtosis) and the number of prior independent strategy trials $N$ explored on the same dataset. Crucially, $N$ must include *earlier failed designs* run on that history.
  * **Probability of Backtest Overfitting (PBO):** [Bailey, Borwein, López de Prado, & Zhu (2017)](https://www.researchgate.net/publication/318600389_The_probability_of_backtest_overfitting) (*Journal of Computational Finance*) estimates the probability that the highest in-sample configuration underperforms the median out-of-sample across combinatorial splits.
  * **Multiple-testing hurdles:** Harvey, Liu, & Zhu (2016) (summarized in [ResearchGate references alongside Bailey & López de Prado](https://www.researchgate.net/publication/286121118_The_Deflated_Sharpe_RatioCorrecting_for_Selection_Bias_BacktestOverfitting_and_Non-Normality)) argue newly mined financial signals require a **$t$-statistic greater than $3.0$** rather than $2.0$.
  * **Held-out markets as a substitute for held-out time:** Both [Sirignano & Cont (2019)](http://rama.cont.perso.math.cnrs.fr/pdf/SirignanoCont2019.pdf) ($500$ unseen NASDAQ stocks) and [Jiang, Kelly, & Xiu (2023)](https://www.aidf.nus.edu.sg/wp-content/uploads/2022/02/Xiu-Re-Imagining-Price-Trends.pdf) (international equity transfer) validate out-of-sample generalization across *unseen assets*. However, held-out markets are an **imperfect substitute** for held-out time whenever assets share a common macro/volatility factor (e.g., testing an ES model on NQ over the same historical dates shares $\approx 90\%$ macro shocks). True temporal forward testing (paper/small-size live logging on fresh dates) remains irreplaceable once historical data is burned.

### Serious Practitioner Research

* Practitioners dealing with exhausted historical datasets combine: (1) **cross-asset blind holdouts** chosen from *uncorrelated* asset classes (e.g., train on equity index futures, evaluate frozen model on gold/crude/EURUSD futures), (2) **preregistered prospective forward testing** over a fixed calendar/trade count with immutable feature and hyperparameter hashes, and (3) **transaction-cost stress testing** (doubling spread + slippage + $1$-bar execution delay).

**Verdict: `supported`** (triple-barrier, purging/embargo, CPCV, DSR, and PBO are rigorously supported; cross-market holdouts are supported only as a complement to, not a replacement for, fresh forward time).

---

## 8. Reasons This May Not Work (Pricing, Decay, Costs, and What Would Have to Be True)

### Academic Research

* **Transaction costs wipe out gross technical edges:** [Bajgrowicz & Scaillet (2012)](https://scaillet.ch/pdfs/BajSca.pdf) (*Journal of Financial Economics*, 106(3), 473–491) showed that even technical rules selected via False Discovery Rate in-sample lack out-of-sample persistence, and their historical gains are **completely offset by conservative transaction costs**—especially because high-frequency rules generate heavy turnover. [Duvinage et al. (2013)](https://www.researchgate.net/publication/256029886_The_Intraday_Performance_of_Market_Timing_Strategies_and_Trading_Systems_Based_on_Japanese_Candlesticks) confirmed the exact same collapse at $5$-minute intervals on DJIA stocks.
* **Post-publication and market-maturity decay:**
  * [McLean & Pontiff (2016)](https://colab.ws/articles/10.1111/jofi.12365) (*Journal of Finance*, 71(1), 5–32; [2013 working paper](https://www.fmg.ac.uk/sites/default/files/2020-08/Jeffrey-Pontiff.pdf) on $82$ anomalies) documented out-of-sample statistical-bias decay of $\approx 10\%$–$18.9\%$ and post-publication return decay of **$-32.2\%$ to $-36.6\%$** overall (reaching **$-56.6\%$** beyond $60$ months post-publication), with **strongest decay in assets cheapest to arbitrage**. [Jacobs & Müller (2020)](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/anomaly-discovery-and-arbitrage-trading/288B9ACC3ED51C1ADDAF32C612999867) (*JFE*, 135, 213–230) confirmed global post-publication attenuation in U.S. markets.
  * [Hsu, Taylor, & Wang (2016)](https://ideas.repec.org/a/eee/inecon/v102y2016icp188-208.html) (*Journal of International Economics*, 102, 188–208) tested technical rules across $30$ developed and emerging FX currencies with stepwise data-snooping control and found that technical predictability decays as markets mature and arbitrageurs enter, surviving mostly in less mature emerging currencies.
* **Arbitrage speed at minute horizons:** In modern electronic order books (ES, NQ, EURUSD, BTC perpetuals), market makers and HFT firms observe real-time order-book queue depletion and OFI at microsecond–second latencies ([Cont et al., 2014](https://arxiv.org/abs/1011.6402); [Sirignano & Cont, 2019](http://rama.cont.perso.math.cnrs.fr/pdf/SirignanoCont2019.pdf)). By the time a $1$- or $5$-minute candle *closes* and prints a long wick, any predictable microsecond/second-scale mean reversion has already been arbitraged—leaving only residual noise or execution-level liquidity shifts ([Detollenaere & Mazza, 2014](https://ideas.repec.org/a/eee/jbfina/v48y2014icp386-395.html)).

### What Would Have to Be True for Wick Context to Be Worth Trading at Minute Horizons

1. **You use it as a filter, exit, or execution signal rather than a standalone market-order reversal trade:** Avoiding chasing a breakout after an LDC wick ([Castillo Perdomo et al., 2026](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures)) or timing passive limit execution during temporary liquidity pools ([Detollenaere & Mazza, 2014](https://ideas.repec.org/a/eee/jbfina/v48y2014icp386-395.html)) pays **zero or negative effective spread**, dramatically lowering the hurdle compared with crossing the spread on a reversal trade.
2. **You hold beyond pure microstructure noise (or trade larger volatility regimes):** Expected move must exceed round-trip half-spread + slippage + fees by a comfortable margin (typically requiring either $15$m–$4$h holding horizons, high-volatility windows, or passive limit-order entry with realistic fill modeling).
3. **You augment OHLC wicks with inside-the-bar order-flow or volume-location data:** Pure OHLC cannot separate a low-volume news spike from genuine passive absorption; adding OFI, signed volume imbalance, or bar-VWAP displacement is likely required to make wick context informative.
4. **The edge comes from slow behavioral/institutional positioning rather than microsecond latency:** For example, forced intraday stop-runs around widely watched levels (prior session high/low, VWAP, opening range) where inventory rebalancing plays out over $10$–$60$ minutes rather than $100$ milliseconds.

**Verdict: `supported`** (cost erosion, post-publication decay, and microstructure arbitrage at minute horizons are strongly supported).

---

## Top 10 Most Promising Look-Ahead-Free Candle & Wick Features / Representations to Test

Ranked by empirical support, theoretical grounding, and practical signal-to-noise ratio at $1$-minute to $1$-day horizons. Every formula uses only data available at or before bar $t$ close (with $\epsilon > 0$ preventing zero division).

1. **Breakout Re-Entry + Dominant-Wick LDC Indicator (Continuous & Binary)**
   * **Definition:** Given rolling causal prior range $[L_{t-W:t-1}, H_{t-W:t-1}]$, for an upward probe ($H_t > H_{t-W:t-1}$): re-entry depth $r^{\text{re}}_t = (H_t - C_t) / \text{ATR}_t$, upper-wick dominance $u_t = (H_t - \max(O_t, C_t)) / (H_t - L_t + \epsilon)$, and indicator $\mathbb{I}(H_t > H_{t-W:t-1} \land C_t \le H_{t-W:t-1})$. Symmetric for downward probes. Test primarily as a *continuation-veto / stall* feature rather than a naked reversal trigger.
   * **Horizon:** $5$–$15$ minutes (also testable at $1$h–$1$d).
   * **Strongest source:** [Castillo Perdomo et al. (2026)](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures).
   * **Data needed:** $1$m–$15$m OHLC.

2. **Bar Order Flow Imbalance (OFI) Normalized by Depth or Volume**
   * **Definition:** Cumulative best-bid/ask order flow imbalance over bar $t$: $\text{OFI}_t = \sum_{k \in t} (\Delta q^B_k - \Delta q^A_k)$, scaled by average top-of-book depth $\bar{D}_t$ (or approximated via signed aggressor volume $(V^{\text{buy}}_t - V^{\text{sell}}_t) / (V_t + \epsilon)$ if only trades are available), interacted with upper/lower wick ratio to separate absorption (heavy positive OFI + long upper wick) from thin-book spike.
   * **Horizon:** $10$ seconds – $15$ minutes.
   * **Strongest source:** [Cont, Kukanov, & Stoikov (2014)](https://arxiv.org/abs/1011.6402); [Kolm, Turiel, & Westray (2023)](https://ideas.repec.org/a/bla/mathfi/v33y2023i4p1044-1081.html).
   * **Data needed:** L1/L2 LOB updates (or tick trades with aggressor side).

3. **Close-to-Bar-VWAP Displacement Scaled by Bar Range**
   * **Definition:** $\text{CVWAP}_t = (C_t - \text{VWAP}_t) / (H_t - L_t + \epsilon)$, paired with wick-volume fraction $V^{\text{wick}}_t / (V_t + \epsilon)$ (share of bar volume executed strictly inside the upper or lower shadow). Measures whether volume traded in the wick or near the close.
   * **Horizon:** $1$m–$1$d.
   * **Strongest source:** [Kakushadze (2016)](https://arxiv.org/pdf/1601.00991); [AlphaDiverse (2026)](https://arxiv.org/pdf/2609.29014); practitioner volume-profile theory.
   * **Data needed:** Trade ticks (or bar VWAP + sub-bar trades/volume-at-price).

4. **Volume-Clock / Dollar-Clock Resampled OHLC Bars + VPIN**
   * **Definition:** Sample a new OHLC bar every fixed rolling fraction of average daily volume (e.g., $1/50$th or $1/200$th of trailing $20$-day ADV) instead of fixed minutes, then compute standard shadow/body ratios and bulk-classified volume imbalance ($\text{VPIN}_t = \frac{1}{n}\sum |V^{\text{buy}}_\tau - V^{\text{sell}}_\tau| / V_{\text{bucket}}$).
   * **Horizon:** Event-time (equivalent to $\approx 1$m–$30$m depending on activity).
   * **Strongest source:** [Easley, López de Prado, & O'Hara (2012)](https://www.stern.nyu.edu/sites/default/files/assets/documents/con_035928.pdf).
   * **Data needed:** Tick trades (price + size).

5. **Garman–Klass / Log-Range Volatility Expansion & Compression Ratios**
   * **Definition:** Bar log-range $R_t = \ln(H_t / L_t)$ and Garman–Klass bar variance $\hat{\sigma}^2_{\text{GK},t} = 0.5[\ln(H_t/L_t)]^2 - (2\ln 2 - 1)[\ln(C_t/O_t)]^2$, expressed relative to trailing EWMA: $R_t / \text{EWMA}_W(R)$ and rank within trailing $W$ bars (continuous NR4/NR7). Predicts volatility expansion/contraction and stall probability.
   * **Horizon:** $1$m–$1$d.
   * **Strongest source:** [Garman & Klass (1980)](https://www.researchgate.net/publication/1742961_The_Garman-Klass_volatility_estimator_revisited); [Alizadeh, Brandt, & Diebold (2002)](https://www.nber.org/papers/w8162); [Chou (2005)](https://muse.jhu.edu/pub/30/article/183856/pdf).
   * **Data needed:** OHLC.

6. **ATR-Normalized Translation-Invariant Candle Sequence Tensor (for Pooled 1-D CNN / Transformer / FiLM)**
   * **Definition:** For each bar $s \in \{t-L+1, \dots, t\}$, construct the scale-free $6$-vector: $[\ln(O_s/C_{s-1})/\sigma_t,\; \ln(C_s/O_s)/\sigma_t,\; \ln(H_s/\max(O_s,C_s))/\sigma_t,\; \ln(\min(O_s,C_s)/L_s)/\sigma_t,\; (C_s - L_s)/(H_s - L_s + \epsilon),\; z^{\text{ToD}}(\ln V_s)]$, where $\sigma_t$ is causal trailing ATR/range and $z^{\text{ToD}}$ is time-of-day standardized log volume. Pretrain pooled across a multi-instrument panel, optionally modulating via FiLM using momentum/band state.
   * **Horizon:** $5$m–$1$d.
   * **Strongest source:** [Sirignano & Cont (2019)](http://rama.cont.perso.math.cnrs.fr/pdf/SirignanoCont2019.pdf); [Perez et al. (2018)](https://arxiv.org/abs/1709.07871); [Shi et al. (2025)](https://arxiv.org/abs/2508.02739).
   * **Data needed:** Multi-instrument OHLCV.

7. **Rolling Upper/Lower Shadow Dispersion & Asymmetry Factors (`Shadow_Std` and `ULD`)**
   * **Definition:** Standardized upper shadow $u_t = (H_t - \max(O_t, C_t)) / C_{t-1}$ and lower shadow $l_t = (\min(O_t, C_t) - L_t) / C_{t-1}$; compute trailing $W$-bar rolling standard deviation $\text{std}_W(u)$ and net asymmetry $\text{mean}_W(u - l)$ (and cross-sectional rank for multi-stock universes, or volatility-index $ULD$ for index timing).
   * **Horizon:** Daily-to-monthly cross-section (equities); monthly (VIX-to-S&P 500); exploratory at $1$h–$1$d intraday.
   * **Strongest source:** [Soochow Securities (2020)](https://bigquant.com/wiki/doc/o9vuFjxdKc); [Dai et al. (2025)](https://ideas.repec.org/a/spr/fininn/v11y2025i1d10.1186_s40854-024-00682-8.html).
   * **Data needed:** Daily (or intraday) OHLC across cross-section or volatility index OHLC.

8. **Window-Normalized 2-D OHLCV Chart Image Representation (Panel CNN)**
   * **Definition:** Render trailing $L \in \{5, 20, 60\}$ OHLC bars + causal moving average + volume bars onto a fixed-height grayscale pixel grid scaled strictly to the window's causal min–max $[\min(L_{t-L+1:t}), \max(H_{t-L+1:t})]$, feeding a shallow panel CNN pretrained across instruments.
   * **Horizon:** $5$–$60$ days (established); experimental at $15$m–$1$h via cross-timescale transfer.
   * **Strongest source:** [Jiang, Kelly, & Xiu (2023)](https://www.aidf.nus.edu.sg/wp-content/uploads/2022/02/Xiu-Re-Imagining-Price-Trends.pdf).
   * **Data needed:** Multi-instrument OHLCV.

9. **Multi-Bar Wick-Accumulation & Body-Decay Slope (Formalizing Discretionary Sequence Intuition)**
   * **Definition:** Over the trailing $k \in \{3, 4, 5\}$ bars following a directional push (signed cumulative return $r^{\text{push}}_t$), compute: (a) count/sum of counter-push wicks exceeding $\tau \cdot \text{ATR}_t$, (b) linear slope of body fraction $|C_s - O_s|/(H_s - L_s + \epsilon)$ over $s \in [t-k+1, t]$, and (c) interaction with distance from causal outer volatility band $(C_t - \text{EMA}_t)/\sigma_t$. *Note: Directly operationalizes your traders' two hypotheses for rigorous out-of-sample falsification.*
   * **Horizon:** $5$m–$1$h.
   * **Strongest source:** Hypothesized practitioner pattern (unproven academically; partially adjacent to [Castillo Perdomo et al., 2026](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures)).
   * **Data needed:** $1$m–$15$m OHLC.

10. **Intraday Open-to-Close Body vs. Overnight Gap Decomposition**
    * **Definition:** Separate each session's total return into overnight gap $r^{\text{ON}}_d = \ln(O_d / C_{d-1})$ and intraday body $r^{\text{ID}}_d = \ln(C_d / O_d)$, computing trailing cumulative $r^{\text{ID}}$ and $r^{\text{ON}}$ separately (plus current intraday drift from session open $\ln(C_t / O_{\text{session}})$) rather than blending gaps and bodies into close-to-close momentum.
    * **Horizon:** Daily to multi-week (session-level conditioning for intraday models).
    * **Strongest source:** [Lou, Polk, & Skouras (2019)](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf).
    * **Data needed:** Daily and intraday OHLC with clean session open/close timestamps.

---

## What Has Been Tested and Failed

* **Standalone single- and multi-day Japanese candlestick patterns on liquid developed equities:** Failed OHLC bootstrap and buy-and-hold benchmarks on DJIA daily stocks 1992–2002 ([Marshall, Young, & Rose, 2006](https://www.researchgate.net/publication/223853109_Candlestick_technical_trading_strategies_Can_they_create_value_for_investors)), top-100 Tokyo Stock Exchange daily stocks 1975–2004 ([Marshall, Young, & Cahan, 2008](https://www.researchgate.net/publication/5157791_Are_candlestick_technical_trading_strategies_profitable_in_the_Japanese_equity_market)), $349$ U.S. stocks ([Horton, 2009](https://www.researchgate.net/publication/223139330_Stars_crows_and_doji_The_use_of_candlesticks_in_stock_selection)), and $29$ Swedish OMXS30 stocks 2007–2015 (Jönsson, 2016, cited in [Stick Stock, 2026](https://stick-stocks.com/blog/en/do-candlestick-patterns-work)).
* **Intraday $5$-minute candlestick rules in futures and equities:** Failed to show predictive power on DAX and Bund $5$-minute futures ([Fock, Klein, & Zwergel, 2005](https://www.pm-research.com/content/iijderiv/13/1/28)), and all $83$ rules failed to beat buy-and-hold after costs and data-snooping controls on $5$-minute DJIA stocks ([Duvinage, Mazza, & Petitjean, 2013](https://www.researchgate.net/publication/256029886_The_Intraday_Performance_of_Market_Timing_Strategies_and_Trading_Systems_Based_on_Japanese_Candlesticks)).
* **Adding static oscillator/momentum filters (RSI, %D, MFI) to classical candlestick patterns:** Failed to improve accuracy or net profitability in daily SET50 equities 2006–2016 ([Tharavanij, Siraprapasiri, & Rajchamaha, 2017](https://ideas.repec.org/a/sae/sagope/v7y2017i4p2158244017736799.html)) and $5$-minute DAX/Bund futures ([Fock, Klein, & Zwergel, 2005](https://www.pm-research.com/content/iijderiv/13/1/28)).
* **Standalone Shooting Star / Hammer top-and-bottom calling:** Top-calling hit rate ($21.74\%$) was statistically indistinguishable from the unconditional base rate ($21.40\%$) ([JIIBR, 2018](https://scholars.fhsu.edu/cgi/viewcontent.cgi?article=1101&context=jiibr)).
* **Large-scale technical rule mining without cost-aware FDR/data-snooping control:** Apparent in-sample technical winners failed White's Reality Check ([Sullivan, Timmermann, & White, 1999](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691)) and collapsed under False Discovery Rate persistence tests and modest transaction costs ([Bajgrowicz & Scaillet, 2012](https://ideas.repec.org/a/eee/jfinec/v106y2012i3p473-491.html)).
* **Walk-Forward validation and naive K-Fold on overlapping financial labels:** Exhibited substantially higher backtest overfitting (PBO) and weaker Deflated Sharpe Ratios than Combinatorial Purged Cross-Validation ([Arian, Norouzi, & Seco, 2024](https://www.researchgate.net/publication/412275861_Backtest_Overfitting_in_the_Machine_Learning_Era_A_Comparison_of_Out-of-Sample_Testing_Methods_in_a_Synthetic_Controlled_Environment)).

---

## Source List

### Peer-Reviewed Papers
* Alizadeh, S., Brandt, M. W., & Diebold, F. X. (2002). Range-based estimation of stochastic volatility models. *Journal of Finance*, 57(3), 1047–1091. [NBER WP Link](https://www.nber.org/papers/w8162)
* Bailey, D. H., & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for selection bias, backtest overfitting, and non-normality. *Journal of Portfolio Management*, 40(5), 94–107. [ResearchGate Link](https://www.researchgate.net/publication/286121118_The_Deflated_Sharpe_RatioCorrecting_for_Selection_Bias_BacktestOverfitting_and_Non-Normality)
* Bailey, D. H., Borwein, J., López de Prado, M., & Zhu, Q. J. (2017). The probability of backtest overfitting. *Journal of Computational Finance*. [ResearchGate Link](https://www.researchgate.net/publication/318600389_The_probability_of_backtest_overfitting)
* Bajgrowicz, P., & Scaillet, O. (2012). Technical trading revisited: False discoveries, persistence tests, and transaction costs. *Journal of Financial Economics*, 106(3), 473–491. [IDEAS/RePEc Link](https://ideas.repec.org/a/eee/jfinec/v106y2012i3p473-491.html) / [PDF](https://scaillet.ch/pdfs/BajSca.pdf)
* Caginalp, G., & Laurent, H. (1998). The predictive power of price patterns. *Applied Mathematical Finance*, 5(3–4), 181–205. [IDEAS/RePEc Link](https://ideas.repec.org/a/taf/apmtfi/v5y1998i3-4p181-205.html)
* Castillo Perdomo, A., Castañeda, E., Gama, C., García, L., & Casa, G. (2026). Loss of directional continuity in intraday markets: Evidence from NASDAQ-100 futures. *Investment Management and Financial Innovations*, 23(4), 409. [ResearchGate Link](https://www.researchgate.net/publication/418095670_Loss_of_directional_continuity_in_intraday_markets_Evidence_from_NASDAQ-100_futures)
* Chou, R. Y. (2005). Forecasting financial volatilities with extreme values: The Conditional Autoregressive Range (CARR) model. *Journal of Money, Credit and Banking*, 37(3), 561–582. [Project MUSE PDF](https://muse.jhu.edu/pub/30/article/183856/pdf)
* Cont, R., Kukanov, A., & Stoikov, S. (2014). The price impact of order book events. *Journal of Financial Econometrics*, 12(1), 47–88. [arXiv:1011.6402](https://arxiv.org/abs/1011.6402)
* Dai, Z., Zhu, H., Chang, X., & Wen, F. (2025). Forecasting stock returns: The role of VIX-based upper and lower shadow of Japanese candlestick. *Financial Innovation*, 11:19. [IDEAS/RePEc Link](https://ideas.repec.org/a/spr/fininn/v11y2025i1d10.1186_s40854-024-00682-8.html)
* Detollenaere, B., & Mazza, P. (2014). Do Japanese candlesticks help solve the trader's dilemma? *Journal of Banking & Finance*, 48, 386–395. [IDEAS/RePEc Link](https://ideas.repec.org/a/eee/jbfina/v48y2014icp386-395.html)
* Duvinage, M., Mazza, P., & Petitjean, M. (2013). The intra-day performance of market timing strategies and trading systems based on Japanese candlesticks. *Quantitative Finance*, 13(7), 1059–1070. [ResearchGate Link](https://www.researchgate.net/publication/256029886_The_Intraday_Performance_of_Market_Timing_Strategies_and_Trading_Systems_Based_on_Japanese_Candlesticks)
* Easley, D., López de Prado, M., & O'Hara, M. (2012). Flow toxicity and liquidity in a high-frequency world. *Review of Financial Studies*. [NYU Stern PDF](https://www.stern.nyu.edu/sites/default/files/assets/documents/con_035928.pdf)
* Fock, J. H., Klein, C., & Zwergel, B. (2005). Performance of candlestick analysis on intraday futures data. *The Journal of Derivatives*, 13(1), 28–40. [PM Research Link](https://www.pm-research.com/content/iijderiv/13/1/28)
* Gu, S., Kelly, B., & Xiu, D. (2020). Empirical asset pricing via machine learning. *Review of Financial Studies*, 33(5), 2223–2273. [Oxford Academic Link](https://academic.oup.com/rfs/article/33/5/2223/5758276) / [NBER PDF](https://www.nber.org/system/files/working_papers/w25398/w25398.pdf)
* Hasanhodzic, J., Lo, A. W., & Viola, E. (2019). What do humans perceive in asset returns? *Journal of Portfolio Management*, 45(4), 49–60. [Preprint PDF on ResearchGate](https://www.researchgate.net/publication/267705407_Do_humans_perceive_temporal_order_in_asset_returns)
* Horton, M. J. (2009). Stars, crows, and doji: The use of candlesticks in stock selection. *Quarterly Review of Economics and Finance*, 49(2), 283–294. [ResearchGate Link](https://www.researchgate.net/publication/223139330_Stars_crows_and_doji_The_use_of_candlesticks_in_stock_selection)
* Hsu, P.-H., Taylor, M. P., & Wang, Z. (2016). Technical trading: Is it still beating the foreign exchange market? *Journal of International Economics*, 102, 188–208. [IDEAS/RePEc Link](https://ideas.repec.org/a/eee/inecon/v102y2016icp188-208.html)
* Jacobs, H., & Müller, S. (2020). Anomalies across the globe: Once public, no longer existent? *Journal of Financial Economics*, 135, 213–230. [Cited in JFQA](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/anomaly-discovery-and-arbitrage-trading/288B9ACC3ED51C1ADDAF32C612999867)
* Jiang, J., Kelly, B., & Xiu, D. (2023). (Re-)Imag(in)ing price trends. *Journal of Finance*, 78(6), 3193–3249. [Working Paper PDF](https://www.aidf.nus.edu.sg/wp-content/uploads/2022/02/Xiu-Re-Imagining-Price-Trends.pdf)
* Kakushadze, Z. (2016). 101 formulaic alphas. *Wilmott*, 2016(84), 72–81. [arXiv:1601.00991](https://arxiv.org/pdf/1601.00991)
* Kelly, B., Malamud, S., & Zhou, K. (2024). The virtue of complexity in return prediction. *Journal of Finance*, 79(1), 459–503. [Yale PDF](https://economics.yale.edu/sites/default/files/2024-01/The%20Journal%20of%20Finance%20-%202023%20-%20KELLY%20-%20The%20Virtue%20of%20Complexity%20in%20Return%20Prediction%20(1).pdf)
* Kolm, P. N., Turiel, J., & Westray, N. (2023). Deep order flow imbalance: Extracting alpha at multiple horizons from the limit order book. *Mathematical Finance*, 33(4), 1044–1081. [IDEAS/RePEc Link](https://ideas.repec.org/a/bla/mathfi/v33y2023i4p1044-1081.html)
* Lim, B., Arık, S. Ö., Loeff, N., & Pfister, T. (2021). Temporal Fusion Transformers for interpretable multi-horizon time series forecasting. *International Journal of Forecasting*, 37(4), 1748–1764. [ResearchGate Link](https://www.researchgate.net/publication/352448180_Temporal_Fusion_Transformers_for_interpretable_multi-horizon_time_series_forecasting)
* Lou, D., Polk, C., & Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics*, 134(1), 192–213. [LSE PDF](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf)
* Lu, T.-H., & Shiu, Y.-M. (2016). Can 1-day candlestick patterns be profitable on the 30 component stocks of the DJIA? *Applied Economics*, 48(35), 3345–3354. [ResearchGate Link](https://www.researchgate.net/publication/291557612_Can_1-day_candlestick_patterns_be_profitable_on_the_30_component_stocks_of_the_DJIA)
* Lu, T.-H., Shiu, Y.-M., & Liu, T.-C. (2012). Profitable candlestick trading strategies—The evidence from a new perspective. *Review of Financial Economics*. [Scribd Copy](https://www.scribd.com/document/912699077/Profitable-Candlestick-Trading-Strategie)
* Marshall, B. R., Young, M. R., & Cahan, R. (2008). Are candlestick technical trading strategies profitable in the Japanese equity market? *Review of Quantitative Finance and Accounting*. [ResearchGate Link](https://www.researchgate.net/publication/5157791_Are_candlestick_technical_trading_strategies_profitable_in_the_Japanese_equity_market)
* Marshall, B. R., Young, M. R., & Rose, L. C. (2006). Candlestick technical trading strategies: Can they create value for investors? *Journal of Banking & Finance*, 30(8), 2303–2323. [ResearchGate Link](https://www.researchgate.net/publication/223853109_Candlestick_technical_trading_strategies_Can_they_create_value_for_investors)
* Mazza, P. (2015). Price dynamics and market liquidity: An intraday event study on Euronext. *Quarterly Review of Economics and Finance*, 56, 139–153. [IDEAS/RePEc Link](https://ideas.repec.org/a/eee/quaeco/v56y2015icp139-153.html)
* McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. [Article Link](https://colab.ws/articles/10.1111/jofi.12365) / [2013 WP PDF](https://www.fmg.ac.uk/sites/default/files/2020-08/Jeffrey-Pontiff.pdf)
* Perez, E., Strub, F., de Vries, H., Dumoulin, V., & Courville, A. (2018). FiLM: Visual reasoning with a general conditioning layer. *AAAI*. [arXiv:1709.07871](https://arxiv.org/abs/1709.07871)
* Sirignano, J., & Cont, R. (2019). Universal features of price formation in financial markets: Perspectives from deep learning. *Quantitative Finance*, 19(9), 1449–1459. [Author PDF](http://rama.cont.perso.math.cnrs.fr/pdf/SirignanoCont2019.pdf)
* Sullivan, R., Timmermann, A., & White, H. (1999). Data-snooping, technical trading rule performance, and the bootstrap. *Journal of Finance*, 54(5), 1647–1691. [EconPapers Link](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691)
* Tharavanij, P., Siraprapasiri, V., & Rajchamaha, K. (2017). Profitability of candlestick charting patterns in the Stock Exchange of Thailand. *SAGE Open*, 7(4). [IDEAS/RePEc Link](https://ideas.repec.org/a/sae/sagope/v7y2017i4p2158244017736799.html)
* Statistical Analysis of Shooting Star & Hammer (2018). *Journal of International & Interdisciplinary Business Research*, Vol. 5. [FHSU PDF](https://scholars.fhsu.edu/cgi/viewcontent.cgi?article=1101&context=jiibr)

### Working Papers & Theses
* AlphaDiverse (2026). Post-training local quantitative research agents for alpha discovery. [arXiv:2609.29014](https://arxiv.org/pdf/2609.29014)
* Arian, H., Norouzi, M., & Seco, L. A. (2024). Backtest overfitting in the machine learning era: A comparison of out-of-sample testing methods in a synthetic controlled environment. [ResearchGate Link](https://www.researchgate.net/publication/412275861_Backtest_Overfitting_in_the_Machine_Learning_Era_A_Comparison_of_Out-of-Sample_Testing_Methods_in_a_Synthetic_Controlled_Environment)
* Chinese A-Share Candlestick Liquidity Study. Are candlestick trading strategies effective in certain stocks with distinct features? [ResearchGate Link](https://www.researchgate.net/publication/284069954_Are_candlestick_trading_strategies_effective_in_certain_stocks_with_distinct_features)
* Garman–Klass Revisited (working paper). The Garman–Klass volatility estimator revisited. [ResearchGate Link](https://www.researchgate.net/publication/1742961_The_Garman-Klass_volatility_estimator_revisited)
* Hutton, S. (2015). An analysis of candlestick charting: The predictive power of the Three Outside Up and Three Outside Down patterns. *University of Cape Town Thesis*. [UCT PDF](https://open.uct.ac.za/bitstream/handle/11427/28975/thesis_com_2015_hutton_simon.pdf?sequence=1)
* Leveraging Time Series Categorization and Temporal Fusion Transformers (2024). [arXiv:2412.14529v1](https://arxiv.org/html/2412.14529v1)
* Shi, Y., Fu, Z., Chen, S., Zhao, B., Xu, W., Zhang, C., & Li, J. (2025). Kronos: A foundation model for the language of financial markets. [arXiv:2508.02739](https://arxiv.org/abs/2508.02739)
* Supervised Autoencoder MLP for Financial Time Series Forecasting (2024). [arXiv:2404.01866v2](https://arxiv.org/html/2404.01866v2)

### Books
* Hasanhodzic, J., & Lo, A. W. (2010). *The Evolution of Technical Analysis: Financial Prediction from Babylonian Tablets to Bloomberg Terminals*. Wiley. [Author Profile Listing](https://www.babson.edu/about/our-leaders-and-scholars/faculty-and-academic-divisions/faculty-profiles/jasmina-hasanhodzic.php)
* López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. (Triple-barrier, purging, embargo, and CPCV frameworks evaluated in [Arian et al., 2024](https://www.researchgate.net/publication/412275861_Backtest_Overfitting_in_the_Machine_Learning_Era_A_Comparison_of_Out-of-Sample_Testing_Methods_in_a_Synthetic_Controlled_Environment))
* Nison, S. (1991). *Japanese Candlestick Charting Techniques*. New York Institute of Finance. (Foundational pattern taxonomy cited in [Lu et al., 2012](https://www.scribd.com/document/912699077/Profitable-Candlestick-Trading-Strategie))

### Serious Practitioner Material
* Macrosynergy Research (2022). Six ways to estimate realized volatility (Garman–Klass, Parkinson, Rogers–Satchell overview). [Article Link](https://macrosynergy.com/research/six-ways-to-estimate-realized-volatility/)
* OHLCV.io (2026). The Bar Resolution Problem (intra-bar high/low sequencing ambiguity). [Article Link](https://ohlcv.io/posts/backtesting-pitfalls/04-bar-resolution/)
* Soochow Securities / 东吴证券研究所 (June 19, 2020). "技术分析拥抱选股因子"系列研究（二）：上下影线，蜡烛好还是威廉好？ (A-share upper/lower shadow & UBL factor study). [BigQuant Summary](https://bigquant.com/wiki/doc/o9vuFjxdKc) / [Report Copy](https://www.scribd.com/document/840833881/20200619-%E4%B8%9C%E5%90%B4%E8%AF%81%E5%88%B8-%E6%8A%80%E6%9C%AF%E5%88%86%E6%9E%90%E6%8B%A5%E6%8A%B1%E9%80%89%E8%82%A1%E5%9B%A0%E5%AD%90-%E7%B3%BB%E5%88%97%E7%A0%94%E7%A9%B6-%E4%BA%8C-%E4%B8%8A%E4%B8%8B%E5%BD%B1%E7%BA%BF-%E8%9C%A1%E7%83%9B%E5%A5%BD%E8%BF%98%E6%98%AF%E5%A8%81%E5%BB%89%E5%A5%BD)
* Stick Stock Research Team (2026). Do Candlestick Patterns Work? What Research Shows. [Article Link](https://stick-stocks.com/blog/en/do-candlestick-patterns-work)
* StockCharts ChartSchool (2026). Narrow Range Day (NR4 / NR7) — Crabel volatility contraction framework. [Article Link](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/narrow-range-day-nr7)

---

# PART II: END-TO-END EXPERIMENTAL PROTOCOL & METHODOLOGICAL SPECIFICATION

## 1. Objective & Core Hypotheses

This protocol is designed to rigorously test whether candle wicks, bodies, and short multi-bar sequences ($2$–$6$ bars) carry **out-of-sample, net-of-cost predictive value** at $1$- to $15$-minute horizons when conditioned on momentum and volatility state—without falling into hindsight bias, data snooping, or overlap leakage.

We explicitly test three operational hypotheses derived from Part I:
* **$H_1$ (Stall / Loss of Continuity):** After a sharp directional push at or beyond an outer volatility band, a dominant counter-push wick with range re-entry and a reduced body predicts a **loss of directional continuity (stall)** rather than an immediate reversal.
* **$H_2$ (Absorption vs. Vacuum):** Repeated counter-push wicks ($2$–$5$ bars) at a band only predict a sharp snap-back when **inside-the-bar order flow** confirms passive absorption (heavy aggressive flow into the wick with close displaced from bar VWAP), not from OHLC shape alone.
* **$H_3$ (Architecture / Conditioning):** A model structured to read candle sequences first and use momentum/regime indicators as **contextual modifiers** (via FiLM conditioning or interaction constraints) outperforms an unconstrained model out of sample.

---

## 2. Data Specification, Universe, & Bar Construction

### 2.1 Universe & Split Strategy
To enable pooled cross-instrument pretraining while preserving a clean, uncorrelated holdout (critical if your primary market's history has already been reused):
* **Primary Training/Validation Panel (Pooled):** Liquid equity index futures (`ES`, `NQ`, `YM`, `RTY`, `FDAX`) or top-liquidity crypto perpetuals (`BTCUSDT`, `ETHUSDT`, `SOLUSDT`).
* **Uncorrelated Blind Holdout Markets (Zero Tuning):** `GC` (Gold), `CL` (Crude Oil), and `6E` (EUR/USD futures). These are touched **once** with frozen weights/parameters to test structural universality.
* **Prospective Forward Test:** Minimum $60$ trading days (or $N \ge 500$ triggered events) logged live/paper with immutable feature and model hashes.

### 2.2 Required Data Granularity
* **Minimum:** $1$-minute OHLCV + $1$-second (or tick) trade prints with aggressor side (`buy`/`sell`) and price/size.
* **Preferred:** Top-of-book (L1) quote updates (best bid/ask price and size) alongside trades to compute exact Order Flow Imbalance (OFI).
* **Mandatory:** Tick/1-second data is used *both* to build inside-the-bar features and to resolve **exact first-touch timestamps** for triple-barrier labels (eliminating the OHLC bar-resolution problem).

### 2.3 Bar Construction & Session Hygiene
Run the full pipeline in parallel on two bar types:
1. **Clock-Time Bars:** $1$-minute and $5$-minute bars (aggregated strictly causally).
2. **Volume-Clock Bars:** A new bar closes every $V_{\text{bucket}}$ contracts, where $V_{\text{bucket}} = \frac{1}{100} \cdot \text{ADV}_{20}$ (trailing $20$-day average daily volume, lagged by $1$ day).
* **Session Filtering:** Exclude the first $5$ minutes after major session opens/re-opens and known scheduled macro-release minutes (e.g., CPI, NFP, FOMC $\pm 5$ minutes) from *training* labels, or flag them with a binary regime indicator so news spikes do not distort wick geometry.

---

## 3. Event-Driven Sampling vs. Full-Stream Evaluation

To prevent the model from spending $95\%$ of its capacity on quiet mid-range noise, evaluate on **two regimes**:
1. **Full-Stream Baseline:** Every bar $t$ (to measure unconditional IC and execution-filter value).
2. **Push-Event Subset (Primary Test for $H_1$ and $H_2$):** Trigger an evaluation event at bar $t$ when a directional push has occurred:
   $$|z^{\text{push}}_t| = \frac{|C_t - \text{EMA}_{20}(C)_t|}{\text{ATR}_{20,t}} \ge 1.5 \quad \text{OR} \quad \left|\sum_{i=0}^{k-1} r_{t-i}\right| \ge 2.0 \cdot \sqrt{k} \cdot \hat{\sigma}_t$$
   where $r_t = \ln(C_t / C_{t-1})$, $k = 5$, and $\hat{\sigma}_t$ is causal trailing $1$-bar return volatility. Record the push direction $d_t = \text{sign}(C_t - \text{EMA}_{20}(C)_t) \in \{-1, +1\}$.

---

## 4. Path-Aware Labeling (Continue / Stall / Reverse)

We replace binary up/down labels with **volatility-scaled Triple-Barrier Labeling** aligned to the push direction $d_t$:

### 4.1 Barrier Definition
At decision time $t$ (bar $t$ close, entry price $P_0 = C_t$):
* **Volatility Unit:** $\sigma_t = \text{EWMA}_{30}(\hat{\sigma}_{\text{GK}})_t$, where $\hat{\sigma}_{\text{GK}}$ is the causal Garman–Klass bar volatility.
* **Vertical Barrier (Horizon):** $H \in \{5, 10, 15\}$ bars (for $1$-minute bars; or $H \in \{3, 6\}$ for $5$-minute bars).
* **Horizontal Barriers:** Symmetric barriers at $\pm k \cdot \sigma_t \cdot \sqrt{H}$, with $k \in \{0.75, 1.0, 1.5\}$ (choose $k=1.0$ as primary; others for sensitivity checks).
  * **Continue Barrier:** $P_{\text{cont}} = P_0 \cdot \exp(d_t \cdot k \cdot \sigma_t \cdot \sqrt{H})$
  * **Reverse Barrier:** $P_{\text{rev}} = P_0 \cdot \exp(-d_t \cdot k \cdot \sigma_t \cdot \sqrt{H})$

### 4.2 Exact Tick-Resolved Class Assignment
Scan tick/1-second trade prices over $(t, t + H]$:
* $y_t = +1$ (**Continue**): $P_{\text{cont}}$ is touched strictly before $P_{\text{rev}}$ within $H$.
* $y_t = -1$ (**Reverse**): $P_{\text{rev}}$ is touched strictly before $P_{\text{cont}}$ within $H$.
* $y_t = 0$ (**Stall / Consolidation**): Neither barrier is touched before $t + H$.

*Auxiliary Continuous Target (for regression/ranking checks):* Signed realized return at $t+H$ net of half-spread, and realized volatility ratio $\sigma_{t+1:t+H} / \sigma_t$.

---

## 5. Strictly Look-Ahead-Free Feature Engineering

All features at bar $t$ use only data at or before timestamp $t$. Let $\epsilon = 10^{-8}$, $R_t = H_t - L_t + \epsilon$, and $\text{ATR}_t$ be the causal $20$-bar Average True Range.

### Block A: Candle & Wick Geometry (Single & Sequence)
1. **Signed Body & Shadow Ratios (ATR-scaled):**
   $$\text{body}_t = \frac{C_t - O_t}{\text{ATR}_t}, \quad u_t = \frac{H_t - \max(O_t, C_t)}{\text{ATR}_t}, \quad l_t = \frac{\min(O_t, C_t) - L_t}{\text{ATR}_t}$$
2. **Counter-Push Wick Dominance ($w^{\text{opp}}_t$):**
   $$w^{\text{opp}}_t = \begin{cases} \frac{H_t - \max(O_t, C_t)}{R_t} & \text{if } d_t = +1 \\ \frac{\min(O_t, C_t) - L_t}{R_t} & \text{if } d_t = -1 \end{cases}$$
3. **Breakout Re-Entry / LDC Features (Castillo Perdomo et al., 2026):**
   Given prior $W=10$ bar range $[L_{t-W:t-1}, H_{t-W:t-1}]$:
   $$\text{reentry}_t = \begin{cases} \mathbb{I}(H_t > H_{t-W:t-1} \land C_t \le H_{t-W:t-1}) \cdot \frac{H_t - C_t}{\text{ATR}_t} & \text{if } d_t = +1 \\ \mathbb{I}(L_t < L_{t-W:t-1} \land C_t \ge L_{t-W:t-1}) \cdot \frac{C_t - L_t}{\text{ATR}_t} & \text{if } d_t = -1 \end{cases}$$
4. **Multi-Bar Wick Accumulation & Body Decay ($k \in \{3, 5\}$):**
   * Counter-wick count: $N^{\text{wick}}_{t,k} = \sum_{i=0}^{k-1} \mathbb{I}(w^{\text{opp}}_{t-i} > 0.40 \land R_{t-i} > 0.5 \cdot \text{ATR}_{t-i})$.
   * Body-ratio slope: OLS slope of $|C_s - O_s| / R_s$ over $s \in [t-k+1, t]$.
   * Rolling upper/lower shadow asymmetry: $\text{mean}_{20}(u - l)$ and $\text{std}_{20}(u) - \text{std}_{20}(l)$.

### Block B: Inside-the-Bar Microstructure
5. **Bar Order Flow Imbalance ($\text{OFI}_t$):**
   $$\text{OFI}_t = \frac{\sum_{m \in t} (\Delta q^B_m - \Delta q^A_m)}{\bar{D}_t + \epsilon}$$
   *(Fallback if only trades are available: signed aggressor imbalance $\text{CVD}_t = (V^{\text{buy}}_t - V^{\text{sell}}_t) / (V_t + \epsilon)$.)*
6. **Absorption Interaction Term:**
   $$\text{absorb}_t = (d_t \cdot \text{OFI}_t) \times w^{\text{opp}}_t$$
   *(High positive value = heavy aggressive flow in the push direction that failed to hold, leaving a long counter-push wick.)*
7. **Close-to-Bar-VWAP Displacement:**
   $$\text{CVWAP}_t = \frac{C_t - \text{VWAP}_t}{R_t}$$
8. **Wick-Volume Fraction ($V^{\text{wick}}_t / V_t$):**
   Share of bar $t$'s total trade volume executed strictly inside the counter-push wick price interval ($(\max(O_t, C_t), H_t]$ for $d_t=+1$; $[L_t, \min(O_t, C_t))$ for $d_t=-1$).

### Block C: Momentum, Volatility, & Regime Context ($z_t$)
9. **Momentum & Band State:** $14$-bar RSI, Bollinger/Keltner band z-score $(C_t - \text{EMA}_{20,t}) / \text{ATR}_t$, $10$-bar linear price slope scaled by $\text{ATR}_t$, and distance from session open $\ln(C_t / O_{\text{session}}) / \text{ATR}_t$.
10. **Volatility & Contraction:** Garman–Klass bar variance ratio $\hat{\sigma}_{\text{GK},t} / \text{EWMA}_{20}(\hat{\sigma}_{\text{GK}})_t$, percentile rank of $R_t$ over trailing $7$ and $20$ bars (continuous NR7), and time-of-day standardized log volume $z^{\text{ToD}}(\ln V_t)$.

### Block D: Sequence Tensor for Deep Encoders
For each bar $s \in \{t-L+1, \dots, t\}$ (with lookback $L = 16$ bars), construct a scale-invariant $8$-channel tensor $X_t \in \mathbb{R}^{L \times 8}$:
$$X_{t,s} = \left[\frac{\ln(O_s/C_{s-1})}{\sigma_t},\; \frac{\ln(C_s/O_s)}{\sigma_t},\; \frac{\ln(H_s/\max(O_s,C_s))}{\sigma_t},\; \frac{\ln(\min(O_s,C_s)/L_s)}{\sigma_t},\; \text{CVWAP}_s,\; \text{OFI}_s,\; \frac{V^{\text{wick}}_s}{V_s},\; z^{\text{ToD}}(\ln V_s)\right]$$

---

## 6. Model Architectures & Ablation Ladder

To isolate whether candle structure adds genuine out-of-sample lift—and whether conditioning beats unconstrained learning—train and compare six models under identical splits and loss functions (3-class focal or cross-entropy loss with inverse-frequency class weights):

| Model ID | Architecture | Input Features | Purpose in Ablation |
| :--- | :--- | :--- | :--- |
| **M0** | LightGBM (Baseline) | Block C only (Momentum + Vol) | Establishes the momentum-only benchmark. |
| **M1** | LightGBM (Unconstrained) | Blocks A + B + C | Tests if raw trees extract candle/microstructure lift. |
| **M2** | LightGBM (Interaction-Constrained) | Blocks A + B + C | Uses `interaction_constraints` forcing trees to pair candle/microstructure features with momentum context, preventing momentum-only trees. |
| **M3** | Two-Stage Meta-Labeling | Stage 1: Block C $\rightarrow$ Stage 2: Blocks A + B | Stage 1 predicts push continuation probability $\hat{p}_1$; Stage 2 takes $\hat{p}_1$ + candle/wick/OFI features to predict **stall/veto** ($y_t \ne +1$). |
| **M4** | Pooled 1-D CNN + **FiLM Conditioning** | Primary: $X_t$ (Block D)<br>Conditioner: $z_t$ (Block C) | **Tests $H_3$ directly.** A 2-layer causal 1-D CNN (kernel sizes $3, 5$) encodes the candle sequence; an MLP maps $z_t$ to affine parameters $(\gamma(z_t), \beta(z_t))$ applied to each CNN channel: $h' = \gamma(z_t) \odot h + \beta(z_t)$. |
| **M5** | Pooled 1-D CNN (Unconstrained) | $X_t$ concatenated with $z_t$ | Controls for deep-learning capacity vs. FiLM architectural prior. |

*Pretraining Protocol for M4 & M5:* Train pooled across the full training panel of instruments (with instrument-agnostic ATR/ToD normalization). Evaluate both **zero-shot** and **lightweight fine-tuned** (last linear layer + FiLM head only, low learning rate) on the target instrument.

---

## 7. Leakage-Free Validation & Anti-Overfitting Protocol

### 7.1 Combinatorial Purged Cross-Validation (CPCV)
* Partition the historical dataset into $N = 10$ contiguous chronological blocks.
* Use $k = 2$ test blocks per split, yielding $\binom{10}{2} = 45$ combinatorial backtest paths.
* **Purging:** Remove from the training set any sample $i$ whose label evaluation window $[t_i, t_i + H]$ overlaps with any test-block timestamp.
* **Embargo:** Drop an additional buffer of $E = \max(2H, 30\text{ bars})$ immediately following each test block before resuming training data, eliminating serial autocorrelation leakage.
* **Strict Fit Hygiene:** All scalers, ToD volume means, and ATR/volatility percentiles must be computed strictly causally (rolling/expanding) or fit inside each training fold only.

### 7.2 Multiple-Testing & Overfitting Metrics
Track the total number of distinct model/feature/hyperparameter trials $M_{\text{total}}$ (including earlier historical experiments on the same dataset):
1. **Probability of Backtest Overfitting (PBO):** Computed across the $45$ CPCV paths; require $\text{PBO} < 0.25$.
2. **Deflated Sharpe Ratio (DSR):** Adjust net-of-cost Sharpe for skewness, kurtosis, and $M_{\text{total}}$; require $\text{DSR} > 0.95$ (i.e., $p < 0.05$).
3. **Calibration & Lift:** Evaluate 3-class **Brier Score** and **Log-Loss** separately on the `Stall` ($y=0$) and `Reverse` ($y=-1$) classes, plus **Session-Clustered Standard Errors** on directional continuity differences (following Castillo Perdomo et al., 2026).

---

## 8. Execution & Cost Modeling

Never evaluate minute-horizon signals using mid-price closes. Test two distinct economic use cases:

1. **Use Case A — Continuation Veto / Exit Filter (Primary):**
   * Take an existing momentum/breakout entry rule.
   * When the model predicts $P(\text{Stall or Reverse}) > \tau$, either **skip the entry** or **tighten the stop / take profit passively** at the touch.
   * *Cost Advantage:* Pays zero incremental spread; edge comes from avoiding adverse selection and reducing turnover.
2. **Use Case B — Active Reversal / Snap-Back Trade (Secondary):**
   * Enter against $d_t$ when $P(\text{Reverse}) > \tau$.
   * **Cost Assumptions:** Charge $1\times$ half-spread + exchange/clearing fees + $0.5$ tick slippage on both entry and exit (plus a $2\times$ cost stress test and a $1$-bar execution delay sensitivity test).
   * If testing passive limit orders at the bar close, simulate fills conservatively: a limit order is only filled if a subsequent tick trades strictly *through* the limit price (not merely touches it).

---

## 9. Explicit Go / No-Go Decision Criteria

The hypothesis is **accepted for prospective forward testing** only if **all** of the following hold on the CPCV out-of-sample paths *and* the uncorrelated blind holdout markets:

1. **Incremental Lift over Momentum:** Best candle/microstructure model (M1–M5) reduces 3-class Log-Loss by $\ge 1.5\%$ relative to M0 (momentum-only) with session-clustered $p < 0.01$.
2. **Economic Significance Net of Costs:**
   * *For Use Case A (Filter):* Improves net Sharpe ratio of the baseline momentum strategy by $\ge 0.25$ and reduces drawdown/turnover without collapsing trade count below $50\%$ of baseline.
   * *For Use Case B (Active Trade):* Achieves net-of-cost annualized Sharpe $\ge 1.2$ under $1\times$ costs and remains positive ($\ge 0.5$) under $2\times$ costs.
3. **Overfitting Clearance:** $\text{PBO} < 0.25$ and $\text{DSR} > 0.95$.
4. **Ablation Clarity:** Clearly log whether the lift comes from **OHLC wicks alone (Block A)**, **inside-the-bar OFI/VWAP (Block B)**, or **architectural conditioning (M4 vs. M5)**. If Block A alone fails while Block A + B succeeds, drop pure-OHLC candle modeling and invest exclusively in order-flow/volume-clock pipelines.