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

---
# (continuation, second call)

valid morning Sweep-Reclaim event ($t \in [\text{09:35}, \text{10:45 ET}]$) in direction $d$ without the ML/Black-Scholes $\widehat{\text{EV}}_{\text{net}}$ gate (buying the nearest liquid ATM 0DTE contract, or 1DTE if 0DTE $P_{t-1} < \$0.60$). Isolates raw structural event edge from model selection.
2. **Initial Impulse ("Trade #1") Control:** Buy the option directly on the initial 5-minute impulse bar close $t_0$ (stop at $S_{\text{stop}}$, exit 11:30 ET) instead of waiting for the stop-sweep and reclaim. Directly tests whether waiting for the shakeout beats chasing the first breakout (which suffered a 52% stop rate in v4-B).
3. **Opposite-Side (Anti-Signal) Option Control:** At the exact timestamps $t$ selected by v5, buy the **opposite** ATM contract (Put when $d=+1$, Call when $d=-1$) with mirrored SPY stop distance $R_{\text{trade}}$ and 11:30 ET exit. Because both sides pay identical VRP and spread friction at the exact same clock minute, `v5 minus Opposite-Side` isolates pure directional + skew alpha under real option pricing.
4. **Midday Time-Shift Control (11:30–13:15 ET $\to$ 14:00 ET Exit):** Run the exact same Sweep-Reclaim trigger and frozen model coefficients on midday 5-minute bars. Given v4-B’s `-0.17 R` midday decay, v5 must materially outperform midday (`p < 0.05` difference); if midday performs equally well or better, the morning liquidity-sweep thesis is falsified.
5. **Head-1-Only vs. Head-2-Only Ablation Control:** Run (a) $\hat{\mu}_{\text{dir}}$ with $\hat{\sigma}_{\text{move}}$ fixed at unconditional historical mean vs. (b) Step-B $\hat{\sigma}_{\text{move}}$ with $\hat{\mu}_{\text{dir}} = 0$. Proves each head contributes incremental OOS net option return rather than dead complexity.

#### H. Sample Size & Statistical Power Calculation
* **Expected Candidate & Trade Counts:** Across the 15 morning 5-minute bars (`09:35–10:45 ET`), ~6–8 bars/day meet the directional impulse rule, and ~6%–9% undergo a bounded stop-sweep followed by a $\le 10\text{m}$ reclaim. That yields **0.35 to 0.55 raw events/day** (~90–140/year):
  * `2018–2020` Warm-Start Pre-Training Set: **$N_{\text{pre}} \approx 270\text{–}420$ SPY events**.
  * `Jan 2022 – 19 Nov 2025` OOS Option Evaluation Set (~975 trading days): **$N_{\text{raw}} \approx 340\text{–}530$ raw events**.
  * After the $\widehat{\text{EV}}_{\text{net}} \ge +0.025$ gate (expected pass rate ~35%–45%): **$N_{\text{exec}} \approx 140\text{–}230$ executed option trades** (~36–60 trades/year, or ~3–5/month—active enough to compound, selective enough to avoid VRP bleed, and 10x–16x larger than v3’s 14 trades).
* **Minimum Detectable Effect (MDE):**
  * **SPY Underlying Stage ($N_{\text{raw}} = 400$, uncapped morning hold $\sigma_R \approx 1.35 R$):** Standard error $\text{SE}_R = 1.35 / \sqrt{400} = 0.0675 R$. At one-sided $\alpha = 0.05$ ($z = 1.645$) and $80\%$ power ($z = 0.842$), $\text{MDE}_{80\%} = 2.487 \times 0.0675 R = \mathbf{+0.168 R}$ on raw events (and **$+0.25 R$** on a gated subset of $N = 180$).
  * **Option Stage ($N_{\text{exec}} = 180$, uncapped 45–115m option return SD $\sigma_{\text{opt}} \approx 52\%$ of premium):** Day-clustered $\text{SE}_{\text{opt}} \approx 52\% / \sqrt{180} = 3.88\%$. Thus, $\text{MDE}_{80\%} = 2.487 \times 3.88\% = \mathbf{+9.6\%}$ net return on premium per trade (and $t \ge 2.0$ requires **$\ge +7.8\%$ net per trade**).

#### I. Preregistered Two-Gate Pass Rule (One-Shot on `2022 – 19 Nov 2025`)
To advance to live capital or touch the sealed vault (`Nov 2025 – Oct 2026`), v5 must pass **all** criteria simultaneously:
1. **Stage 1 Gate (SPY `2018–2020` Check Before Opening Option Bars):** Raw morning Sweep-Reclaim events achieve mean $> +0.10 R$ ($t \ge 1.8$, day-clustered) AND beat both Trade #1 Control and Midday Control. *(If Stage 1 fails on `2018–2020`, stop immediately—option bars are not even queried.)*
2. **Stage 2 Primary Option Gate (`Jan 2022 – 19 Nov 2025` OOS at Primary Honest Fills):**
   * Executed trade count $N_{\text{exec}} \ge 120$ ($\ge 30$/year average; prevents a v3-style 14-trade collapse).
   * Mean net option return **$\ge +6.0\%$ of premium per trade** with day-clustered bootstrap **$p < 0.025$ ($t \ge 2.0$)** at Primary Honest Fills (~3.55% RT cost), AND **$> +3.5\%$ net** under the Stress Spread Floor (~5.1% RT cost).
   * Beats Opposite-Side Control by $\ge +12$ percentage points ($p < 0.01$) and Unfiltered Raw Event Control by $\ge +4$ percentage points.
   * **Regime Breadth:** Positive cumulative net option PnL in **at least 3 of the 4 calendar years** (`2022, 2023, 2024, 2025`), with no single calendar year contributing $> 55\%$ of total profit.

#### J. Mandatory Regime & Diagnostic Reporting Table
Every test output must print a standardized disaggregation table (no cherry-picked sub-slices):
1. **By Calendar Year:** `2018, 2019, 2020` (SPY $R$) and `2022, 2023, 2024, 2025` (SPY $R$, Raw Open-to-Open %, Primary Honest %, Stress %, Win %, Avg Winner / Avg Loser, Max Consecutive Losses).
2. **By Volatility & Term-Structure Regime:** VIX terciles (`< 16` low-vol grind, `16–22` normal, `> 22` stress) and `VIX/VIX3M >= 1.0` (backwardation) vs. `< 1.0` (contango).
3. **By Macro Trend:** `SPY > 200d SMA` (bull) vs. `SPY <= 200d SMA` (bear).
4. **By Contract Structure:** `0DTE` vs. `1DTE` chosen by the BS-EV gate; `Calls` ($d=+1$) vs. `Puts` ($d=-1$).
5. **Monotonicity Quintiles:** OOS quintile spread (Q5 vs. Q1) for Head 1 ($\hat{\mu}_{\text{dir}}$), Head 2 ($\hat{\sigma}_{\text{move}} / \sigma_{\text{imp}}$), and combined $\widehat{\text{EV}}_{\text{net}}$.

#### K. Hard Stop / Kill Rules
* **Research Kill Rule:** If raw morning Sweep-Reclaim events fail Stage 1 (`< +0.10 R` in `2018–2020`) OR if Stage 2 (`2022–2025` OOS) yields `< +2.0%` net at Primary Honest Fills while Q5 of $\widehat{\text{EV}}_{\text{net}}$ also fails to clear `+4.0%` net, **permanently retire reactive candle/stop-sweep 0DTE entry triggers**. At that point, the evidence will be conclusive across >7 preregistered architectures that 1m/5m price-action patterns on SPY cannot overcome intraday VRP + spread, and all short-term effort shifts exclusively to multi-day VIX/fear options (`1DTE–14DTE`).
* **Live / Walk-Forward Kill Rule:** Once deployed, halt trading and audit if trailing 30-trade net option return falls `> 2.0` standard errors below OOS expectation (i.e., worse than `-8%` mean per trade over 30 trades) or strategy drawdown hits `-25%` of allocated sleeve capital.

---

### 3. Testing the Owner’s Re-Entry Habit Properly with Sufficient Power

The gap between the owner’s live record (**+$12,231 across 76 real re-entries**) and v4-B’s preregistered check (**+0.80 R on only 13 cases in 2019–2020; 6–10/yr in 2022–2025**) happened because v4-B accidentally stacked **four severe sample-choking bottlenecks** onto the idea:
1. It allowed only **one** Trade #1 per day (the `09:30–09:35` bar), ignoring every impulse from `09:40` onward.
2. It required a **full 5-minute candle close** beyond `entry -/+ R` to register the stop-out, whereas real traders (and tight stops) get stopped **intrabar** on wick sweeps.
3. It required a **full 5-minute candle close back past the original entry** within 10 minutes—meaning a 5-minute close out and a 5-minute close back left almost zero clock minutes to qualify.
4. It did not isolate the owner’s stated asymmetry: *"a quick re-entry after a failed call."*

#### A. Separating the Core Structural Mechanism from Accidental Bottlenecks
To broaden the trigger so it fires **100–250 times per year** *without turning it into generic dip-buying or random mean reversion*, every valid re-entry must satisfy **four non-negotiable structural invariants**:

1. **Invariant 1 — Prior Directional Commitment (Establishes Trapped Traders):** Before a "re-entry" can exist, there must be a clear initial impulse (Trade #1) where directional traders just committed and placed a concentrated stop cluster. Without Trade #1, buying a bounce is just catching a falling knife.
2. **Invariant 2 — Bounded Stop-Cluster Sweep (Shakeout, Not Trend Collapse):** Price must cross the exact mechanical stop level of Trade #1 (`intrabar` or `1m close`—matching how real stops trigger), flushing weak hands, **but** must not drop further than $0.75 R_1$ past that stop. A flush of $2.5 R_1$ past the stop is a genuine trend reversal, not a stop hunt.
3. **Invariant 3 — Urgency / Fast Recovery ($\le 10$ Minutes):** Trapped breakout-sellers / stop-hunters only fuel an explosive squeeze when they are immediately underwater. Once price breaches $S_{\text{stop}}$, it must reclaim $S_{\text{stop}} + d \cdot 0.25 R_1$ (on two consecutive 1m closes or one 5m close) within **1 to 10 minutes**. A recovery 45 minutes later is a slow base, *not* a re-entry squeeze.
4. **Invariant 4 — Non-Overlapping Cooling Period:** Once a re-entry fires (or fails its structural sweep low/high), lock out same-side setups for 20 minutes so a choppy range cannot fire 5 correlated signals on the exact same cluster.

#### B. Generalized "Any-Intraday-Stop-Out" Definition & Preregistered 3-Tier Expansion Matrix
Run this **exact nested matrix on `2018–2020` SPY (zero option-bar peeking)** to measure sample size $N$, mean $R$, and $t$-statistic as scope widens, split cleanly by **Calls ($d=+1$) vs. Puts ($d=-1$)**:

| Scope Tier | Virtual Trade #1 Definition (Cost $0) | Stop-Out Trigger | Fast Reclaim Trigger ($\le 10\text{m}$) | Exit Rule | Expected `2018–2020` $N$ | MDE ($80\%$ Power) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Open-Window Impulse** (`09:35–10:15`) | 09:35 ORB bar OR any 5m impulse bar ($\text{body} \ge 0.5\text{ range}$, $\text{range} \ge 0.5 \text{ MedRange}_{20\text{d}}$) | Intrabar breach of $L_{t_0} - 0.5\text{bp}$ (Calls) / $H_{t_0} + 0.5\text{bp}$ (Puts), depth $\le 0.75 R_1$ | $2\times 1\text{m}$ closes or $1\times 5\text{m}$ close past $S_{\text{stop}} + d \cdot 0.25 R_1$ | Stop: $S_{\text{sweep}}$; Time: `11:30 ET` | ~140–190 (~50–65/yr) | $+0.24 R$ |
| **Tier 2: Full Morning Session** (`09:35–11:00`) *(Used in v5)* | Same 5m impulse rule OR break of rolling 15m swing high/low that reverses | Same bounded intrabar sweep | Same fast reclaim | Stop: $S_{\text{sweep}}$; Time: `11:30 ET` (min 45m hold) | ~280–420 (~95–140/yr) | **$+0.17 R$** |
| **Tier 3: All-Day Intraday Stop-Outs** (`09:35–14:30`) | Any 5m impulse bar OR 30m swing high/low breakout across the session | Same bounded intrabar sweep | Same fast reclaim | Stop: $S_{\text{sweep}}$; Time: $\min(t + 90\text{m}, \text{15:45 ET})$ | ~650–950 (~220–315/yr) | **$+0.11 R$** |

#### C. Three Falsification Controls Specific to the Re-Entry Study (`2018–2020`)
1. **Call vs. Put Asymmetry Test:** Because SPY exhibits positive drift and sharp short-covering squeezes on failed breakdowns (matching the owner’s *"quick re-entry after a failed call"*), explicitly test $H_0: \mu_{\text{Call Re-Entry}} = \mu_{\text{Put Re-Entry}}$. If Calls earn `+0.30 R` (`t > 3.0`) while Puts earn `-0.02 R`, restrict `v5` to **Call Re-Entries Only** (or require a higher $\widehat{\text{EV}}_{\text{net}}$ hurdle on Puts) *before* touching `2022–2025` options!
2. **Slow-Recovery Control (`15–35 Minute` Reclaim):** Compare $\le 10\text{m}$ fast reclaims against slow reclaims (`15–35m` after stop breach). If slow reclaims perform identically to fast reclaims, the urgency/trapped-trader thesis is false; if fast reclaims beat slow reclaims by $\ge +0.15 R$, urgency is proven.
3. **Owner’s 76 Live Re-Entries Forensic Match (Zero Market-Data Snooping):** Take the timestamps of the owner’s 76 historical live re-entries and compute what fraction are captured by Tier 1, Tier 2, and Tier 3 rules (checking median minutes between his live stop-out and re-entry, Call% vs. Put%, and time-of-day distribution). If Tier 2 captures $\ge 65\%$ of his historical winners while filtering out afternoon chop, the formal rule is verified to be the **exact same phenomenon** he trades intuitively.

---

### 4. Can Step B ("Move vs. Option Price") Serve as the Main Engine for 0DTE / 1DTE Buying?

#### A. The Hard Arithmetic First: Why Raw Step B Stalled at +3.0% Gross
Let’s look directly at the numbers established across your runs:
* Unconditional intraday SPY options price in an average **~11% Volatility Risk Premium** ($\mathbb{E}[|\Delta S|] / P_{\text{straddle}} \approx 0.89$).
* Across *all* hours directionlessly, Step B’s top decile lifted realized payoff to **0.97–0.98 of option price** (`-2% to -3%` gross; **`-5.5% to -6.5%` net** after a 3.5% round-trip spread). **Conclusion #1: Buying directionless 0DTE/1DTE straddles on Step B alone cannot clear spreads.** Paying spread twice into a 0.98 payoff ratio is mathematically underwater.
* Inside v3’s single-leg directional setups, Step B’s top fifth delivered **`+0.17 R` on SPY and `+3.0%` at opening-trade fills** (vs. `-0.04 R` and `-4.1%` in the bottom fifth). Subtracting Fable’s honest `2.0%–4.5%` round-trip spread (~3.5% midpoint), `+3.0%` gross becomes **`-0.5%` to `+1.0%` net**—right on the breakeven line.

**Why did Step B stall at `+3.0%` gross in v3 despite identifying real `+0.17 R` volatility expansions?**
Because v3 **amputated the exact right-tail payoff that Step B predicts!** Step B triggers when options are cheap relative to an impending volatility expansion (coiled compression about to break). Yet v3 forced every trade to exit at **`1.5 R` profit or `20 minutes`**—selling winners for `+25%` right before the 90-minute trend move that turns an ATM option into `+120%` to `+250%`. Furthermore, v3 evaluated Step B only on static-level wick fades (`0.00 R` baseline), often stepping *in front* of the very volatility expansion Step B detected!

#### B. How to Turn Step B into a Viable Main Engine (`Step-B Compression-Breakout Engine`)
Step B **can** work as the primary engine for 0DTE/1DTE buying **if and only if** three conditions are engineered together so gross return rises from `+3.0%` into the **`+9% to +15%` gross (`+5.5% to +11.5%` net)** zone:

1. **Upgrade Step B from a Linear Move Ratio to an Exact IV-Ratio + Call-Skew Selector:**
   * Define $\text{VRP\_Ratio}_t = \frac{\hat{\sigma}_{\text{rem}}(t \to t_{\text{exit}})}{\sigma_{\text{imp}, t-1}(K, \tau)}$, where $\hat{\sigma}_{\text{rem}}$ is forecasted out-of-sample (monthly refit Ridge/HAR-RV) from:
     1. Intraday Garman-Klass vol compression: $\ln(\text{RV}_{15\text{m}} / \text{RV}_{5\text{d}, \text{same\_clock}})$ and narrow-range ratio ($\text{Range}_{30\text{m}} / \text{ATR}_{\text{daily}}$),
     2. Overnight gap size $|\ln(O_{\text{day}} / C_{d-1})|$ vs. prior 5-day realized vol,
     3. Macro vol structure: $\ln(\text{VIX}_{d-1})$, $\text{VIX}/\text{VIX3M}$, and predicted 5-day VIX change $\widehat{\Delta \text{VIX}}_{5\text{d}}$ ($r = 0.31$),
     4. Explicit **Scheduled Macro Exclusion / Separation Flag** (08:30 CPI/NFP, 14:00 FOMC—where $\sigma_{\text{imp}}$ is elevated for binary jump risk rather than continuous drift).
   * **Exploit SPY Call Skew:** In SPY, crash-hedging demand keeps OTM/ATM Put IV permanently inflated relative to Call IV (especially on `1DTE` and `2DTE`). Evaluating $\sigma_{\text{imp}, t-1}$ separately per leg naturally favors **ATM / 1-strike-OTM Calls**, where VRP is 2–4% smaller than on Puts.

2. **Pair Step B with a Coiled Range-Breakout Trigger (With Volatility, Never Fading It):**
   * Scan every 5-minute close $t \in [\text{09:45}, \text{11:00 ET}]$ (after the initial 15-minute opening IV crush settles!).
   * **Gate 1 (Step B Primary Engine):** $\text{VRP\_Ratio}_t$ is in the **top 15% of trailing expanding training history** (typically $\hat{\sigma}_{\text{rem}} / \sigma_{\text{imp}} \ge 1.03$, meaning VRP tax is $\le 0\%$).
   * **Gate 2 (Single-Leg Direction from Compression Break + Daily VIX Drift):** SPY closes outside its trailing 30-minute high/low coil with 5-minute volume $> 1.2 \times$ 20-day clock-minute median, AND agrees in sign with the daily VIX/SPY 5-day directional score (`+0.07 R` lift in v3) when $|\hat{p}_{\text{5d}} - 0.50| > 0.02$.

3. **Uncapped Convexity Hold + `0DTE` vs. `1DTE` Term Selection:**
   * Hold until **11:30 ET** (or **15:45 ET** in a preregistered horse-race on `2018–2020` SPY proxy vol) with **zero profit cap** and a trailing structural stop at the opposite side of the 30-minute compression box (clamped to $1.5 \times \text{ATR}_{5\text{m}}$).
   * When $\text{VRP\_Ratio}_t$ is driven by multi-day VIX compression (`1DTE` $\sigma_{\text{imp}}$ cheaper than `0DTE` theta burn after 10:15 ET), buy **1DTE** instead of 0DTE, cutting round-trip percentage spread nearly in half ($P_{1\text{DTE}} \approx \$2.40 \implies \sim 2.4\%$ RT spread vs. $3.6\%$ on 0DTE).

#### C. Fast Diagnostic Before Building a Separate Engine
Before spinning up a second competing 0DTE model, run **one diagnostic on existing v3 OOS logs (already unblinded)** as a sanity check, OR better yet, embed Step B directly as **Head 2 inside `v5` (Section 2)** first:
* In `v5`, Head 2 *is* Step B! And Control #5 (`Head-2-Only Ablation`) directly measures Step B’s standalone net option return when exits are **uncapped to 11:30 ET** at Primary Honest Fills. If Control #5 clears `+5%` net on its own, Step B is validated as an independent Compression-Breakout engine; if only `Head 1 + Head 2` clears `+6%` net, they belong together inside `v5`.

---

### 5. Complete 16-Step Action Plan & Permanent "Do Not Repeat" List

This plan sequences all three toolkit pillars—**(1) Dip-Buy / VIX Fear Calls**, **(2) v5 Short-Term 0DTE/1DTE**, and **(3) Portfolio Bet-Sizing Governor**—while protecting your sealed datasets and targeting maximum safe geometric compounding on a $5,000 cash account.

#### A. The 16-Step Sequenced Execution Plan

**Phase I — Data Vaulting, Honest Execution Engine & Baseline Hygiene (Steps 1–3)**
1. **Cryptographically Hash & Lock the Two Vaults:** Confirm `2021` SPY/VIX data and the owner’s `Nov 2025 – Oct 2026` option chain remain strictly untouched behind read-protected filenames until Step 15.
2. **Build the Standardized Option Execution & BS Valuation Module:** Code the no-quote liquidity filter ($\ge 1$ print in $t-1$, $\ge 3/5$ prior minutes, $P_{t-1} \ge \$0.60$ with ITM step-in), Black-Scholes IV inverter (`py_vollib` / Newton-Raphson with dividend-adjusted SPY forward), and 3-tier fill engine (Raw Open, Primary Honest `max($0.015, 1.5% P) + $0.004`, Stress `max($0.025, 2.25% P) + $0.004`).
3. **Standardize Basis-Point Risk & Volatility Normalization:** Replace every hardcoded dollar constant (`$0.03` stop pad, `$0.25–$1.50` risk clamp, `$5` strikes) across the codebase with percentage/ATR/basis-point equivalents so `2018` (SPY $250) and `2025` (SPY $600) sit on identical scales.

**Phase II — `2018–2020` Underlying Validation of Re-Entry & Uncapped Exits (Steps 4–6)**
4. **Forensic Audit of Owner’s 76 Live Re-Entries:** Compute time-of-day, Call vs. Put ratio, stop-to-reclaim latency, and holding duration on the owner’s personal trade log (zero market-data snooping) to confirm alignment with Tier 2 (`09:35–11:00`, $\le 10\text{m}$ reclaim).
5. **Run the Preregistered 3-Tier Re-Entry Matrix on `2018–2020` SPY:** Execute Section 3.B (Tier 1 Open, Tier 2 Morning, Tier 3 Full-Day; Calls vs. Puts; Fast $\le 10\text{m}$ vs. Slow `15–35m` control; Trade #1 control; Midday control). Lock the winning scope (expected: Tier 2 Morning, either Both Sides or Calls-Only if Put $R \le 0$) **only if Stage 1 passes (`mean > +0.10 R`, $t \ge 1.8$)**.
6. **Pre-Train Head 1 ($\hat{\mu}_{\text{dir}}$) & Head 2 ($\hat{\sigma}_{\text{move}}$) on `2018–2020`:** Verify expanding purged CV calibration of both Ridge heads on `2018–2020` (confirming predicted $\hat{\sigma}_{\text{move}}$ correlates $r > 0.25$ OOS with realized window volatility before touching `2022` options).

**Phase III — One-Shot OOS Test of Primary 0DTE/1DTE `v5` on `2022 – Nov 2025` (Steps 7–9)**
7. **Preregister `v5` With Fable:** Freeze exact event definition, 12 continuous inputs, monthly refit half-life (18m), BS quadrature gate ($\widehat{\text{EV}}_{\text{net}} \ge +0.025$), 5 controls, and Section 2.I pass rules in a timestamped commit.
8. **Execute the Single OOS Run (`Jan 2022 – 19 Nov 2025`):** Generate the full Section 2.J regime/year/quintile report in one run.
9. **Apply the Hard Decision Gate on `v5`:**
   * If `v5` passes Section 2.I ($\ge +6.0\%$ net at Primary Honest Fills, $t \ge 2.0$, $\ge 3/4$ years green): promote `v5` to Pillar #2 of the live toolkit.
   * If `v5` fails overall *but* Control #5 (Step-B Head-2-Only uncapped) passes: pivot Pillar #2 to the Section 4.B `Step-B Compression-Breakout Engine` for one final preregistered check; otherwise execute the Section 2.K Research Kill Rule on 0DTE candle triggers.

**Phase IV — Pillar #1 & #3 Unification: `Dip-Buy / Fear-Regime v2.1` (`3DTE–10DTE` Calls) (Steps 10–12)**
10. **Formalize the Proven Fear-Level Drift + VIX Mean-Reversion Signal (`1993–2020` Daily Pre-Test):** Combine what already proved real—**VIX Level + Term Backwardation** (`VIX >= 20`, `VIX/VIX3M >= 1.0`, which delivered `+0.82%` per 5 sessions on matched days, *without* waiting for a post-peak technical turn!)—with the OOS **5-day VIX change forecast** ($r = 0.31$) and **Step-B Daily IV vs. HAR-RV Forecast Gate** (buying only when ATM Call IV $\le 1.08 \times$ forecasted 5-day realized vol, preventing peak-panic overpayment).
11. **Test `5DTE–10DTE` Hold-to-Expiry Intrinsic Structure (`2022 – Nov 2025` One-Shot OOS):** Preregister and test buying `5DTE–10DTE` ATM / 0.45-delta SPY Calls on Fear-Regime triggers and **holding to expiration** (or exiting only if SPY closes $> +2.5 \times \text{ATR}_{\text{1d}}$ deep ITM where extrinsic value $< 5\%$ of option value). Holding to expiry converts payoff to pure intrinsic $\max(0, S_T - K)$, completely immunizing the trade against the VIX crush that occurs during SPY fear rebounds—validating the exact clue from your 33-trade dip-buy study out-of-sample.
12. **De-Duplicate Overlap Between `Dip-Buy v2.0` and `Fear-Regime v2.1`:** Merge them into a single unified multi-day Call sleeve (~12–18 high-conviction trades/year) with a hard cap of max 2 concurrent multi-day tranches so fear clusters (like Oct 2022 or Apr 2025) never exceed the 50% account limit.

**Phase V — Solving the Owner’s #1 Leak: Bet-Sizing & Geometric Growth Governor (Steps 13–14)**
13. **Replace Discretionary Sizing with Fractional-Kelly Empirical Risk-of-Ruin Sizing:**
    * *Why 50% sizing on 0DTE caused the owner’s leak:* On a 48%-win-rate option strategy where a stopped trade loses ~40% of option premium, risking 50% of the account loses **20% of total equity per stop**. Four losses in a row cause a `-59%` account crater (`+144%` needed to recover), destroying geometric growth via variance drag ($g \approx \mu f - \frac{1}{2}\sigma^2 f^2$).
    * **Hard Position-Sizing Law ($5,000 Cash Account, T+1 Settlement):**
      * **Pillar #2 (`v5` 0DTE/1DTE):** Base premium outlay $= \mathbf{12\%\text{ to }18\%}$ of current account equity ($600–$900 on $5,000), scaled smoothly between $10\%$ and $20\%$ by $\widehat{\text{EV}}_{\text{net}}$, so a `-40%` option stop risks **at most `4.8%–7.2%` of total equity** (`1R` account risk).
      * **Pillar #1 (`Dip-Buy / Fear v2.1` 5DTE–10DTE Calls):** Base outlay $= \mathbf{25\%\text{ to }35\%}$ of account equity per signal (hard ceiling $50\%$ across max 2 overlapping tranches), justified by higher win rate and `+35%` historical payoff edge.
      * **Drawdown Step-Down:** If account drops `15%` below high-water mark, cut trade fraction by half (`7.5%` on 0DTE, `15%` on Dip-Buy) until within `5%` of high-water mark.
14. **Monte Carlo Realistic Compounding Projection (Honest Regime Expectations):** Run 10,000 block-bootstrapped annual paths across `2022–2025` OOS trades under the Step 13 sizing law:
    * In low-VIX years (like `2024`, few fear triggers), expect **1.6x–2.5x** while keeping max drawdown $< 22\%$.
    * In active / high-VIX years (like `2022` or volatile `2025` stretches, 15+ fear triggers + fat morning sweeps), `~15` Fear Calls (`+35%` EV at `30%` stake) $\times$ `~50` Morning Reclaims (`+9%` net EV at `15%` stake) compounds geometrically into the **4x–8x+ range**—getting as close to 10x as mathematically possible **without** risking account blowup.

**Phase VI — Final Sealed Vault Test & Live Production Protocol (Steps 15–16)**
15. **One-Shot Final Vault Test (`2021` SPY + `Nov 2025 – Oct 2026` Owner Option Chain):** Run the frozen toolkit (`v5` + `Fear v2.1` + Step 13 Sizing Law) **once** on `2021` (SPY underlying sanity check in a relentless low-vol bull grind) and **once** on `Nov 2025 – Oct 2026` (option chain with real bid/ask quotes if present, comparing real mid+half-spread fills directly against our Primary Honest Trade-Bar Fill formula!).
16. **Automated Monthly Refit & Execution Checklist:** Deploy an automated first-of-month script that refits Head 1, Head 2, and the Daily VIX/RV models on expanding windows, logs every pre-decision $\widehat{\text{EV}}_{\text{net}}$ and contract strike at $t-1$, enforces limit-marketable orders (`Ask` or `Mid + $0.02`, walking away if live spread $> 5\%$ of premium), and hard-locks order quantity to the Step 13 calculator so the owner can never manually oversize a "revenge" trade.

---

#### B. What NOT To Repeat (The Permanent Graveyard — 9 Closed Doors)

1. **Never test static horizontal intraday lines again** (`$5` round numbers, PDH/PDL, static ORB touches): 1,764 real setups lost to randomly shifted fake levels (`0.00 R` vs. `+0.08 R`).
2. **Never use candlestick rejection wicks + confirmation bars to fade moves** (single wicks, learned wicks, `40%` wick / `50%` body, open 1m wicks `-0.24 R`, or HTF rejection wicks `-0.13 R`, $t=-3.0$). Wick tips are stop pools to be swept first, not shields.
3. **Never filter intraday longs/shorts by 1-hour trend agreement** (`-0.08 R` top fifth vs. `-0.03 R` bottom fifth).
4. **Never cap long option winners at `1.5 R` or cut them at `20 minutes`:** You pay upfront VRP/theta specifically to own uncapped right-tail convexity; truncating the right tail guarantees negative expectancy.
5. **Never wait for a "post-peak VIX turn" (`VIX -7% off high + SPY > 5d SMA`) to buy multi-day fear calls:** It forfeited two-thirds of the gain (`+0.28%` vs. `+0.82%` on matched high-VIX days across 30+ years). Buy the fear level + IV-vs-RV cheapness directly.
6. **Never charge minute `High-to-Low` (`10.6%` gap) as option spread, and never report frictionless `Open-to-Open` (`0%`) alone:** Always center decisions on Fable’s honest spread floor (`~3.5%` RT) plus a `~5.1%` stress check.
7. **Never train monthly-refit trees directly on noisy option PnL cold-started in Jan 2022** with 22–34 features: it either overfits noise (`-1.5%`/trade) or predicts `< 0` everywhere and stands aside (`14 trades`). Forecast underlying `mean` and `vol` on `2018+` SPY/VIX, then value options analytically via Black-Scholes.
8. **Never trade midday breakouts (`11:30–14:30`) with morning continuation rules** (`-0.17 R` at 12:00 vs. `+0.05 R` at 09:35).
9. **Never hardcode raw SPY dollar distances (`$0.03`, `$0.25–$1.50`) or allow discretionary 50% bet sizing on 0DTE:** Dollar constants silently drift 2.4x across decades, and unthrottled 50% sizing turns normal 0DTE variance into mathematical ruin.