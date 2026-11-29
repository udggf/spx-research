Research question: For a small retail account (about US$2,000, US-listed options, retail commissions about $0.65 per contract leg, real bid/ask spreads), which options strategies have published, OUT-OF-SAMPLE evidence of positive returns AFTER transaction costs, in data from 2018 onward? I want what the evidence says, not general trading advice.

What we already know from our own testing (2018-2025, SPY 1-minute option and stock data). Use this to skip what is settled and focus on what is new:
- Predicting SPY's DIRECTION is close to impossible at 1 minute to 5 days: our best model reached an information coefficient of +0.024 on unseen 2024-25 data and lost money after costs.
- Predicting the SIZE of SPY's move is easy (correlation ~0.4 with VIX, recent realised volatility and dealer gamma), but on SPY 0DTE the option prices already carry it: buying straddles on predicted big days lost money, selling flies on predicted quiet days made about zero.
- Already tested and failed on our data: SPY 0DTE straddles/flies by time of day, GEX-conditioned structures (56 configurations), single-leg 1-5 DTE call/put buying, 60/40 rebalancing flows via options, earnings run-up straddles (469 events, t 1.3), cross-sectional IV slope and earnings sell-through on 178 large US stocks, weekend put-spread selling (edge about equal to costs).
- A cross-sectional "realised volatility minus implied volatility" sort (Goyal-Saretto 2009 style) on 178 large stocks pointed the right way (+4.2% gross for the cheapest fifth) but had too few weeks to judge.

Please research and report:
1. Cross-sectional option return predictors in individual US stock options (volatility risk premium sorts, RV-IV gap, IV term structure, skew, option demand / open-interest pressure, idiosyncratic volatility, lottery-like options, analyst/earnings-related effects). For each: the original paper, whether later papers REPLICATED it out of sample (especially after 2015 and after 2018), the size of the effect AFTER realistic bid/ask costs, and whether it survives for liquid large-cap names only.
2. Delta-hedged vs unhedged: which of these effects need daily delta hedging to capture, and what that does to costs for a small account trading 1-10 contracts.
3. Index option strategies (SPX/SPY/XSP) with post-2018 evidence net of costs: put-writing, defined-risk spreads, calendars, VIX-term-structure timing, 0DTE studies (e.g. Vilkov 2023; Bandi, Fusari, Reno; Beckmeyer, Branger, Gayda). Separate "gross premium exists" from "a retail trader keeps money after costs".
4. Volatility forecasting vs implied volatility: is there published evidence that HAR / GARCH / machine-learning realised-volatility forecasts beat option-implied volatility enough to TRADE (not just in forecast error), and in which markets or maturities?
5. Capacity and practicality at US$2,000: which of the surviving strategies can be run with defined risk (no naked short options), 1-5 contracts, and free or cheap data. Name the free data sources that would allow testing (historical option chains, implied volatility, open interest).
6. Anything on short-dated single-stock options (weeklies) since 2022: who is buying them, and is there a documented edge for the other side with defined risk.

Format:
- A ranked table: strategy, key papers, out-of-sample status (replicated / mixed / failed / never tested), net-of-cost effect size, minimum capital, data needed, and whether it requires selling options.
- For every number: the source, the sample period and whether it is before or after costs.
- Mark each claim as VERIFIED (you read the paper or table), SECONDARY (cited by another source) or UNCERTAIN.
- Flag any paper whose sample overlaps 2024-2025 (we keep that period for testing).
- End with the 3 tests you would run first given our findings above, each with the exact rule, the expected effect size from the literature, and how many trades or weeks it would need to reach t = 2.
- No broker, prop-firm or product recommendations, and no personal financial advice.
