# Layer 5 — Trade Plan & Option Instrument Selection (Round 2: Sheldon Natenberg, *Option Volatility and Pricing*, 2nd ed.)

**Source:** Sheldon Natenberg, *Option Volatility and Pricing: Advanced Trading Strategies and Techniques*, 2nd Edition, McGraw-Hill Education (2014/2015), owner's copy (`842` PDF pages; all key equation pages visually verified).
**Scope:** Directly answers the Round 2 Layer 5 questions: (1) choosing an option structure for a short-horizon directional view, (2) exact break-even moves & why 0DTE/short-dated option premium eats small SPY moves, (3) exact time-decay curves by time to expiry, (4) spreads vs naked options, and (5) skew-adjusted Greeks, liquidity frontiers & expiration straddles.
**Note on Round 1 Disproven Items:** `SPEC` and `LAYER4_RESULTS_FOR_OWNER.md` already confirmed that small `5–9 bp` SPY edges CANNOT pay for 0DTE ATM options (losing `$5–$6/trade`), and even on shares/MES the owner's reversal rule failed after costs. Natenberg's exact equations below prove *mathematically* why, and specify the exact minimum expected move and IV-vs-RV conditions required before any option structure can beat `SPY`/`MES` shares/futures.

---

### Method 5B.1 — Directional Instrument Gate (Underlying vs Options), Exact 1-SD Break-Even Move ("Gamma Rent") & The 40% ATM Premium Rule

```
Layer: 5 (cross-ref Round 1 Method 5.11 Sinclair VRP drag, Layer 1 frozen VIX & TOD 60m RV, Layer 4 all setups)
Method name: Natenberg Underlying-vs-Option Directional Gate, 40% ATM Pricing Rule & 1-SD Break-Even Move ("Gamma Rent")
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 6 ("Scaling Volatility for Time", pdf pp. 126–128), Ch. 7 ("The Gamma", pdf pp. 167–168), Ch. 10 ("Introduction to Spreading", pdf p. 244), Ch. 18 ("A Useful Approximation — The 40% Rule", pdf pp. 509–512, 520), Ch. 19 ("Gamma Rent", pdf pp. 538–539)
What it claims to identify or do: Proves mathematically when a directional signal MUST be traded in the linear underlying (`SPY`/`MES`) instead of options, and gives closed-form break-even underlying move formulas ("Gamma Rent" + delta-gamma-theta hurdle) showing exactly how large a short-horizon move must be to overcome option time decay and spread costs.
Exact rule:
  1. FUNDAMENTAL UNDERLYING-FIRST GATE (Ch. 10, pdf p. 244):
     - Natenberg's explicit law: **"If a trader's sole consideration is direction, he is usually better advised to take the position in the underlying market. If he does and he is right, he is assured of making a profit."**
     - An option buyer can be 100% right on direction and STILL lose money if (a) underlying move < time decay (`Theta`), or (b) implied volatility falls (`Vega`), or (c) bid-ask friction absorbs the move.
     - Gate Rule: Default ALL pure directional setups to linear `SPY` shares / `MES` futures (`~0.5–1.0 bp` round-trip cost) UNLESS the trade ALSO has a positive volatility/skew edge (`IV vs RV_hat`) OR requires explicit non-whipsaw convexity/capped downside AND clears the exact break-even hurdle below!
  2. VOLATILITY TIME-SCALING & 40% ATM OPTION COST APPROXIMATION (Ch. 6 pdf pp. 126–128; Ch. 18 pdf pp. 509–512, 520 — visually verified):
     - Time-scaled 1-standard-deviation move over horizon `dt` (in years):
       * Daily 1-SD move (256 trading days -> sqrt(256) = 16): `SD_1d ≈ S * (sigma_ann / 16)`
       * Weekly 1-SD move (52 weeks -> sqrt(52) ≈ 7.2): `SD_1w ≈ S * (sigma_ann / 7.2)`
       * Intraday horizon of `m` RTH minutes (out of 390 RTH min/day, 252 trading days/yr -> `dt = m / (390 * 252)`): `SD_m ≈ S * sigma_ann * sqrt(m / 98280)` [Suggestion: verify intraday vol scaling against frozen Layer 1 TOD-adjusted 60m RV!].
     - Exact ATM Option Value ("The 40% Rule", Ch. 18 pdf p. 511):
       `Expected_Value_ATM ≈ X * (sigma_ann * 100) * sqrt(t) * 0.00399 ≈ 0.4 * F * sigma_ann * sqrt(t)`
       `TV_ATM ≈ [0.399 * F * sigma_ann * sqrt(t)] / (1 + r * t)`  (or `* exp(-r * t)`)
       * Consequently, an ATM straddle costs `~0.8 * F * sigma_ann * sqrt(t)` (80% of a 1-SD move over the option's remaining life!).
  3. EXACT SHORT-HORIZON BREAK-EVEN MOVE HURDLES:
     - (A) Delta-Neutral / Volatility Position ("Gamma Rent", Ch. 19 pdf pp. 538–539 — visually verified):
       In a recombining binomial tree with `u = exp(+sigma * sqrt(dt))`, `d = exp(-sigma * sqrt(dt))`, a delta-neutral long-gamma position breaks even over ANY interval `dt` if and only if the underlying moves **at least 1 full implied standard deviation**:
       `|Delta_S_BE_neutral| ≈ S * sigma_IV * sqrt(dt)`
       (Equivalently from Taylor Delta-Gamma P&L: `0.5 * Gamma * (Delta_S)^2 + Theta * dt = 0` -> `|Delta_S_BE| = sqrt(2 * |Theta| * dt / |Gamma|)`.)
     - (B) Directional Long Option (Call or Put) over Holding Horizon `dt` (Ch. 7 pdf pp. 167–168 + Theta + Spread):
       Option price change for underlying move `Delta_S` over `dt` (at constant IV):
       `Delta_Opt ≈ Delta * Delta_S + 0.5 * Gamma * (Delta_S)^2 + Theta * dt`
       To clear BOTH time decay and round-trip option bid-ask + commission cost `Cost_RT`, the expected move `E[Delta_S]` in the trade direction MUST strictly satisfy:
       `Delta * E[Delta_S] + 0.5 * Gamma * (E[Delta_S])^2 > |Theta| * dt + Cost_RT`
     - Numerical Proof for Our SPY 0DTE Findings (`SPEC` lines 46–47):
       For a `0DTE` ATM SPY option (`S = $500`, `IV = 16%`, `SD_1d = 1% = 100 bp = $5.00`): the ATM call/put costs `~0.4 * $5.00 = $2.00` (40 bp of SPY!), decays `~100%` of its `$2.00` time value in 6.5 hours (`~$0.31/hr = 6.2 bp/hr` of SPY, needing `~12.4 bp/hr` of SPY move at `Delta = 0.50` JUST to offset theta BEFORE paying the `~2–4 bp` option bid-ask spread!). A `5–9 bp` expected SPY move over 60 minutes is MATHEMATICALLY GUARANTEED to lose money on long 0DTE ATM options!
Timeframes it applies to: Any holding horizon `dt` from 15-minute 0DTE intraday trades through multi-day/monthly positional trades.
Inputs needed: Underlying price `S`, option `Delta`, `Gamma`, `Theta`, `Vega`, option IV `sigma_IV`, expected directional move `E[Delta_S]` over planned hold `dt` (from Layer 4 OOS backtest), option round-trip bid-ask + commissions `Cost_RT`.
Parameters the author leaves open: Minimum required safety multiple above breakeven (not specified by Natenberg; [Suggestion: require `Delta * E[Delta_S] + 0.5 * Gamma * E[Delta_S]^2 >= 1.5 * (|Theta| * dt + Cost_RT)` before permitting a long option over linear SPY/MES]).
How the author says to confirm it: Compute the exact Taylor delta-gamma-theta hurdle and compare `E[Delta_S]` directly against `1-SD` implied move `S * sigma_IV * sqrt(dt)` before choosing options over underlying shares/futures.
Author's claimed result, if any: Mathematical identities derived from Black-Scholes / Cox-Ross-Rubinstein binomial pricing (verified verbatim against `pdf pp. 222, 511, 538–539`).
How it could be measured:
  - On every surviving Layer 4 setup (e.g., FOMC drift, Savor–Wilson macro days, ToM, RSI(2)) on SPY 2016–2023: compute exact `E[Delta_S]` over planned hold `dt`, evaluate the breakeven inequality across `0DTE`, `5DTE`, `30DTE`, and `SPY/MES`, and verify whether gating out setups failing the hurdle eliminates all negative-EV option executions.
Conflicts:
  - What is already disproven here: `SPEC` (line 46) proved empirically that NO 5–9 bp intraday setup pays as a 0DTE ATM option (`-$5` to `-$6/trade`).
  - What is genuinely different: Replaces trial-and-error option backtesting with an exact pre-trade analytical hurdle (linking Natenberg's 40% Rule & Gamma Rent directly to Layer 1 TOD volatility and Layer 4 OOS expected move!).
```

---

### Method 5B.2 — Exact Time-Decay Curve by Time to Expiry (`t -> 0`), ATM vs ITM/OTM Decay Divergence & Near-Expiry Low-Vol Hazard

```
Layer: 5 (cross-ref Layer 5 Method 5B.1 & 5B.3, Round 1 Method 5.9 front-month VRP concentration)
Method name: Square-Root Time Decay by Expiry (`t -> 0`), Moneyness Decay Divergence & Near-Expiry Gamma/Theta Hazard
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 5 ("Time to Expiration", pdf p. 108), Ch. 7 ("The Theta", pdf pp. 168–172), Ch. 9 ("Risk Measurement II — Theta & Gamma", pdf pp. 217–222, 229–236, Figs. 9-8 to 9-11, 9-18 to 9-22), Ch. 18 ("The Theta & Maximum Gamma/Theta/Vega", pdf pp. 513–516)
What it claims to identify or do: Quantifies exact daily option time decay as a function of days-to-expiration `t` and moneyness (ATM vs ITM/OTM), showing why ATM decay accelerates toward infinity as `t -> 0` while ITM/OTM decay slows toward zero — governing optimal DTE selection for directional buyers vs sellers.
Exact rule:
  1. EXACT DISCRETE ATM TIME-DECAY FORMULA (Ch. 9, pdf p. 222 — visually verified):
     - Because ATM option value scales with `sqrt(t)` (where `t` = days to expiration), one day later at `t - 1`:
       `TV_{t-1} = TV_t * sqrt((t - 1) / t)`
       `Daily_Theta_ATM(t) = TV_t * [1 - sqrt((t - 1) / t)]`
     - Exact Decay Acceleration Schedule (author's numerical example `pdf p. 170–171` & `p. 222`):
       * At `t = 90` days (3 months): loses `1 - sqrt(89/90) = 0.56%` of TV/day (`theta ~ -0.03`).
       * At `t = 30` days (1 month): loses `1 - sqrt(29/30) = 1.68%` of TV/day (`TV=2.50 -> theta = -0.042`).
       * At `t = 21` days (3 weeks): loses `2.41%` of TV/day (`theta ~ -0.06`).
       * At `t = 3` days: loses `1 - sqrt(2/3) = 18.35%` of TV/day (`theta ~ -0.16`).
       * At `t = 1` day (`0DTE` / expiration day): loses `1 - sqrt(0/1) = 100%` of remaining TV in one session!
  2. EXACT CONTINUOUS DRIFTLESS VOLATILITY-DECAY THETA (Ch. 18, pdf p. 514 — visually verified):
     - `Theta_vol = -[ S * exp((b - r) * t) * n(d_1) * sigma ] / (2 * sqrt(t))`
     - Notice exact scaling laws:
       * Proportional to `S` and `sigma` (doubling IV doubles ATM theta, `pdf p. 221`).
       * Inversely proportional to `sqrt(t)` -> ATM theta explodes toward `-infinity` as `t -> 0`!
  3. CRITICAL MONEYNESS DECAY DIVERGENCE AS `t -> 0` (Ch. 9, Figs. 9-9 & 9-10, pdf pp. 218–219):
     - Early in an option's life (far DTE): ITM, ATM, and OTM options decay at similar daily rates.
     - Late in an option's life (near expiry, e.g., `0DTE–7DTE`):
       * **ATM options:** Theta and Gamma **ACCELERATE sharply toward infinity** as `t -> 0`.
       * **ITM and OTM options:** Theta and Gamma **DECELERATE and flatten toward zero** as `t -> 0` (deltas snap quickly to 100 or 0; charm peaks near `20` and `80` deltas, Fig. 9-7 `pdf p. 215`!).
     - Actionable Layer 5 Expiry Selection Rule:
       * **Short-horizon DIRECTIONAL BUYERS (1–3 day hold, e.g., FOMC / macro / ToM / RSI(2)):** If buying single options instead of spreads/underlying, DO NOT buy `0DTE–3DTE` ATM options where `18%–100%` of premium evaporates per day! Either (a) move out in expiry (`14–45 DTE`, cutting daily theta burn by `5x–10x`, while accepting higher vega exposure), OR (b) step deep-ITM (`>= 70–80 delta`, low extrinsic/theta), OR (c) convert to a vertical spread (Method 5B.3) to offset theta!
       * **Short-horizon VOLATILITY SELLERS (subject to Sinclair's overnight/weekend rule 4.30):** Concentrate short-theta legs in short-dated ATM options where `1 - sqrt((t-1)/t)` is steepest, strictly capping gamma with wings!
  4. NEAR-EXPIRY LOW-VOLATILITY DANGER WARNING & MODEL BREAKDOWN (Ch. 5 pdf p. 108; Ch. 9 pdf p. 236):
     - ATM gamma rises BOTH as `t -> 0` AND as `sigma -> 0` (`Gamma_ATM ~ 1 / (S * sigma * sqrt(t))`).
     - Natenberg's explicit warning (`pdf p. 236`): **"At-the-money options close to expiration in a low-volatility environment are among the riskiest options that one can trade"** — deltas whip violently between 0 and 100 on tiny ticks, and BSM theoretical values/deltas become unreliable very close to expiration (`pdf p. 108`).
Timeframes it applies to: `0DTE` through `90+ DTE` expiry selection across SPY / SPX options.
Inputs needed: Option `t` (days/hours to expiry), strike `X`, spot `S`, implied volatility `sigma`, BSM Greeks (`Delta`, `Gamma`, `Theta`, `Charm`, `Color`).
Parameters the author leaves open: Exact DTE cutoff where directional buyers should stop using ATM options (not specified as a single universal day count -> [Suggestion: test `0DTE` vs `5–7 DTE` vs `21–30 DTE` vs `60–80 delta ITM` vs linear `SPY`/`MES` on every passing multi-day Layer 4 setup on 2016–2023]).
How the author says to confirm it: Compute daily fractional decay `1 - sqrt((t-1)/t)` and charm/color sensitivity across candidate DTEs before assigning an option expiry to a Layer 4 setup's holding horizon.
Author's claimed result, if any: Exact Black-Scholes mathematical properties (verified against `pdf pp. 218–222, 514`).
How it could be measured:
  - On any passing Layer 4 setup (e.g., FOMC 2-day drift, ToM 4-day drift, RSI(2) 2–5 day bounce), compare net P&L, Sharpe, and theta drag across `1DTE/2DTE ATM`, `14DTE ATM`, `30DTE ATM`, `14DTE 75-delta ITM`, and `SPY/MES` shares/futures.
Conflicts:
  - What is already disproven here: Confirms why `SPEC` Layer 6/8 0DTE ATM option tests bled money relentlessly (`-$5` to `-$6/trade`).
  - What is genuinely different: Gives the exact `1 - sqrt((t-1)/t)` decay curve and moneyness-divergence rule so Layer 5 chooses expiry `T` systematically to match Layer 4 holding horizon `dt` rather than defaulting to `0DTE ATM`.
```

---

### Method 5B.3 — Spreads vs Naked Options for Short-Horizon Directional Views: Vertical Spread ATM-Anchor Rule & Non-Inverting Delta Guarantee

```
Layer: 5 (cross-ref Round 1 Methods 5.1, 5.11–5.12, Layer 5 Methods 5B.1–5B.2)
Method name: Directional Vertical Spread Selection (Non-Inverting Delta Guarantee & IV-Driven ATM-Anchor Rule)
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 12 ("Bull and Bear Spreads — Naked Positions, Ratio Spreads, Butterflies/Calendars, Vertical Spreads", pdf pp. 320–346, Figs. 12-1 to 12-13)
What it claims to identify or do: Establishes exact structural rules for choosing between naked options, ratio/butterfly/calendar directional spreads, and vertical debit/credit spreads for a directional view — proving why only vertical spreads preserve directional delta polarity under all market conditions and specifying which strikes to pick based on `IV vs RV_hat`.
Exact rule:
  1. WHY NAKED DIRECTIONAL OPTIONS HAVE LOW MARGIN FOR ERROR (Ch. 12, pdf p. 320):
     - Naked long calls/puts require BOTH right direction AND speed fast enough to beat theta + IV drop.
     - Naked short puts/calls collect theta but carry unlimited adverse gap risk.
  2. WHY RATIO SPREADS, BUTTERFLIES & CALENDARS FAIL AS PURE DIRECTIONAL TRADES — DELTA INVERSION HAZARD (Ch. 12, Figs. 12-1 to 12-4, pdf pp. 321–327):
     - Bullish ratio spread (`+2 ATM / -3 OTM`, `-Gamma`): if market rallies too fast, delta INVERTS from `+28` to `-100` (you lose on a big win!).
     - Bullish backspread (`+3 OTM / -1 ATM`, `+Gamma`): if time passes or IV falls, delta INVERTS from `+28` to `-25`!
     - Bullish OTM butterfly (`+105/-2x110/+115`) or OTM calendar (`+Jun 110 / -Apr 110`): if underlying rallies past `110`, delta INVERTS negative!
     - Structural Law: Ratio spreads, butterflies, and calendars are **volatility trades first, directional trades second** — do NOT use them for pure directional Layer 4 setups!
  3. VERTICAL SPREAD NON-INVERTING DELTA GUARANTEE (Ch. 12, pdf pp. 327–331):
     - Buy lower strike + sell higher strike (same expiry, both calls OR both puts) -> ALWAYS positive delta (`bullish`) under ALL price/time/vol states!
     - Buy higher strike + sell lower strike (same expiry, both calls OR both puts) -> ALWAYS negative delta (`bearish`) under ALL price/time/vol states!
     - Bounded payoff at expiry: `[0, K_high - K_low]`, capping downside risk (unlike futures/shares) while neutralizing a large share of vega and theta drag (unlike naked options).
  4. NATENBERG'S EXACT ATM-ANCHOR STRIKE SELECTION RULE FOR VERTICAL SPREADS (Ch. 12, pdf pp. 334–339):
     - Because the ATM (strictly at-the-forward) option has the highest point sensitivity to volatility (maximum Vega):
       * **WHEN IMPLIED VOLATILITY IS LOW (`IV < RV_hat` — options are cheap):**
         **BUY the ATM strike** and sell the OTM strike!
         - Bullish: Buy ATM Call / Sell OTM Call (e.g., `100/105` bull call debit spread -> `+Gamma`, `-Theta`, `+Vega`; cheaper entry, smaller loss if wrong, larger profit if market moves strongly; REQUIRES movement to win).
         - Bearish: Buy ATM Put / Sell OTM Put (e.g., `100/95` bear put debit spread).
       * **WHEN IMPLIED VOLATILITY IS HIGH (`IV > RV_hat` — options are expensive, ~85% of S&P 500 days!):**
         **SELL the ATM strike** and buy the ITM (or further OTM) protective strike!
         - Bullish: Buy ITM Call / Sell ATM Call (`95/100` deep bull call debit spread) OR equivalently Sell ATM Put / Buy OTM Put (`100/95` bull put credit spread) -> `-Gamma`, `+Theta`, `-Vega`; profits BOTH if market rises AND if market sits still at ATM!
         - Bearish: Sell ATM Call / Buy OTM Call (`100/105` bear call credit spread) OR Buy ITM Put / Sell ATM Put (`105/100` bear put spread).
     - Generalized Strike-Distance Rule (`pdf p. 339`): Even for OTM/ITM verticals away from spot, when `IV` is low buy the strike CLOSER to ATM; when `IV` is high sell the strike CLOSER to ATM!
  5. EXPIRY & WIDTH CALIBRATION (Ch. 12, pdf pp. 332–333, Fig. 12-7):
     - Choose expiration `T` strictly longer than the Layer 4 setup's expected move horizon `dt` (matching liquidity!).
     - Wider strike width `(K_high - K_low)` increases spread delta, max profit, and max loss; scale total directional exposure via `Net_Delta = N_spreads * Spread_Delta`.
     - Maximum gamma, vega, and theta of a vertical spread occur just OUTSIDE the two strikes (`just below K_low` or `just above K_high`, Figs. 12-10 to 12-13, `pdf p. 340`).
Timeframes it applies to: Short-horizon (`1DTE–5DTE`) through multi-week (`14DTE–45DTE`) directional SPY/SPX trades.
Inputs needed: Layer 4 directional signal (`Bull` / `Bear`) & expected horizon `dt`, Layer 3 volatility comparison (`IV` vs `RV_hat`, e.g., Round 1 Method 3.38 ensemble), option chain strikes & bid/ask spreads.
Parameters the author leaves open: Exact strike width `(K_high - K_low)` in dollars or delta-difference (`e.g., 50d/25d` vs `50d/30d`), exact call-debit vs put-credit choice (equivalent in European SPX; check bid-ask liquidity & American dividend early-exercise on SPY, Method 8B.3!), and exact `IV - RV_hat` cutoff switching from `Buy-ATM` to `Sell-ATM`. [Suggestion: test `IV - RV_hat > 0 -> Sell ATM / Buy 25d wing (credit spread)` vs `IV - RV_hat <= 0 -> Buy ATM / Sell 25d wing (debit spread)` vs linear `SPY/MES` on every passing Layer 4 setup.]
How the author says to confirm it: Check theoretical edge `Theoretical_Spread_Value(RV_hat) - Market_Spread_Price(IV) > 0` AND verify spread delta matches intended directional exposure without inverting across `+/- 2 SD` moves.
Author's claimed result, if any: Analytical pricing tables (`pdf pp. 335–337`) prove that at identical `+20` delta, `100/105` call spread yields `+$0.10` positive edge when IV is cheap (`20%` vs `25%` RV) while `95/100` loses `-$0.15`, and the exact opposite holds when IV is rich (`30%` vs `25%` RV: `95/100` yields `+$0.10` edge while `100/105` loses `-$0.06`) (verified math).
How it could be measured:
  - On every passing Layer 4 SPY setup (2016–2023), benchmark 4 instruments net of real bid-ask spreads: (1) linear `SPY/MES`, (2) naked ATM option, (3) static ATM/OTM debit vertical, and (4) Natenberg's IV-switched vertical (`IV <= RV_hat` Buy-ATM debit vs `IV > RV_hat` Sell-ATM credit).
Conflicts:
  - What is already disproven here: Round 1 `SPEC` showed naive long 0DTE ATM options lost money everywhere.
  - What is genuinely different: Directly solves the VRP drag problem for directional setups on SPY/SPX (where `IV > RV` ~85% of the time!) by switching from buying ATM debit spreads to **selling ATM credit spreads** (`+Theta`, `-Vega`, positive edge even if SPY drifts sideways!) while keeping capped risk and non-inverting directional delta!
```

---

### Method 5B.4 — Volatility Spread Selection Matrix, Position Breakeven IV, Volga Convexity & `Gamma/Theta` Efficiency Ratio

```
Layer: 5 (cross-ref Round 1 Methods 5.9–5.10 Sinclair short-vol structuring, Layer 5 Method 5B.3)
Method name: Natenberg Volatility Spread Matrix, Breakeven IV, Volga Risk & Gamma/Theta Efficiency Ratio
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 7 ("Interpreting the Risk Measures", pdf p. 181), Ch. 11 ("Choosing an Appropriate Strategy", pdf pp. 303–313), Ch. 13 ("Risk Considerations — Volatility Risk, Practical Considerations, Efficiency", pdf pp. 349–376, Figs. 13-1 to 13-9)
What it claims to identify or do: Ranks competing volatility structures (straddles/strangles, ratio spreads, butterflies/condors, calendars, diagonals) normalized to equal theoretical edge using breakeven IV, Volga convexity, leg-execution friction, and the `|Gamma / Theta|` efficiency ratio.
Exact rule:
  1. PRIMARY VEGA-SIGN SELECTION RULE (Ch. 11, pdf pp. 303, 312):
     - If `IV < RV_hat` (options cheap) -> choose POSITIVE VEGA spreads: Long Straddles/Strangles, Short Butterflies/Condors, Long Backspreads (long more than short), Long Calendar Spreads (especially when IV is low and expected to rise, `pdf p. 312`).
     - If `IV > RV_hat` (options rich) -> choose NEGATIVE VEGA spreads: Short Straddles/Strangles, Long Butterflies/Condors, Short Ratio Spreads (sell more than buy), Short Calendar Spreads (when IV is high and expected to fall).
  2. EQUAL-EDGE RISK NORMALIZATION PROTOCOL (Ch. 13, Figs. 13-2 to 13-3, pdf pp. 353–354):
     - NEVER compare raw 1-lot spreads on theoretical edge alone — scale candidate spreads to **identical initial theoretical dollar edge**, then compare their risk profiles across:
       (a) **Position Breakeven (Implied) Volatility (`IV_BE`, Ch. 7 pdf p. 181 & Ch. 13 pdf p. 357):**
           `IV_BE ≈ sigma_model + (Theoretical_Edge / Position_Vega)` (more precisely solve `P&L(IV_BE) = 0`). Larger `|IV_BE - sigma_model|` = larger volatility margin for error.
       (b) **Volga (Vega Convexity, Ch. 13 Fig. 13-5, pdf pp. 358–359):**
           * Straddle: `Volga ≈ 0` (linear vega loss if IV explodes).
           * Short Ratio Spread: **NEGATIVE Volga** (vega gets MORE negative as IV rises -> accelerating loss in crashes, and profit stalls as IV falls!).
           * Long Butterfly / Condor: **POSITIVE Volga** (capped loss as IV explodes, accelerating profit as IV collapses — superior tail-vol convexity, though 3–4 legs incur higher bid-ask friction and require larger contract count for equal edge, `pdf p. 360`!).
       (c) **Straddle / Strangle Risk Warning (`pdf p. 365`):** Straddles and strangles (BOTH long and short!) are the **riskiest of all spreads** with the smallest margin for error — long straddles bleed steady theta if quiet; short straddles face unlimited gap ruin.
  3. GAMMA/THETA EFFICIENCY RATIO (Ch. 13, pdf pp. 375–376 — visually verified + PRINT TYPO FIXED!):
     - For same-expiration volatility spreads normalized to comparable theoretical edge, compute:
       `Efficiency = |Gamma / Theta|`
     - **VERIFIED PRINT ERRATUM (`pdf p. 375` vs `p. 376`):** On `p. 375`, Natenberg prints a typo saying negative-gamma/positive-theta traders want `|Gamma / Theta|` "as large as possible"; on `p. 376` he corrects it in the actual table (`Spread 3 butterfly = 925 < Spread 1 straddle = 959 < Spread 2 ratio = 1,212 -> Spread 3 is best`):
       * **LONG Gamma / NEGATIVE Theta:** MAXIMIZE `|Gamma / Theta|` (most curvature per dollar of daily theta rent).
       * **SHORT Gamma / POSITIVE Theta:** MINIMIZE `|Gamma / Theta|` (least adverse gamma risk per dollar of daily theta collected; equivalently MAXIMIZE `|Theta / Gamma|`).
     - Scope Limit (`pdf p. 376`): Valid ONLY when all legs share the SAME expiration (for calendars/diagonals across expirations, vega and term-structure skew dominate).
Timeframes it applies to: Same-expiry and multi-expiry option spread construction (`1DTE–60DTE` on SPY/SPX).
Inputs needed: Option chain prices & BSM Greeks (`Edge`, `Gamma`, `Theta`, `Vega`, `Volga`) across candidate structures, forecast `RV_hat`.
Parameters the author leaves open: Minimum tradeable leg count vs liquidity threshold (`pdf p. 360`: butterflies need larger size to match straddle edge, increasing commissions/slippage). [Suggestion: always include exact round-trip bid-ask cost across all 2/3/4 legs inside `Net_Edge = Theoretical_Edge - Spread_Cost` BEFORE equal-edge scaling and efficiency ranking!]
How the author says to confirm it: Plot P&L against BOTH underlying price (`+/- 2 SD`, Fig. 13-4) AND implied volatility (`+/- 10` vol pts, Fig. 13-5) AND time elapsed (Fig. 13-9) at equal theoretical edge before selecting a spread.
Author's claimed result, if any: Worked multi-spread comparison (`Figs. 13-2 to 13-9`, `pdf pp. 353–376`) demonstrates Long Butterfly achieves lowest `|Gamma / Theta|` (`925` vs `959` straddle / `1,212` ratio) and positive Volga protection, while warning 3-leg execution friction can offset theoretical superiority (analytical model demonstration).
How it could be measured:
  - On SPY/SPX short-vol candidates (e.g., Round 1 Method 4.30 overnight/weekend VRP or 4.32 VIX contango), compare equal-edge Short Straddle vs Long Iron Butterfly vs Iron Condor net of actual multi-leg bid-ask spreads on 2016–2023.
Conflicts:
  - Directly reinforces Sinclair (Round 1 Method 5.9) on butterfly/condor leg-friction trade-offs while adding Natenberg's exact `|Gamma / Theta|` efficiency ranking and Volga convexity diagnosis.
```

---

### Method 5B.5 — Option Leverage (`Lambda`), Liquidity / Bid-Ask Frontier & Hedgeable Underlying Price Anchor

```
Layer: 5 (cross-ref Layer 7 Method 7.6 Sinclair 1-lot fishing, Layer 5 Methods 5B.1–5B.3)
Method name: Option Elasticity (`Lambda`), Strike/Expiry Liquidity Frontier & Underlying Bid/Ask Valuation Anchor
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 5 ("Underlying Price", pdf p. 109), Ch. 9 ("Lambda", pdf pp. 237–239, Figs. 9-23 & 9-24), Ch. 13 ("Liquidity", pdf pp. 380–382, Fig. 13-17 SPX bid-ask & volume table)
What it claims to identify or do: Defines exact option percentage-leverage (`Lambda`), maps where option bid-ask spreads and volumes are tightest on SPX/SPY chains, and eliminates hidden pricing bias by anchoring option theoretical valuation to the actionable underlying bid/ask rather than stale last-trade prints.
Exact rule:
  1. OPTION ELASTICITY / LEVERAGE (`Lambda`, Ch. 9, pdf pp. 237–239):
     - `Lambda = Delta_decimal * (S / TV)`  (percentage change in option price per 1% change in underlying `S`).
     - Properties: Highest for OTM options close to expiration in low volatility; falls as IV or DTE rises.
     - Practical Liquidity Veto (`pdf p. 239`): Maximizing theoretical `Lambda` via cheap far-OTM near-expiry options frequently fails in live markets because percentage bid-ask spread `(Ask - Bid) / Mid` explodes on low-priced OTM options!
  2. SPX / SPY LIQUIDITY & BID-ASK FRONTIER (Ch. 13, pdf pp. 380–382, Fig. 13-17):
     - Empirical option microstructure rule: **The tightest bid-ask spreads and highest volumes ALWAYS concentrate in short-term options that are ATM or slightly OTM.**
     - Bid-ask spreads widen and liquidity drops steeply as you move to (a) back-month expirations or (b) deep-ITM options (deep-ITM long-dated options can go untraded for long stretches, trapping traders until expiration!).
     - Layer 5 Selection Rule: For any short-horizon directional or spread trade where early exit is planned, restrict strikes to liquid front/near-month ATM or moderately OTM/ITM strikes (or substitute put-call-parity OTM equivalents — e.g., use liquid OTM puts/spreads instead of illiquid deep-ITM calls!).
  3. ACTIONABLE UNDERLYING BID/ASK PRICING ANCHOR (Ch. 5, pdf p. 109):
     - NEVER evaluate theoretical option fair value or edge off the stale last-trade underlying price when the underlying has a non-zero bid-ask spread:
       * Long-delta option trade (buying calls / selling puts -> hedged by selling underlying): anchor BSM `S` to the **underlying BID**.
       * Short-delta option trade (selling calls / buying puts -> hedged by buying underlying): anchor BSM `S` to the **underlying ASK**.
       * (On penny-wide `SPY` / 1-tick `ES`, midpoint is acceptable for speed; on wider quotes or fast volatility bursts, enforce side-specific anchor.)
Timeframes it applies to: Real-time option chain screening and pre-trade pricing across all SPY / SPX expirations.
Inputs needed: Full option chain `(Bid, Ask, Volume, OpenInterest)`, BSM `Delta` and `TV`, live underlying `Bid` / `Ask`.
Parameters the author leaves open: Exact maximum allowable relative bid-ask spread `(Ask - Bid) / Mid` or dollar spread filter to reject illiquid strikes (not specified numerically by Natenberg). [Suggestion: require option `(Ask - Bid) / Mid <= 5%` (or `<= $0.05` on SPY / `<= $0.50` on SPX) AND `min(BidSize, AskSize) > 0` before admitting any strike into Layer 5 backtests.]
How the author says to confirm it: Inspect live bid-ask width and daily contract volume across strikes/maturities (as in Fig. 13-17 SPX table) before committing to multi-leg or deep-ITM structures.
Author's claimed result, if any: Illustrated on March 1, 2010 CBOE SPX option chain (Fig. 13-17, `pdf pp. 382–384`) confirming narrowest spreads and highest volume in front-month ATM/slightly-OTM contracts (empirical snapshot).
How it could be measured:
  - In Layer 5 SPY/SPX option backtests, log exact `(Ask - Bid) / Mid` and round-trip spread drag by strike delta (`0.15d..0.85d`) and DTE (`0DTE..45DTE`) to identify the exact liquid sweet spot where real execution cost is minimized.
Conflicts:
  - Creates a direct trade-off with Sinclair Method 5.11 (which favors deep-ITM calls `80–90 delta` to dodge VRP drag) — Natenberg warns deep-ITM options have wider bid-ask spreads; therefore, test whether **liquid ATM/OTM credit spreads** (Method 5B.3) beat **deep-ITM naked options** net of real SPX/SPY bid-ask spreads!
```

---

### Method 5B.6 — Skew-Adjusted Delta, Equity Spot-Vol Real-World Delta Shift, Vega-Neutral Skew/Kurtosis Spreads & Butterfly-Implied Probabilities

```
Layer: 5 (cross-ref Round 1 Methods 5.10 & 5.12 Sinclair skew premium, Layer 3 Method 3.39 SKEW regime)
Method name: Skew-Adjusted Risk Measures, Real-World Equity Straddle Delta Bias & Butterfly-Implied Terminal Distribution
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 24 ("Volatility Skews — Skewed Risk Measures, Shifting the Volatility, Skewness and Kurtosis Strategies, Implied Distributions", pdf pp. 722–741, Figs. 24-12 to 24-22)
What it claims to identify or do: Corrects flat-volatility BSM deltas for floating equity-index skew and inverse spot-vol correlation, specifies vega-neutral skew/kurtosis option spreads, and extracts the market's exact implied probability distribution directly from butterfly prices.
Exact rule:
  1. SKEW-ADJUSTED ("FLOATING SKEW") DELTA CORRECTION (Ch. 24, pdf p. 722):
     - Under a floating equity investment skew (OTM puts carry higher IV than ATM), a `+1.00` move in spot `S` shifts an option along the skew curve, changing its IV by `dIV/dS`:
       `Delta_skew_adj = Delta_BSM + Vega * (dIV / dS)`
     - Example (`pdf p. 722`): A `-20` delta OTM put with `Vega = 0.10` whose IV rises `+0.5` vol pts when spot rises `+1.00` loses `-0.20` from BSM delta + gains `+0.05` from skew shift -> true effective delta = `-15`, NOT `-20`!
  2. REAL-WORLD SPOT-VOL CORRELATION DELTA BIAS ON EQUITY INDEX STRADDLES (Ch. 24, pdf pp. 725–726):
     - In equity indices (`SPY`/`SPX`), volatility moves INVERSELY to price (selloffs spike IV; rallies crush IV).
     - Therefore, a BSM "delta-neutral" **LONG ATM straddle** (`+50` call, `-50` put, `+Vega`) is actually **DELTA NEGATIVE** in the real world (profits disproportionately on selloffs due to IV expansion), and a **SHORT ATM straddle** (`-Vega`) is actually **DELTA POSITIVE** (hurt doubly on selloffs by both gamma and rising IV)!
     - Practical Rule: Account for spot-vol beta (`Vega * dIV_ATM/dS`) when hedging or sizing equity-index volatility trades!
  3. VEGA-NEUTRAL SKEW & KURTOSIS STRUCTURES (Ch. 24, pdf pp. 726–733):
     - Skew benchmark: `Skew_25d = IV(-25d put) - IV(+25d call)` (`pdf p. 722`); kurtosis sensitivity peaks near `-5d` puts and `+5d` calls.
     - Pure Skew Trade: Match `25d` put and `25d` call on **EQUAL VEGA** (not just equal delta!) + hedge net delta with underlying (`pdf p. 729`).
     - Pure Kurtosis Trade ("Dragonfly", `pdf pp. 730–731`): Buy/sell OTM strangle offset by opposite ATM straddle matched on **EQUAL VEGA** (when strangle vega = 1/2 straddle vega -> `2 × 1` ratio = dragonfly), isolating smile curvature from parallel IV shifts.
  4. MODEL-FREE IMPLIED TERMINAL PROBABILITY DISTRIBUTION FROM BUTTERFLIES (Ch. 24, pdf pp. 734–741, Figs. 24-18 to 24-21):
     - For evenly spaced strikes with increment `Delta_K` (e.g., `$1` or `$5` on SPY/SPX) and butterfly centered at strike `K` (`+1 (K - Delta_K) / -2 K / +1 (K + Delta_K)`):
       `Implied_Prob(S_T ≈ K) = [Butterfly_Price(K) * exp(+r * T)] / Delta_K`  (at `r = 0`: `Butterfly_Price(K) / Delta_K`).
     - Empirical Equity-Index Implied vs Realized Mismatch (`pdf pp. 739–740`, comparing FTSE/SPX implied distribution against S&P 500 2003–2012 histogram): Equity options imply higher odds of big DOWN moves and small UP moves, but **UNDERPRICE big UPWARD melt-up tails** relative to realized S&P 500 returns (confirming Sinclair's Anti-Broken-Wing warning!).
Timeframes it applies to: Real-time SPY/SPX Greeks adjustment and implied-distribution auditing across `1DTE–90DTE`.
Inputs needed: Full SPY/SPX option chain across strikes, BSM `Delta` and `Vega`, empirical spot-vol slope `dIV/dS`, butterfly mid-prices across consecutive strikes.
Parameters the author leaves open: Exact parametric/non-parametric model for estimating `dIV/dS` (Natenberg notes professional firms build custom skew-shift models while simpler traders may use skew for fair value and BSM for Greeks, `pdf p. 722`). [Suggestion: estimate trailing 60-day OLS beta of `Delta_IV_ATM` on `Delta_S / S` on SPY/VIX to compute real-world skew-adjusted delta `Delta_BSM + Vega * beta_spot_vol`.]
How the author says to confirm it: Backtest delta-hedging residual P&L variance using BSM delta vs skew-adjusted delta (`Delta_BSM + Vega * dIV/dS`), and compare butterfly-implied probabilities against empirical realized terminal return histograms.
Author's claimed result, if any: Analytical derivation + empirical S&P 500 (2003–2012) & FTSE 100 (March 2012) distribution comparison showing equity option skew systematically underprices right-tail upward rallies (analytical + empirical snapshot).
How it could be measured:
  - Compute butterfly-implied probabilities across SPY/SPX `1DTE` / `5DTE` / `30DTE` chains on 2016–2023 and compare against actual realized SPY returns over identical horizons to locate systematically underpriced/overpriced terminal regions!
Conflicts:
  - Directly reinforces Sinclair (Round 1 Method 5.12 Eq. 8.1) warning that trading risk reversals purely for skew changes requires neutralizing delta AND vega; adds Natenberg's exact butterfly-implied density extraction (`Butterfly_Price / Delta_K`).
```

---

### Method 5B.7 — Expiration Straddles (Long Near-Expiry Convexity Under Real-World Jump / Fat-Tail Discontinuity)

```
Layer: 5 (cross-ref Layer 5 Method 5B.1–5B.2, Round 1 Method 4.30 overnight vs intraday option decay & 4.31 FOMC)
Method name: Long Expiration ATM Straddles (Exploiting BSM Jump/Gap Underpricing Near Expiry)
Source: Sheldon Natenberg, Option Volatility and Pricing, 2nd ed., McGraw-Hill Education (2014), Ch. 23 ("Models and the Real World — Trading Is Continuous, Expiration Straddles, Skewness and Kurtosis", pdf pp. 688–697, Figs. 23-8a & 23-11)
What it claims to identify or do: Identifies the specific exception where buying cheap near-expiry ATM straddles (held UNHEDGED to expiration) offers positive asymmetric convexity when sellers over-discount time premium and BSM ignores discontinuous market gaps and leptokurtic fat tails.
Exact rule:
  1. WHY BSM UNDERPRICES NEAR-EXPIRY CONVEXITY (Ch. 23, pdf pp. 688–697):
     - BSM assumes continuous lognormal price paths (zero gaps, zero excess kurtosis).
     - Real S&P 500 daily returns (2003–2012, `n = 2,535`, `mean = +0.0296%`, `SD = 1.31%`, Fig. 23-8a & 23-11 `pdf pp. 694–697`) exhibit massive **excess kurtosis = 10.415** (fat tails: max up `+11.58%` = `8.84 sigma`, max down `-9.03%` = `6.75 sigma`, both "impossible" under normal distributions!).
     - Consequently, selling large ATM options right before expiration exposes sellers to catastrophic unhedgeable gap losses that BSM fails to price.
  2. LONG EXPIRATION STRADDLE RULE (Ch. 23, pdf pp. 688–690):
     - Entry Condition: Near expiration (e.g., `1–3` trading days remaining, or ahead of potential discontinuous gap/intraday volatility bursts) AND market ATM straddle trades **BELOW** theoretical BSM fair value computed at baseline realized volatility (`Market_Price < BSM_Value(RV_hat)`, e.g., `$0.65` vs `$0.75` BSM when eager theta-sellers depress front-end IV!).
     - Structure: Buy ATM straddle (`+1 ATM Call, +1 ATM Put`) in small, strictly affordable size (roulette-table analogy: expect to lose on the majority of individual trades, winning big on occasional jump/gap days!).
     - Management Rule (`pdf p. 689`): **DO NOT attempt to dynamically delta-hedge** expiration straddles — near expiration BSM deltas are too unstable and unreliable; hold unhedged to expiration (or target exit) to capture full discontinuous jump payoff.
Timeframes it applies to: Short-dated near-expiry windows (`0DTE` intraday RTH only — aligning with Muravyev & Ni's `+0.3%/day` positive intraday delta-hedged option return! — or `1–3 DTE` when market IV drops below forecast `RV_hat`).
Inputs needed: Near-expiry SPY/SPX ATM call & put ask prices, ensemble realized volatility forecast `RV_hat` (Round 1 Method 3.38) / frozen Layer 1 TOD RV, VIX / IV term structure.
Parameters the author leaves open: Exact minimum discount `(BSM(RV_hat) - Ask) / BSM(RV_hat)` required to trigger entry, exact DTE (`0DTE` intraday vs `1–3 DTE`), and exact per-trade premium risk cap (not specified numerically by Natenberg). [Suggestion: test strictly on RTH intraday 0DTE (`09:35 -> 15:55 ET`, avoiding overnight `-1.0%` decay!) ONLY on days where morning 0DTE ATM IV < trailing Layer 1 TOD realized vol (or ahead of unpriced intraday catalyst regimes), sized at <= 0.25%–0.50% equity max loss!]
How the author says to confirm it: Evaluate long-run multi-trade expectancy (mean return and positive skewness across >= 100 trials, NOT single-trade win rate, since win rate is explicitly < 50%!).
Author's claimed result, if any: Empirical S&P 500 2003–2012 distribution proves excess kurtosis = 10.415 (`+11.58%` = `8.84 sigma`, `-9.03%` = `6.75 sigma`); qualitative expectancy argument for buying underpriced expiration straddles (no historical strategy backtest — author's claim, unverified).
How it could be measured:
  - On SPY/SPX 2016–2023 (using real bid/ask option quotes): test buying `0DTE` ATM straddles at `09:35 ET` (or `1–3 DTE` straddles) ONLY when `IV_ATM < RV_hat` (vs unconditional buying, which already loses due to VRP), measuring net expectancy, win rate, skew, and tail payoff.
Conflicts:
  - What is already disproven here: `SPEC` (line 46) proved ALWAYS-long 0DTE ATM options lose `$5–$6/trade` unconditionally.
  - What is genuinely different: Restricts long near-expiry straddles strictly to **cheap-IV regimes (`IV < RV_hat`)** where theta-sellers misprice jump risk, AND pairs cleanly with Sinclair Method 4.30 (`+0.3%/day` positive intraday vs `-1.0%` negative overnight option return!).
```


---

## PART II — TRADE-PLAN CONSTRUCTION, STOP/TARGET GEOMETRY & INDICATOR HYGIENE (ADAM GRIMES, 2012)

---

### Method 5B.8 — Volatility-Calibrated Initial Stop Floor (`2–4× ATR`), Three S/R Stop Zones, MTF `sqrt(k)` Scaling & Limit-Order Adverse-Selection Plan

```
Layer: 5 (cross-ref Layer 4 Methods 4B.11–4B.16, Layer 6 frozen risk sizing, Layer 8 Method 8B.8 anti-widening rule)
Method name: Volatility-Calibrated Initial Stop Floor (`2–4× ATR`), Three S/R Stop Zones, MTF `sqrt(k)` Scaling & Execution/Adverse-Selection Plan
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 1 (MTF `3–5×` & `sqrt(TF_2/TF_1)` scaling), Ch. 4 ("The Dark Secret of Support and Resistance", "Expected Value around Support and Resistance", "Stop Placement for Support and Resistance", "Special Dangers of Clean Support/Resistance"), Ch. 6 ("Pullback — Stop", limit-order adverse selection), Ch. 8 ("Placing the Initial Stop", "Practical Tips on Execution")
What it claims to identify or do: Establishes mathematically sound initial stop-distance floors, multi-timeframe stop/target scaling, S/R stop-cluster avoidance, and execution-order selection rules so trade plans respect baseline market noise, avoid random-walk expected-value illusions, and control limit-order adverse selection and bid-ask drag.
Exact rule:
  1. HARD INITIAL STOP & FIXED-RISK SIZING PRINCIPLE (Ch. 6 & Ch. 8):
     - Every trade MUST define an exact hard initial stop `Stop_0` BEFORE entry, setting unit risk `R_per_share = |Entry - Stop_0|`.
     - Size every trade to constant dollar risk `Q = DollarRisk / R_per_share` ("there is no such thing as a 'low risk' trade" — tight stops simply force larger share size and higher stop-out probability, preserving the same expected loss under random noise while multiplying spread/commission costs!).
  2. VOLATILITY-BASED STOP FLOOR (`2–4× ATR`, Ch. 8):
     - Reject fixed-percentage stops (e.g., `10%`) across differing volatility regimes (e.g., `3%` vs `9%` average daily range stocks — `10%` is within 1 day's noise on a `9%` ADR stock!).
     - **ATR Distance Guideline:** *"As a rough guideline, it would be very unusual to set an initial stop that is less than two Average True Ranges (ATRs) from the current price, and the initial stop may sometimes be more than four ATRs away from the current price."* (ATR lookback period: `not specified`.)
     - Add small random "jitter" offset beyond obvious chart levels so stops do not sit inside crowd stop-run clusters.
  3. THREE S/R STOP ZONES (Ch. 4 Fig. 4.8):
     - **Stop B (1 tick beyond exact extreme):** Respects pattern geometry, but sits directly in the crowd stop cluster (high slippage / Wyckoff spring washout hazard). Explicitly **AVOID placing stops `2–3` ticks beyond the extreme** — if price hits the low, it will almost always sweep `2–3` ticks past into accelerating momentum and worst slippage!
     - **Stop C (wide offset beyond noise cluster):** Survives springs/stop-runs, at the cost of smaller share size and worse exit if a genuine breakdown occurs.
     - **Stop A (inside support, where hitting A strongly implies B will break):** Virtually eliminates stop-cluster slippage by exiting ahead of the crowd trigger.
     - **Clean-Level Hazard:** Multi-touch "clean" S/R lures traders into oversized tight-stop positions -> when violated, stop-cascade slippage can produce losses several multiples of intended `1R`!
  4. MULTI-TIMEFRAME `sqrt(k)` VERTICAL SCALING (Ch. 1):
     - Relate adjacent timeframes (LTF / Trading TF / HTF) by factor `k in [3, 5]`.
     - When adapting a setup's stop/target distance from timeframe `TF_1` to `TF_2`, scale vertical price distances by `sqrt(TF_2 / TF_1)` (diffusive volatility scaling).
  5. RANDOM-WALK EV & HIDDEN-BAR S/R SANITY CHECK (Ch. 4):
     - High reward/risk geometry (e.g., `10:1` target-to-stop) produces `~9%` win rate and `EV = 0` on a random walk; tight stops NEVER create statistical edge by themselves.
     - Audit S/R levels against randomly placed lines drawn on hidden-bar charts ("Dark Secret of Support and Resistance", Ch. 4) to verify levels produce non-random expectancy.
  6. EXECUTION & ADVERSE-SELECTION DISCIPLINE (Ch. 6 & Ch. 8):
     - **Marketable Limit Orders:** Default to marketable limit orders (buy limit at/above ask; sell limit at/below bid) instead of pure unprotected market orders (reserve pure market orders strictly for urgent stop-loss exits).
     - **One-Side Limit Rule:** Execute at least ONE leg (entry OR profit-taking exit) on a passive limit order to avoid paying the full bid-ask spread twice (vital on short timeframes — e.g., `0.02` spread on `0.10` target/stop turns `+0.10/-0.10` into `+0.06/-0.14`!).
     - **Limit-Order Adverse Selection Accounting:** Backtests and trade plans using passive limit entries MUST model that limit entries fill 100% of losing trades while missing runaway winning trades that never retrace to the limit price.
Timeframes it applies to: All trade plans (`SPY`/`MES` swing and intraday); especially critical on intraday timeframes where spread drag and noise-level stops dominate.
Inputs needed: Entry price, `ATR` on trading timeframe, structural swing pivot levels, bid-ask spread, target timeframe ratio `TF_2 / TF_1`.
Parameters the author leaves open: Exact ATR lookback period (`not specified`), exact jitter offset size (`not specified`), exact inside-support offset for Stop A (`not specified`), and exact limit price cap for marketable limit orders (`not specified`). [Suggestion: enforce hard stop floor `>= 2.0 * ATR_14` on swing setups (or `>= 1.5–2.0 * ATR` intraday scaled by `sqrt(TF_2/TF_1)`), enter via marketable limit `±1–2` ticks, and take `1R` profits passively on limit orders.]
How the author says to confirm it: Backtest stop widths across a grid (`1×`, `2×`, `3×`, `4× ATR`) measuring both win rate, transaction-cost drag from re-entries, and realized slippage vs intended `1R`; explicitly simulate limit-entry fill bias (only filling when price trades strictly *through* the limit price, Ch. 8!).
Author's claimed result, if any: Empirical snapshot of 500 active stocks (April 1, 2011) showing typical ADR `< 3%` vs volatile stocks `>= 9%` (justifying ATR-scaled stops over fixed `%`); analytical random-walk proof (`10:1` R:R -> `~9%` win rate -> `EV = 0`) and worked `0.02` spread-drag illustration (`+0.06 / -0.14`).
How it could be measured:
  - Across all candidate Round 2 Layer 4 SPY/MES setups (`2016–19` -> `2020–23`), run sensitivity sweeps on initial stop width (`1×`, `2×`, `3×`, `4× ATR`) and compare passive-limit vs marketable-limit entries strictly enforcing trade-through fill simulation!
Conflicts:
  - Directly explains why Round 1's tight-stop 15m SPY/MES reversal rules bled out after costs (`-0.38 bp` on `2016–19`) and reinforces Layer 5 Method 5B.1 (underlying-first before options).
```

---

### Method 5B.9 — Structural Target Ladder: Conservative Swing Pivot, Measured Move Objective (`AB = CD`), Risk-Multiple Scaling & Queue-Priority Limit Rules

```
Layer: 5 (cross-ref Layer 4 Methods 4B.11–4B.14, Layer 8 Method 8B.6 partial profit-taking ladder)
Method name: Structural Target Ladder (Conservative Pivot, Measured Move Objective `AB = CD`, Risk-Multiple Reconciliation & Queue-Priority Limit Placement)
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 3 ("Measured Move Objective"), Ch. 6 ("Profit Target" across all templates), Ch. 8 ("Trade Management" intro — signal horizon matching, "Setting Price Targets", "Fixed Profits at Risk Multiples", "Market Structure Targets")
What it claims to identify or do: Aligns profit targets with the empirical decay horizon of the entry signal, prevailing swing volatility (`AB = CD`), visible market-structure barriers, and electronic order-book fill mechanics (trade-through requirement and HFT queue priority).
Exact rule:
  1. SIGNAL-HORIZON MATCHING PRINCIPLE (Ch. 8 intro):
     - Every genuine predictive signal has a finite time and magnitude decay horizon before price reverts to random walk.
     - Rule: A short-horizon signal (predictive for only a few bars) MUST use a close profit target (high win rate, bounded reward) — stretching for huge trend-following targets destroys the edge once the signal decays into noise! Conversely, multi-week signals require wide stops and wide targets to survive initial random fluctuations.
  2. THREE-TIER TARGET HIERARCHY (Ch. 3, Ch. 6, Ch. 8):
     - **Tier 1 — Conservative Structural Target:** Prior setup-leg pivot high (for longs) or pivot low (for shorts).
     - **Tier 2 — Measured Move Objective (`MMO`):** Given setup leg `A -> B` and pullback termination `C`:
       * Long:  `MMO_long  = C + (B - A)`
       * Short: `MMO_short = C - (A - B)`
       * Treat `MMO` as a volatility-proportional target **zone** (reflecting the asset's typical swing size), NOT an exact tick; take partial/full profits if momentum stalls approaching the zone. Note caveat (Ch. 6): for breakouts out of tightly compressed ranges, range-width `MMO` targets are often *too conservative* because pre-breakout volatility was abnormally low -> prefer open-ended runner after `1R` partial.
     - **Tier 3 — Risk-Multiple Targets:** `1× R`, `2× R`, `3× R` where `R = |Entry - Stop_0|`.
  3. TARGET RECONCILIATION & INSIDE-THE-LEVEL RULE (Ch. 6 & Ch. 8):
     - **Trade-Through Backtest & Live Fill Rule (Ch. 8):** In electronic books, a sell limit at `$10.00` is NOT guaranteed filled unless price trades THROUGH to `$10.01` (always require strict trade-through in backtests!).
     - Consequently, place profit-taking limit orders **slightly INSIDE** visible structural pivots (prior swing high/low, session HOD/LOD, 52-week high/low — e.g., `$0.01–$0.15` or a few ticks inside resistance/support).
     - If a mechanical `1× R` target falls slightly BEYOND a conservative prior swing pivot, pull the limit order slightly inside that swing pivot (unless doing so severely skews reward/risk below plan threshold).
  4. IMMEDIATE GTC QUEUE-PRIORITY & SESSION RULE (Ch. 8):
     - Submit the `1× R` partial profit-taking limit order **immediately upon entry fill** and keep it working **GTC across pre/post-market sessions** (for stocks/futures): (a) real non-canceling orders percolate to the front of FIFO queues ahead of HFT cancel/replace churn, and (b) thin off-hours liquidity spikes can fill profit limits favorably.
     - **CRITICAL ASYMMETRY:** NEVER leave **stop-loss** orders resting in thin premarket/postmarket sessions (vulnerable to off-market spikes) — ONLY passive profit-taking limit orders!
Timeframes it applies to: Swing (daily/weekly) and intraday (`SPY`/`MES`); GTC pre/post-market rule applies specifically to multi-day equity/futures swing trades.
Inputs needed: Entry price, initial stop `Stop_0` (`R`), setup-leg pivots `A, B, C`, visible structural barriers (HOD/LOD, prior swing high/low).
Parameters the author leaves open: Exact inside-level offset (`$0.01–$0.15` or "a few ticks" cited as examples — exact formula `not specified`), exact maximum R:R distortion allowed before skipping a trade whose structural barrier sits well inside `1R` (`not specified`). [Suggestion: enforce strict trade-through (`High > Limit` for sell limit, `Low < Limit` for buy limit) in every backtest; pull `1R` limit inside prior swing pivot only if adjusted target remains `>= 0.75R`.]
How the author says to confirm it: Test fixed risk-multiple targets (`1R`, `2R`, `3R`) vs `MMO` vs prior-pivot targets across `>= 200` historical trades matched to each setup's empirical forward-return horizon curve (bar `t+1, t+2, ..., t+N`).
Author's claimed result, if any: Grimes reports using immediate GTC limit exits (`25%–33%` at `1R`, down to `1/3–1/2` by `2R`) as his own standard trade plan across equities and futures (qualitative/practitioner workflow — author's claim, unverified).
How it could be measured:
  - For each Round 2 Layer 4 setup on SPY (`2016–19` -> `2020–23`), plot the forward cumulative return decay curve by bar `h = 1..20` to determine true signal horizon, then compare fixed-horizon exit vs `1R/2R` partial ladder vs `MMO` target strictly enforcing trade-through limit fills.
Conflicts:
  - Complements Natenberg's option-payoff horizon matching (Method 5B.1–5B.2) with concrete underlying `SPY`/`MES` target geometry and electronic-book fill discipline.
```

---

### Method 5B.10 — Indicator Parameterization & Distortion Hygiene (`3/10/16` Modified SMA MACD, Moving-Average Equilibrium Filter & Cross-Market Volatility-Spike Monitor)

```
Layer: 5 (cross-ref Layer 4 Methods 4B.12–4B.13 & 4B.15, Layer 0/1/3 frozen context — indicator hygiene for L4/L5 coding)
Method name: Modified `3/10/16` SMA MACD Specification, SMA/EMA Artifact Guards, Equilibrium Filter & Volatility-Spike / Range-Position Monitors
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 1 (swing horizon & intraday close noise), Ch. 7 ("The Moving Average — The Still Center", "Indicators: MACD", "Relative Strength"), Ch. 8 ("Dynamic Tracking Tools", "A Tool for Tracking Positions Intraday"), Appendix B ("Moving Averages", "The MACD")
What it claims to identify or do: Provides exact formulas and mathematical failure modes for Grimes's Modified `3/10/16` SMA MACD and moving averages — preventing common coding bugs (SMA dual-inflection gap shocks, 10-bar flattening artifacts, close-only divergence blind spots, and MA-slope lag filters) — plus simple volatility-normalized intraday monitoring metrics.
Exact rule:
  1. EXACT MODIFIED `3/10/16` SMA MACD FORMULA (Appendix B):
     - `Fast_t = SMA(Close, 3) - SMA(Close, 10)`
     - `Slow_t = SMA(Fast, 16)`
     - `Histogram`: **NONE** (omitted for cleaner structure; plot `Zero = 0` reference line).
     - Note: Measures the **second derivative** (rate of change of momentum), NOT velocity directly.
  2. FIVE MANDATORY INDICATOR-DISTORTION GUARDS (Ch. 7 & Appendix B):
     - **Guard A — 10-Bar Flattening/Hook Artifact (`Figs. B.12–B.13`):** Exactly `10` bars after a steady-slope trend starts, `SMA_10` catches up to the constant slope so `Fast_t` bends flat/down even with ZERO slowdown in price! Never mistake this 10-bar mechanical bend for bearish momentum loss.
     - **Guard B — SMA Dual-Inflection / Gap-Shock Artifact (`Figs. B.4, B.14` & Ch. 7):** Because SMAs drop old observations abruptly, a single large outlier or overnight gap creates **two** inflections in an SMA and **12** spurious inflections across the `3/10/16` MACD lines! **Rule:** Disregard `3/10/16` MACD signals immediately following large overnight gaps or climactic shocks until price stabilizes (`>= 10–16` bars).
     - **Guard C — Divergence Reset / Expiration Rules (Ch. 7):** A momentum divergence is ONLY valid between two distinct swings separated by a retracement (require `Fast` to touch or approach `0` between swings to avoid fading "Fast Line Drive and Hold" trends, Fig. 7.17!). Once formed, a divergence is **reset / expired** as soon as ANY ONE of three events occurs: (i) price returns to an intermediate-term (`20-period`) MA, (ii) `Fast` crosses `0`, OR (iii) `10+` bars elapse.
     - **Guard D — Close-Only Divergence Blind Spot (Ch. 7):** Comparing bar highs/lows against close-based MACD ignores wick extremes; optional refinement computes MACD on bar midpoint `(H + L)/2` or typical price `(H + L + C)/3`.
     - **Guard E — Low-Pass Sine-Wave Null (`Fig. B.5`):** An `N`-period SMA completely erases oscillations whose wavelength is an integer multiple of `N` (flat line during active cycling).
  3. MOVING-AVERAGE HYGIENE (Ch. 7 & Appendix B):
     - **No-Edge Warning:** Grimes explicitly reports quantitative tests find NO moving average period is objectively superior and NO standalone edge exists around MA touches or crossovers.
     - **Use Only For Two Filters:** (a) **Avoid Markets in Equilibrium** — skip markets chopping symmetrically across both sides of an intermediate MA (random walk); (b) **Anti-Chasing Crutch** — forbid initiating pullback entries when price is far extended away from the MA.
     - **DO NOT Filter Strictly By MA Slope:** Lag causes slope filters to miss early trend winners and green-light late-trend losers!
  4. HORIZON & VOLATILITY-NORMALIZED TRACKING METRICS (Ch. 1 & Ch. 8):
     - **Swing Horizon Preference (Ch. 1 & Ch. 8):** `2–3` days to `2` weeks steps outside HFT noise and arbitrary intraday bar-close feeds (explaining why intraday candlestick patterns fail!).
     - **20-Day Volatility Spike Monitor (Ch. 8):** Compute `Z_day = (Last - Close_{t-1}) / StdDev_20(DailyChanges)`; flag cross-market regime shifts whenever `|Z_day| > 3.0`.
     - **Intraday Range Position Deciles (Ch. 8):** `ClosePct = 100 * (Last - DayLow) / (DayHigh - DayLow)`; flag weak tape `<= 20` and strong tape `>= 80`.
     - **Anchored Relative Strength (Ch. 7):** Avoid arbitrary-lookback ROC; anchor cross-market ROC rankings to a major weekly index swing high/low (or average multiple ROC windows).
Timeframes it applies to: Daily/weekly and intraday (`5m`–`60m`) charts; Gap-Shock Guard B is especially critical on intraday SPY RTH bars after overnight gaps!
Inputs needed: OHLC bars (`Close`, `High`, `Low`), prior session close, `20-day` rolling standard deviation of daily returns/changes.
Parameters the author leaves open: Exact distance defining "far away from MA" (`not specified` — use `2.25 ATR` Keltner channel from Method 4B.15), exact gap size triggering Guard B cooldown (`not specified` — `[Suggestion: overnight gap >= 1.5 * ATR_daily]`), and exact window/weights for multi-ROC relative strength (`not specified`).
How the author says to confirm it: Feed synthetic laboratory price series (flat-to-trend step, single outlier spike, sine wave, linear constant-rate trend — Appendix B Figs. B.1–B.16) into any coded indicator before live/backtest use to verify exact edge-case behavior!
Author's claimed result, if any: Mathematical/synthetic-series verification in Appendix B (`12` MACD inflections from 1 outlier bar; `10`-bar linear trend bend; exact sine-wave cancellation) and empirical claim that standard MA touch/crossover rules fail statistical testing vs random baselines.
How it could be measured:
  - Unit-test any Layer 4/5 implementation of `3/10/16` MACD on synthetic step/gap series and measure on SPY (`2016–19` -> `2020–23`) whether adding Guard B (post-gap cooldown) and Guard C (`10`-bar / zero-cross divergence reset) reduces false signals in Methods 4B.12–4B.13.
Conflicts:
  - Strongly corroborates Round 1's empirical failures of intraday candlestick patterns (`-7 pts` on `15m`) and AVWAP/MA cross rules (`t = 1.24`), providing the exact mathematical and microstructure rationale from Grimes's Chapters 1, 7, and Appendix B.
```


---

## PART III — ADAPTIVE PARAMETERIZATION, BACKTEST HYGIENE & ERGODIC SIZING (ERNEST P. CHAN, *QUANTITATIVE TRADING*, 2ND ED., 2021)

---

### Method 5B.11 — Conditional Parameter Optimization (`CPO`), Metalabeling & Parameter-Averaging Framework

```
Layer: 5 (cross-ref Layer 4 Method 4B.17 lead-lag spread, Layer 5 Method 5B.12 data-snooping guards)
Method name: Conditional Parameter Optimization (`CPO`), Private-Target Metalabeling & Robust Parameter Averaging
Source: Ernest P. Chan, Quantitative Trading, 2nd ed., Wiley (2021), Preface (p. xii), Ch. 2 Sidebar ("Artificial Intelligence and Stock Picking", pp. 28–29), Ch. 3 Sidebar ("Parameterless Trading Models", p. 62) & "Sensitivity Analysis" (p. 72), Ch. 7 ("Regime Change and Conditional Parameter Optimization", Example 7.1, pp. 137–147)
What it claims to identify or do: Uses supervised machine learning (boosted random forest / GBDT) NOT to predict noisy public asset returns directly, but to predict the next-day return or probability of profit of a simple base trading strategy conditional on prevailing market features and candidate parameter tuples — enabling regime-adaptive daily parameter selection without walk-forward lag.
Exact rule:
  1. THREE PRECONDITIONS FOR VIABLE FINANCIAL ML (Ch. 2, p. 29):
     - (a) **Nonreflexive Targets:** Predict targets that do not change when predicted (e.g., NFP/earnings surprises), OR
     - (b) **Private Strategy Targets (Metalabeling / CPO):** Predict the profitability of YOUR OWN simple base strategy (whose trade record is private and not being arbitraged by the crowd), rather than predicting raw SPY returns directly.
     - (c) **Point-in-Time Scrubbed Features:** Strictly prohibit restated fundamental data or look-ahead features.
  2. CONDITIONAL PARAMETER OPTIMIZATION (`CPO`) ALGORITHM (Ch. 7 Example 7.1, pp. 138–146):
     - **Step 1 — Base Strategy & Parameter Grid:** Start with a simple interpretable base strategy having `<= 3` core trading parameters over a discrete grid `Theta` (e.g., `5 × 10 × 8 = 400` combos of `(hedge_weight, entry_threshold, lookback)`).
     - **Step 2 — Training Dataset Construction (`80%` chronological train split):** For every trading day `t` and every parameter combo `theta_k in Theta`, create one training row containing:
       * Control variables: `theta_k` (the candidate trading parameters),
       * Market-state features `X_t`: prevailing technical/regime indicators computed strictly up to close of day `t` (Example 7.1 used 8 indicators — Bollinger Z-score, Money Flow, Force Index, Donchian Channel, ATR, Awesome Oscillator, ADX [note: 7 named in text, 8 stated in count] × 2 series × 7 lookbacks `{50, 100, 200, 400, 800, 1600, 3200}` min = `112` features + `3` parameters = `115` features, `400` rows/day),
       * Target label `Y_{t+1}(theta_k)`: realized next-day (`t+1`) strategy return produced by running the base strategy with `theta_k`.
     - **Step 3 — Train Supervised Regressor:** Fit a boosted tree model (`GBDT` regression, time-series CV) predicting `E[Y_{t+1} | theta_k, X_t]`.
     - **Step 4 — Live Daily Parameter Selection:** After close of day `t`, score all `|Theta|` rows `(theta_k, X_t)` holding `X_t` fixed and choose:
       `theta*_t+1 = argmax_{theta_k in Theta} predict(theta_k, X_t)`
       Execute the base strategy on day `t+1` using `theta*_t+1` (or abstain / scale down via metalabeling if `max predict <= 0`!).
  3. LOW-COMPLEXITY NON-ML ALTERNATIVE — PARAMETER AVERAGING (Ch. 3, pp. 62, 72):
     - After confirming a broad parameter plateau (sensitivity analysis: neighboring parameters also work OOS), divide capital equally across multiple parameter tuples in the plateau ("averaging over parameters") instead of selecting a single sharp in-sample peak — reducing live-vs-backtest variance with zero ML complexity!
Timeframes it applies to: Daily parameter re-selection for intraday or multi-day base strategies (`SPY`, `MES`, or ETF spreads).
Inputs needed: Historical base-strategy daily P&L matrix across parameter grid `Theta`, point-in-time market-regime feature matrix `X_t` (e.g., frozen Layer 1 TOD RV, VIX, ATR, trend/range features), GBDT regressor (`LightGBM`/`XGBoost`/`scikit-learn` — does NOT require PredictNow.ai SaaS!).
Parameters the author leaves open: Choice of regime features `X_t`, GBDT hyperparameters (depth, learning rate, regularization), minimum predicted-return hurdle to skip a day (`not specified` — `[Suggestion: stay flat on day t+1 if max predicted return <= transaction cost]`), and retraining frequency (`not specified` — static `80/20` split in Example 7.1).
How the author says to confirm it: Benchmark CPO strictly out-of-sample (chronological test split, never random k-fold!) directly against **Unconditional Parameter Optimization** (best fixed parameter set on train set) on Annual Return, Sharpe, and Calmar ratio.
Author's claimed result, if any:
  - Example 7.1 (`GLD–GDX` 1m lead-lag, 3-year OOS `2018–2020`, p. 146):
    * Unconditional Optimization: Annual Return `17.29%`, Sharpe `1.947`, Calmar `0.984` (3-yr cum `73%`).
    * Conditional Parameter Optimization (`CPO`): Annual Return **`19.77%`**, Sharpe **`2.325`**, Calmar **`1.454`** (3-yr cum `83%`) (author's claim, unverified on SPY; transaction costs not explicitly itemized in box).
How it could be measured:
  - Only apply CPO or metalabeling AFTER a simple Round 2 Layer 4 base strategy passes standalone `2016–19 -> 2020–23` validation! Then test (a) Parameter Averaging across its robust plateau and (b) CPO/metalabeling using strictly causal `2016–19` training -> `2020–23` OOS test against the fixed-parameter baseline.
Conflicts:
  - Strictly enforces Chan's own warning (p. 38): **"do NOT use machine learning if you are creating a new trading strategy — use ML ONLY for improving an already-working simple strategy"** (prevents black-box overfitting!).
  - Verified Print Errata (`p. 140–142`): Grid on `p. 140` lists `entry_threshold` with `2, 2, 5` (11 entries instead of 10; typo for `2, 2.5`); text on `p. 141` says "eight technical indicators" while naming 7.
```

---

### Method 5B.12 — Backtest Validation Gates (`<= 5` Params, `MBL` Sample Floors, `T - N` Look-Ahead Proof), Intraday Sharpe Annualization & `MES`/Liquidity Cost Rules

```
Layer: 5 (cross-ref Layer 0 frozen data hygiene, Layer 5 Method 5B.8–5B.9 Grimes fill/stop rules, Layer 9 frozen audit)
Method name: Quantitative Backtest Validation Gates (`<= 5` Params, `MBL`, `T - N` Look-Ahead Check), Correct Intraday Sharpe & `MES`/Liquidity Sizing
Source: Ernest P. Chan, Quantitative Trading, 2nd ed., Wiley (2021), Ch. 2 (pp. 16–26: ES vs MES, 1 bp ES / 5 bp stock costs, Sharpe 1/2/3 rule-of-thumb), Ch. 3 (pp. 41–72: split/dividend multiplier, daily High/Low noise, 4-SD error screen, Sharpe risk-free & `sqrt(1638)` annualization, `T - N` look-ahead test, `<= 5` params, Bailey–López de Prado `MBL` & `DSR`, sensitivity simplification), Ch. 5 (pp. 101–102: `<$5` ban, `<= 1%` ADV, `MktCap^(1/4)` scaling)
What it claims to identify or do: Provides exact numerical validation thresholds, automated look-ahead bug proofs, mathematically correct intraday Sharpe annualization, and realistic liquidity/cost/instrument sizing rules so backtested Layer 4 setups survive live deployment without cost or overfitting collapse.
Exact rule:
  1. COMPLEXITY CAP & SIMPLIFICATION RULE (Ch. 3, pp. 60, 71–72):
     - **Hard Parameter Cap:** Employ **no more than `5` adjustable parameters** total (including entry/exit thresholds, holding periods, and indicator lookbacks).
     - **Ablation Rule:** Strip conditions/parameters one by one; permanently drop every condition whose removal does NOT significantly degrade test-set performance (even if it lowers training-set performance). Never add/tweak conditions to improve test-set performance!
  2. MINIMUM BACKTEST & PAPER-TRADING LENGTH (`MBL`, Bailey & López de Prado 2012, Ch. 3, p. 61):
     - To achieve **95% statistical confidence** that true live Sharpe `SR_true` exceeds target:
       * `SR_true >= 0` with backtest `SR_bt = 1.0` -> requires **`>= 681` daily data points (`2.71` years)**.
       * `SR_true >= 0` with backtest `SR_bt >= 2.0` -> requires **`>= 174` daily data points (`0.69` years)**.
       * `SR_true >= 1.0` with backtest `SR_bt >= 1.5` -> requires **`>= 2,739` daily data points (`10.87` years)**.
     - Applies identically to required **out-of-sample / paper-trading** duration; account for repeated backtest tweaks via Bailey et al. (2014) **Deflated Sharpe Ratio (`DSR`)** (p. 60).
     - Stand-alone Sharpe heuristic (Ch. 2, p. 23): `SR < 1` unsuitable stand-alone; profitable almost every month -> `SR > 2`; profitable almost every day -> `SR > 3`.
  3. AUTOMATED `T - N` TRUNCATION LOOK-AHEAD BIAS TEST (Ch. 3, pp. 59, 67):
     - Run backtest on full history `[1..T]` -> save position vector `A`.
     - Truncate the last `N` days (`N in [10, 100]`, e.g., `N = 60`) -> run backtest on `[1..T-N]` -> save position vector `B`.
     - Assert `all(A[1..T-N] == B)`. ANY single discrepancy proves hidden look-ahead bias!
  4. EXACT SHARPE FINANCING & INTRADAY ANNUALIZATION RULES (Ch. 3, pp. 48–49):
     - **Risk-Free Subtraction Rule:** Subtract `r_f` ONLY when the strategy incurs overnight financing cost (long-only overnight). Do **NOT** subtract `r_f` for dollar-neutral portfolios (self-financing) OR **intraday-only strategies** (flat overnight, zero financing cost!).
     - **Intraday Annualization Rule:** `SR_ann = sqrt(N_T) * SR_T`, where `N_T` counts ONLY active trading periods per year — e.g., NYSE RTH hourly strategy (`09:30–16:00 ET`, `6.5` hrs/day) uses `N_T = 252 * 6.5 = 1,638` (`sqrt(1638)`), NEVER `252 * 24 = 6,048`!
  5. DATA-NOISE, COST & INSTRUMENT SIZING GATES (Ch. 2 pp. 18–25, Ch. 3 pp. 41–47, Ch. 5 pp. 101–102):
     - **Daily High/Low Noise Trap:** Daily `High/Low` prices suffer odd-lot/unrouted/bad-tick noise that inflates limit-fill backtests -> prefer `Open/Close` fills (or verify strict trade-through on clean 1m bars). Audit any `> 4 SD` daily return not accompanied by news or broad-market shock.
     - **Split/Dividend Multiplier:** Multiply pre-ex-date prices by `(Close_{T-1} - d) / Close_{T-1}` (preserves returns, unlike subtraction).
     - **Baseline One-Way Cost Estimates (excluding commissions):** `~5 bp` one-way (`10 bp` round-trip) for S&P 500 stocks; `~1 bp` one-way for `ES` futures.
     - **`ES` vs `MES` Capital Floor (pp. 18–19):** 1 `ES` contract (`~$167.5k` notional on `$12k` margin) gets wiped out by a single `10%` daily move (repeatedly seen Feb–Apr 2020) -> small accounts MUST use **`MES`** (`1/10` notional & margin).
     - **Equity Liquidity Caps (pp. 101–102):** Never trade stocks `< $5`; cap every order at `<= 1%` of Average Daily Volume (`ADV`); for multi-cap stock baskets, scale capital weights by `(MarketCap)^(1/4)` (keeps max/min weight ratio `<= ~10` instead of `10,000` under linear market-cap weighting).
Timeframes it applies to: Universal Layer 5 pre-deployment & backtesting gates across all daily and intraday `SPY`/`MES`/equity strategies.
Inputs needed: Strategy return series, position history, `ADV`, market cap, bid-ask spread, active RTH session hours.
Parameters the author leaves open: Exact `ADV` lookback period (`3-month` used in Bel Fuse example p. 102, author explicitly notes lookback choice is open), exact `N` in `[10, 100]` for truncation test (`60` used in Example 3.6).
How the author says to confirm it: Pass `T - N` truncation test with zero mismatches, pass `MBL` sample floor for target Sharpe, and replicate backtest independently (paper trading >= 1 month to verify live-vs-backtest match, pp. 103–104).
Author's claimed result, if any: Cites Bailey & López de Prado (2012) exact `MBL` sample sizes (`681`, `174`, `2,739` days); Example 3.3 demonstrates survivorship bias turning `-42%` actual return into `+388%` fictitious return; Example 3.6 passes 60-day truncation check.
How it could be measured:
  - Enforce all 5 gates automatically in the Layer 4/5 test harness: `<= 5` params, automated `60-day` truncation look-ahead assertion, correct `sqrt(N_T)` intraday Sharpe (no `r_f` subtraction on flat-overnight RTH tests), `MBL` check against `2016–19` (`~1,006` days) and `2020–23` (`~1,006` days), and `MES`/`SPY` realistic cost deduction.
Conflicts:
  - **Verified Code/Print Bug Caught (`pp. 54–55`, Example 3.5):** In Excel Step 6 (`p. 54`) and MATLAB `calculateMaxDD.m` (`p. 55`), `drawdown(t) = (1+cumret)/(1+hwm) - 1 <= 0`, yet the code calls `max(drawdown)` (which returns `0`!) instead of `min(drawdown)` (correctly fixed in Python `np.min(drawdown)` p. 56 and R `min(drawdown)` p. 57). Always use `min(drawdown)` when drawdown is defined negative!
```

---

### Method 5B.13 — Ergodic Compound-Growth Criterion (`g = r + f*m - s^2*f^2/2`), High-Sharpe / Low-Beta Leverage Dominance & Worst-Historical-Loss Leverage Cap

```
Layer: 5 (cross-ref Layer 6 frozen risk governor & Round 1 Method 6.8 fractional Kelly; Layer 5 instrument/leverage selection)
Method name: Ergodic Compound-Growth Sizing, High-Sharpe / Low-Beta Leverage Dominance & Dual Half-Kelly / Worst-Loss Leverage Ceiling
Source: Ernest P. Chan, Quantitative Trading, 2nd ed., Wiley (2021), Ch. 2 (pp. 19–22), Ch. 6 (Examples 6.1–6.3, Box 6.1 Ole Peters & Murray Gell-Mann ergodicity, pp. 109–123, Appendix pp. 131–132), Ch. 7 ("Is It Better to Have a High-Leverage versus a High-Beta Portfolio?", pp. 188–189)
What it claims to identify or do: Formalizes why sequential (time-average) compound wealth growth depends on Sharpe ratio squared rather than raw arithmetic return, why leveraging a low-beta/high-Sharpe strategy beats holding an unlevered high-beta asset, and how to cap leverage strictly by the minimum of half-Kelly and worst-historical-loss survival.
Exact rule:
  1. ERGODIC TIME-AVERAGE COMPOUND GROWTH LAW (Ch. 6 Example 6.1, Box 6.1 & Appendix, pp. 111–113, 127–128, 131–132):
     - Under continuous Gaussian approximation, sequential compounded log growth at leverage `f` is:
       `g(f) = r + f * m - (s^2 * f^2) / 2`
       where `m` = simple uncompounded mean excess return, `s` = standard deviation, `r` = risk-free rate.
     - **Why Loss Aversion Is Rational (Peters & Gell-Mann 2016, Box 6.1):** A fair coin paying `+$110` / `-$100` on `$1,000` (`m = +0.005`, `s = 0.105`) has positive arithmetic (ensemble) EV (`+$5`), yet NEGATIVE sequential compound growth `g(1) = 0.005 - 0.105^2 / 2 = -0.0005125` per round! Volatility drag (`-s^2/2`) destroys finite-capital sequential traders.
     - Optimal single-strategy Kelly leverage `f* = m / s^2` (note: **time-scale independent**, unlike Sharpe!) yields maximum growth `g* = r + S^2 / 2`; multi-strategy vector `F* = C^(-1) M` yields `g(F*) = r + F*^T C F* / 2`, `S = sqrt(F*^T C F*)`.
  2. HIGH-SHARPE / LOW-BETA LEVERAGE DOMINANCE (Ch. 2 pp. 19–20, Ch. 7 pp. 188–189):
     - Because `g* = r + S^2 / 2`, a short-horizon / low-beta strategy with small nominal return but **higher Sharpe ratio** produces higher long-term compound growth (when prudently levered) than buy-and-hold or high-beta stocks!
     - Example cited (Qian Risk Parity, p. 189): `23%` stocks / `77%` bonds levered `1.8×` achieves higher Sharpe at the same risk level as unlevered `60/40` — with explicit fat-tail caveat against extreme leverage on low-beta assets!
  3. DUAL LEVERAGE CEILING & ROLLING UPDATE (Ch. 6, pp. 112, 119–123):
     - **Ceiling 1 (Estimation/Non-Gaussian Buffer):** `f_half = 0.5 * f*` (half-Kelly).
     - **Ceiling 2 (Fat-Tail Worst-Historical-Loss Survival):**
       `f_tail = MaxTolerableOnePeriodDD / MaxHistoricalOnePeriodLoss`
     - **Binding Trade-Plan Leverage:** `f_final = min(f_half, f_tail, RegT_or_Layer6_Cap)`.
       (Worked SPY example, pp. 113, 123: `f* = 2.528`, `f_half = 1.26`, but SPY Black Monday `-20.47%` 1-day loss with `20%` max 1-day DD tolerance forces `f_tail = 0.20 / 0.2047 ≈ 1.0` — strictly tighter than half-Kelly!)
     - **Rebalancing & Rolling Estimation Cadence (pp. 119–120):** Rebalance dollar exposure to `f_final * CurrentEquity` at least once daily at close; for ~1-day holding-period strategies, re-estimate `F*` daily over a **`6-month` trailing lookback** (automatically shrinks allocation as edge decays; for variable-signal-count strategies, use `f_final` to cap maximum concurrent positions).
     - **Reg-T Proportional Scaling (p. 112):** If `sum |f_i| > l` (where `l = 2` overnight or `4` intraday Reg-T), scale every `f_i` uniformly by `l / sum |f_i|`.
Timeframes it applies to: Portfolio and per-strategy trade-plan leverage selection across daily and intraday `SPY`/`MES` strategies.
Inputs needed: Trailing unlevered strategy excess returns (`6-month` lookback for ~1d holds), covariance matrix `C` (multi-strategy), worst historical 1-period loss, owner's maximum tolerable 1-period equity drawdown, frozen Layer 6 hard risk caps.
Parameters the author leaves open: Exact trailing lookback for multi-week holding periods (`6 months` rule of thumb given specifically for ~1-day holding periods, p. 120), exact owner `MaxTolerableOnePeriodDD` (`20%` illustrative), and exact fat-tail multiplier beyond historical worst loss (`not specified`).
How the author says to confirm it: Compute both `f_half` and `f_tail` on backtest returns including historical crash regimes (e.g., 1987, 2008, Mar 2020) and verify realized compound growth rate `CAGR` and `MAR = CAGR / MaxDD` under daily equity rebalancing.
Author's claimed result, if any: Worked SPY example (Example 6.2, through Dec 2007): cash-only SPY `11.23%` arithmetic mean -> `9.8%` compound growth; full Kelly `2.528×` -> `13.14%` compound; Example 6.3 (`OIH/RKH/RTH`): multi-asset Kelly `F* = [1.29, 1.17, -1.49]` raises compound growth to `15.29%` (vs best single ETF `12.78%`).
How it could be measured:
  - When comparing surviving Round 2 Layer 4 strategies (e.g., low-frequency `4B.1`/`4B.2` vs higher-frequency `4B.4`/`4B.5`), rank candidates by out-of-sample Sharpe and `MAR` ratio and enforce `min(0.5 * f_Kelly, f_tail, Layer6_Cap)` — never raw unlevered CAGR!
Conflicts:
  - **Scope Boundary:** Frozen Layer 6 governs final account risk limits; apply `5B.13` strictly as a Layer 5 strategy-ranking and leverage ceiling that can ONLY tighten (never loosen) frozen Layer 6 caps!
  - **Verified Code Bug Caught (`p. 118`, Example 6.3 R code):** Line `tday <- union(tday, tday2)` duplicates `tday2` instead of merging `tday3`, shifting the R output (`1.24, 1.99, -1.99`) away from the correct MATLAB/Python output (`1.29, 1.17, -1.49`)!
```


---

### Method 5B.14 — Spread Representation Rule (Raw vs Log vs Ratio), Single-Leg Execution Gate, Schoenberg–Corwin All-In Entry Theorem & Tight-Leverage-Cap Highest-`g_i` Allocation

```
Layer: 5 (cross-ref Layer 4 Methods 4B.17 & 4B.21–4B.24, Layer 5 Methods 5B.1 Natenberg underlying-first gate & 5B.13 ergodic Kelly)
Method name: Spread Representation Rule (Raw Price vs Log-Price vs Ratio), Single-Leg Execution Gate, Schoenberg–Corwin All-In Entry Theorem & Tight-Leverage-Cap Highest-`g_i` Allocation
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 1 (pp. 9–15 / pdf pp. 27–33), Ch. 3 (pp. 64–74 / pdf pp. 82–92, Example 3.1, Figure 3.4, Eq. 3.1–3.4; citing Schoenberg & Corwin 2010), Ch. 8 (pp. 172–175 / pdf pp. 190–193, Example 8.2); Ernest P. Chan, Quantitative Trading (Wiley, 2nd Ed., 2021), Ch. 7 (pp. 140–141 / pdf pp. 164–165)
What it claims to identify or do: Governs four quantitative trade-plan design rules: (1) choosing raw price spreads (zero intra-trade rebalancing) vs log-price spreads (constant dollar weights) vs ratios, (2) why intraday multi-asset signals should be executed single-leg on the primary ultra-liquid instrument (`SPY`/`MES`), (3) Schoenberg & Corwin's exact proof (`p_hat = (F - L_1)/(F - L_2)`) showing multi-level scaling-in ("averaging-in") is never optimal under constant transition probability `p`, and (4) why under a tight leverage cap (`F_max << sum |F_i|`) allocating to the single highest-`g_i` strategy beats proportional scaling (plus why 3x LETFs suffer negative variance drag when `3.0 > f_Kelly ≈ 1.8`).
Exact rule:
  1. SPREAD SIGNAL & SIZING REPRESENTATION RULE (AT Ch. 3, Eq. 3.1–3.4, Example 3.1, pp. 64–69):
     - **Raw Price Spread (`y = y_1 - h * y_2`, Eq. 3.1–3.2 — DEFAULT):** `h` is a fixed share/contract ratio requiring zero intra-trade rebalancing (`GLD–USO` Example 3.1: APR `10.9%`, Sharpe `0.59`).
     - **Log-Price Spread (`log(q) = h_1 * log(y_1) + h_2 * log(y_2)`, Eq. 3.3–3.4):** `h_i` represents constant dollar weights; preserving stationarity requires rebalancing shares every bar, adding friction (`GLD–USO`: APR `9.0%`, Sharpe `0.50` before rebalancing costs). Use ONLY for multi-stock baskets rebalanced on a fixed schedule (`4B.23`).
     - **Price Ratio (`R = y_1 / y_2`, pp. 65–69):** Valid ONLY when `h_1 = -h_2` in log-space (equal dollar notional on both legs), futures calendar spreads (`VX_back / VX_front`, `4B.24`), or FX cross-rates. Do NOT use raw price ratios on unscaled ETF pairs (`negative APR` on `USO/GLD` in `Example 3.1, p. 69`).
  2. SINGLE-LEG PRIMARY-INSTRUMENT EXECUTION GATE (QT Example 7.1 p. 140 & AT pp. 15, 90):
     - For intraday 1m RTH setups driven by a multi-asset spread `Spread(t) = Y(t) - w * X(t)` (`SPY` vs `QQQ`/`IWM`/`RSP`/sectors), execute orders ONLY on the primary ultra-liquid instrument `Y` (`SPY` or `MES`).
     - Rationale (`AT pp. 15, 90`): Two-leg intraday backtests on last-trade bars suffer spurious profits from asynchronous prints, and live two-leg market orders pay double bid-ask drag across thinner secondary NBBO depth.
  3. SCHOENBERG–CORWIN ALL-IN ENTRY THEOREM VS VOLATILITY-REGIME SCALING-IN (AT Ch. 3, pp. 72–74, Figure 3.4):
     - Suppose a mean-reverting series hits entry level `L_1` (e.g., `-1 SD`) with reversion target `F > L_1`, and has conditional probability `p` of extending further to `L_2 < L_1` (e.g., `-2 SD`) before reverting to `F`.
     - With buying power of `2` contracts exiting at `F`:
       * Plan I (All-In `2` contracts at `L_1`): `E[Pi_I] = 2 * (F - L_1)`
       * Plan II (All-In `2` contracts at `L_2`): `E[Pi_II] = 2 * p * (F - L_2)`
       * Plan III (Average-In: `1` at `L_1`, `1` at `L_2`): `E[Pi_III] = (F - L_1) + p * (F - L_2)`
     - Critical transition probability:
       `p_hat = (F - L_1) / (F - L_2)`
     - **Exact Decision Rule (`p. 74`):**
       * If `p < p_hat`: `E[Pi_I] > E[Pi_III] > E[Pi_II]` -> **All-In at `L_1`** strictly dominates averaging-in.
       * If `p > p_hat`: `E[Pi_II] > E[Pi_III] > E[Pi_I]` -> **Wait for All-In at `L_2`** strictly dominates averaging-in.
       * Therefore, multi-level scaling-in (`Z = 1, 2, 3...`) is NEVER optimal under constant `p`. Use a 2-tranche scale-in ONLY out-of-sample when conditional volatility (and thus `p_t`) shifts unpredictably mid-trade (`p. 74`).
  4. TIGHT-LEVERAGE-CAP HIGHEST-`g_i` SELECTION & 3X LETF VARIANCE-DRAG AVOIDANCE (AT Ch. 8, pp. 172–175, Example 8.2):
     - Fixed `3x` leveraged ETFs impose `L = 3.0` which exceeds empirical equity-index Kelly leverage (`f_Kelly ≈ 1.8`), inducing negative variance drag (`AT pp. 172–173`); prefer `SPY` / `MES` with controlled Kelly-bounded leverage (`5B.13`).
     - Under a tight maximum gross leverage cap `F_max << sum_i |F_i|` (`AT Example 8.2, pp. 174–175`), do NOT scale all strategies down proportionally by `F_max / sum |F_i|`; allocate buying power to the single setup with the highest standalone compounded growth rate `g_i = F_i * M_i - F_i^2 * s_i^2 / 2`.
Timeframes it applies to: All intraday (`1m–1h`) and daily (`1d`) trade plans.
Inputs needed: Training-set conditional transition probability `p = P(reach L_2 | reached L_1 before F)`, reversion target `F`, levels `L_1, L_2`, OLS hedge ratio `h`, and bid-ask quotes of `SPY`/`MES`.
Parameters the author leaves open: Exact candidate level grid `(L_1, L_2)` for estimating `p` vs `p_hat` (e.g., `Z = -1.0` vs `-2.0`). [Suggestion: for any surviving Layer 4 mean-reversion setup on SPY `2016–19`, compute empirical `p = P(Z <= -2.0 | Z <= -1.0 before Z >= 0)` and compare against `p_hat = (0 - (-1.0)) / (0 - (-2.0)) = 0.50`: if `p < 0.50`, enter 100% at `Z = -1.0`; if `p > 0.50`, wait and enter 100% at `Z = -2.0`!]
How the author says to confirm it: Compute empirical `p` vs `p_hat = (F - L_1)/(F - L_2)` on training data, and compare net after-cost Sharpe and APR of single-leg raw-price-spread all-in execution against two-leg and scaled-in execution.
Author's claimed result, if any:
  - Raw Price Spread vs Log-Price Spread vs Ratio on `GLD–USO` (`AT Example 3.1, pp. 67–69`): Raw price spread APR `10.9%`, Sharpe `0.59`; Log-price spread APR `9.0%`, Sharpe `0.50` (before extra daily rebalancing costs); Ratio APR `< 0` (author's claim, unverified).
  - Schoenberg & Corwin (2010) analytical proof (`AT pp. 73–74`): `max(2(F - L_1), 2p(F - L_2)) >= (F - L_1) + p(F - L_2)` for all `p in [0, 1]`, with equality only at `p = p_hat` (mathematical theorem, verified).
How it could be measured:
  - On SPY `2016–19` (design) -> `2020–23` (confirm): for every surviving Layer 4 mean-reversion setup, measure `p` vs `p_hat` across entry levels `Z in {-1.0, -1.5, -2.0}` and compare single-leg `SPY`/`MES` all-in execution at the `p vs p_hat`-optimal level against 2-tranche scaling-in and 2-leg execution.
Conflicts:
  - **Cross-Book Nuance vs `5B.13` (`QT p. 112`):** In `QT` (`5B.13`), Chan gives proportional Reg-T scaling (`l / sum |f_i|`) as a general heuristic; in `AT` (`Example 8.2, pp. 174–175`), he proves mathematically that when `F_max << sum |F_i|` is tightly binding, allocating to the single highest-`g_i` strategy strictly outperforms proportional scaling!
  - What is genuinely different vs Round 1: Provides an exact mathematical decision rule (`p` vs `p_hat`) to pick the single optimal entry threshold (`L_1` vs `L_2`) without ad-hoc averaging-in, and cuts multi-asset spread transaction costs in half via single-leg primary-instrument execution (`SPY`/`MES`).
```


---

## PART IV — VOLATILITY MEASUREMENT, DISCRETE-HEDGING COST HURDLES, BAYESIAN/OU SIZING & PRE-COMMITTED EVALUATION (EUAN SINCLAIR, *VOLATILITY TRADING*, 2ND ED., WILEY 2013)

---

### Method 5B.15 — Unbiased Multi-Estimator Volatility Suite, First-Exit-Time Barrier Estimator, Hodges–Tompkins Cones & Market-Relative VRP Benchmarking

```
Layer: 5 (cross-ref Layer 4 Methods 4B.27–4B.30, Layer 5 Method 5B.1–5B.3 Natenberg IV/RV comparison)
Method name: Unbiased Multi-Estimator Volatility Suite (`b(N)` / First-Exit-Time Barrier / Opening-Jump HF), Hodges–Tompkins Overlapping Volatility Cones, Delta-Scaled Smile & Anti-Anchoring Pre-Trade Protocol
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 2 (Eq. 2.1–2.28, Tables 2.1–2.6, pp. 13–33; citing Parkinson 1980, Garman & Klass 1980, Rogers & Satchell 1991, Yang & Zhang 2000, Brandt & Kinlay 2005, Cho & Frees 1988), Ch. 4 (Eq. 4.1–4.18, Tables 4.1–4.2, pp. 51–65; citing Hodges & Tompkins 2002, Bakshi & Madan 2006), Ch. 5 (Table 5.3, Eq. 5.14–5.21, pp. 84–89; citing Corrado & Su 1996), Ch. 10 (pp. 207–208), Ch. 14 (Table 14.1, pp. 239–242)
What it claims to identify or do: Replaces noisy 30-day close-to-close volatility guesses (`±25%` 95% CI error) and fragile point forecasts (EWMA/GARCH) with a statistically de-biased multi-estimator realized-volatility panel, overlapping-corrected volatility cones, delta-scaled smile normalization, and market-relative VRP benchmarking before pricing any trade.
Exact rule:
  1. PRE-TRADE ANTI-ANCHORING LAW (Ch. 10, pp. 207–208):
     - ALWAYS compute fair realized volatility and target buy/sell IV thresholds BEFORE viewing live market implied volatility (seeing market IV first actively anchors and corrupts edge estimates).
  2. UNBIASED CLOSE-TO-CLOSE, RULE OF 20 & RANGE/BARRIER ESTIMATORS (Ch. 2, pp. 14–33 — WITH VERIFIED PRINT ERRATA FIXED):
     - **Zero-Mean Backward-Adjusted Log Returns (`Eq. 2.1b`, `p. 14–15`):** Multiply pre-ex-div prices by `(1 - div/price)`; drop sample mean `x_bar` (`s^2 = (1/N) * sum x_i^2`) to eliminate drift estimation noise.
     - **Jensen SD Unbiasing (`Eq. 2.5–2.10`, `Table 2.1`):** Sample SD `s` is biased low; divide by `b(N) ≈ sqrt(1 - 3/(2N))` (`0.8407` at `N=5`, `0.9227` at `N=10`, `0.9619` at `N=20`, `0.9849` at `N=50`). Sampling SE is `SE(s) ≈ sigma / sqrt(2N)` -> `N = 30` has `±25%` 95% CI error!
     - **Daily Move "Rule of 20" (`Eq. 2.11–2.13`, `p. 19`):** `E[|R_daily|] = sqrt(2/pi) * sigma_daily ≈ sigma_ann / 20` (NOT `/ 16`! Multiplying average daily `|return|` by `19.896` gives quick annualized vol).
     - **Range-Based Panel (`Eq. 2.14–2.17`, `pp. 20–23` — CORRECTED):** Compute Parkinson (`5×` eff), Garman–Klass (`8×` eff; **fix printed `ln(c_i/c_{i-1})` typo on `p. 21` to standard `ln(c_i/o_i)`**), Rogers–Satchell (drift-immune; **fix `p. 22` prose typo: `o_i` is opening price**), and Yang–Zhang (`14×` eff, drift + jump immune; **fix printed `ln(o_i/o_{i-1})` & `ln(c_i/c_{i-1})` on `p. 22` to standard overnight `ln(o_i/c_{i-1})` and open-to-close `ln(c_i/o_i)`**). Compare Parkinson vs C2C ratio to diagnose intraday-range vs close-to-close jump structure (`p. 28`).
     - **First-Exit-Time Barrier Estimator (`Eq. 2.18–2.26`, `Table 2.6`, `pp. 23–26`):** Set symmetric log-price corridor `±Delta` (e.g., `0.01` or `0.05`), record `n` sequential hitting times `tau_1..tau_n` (resetting corridor on each touch), and compute bias-corrected online vol:
         sigma_barrier = (Delta / sqrt(mean(tau))) / (1 + 1 / (4 * n))
       (`1.7×` more efficient than equal-count C2C, jump-immune, `Table 2.6` multiplier: `0.800` at `n=1`, `0.952` at `n=5`, `0.976` at `n=10`; **fix `Eq. 2.21` numerator typo `2*Delta^2/(3*sigma^2)` -> `2*Delta^4/(3*sigma^4)`**).
     - **15–30m High-Frequency Opening-Jump Adjustment (`pp. 29–31`):** Sample at `15–30` min (avoiding `<= 1m` bid-ask bounce), compute intraday HF vol ignoring overnight gaps (using `ln(S_{bar1}/S_open)` for bar 1 — **fixing `Eq. 2.27` typo**), then divide by the historical intraday fraction of total daily variance (`~0.90` for equity indices, `~0.85` for US stocks, `0.60–0.70` for ADRs).
  3. HODGES–TOMPKINS OVERLAPPING VOLATILITY CONE & MARKET-RELATIVE BENCHMARK (Ch. 4, Eq. 4.16–4.18, pp. 58–65):
     - Never rely solely on a point forecast (EWMA smooths single-event outliers artificially; GARCH MLE log-likelihood is flat, requires `>= 1,000` daily obs, fails humped term structures, and shows weak parameter persistence; **note `Eq. 4.14` typo `psi_i` for `pi*sigma_i`**).
     - Build rolling volatility cones across `h in {20, 40, 60, 120, 240}` trading days from `T` observations (`n = T - h + 1`), multiplying overlapping subseries variances by the **Hodges–Tompkins bias factor (`Eq. 4.16`)**:
         m = 1 / (1 - h / n + (h^2 - 1) / (3 * n^2))
     - **De-Biasing & Index-Relative Hurdle (`pp. 60, 64`):** Subtract the normal historical VRP (`~3.09` vol pts on S&P 500 `2006–2007`, `Fig. 4.5`) AND compare percentage edge `(IV - RV_hat) / RV_hat` against the broad-index VRP benchmark `(VIX - RV_SPX) / RV_SPX` before trading any single stock or spread.
  4. DELTA-SCALED SMILE & CORRADO–SU HIGHER-MOMENT PARAMETERIZATION (Ch. 5, Table 5.3, Eq. 5.14–5.21, pp. 84–89):
     - Normalize smile across expiries by dividing `IV(Delta)` by `IV_ATM` (`Table 5.3` shows near-constant normalized smile across 4 expiries!).
     - Fit Corrado–Su Gram–Charlier parameters `(sigma, mu_3, mu_4)` (`Eq. 5.14–5.16`) strictly within the Jondeau–Rockinger positivity region (`Fig. 5.16`: excess kurtosis `<= 4`, `|skew| <= 1`) to avoid negative option prices; note sample variance of realized skew is `6/N` and kurtosis `24/N` (`Eq. 5.11, 5.13` -> noisy!).
Timeframes it applies to: Pre-trade volatility valuation for daily/multi-week `SPY`/`SPX` option and underlying strategies (`15–30m` bars for HF estimator; daily bars for cones & range panel).
Inputs needed: Split/dividend-adjusted daily OHLC bars, `15–30m` intraday bars, live option chain IVs by delta/expiry, and `VIX`.
Parameters the author leaves open: Exact weighting across the 7 estimators in the consensus RV forecast (`Table 14.1` AAPL example eyeballed `29%` from Yang-Zhang `31.1`, C2C `28.3`, Parkinson `27.2`, GK `29.9`, RS `27.4`, GARCH `36.1`, HF `21.0`), exact cone percentile entry cutoff (`90th` percentile cited illustratively, `p. 60`), and barrier corridor width `Delta` (`0.01` and `0.05` shown). [Suggestion: automate a median/trimmed-mean consensus of `{C2C_unbiased, Yang-Zhang, Rogers-Satchell, 30m_HF_scaled, Barrier(Delta=0.01)}` on SPY `2016–19` -> `2020–23` and test whether Hodges–Tompkins `>= 80th/90th` cone + VIX-relative edge filters improve `4B.27` short-strangle Sharpe!]
How the author says to confirm it: Check correlation and bias across estimators on real market data (`Table 2.5b`: S&P 500 5m correlations `0.91–0.999` across estimators) and evaluate whether cone-extreme entries beat raw point-forecast entries out-of-sample.
Author's claimed result, if any:
  - Merrill (2011) barrier-estimator Monte Carlo (`100,000` 20d paths, `sigma = 0.30, Delta = 0.01`, `pp. 26–27`): Barrier SD `0.028` vs equal-sample C2C SD `0.048` (`1.7×` efficiency gain; verified simulation).
  - Brandt & Kinlay (2005) S&P 500 5m empirical correlations (`1988–2003`, `Table 2.5b`): GK–YZ `0.999`, RS–YZ `0.996`, Parkinson–YZ `0.990`.
  - AAPL live trade (`Ch. 14`, `pp. 240–246`): Consensus RV `29%` vs market IV `41%` (`+41%` edge vs index `+31%`, normal AAPL `20%–25%`); realized C2C vol finished at `30.1%`!
How it could be measured:
  - Benchmark consensus RV forecast MSE/QLIKE against next-20d realized SPY variance on `2016–19` -> `2020–23`, and test `Eq. 4.16` cone percentiles as a Layer 5 sizing/entry filter on `4B.27–4B.30`.
Conflicts:
  - **Frozen-Layer Boundary:** Do NOT alter frozen Layer 1 `TOD 60m RV` or Layer 2/3 specs; use `5B.15` strictly as a **Layer 5 pre-trade option/volatility valuation & edge-hurdle module** complementing Natenberg (`5B.1–5B.7`).
  - **Verified Print Errata Caught:** Fixed `Eq. 2.15` (`c_i/o_i`), `Eq. 2.16` prose (`o_i` = open), `Eq. 2.17b–c` (`o_i/c_{i-1}` & `c_i/o_i`), `Eq. 2.21` (`Delta^4/sigma^4`), `Eq. 2.27` (intraday bar 1), `Eq. 4.14` (`2*pi*sigma_i^2`), `p. 86` (`Eq. 5.14`), and `Eq. 5.9` (`j > i`).
```

---

### Method 5B.16 — Discrete-Hedging P&L Dispersion Hurdle (`Kamal–Derman`), Leland Cost-Adjusted Volatility, Gatheral Square-Root Market Impact & Beta-Normalized Cross-Asset Greek Aggregation

```
Layer: 5 (cross-ref Layer 5 Method 5B.1 Natenberg hurdle & 5B.6 skew delta, Layer 8 Method 8B.12 hedging bands)
Method name: Kamal–Derman Discrete-Hedging Variance Hurdle, Leland Cost-Adjusted Volatility, Gatheral Market-Impact Estimator, Total Skew Delta & Beta-Normalized Greek Aggregation
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 1 (Eq. 1.7–1.12, pp. 6–7), Ch. 5 (Eq. 5.5–5.8, pp. 80–82; citing Derman 1999), Ch. 6 (Table 6.1, Eq. 6.7–6.8, 6.16–6.27, pp. 94, 101, 109–115; citing Leland 1985, Gatheral 2001), Ch. 7 (Eq. 7.1–7.10, pp. 117–123; citing Kamal & Derman 1999, Brenner & Subrahmanyam 1994)
What it claims to identify or do: Quantifies before trade entry (1) the irreducible discrete-hedging P&L standard deviation (`sigma_{P/L}`), (2) how much implied-vs-realized volatility edge is eaten by cumulative underlying delta-hedging spreads (`Leland`), (3) square-root market impact of large hedge orders (`Gatheral`), (4) exact skew-adjusted total delta, and (5) how to collapse multi-underlying option deltas/gammas into `SPY`/`SPX` ETF equivalents to save hedging costs.
Exact rule:
  1. KAMAL–DERMAN DISCRETE-HEDGING P&L DISPERSION HURDLE (Ch. 7, Eq. 7.7–7.10, p. 122):
     - Expected hedged option P&L is `E[P/L] ≈ Vega * (sigma_r - sigma_i)` (long) or `Vega * (sigma_i - sigma_r)` (short), `Eq. 1.12 / 7.1`.
     - Standard deviation of P&L from discrete rebalancing `N` times over option life `T` is:
         sigma_{P/L} ≈ sqrt(pi / 4) * Vega * sigma / sqrt(N) ≈ 0.8862 * Vega * sigma / sqrt(N)
     - **Unhedged Straddle Shortcut (`N = 1`, `Eq. 7.8–7.10`):** With `C_ATM ≈ (1/sqrt(2*pi)) * S * sigma * sqrt(T)` and `Vega_straddle ≈ (2/sqrt(2*pi)) * S * sqrt(T)`:
         sigma_{P/L, straddle} ≈ (1 / sqrt(2)) * S * sigma * sqrt(T) ≈ 0.7071 * S * sigma * sqrt(T)
     - **Pre-Trade Gate:** Compute Trade Sharpe `E[P/L] / sigma_{P/L}` BEFORE entry; reject trades where discrete-hedging variance swamps expected volatility edge!
  2. LELAND TRANSACTION-COST VOLATILITY HURDLE (Ch. 6, Eq. 6.7–6.8, p. 101):
     - Given proportional one-way underlying transaction cost `lambda` (half bid-ask spread + impact) and rebalance interval `Delta_t` (years):
       * **Long Option Effective Vol:** `sigma_hat_long = sigma * sqrt(1 - (lambda / sigma) * sqrt(8 / (pi * Delta_t)))`
       * **Short Option Effective Vol:** `sigma_hat_short = sigma * sqrt(1 + (lambda / sigma) * sqrt(8 / (pi * Delta_t)))`
     - **Pre-Trade Rule:** Only buy options when `IV < sigma_hat_long`; only sell options when `IV > sigma_hat_short`! (Worked example `p. 101`: `10%` fair vol, `1%` spread, daily hedge -> must sell at `IV > 15.9%` just to break even!)
  3. GATHERAL SQUARE-ROOT MARKET-IMPACT MODEL (Ch. 6, Eq. 6.19–6.22, pp. 111–112):
     - Log-midprice market impact of an underlying hedge order of `n` shares scales as:
         F(n) = alpha * sqrt(n),    where  alpha = sigma_t / sqrt(mu_t)
       and `sigma_t` = underlying volatility per unit time, `mu_t` = volume of shares traded per unit time (no tick-level data required; tune market prefactor if needed).
  4. TOTAL SKEW-ADJUSTED DELTA & REGIME RULE (Ch. 5, Eq. 5.5–5.8, pp. 80–82; Derman 1999):
     - Total directional delta incorporates smile movement (`Eq. 5.8`):
         Delta_total = dC / dS = Delta_BSM + Vega * (d_sigma / dS)
     - **Derman (1999) S&P 500 Regime Heuristic (`p. 80`):** Use **sticky-strike** (`d_sigma(X)/dS = 0`) when underlying is range-bound, and **sticky-delta / backbone** when underlying is trending.
  5. BETA-NORMALIZED CROSS-ASSET GREEK AGGREGATION (Ch. 6, Eq. 6.23–6.27, pp. 113–115):
     - Convert single-stock / sector option `Delta_A` and `Gamma_A` (beta `beta`, price `S_A`) into index ETF (`SPY`, price `S_I`) equivalents:
         Delta_I = beta * (S_A / S_I) * Delta_A
         Gamma_I = beta^2 * (S_A / S_I)^2 * Gamma_A
     - **Conservative Implementation (`p. 115`):** Keep individual hedging bands per underlying AND monitor aggregated `SPY`-equivalent book delta so a broad market move cannot hurt all sub-band positions simultaneously (avoid blindly cross-hedging unstable single-stock betas when speculative vol is the only edge).
Timeframes it applies to: Pre-trade option trade-plan sizing and ongoing hedging cost budgeting across daily and multi-week `SPY`/`SPX` options.
Inputs needed: Option `Vega`, `Delta_BSM`, `Gamma`, `IV`, forecast `sigma`, rebalance frequency `N` / `Delta_t`, underlying half-spread `lambda`, bar volume `mu_t`, and smile slope `d_sigma/dS`.
Parameters the author leaves open: Market-specific Gatheral prefactor (`p. 112`, `not specified` — Sinclair notes old Merrill Lynch prefactors are obsolete), exact smile backbone gradient `d_sigma/dS` (`p. 81`, chosen to match current market behavior), and exact minimum `E[P/L] / sigma_{P/L}` cutoff (`not specified`). [Suggestion: for `SPX`/`SPY` option tests (`4B.27`, `4B.29`), enforce `IV - sigma_hat_short(Leland) > 0` using `SPY` half-spread `lambda = 0.0001` (`1 bp`) and `Delta_t = 5/252` (weekly) vs `1/252` (daily), and require `E[P/L] / sigma_{P/L} >= 0.50`!]
How the author says to confirm it: Simulate hedged P&L distributions (`10,000` Monte Carlo paths, `Table 6.1`, `p. 94`) across hedging intervals (weekly `\$9,791`, daily `\$9,220`, 2x daily `\$8,830`, 5x daily `\$7,952` vs `\$10,000` frictionless) to verify exact net profit after spread drag.
Author's claimed result, if any:
  - Monte Carlo Cost Erosion (`Table 6.1, p. 94`, short `\$1,000` vega ATM 1yr at `50%` IV vs `40%` RV, `\$0.10` spread on `\$100` stock): Hedging 5×/day destroys **`20.5%`** of gross edge (`\$10,000 -> \$7,952`) vs weekly hedging losing only `2.1%` (`\$9,791`), while `Table 7.1` (`p. 120`) shows daily hedging halves P&L SD vs weekly (`\$2,615` vs `\$5,715`) — proving the exact cost-vs-variance trade-off solved by Method `8B.12`!
How it could be measured:
  - Apply `Eq. 6.7–6.8` (Leland) and `Eq. 7.7` (Kamal–Derman) directly inside our Layer 5 option-feasibility evaluator on `SPY`/`SPX` `2016–23` to verify whether short-dated (`0DTE–5DTE`) vs 2nd-month (`30–60 DTE`) options clear realistic hedging friction!
Conflicts:
  - Directly reinforces Round 1's finding that short-dated/0DTE options bleed out to friction & discrete path variance, while providing exact closed-form hurdles (`Eq. 6.7–6.8` & `7.7`) complementing Natenberg (`5B.1`, `8B.5`).
```

---

### Method 5B.17 — Bayesian Parameter-Uncertainty Kelly (`N/(N+2)`), Exact OU Mean-Reversion Sizing (`-W*Z/2`, Peak at `|Z| = sqrt(2)`), `0.75*sigma` Entry Optimum & Browne Deadline-Goal Sizing

```
Layer: 5 (cross-ref Layer 5 Method 5B.13 Chan ergodic Kelly & 5B.14 Schoenberg–Corwin theorem, Layer 6 frozen risk governor)
Method name: Bayesian Parameter-Uncertainty Kelly Shrinkage (`N/(N+2)`), Exact OU Mean-Reversion Position Sizing (`-W*Z/2`, Peak at `sqrt(2)`), `0.75*sigma` Single-Entry Optimum & Browne Deadline-Goal Sizing
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 8 ("Money Management", Eq. 8.1–8.46, Tables 8.1–8.3, Figures 8.4–8.19, pp. 131–162; citing Kelly 1956, Chapman 2007, Browne 1999/2000, Medo, Pis'mak & Zhang 2008, Thorpe 2008, Aaron Brown, Boguslavsky & Boguslavskaya 2004, Liu & Longstaff 2004, Vidyamurthy 2004)
What it claims to identify or do: Extends standard Kelly sizing to four real-world trading realities omitted by textbook binary formulas: (1) finite-sample parameter estimation uncertainty (`N/(N+2)` shrinkage & exact Kelly variance), (2) mark-to-market resolution of Proebsting's paradox, (3) optimal dynamic position sizing for mean-reverting Ornstein–Uhlenbeck processes (revealing the exact `|Z| = sqrt(2)` peak-position reversal point), and (4) fixed-deadline target-hitting sizing (`Browne`) plus `0.75*sigma` single-entry threshold optimization.
Exact rule:
  1. BAYESIAN PARAMETER-UNCERTAINTY KELLY SHRINKAGE (Eq. 8.20–8.32, pp. 144–146; Medo, Pis'mak & Zhang 2008):
     - Given `w` wins in `N` historical binary trials under a uniform prior `pi(p) = 1`:
       * Posterior mean win rate: `<p> = (w + 1) / (N + 2)` (naive `w/N` ALWAYS overestimates edge when `w/N > 0.5`!).
       * Optimal Bayesian Kelly fraction: `f_Bayes = 2*<p> - 1 = (2w - N) / (N + 2) = (N / (N + 2)) * f_naive`.
       * Exact Kelly estimation variance (delta method, `Eq. 8.32`):
           Var(f) = 4 * [ (w + 1)(w + 2) / ((N + 2)(N + 3)) - ((w + 1) / (N + 2))^2 ]
         (Example: `6/10` wins -> `SD(f) = 0.274` with `27%` probability true game is negative-EV! Even `60/100` wins still has `SD(f) = 0.097`.)
     - **Bankroll Definition & Fractional-Kelly Drawdown Law (`Eq. 8.17–8.18`, `Table 8.1`, `pp. 139, 146–148`):**
       * Define bankroll as maximum capital you can lose before abandoning the strategy (NOT clearinghouse haircut!), accounting for total replenishable wealth.
       * Probability of hitting `B * W_0` before dropping to `A * W_0` at Kelly fraction `f`:
           P(A, B) = (1 - A^(1 - 2/f)) / (B^(1 - 2/f) - A^(1 - 2/f))
         (Double-before-halve odds: `f = 1.0 -> 66.7%`, `0.8 -> 73.9%`, `0.6 -> 83.4%`, `0.4 -> 94.1%`, `0.2 -> 99.8%`.)
       * **Prospect-Theory Justification (`Ch. 10, p. 211`):** Weighting losses more heavily than gains is mathematically equivalent to fractional Kelly.
  2. PROEBSTING'S PARADOX & MARK-TO-MARKET RE-SIZING LAW (Eq. 8.41–8.42, pp. 153–154; Aaron Brown):
     - Never add new bets on improved odds using *initial* unsettled bankroll `W_0` (which leads to 100% ruin in the limit).
     - Always recompute sizing on **mark-to-market wealth** `W = ((1 + x_bar) / (1 + Y)) * W_0` where `x_bar = f^X * X + (1 - f^X) * Y`.
  3. CONTINUOUS ORNSTEIN–UHLENBECK (`OU`) MEAN-REVERSION OPTIMAL SIZING (Eq. 8.43–8.44, pp. 155–159; Boguslavsky & Boguslavskaya 2004; Liu & Longstaff 2004):
     - For a normalized zero-mean, unit-SD mean-reverting process `dS = -mu * S * dt + sqrt(2 * mu) * dZ` at current Z-score `Z` (`sigma` in Sinclair's notation) and current mark-to-market wealth `W`:
         Optimal Position = -W * Z / 2
       (Independent of reversion speed `mu`! Higher `mu` simply creates more round-trips.)
     - **CRITICAL `|Z| = sqrt(2)` PEAK-POSITION LAW (`pp. 155–156`):**
       * For `|Z| < sqrt(2) ≈ 1.414`: optimal size **increases** as the spread moves against you (edge growth dominates wealth loss).
       * **For `|Z| > sqrt(2) ≈ 1.414`: wealth depletion dominates added edge -> optimal position DECREASES (you MUST start cutting/unwinding the loser as it extends past `1.414 SD`!)**
     - **Fat-Tail / Structural-Break Override (`pp. 157–159`, `Figures 8.16–8.17`):** Under excess kurtosis `9` (logistic / Student-t noise), `Eq. 8.44` is too aggressive and blows up (`Fig. 8.17`) -> use fractional `W_0`, enter for smaller reversions, cut faster on adverse extensions, and HALT scaling immediately on unannounced volume/revaluation shocks (`IOC` `10×` ADV drop, `p. 159`).
  4. OPTIMAL DISCRETE SINGLE-ENTRY THRESHOLD (Eq. 8.45–8.46, pp. 159–161; Vidyamurthy 2004):
     - For a discrete single-entry mean-reversion rule maximizing expected total profit `2 * T * S * (1 - N(S))`:
         S_max = 0.75 * sigma
     - Because the P&L curve drops much more steeply to the left (`< 0.75 * sigma`, verified on VIX `Fig. 8.19`), err slightly *above* `0.75 * sigma` (trade slightly less often than optimal).
  5. BROWNE FIXED-DEADLINE GOAL SIZING (Eq. 8.33–8.39, pp. 150–153):
     - To maximize probability of reaching wealth goal `B` within deadline `T` (instead of waiting centuries for asymptotic Kelly dominance: `157` yrs to beat cash by 10% at 95% confidence, `p. 143`):
         f* = (1 / (sigma * sqrt(T))) * (B * exp(-rT) / W) * n( N^(-1)(W * exp(rT) / B) )
       (Equivalent to delta-hedging a binary call on wealth `W`: trades aggressively initially, automatically dials leverage down as `W -> B`; probability of success `V = N(N^(-1)(W*exp(rT)/B) + ((mu - r)/sigma)*sqrt(T))`, bankruptcy prob `1 - V`.)
Timeframes it applies to: Trade-plan sizing for all mean-reverting (`4B.5`, `4B.17`, `4B.21–4B.24`, `4B.27–4B.28`) and finite-horizon strategies.
Inputs needed: Historical trial count `N` and win count `w`, normalized spread Z-score `Z`, mark-to-market wealth `W`, strategy excess drift `mu - r` and `sigma`, optional wealth goal `B` & deadline `T`.
Parameters the author leaves open: Exact fractional multiplier for fat-tailed OU processes (`p. 157`, `not specified` — notes simulations show `Eq. 8.44` must be scaled down under excess kurtosis `9`), and exact buffer above `0.75 * sigma` (`p. 161`, `not specified`). [Suggestion: on any surviving Round 2 mean-reversion setup (`4B.5`, `4B.17`, `4B.21–4B.24`), (a) test `Z_entry in {0.75, 1.0, 1.5, 2.0}` against Vidyamurthy's `0.75*sigma` peak net of `1–2 bp` SPY/MES costs, (b) enforce Bayesian `N/(N+2)` shrinkage + `SD(f)` audit on `2016–19` design trade counts, and (c) test `|Z| = sqrt(2)` peak-position de-risking vs Chan's all-in `5B.14`!]
How the author says to confirm it: Simulate Gaussian vs fat-tailed (excess kurtosis `9`) OU equity paths (`Figures 8.14–8.17`), check empirical entry-level P&L curve (`Fig. 8.19`), and compute `SD(f)` (`Eq. 8.32`) before allocating full size.
Author's claimed result, if any:
  - VIX Bollinger simulation (`Fig. 8.19, p. 161`): Peak P&L aligns closely with theoretical `S_max = 0.75 * sigma` despite fat tails and skewness (author's claim, unverified on tradable VX futures).
  - Browne (2000) comparison (`Table 8.3, p. 152`): Accepting `1%` bankruptcy risk cuts time to beat cash by 10% (95% conf) from `157` years (Kelly) to `14` years (`1.3` yrs at `5%` risk).
How it could be measured:
  - Test `Z_entry = 0.75` vs `1.0/1.5/2.0` net of `1–2 bp` SPY/MES costs and compare constant-unit sizing vs fractional `-c * W * Z / 2` (capped/unwinding past `|Z| = sqrt(2)`) on `2016–19` -> `2020–23` surviving setups.
Conflicts:
  - **Direct Mathematical Tension with Chan's `5B.14` (Schoenberg–Corwin All-In Theorem):** Schoenberg–Corwin proves multi-level scaling-in is suboptimal for a *fixed 2-unit buying-power cap with constant `p`*, whereas Boguslavsky–Boguslavskaya (`Eq. 8.44`) proves continuous log-wealth maximization scales linearly `-W*Z/2` up to `|Z| = sqrt(2)` and *de-risks* beyond `sqrt(2)`! **Reconciliation:** Always cap final risk strictly inside frozen Layer 6 limits, and A/B test all-in (`5B.14`) vs `sqrt(2)`-peaked fractional OU scaling (`5B.17`) under real fat tails!
  - **Verified Print Errata Caught (`Ch. 8`):** `Eq. 8.9–8.11` (`p. 137`) write `W_0 * sum` instead of `ln(W_0) + sum`; `Eq. 8.34b` (`p. 150`) prints `=inf` instead of `-inf`; `Eq. 8.40` (`p. 153`) prints `+ f*W_0` instead of `- f*W_0` on the loss branch and `0.425` instead of `0.25 + 0.225 = 0.475`.
```

---

### Method 5B.18 — Pre-Committed 3-Tier Benchmark Bands, Anti-Discretionary-Override Law, Haircut-vs-Risk Separation & Persistence Diagnostics (`CPR` & `R/S` Hurst)

```
Layer: 5 (cross-ref Layer 5 Method 5B.12 Chan backtest gates, Layer 8 Method 8B.11 live triage, Layer 9 frozen journal)
Method name: Pre-Committed 3-Tier Performance Bands, Anti-Discretionary-Halving Law, Consecutive-Run Null Test, Haircut-vs-Risk Rule & `CPR` / `R/S` Persistence Diagnostics
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 9 ("Trade Evaluation", Eq. 9.1–9.14, Tables 9.1–9.2, Figures 9.4–9.8, pp. 163–185; citing Lo 2002, Christie 2005, Sortino & Price 1994, Keating & Shadwick 2002, Kestner 1996, Hurst 1951) & Ch. 10 (Eq. 10.1–10.3, pp. 198–207)
What it claims to identify or do: Establishes pre-trade evaluation and capital-allocation governance that prevents traders from aborting valid strategies during normal statistical drawdowns, overriding position sizes emotionally, confusing clearinghouse margin ("haircut") with risk, or mistaking high-Sharpe peso-problem / nonlinear equity curves for true edge.
Exact rule:
  1. PRE-COMMITTED 3-TIER BENCHMARK BANDS & SIMULATION CALIBRATION (Ch. 9, pp. 164–165, 178–179, Fig. 9.8):
     - BEFORE launching any strategy, establish exact numeric boundaries for:
       (1) **Success** (scale up), (2) **Respectability** (continue / optimize margin), and (3) **Failure** (liquidate & re-evaluate).
     - Calibrate quarterly/annual bands by Monte Carlo simulation of the strategy's expected return and Sharpe (`Fig. 9.8`: even a true `Sharpe = 4`, `100%` expected return strategy can lose `-10%` over a full 61-day quarter purely from normal sampling variance!).
     - **Falsifiable Hypothesis Law (`p. 207`):** State every trade with an explicit time/condition failure criterion (e.g., *"if spread fails to revert within 1 month, exit"* — never unfalsifiable *"volatility will revert"*).
  2. ANTI-DISCRETIONARY-HALVING LAW & CONSECUTIVE-RUN FORMULA (Ch. 9 pp. 179–180; Ch. 10 Eq. 10.1–10.3, p. 202):
     - NEVER arbitrarily cut trade size by `50%` after a normal losing streak (e.g., 2 losing days in a row on an `80%`-win strategy): discretionary size overrides become the dominant determinant of strategy P&L and inflate fixed-cost drag! Either trade full systematic size or shut the strategy off completely.
     - Probability of NO run of `j` consecutive wins (or losses, swapping `p`/`q`) in `N` independent trials (`Eq. 10.1–10.2`, **fixing dropped leading `1` in `Eq. 10.2` and `0.55^5` typo for `0.55^8` in `Eq. 10.3`**):
         q(N) ≈ [ (1 - p * x) / ((j + 1 - j * x) * q) ] * (1 / x^(N + 1)),    where  x ≈ 1 + q * p^j + (j + 1) * (q * p^j)^2
       (Check: at `p = 0.55, N = 100`, an 8-day win streak occurs `~31%` of the time purely by chance -> never scale up on streaks!)
  3. HAIRCUT ≠ RISK RULE & MULTI-METRIC WEIGHTING (Ch. 9, pp. 170–177):
     - **Haircut Rule (`p. 170`):** Clearinghouse margin/haircut (e.g., uniform `15%` equity move) is purely a **financing requirement**, NEVER a risk metric (dramatically overstates risk on `~15%` IV blue-chips and understates risk on `>100%` IV stocks!).
     - **Sharpe Ratio Sampling & Ordering Guards (`Eq. 9.2`, `Figures 9.4–9.7`, `pp. 172–177`):**
       * Standard error of Sharpe (`Lo 2002` — **fixing dimensional typo `1/sqrt(T)` in `Eq. 9.2` on `p. 172`**): `SE(SR) ≈ sqrt((1 + 0.5 * SR^2) / T)` (for `100` days at true `SR = 0.66`, simulated `SD = 1.61` and small-sample downward bias `SR / (2T)`!).
       * Pair Sharpe with **Sortino (`Eq. 9.3`)**, **Calmar (`Eq. 9.4`, rule of thumb `>= 1.0`)**, **Omega (`Eq. 9.5–9.6`)**, and **K-Ratio** (`slope / SE(slope)` of log cumulative return — detects nonlinear front-loaded equity curves like `Fig. 9.7` that share identical `SR = 5.28` with linear `Fig. 9.6`!).
  4. RELATIVE (`CPR`) & ABSOLUTE (`R/S` HURST) PERSISTENCE TESTS + OVERRIDE AUDIT (Ch. 9, Eq. 9.7–9.14, pp. 169–170, 180–183):
     - **Cross-Product Ratio (`CPR`, `Eq. 9.7–9.8`)** across two subperiods (`G` = above median, `B` = below median):
         CPR = (GG * BB) / (GB * BG),    z = ln(CPR) / sqrt(1/GG + 1/BB + 1/GB + 1/BG)
       Require `z > 1.96` (`5%` significance) before claiming relative persistence across strategies.
     - **Rescaled-Range (`R/S`) Hurst Exponent (`Eq. 9.9–9.14`)** on log returns `x_t`: `D_{t,N} = sum_{k=1}^t (x_k - M_N)`, `R = max(D) - min(D)`, `R/S = R / SD(x)` -> `ln(R/S) = h * ln(N) + ln(a)` (or short-sample approx `h = ln(R/S) / ln(N/2)`); `h > 0.5` indicates persistent returns, `h < 0.5` mean reversion.
     - **Override & Passive-Limit Audit (`pp. 169–170`):** Track ALL discretionary vetoes (both taken and rejected trades) AND measure whether working passive bid/offer limits actually beats crossing the spread vs chasing missed fills!
Timeframes it applies to: Pre-deployment strategy approval and monthly post-expiry review (`Monday after expiry`, `p. 164`).
Inputs needed: Daily gross/net strategy P&L, clearing haircut, maximum drawdown magnitude & duration, and full trade/override logs.
Parameters the author leaves open: Exact dollar/percent values of the 3 benchmark tiers (strategy-specific, derived from Monte Carlo of target Sharpe/return, `p. 178`), and exact drawdown pain thresholds (`10%` uncomfortable / `30%` survival threshold cited as rough rules of thumb, `p. 166`).
How the author says to confirm it: Simulate quarterly/annual P&L distributions (`Fig. 9.8`) before trading live, run `CPR` (`z > 1.96`) across `2016–19` vs `2020–23` splits, and audit K-ratio + Calmar alongside Sharpe so peso-problem or front-loaded curves are caught immediately.
Author's claimed result, if any:
  - Simulated 100-day GBM Sharpe (`10,000` runs, true `SR = 0.66`, `p. 172`): Mean measured `0.50`, **`SD = 1.61`** — proving short-window Sharpe alone cannot separate skill from luck.
  - Linear vs nonlinear equity curve (`Figures 9.6–9.7, pp. 175–176`): Identical `63%` return, `11.93%` vol, and **`SR = 5.28`**, cleanly distinguished by K-ratio.
How it could be measured:
  - Apply `CPR` (`Eq. 9.7–9.8`) across all Round 2 candidate strategies between `2016–19` (design) and `2020–23` (confirm) to measure whether top-half design strategies persist into the confirm period, and report K-ratio + Calmar + Lo `SE(SR)` alongside Sharpe on every passing candidate!
Conflicts:
  - **Frozen-Layer Boundary:** Do NOT edit frozen Layer 6 or Layer 9 files; use `5B.18` purely as Layer 5 pre-deployment strategy gating and anti-override sizing discipline complementing Chan's `5B.12` & `8B.11`.
  - **Verified Print Errata Caught:** Fixed `Eq. 9.2` (`p. 172`) Lo Sharpe variance `1/sqrt(T)` dimensional typo -> `Var = (1 + 0.5*SR^2)/T`, `Eq. 10.2` (`p. 202`) missing leading `1`, and `Eq. 10.3` `0.55^5` typo for `0.55^8`.
```


---

## PART V — CHART-PATTERN QUALIFICATION, THROWBACK SCHEDULING & REGIME TERTILES (THOMAS N. BULKOWSKI, *ENCYCLOPEDIA OF CHART PATTERNS*, 2ND ED., 2005)

### Method 5B.19 — Bulkowski Pattern-Qualification & Entry-Execution Protocol (Tall-and-Narrow 2×2 Size Matrix Gate, Throwback/Pullback Rebound Timing vs Breakaway-Gap Immediate Entry, S&P 500 Regime & 12-Month Range Tertile Filter, Volume Shape & Vertical-Spread Target Mapping)

```
Layer:              5 (Trade Plan & Instrument — 5B.19)
Method name:        Bulkowski Pattern-Qualification & Entry-Execution Protocol (Tall-and-Narrow 2x2 Size Gate, Two-Tranche Throwback/Pullback vs Breakaway-Gap Entry, S&P 500 Regime & 12-Month Range Tertile Filter, U-vs-Dome Volume Shape & Debit Vertical Target Mapping)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Introduction (book pp. 1–12 / pdf pp. 24–35), Ch. 23 (Gaps, book pp. 362–373 / pdf pp. 385–396), Statistics Summary — Best/Worst Size, Volume, Throwbacks & Market Regimes (book pp. 965–981 / pdf pp. 988–1004), Glossary and Methodology (book pp. 982–992 / pdf pp. 1005–1015).
What it claims to identify or do:
                    Qualifies and schedules entries across all chart-pattern setups (4B.31–4B.36) using four empirical trade-plan filters derived from >38,500 formations: (1) the Tall-and-Narrow 2x2 size matrix (vetoing short formations except HTFs), (2) choosing between immediate 100% entry (Breakaway Gaps with clear overhead) vs split 50%/50% Throwback/Pullback rebound entry (since 40%–73% of breakouts retrace in 10–11 calendar days and heavy breakout volume INCREASES throwback odds), (3) S&P 500 Bull/Bear regime & 12-month range tertile (L/C/H) alignment, and (4) U-vs-Dome volume shape and defined-risk option mapping.
Exact rule:
                    1. Gate 1 — Tall-and-Narrow 2x2 Size Matrix Filter (pp. 976–977, 987, 990):
                       - For any candidate pattern p (EXCEPT High-and-Tight Flags 4B.32A, where Short-and-Narrow is Tier 1), compute:
                         Height_Pct(p) = (Pattern_High - Pattern_Low) / Breakout_Price
                         Width_Bars(p) = k_{end} - k_{start} + 1
                       - Compare against empirical pattern-class medians H_{med} and W_{med} (daily equities: Double Bottoms ~16%–17%, 34–42d; H&S ~17%–21%, 47–54d; Symmetrical Triangles ~14.5%–18.1%, 36–42d; Rectangles ~12.6%–15.1%, 44–56d; Pipes ~11.1%–15.5%, 2w; intraday index adaptation [Suggestion]: rolling 60-session matched-pattern medians, or Pattern_High - Pattern_Low >= 2.2 * ATR_{14} and Width_Bars <= 35):
                         * Tier 1 (Tall and Narrow): Height_Pct > H_{med} AND Width_Bars <= W_{med} -> Full size (1.0x).
                         * Tier 2 (Tall and Wide): Height_Pct > H_{med} AND Width_Bars > W_{med} -> Standard size (0.75x).
                         * VETO (Short and Narrow / Short and Wide): Height_Pct <= H_{med} -> REJECT setup (except HTF 4B.32A).
                    2. Gate 2 — Two-Tranche Throwback/Pullback Rebound Entry vs Breakaway-Gap Immediate Entry (pp. 217, 379–380, 410, 477, 718–719, 754, 984, 990–991):
                       - Throwbacks/Pullbacks (returning to Breakout_Price within <= 30 calendar days after leaving visible white space) occur on 40%–73% of breakouts, peaking around 5–6 days (+7%–9%) and completing return around 10–11 calendar days (7–8 trading bars). Breakouts WITH a throwback/pullback underperform those WITHOUT by 5%–15% absolute return (H&S Bottoms +35% vs +43%, Table 24.4, p. 380; Ascending Triangles +30% vs +42%, Table 47.4, p. 719), and HEAVY breakout volume INCREASES throwback probability (H&S Bottoms 62% heavy vs 46% light, p. 380; Symmetrical Triangles 55% vs 45%, p. 754).
                       - Case 2A — Breakaway Gap + Clear Overhead (Immediate 100% Entry): If bar t breaks out via a Breakaway Gap (L_t > H_{t-1} Long; H_t < L_{t-1} Short) AND no Layer 2 S/R cluster sits within 1.0 * H of Breakout_Price, enter 100% at bar t close (p. 477).
                       - Case 2B — Non-Gap or Heavy-Volume / Nearby-Resistance Breakout (50% / 50% Split Entry): Enter 50% Tranche 1 at confirmation close bar t. Reserve 50% Tranche 2 ONLY if price retraces within 0.25 * H (or 0.5 * ATR_14) of Breakout_Price during bars [t+3, t+15] after leaving >= 1 bar of white space (pp. 990–991), holds above structural invalidation, and prints a directional rebound close (Close_{t_ret} > High_{t_ret - 1} Long; Close_{t_ret} < Low_{t_ret - 1} Short).
                    3. Gate 3 — Market-Regime & 12-Month Range Tertile (L / C / H) Filter (pp. 965–975, 992):
                       - Macro regime via SPY: Bull (Close_{SPY} > SMA_{200, SPY}) vs Bear (Close_{SPY} < SMA_{200, SPY}); never trade counter-regime breakouts at full size (Bear-market upward breakouts suffer doubled failure rates; Bull-market downward breakouts drop -15%–20% vs -24%–29% Bear).
                       - Asset 12-month range position: Tertile_Ratio = (Breakout_Price - L_{252}) / (H_{252} - L_{252}): Lowest Third L [0, 0.333], Center C (0.333, 0.667], Highest Third H (0.667, 1.0].
                         * Bull-market LONG breakouts lead in L (26 patterns) and H (23 patterns, especially HTFs, Pennants, Ascending Triangles, Double Bottoms, pp. 972–973).
                         * SHORT breakouts lead overwhelmingly in the Lowest Third L in BOTH Bull (34 / 46 patterns) and Bear (30 / 45 patterns) markets (pp. 973–975) — NEVER veto a short breakout merely because price is near its 52-week low.
                    4. Gate 4 — Option Structure Mapping ([Suggestion] integrating 5B.1, 5B.3 & 8B.14):
                       - Because confirmed Bulkowski patterns define an explicit geometric target P_{haircut} (8B.14) with 53%–86% hit rates over 7–40 bars, map entries to defined-risk debit vertical spreads (5B.3) placing the short strike at P_{haircut}; permit outright 0.60–0.70 delta options ONLY on Tier-1 Tall-and-Narrow breakaway-gap triggers clearing Natenberg's 1-SD gamma rent (5B.1) and Sinclair's VRP drag check (4B.27, 5B.15).
Timeframes it applies to:
                    Daily bars natively; adaptable to 5m / 15m / 65m bars using rolling 60-session height/width medians [Suggestion].
Inputs needed:      Pattern height H, duration W, rolling pattern-class medians H_{med} & W_{med}, Layer 2 S/R zones, SPY SMA(200), rolling 252-bar high/low [L_{252}, H_{252}], volume shape over pattern window, ATR_14.
Parameters the author leaves open:
                    Exact Tier-2 size haircut (0.75x [Suggestion]), exact 50/50 tranche split ratio ([Suggestion]), exact white-space throwback proximity band (0.25 * H or 0.5 * ATR_14 [Suggestion]), and intraday rolling-median window (60 sessions [Suggestion]).
How the author says to confirm it:
                    Volume Shape & Trend (pp. 978–981, 991): Classify intra-pattern volume profile as U-shaped (high at edges, hollow middle) vs Dome-shaped (peak in middle, low at edges). Across all 63 chapters, U-shaped volume leads in Bull Up (27 vs 15 Dome) and Bear Up (28 vs 17), while Dome-shaped volume leads in Bear Down (23 vs 18 U-shaped, pp. 978–979).
                    Invalidation: Setup fails Gate 1 (Short pattern on non-HTF), or during Case 2B throwback/pullback wait price slices through opposite pattern boundary without rebounding.
Author's claimed result, if any:
                    All stats author's claim, unverified (1991–2004 equity database, >38,500 formations):
                    - Tall-and-Narrow Dominance (pp. 976–977): Tall beats Short in 100% of major reversal/continuation classes, and Tall-and-Narrow is the #1 2x2 cell in 38+ pattern-direction pairs (+10% to +22% ARD over Short-and-Narrow; e.g., Symmetrical Triangles +41% vs +25%, Table 49.6, p. 760; H&S Bottoms +47% vs +32%, Table 24.6, p. 382; Adam & Adam Double Bottoms +48% vs +30%, Table 13.6, p. 221).
                    - 12-Month Range Tertile (pp. 972–975): Lowest Third (L) leads downward breakouts in 34 / 46 Bull categories and 30 / 45 Bear categories.
                    - Reversals vs Continuations (pp. 222, 965–971): Reversal patterns slightly outperform continuation patterns in top performance rankings.
How it could be measured:
                    Run pre-registered 2x2 factorial ablations on all Layer 4 breakout candidates (2016–19 design -> 2020–23 confirm): (a) Tall vs Short height gate, (b) immediate 100% entry vs Case 2B 50/50 throwback-rebound split stratified by gap vs heavy volume, and (c) Lowest-Third short admission vs naive "oversold veto".
Conflicts:          Directly resolves Round 1's 5.10 conflict (Option A Immediate Breakout vs Option B 3–5 Bar Pullback from Coulling/Shannon/Wyckoff): Bulkowski specifies the exact discriminator — Option A (100% immediate) wins on Breakaway Gaps with clear overhead, while Option B (split / throwback-rebound wait after white space) dominates when breakout volume is heavy (which empirically raises throwback odds 55%–62%) or overhead resistance lies within 1.0 * H. Also note that on SPY itself, equity-style 12%–20% height medians do not occur daily, requiring ATR-normalized medians [Suggestion].
```


---

## PART VI — STRATEGY FACTORY VALIDATION, MONKEY BENCHMARKS, MONTE CARLO & INCUBATION (KEVIN J. DAVEY, *BUILDING WINNING ALGORITHMIC TRADING SYSTEMS*, 2014)

### Method 5B.20 — Davey 6-Gate Strategy Factory: Data-Hygiene Guards, Preliminary Thresholds (`Table 7.1`), Isolated Entry/Exit & 3-Tier `8,000`-Run "Monkey" Benchmarks, and Nested Double Walk-Forward Protocol

```
Layer:              5 (Trade Plan & Instrument — 5B.20; cross-ref Layer 0 frozen data hygiene, Round 2 Method 5B.12 Chan backtest gates & 5B.18 Sinclair benchmark bands)
Method name:        Davey 6-Gate Strategy Factory: Data-Hygiene Guards, Preliminary Thresholds (Table 7.1), Isolated Entry/Exit & 3-Tier 8,000-Run Monkey Benchmarks, and Nested Double Walk-Forward Protocol
Source:             Kevin J. Davey, Building Winning Algorithmic Trading Systems (Wiley, 2014), Ch. 5–6 (Preliminary Analysis), Ch. 7 (Table 7.1), Ch. 8 (Strategy Development Process, Fig. 8.1), Ch. 10–13 (Data, Limited Testing, Monkey Tests, Walk-Forward Analysis, Tables 12.1–12.4, 13.1–13.2, Figs. 13.3–13.4), Ch. 14 (Back-Test Pitfalls), Ch. 17 (Documentation & Versioning) & Appendix A.
What it claims to identify or do:
                    Enforces a sequential 6-gate quantitative engineering funnel (SMART Goal -> Limited 1–2yr Feasibility + 8,000-Run Monkey Benchmark -> Unanchored / Double Walk-Forward -> 2,500-Run Monte Carlo -> 3–6 Month Incubation -> Diversification & Sizing) designed to kill 99%+ of curve-fit or noise strategies (expecting 100–200 ideas per 1 live system) before risking real capital.
Exact rule:
                    1. Gate 0 — Mandatory Data & Back-Test Engine Hygiene (Ch. 6, 10, 11, 14, 24):
                       - Require 5–10 years of data (10 yr daily swing; >= 5 yr intraday) and >= 30–100 trades per rule/parameter (e.g., 4 rules -> 120–400 trades). Always test 1 contract/unit first (never mix position sizing into initial strategy evaluation).
                       - Mandatory Real-World Costs: Never inspect a $0-cost report. Include >= $5/contract RT commission + 1–2 ticks RT slippage for market/stop orders (0 ticks limit, or 1.5–2.0 ticks conservative blended RT slippage).
                       - Limit-Order Fill Penetration Rule (Ch. 14, 24): Backtest engine MUST require price to PENETRATE the limit price by >= 1 tick to register a fill (real-world exact-touch fill rate is only 5%–30%; never accept fill-on-touch or buy-at-bar-low / sell-at-bar-high fills!).
                       - Banned Engine Traps: (a) No division, multiplication, or percentage returns on additive back-adjusted continuous futures (ratios shift at every roll and blow up near zero/negative prices, Ch. 11); (b) No settlement-price vs last-traded-price confusion on daily MOC orders (Ch. 10, Fig. 10.1); (c) No exotic historical bars (Renko, Kase, Point-and-Figure); (d) No same-bar entry+exit or stops/targets tight enough to trigger on the same bar; (e) Fixed session-hour filtering across pit-to-electronic transitions (e.g., 08:20–15:00 ET); (f) For bid-only FX feeds, use market orders only (limit/stop orders create phantom fills on winning trades, Ch. 11).
                    2. Gate 1 — Preliminary Performance Thresholds (Walk-Forward or Live Only; Table 7.1, Ch. 6):
                       - Annual Net Profit: >= $5,000/yr/contract minimum (>= $10,000 ideal).
                       - Profit Factor: > 1.0 minimum (> 1.5 ideal).
                       - Average Trade Net Profit: > $50/contract after costs.
                       - Tharp Expectancy: E_Tharp = AvgTrade_net / (-AvgLoss_net) > 0.10.
                       - Keep entry parameters <= 1–2 optimizable inputs; track strategy version letters (A, B, C...) — reaching version "M" signals over-tweaking / data burning (Ch. 17).
                    3. Gate 2 — Limited-Chunk Feasibility & Isolated Decomposition (1–2 random non-crisis years, Ch. 12):
                       - Reserve 80%–90% of history untouched; avoid starting on crisis years (2007–2009) so rules don't overfit panics.
                       - Isolated Entry Tests: (a) Symmetric Fixed Stop & Target ($500–$1,500 swing) -> Win% > 52%–60% (pre-cost) & AvgTrade > 0; (b) Fixed-Bar Exit (1–5 bars) -> verify immediate directional edge; (c) Random Exit.
                       - Isolated Exit Test: Pair exit with generic similar-style entry (X-bar breakout for trend; RSI for countertrend) + audit MAE/MFE (without overfitting to them).
                       - Core Grid Robustness Gate: Run gentle grid optimization -> PASS if >= 70% of all parameter combinations are net profitable; 30%–70% allows at most 1–2 logical tweaks; < 30% discard (or check 2x-cost inversion 4B.39C).
                    4. Gate 3 — Three-Tier "Monkey See, Monkey Do" Randomization Test (8,000 runs each, Ch. 12 & Appendix A):
                       - Match random strategies to baseline's exact (a) trade count / daily trade frequency, (b) Long/Short ratio, and (c) average bars held (`barssinceentry >= random(2 * holdbars)`, plus `SetExitOnClose` if baseline uses it):
                         * Test 1: Random Entry + Baseline Exit (8,000 runs).
                         * Test 2: Baseline Entry + Random Exit (8,000 runs).
                         * Test 3: Random Entry + Random Exit (8,000 runs).
                       - PASS Rule: Baseline must beat >= 90% of random runs on BOTH Net Profit AND Maximum Intraday Drawdown.
                       - [Erratum Fix, Appendix A Strategy 2]: Ensure Random Entry + Baseline Exit preserves the true exit sign of the baseline strategy (Appendix A mistakenly inverted Strategy 1's 2-bar stop-and-reverse exit condition).
                    5. Gate 4 — Unanchored Walk-Forward & Nested Double Walk-Forward (Ch. 13):
                       - Select In-Period (~25–50 trades per optimizable parameter; >= 30) and Out-Period (10%–50% of In-Period) BEFORE running. Prefer unanchored (rolling) windows.
                       - Fitness Function: Net Profit (default), Equity-Curve Linearity R^2 (guard against low-avg-trade cost fragility), or Return on Account = NetProfit / (MaxDD + Margin). WARNING (Table 13.2): MaxDD and ROA are NOT additive across sub-periods — recompute from raw trade series!
                       - Nested Double Walk-Forward (Fig. 13.4): If testing multiple (In, Out) window pairs, hold out the final 3 years completely untouched; optimize (In, Out) on earlier years ONLY, then run that single chosen pair ONCE on the final 3 years (pass or abandon).
                       - Always compile the stitched Walk-Forward History ("H") strategy to expose mid-trade parameter-switch distortions.
Timeframes it applies to:
                    All timeframes (intraday 15m/60m/105m and daily/weekly swing; author notes 9/10 ideas fail on 1m–5m bars and improve on 60m/240m/daily bars, Ch. 10).
Inputs needed:      Clean multi-year OHLC bars, realistic cost schedule, parameter grid, walk-forward optimizer, Monte Carlo random-entry/exit harness (8,000 runs), strategy version log.
Parameters the author leaves open:
                    Exact dollar scaling of Table 7.1 thresholds ($5k–$10k/yr, $50/trade) when migrating from full-size futures (ES/6E) to micro futures (MES = 0.1*ES) or SPY shares (normalize via Tharp Expectancy > 0.10, Profit Factor > 1.5, and basis-point/R-multiple equivalents [Suggestion]).
How the author says to confirm it:
                    Every single gate is binary pass/fail; never relax SMART goals mid-stream (only adjust via deliberate SMARTER re-evaluation between projects, Ch. 9). Strategies surviving Gate 4 MUST still pass Monte Carlo (5B.21) and 3–6 month unseen Incubation (5B.22).
Author's claimed result, if any:
                    Author's empirical funnel yield (Ch. 8, Fig. 8.1, Conclusion; author's claim, unverified): ~100–200 raw trading ideas required to produce 1 live tradable strategy; Euro Night/Day passed Table 18.1 with 85%/81% profitable grids and beat Monkeys on both entry and exit.
How it could be measured:
                    Embed directly into Claude's Round 2 SPY/MES testing harness: (a) enforce >= 1-tick limit penetration, (b) check >= 70% profitable parameter neighborhood on 2016–2019 design data, (c) run 8,000-run matched Monkey Entry / Monkey Exit / Monkey Both tests (requiring >= 90th percentile on both Net Profit and MaxDD), and (d) require Tharp Expectancy > 0.10 before advancing to 2020–2023 confirm.
Conflicts:          Strongly reinforces Chan's Backtest Validation Gates (5B.12) and Grimes's Trade-Through Fill Rule (5B.9), while adding three distinct quantitative tools not in Chan/Grimes/Sinclair: (1) the >= 70% grid-profitability rule on a 1–2 yr chunk, (2) the 3-tier matched 8,000-run Monkey Entry/Exit/Both decomposition (extending Chan's 4B.25 entry-permutation test to isolated exits and joint entry+exit), and (3) the Nested Double Walk-Forward with a 3-year untouched outer holdout. Also cautions against dogmatic "time-frame contraction/dilation" (9m/10m/11m) because non-standard bars shift bar counts/day and break institutional standard-bar clustering (Ch. 10).
```

### Method 5B.21 — Davey `2,500`-Run Bootstrap Monte Carlo Risk-of-Ruin, Daily-Netted Portfolio Diversification (`R^2` & `Ret/DD`), Outlier-Dependency Audit & Monte-Carlo-Constrained Fixed-Fractional Sizing

```
Layer:              5 (Trade Plan & Instrument — 5B.21; cross-ref Layer 6 frozen risk governor, Round 1 Method 6.8/6.10 Kelly & RoR, Round 2 Method 5B.13 Chan Kelly & 5B.17 Sinclair Bayesian Kelly)
Method name:        Davey 2,500-Run Bootstrap Monte Carlo Risk-of-Ruin, Daily-Netted Portfolio Diversification (R^2 & Ret/DD), Outlier-Dependency Audit & Monte-Carlo-Constrained Fixed-Fractional Sizing
Source:             Kevin J. Davey, Building Winning Algorithmic Trading Systems (Wiley, 2014), Ch. 7 (Detailed Analysis, Figs. 7.1–7.4, Table 7.1), Ch. 14 (Monte Carlo Analysis), Ch. 15 (Diversification, Tables 15.1–15.3), Ch. 16 (Position Sizing & Money Management, Figs. 16.1–16.2), Ch. 19 (Monte Carlo Testing, Consistency & Outlier Days, Table 19.1, Figs. 19.1–19.3) & Ch. 20 (Account & Position Sizing, Table 20.1, Figs. 20.1–20.2).
What it claims to identify or do:
                    Quantifies realistic 1-year survival risk, drawdown distribution, multi-period return consistency, outlier fragility, true multi-strategy diversification lift, minimum required account funding, and drawdown-constrained fixed-fractional contract sizing directly from walk-forward trade streams via 2,500-run bootstrap simulation.
Exact rule:
                    1. Serial-Correlation Pre-Check (Ch. 7):
                       - Run Durbin–Watson test on sequential trade PnLs BEFORE bootstrapping. If trades exhibit significant autocorrelation (e.g., trade B depends on trade A), replace i.i.d. bootstrap with Moving-Start / Start-Trade Analysis (computing return & drawdown starting at every trade index i = 1..N).
                    2. 2,500-Run 1-Year Bootstrap Monte Carlo Protocol (1 contract fixed, Ch. 7 & 14):
                       - Inputs: Base Starting Equity E_0, Quit/Ruin Equity E_quit (>= Exchange Initial Margin), Annual Trade Count N_yr, and 1-contract walk-forward trade list.
                       - For each of 2,500 runs: sample N_yr trades with replacement (halting immediately if closed equity < E_quit -> counted as Ruin).
                       - Acceptance Thresholds (Table 7.1, Ch. 7, 14, 19):
                         * Risk of Ruin (RoR): < 10% (0%–1% preferred).
                         * Median Maximum Drawdown: < 40% (subject to Davey's "Half of What You Think It Is" Law, Ch. 7: divide a trader's stated psychological max-DD tolerance by 2 to obtain the true live panic threshold!).
                         * Median Annual Return: > 40%–50% (Table 7.1 prints >40%; Ch. 7 prose states >50%).
                         * Return / Drawdown Ratio (1-yr median Calmar): > 2.0 (primary decision metric!).
                         * Multi-Horizon "Casino Consistency" (Ch. 19): Compute Prob(PnL > 0) across Weekly, Monthly, Quarterly, and Yearly horizons to verify alignment with withdrawal/survival cadence.
                    3. Outlier-Removal & Binomial Outlier-Count Stress Test (Ch. 19):
                       - Remove the top outlier winning days (e.g., > $1,000 days) and recompute expectancy. If profits depend on k_exp big days/yr (e.g., 20 big days / 614 days -> ~5/yr), compute exact probability of experiencing <= 2 big days in a calendar year (e.g., 13.6%!) -> confirms (a) whether outliers are structural (uncapped winners) vs curve-fit glitches, and (b) proves 100% trade adherence is mandatory.
                    4. Multi-Strategy Diversification Design & Daily-Netting Verification (Ch. 15 & 19):
                       - Design Rule: Vary >= 2 of {Market, Bar Size, Session Hours, Entry Logic, Exit Logic}.
                       - Daily-Netting Combination (Table 19.1): Sum all active strategies' PnL by calendar date into ONE daily PnL series before running portfolio Monte Carlo (preserves exact simultaneous-loss clustering and daily trade frequencies).
                       - 4 Diversification Checks: (a) Low daily-return correlation R^2 over full history AND rolling 6–12m windows (remembering crisis correlations spike to ~1.0); (b) Higher equity-curve linear-regression R^2 than individual strategies; (c) Combined MaxDD check; (d) Strictly higher combined Monte Carlo Return/DD and Prob(PnL > 0).
                    5. Minimum Account Funding & Monte-Carlo-Constrained Fixed-Fractional Sizing (Ch. 16 & 20):
                       - Minimum Funding Floor:
                           E_min = Exchange_Initial_Margin + Quit_Drawdown_1lot
                         (Never rely on reduced intraday broker margin to oversize; optionally seed at ~1.5x–2.0x contract equity while trading 1 contract initially to cut time-to-2nd-contract from +100% to +50%, Ch. 20.)
                       - Fixed-Fractional Sizing Formula:
                           N_contracts = floor(x * Equity / Largest_Historical_Loss)
                         where Largest_Historical_Loss is the worst single-trade or single-day loss from walk-forward history ($885 daily for combined Euro system).
                       - Constrained Optimization of x (never blind optimal f!): Sweep x in Monte Carlo across all strategies JOINTLY (respecting correlations, Fig. 16.2) and select the highest x that satisfies BOTH RoR < 10% AND Median MaxDD <= Personal_Limit (e.g., Euro system: optimal f = 0.32 gave 67.4% Median MaxDD & 21% RoR -> rejected; x = 0.175 satisfied constraints, Fig. 16.1 & 20.1). Never test 5–10 sizing models on a single historical equity curve and pick the best (hidden optimization, Ch. 16!).
Timeframes it applies to:
                    Strategy-level and portfolio-level evaluation across all trading timeframes (daily PnL aggregation recommended for multi-strategy portfolios).
Inputs needed:      Walk-forward 1-unit trade list (or daily net PnL matrix for portfolios), exchange initial margin, quit-drawdown threshold, largest historical loss, Durbin–Watson test statistic.
Parameters the author leaves open:
                    Personal drawdown ceiling (Davey uses 25%–45% for high-return futures accounts; conservative SPY/equity accounts should tighten to 10%–20% and RoR < 1% [Suggestion]); Andrea Unger alternative of co-optimizing strategy + position sizing simultaneously (Ch. 16) vs Davey's default 1-contract-first workflow.
How the author says to confirm it:
                    Verify combined portfolio Ret/DD > standalone strategies (Table 15.3: 6.7 vs 2.2 & 5.2), equity-curve R^2 improves (Table 15.1: 0.9817 vs 0.9370 & 0.9745), and verify via Monte Carlo (not single-path backtest) before modifying sizing weights (e.g., Ch. 20 2:1 unequal sizing rejected after MC showed higher capital $12.5k & lower return 255% vs 362% at same 38% DD).
Author's claimed result, if any:
                    Author's claim, unverified (Euro Day+Night portfolio): Combining Euro Night (Ret/DD 2.0–2.2, R^2 0.9370, MaxDD $3,008) + Euro Day (Ret/DD 5.2–5.45, R^2 0.9745, MaxDD $3,523) lifted combined Ret/DD to 6.6–6.7, R^2 to 0.9817, Prob>0 to 95%–98% (Weekly 59.6%, Monthly 74.8%, Quarterly 86.2%, Yearly 98.8%), and enabled x = 0.175 fixed-fractional sizing at $8,500 starting equity (1% RoR, 38.1% Median MaxDD, 362% Median Return, Ret/DD 9.55, Fig. 20.1).
How it could be measured:
                    Run 2,500-run bootstrap Monte Carlo (plus Durbin–Watson check) on every passing Round 2 SPY/MES candidate individually and on the daily-netted combined book; report RoR, Median & 95th-pct MaxDD, 1-yr Ret/DD, Weekly/Monthly/Quarterly/Yearly Prob>0, and outlier-removal sensitivity.
Conflicts:          Explicitly warns (Ch. 16) that Ralph Vince's unconstrained optimal f (x = 0.32) produces ruinous drawdowns (67.4% median DD, 21% RoR), aligning with Chan's half-Kelly / tail-risk cap (5B.13) and Sinclair's Bayesian Kelly (5B.17). Also flags a subtle portfolio caveat: daily-netting preserves historical cross-strategy correlation, whereas bootstrapping individual trades across strategies destroys contemporaneous crisis correlation.
```

### Method 5B.22 — Davey Pre-Live Incubation (`3–6` Months), 3-Part Walk-Forward Parity Gate, Anti-"Too Good to Be True" Hold, Go-Live Mid-Trade Entry Rule & Futures Rollover Hierarchy

```
Layer:              5 (Trade Plan & Instrument — 5B.22; cross-ref Layer 5 Method 5B.20–5B.21 & Layer 8 Method 8B.16 live monitoring)
Method name:        Davey Pre-Live Incubation (3–6 Months), 3-Part Walk-Forward Parity Gate, Anti-Too-Good-to-Be-True Hold, Go-Live Mid-Trade Entry Rule & Futures Rollover Hierarchy
Source:             Kevin J. Davey, Building Winning Algorithmic Trading Systems (Wiley, 2014), Ch. 14 (Incubation), Ch. 19 (Evaluating Incubation, Figs. 19.4–19.5), Ch. 21 (When to Begin Trading, Fig. 21.1), Ch. 22 (Rollover Considerations & Operational Readiness) & Ch. 23 (Superb Incubation Trap, Figs. 23.4–23.6).
What it claims to identify or do:
                    Eliminates look-ahead/coding bugs, emotional launch bias, and premature promotion of overheated strategies by mandating a 3–6 month unseen real-time incubation period verified by a 3-part statistical/visual parity test, paired with deterministic rules for initiating live exposure (including mid-trade entry) and rolling continuous futures positions.
Exact rule:
                    1. Mandatory 3–6 Month Unseen Real-Time Incubation (Ch. 14, 19):
                       - After passing Monte Carlo (5B.21), run the frozen strategy on live incoming market data for 3–6 months (checking monthly; ZERO rule edits permitted; only scheduled walk-forward parameter updates allowed).
                       - Sim vs 1-Lot Live: Paper/engine tracking suffices for standard bar/market-order systems whose fill model is verified; use 1-contract real money during incubation if the strategy relies on passive limit orders whose live fill rate is unverified.
                    2. 3-Part Walk-Forward vs Incubation Parity Gate (Ch. 19):
                       - Check 1 (Two-Sample Student's t-Test): Test H_0: mean(Incubation trades) = mean(Walk-Forward trades). Require p > 0.20 (e.g., Euro system p = 0.56 -> PASS); p in [0.00, 0.20] flags a likely development or regime-shift defect.
                       - Check 2 (Overlaid Histograms): Overlay empirical and mean/SD-matched normal histograms of walk-forward vs incubation trades (Fig. 19.4) and verify substantial distribution overlap.
                       - Check 3 (Seamless Equity-Curve Continuity): Plot stitched walk-forward + incubation equity curve (Fig. 19.5) — if the transition date is visually obvious via a sharp slope break, REJECT.
                    3. "Too Good to Be True" Incubation Hold Rule (Ch. 23, Figs. 23.4–23.6):
                       - If incubation returns massively EXCEED historical walk-forward norms OR exhibit abnormally large monthly standard deviation (violent up/down months), DO NOT promote to live capital — EXTEND incubation until performance normalizes (high variance in incubation warns of unstable behavior).
                    4. Deterministic Go-Live & Mid-Trade Entry Protocol (Ch. 21):
                       - Calendar Launch Law: Start live trading strictly on a pre-committed date after incubation (e.g., 4 months) regardless of whether the equity curve sits at a new high or in a pullback (prevents emotional timing paralysis).
                       - Open-Position Rule at Go-Live:
                         * Intraday / high-frequency systems: Always wait for the next fresh entry signal.
                         * Multi-day swing systems with an open trade: If near breakeven or currently a LOSING trade -> enter manually (improves reward-to-risk ratio vs original entry); if currently a BIG WINNING trade -> WAIT for next signal or pullback to breakeven (entering a $300-up trade with $500 target / -$250 stop degrades R:R from 2.00:1 to 0.36:1!).
                       - Always begin live trading at MINIMUM size (1 contract / base unit) to expose execution/automation bugs cheaply, scaling up only from realized strategy profits (Ch. 16, 20).
                    5. Futures Rollover Execution Hierarchy (Ch. 22 — applies to ES/MES swing holds):
                       - Back-adjusted continuous contracts preserve exact dollar P&L across rolls (closed leg + shifted stop/target on new leg sum identically to unrolled P&L).
                       - Execution priority: (1) Exchange-Supported Calendar Spread Roll (Method 3 — simultaneous fill, zero leg risk; note brokers still charge commissions on both legs), (2) Quick Market Roll (Method 1 — default for fully automated bots; pays 2 spreads), (3) Single-Leg Limit + Market (Method 2 — limit on wider spread leg only).
                       - HARD BAN: Never place simultaneous limit orders on BOTH legs of a rollover (one fills, market runs away, leaving you flat / exposed).
Timeframes it applies to:
                    Pre-live deployment phase for all intraday and swing algorithmic strategies; rollover hierarchy applies specifically to multi-day futures (ES/MES/6E).
Inputs needed:      Walk-forward trade PnL vector, 3–6 month live/incubation trade PnL vector, two-sample t-test, monthly actual vs expected PnL variance, broker calendar-spread support.
Parameters the author leaves open:
                    Exact incubation length (3–6 months; 5 months used in Ch. 19; shorter calendars require sufficient trade count, e.g., >= 20–30 trades [Suggestion]); exact t-test rejection cutoff (Davey cites 0%–20% as warning zone); exact threshold defining a "big winner" mid-trade skip.
How the author says to confirm it:
                    All three parity checks pass without an outlier-variance warning, and post-launch live fills match or beat conservative backtest expectations (Ch. 23–24). Also isolate strategies across separate accounts/brokers where practical (one strategy per account prevents orphan-position confusion; multiple brokers/clearing firms mitigate broker-fraud risk like Refco/PFG Best, Ch. 4 & 22).
Author's claimed result, if any:
                    Author's claim, unverified: Euro Day+Night passed 5-month incubation (Mar–Aug 2013, t-test p = 0.56) and went live profitably (+9.0% in first 15 weeks vs +1.0% backtest); conversely, holding back an overly hot incubated strategy (Figs. 23.4–23.6) spared real-money losses when violent down-months subsequently emerged.
How it could be measured:
                    In our 2016–2019 design -> 2020–2023 confirm research workflow, treat the final 6 months of 2023 (or live paper-trading shadow mode on IBKR TWS) as formal Davey Incubation: run the two-sample t-test (p > 0.20), histogram overlap, and variance-inflation check before allocating live capital to SPY/MES.
Conflicts:          Complements Chan's 6-step Live-vs-Backtest Divergence Triage (8B.11) and Sinclair's Pre-Committed 3-Tier Benchmark Bands (5B.18). Note a key statistical nuance: Davey's t-test is non-rejection of H_0 (a small 3-month sample has low power to reject bad strategies), so it must be paired with minimum trade count and 8B.16's Monte Carlo percentile cones & rolling Monkey decay check!
```


---

## PART VII — R-MULTIPLE EXPECTANCY-OPPORTUNITY VOLUME, FOUR POSITION-SIZING MODELS & GALLACHER VOLATILITY-UNIT SIZING (VAN K. THARP, *TRADE YOUR WAY TO FINANCIAL FREEDOM*, 1998)

### Method 5B.23 — Tharp 3D Expectancy–Opportunity Volume (`E × Opportunity`), Discrete `R`-Multiple Probability-Matrix Audit & `<= 4–5` Degrees-of-Freedom / Engine-Parity Hygiene

```
Layer:              5 (Trade Plan & Instrument — 5B.23; cross-ref Layer 5 Method 5B.12 Chan validation, 5B.20 Davey Factory & Layer 9 frozen journal)
Method name:        Tharp 3D Expectancy–Opportunity Volume (E x Opportunity), Discrete R-Multiple Probability-Matrix Audit & <= 4–5 Degrees-of-Freedom / Engine-Parity Hygiene
Source:             Van K. Tharp, Trade Your Way to Financial Freedom (McGraw-Hill, 1998), Ch. 2 (Degrees-of-Freedom & Postdictive Biases, pp. 35–37), Ch. 4 (Steps 8 & 12, pp. 73–79), Ch. 6 (Expectancy, R-Multiples & Marble Matrices, Formulas 6-1 & 6-2, Tables 6-1 to 6-10, pp. 130–159), Ch. 11 (Opportunity & Cost Factors, Table 11-1, Figs. 11-1 & 11-2, pp. 270–279) & Ch. 13 (Historical vs Real-Time Testing Discrepancy, pp. 316–317).
What it claims to identify or do:
                    Replaces win-rate obsession and raw-dollar backtest comparisons with a scale-free 3D system-evaluation architecture — decomposing every strategy into its discrete R-multiple payoff distribution ("bag of marbles"), normalizing net expectancy per $1 of initial risk (1R), multiplying by trading frequency (Opportunity) to compute daily dollar expectancy volume, and enforcing strict degrees-of-freedom and real-time-vs-historical engine parity guards.
Exact rule:
                    1. Exact R-Multiple Normalization (Ch. 6, pp. 143–145, 158):
                       - Strip out all position sizing (evaluate strictly on 1-unit / 100-share / 1-contract basis).
                       - Define 1R = initial worst-case protective stop loss on entry (in points or dollars per unit).
                       - For every closed trade i: R_i = (Net_PnL_i) / (1R_i). (Example p. 145: 104-pt 3*ATR initial stop, +558-pt profit -> +5.37R.)
                       - If initial stops were unrecorded, approximate 1R using the typical smallest non-scratch loss bin (excluding quick scratches/breakevens, p. 150 & Note 8 p. 159).
                    2. Discrete R-Multiple Probability-Matrix Expectancy (Formulas 6-1 & 6-2, pp. 138–140, 150–158):
                       - Binary form (Formula 6-1):   E_R = (PW * AW_R) - (PL * AL_R)
                       - Multi-bin form (Formula 6-2): E_R = sum_i (PW_i * AW_{R,i}) - sum_j (PL_j * AL_{R,j})
                       - Forensic Tail Audit (pp. 150–154): Inspect the discrete bin matrix ("marbles") to check (a) whether a single giant outlier win explains 100% of total profit (e.g., Table 6-3 $14,256 win vs $10,843 net; Ethel's $7,358 win vs $7,175 net) and (b) whether a single catastrophic multi-R loss (e.g., Fred's -25R loss, Table 6-7) is destroying an otherwise elite expectancy.
                       - Benchmark Guideline (p. 158): Over >= 100 trades, E_R >= +0.50R per trade is strong for a low-frequency long-term system; much lower E_R is acceptable ONLY when multiplied by high Opportunity.
                       - Prediction Trap Proof (p. 143): 90% win rate ($275 avg win) + 10% loss rate ($2,700 avg loss) yields E = 0.9*275 - 0.1*2700 = -$22.50 -> guaranteed ruin despite 90% accuracy!
                    3. 3D Expectancy-Opportunity Daily Volume (Ch. 11, Table 11-1, Fig. 11-2, pp. 273–275):
                       - Compare competing strategies strictly by Daily Expectancy Volume per $1 risked:
                           Daily_Volume = E_{R, net} * Opportunities_per_Day
                         (where E_{R, net} is AFTER brokerage commissions, bid-ask spread, slippage, and tax drag, pp. 275–277).
                       - [Erratum Fix, Table 11-1 p. 274]: Trader 3 ($0.30 net expectancy * 5 trades/day) produces **$1.50/day** (book misprints $0.15/day — off by 10x!), beating Trader 1 ($2.90 * 0.05 = $0.145/day) and Trader 2 ($0.63 * 0.5 = $0.315/day), behind Market Maker Trader 4 ($0.012 * 500 = $6.00/day).
                       - Validity Prerequisite for Opportunity Comparison (pp. 157–158): Valid ONLY if trader takes every signal, stays invested up to position-sizing capacity, and exits mechanically on signal.
                    4. Pre-Test System Hygiene & Engine-Parity Audit (Ch. 2, 4, 13):
                       - Degrees-of-Freedom Cap (p. 36): Hard limit of <= 4–5 degrees of freedom total across the entire system (e.g., 2 indicators + 2 filters max).
                       - Postdictive Error Ban (p. 36): Never allow same-bar close/high/low future info into entry/exit evaluation.
                       - Live-vs-Historical Engine Parity Check (pp. 316–317): Run a trivial 2-day breakout / 1-day exit canary strategy live on incoming data, then replay historically on the EXACT same collected data — verify 100% trade-for-trade identity to expose software/data bugs before trusting any backtest!
                       - Worst-Case Mental Scenario & Reverse-Trade Rehearsal (Ch. 4 Step 12, pp. 78–79): Pre-rehearse 1–2 day 500-pt crash shocks, currency/structural regime shifts, comms failure, and Tom Basso's exercise (imagine taking the exact opposite side of every trade).
Timeframes it applies to:
                    All timeframes (from 500-trade/day market-making to 1-trade/20-day long-term swing systems).
Inputs needed:      1-unit trade ledger with initial stop distance 1R, closed net PnL (post-commissions & slippage), trade frequency per day/year, live-vs-historical canary replay log.
Parameters the author leaves open:
                    Exact minimum E_R cutoff as a function of trade frequency (p. 158 gives +0.50R as a rule-of-thumb for low-frequency long-term systems over >= 100 trades); exact bin widths for manual R-multiple histograms (exact continuous R_i = PnL_i / 1R_i eliminates rounding error [Suggestion]).
How the author says to confirm it:
                    Check E_{R, net} > 0 AND Daily_Volume = E_{R, net} * Opps/Day competitive after realistic costs; audit top-win and worst-loss marble bins for fragility; pass the live-vs-historical canary parity test.
Author's claimed result, if any:
                    All stats author's claim, unverified: Marble Game 2 (36% win rate, 1R to 20R winners, -1R to -3R losers) produces +0.78R expectancy vs +0.20R for 60%-win 1:1 Game 1 — nearly 4x better despite half the win rate (pp. 138–140); 60-trade 1%-risk simulation of Game 2 returned +40.1% with 12.3% MaxDD despite 5-, 6-, and 10-trade losing streaks, while betting AGAINST expectancy ("right" 64% of the time with a 10-win streak!) lost -37% of capital (pp. 146–148).
How it could be measured:
                    Rank ALL Round 2 SPY/MES candidates on a unified 2016–19 design / 2020–23 confirm scorecard displaying: Win%, E_{R, net}, Opportunities/yr, Annual R-Volume = E_{R, net} * Opps/yr, Largest Single-Win % of Total Profit, Worst Single-Loss R, and Canary Live-vs-Historical Replay Match %.
Conflicts:          Reconciles Round 1's E2 FOMC pass (+44.1 bp, 8 trades/yr) vs intraday setups: E2 has positive E_R but tiny Opportunity (8/yr -> tiny annual volume unless combined with Savor–Wilson CPI/PPI/NFP 4B.1, ToM 4B.2, VRP 4B.27, etc.). Also highlights a subtle limitation of Tharp's E_R = AvgPnL / 1R: it ignores trade-return variance/autocorrelation, which is why Tharp later introduced SQN (captured in Round 1 Layer 9) and why E_R MUST be paired with Davey's Monte Carlo Ret/DD (5B.21) and Chan's Sharpe/MBL (5B.12).
```

### Method 5B.24 — Tharp Four Anti-Martingale Position-Sizing Models (`Units-per-$X`, `Equal Value`, `Percent Risk`, `Percent Volatility`), Tight-Stop Volatility Override & Gallacher `LEED` Multi-Market Scaling

```
Layer:              5 (Trade Plan & Instrument — 5B.24; cross-ref Layer 6 frozen risk governor, Round 1 Method 6.1/6.8, Round 2 Method 5B.13 Chan Kelly, 5B.17 Sinclair Kelly & 5B.21 Davey Fixed Fractional)
Method name:        Tharp Four Anti-Martingale Position-Sizing Models (Units-per-$X, Equal Value, Percent Risk, Percent Volatility), Tight-Stop Volatility Override & Gallacher LEED Multi-Market Scaling
Source:             Van K. Tharp, Trade Your Way to Financial Freedom (McGraw-Hill, 1998), Ch. 2 (Ralph Vince Ph.D. Experiment, pp. 38–39), Ch. 9 (Stop != Position Sizing, p. 244) & Ch. 12 (What Do You Mean Position Sizing?, Tables 12-1 to 12-7, Figs. 12-1 to 12-7, pp. 280–313).
What it claims to identify or do:
                    Separates position sizing ("how many units?" — answering account growth & portfolio equalization) from protective stops ("where is 1R?"), systematically compares four anti-martingale sizing algorithms across identical trading signals to prove position sizing accounts for the vast majority of return variance, and provides exact risk/volatility sizing caps plus Gallacher's concurrent-market volatility-unit scaling.
Exact rule:
                    Core Axiom (pp. 244, 285): NEVER confuse a fixed-dollar stop with "money management" — a stop sets 1R, whereas position sizing computes N_units (including N_units = 0, rejecting the trade whenever 1 unit exceeds allowable risk/volatility!). Ban martingale sizing (doubling after losses — 10 consecutive losses risks $4,095 to win $1, p. 284); use ONLY anti-martingale models (size grows with equity, shrinks during drawdowns to avoid the Table 12-1 recovery trap: -40% DD requires +66.7%, -50% requires +100%, -75% requires +300%).

                    1. Model 1 — One Unit per Fixed Amount of Money (pp. 286–290, Table 12-2):
                       - N = floor(Equity / X).
                       - Tharp's Assessment: WORST model (treats unequal instruments like Corn vs S&P/T-Bonds identically, cannot scale small accounts until equity doubles, and accepts catastrophic single-trade risk).

                    2. Model 2 — Equal Value Units (Equities / Unleveraged, pp. 290–292, Table 12-3):
                       - Divide Equity (or max total leveraged notional) into M equal buckets: N = floor((Equity / M) / Price).
                       - Equalizes dollar exposure and makes gross portfolio leverage explicit, but ignores stop risk and instrument volatility.

                    3. Model 3 — The Percent Risk Model (Recommended for Wide-Stop Trend Followers, pp. 292–296, Tables 12-4 & 12-5):
                       - Equates 1R across ALL markets and timeframes:
                           N = floor((r_pct * Equity) / (1R_per_unit))
                         where 1R_per_unit = |Entry_Price - Initial_Stop_Price| * PointValue (plus est. costs).
                       - Exact Risk-Fraction Guidelines (p. 294, for 40%–50% win rate, 2.0–2.5 R:R wide-stop systems):
                         * Managing client money: r_pct < 1.0% (Tom Basso Trendstat uses 0.8%–1.0%, p. 52).
                         * Own capital: r_pct <= 3.0% (> 3.0% = "gunslinger", Seykota & Basso, pp. 32, 294).
                         * MANDATORY TIGHT-STOP HAIRCUT (p. 294): If initial stop < 1.0 * daily range (ATR), cut r_pct guidelines by >= 50% (i.e., <= 0.5%–1.5%) OR switch to Model 4!
                         * Margin Cap Check (p. 295, Table 12-5): Even at 1%–2.5% risk, tight stops can generate notional > 100%–200% of equity -> enforce gross margin/notional ceiling!

                    4. Model 4 — The Percent Volatility Model (Recommended for Tight-Stop Systems & Gap-Exposure Control, pp. 296–298, Table 12-6):
                       - Directly resolves Gallacher's critique of Model 3 (p. 310: 2 contracts with $250 stop carry 2x overnight gap risk of 1 contract with $500 stop, because stops do NOT guarantee fill price!).
                       - Equates daily market fluctuation across all portfolio positions:
                           N = floor((v_pct * Equity) / (ATR_M * PointValue))
                         where ATR_M is 10-day (Dow 30 test, p. 304) or 20-day (55/21 futures test, p. 297) simple moving average of True Range.
                       - Calibration Guideline (pp. 298, 304): v_pct in [0.5%, 1.0%] per position (Table 12-6 shows 1% 20d-ATR volatility sizing matches ~5% 21d-stop Percent Risk in leverage intensity!).

                    5. Model 5 — William Gallacher's LEED Volatility-Adjusted Multi-Market Unit Model (pp. 310–312):
                       - Choose maximum tolerable Largest Expected Equity Drop (LEED, e.g., 25%–50%) and assume it can happen tomorrow.
                       - Scale required equity per $1,000 of daily dollar range by number of simultaneous markets traded:
                         * 1 instrument alone:      $40,000 equity per $1,000 daily range (i.e., 2.50% daily-vol ceiling)
                         * 2 simultaneous markets:  $28,000 equity per $1,000 daily range per market (~$40k / sqrt(2))
                         * 4 simultaneous markets:  $20,000 equity per $1,000 daily range per market ($40k / sqrt(4) = $20k)
                       - Note: Follows exact 1/sqrt(K) independent-portfolio scaling (40k -> 28.3k -> 20k)!
Timeframes it applies to:
                    All timeframes (daily/swing equities & futures, intraday tight-stop systems via Model 4 Percent Volatility).
Inputs needed:      Current mark-to-market account equity, initial stop distance 1R_per_unit, 10d or 20d ATR, point/share multiplier, margin requirement, concurrent active position count K.
Parameters the author leaves open:
                    Exact choice between Model 3 (Percent Risk) vs Model 4 (Percent Volatility) for hybrid stops (rule of thumb: take min(N_risk, N_vol) [Suggestion] to bound both stop risk AND overnight gap exposure simultaneously!); exact equity definition (Core Equity vs Total Marked-to-Market Equity; Ch. 12 examples use current total equity).
How the author says to confirm it:
                    Simulate identical strategy signals across Models 1–4 (and sweep r_pct / v_pct as in Tables 12-4 & 12-6) to verify that maximum peak-to-trough drawdown, margin calls (= 0), and rejected-trade count stay strictly inside pre-set Ch. 3 objectives.
Author's claimed result, if any:
                    All stats author's claim, unverified (Athena software tests):
                    - Dow 30 Stocks (Jan 1992–Jun 1997, $1M start, 0.5% cost, IDENTICAL 595 trades from 45d breakout / 3*ATR trail, 45.9% wins, pp. 300–306):
                      * Baseline (100 sh):      +$32,567   (0.58% CAGR,  0.75% MaxDD)
                      * Model 1 (100sh/$100k):  +$237,457  (5.75% CAGR,  7.13% MaxDD)
                      * Model 2 (3% Equal Val): +$231,121  (3.86% CAGR,  3.72% MaxDD)
                      * Model 3 (1% Risk):      +$1,840,493 (20.92% CAGR, 14.14% MaxDD)
                      * Model 4 (0.5% 10d ATR): +$2,109,266 (22.93% CAGR, 16.61% MaxDD) — 64.8x baseline dollar profit from sizing ALONE!
                    - 55/21 Breakout across 10 Futures (1981–1991, $1M start, Tables 12-2, 12-4, 12-6): Model 3 optimal R:R at 25% risk has catastrophic 83.36% MaxDD & 47 margin calls (breaks down at 35%: -104.4% DD); safe institutional zone 1.0%–2.5% risk (7.2%–19.2% CAGR, 13.2%–29.1% DD, 0 margin calls) or 0.5%–1.0% volatility (20.3%–40.0% CAGR, 30.6%–49.5% DD, 0 margin calls).
                    - Ralph Vince 40-Ph.D. Experiment (pp. 38–39, 282): 38 / 40 Ph.D.s (95%) lost money on a 60%-win 1:1 game due to gambler's-fallacy martingale sizing!
How it could be measured:
                    For any passing Round 2 SPY/MES setup, benchmark fixed 1-unit vs Model 3 (Percent Risk at 0.5%–1.0%) vs Model 4 (Percent Volatility at 0.5% 10d-ATR) vs composite min(N_risk, N_vol) strictly subject to frozen Layer 6 portfolio caps; verify zero margin calls and confirm gap-risk control on tight-stop intraday setups.
Conflicts:          Explicitly resolves the tension between stop-based sizing (Model 3) and gap/exposure risk (Gallacher critique, p. 310): on tight-stop SPY/MES intraday or breakout setups, Model 3 alone can create dangerous notional leverage -> using min(N_risk, N_vol) (combining Model 3 & Model 4) caps BOTH normal 1R stop loss AND black-swan overnight/news gap risk! Aligns with Tom Basso's dual initial-risk + ongoing-volatility portfolio cap (p. 57) and Layer 6's frozen risk ceilings.
```


---

## PART VIII — `150,000`-SAMPLE PERFORMANCE CONTESTS, HEIGHT/WIDTH REVISION & ZERO-LOOK-AHEAD CONTEXT RULES (THOMAS N. BULKOWSKI, *ENCYCLOPEDIA OF CHART PATTERNS*, 3RD ED., 2021)

### Method 5B.25 — Bulkowski 3rd-Ed `150,000`-Sample Cross-Pattern Selection Matrix (`Tables 1.1–1.8`: Tall + Wide Revision, Throwback Penalty, Volume Downgrade & Trend-Start Hygiene)

```
Layer:              5 (Trade Plan & Instrument — 5B.25; updates/revises Round 2 Method 5B.19 with 2021 3rd-Ed 150,000-sample Performance Contests)
Method name:        Bulkowski 3rd-Ed 150,000-Sample Cross-Pattern Selection Matrix (Tables 1.1–1.8: Tall + Wide Revision, Throwback Penalty, Volume Downgrade & Trend-Start Hygiene)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns, 3rd Ed. (Wiley, 2021), Ch. 1 (Performance Contests, Tables 1.1–1.8), Introduction (The Database & Perfect-Trade Testing), & Glossary (Overshoot/Undershoot, Trend Start, Yearly Position).
What it claims to identify or do:
                    Ranks every structural chart-pattern filter empirically across 150,000 patterns (3 decades, 75 pattern types) using head-to-head "Performance Contests" to identify which filters produce large, durable selection lift (Height, Trend Alignment, Avoiding Throwbacks, Bull-Market Width) versus weak/overrated filters (Volume Trend, Breakout Volume, Breakout-Day Gaps, Reversal-vs-Continuation spread).
Exact rule:
                    1. Primary Selection Filters (Wide Performance Spreads — Tables 1.2, 1.3, 1.5, 1.8):
                       - Filter A — HEIGHT (#1 Structural Filter, Table 1.2): Compute Height_pct = (Pattern_High - Pattern_Low) / Breakout_Price vs historical median. Trade TALL (> median) patterns and filter out SHORT (<= median) patterns. Tall beats Short in 89%–100% of contests with large spreads (+46% vs +39% bull up; +30% vs +25% bear up; -17% vs -13% bull down; -23% vs -21% bear down).
                       - Filter B — WIDTH (MAJOR 3RD-ED REVISION TO 5B.19!, Table 1.3): Measure calendar-day duration from pattern start to end vs median width. In BULL markets, **WIDE outperforms NARROW** in 81% of UP contests (+45% vs +40%) and 85% of DOWN contests (-16% vs -14%); in BEAR markets width is a 50% tie (+28% vs +27%, -23% vs -22%). Directly overturns the 2nd edition's blanket "Tall and Narrow" rule — use **Tall + Wide** in bull markets!
                       - Filter C — MARKET-TREND ALIGNMENT (Table 1.8): Probability of > 20% post-breakout trend change is 55% for Bull-Up and 49% for Bear-Down, vs only 28% for counter-trend Bull-Down ("swimming against the current") -> trade with the primary S&P 500 market & industry trend (Ch. 1).
                       - Filter D — THROWBACK / PULLBACK PENALTY (Table 1.5): Throwbacks/pullbacks occur in 63%–65% of all breakouts (defined as returning to/near breakout within 30 calendar days with visible whitespace) and HURT post-breakout performance in 89%–100% of contests (+40% vs +48% bull up; +25% vs +33% bear up; -14% vs -17% bull down; -20% vs -26% bear down).
                    2. Weak / Overrated Filters (Downgraded by 150,000-Sample Evidence — Tables 1.1, 1.4, 1.6, 1.7):
                       - VOLUME TREND (Table 1.6, linear regression from pattern start to end): Rising volume wins 61%–62% on UP breakouts but only by +2 pp (+44% vs +42% bull; +29% vs +27% bear); DOWN breakouts tie completely (-15% vs -15% bull; -22% vs -22% bear). Bulkowski explicitly concludes: "technical analysts put too much emphasis on volume" (every share sold has a buyer!).
                       - BREAKOUT-DAY VOLUME (Table 1.7, vs prior 30-day average excluding breakout day): Heavy wins 79% on UP breakouts but only by +2–3 pp (+43% vs +41% bull; +29% vs +26% bear) and ties on DOWN breakouts (-15% vs -15%; -22% vs -22%). Do NOT reject valid patterns solely for light breakout volume!
                       - BREAKOUT-DAY GAP (Table 1.4, entered next-day open): Marginally helps bull UP (+45% vs +42%, 68%) and bull DOWN (-16% vs -15%, 85%), ties in bear UP (50%, +28% vs +28%) -> weak standalone filter.
                       - REVERSAL vs CONTINUATION (Table 1.1): Reversals beat continuations on UP breakouts (55% bull: +43% vs +42%; 73% bear: +30% vs +26%); Continuations beat reversals on DOWN breakouts (87% bull: -16% vs -14%; 75% bear: -23% vs -22%) -> narrow 1–4 pp spreads.
                    3. Exact Zero-Look-Ahead Measurement Hygiene (Glossary & Introduction):
                       - Yearly Position Tertile (Glossary): Compute 12-month [Low, High] strictly ending the DAY BEFORE breakout (zero breakout-day leakage), partition into Low / Middle / High thirds.
                       - Trend Start & 2-Week Overshoot/Undershoot Rule (Glossary, Fig. G4): Walk backward from pattern start to find the highest high (for inbound downtrend) or lowest low (for inbound uptrend) before a >= 20% close-to-extreme move, strictly IGNORING brief price overshoots/undershoots within 2 weeks before pattern start.
                       - Entry Execution Realism (Introduction & Glossary): Default book test enters next-day OPEN after breakout close; buy-stop 1 cent above breakout (filled at max(buy_stop, next_open)) typically achieves better average fill price than waiting for next-day open.
                       - Database Quality Screen (Introduction): Exclude stocks < $5/share or < 100,000 daily volume; include delisted/bankrupt/merged tickers to eliminate survivorship bias; split-adjusted (non-dividend-adjusted).
Timeframes it applies to:
                    Daily swing bars natively (with 30-day volume baseline, 30-calendar-day throwback window, and 12-month yearly range).
Inputs needed:      Daily OHLCV bars, pattern height/width & rolling design-period medians, prior 12-month High/Low (ending t-1), S&P 500 bull/bear regime flag, 30-day avg volume.
Parameters the author leaves open:
                    Exact bull/bear real-time regime classifier (Bulkowski uses historical S&P 500 20% peak-to-trough dates in hindsight: 2000-03-24..2002-10-10 and 2007-10-12..2009-03-06 -> live systems MUST substitute a strictly causal regime filter such as SPY > SMA_200 or VIX < 35 [Suggestion]); exact composite scoring weights (references his separate book Trading Classic Chart Patterns).
How the author says to confirm it:
                    Run head-to-head Performance Contests across your target universe (design 2016–19 -> confirm 2020–23), keeping ONLY filters that widen net after-cost expectancy by a statistically meaningful margin (rejecting 1–2 pp noise filters like raw volume slope!).
Author's claimed result, if any:
                    All stats author's claim, unverified (Tables 1.1–1.8, 150,000 patterns across 1,396 stocks, 1991–2020):
                    - Height (Tall vs Short): 89%–100% wins, +7 pp bull-up / -4 pp bull-down spread.
                    - Throwback/Pullback Absence: 89%–100% wins, +8 pp bull-up / -6 pp bear-down spread.
                    - Width (Wide vs Narrow, bull): 81%–85% wins, +5 pp bull-up / -2 pp bull-down spread.
                    - Volume Trend / Breakout Volume: <= 2–3 pp UP spread, 0 pp DOWN spread.
How it could be measured:
                    On SPY/MES & S&P 500 constituents (2016–19 design -> 2020–23 confirm), run an ablation comparing 2nd-ed. "Tall & Narrow" (5B.19) vs 3rd-ed. "Tall & Wide + Causal Bull Regime" (5B.25), and verify whether dropping volume-trend / breakout-volume filters reduces degrees of freedom without hurting net R-expectancy (consistent with Tharp's <= 4–5 DoF rule, 5B.23!).
Conflicts:          DIRECT REVISION OF 2ND EDITION (5B.19): 5B.19 recommended "Tall and Narrow" based on the 2005 38,500-sample subset; the 2021 150,000-sample Performance Contests (Table 1.3) prove **WIDE beats NARROW 81%–85% in bull markets**! Also reinforces Round 1's SPY Volume-Sequence FAIL: Bulkowski's own 150,000-sample study confirms volume slope and breakout-day volume add minimal predictive spread (0–3 pp) compared to pattern height and primary market trend.
```


---

## PART IX — ANTI-OVERFITTING HORIZONS, HANDCRAFTED/BOOTSTRAPPED BLENDING, VOLATILITY TARGETING & COST SPEED LIMITS (ROBERT CARVER, *SYSTEMATIC TRADING*, 2015)

### Method 5B.26 — Carver Anti-Overfitting Validation Protocol: Multiple-Testing Sharpe Cutoffs (`Tables 3–4`), `T`-Test Horizon Limits (`Tables 5–6`), Instrument Pooling & Backtest Pessimism Haircuts (`Table 14`)

```
Layer:              5 (Trade Plan & Instrument — 5B.26; cross-ref Layer 5 Method 5B.12 Chan MBL, 5B.18 Sinclair benchmark bands, 5B.20 Davey Factory & 5B.23 Tharp DoF)
Method name:        Carver Anti-Overfitting Validation Protocol: Multiple-Testing Sharpe Cutoffs (Tables 3–4), T-Test Horizon Limits (Tables 5–6), Instrument Pooling & Backtest Pessimism Haircuts (Table 14)
Source:             Robert Carver, Systematic Trading (Harriman House, 2015), Ch. 3 (Fitting: Expanding OOS, Multiple Testing Tables 3–4, T-Test Horizons Tables 5–6, Pooling, pp. 56–79) & Ch. 4 (Backtest Pessimism Factors Table 14, pp. 99–100).
What it claims to identify or do:
                    Quantifies exactly how much historical data is required to separate genuine alpha from random noise or to choose between competing rules, proves mathematically why selecting the "best" single parameter variation on short histories destroys OOS Sharpe, and assigns explicit deflation haircuts to backtested Sharpe ratios before sizing live risk.
Exact rule:
                    1. Multiple-Testing False-Positive Sharpe Cutoffs (5% chance of accepting >= 1 zero-SR rule, Table 4):
                       - 1 rule tested:    1 yr -> SR >= 1.5 |  5 yrs -> 0.7 | 10 yrs -> 0.5 | 30 yrs -> 0.4
                       - 5 rules tested:   1 yr -> SR >= 2.3 |  5 yrs -> 1.1 | 10 yrs -> 0.8 | 30 yrs -> 0.5
                       - 10 rules tested:  1 yr -> SR >= 2.8 |  5 yrs -> 1.2 | 10 yrs -> 0.8 | 30 yrs -> 0.6
                       - 50 rules tested:  1 yr -> SR >= 3.4 |  5 yrs -> 1.5 | 10 yrs -> 1.0 | 30 yrs -> 0.6
                       - 100 rules tested: 1 yr -> SR >= 3.4 |  5 yrs -> 1.5 | 10 yrs -> 1.1 | 30 yrs -> 0.7
                       -> Operational Law: Keep candidate idea pool tiny; testing 50–100 variations on <= 5 years of SPY data requires unrealistically huge SR (>= 1.5) just to keep false-positive risk at 5%!
                    2. Years Needed to Pass 2-Sigma Profitability T-Test (p < 2.5% one-sided, Table 5):
                       - True SR = 0.2 -> 45 yrs | 0.3 -> 37 yrs | 0.4 -> 33 yrs | 0.5 -> 20 yrs | 0.7 -> 10 yrs | 1.0 -> 6 yrs | 1.5 -> 3 yrs | 2.0 -> 1.4 yrs.
                       - Skew Penalty (Footnote 50): At true SR = 1.0, a negative-skew volatility-selling strategy requires ~3 MORE years of history to pass the T-test than a positive-skew trend follower! Never compare negative-skew and positive-skew rules on raw SR alone!
                    3. Years Needed to Prove Rule A Beats Rule B (Table 6, vs baseline SR = 0.30):
                       - At corr = 0.0:  ΔSR = 0.1 -> 47 yrs | ΔSR = 0.25 -> 45 yrs | ΔSR = 0.5 -> 37 yrs | ΔSR = 1.0 -> 11 yrs.
                       - At corr = 0.8:  ΔSR = 0.1 -> 44 yrs | ΔSR = 0.25 -> 32 yrs | ΔSR = 0.5 -> 10 yrs | ΔSR = 1.0 -> 2.5 yrs.
                       - At corr = 0.95: ΔSR = 0.1 -> 37 yrs | ΔSR = 0.25 -> 10 yrs | ΔSR = 0.5 ->  3 yrs | ΔSR = 1.0 -> 0.5 yrs.
                       -> Operational Law: Do NOT drop variations based on short-window SR; select variations strictly by non-performance behavior (speed, turnover cost, pairwise correlation <= 0.95) and BLEND them!
                    4. Mandatory Expanding-Window OOS & Cross-Instrument Pooling (Ch. 3):
                       - Ban in-sample fitting; prefer EXPANDING-window OOS ("anchored fitting") over half-split (wastes 50% of data) or short rolling windows (too noisy for statistical significance).
                       - Pool generic rules across multiple correlated/diversified instruments (e.g., SPY + QQQ + IWM + ES + Euro Stoxx) rather than fitting separate parameters per ticker — pooling lifts rule SR (e.g. 0.30 -> 1.13), slashing validation horizon from 45 yrs to 11 yrs!
                    5. Mandatory Backtest Pessimism Haircut Before Sizing Risk (Table 14, assuming 25% secular-trend non-repeatability):
                       - Single-period optimization (uses SR, in-sample):  multiply backtest SR by **0.25** (75% haircut!)
                       - Bootstrapping (uses SR, in-sample):               multiply by **0.60**
                       - Handcrafted (uses SR, in-sample):                 multiply by **0.65**
                       - Handcrafted (NO SR used, in-sample):              multiply by **0.70**
                       - Expanding OOS Bootstrapping / OOS Single-period:  multiply by **0.75**
                       - Hard Realism Ceiling (Ch. 9): Cap expected live portfolio SR at **<= 1.0** regardless of backtest!
Timeframes it applies to:
                    All backtest validation horizons across daily, swing, and multi-year systematic pipelines (including the A100 multi-candidate search!).
Inputs needed:      Number of rules/variations tested M, history length T (years), realized annual return series, pairwise return correlation, fitting methodology (IS/OOS/handcrafted/bootstrapped), return skewness.
Parameters the author leaves open:
                    Exact expansion start length (minimum initial warm-up window before first OOS year); exact adjustment to Table 14 factors for strategies far more complex than Carver's 4-rule/6-instrument benchmark ("more complicated systems will require larger corrections").
How the author says to confirm it:
                    Benchmark "pick best variation last year" vs "random variation" vs "equal blend of all variations" on the target market (on CME Gold 90-variation A/B system, 1-yr best-picker got SR 0.07, random got 0.20, equal blend got 0.33!); verify every A100 survivor clears Table 4's multiple-testing cutoff.
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - CME Gold 90-variation test (Ch. 3): 1-yr rolling "best" picker = SR 0.07; random yearly picker = SR 0.20; equal blend of all 90 = SR 0.33.
                    - 6-instrument Ch. 15 system (Ch. 4): In-sample single-period optimization inflated SR to 0.84 (collapsing to 0.30 OOS!), whereas OOS bootstrapping achieved 0.52 and in-sample handcrafting achieved 0.54.
How it could be measured:
                    Apply Table 4 cutoffs directly to Claude's Round 2 test battery and the A100 sweep (e.g., if testing ~50 Layer 4 candidates on 4-yr 2016–2019 design + 4-yr 2020–2023 confirm, demand pooled multi-index confirmation across SPY/QQQ/IWM/DIA/ES and deflate any surviving SR by 0.65–0.75 per Table 14 before computing live risk targets!).
Conflicts:          Directly warns against the A100 "test 100 variations and pick the single highest-SR winner on 4 years of SPY" trap: Table 4 proves that testing 100 zero-edge rules on 5 years yields false positives up to SR 1.5! Reinforces Chan's MBL (5B.12) and Davey's Monkey Benchmark (5B.20), and explicitly favors **blending uncorrelated parameter variations** over picking a single peak!
```

### Method 5B.27 — Carver Modular Forecast/Portfolio Blending (`Handcrafting` `Table 8`, `Bootstrapping`, `FDM`/`IDM` Capped `2.5`) & Half-Kelly Skew-Halved Volatility Targeting (`Tables 20–27`)

```
Layer:              5 (Trade Plan & Instrument — 5B.27; cross-ref Layer 6 frozen risk governor, Layer 5 Method 5B.13 Chan Kelly, 5B.17 Sinclair Bayesian Kelly & 5B.24 Tharp Percent Volatility)
Method name:        Carver Modular Forecast/Portfolio Blending (Handcrafting Table 8, Bootstrapping, FDM/IDM Capped 2.5) & Half-Kelly Skew-Halved Volatility Targeting (Tables 20–27)
Source:             Robert Carver, Systematic Trading (Harriman House, 2015), Ch. 4 (Tables 8, 12), Ch. 8 (Combined Forecasts, Table 18), Ch. 9 (Volatility Targeting, Tables 20–27), Ch. 10 (Position Sizing), Ch. 11 (Portfolios, Table 29), Ch. 12 (Min 4-Block Rule), Appendix C (Bootstrapping & Rule-of-Thumb Correlations Tables 50–57), & Appendix D (FDM/IDM & 36d EWMA Volatility).
What it claims to identify or do:
                    Provides a complete, modular, non-overfitted mathematical pipeline connecting heterogeneous Layer 4 trading signals to exact integer contract/share positions — combining signals via correlation-tree Handcrafting or Block Bootstrapping, restoring target volatility via capped Diversification Multipliers (`FDM`/`IDM`), and targeting Half-Kelly volatility (halved again for negative skew) with daily equity roll-up.
Exact rule:
                    1. Portfolio Weighting — Two Robust Methods (Ch. 4, 8, 11, Appendix C; all components volatility-standardized):
                       - Method A — Non-Parametric Block Bootstrapping (preferred when coding): Run 100 iterations drawing random blocks of length = 10% of total history (e.g., 3-yr blocks from 30-yr history; block sampling preserves serial dependence), run long-only sum-to-1 Markowitz SR optimization on each subsample, and average weights across all 100 runs (on expanding OOS windows).
                       - Method B — Bottom-Up Correlation-Tree Handcrafting (Table 8, negative correlations floored at 0):
                         Group most correlated rules/instruments into <= 3-member clusters (repeating hierarchically across levels):
                         * 1 asset: 100% | 2 assets: 50%/50% | Any N with identical corr: equal 1/N.
                         * 3 assets (corr AB, AC, BC rounded to {0, 0.5, 0.9}):
                           (0, 0.5, 0) -> 30/40/30% | (0, 0.9, 0) -> 27/46/27% | (0.5, 0, 0.5) -> 37/26/37% |
                           (0, 0.5, 0.9) -> 45/45/10% | (0.9, 0, 0.9) -> 39/22/39% | (0.5, 0.9, 0.5) -> 29/42/29% | (0.9, 0.5, 0.9) -> 42/16/42%.
                         * SR Weight Adjustment (Table 12): If < 10 yrs data, multiplier = 1.00 (NO SR adjustment!). With >= 10 yrs uncertain SR (Col B): ΔSR = -0.50 -> 0.65x, -0.25 -> 0.85x, +0.25 -> 1.15x, +0.50 -> 1.35x. With known cost differences (Col A): ΔSR = -0.50 -> 0.32x, -0.10 -> 0.85x, +0.10 -> 1.19x, +0.50 -> 1.83x; renormalize to 100%.
                         * Subsystem Correlation Rule of Thumb (Ch. 11 & App. C): Dynamic trading subsystem corr ≈ 0.70 * underlying instrument return corr (1.0 * for static allocators). Rule correlations (Table 56): different styles (e.g. trend vs carry) ≈ 0.25; same style different rules ≈ 0.50.

                    2. Forecast & Instrument Diversification Multipliers (FDM & IDM, Ch. 8, 11, Appendix D):
                       - Floor all negative correlations in matrix H at 0.0 (to prevent crisis blow-ups!).
                       - Exact formula:  DM = min(2.5,  1 / sqrt(w^T * H * w))
                       - Apply FDM to weighted forecasts, then re-cap:
                           CombinedForecast_i(t) = clip(FDM * sum_k(w_k * f_{i,k}(t)), -20, +20)
                       - Semi-automatic IDM (Ch. 11): IDM = min(2.5, MaxConcurrentBets / AvgConcurrentBets); equal instrument weight = 1 / MaxConcurrentBets.

                    3. Half-Kelly Skew-Halved Volatility Targeting (Ch. 9, Tables 24–26):
                       - Full Kelly optimal annual volatility target equals expected SR (e.g. SR 0.50 -> 50% vol, Table 24).
                       - Recommended Safe Target (Table 25, using Table 14 deflated Realistic_SR capped at <= 1.0):
                         * Zero or Positive Skew (Half-Kelly):   VolTarget_pct = min(50%, 0.50 * Realistic_SR)  (e.g., SR 0.40 -> 20%, SR 0.50 -> 25%, SR 0.75 -> 37%).
                         * Negative Skew (Quarter-Kelly! e.g., VRP/options/carry): VolTarget_pct = min(25%, 0.25 * Realistic_SR) (e.g., SR 0.40 -> 10%, SR 0.50 -> 12%, SR 1.0 -> 25%).
                       - Daily Equity Roll-Up (Ch. 9): Recalculate TradingCapital daily (add profits/deposits, subtract losses/withdrawals) so AnnualCashVolTarget = VolTarget_pct * CurrentCapital and DailyCashVolTarget = AnnualCashVolTarget / 16 (sqrt(256)). Never raise VolTarget_pct mid-flight; one-off downward cuts only if pain exceeds tolerance.
                       - Low-Vol Leverage Trap Ban (Ch. 9 & 10): Exclude ultra-low-vol pegged/ZIRP assets (like 2015 EUR/CHF at 1% vol -> 50x leverage wipeout!).

                    4. Exact End-to-End Position Sizing Chain & 4-Block Minimum Capital Gate (Ch. 10–12, App. D):
                       - Daily price volatility sigma_pct(t): 36-day EWMA of squared daily pct returns (alpha = 2/37 = 0.054, equivalent to 25d SMA; Appendix D).
                       - BlockValue = 0.01 * Price * PointMultiplier (cash value of a 1% move in 1 block).
                       - InstrumentCurrencyVol (ICV) = BlockValue * (100 * sigma_pct(t));  InstrumentValueVol (IVV) = ICV * FX_rate(instr/acct).
                       - VolatilityScalar = DailyCashVolTarget / IVV.
                       - SubsystemPos = (CombinedForecast * VolatilityScalar) / 10.
                       - PortfolioPos = SubsystemPos * InstrumentWeight * IDM.
                       - Round ONLY at the very end: RoundedTargetPos = round(PortfolioPos) (no intermediate rounding!).
                       - Minimum Capital / Contract Granularity Gate (Ch. 12): Require MaxPos = 2 * VolatilityScalar * InstrumentWeight * IDM >= 4 instrument blocks (at max forecast 20; >= 4 blocks for constant +10 allocator = 1 * VolScalar * w * IDM). If < 4 blocks (e.g. ES on small capital -> switch to MES or SPY shares!), reduce instrument count or drop instrument.
Timeframes it applies to:
                    Daily portfolio rebalancing & volatility targeting natively (applicable across SPY/MES/SPX multi-strategy books and the standalone Crypto Perp CTA).
Inputs needed:      Current mark-to-market equity, realistic post-haircut SR & skew sign, 36d EWMA daily return vol, point multiplier, FX rate, forecast/subsystem correlation matrix H, rule/instrument weights w.
Parameters the author leaves open:
                    Exact personal pain ceiling below Table 25's Half/Quarter-Kelly upper bound (Carver personally runs 25% vol despite his 37% Half-Kelly ceiling); exact block length for bootstrapping (default 10% of history).
How the author says to confirm it:
                    Verify realized annualized portfolio volatility tracks VolTarget_pct over multi-year OOS windows, check Table 20–23 drawdown/worst-day tolerances match owner psychology, and confirm MaxPos >= 4 blocks on every traded ticker (MES/SPY over ES for small accounts!).
Author's claimed result, if any:
                    All stats author's claim, unverified: Tables 20–23 (SR 0.50, $100k): at 25% vol target, 10-yr chance of losing half is < 1% (worst daily loss/month $2.5k zero-skew, $3.1k neg-skew, $2.0k pos-skew; 10% worst DD $9.3k); at 50% vol, chance of losing half jumps to 10%; at 100% vol, 40%; at 200% vol, 93%! Table 27 shows naive "10% risk/trade held 1 week across 2 bets" implies a suicidal 160% annual volatility target!
How it could be measured:
                    Use Carver's exact modular chain (`5B.27`) as the unified **Layer 5/6 Portfolio Aggregator** combining all Round 2 SPY/MES/SPX survivors (e.g. Macro Drift `4B.1` + ToM `4B.2` + RSI(2) `4B.5` + Gated VRP `4B.27` + Trend-Gap `4B.22`): enforce Quarter-Kelly vol ceiling on negative-skew VRP sleeves, floor negative correlations at 0 inside `FDM`/`IDM` (capped `2.5`), and verify `MaxPos >= 4` blocks on SPY/MES.
Conflicts:          Cleanly unifies and sharpens Tharp's Percent Volatility (5B.24), Chan's Half-Kelly (5B.13), and Sinclair's Bayesian Kelly (5B.17): Carver adds the explicit **Quarter-Kelly skew penalty** (halving Half-Kelly again for negative-skew option/VRP/carry books!), formalizes **FDM/IDM capped at 2.5** with zero-floored correlations (so combining 4 uncorrelated Layer 4 signals doesn't silently under-invest or blow up when crisis correlations jump to 1.0), and exposes hidden leverage in fixed-%-per-trade rules via Table 27!
```

### Method 5B.28 — Carver Volatility-Standardized Cost Speed Limit (`(2*C)/(16*ICV)` & `<= 0.13 / 0.08 SR/yr` Cap), Turnover Budgeting & Volatility Look-Back Trade-Off (`Ch. 12, Tables 34–36`)

```
Layer:              5 (Trade Plan & Instrument — 5B.28; cross-ref Layer 5 Method 5B.12 Chan cost/liquidity gates, 5B.27 Carver sizing & Layer 8 Method 8B.21 Position Inertia)
Method name:        Carver Volatility-Standardized Cost Speed Limit ((2*C)/(16*ICV) & <= 0.13 / 0.08 SR/yr Cap), Turnover Budgeting & Volatility Look-Back Trade-Off (Ch. 12, Tables 34–36)
Source:             Robert Carver, Systematic Trading (Harriman House, 2015), Ch. 12 (Speed and Size: Standardised Costs, Turnover, Speed Limits, Volatility Look-Back Table 36, Tables 34–36, pp. 187–215) & Ch. 15 (Cost Budgeting Example, pp. 262–264).
What it claims to identify or do:
                    Expresses trading costs directly in universal annualized Sharpe-ratio units per round trip, establishes a strict hard speed limit banning any rule/instrument whose annual cost drag exceeds one-third of realistic pre-cost Sharpe ratio (`<= 0.13 SR/yr` systematic; `<= 0.08 SR/yr` semi-automatic/allocator), and quantifies when slowing down volatility estimation saves meaningful cost.
Exact rule:
                    1. Volatility-Standardized Round-Trip Cost in Sharpe Ratio Units (Ch. 12):
                       - Total one-way cost per block C (in instrument currency):
                           C = ExpectedExecutionCost (conservative = 0.5 * typical bid-ask spread for small orders <= inside book depth) + PerBlockCommission + FixedTicketFee/Blocks + PercentageFee/Tax.
                       - Annualized block risk = 16 * ICV (where ICV = daily Instrument Currency Volatility, 5B.27).
                       - Standardised Cost per Round Trip (1 buy + 1 sell, in annual SR units):
                           StdCost_SR = (2 * C) / (16 * ICV)
                       - Benchmarks (Ch. 12): Liquid futures (ES/FESX/FTSE/NQ) ~0.001–0.005 SR; index spread bets ~0.01 SR; low-vol bond ETFs ~0.08 SR. (Crucial implication: lower-volatility instruments are MORE expensive per unit of risk!)
                    2. Standardised Annual Turnover & Annual Cost Drag (Ch. 12):
                       - From backtest: Turnover (round trips/yr of average absolute position) = (AvgBlocksTradedPerYear) / (2 * AvgAbsBlocksHeld).
                       - Combined-forecast turnover approximation: Turnover_comb = FDM * sum_k(w_k * Turnover_k).
                       - Annual Sharpe Ratio Cost Drag:
                           AnnualCost_SR = Turnover * StdCost_SR
                         (Annual % return drag = AnnualCost_SR * VolTarget_pct.)
                    3. Hard One-Third Pre-Cost SR Speed Limit (Ch. 12, Tables 34–35):
                       - NEVER spend > 1/3 of a conservative pre-cost subsystem SR on trading costs (regardless of inflated backtest SR!):
                         * Staunch Systems Trader (realistic max subsystem pre-cost SR = 0.40): Hard Cap = **0.13 SR/yr** -> MaxTurnover = 0.13 / StdCost_SR.
                         * Semi-Automatic Trader & Asset Allocator (max pre-cost SR = 0.25): Hard Cap = **0.08 SR/yr** -> MaxTurnover = 0.08 / StdCost_SR.
                       - Day-Trading Feasibility Proof (Ch. 12): >= 2 round trips/day (>= 500 RT/yr) requires StdCost_SR <= 0.13 / 500 = 0.00025 SR — roughly 1/4 the cost of the cheapest futures on Earth — proving intraday day trading is mathematically unviable unless you earn extraordinary pre-cost SR OR consistently execute at/better than mid-price (zero/negative spread)!
                       - Rule-Selection Hygiene: Pre-cost performance is banned for pruning rules (Ch. 3), BUT cost speed limits ARE actively used to reject unaffordable fast rules or expensive instruments before backtesting!
                    4. Price-Volatility Look-Back Turnover Trade-Off (Table 36, with 10% Position Inertia active):
                       - Default lookback: 5 weeks (25d SMA / 36d EWMA). Slower options: 10 weeks (50d SMA / 72d EWMA) or 20 weeks (100d SMA / 144d EWMA; > 20 weeks degrades performance!).
                       - Final subsystem turnover (5w -> 10w -> 20w):
                         * Forecast TO = 0 (static): 1.6 -> 0.8 -> 0.4 RT/yr (saves 75% of cost on expensive ETFs!).
                         * Forecast TO = 1:          2.5 -> 1.5 -> 1.2 RT/yr.
                         * Forecast TO >= 5–12.5:    5.7->4.7, 12.6->11.7 (negligible difference -> keep default 36d EWMA!).
                       - Instrument-Weight Cost Law (Ch. 12): Do NOT underweight slightly pricier instruments if subsystem turnover <= 15 RT/yr (illiquidity premium roughly offsets costs); DO adjust forecast weights for fast vs slow rule cost differences using Table 12 Col A ("With Certainty") when cost spread is material!
Timeframes it applies to:
                    All trading speeds from intraday (proving the 500+ RT/yr friction wall) to multi-month swing and static ETF allocation.
Inputs needed:      Bid-ask spread, per-contract/share commission & fees, daily ICV, backtested annual block turnover, FDM, rule weights, inside order-book depth (to verify small-trader half-spread assumption).
Parameters the author leaves open:
                    Whether to enforce a single uniform speed cap across all instruments (using the priciest instrument's StdCost_SR) or per-instrument rule menus when instrument costs differ by 10x–40x; custom market-impact model when order size exceeds inside book depth.
How the author says to confirm it:
                    Compute exact StdCost_SR for SPY, MES, ES, SPX options, and crypto perps from live broker spreads + IBKR/Binance fees, compute Turnover_comb for every Layer 4 candidate, and immediately disqualify any rule violating AnnualCost_SR <= 0.13 SR/yr (unless pre-registered proof shows extraordinary genuine pre-cost SR).
Author's claimed result, if any:
                    All stats author's claim, unverified: Euro Stoxx future StdCost_SR = 0.002 SR -> max 65 RT/yr (~1-wk hold); Ch. 15 6-futures portfolio (EWMAC 16/32/64 + Carry, FDM 1.31) has combined turnover 12.5 RT/yr (12.6 final w/ 36d EWMA vol + 10% inertia) -> worst-case V2TX cost = 12.6 * 0.009 = 0.113 SR/yr (< 0.13 cap; 2.3%/yr drag at 20% vol target); Asset Allocator ETF (0.08 SR) cuts annual cost from 0.13 SR (5w vol) down to 0.032 SR (20w vol).
How it could be measured:
                    Add Carver's `StdCost_SR` and `AnnualCost_SR <= 0.13 SR` hard gate directly to Claude's Round 2 & A100 scorecard for SPY/MES/SPX: compute exact IBKR fee + half-spread `StdCost_SR` for SPY shares, MES futures, and 0–30 DTE SPX options, showing mathematically why 0DTE SPX options violated the speed limit by > 10x while daily/swing SPY/MES & multi-day VRP pass comfortably!
Conflicts:          Provides the exact mathematical explanation for BOTH Round 1's intraday SPY reversal cost death (`-0.38 bp/trade`) AND our 34-month Colab 0DTE SPX options failure: high turnover multiplied by high `StdCost_SR` (especially wide option bid-ask spreads + theta) blows past the `0.13 SR/yr` speed limit! Note minor print errata caught in Ch. 12 (`line 107` `3,370` vs `€337`; `line 367` `0.95` vs `0.85` Col A; `line 399` "greater" vs "less" than 10%).
```


---

## PART X — FINANCIAL ML PIPELINE: TRIPLE-BARRIER META-LABELING, NON-IID WEIGHTING, PURGED/CPCV VALIDATION, BET SIZING, `HRP`, `DSR` & STRATEGY RISK (MARCOS M. LÓPEZ DE PRADO, *ADVANCES IN FINANCIAL MACHINE LEARNING*, 2018)

### Method 5B.29 — López de Prado Triple-Barrier Labeling (`[pt, sl, t1]`), Meta-Labeling Precision Filter (`F1`-Score Decoupling of Side & Size) & `dropLabels` Minority Pruning

```
Layer:              5 (Trade Plan & Instrument — 5B.29; formalizes & extends Chan's meta-labeling overview in Method 5B.11)
Method name:        López de Prado Triple-Barrier Labeling ([pt, sl, t1]), Meta-Labeling Precision Filter (F1-Score Decoupling of Side & Size) & dropLabels Minority Pruning
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 3 (Labeling, Sec. 3.2–3.9, Snippets 3.1–3.8) & Ch. 14 (Sec. 14.8, Table 14.1 Degenerate Classification Cases).
What it claims to identify or do:
                    Replaces flawed fixed-time-horizon return labels (which ignore path stop-outs and treat volatile/calm regimes identically) with volatility-scaled path-dependent Triple-Barrier labels, and introduces Meta-Labeling — a secondary binary ML filter trained purely to size/filter an exogenous primary strategy's signals, boosting F1-score by eliminating false positives while bounding overfitting.
Exact rule:
                    1. Dynamic Daily Volatility Threshold (Snippet 3.1):
                       - Compute daily-spaced returns on bar closes (`close.index.searchsorted(close.index - pd.Timedelta(days=1))`) and estimate rolling volatility target trgt_t = EWM(returns, span=100).std() (default span = 100).
                       - Drop candidate events where trgt_t <= minRet (minimum target return floor).

                    2. Triple-Barrier Method (Sec. 3.4–3.5, Snippets 3.2–3.5):
                       - For every event timestamp t_0 in tEvents (sampled via Symmetric CUSUM `4B.47` or primary setup trigger), enclose future price path with three barriers:
                         * Upper Horizontal Barrier (profit-taking if long):  +pt * trgt_{t_0}   (disabled if pt = 0)
                         * Lower Horizontal Barrier (stop-loss if long):      -sl * trgt_{t_0}   (disabled if sl = 0)
                         * Vertical Barrier (max holding period):             t_1 = first bar >= t_0 + numDays (disabled if t1 = False)
                       - Label according to the FIRST barrier touched at timestamp t_1*:
                         * Learning Side & Size (no primary model -> horizontal barriers MUST be symmetric `ptSl = [w, w]`): label in {-1, 0, +1} by sign of return (or 0 when vertical barrier touched first, Ch. 3 Ex. 3).
                         * [Erratum #45 Fix, Snippet 3.6 getEvents]: Printed code passes `close=inst['Close']` (`NameError`: `inst` is undefined); MUST pass `close=close`!

                    3. Meta-Labeling Architecture (Sec. 3.6–3.8, Snippets 3.6–3.7):
                       - Stage 1 (Primary White-Box / Exogenous Model): Generates directional side s_i in {-1, +1} optimized for HIGH RECALL (catching most true opportunities, even with mediocre precision). Horizontal barriers may now be ASYMMETRIC (`ptSl = [pt, sl]`, e.g., `[1, 2]` or `[0, 2]`).
                       - Stage 2 (Secondary ML Filter): Compute side-adjusted return ret_i = s_i * (P_{t_1*} / P_{t_0} - 1); assign binary meta-label y_i = 1 if ret_i > 0 else 0 (take bet vs pass).
                       - Score & Tune via F1-Score (Sec. 3.7, 9.2, 14.8):
                           Precision = TP / (TP + FP),   Recall = TP / (TP + FN),   F1 = 2 * Precision * Recall / (Precision + Recall)
                         * Degenerate-Class Trap (Table 14.1, Sec. 14.8): When negatives ('0') dominate, accuracy is inflated by predicting all 0s -> F1 fixes it. Conversely, if positives ('1') vastly dominate, predicting all 1s inflates BOTH accuracy and F1 -> invert class labels so negatives are majority before scoring with F1!
                       - Decoupling Benefit: Separate secondary ML models can be trained for LONG vs SHORT primary signals because rally features and sell-off features differ structurally.

                    4. Recursive Rare-Label Pruning (`dropLabels`, Snippet 3.8):
                       - Recursively drop any class whose empirical share falls below `minPct` (default `0.05` = 5%) until all remaining classes >= `minPct` OR only 2 classes remain (prevents severe class-imbalance breakdown and sklearn issue #8566).
Timeframes it applies to:
                    All event-driven horizons (intraday dollar/volume bars to multi-day swing strategies on SPY, MES, SPX, and crypto perps).
Inputs needed:      Close price series, event timestamps tEvents, rolling daily volatility target trgt_t, barrier multipliers [pt, sl], vertical expiry t1, optional primary-model side series in {-1, +1}.
Parameters the author leaves open:
                    Volatility EWM span (default 100), barrier widths [pt, sl] (e.g., [1, 1], [1, 2], [0, 2] — calibrate synthetically via `8B.22`!), vertical barrier numDays (1–5 days in exercises), minRet floor, and rare-label minPct (default 0.05).
How the author says to confirm it:
                    Compare primary model alone vs primary + meta-labeling overlay strictly out-of-sample (Purged K-Fold / CPCV `5B.31`) on Precision, Recall, F1-score, and net Sharpe ratio after costs.
Author's claimed result, if any:
                    Author states qualitatively from practice that meta-labeling models consistently deliver higher F1-scores and more robust, less overfitted live outcomes than standard side+size ML classifiers (author's claim, unverified; no single benchmark dataset table reported in Ch. 3).
How it could be measured:
                    On the A100 pipeline (2016–2019 design -> 2020–2023 confirm): attach a Triple-Barrier Meta-Labeling Random Forest overlay to EVERY passing Round 2 white-box Layer 4 strategy (e.g., Macro Drift `4B.1`, RSI(2) `4B.5`, Trend-Gap `4B.22`, Gated VRP `4B.27`, Bulkowski Busted `4B.45`, Carver EWMAC `4B.46`) using structural-break (`4B.48`), entropy (`4B.48`), and microstructure (`4B.49`) features strictly to filter false positives and size bets (`5B.32`)!
Conflicts:          Directly resolves Round 1's pure black-box failure risk by keeping economic/structural white-box Layer 4 setups in charge of trade direction (side) while confining ML strictly to false-positive filtering and sizing — harmonizing Chan (`5B.11`), Grimes, and Carver with modern ML!
```

### Method 5B.30 — López de Prado Non-IID Sample Weighting, Average Label Uniqueness (`c_t`, `u_bar`), Sequential Bootstrap, Return Attribution & Cumulative-Uniqueness Time Decay

```
Layer:              5 (Trade Plan & Instrument — 5B.30; cross-ref Layer 5 Method 5B.29 Triple-Barrier & 5B.31 Purged K-Fold / CPCV)
Method name:        López de Prado Non-IID Sample Weighting, Average Label Uniqueness (c_t, u_bar), Sequential Bootstrap, Return Attribution & Cumulative-Uniqueness Time Decay
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 4 (Sample Weights, Sec. 4.2–4.8, Snippets 4.1–4.11, Fig. 4.2) & Ch. 6 (Ensemble Methods, Sec. 6.3–6.6, Snippets 6.1–6.2).
What it claims to identify or do:
                    Eliminates severe overfitting and inflated out-of-bag accuracy caused by overlapping multi-bar financial labels (non-IID outcomes) by computing exact label concurrency and uniqueness, replacing standard IID bootstrap with Sequential Bootstrap, weighting training samples by uniqueness-attributed absolute returns and cumulative-uniqueness time decay, and favoring variance-reducing Bagging/Random Forests over bias-reducing Boosting in noisy markets.
Exact rule:
                    1. Label Concurrency & Average Uniqueness (Sec. 4.3–4.4, Snippets 4.1–4.2):
                       - Define binary indicator 1_{t,i} = 1 if bar t lies inside label i's span [t_{i,0}, t_{i,1}], else 0.
                       - Number of concurrent active labels at bar t:  c_t = sum_{i=1}^I 1_{t,i}.
                       - Uniqueness of label i at bar t:               u_{t,i} = 1_{t,i} / c_t.
                       - Average uniqueness of observation i:          u_bar_i = (sum_{t=1}^T u_{t,i}) / (sum_{t=1}^T 1_{t,i}) in (0, 1].
                       - Effective IID sample size proxy: avgU = mean(u_bar_i).

                    2. Three Anti-Redundancy Bagging / Random Forest Controls (Sec. 4.5 & 6.3–6.6, Snippets 4.3–4.5 & 6.2):
                       - Option A (Fast sklearn fix): Use `BaggingClassifier(base_estimator=DecisionTreeClassifier(criterion='entropy', max_features='auto', class_weight='balanced'), n_estimators=1000, max_samples=avgU, max_features=1.0)` (or wrap `RandomForestClassifier(n_estimators=1, bootstrap=False, class_weight='balanced_subsample')` with `max_samples=avgU`) + early stopping `min_weight_fraction_leaf >= 0.05` until OOB converges to Purged K-Fold OOS!
                       - Option B (Optimal — Sequential Bootstrap, Sec. 4.5.1, Snippet 4.5): Draw 1st observation uniformly; at draw m, compute candidate j's marginal average uniqueness u_bar_j^{(m)} if appended to existing draws phi^{(m-1)}, and draw next observation with updated probability:
                           delta_j^{(m)} = u_bar_j^{(m)} / sum_{k=1}^I u_bar_k^{(m)}
                         (repetitions remain possible but exponentially penalized as overlap grows).
                       - Bagging vs Boosting Law (Sec. 6.6): In low signal-to-noise finance, prefer **Bagging / Random Forests** (variance reduction, anti-overfitting, parallelizable) over **Boosting** (bias reduction -> high risk of overfitting financial noise!). NEVER trust sklearn's Out-of-Bag (`OOB`) accuracy on overlapping financial data — it is systematically inflated!

                    3. Return-Attributed Sample Weights (Sec. 4.6, Snippet 4.10):
                       - Weight observations jointly by uniqueness AND absolute return magnitude (down-weighting tiny flat outcomes and crowded overlapping periods):
                           w_tilde_i = | sum_{t=t_{i,0}}^{t_{i,1}} (r_{t-1, t} / c_t) |
                           w_i       = w_tilde_i * (I / sum_{j=1}^I w_tilde_j)    so sum(w_i) = I.

                    4. Piecewise-Linear Time Decay on Cumulative Uniqueness (Sec. 4.7, Snippet 4.11):
                       - Decay older observations as a function of CUMULATIVE UNIQUENESS x_i = cumsum(u_bar)_i (NOT chronological calendar time, so idle periods do not falsely erase memory!):
                           d(x) = max(0, a * x + b),   with newest observation weight d(x_I) = 1 and oldest observation parameter c in (-1, 1]:
                         * c = 1:   No time decay (all equal).
                         * 0 < c < 1: Linear decay to floor c at oldest observation (all retained).
                         * c = 0:   Linear decay to 0 at oldest observation.
                         * -1 < c < 0: Oldest |c| fraction of cumulative uniqueness receives ZERO weight (erased!).
                       - Final Sample Weight: Multiply Return-Attribution weight w_i by Time-Decay factor d_i (and renormalize), plus set `class_weight='balanced_subsample'` (Sec. 4.8) so minority classes receive equal total weight in every tree!
Timeframes it applies to:
                    Mandatory for ALL ML models trained on multi-bar overlapping horizons (intraday, daily, or swing SPY/MES/crypto bars).
Inputs needed:      Event intervals [t_{i,0}, t_{i,1}] (`t1` Series), bar index `barIx`, bar log-returns r_{t-1,t}, decay parameter c in (-1, 1].
Parameters the author leaves open:
                    Decay slope c in (-1, 1] (tuned via Purged CV), `min_weight_fraction_leaf` regularization (5% suggested baseline), number of trees (`1000` in Snippet 6.2), and choice between `max_samples=avgU` vs full Sequential Bootstrap (note: full Sequential Bootstrap is O(I^2) in naive pandas Snippet 4.5 -> vectorize on A100!).
How the author says to confirm it:
                    Verify via Monte Carlo (Snippets 4.7–4.9) that Sequential Bootstrap raises average draw uniqueness significantly above standard bootstrap, and verify that regularized Bagging (`max_samples=avgU`, `min_weight_fraction_leaf`) eliminates the gap between OOB accuracy and Purged K-Fold OOS score.
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - Sequential vs Standard Bootstrap Monte Carlo (1,000,000 iterations, numObs=10, numBars=100, maxH=5, Fig. 4.2): Median average uniqueness jumps from 0.60 (standard bootstrap) to 0.70 (sequential bootstrap), ANOVA p-value vanishingly small.
How it could be measured:
                    On the A100 ML training pipeline (2016–2019 design -> 2020–2023 confirm): enforce `avgU` uniqueness weighting + `Return Attribution` + `class_weight='balanced_subsample'` on every meta-labeling Random Forest/XGBoost model, and run an ablation comparing standard IID RF vs AFML Uniqueness-Weighted Bagged RF (`max_samples=avgU`, `min_weight_fraction_leaf=0.05`) on OOS Purged-CV log-loss and F1!
Conflicts:          Directly warns against out-of-the-box XGBoost/LightGBM/AdaBoost boosting and standard Random Forest (`bootstrap=True, max_samples=1.0`) on overlapping financial labels: without `max_samples=avgU` (or Sequential Bootstrap) and uniqueness weighting, tree correlation rho -> 1 and ensembles simply average 1,000 copies of the same overfit tree!
```

### Method 5B.31 — López de Prado Purged & Embargoed K-Fold CV, Combinatorial Purged Cross-Validation (`CPCV`), `CSCV` `PBO`, Orthogonal Feature Importance (`MDI`/`MDA`/`SFI`) & Log-Loss / `LogUniform` Tuning

```
Layer:              5 (Trade Plan & Instrument — 5B.31; cross-ref Layer 5 Method 5B.12 Chan MBL, 5B.20 Davey Factory/DWF & 5B.26 Carver Multi-Testing)
Method name:        López de Prado Purged & Embargoed K-Fold CV, Combinatorial Purged Cross-Validation (CPCV), CSCV PBO, Orthogonal Feature Importance (MDI/MDA/SFI) & Log-Loss / LogUniform Tuning
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 7 (Cross-Validation, Snippets 7.1–7.4), Ch. 8 (Feature Importance, Snippets 8.1–8.10), Ch. 9 (Hyper-Parameter Tuning, Snippets 9.1–9.4), Ch. 11 (Sec. 11.4–11.6 CSCV PBO), & Ch. 12 (CPCV, Sec. 12.2–12.5, Figs. 12.1–12.2).
What it claims to identify or do:
                    Replaces leaky IID K-Fold and single-path Walk-Forward backtests with leak-proof Purged & Embargoed K-Fold CV and multi-path Combinatorial Purged Cross-Validation (CPCV) that outputs a full empirical distribution of OOS Sharpe ratios, pairs it with CSCV Probability of Backtest Overfitting (PBO), enforces ex-ante Orthogonal Feature Importance (`MDI`/`MDA`/`SFI` + PCA concordance) BEFORE backtesting, and tunes hyperparameters using PnL-aligned sample-weighted negative log-loss (or F1) over log-uniform priors.
Exact rule:
                    Marcos's Laws 1 & 2 (Snippets 8.1 & 11.1): "Backtesting is not a research tool. Feature importance is." / "Do not research under the influence of a backtest." Never backtest until features, labeling, weighting, and hyperparameters are locked.

                    1. Purged & Embargoed K-Fold CV (Ch. 7.4, Snippets 7.1–7.4):
                       - NEVER shuffle financial CV splits (`shuffle=False`).
                       - Purging: Drop any training observation i whose label span [t_{i,0}, t_{i,1}] overlaps ANY test observation j's span [t_{j,0}, t_{j,1}] under any of 3 conditions:
                           (a) t_{j,0} <= t_{i,0} <= t_{j,1},  (b) t_{j,0} <= t_{i,1} <= t_{j,1},  (c) t_{i,0} <= t_{j,0} <= t_{j,1} <= t_{i,1}.
                       - Embargo: Immediately AFTER every test fold end t_{j,1}, drop an additional training buffer of length h ≈ 0.01 * T (1% of total bars) to block serial-correlation leakage from test back into post-test train. (Confirm zero leakage: OOS score must plateau as k increases rather than rising monotonically as k -> T!)
                       - [Erratum #47 Fix, Snippet 7.3 PurgedKFold]: Printed code has 3 implementation bugs: (1) `self.t1[self.t1 <= t0]` keeps train labels ending exactly AT test start `t0` -> use strict `< t0`; (2) `maxT1Idx = self.t1.index.searchsorted(self.t1.iloc[test_indices].max())` uses `side='left'`, so when `pctEmbargo=0` it keeps a train observation starting at `max(t1_test)` -> use `side='right'`; (3) `self.t1[test_indices]` breaks/deprecates on DatetimeIndex in pandas 2.x -> use `self.t1.iloc[test_indices]`.
                       - Sklearn Scoring Bug Fix (Snippet 7.4 `cvScore`): Avoid raw `sklearn.model_selection.cross_val_score` with `sample_weight` + `neg_log_loss` (issues #6231 & #9144 — fails to pass `sample_weight` to `log_loss` and omits missing fold `classes_`); compute fold-by-fold weighted `log_loss(..., labels=clf.classes_, sample_weight=...)`.

                    2. Combinatorial Purged Cross-Validation (CPCV, Ch. 12.4–12.5):
                       - Partition T observations chronologically into N contiguous groups; choose testing size k groups (k <= N/2; practical sweet spot k = 2 -> N = phi + 1 groups so training fraction theta = 1 - 2/N stays large!).
                       - Total train/test splits = C(N, N - k) = C(N, k) (e.g., N = 6, k = 2 -> 15 splits).
                       - Apply Purging + Embargo to every split; stitch tested groups across splits into exact full-length OOS backtest paths:
                           phi[N, k] = (k / N) * C(N, N - k) = prod_{i=1}^{k-1}(N - i) / (k - 1)!   (for k = 2: phi[N, 2] = N - 1 paths)
                       - Compute Sharpe ratio on EACH of the phi paths -> empirical OOS SR distribution with sample-mean variance strictly lower than single-path WF/CV: Var(SR_bar) = (sigma_i^2 / phi) * (1 + (phi - 1) * rho_bar).

                    3. Combinatorially Symmetric CV (CSCV) Probability of Backtest Overfitting (PBO, Ch. 11.6, Bailey et al. 2017):
                       - Form synchronous (T x N_trials) PnL matrix M across all N_trials tested configurations; split rows into an even number S of equal submatrices (e.g., S = 16 -> C(16, 8) = 12,870 combinations; [Erratum #50]: text transposes digits as "12,780"!).
                       - For every S/2-vs-S/2 split c: select IS-best trial n* on J, compute its OOS relative rank omega_bar_c in (0, 1) on J_bar, form logit lambda_c = ln(omega_bar_c / (1 - omega_bar_c)).
                       - Estimate PBO = integral_{-inf}^0 f(lambda) d(lambda) = fraction of splits where the IS-best strategy ranks BELOW the OOS median!

                    4. Orthogonal Feature Importance (Ch. 8.3–8.5, Snippets 8.2–8.6):
                       - NEVER evaluate collinear raw features with MDI/MDA alone (substitution effects halve MDI and can drive MDA to zero for critical features!).
                       - Orthogonalize standardized features Z via PCA keeping eigenvalues explaining >= 95% of variance (Snippet 8.5).
                       - Run ALL THREE complementary methods:
                         * MDI (In-Sample tree impurity, Snippet 8.2): MUST set `max_features=int(1)` (eliminates masking) and replace 0.0 importances with `np.nan` before averaging; normalized so sum = 1 (baseline uniform = 1/F).
                         * MDA (Out-of-Sample permutation over Purged K-Fold, Snippet 8.3): Metric = (score_unpermuted - score_permuted) / (max_score - score_permuted) using `neg_log_loss`, `accuracy`, or `f1` (for meta-labeling). Can return negative importance (detrimental feature!).
                         * SFI (Out-of-Sample single-feature Purged CV, Snippet 8.4): Immune to substitution effects, misses joint interactions.
                       - Unsupervised Anti-Overfit Check (Snippet 8.6): Compute hyperbolic-weighted Kendall's tau (`scipy.stats.weightedtau`) between supervised MDI/MDA importance and unsupervised inverse PCA rank (`pcRank**-1`) -> high concordance (e.g., > 0.80) confirms ML isn't fitting label noise!
                       - Prefer **Feature Stacking** across instruments (rolling-standardized into one pooled matrix) over averaging per-instrument importance.

                    5. Hyper-Parameter Tuning (Ch. 9, Snippets 9.1–9.4):
                       - Use `RandomizedSearchCV` with `PurgedKFold` and **Log-Uniform priors** (`log(x) ~ U[log(a), log(b)]`, PDF `1 / (x * ln(b/a))`) for positive scale-invariant hyperparameters (e.g., C, gamma, learning rate).
                       - Scoring Rule: Use `f1` for meta-labeling (`5B.29`) and **sample-weighted `neg_log_loss`** (`-(1/N) * sum y_{n,k} * ln(p_{n,k})`) for all probability-sizing models (NOT raw accuracy, which ignores high-confidence blowups!).
Timeframes it applies to:
                    Core validation backbone for ALL A100 ML/systematic sweeps (2016–2019 design -> 2020–2023 confirm) across SPY, MES, SPX, and multi-asset books.
Inputs needed:      Features matrix X, labels y, label end-times `t1`, sample weights `w`, synchronous (T x N_trials) trial PnL matrix M (for CSCV PBO), CPCV parameters (N, k), embargo fraction `pctEmbargo` (default 0.01).
Parameters the author leaves open:
                    Number of CPCV groups N and test groups k (k = 2, N = phi + 1 recommended, e.g., N = 10..20), CSCV submatrix count S (even, e.g., S = 16), embargo fraction h (≈ 0.01*T verified by k-plateau check), PCA variance cutoff (0.95), and randomized search budget `n_iter`.
How the author says to confirm it:
                    Verify zero leakage by checking that Purged+Embargoed CV performance stops rising as k increases, verify low CSCV PBO (well below 50%) across all recorded trials, and verify PCA-vs-MDI weighted Kendall's tau concordance before approving any feature set for backtesting.
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - Orthogonal PCA vs MDI Concordance (Fig. 8.1, Snippet 8.6): Pearson r = 0.8491 (p < 1e-150), weighted Kendall's tau = 0.8206 (0.8133 on inverse rank).
                    - Synthetic 40-Feature Benchmark (10 informative, 10 redundant, 20 noise, 10,000 obs, Figs. 8.2–8.4): Both MDI and MDA cleanly separate informative+redundant features above the noise baseline (missing only 1 redundant feature each due to substitution), whereas SFI drops 6 features due to joint effects.
How it could be measured:
                    Make **Purged+Embargoed K-Fold + CPCV (N=12, k=2 -> 66 splits, 11 paths) + CSCV PBO (S=16) + Orthogonal MDA/MDI** the mandatory **A100 Validation Harness**! Specifically, record EVERY candidate configuration tested during the A100 sweep into matrix M so CSCV PBO and DSR (`5B.33`) are computed honestly with zero hidden trials!
Conflicts:          Explicitly critiques standard single-path Walk-Forward (Davey `5B.20`, Carver `5B.26`) for testing only ONE historical path (which can be overfit just as easily as walk-backward!) and starving early decisions of data (half of decisions use only `(T + 3*t_0)/4` observations). Combining **Davey Nested DWF / Carver Expanding OOS** (historical realism) WITH **AFML CPCV + CSCV PBO** (multi-path scenario distribution & selection-bias audit) closes every known validation loophole!
```

### Method 5B.32 — López de Prado Probability-to-Bet-Size Mapping (`m = 2*Z(z) - 1`, Active-Bet Averaging, Discretization `d`) & Hierarchical Risk Parity (`HRP`)

```
Layer:              5 (Trade Plan & Instrument — 5B.32; cross-ref Layer 5 Method 5B.27 Carver Handcrafting/FDM & Layer 8 Method 8B.23 Dynamic Limit Prices)
Method name:        López de Prado Probability-to-Bet-Size Mapping (m = 2*Z(z) - 1, Active-Bet Averaging, Discretization d) & Hierarchical Risk Parity (HRP)
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 10 (Bet Sizing, Sec. 10.2–10.5, Snippets 10.1–10.3) & Ch. 16 (Machine Learning Asset Allocation — HRP, Sec. 16.3–16.6, Appendices 16.A.1–16.A.4, Snippets 16.1–16.5, Table 16.1).
What it claims to identify or do:
                    Converts calibrated ML class probabilities into bounded, low-turnover position sizes in [-1, +1] (averaging overlapping active bets and discretizing jitter), and solves "Markowitz's Curse" in portfolio/strategy allocation via Hierarchical Risk Parity (HRP) — a graph-theoretic, matrix-inversion-free 3-stage algorithm that works even on singular covariance matrices and dramatically lowers out-of-sample portfolio variance vs Markowitz CLA and naive Inverse-Variance Parity (IVP).
Exact rule:
                    1. Strategy-Independent Concurrency Bet Sizing (Sec. 10.2 — reserves cash for signal strengthening):
                       - Compute net concurrent active bets c_t = c_{t,l} - c_{t,s} (from overlapping `t1` spans):
                         * Option A (2-Gaussian Mixture CDF F): m_t = (F[c_t] - F[0]) / (1 - F[0]) if c_t >= 0, else (F[c_t] - F[0]) / F[0].
                         * Option B (Budgeting): m_t = c_{t,l} / max(c_{.,l}) - c_{t,s} / max(c_{.,s}).

                    2. Bet Sizing from ML Predicted Probabilities (Sec. 10.3–10.5, Snippets 10.1–10.3):
                       - Given ||X|| classes and maximum predicted class probability p_tilde = max_i(p_i) for predicted label x:
                         * Test null H_0: p_tilde = 1 / ||X|| via z-statistic:
                             z = (p_tilde - 1 / ||X||) / sqrt(p_tilde * (1 - p_tilde))
                           ([Erratum #48 Fix, Snippet 10.1]: Guard `p_tilde in {0, 1}` — e.g., clip `p_tilde` to `[eps, 1 - eps]` or return `m = x` at `p_tilde = 1` — to prevent ZeroDivisionError / `NaN` from pure RF leaves!).
                         * Continuous bet size:  m = x * (2 * Z[z] - 1) in [-1, +1]  (where Z[.] is standard Normal CDF; for binary meta-labeling x in {0, 1}, multiply by primary model `events['side'] in {-1, +1}`).
                       - Averaging Active Bets (Sec. 10.4, Snippet 10.2): At every timestamp t, average m_i across ALL currently open bets (where t_0 <= t <= t_1) instead of overriding the old bet (prevents whipsaw turnover).
                       - Discretization (Sec. 10.5, Snippet 10.3): Suppress micro-rebalance jitter via step size d in (0, 1] (e.g., d = 0.05, 0.1, or 0.2):
                           m_bar = clip(round(m / d) * d, -1, +1).

                    3. Hierarchical Risk Parity (HRP, Ch. 16.4, Snippets 16.1–16.4 — ZERO covariance inversion!):
                       - Why CLA fails ("Markowitz's Curse", Sec. 16.3): Inverting an N x N covariance matrix requires >= N*(N+1)/2 IID observations (e.g., 50 assets >= 5 yrs daily IID!) and explodes when correlated assets inflate the condition number.
                       - Stage 1 — Tree Clustering (Sec. 16.4.1):
                         * Compute correlation matrix rho_{i,j} and true correlation-distance metric:  d_{i,j} = sqrt(0.5 * (1 - rho_{i,j})) in [0, 1].
                         * Compute Euclidean distance-of-distances d_tilde_{i,j} between columns of D (global topology over all N assets).
                         * Run hierarchical single-linkage clustering (`scipy.cluster.hierarchy.linkage(dist, 'single')`) producing (N - 1) x 4 linkage matrix Y.
                       - Stage 2 — Quasi-Diagonalization (Sec. 16.4.2, Snippet 16.2 `getQuasiDiag`):
                         * Recursively expand linkage clusters into a sorted leaf index `sortIx` placing similar assets/strategies adjacent along the diagonal (no basis change like PCA!).
                       - Stage 3 — Recursive Bisection (Sec. 16.4.3, Snippet 16.3 `getRecBipart`):
                         * Initialize w_n = 1.0 for all n in `sortIx` ([Erratum #51 Fix]: Snippet 16.3 prints integer `pd.Series(1, ...)` which truncates float weights to 0, and Python-2 `len(i)/2` which crashes Python-3 slicing — MUST use `pd.Series(1.0, index=sortIx)` and `len(i)//2`!).
                         * Recursively bisect every cluster L_i (|L_i| > 1) into halves L_i^{(1)} and L_i^{(2)}.
                         * Compute each half's inverse-variance cluster variance:  V_tilde^{(j)} = w_ivp^T * V^{(j)} * w_ivp, where w_ivp = diag(V^{(j)})^{-1} / tr(diag(V^{(j)})^{-1}).
                         * Compute split factor:  alpha_i = 1 - V_tilde^{(1)} / (V_tilde^{(1)} + V_tilde^{(2)}) in [0, 1].
                         * Rescale w[L_i^{(1)}] *= alpha_i and w[L_i^{(2)}] *= (1 - alpha_i) until all clusters reach size 1. Guarantees 0 <= w_n <= 1, sum(w_n) = 1 in O(N log N) best / O(N^2) worst (O(log N)–O(N) bisection).
Timeframes it applies to:
                    Bet sizing applies at every signal/bar update; HRP applies to multi-strategy / multi-instrument allocation (e.g., combining passing Round 2 SPY/MES/SPX/VIX sleeves or the 4-coin Crypto Perp CTA, rebalanced monthly/every 22 trading days).
Inputs needed:      Calibrated classifier probabilities `prob`, predicted labels `pred`, event end-times `t1`, discretization step `d`, and synchronous strategy/asset return covariance & correlation matrices (for HRP).
Parameters the author leaves open:
                    Discretization step d in (0, 1] (Ch. 10 exercises test 0.01, 0.05, 0.10, 0.20), HRP linkage criterion (`single` default; Ward/complete/average allowed), correlation metric (standard `sqrt(0.5*(1-rho))` vs sign-invariant `sqrt(1-|rho|)`), and HRP rolling covariance window / rebalance cadence (260d lookback, 22d rebalance in Ch. 16.6).
How the author says to confirm it:
                    Verify bet-size discretization cuts turnover without harming OOS Sharpe; benchmark HRP out-of-sample variance and turnover directly against CLA minimum-variance and naive IVP via rolling-window Monte Carlo (Snippet 16.5) and historical OOS splits.
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - HRP vs CLA vs IVP Numerical Example (Table 16.1, 10 assets, cond# 150.93): CLA concentrates 92.66% into top-5 assets (zeroing 3 assets); HRP spreads sensibly (62.57% top-5, 0 zeroed) with virtually identical IS std dev (0.4640 vs CLA 0.4486).
                    - HRP Out-of-Sample Monte Carlo (10,000 runs, 520d w/ common+idiosyncratic shocks, 260d lookback, 22d rebalance, Sec. 16.6): OOS variance sigma^2_CLA = 0.1157 (+72.47% worse than HRP!), sigma^2_IVP = 0.0928 (+38.24% worse than HRP!), sigma^2_HRP = 0.0671 -> ~+31.3% OOS Sharpe improvement over CLA!
How it could be measured:
                    (1) Plug `m = 2*Z(z) - 1` + active-bet averaging + `d = 0.10` discretization directly into every A100 meta-labeling model (`5B.29`) to convert classifier probabilities into continuous `[-1, +1]` (or Carver `[-20, +20]`) forecasts. (2) Benchmark **AFML HRP (`5B.32`)** head-to-head against **Carver Handcrafting / 10%-Block Bootstrapping (`5B.27`)** when allocating weights across all passing Round 2 SPY/MES/SPX/VIX sleeves!
Conflicts:          REMARKABLE CONVERGENCE WITH CARVER (`5B.27`): Carver's Handcrafting builds a manual <= 3-member correlation tree to escape Markowitz instability, while López de Prado's HRP automates the EXACT same hierarchical tree insight mathematically via graph clustering + recursive bisection! Note HRP is long-only and variance-only by default (does not use expected returns unless extended via Black-Litterman / risk-budget tilting, Sec. 16.7), and requires Carver's `FDM`/`IDM` volatility targeting (`5B.27`) on top to hit target portfolio volatility.
```

### Method 5B.33 — López de Prado Deflated Sharpe Ratio (`DSR`), Probabilistic Sharpe Ratio (`PSR`), `HHI` Concentration & Asymmetric-Payout Probability of Strategy Failure

```
Layer:              5 (Trade Plan & Instrument — 5B.33; cross-ref Layer 5 Method 5B.12 Chan MBL, 5B.18 Sinclair SE(SR) & 5B.26 Carver Multi-Testing Cutoffs)
Method name:        López de Prado Deflated Sharpe Ratio (DSR), Probabilistic Sharpe Ratio (PSR), HHI Concentration & Asymmetric-Payout Probability of Strategy Failure
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 14 (Backtest Statistics, Sec. 14.3–14.8, Snippets 14.1–14.5) & Ch. 15 (Understanding Strategy Risk, Sec. 15.2–15.4, Snippets 15.1–15.5).
What it claims to identify or do:
                    Provides the gold-standard statistical significance and survival-risk audit for any strategy selected from multiple backtest trials: correcting Sharpe ratios for sample length, negative skewness, and fat tails (`PSR`), further deflating the rejection threshold by the exact number and variance of all trials explored (`DSR`), exposing outlier-driven returns via Herfindahl–Hirschman concentration (`HHI`) and 95th-percentile Drawdown/Time-under-Water, and quantifying the exact probability that a strategy with asymmetric profit-taking/stop-loss payouts will fail to achieve its target Sharpe ratio.
Exact rule:
                    Marcos's 3rd Law of Backtesting (Snippet 14.5): "Every backtest result must be reported in conjunction with all the trials involved in its production. Absent that information, it is impossible to assess the backtest's 'false discovery' probability."

                    1. Probabilistic Sharpe Ratio (PSR, Sec. 14.7.2, Bailey & López de Prado 2012):
                       - Using NON-ANNUALIZED observed Sharpe ratio SR_hat, sample length T, return skewness gamma_3_hat, and RAW return kurtosis gamma_4_hat (= 3 for Gaussian, NOT excess kurtosis!), against benchmark SR*:
                           PSR[SR*] = Z[ ( (SR_hat - SR*) * sqrt(T - 1) ) / sqrt(1 - gamma_3_hat * SR_hat + ((gamma_4_hat - 1) / 4) * SR_hat^2) ]
                       - Gate (Sec. 14.7.4): Require **PSR[SR*] > 0.95** (5% significance level). Negative skew (gamma_3 < 0) and fat tails (gamma_4 > 3) inflate the denominator and sharply slash PSR!

                    2. Deflated Sharpe Ratio (DSR, Sec. 14.7.3, Bailey & López de Prado 2014):
                       - Replaces user-defined SR* with the expected maximum Sharpe ratio across N independent trials under null H_0: SR = 0:
                           SR* = sqrt(V[{SR_hat_n}]) * ( (1 - gamma) * Z^{-1}[1 - 1/N] + gamma * Z^{-1}[1 - (1/N) * exp(-1)] )
                         where V[{SR_hat_n}] is the variance of non-annualized Sharpe ratios across all N trials and gamma ≈ 0.5772156649 is the Euler–Mascheroni constant.
                       - Compute **DSR = PSR[SR*]** -> Hard Approval Gate: **DSR > 0.95**!

                    3. Runs, HHI Concentration & Bet-Counting Hygiene (Sec. 14.3–14.6, Snippets 14.1–14.4):
                       - Count BETS (flattening or sign-flipping events, Snippet 14.1), NOT individual fills/trades (trade count inflates N!).
                       - Normalized HHI Concentration on positive returns (h+), negative returns (h-), and monthly bet counts (h[t]) (Snippet 14.3, for ||w|| > 1 where w_t = r_t / sum(r)):
                           h = (sum(w_t^2) - 1/||w||) / (1 - 1/||w||) in [0, 1]
                         (0 = perfectly uniform across bets/months; 1 = 100% carried by a single outlier!). Require LOW h+, LOW h-, and LOW h[t]!
                       - Compute **95th-percentile Drawdown (DD)** and **95th-percentile Time under Water (TuW)** across all HWM-to-HWM cycles (Snippet 14.4), plus **Return on Execution Costs** = Net_PnL / Total_Execution_Costs (must be a large multiple!).

                    4. Asymmetric-Payout Precision/Frequency Trade-Off & Probability of Strategy Failure (Ch. 15.2–15.4, Snippets 15.1–15.5):
                       - For n IID bets/yr with win payout pi_+ (prob p = precision) and loss payout pi_- < pi_+ (prob 1 - p):
                           Annualized SR:  theta[p, n, pi_-, pi_+] = ( ((pi_+ - pi_-)*p + pi_-) / ((pi_+ - pi_-) * sqrt(p*(1 - p))) ) * sqrt(n)
                       - Exact Closed-Form Implied Precision p* required to hit target Sharpe theta* (Snippet 15.3):
                           Solve a*p^2 + b*p + c = 0,  where:
                             a = (n + theta*^2) * (pi_+ - pi_-)^2
                             b = (2*n*pi_- - theta*^2 * (pi_+ - pi_-)) * (pi_+ - pi_-)
                             c = n * pi_-^2
                           p* = (-b + sqrt(b^2 - 4*a*c)) / (2*a)   (if > 1, target theta* is mathematically IMPOSSIBLE!).
                       - Implied Betting Frequency n* (Snippet 15.4):
                           n* = (theta*^2 * (pi_+ - pi_-)^2 * p*(1 - p)) / ((pi_+ - pi_-)*p + pi_-)^2.
                       - Strategy Risk = P[p < p_{theta*}] (Sec. 15.4, Snippet 15.5):
                         Estimate pi_- = E[pi | pi <= 0], pi_+ = E[pi | pi > 0], annual bet frequency n = T / years; bootstrap precision p over k-year investor evaluation horizon (or analytical Normal approx p ~ N(p_hat, p_hat*(1-p_hat)/(n*k))) and fit KDE f[p]; compute:
                           P[Strategy Failure] = integral_0^{p_{theta*}} f[p] dp
                         * Hard Rejection Gate (Sec. 15.4.2): DISCARD any strategy with **P[p < p_{theta*}] > 0.05** (even if underlying asset volatility is tiny — e.g., pi_- = -1%, pi_+ = +0.5%, n = 260, p = 0.70 has SR = 1.173, yet a tiny drop to p = 0.67 wipes out ALL profits!).
Timeframes it applies to:
                    Universal post-backtest & pre-live deployment audit across every timeframe (intraday, daily, swing, VRP options, crypto perps).
Inputs needed:      Full synchronous trial Sharpe array {SR_hat_n} (for N and V[{SR_hat_n}]), non-annualized return series {r_t} (length T, skew gamma_3, raw kurtosis gamma_4), bet-level outcome series {pi_t}, target annualized Sharpe theta*, investor horizon k (e.g., 2 years).
Parameters the author leaves open:
                    Target annualized Sharpe threshold theta* (e.g., 0.5–1.5 depending on mandate), investor evaluation horizon k (2 years default in Sec. 15.4.1), exact definition of "independent trials" N (when trials are correlated, effective independent N_eff < total raw grid count), and HHI acceptable ceiling.
How the author says to confirm it:
                    Enforce ALL FOUR statistical survival gates simultaneously on every strategy promoted out of design/A100 search: (1) DSR > 0.95 (using ALL trials tested!), (2) low HHI (h+, h-, h[t] proving no single-outlier / 2020-only carry!), (3) 95th-pct DD & TuW inside risk limits, and (4) Asymmetric Strategy Failure Probability P[p < p_{theta*}] <= 0.05!
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - Symmetric Payout Example (Sec. 15.2): p = 0.55 requires n = 396 bets/yr for SR = 2.0; weekly strategy (n = 52) requires high precision p = 0.6336 for SR = 2.0.
                    - Asymmetric Payout Fragility Example (Sec. 15.3–15.4): n = 260, pi_- = -0.01, pi_+ = +0.005 -> p = 0.72 gives SR = 2.0, p = 0.70 gives SR = 1.173, and p = 0.67 gives SR = 0.0 (zero profits — extreme precision fragility typical of short-vol / tight-PT-wide-SL strategies!).
How it could be measured:
                    Build `PSR`, `DSR`, `HHI (h+, h-, h[t])`, `95th-pct DD/TuW`, and `P[p < p_{theta*}]` directly into the final A100 & Claude Round 2 reporting table! Crucially, `HHI(h+)` and `HHI(h[t])` immediately catch Round 1's exact failure mode (2020 COVID carrying an entire 4-year backtest), while `P[p < p_{theta*}]` directly stress-tests negative-skew VRP (`4B.27`–`4B.28`) precision fragility!
Conflicts:          Sharpens Sinclair's Gaussian `SE(SR)` (`5B.18`) and Carver's Normal `Table 4` cutoffs (`5B.26`) by incorporating exact non-Normal skewness + kurtosis (`PSR`), exact trial-variance deflation (`DSR`), and exact asymmetric-payout precision fragility (`Ch. 15`). Note: `PSR`/`DSR` strictly require **non-annualized** SR matching the sampling frequency of T, and **raw kurtosis** (`gamma_4 = 3` for Normal, i.e., `scipy.stats.kurtosis(r, fisher=False)` — using excess kurtosis `fisher=True` is a common implementation bug that understates denominator variance!).
```

---

## Part XI — James F. Dalton, Eric T. Jones & Robert B. Dalton, *Mind Over Markets: Power Trading with Market Generated Information, Updated Edition* (2nd Ed., 2013) — Top-Down Stand-Aside Filters, Trade-Location Protocol & Business Risk Governance (`5B.34–5B.36`)

*Cross-Reference:* Operates on top of the **Top-Down Layers 1 → 2 → 3 Condition Map (`1B.1–1B.4`, `2B.1–2B.4`, `3B.1–3B.4`)** in [BOOKS2_L1_L2_L3_dalton_market_profile.md](BOOKS2_L1_L2_L3_dalton_market_profile.md).

---

### Method 5B.34 — Dalton Four Mandatory "Markets to Stay Out Of" Stand-Aside Filters & Non-Linear "Ruling Reason" Context Override

```
Layer:              5 (Top-Down Pre-Trade Stand-Aside Regime Filter & Non-Linear Context Override; gated by Layer 1 Methods 1B.1–1B.4, Layer 2 Method 2B.2)
Method name:        Dalton Four Mandatory "Markets to Stay Out Of" Stand-Aside Filters (Nontrend Days, Nonconviction OAIV Days, Long-Term Nonconviction/Zero-Excess Swings & Pre-News Stand-Aside Windows) and Non-Linear "Ruling Reason" Context Override
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent — Markets to Stay Out Of"), pp. 207–208, 265–269, 274 (pdf pp. 227–228, 285–289, 294), Figures 4.89, 4.116–4.118; Ch. 7 ("Master"), pp. 316–317 (pdf pp. 336–337).
What it claims to identify or do:
                    1. Defines **four explicit market conditions where standing aside (`Position = 0`) is mandatory** (`pp. 265–269`): *"Knowing when to stay out of the market is every bit as important as knowing when to be in."* (`p. 265`).
                    2. Replaces naive linear "indicator checklist voting" with the **"Ruling Reason" Non-Linear Context Override (`Ch. 7, pp. 316–317`)**: a single high-hierarchy structural defect or catalyst (the Session's *Ruling Reason*, such as `3` consecutive poor lows, failure to fill an overhead gap followed by an Inside Day, or a weekly `1-TF` break) vetoes any number of lower-level bullish indicators.
Exact rule:
                    Part A — Four Mandatory "Markets to Stay Out Of" Stand-Aside Filters (pp. 265–269, Figs. 4.116–4.118):
                    Suppress new directional entries (`Stand_Aside = True`) whenever any of the following four conditions is active:
                    1. **Filter 1 — Nontrend Days (`p. 266, Fig. 4.116`, cross-ref `Method 1B.1`):**
                       - After `10:30–11:30 ET` (`B/C` periods), Initial Balance is narrow (`IB_Rel <= 0.65`), Range Extension is zero (`RE_up == 0 and RE_dn == 0`), and running volume / Value-Area width is in the bottom quartile (`Vol_pace <= 0.70 * Median20`).
                       - Consequence: Zero OTF facilitation; bid-ask spread and local 1-TF chop exceed entire remaining session range.
                    2. **Filter 2 — Nonconviction Days (`pp. 266–267, Fig. 4.117`, cross-ref `Method 1B.2`):**
                       - Market opens with an **Open-Auction In Value (`OAIV` / `OAIR`)**, forms **neither a buying tail nor a selling tail** (`L_top <= 1` and `L_bot <= 1`, `Method 2B.2`), and rotates randomly across the open without testing any clean OTF boundary (`Bracket H/L`, `PDH/PDL`).
                       - Crucial Real-Time Distinction (`p. 266–267`): Even if a Nonconviction day eventually drifts wide enough by `16:00 ET` to resemble a Normal Variation day in hindsight (`Fig. 4.117`), during the trading session it offered **zero directional reference points or excess conviction** — stand aside rather than forcing random mid-bell trades!
                    3. **Filter 3 — Long-Term Nontrend / Nonconviction Markets (`pp. 207–208, 267–269, Figs. 4.89 [Region C], 4.118`):**
                       - Multi-day / multi-week market swings back and forth erratically across a wide range **without forming Long-Term Excess (`Island Days`, `Long-Term Daily Tails`, or `Gaps`, `Method 1B.4`) at the turning points** and without clear `Table 4.1` Directional Performance.
                       - Action (`p. 269`): **Ban all multi-day / overnight swing positions**; restrict trading strictly to day-timeframe Special Situations (`Late-Day Spikes 4B.51B`, `Gaps 4B.53A`, or `Bracket Extremes 4B.52`) until a high-conviction long-term excess extreme re-anchors the auction.
                    4. **Filter 4 — Pre-News Stand-Aside Window (`pp. 266, 269, 274`):**
                       - During the session (or afternoon) immediately preceding a major scheduled macroeconomic release (`CPI, PPI, NFP, GDP, FOMC`) when OTF institutions have already squared inventory and withdrawn liquidity (`Filter 1` Nontrend conditions), stand aside and enter the release flat (`p. 269, 274`).

                    Part B — "Ruling Reason" Non-Linear Context Hierarchy (Ch. 7, pp. 316–317):
                    - **Prohibition on Equal-Weight Indicator Checklists (`p. 316`):** Never score a setup by adding up an unweighted sum of minor bullish vs bearish indicators $\sum_i w_i s_i$.
                    - **Hierarchical Veto Law:** Partition Layer 1 → 3 signals into **Tier-1 Ruling Reasons (Structural Context Vetoes)** and **Tier-2 Local Execution Signals**:
                      * Tier-1 Ruling Reasons include:
                        (a) Multi-day clustered **Poor Lows / Poor Highs (`>= 2–3` in 5 days, `Method 2B.2`, `Figs. 7.13–7.14`)** -> vetoes holding unprotected long swing positions regardless of how bullish intraday indicators look;
                        (b) **Failed Attempt to Fill an Overhead/Underfoot Gap + Inside Day (`Fig. 7.6, p. 308`)** -> vetoes counter-gap trades;
                        (c) **Day-Timeframe Mirage (`Table 4.1` Row 25/26: `Attempted Down + Higher Value`, `Method 1B.4`)** -> vetoes shorting the apparent intraday sell-off;
                        (d) **Active OTF `1-TF` Drive (`Open-Drive` / `Balance Breakout`, `Methods 1B.2–1B.3`, `p. 317–318`)** -> vetoes fading mechanical day-timeframe levels (`Halfback`, `Unched`, `ONH/ONL`, `Method 2B.4`).
                      * Rule: Whenever a Tier-1 Ruling Reason is active, it **overrides 100% of conflicting Tier-2 indicators**.
Timeframes it applies to:
                    Intraday (`10:30 ET` post-IB check) and Daily / Multi-Day pre-session preparation (`Ch. 7, pp. 301–304`).
Inputs needed:      Layer 1 (`1B.1–1B.4`), Layer 2 (`2B.1–2B.4`), and Layer 3 (`3B.1–3B.4`) state variables, plus scheduled macro announcement calendar.
Parameters the author leaves open:
                    Exact `IB_Rel` and volume-pace cutoffs for Filter 1 (`<= 0.65–0.75` of 20-day median), and minimum days without long-term excess to trigger Filter 3 (`>= 5–10` days).
How the author says to confirm it:
                    Check at `10:30 ET` (end of Initial Balance) whether `OAIV` + zero tails (`Filter 2`) or `Nontrend` compression (`Filter 1`) holds; only activate directional trading if a subsequent Range Extension + volume influx breaks the Nontrend/Nonconviction state (`Double-Distribution Trend Day`, `1B.1`).
Author's claimed result, if any:
                    Qualitative capital-preservation and selectivity law (`pp. 265–269, 316–317`, illustrated via `Figures 4.89, 4.116–4.118, 7.6, 7.13–7.14`).
How it could be measured:
                    On `spy_1m_2016_2023_panel.parquet` (`2016–2023`), measure the trade expectancy and whipsaw loss rate of intraday and swing strategies on days flagged by `Filters 1–4` (`Nontrend`, `Nonconviction OAIV + No Tails`, `Zero Long-Term Excess`) versus unflagged high-conviction days, and verify the incremental drawdown reduction from enforcing the 4 Tier-1 Ruling Reason vetoes.
Conflicts:          Reconciles Playbook B (`Connors RSI(2)`) and Playbook D (`Macro/FOMC`): Filter 4 explains why pre-news sessions can suffer thin-liquidity whipsaws when OTF players stand aside, while the Ruling Reason hierarchy (`p. 316`) explains why linear ML/checklist filters fail when a single structural condition (like clustered poor lows or an OTF `1-TF` drive) changes the regime.
```

---

### Method 5B.35 — Dalton Information-Opportunity Inverse Law & Regime-Conditional Trade-Location Execution Protocol (Resting Limit Orders at HVA/LVA vs Immediate Market Entry on Early Trend Drives)

```
Layer:              5 (Top-Down Order-Type Selection & Trade-Location Execution Protocol; gated by Layer 1 Methods 1B.1–1B.3, Layer 2 Methods 2B.3 & 2B.4, Layer 3 Method 3B.4)
Method name:        Dalton Information-Opportunity Inverse Law (Logic -> Time -> Structure vs Trade Location) and Regime-Conditional Order-Placement Matrix (Pre-Placed Resting Limit Orders Inside HVAs / In Front of LVAs vs Immediate Market Entry on 1-TF Drives & Breakouts)
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 3, pp. 35–38 (pdf pp. 55–58); Ch. 4, pp. 65, 67, 134–144, 188–196, 202 (pdf pp. 85, 87, 154–164, 208–216, 222), Figures 4.40–4.47, 4.81–4.83; Ch. 5, pp. 286–287, 292 (pdf pp. 306–307, 312), Figure 5.1; Ch. 7, pp. 299–301, 311–312, 320–321 (pdf pp. 319–321, 331–332, 340–341).
What it claims to identify or do:
                    Solves the central execution dilemma between **waiting for structural confirmation** versus **securing favorable trade location** (`Ch. 3, p. 37`):
                    - **The Information–Opportunity Inverse Law (`p. 37`):** Market-generated structural information and remaining profit opportunity are **inversely related**. The more visible structural confirmation a trader demands (waiting for full tails, multiple range extensions, and wide TPO body confirmation), the further price has already moved from fair value, forcing the trader into the **Late Majority / Laggard category (`Method 3B.4`)** at the worst trade location of the day.
                    - Consequently, order type (`Resting Limit Order` vs `Immediate Market / Stop-Market Order`) must be switched dynamically based on Layer 1 Regime (`2-TF Rotational Bracket` vs `1-TF OTF Drive / Breakout`):
                      1. In **2-TF Rotational / Bracket / Pullback Regimes**, pre-place resting limit orders **within** High-Volume Areas (`HVA`, `p. 134, 144`) or **in front of** Low-Volume Areas (`LVA`, `p. 138, 143–144`).
                      2. In **1-TF High-Conviction Trend / Breakout Regimes (`Open-Drive`, `Open-Test-Drive`, `Multi-Day Balance Breakout`)**, *"there is no such thing as good trade location during the early stages of a trend... price will continually lead value. The key to trade location is simply to get on board early and then monitor the market for continuation."* (`pp. 65, 67, 193, Fig. 5.1`).
Exact rule:
                    Condition order placement strictly on the active Layer 1 → 3 Regime:
                    1. Regime 1 — 2-TF Rotational / Bracket / Spike-Support Pullback Regimes (`Methods 1B.1–1B.3`, `2B.3–2B.4`, `4B.51B`, `4B.52 Scenario 1`):
                       - **Mandatory Pre-Placed Limit Order Protocol (`Ch. 4, pp. 143–144, 202; Ch. 5, pp. 286–287, Fig. 5.1`):**
                         Do NOT wait for price to touch the reference level, bounce, and confirm before entering manually (which sacrifices the entire location edge in fast rejections). Identify reference locations during pre-market homework and place resting limit orders in advance:
                         a. **Trading a High-Volume Area (`HVA`, `Method 2B.3`, `pp. 134, 144, Figs. 4.40–4.43`):**
                            Because high volume attracts and **slows** price down, place resting limit buy/sell orders **inside** the HVA cluster (near the prior VPOC / center of the HVA) rather than at its outer edge.
                         b. **Trading a Low-Volume Area (`LVA` / Single-Print Stem / Tail / Spike Extreme, `Method 2B.3`, `pp. 138, 142–144, 249–252, Figs. 4.44–4.46, 4.107–4.110`):**
                            Because an LVA acts like the "surface of a balloon" (swiftly rejecting the first probe without dwelling at the price), place resting limit orders **1–2 ticks in front of** the LVA boundary (e.g., at or 1 tick above `Spike_Top` / `Single_Print_Top` for a pullback Buy; at or 1 tick below `Spike_Bottom` / `Single_Print_Bottom` for a bounce Short).
                            *Cancellation Guard (`2B.3`, `8B.24`):* Valid for the **first probe only**; if price pierces the LVA and prints double TPOs inside it, cancel/exit immediately!
                         c. **Trading Multi-Day Bracket Extremes (`Method 2B.4`, `pp. 189–192, 202, Fig. 4.81`):**
                            Pre-place limit orders in the outer responsive zone `[Bracket_VAH, Bracket_Top]` (Short) or `[Bracket_Bottom, Bracket_VAL]` (Long); if the first turn is missed, **do not chase into the middle** (`Rule 1 & Rule 2`)—leave the resting limit order for the `2nd..4th` retest (`average 3 to 5 tests before breakout`, `p. 190`).

                    2. Regime 2 — 1-TF High-Conviction OTF Drive & Balance-Breakout Regimes (`Open-Drive`, `Open-Test-Drive`, `Multi-Day Balance / Inside-Day / Ledge Breakout`, `Early New Trend`, `Methods 1B.2–1B.3`, `4B.52 Scenario 2`, `4B.53A1`):
                       - **Mandatory Immediate Entry Protocol (`pp. 65, 67, 193–196, 257, Fig. 5.1 p. 292`):**
                         * Law (`p. 193`): *"In the early stages of a new trend, there is really no such thing as 'good' trade location. If a market is truly trending, price will lead value, running away from those waiting for a pullback. The key is simply to get on board early, and then monitor subsequent market activity (`Table 4.1` Directional Performance) for continuation."*
                         * Execute via immediate Market / Aggressive Limit order during `A` period (`Open-Drive` / `Open-Test-Drive`) or immediately upon breakout acceptance outside the Multi-Day Balance / Ledge boundary (`4B.52 Scenario 2`).
                         * **Late-Trend Ageing Shift (`pp. 193–196, Fig. 4.82`):** Once a multi-day trend matures (`Directional Performance` slows to `Overlap-to-Higher` on declining trend-day volume / rising counter-trend volume, `1B.4`), stop chasing breakouts and transition back to Regime 1 (entering only on responsive pullbacks into value / HVAs and taking profits prior to the next visual excess boundary).
Timeframes it applies to:
                    Intraday 1-minute / 30-minute execution across both Day-Timeframe and Multi-Day Swing trades.
Inputs needed:      Layer 1 Regime state (`1-TF Drive/Breakout` vs `2-TF Bracket/Rotation` vs `Ageing Trend`), Layer 2 `HVA`, `LVA`, `Spike`, and `Bracket` coordinates.
Parameters the author leaves open:
                    Exact tick offset (`1–2` ticks) in front of an LVA versus inside an HVA, and how many consecutive `Higher Value` trend days (`e.g., >= 3–4 days`) mark the shift from "Early Trend (get on board immediately)" to "Ageing Trend (wait for pullback)".
How the author says to confirm it:
                    Audit fill locations at the end of every session using the **Green/Red Profile-Pin Location Diagnostic (`Method 8B.25`, `Ch. 7, p. 321`)**: ensure Regime-1 limit entries land in the tails/outer VA edges and Regime-2 immediate entries land in `A/B` period drives before value migrates, never in the fattest middle of the bell curve or at late-day laggard extremes.
Author's claimed result, if any:
                    Qualitative execution architecture (`Ch. 3, p. 37; Ch. 4, pp. 65, 134–144, 189–196; Ch. 5, Fig. 5.1 p. 292`).
How it could be measured:
                    On `spy_1m_2016_2023_panel.parquet` (`2016–2023`), compare fill probability, adverse selection, and net trade expectancy of: (1) resting limit orders placed *inside* prior-day HVAs vs *in front of* prior-day LVAs on `2-TF` days; and (2) immediate `A`-period / breakout market entries vs waiting for a 50% pullback on `Open-Drive` and `Multi-Day Balance Breakout` days.
Conflicts:          Directly resolves the conflict between Davey/Grimes (`5B.9`, `5B.20` limit-order pullback entries) and trend-following breakout entries: waiting for a pullback works in `2-TF` brackets and `Extreme Gaps` (`4B.53A2`), but on `1-TF Open-Drive` and `Early Balance Breakouts`, waiting for a pullback forces entry only on the failed-breakout days (**adverse selection**, matching Grimes `5B.8`!).
```

---

### Method 5B.36 — Dalton Business Strategy Flow Chart (`Figure 5.1`): Capital Circuit Breakers (`125%` Ratchet / `50%` Ruin Stop), Margin & Directional Caps, Overnight Inventory Rules & Breakeven-Guarded Pyramiding

```
Layer:              5 (Portfolio Capital Governance, Margin/Correlation Caps, Overnight Inventory Limits & Pyramiding Rule; cross-ref Layer 6 frozen Risk Governor & Layer 4 Method 4B.50)
Method name:        Dalton Trading-as-a-Business Strategy Flow Chart (Figure 5.1): 125% Profit-Withdrawal Ratchet, 50% Hard Ruin Circuit Breaker, 50%/50% Margin & Directional-Concentration Caps, <= 3 Related Markets, Zero-Overnight Day-Trader Law (with 4B.50 "Free Exposure" Exemption), Option-Spread Risk Substitution & Breakeven-Guarded Pyramiding
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 5 ("Proficient — Section II: The Business Side of Trading"), pp. 284–293 (pdf pp. 304–313), Figure 5.1 ("Business Strategy Flow Chart", p. 292 / pdf p. 312).
What it claims to identify or do:
                    Encapsulates the complete business, capital-preservation, margin-allocation, overnight-exposure, and pyramiding governance system from Dalton's **`Figure 5.1` Business Strategy Flow Chart (`p. 292 / pdf p. 312`)** so that no single bad session, correlated macro shock, or premature scale-in can threaten trading survival.
Exact rule:
                    Enforce all three pillars of `Figure 5.1` (`p. 292 / pdf p. 312`) on a reference account $E_0$ (e.g., $E_0 = \$100,000$):
                    1. Pillar 1 — Capital Circuit Breakers & Profit-Withdrawal Ratchet (`Fig. 5.1 — CAPITAL`, pp. 284, 290, 292):
                       - **Profit-Withdrawal Ratchet (`+25%` Milestone):** Whenever account equity $E_t$ grows to **`125%` of reference capital** ($E_t \ge 1.25 E_0$, e.g., $\$125,000$), **withdraw `25%`** ($\$25,000$) to lock in realized business surplus before resetting or scaling reference capital.
                       - **Hard Ruin Circuit Breaker (`-50%` Floor):** If account equity shrinks to **`50%` of initial capital** ($E_t \le 0.50 E_0$, e.g., $\$50,000$), **cease all live trading immediately** (`Fig. 5.1`).
                       - **Position-Size vs Capitalization Asymmetry (`p. 290`):** When a high-conviction "maximum trade" (`3 to I`, `Multi-Day Balance Breakout`) carries excessive dollar risk relative to current account size (or causes trader anxiety that degrades execution), express the directional view via **defined-risk option spreads** rather than naked futures/shares (`p. 290`).

                    2. Pillar 2 — Margin, Directional Concentration, Correlation & Pyramiding Rules (`Fig. 5.1 — RISK`, pp. 289–292):
                       - **Rule 2a (Total Margin Utilization Cap):** Commit **no more than `50%` of total capital to margin** at any time:
                           $$\text{Total\_Margin\_Used}_t \le 0.50 \times E_t$$
                       - **Rule 2b (Directional Concentration Cap):** Commit **no more than `50%` of usable margin** (`<= 25%` of total capital) **to any one market direction** (Net Long or Net Short across correlated assets):
                           $$\left|\sum_{i} \text{Signed\_Margin}_{i,t}\right| \le 0.50 \times \text{Usable\_Margin}_t = 0.25 \times E_t$$
                       - **Rule 2c (Correlated-Market Count Cap):** Trade **no more than `3` related/correlated markets** at a time ($K_{\text{related}} \le 3$).
                       - **Rule 2d (Single Maximum-Size Trade Cap):** Hold **no more than `1` "maximum size" position** at a time across the entire portfolio.
                       - **Rule 2e (Mandatory Structural Stops):** Maintain **structural stops (at least) at all times** on every open position (`Method 8B.24`).
                       - **Rule 2f (Breakeven-Guarded Pyramiding Law, `Fig. 5.1 p. 292`):**
                         **Never add to a losing position.** Add to an open winning position **ONLY when the inclusion of the added tranche will STILL result in an overall profitable net trade if stopped out at the current structural stop price $P_{\text{stop}, t}$**:
                           $$\text{For Longs: } \frac{q_{\text{old}} P_{\text{entry, old}} + q_{\text{add}} P_{\text{add}}}{q_{\text{old}} + q_{\text{add}}} < P_{\text{stop}, t} - \text{Cost}_{\text{RT}}$$
                           $$\text{For Shorts: } \frac{q_{\text{old}} P_{\text{entry, old}} + q_{\text{add}} P_{\text{add}}}{q_{\text{old}} + q_{\text{add}}} > P_{\text{stop}, t} + \text{Cost}_{\text{RT}}$$

                    3. Pillar 3 — End-of-Day Overnight Inventory Governance (`Fig. 5.1 — INVENTORY`, pp. 285, 292):
                       - **Day-Timeframe Trader Mandate:** End-of-day overnight inventory at `16:00 ET` **must equal `0` (`100%` flat)**, **EXCEPT** when an open position qualifies as an asymmetric **"free exposure" Special Situation (`Method 4B.50`: `3 to I` Day, `2I to 1R` Day, or `Neutral-Extreme` Close Day, or a multi-day Balance Breakout closing on its extreme with a structural cushion)**.
                       - **Longer-Term / Swing Trader Mandate:** End-of-day overnight portfolio exposure **must never exceed `50%` of capital**.
Timeframes it applies to:
                    Continuous portfolio-level risk governance across Intraday (`09:30–16:00 ET`), End-of-Day (`16:00 ET` inventory check), and Monthly/Quarterly equity milestones.
Inputs needed:      Account equity $E_t$, per-position margin & notional, structural stop price $P_{\text{stop}, t}$, asset correlation group, and end-of-day `Method 4B.50` Special-Situation flag.
Parameters the author leaves open:
                    Exact definition of `"maximum size"` trade (calibrated by the project's fixed `$100k` account rails: `10%` vol target, `6%` open risk, `2%` daily loss limit, `50%` size cut at `15%` DD).
How the author says to confirm it:
                    Verify before every add-on order that the blended average entry price strictly clears the current structural stop $P_{\text{stop}, t}$ (`Rule 2f`), and enforce the `16:00 ET` flat-inventory sweep automatically whenever `Method 4B.50` (`3 to I` / `2I to 1R` / `Neutral-Extreme`) is false.
Author's claimed result, if any:
                    Institutional futures/options floor business template (`Figure 5.1`, `p. 292 / pdf p. 312`).
How it could be measured:
                    In the `$100k` account simulation on `2016–2023` SPY:
                    1. Test `Rule 2f` (Breakeven-Guarded Pyramiding on `1-TF` Trend / Double-Distribution days where structural stops step behind newly formed single-print stems or `1-TF` 30m lows/highs) vs fixed single-unit entries.
                    2. Test `Pillar 3` (carrying intraday winners overnight ONLY when `Method 4B.50` `3 to I / 2I to 1R / Neutral-Extreme` is satisfied at `16:00 ET` vs unconditional `16:00 ET` flattening).
Conflicts:          Harmonizes cleanly with our project's fixed `$100k` risk rails (`10%` vol target, `6%` open risk cap, `2%` daily limit, `50%` size cut at `15%` DD — which triggers well before Dalton's `50%` hard ruin stop) and frozen Layer 6 Rule E ("no adding to losers"), while providing the exact mathematical condition (`Rule 2f`: blended breakeven `< P_stop`) under which adding to a *winner* is structurally risk-free!
```
