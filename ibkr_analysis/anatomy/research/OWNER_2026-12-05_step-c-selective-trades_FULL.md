# Owner-supplied research (5 Dec 2026): turning several readings into 1-2 high-edge SPY option trades a day (answer to prompt 2 of the v3 set, step C)

**Status of its points for step C (set by Claude; citations not checked):**
- **No study shows a short-dated SPY option edge from selective trading** -> agrees with our record; step C is a test, not a known edge.
- **Trade only when the expected NET option payoff (lower bound) is above zero, best 1-2 a day, abstain otherwise** -> ADOPTED as step C's trading rule (its rank 1).
- **Combine the model answers with a small, constrained, out-of-fold stack; calibrate on past data only; compare with each part alone** -> ADOPTED (its rank 2). Step A's answers are already out-of-sample.
- **Same-day vs next-day, single option vs debit spread: no evidence either way; test on matched signals** -> step C reports both as paired comparisons on the same entries (its ranks 3 and 4); a choice counts only if it holds on the held-out year.
- **Regime gates only with enough events per regime** -> not used in the first version (its rank 5).
- **Power: n about 6.2 x (spread / edge)^2 independent trades.** With our measured spreads (60-minute plan 0.67, to the close 1.29) and the edges 10x needs (+8% / +15%), that is about 430-460 trades to see the edge with 80% power. The v3 pass rule's "at least 100 trades" can pass only a much larger edge; written into the step C plan.
- **Retail turnover and option-trader failure studies** -> consistent with our results.

---

# Can multiple readings be converted into 1–2 high-edge SPY options trades per day?

## Executive answer

**(c) Inference:** The research supports a disciplined *test design* for selecting at most one or two trades a day, but it does not establish that this process will produce profitable SPY same-day or next-day options trades. In the supplied evidence, no primary study directly tests selective classification or meta-labeling on short-dated options with realistic net transaction costs. Evidence from futures, longer-dated index-option portfolios, retail brokerage accounts, or other markets cannot be treated as proof of a 0DTE/1DTE SPY edge. [1–4]

**(c) Inference:** The sensible objective is not “predict direction more often” in isolation. It is to accept a trade only when its *estimated option-position payoff distribution*, after executable bid/ask and all commissions and fees, has positive expected value with adequate out-of-sample support. Directional accuracy is not enough: the option’s strike, expiry, volatility, spread, and path-dependent payoff determine whether the forecast pays. No evidence in the reviewed sources establishes a universal probability threshold, option structure, expiry, or holding period for this purpose. [1–3]

The labels used throughout are: **(a) Measured** = a result or documented convention reported in a cited source; **(b) Convention** = a methodological or payoff convention, not a demonstrated profit result; **(c) Inference** = a recommendation or conclusion synthesized from the evidence, not directly established by a cited experiment.

## 1. Selective prediction and meta-labeling after costs

**(a) Measured, adjacent futures evidence:** Chalkidis and Savani tested selective classifiers on five CME metal futures (gold, copper, palladium, platinum, silver), using 30-minute bars from February 2011 to May 2019. The prediction target was the next 30-minute close-to-close direction. A binary selective model abstained and stayed flat when confidence fell below a learned cutoff; an alternative also had an explicit flat class. Their walk-forward test reported binary-model coverage of 37.03%–63.17%, with accuracy higher than the corresponding nonselective comparison in each reported model/feature-set comparison. The trading simulation charged slippage of 0–0.5 commodity ticks per contract traded. At 0.3 tick, some modeled net results were positive and others negative: for example, selective binary logistic regression with feature set 4 had profit-based Sharpe 0.28 versus −0.03 without selectivity; selective binary neural network with feature set 1 had 0.33 versus −0.35; selective ternary random forest with feature set 3 had 0.57 versus −1.03. Many tested configurations lost; all reported LSTM configurations were unprofitable at 0.3 tick. These are historical backtests, not live execution results. [1]

**(a) Measured limitation:** The futures study’s costs were tick slippage, not a full model of commissions, fees, market impact, or options-specific execution. It evaluated a next-30-minute futures direction rule, not SPY options. Its authors describe the work as proof of concept and note model-selection and overfit concerns. Its coverage and Sharpe results therefore do not estimate a short-dated option strategy’s expected net return. [1]

**(a) Measured, preliminary futures evidence:** A 2026 SSRN preprint applied an XGBoost meta-classifier to candidate moving-average trades in five Chinese futures contracts with 15-minute data, a 60-bar maximum horizon, and modeled round-trip costs of 4 basis points. At threshold 0.50, it retained only 1.44%–6.76% of candidate events; shared-target ROC-AUC was near 0.5. Its event-level return/drawdown comparison was positive for two contracts and negative for three in the primary seed, and none of five paired stationary-bootstrap 95% intervals excluded zero. Some signs changed under its robustness seed; no paired interval excluded zero there either. The page identifies it as a preprint, and the reported summary does not specify calendar sample dates or contract-level event counts. This is weak, contract-dependent evidence—not support for a universal meta-labeling benefit or for options. [2]

**(b) Convention:** In selective classification, accept an observation when its confidence score exceeds a threshold, `κ(x) ≥ θ`; the threshold is chosen on labeled training/validation data to balance risk and coverage. A 0.50 cutoff in one separate preprint is merely a reported operating point, not a general optimum. [1–2]

**(c) Inference:** For a fixed-payout binary bet, positive expected value requires the estimated win probability to exceed the break-even probability after costs. For options, use the actual position payoff distribution and executable entry/exit prices, not just directional hit rate. This is decision arithmetic, not an empirically validated SPY threshold. There is **no evidence** here for the net-cost confidence threshold required by short-dated SPY options. [1–2]

## 2. Holding period and option selection

**(a) Measured, historical index-option portfolio evidence:** Constantinides, Jackwerth, and Savov formed daily-rebalanced S&P 500 index-option portfolios targeting 30- or 90-day maturity and strike/spot ratios from 90% to 110%, over April 1986–January 2012. In leverage-adjusted portfolios, historical mean monthly returns varied substantially with moneyness. For calls, the 30-day portfolio at K/S 90% returned 0.49% versus 0.02% at 110%; the 90-day figures were 0.51% versus 0.21%. The studied put portfolios were short puts; their returns were higher at the K/S 90% strike than at 110%: 2.18% versus 0.75% for 30-day and 1.15% versus 0.74% for 90-day. The authors report that crisis-related risk factors explain the cross-section and make short-maturity OTM put alphas insignificant. These are portfolio-level historical results, not a rule for buying options. Comparing targeted 30- and 90-day portfolios is not a controlled experiment on how long to hold a particular trade. [3]

**(a) Measured, narrow and preliminary 0DTE evidence:** An SSRN working paper reports two profitable SPX 0DTE iron-condor variants tested with one-minute price changes over the preceding 12 months and says implied volatility exceeded realized volatility. This abstract-level result concerns particular premium-selling strategies; it does not test directional long calls/puts, SPY, matched 0DTE versus 1DTE trades, or a general forecast-conditioned expiry rule. [4]

**(a) Measured market activity, not profitability:** Cboe reported that 0DTE options represented about 43% of SPX average daily volume in 2023; single-leg trades were about 45%–50% of volume and spreads about 50%–55%. These are participation statistics, not evidence of which structure earns a positive net return. [5]

**(b) Convention:** A long call or put has payoff convexity and can lose the premium; a debit vertical reduces premium outlay by selling a farther strike but caps the potential payoff. These are payoff mechanics, not evidence that either structure outperforms. [3]

**(c) Inference / evidence gaps:** The reviewed sources provide **no evidence** from a controlled, cost-adjusted SPX/SPY comparison of long options versus debit spreads conditional on forecast direction and magnitude. They provide **no evidence** establishing ATM versus ITM superiority for directional buying; the historical portfolio study’s strike range does not answer that question. There is also **no evidence** in the reviewed sources of a matched 0DTE-versus-1DTE test with the same signal, strike/delta, entry time, and forecast, or of an optimal holding period conditional on forecast quality. Claims that a strong forecast should use 0DTE, a weak forecast should use 1DTE, or one structure is best remain hypotheses to test, not measured conclusions. [3–5]

## 3. Combining weak models with thousands of events

**(b) Convention:** Stacking uses out-of-fold predictions from component models to fit a combination against a chosen loss; it is not simply an unvalidated average of in-sample scores. A constrained convex combination (nonnegative weights summing to one) is a theoretically motivated, potentially more stable design. Super Learner’s oracle result is asymptotic and relative to the best learner in its candidate library under stated conditions—not a finite-sample guarantee that stacking improves performance or rescues weak signals. [6]

**(a) Measured methodological evidence:** Probability calibration is distinct from ranking/discrimination. Reliability diagrams compare predicted probabilities to observed frequencies. Brier score and log loss are proper probabilistic scores, but a better Brier score alone does not prove better calibration because the score reflects more than calibration. Calibration should be fit on predictions from data not used to fit the predictor. [7]

**(a) Measured, narrow regime-gate evidence:** A 1995 gated-experts study tested synthetic switching data, chaotic laser intensity, and French electricity demand. It reported regime discovery and less overfitting than a single homogeneous multilayer perceptron in those examples. This does not establish that gates improve a financial model with only a few thousand events. [8]

**(a) Measured sample-size guidance by analogy:** Riley and coauthors reject a universal “10 events per variable” rule for prediction-model development. Required sample size depends on outcome prevalence, candidate predictor parameters (including screened and multi-degree-of-freedom terms), predictor effects/distributions, and anticipated model performance. Their examples yielded minimum events-per-parameter values of 4.8 and 23 under different settings. These are clinical prediction-model methods, not validated thresholds for trading events, feature count, or regimes. [9–10]

**(a) Measured selection-bias demonstration:** In a simulation with 40 observations and no true signal, Varma and Simon found that choosing a model using the same cross-validation results produced optimistic error estimates: average selected CV error was 37.8% for shrunken centroids and 41.7% for an SVM against a 50% true error rate; nested cross-validation estimated 54.2% for shrunken centroids. The experiment demonstrates selection bias in its setting; it is not a market-return result. [11]

**(c) Inference:** With a few thousand candidate events, predeclare a small, complementary model library; regularize components and use a constrained stack; avoid numerous freely estimated weights and regime gates unless there is a prior rationale and enough observations per regime. Compare against simple baselines and individual models, and assess calibration and uncertainty across outer chronological test periods. Effective information can be much smaller than the raw event count when events overlap, returns are serially dependent, or regimes are imbalanced. There is **no evidence** in these sources for a universal safe feature cap, minimum events per gate, or guaranteed gain from combining weak models. [6–11]

## 4. Leakage-safe thresholds and statistical power

**(b) Convention:** In a chronological walk-forward test, fit on the past and evaluate on the next block; do not shuffle time-series observations into ordinary random folds. For each forecast time, compute any threshold, scaling, imputation, feature selection, calibration, and model parameters using only information available before that forecast. A rolling threshold can be defined as the past-window quantile, for example `q_t = quantile(x[t-W:t-1], q)`; the window and quantile are choices, not universal constants. Freeze tuning choices for each untouched future test block. TimeSeriesSplit documentation describes ordered splits and an optional gap; rolling-quantile documentation defines the calculation. [12–13]

**(c) Inference:** Purge or gap observations when the training label/outcome interval or execution information overlaps the test interval. Set the gap from the specific holding/label horizon and information timing, not from a universal rule. Retain a final chronological holdout untouched by repeated threshold or model iteration, and report fold-by-fold periods and trade counts. Ordinary time-series splitting avoids some future-to-past leakage but does not correct for trying many strategies or for dependence among returns. [12]

**(a) Measured methodological evidence:** White’s Reality Check addresses data snooping when comparing a searched set of models against a benchmark. Bailey and coauthors propose combinatorially symmetric cross-validation (CSCV) as a way to estimate probability of backtest overfitting (PBO); this is a selection-risk diagnostic, not a substitute for a genuinely later holdout. Harvey, Liu, and Zhu recommend a t-statistic hurdle above 3.0 for newly claimed factors in their empirical asset-pricing multiple-testing context; that is not a universal strategy cutoff. [14–16]

**(b) Convention / inference:** For `N` predeclared independent tests, a simple Bonferroni per-test significance level is `α/N`; tests are usually correlated, so this can be conservative. Count all tried variants, including discarded runs, and use a selection-aware correction appropriate to the search. [14–16]

**(c) Inference, power-planning approximation:** Let `r_i` be net returns after commissions, spread, slippage, financing/borrow, and other modeled costs. For independent, identically distributed observations with known standard deviation `σ`, testing `H0: E[r] ≤ 0` against an economically relevant edge `δ > 0`, the approximate sample size for one-sided size `α` and power `1−β` is:

`n ≈ [(z_(1−α) + z_(1−β)) σ / δ]^2`

For a two-sided test use `z_(1−α/2)` instead. At one-sided α = 0.05 and 80% power, this gives approximately `6.19(σ/δ)^2`; an assumed edge of `0.1σ` therefore calls for about 619 independent observations. This is a classical planning calculation, not an empirical minimum or guarantee. It assumes independent observations and a specified edge; estimated dispersion, non-normality, strategy selection, and dependence can raise the sample requirement. [17]

**(c) Inference for dependent returns:** For weakly stationary returns with autocovariances `γ_k`, the sample-mean variance depends on the long-run variance `Ω = γ_0 + 2Σγ_k`, not just the one-observation variance. A rough effective sample size is `n_eff ≈ nγ_0/Ω`. Use dependence-aware uncertainty estimates, such as suitable HAC methods or block resampling, and incorporate the strategy-search penalty. Lo’s analysis documents that serial correlation can materially distort Sharpe-ratio interpretation, including an illustrative overstatement as large as 65% in his analysis; that figure is not a generic correction factor for SPY options. [18]

## 5. Five ranked test designs

The ranking below prioritizes disciplined, low-complexity experiments—not a claim that the higher-ranked design has proven profitability. All five require an untouched chronological holdout and realistic, recorded executable costs. **No evidence** in the reviewed studies shows any of these designs produces a material after-cost edge in SPY 0DTE/1DTE options. “Material effect” is therefore specified as a prespecified test criterion, not a result already measured.

### Rank 1 — Point-in-time abstention with a net-payoff gate

- **Exact rule — (c) Inference:** At each forecast origin, generate a frozen, calibrated distribution for the candidate option’s payoff over the intended holding horizon. Estimate expected P&L using executable entry/exit bid and ask plus commissions and fees. Trade only if the lower confidence bound for expected net P&L exceeds zero (or a predeclared hurdle) and the candidate ranks among that day’s best one or two eligible opportunities; otherwise abstain. Estimate calibration and confidence bounds only from earlier chronological data. Enforce no more than two entries per day.
- **Comparison — (c) Inference:** Compare, on identical candidate events and cost assumptions, with (i) taking every eligible signal, (ii) a direction-only threshold, and (iii) no-trade/cash. Report coverage, accepted-trade count, calibration, net mean P&L, drawdown, and uncertainty.
- **After-cost material effect — (c) Inference:** Require positive net P&L and a dependence-aware confidence interval excluding zero on the untouched holdout, plus a prespecified economically meaningful net-P&L threshold after actual costs. The reviewed evidence offers no numeric SPY-options hurdle.
- **Falsifier — (c) Inference:** The design fails if the net lower bound does not clear the hurdle, the apparent gain disappears on the holdout, calibration is poor, or the result depends on a few trades or one volatility regime.
- **Basis — (a) Measured:** Selective futures classification improved accuracy at reduced coverage in some costed backtests, but results varied and are not transferable as option evidence. [1]

### Rank 2 — Small, regularized out-of-fold stack with abstention

- **Exact rule — (c) Inference:** Predeclare a small library of complementary predictors. Generate strictly out-of-fold chronological predictions; fit a nonnegative, sum-to-one stack on past predictions; calibrate on a separate past-only segment; then apply Rank 1’s net-payoff gate. No unconstrained additions after examining holdout results.
- **Comparison — (c) Inference:** Compare the stack with each component, equal-weight average, and a simple baseline under the same events, position sizing, and costs.
- **After-cost material effect — (c) Inference:** The stack must improve prespecified net performance over the best component on untouched periods, with uncertainty accounting for serial dependence and model selection; a better in-sample score or accuracy alone is not material evidence.
- **Falsifier — (c) Inference:** Reject the stack if it fails to beat the best component out of sample, weights are unstable across time, or the result vanishes after costs or recalibration.
- **Basis — (a) Measured / (b) Convention:** Out-of-fold stacking and calibration are methodological conventions; asymptotic oracle properties are not finite-sample guarantees. [6–7]

### Rank 3 — Compare 0DTE and 1DTE holding on matched signals

- **Exact rule — (c) Inference:** For each prespecified signal and entry time, record matched SPY 0DTE and 1DTE candidates at defined delta/moneyness; evaluate fixed exit rules (e.g. close same day for 0DTE and a matched scheduled next-session exit for 1DTE). Do not select expiry based on later outcomes. Record quotes and fills or conservative executable-price estimates.
- **Comparison — (c) Inference:** Paired comparison on the same signal dates, directional forecast, entry time, risk budget, and cost model. Separately compare holding to close versus next-session exit where the contract remains open.
- **After-cost material effect — (c) Inference:** An expiry/holding choice is supported only if its paired net-P&L advantage clears a prespecified hurdle with dependence-aware uncertainty on the untouched period.
- **Falsifier — (c) Inference:** No stable paired advantage, reversal across test periods, or a gain erased by spread/fees falsifies the proposed expiry rule.
- **Basis — (a) Measured:** Existing cited index-option portfolios compare maturity-targeted portfolios, not matched signal-conditioned holding periods. There is no direct evidence for the proposed SPY comparison. [3–5]

### Rank 4 — Matched long-option versus debit-spread test

- **Exact rule — (c) Inference:** For each eligible directional signal, construct a long call/put and a debit vertical with prespecified expiry and matched risk budget/underlying exposure. Use actual entry and exit quotes, fees, and a fixed exit policy; avoid choosing strikes after seeing outcomes.
- **Comparison — (c) Inference:** Paired net returns, probability of profit, loss distribution, capital at risk, and tail outcomes for the two structures on the same dates/signals.
- **After-cost material effect — (c) Inference:** Prefer a structure only if its predeclared net utility measure improves materially on untouched data and uncertainty supports the difference; define the measure before testing.
- **Falsifier — (c) Inference:** The hypothesized structure advantage is falsified if it disappears after realistic fills or fails to reproduce across later periods.
- **Basis — (b) Convention / no evidence:** The payoff trade-off between long options and debit spreads is mechanical. There is no evidence in the reviewed sources of a controlled SPY/SPX comparison conditional on forecast strength. [3–5]

### Rank 5 — Add a regime gate only after demonstrating support

- **Exact rule — (c) Inference:** Begin with a no-gate baseline. If a regime variable and gate are specified in advance, require a minimum prespecified amount of past-only support per regime, estimate gate and experts inside nested chronological training, and abstain when regime support is inadequate. The minimum support must be justified by power/uncertainty analysis; this review establishes no universal count.
- **Comparison — (c) Inference:** Compare gated versus ungated models on identical untouched chronological test blocks, including regime-by-regime trade counts and net performance.
- **After-cost material effect — (c) Inference:** Retain the gate only if it improves prespecified net results beyond the ungated baseline on held-out periods after costs and selection-aware uncertainty.
- **Falsifier — (c) Inference:** Unstable regime assignment, sparse regimes, no improvement over baseline, or improvement limited to the development data falsifies the gate’s value.
- **Basis — (a) Measured:** Gated experts improved results in specific non-financial series and synthetic examples; no evidence establishes benefit for a few thousand options events. [8–11]

## 6. Failure modes and counterevidence

**(a) Measured, historical U.S. household equities:** Barber and Odean analyzed 66,465 household accounts at a large U.S. discount broker over February 1991–January 1997. Average annual turnover exceeded 75%; the most-active group exceeded 250% turnover annually. Mean household gross return was 18.7%, falling to 16.4% after spread and commissions. The most-active group earned 11.4% annualized geometric net return versus 18.5% for the least-active group and 17.9% for the value-weighted market. For trades over $1,000, authors report average round-trip costs of 3% commission plus 1% bid–ask spread. This is evidence about those retail equity accounts and that period—not a current SPY option cost estimate or a universal statement about professional trading. [19]

**(a) Measured, Dutch retail stock/options accounts:** Bauer, Cosemans, and Eichholtz studied more than 68,000 accounts and over 8 million stock/option trades at a large Dutch online broker from January 2000 to March 2006. Option traders underperformed equity-only traders by more than one percentage point per month on a risk/style-adjusted gross-return comparison; the authors say high trading costs further reduce option returns. However, the top-decile option traders by prior-year performance continued to beat the bottom decile over the following year on gross and net alphas; persistence was weaker but significant over six months. This is counterevidence to a blanket claim that all option traders fail, while not proving a short-dated SPY edge. The abstract does not provide a single aggregate cost rate. [20]

**(a) Measured, technical analysis:** Lo, Mamaysky, and Wang report that some chart-pattern indicators contained incremental information in daily data for several hundred U.S. stocks during 1962–1996. This does not establish costed short-horizon profitability. Bessembinder and Chan found some technical-rule forecast power for U.S. equity indices, but estimated break-even one-way costs of 0.39% over the full sample and 0.22% since 1975, which they described as small relative to contemporary actual costs. In a separate study of Asian stock markets, rules showed stronger predictive success in Malaysia, Thailand, and Taiwan than in Hong Kong and Japan; buy-signal days exceeded sell-signal days by 0.095% per day, with an estimated average break-even round-trip cost of 1.57%. These are market- and period-specific results, not a universal null or a SPY-options result. [21–23]

**(a) Measured methodological warning:** Bailey and coauthors explain and illustrate how searching many backtest configurations can produce winners that disappoint out of sample. This supports concern about selection bias; it is not a measured universal loss rate for short-horizon ML strategies. [16]

**(c) Inference:** Taken together, the failure evidence counsels caution about turnover, costs, and repeated strategy selection. It neither proves that selective ML trading cannot work nor demonstrates that it does work in SPY options. In particular, there is **no evidence** in the supplied studies for a universal net-of-cost null for machine-learning short-horizon strategies, and there is **no evidence** establishing the requested daily edge in short-dated SPY options.

## Conclusion

**(c) Inference:** Multiple readings can be converted into a rigorous *candidate-selection and evaluation process* with a hard cap of one or two daily trades: point-in-time features, a small regularized model set, out-of-fold stacking if used, calibrated option-payoff estimates, a cost-aware abstention gate, and nested chronological testing with an untouched final holdout. That process is a research protocol, not a proven source of profit. The strongest supportable answer is that selective filtering sometimes improved historical costed futures simulations, while the direct short-dated option evidence needed to claim a 0DTE/1DTE SPY after-cost edge is absent from the reviewed sources. Treat any trade rule as unvalidated until it survives matched, cost-realistic, dependence-aware out-of-sample testing. [1–2, 6–18]

## References

[1]: https://arxiv.org/html/2110.14914v2 "Chalkidis & Savani, ‘Trading via Selective Classification’ (2021)"

[2]: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7356724 "Zhang et al., ‘Evaluating Interpretable Meta-Labeling for Intraday Futures Trend Following’ (2026 preprint)"

[3]: https://academic.oup.com/raps/article-abstract/3/2/229/1508435 "Constantinides, Jackwerth & Savov, ‘The Puzzle of Index Option Returns’ (2013)"

[4]: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7162898 "Perz, ‘Profitability of Selected 0DTE Index Options Strategies’ (SSRN working paper)"

[5]: https://www.cboe.com/insights/posts/the-evolution-of-same-day-options-trading/ "Cboe, ‘The Evolution of Same Day Options Trading’ (2023)"

[6]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6089257/ "Naimi & Balzer, ‘Stacked Generalization: An Introduction to Super Learning’ (2018)"

[7]: https://scikit-learn.org/stable/modules/calibration.html "scikit-learn, ‘Probability calibration’ documentation"

[8]: https://pubmed.ncbi.nlm.nih.gov/8963468/ "Weigend, Mangeas & Srivastava, ‘Nonlinear Gated Experts for Time Series’ (1995)"

[9]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6519266/ "Riley et al., ‘Minimum sample size for developing a multivariable prediction model: Part II’ (2018)"

[10]: https://www.bmj.com/content/368/bmj.m441.abstract "Riley et al., ‘Calculating the sample size required for developing a clinical prediction model’ (2020)"

[11]: https://link.springer.com/article/10.1186/1471-2105-7-91 "Varma & Simon, ‘Bias in error estimation when using cross-validation for model selection’ (2006)"

[12]: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html "scikit-learn, ‘TimeSeriesSplit’ documentation"

[13]: https://pandas.pydata.org/docs/reference/api/pandas.api.typing.Rolling.quantile.html "pandas, ‘Rolling.quantile’ documentation"

[14]: https://doi.org/10.1111/1468-0262.00152 "White, ‘A Reality Check for Data Snooping’ (2000)"

[15]: https://academic.oup.com/rfs/article/29/1/5/1843824 "Harvey, Liu & Zhu, ‘… and the Cross-Section of Expected Returns’ (2016)"

[16]: https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf "Bailey et al., ‘The Probability of Backtest Overfitting’ (2015)"

[17]: https://www.itl.nist.gov/div898/handbook/prc/section2/prc222.htm "NIST/SEMATECH, ‘Sample sizes required’"

[18]: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=377260 "Lo, ‘The Statistics of Sharpe Ratios’"

[19]: https://faculty.haas.berkeley.edu/odean/papers%20current%20versions/individual_investor_performance_final.pdf "Barber & Odean, ‘Trading Is Hazardous to Your Wealth’ (2000)"

[20]: https://maastrichtrealestate.ams3.cdn.digitaloceanspaces.com/main/imported/Bauer-et-al_Option-Trading.pdf "Bauer, Cosemans & Eichholtz, ‘Option Trading and Individual Investor Performance’ (2009)"

[21]: https://www.cis.upenn.edu/~mkearns/teaching/cis700/lo.pdf "Lo, Mamaysky & Wang, ‘Foundations of Technical Analysis’ (2000)"

[22]: https://scholars.cityu.edu.hk/en/publications/market-efficiency-and-the-returns-to-technical-analysis/ "Bessembinder & Chan, ‘Market Efficiency and the Returns to Technical Analysis’ (1998)"

[23]: https://www.sciencedirect.com/science/article/pii/0927538X95000023 "Bessembinder & Chan, ‘The Profitability of Technical Trading Rules in the Asian Stock Markets’ (1995)"
