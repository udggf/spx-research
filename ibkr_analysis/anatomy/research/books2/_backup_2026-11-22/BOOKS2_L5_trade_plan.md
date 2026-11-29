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
