Here is an evidence-based breakdown of your six questions. Because I cannot execute live web queries to verify URLs against link-rot in real time, I have strictly provided canonical, top-level documentation domains, DOI links, and permanent archive URLs (arXiv, SSRN, NBER) that do not change, and plainly noted where public academic or platform data does not exist.

---

### 1. Sizing Simultaneous Correlated Binary Bets

**Well Evidenced:**
*   **Optimal Sizing for Maximum Sharpe:** Maximizing the Sharpe ratio (mean return divided by standard deviation) across simultaneous assets is a standard Markowitz mean-variance problem. Unlike Kelly sizing (which maximizes log-wealth and requires solving $2^N$ state equations for $N$ binary bets), maximizing the Sharpe ratio of a single 15-minute basket depends *only* on expected returns and the covariance matrix of the binary payoffs. 
    *   Let $\mu$ be the vector of your expected net returns per dollar risked on each coin. For a coin bought at effective price $c$ (ask + fee) with true win probability $p$, the net return is $\frac{1-c}{c}$ if won and $-1$ if lost, so $\mu_i = \frac{p_i - c_i}{c_i}$.
    *   Let $\Sigma$ be the covariance matrix of those returns. For binary outcomes $X_i \in \{0, 1\}$, the return variance is $\Sigma_{ii} = \frac{p_i(1-p_i)}{c_i^2}$, and the covariance between coin $i$ and coin $j$ is $\Sigma_{ij} = \frac{p_{ij} - p_i p_j}{c_i c_j}$, where $p_{ij}$ is the joint probability that *both* bets win.
    *   The relative weights $w$ that maximize the single-period Sharpe ratio are given by $w \propto \Sigma^{-1} \mu$ (constrained to $w_i \ge 0$ if you only take positive-edge bets). Note that Sharpe is scale-invariant; to turn relative weights into dollar stakes, apply a fractional Kelly multiplier (e.g., quarter-Kelly) to the portfolio: $w_{\text{Kelly}} \approx \Sigma^{-1} \mu$ for small edges.
    *   *Sources:* Markowitz (1952), "Portfolio Selection" (https://doi.org/10.1111/j.1540-6261.1952.tb01525.x); Busseti, Ryu, & Boyd (2016), "Risk-Constrained Kelly Gambling" (https://arxiv.org/abs/1603.06183) — covers quadratic approximations and convex constraints for simultaneous bets.
*   **Estimating Binary Correlation (15-min Up/Down):** Do not use Pearson correlation of continuous 15-minute returns directly as your binary correlation; extreme return tails distort linear correlation, whereas binary bets only care about signs. For two coins whose underlying continuous returns have rank/Gaussian correlation $\rho_{\text{ret}}$ and win probabilities near $0.50$, **Sheppard’s Theorem (1899)** gives the exact binary sign correlation (the Phi coefficient, $\phi$) under bivariate normality:
    $$\phi = \frac{2}{\pi} \arcsin(\rho_{\text{ret}})$$
    For example, if BTC and ETH 15-minute continuous returns have a correlation of $\rho_{\text{ret}} = 0.80$, their binary Up/Down correlation is only $\phi = \frac{2}{\pi} \arcsin(0.80) \approx 0.59$, and their joint win probability (when both are 50/50) is $p_{12} = 0.25 + \frac{1}{2\pi}\arcsin(0.80) \approx 0.398$. You can estimate $\phi$ directly from historical 15-minute binary outcomes using the 2x2 contingency table formula $\phi = \frac{n_{11}n_{00} - n_{10}n_{01}}{\sqrt{n_{1\bullet}n_{0\bullet}n_{\bullet 1}n_{\bullet 0}}}$, shrinking it toward a rolling 7-day average to reduce noise.
    *   *Source:* Sheppard, W. F. (1899), "On the Application of the Theory of Error to Cases of Normal Distribution and Normal Correlation" (https://doi.org/10.1098/rsta.1899.0004).

**Worked Example:**
Suppose you buy BTC Up and ETH Up in the same window. Both cost $c = 0.525$ (including fee), and your model gives both $p = 0.58$.
1. Expected return per dollar: $\mu_1 = \mu_2 = \frac{0.58 - 0.525}{0.525} = +0.1048$ (+10.48%).
2. Individual return variance: $\Sigma_{11} = \Sigma_{22} = \frac{0.58 \times 0.42}{0.525^2} = 0.8838$.
3. Suppose historical 15-min binary outcomes show BTC and ETH move in the same direction 70% of the time ($\phi = 0.40$). If you bet Up on both, $\Sigma_{12} = \phi \sqrt{\Sigma_{11}\Sigma_{22}} = 0.40 \times 0.8838 = 0.3535$. (Notice: if you bet **BTC Up** and **ETH Down**, the sign flips: $\phi = -0.40$, and $\Sigma_{12} = -0.3535$).
4. Solving $w = \Sigma^{-1}\mu$: For symmetric bets, each coin gets weight $w_i = \frac{\mu}{\Sigma_{11} + \Sigma_{12}}$.
   *   **Both Up ($\phi = +0.40$):** $w_i = \frac{0.1048}{0.8838 + 0.3535} = 0.0847$ (full Kelly = 8.5% of bankroll each; vs. $\frac{0.1048}{0.8838} = 11.9\%$ if traded alone — a **29% size reduction** per coin due to positive correlation).
   *   **BTC Up + ETH Down ($\phi = -0.40$):** $w_i = \frac{0.1048}{0.8838 - 0.3535} = 0.1976$ (correlation hedges the basket variance, allowing larger sizing or producing a much higher Sharpe at fixed $15 stakes).

---

### 2. Reducing Losses on Binary Bets Held to Expiry Without Losing Expected Profit

**Well Evidenced (The Honest Case Against It):**
*   **Linearity of Expectation:** By mathematical law, for any portfolio of assets $A$ and $B$, total expected profit is $E[P_{\text{total}}] = E[P_A] + E[P_B]$. Any secondary trade $B$ added to hedge or reduce the loss of trade $A$ **must itself have $E[P_B] \ge 0$ after spreads and fees**, or it strictly reduces your expected profit.
*   **Why Cross-Hedging Fails Here:** At $p = 0.50$, your Polymarket taker fee alone is $0.07 \times 0.50 \times 0.50 = 0.0175$ (1.75 cents, or **3.5% of your $0.50 outlay**), plus a minimum tick/spread of 1 cent (2% of outlay). If you buy BTC Up (with +EV) and try to hedge macro crypto beta by buying ETH Down when ETH has *zero* predictive edge, that ETH hedge costs you ~5.5% in friction, wiping out roughly half of your +13% expected profit on the BTC leg. Perpetual futures on Binance/Bybit have much lower fees (~2–5 bps), **but** hedging a binary option (digital payoff, infinite gamma at the strike) with a linear perp (delta = 1) exposes you to massive "pin risk": if BTC rises 0.05%, your binary wins 100%, and your short perp loses almost nothing; if BTC rises 3.0% and reverses in the last minute to -0.01%, or drops 0.01% while ETH rips, linear hedging of a digital payoff creates unbounded basis risk.
    *   *Source:* Taleb, N. N. (1997), *Dynamic Hedging: Managing Vanilla and Exotic Options* (Wiley, ISBN 978-0471152804, Chapters on Binary/Digital Options and Pin Risk).

**Plausible / Practitioner Methods That Actually Work:**
1.  **Natural Cross-Sectional Pairing (Only Trade Negative-Correlation Signals When Both Have +EV):** As shown in Question 1, if your signal says BTC Up *and* ETH Down both beat the fee hurdle, taking both simultaneously cuts portfolio variance by $(1 - |\phi|)$ while *increasing* total expected profit. Even if ETH Down has $E[\text{profit}] = +0.5\%$ (below your standalone hurdle, but strictly $> 0$ after fees), pairing it with BTC Up raises portfolio Sharpe without giving up expected dollars.
2.  **Using the Other Side’s Book ("Split / Merge" Equivalence):** On Polymarket's Conditional Token Framework (CTF), `1 Up + 1 Down = $1.00 USDC`. Polymarket’s matching engine automatically matches buying `Up` at $p$ against selling `Down` at $1 - p$ (minting a pair if two buyers meet). Therefore, the "other side's book" is already mirrored in your book by the matching engine—there is no hidden liquidity arbitrage between buying `Up` and shorting `Down`, *except* when rounding or fee-calculation quirks occur at off-tick boundaries, which do not apply near 0.50.
    *   *Source:* Polymarket CLOB Documentation — Matching & Complementary Orders (https://docs.polymarket.com/).

---

### 3. Resting (Maker) Orders 30–60 Seconds Before Window Open

**Well Evidenced (Platform Rules):**
*   **Current Maker Fee & Rebate Rules:** Polymarket’s dynamic fee curve ($f \propto p(1-p)$) applies **strictly to takers** on markets where fees are enabled (specifically introduced for high-frequency crypto/sports markets). **Maker orders pay 0% trading fees.** Furthermore, Polymarket runs a Maker Rebates / Liquidity Rewards program where a portion of taker fees collected in fee-enabled markets (or daily USDC reward pools) is rebated to makers proportionally to order scoring (tightness to mid and size/time resting), provided orders meet minimum size/spread thresholds. (At $3–$25 stakes, you may fall below the `min_incentive_size` threshold for liquidity rewards, which is often 20–50+ shares, **even though you still get the 0% maker fee**, saving the entire ~1.75c/share taker tax). *Check the `rewards` object on the specific 15-min market endpoint via the CLOB API to see exact `min_size` and `max_spread` for that contract.*
    *   *Sources:* Polymarket Documentation — Fees & Liquidity Rewards (https://docs.polymarket.com/).
*   **Microstructure Theory on Adverse Selection:** In binary markets tied to a real-time external feed (Binance/Chainlink), resting an order 30–60 seconds before the open gives fast latency arbitrageurs a free option. Notice your settlement rule: *"60-second TWAP at the end vs. 60-second TWAP at the start."* Depending on whether the start TWAP averages `[T-60s, T]` or `[T, T+60s]`, price movements during those 60 seconds directly move the strike or the early delta! If BTC spikes on Binance while your `Up` bid rests at $0.50$, you won't get filled; if BTC dumps on Binance, an automated sniper hits your $0.50$ `Up` bid milliseconds later.
    *   *Source:* Budish, Cramton, & Shim (2015), "The High-Frequency Trading Arms Race: Frequent Batch Auctions as a Market Design Response" (https://doi.org/10.1093/qje/qjv027) — proves mathematically how continuous limit order books create mechanical adverse selection ("sniping") against resting quotes whenever a correlated public index ticks.

**No Public Source / Practitioner Reality:**
*   **Exact Fill Rates on Polymarket 15-Min Books:** There is **no published academic paper or official Polymarket report** giving empirical fill rates in the T-60s to T-0s window on 15-minute crypto markets.
*   *Practitioner method to test safely:* Because your stakes are tiny ($3–$25 = 6 to 50 shares), you sit near the top of retail flow without moving the book, *if* you join the best bid. However, you cannot test maker orders in an offline backtest using OHLC or best-bid/ask snapshots—queue priority and toxic fills will make backtested maker PnL look wildly optimistic. The standard practitioner test is to run 100 live minimum-size ($3) `postOnly` limit orders pinned to a real-time Binance WebSocket cancel trigger (cancel immediately if your live fair-value drops below `bid + 0.01`) and compare `(fill_rate * realized_edge_on_fills)` against `(1.00 * taker_edge)`.

---

### 4. Time-of-Day & Hour-Boundary Effects (`:00` vs `:15 / :30 / :45`)

Your finding that `:00` windows behave differently from `:15 / :30 / :45` is **backed by strong market-structure mechanics**. Several massive, scheduled institutional flows execute exclusively at the top of the hour (`:00`), altering return autocorrelation, volatility, and mean-reversion right at `XX:00:00`.

**Well Evidenced:**
1.  **Perpetual Futures Funding Intervals (Every `:00`, especially `00:00`, `08:00`, `16:00 UTC` and Hourly Exchanges):**
    *   Binance, Bybit, and OKX settle perpetual funding at `00:00`, `08:00`, and `16:00 UTC` (and switch high-volatility altcoins to 4-hour or 2-hour `:00` schedules). Furthermore, major venues like **Coinbase International, dYdX, and Hyperliquid settle funding every single hour on the hour (`:00`)**.
    *   Academic studies on crypto perpetuals show systematic price distortion in the minutes leading *into* `:00` (traders pushing price or opening positions to capture funding) followed by sharp abrupt unwinds/reversals in the seconds immediately *after* `:00:00`. If your pre-window model relies on short-horizon momentum or order-flow imbalance measured at `XX:59`, funding-arbitrage unwinds at `XX:00:01` directly invert that signal.
    *   *Sources:* Ackerer, Hugonnier, & Jermann (2024), "Perpetual Futures Pricing", *Mathematical Finance* / Wharton / NBER Working Paper (https://www.nber.org/papers/w31802); He, Manela, Ross, & von Wachter (2022), "Fundamentals of Perpetual Futures" (https://arxiv.org/abs/2212.06888).
2.  **Daily Options, CME Reference Rates, and Spot ETF Benchmarks (`08:00 UTC` and `15:00–16:00 UTC`):**
    *   **Deribit** daily, weekly, and monthly crypto options and futures expire every day at **`08:00:00 UTC`**, settled using a 30-minute TWAP from `07:30` to `08:00 UTC`. Hedgers aggressively trade the underlying during `07:30–08:00` and stop abruptly at `08:00:00`, causing structural regime shifts in the `08:00–08:15` window.
        *   *Source:* Deribit Contract Specifications & Settlement Rules (https://insights.deribit.com/ and https://www.deribit.com/kb/futures).
    *   **CME CF Bitcoin/Ether Reference Rates (BRR / BRRNY)**—used to settle CME futures and US Spot Crypto ETFs (IBIT, FBTC, etc.)—calculate their daily fixing over a **one-hour window from `15:00` to `16:00` London time** (BRR) and **`15:00` to `16:00` New York time** (BRRNY), partitioned into twelve 5-minute intervals ending cleanly on `:00`. Institutional APs (Authorized Participants) execute TWAP orders that start at `15:00:00` and shut off at `16:00:00`.
        *   *Source:* CF Benchmarks — CME CF Reference Rate Methodology (https://www.cfbenchmarks.com/documentation).
3.  **Intraday Seasonality & Hourly Candle Algorithms:**
    *   Academic microstructure research documents strong intraday periodicity in crypto volume, volatility, and return reversal around UTC hour boundaries and overlapping equity market opens (`13:30 / 14:30 UTC` for US market open—note this is a `:30` boundary!—and `00:00 UTC` daily candle close).
    *   *Source:* Eross, McGroarty, Urquhart, & Wolfe (2019), "The intraday dynamics of bitcoin", *Research in International Business and Finance* (https://doi.org/10.1016/j.ribaf.2019.01.008).

**Plausible / Unproven (Worth Testing in Your Data):**
*   Check whether your `:00` losses are concentrated at **`00:00`, `08:00`, and `16:00 UTC`** (8-hour Binance funding + Deribit expiry + US/London fixes) versus off-peak hours like `03:00` or `11:00 UTC`. If only the major 8-hour funding boundaries lose money, filtering just 3 windows a day preserves 75% of your `:00` trade volume.

---

### 5. How Chainlink Data Streams Builds Its 60-Second TWAP

**Well Evidenced (Publicly Documented Architecture):**
*   **Update Rate & Delivery:** Chainlink **Data Streams** is Chainlink’s low-latency, pull-based oracle (distinct from legacy push-based Price Feeds). Decentralized Oracle Network (DON) nodes continuously monitor data providers off-chain and reach consensus on signed reports at **sub-second frequency (typically every 100ms to 1 second)**.
    *   *Source:* Chainlink Data Streams Documentation — Architecture & Crypto Streams (https://docs.chain.link/data-streams).
*   **Aggregation Method (LWBA / VWAP across Multi-Tier Data Providers):** Rather than pulling solely from Binance, Chainlink Data Streams aggregates data from multiple independent institutional data aggregators (such as CoinMetrics, Kaiko, CF Benchmarks, BraveNewCoin, Amberdata, etc.) and direct exchange feeds. Each data provider computes a **Volume-Weighted Average Price (VWAP)** (or Liquidity-Weighted Bid/Ask mid-price for market-hours/crypto streams) across centralized exchanges (Binance, Coinbase, Kraken, OKX, Bybit, Bitstamp, etc.), dynamically weighting venues by real-time rolling trading volume and penalizing stale or outlier venues. The Chainlink DON then takes the **median** across the independent node observations for each sub-second timestamp.
    *   *Source:* Chainlink Documentation — Data Aggregation & Crypto Data Streams (https://docs.chain.link/data-streams/crypto-streams and https://docs.chain.link/data-feeds/selecting-data-feeds).

**Undisclosed / Proprietary (What You Cannot Find Publicly):**
*   **Exact Venue Weights:** Chainlink **does not publish fixed static percentage weights** (e.g., "Binance 45%, Coinbase 25%") because weights float dynamically with rolling exchange volume inside each constituent data aggregator, and the final oracle value is a median of those aggregators. This explains why your 1-second Binance TWAP matched 933/936 times (99.68%): Binance commands the largest share of global spot volume, so its 60-second average only diverges from the multi-exchange median on the ~0.3% of windows where settlement lands within 1–2 bps of flat (`0.00%`) while Coinbase/OKX has a slight temporary basis divergence from Binance.
*   **Where the Exact 60s TWAP Calculation Lives:** Check the specific Polymarket market resolution text and UMA Optimistic Oracle / Chainlink Automation adapter contract for the 15-min market. Chainlink Data Streams natively outputs spot benchmark price (`price`), `bid`, and `ask` per second; a 60-second TWAP is either computed by averaging 60 consecutive 1-second Data Streams reports in the resolution adapter or via a custom stream attribute. You can inspect the exact live Chainlink stream values on Polymarket's frontend network tab or Chainlink's stream feed ID directory: https://docs.chain.link/data-streams/crypto-streams.

---

### 6. Telling a Real Edge from Luck (~25 Trades/Day)

Let’s align the math to your exact setup:
*   Suppose your average cost including fee is **$c = 0.525$** (e.g., $0.508$ ask + $0.017$ fee).
*   Break-even win rate is **$p_0 = 0.525$ (52.5%)**.
*   A **+10% net ROI per trade** requires $p_1 = 1.10 \times 0.525 = \mathbf{0.5775}$ (**~57.8% win rate**). *(Note: If your all-in cost including fee is $0.51$, a 58% win rate is actually a +13.7% edge, and break-even is 51.0%—plug your exact average all-in cost $c$ as $p_0$ into the formulas below).*

**Well Evidenced (Exact Sample Sizes & Tests):**

1.  **Minimum Number of Trades (Fixed-Sample Test):**
    For a one-sided binomial test of $H_0: p = p_0$ vs. $H_1: p = p_1$ with false-positive rate $\alpha$ and statistical power $1 - \beta$:
    $$N = \left( \frac{z_{1-\alpha}\sqrt{p_0(1-p_0)} + z_{1-\beta}\sqrt{p_1(1-p_1)}}{p_1 - p_0} \right)^2$$
    Using **$p_0 = 0.525$** (break-even) and **$p_1 = 0.5775$** (+10% edge, $\Delta p = 0.0525$):
    *   **95% confidence ($\alpha = 0.05$), 80% power ($\beta = 0.20$):**
        $$N = \left( \frac{1.645(0.4994) + 0.842(0.4940)}{0.0525} \right)^2 = \left( \frac{1.237}{0.0525} \right)^2 \approx \mathbf{555 \text{ live trades}}$$
        At 25 trades/day, that is **~22.2 days**.
    *   **99% confidence ($\alpha = 0.01$), 90% power ($\beta = 0.10$):**
        $$N = \left( \frac{2.326(0.4994) + 1.282(0.4940)}{0.0525} \right)^2 \approx \mathbf{1,170 \text{ live trades}}$$ (~47 days).
    *   *Important Correlation Adjustment:* Because you trade up to 4 correlated coins in the *same* 15-minute window, 555 trades are **not** 555 independent coin flips! If you average $k = 2.5$ coins per window with pairwise binary correlation $\phi = 0.40$, the variance inflation factor (Design Effect) is $1 + (k - 1)\phi = 1 + 1.5(0.40) = \mathbf{1.60}$. You must multiply required trades by $1.60$: **$555 \times 1.60 \approx 888 \text{ trades}$ (~35.5 days)** to achieve true 95% confidence / 80% power. (Alternatively, treat each *15-minute window's net PnL* as 1 independent observation).
    *   *Source:* Fleiss, Levin, & Paik (2003), *Statistical Methods for Rates and Proportions* (3rd ed., Wiley, ISBN 978-0471526292).

2.  **Sequential Testing (Wald’s SPRT) for Your Live Pilot:**
    Because you monitor your live pilot daily, checking a normal $p$-value every day inflates false positives ("peeking bias"). **Wald’s Sequential Probability Ratio Test (SPRT)** lets you check after *every single window* without penalty, and typically finishes in **~50% fewer trades on average** if your true win rate really is 58% (or 0%).
    *   Set $p_0 = 0.525$ (zero edge) and $p_1 = 0.5775$ (+10% edge). Choose error bounds $\alpha = 0.05$ (5% chance of accepting a lucky zero-edge strategy) and $\beta = 0.10$ (10% chance of killing a real +10% strategy).
    *   After $n$ independent trades with $W$ wins and $L = n - W$ losses, track the log-likelihood ratio $\Lambda_n$:
        $$\Lambda_n = W \ln\left(\frac{p_1}{p_0}\right) + L \ln\left(\frac{1 - p_1}{1 - p_0}\right)$$
        Plugging in $p_0 = 0.525, p_1 = 0.5775$:
        $$\Lambda_n = +0.0953 \cdot W - 0.1170 \cdot L$$
    *   **Upper Bound (Confirm Real Edge & Scale Up):** $B = \ln\left(\frac{1-\beta}{\alpha}\right) = \ln\left(\frac{0.90}{0.05}\right) = \mathbf{+2.890}$.
    *   **Lower Bound (Edge is Dead / Below Target — Stop Pilot):** $A = \ln\left(\frac{\beta}{1-\alpha}\right) = \ln\left(\frac{0.10}{0.95}\right) = \mathbf{-2.251}$.
    *   *(To avoid the cross-coin correlation trap, either update $\Lambda_n$ only on 1 primary coin, or use a sequential $t$-test / Gaussian SPRT on the net dollar return per 15-minute window).*
    *   *Source:* Wald, A. (1945), "Sequential Tests of Statistical Hypotheses", *Annals of Mathematical Statistics* (https://doi.org/10.1214/aoms/1177731118).

3.  **Correcting for Testing Many Variants on Your 574-Trade Backtest:**
    You noted that your 574-trade backtest (~3 weeks) had 59% wins at $0.51$ ($z \approx 3.83$ if independent, or $z \approx \frac{3.83}{\sqrt{1.6}} \approx 3.03$ after cross-coin correlation, raw Sharpe $\approx 0.25$ per trade).
    *   **Why your discipline already helped:** In your prompt, every secondary variant you tested on that backtest (stop-losses, classifier, Up-only, higher edge threshold, `:00` split) was **rejected**—meaning your live pilot is still running the *original* baseline rule, not the cherry-picked winner of 20 tweaks! Multiple-testing bias only infects your live rule if you *selected* the current baseline as the best out of $M$ models/parameter sets tried on those same 3 weeks.
    *   **How to correct for $M$ trials tested to find the baseline:** Use **Bailey & López de Prado’s Deflated Sharpe Ratio (DSR)**. If you tried $M$ effectively independent strategy configurations to arrive at your baseline, the expected maximum $z$-statistic purely from luck is approximately $z_{\text{luck}} \approx \sqrt{2 \ln M}$ (e.g., for $M = 10$ independent trials, luck alone gives $z \approx 2.15$; for $M = 50$, $z \approx 2.80$). Your true out-of-sample confidence corresponds only to how far your correlation-adjusted $z$-score ($~3.03$) exceeds $z_{\text{luck}}$.
    *   Because $3.03$ barely clears $z_{\text{luck}}$ if $M \ge 20$, **treat the 574-trade backtest strictly as hypothesis generation ($N = 0$ toward proof)** and let your live pilot + fresh unseen windows carry 100% of the statistical confirmation via the SPRT above.
    *   *Sources:* Bailey, D. H., & López de Prado, M. (2014), "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality", *Journal of Portfolio Management* (https://doi.org/10.3905/jpm.2014.40.5.094 / SSRN preprint: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551); Harvey, Liu, & Zhu (2016), "...and the Cross-Section of Expected Returns", *Review of Financial Studies* (https://doi.org/10.1093/rfs/hhv059).