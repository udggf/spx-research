## 1. Would I build it this way? Keep vs. Change First

**What I would keep:** Your research hygiene is stronger than almost anything I see at this scale. Rebuilding settlements to 431/432 accuracy, using monthly walk-forward with exponential decay, sealing reserved years for single reads, logging post-hoc choices honestly, and recording live `t0-5 s` order books before risking cash are all habits worth keeping. I also agree with your rule: exhaust forecast edge first; early exits pay Polymarket’s ~1.7¢ taker fee twice and rarely rescue a weak signal.

**What I would change first:** Stop asking one depth-4 tree to learn **known contract mechanics** and **unknown future direction** in the same step.

At `t0-5 s`, 55 of the 60 seconds in the Start TWAP (`[t0-60, t0]`) have *already happened*. Current spot $P_{-5}$ already leads the locked-in part of the Start TWAP by a known mechanical gap:
$$\Delta_0 \approx \frac{55}{60}\left(P_{-5} - \bar{P}_{[-60,-5]}\right)$$
*(Note: your `H60` at `t0-5 s` reaches back to `t0-65 s`, including 5 seconds outside the settlement window—use exact `H55`.)*

Even if future price is a pure coin toss with zero drift, Up wins whenever the *remaining* 15-minute move doesn’t erase $\Delta_0$. That gives a zero-alpha mechanical baseline $p_{\text{mech}} = F(\Delta_0 / \hat{\sigma}_{\text{rem}})$.

Right now, your single XGBoost spends most of its splits reconstructing $\Delta_0 / \sigma$, and blurs two very different things:
1. **Mechanical probability** ($p_{\text{mech}}$), which Polymarket makers can also compute and price.
2. **Model lean**—whether price between `t0-5 s` and `t0+15m` will actually drift Up or Down.

Your instinct to use a two-stage design where *model lean* is explicit is spot-on. Your recent Stage-2 meta-label only failed because it re-used Stage 1’s features on a smaller sample. Separate **mechanics** from **future lean** first (details in Section 4).

---

## 2. Scorecard Design: How to Learn It, and Will It Help?

A scorecard does **not** have to be hand-coded. In statistical modeling, a learned scorecard is an **additive log-odds model** (Weight-of-Evidence logistic regression, L1-penalized monotonic splines, or depth-1 boosted stumps / Explainable Boosting Machine).

**How to build it with zero hard-coded rules:**
1. Group inputs into 6 aligned blocks (flipped to the candidate side): volatility-scaled head start ($\Delta_0/\hat{\sigma}$), late jump share (`last_10s_move` / $\hat{\sigma}$), short-horizon momentum, cross-coin agreement, aggressive order-flow agreement, and vol/basis regime.
2. Inside each walk-forward fold, fit depth-1 XGBoost (`max_depth=1`, monotonic constraints where sensible, L1/L2 regularization) using $\text{logit}(p_{\text{mech}})$ as the starting `base_margin`.
3. Each feature now outputs a learned log-odds curve (multiply by $20/\ln 2$ if you want readable points where +20 pts = 2× odds). Sum the points and convert back to probability; trade when edge clears cost + threshold.

**Where it helps (and where it won’t):**
* **Instead of the depth-4 tree (Low chance: ~20%):** Purely additive scorecards miss real interactions—for example, a late 5-second spike *with* surging spot buy flow continues, while the same spike *without* spot flow snaps back.
* **As a Stage-2 filter on the same inputs (Low chance: ~15%):** Same dead end as your meta-label; no new information.
* **Blended 50/50 with the tree + used as a "Lean Gate" (Good chance: ~60%):** Signal-to-noise on 15-minute crypto bars is tiny (`logloss 0.6878` vs `0.6931` coin-flip). Depth-4 trees overfit noisy corner leaves; an additive learned scorecard extrapolates smoothly. Blending their log-odds 50/50, and requiring the **non-$H$ "lean points" > 0** before firing, cuts false-positive trades.
* **Dev test:** Fit a `max_depth=1` XGBoost on `base_margin = logit(p_mech)` across Jan 2025 – Dec 2026 walk-forward. Test: (a) scorecard alone, (b) 50/50 log-odds blend with your depth-4 tree, and (c) gating trades on positive non-$H$ lean points. Check logloss and worst-month PnL.

---

## 3. Critical Review: What Could Turn +6–8% Paper into ~0% Live?

Five concrete risks stand between your paper numbers and live profit:

1. **The `[t0-30, t0-3)` price proxy (Very high risk—biggest red flag):**
   Highest BUY print over `[t0-30, t0-3)` is neither the executable **ask** nor guaranteed to be at `t0-5 s`. When `H` spikes in the final 15 seconds—precisely when your model loves a trade—prints from `t0-25 s` reflect the *pre-spike* market. By `t0-5 s`, live makers have already lifted the ask. That is almost certainly why `[t0-10, t0+10)` crushed 2024 down to +1.7% and made 2021–22 lose. Also, your dry-run’s `+0.004` gap over 6 *all-weather* windows doesn’t measure adverse selection on the ~5% of *triggered* windows.
2. **Missing volatility in your simulated market price (High risk):**
   Your fitted price uses an `H-bin table` from three days in Dec 2026, unscaled by volatility. Real makers price $H/\sigma$, not raw bps. In quiet years, 5 bp is a huge $H/\sigma$: your vol-aware tree pushes `p_side` up, while your fixed `H-bin` stays cheap and the `0.332` slope only charges you a third of the gap. Notice the pattern: high-vol 2021–22 made +2.0% / +3.3%, while low-vol 2023–24 made +7.2% / +6.5%. Part of 2023–24’s edge is likely your price formula undercharging for low volatility.
3. **Winner’s curse at the `+0.05` cutoff (Medium-high risk):**
   Demanding `p_side >= price + fee + 0.05` selects the ~4% of windows where your model disagrees most with the market. Without post-tree probability shrinkage, extreme leaf estimates run 2–3¢ too optimistic right at that tail.
4. **1-second bar alignment & live latency (Medium risk):**
   Verify that "newest 1s mid at `t0-5 s`" uses `[t0-6, t0-5]`, not `[t0-5, t0-4]` timestamped at bar open. Live, computing features and hitting Polymarket’s CLOB takes ~0.5–1.5 seconds; during fast moves, 1 second of lag eats ~1¢ of edge.
5. **Dev fatigue & bankroll capacity math (Medium risk):**
   Testing candle shapes, meta-labels, half-lives, perp basis, and flow on the same 21 months creates quiet multiple-testing drift. Also check sizing math early: turning $5k into $50k (+$45k/yr) across ~2,000 trades/year requires **+$22.50 net profit per trade**. At a realistic +2.5% live edge, that means **~$900 notional (~1,550 shares) per trade**. Log top-of-book *and* $500 / $1,000 VWAP ask depth in your dry-run recorder now—sweeping thin books can cost 2¢+ of slippage.

---

## 4. Top Five Enhancements (Ranked by Expected Live Gain)

### 1. Split Known Mechanics from Continuous Future Return ("Model Lean")
* **Idea:** Compute exact `H55` and $p_{\text{mech}} = F_{\text{emp}}(\Delta_0 / \hat{\sigma}_{\text{rem}})$, using the trailing empirical distribution of standardized 15-minute moves (captures crypto fat tails better than a normal curve). Then train your tree on a **continuous target**: volatility-scaled *future* move $y = (E - P_{-5}) / \hat{\sigma}_{\text{rem}}$ using Huber loss (binary labels throw away whether Up won by 1 bp or 40 bp!), alongside a classifier with `base_margin = logit(p_mech)`. Require **both** total edge above ask **and** predicted future drift $\hat{y}$ leaning the same way.
* **Likelihood to help:** **High (75%).** Frees tree capacity for true post-`t0` alpha and stops trading pure $H/\sigma$ illusions.
* **Dev test:** On Jan 2025 – Dec 2026 walk-forward, compare logloss/Brier of $p_{\text{mech}}$ alone, v2, and the `base_margin` + Huber regression blend. Check win rate when gating trades on $\hat{y} > 0$ against a vol-adjusted benchmark price ($p_{\text{mech}}$).

### 2. True Two-Stage Model Using Live Polymarket Order Books (Available in Days!)
* **Idea:** Two coins × 96 windows/day = **192 real `t0-5 s` book snapshots a day** (~1,000 a week). Do two things with them:
  1. Immediately replace the `H-bin` price proxy with a model predicting real `t0-5 s` $250-VWAP asks from `logit(p_mech)`, `abs(last_10s_move)`, and `model_lean`.
  2. Once you have ~2,000 windows, build a Stage-2 model that knows **new market information** Stage 1 doesn’t: `p_stage1 - real_ask`, Polymarket spread, Polymarket Up-vs-Down book depth imbalance, and `ask(t0-5) - ask(t0-20)` (catches stale Polymarket makers who haven’t repriced a late spot move yet!).
* **Likelihood to help:** **Very high (80%+)** for translating paper edge to live fills.
* **Dev / dry-run test:** After 7 days of book capture (~1,340 windows), refit the historical ask proxy on real `t0-5 s` asks and re-run Jan 2025 – Dec 2026 walk-forward to see if +8% survives realistic pricing. Cross-validate Stage 2 on captured books predicting `outcome - real_ask - fee`.

### 3. Final-60-Second Microstructure, Spot-vs-Perp Lead, & Cross-Coin Lag
* **Idea:** 1-minute TA (RSI, wicks) has almost no edge over 15 minutes. Focus on who is crossing the spread right before `t0`:
  * Signed `aggTrades` order-flow imbalance over last 5s / 15s / 60s, split into large vs. small trade sizes.
  * Binance L2 top-10 book imbalance at `t0-5 s`.
  * *Change* in Coinbase-minus-Binance spot gap and Spot-minus-Perp basis over the last 60s (Coinbase spot-led moves persist; perp-only spikes fade).
  * Beta-adjusted cross-coin lag: `r_30s(coin) - beta * r_30s(other_coin)` (laggard catches up in minutes 1–5).
* **Likelihood to help:** **Medium-high (65%).**
* **Dev test:** Add one block at a time to the post-`t0` return regression ($E - P_{-5}$) on dev walk-forward. Keep only inputs that improve rank correlation (IC) and logloss on *both* BTC and ETH.

### 4. Dedicated 15-Minute Volatility Forecast (HAR-RV + Intraday Seasonality)
* **Idea:** Under the TWAP rule, a 15% error in $\hat{\sigma}$ misprices `p_side` by 1.5–2.5¢ whenever $|H|$ is large. Replace raw `60m vol` with a dedicated volatility forecast predicting future 15-minute variance from 5m / 15m / 60m / 240m vol, **jump vs. continuous vol** (single-minute blowoff spikes revert fast; steady vol persists), time-of-day diurnal curve (US equity open surge), and `minute_of_hour` (`:00` hourly/funding opens are noticeably wilder than `:15` or `:45`).
* **Likelihood to help:** **Medium-high (65%).**
* **Dev test:** Measure out-of-sample $R^2$ on future 15-minute log-volatility vs. trailing 60m vol on dev, then plug $\hat{\sigma}_{\text{HAR}}$ into $p_{\text{mech}}$ and measure the direct drop in logloss.

### 5. Post-Blend Probability Calibration in the Trade Tail
* **Idea:** Blend the learned additive scorecard (Section 2) 50/50 with the residual depth-4 tree, then fit trailing 3-month Platt scaling (`logit(p_cal) = a + b * logit(p_raw)`) so a predicted 63% actually wins 63% in the top-disagreement bucket.
* **Likelihood to help:** **Medium (55%).** Modest logloss gain, strong protection against overpaying the ask.
* **Dev test:** Check reliability curves (predicted `p_side` vs. actual win rate) specifically inside the top 5% of `p_side - p_mech` windows across dev months before and after Platt shrinkage.