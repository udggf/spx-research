### Epistemic Key Used Throughout This Document
Every substantive claim is tagged with its exact basis:
*   **(a) measured**: Directly observed in your v3 run, your supporting studies, or your dataset inventory.
*   **(b) practitioner convention**: Established market-microstructure facts, US cash-account settlement rules, option mechanics, or standard quantitative research hygiene.
*   **(c) your inference**: Analytical deductions, mathematical consequences, or design hypotheses drawn from (a) and (b) that must be tested in v4.

---

# 1. Honest Diagnosis: Why v3 Failed and What the Diagnostics Prove

v3 did not fail because of a coding bug or bad luck in one regime; it failed because **seven compounding structural flaws** pushed a zero-edge underlying trigger deep underwater once option pricing and execution friction were applied **(c) your inference**. Here is the component-by-component post-mortem.

### 1.1 The Learner Did Not Fail—It Correctly Refused to Trade
*   The monthly-refit depth-2 tree stood aside on 1,750 of 1,764 setups (99.2%), taking only 14 trades in early 2023 at -23% of premium per trade **(a) measured**.
*   Across all 1,764 setups (2022–2025), unconditional SPY expectancy was 0.00 R, and unconditional net option expectancy was -1.6% at optimistic fills and -14.0% at pessimistic fills **(a) measured**. Realistic fills lie roughly one-third of the way from optimistic toward pessimistic, putting the true unconditional mean near **-5.5% to -6.5% per trade** **(c) your inference)**.
*   When a regularized decision tree is asked to predict net option return on a stream whose true mean is -6% and whose features carry near-zero predictive power at a 20-minute horizon, almost every leaf mean will sit below zero **(c) your inference**. Standing aside 99.2% of the time proves your out-of-sample discipline worked: the learner refused to gamble on negative expectancy. The 14 trades taken in early 2023 happened right after 2022—the best underlying year in the sample (+0.07 R **(a) measured**)—where one leaf briefly drifted slightly above zero due to small-sample variance and then mean-reverted **(c) your inference**.
*   However, feeding **22 inputs** (including 5 stacked pretrained model outputs) into a monthly-refit tree over ~35–40 setups per month (~440 setups/year) starved the tree of degrees of freedom and inflated split-selection noise **(c) your inference)**.

### 1.2 The Trigger & Confirmation Lag Consumed the Move
*   v3 required a touch of a level, a candle closing back with a wick $\ge 40\%$ of range, **and** a second confirmation candle closing in the trade’s direction with body $\ge 50\%$ of range **(a) measured**.
*   On 1-minute and 5-minute SPY bars, short-horizon order flow is strongly mean-reverting **(b) practitioner convention)**. Waiting for two consecutive candles (a big rejection wick *plus* a strong directional body) means you buy *after* the immediate bounce has already happened, paying up for delta and short-term implied volatility right as micro-mean-reversion pushes back against your confirmation bar **(c) your inference)**.
*   Worse, your 2018–2020 scorecard showed that a higher-timeframe rejection wick on the trade’s side leaned the **wrong way** (-0.13 R, $t = -3.0$) **(a) measured**. In modern SPY microstructure, prominent rejection wicks do not act as walls; they mark pools of resting retail stops that price routinely comes back to sweep before making a real move **(b) practitioner convention / (c) your inference)**. Placing your stop 3 cents past that wick tip **(a) measured** put your exit directly inside the highest-probability stop-run zone **(c) your inference)**.

### 1.3 What the Fake-Level, Open-Module, and Week-Level Numbers Tell Us
1.  **Fake Levels (+0.08 R, +0.6% optimistic) Beat Real Levels (0.00 R, -1.6% optimistic) (a) measured**:
    *   Most of v3’s 1,764 triggers came from high-frequency intraday levels: $5 round numbers, opening range highs/lows, and prior-day highs/lows **(c) your inference)** (since weekly and 2-day levels accounted for only 13–35 setups each **(a) measured**).
    *   $5 SPY strikes are heavy dealer gamma-pinning zones where market makers hedge both sides, creating two-way chop **(b) practitioner convention)**. Prior-day and opening-range highs/lows are the single most watched levels on retail and algorithmic screens, attracting stop-hunts and false reversals **(b) practitioner convention)**.
    *   Conversely, when SPY prints a sharp 40% wick + 50% body reversal at a *fake* level (shifted $0.4 \times$ 20-day average range **(a) measured**) in the middle of nowhere, no stop-hunt or gamma pin caused it—meaning it occasionally reflected genuine uncrowded order-flow exhaustion **(c) your inference)**. **Conclusion**: Common intraday levels ($5 strikes, ORB, 1-day H/L) have zero or negative reversal edge for tight-stop scalps **(a) measured / (c) your inference)**.
2.  **Week and 2-Day Levels (+0.22 R to +0.36 R on N = 13–35 each) (a) measured**:
    *   Multi-day extremes represent institutional portfolio rebalancing and multi-day dealer delta shifts rather than 1-minute stop-sweeps **(b) practitioner convention)**.
    *   With $N = 13\text{--}35$, the standard error of the mean (assuming ~1.1 R trade standard deviation) is roughly $0.19\text{ to }0.30\text{ R}$, yielding $t$-statistics around $1.1\text{ to }1.8$ **(c) your inference)**. That is **suggestive, not yet statistically proven**, and the sample was artificially choked down to 13–35 only because v3 hardcoded the $\ge 40\%$ wick + $\ge 50\%$ body filter **(c) your inference)**. Removing hardcoded candle cutoffs at 2-day and weekly levels is one of your strongest genuine leads for v4 **(c) your inference)**.
3.  **Open Module (-0.24 R) vs. Day Module (+0.02 R) (a) measured**:
    *   Fading 1-minute candles between 09:32 and 09:40 produced a catastrophic -0.24 R on SPY **(a) measured**, before even counting option costs.
    *   Between 09:30 and 09:40, overnight imbalances, basket arbitrage, and macro flows execute directional price discovery **(b) practitioner convention)**. Stepping in front of a 09:32–09:40 move on a 1-minute wick fades genuine institutional flow while paying peak opening implied volatility and wide bid-ask spreads that rapidly crush by 09:45 **(b) practitioner convention / (c) your inference)**.
    *   Notice this does **not** falsify the owner’s personal belief that his edge is in the first 5 minutes **(c) your inference)**. v3 tested *1-minute level-fade scalps* at 09:32–09:40. An opening edge in discretionary trading usually comes either from **waiting for the 09:30–09:35 5-minute bar to finish** and trading the break/trend, or **waiting for the opening 5-minute breakout to fail** (a "failed call" trap between 09:35 and 10:05) and riding the reversal across the morning session **(b) practitioner convention / (c) your inference)**.

### 1.4 Holding Period, Exits, Option Instrument, and Execution Costs
*   **Capping Option Convexity (1.5 R target, 20-minute time stop) (a) measured**: Buying options means paying upfront for convexity (unlimited upside, capped downside) via theta decay and the Volatility Risk Premium (VRP) **(b) practitioner convention)**. In your earlier study, SPY options traded **~11% above the realized hourly move at every hour of the day**, and even the top decile of a dedicated model only reached **0.97–0.98 of the option price** **(a) measured**. When you cap winners at 1.5 R inside 20 minutes, you throw away the right-tail multi-R trend moves that pay for that 11% structural VRP surcharge **(c) your inference)**. Notably, your 33-trade dip-buy study showed that **holding to expiry** improved payoffs **(a) measured**—for the exact same convexity reason **(c) your inference)**.
*   **Theta + Friction Mathematics on 0DTE ATM**:
    *   At 0.00 R on SPY, optimistic option fills still lost **-1.6%** **(a) measured**. That 1.6% loss over $\le 20$ minutes is pure 0DTE ATM theta bleed and gamma/vega drag **(c) your inference)**.
    *   The median gap between optimistic (minute open) and pessimistic (minute high/low) was **10.6% of the $1.45 median premium (~$0.154 per share)** **(a) measured**. Because you hold trade bars (no quotes) **(a) measured**, that 10.6% mixes true bid-ask bounce (~$0.02–$0.04 round-trip on SPY ATM **(b) practitioner convention**) with 1-minute intra-bar SPY movement (~$0.25 SPY range $\times 0.50\ \Delta = \$0.125$) **(c) your inference)**.
    *   Even if realistic execution captures two-thirds of the bar toward open (roughly 3.5% round-trip slippage + $1.30 round-trip commissions/fees on a $145 contract $\approx 0.9\%$, totaling **4.4% execution cost**), adding 1.6% 20-minute theta creates a **6.0% net premium hurdle per trade** **(c) your inference)**.
    *   With median SPY stop risk ~$0.60 and $0.50\ \Delta$, 1.0 R on SPY equals ~$0.30 on the option, or **20.7% of a $1.45 premium** **(c) your inference)**. Thus, a 20-minute 0DTE ATM trade needed **+0.29 R on SPY just to break even** ($6.0\% / 20.7\%$), in a market where nine separate preregistered intraday systems hovered between -0.04 R and +0.02 R **(a) measured / (c) your inference)**.

### 1.5 Verdict on "Intraday Direction for an Option Buyer"
*   **5-to-20-minute 0DTE ATM scalping is dead on arrival for a retail option buyer** **(c) your inference)**. Nine preregistered failures across 2022–2025, plus the 11% hourly option overpricing proof **(a) measured**, settle this beyond reasonable doubt.
*   **Short-term (intraday-to-1DTE / 2–5 day) option buying is NOT dead**, provided v4 changes four structural gears simultaneously **(c) your inference)**:
    1.  **Stretch holding period from 20 minutes to 3–7 hours (session close) or 1–3 days**, paying entry/exit spread *once* to capture uncapped 3 R–6 R intraday trend days or multi-day swings **(c) your inference)**.
    2.  **Switch from 0DTE ATM (100% extrinsic, $1.45 median) to 1DTE (or 2–5 DTE) 0.60–0.70 Delta In-The-Money (ITM) options (~$3.50–$5.00 premium)**, cutting extrinsic theta exposure in half and slashing percentage spread friction from ~4–5% down to ~1.5–2.2% **(b) practitioner convention / (c) your inference)**.
    3.  **Restrict triggers to rare structural events** (2-day / Weekly highs-lows, stop-sweep re-entries, and post-09:35 failed-breakout traps) with **continuous multi-timeframe features** instead of hardcoded wick rules **(c) your inference)**.
    4.  **Gate trades with your proven multi-day VIX engine** ($r = 0.31$ OOS **(a) measured**) and **IV-vs-Forecast-Volatility cheapness** so vega stops fighting delta **(c) your inference)**.

---

# 2. v4 Short-Term Strategy Specification (One Primary + Two Alternates)

To honor how the owner reads charts—wick, trend, momentum, support/resistance, and EMAs **together** across dedicated lookbacks (1m/5m whole day, 1h/4h 2+ days, daily 1 week) with **no hardcoded candle cutoffs**, **monthly adaptation**, and **regime awareness**—all three v4 designs share a common **Continuous Multi-Timeframe State Vector** and **VIX Regime Engine**, differing only in event trigger, holding horizon, and option tenor.

### Shared Engine Across v4 Designs
1.  **Execution Cost Model (Applied to All Training Labels & Backtests)**:
    *   Because option data Jan 2022 – 19 Nov 2025 consists of 1-minute trade OHLC bars without quotes **(a) measured**, define for signal at close of bar $t$ executing in minute $t+1$:
        $$\text{Buy Fill} = O_{t+1} + 0.35 \times (H_{t+1} - O_{t+1}) + \$0.0065/\text{share fee}$$
        $$\text{Sell Fill} = O_{t+1} - 0.35 \times (O_{t+1} - L_{t+1}) - \$0.0065/\text{share fee}$$
        *(Note: $\$0.0065/\text{share} = \$0.65/\text{contract}$ standard retail fee **(b) practitioner convention**; weighting 35% from open toward bar extreme models realistic marketable-limit execution without optimistic look-ahead **(c) your inference**; both 0% Optimistic and 100% Pessimistic bounds are always logged alongside).*
    *   **Contract Liquidity Filter**: Contract must have traded in at least **8 of the prior 15 minutes** with cumulative 15-minute volume $\ge 50$ contracts **(b) practitioner convention / (c) your inference)**.
2.  **Continuous Multi-Timeframe Feature Compression (8 Orthogonal Inputs, Zero Hardcoded Thresholds)**:
    Instead of 22 collinear inputs **(a) measured**, compute raw metrics on the owner’s exact lookbacks and compress into **8 continuous z-scored features** (standardized using expanding historical mean/SD up to prior month-end):
    *   $X_1$ **Intraday 1m/5m Trend & EMA State (Whole-Day Lookback, 09:30 to $t$)**: Signed distance of SPY from session VWAP plus distance from 5m EMA(21), divided by current-day realized range, signed in the candidate trade direction **(c) your inference)**.
    *   $X_2$ **Intraday 1m/5m Wick & Momentum Impulse (Whole-Day Lookback)**: Continuous score combining (i) trigger 5m candle rejection wick fraction $(w_{\text{side}} / \text{Range}_{5m})$, (ii) trigger 5m close position inside range $((C - L)/(H - L))$, and (iii) 1m rate-of-change over trailing 5 minutes vs trailing 30 minutes **(c) your inference)**. *(No 40% or 50% cutoffs—the model learns whether big wicks help or hurt!)*
    *   $X_3$ **Intermediate 1h/4h Structure (Trailing 3-Trading-Day / 19.5-RTH-Hour Lookback)**: Signed slope of 1h EMA(20) and 4h EMA(10) plus normalized position of SPY within the trailing 3-day high-low channel, signed with trade direction **(c) your inference)**.
    *   $X_4$ **Daily / Weekly S/R & Trend Context (Trailing 5-Trading-Day Lookback + 200d SMA)**: 5-day SPY return z-score, signed distance to nearest 5-day high/low in $\text{ATR}_{14d}$ units, and binary/continuous regime interaction $\text{sign}(\text{SPY} - \text{SMA}_{200d})$ **(c) your inference)**.
    *   $X_5$ **Structural Level Freshness & Sweep State**: Number of prior 5m touches of the active level in the past 5 days (0 = virgin, 1+ = tested) and continuous depth of level pierce in $\text{ATR}_{14d}$ units (distinguishing clean touch vs stop-sweep reclaim) **(c) your inference)**.
    *   $X_6$ **VIX 5-Day Forecast Engine**: Out-of-sample predicted 5-day log VIX change $\widehat{\Delta \ln \text{VIX}}_{5d}$ from a monthly-refit Ridge regression on VIX level, VIX 5d/20d changes, $\text{VIX}/\text{VIX3M}$ ratio, and SPY 5d/20d realized vol (leveraging your $r = 0.31$ OOS edge **(a) measured**), signed so positive = vega/direction tailwind (rising VIX forecast favors puts; falling VIX from $>18$ favors calls) **(c) your inference)**.
    *   $X_7$ **Option Cheapness (IV Minus Forecast Realized Vol)**: Pre-decision ATM implied volatility backed out of the 1DTE/5DTE option price at $t-1$ minus a HAR-RV forecast of next-24h SPY realized volatility (generalizing the dip-buy volatility-cheapness result **(a) measured**) **(c) your inference)**.
    *   $X_8$ **Regime & Clock State**: $\text{VIX}/\text{VIX3M}$ ratio (contango vs backwardation **(b) practitioner convention**) and 15-minute volume relative to trailing 20-day median volume at the exact same clock minute **(c) your inference)**.
3.  **Two-Stage Monthly-Refit Learner (Solving Small Option Sample & Gamma Noise)**:
    *   *Why v3’s single-stage learner struggled*: Predicting raw option return directly threw away 2018–2020 SPY 1m history (where no option bars exist **(a) measured**) and let single-day gamma spikes distort tree splits **(c) your inference)**.
    *   *Two-Stage v4 Architecture*:
        *   **Stage 1 (Underlying Edge Model, Monthly Refit from 2018 onward)**: Regularized Logistic Regression ($L_2$ penalty $C = 0.1$) **and** a rival shallow Monotone-Constrained Depth-2 GBDT (max 15 trees, learning rate 0.05, min 30 events/leaf—selected strictly on pre-2022 / expanding CV) trained on $(X_1 \dots X_6, X_8)$ to predict $p_{\text{win}} = P(\text{Underlying hits } +2.0\text{ R MFE before } -1.0\text{ R Stop, or closes } \ge +1.0\text{ R at horizon})$ **(c) your inference)**. Because Stage 1 uses SPY + VIX only, by Jan 2022 it already has **3 full years (2018–2020) of training data** before taking its very first option trade **(c) your inference)**!
        *   **Stage 2 (Option Expectancy & Cheapness Gate, Monthly Refit from 2022 onward)**: Maps Stage 1 probability + $X_7$ (IV cheapness) + contract $\Delta/\text{Theta}$ into expected net option return:
            $$\widehat{E}[R_{\text{opt}}] = \hat{p}_{\text{win}} \cdot \widehat{G}_{\text{win}}(\text{IV}, \Delta) - (1 - \hat{p}_{\text{win}}) \cdot \widehat{L}_{\text{loss}}(\text{IV}, \Delta) - \text{Cost}_{\text{est}}$$
            Trade **only if** $\widehat{E}[R_{\text{opt}}] > +0.08$ (+8% net option return threshold, providing a safety margin above zero) **(c) your inference)**.

---

## PRIMARY DESIGN (v4-A): HTF Structural Level & Sweep-Reclaim System (1DTE ITM, Hold to Close / Next Open)

*   **Core Thesis**: Trade *only* 2-day and Weekly structural extremes (+0.22 to +0.36 R in v3 **(a) measured**), drop hardcoded candle cutoffs to expand sample size ~10x, explicitly capture **stop-sweep re-entries** (matching the owner’s re-entry edge), use **1DTE 0.65-Delta ITM options** to crush spread/theta drag, and hold winners to 15:55 or next-day 09:45 to harvest uncapped convexity **(c) your inference)**.
*   **Exact Level Set (4 Levels Total Each Day—Zero $5 Numbers, Zero 1-Day/ORB Levels)**:
    1.  Prior 2-Trading-Day High & Low ($H_{2d}, L_{2d}$).
    2.  Prior Rolling 5-Trading-Day (1-Week) High & Low ($H_{5d}, L_{5d}$). *(If $H_{2d} = H_{5d}$, treat as one confluent Weekly level).*
*   **Exact Event Trigger (09:35 to 13:30 ET, 5-Minute Bars)**:
    *   **Initial Structural Event**: A 5-minute bar enters the reaction zone (high/low comes within $0.10 \times \text{ATR}_{14d}$ of $H_{2d}/L_{2d}/H_{5d}/L_{5d}$ or pierces it by up to $0.35 \times \text{ATR}_{14d}$) **and** closes back on the interior side of the level (below resistance for Puts, above support for Calls). Evaluate at that 5m bar close. *(No 40% wick or 50% second-candle filter—raw wick/body geometry enters via $X_2$!)*
    *   **Stop-Sweep Re-Entry Event (The Owner’s Re-Entry Edge)**: If an Initial Event occurs (traded or skipped) and within the next **6 bars (30 minutes)** SPY sweeps past that event’s extreme by $0.05\text{ to }0.50 \times \text{ATR}_{14d}$ and then closes a 5-minute bar **back across the original HTF level**, fire **one** Sweep-Re-Entry evaluation ($X_5$ marks it as a post-sweep reclaim) **(c) your inference)**.
    *   **Frequency Cap**: Max 1 Initial evaluation and 1 Sweep-Re-Entry per HTF level per day; max **2 executed trades per day**, maximum **1 open position in v4-A at a time**.
*   **Option Instrument**:
    *   **Expiry**: **1DTE** (next trading day expiration; on Friday, Monday expiration = 3 calendar days / 1 trading day).
    *   **Strike**: Strike closest to **0.65 absolute Delta** (typically $2–$4 In-The-Money on SPY, premium ~$3.50–$5.00 **(b) practitioner convention**). If premium exceeds $6.00 (high-VIX days where 1 contract exceeds risk budget on $5k), step down to **0.55 Delta** **(c) your inference)**.
*   **Exact Stop, Hold, and Exit Rules (Uncapped Convexity)**:
    *   **Underlying Structural Disaster Stop**: $\max(0.25 \times \text{ATR}_{14d},\ \text{Event Extreme} \pm \$0.10)$, capped at $0.80 \times \text{ATR}_{14d}$ (roughly $1.25–$4.50 on SPY depending on VIX regime—never a fixed $0.25–$1.50 clamp across different VIX years **(c) your inference)**). Exit option at next 1m bar if a **1-minute close** breaches the underlying stop (avoiding intra-minute single-tick wicks **(b) practitioner convention**).
    *   **Breakeven Ratchet (No Profit Cap)**: Once SPY reaches **+1.5 R** in favor, move underlying stop to **+0.2 R** (covering option theta and spread) **(c) your inference)**.
    *   **Time Exit / Next-Day Runner Rule**:
        *   If trade is between **-1.0 R and +1.5 R at 15:55 ET**, close at 15:55 ET same day (avoiding overnight gap risk on stalled trades) **(c) your inference)**.
        *   If trade is **$\ge +1.5\text{ R}$ in profit at 15:55 ET** AND $X_6$ (VIX forecast) is favorable, **hold overnight into 1DTE morning** and exit at **09:45 ET next day** (or on trailing -0.75 R pullback from session high after 09:35) **(c) your inference)**.

---

## ALTERNATE 1 (v4-B): Opening 5-Minute Drive & Failed-Call Trap System (09:35–10:15 ET, 1DTE 0.60-Delta, Intraday Trend Hold)

*   **Core Thesis**: Directly isolate and test the owner’s stated personal edge—*"first 5 minutes and a quick re-entry after a failed call"*—while fixing v3’s -0.24 R Open Module mistake **(a) measured** by **never trading before 09:35:00** (letting opening auction spreads settle **(b) practitioner convention**) and **holding intraday trend winners until 15:55 ET** **(c) your inference)**.
*   **Exact Event Triggers (Two Specific Morning Events Per Day)**:
    *   Let $H_{\text{open5}}, L_{\text{open5}}, C_{\text{open5}}$ be the High, Low, and Close of the single 5-minute bar **09:30:00–09:35:00**, and $R_{\text{open5}} = H_{\text{open5}} - L_{\text{open5}}$.
    *   **Event Type 1 — 09:35 Opening Drive Continuation (Evaluated Once at 09:35:00)**: If $R_{\text{open5}}$ is between $0.12 \times \text{ATR}_{14d}$ and $0.60 \times \text{ATR}_{14d}$ (not dead chop, not already exhausted full-day move), evaluate continuation in the direction of $(C_{\text{open5}} - O_{\text{open5}})$ using continuous features $(X_1 \dots X_8)$ **(c) your inference)**.
    *   **Event Type 2 — 09:40 to 10:15 Failed-Opening-Breakout Trap ("Failed Call / Failed Put" Reversal)**: If between 09:35 and 10:15 SPY breaks above $H_{\text{open5}}$ (an apparent bullish call breakout) by at least $\$0.10$ and then **closes a 5-minute bar below the midpoint** $M_{\text{open5}} = (H_{\text{open5}} + L_{\text{open5}})/2$ *and* below session VWAP, trigger a **Failed-Call Put** evaluation (and symmetrically for a failed breakdown below $L_{\text{open5}}$ reclaiming $M_{\text{open5}}$ + VWAP for a **Failed-Put Call**; or if an Event Type 1 trade stops out, allow immediate flip/reclaim on this signal) **(c) your inference)**.
*   **Option Instrument**: **1DTE**, strike closest to **0.60 absolute Delta** (balancing trend gamma with low overnight/intraday theta decay) **(c) your inference)**.
*   **Exact Stop, Hold, and Exit Rules**:
    *   **Underlying Stop**: Opposite boundary of the opening 5m range ($L_{\text{open5}}$ for Calls, $H_{\text{open5}}$ for Puts) for Event Type 1; trap sweep extreme $\pm 0.05 \times \text{ATR}_{14d}$ for Event Type 2, clamped to $[0.20, 0.70] \times \text{ATR}_{14d}$, triggered on a **5-minute bar close** **(c) your inference)**.
    *   **Midday Stagnation Exit**: If at **11:30 ET** underlying excursion is $< +0.5\text{ R}$, exit at 11:30 ET (preserving option extrinsic value when no morning trend develops) **(c) your inference)**.
    *   **Trend Hold**: Otherwise, trail underlying stop at $\text{Session Best Extreme} - 1.2 \times \text{Initial Risk}$ once $> +2.0\text{ R}$, and exit all remaining contracts at **15:55 ET** **(c) your inference)**.
*   **Learner Label**: Predict net realistic option return under the above exact exit path using the Two-Stage Monthly-Refit Learner; trade only if $\widehat{E}[R_{\text{opt}}] > +0.08$.

---

## ALTERNATE 2 (v4-C): Multi-Day VIX-Path & 1h/4h Alignment Swing System (7–10 DTE, 2–4 Day Hold)

*   **Core Thesis**: If *every* same-day / 1DTE intraday trigger still loses to short-dated option VRP (~11% hourly surcharge **(a) measured**), pivot the owner’s multi-timeframe chart reading onto the **only horizon where you already measured positive OOS predictability**: 5-day VIX change ($r = 0.31$ **(a) measured**) and 5-day SPY direction ($\text{AUC} = 0.54$ **(a) measured**), entering intraday at **1h/4h EMA + Weekly level alignment** with **7–10 DTE options** where bid-ask friction drops near ~1.2% of premium **(b) practitioner convention / (c) your inference)**.
*   **Exact Event Trigger (Evaluated Hourly at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 ET)**:
    *   **VIX Regime Gate**: Fire candidate evaluations *only* on days when the OOS 5-day VIX forecast $|\widehat{\Delta \ln \text{VIX}}_{5d}|$ sits in the **top 40% of its trailing 252-day distribution** **(c) your inference)**:
        *   *Top-quintile rising-VIX forecast*: Evaluate **Bearish Put** candidates when SPY touches or crosses below its **1h EMA(20)** while inside $0.50 \times \text{ATR}_{14d}$ of a 2-Day or Weekly High (or breaking below a 2-Day Low).
        *   *Bottom-quintile falling-VIX forecast (or VIX $> 20$ with negative forecast)*: Evaluate **Bullish Call** candidates when SPY reclaims its **1h EMA(20)** while bouncing from within $0.50 \times \text{ATR}_{14d}$ of a 2-Day or Weekly Low (or breaking above a 2-Day High).
    *   **Cooldown**: Max **1 open swing position** at a time; minimum **2 trading days** between entries in the same direction.
*   **Option Instrument**:
    *   **Expiry**: Closest listed SPY expiry between **7 and 10 calendar days (7–10 DTE)** (well inside your $\le 44\text{ DTE}$ data **(a) measured**).
    *   **Strike**: **0.50 Delta (ATM)** for Bearish Puts (maximizing positive vega convex payoff when VIX spikes **(b) practitioner convention**); **0.65 Delta (ITM)** for Bullish Calls (minimizing vega loss when VIX crushes as SPY rallies **(b) practitioner convention**).
*   **Exact Stop, Hold, and Exit Rules**:
    *   **Underlying Stop**: $1.0 \times \text{ATR}_{14d}$ from entry, checked at **daily RTH close (15:55 ET)** (plus intraday emergency hard stop at $1.6 \times \text{ATR}_{14d}$ on any 5m close) **(c) your inference)**.
    *   **Target / Time Hold**: Hold for **3 trading days** (exit at 15:50 ET on Day $t+3$), or exit early at 15:50 ET on any day SPY reaches **$+2.2 \times \text{ATR}_{14d}$** or the daily VIX forecast flips sign **(c) your inference)**.
*   **Learner Label**: Two-Stage Monthly-Refit Learner predicting 3-day realistic net option return, gated additionally by $X_7 < 0$ (option IV cheaper than or within +1 vol point of HAR-RV forecast, except on rising-VIX put setups where $X_6$ exceeds the 85th percentile) **(c) your inference)**.

---

# 3. Combining the Three Parts into One Toolkit & Judging on the Reserved Year

### 3.1 The Mathematics of Reaching Toward 10x Without Blowing Up $5,000
*   The owner’s stated leak is **bet size** **(a) measured**, and his hard ceiling is **50% of account outlay per trade ($2,500)** in a **buy-only cash account (no margin, no selling)** **(a) measured**.
*   **Why Flat 50% Outlay Destroys Compounding**: If a short-term trade loses -55% of premium at its stop, a 50% outlay loses **-27.5% of total account equity** on a single loss. Three losses in a row reduce $5,000 to $\$5,000 \times (0.725)^3 = \$1,905$ (-62% drawdown), requiring +162% just to get back to even **(c) your inference)**.
*   **How High Geometric Growth Actually Works (Fractional Kelly Math)**:
    *   Suppose across all 3 toolkit sleeves you execute **60 high-selectivity trades per year** (~8 Dip-Buy v2.0 + ~30 Short-Term v4 + ~22 Daily VIX/Level) with a blended win rate of $52\%$, average winner $+75\%$ of premium, and average loser $-38\%$ of premium (net expectancy $= +20.8\%$ of premium) **(c) your inference)**.
    *   Full Kelly premium outlay fraction is $f^* = \frac{p b_{\text{win}} - (1-p) b_{\text{loss}}}{b_{\text{win}} b_{\text{loss}}} = \frac{0.52(0.75) - 0.48(0.38)}{0.75 \times 0.38} \approx 72.8\%$, and **Half-Kelly** (the standard institutional ceiling for parameter uncertainty **(b) practitioner convention**) is **35% premium outlay**, which risks **$35\% \times 38\% = 13.3\%$ of account equity at the stop** **(c) your inference)**.
    *   At $25\%\text{--}30\%$ outlay on high-edge setups (~8%–11% account equity risked at stop), expected log growth per trade is $g \approx +3.4\%$ to $+4.0\%$. Across 60 clean trades/year, $e^{60 \times 0.036} = \mathbf{8.7\text{x}}$ ($+770\%$), while keeping worst-case 3-loss streaks survivable (-25% to -30% instead of -62%) **(c) your inference)**.
    *   **Key Strategic Truth**: You get as close to 10x as mathematically possible by combining **selectivity (50–75 A+ trades/year across 3 uncorrelated sleeves)** with **stop-based Half-Kelly sizing**, *never* by forcing 400 noisy intraday scalps at 50% size **(c) your inference)**.

### 3.2 Toolkit Architecture, Priority Hierarchy, and Cash-Settlement Rules
1.  **Sleeve Priority Hierarchy (Ordered by Measured Evidence)**:
    *   **Tier 1 — Dip-Buy Calls v2.0**: Proven +35% of premium/trade, ~8 trades/year **(a) measured**. Highest priority on settled cash.
    *   **Tier 2 — Daily Level / VIX Strategy (Sleeve 3)**: Backed by $r = 0.31$ OOS VIX predictability and $\text{AUC} = 0.54$ SPY 5-day drift **(a) measured**; 7–14 DTE options held 3–5 days (~20–25 trades/year).
    *   **Tier 3 — Short-Term v4 (Sleeve 2: v4-A, v4-B, or v4-C winner)**: Must earn its capital allocation out-of-sample (~25–40 trades/year).
2.  **Exact Position Sizing Rules (Fixing the Owner’s Bet-Size Leak)**:
    Size every trade by **Maximum Account Equity Lost at the Stop**, capped by settled cash outlay:
    *   **Sleeve 1 (Dip-Buy v2.0)**: Outlay = **30% of Total Account Equity** (stepped up to **45% outlay**—still below the 50% hard limit—*only* when pre-trade option IV $<$ HAR-RV volatility forecast **(a) measured / (c) your inference)**).
    *   **Sleeve 3 (Daily Level / VIX)**: Size integer contracts so expected option loss at underlying stop $\le \mathbf{8\%}$ **of Total Account Equity**, with total premium outlay capped at **25% of Equity** **(c) your inference)**.
    *   **Sleeve 2 (Short-Term v4)**: Size integer contracts so expected option loss at underlying stop $\le \mathbf{5\%}$ **of Total Account Equity**, with total premium outlay capped at **20% of Equity** (e.g., on $5,000 equity: max $250 loss at stop; if a $4.00 1DTE ITM option loses ~32% = $1.28 at the underlying stop, buy $\lfloor \$250 / \$128 \rfloor = 1$ or $2$ contracts = $400–$800 outlay, or 8%–16% of account) **(c) your inference)**.
    *   **Minimum 1-Contract Floor Rule**: When equity is near $5,000, if even 1 contract risks $> 9\%$ of account equity at the stop, step down one strike (~0.50 Delta, lower dollar price) or skip the trade **(c) your inference)**.
3.  **T+1 Cash Settlement & Good-Faith-Violation (GFV) Prevention**:
    *   US equity/ETF options settle **T+1** (next business day morning) **(b) practitioner convention)**. In a no-margin cash account, if you buy and sell an option today using settled cash, those sale proceeds are **unsettled until tomorrow morning**; buying another option with unsettled proceeds and selling it before tomorrow’s settlement causes a Good Faith Violation (3 GFVs restrict the account for 90 days) **(b) practitioner convention)**.
    *   **Hard Operational Rule**: Track `Settled_Cash_Morning` explicitly in the backtester and live blotter. Never open any trade using *unsettled* intraday sale proceeds if the strategy rules permit a same-day exit (all Sleeve 2 trades!), and keep **at least 30% of morning settled cash unspent by Sleeve 2** whenever SPY is within $1.0 \times \text{ATR}_{14d}$ of triggering a Tier-1 Dip-Buy v2.0 signal **(c) your inference)**.
4.  **Cross-Sleeve Correlation & Overlap Rule**:
    *   Never allow two sleeves to hold **same-direction** positions simultaneously if combined portfolio loss at simultaneous stops exceeds **14% of Total Account Equity** **(c) your inference)**.
    *   Specifically: If Sleeve 1 (Dip-Buy Call) is open, Sleeve 2 (Short-Term v4) is **blocked from opening additional Calls** (preventing hidden double-betting on the same SPY bounce), though Sleeve 2 **is permitted to open Puts** (acting as a tactical intraday hedge if SPY rejects a Weekly high or VIX spikes) **(c) your inference)**.

### 3.3 Judging the Toolkit on the Reserved Year (Nov 2025 – Oct 2026)
On the **one final reserved test** using the owner’s Nov 2025 – Oct 2026 SPY option chain **(a) measured**, run **both Standalone Sleeve Audits and the Integrated $5,000 Cash Portfolio Simulation**:
1.  **Fill Pricing on the Reserved Chain**:
    *   If the owner’s Nov 2025 – Oct 2026 chain includes bid/ask quotes, fill buys at $\text{Mid} + 0.30(\text{Ask} - \text{Bid}) + \$0.65/\text{contract}$ and sells at $\text{Mid} - 0.30(\text{Ask} - \text{Bid}) - \$0.65/\text{contract}$ **(b) practitioner convention)**.
    *   If trade OHLC bars only, apply the identical `0.35-toward-extreme + $0.65` formula used in development, and report Optimistic (open) and Pessimistic (high/low) side-by-side **(c) your inference)**.
2.  **Mandatory Standalone Sleeve Pass Gates (Every Sleeve Must Justify Its Seat)**:
    *   *Why*: If Dip-Buy v2.0 makes +90% and Short-Term v4 loses -15%, the combined portfolio (+75%) looks profitable while Sleeve 2 silently bleeds money!
    *   **Sleeve 2 (v4 Short-Term) Passes ONLY IF**: (i) Trade count $\ge 15$ in the 12 months, (ii) Mean net realistic option return $\ge \mathbf{+5.0\%}$ of premium per trade (and $> 0.0\%$ at the 50/50 optimistic-pessimistic midpoint), (iii) Profit Factor $\ge \mathbf{1.20}$, and (iv) Standalone contribution to portfolio drawdown $\le -18\%$ **(c) your inference)**.
    *   **Sleeve 3 (Daily VIX/Level) Passes ONLY IF**: (i) Trade count $\ge 12$, (ii) Mean net realistic option return $\ge \mathbf{+8.0\%}$ of premium per trade, and (iii) Profit Factor $\ge \mathbf{1.25}$ **(c) your inference)**.
3.  **Integrated $5,000 Cash Portfolio Pass Gates**:
    *   Ending equity strictly beats **Sleeve 1 (Dip-Buy v2.0) standalone** on both total net return and Calmar ratio (Return / Max Drawdown) **(c) your inference)**.
    *   Max peak-to-trough portfolio equity drawdown $\le \mathbf{-35\%}$ **(c) your inference)**.
    *   **Zero** Good Faith Violations, zero negative cash balances, integer contract rounding enforced.
    *   Regime report broken out by calendar quarter and by VIX tercile ($<15$, $15\text{--}22$, $>22$).

---

# 4. Complete 16-Step Research & Validation Action Plan

All steps use **strictly and exclusively the data you currently hold** **(a) measured**, keeping **2021 SPY 1-minute** closed until Step 7 (underlying OOS check) and keeping **Nov 2025 – Oct 2026 Option Chain** sealed in a vault until Step 16.

### Phase I: Microstructure Audit, VIX Engine & Continuous Chart Tensor

*   **Step 1 — Option Friction & Liquidity Map Across Tenors and Deltas**
    *   **Data**: SPY option 1m trade bars, Jan 2022 – 19 Nov 2025 **(a) measured**.
    *   **Definition**: Sample 2,000 random RTH timestamps (09:35–15:50). At each timestamp, measure median entry premium, 15m volume, and `(High - Open) / Open` + `(Open - Low) / Open` bar-range gap across a $4 \times 3$ grid: Tenors `{0DTE, 1DTE, 3-5 DTE, 7-14 DTE}` $\times$ Absolute Deltas `{0.35 OTM, 0.50 ATM, 0.65 ITM}` (approximating Black-Scholes delta from SPY 1m price and trade-bar mid/open).
    *   **Control**: Compare 09:31–09:35 friction vs 09:35–15:50 friction.
    *   **Pass Rule**: Confirm 1DTE 0.65-Delta ITM and 7–14 DTE contracts reduce median optimistic-pessimistic round-trip bar gap from v3’s **10.6%** **(a) measured** down to **$\le 4.5\%$** (so `0.35` realistic fill weight equals $\le 2.2\%$ slippage + fees). Lock contract liquidity filter ($\ge 8$ active minutes and $\ge 50$ volume in prior 15m).
    *   **Stop Rule**: Any tenor/delta bucket whose realistic round-trip slippage + fee exceeds **4.0% of premium** is permanently banned from v4.

*   **Step 2 — Freeze the Standalone VIX Forecast & Realized-Volatility (HAR-RV) Engines**
    *   **Data**: SPY daily (1993–Nov 2025), VIX (1990–Nov 2025), VIX3M (2009–Nov 2025), SPY 1m (2018–2020 & 2022–Nov 2025) **(a) measured**.
    *   **Definition**:
        1.  *VIX Engine ($X_6$)*: Monthly-refit Ridge regression ($\alpha = 10.0$) starting Jan 2010 (burn-in 2009) predicting 5-day log VIX change $\ln(\text{VIX}_{t+5}/\text{VIX}_t)$ from: $\ln \text{VIX}_t$, 1d/5d/20d VIX changes, $\text{VIX}_t/\text{VIX3M}_t$, SPY 5d/20d return, and SPY 5d/20d Yang-Zhang daily volatility.
        2.  *HAR-RV Engine (for $X_7$)*: Monthly-refit linear model predicting next-1-day and next-5-day annualized SPY realized volatility from trailing 1d, 5d, and 22d RTH + overnight SPY volatility.
    *   **Control**: Naive random-walk forecast ($\widehat{\Delta \ln \text{VIX}} = 0$ and $\widehat{\text{RV}} = \text{RV}_{5d}$).
    *   **Pass Rule**: Walk-forward OOS correlation 2018–2020 and 2022–Nov 2025 must achieve $r \ge 0.25$ on 5-day VIX change (replicating your $r = 0.31$ **(a) measured**) and positive R² over naive RV persistence in at least 5 of 7 years.
    *   **Stop Rule**: If HAR-RV does not beat trailing 5d RV out-of-sample, replace HAR-RV with simple trailing 10-day Yang-Zhang RV (zero fitted parameters).

*   **Step 3 — Build & Audit the 8-Input Continuous Multi-Timeframe Chart Tensor**
    *   **Data**: SPY 1m (2018–2020 & 2022–Nov 2025) + daily/VIX outputs from Step 2 (2021 untouched!).
    *   **Definition**: Code exact point-in-time functions for $X_1$ through $X_8$ (Section 2): 1m/5m whole-day lookback, 1h/4h 3-day lookback, daily 5-day + 200d SMA lookback. Verify strictly causal timestamps (e.g., 1h bar closing at 10:30 uses bars up to 10:30:00 only; z-scores use expanding mean/SD frozen as of prior month-end).
    *   **Control**: Pairwise correlation matrix across all timestamps; verify max $|\rho(X_i, X_j)| < 0.65$ (preventing feature redundancy).
    *   **Pass Rule**: Zero look-ahead leaks verified by unit tests shifting future bars to `NaN`; max pairwise $|\rho| < 0.65$.
    *   **Stop Rule**: Any pair with $|\rho| \ge 0.65$ must be orthogonalized (residualized) or merged before seeing a single trade return.

### Phase II: Underlying Event & Label Validation (7-Year SPY Sample, Pre-ML)

*   **Step 4 — Event Stream A (HTF 2-Day/Weekly Touch + Sweep-Reclaim) vs. Fake-Level Control**
    *   **Data**: SPY 1m 2018–2020 & 2022–Nov 2025 (~7 years, ~1,730 trading days).
    *   **Definition**: Extract all unconditional v4-A events (Prior 2-Day H/L & Prior 5-Day H/L approaches/reclaims, 09:35–13:30, plus 30-minute Sweep-Re-Entries; no hardcoded wick cutoffs). Measure unconditional SPY R-multiples under the v4-A stop/15:55-exit rule, reporting **Initial Touches** and **Sweep-Re-Entries** both together and separately.
    *   **Control**: Exact same event code run on **Shifted Fake Levels** (shifted $+0.4 \times \text{ATR}_{20d}$ and $-0.4 \times \text{ATR}_{20d}$, matching your v3 diagnostic **(a) measured**).
    *   **Sample Size Requirement**: $N \ge 500$ total events across the 7 years ($N \ge 300$ in 2022–Nov 2025).
    *   **Pass Rule**: Either combined HTF events or the Sweep-Re-Entry subset (provided subset $N \ge 200$) must achieve unconditional SPY mean $\ge +0.08\text{ R}$ **and** beat Shifted Fake Levels by $\ge +0.08\text{ R}$ ($p < 0.10$ two-sample $t$-test), with positive mean R in at least 4 of 7 years.
    *   **Stop Rule**: If Fake Levels beat or tie Real 2-Day/Weekly levels once $N \ge 500$, **abandon all static horizontal price levels for intraday reversal permanently** and promote v4-B / v4-C.

*   **Step 5 — Event Stream B (09:35 Opening Drive & 09:40–10:15 Failed-Call Trap) vs. Clock Control**
    *   **Data**: SPY 1m 2018–2020 & 2022–Nov 2025.
    *   **Definition**: Extract all unconditional v4-B Event Type 1 (09:35 Drive) and Event Type 2 (09:40–10:15 Failed-Breakout Trap) signals, evaluated with the v4-B 15:55 trend-hold exit.
    *   **Control**: Identical 5-minute range-drive and failed-breakout logic anchored at **12:00–12:05 ET** (midday random clock control).
    *   **Sample Size Requirement**: $N \ge 400$ per event subtype across 7 years.
    *   **Pass Rule**: Morning event stream must beat the 12:00 ET clock control by $\ge +0.10\text{ R}$ and show positive unconditional skewness (90th percentile R $\ge 2.5 \times$ median loss magnitude).
    *   **Stop Rule**: Any subtype with unconditional SPY mean $< -0.05\text{ R}$ across the 7 years is dropped immediately (not passed to ML to "rescue" a broken trigger).

*   **Step 6 — Exit & Horizon Convexity Study (Why 20 Minutes Died vs. Session/Next-Day Hold)**
    *   **Data**: Surviving event stream(s) from Steps 4–5 on SPY 1m 2018–2020 & 2022–Nov 2025.
    *   **Definition**: Compare 3 fixed exit structures on the exact same entries: (i) v3’s 20-min / 1.5 R cap (baseline), (ii) Hold to 15:55 ET with +1.5 R $\to$ +0.2 R breakeven ratchet, (iii) Hold to 15:55 ET + overnight to 09:45 ET on $> +1.5\text{ R}$ winners.
    *   **Control**: Random entry sign (+1/-1 coin flip at the exact same timestamps) under each exit rule to verify the exit rule alone doesn’t manufacture fake drift from SPY’s secular bull bias.
    *   **Pass Rule**: Chosen v4 exit must beat the coin-flip directional control and generate top-decile winners $\ge +3.0\text{ R}$ (sufficient to overcome option VRP).
    *   **Stop Rule**: Freeze the single best exit rule per design *before* touching option returns or ML weights.

*   **Step 7 — One-Shot Underlying Regime Check on Reserved 2021 SPY 1-Minute Data**
    *   **Data**: Unlock **2021 SPY 1-minute** **(a) measured** (which has no option bars, making this its ideal dedicated scientific role **(c) your inference)**).
    *   **Definition**: Run the frozen unconditional event trigger(s) from Steps 4–6 AND a preliminary Stage-1 underlying logistic model (trained strictly on 2018–2020, monthly refit through 2021) on 2021 SPY 1m data. *(2021 represents an ultra-low-VIX steady grind-up bull market, distinct from 2020 crash and 2022 bear **(a) measured / (b) practitioner convention**).*
    *   **Pass Rule**: Stage-1 underlying model top-half predictions beat bottom-half predictions by $\ge +0.10\text{ R}$ in 2021, with mean underlying R $> +0.05\text{ R}$.
    *   **Stop Rule**: Do **not** retune event definitions after seeing 2021; once evaluated, 2021 joins the 2018–2021 pre-option Stage-1 historical seed for 2022+ option walk-forwards.

### Phase III: Option Mapping, Two-Stage Walk-Forward & Sleeve Construction (2022 – Nov 2025)

*   **Step 8 — Unconditional Option Mapping Check (Pre-ML)**
    *   **Data**: SPY option 1m trade bars Jan 2022 – 19 Nov 2025 **(a) measured** mapped onto surviving events.
    *   **Definition**: Map every surviving 2022–2025 event to its specified contract (1DTE 0.65-$\Delta$ ITM for v4-A, 1DTE 0.60-$\Delta$ for v4-B, 7–10 DTE for v4-C) using the Step-1 Realistic Fill Formula.
    *   **Control**: Map the *same* events to 0DTE ATM options (isolating pure instrument improvement).
    *   **Pass Rule**: Unconditional realistic net option return (before ML filtering!) must sit **above -3.5% of premium** (compared to ~-6% to -14% in v3 **(a) measured / (c) your inference)**), proving the learner only needs to bridge a small 3.5% hurdle rather than dig out of a 14% trench.
    *   **Stop Rule**: If both intraday streams (v4-A and v4-B) still sit worse than **-6.0% unconditional realistic option return** even on 1DTE ITM held to 15:55, declare intraday 0DTE/1DTE triggers non-viable in your dataset and promote **Alternate 2 (v4-C: 7–10 DTE VIX-gated 2–4 day swing)** as the sole Sleeve 2 candidate.

*   **Step 9 — Univariate Feature Sign & Stability Audit Across Years**
    *   **Data**: Events 2018–Nov 2025 (underlying R) and 2022–Nov 2025 (option net return).
    *   **Definition**: Compute walk-forward rank correlation (Spearman $\rho$) and $t$-stats for each of the 8 continuous inputs ($X_1 \dots X_8$) by year (2018–2025) and by VIX tercile. *(Recall how in 2018–2020 your HTF wick leaned the wrong way at $t = -3.0$ **(a) measured**—this step explicitly checks what each chart element actually does!)*
    *   **Control**: Benjamini-Hochberg False Discovery Rate (FDR) adjustment at $q = 0.15$ across the 8 inputs.
    *   **Pass Rule**: Retain for Stage 1 only features (minimum 3, maximum 7) whose sign is consistent in at least **5 of 8 years** (or shows a clean, economically sensible regime interaction with $X_6/X_8$, such as momentum working in backwardation while fade works in contango).
    *   **Stop Rule**: Drop noisy zero-correlation features instead of forcing 8+ inputs into the learner.

*   **Step 10 — Walk-Forward Monthly-Refit Run of Sleeve 2 (v4 Short-Term) on Jan 2022 – 19 Nov 2025**
    *   **Data**: Stage 1 seeded on 2018–2021 SPY/VIX, refit on the last trading day of every month through Oct 2025; Stage 2 option payoff calibration refit monthly (expanding window; during Jan–Jun 2022 burn-in, use theoretical Black-Scholes delta/theta payoff mapping with empirical $X_7$ IV so zero future option bars are peeked!).
    *   **Definition**: Compare v4-A (Primary), v4-B (Alternate 1), and v4-C (Alternate 2) strictly out-of-sample across Jan 2022 – 19 Nov 2025 under realistic fills, reporting every year (2022, 2023, 2024, 2025) and VIX tercile separately.
    *   **Sample Size Requirement**: Executed trades $N \ge \mathbf{80}$ over the 3.9-year option window (~20+ trades/year—preventing v3’s 14-trade abstention **(a) measured**).
    *   **Pass Rule**: Winning v4 design must achieve: (i) Mean realistic net option return $\ge \mathbf{+8.0\%}$ of premium per trade, (ii) Positive net option return even at the 50/50 optimistic-pessimistic midpoint, (iii) Profit Factor $\ge \mathbf{1.25}$, and (iv) Positive net return in **at least 3 of the 4 years** (2022, 2023, 2024, 2025).
    *   **Stop Rule**: Pick **at most ONE** winner (priority order if multiple pass: v4-A $\to$ v4-B $\to$ v4-C; or a 50/50 split of v4-A + v4-B *only* if daily return correlation $< 0.25$ and both pass individually). If **none** of the three passes, Sleeve 2 is frozen at **0% live capital (paper-trade only)** so it cannot bleed Dip-Buy v2.0!

*   **Step 11 — Build & Walk-Forward Sleeve 3 (Daily Level / VIX Strategy, 2022 – Nov 2025)**
    *   **Data**: Daily SPY (1993–Nov 2025), VIX (1990–Nov 2025), VIX3M (2009–Nov 2025), SPY option 1m bars at 15:45 ET (Jan 2022 – 19 Nov 2025).
    *   **Definition**: Daily decision at **15:45 ET**. Inputs: Step-2 5-day VIX forecast ($X_6$), SPY 5-day drift score (replicating your $\text{AUC} = 0.54$ **(a) measured**), distance to Weekly High/Low and 20d/200d SMA, $\text{VIX}/\text{VIX3M}$, and $X_7$ (option IV minus 5d HAR-RV forecast). Monthly-refit Two-Stage model seeded on 2010–2021 daily SPY/VIX returns, mapped to **10–14 DTE** options (0.60-$\Delta$ Calls, 0.50-$\Delta$ Puts) held up to **5 trading days** ($1.2 \times \text{ATR}_{14d}$ daily-close stop, $+2.5 \times \text{ATR}_{14d}$ target).
    *   **Control**: Unconditional 5-day SPY option buying every Monday at 15:45 ET.
    *   **Sample Size Requirement**: $N \ge \mathbf{60}$ executed trades across Jan 2022 – Nov 2025 (~15–25/year).
    *   **Pass Rule**: Mean realistic net option return $\ge \mathbf{+10.0\%}$ of premium, Profit Factor $\ge \mathbf{1.30}$, positive in $\ge 3$ of 4 years.
    *   **Stop Rule**: If ML combination fails to beat a simple 2-rule matrix (`VIX 5d Forecast top quartile + SPY < 20d EMA -> Buy Put` and `VIX > 18 + VIX Forecast bottom quartile + IV <= RV Forecast -> Buy Call`), adopt the simpler 2-rule matrix!

*   **Step 12 — Conservative Audit of Dip-Buy Calls v2.0 Enhancements**
    *   **Data**: Existing Dip-Buy v2.0 trades across 2022 – Nov 2025 (~32–35 trades **(a) measured**).
    *   **Definition**: Your 33-trade study showed two promising **in-sample** observations: (1) holding the call to expiry, and (2) buying only when option IV $<$ volatility forecast **(a) measured**. With $N \approx 33$, adding hard filters risks severe small-sample overfitting **(b) practitioner convention / (c) your inference)**.
    *   **Exact Rule**: Do **NOT** delete trades from Dip-Buy v2.0 based on $N = 33$! Instead:
        1.  Test `Hold-to-Expiry` vs `v2.0 Baseline Exit` via leave-one-year-out checks across 2022, 2023, 2024, 2025: adopt `Hold-to-Expiry` (or split exit: sell half at baseline, hold half to expiry when $\ge 2$ contracts) *only* if it beats or ties baseline in **at least 3 of 4 years**.
        2.  Use `IV < HAR-RV Forecast` ($X_7 < 0$) strictly as the **Step-Up Sizing Modifier** (30% standard outlay $\to$ 45% outlay when cheap, 20% outlay when expensive), preserving all ~8 precious signals per year while tilting size toward cheap volatility **(c) your inference)**.
    *   **Pass Rule**: Modified v2.0 maintains $\ge +30\%$ mean realistic return per trade across 2022–2025 without reducing trade count.

### Phase IV: Portfolio Stress-Testing, Permutation Gates & Final Vault Execution

*   **Step 13 — $5,000 Cash-Account Toolkit Simulation & Sizing Stress-Test (Jan 2022 – 19 Nov 2025)**
    *   **Data**: Out-of-sample trade streams from Sleeve 1 (Step 12), Sleeve 2 (Step 10), and Sleeve 3 (Step 11), Jan 2022 – 19 Nov 2025.
    *   **Definition**: Simulate exact daily cash ledger starting at **$5,000.00**: integer contracts, T+1 morning cash settlement, GFV blocker, Sleeve 1 > Sleeve 3 > Sleeve 2 cash priority, cross-sleeve 14% equity-at-stop directional cap, and stop-based sizing (Section 3.2).
    *   **Control**: Run **5,000 stationary block-bootstrap resamples** (block length = 20 trading days) of daily portfolio returns to measure the **95th percentile worst Max Drawdown** and **Probability of Drawdown $> 50\%$**.
    *   **Pass Rule**: Historical max drawdown $\le -32\%$, 95th-percentile bootstrap max drawdown $\le -45\%$, zero GFVs, and combined CAGR strictly higher than Sleeve 1 standalone.
    *   **Stop Rule**: If 95th-percentile bootstrap drawdown exceeds $-45\%$, scale down Sleeve 2 and Sleeve 3 risk-at-stop caps proportionally (e.g., from 5%/8% to 3.5%/6%) until bootstrap drawdown $\le -45\%$.

*   **Step 14 — Signal-Shuffling Permutation & Regime Concentration Gate**
    *   **Data**: Walk-forward 2022 – Nov 2025 trades for Sleeve 2 and Sleeve 3.
    *   **Definition**: Keep trade count, holding duration, and long/put ratio identical within each year, randomly shuffling entry dates/timestamps **1,000 times** against real SPY option bars to compute an exact empirical $p$-value against market drift and volatility luck. Also compute each year’s share of total cumulative R.
    *   **Pass Rule**: Empirical permutation $p < 0.05$ for each active new sleeve, and **no single calendar year accounts for $> 65\%$ of cumulative R**.
    *   **Stop Rule**: Any sleeve failing $p < 0.05$ vs date-shuffled options does not enter the final preregistration as a live-capital sleeve.

*   **Step 15 — Freeze Preregistration Specification & Code Checksum**
    *   **Definition**: Before touching a single byte of the Nov 2025 – Oct 2026 chain, write a locked specification file containing: exact code commit SHA-256 hash, exact feature equations, monthly refit schedule (refit at month-end Nov 2025, Dec 2025, …, Sep 2026 using strictly prior months), exact fill formula, exact sizing parameters, and the Section 3.3 pass/fail gates.
    *   **Stop Rule**: Zero code edits permitted after unlocking the vault.

*   **Step 16 — Execute the ONE Final Reserved Vault Test (Nov 2025 – Oct 2026) & Deploy**
    *   **Data**: Owner’s reserved SPY option chain Nov 2025 – Oct 2026 **(a) measured** (plus daily SPY/VIX/VIX3M for that year).
    *   **Definition**: Run the frozen toolkit script **exactly once**. Output standalone metrics for Sleeves 1, 2, and 3, integrated $5,000 ledger results, Optimistic / Realistic / Pessimistic bounds, and quarterly + VIX-tercile breakdowns.
    *   **Live Deployment Decision Matrix (No Subjective Overrides)**:
        *   *All 3 sleeves pass Section 3.3 gates*: Deploy full 3-sleeve toolkit live with exact stop-based sizing.
        *   *Sleeves 1 & 3 pass, Sleeve 2 fails*: Deploy **Sleeves 1 + 3 live**; run Sleeve 2 at **0% live cash (1-contract paper log)** until redesigned on fresh post-Oct-2026 data.
        *   *Only Sleeve 1 passes*: Trade **Dip-Buy v2.0 only** while banking cash; do not subsidize failed sleeves with v2.0’s +35% edge.

---

# 5. What NOT to Try Again (The Permanent Blacklist)

Every item below has already been falsified in your preregistered runs **(a) measured** or violates hard mathematical constraints **(b) practitioner convention / (c) your inference)**. Do not spend another hour or dollar revisiting them:

1.  **Do NOT buy 0DTE ATM options for 5-to-20-minute micro-scalps.** Across 1,764 v3 setups and eight prior preregistered variants, 0.00 R on SPY turned into -1.6% optimistic / -14% pessimistic with a 10.6% bar-range cost gap **(a) measured**, compounded by options pricing ~11% above realized hourly moves **(a) measured**.
2.  **Do NOT trigger reversals off $5 round numbers, prior 1-day highs/lows, or raw opening-range boundaries.** Real intraday levels scored 0.00 R while random shifted fake levels scored +0.08 R **(a) measured**. Crowded intraday levels are gamma pins and stop-run magnets **(b) practitioner convention / (c) your inference)**.
3.  **Do NOT fade 1-minute candles during the 09:30–09:40 opening auction discovery window.** Your Open Module lost -0.24 R on the underlying alone **(a) measured**, right when option spreads and IV crush are most punishing **(b) practitioner convention)**.
4.  **Do NOT hardcode two-candle confirmation cutoffs (`wick >= 40%` + `next body >= 50%`) or place stops 3 cents behind visible rejection wicks.** Confirmation lag surrenders the bounce, and visible HTF rejection wicks leaned the *wrong* way (-0.13 R, $t = -3.0$) **(a) measured** because stops parked 3 cents behind wicks get swept routinely **(c) your inference)**.
5.  **Do NOT cap option targets at 1.5 R.** Capping upside on a long option forfeits the convex 3 R–6 R tail moves required to pay for theta and VRP **(b) practitioner convention / (c) your inference)**.
6.  **Do NOT train every-minute classifiers on 30+ features.** Your 34-input every-minute tree beat random by 3.7 percentage points and *still* lost -1.5% per trade **(a) measured**; minute-by-minute autocorrelation and option friction swallow micro-alpha **(c) your inference)**.
7.  **Do NOT try to beat intraday option pricing by predicting 1-hour SPY move size unconditionally.** Even the top decile of your dedicated move-vs-option-price model only reached 0.97–0.98 of the option price **(a) measured**. You overcome VRP only by extending holding horizons to multi-hour/multi-day trends, using higher-delta ITM contracts, and conditioning on multi-day VIX path ($r = 0.31$ **(a) measured**) **(c) your inference)**.
8.  **Do NOT feed 22 collinear inputs and stacked in-sample pretrained model predictions into a monthly tree on small samples.** That causes either overfitting or 99% abstention (14 trades in 4 years **(a) measured**) **(c) your inference)**.
9.  **Do NOT size live short-term trades at flat 50% of the account or peek repeatedly at the Nov 2025 – Oct 2026 Vault.** Flat 50% option outlays guarantee ruin on routine losing streaks (repeating the owner’s #1 leak **(a) measured**), and running "just one tweak" on the reserved year destroys your last clean out-of-sample yardstick **(b) practitioner convention)**.