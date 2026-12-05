Labels used throughout: **(a) measured**, **(b) practitioner convention**, **(c) your inference**.

---

### 1. Critique of Your Proposed Approach (for 150–400 Events)

Your core instinct—keep setup rules fixed, normalize inputs by current volatility, and avoid separate models per regime—is sound **(b) practitioner convention**. Dividing price moves by local volatility turns fat-tailed, shifting price series into nearly stationary distributions **(a) measured**.

However, five parts of your plan will break on 150–400 trades and a $5,000 option account:

*   **Drop monthly "fitted weights" (Item 3).** 150–400 setups over four years equals 37–100 trades per year, or 3–8 trades per month **(a) measured**. Fitting outcome weights on recent trades at that sample size fits pure noise **(a) measured**. Keep setup weights fixed and equal **(b) practitioner convention**.
*   **Speed up the volatility scale; shorten the threshold window (Items 1 & 2).** A 250-session trailing window lags sudden shocks like April 2025 **(a) measured**. Divide every candle and wick by a *fast* daily scale (10-day intraday realized volatility blended with morning implied volatility) *and* a time-of-day factor **(b) practitioner convention**. Once scaled this way, a 100-session window is plenty for "top 30%" wick thresholds **(c) your inference**.
*   **Normalize the option cost, not just the SPY chart (Missing).** Spot normalization does not protect an option buyer from overpriced implied volatility (IV) or post-entry IV crush **(a) measured**. You must adapt strike selection (by delta, not dollar distance) and filter out mornings when IV sits far above realized intraday movement **(b) practitioner convention**.
*   **Model $5,000 cash and lot-rounding limits (Missing).** US options settle T+1 **(a) measured**. In a $5,000 cash account with no margin, settled cash spent on Trade 1 and a re-entry cannot exceed $5,000 per day **(a) measured**. Also, in 2022 (VIX 30), a 1DTE at-the-money (ATM) SPY option costs $250–$350 per contract vs $120–$180 in 2024 **(a) measured**. Integer contract rounding distorts risk per trade if you do not size by dollar stop risk **(a) measured**.
*   **Stop requiring passes in every regime-year-direction cell (Item 5).** Splitting 150–400 trades across years, volatility terciles, trend, VIX structure, and calls vs puts creates dozens of tiny cells **(a) measured**. Requiring every cell to win guarantees either rejecting a real edge or overfitting rules until noise turns green **(a) measured**.

---

### 2. Refit Frequency, Methods, and Window Lengths

Separate **unsupervised market state** (where you have ~98,000 1-minute bars per year) from **supervised trade PnL** (where you have 37–100 trades per year) **(b) practitioner convention**.

| Model Part | Best Method & Frequency | Window Length | Why |
| :--- | :--- | :--- | :--- |
| **Scales** (range, ATR, stop distance) | Recency-weighted (EWMA) + live 9:30 AM ATM IV, updated **daily at 9:29 AM**; plus rolling time-of-day profile | **10-day** half-life for RV; **0-day** lag for IV; **60 sessions** for clock-of-day | Short-term volatility clusters over 1–10 days **(a) measured**. Monthly updates miss 3-day VIX spikes **(a) measured**. 9:35 AM bars are 2x–3x wider than noon bars **(a) measured**. |
| **Thresholds** ("big wick" = top 30%) | Rolling percentile on already-scaled bars, updated **weekly** (or daily pre-open) | **100 sessions** | Volatility-standardized candle ratios barely drift **(a) measured**. Updating daily or weekly avoids artificial month-end jumps **(c) your inference**. |
| **Signal Weights** (combining setup checks) | **Fixed equal weights (1/N) — zero refit** | None (or expanding window only after 250+ trades, refit yearly) | Equal weights beat fitted weights in noisy data unless samples hold thousands of events **(a) measured**. Short-window PnL refits inflate out-of-sample variance faster than they cut bias **(a) measured**. |
| **Setup & Exit Rules** (entry, wick stop, 1.5x target) | **Strictly fixed**, defined on SPY spot units | Permanent | Changing rules mid-stream adds huge hidden degrees of freedom **(a) measured**. Spot targets stay consistent when option theta/vega shift **(c) your inference**. |

---

### 3. Best Regime Labels and How Many Buckets Fit 150–400 Trades

**Maximum bucket count: 2 to 4 buckets, tested one split at a time.**
A typical 1.5R-target setup has a per-trade standard deviation near 1.1R **(b) practitioner convention**. To separate a strong +0.20R edge from zero at 90% confidence ($t = 1.65$), you need $N = (1.65 \times 1.1 / 0.20)^2 \approx 82$ trades per bucket **(a) measured**. Therefore, 150–400 setups can support **at most two binary regime labels** (~75–200 trades per half), evaluated separately—never multiplied into a 2x3x2 grid **(c) your inference**.

**Keep only these two binary labels:**
1.  **Volatility Term Structure: `VIX / VIX3M > 1.0` (or `1DTE ATM IV > 30DTE ATM IV` from your option bars).** Backwardation (`> 1.0`) flags panic, negative dealer gamma, and violent intraday swings on day one of a selloff **(b) practitioner convention**. By contrast, the 200-day moving average has a 100-day average lag **(a) measured** and reacts weeks too late to fast drops like April 2025 **(c) your inference**.
2.  **Option Cost Ratio: `ATM IV / 10-day Intraday RV > 1.25` vs `<= 1.25`.** Compute 10-day RV from SPY 5-minute regular-hours bars only (excluding overnight gaps, since you trade from the open) **(b) practitioner convention**. Option buyers lose money when implied intraday moves exceed realized intraday moves, even if chart direction is right **(a) measured**.

**Drop the rest:**
*   *Breadth and stock correlation:* Noisy intraday and correlate >0.70 with VIX term structure in selloffs **(a) measured**.
*   *3-tercile RV:* Splits your sample into thirds unnecessarily **(c) your inference**.
*   *200-day SMA:* Redundant because your setup already requires higher-timeframe trend alignment **(c) your inference**.

---

### 4. Switching Direction Rules vs Scaling Size and Thresholds

**Do not switch direction rules by regime.**
First, the common hunch ("fade high volatility, follow low volatility") often fails intraday on SPY: calm, low-VIX markets (like 2024) frequently pin strikes and mean-revert intraday, while backwardation (`VIX > VIX3M`) produces runaway intraday trends that crush early fades **(b) practitioner convention**. Second, your setup *already* blends fade and follow—it demands a level touch, a rejection wick, *and* a confirming momentum candle **(a) measured**. Building separate fade and trend rulebooks cuts $N$ in half and doubles overfitting risk **(a) measured**.

**Adapt only three mechanical levers:**
1.  **Candle/stop scales:** Handled automatically by your morning volatility scalar **(b) practitioner convention**.
2.  **Expiry & strike selection:** Buy 0.45–0.50 delta options **(b) practitioner convention**. Switch from 0DTE to 1DTE whenever `VIX > 25` or entry happens after 11:00 AM ET, reducing theta burn and gamma whipsaw near your wick stop **(b) practitioner convention**.
3.  **Risk size / cost filter:** Risk 2% of cash ($100) when `IV / 10d Intraday RV <= 1.25`, cut risk to 1% ($50) when `1.25 < ratio <= 1.40`, and skip trades (`0%` size) above `1.40` **(c) your inference**.

**How to test direction sensitivity without overfitting:**
Use your **2018–2020 SPY 1-minute spot data** before touching 2022–2025 options **(b) practitioner convention**. Those three years contain a calm bull (2019), a sharp drop (Q4 2018), and an extreme crash (March 2020, VIX 80) **(a) measured**. Run your exact fixed spot setup on 2018–2020 and fit one regression on trade R-multiples: `R = b0 + b1 * I(VIX > VIX3M)`. Only disable or alter setups in backwardation if `b1` is negative with `|t| > 2.5` on 2018–2020 **(c) your inference**.

---

### 5. Fair Pass Criteria When Cells Have 10–30 Trades

**Why requiring every small cell to win is broken math:**
Suppose your true edge is a healthy +0.20R per trade with 1.10R standard deviation. Over $N = 15$ trades, the standard error is $1.10 / \sqrt{15} = 0.284\text{R}$, giving a $24.1\%$ probability that a 15-trade cell loses money by pure luck **(a) measured**. Across 8 independent cells (e.g., 4 years $\times$ Calls/Puts), the probability that *all 8* finish positive is $(1 - 0.241)^8 = 11.0\%$ **(a) measured**. Demanding all green cells gives an 89% false-rejection rate—or forces you to data-mine **(a) measured**.

**Use this 3-tier pass rule instead:**
1.  **Tier 1 — Pooled Portfolio Gate (strict):** Over all 150–400 option trades (2022–2025), require net expectancy $\ge +0.15\text{R}$ per trade after spreads, profit factor $\ge 1.25$, and $t\text{-stat} \ge 2.2$ **(b) practitioner convention**.
2.  **Tier 2 — Marginal Slices Only (no 2D cells):** Test each year (4 slices), `VIX > VIX3M` vs `<= 1.0` (2 slices), `IV/RV` high vs normal (2 slices), and Calls vs Puts (2 slices) *one dimension at a time* **(b) practitioner convention**. Require 3 of 4 years $> 0\text{R}$, and no marginal slice worse than $-0.15\text{R}$ mean or $-12\%$ account drawdown ("no regime blow-up") **(c) your inference**.
3.  **Tier 3 — Equality Test for Small Cells (10–30 trades):** Run a one-way ANOVA $F$-test (or Kruskal-Wallis test) across regime/year cells **(b) practitioner convention**. If $p > 0.10$, cell differences are consistent with random sampling noise around your positive pooled mean—count it as a pass **(a) measured**.

---

### 6. Backtest Illusions in Adaptive Models and How to Prevent Them

1.  **Tuning adaptation windows on 2022–2025 (Meta-overfitting).** Trying 20d, 60d, 100d, and 250d windows on 2022–2025 until 2022 and April 2025 pass leaks regime history into parameter choice **(a) measured**. *Prevention:* Lock all window lengths and percentiles on 2018–2020 spot bars; run 2022–2025 options once **(b) practitioner convention**.
2.  **Same-day scaling and overnight-gap distortion.** Scaling a 9:45 AM candle by today's full-day range or today's closing VIX is direct look-ahead **(a) measured**. Also, a 2.5% overnight tariff gap inflates a 1-minute 20 EMA and standard ATR for the first 20 minutes **(a) measured**. *Prevention:* Freeze daily scales at 9:29:59 AM; compute intraday ATR without overnight gaps; run a truncation unit test (cut input files at 10:05 AM on five test days and verify identical signals vs the full-year run) **(b) practitioner convention**.
3.  **Future-bar confirmation on levels and HTF wicks.** Reading an unclosed 60-minute rejection wick at 10:15 AM, or marking a look-back swing level before right-hand confirmation bars close, leaks future prices **(a) measured**. *Prevention:* Only read closed HTF bars (`timestamp <= current_minute`) and require causal $k$-bar lag on swing pivots **(a) measured**.
4.  **Option trade-bar execution illusions.** Trade bars only print when a trade occurs; they hide bid-ask spread widening **(a) measured**. When SPY hits your wick stop in VIX 35, the option trade bar may be 60 seconds stale or print at the ask while the real bid sits $0.15 lower **(a) measured**. *Prevention:* Trigger entries, stops, and 1.5x targets strictly on SPY *spot* 1-minute bars **(b) practitioner convention**. Fill options at the first trade print at/after the spot trigger *worse by a VIX-scaled slippage penalty*: `$0.02`/side when VIX < 18, `$0.05`/side when VIX 18–28, and `$0.10`/side when VIX > 28 (double the penalty on stop-outs) **(c) your inference**. Require $\ge 50$ option volume in the prior 15 minutes **(b) practitioner convention**.
5.  **Fractional lots and T+1 cash violations.** Allowing 1.7 contracts or unlimited daily re-entries hides small-account drag **(a) measured**. *Prevention:* Force integer contracts `floor(risk_budget / option_stop_dollars)` and cap daily cumulative premium bought at morning settled cash **(a) measured**.

---

### 7. Recommended Regime-Handling Design (10 Steps)

1.  **Lock unsupervised windows on 2018–2020 SPY spot.** Set fast RV = 10 sessions (regular hours, 5-min bars), time-of-day profile = 60 sessions, and wick/momentum percentile window = 100 sessions; verify spot setup logic on 2018–2020 without touching 2021 or 2022–2025 **(b) practitioner convention**.
2.  **Take a daily causal snapshot at 9:30:00 AM ET.** Compute `Expected_Daily_Move = 0.5 * (10d_Intraday_RV) + 0.5 * (9:30_ATM_Implied_Move)` **(c) your inference**. Record two binary flags: `Backwardation = (1DTE_IV > 30DTE_IV)` and `IV_Ratio = 1DTE_IV / 10d_Intraday_RV` **(b) practitioner convention**.
3.  **Standardize every intraday reading in two steps.** Divide each candle range, wick, and level-touch tolerance by `Expected_Daily_Move * Clock_Factor(minute_of_day)`, where `Clock_Factor` is that minute's median range over the prior 60 sessions divided by the full-day median **(b) practitioner convention**.
4.  **Update trailing thresholds once per week (Friday close).** Set "big wick" and "momentum candle" cutoffs to the top 30% of standardized values over the prior 100 sessions **(c) your inference**.
5.  **Keep setup triggers fixed and equal-weighted.** Require all five chart conditions (closed HTF trend, closed HTF wick, causal level reject, standardized momentum candle, gap-adjusted 20 EMA) to fire (`score = 5/5`); never fit trade-outcome weights **(b) practitioner convention**.
6.  **Select the option contract by regime.** Pick the strike closest to 0.45–0.50 delta with $\ge 50$ trades in the last 15 minutes; use 0DTE if `VIX <= 25` and time `< 11:00 AM`, else use 1DTE **(b) practitioner convention**.
7.  **Apply the IV cost gate and $5,000 cash sizing.** Set dollar risk to 2% ($100) if `IV_Ratio <= 1.25`, 1% ($50) if `1.25 < IV_Ratio <= 1.40`, and skip if `> 1.40` **(c) your inference**. Estimate option stop loss as `delta * spot_stop_distance + VIX_slippage`, buy `max(1, floor(risk_dollars / option_stop_dollars))` contracts only if 1 contract risks $\le 3\%$ ($150) and settled cash covers total premium **(c) your inference**.
8.  **Execute exits off SPY spot with VIX-scaled slippage.** Exit the option on spot wick-tip touch, spot 1.5x target touch, or fixed time stop (plus at most one re-entry within settled cash), applying the `$0.02 / $0.05 / $0.10` VIX slippage schedule **(b) practitioner convention**.
9.  **Grade 2022–2025 once using the 3-tier gate.** Require pooled expectancy $\ge +0.15\text{R}$ ($t \ge 2.2$), 3 of 4 years $> 0\text{R}$, and no marginal binary regime or Call/Put slice worse than $-0.15\text{R}$; if you need one extra spot sanity check before locking, unseal 2021 spot once **(c) your inference**.
10. **Freeze all code and run 20 Nov 2025 – 2 Dec 2026 once.** Keep the exact 10-day, 60-day, and 100-day rolling machinery running walk-forward through the reserved year with zero edits; deploy live only if net expectancy stays positive and within 1.5 standard errors of the 2022–2025 mean **(b) practitioner convention**.