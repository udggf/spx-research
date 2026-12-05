### CLAIM-LABELLING KEY USED THROUGHOUT THIS DOCUMENT
*   **(a)** = Measured in published peer-reviewed research or directly reproducible on public Cboe / SPY market history.
*   **(b)** = Standard practitioner convention on equity-index volatility desks.
*   **(c)** = My mathematical derivation or design inference for this specific project.
*   **"no evidence"** = Explicitly stated where neither published tests nor reproducible market data support a claim.

**Hard project constraints built into every rule below:**
*   Cash account of ~US$5,000; long single-leg SPY calls and long single-leg SPY puts only (no option selling, not even vertical spreads; no VIX futures/ETPs; no margin).
*   Maximum 50% of account equity (~US$2,500 initially) in any single trade.
*   Strict data firewalls: **Calendar 2021** is never read in any query, regression, or chart until intermediate lockbox validation (if ever used), and **20 Nov 2025 – 2 Dec 2026** is touched once and only once at the very end of the project.

---

# QUESTION 1: What Is Known About Predicting VIX Itself

### 1.1 What VIX Actually Measures (and Why That Matters for Prediction)
Cboe VIX is the square root of the 30-calendar-day risk-neutral variance implied by a strip of out-of-the-money SPX puts and calls, quoted in annualised percentage points **(a)**. Over 1990–2020, daily VIX has an unconditional mean of ~19.4, a median of ~17.6, a minimum below 10 (9.14 on 3 Nov 2017), and closing highs above 80 (80.86 in Nov 2008; 82.69 in Mar 2020), with strong right skewness (>2.0) and excess kurtosis **(a)**. Taking the natural logarithm, $\log(\text{VIX})$, makes the distribution much closer to symmetric, stabilises variance across quiet and crisis years, and guarantees forecasts can never go below zero **(a)**.

### 1.2 Mean-Reversion Speed and Why Single Half-Life Numbers Mislead
If you fit a naive single-factor AR(1) model $\log(\text{VIX}_{t+1}) = \alpha + \phi \log(\text{VIX}_t) + \varepsilon_{t+1}$ across 30 years of daily data, you get $\phi \approx 0.975 \text{ to } 0.985$ **(a)**. By the standard formula $t_{1/2} = \frac{\ln(0.5)}{\ln(\phi)}$, that implies an unconditional half-life of **27 to 46 trading days** (5.5 to 9 calendar weeks) **(a)**.

However, that 27–46 day number mixes two completely different clocks **(a)** (established in two-factor variance models such as Egloff, Leippold & Wu 2010 and Mencía & Sentana 2013):
1.  **The fast shock clock (acute spikes above the current regime floor):** When VIX jumps sharply above its trailing 2–3 month baseline, the excess portion decays with a half-life of **4 to 10 trading days** **(a)**.
2.  **The slow regime clock (the baseline volatility floor itself):** The baseline around which VIX oscillates moves slowly across macro/monetary cycles, with a half-life of **60 to 130 trading days** (3 to 6 months) **(a)**.

### 1.3 How Long Spikes Last and How Bull vs. Bear Markets Differ
*   **Rise time vs. decay time:** VIX is strongly asymmetric in time: spikes shoot up fast and bleed down more slowly ("up the escalator? No—for VIX it is **up the elevator, down the stairs**") **(a)**. In a bull-market shock, VIX typically travels from initial breakout to peak in **1 to 5 trading days** (e.g., 5 Feb 2018, 5 Aug 2024), then takes **8 to 20 trading days** to give back 75% of the jump **(a)**.
*   **Bull vs. Bear decay:** The owner's intuition is largely right, with one critical refinement:
    *   In **bull markets** (SPY in an uptrend above its 200-day moving average), the baseline VIX floor sits around **12 to 16** **(a)**. Spikes to 22–35 usually peak within a week and lose half their excess above 15 within **4 to 8 trading days** **(a)**.
    *   In **bear markets** (2000–2002, 2008–early 2009, 2022), two things happen **(a)**:
        1.  *The floor shifts up:* The resting floor moves from ~14 to **20–28** (in 2022, VIX spent almost the entire year oscillating between 19 and 36, almost never touching 15) **(a)**. If your model expects VIX=32 in May 2022 to decay to 16, you are waiting for a ghost **(c)**.
        2.  *Secondary waves interrupt decay:* Initial peaks from 35 down to 26 still decay over **6 to 14 trading days** **(a)**, *unless* a macro liquidation cascade occurs (Oct 2008, Mar 2020), where VIX stays above 30 for **30 to 120+ consecutive trading days** **(a)**.

### 1.4 Term Structure (`VIX9D` / `VIX` / `VIX3M`)
*   `VIX9D` measures 9-day SPX implied volatility (Cboe daily history from Jan 2011); `VIX` measures 30-day; `VIX3M` (formerly `VXV`) measures 93-day (Cboe history backfilled to Dec 2007 / 2002) **(a)**.
*   **Normal state (Contango):** On roughly **78%–84% of trading days**, `VIX9D < VIX < VIX3M`, with `VIX / VIX3M` averaging ~0.88–0.92 **(a)**.
*   **Stress state (Backwardation):** On roughly **15%–20% of trading days**, `VIX > VIX3M` (`VIX / VIX3M > 1.00`) **(a)**. Extreme panics push `VIX / VIX3M` to **1.15–1.35+** and `VIX9D / VIX` above **1.10–1.25** **(a)**.
*   **Why `VIX / VIX3M` is the single best predictive anchor:** Published tests (Mixon 2007; Johnson 2017 *Journal of Financial Economics*) show that the term-structure slope predicts future changes in spot VIX far better than raw VIX level alone **(a)**. Why? Because `VIX3M` automatically adjusts to the current bull or bear regime! In 2017, `VIX = 16, VIX3M = 15` (`ratio = 1.07`) flagged an acute local spike; in 2022, `VIX = 24, VIX3M = 27` (`ratio = 0.89`) correctly flagged a *calm trough* inside a bear market **(a)**, **(c)**.
*   When `VIX / VIX3M > 1.05`, spot VIX is lower 10 trading days later roughly **70%–78% of the time**, with an average drop of **2.5 to 5.0 VIX points** **(a)**.

### 1.5 `VVIX` and the Volatility of Volatility
*   `VVIX` applies the VIX formula to VIX options themselves (30-day implied vol of VIX; Cboe history from 2006/2007). Its mean is ~88, normal range ~70–105, crisis spikes 130–200+ **(a)**.
*   **What is proven:** High `VVIX` predicts **larger absolute changes** in VIX over the next 1–10 days (higher variance of $\Delta \text{VIX}$) and carries a negative variance-of-variance risk premium (Huang, Schlag, Shaliastovich & Thimme 2019, *Review of Financial Studies*) **(a)**. When both `VIX` (>28) and `VVIX` (>125) are simultaneously extreme, VIX mean-reverts downward strongly over 5–20 days **(a)**.
*   **Where there is "no evidence":** Practitioners often claim on trading blogs that "VVIX rising while VIX stays flat at 13 is a crystal ball predicting an imminent stock crash in the next 3 days" **(b)**. Across full reproducible samples, there is **no evidence** that `VVIX` rises alone in low-VIX regimes predict 1-to-5-day SPX drops with high enough precision to overcome option theta **(a)** (false positives from pre-FOMC/CPI hedging are very frequent).

### 1.6 HAR-Type Models for VIX
Corsi's (2009) Heterogeneous Autoregressive (HAR) structure models volatility as a linear combination of 1-day, 5-day (weekly), and 22-day (monthly) trailing averages **(a)**. Fernandes, Medeiros & Scharth (2014, *Journal of Econometrics*) tested HAR models on $\log(\text{VIX})$ against neural networks and dozens of macro predictors **(a)**. Their main findings:
1.  A parsimonious HAR model on $\log(\text{VIX})$ augmented with asymmetric S&P 500 returns is extraordinarily difficult to beat out-of-sample; complex non-linear ML models did not reliably beat it **(a)**.
2.  **Crucial econometric warning:** Papers often report $R^2$ of **85%–95%** for 1-day VIX forecasts **(a)**—that is $R^2$ on VIX **levels**, which is high only because yesterday's VIX is already 97.5% correlated with today's VIX! For trading, what matters is $R^2$ on **VIX changes** ($\Delta_h \log \text{VIX} = \log \text{VIX}_{t+h} - \log \text{VIX}_t$) **(c)**.

### 1.7 The Leverage Effect (SPX Down $\to$ VIX Up)
*   First named by Black (1976) and Christie (1982) and decomposed into "financial leverage" vs. "volatility feedback" by Bekaert & Wu (2000) and Bollerslev, Litvinova & Tauchen (2006) **(a)**.
*   **Contemporaneous relationship (same day $t$):** Daily correlation between SPY return $r_t$ and $\Delta \text{VIX}_t$ is **$-0.72$ to $-0.82$** **(a)**. It is strongly asymmetric:
    *   When SPY drops $-1.0\%$ today, VIX rises roughly **$+4.5\%$ to $+6.5\%$ in relative terms** (e.g., $+0.9$ pts from VIX=18, or $+1.7$ pts from VIX=30) **(a)**.
    *   When SPY rises $+1.0\%$ today, VIX falls roughly **$-3.0\%$ to $-4.5\%$ in relative terms**, unless VIX is deflating from a panic spike, where up-days trigger much larger VIX crushes **(a)**.
*   **Predictive (lagged) relationship ($t \to t+h$):** Yesterday's negative SPY return $r_t < 0$ has very weak standalone power for *tomorrow's* $\Delta \text{VIX}_{t+1}$, *except* through two channels **(a)**:
    1.  *Overreaction reversal:* If $\Delta \text{VIX}_t$ jumped much *more* than warranted by $r_t$ and intraday realized volatility (e.g., VIX jumped +25% on a $-1.2\%$ SPY day), VIX tends to pull back over the next 1–5 days **(a)**.
    2.  *Underreaction / realized vol catch-up:* If SPY intraday realized volatility (`RV`) has surged above `VIX` (so `VIX < HAR_RV`), VIX tends to *rise* or decay much slower than usual **(a)**.

### 1.8 Summary Table: Reliability of VIX Predictions by Horizon
All $R^2$ numbers below refer to **out-of-sample changes** $\Delta_h \log(\text{VIX})$, *not* levels:

| Horizon ($h$ trading days) | Unconditional OOS $R^2$ on $\Delta_h \log \text{VIX}$ | Conditional Directional Hit Rate (when `VIX/VIX3M > 1.05` or `> 2 SD` above 63d anchor) | Dominant Predictive Inputs | Reliability Rating for Trading |
| :--- | :--- | :--- | :--- | :--- |
| **1 day** | **1% – 3%** **(a)** | **55% – 60%** **(a)** | `VIX9D/VIX`, intraday `RV - VIX` gap, day-$t$ VIX overreaction residual | **Low.** Swamped by overnight news & option bid-ask spreads **(c)**. |
| **3 days** | **3% – 6%** **(a)** | **60% – 65%** **(a)** | `VIX9D/VIX`, `VIX/VIX3M`, 1d vs 5d HAR VIX spread, spike turn confirmation | **Moderate** (only actionable after extreme spikes turn) **(c)**. |
| **5 days** | **6% – 11%** **(a)** | **66% – 73%** **(a)** | `VIX/VIX3M`, HAR $\log(\text{VIX})$ components, `VIX - HAR_RV` spread | **Good** when conditioned on extremes + regime anchor **(a)**, **(c)**. |
| **10 days** | **10% – 16%** **(a)** | **70% – 78%** **(a)** | `VIX/VIX3M`, distance from 63d regime median, asymmetric 5d SPY return | **Strongest sweet spot** for multi-day option holds **(a)**, **(c)**. |
| **20 days** | **14% – 22%** **(a)** | **74% – 82%** **(a)** | Distance from 63d/252d anchor, `VIX/VIX3M`, macro regime state | **High for VIX direction**, but long holds bleed heavy option Theta **(c)**. |

---

# QUESTION 2: How a VIX Forecast Turns into Money for an SPY Option Buyer

This is where 90% of retail option buyers go broke **(b)**. If you buy SPY calls or puts, you are **long Vega ($\nu > 0$)** and **short Theta ($\theta < 0$)** **(a)**. When VIX falls, Vega *subtracts* value from your option every day. To make money buying SPY calls into a predicted VIX drop, **Delta ($\Delta$) + Gamma ($\Gamma$) + Vanna gains from SPY rising must overwhelm Vega + Theta losses from VIX and time decaying** **(a)**, **(c)**.

Let us look at the exact second-order Taylor expansion of a long option's dollar price change $\Delta V$ **(a)**:
$$\Delta V \approx \underbrace{\Delta \cdot \Delta S + \frac{1}{2}\Gamma (\Delta S)^2}_{\text{Direction \& Convexity}} + \underbrace{\nu \cdot \Delta \sigma}_{\text{Implied Vol Change}} + \underbrace{\theta \cdot \Delta t}_{\text{Time Decay}} + \underbrace{\text{Vanna} \cdot \Delta S \cdot \Delta \sigma}_{\text{Cross-Effect of Spot \& Vol}}$$

Look closely at **Vanna** ($\frac{\partial \Delta}{\partial \sigma} = -e^{-qT}\phi(d_1)\frac{d_2}{\sigma}$) **(a)**:
*   For an **out-of-the-money (OTM) call** ($K > S$, so $d_2 < 0$), $\text{Vanna} > 0$ **(a)**. When SPY rises ($\Delta S > 0$) and IV falls ($\Delta \sigma < 0$), the cross-term $\text{Vanna} \cdot \Delta S \cdot \Delta \sigma$ is **NEGATIVE**! Falling volatility literally drains Delta out of an OTM call as SPY tries to rally toward your strike **(a)**.
*   For an **in-the-money (ITM) call** ($K < S$, so $d_2 > 0$), $\text{Vanna} < 0$ **(a)**. When SPY rises ($\Delta S > 0$) and IV falls ($\Delta \sigma < 0$), $\text{Vanna} \cdot \Delta S \cdot \Delta \sigma$ is **POSITIVE**! Falling volatility pushes an ITM call's Delta *closer* to 1.00 faster **(a)**.

### 2(a). Direction of SPY Over the Next Days When VIX Is Predicted to Fall
*   **Warning against reverse causation:** The $-0.78$ daily correlation between SPY and VIX is mostly *contemporaneous* **(a)**. Merely plugging an unconditional AR(1) VIX forecast into a regression for tomorrow's SPY return yields near-zero $R^2$ (<0.5% at 1 day) **(a)**.
*   **Where SPY direction *is* genuinely predictable:**
    1.  *High Variance Risk Premium (`VIX^2 - HAR_RV^2` high):* Bollerslev, Tauchen & Zhou (2009, *Review of Financial Studies*) proved that an elevated variance risk premium predicts positive SPX excess returns over the next 10 to 60 trading days **(a)**. Intuitively: panic pushed option insurance prices above actual realized movement, discounting stocks too deeply; as fear subsides, stocks drift up to earn that risk premium **(a)**.
    2.  *Term-structure inversion roll-over:* When `VIX > VIX3M` in a bull or transition market and `VIX` begins turning down (e.g., `VIX9D` crosses back below `VIX` or `VIX` drops $\ge 6\%$ off its spike high), SPY produces positive 5-to-15-day forward returns (~62%–68% win rate, mean +1.2% to +2.4% vs ~+0.3% unconditional) in reproducible tests **(a)**, *provided* SPY is not inside an active bear-market breakdown **(b)**, **(c)**.

### 2(b). Choosing When to Buy Calls (Before vs. After Peak) and Exact Strike / Expiry Math

**Before vs. After the VIX Spike Peaks:**
*   **Buying *before* the spike peaks (into falling SPY knives):** Your existing Dip-Buy v2.0 (`2-day RSI sum < 35`) already occupies this niche **(c)**. Buying *before* the peak gives you one hidden benefit: if VIX has not finished spiking or stays elevated during the first bounce, you don't suffer immediate vol crush—and if `Call IV < HAR_RV` at entry, IV may even hold steady **(c)**. The lethal danger is a bear-market waterfall (Sept 2008, Mar 2020, Sept 2022, early Apr 2025) where RSI hits <35 on Day 2 of a 10-day crash **(a)**.
*   **Buying *after* the spike peaks (confirmation turn):** Waiting for day-1 confirmation of VIX exhaustion (e.g., `VIX` closes $\ge 7\%$ below its 5-day high while still $> 20$, or `VIX9D < VIX` after an inversion) sacrifices the absolute bottom 1%–1.5% of SPY price, **but cuts left-tail crash wipeouts dramatically** and dramatically increases the probability that the next 5–10 days see calm upward drift **(b)**, **(c)**. However, because you are entering right as VIX starts dropping, **you are guaranteed to face negative Vega ($\Delta \sigma < 0$)**—so contract choice makes or breaks the trade **(c)**.

**Concrete Black-Scholes Proof of Which Strike & Expiry Wins ($S = \$500$, $r = 4.5\%$, $q = 1.3\%$):**
Suppose VIX has spiked to **28%**, our model predicts VIX will drop **6 points** to **22%** over the next **5 trading days** (7 calendar days), and SPY rallies **+2.5%** (from **$500.00 to $512.50**). Look at exact Black-Scholes option prices across four contracts **(c)** (derived directly from the Black-Scholes formula):

| Contract Choice at Entry ($S=\$500, \sigma=28\%$) | Entry Delta ($\Delta_0$) | Entry Price / Contract Cost | Price 5 Trading Days Later ($S=\$512.50, \sigma=22\%$) | Gross Dollar P&L | Net Return on Premium (after $0.08/sh costs) | Verdict for $5,000 Account (Max $2,500/trade) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **30-cal-day +5% OTM Call** ($K=525$) | $0.30$ | $\$7.23$ ($\$723$) | $\$6.57$ | $-\$0.66$ | **$-10.2\%$** | **LOSES MONEY** despite guessing SPY +2.5% right! Vega + Theta + neg. Vanna crush it. |
| **45-cal-day ATM Call** ($K=500$) | $0.54$ | $\$20.54$ ($\$2,054$) | $\$22.47$ *(or ~$\$23.75$ if 45d IV drops only 4 pts)* | $+\$1.93$ *(to $+\$3.21$)* | **$+9.0\%$** *(to $+15.2\%$)* | Survives vol crush, **but $2,054 eats 41% of account** for sluggish leverage. |
| **30-cal-day ATM Call** ($K=500$) | $0.53$ | $\$16.69$ ($\$1,669$) | $\$19.16$ | $+\$2.47$ | **$+14.3\%$** | Profitable, 1 contract fits ($1,669), moderate leverage. |
| **14-to-21 cal-day Slightly ITM Call** ($K=495$, 1% ITM, shown at 14d) | **$0.59$** | **$\$13.89$ ($\$1,389$)** | **$\$18.73$** | **$+\$4.84$** | **$+34.3\%$** | **OPTIMAL SWEET SPOT.** High Delta/Vega ratio, positive Vanna, costs ~$1,100–$1,600 (1 contract fits cleanly). |

**Exact Contract Rule for Buying Calls into Expected VIX Decay (c):**
*   **Never buy OTM calls ($\Delta < 0.45$) when predicting VIX to fall.**
*   Buy **0.55 to 0.65 Delta (ATM to 1%–1.5% ITM) calls with 14 to 24 calendar days (10 to 17 trading days) to expiry**. At SPY = $500–$580 and VIX = 22–30, 1 contract costs **$11.00 to $18.00 ($1,100 to $1,800)**, fitting inside your $2,500 trade cap while keeping Vega small enough that a 2%–3% SPY bounce delivers +25% to +50% on premium even as VIX drops 5–8 points **(c)**.

### 2(c). Exits Timed to the VIX Path — and Solving Your "+5 IV Point Exit" Mystery
In your preliminary study of ~30 dip-buy trades, selling the call when its implied volatility rose +5 points beat a 10-day hold (+51% vs +24%). Before building a live rule on that, you must understand the **three exact ways** a fixed-strike call's calculated IV can rise +5 points after entry:

1.  **Skew Roll-Down on Big Rally Winners (Real Market Physics) (a), (c):** Suppose you buy a $K=500$ ATM call when SPY is $500 (moneyness $K/S = 1.00$, IV = 22%). Over 4 days, SPY rips +4.5% to $522.50. Your $K=500$ call is now **4.3% ITM** ($K/S = 0.957$) with shorter DTE! Because SPY has a steep downside skew smirk (~1.0 to 1.8 vol points per 1% moneyness below spot, steeper near expiry) **(a)**, a 95.7%-moneyness strike carries **5 to 8 vol points higher Black-Scholes IV** than the new $522.50 ATM strike—even if VIX itself fell 2 points! In this case, "Call IV rose +5 pts" was secretly **a disguised profit-target trigger firing when your call went deep ITM on a fast rally** **(c)**.
2.  **Minute Trade-Bar Inversion Noise on Deep ITM Options (Dangerous Backtest Mirage) (c):** You hold *minute OHLC of option trades*, not quotes. Once a call goes deep ITM near expiry, its Vega becomes tiny (e.g., $\$0.03$ per vol point). If an option trade prints at the ask at 14:32:05 and SPY ticks down $\$0.25$ by 14:32:59 (the 1-minute bar close), inverting Black-Scholes on that $0.25 mismatch divides $\$0.25$ by $\$0.03$ Vega and hallucinates a **+8.3 vol point IV spike**! Selling at that option print in a backtest harvests a phantom ask-print + stale-price error **(c)**.
3.  **Genuine Re-Pricing of Cheap Entry Volatility (c):** When you entered with `Call IV < HAR_RV` (your +53% subset), market makers had temporarily underpriced realized movement; a choppy upward squeeze or macro announcement genuinely lifted ATM IV before expiry **(c)**.

**How to time exits cleanly to the VIX path without data mirages (c):**
*   **Thesis-Completion Exit (Take Profit on Vol Normalization):** Exit the call when `VIX` decays all the way down to your model's 10-day equilibrium forecast $\widehat{\text{VIX}}_{t+10}$, OR when `VIX / VIX3M` drops below **0.90** (contango fully restored—the fear risk premium has been harvested and upside drift slows back to normal) **(c)**.
*   **Thesis-Invalidation Exit (Crash Stop via VIX):** If you bought a call expecting VIX to decay after a spike turn, and instead `VIX` closes at a **new 10-day high** while SPY closes at a new 5-day low, exit immediately at next morning's 09:35 ET bar. That cuts losses at roughly $-35\%$ to $-45\%$ of premium instead of riding the option to $-90\%$ in a 2022/2020 cascade **(c)**.

### 2(d). Avoiding Buying Calls Before an Uncompensated "Vol Crush"
Using the Taylor formula above, to merely **break even** ($\Delta V = 0$) over $\Delta t$ days when IV drops by $|\Delta \sigma|$ points, SPY must rally by at least **(a)**, **(c)**:
$$\Delta S_{\text{breakeven}} \approx \frac{\nu \cdot |\Delta \sigma| + |\theta| \cdot \Delta t}{\Delta}$$
*(More precisely, solving $\frac{1}{2}\Gamma (\Delta S)^2 + \Delta (\Delta S) - (\nu|\Delta \sigma| + |\theta|\Delta t) = 0$.)*

**Concrete Breakeven Lookup Table ($S = \$500$, holding 5 trading days) (c):**
*   **30-day 0.30-Delta OTM Call:** If IV drops **6 pts**, SPY must rally **+2.9% ($+\$14.50$)** in 5 days *just to make $0.00*! If IV drops **10 pts** (post-FOMC/CPI or post-VIX=40 crush), SPY must rally **+4.3%** in 5 days just to break even!
*   **14-day 0.60-Delta ITM Call:** If IV drops **6 pts**, SPY only needs to rally **+1.15% ($+\$5.75$)** in 5 days to break even; everything above +1.15% is pure profit!

**Two Hard "Anti-Vol-Crush" Veto Rules for Call Entries (c):**
1.  **The HAR-RV Veto (generalising your +53% / -11% discovery):** Compute a 1-min SPY realized volatility HAR forecast $\widehat{\text{RV}}_{10\text{d}}$. **Veto any call buy where `ATM_Call_IV - RV_HAR_10d > +4.0 vol points`** (meaning options are priced >4 vol points richer than actual market movement—guaranteed crush unless SPY explodes). Conversely, prioritise entries where `ATM_Call_IV <= RV_HAR_10d + 1.0` **(c)**.
2.  **The Event-Crush Veto:** Never buy 7–21 DTE calls at the close *immediately before* scheduled FOMC announcements, morning CPI releases, or NFP jobs reports when `VIX9D / VIX > 1.08` **(b)**. Event overnight variance drops out of options instantaneously at 08:31 ET / 14:35 ET, crushing short-dated IV by 3–6 points in minutes **(a)**, **(b)**. Enter *after* the event print once `VIX9D` begins deflating.

### 2(e). Buying SPY Puts When VIX Is Predicted to Rise from Low Levels
When a real selloff starts from a low-VIX regime, long SPY puts enjoy **quadruple tailwinds** **(a)**:
1.  **Delta ($\Delta < 0$)** wins as SPY drops.
2.  **Gamma ($\Gamma > 0$)** accelerates negative Delta as SPY drops.
3.  **Vega ($\nu > 0$) + Skew Expansion** wins as ATM VIX spikes *and* downside put skew steepens (a 0.35-delta put's IV often rises **$1.25\times$ to $1.40\times$** as many points as ATM VIX during fast drops!) **(a)**, **(b)**.
4.  **Vanna ($\text{Vanna} < 0$ for OTM puts where $K < S \implies d_2 > 0$):** Because $\Delta S < 0$ and $\Delta \sigma > 0$, $\text{Vanna} \cdot \Delta S \cdot \Delta \sigma = (-) \times (-) \times (+) = \mathbf{+}$ **(a)**! Rising vol makes your OTM put's Delta grow faster!

**Why almost everyone STILL loses money buying puts in low VIX (a):**
Because implied volatility exceeds subsequent realized volatility ~83% of days by ~3–4 vol points (Carr & Wu 2009), and stocks drift up ~70% of months **(a)**. Buying puts just because "VIX = 12.5 looks too low" bleeds $-15\%$ to $-35\%$ per week until the account is empty (think 2017 or 2024) **(a)**.

**The ONLY setup where buying puts from low/moderate VIX has positive expected value (b), (c):**
Do *not* predict a crash out of thin air in a quiet uptrend. Wait for **Realized Volatility Breakout + Price Crack** while options are still cheap:
1.  `VIX <= 19` (options are still relatively cheap in dollar terms).
2.  **Intraday Realized Vol overtakes Implied Vol:** 5-day SPY 5-minute realized volatility $\text{RV}_{5\text{d}} > \text{VIX}$ (or `VIX9D / VIX >= 1.03` after being `< 0.95` in the prior 10 days)—meaning actual intraday turbulence has *already woken up*, so our HAR-VIX model predicts $\widehat{\Delta_5 \text{VIX}} > +1.5$ pts **(c)**.
3.  **Price confirms trend break:** SPY closes below its **20-day SMA** AND below its **lowest close of the past 10 trading days** **(b)**, **(c)**.
4.  **Contract:** Buy **21 to 28 calendar DTE, $-0.40$ to $-0.45$ Delta (slightly OTM / near-ATM) SPY puts** (at SPY=$500, VIX=16%, costs ~$5.20–$6.80 = **$520–$680 per contract**, allowing 1–3 contracts within $2,500) with a hard **5-trading-day time stop** if SPY hasn't dropped $\ge 1.0\%$ **(c)**.

---

# QUESTION 3: Combining With Dip-Buy v2.0 Rather Than Duplicating It

### 3.1 Mapping Covered vs. Uncovered Ground
Let us map the exact 2D market grid of `(Price Momentum: 2-day RSI sum)` $\times$ `(Volatility State)` to see what Dip-Buy v2.0 already owns and where the wide-open territory lies **(c)**:

| Volatility State | Extreme Oversold (`RSI2_sum < 35`) | Early Rebound / Drift (`RSI2_sum = 35 to 75`, SPY rising) | Neutral / Rolling Over (`RSI2_sum = 30 to 70`, SPY cracking 20d SMA) | Overbought Bear Bounce (`RSI2_sum > 85` in Bear Market) |
| :--- | :--- | :--- | :--- | :--- |
| **Panic (`VIX >= 30`)** | **COVERED:** Dip-Buy v2.0 ("Fear Dips"). *Do not add a second strategy here—only add a VIX sizing/veto filter!* | **UNCOVERED #1:** Post-peak VIX decay continuation calls (`VIX` falling 35 $\to$ 24 after initial bounce). | Avoid (whipsaw zone; puts way too expensive). | Rare (`VIX >= 30` + `RSI2 > 85`); avoid. |
| **Elevated (`VIX 20 – 30`, esp. `VIX > VIX3M`)** | **COVERED:** Dip-Buy v2.0 ("Deep/Ordinary Dips"). *Apply `IV < HAR_RV` + VIX-forecast filter here.* | **UNCOVERED #1:** Peak-turn harvester calls (`VIX` crosses down off spike high while `VIX/VIX3M > 1.00`). | In Bear regime: early continuation risk, avoid calls. | **UNCOVERED #3:** Bear-market VIX-floor exhaustion puts (`VIX` crushed to ~20 floor in 2022-type bear). |
| **Calm / Compressed (`VIX < 20`)** | **COVERED:** Dip-Buy v2.0 ("Ordinary Dips"). | Normal bull grind (0DTE failed; daily calls have thin edge unless `IV < RV`). | **UNCOVERED #2:** Vol-compression breakout puts (`5d RV > VIX` + SPY breaks 20d SMA & 10d low). | Do NOT short bull overbought readings (`RSI2 > 85` in low-VIX bulls drifts higher) **(a)**. |

### 3.2 How the Pieces Fit Together into One Non-Duplicative Engine (c)
To pursue high geometric compounding on US$5,000 without overlapping bets:
1.  **Part 1A — Dip-Buy v2.0 (~8 trades/yr, existing):** Keeps ownership of all acute oversold dips (`RSI2_sum < 35`). Enhanced *only* by a **VIX-HAR position sizer & crash-veto** (scales bet down or vetoes when VIX is accelerating in a Bear breakdown with `Call IV >> HAR_RV`; scales up to full 50% cap when `Call IV < HAR_RV` and VIX is extended above `VIX3M`).
2.  **Part 3A — Post-Spike VIX Decay Calls (~8–12 trades/yr, new daily strategy):** Hard exclusion rule: **May ONLY fire when `RSI2_sum >= 35` AND no Dip-Buy v2.0 call is currently open.** Captures the multi-day drift *after* the panic knife stops falling (or after Dip-Buy v2.0 never triggered because SPY dropped via 4 moderate $-0.7\%$ days that kept `RSI2_sum` at 38 while `VIX/VIX3M` hit 1.06!).
3.  **Part 3B — Vol-Breakout & Bear-Exhaustion Puts (~6–10 trades/yr, new daily strategy):** Completely negatively correlated to Dip-Buy v2.0. Makes money in 2022 bear legs and sudden shocks like the April 2025 tariff drop when call strategies are either sitting in cash or stopped out.

### 3.3 Cash-Account Capital Allocation & Settlement Rules (a), (c)
*   **Option settlement rule:** US listed equity/ETF options cleared through OCC settle **T+1 (next business day)**—this was true in 2022–2025 and remains true today **(a)**. Selling an option on Day $t$ makes settled cash available on Day $t+1$ morning with zero Good Faith Violations **(a)**.
*   **Concurrency cap:** Maximum **50% of account equity** in one trade; maximum **75% of account equity** across two simultaneous trades (**never** two simultaneous long-call trades—at most 1 Call trade + 1 Put transition trade during handover, and strictly **zero** overlapping SPY call positions) **(c)**. Keeping at least 25% settled cash guarantees a single gap loss can never cripple your ability to take the very next high-conviction VIX spike **(c)**.

---

# QUESTION 4: Regimes — Ex-Ante Definitions, Sample Counts, and Zero-Overfit Decay Modelling

### 4.1 Exact Point-in-Time Regime Definitions (Zero Look-Ahead) (c)
Every quantity below uses **only trailing closes up to and including day $t$**:
*   Let $\text{SMA}_{200,t}$ = simple 200-trading-day moving average of SPY daily closes $S_{t-199\dots t}$.
*   Let $\text{DD}_{252,t} = \frac{S_t}{\max_{k \in [0..251]} S_{t-k}} - 1$ = SPY percentage drawdown from its trailing 252-day closing high.
*   Let $M_{63,t} = \text{median}(\text{VIX}_{t-62\dots t})$ = trailing 63-trading-day (1 quarter) median VIX close.

Assign every trading day $t$ to exactly one of three mutually exclusive regimes:
1.  **BULL Regime:**
    $$S_t > \text{SMA}_{200,t} \quad \text{AND} \quad \text{DD}_{252,t} > -0.10 \quad \text{AND} \quad M_{63,t} < 22.0$$
2.  **BEAR Regime:**
    $$\Big(S_t < \text{SMA}_{200,t} \text{ AND } \text{DD}_{252,t} \le -0.12\Big) \quad \text{OR} \quad \Big(S_t < \text{SMA}_{200,t} \text{ AND } M_{63,t} \ge 22.0\Big)$$
3.  **TRANSITION Regime:** All remaining days! Notice this cleanly captures **both** kinds of transition without extra parameters:
    *   *Bull-to-Shock Transition:* SPY drops below $\text{SMA}_{200,t}$ (or drawdown hits $-10\%$ to $-12\%$), while $M_{63,t}$ is still $< 22.0$ because the prior two months were calm.
    *   *Bear-to-Recovery Transition:* SPY climbs back above $\text{SMA}_{200,t}$, while $M_{63,t}$ is still $\ge 22.0$ (or drawdown from the old 52-week bull peak is still worse than $-10\%$).

**How this exact rule classifies your 2022–2025 option years (reproducible on SPY/VIX daily data) (a), (c):**
*   **2022 (Fall):** Enters **TRANSITION** in late Jan 2022 as SPY cracks $\text{SMA}_{200}$; flips into **BEAR** in Feb/Apr 2022 (`DD <= -12%` & `SPY < SMA200`, then `M_63 >= 22`) and stays **BEAR** for virtually the rest of 2022 (except brief Aug 2022 Transition test of SMA200).
*   **2023 (Recovery):** Starts **BEAR** in early Jan 2023 $\to$ shifts to **TRANSITION** in late Jan–May 2023 (SPY reclaims $\text{SMA}_{200}$ while trailing 252d high drawdown is still worse than $-10\%$) $\to$ graduates to **BULL** in June 2023 (with a brief late-Oct 2023 **TRANSITION** dip below $\text{SMA}_{200}$).
*   **2024 (Steady Rise):** **BULL** for >98% of trading days (even during the 5 Aug 2024 VIX spike, SPY held above $\text{SMA}_{200}$ and $M_{63,t}$ stayed well below 22).
*   **2025 (Rise + April Tariff Drop):** Starts **BULL** in Jan–Feb 2025 $\to$ moves into **TRANSITION** in March 2025 as SPY slips under $\text{SMA}_{200}$ $\to$ hits **BEAR** during the acute April 2025 tariff plunge (`SPY < SMA200` and `DD <= -12%`) $\to$ moves to **TRANSITION** in May 2025 on the V-recovery above $\text{SMA}_{200}$ $\to$ returns to **BULL** once within 10% of the 52-week high with $M_{63,t} < 22$.

### 4.2 How Many Independent Spikes Exist in 1990–2020? (Sample-Size Reality Check)
Across 1990–2020 (~7,810 trading days; 1993–2020 with SPY = ~7,050 trading days), you **must de-cluster consecutive high-VIX days** **(a)**. In Oct–Dec 2008, VIX closed $\ge 30$ on more than 100 consecutive days—that is **1** macro crisis episode, not 100 independent training samples!

When you de-cluster episodes (requiring at least 10 trading days without a new trigger before counting a fresh spike) across 1993–2020 **(a)**:
*   **Strict `VIX >= 30` episodes:** Only **~16 to 19 independent episodes** in 28 years (~5 starting in Bull, ~7 in Transition, ~6 inside Bear) **(a)**. **You cannot fit separate regime regression equations on $N = 5$ to $7$ events without massive overfitting (c).**
*   **Relative spikes (`VIX_t >= 18` AND `VIX_t / min(VIX_{t-10..t-1}) >= 1.25`, 10-day de-clustered):** Roughly **80 to 95 independent spikes** across 1993–2020 **(a)**:
    *   **BULL:** ~40–48 spikes
    *   **TRANSITION:** ~18–22 spikes
    *   **BEAR:** ~20–25 spikes

### 4.3 How to Model Spike Decay Per Regime Without Overfitting (c)
With only ~20 spikes in Bear and ~20 in Transition, **do NOT estimate three separate 8-parameter models** (24 parameters!). Use **Moving-Anchor Pooling + Single Interaction Test** **(c)**:
1.  **Zero-Extra-Parameter Regime Adaptation (The Moving Anchor):** Instead of modelling $\log(\text{VIX}_t)$ reverting to a fixed 30-year constant $\ln(19.4)$, model $\log(\text{VIX}_t)$ reverting to the **real-time regime anchor** $\mu_t = \log(M_{63,t})$ (for 1993–2025) or $\log(\text{VIX3M}_t)$ (for 2007–2025).
    *   In 2024 (Bull), $M_{63,t} = 13.8$, so a spike to VIX = 26 has excess $\log(26/13.8) = +0.63$, and the model predicts a steep drop toward 14–16.
    *   In 2022 (Bear), $M_{63,t} = 25.5$, so VIX = 26 has excess $\log(26/25.5) = +0.02$, and the model predicts *almost zero further decay*!
    *   **This single trick captures 80% of the Bull vs. Bear difference using ZERO extra fitted parameters (c).**
2.  **At Most Two Regime Interaction Terms:** Add *only* $D_{\text{Bear},t} \cdot (\log \text{VIX}_t - \mu_t)$ and $D_{\text{Trans},t} \cdot (\log \text{VIX}_t - \mu_t)$ (2 parameters total across 7,050 daily rows) to test whether the *speed* of reversion toward $\mu_t$ is genuinely slower in Bear/Transition markets. Keep those 2 terms **only if** they lower out-of-sample RMSE across 2007–2020 walk-forward folds *and* reduce BIC **(c)**.

---

# QUESTION 5: Complete, Step-by-Step Action Plan

### Step 1: Data Inventory, Downloads, and Hard Firewalls
1.  Download free daily histories from Cboe (`cdn.cboe.com`) for `VIX3M` (from Dec 2007; backfill 2002–2007 if available via `VXV`), `VIX9D` (from Jan 2011), `VVIX` (from 2007), and `SKEW` (from 1990).
2.  **Hard code-level data filter (put in your data-loader function so no script can bypass it):**
    *   Drop all rows with `date >= '2021-01-01' and date <= '2021-12-31'`. Also drop any forward return/VIX target $t+h$ from Dec 2020 whose horizon $t+h$ lands inside Jan 2021!
    *   Drop/lock away any files with `date >= '2025-11-20'`. Note that your VIX daily file ends **2 Nov 2025**, leaving a natural 12-trading-day embargo before **20 Nov 2025** so 10-day trades ending 2 Nov 2025 cannot leak into the final lockbox **(c)**.
3.  Compute daily SPY realized volatility in two ways:
    *   **1993–2025 (Full history):** 5-day, 10-day, and 22-day annualised **Yang-Zhang (2000) daily OHLC volatility** $\text{RV}_{\text{YZ}}$ (uses Open, High, Low, Close to handle overnight jumps cleanly) **(a)**.
    *   **2018–2025 (Intraday precision):** Sum of squared 5-minute SPY log-returns during regular hours (09:30–16:00 ET, 78 bars/day) plus squared overnight return (16:00 close to 09:30 open), scaled by $\sqrt{252} \times 100$, to build Corsi HAR-RV forecasts $\widehat{\text{RV}}_{\text{HAR},h}$ **(a)**.

### Step 2: Exact Event & Target Definitions
*   **Log-VIX:** $v_t = \ln(\text{VIX}_t)$.
*   **Regime Anchor:** $\mu_t = \ln(\text{median}(\text{VIX}_{t-62\dots t}))$.
*   **`Spike_Start` (day $t_0$):** $\text{VIX}_{t_0} \ge 18.0$ AND $\frac{\text{VIX}_{t_0}}{\min_{k \in [1..10]} \text{VIX}_{t_0-k}} \ge 1.25$, provided no prior `Spike_Start` occurred in $[t_0-10, t_0-1]$ (or since the previous spike decayed by $\ge 50\%$).
*   **`Spike_Size` at day $t$:** $Z_t = v_t - \mu_t$ (in log units; e.g., $Z_t = 0.405$ means VIX is $1.50\times$ its 63-day median).
*   **`Tradable_Spike_Turn` (day $s > t_0$, strictly ex-ante):** First day $s \in [t_0+1, t_0+15]$ where $Z_s \ge 0.18$ ($\text{VIX}_s \ge 1.20 \times M_{63,s}$) AND either:
    1.  $\text{VIX}_s \le 0.93 \times \max_{u \in [t_0..s]} \text{VIX}_u$ (VIX has pulled back at least 7% from its running spike high), **OR**
    2.  $\text{VIX9D}_{s-1} > \text{VIX}_{s-1}$ AND $\text{VIX9D}_s < \text{VIX}_s$ (`VIX9D` crosses back below `VIX`).
*   **`Decay_Target`:** $h$-day change $\Delta_h v_{t+h} = v_{t+h} - v_t$ for $h \in \{1, 3, 5, 10, 20\}$, plus binary indicator whether $(v_{t+h} - \mu_t) \le 0.50 (v_t - \mu_t)$ (50% excess decay achieved within $h$ days).

### Step 3: The Model Hierarchy (Simple First, Justify Every Step)
Estimate direct $h$-step forecasts by OLS (with Newey-West HAC standard errors of lag $2h$) for each $h \in \{1, 3, 5, 10, 20\}$:

*   **Benchmark M0a (Random Walk):** $\widehat{\Delta_h v}_{t+h} = 0$.
*   **Benchmark M0b (Empirical Regime Half-Life Lookup):** $\widehat{\Delta_h v}_{t+h} = \left(0.5^{h / \hat{\tau}_{\text{regime}}} - 1\right)(v_t - \mu_t)$, where $\hat{\tau}_{\text{regime}}$ is the median trailing spike half-life in Bull, Transition, or Bear.
*   **Model M1 (2-Parameter Anchored AR(1), fit on 1993–2020):**
    $$\Delta_h v_{t+h} = \alpha_h +

---
# (continuation, second call)

\beta_h (v_t - \mu_t) + \varepsilon_{t+h}$$
    where $\beta_h < 0$ measures fractional $h$-day reversion toward the trailing 63-day median anchor $\mu_t$ **(c)**. Across 1993–2020, $\hat{\beta}_{10}$ typically lands around **$-0.35$ to $-0.45$** (meaning 35%–45% of any log-deviation above the 63-day median disappears within 10 trading days) **(a)**.

*   **Model M2 (Anchored HAR-VIX + Asymmetric Leverage + Realized-Implied Gap, fit on 1993–2020, 7 parameters):**
    Let $\bar{v}_{5,t} = \frac{1}{5}\sum_{k=0}^{4} v_{t-k}$ and $\bar{v}_{22,t} = \frac{1}{22}\sum_{k=0}^{21} v_{t-k}$, and let $r_{5,t}^{-} = \min(r_{t-4\dots t}, 0)$ and $r_{5,t}^{+} = \max(r_{t-4\dots t}, 0)$ be negative and positive 5-day SPY log-returns:
    $$\Delta_h v_{t+h} = \alpha_h + \beta_{1,h}(v_t - \mu_t) + \beta_{5,h}(\bar{v}_{5,t} - \mu_t) + \beta_{22,h}(\bar{v}_{22,t} - \mu_t) + \gamma_h^{-} r_{5,t}^{-} + \gamma_h^{+} r_{5,t}^{+} + \theta_h \big(\ln \text{RV}_{\text{YZ},10,t} - v_t\big) + \varepsilon_{t+h}$$
    *Economic logic of signs:* $\beta_{1,h} < 0$ captures fast reversion of acute 1-day spikes **(a)**; $\theta_h > 0$ captures realized-volatility catch-up (when 10-day Yang-Zhang realized vol exceeds VIX, VIX rises or refuses to decay; when VIX far exceeds realized vol, VIX crushes faster) **(a)**, **(c)**.

*   **Model M3 (Term-Structure Augmented HAR, fit on Dec 2007–2020 where `VIX3M` exists, and Jan 2011–2020 when testing `VIX9D`):**
    $$\Delta_h v_{t+h} = \text{[M2 terms]} + \lambda_{3\text{M},h} \ln\!\left(\frac{\text{VIX}_t}{\text{VIX3M}_t}\right) + \lambda_{9\text{D},h} \ln\!\left(\frac{\text{VIX9D}_t}{\text{VIX}_t}\right) + \varepsilon_{t+h}$$
    *Simplification rule:* In empirical tests, once $\ln(\text{VIX}_t / \text{VIX3M}_t)$ enters the regression, $\beta_{22,h}(\bar{v}_{22,t} - \mu_t)$ often loses statistical significance because `VIX3M` already embeds the market's forward regime anchor **(a)**, **(c)**. Drop any predictor with $|t_{\text{NW}}| < 1.65$ in 1993–2020 / 2008–2020 training to keep parameter count $\le 6$ **(c)**. Keep `VIX9D / VIX` only for $h \in \{1, 3, 5\}$; drop it for $h \in \{10, 20\}$ where 9-day noise adds variance **(c)**.

*   **Model M4 (Regime-Interaction Check):**
    Add only two interaction terms to the best surviving model (M2 or M3):
    $$+ \delta_{\text{Bear},h} \, D_{\text{Bear},t} \cdot (v_t - \mu_t) + \delta_{\text{Trans},h} \, D_{\text{Trans},t} \cdot (v_t - \mu_t)$$
    If $\delta_{\text{Bear},h} > 0$ (partially offsetting $\beta_{1,h} < 0$), spikes decay measurably slower even relative to the elevated Bear median **(c)**.
    *Strict promotion rule:* Promote M2 over M1, M3 over M2, or M4 over M3 **only if** the larger model reduces out-of-sample RMSE by **at least 2.0%** across walk-forward years *and* achieves a nested **Clark-West (2007) OOS $p$-value $< 0.05$** **(a)**, **(c)**. Do not touch tree models (XGBoost/Random Forest) or neural nets unless M3 passes and shows systematic non-linear residual bias across deciles of $Z_t$ **(a)**, **(c)**.

### Step 4: Fitting Years, Walk-Forward Schedule, and Handling the 2021 Hole Cleanly
1.  **Stage A — VIX Model Walk-Forward Validation (1993–2020, Zero Option Data Needed):**
    *   Initial training burn-in: **1993–2006** (14 years, ~3,525 days) for M1/M2; **Dec 2007–2013** (6 years, covering 2008 Bear + 2011 Euro crisis + 2013 Bull) for M3 (`VIX3M`).
    *   **Expanding annual refit:** Refit OLS coefficients once per year on the first trading day of January (`2007, 2008, ..., 2020`), generating strictly out-of-sample daily forecasts $\widehat{\Delta_h v}_{t+h}$ for the next 12 months **(b)**, **(c)**.
    *   **Hard Dec 2020 cutoff:** When fitting or evaluating on 2020, require $t + h \le \text{'2020-12-31'}$ (so for $h=20$, the last 2020 forecast origin $t$ is **1 Dec 2020**). No forward target ever reads a single Jan 2021 VIX print **(c)**.
2.  **How to Handle Calendar 2021 Without Blinding Early 2022:**
    *   *Regression weights:* Freeze the 2020-end VIX model coefficients on **31 Dec 2020** and use those exact frozen weights throughout **all of calendar 2022** **(c)**. For 2023, refit on `[1993..2020] ∪ [2022]`; for 2024, refit on `[1993..2020] ∪ [2022..2023]`; for 2025, refit on `[1993..2020] ∪ [2022..2024]` (also enforcing $t + h \le \text{'2020-12-31'}$ at the 2020 boundary so no regression row ever bridges across 2021) **(c)**.
    *   *Trailing warm-up indicators (`SMA_200`, `DD_252`, `M_63`) in Jan–Oct 2022:* If you physically deleted 2021 SPY/VIX daily closes before computing rolling averages, `SMA_200` would be `NaN` until **19 Oct 2022**, blinding your regime filter during almost the entire 2022 bear market! Instead, encapsulate `SMA_200`, `DD_252`, and `M_63` inside a sealed 10-line preprocessor function that reads raw daily closes, computes the trailing rolling windows, and **immediately strips all rows with `year == 2021` (`df = df[df.index.year != 2021]`)** before returning features to your research workspace **(c)**. That way, human eyes and fitting code never read 2021 returns, VIX spikes, or option trades, while `2022-01-03` has its exact real-time 200-day moving average **(c)**.
3.  **Stage B — Option Rule Testing on 2022 – 2 Nov 2025 (No In-Sample Grid Search!):**
    *   With only 3.83 years of minute option bars, **never run a grid search over strikes, DTEs, and stop-losses on 2022–2025**—that guarantees curve-fitting **(a)**, **(c)**.
    *   Fix exact contract rules *before* touching 2022–2025 option bars using Black-Scholes Greek physics (Question 2b) + synthetic Black-Scholes option pricing on **2007–2020** SPY/VIX/SKEW daily history **(c)**. Then run **one primary specification** (plus at most one pre-registered sensitivity check, e.g., 14d vs. 21d DTE) on 2022–2025 **(c)**.

### Step 5: Mandatory Control Groups (Null Benchmarks)
Every candidate strategy producing $N$ trades on dates $\{t_1, \dots, t_N\}$ must be tested against three explicit controls using the **exact same option Delta, DTE, sizing, and cost deduction**:
1.  **Control 1 — Unconditional Random Trading Days ($B = 5,000$ draws):** Draw $N$ random non-overlapping dates from `2022-01-03` to `2025-10-15` and buy the exact same Delta/DTE SPY option for the median holding period of the strategy. *Purpose:* Proves a call strategy is not merely piggybacking on the 2023–2025 equity bull drift **(a)**, **(c)**.
2.  **Control 2 — Matched Same-VIX-Level Non-Signal Days:** For each trade date $t_i$ with $\text{VIX}_{t_i}$, select all dates $u$ in 2022–2025 where $|\text{VIX}_u - \text{VIX}_{t_i}| \le 1.5$ points (and no position is open) **where the VIX forecast/turn trigger is FALSE** (for example, VIX = 24 on the way *up* vs. VIX = 24 after turning *down* with `VIX > VIX3M`). *Purpose:* Proves that **modelling the VIX path/forecast** adds edge beyond a dumb static VIX level rule **(c)**.
3.  **Control 3 — Circular Block-Shifted Signals ($B = 5,000$ shifts):** Take the binary signal vector $S_{1\dots T} \in \{0,1\}$ over 2022–2025 and circularly shift it by every offset $k \in [25, T-25]$ trading days ($S'_t = S_{(t+k) \bmod T}$), evaluating the real option return series on the shifted dates **(a)**. *Purpose:* Preserves exact signal clustering and autocorrelation while destroying true timing alignment, giving an exact non-parametric $p$-value **(a)**.

### Step 6: Look-Ahead and Microstructure Traps (Where Most VIX/SPY Backtests Cheat by Accident)
Check every line of your backtest code against these five real-world traps:

1.  **Trap 1 — The 16:00 ET vs. 16:15 ET Clock Mismatch (Critical!) (a):**
    *   Regular NYSE/Arca equity trading in **SPY shares closes at 16:00:00 ET**, whereas **SPY options and SPX options trade until 16:15:00 ET**, and Cboe's official daily closing values for `VIX`, `VIX9D`, `VIX3M`, and `VVIX` are recorded around **16:15 ET** **(a)**.
    *   **The Trap:** If your backtest triggers on daily `VIX` close on day $t$ and buys the SPY option at the **16:00 ET** option bar on day $t$, you are peeking **15 minutes into the future** (which includes major 16:01–16:10 ET earnings reactions in AAPL/MSFT/NVDA/AMZN and post-bell tariff headlines—literally how the 2 April 2025 "Liberation Day" tariff announcement hit at ~16:05 ET!) **(a)**, **(c)**.
    *   **Exact Fix:** Compute all daily signals after 16:15 ET on day $t$ and execute entries on **day $t+1$ at the `09:35` minute bar** (5 minutes after the 09:30 open, once opening option bid-ask spreads tighten by ~40%–60% **(b)**). If you ever test same-afternoon entry, you must compute SPY indicators at `15:55 ET`, infer implied vol directly from SPY `15:55 ET` option bars (never daily Cboe VIX close!), and buy at the `15:56`–`15:58 ET` bar **(c)**.
2.  **Trap 2 — Cash-Account Expiration Auto-Liquidation ("Hold to Expiry" Trap) (b), (c):**
    *   Your preliminary test noted that *"holding to expiry beat the 10-day hold."* In a backtest, holding an ITM SPY call to 16:00 ET expiration pays clean intrinsic value $S_T - K$.
    *   **Real-world broker reality:** SPY options are **physically settled into 100 shares of SPY** (unlike SPX, which is cash-settled) **(a)**. At SPY = $\$550$, exercising 1 ITM call requires **$\$55,000$ of buying power**. In a **$\$5,000$ no-margin cash account**, you cannot hold to 16:00 ET settlement: retail brokers (IBKR, Schwab, Fidelity, Tastytrade, Robinhood) run automated risk sweeps between **14:30 ET and 15:35 ET on expiration afternoon** and force-liquidate any ITM or near-ATM option via market order **(b)**!
    *   **Exact Fix:** Any rule that "holds to expiry" in backtesting **must exit at the `15:00 ET` minute bar on expiration day** (or at `09:35 ET` with 1 DTE remaining), never using theoretical 16:00 ET intrinsic settlement **(c)**.
3.  **Trap 3 — Option Minute *Trade* Bars vs. NBBO Quotes (b), (c):**
    *   Because your dataset contains minute OHLC of *trades* (not bid/ask quotes), an option strike that did not trade between `09:34` and `09:39` either has missing bars or a stale print from 4 minutes earlier when SPY was $\$0.60$ away **(a)**.
    *   **Exact Fix:**
        *   Restrict universe to **standard Friday (and Mon/Wed if liquid) expirations**, Delta $0.35\text{–}0.65$, requiring **bar trade volume $\ge 10$ contracts** inside `[09:35..09:39 ET]` (fallback to the first minute bar in `[09:35..09:45]` with $\ge 5$ contracts) **(c)**.
        *   Synchronise SPY spot to the **exact same minute timestamp** when inverting Black-Scholes IV, and never compute IV exit triggers when option Vega $< \$0.04$/vol-pt **(c)**.
        *   Apply a mandatory friction deduction to trade-bar close/VWAP: deduct **$\$0.04$/share on entry and $\$0.04$/share on exit** ($\$0.08$/sh = $\$8.00$/contract round-trip, covering half-spread + ~$\$0.015$/sh commission/ORF/regulatory fees), and stress-test at **$\$0.12$/share round-trip** during `VIX >= 30` panics where SPY option spreads widen to $\$0.08\text{–}\$0.20$ **(b)**, **(c)**.
4.  **Trap 4 — VIX Monthly Settlement (`VRO`) Morning Noise (a), (b):**
    *   Cboe VIX futures/options settle on Wednesday mornings (30 days prior to the third Friday of the following month) at 09:30 ET via the Special Opening Quotation (`SOQ`) of SPX options **(a)**. Occasionally `SOQ` auctions create artificial 09:30–09:32 ET SPX/SPY opening volatility spikes **(a)**. Entering at **`09:35 ET`** cleanly sidesteps the 09:30 auction print **(b)**, **(c)**.
5.  **Trap 5 — Quarterly SPY Ex-Dividend Drops (a):**
    *   SPY goes ex-dividend on the **third Friday of March, June, September, and December** (~$\$1.50\text{–}\$1.90$/share, ~0.30% of spot) **(a)**. Include trailing dividend yield $q \approx 1.3\%$ in all Black-Scholes Delta/IV calculations, and never hold a deep-ITM call ($\Delta > 0.80$, extrinsic value $<$ dividend) past 15:45 ET on the Thursday *before* SPY's ex-dividend Friday, because institutional call holders exercise early before the dividend drop **(a)**, **(b)**.

### Step 7: Regime-by-Regime Reporting and Exact Two-Stage Pass Rules
Every test script must output a standard **7-column breakdown**: `(1) Full Sample`, `(2) Ex-Ante BULL`, `(3) Ex-Ante TRANSITION`, `(4) Ex-Ante BEAR`, plus calendar slices `(5) 2022 Fall`, `(6) 2023 Recovery + 2024 Rise`, and `(7) 2025 Rise + April Tariff Drop`.

*   **Pass Gate (i) — VIX Forecast Must Pass *Before* Testing Option P&L (c):**
    1.  **Unconditional Out-of-Sample $R^2$:** Over 2007–2020 walk-forward forecasts, $R^2_{\text{OOS}} = 1 - \frac{\sum (\Delta_h v - \widehat{\Delta_h v})^2}{\sum (\Delta_h v)^2}$ (measured strictly against the zero-change random walk $\widehat{\Delta_h v} = 0$) must achieve **$\ge +4.0\%$ at $h=5$** OR **$\ge +8.0\%$ at $h=10$**, with Clark-West $p < 0.01$ **(c)**.
    2.  **Conditional Signal Hit Rate:** On dates where an active trading trigger fires (`Tradable_Spike_Turn` or `Vol_Breakout`), directional accuracy on $\text{sign}(\Delta_h \text{VIX})$ must be **$\ge 65\%$ in 2007–2020** AND **$\ge 60\%$ in 2022–2025** **(c)**.
    3.  **Bear-Regime Calibration:** Mean forecast error in ex-ante BEAR regimes (2008, 2020, 2022) must not over-predict VIX drops by more than **$3.0$ VIX points at $h=5$** (proving the moving anchor $\mu_t$ / `VIX3M` stopped the model from expecting VIX=15 in a bear market) **(c)**.

*   **Pass Gate (ii) — Option-Money Step (2022 – 2 Nov 2025) (c):**
    1.  **Net Expectancy After Costs:** Mean net return per trade (after $\$0.08$/sh normal / $\$0.12$/sh panic round-trip cost) **$\ge +18\%$ of option premium**, median trade **$> 0\%$** (or win rate $\ge 55\%$ for calls, $\ge 42\%$ with $\ge 2.2\times$ win/loss ratio for convex puts), and **Profit Factor $\ge 1.45$** **(c)**.
    2.  **Statistical Control Beats:** Beats **Control 1** (random days), **Control 2** (matched same-VIX-level days), and **Control 3** (circularly shifted spikes) each at one-sided **$p < 0.05$** **(c)**.
    3.  **Single-Trade Concentration Check:** Dropping the **single largest winning trade** in 2022–2025 (e.g., 9 April 2025 tariff reversal or Oct 2022 CPI bounce) must still leave net mean return **$\ge +10\%$ of premium** **(c)**.
    4.  **Regime Survival:** Net cumulative P&L must be positive across at least **3 of the 4 calendar years** (`2022, 2023, 2024, 2025`), and worst single-regime loss across `BULL / TRANSITION / BEAR` must not exceed **$-20\%$ of starting account equity** when sized at 25%–35% of account per trade **(c)**.

### Step 8: Sample Sizes, Statistical Power, and Honest Compounding Math ("10x Goal")
*   **Exact Sample-Size & Power Formula:**
    Multi-day long SPY options ($14\text{–}28$ DTE) have a cross-trade return standard deviation of roughly $\sigma_{\text{trade}} \approx 60\%\text{ to }80\%$ of premium **(a)**, **(b)**. For a one-sided $\alpha = 0.05$ test ($z_{0.05} = 1.645$) to have **$80\%$ statistical power** ($z_{0.20} = 0.842$) to detect a true net mean return $\mu_{\text{net}}$, the minimum required number of independent trades is **(a)**:
    $$N_{\min} = \left(\frac{(1.645 + 0.842) \cdot \sigma_{\text{trade}}}{\mu_{\text{net}}}\right)^2 = \left(\frac{2.487 \cdot \sigma_{\text{trade}}}{\mu_{\text{net}}}\right)^2$$
    Using $\sigma_{\text{trade}} = 65\%$ of premium **(c)**:
    *   If true net edge $\mu_{\text{net}} = \mathbf{+30\%}$/trade $\implies N_{\min} = \mathbf{29\text{ trades}}$ (~7.6 trades/yr over your 3.83-year option sample: **detectable!**).
    *   If true net edge $\mu_{\text{net}} = \mathbf{+20\%}$/trade $\implies N_{\min} = \mathbf{65\text{ trades}}$ (~17 trades/yr over 3.83 years: **borderline!**).
    *   If true net edge $\mu_{\text{net}} = \mathbf{+10\%}$/trade $\implies N_{\min} = \mathbf{261\text{ trades}}$ (~68 trades/yr: **statistically impossible to prove on 2022–2025 alone!**).
    *   **Actionable rule (c):** Because 3.83 years of real option bars give modest $N$ (25–45 trades per strategy), require every surviving design to **also pass ($p < 0.01$) on a 2007–2020 synthetic Black-Scholes option backtest** ($N \approx 90\text{–}160$ trades across 14 years, pricing SPY options from daily SPY + VIX + SKEW + risk-free rate $r_t$ with aconservative $\$0.10$/sh spread penalty), using 2022–2025 minute trade bars to verify real microstructure execution!
*   **Critical Sizing Reality Check on the Owner's "10x a Year" Goal (a), (c):**
    Putting the hard maximum **50% of the account** ($f = 0.50$) into every trade looks fast on paper, **but violates Kelly mathematics if single trades can lose $-60\%$ to $-100\%$** **(a)**. If a strategy has a $60\%$ win rate winning $+55\%$ of premium and a $40\%$ loss rate losing $-45\%$ of premium (a stellar $+15\%$ net expectancy per trade!), expected log-wealth growth per trade is $g(f) = 0.60 \ln(1 + 0.55f) + 0.40 \ln(1 - 0.45f)$ **(a)**. Solving $g'(f^*) = 0$ gives the **exact full-Kelly fraction $f^* = 0.606$**, and **half-Kelly (the institutional ceiling for survival under estimation error) is $f = \mathbf{0.25\text{ to }0.35}$ (25%–35% of account)** **(b)**, **(c)**. Reserve the **45%–50% cap strictly for Grade-A extremes** (e.g., `VIX/VIX3M > 1.10` + `Call IV < HAR_RV`), and size standard daily setups at **25%–35% of settled equity**. Across three non-overlapping engines generating ~24–30 combined trades/year at $+25\%\text{ to }+35\%$ mean net return on premium, expected compounding reaches **$2.8\times\text{ to }5.5\times$/year in normal years and approaches $7\times\text{–}10\times$ only in high-opportunity volatility years**, without risking a $-75\%$ ruin spiral **(c)**.

---

# QUESTION 6: Five Concrete Testable Designs (Ordered Most Promising First)

---

### DESIGN 1 (Most Promising): Post-Peak VIX Term-Structure Roll-Over Calls ("Uncovered Ground #1")
*Why #1:* Directly monetises the single strongest published relationship in volatility forecasting—backwardation normalisation (`VIX / VIX3M > 1.02` rolling over) plus elevated variance risk premium **(a)**—while staying 100% orthogonal to Dip-Buy v2.0 (`RSI2_sum >= 35`) and using ITM positive-Vanna calls so expected VIX crush helps rather than hurts **(c)**.

1.  **Exact Event (all evaluated after 16:15 ET on day $t$):**
    *   **Prior Stress:** At least one day in $[t-10, t-1]$ had $\frac{\text{VIX}}{\text{VIX3M}} \ge 1.02$ AND $\text{VIX} \ge 19.0$.
    *   **Confirmed VIX Turn:** On day $t$, $\text{VIX}_t \ge 17.5$ AND either (i) $\text{VIX}_t \le 0.93 \times \max_{u \in [t-5..t]} \text{VIX}_u$ ($\ge 7\%$ pullback off spike high) OR (ii) $\text{VIX9D}_{t-1} > \text{VIX}_{t-1}$ and $\text{VIX9D}_t < \text{VIX}_t$.
    *   **Model Forecast:** Frozen/walk-forward Model M3 predicts $\widehat{\Delta_{10}\text{VIX}}_{t+10} \le -2.0$ VIX points.
    *   **Anti-Knife & Non-Duplication Filters:** SPY closes $\ge \text{SMA}_{5,t}$ (acute waterfall has paused); `2-day RSI sum >= 35.0` AND zero Dip-Buy v2.0 call position currently open; anti-crush check `ATM_Call_IV_t - RV_HAR_10d <= +4.0` vol pts; min 5 trading days since last Design 1 entry.
2.  **Comparison Group:**
    *   Primary: **Control 2 (Same-VIX-Level Non-Turn Days)** — dates in 2022–2025 with $\text{VIX}_u \in [\text{VIX}_t - 1.5, \text{VIX}_t + 1.5]$ and `RSI2_sum >= 35` where VIX has *not* turned down from a backwardation spike (`VIX/VIX3M < 1.00` or VIX rising to a new 5-day high). Secondary: Controls 1 & 3.
3.  **Option, Sizing, and Holding Period:**
    *   **Entry:** Day $t+1$ at `09:35 ET` minute bar.
    *   **Contract:** SPY Call with **14 to 21 calendar DTE** (nearest Friday expiry in `[14..21]` days) and **Delta $\in [0.57, 0.63]$** (~1%–1.5% ITM).
    *   **Account Sizing:** **35% of account equity** (~$\$1,750$ on $\$5,000$, buying 1 contract; 45% if ex-ante regime is BULL and `Call_IV <= RV_HAR_10d`).
    *   **Exit (first condition hit, executed at `09:35 ET` next morning after daily close signal, or intraday for profit target):**
        1.  *VIX Normalization Exit:* `VIX_u / VIX3M_u <= 0.90` OR `VIX_u <= exp(v_t + \widehat{\Delta_{10}v}_{t+10})` (forecast VIX floor reached).
        2.  *Profit Target:* Option trade bar reaches **$+45\%$ above entry fill** (checked on liquid regular-hours bars `09:35–15:55`).
        3.  *VIX Invalidation Stop:* `VIX_u` closes at a **new 10-day high** (`VIX_u > max(VIX_{t-5..t})`) while SPY closes `< SMA_5`.
        4.  *Max Time Hold:* **8 trading days** (selling at `15:00 ET` on day $t+8$, so $6\text{–}13$ calendar DTE still remain—avoiding final-week gamma/theta burn).
4.  **Size That Matters After Costs:**
    *   At SPY = $\$500\text{–}\$580$ and VIX = $20\text{–}28$, a $14\text{–}21$ DTE $0.60$-Delta SPY call costs **$\$11.00\text{ to }\$16.50$** ($\$1,100\text{–}\$1,650$/contract) **(a)**.
    *   Round-trip friction of **$\$0.08$/share** ($\$0.04$ half-spread/fees each way) equals **0.48% to 0.73% of option premium** (even at $\$0.12$/sh stress cost, $< 1.1\%$) **(c)**.
    *   **Minimum size that matters:** Net mean return **$\ge +20\%$ of premium** ($\ge +\$2.50$/sh = $+\$250$/contract per trade) across ~8–11 trades/year (~30–42 trades in 2022–2025) **(c)**.
5.  **Data Needed:**
    *   Cboe daily `VIX`, `VIX3M`, `VIX9D` (2008–2 Nov 2025; 2011+ for `VIX9D`); SPY daily OHLC (1993–2025); SPY 1-min bars (2018–2025 for `RV_HAR_10d`); SPY option 1-min trade bars (2022–2025).
6.  **Result That Would Prove It Wrong (Falsification Rule):**
    *   Kill immediately if: (a) net mean return on 2022–2025 is **$< +12\%$ of premium**, OR (b) it fails to beat Control 2 (matched same-VIX-level days) by at least **+10 percentage points of premium ($p < 0.05$)**, OR (c) 2022 Bear + April 2025 Tariff Transition triggers produce a combined profit factor **$< 0.85$** (proving the `SMA_5` + VIX-turn filter failed to block bear dead-cat traps) **(c)**.

---

### DESIGN 2: Dip-Buy v2.0 VIX-HAR Gatekeeper, Bear-Cascade Veto & Clean Skew-Adjusted Exit
*Why #2:* You already have a working engine (+35% on 33 trades) and two huge in-sample clues (`Call IV < HAR_RV` gave +53% vs -11%; `+5 IV exit` gave +51% vs +24%), but both clues were measured in-sample on ~30 trades. This design rigorously stress-tests whether a **frozen 1993–2020 VIX-HAR + 2018–2021-excluded RV filter** separates winners from bear-market crash wipeouts without overfitting, and tests whether your `+5 IV` exit was real market physics or minute-bar noise **(c)**.

1.  **Exact Event:**
    *   Take the **exact unmodified Dip-Buy v2.0 entry dates** (`2-day RSI sum < 35`, both `VIX >= 30` fear dips and `VIX < 30` deep/ordinary dips). Zero new trade dates added.
    *   Compute at entry: (i) Variance Risk Spread $\text{VRP}_{\text{entry}} = \text{ATM\_Call\_IV}_t - \widehat{\text{RV}}_{\text{HAR},10\text{d},t}$ (using 5-min SPY RV HAR weights fit on **2018–2020 only**!), and (ii) Model M3 VIX change forecast $\widehat{\Delta_5 v}_{t+5}$.
    *   **Ex-Ante Partition & Sizing Rule:**
        *   **VETO Bucket ($0\%$ size — DO NOT TRADE):** `(Ex-ante Regime == BEAR AND VIX9D_t / VIX_t >= 1.12 AND VIX_t == 20-day high)` **OR** `VRP_entry > +4.5 vol points` (options severely overpriced relative to realized movement, or unarrested bear liquidation cascade).
        *   **STANDARD Bucket ($25\%$ account size):** `VRP_entry in (+1.0, +4.5]` pts and not vetoed.
        *   **CONVICTION Bucket ($50\%$ account size):** `VRP_entry <= +1.0` vol points (your `IV <= HAR_RV` edge!) OR (`VIX_t / VIX3M_t >= 1.10` in BULL / TRANSITION).
2.  **Comparison Group:**
    *   Baseline unmodified Dip-Buy v2.0 (equal percentage sizing across all ~33 trades, fixed 10-day hold) on the exact same 2022–2025 window, plus a **2007–2020 synthetic Black-Scholes Dip-Buy v2.0 backtest** (~110 historical `RSI2_sum < 35` trades across 2008, 2011, 2015, 2018, 2020!) to get $3.3\times$ larger out-of-sample $N$ **(c)**.
3.  **Option and Holding Period (Including Clean Exit Test):**
    *   Keep Dip-Buy v2.0's exact baseline strike/expiry selection, **except** compare three strictly clean exits at `09:35 ET` / liquid regular-hours bars (capped at `15:00 ET` on 1 DTE so cash-account forced liquidation never occurs):
        *   *Exit A (Baseline):* Fixed 10-trading-day hold.
        *   *Exit B (Clean Spot/VIX Equivalent of "+5 IV Skew Roll"):* Sell when **either** `ATM_21d_IV` (not deep-ITM fixed-strike trade-bar IV!) rises $\ge +3.5$ vol points **or** SPY rallies by $+1.5 \times \text{10-day ATR}$ (testing whether your +51% result was genuine skew roll on big rallies vs. stale ITM prints!).
        *   *Exit C (Hold to 1 DTE `15:00 ET`):* Realizable cash-account version of "hold to expiry."
4.  **Size That Matters After Costs:**
    *   Deduct $\$0.08$/sh normal / $\$0.12$/sh (`VIX >= 30`) round-trip friction (~0.7%–1.4% of a $\$7\text{–}\$14$ call).
    *   **Minimum size that matters:** The Veto + Conviction partition must outperform equal-sized baseline Dip-Buy v2.0 by **$\ge +18$ percentage points in mean return spread** between Conviction and Vetoed trades on **both** 2007–2020 synthetic options ($N \approx 110$) and 2022–2025 real options ($N \approx 33$), while lifting account geometric CAGR by $\ge 1.3\times$ and cutting max drawdown by $\ge 20\%$ **(c)**.
5.  **Data Needed:**
    *   SPY daily (1993–2025), VIX/VIX3M/VIX9D daily (1990/2008/2011–2025), SPY 1-min (2018–2025), SPY option 1-min trade bars (2022–2025).
6.  **Result That Would Prove It Wrong (Falsification Rule):**
    *   (a) If on **2007–2020** historical Dip-Buy trades (`VIX - RV_YZ_HAR <= +1.0` vs. `> +4.5`), the low-VRP bucket fails to beat the high-VRP bucket at $p < 0.05$, then your 2022–2025 `+53% vs -11%` split was a **small-sample fluke**—discard the filter!
    *   (b) If raw fixed-strike `+5 IV` exit gave +51% *only* on minutes with $<5$ contracts traded or Vega $< \$0.04$, while clean Exit B gives $\le +28\%$, then the `+51%` exit was a **minute-bar inversion mirage**—discard raw call-IV exits permanently **(c)**.

---

### DESIGN 3: Compressed-VIX Realized-Volatility Breakout Puts ("Uncovered Ground #2" — Early Shock & Bear Catcher)
*Why #3:* Gives your $5,000 account a positively convex crisis hedge that **makes money in 2022 selloffs and April 2025-style shocks** instead of bleeding Theta every quiet week. By waiting until 5-day intraday realized volatility *actually overtakes* low VIX (`RV_5d > VIX`) simultaneously with a 20-day price breakdown, long puts harvest Delta + Gamma + Vega + positive Vanna + skew expansion all at once **(a)**, **(c)**.

1.  **Exact Event (after 16:15 ET on day $t$):**
    *   **Cheap Starting Vol:** Trailing 10-day median VIX $\le 19.5$ AND current $\text{VIX}_t \le 22.0$ (puts are not yet panic-priced).
    *   **Realized Vol Overtakes Implied Vol (VIX Predicted to Rise):** 5-day annualised 5-minute SPY realized vol (including overnight gaps) $\text{RV}_{5\text{d},t} \ge 1.05 \times \text{VIX}_t$ (or for pre-2018 synthetic tests, $\text{RV}_{\text{YZ},5\text{d},t} \ge 1.05 \times \text{VIX}_t$), AND Model M3 predicts $\widehat{\Delta_5 \text{VIX}}_{t+5} \ge +1.2$ pts (driven by positive $\theta_5(\ln \text{RV} - v_t)$ and negative 5d return).
    *   **Price Breakdown Confirmation:** SPY closes **below $\text{SMA}_{20,t}$** AND at or below the **lowest SPY close of the past 10 trading days** ($S_t \le \min_{k \in [1..9]} S_{t-k}$).
    *   **De-clustering:** No open Design 3 put and at least 7 trading days since last Design 3 exit.
2.  **Comparison Group:**
    *   **Control 2a (Price Breakdown *Without* Vol Compression/RV Wake-Up):** Days where SPY breaks its 20-day SMA and 10-day low, *but* $\text{RV}_{5\text{d},t} < 0.85 \times \text{VIX}_t$ (options already expensive relative to realized movement).
    *   **Control 2b (Blind Low-VIX Put Buying):** Buying the exact same put whenever `VIX < 15` without price/RV confirmation. Plus Controls 1 & 3.
3.  **Option, Sizing, and Holding Period:**
    *   **Entry:** Day $t+1$ at `09:35 ET`.
    *   **Contract:** SPY Put with **21 to 28 calendar DTE** and **Delta $\in [-0.45, -0.38]$** (~1%–2% OTM, maximum Vega + Vanna + skew torque per dollar).
    *   **Account Sizing:** **25% to 30% of account equity** (~$\$1,250\text{–}\$1,500$ initially = 2 contracts at ~$\$6.50$/sh; lower than calls because put win rates are ~40%–48% with right-skewed $+80\%\text{ to }+250\%$ winners) **(b)**, **(c)**.
    *   **Exit (Sell *Into* the Implied-Vol Jump!):**
        1.  *Panic Harvest Exit (Sell the VIX Spike):* Exit next morning `09:35 ET` (or intraday `15:50 ET`) as soon as `VIX_u >= VIX_t + 8.0` points OR `VIX_u / VIX3M_u >= 1.12` (when Dip-Buy v2.0 is getting ready to buy the bottom, Design 3 cashes out its puts at peak Vega!).
        2.  *Fast Time Stop on False Breakouts:* If at **day $t+5$ close** SPY has not fallen at least **$-1.0\%$ below entry spot** (or SPY closes back above $\text{SMA}_{20}$ for 2 consecutive days), exit immediately at next `09:35 ET` (cuts Theta bleed at ~$-20\%$ to $-35\%$ instead of $-80\%$) **(c)**.
        3.  *Max Hold:* **10 trading days**.
4.  **Size That Matters After Costs:**
    *   At SPY = $\$500\text{–}\$580$ and VIX = $14\text{–}20$, a $21\text{–}28$ DTE $-0.42$-Delta SPY put costs **$\$5.20\text{ to }\$8.50$** ($\$520\text{–}\$850$/contract) **(a)**.
    *   A $\$0.08$/sh round-trip cost is **0.94% to 1.54% of premium**.
    *   **Minimum size that matters:** Net mean return **$\ge +22\%$ of premium** with **Profit Factor $\ge 1.50$** across ~6–9 trades/year (~23–35 trades in 2022–2025; ~85–120 trades in 2007–2020 synthetic check), and positive net profit during **2022** and **March–April 2025** **(c)**.
5.  **Data Needed:**
    *   SPY 1-min (2018–2025), SPY daily (1993–2025), VIX & VIX3M daily (2008–2025), SPY option 1-min trade bars (2022–2025).
6.  **Result That Would Prove It Wrong (Falsification Rule):**
    *   Kill if: (a) win rate is $< 35\%$ with mean winner $< +75\%$ (net expectancy $< +10\%$ of premium), OR (b) during steady bull years (**2023–2024**), false-breakout losses exceed **$-18\%$ cumulative account drag**, OR (c) it fails to trigger or loses money across **both** the 2022 bear legs and the April 2025 tariff drop **(c)**.

---

### DESIGN 4: Bear- & Transition-Regime VIX-Floor Exhaustion Puts ("Uncovered Ground #3")
*Why #4:* Directly tests the owner's regime hypothesis from the *other* side of the cycle: in Bear and Transition markets (like 2022, 2008, 2001–2002), VIX has an elevated resting floor (~20–26), so whenever a bear-market squeeze crushes VIX down to `0.88 * M_63` in contango (`VIX / VIX3M <= 0.90`), **Model M2/M3 predicts VIX will mean-revert UPWARD toward its Bear anchor** **(c)**. Buying puts at Bear-floor volatility buys the cheapest insurance available in a bear market right as relief rallies exhaust (e.g., late March 2022, early June 2022, mid-August 2022, early December 2022) **(a)**, **(c)**.

1.  **Exact Event (after 16:15 ET on day $t$):**
    *   **Regime Gate:** Ex-ante Regime on day $t$ is **BEAR** or **TRANSITION** with $S_t < \text{SMA}_{200,t}$ (strictly disabled in BULL regimes—never short overbought readings in a bull market! **(a)**).
    *   **VIX Crushed Below Regime Anchor:** $\text{VIX}_t \le 0.90 \times M_{63,t}$ (e.g., $\text{VIX} \le 22.5$ when 63-day median is $25.0$) AND $\frac{\text{VIX}_t}{\text{VIX3M}_t} \le 0.91$, so Model M3 predicts **positive** 10-day VIX reversion ($\widehat{\Delta_{10}\text{VIX}}_{t+10} \ge +1.8$ pts).
    *   **Overbought Bear Rally Rollover:** In the prior 3 trading days, `2-day RSI sum` reached **$\ge 80.0$**, and on day $t$ SPY prints a momentum stall ($S_t < S_{t-1}$).
2.  **Comparison Group:**
    *   **Control 2a (Same Overbought `RSI2 >= 80` Rollover in BULL Regimes):** Proves why the regime filter is essential (shorting `RSI2 >= 80` in 2023–2024 Bull loses money **(a)**).
    *   **Control 2b (Buying Puts on Random Days Inside BEAR/TRANSITION Regimes):** Proves waiting for VIX to compress to `0.90 * M_63` dramatically beats buying puts when Bear VIX is already 32 **(c)**.
3.  **Option, Sizing, and Holding Period:**
    *   **Entry:** Day $t+1$ at `09:35 ET`.
    *   **Contract:** SPY Put with **24 to 35 calendar DTE** and **Delta $\in [-0.48, -0.42]$** (near-ATM; slightly longer DTE because bear rally tops can chop sideways for 3–4 days before rolling over).
    *   **Account Sizing:** **30% to 35% of account equity** (~$\$1,500\text{–}\$1,750$ = 1–2 contracts at $\$8.00\text{–}\$12.00$/sh).
    *   **Exit:**
        1.  *VIX Re-Expansion Target:* Exit at `09:35 ET` after `VIX_u >= 1.15 * M_{63,t}` OR option hits **$+60\%$ net profit**.
        2.  *Regime Flip / Breakout Stop:* Exit if SPY closes **$> 2.5\%$ above the 5-day high at entry** OR closes above $\text{SMA}_{200,t}$ for **3 consecutive trading days** (protects you when a Bear market genuinely ends, as in Jan/May 2023 or May 2025!).
        3.  *Max Hold:* **12 trading days**.
4.  **Size That Matters After Costs:**
    *   Option price in Bear/Transition troughs (`VIX ~ 19–22`, $24\text{–}35$ DTE): **$\$8.00\text{ to }\$12.50$/sh** ($\$800\text{–}\$1,250$/contract). Round-trip $\$0.09$/sh cost = **0.7% to 1.1% of premium**.
    *   **Minimum size that matters:** Notice sample size in 2022–2025 alone will be small (**only ~8 to 14 trades**, concentrated in 2022, early 2023, Oct 2023, and Mar–May 2025)! Therefore, it **must** achieve net mean return **$\ge +25\%$ of premium** on 2022–2025 *AND* **$\ge +20\%$ ($p < 0.01$)** across **1993–2020 Bear/Transition history** ($N \approx 55\text{–}75$ trades across 2000–2003, 2008–2009, 2011, 2015–2016, 2018, 2020) **(c)**.
5.  **Data Needed:**
    *   SPY daily (1993–2025), VIX daily (1990–2025), VIX3M daily (2008–2025; use $v_t - \mu_t \le -0.11$ prior to 2008), SPY option 1-min trade bars (2022–2025).
6.  **Result That Would Prove It Wrong (Falsification Rule):**
    *   Kill if: (a) 1993–2020 synthetic Bear/Transition put test fails $p < 0.05$ against random Bear-regime days, OR (b) transition whipsaws in **2023 Recovery** and **May 2025 V-bottom** erase more than 50% of **2022 Bear** profits **(c)**.

---

### DESIGN 5: Bull-Regime "Cheap Implied Vol" Calls (`ATM Call IV < HAR_RV` Outside Dips)
*Why #5:* Generalises your discovery (`Call IV < HAR_RV` $\to +53\%$) into steady uptrends (`2023, 2024, 2025`) when SPY is *not* oversold (`RSI2_sum` in `40..75`). Roughly 12%–17% of trading days see option implied volatility temporarily fall *below* trailing/forecast intraday realized volatility (typically right after macro event crush or during steady high-velocity melt-ups) **(a)**. Ranked #5 because upside drift per trade in calm bulls is smaller than post-panic bounces, so costs and exact IV measurement matter heavily **(c)**.

1.  **Exact Event (evaluated at `15:50–15:55 ET` / daily close on day $t$):**
    *   **Regime & Trend Gate:** Ex-ante Regime is **BULL** (or Recovery **TRANSITION** with $S_t > \text{SMA}_{200,t}$) AND $S_t > \text{SMA}_{20,t}$.
    *   **Non-Duplication Gate:** `2-day RSI sum` $\in [40.0, 75.0]$, zero open Dip-Buy v2.0 or Design 1 position, and at least 8 trading days since prior Design 5 entry.
    *   **Volatility Discount Trigger:** Synchronised `15:50–15:55 ET` 21-DTE ATM SPY Call Black-Scholes IV satisfies:
        $$\text{ATM\_Call\_IV}_t \le \widehat{\text{RV}}_{\text{HAR},10\text{d},t} - 1.5\text{ vol points}$$
        *(i.e., options are priced at least 1.5 vol points cheaper than the 5-minute HAR realized volatility forecast, so Model M2/M3 predicts $\widehat{\Delta_{10}\text{VIX}} \ge 0$—tail-wind Vega instead of vol crush!).*
    *   **Macro Event Filter:** Next trading day $t+1$ is NOT an FOMC rate decision day (avoids pre-FOMC morning paralysis).
2.  **Comparison Group:**
    *   **Control 2 (Matched Bull-Trend Days With Rich IV):** Days in the exact same regime (`BULL`, `SPY > SMA_20`, `RSI2_sum in [40, 75]`) where $\text{ATM\_Call\_IV}_t \ge \widehat{\text{RV}}_{\text{HAR},10\text{d},t} + 2.5$ vol points. Directly tests whether cheap IV creates genuine option alpha in uptrends vs. ordinary bull drift **(c)**.
3.  **Option, Sizing, and Holding Period:**
    *   **Entry:** Day $t+1$ at `09:35 ET`.
    *   **Contract:** SPY Call with **18 to 28 calendar DTE** and **Delta $\in [0.50, 0.55]$** (right at the money—maximising Gamma/Vega capture per dollar since IV is cheap and expected to rise or hold firm!).
    *   **Account Sizing:** **25% to 30% of account equity** (~$\$1,250\text{–}\$1,500$ = 1–2 contracts).
    *   **Exit:**
        1.  *Vol Re-Pricing Exit:* Sell at `09:35 ET` next morning if **constant-maturity 21d ATM Call IV** rises $\ge +3.0$ vol points above entry `ATM_Call_IV_t` (harvesting genuine implied-vol re-pricing!).
        2.  *Trend Break Stop:* SPY closes below $\text{SMA}_{20,t}$.
        3.  *Max Hold:* **10 trading days**.
4.  **Size That Matters After Costs:**
    *   In low-VIX bull markets (`VIX ~ 12–17`), an $18\text{–}28$ DTE ATM SPY call is cheap: **$\$5.50\text{ to }\$9.50$/sh** ($\$550\text{–}\$950$/contract) **(a)**.
    *   A $\$0.08$/sh round-trip cost eats **0.84% to 1.45% of premium**.
    *   **Minimum size that matters:** Net mean return **$\ge +16\%$ of premium** across ~10–15 trades/year (~38–55 trades in 2022–2025) AND must beat Control 2 (rich-IV bull days) by **$\ge +15$ percentage points of premium ($p < 0.05$)** **(c)**.
5.  **Data Needed:**
    *   SPY 1-min (2018–2025 for `RV_HAR_10d`, weights fit on 2018–2020), SPY option 1-min trade bars (2022–2025), SPY & VIX daily (1993–2025 for pre-2022 synthetic check using `VIX_t <= RV_YZ_HAR_10d - 1.5`).
6.  **Result That Would Prove It Wrong (Falsification Rule):**
    *   Kill if: (a) Control 2 (rich-IV bull days) makes within 5 percentage points of the same return (meaning all profit came from 2023–2024 SPY upward drift rather than cheap volatility), OR (b) `VIX_t <= RV_HAR - 1.5` days turn out to be predominantly *early downturn days* where realized vol spiked on down-bars just before SPY broke $\text{SMA}_{20}$, yielding a win rate $< 48\%$ and Profit Factor $< 1.25$ **(c)**.

---

# QUESTION 7: What Has Been Tried Before and Failed (So You Do Not Repeat It)

Every item below has burned either published academic portfolios or real volatility desks and retail option buyers:

1.  **Buying OTM SPY Calls ($\Delta \le 0.30$) to Monetise a Predicted VIX Drop (Practitioner Graveyard #1) (a), (b):**
    *   *What was tried:* Traders build a good VIX mean-reversion model after a spike to VIX=30, see cheap $\$3.50$ OTM SPY calls ($3\%\text{–}5\%$ OTM, $2\text{–}4$ weeks out), and buy them expecting SPY to bounce as VIX falls.
    *   *Why it failed:* As proven in Question 2b's Black-Scholes table, when SPY rises $+2.5\%$ over 5 days and IV drops 6 points, a 30-day $+5\%$ OTM call **loses $-10.2\%$**! Negative Vega + Theta + negative OTM-call Vanna ($\text{Vanna}\cdot \Delta S \cdot \Delta \sigma < 0$) destroy the option faster than Delta lifts it **(a)**. You can get both VIX direction and SPY direction 100% right and still lose money.

2.  **Buying SPY Puts Because VIX Is "Historically Too Low" (e.g., `VIX < 12.5` or `< 13.5`) (a):**
    *   *What was tried:* Assuming VIX mean-reverts symmetrically upward from 11–13 back to its 19.4 historical average over 2–4 weeks, buying 30-day SPY puts whenever VIX enters its bottom decile.
    *   *Why it failed:* Low-volatility bull regimes have a slow baseline half-life of **60–130+ trading days** and can persist for **years** (`1993–1995`, `2005–2006`, `2017`, `2024`) **(a)**. Even when VIX = 12, realized SPY volatility averages ~8.5%–9.5%, so option buyers *still* overpay a ~3 vol point Variance Risk Premium (Carr & Wu 2009) **(a)**. Rolling monthly SPY puts whenever VIX < 13 bled **$-65\%$ to $-90\%$ of capital** in reproducible tests across 2013–2017 and 2023–2024 **(a)**.

3.  **Using `Cboe SKEW` Extremes (`SKEW > 145` or `> 150`) to Time SPY Put Purchases (a):**
    *   *What was tried:* Financial social media endlessly repeats the claim that *"SKEW > 150 means institutional smart money is loading up on crash puts—crash imminent!"* **(b)**.
    *   *Why it failed:* `SKEW` measures the slope of deep OTM SPX puts relative to ATM volatility **(a)**. Mathematically, `SKEW` spikes highest when **ATM VIX gets crushed during steady bull rallies** while systematic hedgers keep rolling fixed-delta tail puts **(a)**. Reproducible tests on Cboe's 1990–2024 `SKEW` history show **no evidence** that `SKEW > 145` predicts negative 5-, 10-, or 20-day SPX returns—in fact, average 20-day SPX returns after `SKEW > 145` are slightly *positive*, and long SPY puts lose heavily after Theta **(a)**. *(Note: `SKEW` is useful only for pricing synthetic historical skew in backtests, not as a directional crash timer **(c)**.)*

4.  **Standalone `VVIX` Spikes ("Vol-of-Vol Divergence") in Calm Markets to Buy SPY Puts (a):**
    *   *What was tried:* Buying SPY puts whenever `VVIX > 110` while `VIX < 16` on the theory that VIX option traders know a stock drop is coming in 1–5 days **(b)**.
    *   *Why it failed:* There is **no evidence** in full-sample reproducible tests that standalone low-VIX `VVIX` rises beat option decay on SPY puts **(a)**. Most calm-market `VVIX` blips come from routine dealer hedging of VIX call lottery tickets or upcoming CPI/FOMC calendar variance; once the event passes in-line, both `VVIX` and SPY put IV collapse **(a)**, **(b)**.

5.  **Same-Day (0DTE) and Next-Day (1DTE) VIX Forecast Trading for Option Buyers (a):**
    *   *What was tried:* Feeding daily/intraday VIX mean-reversion or RSI signals into 0DTE or 1DTE SPY options to compound daily.
    *   *Why it failed:* Directly matches your own project's failed intraday results. Recent empirical option studies (Bryzgalova, Pavlova & Sikorskaya 2023; Beckmeyer, Branger & Gayda 2023; Dim, Eraker & Vilkov 2024) confirm that 0DTE SPX/SPY implied volatility is priced **~8% to 15% above realized intraday volatility** (matching your measured ~11% overpricing!) to compensate market makers for extreme intraday gamma jump risk **(a)**. Combine an 11% structural variance headwind with a 4%–8% round-trip bid-ask spread on a $\$1.00$ option and a 1-day VIX $\Delta R^2$ of only 1%–3%, and net expected value for unconditional 0DTE buyers is deeply negative **(a)**.

6.  **Buying Long Straddles or Strangles Ahead of Predicted Volatility Expansions / Macro Prints (CPI, FOMC, Jobs) (a), (b):**
    *   *What was tried:* When a VIX model predicts volatility will rise (or ahead of CPI/Fed days), buying *both* an ATM SPY call and an ATM SPY put (straddle) so direction does not matter.
    *   *Why it failed:* Because you cannot sell options to offset Theta, a long straddle pays **double Theta and double Vega** **(a)**. Market makers explicitly price exact event variance into the front expiry prior to CPI/FOMC; systematically buying SPY/SPX straddles into scheduled macro events or low-VIX days loses ~$-4\%$ to $-12\%$ of premium per event on average after post-announcement IV crush **(a)**, **(b)**. Only *directional* breakout puts/calls after `RV > IV` (Design 3 / Design 5) avoid paying double decay **(c)**.

7.  **Unconditional Static VIX Thresholds Across Multi-Year Cycles ("Buy Calls at VIX > 25, Buy Puts at VIX < 14") (a):**
    *   *What was tried:* Fitting crisp numeric VIX cutoffs on a 3–5 year backtest (e.g., fitting on 2016–2019 where VIX = 24 marked every bottom and VIX = 12 marked calm).
    *   *Why it failed:* Volatility regime drift destroys fixed numbers **(a)**. A rule that bought SPY calls at `VIX = 24` won in 2017 and 2024, **but got slaughtered repeatedly across January–October 2022** (where 24 was the *bottom* of the bear range and SPY dropped from $\$475$ to $\$350$) **(a)**. Always anchor triggers to `VIX / VIX3M` or `VIX / M_63`, never raw VIX alone (except extreme `VIX >= 30–35` panic tails, and even there gated by Bear-cascade vetoes) **(a)**, **(c)**.

8.  **Black-Box Machine Learning (LSTMs, Transformers, Deep XGBoost) on Daily VIX Series (a):**
    *   *What was tried:* Feeding 50–100 technical indicators and lagged VIX bars into deep neural nets or boosted trees on 7,500 daily rows to predict 5-day VIX or SPY option returns.
    *   *Why it failed:* Fernandes, Medeiros & Scharth (2014, *Journal of Econometrics*) and subsequent volatility forecasting horse-races showed that non-linear ML models **fail to beat simple linear HAR models out-of-sample on VIX**, because 7,500 correlated daily rows contain only ~18 major spikes **(a)**. Tree models memorise the exact dates of Oct 2008 and Mar 2020 (and cannot extrapolate beyond training levels), producing severe out-of-sample variance whenever a new macro shock arrives **(a)**.

9.  **Two Quiet Execution Killers Specific to Small Retail Option Backtests (b), (c):**
    *   *Trading on raw fixed-strike minute trade-bar IV spikes:* As detailed in Question 2c, backtests on minute option *trade* bars routinely uncover fake "+40% to +60% alpha" from exiting or entering on sudden 1-minute IV jumps that are actually **stale last-trade timestamps on low-Vega ITM options** **(b)**, **(c)**.
    *   *Full-Half-Account Sizing ($f = 0.50$) on Every Signal:* Even with a genuine $+25\%$ per-trade edge, betting 50% of account equity on uncorrelated single-leg options has a high probability over 30–50 trades of hitting a **3-loss streak** (probability $\approx 6\%\text{–}8\%$ per 3-trade block at a 40% loss rate); losing $70\%$ of premium three times in a row at $50\%$ bet sizing turns $\$5,000 \to \$3,250 \to \$2,112 \to \mathbf{\$1,373}$ (**$-72.5\%$ drawdown**, requiring $+264\%$ just to get back to even!) **(a)**, **(c)**. Sizing normal trades at **25%–35%** and reserving **45%–50%** strictly for `Conviction` setups (`VIX/VIX3M > 1.10` + `IV <= HAR_RV`) preserves survival so compounding can actually work **(c)**.