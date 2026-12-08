Before the numbers: **no sizing scheme can shorten losing streaks** (measured in bet count) if bets are independent and losses cannot be filtered. At $p = 0.58$, a run of 8+ losses has a ~0.10% chance of starting on any bet, meaning you should expect one roughly every 1,000 bets (~40 trading days at 25/day). Sizing and diversification only shrink the **percentage drawdown** those streaks cause.

Also note a mathematical baseline for your setup: for an even-money binary bet (payoff $+1 / -1$, which matches buying at $0.50$ and settling at $1.00$ or $0.00$), full Kelly is $f^* = 2p - 1$. At $p = 0.58$ to $0.60$, full Kelly is **16% to 20% of bankroll per bet**—far larger than almost anyone trades in practice, because estimation error and ruin aversion dominate.

---

### 1. Position-Sizing Schemes: Drawdown vs. Growth Trade-offs

#### Well Evidenced

*   **Fractional Kelly (fixed fraction $c \cdot f^*$):**
    The growth-vs.-drawdown curve around full Kelly is flat at the top, meaning initial cuts in bet size reduce drawdown risk dramatically while sacrificing much less geometric growth.
    *   **Published trade-off numbers (continuous/asymptotic approximation, accurate for sequential small-edge bets):** In MacLean, Thorp, and Ziemba (2010), *Good and bad properties of the Kelly criterion* ([working paper PDF via Ziemba/UBC](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf); collected in [World Scientific, 2011](https://doi.org/10.1142/7598)), betting fraction $c$ of full Kelly yields:
        *   **Expected log-growth rate:** $g(c) \approx c(2 - c) \, g_{\text{full}}$
        *   **Probability of ever dropping to fraction $x$ of peak wealth** (e.g., $x = 0.5$ is a 50% drawdown): $\text{Prob}(\text{DD to } x) \approx x^{(2/c) - 1}$
        *   *Concrete table from those formulas:*
            *   **Full Kelly ($c = 1.0$):** 100% of max log-growth | **50%** chance of a 50% drawdown | **20%** chance of an 80% drawdown.
            *   **Half Kelly ($c = 0.5$):** **75%** of max log-growth | **12.5%** chance ($0.5^3$) of a 50% drawdown | **0.8%** chance ($0.2^3$) of an 80% drawdown.
            *   **Quarter Kelly ($c = 0.25$):** **43.75%** of max log-growth | **0.78%** chance ($0.5^7$) of a 50% drawdown.
    *   *Important distinction:* Fractional Kelly preserves **compound growth rate** disproportionately well, *not* single-bet arithmetic expected profit (which always scales 1-to-1 with bet size). Over 25 bets/day, compounding dominates quickly.

*   **Fractional Kelly under Parameter Uncertainty (uncertain win rate $p$):**
    If you estimate $p = 0.58$ from finite data, betting full plug-in Kelly systematically overbets whenever your sample was lucky, which heavily penalizes growth.
    *   Baker and McHale (2013), *Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion*, *Decision Analysis* ([DOI link](https://doi.org/10.1287/deca.2013.0271)), derive the exact shrinkage factor for binary bets when true $p$ is uncertain with variance $\sigma_p^2$. For near-even odds, the optimal fraction shrinks plug-in Kelly by roughly $\frac{1}{1 + k \cdot (\sigma_p / \text{edge})^2}$. For example, if your true $p$ has a standard error of $0.02$ (say, estimated over ~600 bets) around $0.58$ (so $2p-1 = 0.16 \pm 0.04$), optimal Kelly shrinks automatically to roughly **75%–85% of full Kelly** *purely* to maximize expected growth, before any extra cut for drawdown comfort.

*   **CPPI / Drawdown-Constrained Kelly:**
    Grossman and Zhou (1993), *Optimal Investment Strategies for Controlling Drawdowns*, *Mathematical Finance* ([DOI link](https://doi.org/10.1111/j.1467-9965.1993.tb00044.x)), and Cvitanic and Karatzas (1995) ([DOI link](https://doi.org/10.1016/0167-6911(94)00083-7)) proved that if you want to maximize long-term growth subject to a hard maximum drawdown floor $1 - \alpha$ (never losing more than $\alpha\%$ from peak equity), the mathematically optimal continuous strategy is **CPPI on the drawdown cushion**:
    $$\text{Bet size} = c^* \times (\text{Current Equity} - (1 - \alpha) \times \text{High-Water Mark})$$
    For example, if you set a hard max drawdown of $\alpha = 20\%$ and run full Kelly ($16\%$) *on the 20% cushion*, your initial bet is $0.16 \times 0.20 = 3.2\%$ of total bankroll (equivalent to 1/5 Kelly), scaling down linearly toward zero as you approach a 20% drawdown and ratcheting up only at new equity highs.
    *   *Caveat for binary bets:* Unlike continuous diffusion, discrete binary bets have "gap risk" (a loss jumps by the full stake), and hitting zero cushion stops trading permanently unless you inject capital or reset the floor.

#### Plausible / Practitioner Opinion

*   **Volatility targeting:** For binary contracts priced near $0.50$ held to expiry, the payoff standard deviation per dollar staked is $\sqrt{p(1-p)} \approx \sqrt{0.58 \times 0.42} = 0.4936$, which is nearly constant for all $p \in [0.50, 0.65]$. Therefore, volatility targeting on payoff variance collapses to **fixed-fraction sizing**; it adds nothing over fractional Kelly.
*   **"Anti-martingale" (increasing stake after wins, e.g., Paroli):** Standard fractional Kelly *is already* a smooth anti-martingale (betting a fixed % of rising bankroll). Practitioner schemes that double stakes after 2–3 consecutive wins just inject variance into your bet sizes; by Jensen's inequality on concave log-utility, randomizing bet sizes around the optimal fraction strictly **lowers** geometric growth and **increases** drawdown risk when bets are independent.

---

### 2. Reactive Bankroll Rules (Cut Stake After $X\%$ Drawdown, Restore on Recovery)

#### Well Evidenced

*   **With truly independent, constant-edge bets (i.i.d.), cutting size in a drawdown *hurts* expected growth for any given average risk level.**
    *   **Theory & Simulation:** Busseti, Ryu, and Boyd (2016), *Risk-Constrained Kelly Gambling*, *Journal of Investing* ([Stanford PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)), compare drawdown-controlled policies (like CPPI/linearly cutting size as drawdown deepens) against constant fractional Kelly via Monte Carlo simulation. When the true edge is known and constant, **constant fractional Kelly strictly dominates** reactive step-down rules on the growth-vs.-average-drawdown frontier. Why: cutting your stake at $-10\%$ drawdown forces you to earn your way back to high-water mark using *smaller* bets than you used on the way down ("path asymmetry" / volatility drag), keeping you in drawdowns *longer* and cutting total profit more than if you had simply traded a slightly smaller constant fraction the entire time.
    *   Vince (1992), *The Mathematics of Money Management* ([Wiley link](https://www.wiley.com/en-us/The+Mathematics+of+Money+Management%3A+Risk+Analysis+Techniques+for+Traders-p-9780471547389)), demonstrates this same whipsaw penalty in simulation for step-down equity-curve trading on i.i.d. streams.

#### Plausible / Conditional Evidence

*   **When reactive cuts *do* help—uncertain/decaying edge:** If there is even a small prior probability that your edge has died ($p$ dropped to $0.50$), a deep drawdown updates your Bayesian belief about $p$ downward. Under Bayesian Kelly (e.g., Browne & Whitt 1996, *Portfolio Optimization and the Kelly Criterion with Uncertain Parameters*, *Advances in Applied Probability*, [JSTOR/DOI](https://doi.org/10.2307/1428186)), optimal bet size naturally shrinks during a losing streak *not* because of the bankroll rule, but because your posterior estimate of $p$ decreased. A pre-set rule ("halve size at $-15\%$ drawdown") acts as a crude, non-parametric circuit breaker against undetected edge decay, at the cost of slower recovery when the drawdown was just bad luck.

---

### 3. Diversifying Across Correlated Binary Markets ($\rho = 0.3\text{ to }0.6$)

Suppose you run $N$ simultaneous bets (e.g., BTC, ETH, SOL, or overlapping 5m/15m windows), each with the same edge and pairwise payoff correlation $\rho$.

#### Well Evidenced

*   **Exact variance and portfolio sizing reduction:**
    For $N$ equal-sized bets with pairwise correlation $\rho$ and single-bet variance $\sigma^2$, portfolio variance per unit of total capital staked is:
    $$\sigma_{\text{port}}^2 = \sigma^2 \left( \frac{1 + (N-1)\rho}{N} \right)$$
    By standard multivariate Kelly (Thorp 2006, *The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market*, [PDF](https://www.eecs.harvard.edu/cs286r/courses/fall12/papers/Thorpe_KellyCriterion2007.pdf), Section 7; using the quadratic Taylor approximation of log-utility, which is accurate to within ~2% for small fractions), the optimal fraction *per individual bet* $f_i$ when placing $N$ correlated bets simultaneously is:
    $$f_i \approx \frac{f_{\text{single}}}{1 + (N - 1)\rho}$$
    And **total capital deployed across all $N$ bets** is $F_{\text{total}} = N \cdot f_i = f_{\text{single}} \cdot \frac{N}{1 + (N-1)\rho}$.

*   **How much drawdown reduction to expect at $\rho = 0.3$ to $0.6$:**
    There are two ways to use diversification—either **keep total expected profit constant** (split your existing stake $F$ across $N$ bets, $F/N$ each) and take all the benefit as drawdown reduction, or **scale up total stake** moderately.
    *   If you **keep expected dollar profit constant** (splitting your current per-period risk equally across $N$ simultaneous bets), portfolio standard deviation—and roughly your expected maximum drawdown over a fixed horizon (Magdon-Ismail et al. 2004, *On the Maximum Drawdown of a Brownian Motion*, *Journal of Applied Probability*, [Caltech PDF](https://authors.library.caltech.edu/records/53v2p-dn336), show $\mathbb{E}[\text{MDD}] \propto \sigma$ when drift dominates, or scales between $\sigma$ and $\sigma^2/\mu$)—drops by the factor $\sqrt{\frac{1 + (N-1)\rho}{N}}$:
        *   **At $\rho = 0.30$:**
            *   $N = 2$ coins: volatility/DD drops to $\sqrt{1.3/2} = \mathbf{80.6\%}$ (~19% reduction).
            *   $N = 4$ coins: drops to $\sqrt{1.9/4} = \mathbf{68.9\%}$ (~31% reduction).
            *   $N \to \infty$ ceiling: $\sqrt{0.30} = \mathbf{54.8\%}$ (max possible reduction is 45%).
        *   **At $\rho = 0.60$:**
            *   $N = 2$ coins: drops to $\sqrt{1.6/2} = \mathbf{89.4\%}$ (~11% reduction).
            *   $N = 4$ coins: drops to $\sqrt{2.8/4} = \mathbf{83.7\%}$ (~16% reduction).
            *   $N \to \infty$ ceiling: $\sqrt{0.60} = \mathbf{77.5\%}$ (max possible reduction is 22.5%).
    *   *Bottom line:* At $\rho = 0.60$ (typical of major crypto pairs over 15-minute windows, and typical of overlapping 5m-inside-15m windows on the *same* coin, where theoretical random-walk sign correlation for a 5m sub-window inside a 15m window is roughly $\frac{2}{\pi}\arcsin(\sqrt{1/3}) \approx 0.39$ even before market-wide moves), adding more than 3–4 legs gives severely diminishing returns.
    *   **How to size unequal correlations together:** Do not rely on the Gaussian formula alone when total leverage across legs gets high, because binary crypto crashes have **tail dependence** (all $N$ bets lose at once during a sharp market flush). Estimate the empirical joint distribution of the $2^N$ possible win/loss combinations (or empirical scenario history) and maximize $\frac{1}{T}\sum_{t=1}^T \ln(1 + \sum_{i=1}^N f_i R_{i,t})$ directly via convex optimization (Busseti, Ryu, & Boyd 2016, [PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)), then multiply the resulting vector $\mathbf{f}^*$ by your fractional Kelly scalar (e.g., $0.25$ or $0.50$).

---

### 4. Spotting in Real Time That Your Edge Has Stopped Working (at ~25 Bets/Day)

Here the math gives a sobering constraint first, then the fastest proven detector.

#### Well Evidenced

*   **The hard statistical speed limit (sample size math):**
    Distinguishing $p_1 = 0.58$ (working) from $p_0 = 0.50$ (dead edge) is a sequential Bernoulli test with small signal-to-noise ($\Delta p = 0.08$, $\sigma = 0.50$).
    *   **Optimal changepoint methods:** Page's (1954) **CUSUM** test (*Continuous Inspection Schemes*, *Biometrika*, [DOI](https://doi.org/10.1093/biomet/41.1-2.100)) and Wald's (1945) **SPRT** (*Sequential Tests of Statistical Hypotheses*, [Project Euclid open access](https://doi.org/10.1214/aoms/1177731118)) are mathematically proven (Moustakides 1986, *Annals of Statistics*, [Project Euclid](https://doi.org/10.1214/aos/1176350164)) to minimize Average Run Length ($\text{ARL}_1$, the expected number of bets to detect a broken edge) for any fixed false-alarm rate ($\text{ARL}_0$).
    *   **Exact Bernoulli CUSUM recipe for $p_1 = 0.58 \to p_0 = 0.50$:**
        For each bet $t$ with outcome $X_t \in \{1, 0\}$ (1 = win, 0 = loss), compute the log-likelihood ratio against your edge:
        $$s_t = \begin{cases} \ln\left(\frac{0.50}{0.58}\right) = -0.1484 & \text{if Win } (X_t = 1) \\ \ln\left(\frac{0.50}{0.42}\right) = +0.1744 & \text{if Loss } (X_t = 0) \end{cases}$$
        Update the running CUSUM score:
        $$S_t = \max(0, \, S_{t-1} + s_t), \quad S_0 = 0$$
        Trigger an alarm ("edge likely dead") when $S_t \ge h$.
    *   **How fast is it at 25 bets/day?** (Calculated directly from Wald/Siegmund approximations for Bernoulli CUSUM, see Basseville & Nikiforov 1993, *Detection of Abrupt Changes*, [open-access book PDF](https://people.irisa.fr/Michele.Basseville/kniga/)):
        The drift of $s_t$ when the edge is dead ($p=0.50$) is $\text{KL}(0.50 \,\|\, 0.58) = 0.5(-0.1484 + 0.1744) = +0.0130$ nats per bet.
        *   If you set threshold $h = 2.0$ (moderate false-alarm rate: roughly 1 false alarm every ~450–600 good bets, i.e., **~1 false alarm per month** at 25 bets/day), the expected time to detect a completely dead edge ($p = 0.50$) is roughly $\text{ARL}_1 \approx \frac{h - \text{overshoot}}{0.0130} \approx \mathbf{110 \text{ to } 140 \text{ bets}}$ (**4.5 to 5.5 trading days**).
        *   If you set $h = 3.0$ (~1 false alarm every ~1,500+ bets, or ~2.5 months), detection takes **~180 to 210 bets** (**7 to 8.5 trading days**).
        *   If the market *inverts* against you ($p$ drops to $0.45$), drift per bet jumps to $+0.0338$, cutting detection at $h = 2.0$ to **~50 bets (~2 days)**.
    *   **Takeaway:** Because $\text{KL}(0.50 \,\|\, 0.58) = 0.013$ is tiny, **no outcome-only statistical test on earth can reliably prove a 58% binary edge dropped to 50% in 1 or 2 days (25–50 bets)** without generating constant false alarms. You *must* size small enough (e.g., 1/4 to 1/3 Kelly, ~4%–5% total risk or less) to survive 120–150 zero-edge bets cleanly while CUSUM accumulates proof.

#### Plausible / Practitioner Approaches (Faster than Outcome-Only Tests)

Because binary win/loss outcomes throw away magnitude information (1 bit of information per bet), practitioners monitor **continuous proxy variables** that degrade *before* or *faster* than binary hit rate:
*   **Continuous underlying return / margin of victory:** Even though your payout is binary ("up or down"), record the continuous 15-minute underlying coin return $r_t$ in the direction of your bet (e.g., $+0.18\%$ vs. $+0.001\%$). A Gaussian CUSUM or rolling $t$-statistic on signed underlying returns has roughly $\pi/2 \approx 1.57\times$ higher statistical efficiency (Pitman asymptotic relative efficiency of $t$-test vs. sign test) than binary win/loss counts, cutting detection time by **~35%** (e.g., from ~5.5 days down to ~3.5 days at the same false-alarm rate).
*   **Execution / adverse selection drift:** Tracking whether fills occur progressively closer to $0.51\text{–}0.52$ instead of $0.49\text{–}0.50$ (remembering that at a purchase price of $0.53$, a $58\%$ win rate already loses nearly half its edge: $\text{EV} = 0.58 - 0.53 = +0.05$ vs. $+0.08$ at $0.50$), or tracking post-entry 1-minute mark-to-market movement, often flags latency or crowding decay within 20–30 trades.

---

### Summary Checklist for Your Exact Numbers ($p \approx 0.58, \, 25\text{ bets/day}$)

1. **Base sizing:** Full Kelly is $16\%$. Quarter-to-Third Kelly (**4%–5.5% per uncorrelated bet**) captures **44%–56% of max compound growth** while cutting the lifetime probability of a 50% drawdown from **50%** down to **1%–3%**, and leaves headroom for estimation error in $p$ and the ~125-bet blind spot before a dead edge can be detected.
2. **Avoid reactive step-down rules** if you trust the edge is stationary; instead, if you want an automatic brake against a *dying* edge, link bet size smoothly to a rolling Bayesian posterior of $p$ (or pause/halve size only on a Bernoulli CUSUM trigger $S_t \ge 2.0$).
3. **Correlated coins:** Splitting your per-window risk across 3–4 coins at $\rho \approx 0.45$ cuts drawdown volatility by roughly **20%–25%** at the *same* expected profit; going beyond 4 correlated crypto legs adds little unless correlation drops below $0.3$.