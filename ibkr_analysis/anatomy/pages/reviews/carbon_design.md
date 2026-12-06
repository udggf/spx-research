Before designing the replacement, it is worth pinpointing **why** the coded rules and scorecard failed—including two concrete bugs/pathologies visible directly in your attached files (`fr_engine_train2_v1.py`, `fr_score_v2.py`, and `scorecard2_results.json`):

1. **Zone spam destroyed "at a level" selectivity**: In `scorecard2_results.json`, feature `s0` (`level_score`) has a mean of **`0.892`** across **33,299 candidates (`66.7` per day!)**. Because `levels()` generated 17–32 overlapping boxes per day, price was *almost always* touching a "zone," turning your most important concept into a near-constant (`~0.9`).
2. **Additive linear weights inverted your conditional logic**: Your read is multiplicative and regime-gated (e.g., a ceiling rejection in a downtrend is a *put*, while a 10-test ceiling in an uptrend is *absorption before a breakout*; a 1m floor below a falling 15m mid-band is a *bear pause*, while above a reclaimed 15m mid-band it is *accumulation*). Flattening conditional geometry into a 21-line linear sum (`LogisticRegression` in `fr_score_v2.py`) forced `t5_ok` (`-0.0924`) and `trend15` (`-0.0625`) **negative**—turning `top_third` (`22.6` trades/day) into a naive counter-trend fade.
3. **Warning — the "+2.9% over random minutes" in `scorecard2_results.json` is an artifact, not a real 3-point edge**: In `scorecard2_results.json`, `top_third` won **`50.56%`** (`top_f15 = -0.008 bp`), yet `top_minus_random` reported **`+2.93%`**. Arithmetic shows the random control `ctl` won only **`47.63%`**. Why? Because `top_third` strongly weighted counter-trend trades (`t5 == -side`, `trend15 != side`)—e.g., picking a *Call* at 14:00 **because SPY fell from 09:30 to 14:00**—and then lines 73–75 of `fr_score_v2.py` drew random control minutes `mm` from `577..944` (**the entire session, including 09:37–14:00, when SPY was already known to have fallen!**). Sampling `mm < m` from an already-realized counter-trend path guaranteed `ctl` lost ~52.4% of the time. (The exact opposite sign happened in `fr_engine_train2_v1.py` Arm A—with-trend entries gave `48.4%` vs `51.3%` same-day random—for the exact same reason.)

Below is a clean-slate, threshold-free design, a statistically powered protocol for using the owner's judgement honestly, a candid assessment of whether an edge exists (with a 72-hour triage test), and a 7-day execution plan.

---

## 1. Threshold-Free Design: Continuous Geometry, Model, Label & Validation

### 1.1 Unavoidable Constants (Named & Fixed *A Priori* Without Touching Outcomes)

Every continuous model still has coordinate-system constants. To prevent hidden tuning, there are **five**, each fixed once from universal signal-processing rules or *unsupervised* 2019 marginal distributions (never forward returns):

1. **Temporal multi-scale bank**: Dyadic powers of two in 1-minute bars: $\mathcal{W} = \{2^1, 2^2, 2^3, 2^4, 2^5, 2^6, 2^7, 2^8, 2^9, 2^{10}, 2^{11}\} = \{2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048\}$ bars (~2 min to ~5.2 RTH sessions, smoothly spanning 1m, 5m, 15m, 1h, 4h, and Weekly/Daily without clock-boundary artifacts). *Rule*: standard dyadic wavelet spacing.
2. **Causal volatility unit ($\sigma_t, \Sigma_t$)**: Fast bar scale $\sigma_t =$ causal 64-minute EWMA RMS of 1-minute log returns (with prior-session carry across the open, deseasonalized by trailing 20-day time-of-day median volatility profile); session scale $\Sigma_t = \sigma_t \sqrt{390}$. *Rule*: dimensional homogeneity (returns across 2019 SPY 280 / VIX 12 and 2020 COVID VIX 80 have unit variance).
3. **Spatial price-level grid around current price $P_t$**: Dimensionless offset grid $\delta_g \in [-4.0\,\Sigma_t, +4.0\,\Sigma_t]$ in steps of $0.25\,\Sigma_t$ ($G = 33$ bins). *Rule*: unsupervised coverage ($\pm 4\Sigma_t$ covers $>99.5\%$ of intraday SPY range in 2019) and Nyquist sampling for Gaussian spatial kernels of bandwidth $\ge 0.5\,\Sigma_t$.
4. **Decision window & realistic fill rule**: Decisions at bar close $m \in [575, 944]$ (09:35–15:44 ET: skips first 4 opening-auction spillover minutes; stops 16m before 16:00 so medium horizons stay inside RTH). Entry price $P^{\text{in}}_t =$ 5-second TWAP of bar $m+1$ on 1s data (open of $m+1$ on 2021 1m vault) **plus a fixed $0.005$ ($0.5\text{¢}$, ~0.1 bp each way) half-spread penalty**. *Rule*: exchange RTH bounds and empirical SPY NBBO half-spread.
5. **Selectivity / trade-rate budget ($\rho$)**: Fixed *a priori* to match the owner's natural cadence of **2.5 trades/session** on training-fold score quantiles (never swept on test PnL).

---

### 1.2 Representing Every Chart Concept Without Hand-Coded Thresholds

#### A. Side-Equivariance by Construction (Doubles Effective Sample Size)
Evaluate every bar $t$ for both candidate directions $s \in \{+1\text{ (Call)}, -1\text{ (Put)}\}$ using **exact sign-equivariant coordinates**: multiply all signed price displacements, slopes, order flow, and spatial grid coordinates $\delta$ by $s$, and swap floor/ceiling & upper/lower wick channels when $s = -1$. Pass `is_call = 1[s == +1]` only at the final fusion layer so 99% of weights learn universal chart geometry while allowing for SPY's upside drift/skew.

#### B. Levels (Floors & Ceilings) $\rightarrow$ Continuous Causal Price-Space Kernel Field
Instead of `zigzag` + `0.5 U` tolerance + `2 tests` + `3-candle spacing` + `120m cliff`, represent the support/resistance landscape as a **10-channel continuous spatial profile** $M_{t,s}(\delta_g) \in \mathbb{R}^{10 \times 33}$ around current price $P_t$:
- At each past 1m bar $u \le t$, compute continuous **floor-rejection impulse** $w^{+}_u = \frac{\min(O_u, C_u) - L_u}{H_u - L_u + \epsilon} \cdot \exp\!\big(-\frac{L_u - \min_{v \in [u-4, u]} L_v}{\sigma_u}\big)$ located at price $L_u$, and mirror **ceiling-rejection impulse** $w^{-}_u$ at $H_u$.
- Compute a **soft unbroken-survival weight** (replacing `broken_at`): if subsequent closes $C_v$ ($u < v \le t$) slice cleanly below $L_u$, smoothly attenuate the "intact floor" channel via $S^{+}_{u \to t} = \exp\!\big(-\frac{1}{8}\sum_{v=u+1}^t \text{softplus}((L_u - C_v)/\sigma_v)\big)$, while routing $(1 - S^{+}_{u \to t}) w^{+}_u$ into a separate **"broken-level / polarity-flip" channel** (directly capturing the owner's 6 Dec insight that broken lows on the way down become resistance on a bounce!).
- Deposit impulses onto the 33-bin $\delta_g = s \cdot (p - P_t)/\Sigma_t$ grid with a smooth Gaussian kernel ($h = 0.25\,\Sigma_t$) across **three exponential time-decay half-lives** ($\tau_{1/2} \in \{16\text{m}, 64\text{m}, 256\text{m}\}$):
  - Channels 1–3: Intact supporting-rejection density (3 decays).
  - Channels 4–6: Intact opposing-rejection density (3 decays).
  - Channels 7–8: Broken-level polarity-flip density (64m, 256m decays).
  - Channels 9–10: Causal **Volume-at-Price** density (intraday session + trailing 3-session decay) + smoothed impulses at **structural reference lines** (Prior Day High/Low/Close, Session Open, Session High/Low strictly before $t$, and Session VWAP).
- *Result*: Zero zone spam. Four tight touches with strong wicks create a sharp, high-amplitude density spike near $\delta = 0$; messy chop creates flat diffuse density; a 1D convolution over $\delta_g$ learns proximity, width, test strength, and overhead room simultaneously.

#### C. Trend $\rightarrow$ Continuous Multi-Scale Trajectory & Path Geometry
Instead of `2 swings + 0.5 U OR-clause`, compute at every dyadic window $W \in \mathcal{W}$ ($2\text{m} \dots 2048\text{m}$), oriented by $s$:
1. **OLS slope $t$-statistic** of $\log P$ over $[t-W, t]$ (scale-free trend direction & statistical strength) and **$R^2_W$** (trend linearity vs choppy range).
2. **Path Efficiency Ratio**: $s \cdot (P_t - P_{t-W}) / \sum_{u=t-W+1}^t |P_u - P_{u-1}| \in [-1, +1]$ ($+1 =$ clean trend, $0 =$ sideways chop).
3. **Channel Position & Time-Since-Extremes**: $s \cdot \frac{2P_t - H_W - L_W}{H_W - L_W + \epsilon} \in [-1, +1]$, normalized drawdown/drawup $\frac{P_t - H_W}{\sigma_t\sqrt{W}}, \frac{P_t - L_W}{\sigma_t\sqrt{W}}$, and continuous fraction of window elapsed since high vs low $(t - t_{\text{high},W})/W - (t - t_{\text{low},W})/W \in [-1, +1]$ (smoothly encoding higher-highs/higher-lows without any zigzag).
4. **Quadratic Curvature**: 2nd-order orthogonal Legendre projection over $W$ (distinguishes an accelerating drop from a decelerating/accumulating base like Replay `r05`).

#### D. Candle Story & 1m/5m/15m Interplay $\rightarrow$ Rolling Multi-Scale Candle + 1s Microstructure Tensors
Notice two flaws in the prior code: (i) 5m and 15m candles only updated on `:05` and `:15` clock boundaries, creating a 1–4 minute lag; (ii) **1-second data was only used to compute the `first_touch` label, completely ignoring 1s order flow as an input!**
- Build **rolling causal bars** at every minute $t$ (last 32 × 1m bars, last 24 rolling 5m blocks, last 16 rolling 15m blocks). Each bar $k$ at scale $\Delta \in \{1, 5, 15\}$ is an **8-dimensional continuous vector** normalized by $\sigma_t\sqrt{\Delta}$ (oriented by $s$):
  1. Signed body: $s(C_k - O_k)/(\sigma_t\sqrt{\Delta})$
  2. Supporting wick: $(( \min(O_k,C_k) - L_k ) \text{ if } s=+1 \text{ else } (H_k - \max(O_k,C_k))) / (\sigma_t\sqrt{\Delta})$
  3. Opposing wick: mirror of (2)
  4. Bar-to-bar gap: $s(O_k - C_{k-1})/(\sigma_t\sqrt{\Delta})$
  5. Close location value: $s(2C_k - H_k - L_k)/(H_k - L_k + \epsilon)$
  6. Deseasonalized log relative volume: $\log(V_k / V^{\text{med20d}}_{k,\text{tod}} + \epsilon)$
  7. **1s Signed Dollar-Volume Imbalance** inside the bar: $s \sum_{\text{sec}\in k} \text{sign}(\Delta p_{\text{sec}}) v_{\text{sec}} / (\sum v_{\text{sec}} + \epsilon)$
  8. **1s High/Low Arrival Order**: $s (t_{\text{high, sec}} - t_{\text{low, sec}}) / (60\Delta) \in [-1, +1]$ (separates a bar that dipped first and ripped into the close from one that popped and failed).
- Every multi-candle pattern in `OWNER_READ` (2x engulfing, dark cloud cover missing midpoint by 5¢, 2-bar mid-band reclaim, 3 opposing candles with rejection wicks) is a smooth 3-to-5-bar convolutional filter over these continuous vectors—with zero cliff edges.

#### E. Stretch $\rightarrow$ Continuous Multi-Horizon Z-Score & Band-Slope Vector
Replace the hard `Bollinger(20,2) z <= 1` veto and binary EMA flags with continuous coordinates across $W \in \{8, 16, 32, 64, 128, 256, 512\}$m:
- Volatility-standardized displacement from causal moving mean $z_{t,s}(W) = s(P_t - \mu_{t,W}) / s_{t,W}$,
- Standardized moving-mean slope $\Delta \mu_{t,W} / \sigma_t$ (capturing his `r01` 1m mid-band slope rule continuously),
- Standardized distance from session VWAP $s(P_t - \text{VWAP}_t)/s_{t,\text{vwap}}$ and overnight gap $s(O_{\text{day}} - C_{\text{prev}})/\Sigma_t$.

#### F. "Clarity" (Entry Selection) & Term-Structure Label $\rightarrow$ Multi-Horizon Path Vector
- **No `cands.parquet` pre