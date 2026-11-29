# Layer 3: Momentum & Volume (Book Extractions)

**Scope:** Methods that measure move strength, candle-close strength, volume/open-interest confirmation, multi-market/cross-sectional confirmation, and implied-volatility momentum.

> **Coverage note from Book #1 (*151 Trading Strategies*):** This book is a quantitative multi-asset encyclopedia focused mainly on daily/monthly rules. It provides exact formulas for price momentum, candle-close position (IBS), moving-average momentum, volume + open-interest surge filters, option IV-change momentum, and VIX/VRP regime metrics, **but does NOT cover intraday candle-by-candle Volume Price Analysis (VPA / Wyckoff effort-vs-result)**. Additional VPA/price-action books will be appended here when provided.

---

### Method 3.1 — Internal Bar Strength (IBS) (Candle Close Position Within Bar Range)

```
Layer: 3 (cross-ref L4 for mean-reversion setup)
Method name: Internal Bar Strength (IBS)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 4, Section 4.4, p. 90 (Eq. 4.10 & fn. 8)
What it claims to identify or do: Quantifies where price closed inside the bar's high-low range to measure single-bar buying/selling pressure and short-term overextension ("rich" near 1, "cheap" near 0).
Exact rule:
  1. For a completed bar with High P_H, Low P_L, and Close P_C (with P_H > P_L):
     IBS = (P_C - P_L) / (P_H - P_L)   in [0, 1]
  2. Symmetric form (fn. 8):
     Y = IBS - 0.5 = (P_C - P_*) / (P_H - P_L), where P_* = (P_H + P_L) / 2, in [-0.5, +0.5].
  3. Cross-sectional ETF reading: rank ETFs by IBS; top decile = "rich" (closed near high), bottom decile = "cheap" (closed near low).
  4. Thresholds for single-instrument (SPY) extreme readings: not specified by book. [Suggestion: IBS >= 0.85 or <= 0.15 on daily/1h/15m bars, or combined with relative volume > 1.5x 20-bar TOD average to test exhaustion vs continuation.]
Timeframes it applies to: Daily (book); [Suggestion: directly computable on 1m, 15m, 1h, 4h, daily].
Inputs needed: High, Low, Close (SPY; optionally QQQ, IWM, DIA, megacaps for cross-sectional ranking).
Parameters the author leaves open: Single-asset extreme thresholds (not specified); decile cutoff vs continuous weighting (book mentions deciles as an example).
How the author says to confirm it: Cross-sectional ranking across a universe of ETFs; no additional confirmation required in Section 4.4.
Author's claimed result, if any: None stated numerically; cites Pagonidis (2014) for ETF mean-reversion effect (author's claim, unverified).
How it could be measured:
  - Test on 2022 and 2023 separately across 1m, 15m, 1h, 4h, daily bars: compare forward N-bar return conditioned on IBS > 0.85 vs IBS < 0.15 against unconditional random bars.
  - Specifically test whether high IBS reverses (daily mean-reversion as claimed) or continues on intraday 1m/15m bars, and whether high volume amplifies reversal or continuation.
Conflicts: Standard price-action/VPA books often treat a close near the high on heavy volume as bullish continuation (momentum), whereas Section 4.4 treats high daily IBS on ETFs as overextended ("rich") and a mean-reversion short signal. Must be resolved empirically per timeframe.
```

---

### Method 3.2 — Futures Market-Activity Filter (Volume Surge + Open Interest Change)

```
Layer: 3 (cross-ref L4 for contrarian overreaction setup)
Method name: Market-Activity Filter (Log Volume Surge & Log Open Interest Change)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 10, Section 10.3 ("Contrarian Trading — Market Activity"), p. 168 (Eqs. 10.10–10.11 & fn. 11)
What it claims to identify or do: Uses volume surge together with open-interest contraction to detect overreaction in thin/shallow markets where price is likely to snap back, versus deep hedger-driven moves.
Exact rule:
  1. Let V_i = sum of volume for instrument i over the current lookback window (book: last 1 week), and V_i' = sum of volume over the immediately preceding window of equal length.
  2. Let U_i = open interest over the current window, and U_i' = open interest over the prior window.
  3. Compute log changes:
     v_i = ln(V_i / V_i')
     u_i = ln(U_i / U_i')
  4. Filter: select instruments in the upper half of v_i (rising volume = overreaction) AND the lower half of u_i (falling/low open interest = shallower market depth, less hedger absorption).
  5. Intraday / single-instrument adaptation: not specified by book. [Suggestion: on 1m/15m/1h SPY/ES bars, compute v_t = ln(V_t / TOD_avg_V_20) where TOD_avg_V_20 is the 20-day average volume at the same minute of day; pair with 5m options order-flow net volume or ES/SPY cross-market volume.]
Timeframes it applies to: Weekly / daily (book); [Suggestion: adaptable to 15m, 1h, 4h, daily for volume ratio v_i].
Inputs needed: Volume (SPY, ES, QQQ, IWM, DIA, megacaps); Open Interest (daily/weekly futures OI; not available at 1m in Layer 0).
Parameters the author leaves open: Window length (book uses 1 week); quantile cutoffs (book uses upper 50% of v_i and lower 50% of u_i as an example).
How the author says to confirm it: Footnote 11 states the mechanism requires BOTH rising volume (overreaction) AND declining open interest (shallower depth); when open interest rises alongside volume, hedger depth dampens the price overreaction and weakens snap-back.
Author's claimed result, if any: None stated numerically; cites Wang & Yu (2004) and Bessembinder & Seguin (1993) (author's claim, unverified).
How it could be measured:
  - Compare forward return reversal magnitude after large price moves when v_i is in the top quartile vs bottom quartile (and with/without daily OI change) against random bars in 2022 and 2023 separately.
  - Test multi-market volume confirmation: does a SPY move with v_SPY > 0 AND v_ES > 0 AND v_QQQ > 0 behave differently (continuation vs snap-back) from a single-market spike?
Conflicts: None within this book, though VPA books often interpret rising volume on a breakout as trend confirmation rather than overreaction; the key discriminator here is open interest (depth) and whether the move is already extended.
```

---

### Method 3.3 — Risk-Adjusted Price Momentum (With Short-Term Skip Period)

```
Layer: 3
Method name: Risk-Adjusted Price Momentum (Cumulative / Mean / Sharpe-Normalized)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.1, pp. 41–43 (Eqs. 3.1–3.5 & fn. 1)
What it claims to identify or do: Measures directional trend strength normalized by realized volatility while excluding the most recent period to avoid short-term microstructure reversal.
Exact rule:
  1. Bar return: R_i(t) = P_i(t) / P_i(t+1) - 1  (t = 0 is most recent; ascending t goes back in time).
  2. Over formation period T with skip period S (book defaults: T = 12 months, S = 1 month):
     - Cumulative momentum: R_i^cum = P_i(S) / P_i(S + T) - 1
     - Mean momentum:       R_i^mean = (1 / T) * sum_{t=S}^{S+T-1} R_i(t)
     - Realized variance:   sigma_i^2 = (1 / (T - 1)) * sum_{t=S}^{S+T-1} (R_i(t) - R_i^mean)^2
     - Risk-adjusted mom:   R_i^risk.adj = R_i^mean / sigma_i
  3. Cross-sectional ranking: top decile = winners, bottom decile = losers.
Timeframes it applies to: Monthly/daily (book); [Suggestion: formula is scale-free and directly testable on 15m, 1h, 4h, daily with e.g. T = 12–60 bars and S = 0 or 1 bar].
Inputs needed: Close prices (SPY, ES, QQQ, IWM, DIA, megacaps).
Parameters the author leaves open: Formation period T (book: typically 12 months), skip period S (book: typically 1 month), holding period (book: 1+ months; notes momentum fades with longer holding periods).
How the author says to confirm it: Footnote 1 warns that the most recent period (S = 1 month on monthly equities) exhibits short-term mean-reversion due to liquidity/microstructure, so skipping S bars improves momentum purity.
Author's claimed result, if any: States momentum is empirically documented (Jegadeesh & Titman 1993; Asness et al. 2013) and fades over longer holding periods; no specific win rate given (author's claim, unverified).
How it could be measured:
  - Compute R^risk.adj on SPY (and cross-sectionally across SPY/QQQ/IWM/DIA/megacaps) on 2022 and 2023 separately.
  - Measure correlation (IC) and hit rate of top-quintile R^risk.adj vs random bars over the next 5, 15, 60 bars; test S = 0 vs S = 1..3 bars to check if short-term reversal exists intraday.
Conflicts: Fails during sudden market crashes/reversals ("momentum crashes", fn. 3 & 6).
```

---

### Method 3.4 — Smoothed Time-Series Momentum (Tanh vs Sign) & Cross-Market Demeaned Momentum

```
Layer: 3 (cross-ref L6 for inverse-vol weighting)
Method name: Smoothed Time-Series Momentum (tanh(R / kappa)) & Demeaned Cross-Market Momentum
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 10, Section 10.4, pp. 169–170 (Eqs. 10.12–10.18 & fn. 13–14)
What it claims to identify or do: Produces a bounded, continuous momentum score that avoids whipsaw sign-flips when recent returns are small relative to volatility.
Exact rule:
  1. Raw time-series momentum direction over lookback T:
     eta_i = sign(R_i)   (unstable when |R_i| << sigma_i, causing rapid sign flips).
  2. Smoothed momentum score:
     eta_i = tanh(R_i / kappa)
     where kappa is a scaling parameter (book suggests cross-sectional standard deviation of R_i, or instrument's own volatility sigma_i).
  3. Cross-market demeaned momentum (for multi-market breadth/relative strength):
     R_m = (1 / N) * sum_{i=1}^N R_i
     R_tilde_i = R_i - R_m
     Use R_tilde_i instead of R_i so signals are not skewed when the whole market rallies/sells off.
Timeframes it applies to: Days, weeks, months (book); [Suggestion: 1m, 15m, 1h, 4h, daily].
Inputs needed: Close prices (SPY, ES, QQQ, IWM, DIA, megacaps).
Parameters the author leaves open: Lookback T (days/weeks/months), scale parameter kappa (cross-sectional std of R_i or asset vol sigma_i).
How the author says to confirm it: Explicitly warns that raw sign(R_i) fails/whipsaws when |R_i| is small relative to sigma_i; smoothing with tanh(R_i / kappa) or EMA/Kalman filter (fn. 14) reduces flip noise.
Author's claimed result, if any: None stated numerically; cites Moskowitz et al. (2012) and Kakushadze (2015) (author's claim, unverified).
How it could be measured:
  - Compare forward return persistence and signal flip rate of tanh(R / sigma) vs sign(R) on 15m/1h/4h SPY & ES in 2022 and 2023.
  - Measure whether multi-market agreement (SPY, QQQ, IWM, DIA all having tanh > +0.5) has higher continuation probability than SPY alone.
Conflicts: None.
```

---

### Method 3.5 — Single, Two, and Three Moving Average Trend-Strength Filters

```
Layer: 3 (cross-ref L5 for entry, L8 for exit)
Method name: Single MA, Dual MA, and Triple MA Alignment
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Sections 3.11–3.13, pp. 53–54 (Eqs. 3.54–3.59) & Section 3.21, p. 66
What it claims to identify or do: Measures directional trend alignment and filters out choppy/false single-MA crossovers by requiring stacked short/medium/long moving averages.
Exact rule:
  1. SMA(T) = (1 / T) * sum_{t=1}^T P(t)
  2. EMA(T, lambda) = ((1 - lambda) / (1 - lambda^T)) * sum_{t=1}^T lambda^(t-1) * P(t),  0 < lambda < 1.
  3. Single MA state: Bullish if P > MA(T); Bearish if P < MA(T).
  4. Dual MA state (T' < T; book example: T' = 10, T = 30): Bullish if MA(T') > MA(T); Bearish if MA(T') < MA(T).
  5. Triple MA alignment (T_1 < T_2 < T_3; book example: T_1 = 3, T_2 = 10, T_3 = 21):
     - Strong bullish momentum: MA(T_1) > MA(T_2) > MA(T_3)
     - Strong bearish momentum: MA(T_1) < MA(T_2) < MA(T_3)
     - Neutral / chop: any other ordering.
Timeframes it applies to: Daily (book); [Suggestion: 1m, 15m, 1h, 4h, daily].
Inputs needed: Close prices (SPY/ES).
Parameters the author leaves open: MA type (SMA vs EMA), decay lambda, lengths T', T, (T_1, T_2, T_3).
How the author says to confirm it: Triple MA is explicitly introduced to filter false signals from single/dual MA crossovers.
Author's claimed result, if any: None. Importantly, in Section 3.21 (p. 66), the authors explicitly caution that single-instrument MA/technical rules have weak theoretical justification on their own and are often regarded as "unscientific" unless backed by cross-sectional/statistical evidence.
How it could be measured:
  - Compare forward N-bar drift and trend continuation probability during Triple-MA stacked states vs non-stacked states and vs random bars on 1m/15m/1h/4h/daily in 2022 and 2023 separately.
Conflicts: Authors' own Section 3.21 skepticism: single-asset MA rules fail in sideways/choppy regimes due to lag and whipsaws.
```

---

### Method 3.6 — Dual-Momentum Broad-Market & Relative-Strength Confirmation

```
Layer: 3 (cross-ref L1 regime, L4 setup)
Method name: Dual Momentum (Relative Cross-Sectional + Absolute Time-Series Confirmation)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 4, Section 4.1 ("Dual-Momentum Sector Rotation"), pp. 87–88 (Eqs. 4.1–4.3)
What it claims to identify or do: Confirms relative outperformance (cross-sectional momentum) only when absolute trend momentum of the instrument and/or broad market agrees.
Exact rule:
  1. Relative momentum across peer assets/ETFs i: R_i^cum(t) = P_i(t) / P_i(t + T) - 1 (book: T = 6–12 months).
  2. Absolute trend filter (MA filter, Eq. 4.2):
     - Bullish confirmed only if top-ranked AND P_i > MA_i(T')
     - Bearish confirmed only if bottom-ranked AND P_i < MA_i(T')
     (book default: T' = 100–200 days).
  3. Broad-market gate (Eq. 4.3): long risk assets only if broad index P_index > MA_index(T'); otherwise rotate to defensive/uncorrelated asset (Treasury/gold).
Timeframes it applies to: Daily/monthly (book); [Suggestion: adaptable intraday using SPY vs QQQ/IWM/DIA/megacaps relative strength confirmed by SPY > intraday VWAP or EMA(T')].
Inputs needed: Close prices of SPY plus peer ETFs/megacaps (QQQ, IWM, DIA, megacaps).
Parameters the author leaves open: Formation window T (6–12 months in book), MA window T' (100–200 days in book).
How the author says to confirm it: Requires BOTH relative leadership AND positive absolute trend (price above MA) to avoid buying "least-bad" assets in a broad downtrend.
Author's claimed result, if any: None stated numerically; cites Antonacci (2014, 2017) (author's claim, unverified).
How it could be measured:
  - Test whether SPY upward moves confirmed by QQQ + IWM + megacaps above their respective MAs (broad dual-momentum agreement) have higher continuation rate than SPY moves without peer confirmation in 2022 and 2023.
Conflicts: None.
```

---

### Method 3.7 — Option Implied Volatility Change Momentum (Call IV vs Put IV)

```
Layer: 3
Method name: Call vs Put Implied Volatility Change Signal
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.5, p. 45 (fn. 11)
What it claims to identify or do: Uses changes in call implied volatility vs put implied volatility (options order-flow / demand pressure) to forecast directional equity returns.
Exact rule:
  1. Over lookback window W (book: previous 1 month), compute:
     dIV_call = IV_call(t) - IV_call(t - W)
     dIV_put  = IV_put(t)  - IV_put(t - W)
     dIV_spread = dIV_call - dIV_put
  2. Bullish pressure: large positive dIV_call (or large positive dIV_spread).
  3. Bearish pressure: large positive dIV_put (or large negative dIV_spread).
  4. Intraday proxy using Layer 0 data: not specified by book. [Suggestion: compute 5m options order-flow call-vs-put ask-minus-bid imbalance across SPY/QQQ/megacaps over rolling 15m/60m windows as the intraday analogue of call vs put demand pressure.]
Timeframes it applies to: Monthly (book); [Suggestion: daily or intraday 15m/1h using Layer 0 5m options flow].
Inputs needed: Option implied volatilities (call vs put) or Layer 0 5-minute options call/put volume at bid vs ask.
Parameters the author leaves open: Lookback window W (book mentions 1 month), strike/delta selection (not specified), threshold for "large" increase (book uses top decile cross-sectionally).
How the author says to confirm it: Cross-sectional decile sort; no secondary filter specified.
Author's claimed result, if any: States stocks with larger call-IV increases have higher future returns and those with larger put-IV increases have lower future returns; cites An et al. (2014) and Chen et al. (2016) (author's claim, unverified).
How it could be measured:
  - Using Layer 0 5-minute options flow (strictly lagged to bar-end, no peeking), test whether rolling 15m/60m call-minus-put net ask-volume imbalance predicts forward 15m/60m SPY returns better than random bars in 2022 and 2023 separately.
Conflicts: Note from prior empirical work on this dataset: 5-minute options flow timestamps must be shifted to bar-END before measuring predictive power.
```

---

### Method 3.8 — Volatility Risk Premium (VIX vs Realized Vol) & VIX Futures Daily Roll

```
Layer: 3 (cross-ref L1 regime, L4 vol setups)
Method name: Volatility Risk Premium (VRP) Proxy & VIX Futures Daily Roll (D)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 7, Sections 7.2 & 7.4, pp. 131–135 (Eqs. 7.1–7.3)
What it claims to identify or do: Measures whether implied volatility is rich or cheap relative to realized volatility (VRP) and whether the VIX term structure is in contango or backwardation (daily roll D).
Exact rule:
  1. VIX Futures Basis & Daily Roll (Eqs. 7.1–7.2):
     B_VIX = P_UX1 - P_VIX
     D = B_VIX / T
     where P_UX1 = front-month VIX futures price, P_VIX = spot VIX, T = business days to settlement (book requires T >= 10).
     - Contango (calm/mean-reverting vol regime): D > +0.10 (exit threshold D < +0.05).
     - Backwardation (stress/fear regime): D < -0.10 (exit threshold D > -0.05).
  2. Volatility Risk Premium Proxy (Section 7.4, p. 134):
     VRP = VIX_start_of_month - RV_SPY_month_to_date (both in annualized %).
     - VRP > 0: implied vol is rich vs realized vol (favors sideways/short-vol strategies).
     - VRP <= 0: realized vol exceeds implied vol (stress/trending regime; short-vol fails).
  3. Layer 0 daily-VIX-family proxy when UX1 is absent: [Suggestion: use VIX3M - VIX or VIX9D - VIX as term-structure slope proxy, and VIX_prev - RV_20d as daily VRP.]
Timeframes it applies to: Daily (book).
Inputs needed: Daily VIX family (Layer 0), SPY daily returns (for RV), optionally UX1 VIX futures.
Parameters the author leaves open: Exact RV lookback window (book suggests month-to-date daily returns); minimum T = 10 business days for UX1.
How the author says to confirm it: Book explicitly notes that VIX basis has essentially NO forecasting power for spot VIX changes, only for VIX futures convergence; and VRP short-vol strategies lose money during volatility spikes / equity sell-offs and only work in sideways markets.
Author's claimed result, if any: Cites Simon & Campasano (2014), Bakshi & Kapadia (2003), Carr & Wu (2009) (author's claim, unverified).
How it could be measured:
  - Partition 2022 and 2023 trading days by prior-day VRP > 0 vs <= 0 and VIX term slope (contango vs backwardation).
  - Measure whether intraday SPY range, breakout follow-through, and reversal rates differ significantly across regimes vs random day partitions.
Conflicts: Fails abruptly during equity sell-offs / volatility spikes (Section 7.4, p. 134).
```


---

### Method 3.9 — Hodrick–Prescott (HP) Filter Noise-Reduced Moving Averages

```
Layer: 3 (cross-ref L1 trend smoothing, L3 Method 3.5)
Method name: Hodrick–Prescott (HP) Filter Smoothed Dual Moving Averages
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 8, Section 8.1, p. 143 (Eqs. 8.1–8.3 & fn. 1)
What it claims to identify or do: Strips high-frequency price noise out of a noisy price series before computing dual moving averages, aiming to reduce false whipsaw crossovers.
Exact rule:
  1. Decompose price series S(t) = S*(t) + nu(t) over a strictly causal rolling lookback window t = 1..T (ending at current bar T — CRITICAL: standard two-sided HP filter peeks into future bars if run on full history, so it MUST be recomputed one-sided at each bar t using only bars <= t).
  2. Solve for trend component S*(1..T) minimizing:
     g = sum_{t=1}^T [S(t) - S*(t)]^2 + lambda * sum_{t=2}^{T-1} [S*(t+1) - 2*S*(t) + S*(t-1)]^2
  3. Smoothing parameter lambda: book notes there is no fundamental formula, citing heuristic lambda = 100 * n^2 (where n = annual data frequency, e.g., n = 12 for monthly data -> lambda = 14,400).
  4. Compute two moving averages MA(T_1) and MA(T_2) (T_1 < T_2) on the filtered series S*(t):
     - Bullish momentum if MA(T_1) > MA(T_2)
     - Bearish momentum if MA(T_1) < MA(T_2).
Timeframes it applies to: Monthly/daily (book); [Suggestion: testable one-sided on 15m, 1h, 4h, daily SPY/ES bars].
Inputs needed: Close prices S(t) (SPY / ES).
Parameters the author leaves open: Smoothing parameter lambda, rolling estimation window T, and MA lengths (T_1, T_2).
How the author says to confirm it: No secondary filter specified; purpose is noise suppression prior to crossover detection.
Author's claimed result, if any: None stated numerically; cites Harris & Yilmaz (2009) and Baxter & King (1999) (author's claim, unverified).
How it could be measured:
  - Compute STRICTLY ONE-SIDED rolling HP-filtered dual MA vs raw dual MA (Method 3.5) on 2022 and 2023 separately across 15m/1h/daily bars: compare false-crossover rate, lag, and forward N-bar return separation.
Conflicts: Known endpoint-revision issue — one-sided HP filter lags more than two-sided HP filter; must never be evaluated two-sided in backtests (Layer 0 no-peeking rule).
```


---

## Book #2: *A Complete Guide to Volume Price Analysis* — Anna Coulling (1st ed., 2013)

> **Global precision & measurement notes for Coulling (2013):**
> 1. **Author's definition of candle "spread":** In Ch. 3 (Fig. 3.10, pp. 48–49), Coulling defines candle **spread** strictly as the **body height `|Close - Open|`**, NOT total bar range `High - Low` (unlike classic Tom Williams VSA, where spread = `High - Low`). Both are noted under `Conflicts` where relevant.
> 2. **Relative volume (no fixed multipliers given):** Coulling stresses *"all volume is relative"* (pp. 37, 61–62) and warns that extreme volume spikes distort visual scaling of subsequent bars (p. 242), but **never specifies numeric thresholds** for "low", "average", "high", or "ultra high" volume, nor for "narrow" vs "wide" bodies. Every numeric threshold below is explicitly marked `[Suggestion]`. For intraday SPY/ES bars (`1m/5m/15m/1h`), normalizing volume against a **time-of-day (TOD) 20-day median or trimmed mean at the same bar-of-day** (`rel_vol = V_t / TOD_median_V_20`) is strongly recommended to prevent the U-shaped open/close volume curve from creating false climaxes.
> 3. **Author's automation warning:** Coulling repeatedly states VPA is *"an art, not a science"* and claims software cannot automate it (pp. 38–39, 59, 138, 215, 247, 271). Here we translate every qualitative rule into exact computable definitions so Claude can empirically test whether these VPA signals beat random baselines in 2022 and 2023.

---

### Method 3.10 — Single-Candle VPA Validation vs Anomaly Matrix (Effort vs Result)

```
Layer: 3 (cross-ref L8 Method 8.6)
Method name: Single-Candle VPA Effort-vs-Result 2x2 Matrix (Validation vs Anomaly)
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 1 (pp. 19–20), Chapter 3 (pp. 48–50), Chapter 4 (pp. 63–72, Figs. 4.10–4.13), Chapter 6 (pp. 150–153, Figs. 6.14–6.15)
What it claims to identify or do: Classifies every completed candle as either volume-validated genuine momentum (continuation) or a price-volume anomaly (trap/fake move OR absorption/reversal warning) using Wyckoff's 3rd Law (Effort vs Result).
Exact rule:
  For each completed candle t with Open O, High H, Low L, Close C, and Volume V:
  - Body spread: B = |C - O|; direction = +1 if C > O else -1 if C < O else 0.
  - Upper wick: W_up = H - max(O, C); Lower wick: W_dn = min(O, C) - L.
  - Numeric cutoffs for "wide/narrow" body and "high/low" volume: not specified by author.
    [Suggestion: normalize body B_norm = B / ATR_20 (or B / median_20(|C-O|)) and TOD-adjusted volume V_rel = V / TOD_median_20(V). Define Wide body: B_norm >= 1.25 with small wicks (W_up + W_dn) <= 0.4 * (H - L); Narrow body: B_norm <= 0.50; High volume: V_rel >= 1.50 (Ultra-high >= 2.50); Low volume: V_rel <= 0.70.]
  Four states:
  1. VALIDATED STRONG (Wide body + High volume, Figs. 4.10 & 6.14): Genuine institutional move in candle's direction -> continuation / hold existing position.
  2. VALIDATED WEAK (Narrow body + Low volume, Figs. 4.11 & 6.15): Small result matches small effort -> quiet/neutral pause, no signal.
  3. ANOMALY A — FAKE / TRAP MOVE (Wide body + Low volume, Figs. 4.12 & 6.14): Big price move with little effort -> insiders NOT participating (common at equity open on 1m charts, p. 68, and on news stop-hunts, p. 69) -> stay out or prepare to exit.
  4. ANOMALY B — ABSORPTION / STRUGGLE (Narrow body + High/Ultra-high volume, Figs. 4.13 & 6.15): Huge effort producing tiny price progress ("icy hill", p. 71) -> opposing side absorbing flow. After an uptrend (narrow up-candle + high vol) = distribution/weakness; after a downtrend (narrow down-candle + high vol) = accumulation/buying support.
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily, weekly; explicitly mentions 1m equity open p. 68 and 5m–daily throughout).
Inputs needed: OHLCV (SPY, ES, QQQ, IWM, DIA, megacaps).
Parameters the author leaves open: Body-width quantiles/multipliers, volume-ratio thresholds, lookback window for average volume, and whether spread = |C-O| or (H-L).
How the author says to confirm it: Step 1 (Micro) flags the candle, Step 2 (Macro) checks adjacent candles for confirmation, Step 3 (Global) checks location relative to trend and Layer 2 support/resistance (pp. 72–73, 85–86). Never trade a single anomaly blindly; wait for subsequent candles (Principle 2, pp. 60–61).
Author's claimed result, if any: Claims this 2x2 logic reveals genuine vs fake moves in every market and timeframe (author's claim, unverified; no numeric win rate given).
How it could be measured:
  - Compute the 4 quadrant labels on 1m, 15m, 1h, 4h, daily SPY & ES in 2022 and 2023 separately.
  - Measure forward K-bar directional continuation rate (K in {1, 3, 5, 10}) for Validated Strong vs Anomaly A (Wide+LowVol) vs Anomaly B (Narrow+HighVol, conditioned on Layer 1 trend state) against unconditional random bars.
  - Multi-market test: does Validated Strong occurring simultaneously on SPY + ES + QQQ + IWM outperform SPY alone?
Conflicts: Coulling defines spread = |C - O| (p. 48), whereas Tom Williams VSA defines spread = H - L. Both should be tested side-by-side. Also conflicts with Book #1 Method 3.1 (IBS) where high close-near-high daily ETF bars mean-revert regardless of volume.
```

---

### Method 3.11 — Multi-Bar Trend Validation vs Volume Divergence (Up, Down, and Wave-to-Wave)

```
Layer: 3 (cross-ref L1 trend regime, L8 Method 8.6)
Method name: Multi-Bar Trend Volume Validation & Wave-to-Wave Volume Divergence
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 2 (p. 35), Chapter 4 (pp. 73–85, Figs. 4.14–4.17), Chapter 10 (pp. 232–233, 236–237)
What it claims to identify or do: Distinguishes healthy, institutionally backed trends (both up AND down) from exhausted or manipulated trends running out of participation.
Exact rule:
  1. Core rule (pp. 74–78, Figs. 4.14–4.15): It takes effort (volume) for a market to RISE and ALSO to FALL.
     - Valid bullish impulse: sequence of >= 3 rising bars with expanding bodies AND rising (or sustained above-average) volume.
     - Valid bearish impulse ("price waterfall"): sequence of >= 3 falling bars with expanding bodies AND rising (or sustained above-average) volume.
  2. Multi-bar divergence anomaly (pp. 79–85, Figs. 4.16–4.17):
     - Bearish divergence in uptrend: price rising with widening bodies over 3–4 bars while volume is FALLING (often preceded by a narrow-spread high-volume absorption candle on bar 2). Signals insiders withdrawing / trapping late buyers.
     - Bullish divergence in downtrend: price falling with widening bodies over 3–4 bars while volume is FALLING (often preceded by a high-volume absorption bar). Signals selling pressure draining away.
  3. Practical flexibility & wave-to-wave rule (pp. 233, 237): Volume need NOT rise monotonically on every single consecutive bar. Instead, compare total/average volume of impulse Wave 2 vs impulse Wave 1 in the same trend direction: if Wave 2 makes higher highs (or lower lows) on LOWER average volume than Wave 1, momentum is waning.
  4. Numeric definition: not specified by author. [Suggestion: compute rolling N-bar slope of ln(V_rel) (N in {3, 5, 10}) paired with N-bar price return sign, AND compare mean(V_rel) of current Layer 1 swing leg vs prior same-direction swing leg.]
Timeframes it applies to: 1m, 5m, 15m, 1h, 4h, daily, weekly.
Inputs needed: OHLCV (SPY, ES, QQQ, IWM, DIA, megacaps) + Layer 1 swing legs for wave-to-wave comparison.
Parameters the author leaves open: Number of bars in sequence (diagrams show 3–4 bars), threshold for "falling" volume, wave volume ratio threshold.
How the author says to confirm it: Combine with Wyckoff's Law of Cause & Effect (small 3–4 bar anomaly = minor pullback only; repeated anomalies across congestion or higher timeframe = major reversal, pp. 82, 87).
Author's claimed result, if any: Qualitative chart examples only (author's claim, unverified).
How it could be measured:
  - In 2022 and 2023 separately, condition all Layer 1 "confirmed up" and "confirmed down" impulses on rising vs falling volume slope (and Wave 2 vol > Wave 1 vol vs < Wave 1 vol). Measure forward continuation probability and average return vs random trend bars.
Conflicts: Contradicts the common equity myth that "markets fall on their own weight without volume" — Coulling explicitly rejects the gravity analogy (p. 77) and insists valid selloffs require rising volume. Testable directly on 2022–2023 SPY down-moves!
```

---

### Method 3.12 — Premier VPA Candles: Shooting Star, Hammer, Hanging Man & Long-Legged Doji

```
Layer: 3 (cross-ref L1 trend context, L4 reversal setups, L5 stop placement)
Method name: Premier VPA Single-Candle Signals (Shooting Star, Hammer, Hanging Man, Long-Legged Doji)
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 3 (pp. 50–57, Figs. 3.12–3.15), Chapter 6 (pp. 132–155, Figs. 6.10–6.13, 6.16)
What it claims to identify or do: Detects intra-bar sentiment reversal (wick rejection) or two-sided battle (long-legged doji) and uses relative volume to grade signal strength or detect stop-hunt traps.
Exact rule:
  Candle geometry (numeric ratios not specified by author — [Suggestion: body B = |C-O|, range R = H-L > 0]):
  1. SHOOTING STAR (weakness — pp. 132–142, Fig. 6.10):
     - Narrow body near bar low, deep upper wick, minimal lower wick; body color is UNIMPORTANT (p. 117).
       [Suggestion: B / R <= 0.30, W_up / R >= 0.60, W_dn / R <= 0.15.]
     - Volume interpretation (never an anomaly, p. 141–142):
       * Low volume = minor pause (OR valid "Test of Demand" if appearing right after a distribution breakdown, p. 139).
       * Average volume = moderate weakness / pullback warning.
       * High / Ultra-high volume = strong institutional selling / selling climax component.
     - Cluster amplification (pp. 133–135): 2–3 shooting stars close together at the same price level with rising volume exponentially increases bearish strength.
  2. HAMMER (strength in downtrend — pp. 140–144, Fig. 6.12):
     - Narrow body near bar high, deep lower wick, minimal upper wick; body color is UNIMPORTANT.
       [Suggestion: B / R <= 0.30, W_dn / R >= 0.60, W_up / R <= 0.15.]
     - Volume interpretation (never an anomaly, p. 142):
       * Low volume = minor bounce (OR valid "Test of Supply" after accumulation, p. 141).
       * Average volume = stronger bounce / intraday scalp candidate.
       * High / Ultra-high volume = strong institutional buying / buying climax component.
  3. HANGING MAN (weakness at TOP of uptrend — pp. 144–145, 153–155, Fig. 6.16):
     - Identical geometry to Hammer (deep lower wick, narrow body near high, red or blue), BUT occurs after an established bullish trend (Layer 1 Confirmed Up).
     - Requires ABOVE-AVERAGE volume AND MUST BE VALIDATED by a subsequent weakness candle (especially a Shooting Star on above-average/high volume within the next few bars, p. 155). Weak on its own!
  4. LONG-LEGGED DOJI (indecision vs stop-hunt trap — pp. 145–149, Fig. 6.13):
     - Open approx Close, with BOTH upper and lower wicks long relative to body and wide total range R.
       [Suggestion: B / R <= 0.12, W_up / R >= 0.35, W_dn / R >= 0.35, R / ATR_20 >= 1.0.]
     - Volume interpretation (CAN be an anomaly, p. 146–149):
       * LOW volume = ANOMALY (stop-hunting / news whipsaw manipulation -> DO NOT TRADE / STAY OUT, p. 148–149).
       * Average / High / Ultra-high volume = valid indecision & potential trend reversal (direction opposite prior trend).
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily, weekly); higher timeframes carry greater effect (p. 55).
Inputs needed: OHLCV + Layer 1 trend direction (essential for Principle 4: Hammer vs Hanging Man).
Parameters the author leaves open: Exact wick-to-body ratio, "close together" bar window for cluster count, volume quantile cutoffs.
How the author says to confirm it: NEVER enter solely on the first candle (Principle 2, p. 137, 141). Confirm via: (a) next 1–3 candles, (b) multiple appearances (2–3 candles), (c) proximity to Layer 2 congestion/S&R, and (d) higher/lower timeframe agreement (p. 137–138).
Author's claimed result, if any: Calls these the "three premier candles" around which all VPA revolves; no numeric win rate given (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 separately across 1m, 15m, 1h, daily SPY & ES, measure forward K-bar reversal probability after:
    (a) Shooting Star / Hammer on Low vs Avg vs High volume (single vs cluster of >= 2 within 5 bars),
    (b) Hanging Man alone vs Hanging Man + Shooting Star within 3 bars,
    (c) Long-Legged Doji on Low vol (expect whipsaw/no edge) vs High vol (expect reversal),
    all compared against random bars in the same Layer 1 trend state.
Conflicts: Standard candlestick books often ignore volume on these candles; Coulling explicitly flags that low-volume Long-Legged Dojis are traps and unconfirmed single Hammers in strong waterfalls frequently fail (p. 141, 227).
```

---

### Method 3.13 — Stopping Volume (Bearish Brakes) & Topping-Out Volume (Bullish Arcing)

```
Layer: 3 (cross-ref L4 climax reversals, L8 Method 8.6 exit trigger)
Method name: Stopping Volume & Topping-Out Volume Multi-Bar Sequences
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 6, pp. 155–160 (Figs. 6.17–6.18)
What it claims to identify or do: Detects institutional "brakes" absorbing panic selling at the end of a price waterfall (Stopping Volume) or absorbing euphoric buying at the end of an uptrend (Topping-Out Volume) over 2–4 consecutive bars.
Exact rule:
  1. STOPPING VOLUME (impending bullish reversal in Layer 1 downtrend / waterfall, Fig. 6.17, pp. 155–157):
     Over a sequence of 2–4 consecutive bars following a sharp selloff:
     - Candle body spreads are PROGRESSIVELY NARROWING (B_t < B_{t-1}).
     - Candles develop DEEP LOWER WICKS and ideally close in the UPPER HALF of their bar range (C > (H + L)/2; author notes upper-half close is a strength enhancer, not a rigid rule, p. 156–157).
     - Associated volume is WELL ABOVE AVERAGE AND RISING across the sequence (V_t > V_{t-1} and V_rel >= threshold).
     - Often culminates in a Hammer candle.
  2. TOPPING-OUT VOLUME (impending bearish reversal in Layer 1 uptrend, Fig. 6.18, pp. 157–159):
     Over a sequence of 2–4 consecutive bars forming an "arcing pattern" after a sustained rally:
     - Candle body spreads are PROGRESSIVELY NARROWING (B_t < B_{t-1}) as upward progress stalls.
     - Candles develop DEEP UPPER WICKS and close in the LOWER HALF of their bar range (C < (H + L)/2).
     - Associated volume is WELL ABOVE AVERAGE AND RISING (high to ultra-high).
     - Often culminates in a Shooting Star candle.
  Numeric thresholds: not specified by author. [Suggestion: sequence length L = 3 bars where mean(V_rel) >= 1.5, V_rel(t) > V_rel(t-2), B_norm(t) < B_norm(t-2), and mean(W_dn/R) >= 0.40 (Stopping) or mean(W_up/R) >= 0.40 (Topping-Out).]
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily).
Inputs needed: OHLCV + Layer 1 prior trend/waterfall state.
Parameters the author leaves open: Sequence length (2–4 bars in text/diagrams), exact wick/body narrowing thresholds, volume multiplier.
How the author says to confirm it: Stopping/Topping-Out volume is a PRECURSOR ("brakes applied on an oil tanker", p. 157) — market typically enters a sideways mopping-up congestion / climax before truly reversing.
Author's claimed result, if any: Qualitative schematics & chart examples (HON Fig. 10.10, SLV Fig. 10.13, GLD Fig. 10.14); also shows a failure example on GLD p. 225–227 where panic selling overwhelmed initial stopping volume (author's claim, unverified).
How it could be measured:
  - Test whether Stopping Volume in a Layer 1 downtrend reduces further downside / increases 5-to-20 bar forward bounce probability vs random downtrend bars in 2022 and 2023 separately (and symmetric test for Topping-Out Volume in uptrends).
Conflicts: Author explicitly shows in Ch. 10 (GLD pp. 225–227) that during extreme panic (12x normal volume), a single stopping-volume bar or hammer fails if followed by upper-wick weakness candles — confirming that sequence + follow-through matter.
```

---

### Method 3.14 — Low-Volume Test of Supply / Test of Demand (vs Failed High-Volume Test)

```
Layer: 3 (cross-ref L4 Method 4.10–4.11 breakout confirmation)
Method name: Low-Volume Supply Test & Low-Volume Demand Test (Failed Test Filter)
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 5, pp. 100–108 (Figs. 5.12–5.15), Chapter 6 (p. 141), Chapter 10 (pp. 218–219, 222, 232)
What it claims to identify or do: Confirms whether residual opposing supply (after accumulation) or residual demand (after distribution) has been completely absorbed — separating clean breakouts from failed breakouts that will fall back into congestion.
Exact rule:
  1. SUPPLY TEST (Bullish check inside late accumulation or immediately after breaking upward into a prior heavy-selling zone, Figs. 5.12–5.13, pp. 101–104):
     - Candle geometry: narrow body (color red or blue is irrelevant, p. 102) with a deep lower wick (small/shallow hammer shape, price marked lower then recovers near open).
       [Suggestion: B / R <= 0.35, W_dn / R >= 0.50, bar low dips below prior bar low.]
     - SUCCESSFUL TEST (Bullish GO): Volume is LOW (below average; [Suggestion: V_rel <= 0.70]) -> few sellers remain -> expect breakout/markup higher. (Multiple successive tests with even lower volume strengthen confirmation, p. 108.)
     - FAILED TEST (Bearish/Wait warning, Fig. 5.13): Volume is HIGH ([Suggestion: V_rel >= 1.40]) -> sellers flooded back in -> expect price to drop back into the congestion range to shake out supply before trying again.
  2. DEMAND TEST (Bearish check inside late distribution or immediately after breaking downward into a prior heavy-buying zone, Figs. 5.14–5.15, pp. 105–108):
     - Candle geometry: narrow body (color irrelevant) with a deep upper wick (shooting-star / no-demand shape, price marked higher then closes near open).
       [Suggestion: B / R <= 0.35, W_up / R >= 0.50, bar high pokes above prior bar high.]
     - SUCCESSFUL TEST (Bearish GO): Volume is LOW ([Suggestion: V_rel <= 0.70]) -> no buyers left -> expect fast markdown lower.
     - FAILED TEST (Bullish/Wait warning, Fig. 5.15): Volume is HIGH ([Suggestion: V_rel >= 1.40]) -> buyers flooded back in -> expect price to move back into congestion.
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily, weekly).
Inputs needed: OHLCV + prior congestion / heavy-volume zone context (Layer 2).
Parameters the author leaves open: Exact low/high volume thresholds, exact wick depth ("relatively shallow wicks" still qualify, p. 141), lookback distance to prior congestion.
How the author says to confirm it: Must be PRECEDED by an accumulation or distribution congestion phase (p. 108); tests are meaningless in isolation without prior campaign context.
Author's claimed result, if any: Calls testing "one of the most powerful signals you will see" (p. 104); qualitative examples on DUK (p. 219), SLV 5m (p. 222), AUD/USD (p. 232) (author's claim, unverified).
How it could be measured:
  - After every Layer 2 congestion breakout (or inside late congestion), detect dip-and-recover bars (Supply Test) and pop-and-fade bars (Demand Test). Compare forward 5/15/30-bar continuation rate when test volume is in bottom quartile (Low Vol Test) vs top quartile (Failed High Vol Test) separately in 2022 and 2023.
Conflicts: None (closely mirrors Wyckoff's "No Supply" and "No Demand" / "Test in a Rising Market").
```

---

### Method 3.15 — Multi-Timeframe VPA "Three-Lane Highway" & Ripple Confirmation

```
Layer: 3 (cross-ref L1 multi-timeframe regime, L6 Method 6.5)
Method name: Multi-Timeframe VPA Trio (Fast / Primary / Slow "Ripple" Confirmation)
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 4 (pp. 87–89), Chapter 5 (pp. 112–113), Chapter 6 (pp. 137–138), Chapter 11 (pp. 252–256, Fig. 11.12)
What it claims to identify or do: Uses three nested timeframes simultaneously to (a) align entries with the dominant slower trend, (b) detect composite multi-bar VPA candles hidden on faster charts, and (c) measure whether a fast-TF reversal is rippling outward into a durable higher-TF move.
Exact rule:
  Select a 3-timeframe hierarchy (Fast / Primary Trading / Slow Benchmark):
  - Book's intraday scalping trios (pp. 87, 113, 253–254): (5m, 15m, 30m) or (5m, 15m, 60m) -> Primary = 15m.
  - Book's swing trio (pp. 113, 254): (30m, 60m, 240m) or (60m, 240m, Daily) -> Primary = 60m or 240m.
  - Layer 0/1 mapping for this project: (1m, 15m, 1h) for fast intraday; (15m, 1h, 4h/daily) for session bias.
  Two computable confirmation rules:
  1. Composite Candle Aggregation (pp. 253–254, Fig. 11.12): Always evaluate VPA candle signals (Methods 3.10–3.14) on the SLOW benchmark TF too — e.g., a 1h or 30m Shooting Star with ultra-high volume aggregates 6 bars on 5m / 2 bars on 15m that look ambiguous individually.
  2. Outward Ripple Confirmation (pp. 88, 255): A reversal signal that appears FIRST on the Fast TF, then confirms on the Primary TF, and finally appears on the Slow TF has larger "cause" and greater expected duration/momentum than a Fast-TF-only signal.
Timeframes it applies to: Nested trios across 1m, 5m, 15m, 30m, 1h, 4h, daily.
Inputs needed: Synchronized OHLCV across 1m, 15m, 1h, 4h, daily (Layer 0) + Layer 1 state per TF.
Parameters the author leaves open: Exact time window within which Fast -> Primary -> Slow confirmation must occur. [Suggestion: Fast signal confirmed if Primary TF prints matching VPA signal within 1–2 Primary bars.]
How the author says to confirm it: Slow TF defines the dominant trend (swimming with the tide = lower risk, longer hold; counter-trend = higher risk, short scalp only, p. 255).
Author's claimed result, if any: Qualitative framework ("three-dimensional view", p. 252); no numeric stats (author's claim, unverified).
How it could be measured:
  - Test whether Layer 3 VPA signals (e.g., Validated Strong bar or High-Vol Hammer/Shooting Star) on 15m have significantly higher forward continuation/reversal edge when confirmed on BOTH 1m and 1h vs 15m alone, in 2022 and 2023 separately.
Conflicts: None.
```

---

### Method 3.16 — News-Release Volume Validation & Session-Open Anomaly Filter

```
Layer: 3 (cross-ref L4 Method 4.14, L0 macro calendar)
Method name: News-Reaction Volume Validation & Open-Bell Trap Detection
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 4 (pp. 68–69), Chapter 6 (pp. 148–149), Chapter 10 (pp. 235–239, Figs. 10.19–10.20)
What it claims to identify or do: Uses volume immediately on a scheduled economic release (NFP, FOMC, CPI) or at the RTH cash/futures open (09:30 ET) to distinguish genuine institutional repricing from stop-hunting / opening trap moves.
Exact rule:
  At RTH open (first 1m/5m/10m bars, 09:30–09:45 ET) or on major scheduled macro release bars:
  1. VALIDATED NEWS / OPEN BREAKOUT (pp. 149, 236, 239): Wide-spread directional candle (or gap open) accompanied by HIGH / WELL-ABOVE-AVERAGE volume (specifically higher than prior session's open or prior reversal-bar volume, p. 239) -> insiders participating -> trade/follow direction.
  2. NEWS STOP-HUNT / OPENING TRAP (pp. 68–69, 148, 238–239): Wide-spread directional candle OR Long-Legged Doji accompanied by LOW / BELOW-AVERAGE volume (especially when lower than a preceding high-volume climax candle near prior close, Fig. 10.20) -> insiders NOT committing -> trap move -> DO NOT CHASE (candidate fade setup, Method 4.14).
  Numeric thresholds: not specified by author (book compares visually to prior day's open / climax bar; e.g., p. 226 notes "3x previous day's open volume" for strong gap-down confirmation). [Suggestion: compare opening bar volume to 20-day same-minute open median: Validated >= 1.4x, Trap <= 0.8x.]
Timeframes it applies to: 1m, 5m, 10m, 15m intraday bars around 09:30 ET open and scheduled macro release timestamps.
Inputs needed: Intraday OHLCV (SPY & ES — author specifically emphasizes comparing ES overnight/open with cash equities, pp. 45, 68, 238) + scheduled release timestamps.
Parameters the author leaves open: Exact open-window length (1m, 5m, 10m), volume ratio thresholds.
How the author says to confirm it: Check prior session's closing bars for preceding distribution/shooting star climax (Fig. 10.20, pp. 238–239) and check next 1–2 candles for low-volume pullback (validated) vs heavy reversal (trap).
Author's claimed result, if any: Claims opening trap-ups happen "time and time again" in ES and cash equities (pp. 68, 239) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 separately, classify every RTH opening 5m/15m wide-range candle (and every FOMC/CPI/NFP release bar) as High-TOD-Vol vs Low-TOD-Vol; measure continuation vs full-reversal probability over the next 30m/60m/RTH-close against unconditional opens.
Conflicts: Note Coulling's own Ch. 3 observation (pp. 45–46) that 24-hour ES Globex trading has reduced the surprise information in cash-market opening gaps compared to pre-electronic days.
```

---

### Method 3.17 — Delta Volume, Cumulative Delta Volume & Equivolume "Power Box"

```
Layer: 3
Method name: Bar Delta Volume, Cumulative Delta Volume & Equivolume Power Box
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 12, pp. 263–271 (Figs. 12.10–12.12)
What it claims to identify or do: Measures net aggressive buying vs selling order flow per bar (Delta Volume), tracks cumulative order-flow pressure across the session (Cumulative Delta), and combines bar range with normalized volume into a single Effort-Result box (Equivolume).
Exact rule:
  1. Bar Delta Volume (pp. 269–270, Fig. 12.12):
     Delta_t = Vol_at_Ask(t) - Vol_at_Bid(t)
     (Example p. 269: 200 bought at ask - 500 sold at bid = -300 net selling delta.)
  2. Cumulative Delta Volume (pp. 270–271):
     CumDelta_t = sum_{s=session_open}^{t} Delta_s
     Measures sustained intraday buying/selling pressure; divergence between rising price and falling CumDelta flags hidden selling.
  3. Equivolume Normalized Volume & "Power Box" (Richard Arms 1994, pp. 263–266, Fig. 12.10):
     - Box height = H_t - L_t (note: uses full High-Low range, NOT Open-Close, p. 265).
     - Box width = V_norm(t) = V_t / sum(V over displayed window).
     - Color = bullish if C_t > C_{t-1}, bearish if C_t < C_{t-1}.
     - "Power Box" (breakout validator, p. 266): BOTH wide H - L AND high V_norm.
     - Anomaly Box 1 (tall & thin): wide H - L + low V_norm; Anomaly Box 2 (short & fat): narrow H - L + high V_norm.
Timeframes it applies to: Intraday (1m, 5m, 15m, 1h) and daily; author specifically highlights E-mini index futures (ES) for Delta/Cumulative Delta (p. 271).
Inputs needed:
  - For Delta/CumDelta: trade-at-ask vs trade-at-bid volume (available in Layer 0 for 5m options flow, and derivable via Lee-Ready / quote-rule from Nov 2025–Jul 2026 SPY bid/ask quotes; NOT directly in Jan 2022–Oct 2025 1m OHLCV without tick data).
  - For Equivolume Power Box: standard OHLCV (all Layer 0 datasets).
Parameters the author leaves open: Normalization window length for V_norm, divergence lookback for CumDelta.
How the author says to confirm it: Author explicitly discloses (p. 263) she has NOT personally traded Equivolume/Candlevolume and critiques Equivolume for discarding the TIME dimension (Wyckoff's Law of Cause & Effect, pp. 266–267), preferring Candlevolume or standard candlesticks + volume + Delta.
Author's claimed result, if any: None (explicitly marked as introductory/future developments, p. 263).
How it could be measured:
  - Test Equivolume Power Box (H-L vs V_norm) directly against Method 3.10 (|C-O| vs V_rel) on 2022–2023 SPY/ES breakouts to see whether full range (H-L) or body (|C-O|) is a stronger Layer 3 predictor.
  - Test 5m options Cumulative Delta (call ask-bid minus put ask-bid, strictly bar-end lagged) vs SPY price for intraday divergence.
Conflicts: Equivolume defines candle color by C_t vs C_{t-1} and height by H - L, whereas Coulling's core VPA uses C_t vs O_t and body |C - O|.
```



---

## Book #3: *Trades About to Happen: A Modern Adaptation of the Wyckoff Method* — David H. Weis (1st ed., Wiley, 2013)

---

### Method 3.18 — Wyckoff Bar-by-Bar Price/Volume Logic (True-Range Ease of Movement, Gap-Adjusted Close, Change of Behavior, Hourly Volume Aberration & Net Up/Down Volume)

```
Layer: 3 (cross-ref L1 regime, L2 Methods 2.5–2.6, L4 Methods 4.15–4.18)
Method name: Wyckoff Bar Logic (True Range Effort Proxy, Gap-Adjusted Close Position, CHoCH, Hourly Vol Aberration & Net Up/Down Volume)
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Introduction (pdf p. 16), Chapter 4 (pdf pp. 52–72, Figs. 4.1–4.15), Chapter 6 (pdf pp. 92–93, 99, Fig. 6.9), Chapter 8 (pdf pp. 110–115, Figs. 8.2–8.5)
What it claims to identify or do: Reads institutional dominance, hidden absorption, and imminent trend shifts bar-by-bar using True Range, gap-adjusted close location, follow-through, intraday hourly volume aberrations, and net up/down volume.
Exact rule:
  1. True Range (TR) & Gap-Adjusted Close Position (Ch. 4 pdf pp. 54–55, 63–64, 93; Ch. 8 pp. 113–114):
     - TR_t = max(H_t, C_{t-1}) - min(L_t, C_{t-1})
     - Gap-Adjusted Close Position: CLV_TR(t) = (C_t - min(L_t, C_{t-1})) / TR_t  in [0, 1]
       * Rule (Fig. 4.1 #7–#8, pdf pp. 54–55; Fig. 6.3, p. 93): On gap bars, ALWAYS judge close strength via CLV_TR, NOT raw (C - L)/(H - L). A sharp gap-up bar closing near its intraday low can still be decidedly bullish if CLV_TR is high and it erases prior weakness; a gap-down narrow bar closing at its low has large TR and CLV_TR ~ 0 (bearish).
     - True Range as Volume Proxy (Fig. 4.9 p. 63; Fig. 8.4 p. 113): Plot 1-period TR_t as a histogram — large TR_t flags "ease of movement" / heavy institutional activity even when raw bar volume looks flat or is unavailable.
  2. Context-Dependent Bar Volume & Range Matrix (Ch. 4 pdf pp. 52–59, Fig. 4.3):
     - Weis EXPLICITLY REJECTS simplistic 4-cell volume rules (pdf p. 56):
       * Rising price + declining volume is NOT automatically bearish (strong uptrends often "gradually harden" with few sellers, pdf pp. 46, 56, 130).
       * Falling price + low volume is NOT automatically bullish — mid-decline narrow bars on low volume closing near lows = "No Demand / slip-sliding away" (bearish, Fig. 4.1 #9 & Fig. 4.3 bars 3b/4a, pdf pp. 55–57).
       * Narrow range + low volume IS bullish ("No Supply") specifically when occurring on a RETEST of a prior high-volume low / breakout (Fig. 4.3 bars 9a/9b, pdf p. 57).
     - Key bar warnings:
       * Narrow range on a move to a NEW HIGH = demand spent / upthrust warning (pdf pp. 59–60, 95).
       * Tight cluster of closes near bar highs = buoyancy / buyer absorption (pdf pp. 78, 103, 110); tight cluster of closes near bar lows = weak support / distribution (pdf p. 54).
       * Heavy volume + narrow range / tiny net progress = Effort without Reward (E/R -> opposing force absorbing, pdf pp. 76, 98–99).
  3. Change of Behavior (CHoCH — "Wad of Peanut Butter", Ch. 4 pdf pp. 60, 63–64, 69–71; Ch. 6 p. 92; Ch. 8 pp. 111–115):
     - Bearish CHoCH in an uptrend: single bar (or 2-bar break) prints the LARGEST downward True Range AND/OR LARGEST down-volume / largest net loss since the uptrend began (e.g., closing below prior bar's low for the first time, pdf p. 69).
     - Bullish CHoCH in a downtrend: symmetric — largest upward TR + heaviest up-volume erasing recent down bars.
     - Lack of Follow-Through Override (Ch. 4 pdf pp. 58–60, 70): An uptrend stays alive as long as threatening bearish CHoCH bars fail to produce downward follow-through on the next 1–2 bars.
  4. Intraday Hourly Volume Aberration (Ch. 6 pdf p. 99, Fig. 6.9):
     - Normally the 1st RTH hour (09:30–10:30 ET) has the highest volume of the session.
     - Flag an ABERRATION whenever ANY later RTH hour k (k >= 2) prints V_hour(k) > V_hour(1) -> signals active institutional campaign / breakdown or breakout shift into gear.
  5. Net Up/Down Volume (Tick-Difference Histogram) & Cumulative Net Volume (Ch. 8 pdf pp. 112–115, Figs. 8.3 & 8.5):
     - Per bar: NetVol_t = ActualVol_on_upticks(t) - ActualVol_on_downticks(t) (using actual share/contract volume, NOT tick count, pdf p. 112).
     - Cumulative Net Volume: CumNetVol_t = sum_s NetVol_s (explicitly distinguished from OBV, which classifies entire bar volume by close-to-close sign, pdf p. 114).
     - Focus ONLY on extreme readings (pdf p. 112): e.g., huge total volume on a climactic down bar accompanied by a LARGE POSITIVE NetVol_t (+1.2M shares, Fig. 8.3 day 59) reveals heavy short-covering / institutional buying hidden inside a red bar!
  Numeric thresholds for wide/narrow TR, high/low volume, and extreme NetVol: not specified by author (book gives one FX example threshold of 300 pips TR on GBP/JPY daily, p. 113). [Suggestion: wide TR >= 1.5 * median(TR_20); narrow TR <= 0.65 * median(TR_20); CHoCH = max opposing TR over last 20 bars AND V_rel >= 1.50; extreme NetVol = |NetVol_t| >= 2.0 * std(NetVol_20).]
Timeframes it applies to: 1m, 5m, 15m, 1h, 4h, daily, weekly, monthly.
Inputs needed: OHLCV (all Layer 0 SPY/ES/ETF datasets); Hourly Volume Aberration uses 1h RTH bars; Net Up/Down Volume requires tick/quote trade-direction data (available in Layer 0 for Nov 2025–Jul 2026 SPY quotes and 5m options bid/ask flow; proxy via 1m bar-level tick rule on 2022–2025).
Parameters the author leaves open: Lookback window for "largest opposing bar", exact TR/volume percentiles, close-cluster width tolerance.
How the author says to confirm it: Never read a single bar in isolation — always evaluate in sequence (2–3 bar follow-through) and relative to Layer 2 S/R lines & Layer 1 trend (pdf pp. 52, 55, 72).
Author's claimed result, if any: Extensive historical walkthroughs on S&P, DJIA, QQQ, X, SLW, FCX, GBP/JPY; no statistical backtest (author's claim, unverified).
How it could be measured:
  - Test each computable sub-feature on 2022 and 2023 SPY/ES separately: (a) Gap-adjusted CLV_TR vs raw CLV on gap opens, (b) 1-period TR histogram vs raw volume as breakout/reversal predictor, (c) Hourly Volume Aberration (Hour k > Hour 1) forward directional continuation over rest of RTH session, and (d) CHoCH bar followed by follow-through vs no follow-through.
Conflicts:
  - DIRECT CONFLICT WITH BOOK #2 (Coulling Method 3.10–3.11): Coulling classifies "wide up bar + low vol" as bearish anomaly and "wide down bar + low vol" as bullish trap, and measures spread via body |C - O|. Weis explicitly critiques those 4-cell formulas as "too simplistic" (pdf p. 56), measures spread via full True Range (H-L including gaps), and shows low-volume narrow declines are bearish mid-trend but bullish on retests of high-volume lows.
```

---

### Method 3.19 — Crabel Narrow-Range Contraction Signals (`2Bar NR`, `3Bar NR`, `NR4`, `ID/NR4`, `NR7`) & Wyckoff "Hinge"

```
Layer: 3 (cross-ref L2 Method 2.5–2.6, L4 Method 4.18 pullback compression)
Method name: Contraction/Expansion Narrow-Range Indicators (2Bar NR, 3Bar NR, NR4, ID/NR4, NR7 & Wyckoff Hinge)
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 4 (pdf pp. 54, 65–69, Figs. 4.1 #6, 4.9–4.13); citing Toby Crabel, Day Trading with Short Term Price Patterns and Opening Range Breakout (1990), pp. 164, 177
What it claims to identify or do: Quantifies exact relative price-range contraction ("Principle of Contraction/Expansion" / Wyckoff "Hinge") that precedes an explosive volatility expansion / trend bar.
Exact rule:
  Let R_t = H_t - L_t be the single-bar range of bar t (for multi-bar spans, combined range = max(H) - min(L) across the consecutive bars):
  1. 2Bar NR (pdf p. 65):
     R2_t = max(H_t, H_{t-1}) - min(L_t, L_{t-1})
     Trigger = True iff R2_t < min_{k=1..19}(R2_{t-k})  (narrowest 2-consecutive-bar range in the last 20 bars/sessions).
  2. 3Bar NR (pdf pp. 65–67):
     R3_t = max(H_t, H_{t-1}, H_{t-2}) - min(L_t, L_{t-1}, L_{t-2})
     Trigger = True iff R3_t < min_{k=1..19}(R3_{t-k})  (narrowest 3-consecutive-bar range in the last 20 bars/sessions).
  3. NR4 (pdf p. 66):
     Trigger = True iff R_t < min(R_{t-1}, R_{t-2}, R_{t-3})  (narrower than each of the prior 3 bars).
  4. ID/NR4 (Inside Day + NR4, pdf p. 66):
     Trigger = True iff NR4(t) AND H_t <= H_{t-1} AND L_t >= L_{t-1}.
     (Caveat noted p. 66: holiday thin-volume sessions dilute ID/NR4 reliability — filter out US market half-days / holiday sessions.)
  5. NR7 (pdf pp. 66, 69):
     Trigger = True iff R_t < min(R_{t-1}, ..., R_{t-6})  (narrower than each of the prior 6 bars).
  6. Wyckoff "Hinge" (pdf pp. 54, 66):
     Qualitative equivalent of an ultra-narrow bar or multi-bar inside contraction ("dead center") acting as the hinge from which a major swing opens.
  7. Direction / Context Filter (Crabel & Weis synthesis, pdf pp. 65–66):
     - Narrow-range triggers alone are DIRECTION-NEUTRAL contraction alerts.
     - Crabel notes: 2Bar NR tends to trend intraday in the breakout direction regardless of prior trend; 3Bar NR's 2-to-5-day follow-through depends strongly on the primary trend (pdf p. 66).
     - Weis's integration rule (pdf p. 66): Trade the next-bar breakout in the direction favored by Layer 1 trend + Layer 2 S/R context (e.g., 3Bar NR with contracting volume on a pullback to a high-volume breakout -> go long on next open or breakout above opening range).
Timeframes it applies to: Daily (Crabel's original definition for intraday ORB / 2–5 day swings) and weekly/monthly (Weis p. 66); directly computable on intraday 15m/1h/4h bars too.
Inputs needed: OHLCV (SPY / ES) + US holiday/half-day calendar filter.
Parameters the author leaves open: Exact Opening Range Breakout (ORB) offset ("a specified number of points above/below the opening range", pdf p. 66 — Crabel's stretch value is not printed in Weis's book). [Suggestion: test breakout above prior bar High / below prior bar Low, OR ORB offset = 0.5 * median(|O - L|, |H - O|)_10.]
How the author says to confirm it: Combine with Wyckoff volume contraction (low volume on pullback contraction = bullish springboard) and Layer 1 dominant trend (Crabel quote p. 65: "The primary is the trend and it overrides all other particulars of market context").
Author's claimed result, if any: Cites Crabel's empirical tests showing elevated intraday trend-day probability after 2Bar NR, 3Bar NR, NR4, ID/NR4 (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, compute 2Bar NR, 3Bar NR, NR4, ID/NR4, and NR7 on Daily (and 1h/15m) bars; measure next-bar realized range expansion ratio (R_{t+1} / R_t) and directional breakout expectancy (with vs without Layer 1 trend alignment and contracting volume).
Conflicts: None — provides exact, parameter-free computable definitions for the qualitative "narrow range / coiled spring" signals in Book #2 (Coulling).
```

---

### Method 3.20 — Weis Wave Construction (Reversal-Filtered Waves, Cumulative Wave Volume, Duration/Speed, Dual-Scale & Market-Leader Wave)

```
Layer: 3 (cross-ref L1 trend structure, L4 Method 4.19, L8 Method 8.8)
Method name: Weis Wave Cumulative Volume, Duration, Speed & Dual-Scale Wave Analysis
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 9 (pdf pp. 117–146, Figs. 9.1–9.12), Chapter 10 (pdf pp. 148–161, Figs. 10.1–10.12), Chapter 11 (pdf pp. 174–176, Figs. 11.13–11.15)
What it claims to identify or do: Groups alternating buying and selling swings via a causal price-reversal filter and accumulates total volume, duration, and speed per wave — exposing institutional force that is "lost in time" on fixed-interval bar volume histograms.
Exact rule:
  1. Causal Wave State Machine (Ch. 9 pdf pp. 127–130; Ch. 10 pp. 148–154):
     Inputs: sequence of closing prices C_t and volumes V_t (from 1m, 3m, 5m, daily, or tick bars) + minimum reversal size theta > 0.
     Maintain state: direction d in {+1 (up-wave), -1 (down-wave)}, wave start price S_w, current wave extreme E_w, cumulative wave volume W_vol, wave bar/minute duration D_w, pending counter-move volume P_vol, pending duration P_dur:
     - If d == +1:
       * If C_t >= E_w: E_w = C_t; W_vol += P_vol + V_t; D_w += P_dur + dt_t; P_vol = 0; P_dur = 0.
       * Else if E_w - C_t >= theta:
           -> FINALIZE completed up-wave (start = S_w, end = E_w, length L_w = E_w - S_w, volume = W_vol, duration = D_w, speed = L_w / D_w).
           -> START new down-wave: d = -1, S_w = E_w, E_w = C_t, W_vol = P_vol + V_t, D_w = P_dur + dt_t, P_vol = 0, P_dur = 0.
       * Else (0 < E_w - C_t < theta):
           -> Hold in pending buffer: P_vol += V_t; P_dur += dt_t (NOT yet committed until either new high or reversal >= theta, pdf p. 128).
     - If d == -1: exact symmetric logic (reversal triggers when C_t - E_w >= theta).
     - Overnight Continuity Rule (Ch. 9 pdf p. 145): Do NOT reset waves at session close; carry active wave & pending volume continuously into the next session's open.
  2. Book Example Reversal Settings theta (Ch. 10–11):
     - S&P 500 E-mini (ES) intraday: theta = 0.50 pts (5m / 1000-tick, pp. 151, 161), 0.75 pts (100-tick / intraday, pp. 159, 174), 1.25 pts (1000-tick larger wave, p. 161) [note: 2011–2012 ES traded around 1350–1455, so 0.50–1.25 pts ~ 0.035%–0.09% of price! Suggestion: scale theta dynamically by price% or ATR, e.g., 0.5 * ATR_1m or 0.05% / 0.12% of SPY/ES price].
     - Individual stocks (X, BA, CLF, NEM): theta = $0.10 (daily or 5m/100-tick, pp. 152–158).
     - Currencies (EUR, AUD): theta = 3 pips (fast) & 7 pips (slow) (pp. 148–150, 160).
  3. Core Wave Diagnostic Metrics (Ch. 9–10 pdf pp. 130–161):
     - Wave Dominance / CHoCH: Compare consecutive same-direction and opposing waves across (L_w, W_vol, D_w):
       * Bearish shift in uptrend: up-waves shrink in L_w, W_vol, D_w AND/OR a down-wave prints the largest W_vol and/or D_w since the rally began (pp. 130, 132, 148, 158).
       * Bullish shift in downtrend: down-waves shrink in L_w, W_vol, D_w AND/OR an up-wave prints the largest W_vol since the decline began (pp. 145, 160).
     - Wave Pace (pp. 130, 132): Fraction of minutes/bars within the wave that advance or hold the wave extreme (high pace = robust demand/supply; low pace like 3 of 15 min = weak interest).
     - Climactic Wave Speed & Late-Wave Volume Bulge (pp. 149–150): Same price distance L_w covered in drastically less time D_w (extreme L_w / D_w) OR a sudden bulge in cumulative wave volume in the final bar(s) of a wave = climactic exhaustion.
     - High-Effort / Low-Angle Flat Wave (pp. 151, 154–155, Figs. 10.3, 10.7, 10.8): Very large W_vol + long D_w + tiny price progress L_w (very low angle L_w / D_w) = extreme effort with no reward (absorption/distribution).
     - Dual-Scale Nested Waves (pp. 160–161, Fig. 10.12): Run a small theta_fast inside a larger theta_slow (e.g., 0.50 pt + 1.25 pt on ES) so fast wave catches CHoCH & low-volume pullback turns inside the slow trend.
     - Market-Leader Benchmark Wave (Ch. 11 pdf p. 176): Plot SPY or ES Weis Wave alongside individual stocks/sectors to detect lead/lag divergence (modern version of Wyckoff's 5-stock Wave).
Timeframes it applies to: 1m, 3m, 5m, 15m, 1h, daily (and tick-bar charts: Weis uses 100/250/500/1000/3000/9000-tick bars where available, pp. 148, 154, 158).
Inputs needed: 1m/5m/daily OHLCV (SPY, ES, QQQ, IWM, megacaps — all in Layer 0; note 1m closes directly reproduce Weis's Ch. 9–10 wave charts without needing tick data).
Parameters the author leaves open: Optimal reversal size theta per asset/volatility regime, exact numeric ratios defining "diminishing" vs "largest" wave volume, lookback window of prior waves for comparison.
How the author says to confirm it: Superimpose Weis Wave directly onto price bars (or hide bars to reduce noise, p. 150) and anchor Layer 2 S/R + trendlines to wave pivots; confirm wave volume signals with Shortening of Thrust (Method 3.21).
Author's claimed result, if any: Claims wave volume clearly reveals supply/demand shifts that are completely invisible on equal-time bar volume charts (Figs. 10.1, 10.5, 10.6, 11.13 vs 11.14, pdf pp. 148–154, 174–175) (author's claim, unverified).
How it could be measured:
  - CRITICAL PRIORITY #1 TEST FOR LAYER 3: Implement the exact causal Weis Wave state machine on 1m SPY and ES (using % or ATR-scaled theta, e.g., 0.05%, 0.10%, 0.25% on 1m closes) for 2022 and 2023 separately.
  - Benchmark Weis Wave cumulative volume ratios (current wave vol vs prior same-dir wave vol, and vs prior opp-dir wave vol) directly against standard equal-time bar volume (Method 3.10) for predicting next-wave continuation vs reversal!
Conflicts: Directly challenges equal-time bar-volume analysis (Book #2 Coulling) by arguing fixed time-slices break up institutional waves ("the message of the volume is lost in time", pdf p. 148, 175). Note also that a Weis Wave pivot is confirmed ONLY after price reverses by theta (causal lag = theta), so live testing must strictly enter AFTER the reversal bar that crosses theta — zero lookahead!
```

---

### Method 3.21 — Shortening of the Thrust (`SOT`) Multi-Push Exhaustion Metric

```
Layer: 3 (cross-ref L2 Method 2.6 wedges, L3 Method 3.20 Weis Wave, L4 Method 4.19)
Method name: Shortening of the Thrust (SOT) — 3-to-4 Push Incremental Progress Decay
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 3 (pdf pp. 37, 40), Chapter 4 (pdf pp. 52, 56–58, 70), Chapter 5 (pdf p. 79, Fig. 5.6), Chapter 10 (pdf pp. 156–159, Figs. 10.9–10.11)
What it claims to identify or do: Detects momentum exhaustion across 3–4 consecutive impulse waves by measuring shrinking incremental price gains (high-to-high or low-to-low) paired with wave volume divergence or effort-without-reward.
Exact rule:
  1. Incremental Thrust Measurement (Rule 4, pdf pp. 79, 156–157):
     - ALWAYS measure thrust from the actual PRICE BAR HIGHS / LOWS of consecutive impulses, NOT from wave close turning points (pdf p. 157).
     - Upward impulses with progressive swing highs H_1 < H_2 < H_3 (< H_4):
       Thrust_2 = H_2 - H_1,   Thrust_3 = H_3 - H_2   (, Thrust_4 = H_4 - H_3)
       Upward SOT occurs when Thrust_k < Thrust_{k-1} (e.g., UNP downward example p. 79: 4.66 -> 3.97 -> 1.56 -> 0.81).
     - Downward impulses with progressive swing lows L_1 > L_2 > L_3 (> L_4):
       Thrust_2 = L_1 - L_2,   Thrust_3 = L_2 - L_3   (, Thrust_4 = L_3 - L_4)
       Downward SOT occurs when Thrust_k < Thrust_{k-1}.
  2. Weis's 4 Explicit Guidelines (Ch. 10 pdf p. 157):
     - Guideline 1 (Count = 3 or 4 waves): Look for SOT on the 3rd or 4th consecutive impulse wave accompanied by EITHER:
       (a) Declining wave volume (tired demand/supply — momentum exhaustion), OR
       (b) Heavy wave volume (large effort producing tiny incremental reward — opposing institutional absorption).
     - Guideline 2 (Count > 4 waves — Strong Trend Veto!): If > 4 consecutive waves occur with persistent SOT, DO NOT blindly fade — the trend may be too strong / grinding ("levitating").
     - Guideline 3 (Count = 2 waves): If only 2 waves occur with small progress on the 2nd wave, classify it as a Spring or Upthrust (Methods 4.15–4.16), NOT SOT.
     - Guideline 4 (Higher-TF Override): Always check daily / higher-TF structural context before fading intraday SOT (e.g., do not buy a minor intraday downward SOT right beneath a major daily upthrust reversal).
  Numeric ratio threshold for how much shorter Thrust_k must be vs Thrust_{k-1}: not specified by author. [Suggestion: Thrust_k <= 0.50 * Thrust_{k-1} AND wave_count in {3, 4}, with final wave volume either <= 0.70 * prev_wave_vol (exhaustion) OR >= 1.30 * prev_wave_vol (effort-no-reward).]
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, daily, weekly) — Weis calls it "the most common trade setup on intraday charts" (pdf p. 157).
Inputs needed: OHLCV + causal swing/wave impulse detector (Layer 1 swings or Method 3.20 Weis Wave).
Parameters the author leaves open: Exact shrinkage ratio (Thrust_k / Thrust_{k-1}), exact wave reversal size defining separate impulses, exact volume divergence/spike cutoffs.
How the author says to confirm it: Confirm with (a) opposing wave CHoCH (first larger opposing wave volume), (b) converging trendlines / reverse trendline overshoot (Method 2.6), and (c) higher-timeframe context (Guideline 4).
Author's claimed result, if any: Calls SOT the most common intraday setup (pdf p. 157), noting it improves on the "Three-Push Method" (which relies only on oscillator divergence without measuring thrust shortening); no numeric win-rate reported (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (5m, 15m, 1h), count consecutive HH (or LL) impulses and test forward reversal return when Thrust_3 / Thrust_2 <= 0.5 vs > 0.5, stratified by (a) final-wave volume (low vs average vs heavy) and (b) wave count (3–4 vs >4 to empirically verify Guideline 2!).
Conflicts: None (formalizes and sharpens Coulling's qualitative wave-volume divergence in Method 3.11 with exact bar-extreme thrust math and the >4-wave trend-veto rule).
```

---

### Method 3.22 — Time-and-Volume-Annotated Renko Bricks & Point-and-Figure Column-Duration Proxy

```
Layer: 3 (cross-ref L2 congestion, L4 Method 4.19, L5 Method 5.6, L8 Method 8.8)
Method name: Renko Brick Volume/Duration & P&F Column-Duration Tape-Reading Indicators
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 11 (pdf pp. 166–179, Figs. 11.6–11.17)
What it claims to identify or do: Removes fixed-time bar noise by discretizing price into constant-size Renko bricks (or P&F columns) while attaching exact per-brick volume, cumulative wave volume, and elapsed duration (minutes per brick/column) to pinpoint institutional absorption and climaxes.
Exact rule:
  1. Renko Brick State Machine (Ch. 11 pdf pp. 168–170, Fig. 11.8):
     Given constant brick size B > 0 and incoming price stream (1m closes or tick prices):
     - Suppose last completed brick was an UP-brick covering [P - B, P]:
       * New UP-brick [P, P + B] completes when price reaches >= P + B.
       * Reversal DOWN-brick [P - 2*B, P - B] completes when price falls to <= P - 2*B (requires a 2*B reversal from the top of the last up-brick, e.g., $1 brick from 9->10 needs $11 for next up-brick or $8 for reversal down-brick, pdf p. 169).
     - Symmetric after a completed DOWN-brick [P, P + B]: next down-brick at P - B; reversal up-brick at P + 2*B.
     - Book ES brick sizes (pp. 169, 172, 177–178): B = 0.50, 0.75, or 1.0 pt for intraday tape reading; B = 4.0 pts for intermediate 20+ pt swing holding. Stocks: $0.10 (intraday) or $0.30 (swing, >$20 stocks). [Suggestion: scale B to current ES/SPY price% or daily ATR, e.g., B = 0.05%–0.10% intraday, 0.25%–0.35% swing.]
  2. Attached Brick & Wave Effort Metrics (pp. 169–178, Figs. 11.9–11.11, 11.15–11.17):
     For each completed brick j, record:
     - Vol_brick(j) = total share/contract volume accumulated while brick j formed.
     - Dur_brick(j) = elapsed minutes taken for brick j to complete.
     - Vol_wave = sum of Vol_brick across consecutive same-direction bricks.
     Computable Renko Signals:
     (a) Effort-No-Reward / Top Brick Climax (pp. 170, 172, 178): Single extreme-high brick with abnormally high Vol_brick AND long Dur_brick (e.g., ES 0.75-pt top brick taking 15m on 35k contracts, Fig. 11.11) -> sellers absorbing at the ask; confirmed when next reversal down-brick(s) print even larger volume/duration -> SHORT.
     (b) Single-Brick Dominance CHoCH (p. 176, Fig. 11.15 UNP): A SINGLE reversal down-brick whose Vol_brick exceeds the ENTIRE cumulative Vol_wave of the preceding multi-brick up-wave (e.g., 128k single 10c down-brick > 104k 60c up-wave) -> decisive supply takeover!
     (c) Accumulation / Bag-Holding Bricks (p. 171, Fig. 11.10 TVIX): Heavy Vol_brick + long Dur_brick on brief down-bricks at progressively HIGHER lows -> institutional buying absorbing offers; confirmed by a subsequent tiny-volume pullback brick ("springboard", pp. 171, 178).
     (d) Prime Mover vs Stopping Brick (p. 177, Fig. 11.16 ES 4-pt): When >= ~25% of an entire multi-brick wave's volume concentrates in the final brick at an extreme -> stopping/climactic action -> take profits on first reversal brick!
  3. Point-and-Figure Column Duration as Volume Proxy (pp. 166–168, 173–174, Figs. 11.6–11.7, 11.12):
     - On a P&F chart (e.g., ES 0.25 x 3 from 1m closes, Fig. 11.12), record Dur_col = elapsed minutes spent in each X or O column ("one can substitute time for volume", p. 167).
     - RTH Clipping Rule (p. 173): Clip / separate overnight Globex columns because thin overnight speed produces huge minute counts that dwarf RTH readings.
     - Signal: Largest RTH downtime column following an upthrust + short weak up-column -> short on break below the down-column's low (p. 173).
Timeframes it applies to: Price-based (independent of fixed time bars), constructed from 1m closes (all Layer 0 datasets) or tick data.
Inputs needed: 1m OHLCV (SPY / ES — exact brick volume & duration computable from 1m bars).
Parameters the author leaves open: Brick size B per volatility regime, exact volume/duration spike percentiles for climax/absorption bricks, overnight clipping cap.
How the author says to confirm it: Combine Renko brick anomalies with horizontal S/R levels drawn across Renko swing highs/lows and Renko/P&F congestion counts (Method 5.6).
Author's claimed result, if any: Calls Volume+Duration Renko "the consummate tape reading medium — goes beyond anything Wyckoff ever constructed" (pp. 168, 172); annotated ES/UNP/TVIX/AUD walkthroughs, no statistical backtest (author's claim, unverified).
How it could be measured:
  - Build exact causal 1m-close Renko series on 2022 and 2023 SPY/ES separately (testing B = 0.05%, 0.10%, 0.20% of price) with per-brick volume and elapsed minutes; test forward 5-brick return after (a) Single-Brick Dominance CHoCH, (b) Low-Volume Pullback Brick after high-volume impulse, and (c) High-Volume/High-Duration Top/Bottom Climax Brick vs baseline bricks.
Conflicts: None — complements Method 3.20 (Weis Wave) and Method 3.17 (Equivolume), while fixing Equivolume's main flaw (discarding time, noted by Coulling p. 266) by explicitly plotting Minutes per Brick alongside Volume per Brick!
```

---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 3.23 — AVWAP Directional Control, Slope Rate-of-Change, Volume-Driven Acceleration ("Speed") & Flat-AVWAP Chop Filter

```
Layer: 3 (cross-ref L2 Methods 2.7–2.8, L4 all AVWAP setups, L8 Method 8.11)
Method name: AVWAP Slope Directional Control, Volume-Weighted Speed/Acceleration & Flat-Chop Neutrality Filter
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 1 ("Who is in Control?", pdf pp. 38–39, Charts 1.2–1.3), Part I Ch. 5 ("AVWAP Components", "Speed and Lag", "Standard Deviation Bands", "VWMA", pdf pp. 77–78, 86–89, Charts 5.2, 5.6–5.8), Part II Ch. 2 ("Going Deeper: Slope of the AVWAP", "Rising AVWAP", "Declining AVWAP", "Oscillate Above and Below AVWAP", pdf pp. 108–127, Charts 2.5, 2.12–2.17), Part II Ch. 5 (Chart 5.3, pdf p. 193)
What it claims to identify or do: Quantifies whether buyers or sellers control the trend from any anchor point using AVWAP slope and price location, detects volume-driven trend acceleration ("speed"), and filters out trendless choppy markets where price oscillates across a flat AVWAP.
Exact rule:
  Given any active AVWAP_t computed from anchor t_0 (Method 2.7) and current price P_t:
  1. THREE-STATE BUYER/SELLER CONTROL REGIME (Part I Ch. 5 Chart 5.2 pdf p. 78; Part II Ch. 2 Chart 2.12 pdf pp. 116–118):
     - BULLISH CONTROL ("innocent until proven guilty"): AVWAP slope > 0 (rising) AND P_t > AVWAP_t.
       * Bias: Long-only; avoid new short sales (pdf p. 121).
     - BEARISH CONTROL ("guilty until proven innocent"): AVWAP slope < 0 (declining) AND P_t < AVWAP_t.
       * Bias: Short-only; avoid new long purchases (pdf p. 124).
     - NEUTRAL / CHOP REGIME ("Oscillate Above and Below AVWAP", Chart 2.17 pdf pp. 125–126): AVWAP slope ~ 0 (flat) AND price crosses repeatedly above and below AVWAP.
       * Action: NO TRADE on this timeframe ("no edge in being long or short... cash is a good position, find another market, or switch timeframe", pdf pp. 125–126).
  2. SLOPE MAGNITUDE ("AGGRESSIVENESS") & VOLUME-DRIVEN ACCELERATION ("SPEED") (Part I Ch. 5 Chart 5.6 pdf pp. 86–87; Part II Ch. 2 pdf pp. 117, 119–120, 175):
     - Slope direction and rate of change are MORE important than a single bar's position above/below AVWAP (pdf pp. 108, 117).
     - Steeper positive/negative AVWAP slope = more aggressive buyers/sellers and higher probability that pullbacks to AVWAP bounce/reject (pdf pp. 117, 175).
     - Natural time-decay vs Volume Speedup: as elapsed bars N = t - t_0 grow, AVWAP slope naturally flattens because each new bar has smaller weight; HOWEVER, a sudden volume spike shifts the weighted sum rapidly, causing a visible kink / sharp slope acceleration ("speed up", Chart 5.6 pdf p. 87) — a uniquely volume-driven momentum surge absent from time-based moving averages.
  3. ANTI-WHIPSAW FIRST-PIERCE RULE (Charts 2.14 & 2.16, pdf pp. 119–120, 124–125):
     - Do NOT flip bearish on the first brief dip of price below a RISING AVWAP, nor flip bullish on the first brief poke above a DECLINING AVWAP.
     - True trend reversal requires a 3-step sequence: (a) AVWAP slope flattens out, (b) price crosses to the opposite side, and (c) price stays "trapped" on the new side of AVWAP (fails to reclaim it).
  4. EXPLICIT AUTHOR REJECTIONS (WHAT DOES NOT WORK / AUTHOR AVOIDS):
     - Rolling VWMA rejected (Part I Ch. 5, Chart 5.8, pdf pp. 88–89): dropping old bars destroys the event anchor and makes 50-VWMA nearly indistinguishable from 50-SMA.
     - AVWAP-vs-AVWAP crossovers rejected (Part II Ch. 5, Chart 5.3, pdf p. 193): "Some traders believe an AVWAP cross [shorter AVWAP crossing longer AVWAP] is useful, but I've noticed no significant trade advantage in them."
     - AVWAP Standard Deviation / Percent Offset bands (Part I Ch. 5, Chart 5.7, pdf pp. 87–88; Part II Ch. 3, Chart 3.0, pdf pp. 131–132): author explicitly chooses NOT to use volatility bands ("manage risk based on trends, not on mathematical tendencies"), though notes others use +/- 2 SD bands to flag overextension.
  Numeric thresholds for slope lookback K, "flat" deadband epsilon, chop cross-count, and "trapped" duration: not specified by author.
  [Suggestion: compute normalized slope s_t = (AVWAP_t - AVWAP_{t-K}) / (K * ATR_20) with K in {5, 10, 20} bars; classify Flat if |s_t| < 0.02 (calibrated on 2022–2023); classify Chop if |s_t| < 0.02 AND price crossed AVWAP >= 3 times in last 20 bars; measure Volume Speedup as delta_slope_t = (AVWAP_t - AVWAP_{t-1}) / (median(|delta_AVWAP|) over prior 20 bars) weighted by V_rel; measure "trapped" as >= 3 consecutive closes on the new side after slope flattens.]
Timeframes it applies to: All timeframes (1m, 2m, 5m, 15m, 30m, 65m, daily, weekly).
Inputs needed: 1m OHLCV (SPY / ES) to compute AVWAP_t and bar volume; ATR for [Suggestion] slope normalization.
Parameters the author leaves open: Slope measurement window K, flat-slope cutoff epsilon, number of oscillations defining "chop", consecutive bars defining "trapped", and exact overextension distance from AVWAP.
How the author says to confirm it: Confirm AVWAP slope alignment with higher-timeframe trend (50-DMA / 5-DMA, Method 3.25) and actual price structure (higher-highs/higher-lows vs lower-lows/lower-highs).
Author's claimed result, if any: Claims AVWAP is the most accurate objective visual measure of buyer/seller control (pdf pp. 35, 40); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES 1m & 15m data separately:
    1. Condition forward returns (15m, 60m, EOD) on the 3 AVWAP states (Bullish Control, Bearish Control, Flat/Chop) vs unconditional baseline.
    2. Test the Flat-AVWAP Chop Filter as a trade-gating rule on existing Layer 4 setups (win rate & Sharpe WITH vs WITHOUT blocking Flat/Chop bars).
    3. Test Shannon's two negative claims directly: verify whether (a) AVWAP-vs-AVWAP crossovers and (b) rolling VWMA have inferior forward-return IC compared to single-anchor AVWAP slope + price location.
Conflicts:
  - Book #1 Method 3.5 / 8.2 uses time-based MA crossovers (`MA_fast > MA_slow`) for trend direction and exits; Shannon explicitly prefers cumulative anchored VWAP slope over rolling VWMA and explicitly dismisses AVWAP-to-AVWAP crossovers (`pdf pp. 88–89, 193`).
  - Book #1 Method 3.1/3.2 and Bollinger/SD mean-reversion bands trade overextension extremes directly; Shannon avoids SD bands and warns against contrarian fading of sloped AVWAPs (`pdf pp. 73–74, 88`).
```

---

### Method 3.24 — Volume Confirmation, High-Volume Shock Events (`>= 1.5x` Normal) & Price-vs-Time Correction Strength Grading

```
Layer: 3 (cross-ref L2 Method 2.7, L4 Methods 4.20–4.21, L1 trend regime)
Method name: Trend Volume Profile, >= 1.5x High-Volume Catalyst Shock & Price-vs-Time Correction Grading
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 2 ("Volume", "Price and Volume Relationship", "Volume is Always Second to Price", pdf pp. 47–50, Charts 2.3–2.4), Part II Ch. 4 ("Anchor to High-Volume Events", pdf pp. 158, 160–163, Charts 4.1–4.2), Part II Ch. 5 ("How the Pinch Forms", "How Committed Are Buyers and Sellers?", pdf pp. 189, 200–201), Appendix A ("Price and Time Corrections", pdf pp. 340–342, Charts A-4 & A-5)
What it claims to identify or do: Distinguishes healthy trend volume behavior and high-conviction >= 1.5x volume shock events from weak/non-confirming moves, and grades whether a consolidation is a stronger "time correction" or a weaker "price correction".
Exact rule:
  1. VOLUME AS SECONDARY CONFIRMATION (Part I Ch. 2, pdf pp. 47–50, Chart 2.4):
     - Volume is NEVER a standalone timing signal ("volume is always secondary to price — only price pays", pdf pp. 47, 50).
     - Healthy trend volume cycle (pdf p. 49): volume expands in the direction of the primary trend, peaks near turning points, and diminishes during counter-trend pullbacks/pauses (and contracts alongside price range inside an AVWAP Pinch, pdf p. 189).
     - CRITICAL EXCEPTION (Chart 2.4, pdf pp. 49–50): Declining volume during an uptrend is NOT automatically bearish ("often a simple lack of supply in a stock with healthy demand... Volume does not have to continue to rise to support an uptrend"). Do NOT sell/short solely on rising price + falling volume.
     - Baseline volume reference shown on author's charts: 20-period simple moving average of volume (pdf p. 49, Chart 2.3/2.4: "purple line overlaid on the volume bars is the 20-day moving average").
  2. HIGH-VOLUME EVENT / BREAKOUT SHOCK THRESHOLD (Part II Ch. 4, pdf pp. 158, 160–163):
     - Author's explicit numeric cutoff: "Unusually high-volume (loosely defined as 1.5x normal volume)" accompanied by a larger-than-normal price move (gap or range breakout).
     - Formula: V_bar >= 1.5 * MA_20(V) (for intraday bars, adjust MA_20 to time-of-day normalized expected volume due to the U-shaped intraday volume curve documented in Part I Ch. 3, Chart 3.1, pdf p. 59).
     - Meaning: resets crowd psychology -> triggers a mandatory new AVWAP anchor (Method 2.7) and increases odds of sustained trend continuation ("range break", pdf pp. 161, 200–201).
  3. PRICE CORRECTION vs TIME CORRECTION STRENGTH GRADING (Appendix A, Charts A-4 & A-5, pdf pp. 340–342):
     - After an impulse wave, markets rest via either:
       (a) TIME CORRECTION: sideways tight-range consolidation with minimal retracement of the prior impulse.
       (b) PRICE CORRECTION: deeper counter-trend pullback retracing a meaningful portion of the impulse.
     - Directional interpretation:
       * In an UPTREND: Time Correction > Price Correction (stronger bullish continuation signal — indicates aggressive underlying bid unwilling to let price drop; Price Correction remains bullish only while forming a higher-low).
       * In a DOWNTREND: Time Correction > Price Correction for bearish continuation (sideways bear flag shows weak demand unable to lift price, making breakdown continuation highly likely).
     - Numeric retracement cutoff separating Time vs Price Correction: not specified by author.
     [Suggestion: define retracement depth r = (impulse_extreme - correction_extreme) / impulse_height; classify Time Correction if r <= 0.25–0.33 and duration >= 5 bars; Price Correction if 0.33 < r < 0.65 (while preserving higher-low / lower-high).]
Timeframes it applies to: 1m, 5m, 15m, 30m, 65m, daily.
Inputs needed: OHLCV (SPY / ES), 20-bar (or 20-day TOD-adjusted) volume baseline, active impulse swing high/low.
Parameters the author leaves open: Exact TOD normalization for intraday "normal volume", minimum price-move size for a "larger than normal price move", and exact retracement % separating Time vs Price correction.
How the author says to confirm it: Always pair volume expansion (>= 1.5x) and time/price correction classification with price structure (higher-high / lower-low break) and AVWAP control (Method 3.23).
Author's claimed result, if any: Qualitative chart illustrations (Charts 2.4, 4.1–4.2, A-4–A-5); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately:
    1. Test whether breakouts/gaps with V_rel >= 1.5x (TOD-normalized) have significantly higher 1h/1d/5d drift continuation and stronger subsequent AVWAP bounce rates than breakouts with V_rel < 1.5x.
    2. After confirmed Layer 1 impulse swings, compare continuation hit-rate and forward R-multiple following shallow Time Corrections (r <= 0.30) vs deeper Price Corrections (0.30 < r <= 0.65).
Conflicts:
  - DIRECT CONFLICT WITH BOOK #2 (Coulling Methods 3.10–3.11): Coulling flags rising price + falling/low volume as a bearish trap/anomaly requiring caution or exit. Shannon (Chart 2.4, pdf pp. 49–50) aligns directly with **Book #3 (Weis Method 3.18, pdf p. 56)** in explicitly stating that an uptrend can healthily rise on falling volume due to lack of supply and should NOT trigger bearish action by itself.
  - Aligns with Book #3 Method 3.19 (Crabel NR/contraction) and Book #2 Method 4.13 (coiled consolidation) on volume + range contraction preceding energetic breakouts.
```

---

### Method 3.25 — Three-Timeframe Trend Alignment Engine (`50-DMA`, Intraday `1,950-Min 5-DMA`, & 4-Stage Sub-Stage Matrix)

```
Layer: 3 (cross-ref L0 Method 0.1, L1 frozen regime, L4 all setups, L8 Method 8.9)
Method name: 3-Timeframe Trend Alignment (50-DMA Primary + Intraday 5-DMA [1,950m] Intermediate + 4-Stage Sub-Stage Matrix)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 2 ("Time and Multiple Timeframes", pdf pp. 44–47, Charts 2.1–2.2), Part II Ch. 2 (Charts 2.10–2.11, pdf pp. 113–115, 121), Part II Ch. 7 ("Do Not Buy Stocks in Downtrends", Chart 7.2, pdf pp. 227–228), Appendix A ("The Four Stages of Market Structure", Graphic A-1, Charts A-2–A-3, pdf pp. 334–340), Appendix B ("Multiple Timeframes", "The Longer-Term and the 50-Day Moving Average", "Intermediate-Term and the 5-Day Moving Average", "Combine Timeframes for Longs/Shorts", Tables B-7, Charts B-2–B-11, pdf pp. 348–365)
What it claims to identify or do: Eliminates single-timeframe "timeframe confusion" by combining a long-term trend filter (50-DMA / Daily Stage), an intermediate-term setup/alignment gauge (exact 1,950-minute intraday 5-DMA + sub-stages), and a short-term entry chart.
Exact rule:
  Use a minimum of THREE timeframes (pdf pp. 46, 365):
  1. LONG-TERM / PRIMARY TREND FILTER (Daily chart, ~1 year lookback; Charts 2.10–2.11, B-4–B-5, pdf pp. 115, 353–355):
     - Reference indicator: 50-Day Simple Moving Average (50-DMA; equivalent to 10-Week MA on weekly chart) + Higher-High/Higher-Low (HH/HL) vs Lower-High/Lower-Low (LH/LL) swing structure.
     - Stage 2 Uptrend ("innocent until proven guilty"): Price > 50-DMA AND 50-DMA slope > 0 AND HH/HL structure -> LONG candidates ONLY (a couple of brief closes below a rising 50-DMA do NOT invalidate the trend — slope direction matters more than occasional pierces, Chart 2.10 pdf p. 115).
     - Stage 4 Downtrend ("guilty until proven innocent"): Price < 50-DMA AND 50-DMA slope < 0 AND LH/LL structure -> SHORT candidates ONLY; NEVER buy "dips" (Chart 7.2 pdf pp. 227–228).
     - Stage 1 Accumulation / Stage 3 Distribution (Neutral): Flat 50-DMA with price crossing above and below -> AVOID ("cash is a position", pdf p. 353).
  2. INTERMEDIATE-TERM ALIGNMENT GAUGE (30m or 65m chart, ~25–40 days lookback; Table B-7, Charts B-6–B-11, pdf pp. 355–364):
     - Reference indicator: EXACT 5-Day Simple Moving Average computed strictly on intraday bars using 5 * 390 = 1,950 RTH minutes (NEVER use a 5-period MA on daily bars intraday because it contains only 4 full days + partial day, pdf p. 356):
       * Exact Table B-7 periods (bar_minutes -> 5-DMA_periods):
         5m -> 390 | 10m -> 195 | 15m -> 130 | 30m -> 65 | 39m -> 50 | 65m -> 30 | 78m -> 25 | 130m -> 15 | 195m -> 10.
     - DO NOT fight the direction of the 5-DMA (pdf p. 365).
     - INTERMEDIATE SUB-STAGE MATRIX (Charts B-8–B-11, pdf pp. 357–364):
       * When Primary (Daily) = Stage 2 Uptrend:
         - Int. Stage 1 (5-DMA declining -> flattening): ANTICIPATE & plan trade (no entry yet).
         - Int. Stage 2 (5-DMA flat -> rising + first intermediate HH): PARTICIPATE (BUY) & trail stop under HLs.
         - Int. Stage 3 (5-DMA slope slows/flattens): EXIT / TRIM long & tighten stops.
         - Int. Stage 4 (intermediate LH/LL pullback): AVOID (do NOT short against primary uptrend).
       * When Primary (Daily) = Stage 4 Downtrend (symmetric):
         - Int. Stage 3 (5-DMA slowing/flattening): ANTICIPATE short.
         - Int. Stage 4 (5-DMA flat -> declining + first intermediate LL): PARTICIPATE (SHORT) & trail stop above LHs.
         - Int. Stage 1 (5-DMA descent slows/flattens): EXIT / COVER short & tighten stops.
         - Int. Stage 2 (intermediate HH/HL bounce / "sucker rally", Charts B-2–B-3 pdf pp. 349–351): AVOID (do NOT buy counter-trend bounces).
  3. SHORT-TERM TIMING CHART (1m / 2m / 5m / 15m; pdf pp. 46–47, 365):
     - Drill down only once Primary + Intermediate are aligned (or approaching a key Level of Interest) to execute exact AVWAP entry & stop placement (Layers 4 & 5).
  Numeric slope thresholds for "rising / flat / declining" 50-DMA and 5-DMA: not specified by author.
  [Suggestion: compute 5-bar slope of 50-DMA and 10-bar slope of intraday 5-DMA normalized by ATR; define flat deadband via 2022–2023 out-of-sample separation of Stage 1/3 vs Stage 2/4.]
Timeframes it applies to: Triplet of Daily (Primary) + 30m/65m/15m (Intermediate) + 1m/5m (Execution). (Fractal: for pure intraday 0DTE scalping, can optionally map triplet down to 65m/1h -> 15m -> 1m.)
Inputs needed: SPY/ES Daily closes (50-DMA), 15m/30m/65m closes (exact 1,950-min 5-DMA), swing highs/lows (Layer 1).
Parameters the author leaves open: Exact slope deadband for flat 50-DMA and 5-DMA; exact swing lookback N defining HH/HL vs LH/LL (not specified numerically).
How the author says to confirm it: All three timeframes moving in the same direction ("trend alignment"); if signals conflict across timeframes, stand aside in cash ("defer to the longer and more powerful trend if in doubt", pdf pp. 353, 365).
Author's claimed result, if any: Qualitative walkthroughs (Charts B-2–B-11); notes "the greater the number of timeframes you study to confirm the trend, the greater the probability that your trade will succeed" (pdf p. 365) (author's claim, unverified).
How it could be measured:
  - On 2022 (bearish/Stage 4 year) and 2023 (bullish/Stage 2 year) SPY/ES separately:
    1. Measure intraday Layer 4 setup expectancy when Primary (50-DMA) + Intermediate (1,950-min 5-DMA) are ALIGNED vs CONFLICTING vs FLAT.
    2. Compare Shannon's 50-DMA + 1,950-min 5-DMA regime filter directly against our frozen Layer 1 4-state swing regime (`confirmed up / new up / new down / confirmed down`) to check if adding the 1,950-min 5-DMA adds incremental orthogonal lift!
Conflicts:
  - Layer 1 is already frozen on swing-based states (`N = 5/5/4/3/3` on `1m/15m/1h/4h/daily`). Keep Layer 1 untouched and treat Shannon's `50-DMA` + `1,950-min 5-DMA` strictly as Layer 3 momentum/alignment features to test on top of Layer 1.
  - Contrasts with Book #1 mean-reversion/contrarian setups (e.g., Method 4.3 IBS buying short-term dips): Shannon explicitly bans buying counter-trend bounces in Stage 4 downtrends (`pdf pp. 227–228, 349–351`).
```

---

### Method 3.26 — Short Interest Ratio (`SIR >= 5`), Short-Interest Trend & AVWAP Short-Seller "Pain Point" Gauge

```
Layer: 3 (cross-ref L2 Method 2.7, L4 Method 4.25)
Method name: Short Interest Ratio (Days to Cover >= 5), Short-Interest Accumulation Trend & AVWAP Pain Point
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 10 ("Short Interest", "Short Interest Ratio/Days to Cover", "Short Interest Trend", "Structural Short Squeeze", Tables 10.1–10.2 & 10.4, Charts 10.3, 10.5–10.9, pdf pp. 294–313)
What it claims to identify or do: Estimates both the intensity of latent forced-buying fuel (trapped shorts) via Days-to-Cover and the exact aggregate price level ("pain point") above which the average short seller is losing money.
Exact rule:
  1. SHORT INTEREST RATIO / DAYS TO COVER (SIR / DTC, pdf pp. 295–297):
     - SIR = Total_Unclosed_Short_Shares / ADV_10d  (author specifies average daily volume over the prior two weeks [10 trading days], noting some vendors use 50-day ADV which changes the number, pdf pp. 295, 297).
     - Author's explicit numeric threshold: SIR >= 5.0 is "significant enough to think a short squeeze could develop" (pdf pp. 296, 313).
     - Data-lag caveat (Table 10.1, pdf pp. 294–295): FINRA publishes short interest only twice per month with a ~7+ business day (minimum ~2-week) reporting lag — NEVER treat published SIR as real-time.
  2. SHORT-INTEREST TREND & AVWAP "PAIN POINT" (Table 10.4, Charts 10.5, 10.8–10.9, pdf pp. 299–301, 308–311):
     - Track bi-monthly changes in Short Interest to find the exact date t_0 when short sellers began aggressively building their short position (e.g., SI jumping from 2.0M to 13.9M between 9/25 and 1/15, Chart 10.5 pdf p. 301).
     - Anchor an AVWAP at t_0 (start of short-interest buildup) or at the prior swing high where shorts piled in.
     - Interpret AVWAP(t_0) as the aggregate short-seller cost basis ("pain point"):
       * P_t < AVWAP(t_0): shorts are profitable -> NO squeeze pressure (shorts are often correct and add to positions, Chart 10.3 pdf p. 298).
       * P_t > AVWAP(t_0): average short seller is underwater -> vulnerable to covering / squeeze fuel.
  3. STANDALONE WARNING (pdf pp. 297, 306–307, 311):
     - High SIR alone is NEVER a buy signal ("short sellers are often correct"). Must be combined with Stage 2 uptrend + price above AVWAP pain point (Method 4.25).
Timeframes it applies to: Daily / multi-week swing analysis (bi-monthly FINRA releases).
Inputs needed: Bi-monthly FINRA short interest, 10-day ADV, daily/intraday OHLCV. (NOTE FOR THIS PROJECT: Not directly available in our current Layer 0 SPY/ES feed; primarily applicable to individual equities / megacaps if FINRA short-interest data is later added, and NOT directly transferable to index ETFs like SPY or ES futures where creation/redemption and options hedging eliminate classic DTC short squeezes — note author's Criterion #2 on pdf p. 311 explicitly requires "Absence of any hedging vehicles" like options!)
Parameters the author leaves open: Minimum % jump in Short Interest to define buildup start date t_0. [Suggestion: t_0 = first FINRA report where SI increases >= +25% over 1 month.]
How the author says to confirm it: Confirm SIR >= 5 AND daily price > rising 50-DMA AND price reclaiming AVWAP anchored from t_0 / prior peak (Method 4.25).
Author's claimed result, if any: Anecdotal single-stock walkthroughs (Charts 10.5–10.6, 10.8–10.9, e.g., $45 -> $69 as SI dropped 11.7M -> 6.0M); no statistical backtest (author's claim, unverified).
How it could be measured:
  - Out of scope for pure SPY/ES/SPX trading (SPY has deep options hedging, failing Criterion #2, pdf p. 311); if later extended to single-stock / megacap equities, test forward 5d–20d returns of Stage 2 AVWAP-reclaim setups split by SIR >= 5 vs SIR < 5 on 2022–2023 equity data.
Conflicts: None with Books #1–#3 (novel short-squeeze pain-point concept using AVWAP).
```

---

## Book #4: *Investing with Volume Analysis* — Buff Pelz Dormeier, CMT (1st Printing, FT Press, 2011)

*(Note: Source is the 353-page FT Press 1st-printing PDF, 305 body pages; `pdf p. = printed p. + 19`. All printed 1st-edition typesetting/equation bugs visually verified and explicitly flagged with safe `[Suggestion]` formulas.)*

---

### Method 3.27 — Bar-by-Bar Volume Price-Spread Analysis, Inside/Outside-Bar Volume Emphasis & Gap Volume Validation

```
Layer: 3 (cross-ref L1 trend regime, L3 Method 3.28, L4 setups)
Method name: Single-Bar Volume Price-Spread Analysis (Close-to-Close + Range-Close Matrix), Inside/Outside Bar & Gap Volume Rules
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 3 (pp. 28–30 [pdf pp. 47–49]), Ch. 5 ("Force = Mass x Acceleration", pp. 47–49 [pdf pp. 66–68]), Ch. 6 ("Analyzing Price and Volume Bar by Bar", "Volume Price-Spread Analysis", "Behind Bars: Gaps, Inside Days, Outside Days", Table 6.1, Figs. 6.3–6.20, pp. 58–72 [pdf pp. 77–91])
What it claims to identify or do: Classifies single-bar institutional buying/selling pressure by pairing close-to-close direction, full bar range (H-L), closing location within range, and relative volume, plus emphasis from gaps, inside bars, and outside bars.
Exact rule:
  1. FOUR BASIC CLOSE-TO-CLOSE PHASES (Table 6.1, p. 59):
     - Close_t > Close_{t-1} & Volume higher -> Building Demand (Bullish)
     - Close_t > Close_{t-1} & Volume lower  -> Diminishing Demand (Bearish)
     - Close_t < Close_{t-1} & Volume higher -> Increasing Supply (Bearish)
     - Close_t < Close_{t-1} & Volume lower  -> Drying Supply (Bullish)
  2. MULTI-BAR EFFORT-VS-RESULT ACCELERATION DECAY (Ch. 5, pp. 48–49, Fig. 5.5):
     - Track ratio of price change (%) to relative volume surge across consecutive bars: if volume surges successively higher (e.g., 200% -> 300% -> 400% normal) while price return shrinks (+10% -> +5% -> +2%), more force produces less acceleration -> exhaustion/crash warning.
  3. FULL-RANGE VOLUME PRICE-SPREAD CLASSIFICATION (Ch. 6, pp. 61–69, Figs. 6.3–6.16):
     Uses full bar range R_t = High_t - Low_t and Close Location Value CLV_t = (C_t - L_t) / (H_t - L_t):
     - High Vol + Wide Up Bar closing near High (or sweeping low then reversing to close near High, Fig. 6.3–6.5): Strongly Bullish (continuation in bull / reversal warning in bear).
     - High Vol + Narrow Up Bar (High Effort, Small Result, Fig. 6.8, pp. 63–64): Bearish institutional distribution into offer in extended bull trend; in bear trend = supply resistance test (watch for breakout).
     - High Vol + Wide Down Bar closing near Low (or sweeping high then reversing to close near Low, Fig. 6.9–6.10): Strongly Bearish.
     - High Vol + Narrow Down Bar (pp. 65–66): Warning/churn in bull market; potential value support / effort-vs-result inflection in bear market.
     - Low Vol + Wide Up Bar (p. 67): "Greedy/retail" move -> bearish waning demand in both bull and bear regimes (bearish test of resistance in bear market).
     - Low Vol + Narrow Up Bar (p. 67): Rounding-top exhaustion if persistent in bull; weak pause in bear.
     - Low Vol + Wide Down Bar (pp. 67–68): Retail panic without institutional selling -> bullish exhaustion/reversal setup (especially with low-volume downside gaps in a bear market, p. 68!).
     - Low Vol + Narrow Down Bar (pp. 68–69, Fig. 6.15): Healthy rest / trend continuation ("never short a dull market" in an uptrend).
  4. EMPHASIS BARS — GAPS, INSIDE BARS & OUTSIDE BARS (pp. 69–72, Figs. 6.17–6.20):
     - Price Gaps (Open_t > High_{t-1} or Open_t < Low_{t-1}): High volume + close in gap direction = continuation; LOW volume gap (especially low-vol downside gap) = temporary gasp -> likely reversal/fill.
     - Inside Bar (High_t <= High_{t-1} AND Low_t >= Low_{t-1}): Low volume = normal pause -> prevailing trend resumes; RARE High-Volume Inside Bar = effort without result -> trend stall or reversal warning (p. 71).
     - Outside Bar (range engulfs prior bar): High volume confirms sustainable break/reversal; light volume suggests short-lived false reversal (p. 71).
  5. INTRADAY FINALITY CAVEAT (p. 60): Author explicitly notes daily/weekly/monthly closes carry overnight holding commitment, whereas intraday bar/tick closes lack that finality and carry less standalone weight.
  Numeric thresholds for "high/low volume", "wide/narrow range", and "near high/low": not specified by author.
  [Suggestion: TOD-adjusted V_rel = V_t / median_20(V_tod) with High >= 1.50, Low <= 0.70; Range_rel = (H - L) / ATR_20 with Wide >= 1.30, Narrow <= 0.70; Near High CLV >= 0.75, Near Low CLV <= 0.25.]
Timeframes it applies to: Daily (author's primary focus, p. 60); testable on intraday 5m, 15m, 1h bars with TOD volume normalization.
Inputs needed: OHLCV (SPY / ES), ATR_20, 20-period TOD volume baseline, Layer 1 regime (bull vs bear context).
Parameters the author leaves open: All numeric thresholds for high/low volume, wide/narrow range, CLV bands, and consecutive-bar decay count.
How the author says to confirm it: Interpret every bar strictly inside its bull-vs-bear trend context (pp. 61–69) and verify multi-bar persistence rather than acting blindly on a single noisy intraday bar.
Author's claimed result, if any: Cites Blume/Easley/O'Hara (1994) and Caginalp/Laurent (1998) on price-volume & candlestick predictive value (pp. 41, 59); no personal backtest of single-bar VSA rules (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m, 1h, daily), test forward returns conditioned on: (a) High-Volume Inside Bars vs Low-Volume Inside Bars; (b) High-Volume vs Low-Volume Gaps; (c) 3-bar rising-volume / shrinking-return effort-decay bursts; and (d) compare Dormeier's context-conditioned cells vs Coulling's unconditional 2x2 matrix (Book #2 Method 3.10).
Conflicts:
  - Spread definition: Uses full bar range `H - L` (matching Book #3 Weis & Equivolume, conflicting with Book #2 Coulling's body `|C - O|`).
  - Low-vol wide down bar: Dormeier explicitly marks low-volume sharp drops (and low-volume downside gaps) as **BULLISH panic/exhaustion** (`pp. 67–69`), whereas Coulling (Method 3.10) treats wide-down + low-vol as a general anomaly/trap without distinguishing bull-vs-bear panic capitulation.
  - Table 6.1 marks Close Up + Volume Down as bearish (`p. 59`), conflicting with Book #3 (Weis p. 56) & Book #5 (Shannon pp. 49–50) — see Method 3.28 for Dormeier's own nuanced resolution!
```

---

### Method 3.28 — The Four Phases of Volume Analysis & "Cracking the Contradiction Code" (Rule of Trends vs Consolidation Churn)

```
Layer: 3 (cross-ref L1 trend regime, L2 congestion/S&R levels, L3 Method 3.36 VPCI)
Method name: Four Phases of Volume Trends & Context-Resolution Rule (Rule of Trends vs Consolidation Effort-vs-Result Churn)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 7 ("Evaluating the State of the Trend with Volume Analysis", "The Four Phases of Volume Analysis", "Volume Rules and Laws: Cracking the Contradiction Code", Table 7.1, Figs. 7.3–7.11, pp. 77–91 [pdf pp. 96–110]), Ch. 17 (Table 17.1, p. 187 [pdf p. 206])
What it claims to identify or do: Classifies every market trend into four supply/demand phases and explicitly resolves the paradox of when rising volume confirms a trend ("Rule of Trends") versus when rising volume signals distribution/reversal ("Effort vs Result Churn").
Exact rule:
  1. FOUR PHASES OF VOLUME ANALYSIS (Table 7.1, pp. 78–85, quoting Gartley):
     - Phase 1 — Strong Demand (Trend Up + Volume Rising): Invigorated Greed -> Bullish Confirmation (trend should continue).
     - Phase 2 — Weak Demand (Trend Up + Volume Falling): Complacency -> Bearish Contradiction (early distribution / trend destabilizing).
     - Phase 3 — Strong Supply (Trend Down + Volume Rising): Fear with Energy -> Bearish Confirmation (downward trend accelerating).
     - Phase 4 — Weak Supply (Trend Down + Volume Falling): Apathy -> Bullish Contradiction (sellers exhausted -> V-bottom panic or dull rounding base; if price flattens sideways after decline while volume starts rising again = accumulation base, p. 83).
     - Trend acceleration rule (p. 78): whenever a trend steepens its trajectory (pitch), volume MUST expand at least proportionally or the trend risks stalling.
  2. CRACKING THE CONTRADICTION CODE — RESOLVING "RULE OF TRENDS" vs "EFFORT VS RESULT" (pp. 85–90, Figs. 7.8–7.11):
     Two competing volume laws exist; apply the correct one strictly by PRICE LOCATION relative to trend/consolidation:
     - REGIME A — INSIDE CONSOLIDATION / NEAR S&R ("THE TRENCHES", pp. 88–89, Fig. 7.8):
       * Law of Effort vs Result prevails.
       * Healthy approach into S&R / consolidation shows moderate or light volume.
       * CHURNING WARNING: Rising / heavy volume clustered across small-range bars INSIDE resistance/consolidation WITHOUT breaking through = Strong Hands distributing into Weak-Hand breakout anticipators -> STALL OR REVERSAL signal!
       * Post-breakout exception (p. 89): ONCE price actually breaks OUT of the consolidation zone, extraordinary high volume IS bullish/bearish confirmation.
     - REGIME B — EXTENDED TREND AWAY FROM TRENDLINE / MA / REGRESSION LINE (pp. 89–91, Figs. 7.9–7.11):
       * Rule of Trends prevails.
       * Price acceleration MUST be matched or exceeded by relative volume expansion (strong hands driving extended trend).
       * WEAK-HAND EXTENSION WARNING: Accelerating price move where volume is high or falling, yet relative price growth outpaces relative volume growth = weak hands chasing while strong hands distribute -> impending top/reversal.
  Numeric thresholds for "extended beyond MA/regression line", "consolidation zone", and relative price-vs-volume growth rate: not specified by author.
  [Suggestion: measure extension via z_ext = (Close - MA_20) / ATR_20 (Regime B if |z_ext| >= 2.0; Regime A if |z_ext| <= 0.75 or inside a Layer 2 congestion/swing zone); flag Consolidation Churn when inside Regime A AND mean_5(V_rel) >= 1.40 AND |Close_t - Close_{t-5}| <= 0.50 * ATR_20; formalize the 4 Phases numerically via VPCI sign & slope (Method 3.36).]
Timeframes it applies to: Daily / weekly (author's primary examples); testable on intraday 15m / 1h SPY/ES swings.
Inputs needed: OHLCV, Layer 1 trend state, Layer 2 S&R / consolidation bounds, MA_20 / linear regression distance, relative volume.
Parameters the author leaves open: Exact extension distance threshold, churn lookback window, and price-growth vs volume-growth scaling ratio.
How the author says to confirm it: Use quantitative VPCI (Method 3.36) to measure the 4 Phases objectively without visual guesswork (Table 17.1, p. 187).
Author's claimed result, if any: Historical broad-market examples (2000 top Fig. 7.7, 2002 false bottom Fig. 7.5, 2003 verified bottom Fig. 7.6, 2007 top Figs. 7.10–7.11, 2008 Oil ETF churn top Fig. 7.8); no direct backtest of the qualitative churn rule (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m, 1h, daily), test whether high-volume tight-range "Churning" inside Layer 2 resistance zones predicts forward reversals significantly better than unconditional high volume, and compare against high-volume breaks OUTSIDE the zone.
Conflicts:
  - Directly resolves the tension between Book #2 (Coulling Method 3.10/3.13 Stopping/Topping Volume) and Book #3 (Weis Method 3.18) / Book #5 (Shannon Chart 2.4): Dormeier agrees with Coulling that rising price on falling volume is Phase 2 Weak Demand (bearish contradiction), EXCEPT inside S&R trenches where light volume is normal and high-volume small progress = churning!
```

---

### Method 3.29 — Pure Volume Indicators: Volume MAs, Normalized Volume (`%V`), Volume Oscillators, `+/- 2 SD` Volume Bands & Crocker Phase-Plane Loops

```
Layer: 3 (cross-ref L0 Method 0.2, L3 Method 3.28, L4 Method 4.26)
Method name: Pure Volume Suite (Volume MA, Normalized %V, V-ROC / V-MACD, +/- 2 SD Volume Bollinger Bands & Crocker Loops)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 10 ("Pure Volume Indicators", Figs. 10.1–10.9, pp. 118–126 [pdf pp. 137–145])
What it claims to identify or do: Standardizes raw volume into scale-free relative metrics, flags statistically abnormal >= +2 SD volume surges, tracks volume momentum, and detects bullish/bearish supply-demand rotation via Price-vs-Volume phase-plane loops.
Exact rule:
  1. VOLUME MOVING AVERAGES & NORMALIZED VOLUME (%V, pp. 119–120):
     - Common volume SMA periods cited by author: n in {5, 20, 50, 200}.
     - Normalized Volume: %V_t = 100 * (V_t / SMA(V, n))  (NOTE: author writes text describing 0–100 scale centered at 50, p. 120, which corresponds to the bounded ratio 100 * V_t / (V_t + SMA(V, n)), whereas raw 100 * V_t / SMA(V, n) is centered at 100 and unbounded above — test both!).
  2. VOLUME OSCILLATORS (p. 120):
     - Volume Rate of Change: V-ROC(n) = (SMA(V, k)_t - SMA(V, k)_{t-n}) / SMA(V, k)_{t-n} (author notes smoothing raw volume first via MA because raw volume is much noisier than price).
     - Volume MACD / %Volume Oscillator (%VO): (EMA(V, fast) - EMA(V, slow)) / EMA(V, slow) -> compare volume momentum direction against price momentum direction.
  3. VOLUME BOLLINGER BANDS (+/- 2 SD SURGE DETECTOR, pp. 120–121, Fig. 10.2):
     - Compute SMA(V, n) and rolling StdDev(V, n) of volume; plot Upper Band = SMA(V, n) + 2 * StdDev(V, n) and Lower Band = max(0, SMA(V, n) - 2 * StdDev(V, n)).
     - Alert trigger: V_t > Upper_Band (+2 SD surge = statistically extreme participation event -> impending breakout or climax reversal).
  4. BOUNDED VOLUME ACCUMULATION (p. 121):
     - Cumulative sum of (V_t - V_{t-1}) restricted to a fixed lookback window (author suggests e.g. 200 bars) to prevent infinite-horizon insensitivity. (Note: algebraically sum_{k=t-L+1}^t (V_k - V_{k-1}) = V_t - V_{t-L}; author notes it is rarely used except as a coarse volume trend.)
  5. CROCKER PRICE-VOLUME PHASE-PLANE LOOPS (Benjamin Crocker 1950s / Fredric Goodman, pp. 124–126, Figs. 10.6–10.9):
     - Plot trajectory (x_t, y_t) = (Volume_t [or smoothed Vol], Price_t) in the 2D plane:
       * Lower-left -> Upper-right (dP > 0, dV > 0): Bullish.
       * Lower-right -> Upper-left (dP > 0, dV < 0): Bearish.
       * Upper-left -> Lower-right (dP < 0, dV > 0): Bearish (note printed text typo on p. 124–125 says "upper right to lower left" twice — Fig. 10.7 confirms dP < 0, dV > 0 is upper-left -> lower-right Bearish, and dP < 0, dV < 0 is upper-right -> lower-left Bullish!).
       * LOOP ROTATION SIGN (computable via 2D signed cross-product / shoelace area!):
         - CLOCKWISE rotation (dV_t * d2P_t - dP_t * d2V_t < 0, or signed loop area < 0 in (V, P) coordinates) = BULLISH (Demand > Supply, Fig. 10.8).
         - COUNTERCLOCKWISE rotation (signed loop area > 0) = BEARISH (Supply > Demand, Fig. 10.9).
         - Self-intersection (line crossing prior path) = shift in balance of power in the crossing vector's direction.
  Numeric smoothing periods for Volume Bands, V-ROC/%VO, and Crocker coordinates: not specified by author beyond common volume MAs {5, 20, 50, 200}.
  [Suggestion: compute Volume Bollinger Bands on TOD-normalized V_rel with n = 20 bars; compute Crocker signed angular velocity omega_t = (dV_{t-1} * dP_t - dP_{t-1} * dV_t) on 5-bar smoothed (V_rel, Close) so clockwise vs counterclockwise rotation becomes a clean continuous Layer 3 feature!]
Timeframes it applies to: 1m, 5m, 15m, 1h, 4h, daily (use TOD-normalized volume intraday).
Inputs needed: OHLCV (SPY / ES).
Parameters the author leaves open: Exact MA lengths for Volume Bands, %VO fast/slow periods, and Crocker smoothing window.
How the author says to confirm it: Pure volume indicators should ALWAYS be interpreted alongside price direction/trend, never in isolation (p. 118).
Author's claimed result, if any: Qualitative illustrations (Figs. 10.1–10.9); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m, 1h, daily):
    1. Test whether `V_rel > +2 SD` Volume Bollinger Band triggers lead to elevated forward volatility / directional follow-through vs normal bars.
    2. Test the computable Crocker signed-rotation feature (`omega_t` clockwise vs counterclockwise) as a forward-return / trend-confirmation predictor vs random baseline.
Conflicts:
  - Note Dormeier explicitly advises AGAINST plotting up-volume above zero and down-volume below zero (`p. 119`) because visual comparison of adjacent magnitudes becomes harder — in code, keep unsigned `V_rel` separate from directional flow features.
```

---

### Method 3.30 — Interday Volume Accumulation Suite: On-Balance Volume (`OBV`), Volume-Price Trend (`VPT`) & Volume Zone Oscillator (`VZO`)

```
Layer: 3 (cross-ref L3 Methods 3.31 & 3.36, L4 Method 4.27)
Method name: Interday Signed-Volume Indicators (OBV, VPT & 14-Period VZO)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 11 ("Interday Volume Accumulation Indicators", Figs. 11.1–11.2, pp. 127–131 [pdf pp. 146–150]), Ch. 17 ("Comparing VPCI to OBV", pp. 198–202 [pdf pp. 217–221])
What it claims to identify or do: Accumulates or smooths signed volume based strictly on close-to-close price change to uncover hidden accumulation/distribution coils inside sideways ranges and volume divergences ahead of trend turns.
Exact rule:
  1. ON-BALANCE VOLUME (OBV — Paul Clay 1932 / Joseph Granville 1961, pp. 128–129):
     - If Close_t > Close_{t-1}:  OBV_t = OBV_{t-1} + Volume_t
     - If Close_t < Close_{t-1}:  OBV_t = OBV_{t-1} - Volume_t
     - If Close_t == Close_{t-1}: OBV_t = OBV_{t-1}
     - Optional rolling adaptation noted by author (p. 128): rolling 20-period sum of signed volume to increase sensitivity to recent flow (Granville prefers unbounded running total; Dormeier notes rolling has merit).
     - Signal: New highs/lows in OBV while price is still range-bound ("hidden coil") forecast breakout/breakdown direction (pp. 129, 199).
  2. VOLUME-PRICE TREND (VPT — David Markstein 1966, p. 130 — AUTHOR PREFERS OVER OBV):
     - Fixes OBV's binary flaw (where a +0.01% close gets identical weight to a +10% close) by weighting volume by percentage close-to-close return:
       VPT_t = VPT_{t-1} + Volume_t * ((Close_t - Close_{t-1}) / Close_{t-1})
     - [Typesetting check: printed p. 130 erroneously prints `–` in place of `×` due to Math font; prose explicitly states "current volume is multiplied by the percentage in price change".]
     - Signal: VPT diverging from price trend warns internal supply/demand disagrees with price.
  3. VOLUME ZONE OSCILLATOR (VZO — Waleed Aly Khalil, pp. 130–131):
     - Converts OBV into a bounded [-100, +100] momentum oscillator using 14-period EMAs:
       R_t = +Volume_t if Close_t > Close_{t-1} else (-Volume_t if Close_t < Close_{t-1} else 0)
       VP_t = EMA(R, 14)
       TV_t = EMA(Volume, 14)
       VZO_t = 100 * (VP_t / TV_t)
     - [Typesetting check: printed p. 131 erroneously prints `100 – (VP/TV)` due to Math font; prose explicitly states "multiplying the total by 100" to bound VZO in [-100, +100].]
     - Signal: Adds slope & overbought/oversold extremes for shorter-term cumulative volume trends (author does not specify exact OB/OS numeric cutoffs; [Suggestion: test standard Khalil +/- 40 and +/- 60 bands on 2022–2023]).
  4. EXPLICIT FAILURE MODE / PROPER DOMAIN (Ch. 17, pp. 199–202, Table 17.3):
     - In Dormeier's 1993–2006 SPY trending-market test (`ADX(7)` + `MACD` + `OBV > SMA_8(OBV)`), OBV LOST money (`-1.57%` annualized, Sharpe `-0.09`, PF `1.00`, 42.86% win rate vs VPCI `+8.11%`, PF `2.47`).
     - Author explains WHY: OBV is built to detect **hidden coils in SIDEWAYS/NON-TRENDING markets**, NOT to time trend-following entries in already-trending markets (where VPCI dominates)!
Timeframes it applies to: Daily (author's primary focus); testable on 1m, 5m, 15m, 1h bars (rolling OBV/VPT and 14-bar VZO adapt cleanly intraday).
Inputs needed: Close and Volume (SPY / ES).
Parameters the author leaves open: Rolling window for rolling OBV (20 mentioned as example), VZO overbought/oversold thresholds, divergence lookback window.
How the author says to confirm it: Use OBV/VPT for coil breakout anticipation in Layer 1 Sideways regimes and divergence warnings; prefer VPT over OBV, and prefer VPCI (Method 3.36) over OBV inside active trends.
Author's claimed result, if any: SPY 1993–2006 OBV trend test failed (`-1.57%/yr`, PF `1.00`, Table 17.3 p. 202 — author's empirical evidence against misusing OBV as a trend-timing trigger).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, test Dormeier's exact hypothesis across Layer 1 regimes: compare `OBV`, `VPT`, and `VZO(14)` forward-return IC inside **Sideways/Congestion** regimes vs **Confirmed Trend** regimes (against `VPCI`).
Conflicts:
  - Directly tests whether OBV/VPT has edge ONLY in sideways coils (Dormeier's claim, `p. 202`) vs general momentum.
```

---

### Method 3.31 — Intraday & True-Range Accumulation Oscillators: Intraday Intensity, `WVAD`, `WAD`, Chaikin Money Flow (+ Persistency) & Twiggs' Money Flow

```
Layer: 3 (cross-ref L3 Methods 3.27 & 3.30)
Method name: Intraday & True-Range Volume Oscillators (Intraday Intensity/A-D, WVAD, WAD, CMF-21 + Persistency & Twiggs' Money Flow)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 12 ("Intraday Volume Accumulation Oscillators", Figs. 12.1–12.3, pp. 132–139 [pdf pp. 151–158])
What it claims to identify or do: Quantifies intra-bar closing strength weighted by volume (and optionally True Range to incorporate overnight gaps) as short-term accumulation/distribution momentum oscillators — accompanied by Dormeier's explicit warning against long-term cumulative summing.
Exact rule:
  [NOTE: Visual PDF verification of pp. 133 & 137 confirmed FT Press Math-font typos substituting `–` for `×`; verified algebraic formulas below match prose verbatim.]
  1. INTRADAY INTENSITY INDEX / CHAIKIN A-D (David Bostian 1967 / Marc Chaikin 1975, p. 133):
     - II_t = ((2 * Close_t - High_t - Low_t) / (High_t - Low_t)) * Volume_t   (0 if High_t == Low_t)
     - Positive for closes near High, 0 at midpoint, negative near Low.
  2. WILLIAMS' VARIABLE ACCUMULATION DISTRIBUTION (WVAD — Larry Williams 1972, p. 134):
     - WVAD_t = ((Close_t - Open_t) / (High_t - Low_t)) * Volume_t   (exploits U-shaped open/close volume concentration).
  3. WILLIAMS' ACCUMULATION DISTRIBUTION (WAD — True Range "Tweener", pp. 134–135):
     - TRH_t = max(Close_{t-1}, High_t);   TRL_t = min(Close_{t-1}, Low_t)
     - If Close_t > Close_{t-1}:  dWAD_t = Close_t - TRL_t
     - If Close_t < Close_{t-1}:  dWAD_t = Close_t - TRH_t
     - If Close_t == Close_{t-1}: dWAD_t = 0
     - WAD_t = WAD_{t-1} + dWAD_t  (note: price-based True-Range accumulation, incorporating gaps).
  4. CHAIKIN'S MONEY FLOW (CMF-21) & PERSISTENCY OF MONEY FLOW (pp. 136–137, Fig. 12.2):
     - CMF_t(N) = [ sum_{i=0}^{N-1} II_{t-i} ] / [ sum_{i=0}^{N-1} Volume_{t-i} ]   (default N = 21 periods).
     - EXPLICIT AUTHOR THRESHOLDS (p. 136 — note subtle contrarian inner bands!):
       * CMF > +0.10:            Strong Buying -> BULLISH
       * CMF < -0.10:            Strong Selling -> BEARISH  [Note: printed p. 136 has typo "below .10" where context of the very next sentence clearly means "below -.10"!]
       *  0.00 < CMF <= +0.10:   Weak Buying -> interpreted as BEARISH!
       * -0.10 <= CMF <  0.00:   Weak Selling -> interpreted as BULLISH!
     - PERSISTENCY OF MONEY FLOW (pp. 136–137):
       * Persistency_t(M) = (count of bars in last M periods with CMF > 0) / M   (author example: 9 of 10 periods = 90%; notes IBD CANSLIM uses similar supply/demand persistence).
  5. TWIGGS' MONEY FLOW (TMF — Colin Twiggs, pp. 137–138, Fig. 12.3 — AUTHOR PREFERS OVER CMF):
     - Uses True Range (TRH_t, TRL_t) to capture gaps AND Exponential Moving Average (EMA) smoothing (default N = 21, [Suggestion: test N = 14, 21]):
       AD_t = Volume_t * ((2 * Close_t - TRL_t - TRH_t) / (TRH_t - TRL_t))   (equivalently Volume_t * (2 * (Close_t - TRL_t)/(TRH_t - TRL_t) - 1))
       TMF_t = EMA(AD, N) / EMA(Volume, N)
     - Dormeier explicitly prefers Twiggs' Money Flow over Chaikin's Money Flow because True Range captures overnight/inter-bar gaps (p. 138).
  6. EXPLICIT FAILURE MODE / AUTHOR CRITIQUE (pp. 138–139):
     - Dormeier strongly agrees with Granville that UNBOUNDED CUMULATIVE SUMMING of intraday Effort-vs-Result (like cumulative A/D or cumulative WVAD) over long horizons is flawed: intraday close-in-range effort-vs-result ONLY carries predictive value for the **next few bars**, NOT summed indefinitely. Use bounded short-term oscillators (CMF / TMF) for short-term momentum only, and use interday/volume-weighted indicators (`VPCI`, `VWMA`) for longer trends!
Timeframes it applies to: Short-term daily (21-day default) and intraday 5m, 15m, 1h bars (gap-aware TMF handles overnight SPY gaps cleanly).
Inputs needed: OHLCV (SPY / ES).
Parameters the author leaves open: Exact EMA/SMA window N for TMF (21 inherited from CMF), Persistency lookback M (10 given as example), and exact "ultra high / ultra low" divergence extremes.
How the author says to confirm it: Look for price breakouts/breakdowns confirmed by matching CMF/TMF surges; treat large price rises with weak CMF/TMF as overbought/unsustainable (p. 136).
Author's claimed result, if any: Qualitative illustrations (Figs. 12.1–12.3); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m, 1h, daily), benchmark `Twiggs' Money Flow (21)` vs `Chaikin Money Flow (21)` vs `CMF Persistency (10)` — specifically testing Chaikin's non-monotonic 4-band claim (`0..+0.10` bearish, `-0.10..0` bullish) and verifying Dormeier's claim that gap-aware TMF outperforms CMF.
Conflicts:
  - Directly echoes Book #3 Method 3.18 (Weis True Range / Gap-Adjusted Close): both Weis and Dormeier insist gap bars MUST be evaluated against True Range (`TRH/TRL`), not raw `H - L`!
  - Conflicts with unbounded cumulative A/D lines: Dormeier explicitly warns against summing intraday A/D over long periods (`pp. 138–139`).
```

---

### Method 3.32 — Price-Range Volume Indicators: Bill Williams Market Facilitation Index (`MFI` 4-State Bar Classifier), Equivolume Power Box & Arms Ease of Movement (`EMV`)

```
Layer: 3 (cross-ref L3 Method 3.27, L4 Method 4.28)
Method name: Price-Range Volume Suite (Market Facilitation Index 4 Profitunity Windows, Equivolume Power Box & Arms Ease of Movement)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 13 ("Price Range Volume Indicators", Figs. 13.1–13.4, pp. 140–146 [pdf pp. 159–165])
What it claims to identify or do: Measures bar-by-bar price-movement efficiency per unit volume without cumulative summing, classifying every bar into 4 directional/reversal states (MFI), breakout Power Boxes, or smoothed Ease of Movement.
Exact rule:
  1. BILL WILLIAMS' MARKET FACILITATION INDEX (MFI — Trading Chaos 1995, pp. 140–142):
     - Formula: MFI_t = (High_t - Low_t) / Volume_t   (range moved per share traded).
     - Compare bar t strictly against bar t-1 (dMFI = MFI_t - MFI_{t-1}, dV = Volume_t - Volume_{t-1}) to assign one of 4 "Profitunity Windows":
       * GREEN BAR (++):  dV > 0 AND dMFI > 0  -> Both range efficiency and volume expanding -> "Green light" TREND CONTINUATION in current direction!
       * FADE BAR  (--):  dV < 0 AND dMFI < 0  -> Tightening range + falling volume -> fading interest / mature trend nearing end.
       * FAKE BAR  (-+):  dV < 0 AND dMFI > 0  -> Widening range on falling volume -> smart money faking out / lack of real participation -> REVERSAL warning.
       * SQUAT BAR (+-):  dV > 0 AND dMFI < 0  -> Surging volume + shrinking range efficiency -> maximum tug-of-war pressure buildup -> imminent BREAKOUT / TREND REVERSAL (Williams' #1 signal; Charley Wright prefers Green ++ bars, p. 142!).
  2. EQUIVOLUME "POWER BOX" (Richard Arms, pp. 142–144, Figs. 13.1–13.3):
     - Bar height = High_t - Low_t; Bar width = normalized relative volume V_rel_t.
     - "Power Box" = tall AND wide box (high range + high volume, analogous to MFI Green ++) occurring precisely at a support/resistance breakout/breakdown -> high-probability continuation confirmation.
     - Author also notes a moving average of the Equivolume box approximates VWMA (p. 143).
  3. ARMS' EASE OF MOVEMENT (EMV, pp. 144–145, Fig. 13.4):
     - Midpoint_Move_t = ((High_t + Low_t) / 2) - ((High_{t-1} + Low_{t-1}) / 2)
       [Note: printed p. 145 has a minor typo writing `(High - Low) / 2` instead of standard Arms midpoint `(High + Low) / 2`; using `(H+L)/2` gives true midpoint change, whereas `(H-L)/2` gives half-range expansion — test standard Arms `(H+L)/2` primarily and note the printed text!]
     - Box_Ratio_t = (Volume_t / Scale_Constant) / (High_t - Low_t)
     - EMV_t = Midpoint_Move_t / Box_Ratio_t
     - Smooth with a 14-period SMA: EMV_14 = SMA(EMV, 14) (p. 145).
     - Interpretation: High positive EMV = price advancing easily on light volume; low negative EMV = price falling easily on light volume; EMV near 0 = heavy volume struggling to move price (congestion/churn).
Timeframes it applies to: Explicitly strong on INTRADAY bars (author highlights Charley Wright's **30-minute S&P 500 Futures** MFI test, p. 142) as well as 1m, 5m, 15m, 1h, daily.
Inputs needed: OHLCV (SPY / ES).
Parameters the author leaves open: Exact stop/entry trigger wrapping MFI Green (++) / Squat (+-) bars (Wright's full stop rules are not printed), Power Box height/width cutoffs ([Suggestion: Range >= 1.3 * ATR_20 AND V_rel >= 1.5]), and EMV scale constant.
How the author says to confirm it: Use non-cumulative price-range volume indicators strictly for SHORT-TERM next-bar / few-bar forecasting (p. 146), confirming S&R breakouts (Power Box / Green ++) or flagging reversal turning points (Squat +-).
Author's claimed result, if any: Cites Charley F. Wright (Stocks & Commodities) testing non-optimized **MFI Green (++) on 30-minute S&P 500 Futures (1986–1988)**: Model 1 (overnight holds) = `407%` return, Profit Factor `1.49`; Model 2 = `312%` return, Profit Factor `2.12` (p. 142 — external author's claim, unverified).
How it could be measured:
  - Directly testable on 2022 and 2023 SPY & ES 5m, 15m, and 30m bars! Classify every bar into the 4 MFI Profitunity states (`++`, `--`, `-+`, `+-`) — using raw `V_t vs V_{t-1}` AND TOD-adjusted `V_rel_t vs V_rel_{t-1}` (critical intraday because raw U-shaped volume drops every bar after 09:30!) — and measure next-K-bar directional continuation after Green (`++`) and breakout volatility after Squat (`+-`) vs random bars!
Conflicts:
  - Note vital intraday adaptation: raw `Volume_t > Volume_{t-1}` is structurally biased by the intraday U-shaped volume curve; testing TOD-normalized `MFI_tod = (H - L) / V_rel` alongside raw `MFI` is essential for 5m–30m SPY/ES!
  - Complements Book #2 Method 3.17 (Arms Equivolume) by adding exact MFI and EMV formulas plus the S&P 500 30m futures empirical precedent.
```

---

### Method 3.33 — Price Accumulation by Volume: Positive Volume Index (`PVI`) & Negative Volume Index (`NVI`)

```
Layer: 3 (cross-ref L3 Method 3.37 Cap-Weighted Volume & Breadth)
Method name: Positive Volume Index (PVI) & Negative Volume Index (NVI) — Dual Stock vs Broad-Index Regime Gauges
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 14 ("Price Accumulation Based on Volume Indicators", Fig. 14.1, pp. 147–150 [pdf pp. 166–169]), Ch. 18 ("Positive and Negative Volume Index", Fig. 18.4, pp. 219–220 [pdf pp. 238–239])
What it claims to identify or do: Separates price returns occurring on expanding-volume bars (PVI — crowd + individual-stock institutional activity) from returns occurring on contracting-volume bars (NVI — stealth institutional accumulation in broad market indexes).
Exact rule:
  1. SINGLE-ASSET / INDEX PRICE-ACCUMULATION FORMULAS (Fosback 1976 adaptation of Dysart, p. 148):
     Start PVI_0 = 1000, NVI_0 = 1000 (or 100):
     - If Volume_t > Volume_{t-1}:
         PVI_t = PVI_{t-1} + ((Close_t - Close_{t-1}) / Close_{t-1})   [or multiplicative: PVI_{t-1} * (1 + r_t)]
         NVI_t = NVI_{t-1}
     - If Volume_t < Volume_{t-1}:
         NVI_t = NVI_{t-1} + ((Close_t - Close_{t-1}) / Close_{t-1})   [or multiplicative: NVI_{t-1} * (1 + r_t)]
         PVI_t = PVI_{t-1}
     - If Volume_t == Volume_{t-1}: both unchanged.
     [Note: printed p. 148 writes "Previous PVI + Sum of (Close Today - Close Yesterday) / Close Yesterday" meaning the cumulative running sum of bar returns on qualifying days.]
  2. BREADTH VERSION (Original Dysart 1936, Ch. 18, pp. 219–220):
     - PVI_breadth: cumulative sum of (Advancers - Decliners) ONLY when index/cap-weighted volume > prior day's volume.
     - NVI_breadth: cumulative sum of (Advancers - Decliners) ONLY when index/cap-weighted volume < prior day's volume.
       [Note: printed p. 219 formula line inadvertently flips to "Decliners - Advancers" while the immediately preceding prose correctly states "total advancing issues minus declining issues"; use Advancers - Decliners!]
     - Dormeier explicitly recommends using **Cap-Weighted Index Volume** (Method 3.37) rather than raw NYSE exchange volume to trigger NVI/PVI updates cleanly (p. 220).
  3. REGIME SIGNAL & ASYMMETRY RULE (pp. 148–150, citing Fosback):
     - Compare PVI and NVI against their **1-Year Moving Average (252-day SMA)**:
       * NVI > SMA_252(NVI): VERY STRONG BULL MARKET REGIME (best on broad market indexes like SPY/SPX because institutions accumulate stealthily on quiet days without moving total market volume!).
       * PVI < SMA_252(PVI): STRONG BEAR MARKET REGIME (best for bear identification & individual stocks where institutional distribution forces volume spikes — PVI dropping while market climbs = high-vol distribution warning, p. 150!).
     - Breadth NVI breakout rule (p. 219): NVI rising above prior highs in an uptrend = bull confirmation; NVI breaking below prior lows in a downtrend = bear signal.
Timeframes it applies to: Daily (252-day MA regime filter); [Suggestion: intraday adaptation requires comparing TOD-normalized `V_rel_t > V_rel_{t-1}` vs `<` so the U-shaped volume curve does not force every morning bar into NVI and every closing bar into PVI!].
Inputs needed: Daily Close & Volume (SPY / megacaps), optionally Cap-Weighted Index Volume & Advancers/Decliners.
Parameters the author leaves open: Additive vs multiplicative accumulation; intraday equivalent of the 252-day MA.
How the author says to confirm it: Use NVI for broad-market bull-regime confirmation and PVI as a leading distribution/bear-regime detector (p. 150).
Author's claimed result, if any: Cites Norman Fosback (1941–1975): NVI > 1-yr MA -> **96%** probability of bull market (`47%` when below); PVI > 1-yr MA -> **79%** bull (`33%` when below, i.e. **67%** bear probability!) (p. 150 — external historical study, unverified on 2022–2023).
How it could be measured:
  - On 2022 and 2023 SPY daily data (and intraday 15m/1h using TOD-adjusted `V_rel_t vs V_rel_{t-1}`), test whether `NVI > MA(NVI)` and `PVI < MA(PVI)` separate bullish vs bearish days/regimes and improve Layer 4 directional filtering.
Conflicts:
  - Interesting structural contrast with Dormeier's own Phase 2 Weak Demand rule (Method 3.28): NVI treats rising prices on declining broad-market volume as **stealth institutional accumulation (bullish!)**, directly echoing Book #3 (Weis) and Book #5 (Shannon) — whereas PVI dropping on high-vol days catches hidden distribution!
```

---

### Method 3.34 — Money Flow Index (`MFI-14`, Volume-Weighted RSI) & Post-Decimalization Critique of Tick-Volume Money Flow

```
Layer: 3 (cross-ref L0 Method 0.2, L3 Methods 3.31 & 3.35)
Method name: Money Flow Index (MFI-14 Volume-Weighted RSI) & Critique of Naive Tick-Volume Money Flow
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 15 ("Tick-Based Volume Indicators: VWAP & Money Flow/Tick Volume", pp. 151–156 [pdf pp. 170–175]), Ch. 16 ("The Money Flow Index", Fig. 16.1, pp. 158–160 [pdf pp. 177–179])
What it claims to identify or do: Computes a volume-weighted 0–100 momentum oscillator (MFI-14) whose extremes signal trend fuel rather than automatic reversal, AND explicitly documents why naive uptick-minus-downtick Money Flow fails in post-decimalization algorithmic markets.
Exact rule:
  1. MONEY FLOW INDEX (MFI — Gene Quong & Avrum Soudack, March 1989, pp. 158–159):
     [Typesetting check: visual check of pp. 158–159 confirms FT Press omitted `* Volume` and garbled the denominator in the printed box; prose explicitly specifies "weighting price with volume" over Typical Price `(H+L+C)/3` for 14 periods -> standard Quong & Soudack formula below:]
     - Typical Price: TP_t = (High_t + Low_t + Close_t) / 3
     - Raw Money Flow: RMF_t = TP_t * Volume_t
     - Positive Money Flow (PMF_14): sum of RMF_i over last 14 bars where TP_i > TP_{i-1}
     - Negative Money Flow (NMF_14): sum of RMF_i over last 14 bars where TP_i < TP_{i-1}
     - Money Ratio: MR_t = PMF_14 / NMF_14
     - MFI_t = 100 - (100 / (1 + MR_t))   (bounded in [0, 100]; Fig. 16.1 displays 20 and 80 reference lines with 20-period setting on SPY!).
     - CRITICAL INTERPRETATION RULE (p. 159): Unlike price-only RSI where > 80 / < 20 are faded as overbought/oversold, **extreme MFI readings are fueled by volume** and should be interpreted as **TREND CONTINUATION FUEL**, NOT automatic mean-reversion fade signals!
  2. TICK VOLUME / BIRINYI MONEY FLOW — EXPLICIT FAILURE MODE WARNING (Ch. 15, pp. 152–156):
     - Classical formula (Don Worden / Laszlo Birinyi):
       Tick_MF = cumsum(Tick_Price * Uptick_Vol) - cumsum(Tick_Price * Downtick_Vol)
       (unchanged ticks inherit prior tick sign; parsed into Block >= 10,000 shares vs Non-Block < 10,000 shares).
     - WHY IT BREAKS IN MODERN MARKETS (pp. 155–156):
       * Both Don Worden and Buff Dormeier explicitly warn that **decimalization (1-cent ticks), institutional dominance (~90%), HFT/market-maker inventory fills, and passive institutional algos** (institutions deliberately **buying into downticks at the bid** and **selling into upticks at the offer** to hide blocks) cause naive Tick Money Flow to register the **EXACT INVERSE** of true institutional accumulation/distribution!
       * Author's conclusion (p. 156): abandon raw uptick/downtick Money Flow in favor of bar-based volume-weighted trend indicators (`VWMA`, `VW-MACD`, `TTI`, `VPCI`).
Timeframes it applies to: Daily and intraday 5m, 15m, 1h bars (MFI-14 / MFI-20); Fig. 16.1 plots `MFI(20)` directly on `SPY`!
Inputs needed: OHLCV (SPY / ES).
Parameters the author leaves open: Lookback period (14 in text, 20 in Fig. 16.1 SPY chart), extreme continuation thresholds (80/20 plotted in Fig. 16.1).
How the author says to confirm it: Rising MFI confirms upward price-volume momentum; falling MFI confirms downward momentum; do NOT blindly fade MFI > 80 or < 20.
Author's claimed result, if any: Qualitative SPY illustration (Fig. 16.1); explicit testimony from both Worden and Dormeier against modern Tick Money Flow (pp. 155–156).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately (15m, 1h, daily), directly test Dormeier's continuation claim: measure forward returns when `MFI(14) > 80` or `< 20` vs price-only `RSI(14) > 80` or `< 20` (do MFI extremes trend-continue while RSI extremes mean-revert?).
Conflicts:
  - Directly challenges Book #2 Method 3.17 (Cumulative Delta / tick buy-vs-sell delta) by flagging passive limit-order absorption (buying on downticks at the bid, selling on upticks at the offer) as an inversion hazard in modern decimalized equities!
```

---

### Method 3.35 — Volume-Weighted Moving Averages (`VWMA` / "Buff Averages"), `VW-MACD` & Trend Thrust Indicator (`TTI` / "Buff Spread")

```
Layer: 3 (cross-ref L3 Method 3.36 VPCI, L4 Method 4.28, L5/L8 trend signals)
Method name: Dormeier Volume-Weighted Trend Suite (VWMA / Buff Averages, VW-MACD & Trend Thrust Indicator [TTI])
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 16 ("Volume-Weighted Moving Averages", "VW-MACD", "Trend Thrust Indicator", Table 16.1, Figs. 16.2–16.15, pp. 159–181 [pdf pp. 178–200])
What it claims to identify or do: Infuses moving averages and MACD with volume weighting and volume-squared thrust multipliers to simultaneously achieve FASTER responsiveness AND HIGHER reliability than price-only SMAs and EMAs.
Exact rule:
  1. VOLUME-WEIGHTED MOVING AVERAGE (VWMA / "Buff Average", Dormeier 2001, pp. 160–162):
     Over rolling window of N bars (e.g., N = 5 [1 week] and N = 20 [1 month]):
       VWMA(C, N)_t = [ sum_{i=0}^{N-1} (Close_{t-i} * Volume_{t-i}) ] / [ sum_{i=0}^{N-1} Volume_{t-i} ]
     - Optional adaptations noted by author (p. 169): substitute High or Low for Close (creating VWMA_High / VWMA_Low bands), apply exponential decay, or run over tick-count bars intraday.
  2. VOLUME-WEIGHTED MACD (VW-MACD, Dormeier 2000 / Bollinger 2002, pp. 168–171, Fig. 16.9):
     - Replace fast and slow EMAs in Appel's MACD (default fast = 12, slow = 26, signal = 9) with VWMAs:
       VW_MACD_t = VWMA(C, 12)_t - VWMA(C, 26)_t
       Signal_t  = EMA(VW_MACD, 9)_t   [EXPLICIT RULE p. 170: KEEP signal line as unweighted EMA — do NOT volume-weight the signal line because that causes the signal to move away on surges and is counterproductive!]
       Histogram_t = VW_MACD_t - Signal_t
  3. TREND THRUST INDICATOR (TTI / "Buff Spread", pp. 171–174, Figs. 16.10–16.11):
     Using fast = 12, slow = 26, base signal = 9 (from Fig. 16.10 `BUFFSPRDER1(close,12,26,9,true)`):
     - Volume Multiplier: VM_t = SMA(V, fast)_t / SMA(V, slow)_t
     - Volume-Enhanced Fast VWMA:  Fast_Enh_t = VWMA(C, fast)_t * (VM_t ^ 2)
     - Volume-Enhanced Slow VWMA:  Slow_Enh_t = VWMA(C, slow)_t * ((1 / VM_t) ^ 2)
     - Buff Spread:                Buff_Spread_t = Fast_Enh_t - Slow_Enh_t
       [Prose-direction note: pp. 171–172 casually phrase "subtracting short from long", but Fig. 16.10 and the author's own explanation ("bigger, faster Buff Spread when volume confirms... crosses ABOVE signal line = buy") confirm `Fast_Enh - Slow_Enh` — identical sign convention to MACD!]
     - Adaptive Signal Line (base length = 9, pp. 172–173):
       * When volume INCREASES (confirming trend): signal smoothing length becomes LONGER (wider/looser lag -> delays/filters out false countertrend whipsaws!).
       * When volume DECREASES (diverging from trend): signal smoothing length becomes SHORTER (tracks Buff_Spread tightly -> triggers faster exit/reversal!).
       * Exact algebraic formula for the adaptive length adjustment is NOT printed in the text (only its direction and 9-period base). [Suggestion: implement adaptive signal length `L_adapt = clamp(round(9 * VM_t), 3, 27)` or adaptive EMA alpha `alpha_t = 2 / (clamp(9 * VM_t, 3, 27) + 1)` so rising volume lengthens smoothing and falling volume shortens it!]
     - Signals: Buff_Spread crossing ABOVE Adaptive_Signal = accumulation / BUY; crossing BELOW = distribution / SELL.
  4. WHERE IT WORKS BEST vs FAILS (pp. 166–168, 179–180):
     - Outperformance is STRONGEST in **high-volume** and **high-volatility (high-beta)** instruments (ideal for liquid SPY/ES!).
     - Weakest / failed subgroup in both 60-stock studies: **large-cap LOW-volume** stocks (only subgroup where SMA beat VWMA by `-$17,792` and MACD beat TTI, Figs. 16.8 & 16.15!).
Timeframes it applies to: Daily (author's 60-stock studies); directly computable on 1m, 5m, 15m, 1h, 4h bars (using TOD-normalized volume intraday or raw volume on 1h/daily).
Inputs needed: Close and Volume (SPY / ES).
Parameters the author leaves open: Exact adaptive-signal scaling function for TTI (base = 9 given, scaling formula omitted); intraday lookback choices (`5/20` and `12/26/9` are the daily defaults).
How the author says to confirm it: Cross-check VWMA/TTI with VPCI (Method 3.36) in the 2D MPS framework (Method 4.29).
Author's claimed result, if any:
  - **5/20 VWMA vs SMA study** (60 S&P 100/400/600 stocks, 1991–1999, 2,000 days, no commissions, pp. 163–168): VWMA +13% more responsive (7,905 vs 6,858 trades), higher win rate in 60% vs 28% of stocks, lower avg drawdown in 73% (44/60), +$328,843 higher total profit (11/12 subgroups) (author's claim, unverified).
  - **12/26/9 TTI vs MACD study** (60 stocks, 1991–2003, 2,000–3,000 days, no commissions, pp. 174–181): TTI beat MACD in **60/60 (100%)** stocks on win rate (`51.61%` vs `34.67%`), +10% trades, +$261,403 profit (11/12 subgroups), > 10% higher profit factor (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY & ES separately (15m, 1h, daily), run exact head-to-head ablations: (a) `5/20 VWMA` vs `5/20 SMA` (and Book #1 Method 3.5 EMA), and (b) `12/26/9 VW-MACD` and `TTI` vs classic `MACD(12,26,9)` after realistic spread/commission costs.
Conflicts:
  - **DIRECT CONFLICT WITH BOOK #5 (Brian Shannon, Part I Ch. 5, Chart 5.8, pdf pp. 88–89):** Shannon explicitly dismisses rolling `VWMA` as visually almost indistinguishable from `SMA` and insists on event-anchored `AVWAP`. Dormeier invented `VWMA` and reports systematic 60-stock outperformance over `SMA` (especially in high-vol/high-volume markets). Benchmark rolling `VWMA` vs `SMA` vs event-anchored `AVWAP` directly on 2022–2023 SPY/ES!
```

---

### Method 3.36 — Volume Price Confirmation Indicator (`VPCI`), `VPCIs`, Broad-Market `VPCI Index` & `VPCI` Bollinger-Band V-Bottoms

```
Layer: 3 (cross-ref L3 Methods 3.28 & 3.35, L4 Methods 4.27 & 4.29, L8 Method 8.12)
Method name: Volume Price Confirmation Indicator (VPCI), Smoothed VPCIs, Constituent VPCI Index & VPCI V-Bottom Capitulation Detector
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 17 ("The Volume Price Confirmation Indicator", Tables 17.1–17.4, Figs. 17.1–17.18, pp. 182–204 [pdf pp. 201–223]), Ch. 21 ("Step 2: Trend Sustainability — VPCI Index", Fig. 21.1, pp. 261–262 [pdf pp. 280–281])
What it claims to identify or do: Measures the proportional asymmetry between volume-weighted price trends (VWMA) and unweighted price trends (SMA) scaled by relative volume expansion to objectively confirm or contradict an existing trend and detect climactic V-bottoms.
Exact rule:
  1. EXACT VPCI EQUATIONS (verified visually from p. 185 [pdf p. 204]):
     Given Close c, Volume v, short trend window s, and long trend window l (author default rule `l = 5 * s` on p. 185, e.g., `s = 10, l = 50`; also uses `s = 5, l = 20` in 60-stock study p. 194 and `s = 5, l = 28` on SPY Fig. 17.3 p. 187):
       VPC_t  = VWMA(c, l)_t - SMA(c, l)_t          [Volume-Price Confirmation (+) / Contradiction (-)]
       VPR_t  = VWMA(c, s)_t / SMA(c, s)_t          [Short-Term Volume-Price Ratio]
       VM_t   = SMA(v, s)_t / SMA(v, l)_t           [Volume Multiplier]
       VPCI_t = VPC_t * VPR_t * VM_t
       VPCIs_t = VWMA(VPCI, s)_t                    [Volume-weighted smoothed signal line of VPCI]
     (Note: VPC_t is in price-dollar units; for cross-asset/multi-year scale invariance on SPY/ES, optionally also test `%VPC = (VWMA(c,l) - SMA(c,l)) / SMA(c,l)` [Suggestion].)
  2. FOUR-QUADRANT VPCI INTERPRETATION MATRIX (Tables 17.1–17.2, pp. 187, 190):
     - Price Rising   + VPCI Rising   (> 0): Bullish Confirmation (Strong Demand -> hold/buy)
     - Price Rising   + VPCI Declining (< 0 or falling): Bearish Contradiction (Weak Demand -> top/pullback warning)
     - Price Declining + VPCI Rising   (> 0 or rising): Bullish Contradiction (Weak Supply -> bottom/rally warning)
     - Price Declining + VPCI Declining (< 0): Bearish Confirmation (Strong Supply -> stay short/flat)
     - Signal Hierarchy (pp. 185–186, 190):
       (1) Sign vs Zero (`VPCI > 0` = healthy accumulation; `VPCI < 0` = distribution/weakness);
       (2) Trend direction of VPCI (converging vs diverging from price);
       (3) Momentum crossover (`VPCI` crossing above/below `VPCIs`).
     - CRITICAL USAGE RULE (pp. 192–193, 199): VPCI is designed ONLY for **TRENDING markets** (to evaluate the health of an existing trend) and often **LEADS price** -> when VPCI fires in an unclear/choppy price trend, WAIT until price trend confirms (e.g., ADX/Layer 1 trend active); in countertrends inside a larger trend, VPCI signals can reverse quickly (p. 192).
  3. VPCI BOLLINGER-BAND "V-BOTTOM" CAPITULATION SIGNAL (pp. 186–189, Figs. 17.2–17.6):
     - Overlay Bollinger Bands (Fig. 17.3 shows 25-period MovAvg / standard 2-SD bands) onto `VPCI`.
     - Trigger: During a panic sell-off, `VPCI` plunges BELOW its Lower Bollinger Band and then hooks sharply BACK ABOVE the Lower Bollinger Band, forming a "V bottom" -> marks selling exhaustion / weak-hand purge!
  4. BROAD-MARKET "VPCI INDEX" (Ch. 21, pp. 261–262, Fig. 21.1):
     - Rather than computing VPCI only on SPY or raw index volume, compute `VPCI_i` independently for EVERY constituent stock i (e.g., our Layer 0 megacaps / S&P 500 components) and aggregate (mean or cap-weighted mean) into the **VPCI Index** -> catches internal deterioration across members even while SPY price still grinds higher (forewarned 2007 top, Fig. 21.1!).
Timeframes it applies to: Daily / weekly (author's SPY & 60-stock studies); directly testable intraday on 5m, 15m, 1h SPY/ES and megacaps (using TOD-normalized volume inside `VWMA` and `VM` for intraday bars!).
Inputs needed: Close and Volume (SPY, ES, and optionally Layer 0 megacaps for the constituent `VPCI Index`).
Parameters the author leaves open: Choice of `(s, l)` pair (`5/20`, `5/28`, `10/50`), VPCI Bollinger Band lookback & SD multiplier (Fig. 17.3 shows 25-bar MA on SPY; SD multiplier not stated numerically, standard = 2.0), and whether to scale `VPC` as `%` of price.
How the author says to confirm it: ALWAYS pair VPCI with a trend-presence filter (e.g., `ADX(7)` or Layer 1 confirmed trend) and trend-direction filter (e.g., `MACD` or Layer 1 direction) — see Method 4.27!
Author's claimed result, if any:
  - **60-stock 5/20 MA filter study** (1996–2004, 2,000 days, pp. 194–198): adding VPCI confirmation improved profit by +$211,997 (65% of stocks), win rate by +3.21% (71% of stocks), Sharpe (9/12 subgroups), and Profit Factor by **+19%** (11/12 subgroups) (author's claim, unverified).
  - **SPY Direct Test** (Feb 1993–2006, non-optimized, Tables 17.3–17.4 pp. 202–203): `+8.11%/yr` (only 35.6% time invested), `7.42%` std dev (vs `17.75%` SPY B&H), 5-yr Sharpe `0.74` (vs `0.10`), `65.15%` win rate, PF `2.47`, worst year `-2.71%` (vs `-22.81%`) (author's claim, unverified).
  - **VPCI V-Bottom claim** (p. 188): marked every major S&P 500 intermediate bottom from 2002–2009 (Feb/Mar 2003, Jun 2006, Mar 9 2009) (author's claim, unverified).
How it could be measured:
  - **TOP PRIORITY LAYER 3 TEST** on 2022 and 2023 SPY/ES separately (15m, 1h, daily):
    1. Measure forward-return IC of `VPCI`, `VPCI - VPCIs`, and **Megacap Constituent `VPCI Index`** inside Layer 1 Confirmed Trends vs Sideways regimes.
    2. Test `VPCI` Bollinger-Band V-Bottoms on 2022 bear-market sell-offs & intraday washouts vs random low-price bars.
Conflicts:
  - Uses rolling `VWMA - SMA` (contrasting with Book #5 Shannon's preference for anchored `AVWAP` over rolling `VWMA`) — testing `VPCI` alongside `AVWAP` slope on 2022–2023 SPY/ES directly checks whether they are redundant or complementary!
```

---

### Method 3.37 — Capital-Weighted Volume (`CWV`), Cap-Weighted Breadth, Arms Index (`TRIN`) & McClellan Oscillator / `RASI` (`+/- 500`)

```
Layer: 3 (cross-ref L0 Method 0.2, L4 Method 4.29)
Method name: Capital-Weighted Volume (CWV), Cap-Weighted Up/Down Breadth, Arms Index (TRIN) & McClellan / RASI Breadth Suite
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 18 ("A Compendium of Breadth Indicators", "Arms Index/TRIN", "The McClellan Oscillator", Figs. 18.1–18.6, pp. 209–225 [pdf pp. 228–244]), Ch. 19 ("Buff Up Your Volume: Introducing Capital Weighted Volume", Figs. 19.3–19.9, pp. 226–240 [pdf pp. 245–259]), Ch. 21 ("Step 3: Market Breadth", Fig. 21.2, pp. 262–264 [pdf pp. 281–283])
What it claims to identify or do: Eliminates penny-stock/low-price share-count distortion in index volume by weighting each constituent's volume by its market-cap weight, then builds undistorted breadth/liquidity gauges (Cap-Weighted Up/Down Volume, TRIN, McClellan Oscillator & RASI).
Exact rule:
  1. CAPITAL-WEIGHTED VOLUME (CWV — Dormeier Ch. 19, pp. 232–233):
     For each constituent stock i in the index (or megacap proxy basket):
     - Step 1: Market_Cap_i = Price_i * Shares_Outstanding_i
     - Step 2: Total_Cap = sum_i Market_Cap_i
     - Step 3: Weight_i = Market_Cap_i / Total_Cap
     - Step 4: CWV_i = Weight_i * Volume_i
     - Step 5: Index_CWV = sum_i CWV_i   (Note: printed Step 5 says "Sum of All Individual Stock's Capital Weightings", clearly meaning sum of Step 4's `CWV_i`!)
     - Step 6 [TYPESETTING BUG ALERT, p. 233]: Printed Step 6 says `CWV_Index × -1 × (Index's price change)` to "back out index price change". Literally multiplying by `-1 * r_index` would flip signs and zero out flat days! [Suggestion: what Step 6 intends is adjusting for share-price/index-level drift — use either Cap-Weighted Dollar Volume `sum_i (Weight_i * Price_i * Volume_i) / Index_Price` OR Cap-Weighted Relative Volume `sum_i (Weight_i * (V_i / SMA_20(V_i)))` so every constituent's volume surge contributes strictly in proportion to its S&P 500 cap weight (matching Exxon's 3% vs Citigroup's 0.79% worked example on pp. 234–235!!).]
  2. CAP-WEIGHTED UP/DOWN VOLUME BREADTH & MODIFIED MCCLELLAN (Ch. 19, pp. 238–240, Figs. 19.7–19.9):
     - Split constituents into Advancing (`Close_i > Close_{i-1}`) and Declining (`Close_i < Close_{i-1}`):
       CW_UpVol = sum_{i in Adv} CWV_i;   CW_DnVol = sum_{i in Dec} CWV_i
     - Net Cap-Weighted Volume: Net_CWV = CW_UpVol - CW_DnVol (or Ratio `CW_UpVol / (CW_UpVol + CW_DnVol)`).
     - Track cumulative Net_CWV (capped at <= 1 year to avoid secular drift, p. 240) AND apply Modified McClellan EMAs: **19-day EMA vs 29-day (or standard 39-day) EMA** (p. 238: crossed under 19-EMA and 29-EMA on May 3, 2010 — 3 days before the Flash Crash!).
     - Extreme distribution day alert: CW_DnVol >= 90% of total (or > 9x CW_UpVol; author notes April 16, 2010 saw downside cap-weighted volume > 90% of upside, p. 238) + CWV >= +45% above 30-day EMA (p. 236).
  3. ARMS INDEX / TRIN (Richard Arms, Ch. 18, pp. 220–222):
     - TRIN = (Advancers / Decliners) / (Up_Volume / Down_Volume)
     - Equilibrium = 1.0; BULLISH when LOW or FALLING (e.g., `TRIN = 0.5` -> advancing stocks receive 2x volume per issue); BEARISH when HIGH or RISING (`TRIN = 2.0` -> decliners receive 2x volume per issue).
     - EXPLICIT MATHEMATICAL WARNING (p. 222): TRIN is **asymmetric/logarithmic** (`[0, inf)` around 1.0 -> arithmetic mean of 0.5 and 2.0 is 1.25, creating an artificial bearish bias!). Dormeier strongly recommends using TRIN ONLY as a **short-term INTRADAY** indicator (and if smoothing multi-day, use geometric mean / `exp(MA(ln(TRIN)))` per John McGinley, p. 222!).
  4. RATIO-ADJUSTED MCCLELLAN OSCILLATOR & SUMMATION INDEX (`RASI`, Ch. 18, pp. 223–225, Figs. 18.5–18.6):
     - Ratio-Adjusted Net Advances: RANA_t = 1000 * (Adv_t - Dec_t) / (Adv_t + Dec_t)
     - McClellan Oscillator = EMA_19(RANA) - EMA_39(RANA)   (10% smoothing constant = 19-day EMA; 5% smoothing constant = 39-day EMA, p. 223).
     - RASI (Ratio-Adjusted Summation Index) = cumulative running sum of McClellan Oscillator.
     - EXPLICIT NUMERIC THRESHOLDS ("Escape Velocity", p. 224):
       * RASI < -500 and turning UP -> low-risk oversold entry zone;
       * RASI climbing ABOVE +500 -> "Escape Velocity" confirming strong durable advance;
       * Failing to climb above +500 -> weak rally -> prior lows likely to be retested/broken!
     - Volume Confirmation Check (p. 225): Compute the twin **McClellan Volume Oscillator** using `(UpVol - DnVol) / (UpVol + DnVol)` — if A-D Oscillator crosses above 0 while Volume Oscillator does NOT, warn of fake/illiquid rally!
Timeframes it applies to: TRIN & Cap-Weighted Up/Down Volume work INTRADAY (`1m / 5m / 15m` using our Layer 0 S&P 500 megacaps basket!) and daily; McClellan / RASI work on daily bars.
Inputs needed: Multi-market constituent 1m/daily OHLCV + market-cap weights (our Layer 0 already has S&P 500 megacaps 1m + QQQ/IWM/DIA/SPY!), plus NYSE/SPX breadth if later ingested.
Parameters the author leaves open: Exact intraday TRIN extreme bands, exact cap-weighted volume breakout % cutoff (`+45%` above 30-EMA cited for April 16, 2010), and whether to build CWV across full S&P 500 or top-N megacaps.
How the author says to confirm it: Combine Price Breadth (A-D) and Volume Breadth (Cap-Weighted Up/Down Volume) in the 2D Market Positioning System (Method 4.29); require breadth & index composite agreement (flag "bad breadth" when SPY rises while A-D or CW-Up/Dn volume falls, pp. 212–213).
Author's claimed result, if any: April 16, 2010 S&P 500 Cap-Weighted Volume hit an all-time record (+45% vs 30-EMA; Nasdaq-100 CWV +55% vs +17% raw) and Modified McClellan CWV crossed under on May 3 — 3 days before the May 6, 2010 Flash Crash (pp. 236–239 — anecdotal case study, unverified).
How it could be measured:
  - Directly implementable on our Layer 0 **SPY + Megacaps 1m** dataset for 2022 and 2023 separately!
  - Compute intraday (5m/15m) & daily **Megacap Cap-Weighted Up/Down Volume Ratio**, **Log-TRIN**, and **Megacap CWV vs Raw SPY Volume**, testing whether divergences between SPY price and Megacap Cap-Weighted Volume predict intraday reversals and multi-day drawdowns!
Conflicts:
  - Solves a major Layer 3 blind spot of single-ticker SPY volume (noted by Dormeier on p. 232: raw SPY ETF volume cannot reveal whether underlying S&P 500 leaders are advancing or declining on heavy volume!).
```


---

### Method 3.38 — Ensemble Volatility Forecasting (Event-Outlier Stripping, Fixed-Parameter GARCH(1,1), EWMA, VIX-Quintile Bias-Corrected IV & 5-Model Equal-Weight Ensemble)

```
Layer: 3 (cross-ref L0 Method 0.1–0.2, L3 Method 3.6 & 3.39, L4 Methods 4.30–4.35, L6 Method 6.1)
Method name: Event-Stripped & Fixed-Parameter Ensemble Volatility Forecast
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), ISBN 978-1-119-58351-6, Ch. 3 ("Forecasting Volatility", pdf pp. 52–62 / ebook pp. 51–61, Eqs. 3.1–3.3, Fig. 3.1, Tables 3.1–3.2) & Ch. 4 (Table 4.3, pdf p. 67 / ebook p. 66)
What it claims to identify or do: Produces a lower-error, lower-variance forward realized-volatility forecast for sizing, allocation, and option mispricing by stripping scheduled event jumps and equal-weighting five diverse volatility estimators instead of relying on unstable MLE GARCH or a single model.
Exact rule:
  1. EVENT-OUTLIER STRIPPING FOR ROLLING REALIZED VOLATILITY (Ch. 3, Fig. 3.1, pdf pp. 56–57 / ebook pp. 55–56):
     - Naive rolling N-day close-to-close variance sigma_t^2 = sigma_{t-1}^2 (Eq. 3.1) suffers from the "windowing" cliff effect when a single known event jump (e.g., earnings day) enters and drops out N days later.
     - Rule: Explicitly remove known discrete event-jump returns (earnings days, scheduled shocks) from the N-day rolling close-to-close return series before computing baseline historical volatility HV_N.
  2. EWMA VARIANCE MODEL (Ch. 3, Eq. 3.2, pdf p. 57 / ebook p. 56):
     - sigma_t^2 = lambda * sigma_{t-1}^2 + (1 - lambda) * r_{t-1}^2, with decay lambda in (0.90, 1.0) (Sinclair tests lambda = 0.90 and lambda = 0.95).
  3. FIXED-PARAMETER GARCH(1,1) (Ch. 3, Eq. 3.3, pdf pp. 58–59 / ebook pp. 57–58):
     - sigma_t^2 = alpha * sigma_{t-1}^2 + beta * r_{t-1}^2 + gamma * V, where alpha + beta + gamma = 1 and V is long-run variance.
     - NOTATION / ERRATUM NOTE (visually verified pdf p. 58): Sinclair swaps conventional Bollerslev labels (his alpha multiplies sigma_{t-1}^2 and beta multiplies r_{t-1}^2) and prints "gamma*V is the long-term variance" (strictly V is long-term variance and omega = gamma*V is the intercept).
     - MLE Rejection Rule: Do NOT re-estimate GARCH via MLE continuously — MLE needs ~1,000 daily observations (~4 years) and drifts erratically week-to-week. Instead, FIX parameters consistently (author's equity-index example: persistence alpha ~ 0.90, shock beta in [0.02, 0.04], long-run weight gamma = 1 - alpha - beta) so the model provides stable mean-reverting interpolation without MLE instability.
  4. BIAS-CORRECTED IMPLIED VOLATILITY FORECAST (Ch. 3, pdf p. 59 / ebook p. 58; Ch. 4 Table 4.3, pdf p. 67 / ebook p. 66):
     - Raw VIX overstates subsequent 30-day S&P 500 realized volatility by a positive variance premium (1990–2018 mean +4.08 vol pts, median +4.63 vol pts).
     - Bias-corrected IV forecast: RV_hat_IV = VIX_t - VRP_bias(VIX_quintile_t), where VRP_bias is the historical median (or mean) variance premium for the current VIX quintile (Table 4.3: <13.0 -> +3.12/+3.24; 13.0–15.9 -> +3.85/+4.10; 15.9–19.4 -> +4.35/+4.76; 19.4–24.15 -> +4.38/+5.46; >24.15 -> +5.87/+6.84 [mean/median]).
  5. EQUAL-WEIGHT 5-MODEL ENSEMBLE FORECAST (Ch. 3, Tables 3.1–3.2, pdf pp. 60–61 / ebook pp. 59–60):
     - Compute 30-day annualized volatility forecasts from five models:
       (a) HV_30 (30-day close-to-close realized vol),
       (b) EWMA(lambda = 0.90),
       (c) EWMA(lambda = 0.95),
       (d) VIX (or bias-corrected VIX / VXO weighted ATM IV),
       (e) GARCH(1,1).
     - Combine via simple equal-weight average:
       sigma_hat_ensemble = (1 / 5) * (HV_30 + EWMA_0.90 + EWMA_0.95 + VIX_adj + GARCH_11)
     - Note: Table 3.1 uses raw VIX inside the 5-model ensemble (mean error +0.6 vol pts); subtracting the variance premium from VIX before averaging removes that residual bias [Suggestion: test both raw VIX and bias-corrected VIX inside the ensemble on 2022–2023 SPY].
Timeframes it applies to: Daily close-to-close forecasting 30-day (and short-horizon) forward realized volatility; extensible to intraday SPY/ES TOD-adjusted realized volatility alongside frozen Layer 1.
Inputs needed: Daily (or intraday) SPY/SPX log returns r_t, scheduled event calendar (FOMC/CPI/earnings dates for outlier stripping), daily VIX (or ATM SPY/SPX IV), historical rolling VIX quintiles.
Parameters the author leaves open: Exact outlier return threshold for non-scheduled jumps; exact fixed GARCH(1,1) triple (alpha, beta, gamma) and long-run V lookback; whether to use raw or bias-corrected VIX inside the ensemble; intraday horizon scaling (not specified for 0DTE/1DTE). [Suggestion: for SPY/ES 2022–2023, test fixed GARCH(alpha=0.90, beta=0.04, gamma=0.06) with expanding-window V and compare 5-model ensemble vs frozen Layer 1 TOD 60m RV for Layer 6 volatility targeting and Layer 4 option-pricing fair value.]
How the author says to confirm it: Evaluate out-of-sample forecast R^2, mean error, error standard deviation, and 10th–90th percentile error band against realized subsequent volatility across regimes.
Author's claimed result, if any: On S&P 500 30-day realized volatility (1990–2018, Tables 3.1–3.2), the 5-model Equal-Weight Ensemble outperformed every single constituent model with R^2 = 0.65 (vs VIX 0.59, GARCH 0.59, EWMA 0.95 0.58, EWMA 0.90 0.57, 30d HV 0.55), lowest error SD = 5.2 vol pts (vs VIX 5.9, GARCH 5.6, 30d HV 5.9), and narrowest 10th–90th error range [-5.1, +5.2] (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY daily and 1DTE/5DTE realized volatility separately, compare MSE, QLIKE loss, R^2, and error SD of each standalone model vs the 5-model ensemble (both raw-VIX and bias-corrected-VIX variants).
Conflicts:
  - Directly challenges single-estimator vol inputs used in Book #1 Methods 3.6 and 6.1 (pure rolling historical SD) and rejects rolling MLE GARCH refitting.
  - Note: Layer 1's TOD-adjusted 60m realized vol remains FROZEN; this ensemble acts as a Layer 3 forward-vol feature for option pricing/VRP filtering and Layer 6 sizing comparisons.
```

---

### Method 3.39 — S&P 500 Variance Premium Regime Filter (VIX Quintile Sweet Spot, Term-Structure Contango State, SKEW Regime & `VVIX` 1-Year Percentile Bands)

```
Layer: 3 (cross-ref L3 Method 3.6 & 3.38, L4 Methods 4.8, 4.30–4.33, L5 Methods 5.9–5.12)
Method name: Multi-Factor Volatility Regime Classifier (VIX Quintiles, VIX Futures Contango, SKEW & VVIX Percentiles)
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 4 ("The Variance Premium", pdf pp. 63–70 / ebook pp. 62–69, Figs. 4.1–4.3, Tables 4.1–4.3) & Ch. 5 (pdf pp. 81–82, 99–100 / ebook pp. 80–81, 98–99)
What it claims to identify or do: Classifies S&P 500 option-market regimes along four computable volatility dimensions (VIX level quintile, VIX futures term-structure slope, implied skewness level, and VVIX 1-year percentile) to gate short-vol vs long-vol option deployment.
Exact rule:
  1. VIX QUINTILE VARIANCE-PREMIUM REGIME (Ch. 4, Table 4.3, pdf pp. 66–67 / ebook pp. 65–66):
     - Partition VIX into 5 historical regimes (1990–2018 S&P 500 boundaries; compute causally via expanding window in live code):
       * Regime 1 (Low Vol, VIX < 13.0): Mean VRP +3.12, SD 2.93, Min -13.02. AVOID short-vol options (poor return on margin, high gamma path-dependency, and steeper relative put skew).
       * Regime 2 (VIX 13.0 to 15.9): Mean VRP +3.85, SD 3.60, Min -15.32. FAVORABLE short-vol zone.
       * Regime 3 (Mid-Level Sweet Spot, VIX 15.9 to 19.4): Mean VRP +4.35, Median +4.76, SD 4.58, Min -16.84. OPTIMAL short-vol sweet spot (strong VRP with contained left tail).
       * Regime 4 (VIX 19.4 to 24.15): Mean VRP +4.38, Median +5.46, SD 6.45, Min -38.80. FAVORABLE with strict tail capping.
       * Regime 5 (High Vol / Stress, VIX > 24.15): Mean VRP +5.87, Median +6.84, SD 9.06, Min -53.34. EXTREME TAIL RISK — reduce size drastically or switch to long-vol/hedged structures.
  2. VIX FUTURES TERM-STRUCTURE SLOPE (Ch. 4, Figs. 4.1–4.3, pdf pp. 63–65 / ebook pp. 62–64; Ch. 5, pdf pp. 81–82 / ebook pp. 80–81):
     - Define daily basis: Basis_t = VX1_t - VIX_t (or VX2_t - VX1_t).
     - Contango state: Basis_t > 0 (occurred 81% of trading days 2006–2019) -> green light for short-vol / short-VIX-futures strategies.
     - Backwardation state: Basis_t <= 0 (19% of days) -> VETO short-vol; green light for long-vol / long-VIX-futures or defensive cash.
     - Single-stock caveat (Ch. 5, pdf p. 82, citing Vasquez 2017): Do NOT blindly transfer index term-structure rules to cross-sectional single stocks (where IV term-structure mean reversion dominates).
  3. IMPLIED SKEWNESS REGIME (Ch. 4, pdf pp. 67–68 / ebook pp. 66–67):
     - Monitor CBOE SKEW index (or 25-delta put IV / ATM IV ratio). Author notes post-2008 SKEW shifted structurally higher (116.2 pre-2008 -> 125.7 post-2008), degrading CBOE CNDR/BFLY short-condor/butterfly indices because OTM hedging wings became persistently more expensive.
  4. VOLATILITY-OF-VOLATILITY (`VVIX`) 1-YEAR PERCENTILE BANDS (Ch. 5, pdf pp. 99–100 / ebook pp. 98–99):
     - Compute rolling 252-day (1-year) empirical percentile rank P_VVIX(t) of CBOE VVIX:
       * Extreme High Vol-of-Vol: VVIX_t >= 90th percentile of trailing 1-year VVIX -> crowded panic / overpriced vol (short-vol mean-reversion trigger until VVIX returns to 1-year median).
       * Extreme Low Vol-of-Vol: VVIX_t <= 10th percentile of trailing 1-year VVIX -> complacency / underpriced vol (long-vol trigger until VVIX returns to 1-year median).
Timeframes it applies to: Daily EOD / pre-open regime classifier gating daily, overnight, and intraday SPY/SPX option & futures setups.
Inputs needed: Daily VIX, front/second-month VIX futures (VX1, VX2), CBOE SKEW (or SPY/SPX 25-delta put vs ATM IV), CBOE VVIX.
Parameters the author leaves open: Exact expanding vs rolling window for VIX quintiles; exact numeric SKEW cutoff to veto short condors/butterflies; exact Basis_t dead-zone buffer around 0. [Suggestion: use causal expanding quantiles for VIX regimes, Basis_t > +0.25 pts for contango confirmation, and 252-day rolling percentiles for VVIX.]
How the author says to confirm it: Cross-check VIX quintile + contango state + VVIX percentile together; avoid selling index volatility when VIX < 13 (insufficient margin return) or VIX futures are in backwardation (crash regime).
Author's claimed result, if any: S&P 500 30-day VRP (1990–2018, Tables 4.1–4.3) averaged +4.08 vol pts (median +4.63, positive 85% of observations, skew -2.33, min -53.34); filtering short front-month VIX futures strictly on prior-day contango eliminated major crisis drawdowns (Fig. 4.3); VVIX 90th-pct short VIX-future signal produced 27/31 winners (+108 VIX pts) and 10th-pct long signal produced 26/35 winners (+62 VIX pts) over 2007–2018 (author's claim, unverified).
How it could be measured:
  - Stratify 2022 (high-VIX / frequent backwardation) and 2023 (declining VIX / contango) SPY/SPX option and MES directional strategies across the 5 VIX regimes, Basis_t sign, and VVIX deciles to test whether gating improves Sharpe and reduces max drawdown.
Conflicts:
  - Extends Book #1 Methods 3.6 and 4.8 (which only measure raw VIX level/basis) by adding the low-VIX (<13) margin/skew warning, SKEW structural shift explanation, and VVIX 90th/10th percentile mean-reversion bands.
```

---

### Method 3.40 — Non-Parametric Small-Sample Statistical Heuristics (Three-Point Range-to-Mean Estimators, Rule of Five & Rule of Three Tail Bound)

```
Layer: 3 (cross-ref L5 Method 5.11, L6 Methods 6.21–6.22, L9 Method 9.5)
Method name: Three-Point Estimators, Rule of Five Median Interval & Rule of Three Zero-Event Tail Bound
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Appendix 2 ("Statistical Rules of Thumb", pdf pp. 222–225 / ebook pp. 221–224, Eqs. A2.1–A2.7)
What it claims to identify or do: Provides distribution-free, closed-form heuristics to convert range forecasts into annualized drift inputs, bound an unknown median from only 5 observations, and place a 95% upper probability bound on catastrophic tail events that have never yet occurred in the sample.
Exact rule:
  1. THREE-POINT RANGE-TO-MEAN CONVERSION FOR SUBJECTIVE OPTION PRICING (Appendix 2, Eqs. A2.1–A2.2, pdf pp. 222–223 / ebook pp. 221–222):
     - Convert low, median (most-likely), and high price targets over horizon T to annualized percentage returns (l, m, h).
     - Unweighted Triangular Estimate (low confidence in forecaster):
       mu_hat = (l + m + h) / 3    (Eq. A2.1)
     - Weighted Beta / PERT Estimate (higher confidence in forecaster):
       mu_hat = (l + 4 * m + h) / 6    (Eq. A2.2)
     - Note: Use time-series volatility estimators (Method 3.38) rather than analyst ranges for sigma.
  2. RULE OF FIVE — SMALL-SAMPLE MEDIAN CONFIDENCE BOUND (Appendix 2, pdf pp. 223–224 / ebook pp. 222–223, citing Hubbard 2007):
     - Given n = 5 independent random observations {x_1, ..., x_5} from a stationary population (e.g., 5 non-overlapping regime volatilities or trade-block expectancies):
       P(min(x_1..x_5) <= Median_true <= max(x_1..x_5)) = 1 - 2 * (0.5)^5 = 1 - 0.0625 = 93.75%
     - VERIFIED PRINT ERRATUM (pdf p. 223): Book prints typos "5^5 = 0.03125", "0.065", and "93.5%"; exact math is 0.5^5 = 0.03125, 2 * 0.03125 = 0.0625, and 1 - 0.0625 = 93.75%.
  3. RULE OF THREE — 95% UPPER BOUND ON UNOBSERVED TAIL-EVENT PROBABILITY (Appendix 2, Eqs. A2.3–A2.7, pdf pp. 224–225 / ebook pp. 223–224, citing Hanley & Lippman-Hand 1983; Louis 1981):
     - Suppose a catastrophic tail event (e.g., >= -3 sigma overnight gap or stop-gap blowup) has occurred 0 times in n independent stationary trials.
     - Exact condition (1 - p)^n < 0.05 -> n * ln(1 - p) < ln(0.05) = -2.9957 ≈ -3 -> for small p, ln(1 - p) ≈ -p:
       p_upper_95 = 3 / n    (Eq. A2.3)
     - Example: Zero blowups in n = 30 trades/months still implies up to a 3/30 = 10% true per-period tail-event probability at 95% confidence!
     - VERIFIED PRINT ERRATUM (pdf p. 225): Book prints typo "The logarithm of 0.5 is about -3"; exact math is ln(0.05) = -2.9957 ≈ -3.
     - Stationarity/Independence Guard: Invalid when p drifts with time/regime or observations are serially dependent.
Timeframes it applies to: Any sample horizon (especially small-sample walk-forward blocks, rare macro events, or unseen tail-risk stress testing in Layer 6 Kelly sizing).
Inputs needed: Forecast triplet (l, m, h) for Eq. A2.1–A2.2; sample count n of zero-event trials for Rule of Three; 5 independent sample measurements for Rule of Five.
Parameters the author leaves open: Choice of confidence level alpha (generalizing Rule of Three to -ln(alpha) / n; e.g., 99% bound = 4.61 / n) and exact tail-loss magnitude W_tail to pair with p_upper_95 inside discrete Kelly (Method 6.21). [Suggestion: plug p_tail = 3 / n_backtest_days with W_tail = worst historical stress loss into Method 6.21 discrete Kelly as a mandatory unseen-tail stress test.]
How the author says to confirm it: Use as a quick distribution-free sanity check / base rate before trusting point estimates from short samples.
Author's claimed result, if any: Mathematical identities under IID assumptions (no backtest claim).
How it could be measured:
  - Apply Rule of Three (3 / n) on 2022 and 2023 separately to bound the maximum plausible probability of an unobserved gap/limit-down shock in each strategy, and verify whether plugging that bound into Method 6.21 materially shrinks optimal Kelly size.
Conflicts:
  - Complements Layer 6 Method 6.21 (non-normal discrete Kelly) and Layer 9 Method 9.5 (MinTRL), warning against assuming p_tail = 0 simply because a 1-year backtest had zero blowups.
```

---

## Book #9: *Day Trading with Short Term Price Patterns and Opening Range Breakout* — Toby Crabel (Traders Press, 1990)

### Method 3.41 — Contraction/Expansion Principle (`NR / NR4 / NR7 / 2BarNR / 3BarNR / 4BarNR / 8BarNR` vs `WS / WS4 / WS7`) & Expansion-Fade Inversion

```text
Layer: 3 (cross-ref L3 Method 3.19 Weis partial borrow, L2 Method 2.11 Stretch/ORB, L4 Method 4.36)
Method name: Full Contraction/Expansion Range-State Classifier (`NR7`–`8BarNR` vs `WS4`/`WS7`) & Post-Expansion ORB Fade Regime
Source: Crabel (1990), Ch. 10–11 "Range Expansion" (pdf pp. 71–79), Ch. 15 "The Principle of Contraction/Expansion" (pdf pp. 117–121, visually verified Tables A & C on pdf pp. 120–121), Ch. 20 `NR4` (pdf pp. 155–160), Ch. 23 `NR7` (pdf pp. 171–174), Ch. 24–25 `2BarNR`/`3BarNR` (pdf pp. 175–201), & Appendix (pdf p. 295)
What it claims to identify or do: Quantifies the alternating market cycle of rest (contraction) and movement (expansion) using scale-free relative daily ranges — proving across 32 cross-market tests that **ORB continuation works `7×` better after contractions (`NR4`, `NR7`, `2BarNR`, `3BarNR`) and FAILS / INVERTS into a fade regime after wide-spread expansions (`WS4`, `WS7`)**.
Exact rule:
  1. **Exact Contraction States (On Completed Day `t-1`, where `R_i = High_i - Low_i`):**
     - `NR`:     `R_{t-1} < R_{t-2}`.
     - `NR4`:    `R_{t-1} < min(R_{t-2}, R_{t-3}, R_{t-4})` (narrowest daily range of 4 days).
     - `NR7`:    `R_{t-1} < min(R_{t-2}, ..., R_{t-7})` (narrowest daily range of 7 days).
     - `ID`:     `High_{t-1} < High_{t-2}` AND `Low_{t-1} > Low_{t-2}` (Inside Day).
     - `ID/NR4`: `ID` AND `NR4` simultaneously.
     - `2BarNR`: Let `R2(j) = max(High_j, High_{j-1}) - min(Low_j, Low_{j-1})`; `R2(t-1)` is the narrowest 2-day cumulative span of any consecutive 2-day pair within the previous **`20` trading days** (`pdf pp. 175, 295`).
     - `3BarNR`: 3-day cumulative span `max(H_{t-1..t-3}) - min(L_{t-1..t-3})` is the narrowest of any 3-day window within the previous **`20` trading days** (`pdf pp. 189, 192, 295`).
     - `4BarNR` / `8BarNR` (`Appendix, pdf p. 295`): Narrowest 4-day span in **`30`** trading days; narrowest 8-day span in **`40`** trading days.
  2. **Exact Expansion States (On Completed Day `t-1`):**
     - `WS` (or `RE`):  `R_{t-1} > R_{t-2}`.
     - `WS4` (`RE4`):   `R_{t-1} > max(R_{t-2}, R_{t-3}, R_{t-4})` (widest daily range of 4 days).
     - `WS7` (`RE7`):   `R_{t-1} > max(R_{t-2}, ..., R_{t-7})` (widest daily range of 7 days).
  3. **Regime Switching Rule (`pdf pp. 118, 120–121`):**
     - **After Contraction (`NR4`, `NR7`, `ID/NR4`, `2BarNR`, `3BarNR`):** **Go WITH** an ORB (`4.36`). Visually verified S&P `1982–1988` ORB win rates (`pdf pp. 120, 174, 198`):
       * Control: `+160 B 58%`, `+80 B 55%`, `-80 S 49%`, `-160 S 49%`.
       * `NR4`: `+160 B 62%`, `+80 B 57%`, `-80 S 59%`, `-160 S 61%`.
       * `NR7`: `+160 B 67%`, `+80 B 61%`, `-80 S 62%`, `-160 S 60%`.
       * `2BarNR`: `+160 B 75%`, `+80 B 59%`, `-80 S 58%`, `-160 S 62%`.
       * `3BarNR`: `+160 B 74%`, `+80 B 62%`, `-80 S 58%`, `-160 S 67%`.
     - **After Expansion (`WS4`, `WS7`) — DO NOT CHASE ORB!** On S&P `1982–1988` (`pdf pp. 120–121`), BOTH `Open + 160` and `Open + 80` after `WS4`/`WS7` **flipped from buys to profitable FADES (Sales!)** (`WS4`: `Open+160 S 46%`, `$1,247/$859`, `+$13,425`; `WS7`: `Open+160 S 44%`). Contraction profits totaled `$710,000` (7,313 trades) vs Expansion `$102,000` (7,524 trades) — **`7×` higher**; contractions beat control `30/32` times while expansions lost to control `29/32` times!
  4. **Post-Expansion Day-2 Reversal Trigger (`Ch. 11, pdf p. 79`):**
     - After a down-closing Range Expansion day, **exceeding its high** on Day `t` signals acute strength (climax exhaustion); after an up-closing Range Expansion day, **breaking its low** on Day `t` signals acute weakness. If neither occurs, expansion momentum can resurface later (and after `RE3`, most continuation occurs overnight Close-to-Open, `pdf pp. 76–77`!).
Timeframes it applies to: Daily bars classifying intraday RTH regime (fractal across `1h`/`4h` bars too, `pdf p. 117`).
Inputs needed: Daily RTH `(High, Low, Close)` history (`>= 40` days for `8BarNR`, `>= 20` days for `2BarNR`/`3BarNR`).
Parameters the author leaves open:
  - Combining daily `NR`/`WS` state with intraday volatility (`VIX1D` / L1 TOD vol) or using True Range `TR` vs `H - L` ("not specified" — Crabel uses raw `H - L` -> [Suggestion: test both raw RTH `H - L` and gap-inclusive `TR` on `2022–2023` SPY/MES]).
How the author says to confirm it: Check whether `NR` contraction beats unconditioned control AND whether `WS4`/`WS7` suppresses ORB continuation separately in each market regime (`2022` bear vs `2023` bull).
Author's claimed result, if any: Across 32 tests (Bonds, S&P, Beans, Cattle): average ORB continuation win rate `NR7 64%`, `NR4 64%` > `Control 57%` > `WS4 54%`, `WS7 52%`; cumulative gross profit `$710k` contractions vs `$102k` expansions (`7×` lift) (`pdf p. 118`, author's historical gross result, unverified on 2022–2023).
How it could be measured: Compute conditional intraday `ORB` Sharpe, win rate, and `mean(|Close - Open| / Stretch)` on `2022` and `2023` `SPY`/`MES` stratified by `{NR7, NR4, ID/NR4, 2BarNR, 3BarNR, Control, WS4, WS7}` — and test flipping `WS4`/`WS7` days to mean-reversion/fade or short-vol!
Conflicts: Directly expands Book #3 (`Method 3.19`, where Weis borrowed only Crabel's `NR` half and omitted `WS4`/`WS7` expansion fades, `4BarNR`/`8BarNR`, and all S&P quantitative tables). Also aligns with Sinclair (`Book #8`, `B8.L3.2`–`B8.L5.3`): **post-`WS4`/`WS7` chop/exhaustion days are prime candidates for intraday mean-reversion or short-vol option structures, whereas post-`NR7`/`2BarNR`/`3BarNR` days are lethal traps for short-vol straddles/condors!**
```

---

### Method 3.42 — Early Entry (`EE` Type 1 & Type 2), Intraday `5m` Momentum Shifts (`EE Failure`) & Trend Day vs Non-Trend Day Classifier

```text
Layer: 3 (cross-ref L2 Method 2.11, L3 Method 3.41, L4 Method 4.36, L8 Method 8.16)
Method name: Early Entry (`EE1`/`EE2`) Intraday Thrust Classifier, `5m` Counter-Range `EE Failure` Detector & Trend-Day Structure Filter
Source: Crabel (1990), Ch. 2 "Opening Range Breakout II — Early Entry" (pdf pp. 21–26), Ch. 15 (pdf p. 117), Ch. 17 (pdf p. 136), & Appendix (pdf pp. 291–293)
What it claims to identify or do: Separates the `~10%` of sessions exhibiting urgent, one-directional Other-Time-Frame (`OTF`) trend flow within the first `5–15` minutes from the `70%–80%` choppy/rotational sessions, and detects real-time breakout failure via `5m` counter-bar range expansion.
Exact rule:
  1. **Early Entry (`EE`) Definitions (`pdf pp. 21, 293`):**
     - **Type 1 Early Entry (`EE1`):**
       * First `5m` bar (`09:30–09:35 ET`) range `R_{5m,1} > mean(R_{5m,1}` over previous `10` trading days`).
       * RTH `Open` sits at/near one extreme of the first `5m` bar, and the `09:35` close sits at/near the opposite extreme.
       * Second `5m` bar (`09:35–09:40 ET`) produces an **equal or expanding thrust** in the same direction.
     - **Type 2 Early Entry (`EE2` — Extreme Impulse):**
       * First `5m` bar range `R_{5m,1} > max(R_{5m,1}` over previous `20` trading days`), with open at one extreme and close at opposite extreme.
       * Expect drift + accumulation in the `EE2` direction followed by secondary acceleration (equal thrust on bar 2 is not required).
     - **Regime Base Rate (`pdf p. 26`):** True `EE` directional days occur only **`~10%`** of sessions; **`70%–80%`** of sessions are sluggish/rotational in the first `5–10` minutes and call for mean-reversion/range fading rather than breakout chasing!
  2. **Early Entry Failure (`EEF`) — Real-Time Momentum Shift Detector (`pdf pp. 21–22, 26, 293`):**
     - Momentum is measured by the range of the `5m` (or `15m`/`30m`) bar relative to prior bars.
     - **Hard Invalidation Rule:** After a valid `EE`, **NO counter-move `5m` bar should have a range larger than the first `5m` bar** (or noticeably larger than prior confirming `5m` bars). Healthy pullbacks MUST print **narrow-range `5m` bars**.
     - If a wide-range counter `5m` bar appears AND penetrates the `EE` extreme -> **`EE Failure`** (exit breakout trade immediately; in `Chart 6, pdf p. 26`, penetrating the `EE` extreme on expanded range triggers a reverse fade entry with a `1-tick` stop beyond the failure bar extreme!).
  3. **Intraday Trend Day vs Non-Trend Day Structural Rules (`pdf pp. 117, 136, 292`):**
     - **Trend Day (`TD`):** First hour (`Pioneer Range`) is `< 10%` of total daily range (or no overlapping value area), open near one extreme, close near opposite extreme; **in a clean live Trend Day, the prior `30m` bar's low is NOT violated in an uptrend (prior `30m` high not violated in a downtrend) AND new session highs (lows) print at least once every `60` minutes (`pdf p. 136`)!**
     - **Non-Trend Day (`NTD`):** First hour comprises `100%` of the day's range with subsequent bars rotating inside initial balance -> prime setup for next-day contraction ORB (`3.41`).
Timeframes it applies to: `5m`, `15m`, `30m`, and `60m` intraday bars on `SPY` / `MES` (critical in `09:30–10:30 ET`).
Inputs needed: `5m` and `30m` RTH OHLC bars (`>= 20` prior sessions of first-`5m` ranges).
Parameters the author leaves open:
  - Exact "open/close near extreme" proximity cutoff on the first `5m` bar ("not specified" -> [Suggestion: bullish `EE`: `(Open - Low) / Range <= 0.15` AND `(High - Close) / Range <= 0.20`, i.e., `IBS >= 0.80`; bearish mirror `IBS <= 0.20`]).
  - Exact ratio for `EE1` second-bar "equal thrust" and `EEF` "relatively large" counter-bar ("not specified" -> [Suggestion: `EE1` bar 2 net advance `>= 0.75 * Body_1`; `EEF` trigger when counter-bar range `>= 1.0 * R_{5m,1}` OR `>= 1.5 * mean(last 3 confirming 5m bars)`]).
How the author says to confirm it: Never fade a confirmed `EE1`/`EE2` + `ORB`; only shift to rotational range-fading when the first `5–10` minutes are sluggish with no getaway (`pdf p. 26`).
Author's claimed result, if any: Appendix (`pdf p. 293`) claims `90%` continuation probability for true `EE` occurring in the first `15` minutes with open as extreme (author's claim, unverified; no formal statistical table printed for `EE`).
How it could be measured: Tag every RTH session in `2022` and `2023` `SPY`/`MES` as `{EE1, EE2, EEF, Sluggish}` at `09:40 ET`; measure subsequent `09:40 -> 16:00 ET` directional continuation rate, `|Close - Open| / ATR`, and whether `EEF` reverses profitably.
Conflicts: Directly resolves Book #5 (`Method 5.7`, Shannon's `5–10m` open wait rule): Shannon waits `5–10m` before trading to avoid open noise, whereas Crabel's `EE1`/`EE2` turns that exact `09:30–09:40 ET` window into a quantitative **Trend-Day vs Chop-Day classifier** (and if `EE` triggers, tells you whether to ride momentum via `3/8–1/2` pullback or stand down on `EEF`)!
```

---

### Method 3.43 — Doji Line (`|C - O| <= 20%` Range), `Doji + NR4` & `3/5-Segment` Prior-Bar Open/Close Position Filter

```text
Layer: 3 (cross-ref L3 Method 3.1 Book #1 IBS, L3 Method 3.41 Contraction/Expansion, L4 Method 4.36)
Method name: Quantitative Doji Line (`<= 1/5` Range), `Doji + NR4` Contraction Booster & `3/5-Segment` Prior-Bar Mean-Reversion Filter
Source: Crabel (1990), Ch. 18 "Doji Lines and NR" (pdf pp. 143–149), Ch. 19 "Doji and ORB" (pdf pp. 151–153), Ch. 21 "Doji and NR4 with ORB" (pdf pp. 161–163), Ch. 29 "5 Segment Study and ORB" (pdf pp. 237–245), & Ch. 30 "3 Segment Study and ORB" (pdf pp. 246–251, visually verified S&P table on pdf p. 248)
What it claims to identify or do: Quantifies daily indecision (`Doji`) as an independent contraction precursor to Trend-Day ORBs — especially boosting **downside** S&P ORBs — and uses the prior day's `(Open, Close)` segment location to detect 1-day overbought/oversold exhaustion (`C > O` -> next-day sell bias; `C < O` -> next-day buy bias).
Exact rule:
  1. **Quantitative Doji Line Definition (`pdf pp. 143–153`):**
     - Scale-free definition (`pdf p. 153`): `|Close_{t-1} - Open_{t-1}| <= (1/5) * (High_{t-1} - Low_{t-1})` (`<= 20%` of daily range).
     - Fixed-threshold S&P study (`pdf pp. 145–147, 152`): `|C - O| <= 50` S&P pts (`~0.2%` of spot), optionally paired with defined narrow range `R_{t-1} < 200` pts (`~0.8%`) or relative `NR4` (`Doji/NR4`).
     - **S&P 500 `1982–1988` Impact (`pdf pp. 120, 145, 147, 152`):**
       * `Doji` alone lifts S&P `Open - 80 / -160` short ORB from `49%/49%` to **`58% / 60%`** and `+80 / +160` long ORB from `55%/58%` to **`60% / 62%`**.
       * `Doji + NR4` (`pdf p. 120`) lifts S&P `Open + 160` to **`65%`**, `Open - 80` to **`63%`**, and `Open - 160` to **`67%`**!
     - **Trend-Alignment Application (`pdf pp. 151, 161`):** If post-Doji ORB aligns with intermediate trend -> enter systematically; if counter-trend -> wait for a pullback before entering; do NOT aggressively fade the open after a Doji.
  2. **5-Segment & 3-Segment Prior-Bar `(O_seg, C_seg)` Filter (`pdf pp. 237–251`):**
     - Divide Day `t-1`'s range `[Low_{t-1}, High_{t-1}]` into `5` equal quintiles (`1` = bottom, `5` = top) or `3` equal thirds (`1` = bottom, `2` = middle, `3` = top), recording `(O_seg, C_seg)`.
     - **General Mean-Reversion Law (`pdf p. 238`):** Closing in a **higher** segment than the open (`C_seg > O_seg`, especially `O/1 -> C/5` or `O/2 -> C/5`) creates short-term overbought pressure favoring next-day downside/fades; closing in a **lower** segment (`C_seg < O_seg`, e.g., `O/5 -> C/2` or `O/3 -> C/1`) favors next-day rallies.
     - Visually verified **S&P 500 Tri-Segment (`pdf p. 248`)**: when `O/3, C/3` (both open & close in top third), BOTH `Open+80` and `Open-80` tested as **Sales** (`S 49%` `W/L 1.41:1` and `S 61%` `W/L 1.87:1`, `$19,350` gross); when `O/1, C/1` (both in bottom third), BOTH tested as **Buys** (`B 74%` on `Open+80`, `B 58%` on `Open-80`)!
Timeframes it applies to: Daily bars conditioning next-day `SPY`/`MES` RTH `ORB` direction and sizing.
Inputs needed: Completed RTH daily `(Open, High, Low, Close)` bar `t-1` (plus `t-4..t-2` ranges for `Doji/NR4`).
Parameters the author leaves open:
  - Converting Crabel's fixed `50`-pt Doji and `200`-pt `R1` S&P cutoffs to modern scale ("not specified" -> [Suggestion: use Crabel's own scale-free `|C - O| <= 0.20 * (H - L)` for Doji and `NR4` or `R_{t-1} < 0.70 * ATR(10)` for narrow range]).
How the author says to confirm it: Compare `Doji` and `Doji/NR4` ORB win rates directly against the unconditioned `Control` table; use `3-Segment` (`9` states, higher sample size than `25`-state `5-Segment`) to dampen post-trend-day euphoria.
Author's claimed result, if any: S&P `1982–1988`: `Doji/NR4` lifts downside `-160` ORB from `49% -> 67%` and upside `+160` from `58% -> 65%` (`pdf p. 120`); S&P Tri-Segment `O/3, C/3` `Open-80` sells `61%` (`W/L 1.87:1`) while `O/1, C/1` `Open+80` buys `74%` (`pdf p. 248`) (author's gross historical results, unverified on 2022–2023).
How it could be measured: Test `Doji (<= 0.20*R)`, `Doji/NR4`, and the `9` Tri-Segment `(O_seg, C_seg)` states as L3 conditioning features on `2022` and `2023` `SPY`/`MES` RTH `ORB` returns.
Conflicts: Directly enriches Book #1 (`Method 3.1` `IBS = (C-L)/(H-L)`): `IBS` tracks only close position `C_seg`, whereas Crabel's Tri-Segment shows the **joint `(O_seg, C_seg)`** state matters (`O/3, C/3` top-third hold = bearish next-day ORB; `O/1, C/1` bottom-third hold = `74%` bullish next-day ORB!).
```

---

### Method 3.44 — Multi-Day `(+/-)` Close-Open Pattern Matrix, `5-of-6` Daily Bias Engine & Intraday Counter-Move "Balance" Symmetry

```text
Layer: 3 (cross-ref L1 frozen swing trend, L3 Method 3.41 range states, L4 setups)
Method name: `2–5` Day Close-Open Sign Patterns, `5-of-6` Unanimous Daily Bias Engine & Counter-Move "Balance" Trend-Health Gauge
Source: Crabel (1990), Ch. 5–9 (pdf pp. 47–69), Ch. 13–14 (pdf pp. 109–116), Ch. 26–28 "Integration & Daily Bias" (pdf pp. 203–235), & visually verified S&P tables (`pdf pp. 110, 114`)
What it claims to identify or do: Combines Crabel's three Market Primaries — **Direction** (sequence of prior daily closes + today's opening gap sign `+/-`), **Momentum** (yesterday's range state `NR7..WS7`), and **Price Action** (`ORB` direction) — into a unified pre-open **Daily Bias** vote, plus a scale-free intraday **Counter-Move Balance** detector for trend exhaustion.
Exact rule:
  1. **Close-to-Open Sign Encoding (`pdf pp. 47–48, 109, 113`):**
     - Represent prior closes relative to the day before as `+` (`C_i > C_{i-1}`) or `-` (`C_i < C_{i-1}`), and the rightmost sign as today's RTH open relative to yesterday's close (`O_t > C_{t-1}` = `+`, `O_t < C_{t-1}` = `-`).
     - Key empirical finding (`Ch. 6, pdf p. 53`): **Open-to-Close (`O/C`) biases are far stronger than Close-to-Close (`C/C`) biases** — directional edge decays rapidly when held across multiple nights; furthermore, markets have a natural short-term mean-reversion tendency against prior closes (`pdf p. 179`), so **ability to buck that bias signals strong underlying trend**.
     - Visually verified **S&P 3-Day ORB (`pdf p. 114`)**: `---` (two down closes + lower open) shows strong short continuation on `Open - 80` (`S 51%`, `W/L 2.54:1`, `+$43,225`) AND `Open + 80` also fades (`S 36%`, `W/L 3.35:1`, `+$22,799`); `+-+` (`Open+80 B 62%`, `W/L 1.64:1`, `+$38,525`) and `+--` (`Open+80 B 59%`, `W/L 1.31:1`, `+$34,600`) show strong long bias.
  2. **`5-of-6` Pre-Open Daily Bias Rule (`Ch. 26 & 28, pdf pp. 206–209, 230`):**
     - Prior to RTH open (without knowing today's open sign yet), check the historical sign-table lookup for:
       * (a) The two 5-day Open-to-Close patterns matching the last 4 closes + `{higher open, lower open}` (`2` votes), and
       * (b) The four 2-day (or 3-day) patterns × yesterday's range state `{NR7, NR4, NR, Control, WS, WS4, WS7}` × `{higher open, lower open}` × `{ORB up, ORB down}` (`4` votes).
     - **Daily Bias Trigger:** If **`>= 5 of 6`** cells (or all `4` of `4` in the 3-day Gold table, `pdf p. 230`) vote the **same direction** (all Buys or all Sales regardless of open/ORB direction), a strong **Daily Bias** exists!
  3. **Trend × Daily Bias 4-Quadrant Tactical Matrix (`Ch. 26, pdf pp. 206–208`):**
     - Define Trend via 1-day swing breakouts (or our frozen Layer 1 swing regime).
     - **Trend UP + Bias UP (or Trend DOWN + Bias DOWN):** Aggressive entry on/off the open (`ORB` / `ORBP` with trend); open should remain near session extreme.
     - **Trend UP + Bias DOWN:** Do NOT chase strength; **buy pullbacks into support** or into a recurring counter-move size.
     - **Trend DOWN + Bias UP:** **Sell rallies into resistance** or into a recurring counter-move size.
  4. **Measuring Counter-Moves ("Balance" Symmetry — `Ch. 26, pdf p. 208`):**
     - Measure the magnitude of successive counter-trend pullbacks on `1h` charts within an active trend (e.g., recurring pullbacks of size `delta_pullback`).
     - An intact trend maintains pullback magnitude `<= delta_pullback` (offering high-probability pullback entries with tight stops of `~0.5 * delta_pullback`).
     - **Change of Character (`CHoCH`):** Any counter-move noticeably exceeding the largest prior pullback in the trend (e.g., `> 1.5× delta_pullback`, illustrated as `> 12` ticks vs `7–8` ticks in Bonds) signals a **trend character change**.
Timeframes it applies to: Daily bars for `Daily Bias` lookup; `1h` (and `15m`) charts for Counter-Move Balance.
Inputs needed: Causal expanding historical lookup table of `2-day` / `3-day` sign × range-state O/C returns (fit strictly on pre-test years to avoid lookahead!), plus `1h` swing pullback amplitudes (directly computable from frozen Layer 1 swings!).
Parameters the author leaves open:
  - Minimum sample size per pattern cell to prevent overfitting when splitting `2^5 × 7` cells ("not specified" -> [Suggestion: restrict automated Daily Bias voting to compact `2-day` (`4` sign states) × `3` range buckets (`Contraction / Neutral / Expansion` = `12` cells) or `3-day` (`8` states) fit strictly causally on multi-year prior history (`2010–2021`) with shrinkage / `BH FDR` (`Method 9.4`) — do NOT fit `32`–`60` sparse 5-day cells on 1–2 years of data!]).
  - Exact multiplier over prior pullbacks triggering Counter-Move Balance `CHoCH` ("not specified" -> [Suggestion: `current_pullback > 1.25 * max(last 3 counter-swings)` or `> 1.5 * median(last 5 counter-swings)` on frozen L1 `15m`/`1h` swings]).
How the author says to confirm it: Check whether `Daily Bias` aligns with intermediate trend; treat `Daily Bias` as a pre-open regime filter rather than a blind mechanical trade on every cell (`pdf pp. 7, 206`).
Author's claimed result, if any: S&P `1982–1988` 3-day ORB (`pdf p. 114`): `+-+` `Open+80` wins `62%` (`W/L 1.64:1`, `+$38,525`), `---` `Open-80` wins `51%` (`W/L 2.54:1`, `+$43,225`) (author's gross in-sample result, unverified OOS).
How it could be measured: Fit the compact `2-day/3-day × {NR, Neutral, WS}` bias table causally on `2005–2021` `SPY`/`ES` data, then evaluate out-of-sample on `2022` and `2023` separately whether `>= 5/6` agreement + Trend alignment lifts intraday ORB Sharpe; separately measure Counter-Move Balance `CHoCH` precision on frozen L1 `1h` swings.
Conflicts: Directly echoes Weis (`Book #3`, `Method 3.18` `CHoCH` & `Method 3.21` `SOT`): Crabel's `1h` Counter-Move Balance is the exact price-only twin of Wyckoff's Change of Behavior, and his warning against `5-day` sparse cells echoes Sinclair's (`Book #8`, `B8.L9.1`) overfitting warning — keep the pattern table low-dimensional and strictly causal!
```
