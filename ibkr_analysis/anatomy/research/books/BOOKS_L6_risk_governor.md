# Layer 6: Risk Governor — Position Sizing & Rebalance Control (Book Extractions)

**Scope:** Computable position sizing, volatility targeting, leverage capping, turnover deadbands, and multi-signal risk combination rules.

---

### Method 6.1 — Volatility Targeting with Maximum Leverage Cap & Rebalance Threshold Band

```
Layer: 6 (cross-ref L1 volatility estimate)
Method name: Volatility Targeting with Cap L and Rebalance Deadband kappa
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 6, Section 6.5, p. 125 (fn. 14–16)
What it claims to identify or do: Keeps portfolio dollar risk constant across calm and volatile regimes by scaling position size inversely to current volatility, while using a rebalance deadband to prevent fee-churn.
Exact rule:
  1. Let sigma = current volatility estimate of the risky asset (book fn. 15 prefers forward-looking implied volatility such as VIX, or a realized/forecast volatility estimate; Layer 1 provides TOD-adjusted 60m realized vol).
  2. Let sigma_* = target volatility level.
  3. Target risky-asset weight:
     w = min(L, sigma_* / sigma)
     where L is a preset maximum leverage cap (fn. 16), and remaining capital (1 - w) sits in cash / risk-free asset.
  4. Anti-overtrading deadband: rebalance ONLY when the relative weight change exceeds a preset threshold kappa:
     |w_new - w_old| / w_old > kappa.
Timeframes it applies to: Daily / weekly / intraday sizing (book mentions periodic weekly/monthly or threshold-triggered rebalancing).
Inputs needed: Volatility estimate sigma (Layer 1 60m TOD-adjusted RV or Layer 0 daily VIX), target vol sigma_*, max leverage L.
Parameters the author leaves open: Target volatility sigma_*, max leverage cap L, deadband threshold kappa (not fixed numerically by book). [Suggestion: test kappa in {0.10, 0.20, 0.30}.]
How the author says to confirm it: Footnote 15 notes implied volatility is often preferred over historical volatility because it reacts faster to regime shifts.
Author's claimed result, if any: None stated numerically; cites Cooper (2010), Kirby & Ostdiek (2012), Perchet et al. (2014) (author's claim, unverified).
How it could be measured:
  - Apply to the exact same Layer 4/5 trade list with constant-notional sizing vs vol-targeted sizing (w = min(L, sigma_* / sigma)) across 2022 (high vol) and 2023 (low vol): measure change in max drawdown, worst-day loss, Sharpe ratio, and turnover.
Conflicts: None.
```

---

### Method 6.2 — Inverse-Volatility vs Inverse-Variance Risk Weighting (With Position Caps)

```
Layer: 6
Method name: Inverse-Volatility (1/sigma) & Inverse-Variance (1/sigma^2) Sizing with Weight Caps
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.1, p. 42; Chapter 4, Section 4.6, p. 91 (Eqs. 4.11–4.13); Chapter 10, Section 10.3–10.4, pp. 168–169
What it claims to identify or do: Prevents volatile assets or volatile strategies from dominating portfolio risk and approximates Sharpe-optimal sizing without estimating noisy off-diagonal correlations.
Exact rule:
  Given N active positions/strategies with expected signal strength E_i and historical volatility sigma_i:
  1. Naive signal weighting (overweights volatile assets because |E_i| scales with sigma_i):
     w_i = gamma_1 * E_i
  2. Inverse-volatility weighting (mitigates vol bias):
     w_i = gamma_2 * (E_i / sigma_i)
  3. Inverse-variance weighting (maximizes Sharpe under diagonal covariance C_ij = diag(sigma_i^2)):
     w_i = gamma_3 * (E_i / sigma_i^2)
  4. Apply hard upper bound cap w_i <= w_max (p. 91) and normalize sum(|w_i|) = 1 (or sum(w_i) = 1 for long-only).
Timeframes it applies to: Any timeframe / portfolio of setups (e.g., combining reversal + uptrend + downtrend strategies).
Inputs needed: Strategy/asset historical volatility sigma_i and expected return/signal E_i.
Parameters the author leaves open: Volatility lookback window, max weight cap w_max.
How the author says to confirm it: Section 3.18 fn. 28 (p. 60) warns that sample covariance matrices are singular or unstable out-of-sample unless T >> N, making diagonal inverse-variance (Eq. 4.13) or shrinkage/factor risk models safer in practice.
Author's claimed result, if any: Mathematical optimality result for diagonal covariance (p. 91).
How it could be measured:
  - When combining multiple playbook strategies (e.g., reversal, uptrend, downtrend), compare equal-weight vs inverse-vol (1/sigma) vs inverse-variance (1/sigma^2) on out-of-sample portfolio drawdown and Sharpe across 2022 and 2023.
Conflicts: None.
```

---

### Method 6.3 — Alpha Combo Orthogonalization (Combining Multiple Weak Signals)

```
Layer: 6 (cross-ref L9 / multi-strategy optimizer)
Method name: Regression-Residual Alpha Combo Weighting
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.20, pp. 64–65 (Eq. 3.95)
What it claims to identify or do: Combines multiple correlated strategies/signals by down-weighting redundant (co-moving) signals and sizing each strategy inversely to its volatility.
Exact rule:
  Given realized return series R_{is} for i = 1..N strategies over s = 1..(M+1) periods:
  1. Serially demean each strategy: X_{is} = R_{is} - mean_s(R_{is}).
  2. Compute sample variance sigma_i^2 = (1/M) * sum_s X_{is}^2; normalize Y_{is} = X_{is} / sigma_i.
  3. Keep first M columns of Y_{is}, cross-sectionally demean across strategies: Lambda_{is} = Y_{is} - (1/N)*sum_j Y_{js}, keep first M-1 columns.
  4. Normalize expected returns E_i (e.g., d-day moving average of R_{is}): E_tilde_i = E_i / sigma_i.
  5. Regress E_tilde_i on Lambda_{is} (no intercept, unit weights) to obtain residuals eps_tilde_i.
  6. Set strategy weights w_i = eta * eps_tilde_i / sigma_i, normalized so sum(|w_i|) = 1.
Timeframes it applies to: Daily strategy-level return series (book fn. 36).
Inputs needed: Historical daily realized return series of each individual strategy/setup.
Parameters the author leaves open: History length M, expected-return moving-average window d.
How the author says to confirm it: Book notes individual faint signals are often eaten by trading costs on their own; combining orthogonal signals raises net signal-to-cost ratio (p. 64).
Author's claimed result, if any: None stated numerically; cites Kakushadze & Yu (2017b, 2018).
How it could be measured:
  - Only applicable once >= 4 independent Layer 4 strategies exist; test out-of-sample Sharpe vs equal-weight combination in 2022–2023.
Conflicts: Requires N > M (more strategies than lookback periods) or regularization; for a small playbook (3–6 strategies), Method 6.2 (inverse-vol) is more stable.
```


---

### Method 6.4 — Minimum-Variance Two-Strategy Combiner

```
Layer: 6 (cross-ref L9 portfolio allocation across reversal + trend sleeves)
Method name: Closed-Form Minimum-Variance Two-Strategy Weighting
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 8, Section 8.4 ("Momentum and Carry Combo"), p. 147 (Eqs. 8.9–8.16)
What it claims to identify or do: Computes the exact capital allocation weights (w_1, w_2) between two distinct strategies (e.g., trend-following and mean-reversion/reversal) that minimize combined portfolio variance.
Exact rule:
  Given realized historical return series R_1(t) and R_2(t) of Strategy 1 and Strategy 2:
  1. Compute variances sigma_1^2 = Var(R_1), sigma_2^2 = Var(R_2), and correlation rho = Cor(R_1, R_2).
  2. Closed-form minimum-variance weights (summing to w_1 + w_2 = 1):
     w_1 = (sigma_2^2 - sigma_1 * sigma_2 * rho) / (sigma_1^2 + sigma_2^2 - 2 * sigma_1 * sigma_2 * rho)
     w_2 = (sigma_1^2 - sigma_1 * sigma_2 * rho) / (sigma_1^2 + sigma_2^2 - 2 * sigma_1 * sigma_2 * rho)
  3. [Suggestion: clip w_1, w_2 to [0, 1] so neither strategy receives a negative allocation if rho > sigma_min / sigma_max.]
Timeframes it applies to: Daily or weekly strategy-return series (portfolio allocation level).
Inputs needed: Historical out-of-sample return series R_1, R_2 of the two strategies.
Parameters the author leaves open: Estimation lookback window for sigma_1, sigma_2, rho, and rebalance frequency.
How the author says to confirm it: Works best when the two strategies have low or negative correlation rho (e.g., momentum + reversal/carry).
Author's claimed result, if any: Mathematical variance-minimization identity; cites Olszweski & Zhou (2013).
How it could be measured:
  - Once two independent playbook strategies (e.g., Reversal + Trend) are validated, compare Minimum-Variance weighting vs 50/50 equal weighting on out-of-sample volatility, max drawdown, and Sharpe across 2022–2023.
Conflicts: Ignores differences in expected returns (purely minimizes variance); if one strategy has much lower Sharpe than the other, variance minimization can over-allocate to the weaker low-vol strategy.
```



---

## Book #2: *A Complete Guide to Volume Price Analysis* — Anna Coulling (1st ed., 2013)

---

### Method 6.5 — 1% Financial Risk Rule & Higher-Timeframe Counter-Trend Risk Grading

```
Layer: 6 (cross-ref L1 multi-timeframe trend, L3 Method 3.15, L5 Method 5.5)
Method name: Dual Risk Governor (1% Financial Risk Cap + Higher-Timeframe Trend-Alignment Risk Grade)
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 4 (p. 78), Chapter 8 (p. 193), Chapter 9 (p. 214), Chapter 10 (p. 223), Chapter 11 (pp. 252, 255)
What it claims to identify or do: Separates account-level money management (fixed 1% per-trade loss budget) from qualitative trade-risk grading based on alignment with the slower benchmark timeframe's dominant trend and nearby VAP protection.
Exact rule:
  Coulling explicitly separates Risk into TWO distinct controls (p. 78):
  1. FINANCIAL RISK CAP (Money Management, p. 78):
     - Cap maximum dollar loss per trade to a fixed small fraction of account equity (book cites the classic "1% rule": Risk_dollars <= 0.01 * Equity).
     - Position size = floor( (0.01 * Equity) / |Entry_Price - Structural_Stop_Price| ), where Structural_Stop_Price comes from Layer 5 Method 5.5.
  2. TRADE RISK GRADING VIA SLOWER BENCHMARK TIMEFRAME (pp. 193, 223, 252, 255):
     Compare the proposed trade direction on the Primary trading TF (e.g., 15m) against the dominant trend on the Slow benchmark TF (e.g., 1h/4h, Method 3.15):
     - WITH-TREND ("Swimming with the tide", p. 255): Classified as LOWER RISK -> full normal allocation & normal trend-hold management (Methods 8.6–8.7).
     - COUNTER-TREND ("Swimming against the tide", pp. 193, 255): Classified as HIGHER RISK -> author explicitly warns it is STILL tradeable ONLY as a SHORT-DURATION hold (scalp / pullback to nearest congestion level, NOT a multi-hour trend hold).
       Numeric size-reduction factor and max hold time for counter-trend trades: not specified by author. [Suggestion: cut position size by 50% (0.5% risk) AND cap holding time / force exit at first opposing VAP/congestion zone when counter to the Slow TF.]
     - VAP BARRIER RISK CHECK (p. 214): Trades with a thick VAP support/resistance platform directly behind the entry (protecting the stop) are graded LOWER RISK than trades entered in thin VAP air or directly into an overhead heavy VAP wall.
Timeframes it applies to: Portfolio / per-trade risk control across any intraday or daily trading timeframe.
Inputs needed: Account equity, Layer 5 structural stop distance, Layer 1 / Method 3.15 Slow-TF trend state, Layer 2 VAP node proximity.
Parameters the author leaves open: Exact counter-trend position-size haircut, exact max hold duration for counter-trend trades, daily drawdown / max-open-trades kill-switch (not addressed in book).
How the author says to confirm it: Author notes financial risk is trivial to calculate mathematically ("1% rule", p. 78), whereas grading trade risk requires VPA + multi-TF + VAP context.
Author's claimed result, if any: None stated numerically (risk-management principle, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, split every Layer 4 setup trade into WITH-Slow-TF-Trend vs COUNTER-Slow-TF-Trend; measure win rate, payoff ratio, max adverse excursion, and optimal hold duration in each bucket to determine empirically whether counter-trend trades should be half-sized, scalp-capped, or vetoed outright.
Conflicts: Contrasts with Book #1 Method 6.1–6.2 (volatility-targeted continuous sizing `sigma_target / sigma_t`) by anchoring sizing directly to the trade's chart-defined stop distance (`Equity * 0.01 / stop_dist`). In live practice, Layer 6 can enforce `min(stop_based_size, vol_target_size)` as a dual cap.
```

---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 6.6 — Constant R-Multiple Position Sizing, Regime/Counter-Trend/Event Exposure Scaling & "Cash Is a Position" Abstention

```
Layer: 6 (cross-ref L3 Methods 3.23 & 3.25, L4 Methods 4.20–4.24, L5 Method 5.8)
Method name: Constant 1R Stop-Distance Sizing, Regime/Counter-Trend/Event Size Scaling & Cash-Abstention Governor
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 4 ("Working With Heightened Uncertainty", "In Uncertainty, Cash is a Position", pdf pp. 71–72), Part II Ch. 1 ("Extended Hours", pdf p. 100), Part II Ch. 5 (pdf pp. 191, 199, 203), Part II Ch. 7 ("Risk Management", pdf pp. 235, 239), Part II Ch. 8 (pdf p. 248), Appendix B ("Focus on the Trend", "Trend Alignment", "Multiple Timeframe Analysis Checklist", pdf pp. 348, 352, 365), Glossary ("R-Multiple", pdf p. 375)
What it claims to identify or do: Normalizes per-trade dollar risk via constant R-Multiple sizing (so tighter structural stops buy more units without raising risk), scales size down under counter-trend/extended/event/extended-hours risk, and forces 0% exposure (cash) during conflicting or choppy regimes.
Exact rule:
  1. CONSTANT 1R STOP-DISTANCE POSITION SIZING (Part II Ch. 5 pdf pp. 191, 203; Ch. 7 pdf p. 235; Ch. 8 pdf p. 248; Glossary pdf p. 375):
     - Define fixed dollar risk per trade R_dollars (e.g., R_dollars = f * Account_Equity; exact % f is NOT specified by author — Glossary gives an illustrative "$100 initial risk -> $250 gain = 2.5R", pdf p. 375).
     - Compute structural stop distance d_stop = |Entry_Price - Structural_Stop_Price| (Method 5.8).
     - Position size: Quantity = floor( R_dollars / (d_stop * Contract_Multiplier) ).
     - Key property emphasized throughout book: tighter stops (from tight Pinches, AVWAP Crosses, or Day-2 VWAP reclaims) automatically yield LARGER share/contract size for the EXACT same 1R dollar risk, magnifying profit potential without increasing downside risk!
  2. CONDITIONAL EXPOSURE SCALING MULTIPLIERS (pdf pp. 71–72, 100, 199, 239, 348, 352):
     - Scale UP (full 1.0x R-budget): clean multi-timeframe trend alignment (Primary + Intermediate + Short-term aligned) in a favorable trending environment (pdf pp. 71, 352).
     - Scale DOWN (reduced fraction of R-budget, exact multiplier NOT specified by author):
       (a) Counter-trend trades (e.g., short-term bounce inside a bear market) — also cut overnight exposure (pdf p. 348);
       (b) High-risk / extended breakouts (large prior move before trigger, pdf p. 239);
       (c) Heightened macro/event uncertainty (earnings season, upcoming FOMC meeting, pdf pp. 71–72, 199, 352);
       (d) Extended-hours trading (thin liquidity, pdf p. 100).
     [Suggestion: test f = 0.5%–1.0% of equity per trade (matching Book #2 Method 6.5 1% cap); apply multiplier m = 0.50 for counter-trend / extended-breakout / pre-FOMC sessions, and m = 0.00 (hard block) right across scheduled FOMC/CPI/earnings binary release minutes.]
  3. "CASH IS A POSITION" HARD ABSTENTION RULE (Part I Ch. 4 pdf p. 72; Part II Ch. 2 pdf pp. 125–126; Appendix A pdf p. 336; Appendix B pdf pp. 344, 353, 365):
     - Set exposure = 0 (stay in cash) whenever:
       (a) Price oscillates across a flat AVWAP or flat 50-DMA (Stage 1 / Stage 3 neutral chop);
       (b) Primary and Intermediate timeframes give conflicting trend signals;
       (c) No clear low-risk structural stop level exists.
Timeframes it applies to: All timeframes (intraday 0DTE through multi-week swings).
Inputs needed: Account equity, entry price, structural stop price, Layer 1/3 trend alignment state, macro/earnings calendar, extended-hours flag.
Parameters the author leaves open: Exact % of account equity for 1R, exact fractional size-reduction multipliers, daily loss limit, max trades/day, and loss-streak pause rules (NONE of daily loss limits, max trades/day, or consecutive-loss circuit breakers are specified in this book).
How the author says to confirm it: Compute Quantity strictly from structural stop distance before order submission; never size up to chase FOMO or recover a prior drawdown (personal anchoring bias warning, Part I Ch. 4 pdf p. 69).
Author's claimed result, if any: Notes losing trades in the book share one trait — small controlled losses (pdf p. 92); no empirical backtest (author's claim, unverified).
How it could be measured:
  - On identical Layer 4 trades in 2022 and 2023 SPY/ES separately, compare: (a) fixed notional sizing vs (b) Shannon's Constant-1R stop-distance sizing vs (c) Constant-1R + 0.5x scaling on conflicting/pre-FOMC/extended setups + 0x cash gate in Flat/Chop regimes — measuring Sharpe, Calmar, and worst-5-day drawdown.
Conflicts:
  - Closely aligns with Book #2 Method 6.5 (1% fixed risk cap + counter-trend risk reduction) and complements Book #1 Method 6.1–6.2 (`1/sigma` vol targeting): Shannon's `1 / d_stop` sizing uses local structural swing distance rather than rolling return standard deviation `sigma` — both should be benchmarked head-to-head on 2022–2023!
  - Gap: Like Books #2 and #3, Shannon omits quantitative daily drawdown stops, max-trades/day caps, and loss-streak governors (must be supplied from another risk-management source).
```

---

## Book #4: *Investing with Volume Analysis* — Buff Pelz Dormeier, CMT (1st Printing, FT Press, 2011)

*(Note: Source is the 353-page FT Press 1st-printing PDF, 305 body pages; `pdf p. = printed p. + 19`. All printed 1st-edition typesetting/equation bugs visually verified and explicitly flagged with safe `[Suggestion]` formulas.)*

---

### Method 6.7 — 4-Dimensional Dynamic Allocation, Conviction-Tiered Sizing & Uncorrelated Performance-Driver Fusion

```
Layer: 6 (cross-ref L4 Method 4.29, L8 Method 8.12)
Method name: 4-Dimensional Dynamic Allocation, Conviction-Tiered Position Caps & Multi-Driver Diversification
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 20 ("Dynamic Asset Allocation", pp. 248–251 [pdf pp. 267–270])
What it claims to identify or do: Controls concentration risk and strategy-slump drawdowns through percentage-of-capital position caps, conviction-based sizing tiers, and combining uncorrelated alpha drivers (trend-volume momentum + low-volume oversold mean-reversion).
Exact rule:
  1. PERCENTAGE-OF-CAPITAL POSITION SIZING & EQUAL-SPLIT RULE (pp. 248–249):
     - Always size every position as a fixed percentage of total capital (author cites **2%** standard max position size; if 10 equal-conviction setups qualify and budget only fits 5 at 2%, split across all 10 at **1%** each to trust the process rather than luck on any single trade, p. 248).
  2. CONVICTION-TIERED "SALARY CAP" PORTFOLIO BUDGET (citing Doug Sandler, pp. 249–250):
     Allocate total risk budget across 4 conviction tiers with strict per-position caps:
     - All-Stars (highest-conviction proven setups): 40% total budget @ 5% max per position (8 slots).
     - Starters (core holdings): 30% total budget @ 3% max per position (10 slots).
     - Rookies (new/unproven setups): 15% total budget @ 1.5% max per position (10 slots).
     - Disabled List (underperforming holdings): 15% total budget @ 1.5% max per position (10 slots).
     [Note for single-market intraday SPY/MES bot: map the conviction-tier concept directly to **Setup-Tier Risk Multipliers** — e.g., Tier-1 aligned A+ setups = 1.0x base risk, Tier-2 core setups = 0.6x, Tier-3 experimental/counter-trend setups = 0.3x!]
  3. FOUR-DIMENSIONAL DIVERSIFICATION — SPECIFICALLY DIMENSION #4: MULTIPLE UNCORRELATED PERFORMANCE DRIVERS (pp. 250–251):
     - Dimensions 1–3: Position allocation, Horizontal sector allocation (10 S&P sectors), Vertical market-cap allocation (mega to micro cap).
     - Dimension 4 (DIRECTLY APPLICABLE TO OUR SINGLE-INDEX BOT!): Combine **orthogonal performance drivers** inside the same portfolio so when one regime slumps, the other offsets it — author's concrete pair (p. 251):
       * Driver A (Momentum/Trend): strong relative strength confirmed by volume (`VARSITI` / `VPCI` + `TTI` uptrend);
       * Driver B (Mean-Reversion/Oversold): issues oversold on WEAK volume (selling exhaustion / V-bottom).
Timeframes it applies to: Portfolio-level / multi-strategy allocation across daily & intraday setups.
Inputs needed: Account equity, setup conviction grade, strategy P&L correlation matrix.
Parameters the author leaves open: Exact intraday daily loss limit, max trades/day, loss-streak stop, and exact formula for Dormeier's proprietary `VARSITI` indicator (named on p. 251 without formula).
How the author says to confirm it: Monitor portfolio correlation across performance drivers; never concentrate oversized capital in a single trade/signal.
Author's claimed result, if any: Cites Markowitz portfolio theory and Paul Gire's "Missing the 10–40 Best & Worst Days" table (1984–1998: missing both worst and best 10–40 days raised annual return from `17.89%` to `20.31%–20.87%`, Fig. 20.2 pp. 244–245) to motivate active risk management over passive buy-and-hold (author's/cited claims, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, combine Driver A (Trending `VPCI`/`AVWAP` momentum setups) with Driver B (Low-volume oversold / `VPCI` V-bottom setups) via Book #1 Method 6.4 (Min-Variance 2-Strategy Combiner) and test whether combined Sharpe and max drawdown beat either driver standalone!
Conflicts:
  - Complements Book #1 Method 6.3–6.4 (Alpha orthogonalization & Min-Variance combiner) and Book #5 Method 6.6 (constant 1R sizing).
  - Like Books #2, #3, and #5, Dormeier omits explicit intraday **daily loss limits, max trades/day, and loss-streak circuit breakers**.
```



---

## Source #6: *Layer 6 Quantitative Risk-Governor Literature Synthesis* (Kelly / Thorp / Baker–McHale / Busseti–Ryu–Boyd / Vince / Balsara / Kaminski–Lo / Carver / Tharp / López de Prado / Easley–O'Hara / Black–Perold / Grossman–Zhou / Kritzman / Rockafellar–Uryasev)

*(Note: Compiled from primary quantitative finance books and peer-reviewed papers to close the session-level circuit-breaker, drawdown-throttling, Risk-of-Ruin, and correlated-exposure gaps left open by Books #1–#5. All mathematical formulas independently verified; all errata and expectancy-degrading failure modes explicitly flagged.)*

---

### Method 6.8 — Continuous & Discrete Fractional Kelly Sizing Cap

```
Layer: 6 (cross-ref L6 Methods 6.1, 6.5, 6.6, 6.9)
Method name: Continuous & Discrete Fractional Kelly Position-Size Ceiling
Source: John L. Kelly Jr., Bell System Technical Journal (1956); Edward O. Thorp, "The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market" (1997/2006); Leonard C. MacLean, Edward O. Thorp & William T. Ziemba, The Kelly Capital Growth Investment Criterion (2010); Ernest P. Chan, Quantitative Trading (2009/2021), Ch. 6; Robert Carver, Systematic Trading (2015) & Leveraged Trading (2019)
What it claims to identify or do: Establishes the theoretical upper bound on per-trade risk fraction or portfolio leverage that maximizes long-run compound growth while bounding infinite-horizon drawdown probability via a fractional multiplier c.
Exact rule:
  1. Discrete Trade-Level Kelly Fraction:
     Given win probability p, loss probability q = 1 - p, and reward-to-risk ratio b = AvgWin / AvgLoss (when risking 1R per trade):
       f* = (p * b - q) / b = p - q / b
     (Partial-loss/gain form with fractional gain g and fractional loss l: f* = p / l - q / g.)
     If p * b <= q, set f* = 0 (do NOT trade).
  2. Continuous Return-Stream Kelly Leverage:
     Given annualized expected return mu, risk-free rate r, volatility sigma, and Sharpe ratio SR = (mu - r) / sigma:
       f* = (mu - r) / sigma^2 = SR / sigma
     Maximum continuous log growth rate: g_inf(f*) = r + 0.5 * SR^2.
     Carver Volatility-Target Equivalence: Full Kelly sets annualized volatility target sigma_target* = SR; Half-Kelly sets sigma_target = 0.5 * SR.
  3. Fractional Kelly Cap c in (0, 1]:
     Set f_cap = c * f*.
     - Fraction of full-Kelly excess geometric growth retained: 2*c - c^2
       (Half-Kelly c = 0.50 retains 75.0%; Quarter-Kelly c = 0.25 retains 43.75% — NOT 75%, correcting a common secondary-blog misstatement).
     - Continuous-lognormal infinite-horizon drawdown bound for any drawdown D in (0, 1):
       P(max_drawdown >= D) = (1 - D)^(2/c - 1)
       (e.g., for D = 0.20: Full Kelly c=1 -> 80.0%; Half-Kelly c=0.5 -> 51.2%; Quarter-Kelly c=0.25 -> 21.0%).
Timeframes it applies to: Trade-level (discrete R-multiples) or daily portfolio equity curve (continuous leverage).
Inputs needed: Out-of-sample / walk-forward win rate p, payoff ratio b (or daily return mu, sigma, r), current equity.
Parameters the author leaves open: Fractional multiplier c (practitioner guidance: 0.30–0.50 for repeatable liquid index strategies, 0.10–0.25 for uncertain edges); rolling estimation window W (Chan recommends longest window consistent with current regime, e.g., 500 trading days or >= 100 completed trades); hard per-trade cap (e.g., 1%–2% regardless of f_cap).
How the author says to confirm it: Always apply fractional Kelly (c <= 0.50) to walk-forward out-of-sample metrics rather than in-sample backtest Sharpe.
Author's claimed result, if any: Mathematical optimality for asymptotic log-wealth growth under exact known return distribution (Kelly 1956; Thorp 2006).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, compare CAGR, Sharpe, CDaR_95, Ulcer Index, and max drawdown across c in {0.15, 0.25, 0.50} vs static 1% risk cap (Method 6.5/6.6); specifically test whether rolling f* recalibration over-leverages entering Q1 2022 after low-vol 2021.
Conflicts: Overbetting past 2 * f* drives expected excess geometric growth to zero (at 2 * f*) and strictly negative (> 2 * f*); continuous Kelly also ignores discrete overnight/intraday price gaps and margin calls.
```

---

### Method 6.9 — Parameter-Uncertainty Kelly Shrinkage (Baker–McHale) & Risk-Constrained Kelly (Busseti–Ryu–Boyd)

```
Layer: 6 (cross-ref L6 Methods 6.8, 6.10, 6.11)
Method name: Baker–McHale Epistemic Kelly Shrinkage & Busseti–Ryu–Boyd Convex Risk-Constrained Kelly (RCK)
Source: Rose D. Baker & Ian G. McHale, "Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion," Decision Analysis, Vol. 10(3), pp. 189–199 (2013); Enzo Busseti, Ernest K. Ryu & Stephen P. Boyd, "Risk-Constrained Kelly Gambling," Journal of Investing, Vol. 25, pp. 118–134 (2016)
What it claims to identify or do: Automatically shrinks plug-in Kelly sizing for finite-sample edge estimation error (Baker–McHale) and enforces an exact probabilistic drawdown floor directly over empirical trade R-multiples (RCK).
Exact rule:
  1. Baker–McHale Parameter-Uncertainty Shrinkage (2013):
     Given estimated per-trade edge edge_hat (e.g., p - q in binary payoffs or mean R-multiple) and its sampling variance sigma_est^2 (e.g., sigma_p^2 = p_hat * (1 - p_hat) / N_trades):
       alpha_BM = edge_hat^2 / (edge_hat^2 + sigma_est^2)
       f_BM = alpha_BM * f*
     Small live/walk-forward samples (large sigma_est^2) automatically shrink sizing toward zero; as N_trades -> inf, alpha_BM -> 1.
  2. Busseti–Ryu–Boyd Risk-Constrained Kelly (RCK, 2016):
     Specify target minimum wealth floor alpha in (0, 1) (e.g., alpha = 0.80 -> 20% max drawdown) and maximum breach probability beta in (0, 1) (e.g., beta = 0.05 -> 5% max breach chance), enforcing P(W_min < alpha) < beta:
     - Step A: Compute risk-aversion exponent:
         lambda = ln(beta) / ln(alpha)    [Example: alpha = 0.80, beta = 0.05 -> lambda = 13.4251]
     - Step B: Over K empirical historical trade R-multiples R_j with probabilities pi_j (e.g., 1/K), solve convex program:
         maximize_{f >= 0}  sum_{j=1}^K pi_j * ln(1 + f * R_j)
         subject to         sum_{j=1}^K pi_j * (1 + f * R_j)^(-lambda) <= 1
       (Log-sum-exp form: ln( sum_j pi_j * exp(-lambda * ln(1 + f * R_j)) ) <= 0.)
     - Binary R-multiple special case (win rate p, payoff b): check if unconstrained f* = (p*b - (1 - p))/b satisfies
         p * (1 + b * f)^(-lambda) + (1 - p) * (1 - f)^(-lambda) <= 1;
       if violated, find unique root f_RCK in (0, f*) via bisection.
       (Verified numeric example: p = 0.55, b = 1.5, alpha = 0.80, beta = 0.05 -> Full Kelly f* = 25.0%, RCK caps f_RCK = 3.44% = 13.8% of Full Kelly.)
Timeframes it applies to: Expanding walk-forward trade-level R-multiple series.
Inputs needed: Historical walk-forward trade R-multiples R_j, trade count N_trades, target (alpha, beta).
Parameters the author leaves open: Estimation window N_trades; drawdown floor alpha in [0.70, 0.90]; breach probability beta in [0.01, 0.10].
How the author says to confirm it: Convexity guarantees a unique global optimum; verify empirical R_j includes realistic slippage/tail losses worse than -1.0R.
Author's claimed result, if any: Busseti et al. (2016) prove mathematically that E[(1 + f*R)^(-lambda)] <= 1 guarantees P(W_min < alpha) < alpha^lambda = beta simultaneously across all alpha in (0, 1) under stationary IID R_j.
How it could be measured:
  - Calibrate RCK on expanding walk-forward empirical trade R-multiples (alpha = 0.85, beta = 0.05) and benchmark against static fractional Kelly (c = 0.25, 0.50) on 2022–2023 SPY/ES separately on terminal wealth at equal realized CDaR_95.
Conflicts: Assumes stationarity of R_j; if backtests truncate stop-outs cleanly at -1.0R while live ES flash spikes fill at -2.5R, empirical RCK over-allocates. Also note Euan Sinclair's skewness caveat: under negative skew, even half-estimated Kelly can carry ~25% overbetting probability.
```

---

### Method 6.10 — Empirical Optimal f & Drawdown-Bounded Secure f

```
Layer: 6 (cross-ref L6 Methods 6.8, 6.9, 6.11)
Method name: Vince Empirical Optimal f & Zamansky–Stendahl Drawdown-Bounded Secure f
Source: Ralph Vince, Portfolio Management Formulas (1990) & The Mathematics of Money Management (1992); Leo Zamansky & David Stendahl, Technical Analysis of STOCKS & COMMODITIES (1998)
What it claims to identify or do: Solves for the empirically growth-maximizing risk fraction directly from historical trade P&Ls (Optimal f) and constrains it to keep historical maximum drawdown below an explicit ceiling D_max (Secure f).
Exact rule:
  Given n historical single-unit trades Trade_1, ..., Trade_n with WorstLoss = min_i(Trade_i) < 0:
  1. For any candidate fraction f in (0, 1], compute Holding Period Return (HPR) and Terminal Wealth Relative (TWR):
       HPR_i(f) = 1 + f * (Trade_i / |WorstLoss|)
       TWR(f)   = prod_{i=1}^n HPR_i(f)
  2. Optimal f (Vince 1990):
       f* = argmax_{f in (0, 1]} TWR(f)
  3. Secure f (Zamansky & Stendahl 1998):
       f_secure = argmax_{f in (0, 1]} TWR(f)   subject to   MaxDD(f) <= D_max
     (By construction, f_secure <= f*.)
  4. Convert to contracts/shares given current equity E_t and tail-shock buffer kappa_loss >= 1.0 ([Suggestion: kappa_loss >= 1.5]):
       Contracts = floor( (f_secure * E_t) / (kappa_loss * |WorstLoss|) )
Timeframes it applies to: Trade-level historical P&L calibration (re-estimated periodically walk-forward).
Inputs needed: Historical single-contract/unit trade P&L stream Trade_1..Trade_n, current equity E_t.
Parameters the author leaves open: Trade history window n; maximum drawdown ceiling D_max (e.g., 10%–20%); tail-shock buffer kappa_loss ([Suggestion: >= 1.5]).
How the author says to confirm it: NEVER use single-path historical trade order alone — calibrate f_secure so the 95th percentile of MaxDD(f) across >= 1,000 Politis–Romano stationary bootstrap resamples stays <= D_max.
Author's claimed result, if any: Maximizes historical geometric growth subject to drawdown constraint; practitioner case studies document unconstrained Optimal f routinely producing > 70% drawdowns in leveraged futures.
How it could be measured:
  - Compare bootstrap-calibrated Secure f (95th-pct bootstrap MaxDD <= 15%) head-to-head against Method 6.9 (RCK) on 2022–2023 SPY/ES Martin Ratio (UPI) and CDaR_95.
Conflicts: Extreme tail fragility — if any single live ES loss exceeds |WorstLoss| / f*, Optimal f wipes account equity to zero! Secure f is also path-order dependent unless paired with block bootstrapping.
```

---

### Method 6.11 — Exact Unequal-Payoff Risk-of-Ruin Cap (with Verified Formula Erratum)

```
Layer: 6 (cross-ref L6 Methods 6.8–6.10)
Method name: Exact Balsara Polynomial & Continuous Diffusion Risk-of-Ruin Pre-Trade Stress Gate
Source: Nauzer J. Balsara, Money Management Strategies for Futures Traders (1992); Ralph Vince, The Mathematics of Money Management (1992)
What it claims to identify or do: Computes the exact probability of breaching a practical drawdown ruin boundary D_ruin under unequal win/loss payoff ratios (b != 1) and inverts it to cap per-trade risk.
Exact rule:
  CRITICAL ERRATUM FLAGGED: Do NOT use the widespread retail shortcut RoR_bad = ((1 - E)/(1 + E))^U with E = p*b - q when b != 1! That shortcut is valid ONLY for b = 1; for b > 1 it understates true ruin probability by 5.6x (at p=0.45, b=1.5) to 67x (at p=0.40, b=2.0) and breaks down completely (<= 0 or undefined) whenever E >= 1.0R.
  1. Capital Units to Practical Ruin Boundary D_ruin in (0, 1) (e.g., 20%–30% drawdown termination line):
       U = floor( (D_ruin * E_0) / R_$ )
  2. Exact Balsara Characteristic-Polynomial Root (for integer payoff ratio b = AvgWin / AvgLoss >= 1, win rate p, loss rate q = 1 - p):
     - If p * b <= q: set RoR = 1.0.
     - Otherwise solve for the unique root x in (0, 1) via Brent's method:
         p * x^(b + 1) - x + q = 0
         RoR_exact = x^U
       (At b = 1, reduces identically to (q / p)^U.)
  3. Continuous Brownian Diffusion Approximation (for non-integer b or empirical R-multiples with mean mu_R > 0 and variance sigma_R^2 = Var(R_i)):
       RoR_diff = exp( -2 * mu_R * U / sigma_R^2 )
  4. Inverted Per-Trade Risk Ceiling (enforcing RoR <= RoR_max; institutional standard <= 1%, professional <= 5%):
       U_min = -(sigma_R^2 / (2 * mu_R)) * ln(RoR_max)
       R_$   <= (D_ruin * E_0) / U_min
Timeframes it applies to: Pre-deployment & periodic walk-forward stress gate (NOT an active intraday switch).
Inputs needed: Walk-forward trade R-multiple mean mu_R & variance sigma_R^2 (or p, b), ruin threshold D_ruin, max ruin probability RoR_max.
Parameters the author leaves open: Practical ruin threshold D_ruin (15%–25% typical); target ceiling RoR_max (1% institutional); stress haircut (e.g., p_hat - 0.05 or mu_R - 1 SE) to test sensitivity cliffs.
How the author says to confirm it: Verify chosen 1R % keeps RoR_diff <= 1% even after subtracting 1 standard error from walk-forward mu_R.
Author's claimed result, if any: Exact mathematical boundary solution under fixed-dollar IID trades (Balsara 1992).
How it could be measured:
  - Compute RoR_diff on 2022 and 2023 walk-forward trade R-distributions separately (with -1 SE edge stress) and confirm chosen 1R sizing passes RoR_diff <= 1% before live/paper deployment.
Conflicts: Assumes fixed-dollar risk and IID outcomes — under fixed-fractional sizing it overstates total zero-equity bankruptcy while ignoring drawdown duration; under positively autocorrelated loss clusters, finite-horizon breaches occur more frequently than IID formulas predict.
```

---

### Method 6.12 — Mark-to-Market Daily Loss Limit (DLL) & Kaminski–Lo Stopping-Premium Gate

```
Layer: 6 (cross-ref L6 Methods 6.13–6.14, L8 stop management)
Method name: Dual-Anchored Mark-to-Market Daily Loss Limit (DLL) & Kaminski–Lo Stopping-Premium Audit
Source: Kathryn M. Kaminski & Andrew W. Lo, "When Do Stop-Loss Rules Stop Losses?," Journal of Financial Markets, Vol. 18(C), pp. 234–254 (2014); Andrew W. Lo & Alexander Remorov, Journal of Financial Markets, Vol. 34, pp. 1–15 (2017); U.S. SEC Exchange Act Rule 15c3-5 (17 CFR 240.15c3-5, 2010); Robert Carver, Systematic Trading (2015)
What it claims to identify or do: Caps worst-case single-session loss (including unrealized floating P&L) and provides an exact econometric criterion to prove whether halting intraday trading actually improves or destroys expected return.
Exact rule:
  1. Real-Time Mark-to-Market Intraday P&L (evaluated every 1-minute bar t — omitting floating P&L is a documented operational failure):
       PnL_MTM(t) = RealizedPnL_day(t) + sum_{i in open} UnrealizedPnL_i(t)
  2. Dual-Anchored Session Halt Trigger (set s_tau = 0 for all remaining bars tau > t of the session):
       Halt if  PnL_MTM(t) <= -min( L_R * R_$,  k_sigma * E_t * sigma_target / 16 )
     where L_R is the R-multiple daily cap (commonly 2R–4R; SEC 15c3-5 catastrophic bug cap: 4R–5R), and E_t * sigma_target / sqrt(256) = E_t * sigma_target / 16 is Carver's daily cash risk target (k_sigma in [2.0, 3.0]).
     Reset s = 1 at the next RTH open.
  3. Kaminski–Lo Stopping-Premium Criterion (Definition 2 & Prop. 1, 2014):
     For any binary stopping rule s_t in {0, 1} shifting to cash r_f with stop-out probability p_o = P(s_t = 0):
       Delta_mu = p_o * (r_f - E[r_t | s_t = 0])
     - The rule increases expected return IFF E[r_t | s_t = 0] < r_f.
     - Under IID / random-walk returns (r_t = mu + eps_t, risk premium pi = mu - r_f > 0):
       Delta_mu = -p_o * pi < 0   (STRICTLY reduces expected return!).
     - Under AR(1) returns, positive stopping premium requires positive serial correlation rho > 0 exceeding a threshold that rises with strategy Sharpe ratio.
Timeframes it applies to: Intraday RTH session (1m mark-to-market monitoring).
Inputs needed: Real-time realized + unrealized intraday P&L, 1R dollar budget R_$, account equity E_t, daily vol target.
Parameters the author leaves open: L_R in {2.0, 2.5, 3.0, 4.0, 5.0}; k_sigma in [2.0, 3.5]; Soft Halt (block new entries only) vs Hard Flatten (liquidate open positions immediately). (Note: NO peer-reviewed study derives a universal optimal integer for L_R.)
How the author says to confirm it: Audit blocked trades directly via Kaminski–Lo stopping premium; keep a tight DLL (2R–3R) ONLY if E[R_blocked] < 0, otherwise widen L_R to a pure catastrophic/runaway-bug safety limit (4R–5R / 3*sigma_daily).
Author's claimed result, if any: Mathematical theorem (Kaminski & Lo 2014); SEC Rule 15c3-5 operational mandate (preventing Knight Capital-style ~$440M/45m execution bugs).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, log every trade blocked by candidate L_R in {2, 3, 4, 5} and compute realized mean R_blocked split across Morning (09:30–11:30 ET), Midday (11:30–14:00 ET), and Afternoon (14:00–16:00 ET).
Conflicts: DOCUMENTED SPY/ES AFTERNOON-RECOVERY HAZARD — Gao, Han, Li & Zhou (JFE 2018) proved opening 30m SPY returns positively predict closing 30m momentum (strongest on high-vol/macro days), and late-day liquidity drives sharp EOD reversals; a tight morning -2R DLL can systematically cut off the session's highest-expectancy window. Behavioral loss-chasing justifications (Coval & Shumway 2005; Locke & Mann 2005) apply to human revenge trading, NOT deterministic bots.
```

---

### Method 6.13 — Cost-Budgeted Max Trades/Day, Order-Rate Kill-Switch, Signal Discretization & Position Buffer

```
Layer: 6 (cross-ref L7 execution costs, L6 Method 6.12)
Method name: Transaction-Cost Turnover Cap, SEC 15c3-5 Rate Limiter, AFML Signal Discretization & Carver Position Buffer
Source: Fernando Chague, Rodrigo De-Losso & Bruno Giovannetti, "Day Trading for a Living?," FGV EESP / SSRN (2020); Marcos López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 10.5 (Snippet 10.3); Robert Carver, Systematic Trading (2015) & Advanced Futures Trading Strategies (2023); SEC Rule 15c3-5
What it claims to identify or do: Prevents fee/slippage bleed and runaway execution loops without crude over-throttling by capping daily trade count via a cost-drag budget, discretizing continuous conviction signals, and buffering tiny rebalances.
Exact rule:
  1. Cost-Budgeted Max Trades per Day & Order-Rate Kill-Switch (Carver 2015/2023; SEC Rule 15c3-5):
     - Enforce Carver's transaction-cost ceiling: keep annual friction <= 0.13 Sharpe units/year and single-trade cost <= 0.01 SR per trade (computing all-in round-trip friction c_RT: ES ~$1.40/side fee + >= 1 tick $12.50 spread/slippage; MES $1.25/tick; SPY Rule 605 Effective Spread, Method 7.4).
     - Cap daily count N_day <= N_max (selected empirically where marginal net expectancy turns negative).
     - Hard SEC 15c3-5 infrastructure guard: cap max orders per minute <= R_min (e.g., 2–3 orders/min) and reject duplicate orders within a cooldown window.
  2. Signal Discretization (López de Prado, AFML Sec. 10.5, Snippet 10.3):
     Given continuous conviction/net sizing m_t in [-1, 1] and step size d in (0, 1] (e.g., 0.20 or 0.25):
       m_tilde_t = clip( round(m_t / d) * d, -1.0, +1.0 )
  3. Carver Position Buffer (Carver 2015):
     With default buffer b = 0.10 (10% of average position size N_bar), transmit a rebalance order ONLY if:
       |N_tilde_t - N_{t-1}| > b * N_bar
Timeframes it applies to: Intraday real-time order generation & portfolio rebalancing.
Inputs needed: Intra-session trade counter, order-submission timestamps, all-in round-trip cost c_RT, continuous target sizing m_t.
Parameters the author leaves open: Daily trade cap N_max in {3, 5, 8, inf}; max orders/minute R_min (2–3); discretization step d in {0.10, 0.20, 0.25}; position buffer b in [0.05, 0.15].
How the author says to confirm it: Empirically verify marginal net R-multiple by intra-session trade sequence number (n = 1, 2, 3, ..., 10+); apply N_max only where net expectancy turns negative.
Author's claimed result, if any: Chague et al. (2020) documented 97% of persistent retail mini-index futures day traders (1,551 traders > 300 days) lost money net of fees; Carver documents coarse binary thresholding costs ~20% Sharpe vs continuous scaling + 10% buffer (cited claims, unverified on our bot).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, plot net R-multiple expectancy by intra-session trade index n = 1..10+ and test discretization d in {0.10, 0.20, 0.25} + buffer b = 10% on total fee drag and net Sharpe.
Conflicts: Hard small N_max (e.g., N_max = 3) creates PRIORITY INVERSION — three marginal morning entries during noisy 09:30–10:30 chop exhaust the quota and block an A+ afternoon breakout. Prefer conviction gating + cost-aware discretization over tight hard N_max unless sequence-decay is empirically confirmed.
```

---

### Method 6.14 — Consecutive-Loss Cool-Off, Order-Flow Toxicity (VPIN) & Exchange Circuit-Breaker Alignment

```
Layer: 6 (cross-ref L0 clock/halts, L3 volatility/volume, L6 Method 6.12)
Method name: Consecutive-Loss Streak Cool-Off, VPIN Order-Flow Toxicity Gate & CME/NYSE Rule 7.12 Halt Sync
Source: Joshua D. Coval & Tyler Shumway, Journal of Finance, Vol. 60(1), pp. 1–34 (2005); Peter R. Locke & Steven C. Mann, JFE, Vol. 76(2), pp. 401–444 (2005); David Easley, Marcos M. López de Prado & Maureen O'Hara, "Flow Toxicity and Liquidity in a High-Frequency World," Review of Financial Studies, Vol. 25(5), pp. 1457–1493 (2012); CME Group Rulebook & NYSE Rule 7.12
What it claims to identify or do: Pauses or down-sizes trading during clustered losing streaks, detects acute informed order-flow toxicity (VPIN) for mean-reversion protection, and hard-syncs execution with official S&P 500 / CME Globex circuit breakers.
Exact rule:
  1. Consecutive-Loss Streak Cool-Off:
     Track intra-session consecutive losing trade count k_streak(t). (Baseline IID sanity check: at win rate p = 0.45, 3 straight losses happen 16.6% of the time naturally.)
     When k_streak(t) >= K_cool (e.g., 2 or 3):
       - Either enforce a time pause Delta_t_cool (30–60 minutes), OR
       - Multiply subsequent session position size by theta_cool = 0.5 until a winning trade occurs or next RTH open.
  2. Volume-Synchronized Probability of Informed Trading (VPIN — Easley, López de Prado & O'Hara 2012):
     - Partition 1m SPY/ES tape into equal-volume buckets of size V (canonical V = ADV / 50).
     - Split each bar's volume into buy/sell via Bulk Volume Classification (BVC) using standard normal CDF Phi:
         V_tau^B = V_tau * Phi(Delta_P_tau / sigma_{Delta P}),   V_tau^S = V_tau - V_tau^B
     - Compute rolling VPIN over the last n completed buckets (canonical n = 50):
         VPIN_t = (1 / (n * V)) * sum_{tau = t - n + 1}^{t} |V_tau^S - V_tau^B|
     - Pause MEAN-REVERSION / passive liquidity-providing entries when expanding empirical percentile CDF(VPIN_t) > q_toxic (e.g., 0.90–0.95).
  3. Exchange Circuit-Breaker & Velocity-Logic Alignment (CME / NYSE Rule 7.12 — MANDATORY LIVE GUARD):
     Automatically suspend order submission upon S&P 500 market-wide halts:
       - RTH downside halts (prior to 14:25 CT): -7% (Level 1, 10m halt), -13% (Level 2, 10m halt), -20% (Level 3, day close).
       - ETH overnight (17:00–08:30 CT): +/- 7% hard price limits & +/- 3.5% 60-min Dynamic Circuit Breakers (2m halt), plus CME Globex Price Banding & Velocity Logic pauses.
Timeframes it applies to: Intraday real-time (1m bars / volume buckets).
Inputs needed: Intra-session trade outcomes, 1m SPY/ES OHLCV, prior close & exchange halt feed.
Parameters the author leaves open: K_cool in {2, 3}; timeout Delta_t_cool in {15, 30, 60} min or theta_cool in {0.0, 0.5}; VPIN bucket size V, count n, and quantile q_toxic.
How the author says to confirm it: Control VPIN strictly against ex-ante realized volatility (e.g., 15m realized vol) to verify incremental predictive lift before enabling.
Author's claimed result, if any: Easley et al. (2012) reported VPIN hit historical extremes ~1 hour prior to the May 6, 2010 Flash Crash; however, Andersen & Bondarenko and JBF (2018) found VPIN's predictive power largely vanishes once controlling for ex-ante realized volatility (contested claim).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, compute E[R_t | k_streak = 0, 1, 2, 3+] AND test CDF(VPIN_t) > 0.90 incrementally on top of Layer 1 TOD-adjusted realized volatility, stratified separately for mean-reversion vs breakout/trend setups.
Conflicts: DIRECTIONAL BLINDNESS OF VPIN — because VPIN uses |V^S - V^B|, aggressive institutional breakout buying triggers the exact same "toxic" spike as a crash, blinding trend-following bots right at ignition (apply VPIN ONLY to mean-reversion/passive bots, if it beats realized vol!). Likewise, K_cool = 2 harms breakout strategies that often take two small probe losses before catching a +4R move on attempt #3.
```

---

### Method 6.15 — CPPI, Grossman–Zhou Optimal Drawdown Control & Chan Sub-Account Scaling

```
Layer: 6 (cross-ref L6 Methods 6.8, 6.16, 6.17)
Method name: CPPI / Grossman–Zhou Continuous Drawdown Throttle & Chan Sub-Account Equivalence
Source: Fischer Black & André F. Perold, "Theory of Constant Proportion Portfolio Insurance," JEDC, Vol. 16, pp. 403–426 (1992); Sanford J. Grossman & Zhongquan Zhou, "Optimal Investment Strategies for Controlling Drawdowns," Mathematical Finance, Vol. 3(3), pp. 241–276 (1993); Ernest P. Chan, "How Do You Limit Drawdown Using Kelly?" (2010) & Quantitative Trading Ch. 6
What it claims to identify or do: Dynamically shrinks position size toward zero as equity approaches a hard relative drawdown floor D_max from its high-water mark, bounding peak-to-trough losses in clustered crisis regimes.
Exact rule:
  1. Running High-Water Mark & Drawdown:
       M_t = max_{tau <= t} V_tau
       D_t = (M_t - V_t) / M_t
     Set protected floor fraction f = 1 - D_max (e.g., D_max = 0.15 -> f = 0.85):
       - Grossman–Zhou / TIPP ratcheting floor: F_t = f * M_t
       - Classic CPPI fixed floor: F_t = f * V_0 * (1 + r_f)^t
  2. Cushion & Size Multiplier (setting m = 1 / D_max so w = 1.0 at equity highs D_t = 0):
       C_t = max(0, V_t - F_t)
       w_GZ(t) = clip( m * (C_t / V_t),  w_min,  1.0 )
               = clip( m * (1 - D_t - f) / (1 - D_t),  w_min,  1.0 )   [for ratcheting floor F_t = f * M_t]
     (Chan Sub-Account Equivalence: trading fraction D_max of capital in a Kelly-leveraged sub-account K while holding (1 - D_max) in cash is mathematically identical to fixed-floor CPPI with m = K and floor (1 - D_max)*V_0.)
  3. Discrete-Time Gap-Risk Bound (MANDATORY CHECK):
     Under discrete rebalancing, the floor is breached if any single period's loss exceeds 1 / m (m * Delta_L_t <= -1).
     Enforce m < 1 / MaxSingleDayShock (e.g., keep m well below 10 for a worst-case -10% daily shock).
Timeframes it applies to: End-of-day equity update (NEVER tick-by-tick intraday rebalancing).
Inputs needed: Daily equity series V_t, high-water mark M_t, floor fraction f, multiplier m, recovery floor w_min.
Parameters the author leaves open: Floor f in [0.80, 0.90]; multiplier m in [3.33, 6.67] (avoid m >= 10 under discrete rebalancing); non-zero minimum exposure floor w_min in [0.10, 0.25] to prevent permanent cash lock; rebalance cadence (EOD recommended).
How the author says to confirm it: Benchmark actual path lift against IID trade-shuffled paths to confirm gains come from real regime/loss clustering rather than cash drag.
Author's claimed result, if any: Optimal under continuous-time GBM (Grossman & Zhou 1993), but Klass & Nowicki (2005) proved loss of growth optimality in discrete time. A 2,000-path Monte Carlo benchmark (RiskHub, 20-yr paths) quantified: (a) 4.0% gap breaches at 85%/m=6.67 (35%–47% at m=10); (b) median 18-month cash-lock (<50% exposure, 35 mo at 90th pct); and (c) -0.47% CAGR/yr drag (SE 0.016, winning only 22.4% of paths) when returns are IID without crisis clustering.
How it could be measured:
  - Test f in {0.85, 0.90} with w_min = 0.25 updated at EOD on 2022–2023 SPY/ES separately, scoring Ulcer Index (which immediately exposes cash-lock grinding), CDaR_95, Martin Ratio, and CAGR vs ungoverned baseline.
Conflicts: Systematically cuts size at troughs and re-risks late in V-shaped recoveries (whipsaw & cash lock); adds value ONLY when drawdowns cluster across regimes.
```

---

### Method 6.16 — Carver Half-Compounding Capital Multiplier & Volatility-Regime Attenuation

```
Layer: 6 (cross-ref L1 realized volatility, L6 Methods 6.1, 6.15)
Method name: Carver Half-Compounding Capital Base & Volatility-Regime Attenuation Scalar
Source: Robert Carver, "Capital Correction in pysystemtrade" (2016), "Max Drawdown and Risk Targets" (2021), and Advanced Futures Trading Strategies (Pan Macmillan, 2023), Strategy #13 ("Trend Following and Carry in Different Risk Regimes")
What it claims to identify or do: Prevents compounding into peaks right ahead of reversals (half-compounding) and attenuates leverage smoothly when short-term volatility spikes into top historical quantiles.
Exact rule:
  1. Half-Compounding Capital Multiplier (syscore.capital.half_compounding):
       C_risk(t) = min( C_base, V_t )
     Risk capital shrinks dollar-for-dollar during drawdowns below C_base, but does NOT compound above C_base until explicit periodic capital reviews step C_base up.
  2. Volatility-Regime Attenuation Scalar (AFTS Strategy #13):
     Blend short-term annualized EWMA volatility sigma_ann_EWMA(t) (25-day span, scaled by sqrt(256) = 16) with long-run rolling average sigma_bar_LR (Carver uses 10-yr rolling avg for futures; [Suggestion for SPY/ES intraday: 252-day rolling realized intraday volatility or VIX baseline]):
       V_t^rel = (0.70 * sigma_ann_EWMA(t) + 0.30 * sigma_bar_LR) / sigma_bar_LR
     Compute expanding empirical quantile Q_t = Quantile(V_t^rel | V_0^rel..V_t^rel) in [0, 1], then smooth with a 10-day EWMA:
       M_vol(t) = EWMA_10( 2.0 - 1.5 * Q_t )
     - At vol troughs (Q_t = 0): M_vol = 2.0; at vol extremes (Q_t = 1): M_vol = 0.5.
     - Pure downside governor variant for intraday SPY/ES: cap M_vol_cap(t) = min(1.0, M_vol(t)).
Timeframes it applies to: Daily capital & volatility-regime update applied to intraday sizing.
Inputs needed: Daily equity V_t, base capital C_base, daily SPY/ES return series or VIX.
Parameters the author leaves open: Step-up review cadence for C_base; blend weights (0.7/0.3) and EWMA spans (25/10); long-run vol window; upper cap on M_vol (1.0 pure throttle vs 2.0 full Carver scaling).
How the author says to confirm it: Bucket historical strategy expectancy by volatility quantile Q_t before enabling M_vol attenuation.
Author's claimed result, if any: Carver (2023) reports improved risk-adjusted returns on diversified multi-asset futures by dialing down risk in high-volatility crisis regimes (author's claim, unverified on intraday SPY/ES).
How it could be measured:
  - Bucket 2022–2023 SPY/ES baseline trade expectancy by prior-day volatility quantile Q_t in [0, 0.25), [0.25, 0.75], (0.75, 1.0]. Enable M_vol attenuation ONLY if top-quartile volatility exhibits degraded Sharpe or severe tail loss (do NOT enable if breakout/trend alpha peaks in high-VIX 2022 FOMC/CPI sessions!).
Conflicts: Half-compounding strictly trails full compounding in terminal wealth on profitable systems; vol attenuation hurts strategies whose strongest edge occurs in elevated-VIX expansion regimes.
```

---

### Method 6.17 — Van Tharp Equity Accounting (Core Equity, Reduced Total Equity, Market's Money) & Equity-Curve MA Anti-Pattern

```
Layer: 6 (cross-ref L6 Methods 6.5, 6.6, 6.15)
Method name: Van Tharp Equity Accounting Bases (Core Equity / RTE / Market's Money) & Rejection of Equity-Curve MA Overlays
Source: Van K. Tharp, Trade Your Way to Financial Freedom (1998) & Definitive Guide to Position Sizing Strategies; Robert Carver, "Random Data: Trading the Equity Curve" (2015)
What it claims to identify or do: Prevents pyramid/overlap over-sizing on unguarded open paper gains (via Core Equity / Reduced Total Equity) and explicitly documents why moving-average equity-curve switches fail on profitable systems.
Exact rule:
  1. Conservative Equity Bases for Overlapping Positions (replacing raw Total Equity):
     - Core Equity:
         E_core(t) = E_start - sum_{i in open} Alloc_i
       (subtracts capital/margin committed to all open positions before sizing the next concurrent entry).
     - Reduced Total Equity (RTE):
         E_RTE(t) = E_core(t) + sum_{i in open} max(0, LockedStopPnL_i(t))
       (credits ONLY open profit mathematically locked in by trailing stops already moved past breakeven — never unguarded paper gains).
  2. Optional Market's Money Asymmetric Scaling:
     Risk principal min(V_t, E_0) at conservative base rate r_base (e.g., 0.5%–1.0%) and accumulated house profits max(0, V_t - E_0) at higher rate r_profit (e.g., 2.0%–3.0%):
       Risk_$(t) = r_base * min(V_t, E_0) + r_profit * max(0, V_t - E_0)
  3. DOCUMENTED ANTI-PATTERN — REJECT EQUITY-CURVE MOVING-AVERAGE SWITCHING BY DEFAULT (Carver 2015):
     Do NOT implement "turn bot off when E_t < SMA_N(E_t) and resume when virtual equity > SMA_N(E_t^virt)".
     Carver (2015) simulated equity-curve MA overlays across Sharpe ratios from -2 to +2 and proved they ONLY help negative-Sharpe systems or strongly positively autocorrelated return streams; on profitable systems with rho_1 <= 0, equity-curve MAs STRICTLY reduce returns, fail to reduce average drawdowns, and cause re-entry whipsaws.
Timeframes it applies to: Intra-session multi-position sizing (Core/RTE) and periodic equity accounting.
Inputs needed: Starting equity E_start, open position allocations & active hard stop prices, daily P&L series.
Parameters the author leaves open: Choice of E_core vs E_RTE; Market's Money reset cadence (monthly/quarterly/annual E_0) and risk tiers (r_base, r_profit).
How the author says to confirm it: Never test an equity-curve MA filter unless baseline daily P&L first passes a formal positive lag-1 autocorrelation test (rho_1_hat > 0, p < 0.05).
Author's claimed result, if any: Carver (2015) Monte Carlo proof of equity-curve MA degradation on Sharpe > 0 / rho <= 0 systems (cited simulation, unverified on our bot).
How it could be measured:
  - Substitute E_RTE for Total Equity whenever multiple SPY/megacap setups overlap intraday in 2022–2023 and verify reduction in simultaneous stop-out drawdowns.
Conflicts: Market's Money maximizes dollar risk right at equity peaks, amplifying peak-to-trough dollar drawdowns when a regime shift follows a hot streak — keep disabled unless explicitly desired.
```

---

### Method 6.18 — Carver 4-Component Exogenous Risk Overlay & Multi-Asset Correlated Kelly

```
Layer: 6 (cross-ref L6 Methods 6.1–6.4, 6.19)
Method name: Carver 4-Component Exogenous Portfolio Risk Overlay & Multi-Asset Correlated Kelly
Source: Robert Carver, Systematic Trading (2015), "When Endogenous Risk Management Isn't Enough" (2020), "Exogenous Risk Overlay: Take Two" (2022), and pysystemtrade (risk_overlay); Edward O. Thorp (2006); Ernest P. Chan, Quantitative Trading (2009), Ch. 6
What it claims to identify or do: Prevents hidden beta concentration across correlated intraday positions (e.g., SPY + ES + AAPL/MSFT/NVDA) via four simultaneous portfolio-level risk ceilings without relying on fragile covariance matrix inversion.
Exact rule:
  1. Multi-Asset Correlated Kelly (Theoretical Reference Only):
     Given excess return vector (M - R) and covariance matrix Sigma:
       f* = Sigma^(-1) * (M - R)
     Two-strategy closed form (with covariance sigma_12):
       f_1* = (sigma_2^2 * (mu_1 - r) - sigma_12 * (mu_2 - r)) / (sigma_1^2 * sigma_2^2 - sigma_12^2)
       f_2* = (sigma_1^2 * (mu_2 - r) - sigma_12 * (mu_1 - r)) / (sigma_1^2 * sigma_2^2 - sigma_12^2)
     (Positive covariance sigma_12 > 0 directly subtracts from both allocations.)
  2. Carver Endogenous Diversification Caps:
     - Cap any combined strategy forecast strictly in [-20, +20] (scaled so mean |forecast| = 10).
     - Cap Instrument Diversification Multiplier IDM = (w^T R w)^(-1/2) <= 2.5.
  3. Carver 4-Component Exogenous Portfolio Risk Overlay (pysystemtrade):
     Given active portfolio notional weights w_i = Notional_i / E_t, standalone annualized vols sigma_i, 99th-percentile shock vols sigma_{i,99}, and covariance matrices Sigma_hat & Sigma_hat_99, compute four simultaneous portfolio risk metrics and scale ALL active positions proportionally by M_overlay(t):
       (a) Normal Expected Risk:       sigma_hat_p    = sqrt(w^T * Sigma_hat * w)       <= L_normal = k_norm * sigma_target   (Carver default: k_norm = 2.0)
       (b) 99%-Vol Jump Shock Risk:    sigma_hat_p99  = sqrt(w^T * Sigma_hat_99 * w)    <= L_shock  = k_shock * sigma_target  (Carver: 3.6–6.0)
       (c) Worst-Case Correlation (rho = +1 everywhere):
                                       sigma_corr     = sum_i |w_i| * sigma_i           <= L_corr   = k_corr * sigma_target   (Carver CTA: 3.4–4.0; [Suggestion SPY+megacaps: 1.5–2.0])
       (d) Gross Leverage Cap:         L_gross        = sum_i |w_i|                     <= L_lev    ([Suggestion SPY+megacaps: 2.0–4.0])
     Combined proportional scaling multiplier:
       M_overlay(t) = min( 1.0,  L_normal / sigma_hat_p,  L_shock / sigma_hat_p99,  L_corr / sigma_corr,  L_lev / L_gross )
     (Complemented by per-instrument cap N_{max,i} = L_i * E_t / NotionalPerContract_i.)
Timeframes it applies to: Real-time portfolio book check whenever concurrent SPY/ES/megacap positions are open.
Inputs needed: Active weights w_i, rolling vol sigma_i, 99th-pct vol sigma_{i,99}, rolling covariance Sigma_hat, equity E_t.
Parameters the author leaves open: sigma_target (12% single-instrument beginner to 25% diversified); overlay caps (k_norm, k_shock, k_corr, L_lev — must be tightened for highly correlated SPY + megacap equity books compared to Carver's multi-asset CTA defaults).
How the author says to confirm it: Stress-test the Worst-Case Correlation Cap (assuming rho = +1) on macro-shock days when equity correlations converge to 1.0.
Author's claimed result, if any: Carver (2020/2022) shows the 4-part overlay caps crisis drawdowns while preserving full exposure in calm diversified regimes (author's claim, unverified on intraday SPY/megacaps).
How it could be measured:
  - Isolate the Worst-Case Correlation Cap (sum |w_i|*sigma_i <= k_corr * sigma_target) across 2022 CPI/FOMC correlation-spike days vs 2023 dispersion days, verifying tail-loss compression without hurting calm-regime CAGR.
Conflicts: Sample Sigma^(-1) in multi-asset Kelly is notoriously unstable (can flip signs to short a positive-edge asset as a variance hedge) -> prefer Carver's 4-component overlay over raw Sigma^(-1) Kelly. Overly tight L_normal can clip rare high-conviction multi-signal days.
```

---

### Method 6.19 — Concurrent Bet Budgeting, Active-Bet Averaging, Absorption Ratio & Tail CVaR/mVaR Caps

```
Layer: 6 (cross-ref L0 megacaps 1m feed, L6 Method 6.18)
Method name: AFML Concurrent Bet Budgeting/Averaging, Kritzman Absorption Ratio & Coherent Tail CVaR/mVaR Cap
Source: Marcos López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 10.2 & 10.4; Mark Kritzman, Yuanzhen Li, Sébastien Page & Roberto Rigobon, "Principal Components as a Measure of Systemic Risk," Journal of Portfolio Management, Vol. 37(4), pp. 112–126 (2011); E. A. Cornish & R. A. Fisher (1937); Philippe Artzner et al. (1999); R. Tyrrell Rockafellar & Stanislav Uryasev (2000/2002)
What it claims to identify or do: Prevents capital exhaustion across overlapping same-instrument setups, detects systemic cross-stock correlation spikes (Absorption Ratio) from S&P 500 megacaps, and bounds fat-tailed intraday portfolio losses via coherent Expected Shortfall (CVaR).
Exact rule:
  1. Concurrent Same-Instrument Bet Sizing (López de Prado, AFML Sec. 10.2 & 10.4):
     Instead of summing overlapping setup sizes linearly (which exhausts budget on early weak signals), choose one of three exact normalizers given active long count c_{t,l}, active short count c_{t,s}, and historical maxima / 95th percentiles c_bar_l, c_bar_s:
       (a) Budgeting Cap:         m_t^budget = c_{t,l} / c_bar_l - c_{t,s} / c_bar_s   in [-1, 1]
       (b) Gaussian-Mixture CDF:  for net concurrency c_t = c_{t,l} - c_{t,s} with 2-Gaussian mixture CDF F[x] (via EF3M):
                                    m_t = (F[c_t] - F[0]) / (1 - F[0])   if c_t >= 0
                                    m_t = (F[c_t] - F[0]) / F[0]         if c_t < 0
       (c) Averaging Active Bets: for probability-scaled active setups m_{i,t} in [-1, 1] in active set A_t:
                                    m_bar_t = (1 / |A_t|) * sum_{i in A_t} m_{i,t}
  2. Absorption Ratio Systemic Coupling Throttle (Kritzman et al. 2011):
     Compute return covariance matrix Sigma_hat_t across N assets (your L0 S&P 500 megacaps or sector ETFs) with eigenvalues (PC variances) sigma_{E_1}^2 >= ... >= sigma_{E_N}^2 and asset variances sigma_{A_j}^2, retaining top n ~ ceil(0.2 * N) PCs (or n = 1 for tight clusters):
       AR_t       = ( sum_{i=1}^n sigma_{E_i}^2 ) / ( sum_{j=1}^N sigma_{A_j}^2 )
       Delta_AR_t = ( MA_15(AR_t) - MA_252(AR_t) ) / SD_252(AR_t)
     When Delta_AR_t > +1.0 (systemic coupling spike), throttle LONG-ONLY and MEAN-REVERSION exposure (do NOT throttle trend-short exposure!).
  3. Fat-Tail Portfolio Cap — Cornish–Fisher mVaR & Empirical Coherent Expected Shortfall (CVaR):
     - Cornish–Fisher Modified VaR (skewness S, excess kurtosis K = kurtosis - 3, standard normal quantile z_alpha):
         z_CF = z_alpha + (1/6)*(z_alpha^2 - 1)*S + (1/24)*(z_alpha^3 - 3*z_alpha)*K - (1/36)*(2*z_alpha^3 - 5*z_alpha)*S^2
         mVaR_alpha = -(mu + z_CF * sigma)
       (DOMAIN CHECK REQUIRED: outside a bounded (S, K) domain — e.g., at S = 0, K > 8 — z_CF becomes non-monotonic and invalid! Always bind hard limits to coherent empirical CVaR instead.)
     - Empirical Coherent Expected Shortfall (CVaR_alpha, Rockafellar–Uryasev):
       Sort historical portfolio losses L_(1) >= L_(2) >= ... >= L_(N); set m = (1 - alpha) * N, k = floor(m):
         CVaR_hat_alpha = (1 / m) * [ sum_{i=1}^k L_(i) + (m - k) * L_(k+1) ]
       Scale active book proportionally by:
         M_CVaR(t) = min( 1.0,  CVaR_limit / CVaR_hat_{alpha, t} )
Timeframes it applies to: Real-time concurrency aggregation; daily or rolling 5-day 30m covariance for AR; rolling empirical return window for CVaR.
Inputs needed: Active setup list, L0 S&P 500 megacap 1m/daily returns, historical portfolio loss distribution.
Parameters the author leaves open: Concurrency mode (Budget vs GMM vs Averaging); AR eigenvector count n, covariance window (20d daily or 5d 30m), trigger Delta_AR_crit in [1.0, 1.5]; CVaR confidence alpha in {0.95, 0.975, 0.99} and daily tail budget CVaR_limit.
How the author says to confirm it: Enforce CF-mVaR domain checks (use empirical CVaR as hard binding limit) and apply Absorption Ratio asymmetrically (long/mean-reversion only).
Author's claimed result, if any: Kritzman et al. (2011) reported all 1% worst US monthly equity drawdowns were preceded by +1 SD AR spikes; a 9-sector ETF demo raised Sharpe ~0.54 -> ~0.85 and cut weekly MDD ~55% -> ~15% while cutting avg exposure to ~50% (author's/demo claims, unverified on intraday SPY/ES).
How it could be measured:
  - Compute Delta_AR_t on our L0 megacap universe across 2022 and 2023 separately; test asymmetric throttling (throttling longs & mean-reversion when Delta_AR > +1.0 while keeping trend shorts unthrottled) and compare Bet Averaging vs Linear Sum on overlapping Layer 4 signals.
Conflicts: Symmetric Absorption Ratio throttling suppresses bear-market short alpha during synchronized selloffs; CF-mVaR breaks monotonicity under extreme excess kurtosis (K > 8 at S = 0).
```

---

### Layer 6 Standardized 5-Step Empirical Lift & Acceptance Protocol (2022 vs 2023 SPY/ES)

*(Apply this exact evaluation harness to every Layer 6 governor `6.1–6.23` so Claude avoids overfitting single-path MaxDD:)*

1. **Pre-Test Autocorrelation Diagnostic:** On the ungoverned baseline trade stream (net of realistic friction: ES `\$12.50/tick + \$1.40/side` fee, MES `\$1.25/tick`, or SPY Rule 605 Effective Spread), compute lag-1 serial correlation of intraday trade R-multiples (`rho_1^trade`) and daily returns (`rho_1^day`). Whenever `rho_1 <= 0`, path-dependent throttles (`6.12`, `6.14`, `6.15`) will NOT increase CAGR/Sharpe — evaluate them strictly as downside insurance!
2. **Direct Stopping-Premium & TOD Attribution:** For every binary halt/pause (`6.12`, `6.13`, `6.14`), log suppressed trades (`s_t = 0`), compute `Delta_mu_hat = p_o * (r_f - mean(r_blocked))`, and split `mean(r_blocked)` by Morning (`09:30–11:30 ET`), Midday (`11:30–14:00 ET`), and Afternoon (`14:00–16:00 ET`) to verify morning halts aren't amputating afternoon momentum/reversals.
3. **Pathwise Downside Metrics (Beyond Noisy MaxDD):** Score every ablation on:
   - **95% Conditional Drawdown-at-Risk (`CDaR_95`, Chekhlov–Uryasev–Zabarankin 2005):** `CDaR_95 = E[D_t | D_t >= DVaR_0.05]`.
   - **Ulcer Index (`UI`) & Martin Ratio (`UPI`, Martin 1987):** `UI = sqrt((1/N) * sum_{t=1}^N (100 * D_t)^2)`, `UPI = (R_ann - r_f) / UI` (immediately penalizes CPPI cash-lock grinding).
4. **Politis–Romano (1994) Stationary Bootstrap Significance:** Jointly resample paired daily return vectors `(r_t^base, r_t^gov)` with geometrically distributed block lengths `L ~ Geom(p)` (mean block length `b = 1/p ~ 7–20` days via Politis & White 2004) across `B >= 1,000` replicates; require 95% bootstrap CI on `Delta_UPI` or `Delta_CDaR_95` to confirm real tail protection without severe `Delta_CAGR` collapse.
5. **Two-Regime Acceptance Gate (2022 vs 2023 Split):** Promote a governor ONLY if it materially compresses `CDaR_95` and worst-week loss in volatile `2022` (or acts as a non-binding SEC 15c3-5 catastrophic bug halt triggered `< 2%` of sessions) AND keeps `2023` CAGR drag within explicit insurance budget (e.g., `<= 10%` return reduction for `>= 25%` `CDaR_95` reduction).


---

### Method 6.20 — Real-Time Statistical Edge-Decay Kill-Switches (Page Tabular CUSUM, Wald Continuous R-Multiple SPRT, Page–Hinkley Cost Drift & BOCPD)

```
Layer: 6 (cross-ref L9 Method 9.3 IS cost stream, L9 Method 9.5 haircutted OOS baseline)
Method name: Sequential Change-Point Kill-Switches (Page Tabular CUSUM + Siegmund ARL, Wald R-SPRT, Page–Hinkley & BOCPD)
Source: E. S. Page, "Continuous Inspection Schemes," Biometrika (1954); Gary Lorden (1971); David Siegmund, Sequential Analysis (Springer, 1985); Douglas C. Montgomery, Introduction to Statistical Quality Control; Abraham Wald, Sequential Analysis (1945/1947); Ryan P. Adams & David J. C. MacKay, "Bayesian Online Changepoint Detection" (2007, arXiv:0710.3742); Marcos López de Prado, AFML Ch. 2 & Ch. 17 (distinction warning)
What it claims to identify or do: Detects statistically significant live strategy alpha decay (or microstructure slippage drift) at minimum detection delay for a controlled false-alarm rate, throttling size on Tier-1 warnings and demoting live capital to paper on Tier-2 kills.
Exact rule:
  CRITICAL BASELINE RULE: Always anchor (mu_0, sigma_0) to walk-forward OOS or DSR/HSR-haircutted expectancy (Method 9.5) — NEVER raw in-sample backtest figures — and NEVER feed raw dollar P&L (standardize via net R-multiples R_t or vol-normalized daily P&L!).
  1. PRIMARY LIVE KILL-SWITCH — Page (1954) Lower One-Sided Tabular CUSUM (asymptotically minimax optimal, Lorden 1971):
     - Standardize each completed parent trade R_t (or daily vol-normalized return):
         z_t = (R_t - mu_0) / sigma_0     [optional engineering tail guard: clip z_t to [-3.5, +3.5]]
     - To detect a downward shift of delta standard deviations (mu_1 = mu_0 - delta * sigma_0), set reference slack k = delta / 2 and initialize S_0^- = 0:
         S_t^- = max( 0,  S_{t-1}^- - z_t - k )
     - Calibrate threshold h via Siegmund's (1985) closed-form ARL approximation (let b = h + 1.166, Delta = delta - k; set delta = 0 for ARL_0 false-alarm interval, delta > 0 for ARL_1 detection delay):
         ARL(Delta) = ( exp(-2 * Delta * b) + 2 * Delta * b - 1 ) / ( 2 * Delta^2 )    [or b^2 if Delta = 0]
     - Verified Two-Tier Live Calibration (k = 0.50 -> tuned for 1.0-sigma decay):
         * Tier-1 Warning (cut risk sizing 50%):     h_warn = 4.00  (Gaussian ARL_0 ~ 332 trades; ARL_1 = 8.3 trades at 1.0s, 26.7 at 0.5s)
         * Tier-2 Hard Kill (halt live -> paper):    h_kill = 4.77–5.00  (Gaussian ARL_0 ~ 743–938 trades; Student-t(4) ARL_0 ~ 442–500 trades; ARL_1 ~ 9.9–10.3 trades at 1.0s)
     - On alarm at trade t, trace backward to the most recent trade tau where S_tau^- = 0 to identify exact decay onset.
     - DISTINCTION WARNING vs AFML CUSUM: Do NOT confuse Page's SPC tabular CUSUM (with slack k) with AFML Ch. 2 Symmetric Event-Sampling CUSUM (omits slack k) or AFML Ch. 17 Homm–Breitung price-level bubble CUSUM (for explosive bubbles, not P&L decay).
  2. PAPER INCUBATION & DECAY AUDIT — Wald (1945/1947) Continuous Gaussian R-Multiple SPRT:
     Tests H_0: mu = mu_0 (intact edge) vs H_1: mu = mu_1 < mu_0 (e.g., breakeven 0.0R) with Type I error alpha (false kill) and Type II error beta (missed decay). Accumulate log-likelihood ratio Lambda_n = Lambda_{n-1} + Delta_Lambda_n (Lambda_0 = 0):
       Delta_Lambda_n = ((mu_1 - mu_0) / sigma^2) * ( R_n - (mu_0 + mu_1) / 2 )
       Decision thresholds:
         Reject H_0 (decay confirmed / demote) if Lambda_n >= B = ln((1 - beta) / alpha)     [Ville bound: ln(1/alpha)]
         Accept H_0 (edge intact / reset)      if Lambda_n <= A = ln(beta / (1 - alpha))     [Ville bound: ln(beta)]
     (Verified advantage: testing mu_0=+0.25R vs mu_1=0.0R, sigma=1.0R, alpha=0.05, beta=0.10 -> B=+2.8904, A=-2.2513, ASN_H1 = 76.0 trades vs Bernoulli win-rate SPRT's 118.4 trades — 35.8% faster because R-SPRT preserves payoff magnitudes! Add truncation cap N_max = 2 * ASN_H1 to prevent indifference-zone stalling when mu_live ~ (mu_0 + mu_1)/2.)
  3. UNSUPERVISED MICROSTRUCTURE COST DRIFT — Page–Hinkley Test (PHT) (per-order latency/slippage stream ONLY):
     For live cost series x_t (Wagner Delay Cost, Excess IS, or -AS_60s) with running mean x_bar_t = (1/t)*sum_{i=1}^t x_i and slack delta_PH > 0:
       m_t  = sum_{i=1}^t (x_i - x_bar_i - delta_PH)
       M_t  = min_{1 <= i <= t} m_i
       PH_t = m_t - M_t
     Trigger execution throttle / passive-to-marketable switch when PH_t > lambda post warm-up.
     HARD WARNING: NEVER use Page–Hinkley as your primary live-vs-backtest P&L kill-switch — because PHT centers on its own online mean x_bar_t, a bot entering production ALREADY broken anchors x_bar_t to the broken mean and never alarms!
  4. NON-STATIONARY UNKNOWN-REGIME FALLBACK — Adams & MacKay (2007) BOCPD:
     When both pre- and post-change parameters are unknown, maintain online run-length posterior via Normal–Inverse-Gamma conjugate BOCPD.
  5. MANDATORY NON-NORMAL / AUTOCORRELATION CALIBRATION GUARDS (Verified 2,000-Path MC Stress Tests):
     On standard CUSUM (k=0.50, h=4.77, Gaussian ARL_0 ~ 743 trades):
       - Heavy-tailed Student-t(4) cuts ARL_0 by -39.2% (to 441.9 trades) -> calibrate h via block-bootstrap MC on empirical backtest R residuals (raise h to ~5.00+ or winsorize increments at +/- 3.5s).
       - Positive AR(1) streakiness (rho = +0.25) cuts ARL_0 by -72.3% (to 205.3 trades) -> run CUSUM on DAILY aggregated R-returns OR inflate sigma_0 via Bartlett/Lo long-run variance sigma_eff = sigma_0 * sqrt(1 + 2 * sum_{k=1}^L (1 - k/(L+1)) * rho_k_hat).
       - Unnormalized 1.5x volatility surge cuts ARL_0 by -91.5% (to 63.1 trades); combined with rho = +0.25 collapses ARL_0 by -94.7% (to 39.4 trades!) -> ALWAYS normalize inputs before accumulation!
Timeframes it applies to: Per-trade / daily real-time (CUSUM & SPRT); per-order real-time (Page–Hinkley cost stream).
Inputs needed: Haircutted OOS baseline (mu_0, sigma_0), live completed trade net R_t (or daily vol-normalized returns), per-order IS/latency stream x_t.
Parameters the author leaves open: Target shift delta (default 1.0s -> k=0.50; subtle 0.5s -> k=0.25, h=6.0/8.0), bootstrap-adjusted h for empirical fat tails, SPRT (alpha, beta, mu_1), Page–Hinkley (delta_PH, lambda, warm-up count).
How the author says to confirm it: Always block-bootstrap verify actual ARL_0 on your backtest's empirical R-multiple residuals (2022 & 2023) before setting live h_warn and h_kill.
Author's claimed result, if any: Lorden (1971) proves CUSUM minimax optimality; Wald (1947) proves SPRT minimum ASN; verified 2,000-path MC confirms CUSUM detects 1.0s decay >4x faster than Shewhart 3s charts (9.9 vs 44.0 trades).
How it could be measured:
  - Simulate injected synthetic decay (-0.5s and -1.0s mean shift) AND intact 2022–2023 empirical block-bootstrapped SPY/ES trade paths; measure realized false-kill rate (empirical ARL_0) and detection delay (ARL_1) for daily vs trade-level CUSUM and R-SPRT.
Conflicts: Standard Gaussian Siegmund thresholds fire catastrophic false kills (~every 39 trades) if fed unnormalized dollar P&L or autocorrelated streaky intraday trades — strict input normalization, daily aggregation / Bartlett variance scaling, and empirical block-bootstrap calibration of h are non-negotiable.
```


---

### Method 6.21 — Non-Normal & Skewness-Adjusted Kelly Sizing (Discrete Tail-Outcome Numerical Kelly & Continuous 3rd-Raw-Moment Quadratic/Asymptotic Kelly)

```
Layer: 6 (cross-ref L3 Method 3.40, L5 Methods 5.9–5.12, L6 Methods 6.8–6.10 & 6.22)
Method name: Non-Normal Discrete Tail-Aware Kelly & Continuous Skewness-Adjusted Kelly Criterion
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 9 ("Trade Sizing — Non-normal Discrete Outcomes & Non-normal Continuous Outcomes", pdf pp. 171–178 / ebook pp. 170–177, Eqs. 9.1–9.25, Figs. 9.1–9.4)
What it claims to identify or do: Extends the Gaussian Kelly approximation (`f ≈ mu / sigma^2`) to heavily skewed option and short-volatility return distributions by solving multi-outcome discrete log-growth numerically and adding the third-raw-moment skewness correction to continuous Kelly sizing.
Exact rule:
  1. DISCRETE MULTI-OUTCOME TAIL-AWARE KELLY (Ch. 9, Eqs. 9.1–9.2, pdf pp. 172–174 / ebook pp. 171–173):
     - Given discrete trade return outcomes W_i with probabilities p_i (explicitly including rare left-tail loss states, bounded via Rule of Three p_tail <= 3/n if unobserved, Method 3.40), maximize expected log growth numerically over f in (0, -1 / min_i W_i):
       g(f) = sum_i p_i * ln(1 + f * W_i)    (Eq. 9.2; gain factor G = prod_i (1 + f*W_i)^{p_i}, Eq. 9.1)
     - Critical Tail Sensitivity Proof (pdf p. 173, Figs. 9.1–9.2):
       * Binary coin (p1 = 0.55 for +1, p2 = 0.45 for -1): f_max = 0.10.
       * Adding ONLY a 2% chance of a -3x tail loss (p1 = 0.55 for +1, p2 = 0.43 for -1, p3 = 0.02 for -3): f_max drops IN HALF to 0.050, and betting the naive f = 0.10 yields NEGATIVE growth (g(0.10) = -0.000018 < 0)!
       * VERIFIED PRINT ERRATUM (pdf p. 173): Book prints typo "f_max is 0.5" (meant 0.05, half of 0.10) and Fig. 9.2 caption prints P2=0.44, P3=0.01 vs text p2=0.43, p3=0.02.
  2. CONTINUOUS SKEWNESS-ADJUSTED KELLY (Ch. 9, Eqs. 9.8–9.25, pdf pp. 175–178 / ebook pp. 174–177):
     - Exact first-order optimality condition: E[ g(X) / (1 + f * g(X)) ] = 0 (Eq. 9.8).
     - Let mu = E[g(X)], E[g(X)^2] = mu^2 + sigma^2, and **lambda_3 = E[g(X)^3] = THIRD RAW MOMENT** of unit-bet returns (Eqs. 9.12–9.14; NOTE: lambda_3 here is the raw 3rd moment, NOT standardized skewness!).
     - Truncating the Taylor expansion (Eq. 9.11) at the third term gives the quadratic equation (Eq. 9.18):
       mu - f * (mu^2 + sigma^2) + f^2 * lambda_3 = 0
     - Exact Quadratic Root (selecting the NEGATIVE root so the zero-skew limit converges to Gaussian Kelly, Eq. 9.19):
       f_max = [ (mu^2 + sigma^2) - sqrt( (mu^2 + sigma^2)^2 - 4 * lambda_3 * mu ) ] / (2 * lambda_3)
       (Valid real root condition: (mu^2 + sigma^2)^2 > 4 * lambda_3 * mu, Eq. 9.20.)
     - Asymptotic Closed-Form Approximation (no singularity at lambda_3 = 0; valid when (mu^2 + sigma^2)^2 >> 4 * lambda_3 * mu, Eq. 9.25):
       f_max ≈ [ mu / (mu^2 + sigma^2) ] + [ lambda_3 * mu^2 / (mu^2 + sigma^2)^3 ]    (Eq. 9.25)
     - Directional Effect (Figs. 9.3–9.4):
       * NEGATIVE skewness (short volatility / short straddles / short puts) STRICTLY REDUCES optimal Kelly fraction below mu / (mu^2 + sigma^2).
       * POSITIVE skewness (long options / trend-following right-tail runners) INCREASES optimal Kelly fraction above mu / (mu^2 + sigma^2).
  3. NUMERICAL EXACTNESS OVERRIDE (Author's caveat on Eq. 9.20, pdf p. 177):
     - Because the 3-term Taylor expansion can break down for extreme tails (violating Eq. 9.20 or ignoring 4th-moment kurtosis), ALWAYS verify Eq. 9.19/9.25 against direct 1D numerical maximization of empirical E[ln(1 + f * r_i)] subject to (1 + f * min_i r_i) > 0!
Timeframes it applies to: Strategy-level position sizing across all option and futures strategies (especially mandatory for negatively skewed short-vol setups Methods 4.30–4.35).
Inputs needed: Historical/walk-forward trade return distribution {r_i}, empirical mean mu, variance sigma^2, third raw moment lambda_3 = E[r^3], and Rule-of-Three worst-case tail stress state.
Parameters the author leaves open: Whether to use Eq. 9.19, Eq. 9.25, or direct numerical optimization of sum ln(1 + f * r_i) (with unseen-tail stress state); minimum sample size before trusting empirical lambda_3. [Suggestion: compute BOTH direct numerical empirical Kelly (augmented with a synthetic Rule-of-Three tail loss state p_tail = 3/n) AND Eq. 9.19/9.25, taking the minimum before applying Method 6.22 parameter-uncertainty shrinkage!]
How the author says to confirm it: Plot growth rate g(f) vs f across [0, 2*f_max] and verify g(f) remains strictly positive under plausible increases in left-tail probability p_tail.
Author's claimed result, if any: Demonstrates that omitting a 2% chance of a -3x tail event doubles the estimated Kelly fraction and flips growth negative at naive f_max (pdf p. 173, Figs. 9.1–9.2) (mathematical derivation).
How it could be measured:
  - Compare naive Gaussian Kelly (mu / sigma^2) vs Skewness-Adjusted Kelly (Eq. 9.19/9.25) vs Numerical Empirical Kelly on 2022 and 2023 SPY/SPX option & MES return streams separately; track realized CAGR, CDaR_95, and worst drawdown.
Conflicts:
  - Directly upgrades Layer 6 Method 6.8 (Gaussian continuous Kelly f = mu / sigma^2) for non-normal skewed option payoffs, and complements Method 6.9 (Busseti–Ryu–Boyd Risk-Constrained Kelly).
```

---

### Method 6.22 — Delta-Method Kelly Estimation Uncertainty, Over-Betting Probability Bound & Full-Kelly Sub-Account Drawdown Control

```
Layer: 6 (cross-ref L6 Methods 6.8–6.9, 6.15, 6.21, L8 Method 8.15)
Method name: Delta-Method Kelly Sampling Error, Skew-Aware Over-Betting Cap & Full-Kelly Sub-Account Drawdown Control
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 9 ("Uncertain Parameters", "Kelly and Drawdown Control", "Incorporating Stops into the Kelly Criterion", pdf pp. 179–187, 194–197 / ebook pp. 178–186, 193–196, Eqs. 9.26–9.42, Tables 9.1–9.4, Figs. 9.5–9.9, 9.14–9.16, citing Sinclair 2014; Zhang 2007; Grossman & Zhou 1993; Cvitanic & Karatzas 1995; Browne 2000b)
What it claims to identify or do: Quantifies the sampling standard error of an empirical Kelly estimate (explicitly penalizing negative skewness via Zhang's mean-variance covariance), scales sizing to cap the probability of over-betting into negative growth, and replaces flat fractional Kelly with a Full-Kelly Risky Sub-Account + Trailing Percentage Floor to achieve higher upside skew at comparable drawdown.
Exact rule:
  1. DELTA-METHOD SAMPLING STANDARD DEVIATION OF EMPIRICAL KELLY `f_hat = mu_hat / sigma^2` (Ch. 9, Eqs. 9.30–9.37, pdf pp. 180–182 / ebook pp. 179–181, citing Zhang 2007):
     - Under IID non-normal trade returns with sample size n, sample mean mu_hat, sample SD sigma, and **THIRD CENTRAL MOMENT** mu_3 = E[(X - mu)^3] (denoted lambda_3 in Eq. 9.34 — NOTE: third CENTRAL moment in `$^3` or `R^3` units, NOT dimensionless standardized skewness!; since Cov(mu_hat, sigma_hat^2) = mu_3 / n):
       sd(f_hat) = sqrt( [ (1 / sigma^2) + (2 * mu_hat^2 / sigma^4) - (2 * mu_hat * mu_3 / sigma^6) ] / (n - 1) )    (Eq. 9.37)
     - Critical Skewness Effect: When mu_hat > 0 and mu_3 < 0 (negatively skewed short-vol strategy), the term `- 2 * mu_hat * mu_3 / sigma^6` is POSITIVE -> negative skewness SIGNIFICANTLY INFLATES Kelly estimation error!
  2. PROBABILITY OF OVER-BETTING & CONFIDENCE-BOUND KELLY SCALING (Ch. 9, Eq. 9.38, Tables 9.1–9.3, pdf pp. 182–184 / ebook pp. 181–183):
     - Because negative growth begins above 2 * f_true (so betting f_bet over-bets into negative growth whenever f_true < f_bet / 2, or exceeds optimal f_true whenever f_true < f*):
       * CORRECTED EQUATION 9.38 (VERIFIED SIGN ERRATUM, pdf p. 183):
         Prob(f_true < f*) = Phi( (f* - f_hat) / sd(f_hat) )
         (Book prints `(f - f*) * sqrt(n-1) / sqrt(...)`, which has the reversed sign and computes Prob(f_true > f*) instead of Prob(f_true < f*)! Verified numerically against Tables 9.1–9.3.)
     - Computable Sizing Rule: Choose maximum acceptable over-betting probability alpha_over (e.g., 0.10, 0.15, or 0.20) and solve for safe benchmark fraction:
       f_safe = max( 0,  f_hat + Phi^{-1}(alpha_over) * sd(f_hat) )
       * Author's real short-vol example (Table 9.1–9.2, n = 1,000, mu = $0.059, SD = $1.137, mu_3 = -$6.199, raw f_hat = 0.046, sd(f_hat) ~ 0.031–0.033):
         - Even "Half-Kelly" still carries a **25% chance** of over-betting into negative growth!
         - Capping over-betting risk at 10% requires scaling raw Kelly down to **0.048x Kelly** (vs 0.205x if skewness were zero, Table 9.3)!
  3. FRACTIONAL KELLY GROWTH, BARRIER HIT PROBABILITY & EXIT TIME (Ch. 9, Eqs. 9.39–9.41, pdf pp. 184–187 / ebook pp. 183–186):
     - Trading at fraction c of full Kelly yields continuous growth rate:
       GR(c) = (c - c^2 / 2) * (mu^2 / sigma^2)    (Eq. 9.39; Sinclair writes f for the scaling multiplier c)
     - Probability of reaching upper equity target B (> 1, e.g., 2.0 = 200%) BEFORE hitting lower stop level A (< 1, e.g., 0.5 = 50%), independent of mu and sigma:
       P(A, B) = [ 1 - A^{1 - 2/c} ] / [ B^{1 - 2/c} - A^{1 - 2/c} ]    (Eq. 9.40)
     - Expected time to hit either barrier A or B:
       E[T] = (1 / GR(c)) * ln( B^{P(A,B)} / A^{P(A,B) - 1} )    (Eq. 9.41)
  4. FULL-KELLY RISKY SUB-ACCOUNT WITH TRAILING % FLOOR (AUTHOR'S PREFERRED DRAWDOWN CONTROL; Ch. 9, Eq. 9.42, Table 9.4, Figs. 9.14–9.16, pdf pp. 194–197 / ebook pp. 193–196):
     - Instead of running flat Fractional Kelly (e.g., 0.25x Kelly) on 100% of total equity W_tot:
       * Split equity into an untraded cash reserve W_safe = (1 - w_r) * W_tot and an active risky sub-account W_r = w_r * W_tot traded at **Full Kelly** (strictly after parameter-uncertainty & skewness adjustment from Steps 1–2 / Method 6.21!).
       * Fixed-Floor Variant (Eq. 9.42): Solve W_r * (exp(GR_full) - 1) = W_tot * (exp(GR_frac) - 1) for matching expected growth (for mu=0.05, sigma=0.30 -> GR_full = 0.01389 [VERIFIED PRINT ERRATUM: book prints typo 0.139 off by 10x!], GR_0.25 = 0.00608 -> w_r ≈ 43.7%).
       * Trailing-Floor Variant (SUPERIOR IN TABLE 9.4): Continuously maintain the untraded safe floor at (1 - w_r) below the running equity peak (trailing account stop of w_r, e.g., 43% -> equivalently Gross-Zhou / CPPI cushion `C_t = W_t - (1 - w_r) * HWM_t` traded at Full Kelly!).
     - Result (10,000-path GBM Table 9.4): Trailing-subaccount Full Kelly beats flat Quarter-Kelly on Mean ($117.13 vs $101.70), 90th percentile ($153.40 vs $111.10), and Max ($305.60 vs $129.50) at nearly identical 10th percentile ($89.30 vs $91.70) and max drawdown (30% vs 26%)!
Timeframes it applies to: Portfolio/strategy-level capital sizing and account drawdown governance (daily/per-trade equity updates).
Inputs needed: Trade/daily return series (n, mu_hat, sigma, third central moment mu_3), chosen over-betting tolerance alpha_over, running equity W_t and high-water mark HWM_t, sub-account fraction w_r.
Parameters the author leaves open: Choice of alpha_over in {0.05, 0.10, 0.15, 0.20}; choice of trailing sub-account risk budget w_r (for intraday SPY/ES prop accounts, w_r should match acceptable max drawdown, e.g., 10%–20% rather than 43%); rebalance frequency of safe-to-risky transfer. [Suggestion: FIRST shrink raw Kelly via Eq. 9.37–9.38 at alpha_over = 0.10..0.15 (using empirical block-bootstrapped SD if returns are autocorrelated), THEN compare flat fractional Kelly vs Full-Safe-Kelly trailing sub-account (w_r = 15%–20%) through the Layer 6 5-Step Lift Protocol!]
How the author says to confirm it: Compute sd(f_hat) via Eq. 9.37 and verify P(f_true < 0) and P(f_true < f_bet / 2) before putting live capital at risk; simulate terminal wealth distributions comparing flat fractional Kelly vs trailing sub-account Kelly.
Author's claimed result, if any: On a 1,000-trade real short-vol strategy (Table 9.1–9.2), negative skewness (-$6.199) forces a 0.048x Kelly scale factor to keep over-betting risk <= 10%; in 10,000-path GBM simulations (Table 9.4), trailing-floor Full-Kelly sub-account outperformed flat Quarter-Kelly on average ($117.13 vs $101.70) and 90th pct ($153.40 vs $111.10) with similar 10th pct ($89.30 vs $91.70) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES strategy return streams separately, compute Eq. 9.37 skew-aware Kelly scale factors and benchmark (a) flat 0.25x Kelly vs (b) fixed-floor sub-account vs (c) trailing-floor sub-account (w_r = 15%, 20%) via the Layer 6 5-Step Lift Protocol (CAGR, CDaR_95, Ulcer Index, Martin Ratio).
Conflicts:
  - Directly extends Layer 6 Method 6.9 (Baker–McHale Gaussian Kelly shrinkage) by incorporating third-central-moment skewness uncertainty (`-2*mu*mu_3/sigma^6`), and provides an explicit Monte Carlo endorsement of Layer 6 Method 6.15 (Grossman–Zhou / Chan trailing-floor sub-account) over flat fractional Kelly — subject to Method 6.15's CPPI cash-lock caveat if w_r is set too tight!
```

---

### Method 6.23 — Crowding Regime Classification (Convergence vs Leveraged Divergence/ETN Ban) & Meta-Risk Operational Controls

```
Layer: 6 (cross-ref L4 Method 4.32, L6 Methods 6.12–6.19)
Method name: Strategy Crowding Feedback Classifier & Operational Meta-Risk Governance Checklist
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 5 ("Crowds and Crowding", pdf pp. 78–81 / ebook pp. 77–80, citing Baltas 2019; Cahan & Luo 2013) & Ch. 10 ("Meta Risks", pdf pp. 199–208 / ebook pp. 198–207)
What it claims to identify or do: Prevents catastrophic non-Gaussian blowups caused by crowded leveraged-rebalancing feedback loops (e.g., Feb 2018 XIV Volmageddon) and non-market operational/structural failures (contract spec changes, rogue/unmonitored inventory, counterparty concentration).
Exact rule:
  1. CROWDING FEEDBACK CLASSIFICATION & FORCED-REBALANCING BAN (Ch. 5, pdf pp. 78–81 / ebook pp. 77–80):
     - Classify every candidate strategy's crowding dynamics:
       * CONVERGENCE STRATEGIES (mean-reversion, arbitrage): Crowding compresses alpha gradually but is self-stabilizing (reduces volatility).
       * DIVERGENCE / LEVERAGED CONSTANT-EXPOSURE STRATEGIES (momentum, short-vol ETNs with fixed daily leverage rebalancing like XIV/SVXY/UVXY): Crowding creates POSITIVE FEEDBACK cascades where losses trigger forced buying/selling into an illiquid close, amplifying losses catastrophically.
     - Hard Governance Rule:
       (a) BAN trading leveraged/inverse volatility ETNs/ETFs (XIV, UVXY, etc.) as primary volatility vehicles due to daily forced-rebalancing cascades, termination clauses, and issuer leverage changes (Ch. 10 p. 206: ProShares cut UVXY leverage from 2.0x to 1.5x in Feb 2018, slashing option vega 25% overnight!).
       (b) Prefer exchange-cleared index options (SPX/SPY) and futures (ES/MES/VX) without embedded daily-reset leverage multipliers.
  2. OPERATIONAL & META-RISK HARD CONTROLS (Ch. 10, pdf pp. 199–208 / ebook pp. 198–207):
     - Control 1 — Separation of Execution & Risk Monitoring (Barings / Sumitomo lessons, pp. 202–204): Enforce an independent automated risk-monitoring / position-reconciliation process that reads broker/clearinghouse inventory directly (never relying solely on internal bot state variables!) and checks real-time margin utilization against hard ceilings.
     - Control 2 — Contract-Specification & Index-Restructuring Audit (EuroSTOXX 50 & UVXY lessons, pp. 206–207): Automatically track scheduled index/ETF methodology updates, special dividends, splits, and options-settlement rule changes before holding multi-day forward/option spreads.
     - Control 3 — Counterparty & Venue Concentration Hygiene (pp. 206–208): Stay flat counterparty credit risk across multi-leg hedges (keep offsetting legs at the SAME clearinghouse/broker so cross-margining and settlement cannot split across an insolvent counterparty); avoid illiquid/opaque venues and unregulated crypto exchanges.
     - Control 4 — Strategy Plausibility Benchmark (Madoff lesson, pp. 204–206): Benchmark every live bot's realized return/volatility/liquidity footprint against theoretical capacity and index benchmarks; flag implausibly smooth backtests immediately as data/look-ahead bugs.
Timeframes it applies to: Continuous portfolio governance and pre-deployment architectural review.
Inputs needed: Instrument prospectus/contract specs, real-time broker/clearinghouse API position & margin reconciliation feed, market open interest & volume capacity metrics.
Parameters the author leaves open: Exact crowding metric threshold (author notes crowding is difficult to quantify cleanly in real time, citing Cahan & Luo 2013 / Baltas 2019); exact margin-utilization kill cap. [Suggestion: enforce hard broker-API position reconciliation every 60s, cap live margin utilization at <= 40%–50%, and whitelist strictly CME (ES/MES/VX) and OCC-cleared SPY/SPX exchange contracts.]
How the author says to confirm it: Audit instrument prospectuses for forced rebalancing/leverage-reset clauses and verify broker-side reconciliation catches synthetic desyncs before live deployment.
Author's claimed result, if any: Historical case studies (Feb 2018 XIV collapse & UVXY 2x->1.5x leverage cut; EuroSTOXX 50 dividend-basis 50% restructuring jump; Barings £827M; Sumitomo $1.8B) (historical case evidence).
How it could be measured:
  - Operational compliance check (pass/fail architecture gates); empirically verify zero leveraged ETNs in universe and compare SPX/SPY option capacity vs bot target notional.
Conflicts:
  - Directly vetoes trading leveraged ETFs/ETNs for short-vol strategies (nuancing Book #1 Method 4.6 LETF rebalancing — exploit their predictable EOD rebalancing flow in liquid futures/indices rather than holding leveraged volatility ETNs overnight!).
```

---

## Book #9: *Day Trading with Short Term Price Patterns and Opening Range Breakout* — Toby Crabel (Traders Press, 1990)

### Method 6.24 — Intraday Elapsed-Time Size Decay & Early-Entry Urgency Scaling

```text
Layer: 6 (cross-ref L4 Method 4.36 ORB/EE, L6 Methods 6.6–6.8, L8 Method 8.16)
Method name: Intraday Elapsed-Time Position-Size Decay Rule for Opening Range Breakouts
Source: Crabel (1990), Ch. 1 "Opening Range Breakout I" (pdf pp. 14, 18) & Ch. 2 "Early Entry" (pdf p. 21)
What it claims to identify or do: Scales breakout position size monotonically downward as elapsed time from the `09:30 ET` RTH open increases — reflecting the empirical decay in breakout continuation probability and remaining session profit runway.
Exact rule:
  1. **Urgency Gradient (`pdf pp. 14, 18, 21`):**
     - **Peak Probability Window (`09:30–09:40 ET`, first `5–10 minutes`):** Highest continuation odds -> allocate **`1.0×`** base risk/size (and ideal for pure `EE` trading).
     - **Mid-Morning to Mid-Session (`09:40–12:30 ET`):** Probability of clean getaway drops with every passing minute -> **scale position size downward** proportionally to elapsed time from open.
     - **Late-Session Cutoff (approaching close):** Worst risk-reward ("time is running out and it is difficult to realize a profit") -> **halt new ORB entries (`0.0×` size)** unless a high-conviction late `5m` volume-climax reversal gets immediate gratification (`pdf p. 29`).
  2. **Pure Early-Entry Hard Cutoff (`pdf p. 21`):** If running the pure Early Entry ORB variant, **cancel all unfilled ORB stop orders at `09:40 ET`** (`10 minutes` post-open).
Timeframes it applies to: Intraday `09:30–16:00 ET` RTH sessions on `SPY`, `MES`, and `0DTE`/`1DTE` `SPX` options.
Inputs needed: Exact entry timestamp `t_entry` (minutes elapsed since `09:30 ET` RTH open) and base L6 position size `Size_0`.
Parameters the author leaves open:
  - Exact decay curve `w(t_entry)` after `09:40 ET` and exact afternoon entry cutoff time ("adjust the size of your position downward as the day goes on" — "not specified" -> [Suggestion: test piecewise step decay `w = 1.0` (`09:30–09:45`), `0.75` (`09:45–10:30`), `0.50` (`10:30–12:00`), `0.0` (`> 12:00 ET`) AND linear time-remaining decay `w(t) = sqrt(T_rem / 390)` on `2022` and `2023` separately]).
How the author says to confirm it: Bucket historical ORB trades by entry minute (`0–10m`, `10–30m`, `30–60m`, `60–180m`, `> 180m`) and verify monotonic decay in win rate and `W/L` ratio.
Author's claimed result, if any: Qualitative practitioner observation across all 1982–1989 futures studies ("the earlier in the session the entry is taken the better the chances for success; ideal is within the first ten minutes", `pdf p. 14`, unverified quantitatively).
How it could be measured: Stratify all `2022` and `2023` `SPY`/`MES` ORB triggers by entry time bucket (`5m`, `15m`, `30m`, `60m`, `120m+`) and test whether elapsed-time size decay improves Sharpe and `CDaR_95` via the L6 5-step ablation harness.
Conflicts: Complements Book #5 (`Method 5.7` `5–10m` open wait): test head-to-head on `2022–2023` whether `09:30–09:40 ET` is the *best* ORB window (Crabel) or a *noise trap* to wait out (Shannon, Coulling `3.16`) — this exact 10-minute test resolves a major 3-book disagreement!
```
