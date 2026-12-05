### 1. Synthesis of All Evidence: Where Real Edge Exists vs. Where None Exists

Reading every preregistered run, control, feature-quintile diagnostic, and live-trading clue together reveals a single unifying picture. As a long-only SPY option buyer, you pay two structural taxes on every trade: **the Volatility Risk Premium (VRP)**—empirically ~11% of option price on an unconditional intraday hour—and **execution friction**—2.0% to 4.5% round-trip at realistic spreads. Thus, an unconditional option buyer starts roughly **-13% to -15% in the hole** (or ~-5.2% on short intraday holds before extreme tail truncation). Even a real directional ML signal—such as your 34-input every-minute tree beating random by +3.7 percentage points—still loses money (-1.5%/trade) if deployed into average option pricing.

An SPY option buyer can only make money when **(a) the VRP headwind shrinks near zero** and **(b) a genuine structural underlying drift or liquidity trap provides directional skew**, without **(c) artificially truncating the option’s right-tail gamma convexity**.

#### A. Strong Evidence of Capturable Edge (0DTE to ~14 DTE)

1. **High-VIX / Backwardation Equity Risk Premium (1DTE to ~14 DTE Calls — Proven)**
   * **The evidence:** Dip-buy v2.0 works (+35% of premium/trade, ~8/year), and Fable’s matched-VIX control in the VIX post-peak study *proved the exact mechanism*: when `VIX >= 20` and `VIX/VIX3M >= 1`, unconditional matched-VIX days deliver **+0.82% over 5 sessions** on SPY (replicated across both 1993–2009 and 2009–2020), roughly 4x normal 5-day drift.
   * **Companion edge:** VIX’s own 5-day change is strongly predictable out-of-sample ($r = 0.31$ in 2022–2025), and the daily VIX/SPY 5-day directional model (OOS AUC 0.54) lifted even intraday setups from `0.00 R` to `+0.07 R`.
   * **How an option buyer captures it without dying to vega crush:** In acute fear (`VIX >= 20`, `VIX/VIX3M >= 1`), VIX mean-reverts downward ($r = 0.31$) *at the exact same time* SPY rebounds (+0.82% / 5d). Long-dated OTM calls suffer vega crush when VIX falls, which is why your 33-trade dip-buy study hinted at two structural truths: **(i) holding shorter-dated (3DTE–10DTE) calls to expiry** converts payoff to pure intrinsic delta ($\max(0, S_T - K)$), immunizing the trade against terminal vega crush, and **(ii) conditioning entry on option implied vol vs. forecasted realized vol** prevents overpaying peak panic IV.

2. **Step B ("Coming Move vs. Option Price") as a Volatility-Cheapness Gatekeeper (0DTE / 1DTE — Proven Conditioning Signal)**
   * **The evidence:** Inside the v3 tree breakdown (2022–2025 OOS), Step B was the single strongest separator: **+0.17 R vs. -0.04 R on SPY**, and **+3.0% vs. -4.1% on the option** at opening-trade fills (a **7.1 percentage point** OOS option return spread). Even directionlessly across all hours, its top tenth lifted expected payoff from ~0.89 of option price (-11% VRP) to **0.97–0.98 of option price** (-2% to -3% VRP).
   * **Why it matters:** Step B compresses the VRP tax from -11% down to ~-2%, AND positively selects coiled pre-expansion states (+0.17 R directional follow-through) rather than post-move IV bloat (-0.04 R). In v3 it stalled at +3.0% gross (~0% net after a 3% spread) only because v3 triggered on dead `0.00 R` static levels and capped winners at `1.5 R` / `20 minutes`, amputating option convexity.

3. **Morning Volatility Window Over Midday Chop (0DTE / 1DTE Timing — Proven)**
   * **The evidence:** v4-B showed the unconditional 09:35 drive earned `+0.05 R` while the identical rule at 12:00 lost **`-0.17 R`** (a `+0.22 R` structural gap). Conversely, v3’s open module *fading* 1-minute wicks at levels 09:32–09:40 lost **`-0.24 R`**.
   * **Interpretation:** Morning order flow (09:30–11:00) exhibits genuine range expansion after initial liquidity sweeps—so fading early moves gets run over (`-0.24 R`), whereas midday breakouts mean-revert (`-0.17 R`).

4. **Stop-Sweep & Fast Same-Side Reclaim / "Re-Entry" (0DTE / 1DTE — Strongest Directional Lead, Under-Powered)**
   * **The evidence:** Three independent facts point to the exact same microstructure phenomenon:
     1. The owner’s live track record shows **+$12,231 across 76 real re-entries** (specifically quick re-entries after failed calls).
     2. Preregistered v4-B same-side re-entries (stopped before 10:15, reclaimed within 10m) delivered **+0.80 R** in 2019–2020 (though $n = 13$, and 6–10/yr in 2022–2025).
     3. In 2018–2020, higher-timeframe rejection wicks on the trade’s side leaned significantly the **wrong way (-0.13 R, $t = -3.0$)**, and v4-B’s initial opening entry got stopped out **52% of days**.
   * **Synthesis:** Obvious retail stops placed just past wicks and opening ranges *get hunted first* (`-0.13 R`, 52% stop rate). When a stop-sweep fails to follow through and snaps back within 10 minutes, offside shorts/breakout-sellers are trapped and fuel an outsized impulse (`+0.80 R`). Crucially, you do **not** need to lose real money on Trade #1 to buy Trade #2: Trade #1 can be tracked virtually, deploying option capital *only* on the reclaim. *(Note: multi-day 2-day/weekly high-low touches also showed +0.22 to +0.36 R on $n=13\text{–}35$; too sparse alone, but natural liquidity-pool inputs when swept and reclaimed.)*

---

#### B. Strong Evidence of NO Edge (Permanently Closed)

1. **Static Intraday Horizontal Levels ($5 round numbers, PDH/PDL, static ORB bounces):** 1,764 real setups = `0.00 R` (`-1.6%` optimistic option); shifted **fake levels = `+0.08 R`** (`+0.6%` optimistic option). Earlier round-number touches, breakout re-entries at static levels, and level bid/ask tests all failed. Intraday static lines carry zero edge.
2. **Candlestick Wick-Rejection + Confirmation-Bar Rules:** Failed across single wicks, wick $\times$ momentum, learned wicks, v3’s 40%-wick / 50%-body trigger, and open 1m wicks (`-0.24 R`). Worse, HTF rejection wicks predicted the *opposite* direction (`-0.13 R`, $t = -3.0$) because visible wick tips are liquidity magnets to be swept, not walls to hide stops 3 cents behind.
3. **1-Hour Trend Agreement as an Intraday Filter:** Top fifth `-0.08 R` vs. bottom fifth `-0.03 R` in v3 OOS. Buying intraday pullbacks purely because the 1-hour trend agrees buys local exhaustion.
4. **Waiting for a "Post-Peak VIX Turn" on Multi-Day Calls:** Waiting for VIX to fall 7% off its 10-day high with SPY > 5d SMA and RSI recovery returned `+0.28%` vs. **`+0.82%` on matched VIX-level days** (replicated in 1993–2009 and 2009–2020). Waiting for technical "safety" forfeits two-thirds of the fear rebound.
5. **Tight Profit Caps (1.5R) + 20-Minute Time Stops on Long Options:** Long options have convex right-tail payoffs ($\Delta S^2$ gamma) paid for via upfront theta/VRP. Capping gains at `1.5 R` turns a convex asset into a linear capped bet while leaving left-tail theta/stop losses intact.
6. **Training Trees Directly on Pessimistic-Fill Option PnL (Cold-Started in 2022):** Minute high-to-low fill penalties (-14% mean, 10.6% gap) charge 60 seconds of underlying SPY delta movement as "spread," drowning real signal in noise and teaching regularized trees to predict `< 0` almost everywhere (standing aside for all but 14 trades).

---

### 2. Primary Short-Term (0DTE / 1DTE) Test Design: `v5 — Morning Impulse Sweep-Reclaim + Implied-Move Pricing Gate`

This design follows every piece of surviving evidence while respecting the owner’s requirements (holistic multi-TF context, learned weights rather than hardcoded indicator cutoffs, regime awareness, monthly refit) and Fable’s strict falsification standards.

#### A. Two-Stage Architecture (Solving v3’s Cold-Start & Noisy-Target Collapse)
Option trade bars begin in **Jan 2022**, whereas SPY 1-minute + VIX/VIX3M exist from **2018** (`2021` remains strictly sealed). If a monthly-refit learner predicts option PnL directly, it starts Jan 2022 with zero training data and tries to learn Black-Scholes nonlinearities from noisy fills. Instead, we separate **underlying distribution forecasting** (learned on SPY + VIX from 2018 onward) from **option valuation** (exact Black-Scholes using the observed pre-decision option price):

* **Head 1 ($\hat{\mu}_{\text{dir}}$ — Expected Signed SPY Return over Holding Window):** L2-regularized Ridge regression (penalty $\lambda$ selected by expanding purged time-series CV) predicting signed percentage SPY move $\frac{d \cdot (S_{\text{exit}} - S_t)}{S_t}$ conditional on a candidate event.
* **Head 2 ($\hat{\sigma}_{\text{move}}$ — Step B Forecasted Realized Move Scale):** L2-regularized Ridge regression predicting $\sqrt{(S_{\text{exit}} - S_t)^2 / S_t^2}$ over the exact remaining window $[t, t_{\text{exit}}]$.
* **Monthly Refit Schedule:** Pre-trained on `2018–2020` (warm start of ~3 years on Jan 3, 2022; `2021` excluded), then refit on the first trading day of every month across `2022–Nov 2025` using an expanding window (`2018–2020` + all completed months of `2022–t`) with exponential half-life weighting of 18 months so recent regimes carry higher weight without discarding crash memory.
* **Exact Option Expected-Value Gate at Decision Minute $t$:** Given candidate contract $(K, \tau)$ and its observed trade close $P_{t-1}$ at minute $t-1$, invert entry implied volatility $\sigma_{\text{imp}, t-1}$ via Black-Scholes. Evaluate expected option value at $t_{\text{exit}}$ via 5-point Gauss-Hermite quadrature over $r_{\text{SPY}} \sim \mathcal{N}(d \cdot \hat{\mu}_{\text{dir}},\, \hat{\sigma}_{\text{move}}^2)$ holding $\sigma_{\text{imp}, t-1}$ constant (and floored at intrinsic if held to expiry), net of the honest round-trip spread floor $\delta_{\text{leg}}$:
  $$\widehat{\text{EV}}_{\text{net}}(K, \tau) = \frac{\mathbb{E}\!\left[\text{BS}(S_t e^{r_{\text{SPY}}}, K, \tau_{\text{exit}}, \sigma_{\text{imp}, t-1}) - \delta_{\text{leg}}\right]}{P_{t-1} + \delta_{\text{leg}}} - 1$$
  This prices theta decay, gamma convexity, Step B vol mispricing ($\hat{\sigma}_{\text{move}}$ vs. $\sigma_{\text{imp}, t-1}$), and directional edge ($\hat{\mu}_{\text{dir}}$) in one exact, parameter-free equation—and naturally compares **0DTE vs. 1DTE** at every timestamp.

#### B. Event Specification ("Virtual Stop-Sweep & Fast Reclaim")
Monitored strictly during the morning expansion window **09:35 to 11:00 ET** (max 2 executed trades/day, max 1 open position at a time):
1. **Virtual Setup (Trade #1 — Cost $0):** Any 5-minute bar closing at $t_0 \in [\text{09:35}, \text{10:50}]$ (Bar #1 at `09:35` is the `09:30–09:35` Opening Range bar!) with directional body $|C_{t_0} - O_{t_0}| \ge 0.50(H_{t_0} - L_{t_0})$ and bar range $\ge 0.50 \times \text{MedRange}_{5\text{m}, 20\text{d}}$ registers a virtual commitment in direction $d = \text{sign}(C_{t_0} - O_{t_0})$:
   * Virtual Entry $= C_{t_0}$; Virtual Stop $S_{\text{stop}} = L_{t_0} - 0.00005 \cdot S_{t_0}$ (if $d=+1$) or $H_{t_0} + 0.00005 \cdot S_{t_0}$ (if $d=-1$). *(Basis-point buffer replaces v3’s hardcoded `$0.03` / `$0.25–$1.50` clamps, which distorted risk 2.4x between SPY $250 in 2018 and SPY $600 in 2025.)*
   * Virtual Risk $R_1 = |C_{t_0} - S_{\text{stop}}|$, clamped to $[0.5, 2.0] \times \text{MedRange}_{5\text{m}, 20\text{d}}$. Only one active virtual setup per direction $d$ at a time (replaced if a newer valid impulse forms before a sweep).
2. **Stop-Sweep (Intrabar Shakeout):** Within 15 minutes of $t_0$, SPY 1-minute price breaches $S_{\text{stop}}$ intrabar, *without* breaching the structural collapse bound $S_{\text{stop}} - d \cdot 0.75 R_1$ (distinguishing a stop-hunt from a genuine crash). Let $S_{\text{sweep}}$ be the extreme 1-minute low ($d=+1$) or high ($d=-1$) achieved during the breach.
3. **Fast Reclaim (Decision Timestamp $t \le \text{11:00 ET}$):** Within **10 minutes** of the first breach of $S_{\text{stop}}$, either a 5-minute bar OR two consecutive 1-minute bars close back past $S_{\text{stop}} + d \cdot 0.25 R_1$ in direction $d$.
   * At decision timestamp $t$ (close of bar $t-1$), compute $\widehat{\text{EV}}_{\text{net}}$ for eligible **0DTE** and **1DTE** contracts; take $\arg\max_{\tau \in \{0,1\}} \widehat{\text{EV}}_{\text{net}}$ if and only if $\max \widehat{\text{EV}}_{\text{net}} \ge +0.025$ (+2.5% net safety margin above honest costs).

#### C. The 12 Standardized Continuous Inputs (Aligned with Owner’s Lookbacks, Zero Dead Features)
All inputs computed strictly at $t$ (close of bar $t-1$), winsorized at $\pm 3.5\sigma$ on the training window:
* **1m / 5m Whole-Day Microstructure (5 inputs):**
  1. `sweep_depth_norm`: $|S_{\text{sweep}} - S_{\text{stop}}| / R_1$ (shallow stop-tap vs. deep flush).
  2. `reclaim_latency_min`: Minutes from first breach of $S_{\text{stop}}$ to reclaim close $t \in [1, 10]$.
  3. `reclaim_impulse_vol`: Signed reclaim move $(C_{t-1} - S_{\text{sweep}})/R_1 \times$ (reclaim volume / 20-day median volume at clock minute $t$).
  4. `day_vwap_ema_z`: Signed distance $d \cdot (S_t - \text{EMA}_{5\text{m},20}) / \text{ATR}_{5\text{m},20}$ plus signed session VWAP side (whole-day intraday trend/extension).
  5. `mins_since_open`: $(t - \text{09:30}) / 90$ (allows smooth morning decay weighting).
* **1h / 4h Multi-Day Context — 2 to 3 Days (2 inputs):**
  6. `htf_2d_loc`: Signed location $d \cdot \left(\frac{2(S_t - L_{2\text{d}})}{H_{2\text{d}} - L_{2\text{d}}} - 1\right) \in [-1, +1]$ (replaces dead 1h trend agreement with mean-reversion/extension context).
  7. `multi_day_sweep_flag`: Continuous proximity/breach indicator $\exp(-\text{dist}(S_{\text{sweep}}, \text{Extreme}_{2\text{d}/5\text{d}}) / \text{ATR}_{5\text{m}})$ capturing whether the sweep just cleared a 2-day or weekly high/low (the `+0.22 to +0.36 R` sub-cluster in v3).
* **Daily 1-Week Context (2 inputs):**
  8. `daily_5d_ema_z`: $d \cdot (S_t - \text{EMA}_{\text{1d},5}) / \text{ATR}_{\text{1d},14}$ (1-week momentum/stretch).
  9. `call_vs_put_sign`: $d \in \{+1, -1\}$ interacted with `vix_level` (explicitly allows asymmetric learning if failed-call re-entries outperform failed-put re-entries!).
* **Regime & Pretrained Macro/Vol Context (3 inputs — shared across Heads 1 & 2, plus realized vol lags in Head 2):**
  10. `vix_level_log`: $\ln(\text{VIX}_{d-1})$ (prior daily close, or pre-open VIX print if timestamped cleanly).
  11. `vix_term_slope`: $\text{VIX}_{d-1} / \text{VIX3M}_{d-1}$ (backwardation stress vs. contango calm).
  12. `vix_5d_spy_score`: $d \cdot (\hat{p}_{\text{SPY\_5d\_up}} - 0.50)$ from the frozen OOS daily VIX/SPY model (`+0.07 R` intraday lift in v3) and `vix_5d_chg_hat` ($r = 0.31$ OOS) + `rv_open_to_t` + `rv_5d_same_window` in Head 2.

#### D. Option Selection by Moneyness (No Quotes)
At decision timestamp $t$ (spot $S_t$):
1. **Expiry Candidates:** Nearest same-day expiry ($\tau = 0$ trading days) and next-expiry ($\tau = 1$ trading day; note that prior to Nov 2022 when SPY traded Mon/Wed/Fri expiries only, $\tau \in \{0, 1, 2\}$ trading days maps cleanly to the front and second expiry without calendar bias).
2. **Strike Rule:** Select Call ($d=+1$) or Put ($d=-1$) strike $K$ minimizing $|K - S_t|$ (nearest ATM $1 strike) subject to **pre-decision liquidity & tick-floor guards**:
   * Contract must have $\ge 1$ trade in bar $t-1$ AND trades in $\ge 3$ of the 5 minutes $[t-5, t-1]$.
   * Pre-decision close $P_{t-1} \ge \$0.60$. If ATM strike has $P_{t-1} < \$0.60$ (low-VIX late morning 0DTE), step 1 to 2 strikes ITM until $P_{t-1} \ge \$0.60$ (so a $0.015–$0.02 half-spread never exceeds ~3% per leg). If neither contract meets liquidity guards, skip trade.

#### E. Fills from 1m Trade Bars with an Honest Spread Floor
Decision completes at $t$ (end of minute $t-1$). Entry executes in minute $t$ (`Open` of bar $t$, $O_{\text{opt}, t}$; if bar $t$ has zero prints, use $O_{\text{opt}, t+1}$; if no print in $t$ or $t+1$, mark unfilled/no-trade).
* **Primary Honest Friction Per Leg (Matching Fable’s 2.0%–4.5% Round-Trip Benchmark):**
  $$\delta_{\text{leg}}(P) = \max(\$0.015,\; 0.015 \cdot P) + \$0.004 \text{ (exchange/reg fees)}$$
  $$P_{\text{buy}} = O_{\text{opt}, t} + \delta_{\text{leg}}(O_{\text{opt}, t}), \qquad P_{\text{sell}} = \max\!\left(0,\; O_{\text{opt}, t_{\text{exit}}} - \delta_{\text{leg}}(O_{\text{opt}, t_{\text{exit}}})\right)$$
  *Check at median $P = \$1.45$:* $\delta_{\text{leg}} = \$0.0218 + \$0.004 = \$0.0258/\text{leg} \implies \$0.0515$ round-trip = **3.55% of premium** (right in the center of Fable’s 2.0%–4.5% range, rising to ~4.8% on a $0.80 option).
* **Mandatory 3-Tier Sensitivity Reporting:** Report side-by-side: (1) Raw `Open`-to-`Open` (0% added friction, for direct parity with v3’s `-1.6%` / `+3.0%`), (2) **Primary Honest Fill (~3.55% RT)**, and (3) **Stress Spread Floor** ($\max(\$0.025, 0.0225 \cdot P) + \$0.004 \approx 5.1\%$ RT).

#### F. Exits (Preserving Right-Tail Convexity)
* **Structural Invalidation Stop:** SPY 1-minute *close* beyond the sweep extreme $S_{\text{sweep}} - d \cdot 0.00005 \cdot S_t$ (risk $R_{\text{trade}} = |S_t - S_{\text{sweep}}|$). If the stop-sweep low/high breaks *a second time*, trapped-trader thesis is dead; exit option at next minute’s $O_{\text{opt}} - \delta_{\text{leg}}$.
* **Time Exit (Zero Profit Cap):** Exit at **11:30 ET** (proven superior to 15:55 in v4-B and avoids midday chop + afternoon 0DTE theta cliff), with a minimum 30-minute window for entries between 10:31 and 11:00 (so latest possible exit is 11:30 ET; tighten entry cutoff to **10:45 ET** so every trade gets 45–120 minutes to expand before 11:30 ET!). **No 1.5R profit target**—winners run uncapped to 11:30 ET.

#### G. Five Preregistered Controls
1. **Unfiltered Raw Event Control:** Trade *every*