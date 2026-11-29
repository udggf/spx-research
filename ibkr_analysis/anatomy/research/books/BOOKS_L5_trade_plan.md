# Layer 5: Trade Plan — Triggers, Instrument Selection, Stops & Targets (Book Extractions)

**Scope:** Exact entry triggers, instrument/option-structure selection rules, defined payoff/breakeven formulas, and stop/target definitions.

---

### Method 5.1 — Defined-Risk Directional Option Vertical Spreads (Debit vs Credit)

```
Layer: 5 (cross-ref L4 directional setups, L6 max-loss sizing)
Method name: Vertical Option Spreads (Bull Call, Bull Put, Bear Call, Bear Put)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 2, Sections 2.6–2.9, pp. 8–10 (Eqs. 2.17–2.32)
What it claims to identify or do: Maps a directional market view (bullish or bearish) and objective (capital gain vs income) into a defined-risk two-leg option structure with exact max profit, max loss, and breakeven.
Exact rule:
  All legs share the same underlying and expiration T; D = net debit paid, C = net credit received:
  1. Bull Call Spread (capital gain, bullish — Sect. 2.6, p. 8):
     - Buy near-ATM call at K_1, Sell OTM call at K_2 (K_1 < K_2).
     - Breakeven: S_* = K_1 + D | Max Profit: P_max = K_2 - K_1 - D | Max Loss: L_max = D.
  2. Bull Put Spread (income, bullish/neutral — Sect. 2.7, p. 9):
     - Sell OTM put at K_2, Buy further-OTM put at K_1 (K_1 < K_2).
     - Breakeven: S_* = K_2 - C | Max Profit: P_max = C | Max Loss: L_max = K_2 - K_1 - C.
  3. Bear Call Spread (income, bearish/neutral — Sect. 2.8, p. 9):
     - Sell OTM call at K_2, Buy further-OTM call at K_1 (K_2 < K_1).
     - Breakeven: S_* = K_2 + C | Max Profit: P_max = C | Max Loss: L_max = K_1 - K_2 - C.
  4. Bear Put Spread (capital gain, bearish — Sect. 2.9, p. 10):
     - Buy near-ATM put at K_1, Sell OTM put at K_2 (K_2 < K_1).
     - Breakeven: S_* = K_1 - D | Max Profit: P_max = K_1 - K_2 - D | Max Loss: L_max = D.
Timeframes it applies to: Any option expiry (0DTE intraday through multi-month); book specifies same-expiry legs.
Inputs needed: Option chain strikes (K_1, K_2), bid/ask premiums, underlying price S_0.
Parameters the author leaves open: Exact delta/strike width (K_2 - K_1), DTE, and early exit rules are not specified in Chapter 2.
How the author says to confirm it: Choose debit spread ("capital gain") when expecting a directional move beyond breakeven; choose credit spread ("income") when expecting price to stay on the favorable side of K_2.
Author's claimed result, if any: None stated (exact payoff identities).
How it could be measured:
  - Given the SAME Layer 4 directional entries, compare realized Sharpe, win rate, avg win/loss, max drawdown, and spread cost across: (a) MES futures, (b) Debit Vertical Spread, (c) Credit Vertical Spread, and (d) Long outright option.
Conflicts: None.
```

---

### Method 5.2 — Long Risk Reversal (Skew-Capture Directional Plan)

```
Layer: 5 (cross-ref L3 volatility skew, L4 setup)
Method name: Long Risk Reversal / Long Combo (Skew-Advantaged Bullish Entry)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 2, Section 2.12, p. 11 (Eqs. 2.41–2.44) & Chapter 7, Section 7.5, p. 135
What it claims to identify or do: Exploits S&P 500 put-skew (OTM puts priced at higher IV than equidistant OTM calls) to finance a bullish directional position cheaply or for a net credit.
Exact rule:
  1. Buy OTM call at strike K_1 > S_0 and Sell OTM put at strike K_2 < S_0 (typically equidistant: K_1 - S_0 = S_0 - K_2 = kappa).
  2. Net outlay H = call_premium - put_premium (often net credit C = -H > 0 due to equity put skew).
  3. Payoff at expiry: f_T = (S_T - K_1)^+ - (K_2 - S_T)^+ - H.
  4. Downside breakeven (if net credit C > 0): S_* = K_2 - C; loses money if S_T < K_2 - C.
Timeframes it applies to: Multi-day / intraday option expiries with steep put skew.
Inputs needed: Option chain (equidistant OTM call & put quotes, IV skew), underlying price S_0.
Parameters the author leaves open: Distance kappa from spot S_0, DTE, and downside stop-loss.
How the author says to confirm it: Section 7.5 (p. 135) explicitly warns this is a DIRECTIONAL bullish strategy with large downside tail risk if price drops below K_2 - C, not a pure arbitrage.
Author's claimed result, if any: None stated numerically; cites equity put-skew literature (fn. 15, p. 139).
How it could be measured:
  - On the same Layer 4 bullish setups, compare Long Risk Reversal vs Long Call vs Bull Call Spread on risk-adjusted return and worst-5-day tail drawdown across 2022 and 2023.
Conflicts: Unbounded downside down to zero (unlike vertical spreads in Method 5.1); must be gated by Layer 6 risk limits.
```

---

### Method 5.3 — Hysteresis Threshold Entry/Exit Plan (Separate Entry z_1 and Exit z_2 Bands)

```
Layer: 5 (cross-ref L8 exit management)
Method name: Asymmetric Hysteresis Entry/Exit Band (z_1 / z_2)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.17, p. 59 (Eq. 3.76) & Chapter 7, Section 7.2, p. 131 (Eq. 7.3)
What it claims to identify or do: Prevents whipsaw overtrading around a single threshold by requiring a stricter signal magnitude (z_1) to enter than the weaker threshold (z_2) required to exit.
Exact rule:
  Given any continuous directional forecast/signal Y and two thresholds z_1 > z_2 >= 0:
  - Establish LONG  if Y > +z_1;  Liquidate LONG  if Y <= +z_2
  - Establish SHORT if Y < -z_1;  Liquidate SHORT if Y >= -z_2
  Book numeric example (VIX daily roll D, Eq. 7.3, p. 131): entry at |D| > 0.10, exit at |D| < 0.05 (exit threshold = 50% of entry threshold).
Timeframes it applies to: Any timeframe (1m, 15m, 1h, 4h, daily).
Inputs needed: Any continuous Layer 3/4 signal score Y.
Parameters the author leaves open: Exact values of z_1 and z_2 (must be validated out-of-sample; book uses z_2 = 0.5 * z_1 in Eq. 7.3).
How the author says to confirm it: Book notes thresholds must be validated out-of-sample (p. 59).
Author's claimed result, if any: None stated numerically; reduces churn vs single-threshold flips.
How it could be measured:
  - On the same Layer 3/4 signal, compare turnover, transaction costs, win rate, and net Sharpe with hysteresis (z_2 = 0.5 * z_1 or z_2 = 0) vs symmetric flip (z_2 = z_1) across 2022 and 2023.
Conflicts: None.
```


---

### Method 5.4 — Defined-Risk Sideways & Volatility-Expansion Option Structures (Iron Butterfly, Iron Condor, Butterfly, Straddle/Strangle, Calendar/Diagonal)

```
Layer: 5 (cross-ref L1 sideways vs trending regime, L4 vol/range setups, L8 Method 8.5)
Method name: Non-Directional Option Structure Playbook (Sideways Income vs Volatility Breakout)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 2, Sections 2.18–2.26, 2.40–2.45, 2.50–2.51, pp. 14–29 (Eqs. 2.73–2.105, 2.168–2.205, 2.226–2.235)
What it claims to identify or do: Maps a non-directional market expectation (either Sideways/Pinning OR Large Volatility Breakout) into exact option structures with known breakevens, max profit, and max loss.
Exact rule:
  All legs share expiration T unless noted (D = net debit, C = net credit, kappa = equidistant strike width):
  A. SIDEWAYS / RANGE-BOUND REGIME STRUCTURES (profit if S_T stays near S_0):
     1. Long Iron Condor (net credit, defined risk — Sect. 2.50, p. 29):
        Buy OTM Put K_1, Sell OTM Put K_2, Sell OTM Call K_3, Buy OTM Call K_4 (equidistant width kappa).
        Breakevens: K_2 - C and K_3 + C | P_max = C | L_max = kappa - C.
     2. "Long" Iron Butterfly (net credit, defined risk — Sect. 2.44, p. 26):
        Buy OTM Put K_1, Sell ATM Put & ATM Call at K_2, Buy OTM Call K_3 (width kappa).
        Breakevens: K_2 - C and K_2 + C | P_max = C | L_max = kappa - C.
     3. Long Call / Put Butterfly (low-cost net debit, defined risk — Sects. 2.40–2.41, pp. 24–25):
        Buy 1 ITM + Buy 1 OTM + Sell 2 ATM equidistant (width kappa).
        Breakevens: K_low + D and K_high - D | P_max = kappa - D | L_max = D.
        (Modified Butterfly: widen one wing, e.g., K_1 - K_2 < K_2 - K_3, to add a bullish/bearish bias.)
     4. Short Straddle / Short Strangle (net credit, UNLIMITED loss — Sects. 2.25–2.26, p. 18):
        Higher credit than Iron Butterfly/Condor, but L_max = unlimited -> requires Layer 6/8 hard stop or wings.
     5. Calendar / Diagonal Spread (net debit, horizontal/diagonal — Sects. 2.18–2.21, pp. 14–16):
        Long longer-TTM T' ATM (Calendar) or deep-ITM (Diagonal) option + Short shorter-TTM T < T' ATM/OTM option; L_max = D.
  B. VOLATILITY-EXPANSION / BREAKOUT REGIME STRUCTURES (profit on large move either way):
     1. Long Straddle (net debit — Sect. 2.22, p. 16): Buy ATM Call K + Buy ATM Put K; Breakevens K +/- D; L_max = D; P_max = unlimited.
     2. Long Strangle (lower-cost net debit — Sect. 2.23, p. 17): Buy OTM Call K_1 + Buy OTM Put K_2; requires larger move to reach K_1 + D or K_2 - D; L_max = D.
     3. "Short" Iron Butterfly / Short Iron Condor (capped-profit debit — Sects. 2.45, 2.51, pp. 27, 29):
        Buy ATM/inner straddle or strangle + Sell outer wings to reduce debit D; P_max = kappa - D; L_max = D.
Timeframes it applies to: Any option DTE (0DTE intraday through monthly).
Inputs needed: Option chain strikes, bid/ask quotes, Layer 1 regime (Sideways vs Breakout) & Layer 3 VRP/IV level.
Parameters the author leaves open: Strike width kappa, short-strike delta, DTE, and intraday early-exit rules.
How the author says to confirm it: Match structure strictly to regime: Sideways structures lose on large breakouts; Volatility structures lose via theta decay in quiet markets; multi-leg structures (4-leg condors/butterflies) trade off lower max risk against lower reward and higher leg-execution friction (Sect. 2.42–2.49).
Author's claimed result, if any: Exact expiry payoff identities (no empirical backtest in Ch. 2).
How it could be measured:
  - Given the SAME Layer 1/4 Sideways or Breakout signals, compare realized Sharpe, win rate, tail loss, and total bid-ask spread cost across 2-leg vs 4-leg structures vs MES futures in 2022 and 2023.
Conflicts: 4-leg structures incur 2x the bid-ask crossing cost of 2-leg spreads, which can dominate intraday 0DTE expectancy (must verify on real bid/ask quotes).
```



---

## Book #2: *A Complete Guide to Volume Price Analysis* — Anna Coulling (1st ed., 2013)

---

### Method 5.5 — VPA Entry Confirmation, Market-Defined Structural Stop Placement & Congestion Target Map

```
Layer: 5 (cross-ref L2 Methods 2.3–2.4, L3 Methods 3.12 & 3.14, L4 Methods 4.10–4.14, L6 Method 6.5)
Method name: VPA Aggressive vs Cautious Entry Trigger, Natural-Barrier Stop & VAP Target Map
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 7 (pp. 176, 184), Chapter 9 (p. 214), Chapter 10 (pp. 222–223, 229, 235), Chapter 11 (pp. 247, 251, 258, 260)
What it claims to identify or do: Translates any VPA setup into exact entry timing (aggressive vs cautious confirmation), stop-loss coordinates anchored behind market-defined price/volume barriers, and profit targets anchored at the next congestion/VAP zone.
Exact rule:
  1. ENTRY TIMING TIERS (pp. 178, 222–223, 229, 247):
     - Aggressive Entry: Enter immediately on close of a high-volume premier reversal candle (Hammer for Long, Shooting Star for Short, p. 222).
     - Cautious Entry (author's preferred default): Wait for the NEXT confirming candle — either:
       (a) a wide-spread directional continuation candle with above-average volume (pp. 222–223), OR
       (b) a second reversal candle printing a lower high (for shorts) / higher low (for longs) with higher volume (p. 229), OR
       (c) a clean "clear water" close beyond the congestion ceiling/floor on above-average volume (pp. 178, 247).
  2. MARKET-DEFINED STOP-LOSS PLACEMENT ("Natural Barrier Protection", pp. 184, 214, 222, 229, 247, 251, 258):
     NEVER use an arbitrary fixed-dollar or fixed-percentage stop ignoring chart structure. Anchor the stop behind a natural market barrier:
     - Reversal candle entry (Hammer / Shooting Star):
       * Long Stop = strictly BELOW the Hammer's lower wick extreme (p. 222).
       * Short Stop = strictly ABOVE the first Shooting Star's upper wick extreme (p. 229).
     - Congestion breakout / continuation entry:
       * Long Stop = inside the LOWER region of the broken congestion zone (below the dense VAP support platform) OR strictly below the most recent Isolated Pivot Low (pp. 184, 214, 247, 251, 258).
       * Short Stop = inside the UPPER region of the broken congestion zone (above the dense VAP resistance platform) OR strictly above the most recent Isolated Pivot High.
     - VAP placement warning (p. 214): Never place a stop in thin VAP space just above/below a thick VAP platform where normal retest noise will trigger it; let the thick VAP zone absorb noise in front of the stop.
     Exact buffer distance beyond wick / pivot / VAP barrier: not specified by author. [Suggestion: buffer = 0.15 * ATR_20 beyond wick/pivot extreme.]
  3. PROFIT TARGET MAP (p. 176):
     - Set primary target at the nearest historical congestion zone / heavy VAP node (Method 2.4) in the direction of the trade, as price typically stalls or reverses upon entering prior heavy-volume resistance/support.
  4. INSTRUMENT SELECTION NOTES (pp. 235, 260):
     - Index futures: begin trading/validating with the smallest available contract size (e.g., E-mini / Micro E-mini MES, p. 235).
     - Coiled-spring Pennants (Method 4.13): consider direction-less option structures (Long Straddle / Strangle, Method 5.4B) before breakout (p. 260).
Timeframes it applies to: All timeframes (1m, 5m, 15m, 1h, 4h, daily).
Inputs needed: Signal bar OHLC, Layer 2 congestion Floor/Ceiling & VAP nodes, Isolated Pivot Highs/Lows, ATR (for [Suggestion] buffer).
Parameters the author leaves open: Exact buffer ticks/ATR outside signal wick or congestion boundary, exact "lower/upper region" depth inside a broken congestion zone, minimum R:R ratio before taking a trade (not specified numerically).
How the author says to confirm it: Verify that stop distance obeys the Layer 6 financial risk budget (Method 6.5 — 1% risk rule) and that reward to the next congestion/VAP zone justifies the stop distance.
Author's claimed result, if any: Anecdotal chart walkthroughs (SLV 5m pp. 222–223, EUR/USD 15m p. 229, GBP/USD 15m pp. 247–251); no empirical backtest (author's claim, unverified).
How it could be measured:
  - Given identical Layer 4 setups on 2022 and 2023 SPY/ES, compare (a) Aggressive vs Cautious entry fill & expectancy, and (b) Structural wick/congestion/VAP-protected stops vs fixed ATR/percentage stops (Method 8.1) on premature stop-out rate, average loss, and net Sharpe.
Conflicts: Contrasts with Book #1 Method 8.1 (pure prior-bar percentage stop `S(1 - delta)`), which ignores surrounding congestion/VAP barriers. Structural stops can be wider than fixed stops -> Layer 6 position sizing must shrink contract/share count to keep dollar risk constant.
```



---

## Book #3: *Trades About to Happen: A Modern Adaptation of the Wyckoff Method* — David H. Weis (1st ed., Wiley, 2013)

---

### Method 5.6 — Point-and-Figure / Renko Horizontal Congestion Count Targets & Wyckoff Danger-Point Entry/Stop Rules

```
Layer: 5 (cross-ref L2 Method 2.5, L3 Method 3.22, L4 Methods 4.15–4.19, L8 Method 8.8)
Method name: P&F / Renko Horizontal Cause-and-Effect Price Targets & Danger-Point Entry/Stop Plan
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 3 (pdf pp. 48, 50), Chapter 4 (pdf pp. 54, 58–60, 66–67), Chapter 5 (pdf pp. 73–88), Chapter 6 (pdf p. 93), Chapter 7 (pdf pp. 102–103), Chapter 9 (pdf pp. 119–120, 124, 132), Chapter 10 (pdf pp. 151–152, 158), Chapter 11 (pdf pp. 162–168, 170–173, 178)
What it claims to identify or do: Translates Wyckoff's Law of Cause and Effect into mechanical upside/downside price targets via horizontal Point-and-Figure / Renko counts, and defines exact "danger-point" entry triggers and initial stop coordinates.
Exact rule:
  1. HORIZONTAL POINT-AND-FIGURE & RENKO PRICE PROJECTION (Ch. 9 pdf pp. 119–120; Ch. 11 pp. 162–168, 171, 173, 178):
     - Construct a P&F chart with box size b and reversal factor r (common ratios 1:1, 1:2, 1:3; e.g., daily SPX 4 x 3 [b=4, r=3 -> 12-pt reversal], intraday ES 0.25 x 3 from 1m closes [b=0.25, r=3 -> 0.75-pt reversal], pdf pp. 163, 173).
     - Locate the horizontal congestion line (count from a price LOW / springboard line to project UP; count from a price HIGH / distribution line to project DOWN, p. 162).
     - Count total columns N horizontally right-to-left from the final turnaround column across to the leftmost "wall" (column where price originally accelerated into/out of the range; include blank columns spanned inside the zone, p. 163). Break wide ranges into progressive PHASES (conservative inner phase AB -> intermediate AC -> full span AD, pp. 163, 166).
     - Projection Formulas:
       * Standard Line Projection:  Target_up = Count_Line + (N * b * r);   Target_dn = Count_Line - (N * b * r)
       * Conservative Extreme Projection (pp. 163, 167):  Target_up = Zone_Low + (N * b * r);   Target_dn = Zone_High - (N * b * r)
       * Renko Equivalent (pp. 171, 178): Count alternating waves/columns N_renko across the congestion line; Target = Base_Level +/- (N_renko * Brick_Size).
     - STRICT USAGE CAVEAT (pp. 119, 163): P&F counts are purely mechanical guidelines with "no magical powers" — NEVER initiate a trade solely from a P&F count. Use fulfilled targets to tighten stops, scale partial profits, or watch closely for ending action!
  2. FOUR WYCKOFF ENTRY ORDER TRIGGERS (pp. 50, 58, 60, 66–67, 75, 77, 119, 152):
     - Stop-Entry Confirmation: Buy-stop slightly above the reversal/spring bar high (pp. 58, 119) or sell-stop slightly below the upthrust/weakness bar low (p. 60).
     - Bar-Close / Next-Open Entry: Enter on close of confirming reversal/CHoCH bar or opening of next bar (pp. 50, 66, 77, 88).
     - Wave-Reversal Entry: Enter immediately when a Weis Wave completes a minimum theta reversal in the signal direction (e.g., 0.50-pt ES reversal, p. 152).
     - Gap-Liftoff Entry: Enter immediately on a strong gap opening above the prior bar's high following a spring or inside contraction (pp. 67, 75).
  3. DANGER-POINT INITIAL STOP PLACEMENT (pp. 48, 50, 54, 60, 66–67, 73, 75, 77, 87–88, 93, 102–103, 110, 151, 158, 170):
     Always enter near the "danger point" so invalidation is immediate and dollar risk is tight:
     - Spring / Key Reversal / Absorption Long: stop strictly BELOW the spring low / secondary-test low / outside-reversal bar low / pullback pivot (pp. 54, 73, 77, 102, 110, 158).
     - Pullback-to-Breakout Long: stop just BELOW the low of the vertical breakout bar(s) where demand overcame supply (p. 66).
     - Gap-Up Liftoff Long: stop immediately BELOW the prior bar's close ("unchanged level", pp. 67, 75).
     - Upthrust / Failed-Spring / Renko Short: stop strictly ABOVE the upthrust high / failed-spring bar high / last up-brick high (pp. 50, 60, 88, 93, 170).
     Exact tick/ATR stop buffer beyond the extreme: not specified numerically ("slightly below" / "a few cents below" / "1/4 pt below", pp. 69, 110, 119). [Suggestion: buffer = 1–2 ticks on ES or 0.10 * ATR_20 on SPY.]
Timeframes it applies to: All timeframes (1m intraday P&F/Renko through daily/weekly charts).
Inputs needed: 1m/daily closes for P&F & Renko construction; signal bar & pivot OHLC for stop placement.
Parameters the author leaves open: P&F box size b and reversal r (Weis says selecting b & r is like "focusing a microscope" for visual tightness, p. 163), exact buffer ticks beyond danger-point extreme, minimum R:R ratio before taking a trade.
How the author says to confirm it: Compare P&F/Renko target distance (reward) against distance to the danger-point stop (risk) before entering; confirm target zones against higher-TF horizontal S/R & channels (Method 2.5–2.6).
Author's claimed result, if any: Cites pinpoint examples (SPX daily 4x3 projected 1100 vs actual 1092, p. 163; ES intraday 0.25x3 projected 1436.50 vs actual 1435.00, p. 173; Silver 0.01x3 projected 33.85 vs actual 33.92, p. 168), while explicitly warning counts also "fail miserably" at times (p. 119) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, compute automated intraday 1m-close P&F (`0.25%` or `ATR`-scaled box x 3) horizontal congestion counts after every Layer 4 breakout; measure how often price reaches 50%, 75%, and 100% of the conservative count before hitting the danger-point stop, vs fixed ATR targets.
Conflicts: Complements Book #2 Method 5.5 (VAP/congestion targets & structural wick stops) by adding mechanical horizontal Cause-and-Effect targets (P&F/Renko) and the specific Gap-Liftoff stop at the prior close ("unchanged").
```

---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 5.7 — AVWAP Entry Timing Tiers: Option A (Touch) vs Option B (3–5 Bar Momentum) vs Hybrid & Opening 5–10 Minute Delay

```
Layer: 5 (cross-ref L2 Method 2.8, L4 all AVWAP setups, L7 Method 7.3)
Method name: AVWAP Entry Timing Tiers (Option A Touch, Option B 3–5 Bar Momentum Confirmation, Hybrid & 5–10m Open Delay)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 3 ("AVWAP Entry and Exit Techniques", "Option A: Buy the Touch", "Option B: Enter with Momentum", "Which is Right for You?", Charts 3.1–3.4, pdf pp. 130–139), Part II Ch. 8 ("Alternative Entry Technique", Chart 8.3, pdf pp. 248–251)
What it claims to identify or do: Defines three concrete entry execution tiers around an AVWAP test (touch, confirmed momentum bounce, hybrid scale-in) plus an explicit morning opening-noise wait window.
Exact rule:
  1. OPTION A — "BUY THE TOUCH" (Charts 3.1–3.2, pdf pp. 131–134):
     - Trigger: Enter LONG (or SHORT) immediately as price touches the rising (or declining) AVWAP zone.
     - Author's explicit caveat: NOT Shannon's preference — higher risk because (a) no proof AVWAP will hold (Point 4 in Chart 3.1 fails straight through), and (b) NO nearby swing low/high exists to anchor a logical price-based stop.
  2. OPTION B — "ENTER WITH MOMENTUM" (AUTHOR'S PREFERRED DEFAULT; Charts 3.2–3.4, pdf pp. 134–138):
     - Trigger: Treat AVWAP touch strictly as a Level of Interest; WAIT patiently — author's explicit guideline: **"3–5 bars for the timeframe you are on"** (pdf p. 135) — for price to visibly bounce away from rising AVWAP (long) or drop away from declining AVWAP (short).
     - Advantage: Momentum is already in your favor at entry AND the completed test extreme gives an exact structural stop anchor (below the test low for longs / above the test high for shorts).
     - Mantra: "Buy strength after the dip and short weakness after the rip" (pdf p. 135).
  3. HYBRID ENTRY (pdf pp. 138–139):
     - Scale-in: Enter a partial starter position on Option A (first touch of AVWAP), then ADD the remainder on Option B once momentum bounce confirms.
     - Split ratio: not specified by author. [Suggestion: 1/3 on Option A touch + 2/3 on Option B confirmation, keeping combined stop-out loss <= 1R.]
  4. MORNING OPENING DELAY FILTER (Chart 8.3, pdf pp. 250–251):
     - For morning intraday VWAP/2-Day AVWAP setups (Method 4.23), two timing tiers:
       * Aggressive: enter as soon as 3–5 minutes after open once Day-2 VWAP flattens/turns up (pdf p. 248).
       * Conservative (lower whipsaw): wait **5–10 minutes from the 09:30 ET open** (09:35–09:40 ET) to avoid opening shakeouts, then enter on a new intraday high/low on the right side of both VWAPs.
  5. OVEREXTENSION ENTRY VETO (Chart 3.1 Point 2, pdf p. 132):
     - Avoid new entries when price is far extended away from the active AVWAP (stop distance becomes too wide). Exact extension distance: not specified by author. [Suggestion: block new trend entries if |P_t - AVWAP_t| > 2.0 * ATR_20 (or > 2.0 SD of AVWAP).]
Timeframes it applies to: All timeframes (1m, 2m, 5m, 15m, 30m, 65m, daily — the 3–5 bar Option B guideline scales with the traded timeframe).
Inputs needed: Live OHLCV, active AVWAP, elapsed bars since AVWAP touch, time-of-day clock (09:30–09:40 ET).
Parameters the author leaves open: Exact bar-direction condition during the 3–5 bar wait (e.g., breaking the prior bar's high vs 3-bar high), hybrid split ratio, and exact overextension distance cutoff. [Suggestion: formalize Option B as: after bar t_touch touches AVWAP porosity band, wait 1..5 bars and enter on first bar close that exceeds max(High_{t_touch..t-1}) with Close > AVWAP (long) or drops below min(Low_{t_touch..t-1}) with Close < AVWAP (short).]
How the author says to confirm it: Option B is confirmed by price moving away from AVWAP on the shorter timeframe with a clear higher-low (long) or lower-high (short) behind it.
Author's claimed result, if any: Qualitative comparisons on Charts 3.1–3.4 and Chart 8.3; no statistical backtest (author's claim, unverified).
How it could be measured:
  - On identical AVWAP touches in 2022 and 2023 SPY/ES separately, benchmark Option A (touch limit fill) vs Option B (1–5 bar momentum confirmation) vs Hybrid (1/3 + 2/3), AND benchmark 09:33–09:35 vs 09:35–09:40 morning entry delay on win rate, fill slippage, avg R, and Sharpe.
Conflicts:
  - Mirrors Book #2 Method 5.5 (Coulling Aggressive vs Cautious confirmation candle) and Book #3 Method 5.6 (Weis buy-stop above reversal bar), while uniquely providing an explicit **3–5 bar** confirmation guideline and **5–10 minute** opening delay window.
```

---

### Method 5.8 — Structural Stop-Loss Placement (Rejecting Fixed 3%–5% Stops), Opposing-AVWAP Map & Measuring-Gap Projection

```
Layer: 5 (cross-ref L2 Method 2.8, L4 Methods 4.20–4.24, L6 Method 6.6, L8 Method 8.9)
Method name: Trend-Definition Structural Stops, Opposing-AVWAP Level-of-Interest Map & Measuring-Gap Guideline
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 4 (pdf p. 70), Part II Ch. 2 (pdf p. 112), Part II Ch. 3 ("Key Levels and Price Targets", Charts 3.16–3.17, pdf pp. 150–152), Part II Ch. 5 (pdf pp. 191, 203), Part II Ch. 7 (pdf pp. 233–235), Part II Ch. 9 ("Continuation Gaps", Charts 9.10–9.11, pdf pp. 280, 283–284)
What it claims to identify or do: Anchors initial stops strictly to the price coordinate that invalidates the trend (rejecting arbitrary percentage stops) and estimates upside/downside reward room via opposing prior-extreme AVWAPs and measuring-gap symmetry to evaluate pre-trade R:R.
Exact rule:
  1. STRUCTURAL INITIAL STOP PLACEMENT (Part II Ch. 5 pdf p. 191; Ch. 7 pdf pp. 233–235):
     - EXPLICIT REJECTION: Do NOT use arbitrary fixed-percentage stops (author specifically cites fixed "3% or 5%" stops as inferior to trend-structure stops, pdf p. 233).
     - LONG INITIAL STOP: strictly BELOW "the most recent and relevant higher-low" (pullback low / morning low / pinch low / gap low).
     - SHORT INITIAL STOP: strictly ABOVE "the most recent and relevant lower-high" (rally peak / morning high / pinch high).
     - OBVIOUS-LEVEL STOP-HUNT WARNING (Part II Ch. 2, pdf p. 112): The more obvious a horizontal/AVWAP level is, the more likely stop-runs briefly pierce it -> avoid placing stops right AT the obvious line; give breathing room outside the consolidation/pivot extreme.
     - Exact tick/ATR buffer beyond the pivot extreme: not specified numerically. [Suggestion: buffer = 0.10 * ATR_20 to 0.15 * ATR_20 (or 1–2 ticks on ES) beyond the pivot extreme.]
  2. PRE-TRADE REWARD ROOM ESTIMATION (TWO NON-RIGID GUIDELINES):
     - Guideline A — Opposing Prior-Extreme AVWAP (Part I Ch. 4 pdf p. 70; Part II Ch. 3 Charts 3.16–3.17 pdf pp. 150–152):
       * Measure distance from entry to the nearest overhead AVWAP anchored from a prior major swing high (for longs) or underlying AVWAP anchored from a prior major swing low (for shorts).
       * Use this room purely to check whether potential reward justifies initial stop risk before entering (and to tighten stops if reached, NOT as a hard full-exit limit).
     - Guideline B — Continuation ("Measuring") Gap Projection (Part II Ch. 9, Charts 9.10–9.11, pdf pp. 280, 283–284):
       * Given an earlier Breakaway Gap at price G_1 and a mid-trend Continuation Gap at price G_2:
         - Minimum Bullish Guideline Target: Target_up = G_2 + (G_2 - G_1)   [Example p. 283: G_1 = $160, G_2 = $210 -> Target = $260]
         - Minimum Bearish Guideline Target: Target_dn = G_2 - (G_1 - G_2) [Example p. 284: G_1 = $1200, G_2 = $910 -> Target = $620]
       * Treated strictly as an approximate objective; continue trailing structural stops past it (Method 8.9).
  3. MINIMUM PRE-TRADE R:R THRESHOLD:
     - Author repeatedly stresses verifying sufficient risk/reward ratio before entering (pdf pp. 79, 107, 189, 358, 362), but exact numeric minimum R:R ratio is NOT specified. [Suggestion: require Reward_to_Opposing_AVWAP / Initial_Risk >= 2.0 (test 1.5 vs 2.0 vs 2.5 on 2022–2023).]
Timeframes it applies to: All timeframes (1m intraday through daily/weekly).
Inputs needed: Entry price, most recent relevant swing HL/LH, opposing prior-extreme AVWAPs, Breakaway/Continuation gap prices (when present), ATR.
Parameters the author leaves open: Exact stop buffer ticks/ATR outside pivot extreme, exact minimum pre-trade R:R cutoff, and instrument selection rules (author focuses on shares/ETFs/futures; does NOT specify option strike/spread structures).
How the author says to confirm it: Determine stop location BEFORE entry ("the number one consideration when you make a purchase is where your stop will go", pdf p. 234) and size shares inversely to stop distance (Method 6.6).
Author's claimed result, if any: Measuring-gap examples hit/exceeded minimum projections ($260 target exceeded to $365, Chart 9.10; $620 target exceeded to $430, Chart 9.11) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES trades, compare (a) Shannon's HL/LH structural stop vs Book #1 Method 8.1 prior-bar fixed-% stop on premature stop-out rate and net R; and (b) test whether filtering out entries whose distance to the nearest opposing prior-swing AVWAP is < 1.5R improves win rate and Sharpe.
Conflicts:
  - Directly rejects Book #1 Method 8.1 fixed-percentage stops (`S(1 - delta)`), aligning instead with Book #2 Method 5.5 (natural-barrier stops) and Book #3 Method 5.6 (danger-point stops).
  - Unlike Book #3 Method 5.6 (P&F horizontal congestion counts), Shannon uses vertical gap symmetry and opposing prior-extreme AVWAPs for reward estimation.
```


---

### Method 5.9 — Volatility Option Structuring (Vega-Matched Straddle vs Strangle, Butterfly vs Condor, Anti-Broken-Wing Symmetric Tail Rule, Calendar Spreads & Front-Month Expiry Rule)

```
Layer: 5 (cross-ref L3 Method 3.39, L4 Methods 4.30–4.33, L5 Method 5.4 & 5.10, L8 Method 8.14)
Method name: Volatility Position Structure Selection & Front-Month Expiry Optimization
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 6 ("Volatility Positions", pdf pp. 106–125, 132–134 / ebook pp. 105–124, 131–133, Tables 6.1–6.15)
What it claims to identify or do: Quantifies the true skewness, kurtosis, vol-shock, and leg-friction trade-offs across vega-matched volatility option structures so traders avoid the "high win-rate strangle/condor illusion" and concentrate short-vol exposure in front-month expirations while buying back-month or symmetric protection.
Exact rule:
  1. VEGA-MATCHED COMPARISON — SHORT STRADDLE vs SHORT STRANGLE (Ch. 6, Tables 6.1–6.6, pdf pp. 107–115 / ebook pp. 106–114):
     - Always match structures on equal initial Vega (e.g., $1,000 vega), NOT equal contract count.
     - Structural Trade-off: Selling a vega-matched strangle (e.g., 20-delta) requires MORE contracts than an ATM straddle, raising win rate (78% vs 57%) and median profit — creating an ILLUSION of superior edge — while drastically worsening negative skew (-4.80 vs -1.83), excess kurtosis (24.2 vs 6.41), worst-case loss (-$27.7k vs -$15.3k under fair pricing), and volatility-shock blowup (realized vol 70% vs 30% IV: -$197.5k vs -$94.1k!).
     - Rule: Prefer ATM STRADDLES over OTM strangles when selling volatility on equal vega unless explicit OTM skew pricing compensates (Method 5.10) AND wings are capped.
  2. BUTTERFLY vs CONDOR (DEFINED-RISK VOLATILITY CAPS; Ch. 6, Tables 6.7–6.12, pdf pp. 115–120 / ebook pp. 114–119):
     - Adding long wings converts straddles -> butterflies and strangles -> condors, truncating catastrophic tails, BUT imposes two costs: (a) extra bid-ask friction across 4 legs (and expensive high-IV OTM put wings), and (b) high frequency of hitting maximum loss (26%–30% of trades in simulations).
     - Condors exhibit the same higher-win-rate / sharper-cliff trade-off relative to butterflies.
  3. ANTI-BROKEN-WING SYMMETRIC TAIL RULE (Ch. 6, Table 6.13, pdf p. 122 / ebook p. 121):
     - Do NOT hedge only the downside put wing ("broken-wing butterfly/condor") on the myth that equities only crash down.
     - Empirical Evidence (1990–2018 S&P 500 daily returns, Table 6.13): Right tail and left tail are virtually symmetric (99th pct +3.87% vs 1st pct -3.84%; max +11.58% vs min -9.03%; short-covering melt-ups are just as violent as crashes).
     - Rule: When hedging extreme moves on short-vol structures, hedge BOTH tails symmetrically!
  4. CALENDAR SPREAD VOLATILITY STRUCTURING (Ch. 6, Tables 6.14–6.15, pdf pp. 123–125 / ebook pp. 122–124):
     - Selling front-month straddle + buying second-month straddle slashes P&L variance (SD $210 vs $597) and eliminates negative skew (skew 0.0 vs -1.4) compared to naked front-month straddles.
     - Critical Exposure Caveat: A 1:1 calendar spread is net **LONG VEGA** — if overall implied volatility drops sharply across the curve, the back-month long loses more than the front-month short gains.
     - Rule: Deploy calendar spreads when front-month variance premium is large AND overall IV level is relatively low (or vega-weight / vol-beta weight the back-month ratio to neutralize net vega).
  5. EXPIRATION CHOICE — SELL SHORT-DATED, BUY BACK-MONTH PROTECTION (Ch. 6, pdf pp. 133–135 / ebook pp. 132–134, citing Israelov & Tummala 2017; Tosi & Ziegler 2017):
     - Annualized variance risk premium is heavily concentrated in short-dated options and the final days before expiration (compensating sellers for acute gamma/convexity risk), whereas back-month options carry very little variance premium.
     - Rule: Sell front-month / short-dated expirations to harvest VRP (subject to the Overnight vs Intraday rule, Method 4.30), and buy back-month expirations when purchasing long-vega protection.
Timeframes it applies to: 1DTE through 30–60 DTE SPY/SPX option positions.
Inputs needed: SPY/SPX option chain across strikes and expirations, BSM Vega/Delta per contract, ensemble RV_hat (Method 3.38), VIX term structure.
Parameters the author leaves open: Exact butterfly/condor wing delta or width; exact vega-weighting ratio for calendar spreads; exact DTE threshold separating "short-dated" from "back-month". [Suggestion: compare vega-matched 1DTE/5DTE SPY ATM iron butterflies (symmetric 10-delta wings) vs 20-delta iron condors vs 1DTE/7DTE calendar spreads on 2022 and 2023 separately.]
How the author says to confirm it: Always run terminal P&L Monte Carlo simulations (including vol-shock stress scenarios where RV = 2x IV) across candidate structures normalized to identical initial vega before selecting one.
Author's claimed result, if any: 10,000-path GBM simulations (Tables 6.1–6.15) show vega-matched strangles suffer ~2x larger worst-case and vol-shock losses than straddles despite 78% vs 57% win rates; calendar spreads eliminate negative skew (0.0 vs -1.4) and cut SD ~65% (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/SPX options, run identical short-vol signals (Methods 4.30–4.32) using (a) ATM Iron Fly, (b) 20-delta Iron Condor, (c) Broken-Wing Put-Only Hedged Strangle, and (d) Front/Back Calendar Spread, normalized to identical initial vega; compare net Sharpe, skewness, kurtosis, and max drawdown.
Conflicts:
  - Directly challenges Book #1 Method 5.4's equal-contract presentation of strangles/condors without vega normalization and warns against one-sided broken-wing hedges.
```

---

### Method 5.10 — Optimal Short Strike Selection (Max Dollar Skew Premium), Optimal Catastrophe Wing & Brenner–Subrahmanyam Rolling-Hedge Criterion

```
Layer: 5 (cross-ref L3 Method 3.39, L4 Method 4.33, L5 Method 5.9 & 5.12)
Method name: Max-Dollar-Skew-Premium Short Strike, Cheapest Max-Loss-Capping Wing & Rolling-Hedge Formula
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 6 ("Strike Selection" & "Hedging Strike Selection", pdf pp. 126–132 / ebook pp. 125–131, Tables 6.18–6.22, Eqs. 6.2–6.4)
What it claims to identify or do: Replaces naive "sell the highest-IV far-OTM strike" heuristics with an exact dollar-edge strike optimization formula, selects the cheapest tail-capping long wing, and proves mathematically when rolling short-dated hedges beats buying one longer-dated hedge.
Exact rule:
  1. OPTIMAL SHORT STRIKE — MAXIMIZE DOLLAR SKEW PREMIUM (Ch. 6, Tables 6.18–6.21, pdf pp. 126–130 / ebook pp. 125–129):
     - Anti-Pattern: NEVER pick the short strike simply by highest Implied Volatility (far-OTM teeny puts have huge IV ratios, e.g., SPY 210 put at 35% IV vs ATM 13%, but tiny per-contract vega — matching $1,000 vega requires hundreds of contracts, producing -$1.46M tail blowup vs -$290k on higher strikes!).
     - Computable Selection Rule: For every candidate OTM strike K in the chain:
       (a) Compute theoretical BSM option value priced at the current ATM implied volatility: V_ATM(K) = BSM(S, K, T, r, q, IV_ATM).
       (b) Compute Dollar Skew Premium per contract:
           SkewPrem_$(K) = Market_Price(K) - V_ATM(K)
       (c) Select K* = argmax_K SkewPrem_$(K) (subject to liquidity and delta bounds).
       * Author's SPY example (Table 6.20): With SPY near 270–280, the 260 put yielded $3.76 dollar skew premium vs $1.65 on the far-OTM 210 put — capturing >2x the dollar skew edge while cutting worst-case crash loss ~5x!
  2. OPTIMAL HEDGING WING STRIKE (Ch. 6, Table 6.22, pdf pp. 130–131 / ebook pp. 129–130):
     - Given short strike K_short (premium Prem_short) and a hard maximum allowable dollar loss per contract MaxLoss_cap:
       * For a put spread (K_long < K_short):
         MaxLoss(K_long) = (K_short - K_long) * 100 - (Prem_short - Prem_long(K_long)) * 100
       * For a call spread (K_long > K_short):
         MaxLoss(K_long) = (K_long - K_short) * 100 - (Prem_short - Prem_long(K_long)) * 100
     - Rule: Choose the CHEAPEST long wing K_long (lowest Prem_long) that satisfies MaxLoss(K_long) <= MaxLoss_cap.
  3. ROLLING SHORT-DATED HEDGES vs SINGLE LONGER-DATED HEDGE (Ch. 6, Eqs. 6.2–6.4, pdf p. 132 / ebook p. 131, citing Brenner & Subrahmanyam 1988):
     - Using the Brenner–Subrahmanyam ATM approximation P ≈ 0.4 * S * sigma * sqrt(T) (Eq. 6.2):
       * Buying two consecutive T/2 hedges at flat vol sigma costs 2 * 0.4 * S * sigma * sqrt(T/2) = P * (2 / sqrt(2)) = 1.414 * P > P (Eq. 6.3) — PLUS double transaction costs!
     - Exact Rolling-Hedge Break-Even Condition (Eq. 6.4): Rolling two consecutive T/2 hedges with implied volatilities sigma_1 and sigma_2 beats one single T-maturity hedge with implied volatility sigma IF AND ONLY IF:
       (sigma_1 + sigma_2) / sqrt(2) < sigma    (Eq. 6.4)
       (Ignoring extra transaction costs; in practice require strict margin below sigma — i.e., a very steep contango term structure.) Otherwise, ALWAYS buy the single longer-dated hedge!
Timeframes it applies to: All option maturities (1DTE to LEAPs) on SPY / SPX / ES options.
Inputs needed: Full option chain (bid/ask mid prices and IV by strike and expiration), ATM IV, risk-free rate r, dividend yield q, BSM pricer, user MaxLoss_cap.
Parameters the author leaves open: Exact MaxLoss_cap per spread (set by Layer 6 risk budget) and exact minimum transaction-cost margin for Eq. 6.4. [Suggestion: add 1–2 vol pts of round-trip spread drag to the LHS of Eq. 6.4 before preferring a rolled short-dated hedge.]
How the author says to confirm it: Compute SkewPrem_$(K) across the entire put/call wing before selecting short strikes; verify vega-normalized crash P&L slide across -10%, -20%, -30% underlying shocks.
Author's claimed result, if any: SPY short-put simulation (Tables 6.18–6.21) shows maximizing Dollar Skew Premium (260 put) cut worst-case crash loss ~5x vs selling the highest-IV far-OTM 210 put at identical vega (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/SPX put credit spreads / iron condors, compare short strikes chosen by (a) fixed 10-delta / 20-delta, (b) highest IV, and (c) argmax_K [Market_Price(K) - BSM(K, IV_ATM)] on net Sharpe, tail loss, and return on margin.
Conflicts:
  - Directly overturns retail "sell the highest-IV 5–10 delta options" lore; reinforces Method 4.33 and Method 5.9.
```

---

### Method 5.11 — Subjective Option Pricing (Generalized BSM Physical-Drift Model), Real-World Profit Quantiles & Pézier Generalized Sharpe Ratio (`GSR`) Strike Selector

```
Layer: 5 (cross-ref L3 Method 3.38 & 3.40, L5 Method 5.12, L9 Method 9.5)
Method name: Subjective Physical-Drift Option Valuation, Real-World Payoff Quantiles & Pézier GSR Strike Selector
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 7 ("Directional Option Trading — Subjective Option Pricing & Strike Choice", pdf pp. 136–147 / ebook pp. 135–146, Eqs. 7.1–7.16, Tables 7.1–7.3, citing Boness 1964; Hodges 1998; Pézier 2004; Maillard 2018) & Appendix 1 ("Traders' Adjustments to the BSM Assumptions", pdf pp. 211–221 / ebook pp. 210–220)
What it claims to identify or do: Evaluates directional option strikes in the physical (real-world) measure incorporating expected underlying drift mu and forecast volatility sigma_realized, and ranks heavily skewed option payoff distributions using Pézier's moment-adjusted Generalized Sharpe Ratio (GSR) rather than naive BSM risk-neutral deltas or standard Sharpe.
Exact rule:
  1. SUBJECTIVE PHYSICAL-DRIFT CALL VALUATION (Ch. 7, Eqs. 7.1–7.8, pdf pp. 138–140 / ebook pp. 137–139):
     - Given spot S, strike X, horizon T (years), risk-free rate r, subjective annualized physical drift mu, and forecast realized volatility sigma_real:
       * Corrected Present-Value Physical Expectation (fixing printed r > 0 erratum below):
         C_subj = exp(-r * T) * E_p[max(S_T - X, 0)]
                = S * exp((mu - r) * T) * N(d_3) - X * exp(-r * T) * N(d_4)
         where:
           d_3 = [ln(S / X) + (mu + 0.5 * sigma_real^2) * T] / (sigma_real * sqrt(T))
           d_4 = d_3 - sigma_real * sqrt(T) = [ln(S / X) + (mu - 0.5 * sigma_real^2) * T] / (sigma_real * sqrt(T))
         (Put analog: P_subj = X * exp(-r * T) * N(-d_4) - S * exp((mu - r) * T) * N(-d_3).)
       * VERIFIED PRINT ERRATA (visually verified pdf pp. 138–142):
         (a) Sinclair's printed Eq. 7.5 writes S*exp(mu*T)*N(d_3) - exp(-r*T)*X*N(d_4) and Eqs. 7.6–7.7 put (r + mu +/- sigma^2/2)*T inside d_3/d_4 (substituting q = -mu into generalized BSM, which double-counts r if mu is total expected return and drops exp(-r*T) on the S term; at r = 0 in Table 7.1 both match identically, but at r = 4–5% in 2022–2023 use the exact discounted physical expectation above!).
         (b) Printed Eqs. 7.3, 7.4, 7.11 misplace parentheses around T as (mu +/- (sigma^2/2)*T) instead of (mu +/- sigma^2/2)*T.
         (c) Printed Table 7.1 K=80 BSM value has typo 22.53 (exact BSM = 23.53; diff 32.53 - 23.53 = 8.99 = 38%).
     - Drift Sensitivity Greek (Eq. 7.8, at r = 0): dC_subj / d(mu) = T * S * exp((mu - r) * T) * N(d_3).
  2. REAL-WORLD SUMMARY STATISTICS FOR A LONG CALL BOUGHT AT MARKET PRICE `Cost` (Ch. 7, Eqs. 7.9–7.15, pdf pp. 140–142 / ebook pp. 139–141):
     - Expected Dollar Profit = C_subj - Cost    (Eq. 7.9)
     - True Real-World Probability of Expiring ITM = N(d_4)    (Eq. 7.10)  [NEVER use risk-neutral N(d_2)! Example p. 140: 1-yr 110 call has 32% risk-neutral vs 45% true ITM prob at mu = 10%.]
     - True Probability of Profit at Expiry = N(d_5), where:
       d_5 = [ln(S / (X + Cost)) + (mu - 0.5 * sigma_real^2) * T] / (sigma_real * sqrt(T))    (Eq. 7.11 corrected for total drift mu)
     - Terminal Underlying Quantile p (for lognormal arithmetic drift mu, log-drift is mu_log = mu - 0.5*sigma_real^2; Sinclair writes Eqs. 7.12–7.15 using log-drift mu directly):
       S_T(p) = S_0 * exp(mu_log * T + sigma_real * sqrt(T) * N^{-1}(p))    (Eq. 7.14)
       Profit(p) = max(S_T(p) - X, 0) - Cost    (Eq. 7.15; median at p = 0.50 -> N^{-1}(0.50) = 0, Eq. 7.13)
  3. PÉZIER GENERALIZED SHARPE RATIO (`GSR`) FOR SKEWED STRIKE RANKING (Ch. 7, Eq. 7.16, pdf p. 145 / ebook p. 144, citing Pézier 2004; Maillard 2018):
     - Standard Sharpe penalizes beneficial positive skewness (Hodges 1998 paradox, p. 143–144). Compute Pézier GSR across candidate strikes:
       GSR = SR * [1 + (lambda_3 / 6) * SR - ((lambda_4 - 3) / 24) * SR^2]    (Eq. 7.16)
       where SR = standard Sharpe ratio of option returns, lambda_3 = standardized skewness, lambda_4 = raw Pearson kurtosis (normal = 3, so lambda_4 - 3 = excess kurtosis).
     - Properties: Positive skewness raises GSR; negative skewness lowers GSR; excess kurtosis lowers GSR; reduces to SR for normal returns.
  4. VARIANCE-PREMIUM DRAG RULE ON DIRECTIONAL OPTIONS (Ch. 7, Table 7.3, pdf p. 146 / ebook p. 145):
     - Even with a valid +10% directional edge, overpaying 8 vol pts of IV (IV = 30% vs RV = 22%) turns ATM and ALL OTM calls (K >= 100) into NEGATIVE expected dollar profit and NEGATIVE GSR (-0.04 to -0.21), leaving ONLY deep-ITM calls (80–90 strikes, higher delta, less vega/time-value drag) profitable!
     - Rule: When IV >> RV_hat, NEVER buy OTM/ATM directional options — use deep-ITM options, vertical spreads, short puts, or underlying shares/futures (MES) instead.
  5. PRACTICAL BSM IMPLEMENTATION RULE (Appendix 1, pdf pp. 211–221 / ebook pp. 210–220):
     - Do NOT replace BSM with complex stochastic-rate or Heston/stochastic-vol pricing models — empirical literature (Bakshi et al. 1997/2000; Kim 2002; Hull & White 2017) proves periodically-updated per-strike BSM with discrete/continuous dividend and borrow-rate carry adjustments (S_adj = S - PV(D) or S*exp(-q*T), short-borrow rate r - lambda_borrow, Eqs. A1.1–A1.2) matches or beats complex stochastic-vol models in hedging error while remaining fast and transparent.
Timeframes it applies to: Any directional option trade horizon T (intraday 0DTE/1DTE through multi-month; note author warns at very short T, volatility overwhelms small drift unless directional edge mu is large!).
Inputs needed: Spot S, candidate strikes X, market option Ask/Bid `Cost`, T, risk-free rate r, dividend yield q, forecast directional drift mu (from Layer 4 setup expectancy), forecast realized vol sigma_real (Method 3.38).
Parameters the author leaves open: Trader utility choice among maximizing Expected Dollar Profit, % Return, Median Return, Probability of Profit, or GSR (author stresses no single "best" strike exists across all utilities); exact drift estimator mu. [Suggestion: map Layer 4 setup OOS expected underlying return over trade horizon T into mu and rank candidate SPY/SPX strikes by Pézier GSR subject to Expected Dollar Profit > 0 after IV-vs-RV_hat drag!]
How the author says to confirm it: Always evaluate Table 7.3 stress sensitivity (plugging IV_market vs RV_hat) before buying directional options — confirm Expected Profit and GSR stay positive when accounting for the typical variance premium.
Author's claimed result, if any: Table 7.2–7.3 simulations demonstrate that an 8-vol-pt VRP (30% IV vs 22% RV) flips 3-month ATM/OTM long calls from +23.8%..+41.3% expected return to -2.6%..-53.1% negative expected return despite a +10% stock rally (author's claim, unverified).
How it could be measured:
  - For every Layer 4 directional SPY signal in 2022 and 2023 separately, compare execution via (a) MES/SPY linear underlying, (b) 80-delta deep-ITM option, (c) ATM option, (d) 25-delta OTM option, and (e) strike maximizing Pézier GSR under causal IV vs RV_hat; measure net Sharpe, GSR, and max drawdown.
Conflicts:
  - Directly challenges naive retail OTM option buying on directional breakouts (and nuances Book #1 Method 5.1) by proving VRP drag wipes out OTM call/put buyers unless IV <= RV_hat or directional drift is huge.
```

---

### Method 5.12 — Directional Option Structure Selection Matrix (Long Call, Call Spread, Short Put / Covered Call Decomposition, Short Put Spread, Hedged Risk Reversal & Ratio Spreads)

```
Layer: 5 (cross-ref L3 Method 3.39, L4 Method 4.33, L5 Methods 5.1–5.2 & 5.11)
Method name: Directional Option Structure Selector & Covered-Call / Risk-Reversal / Ratio-Spread Playbook
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 8 ("Directional Option Strategy Selection", pdf pp. 148–169 / ebook pp. 147–168, Tables 8.1–8.14, Figs. 8.1–8.10, Eq. 8.1)
What it claims to identify or do: Selects among six core directional option structures (Long Call, Call Spread, Short Put / Covered Call, Short Put Spread, Downside-Hedged Risk Reversal, and Long 2×1 Ratio Catastrophe Hedge) based primarily on whether Variance & Skew Premia are high or low, and secondarily on desired skewness/win-rate/tail profile.
Exact rule:
  1. PRIMARY DECISION GATE — VARIANCE & SKEW PREMIA FIRST (Ch. 8 Conclusion, pdf pp. 168–169 / ebook pp. 167–168):
     - Determine whether VRP = IV - RV_hat is LOW/NEGATIVE (favor net LONG option structures: Long Call, Long Call Spread) or HIGH/POSITIVE (favor net SHORT option / skew-harvesting structures: Covered Call, Short Put, Short Put Spread, Downside-Hedged Risk Reversal).
  2. STRUCTURE-BY-STRUCTURE QUANTITATIVE SELECTION RULES (Ch. 8, Tables 8.1–8.14; bullish templates — mirror symmetrically for bearish views, accounting for put-vs-call skew asymmetry!):
     - (A) LONG CALL (ATM/ITM, Table 8.2): Highest correlation between directional accuracy and positive skew (+1.66 skew vs stock +1.12); behaves like long stock + non-whipsaw stop at strike (cannot be stopped out early on temporary dips before recovery). Use ONLY when IV is cheap relative to RV_hat (Method 5.11).
     - (B) LONG CALL SPREAD (e.g., Long ATM / Short 20-delta Call, Table 8.3): Mitigates VRP drag and cuts initial outlay while acting as built-in stop + profit target (eliminates positive skew -> 0.01 skew, kurtosis -1.76). Best when directional target is bounded or to prevent premature profit-taking. Caveat on indices: short OTM call sells at a discount to ATM IV (~0.77x ATM IV on SPX).
     - (C) COVERED CALL / SHORT PUT (Tables 8.4–8.6, Fig. 8.7): Synthetically identical at same strike; combines TWO positive factors — equity drift (delta * mu_stock) + volatility harvesting (VRP).
       * Strike Decomposition Rule (Fig. 8.7, pdf pp. 157–158):
         - More confident in VRP than directional drift -> sell strikes JUST ABOVE ATM (where vega and VRP harvest peak).
         - More confident in equity drift than VRP -> sell FURTHER OTM (e.g., 30-delta, as in CBOE BXMD).
         - If VRP <= 0 -> DO NOT write covered calls (earns only delta * stock return with capped upside).
     - (D) SHORT PUT SPREAD (Short ATM / Long 20-delta Put, Tables 8.7–8.8): Most conservative bullish structure (76%–78% win rate, capped downside), BUT index put skew creates a heavy drag (long 20-delta put costs ~1.36x ATM IV, cutting average profit nearly in half from $422 to $216 in Table 8.8!).
     - (E) DOWNSIDE-HEDGED 20-DELTA RISK REVERSAL (AUTHOR'S FAVORITE BULLISH STRUCTURE; Tables 8.9–8.10, pdf pp. 161–164 / ebook pp. 160–163):
       * Structure: SHORT 20-delta put (sold at ~1.36x ATM IV on SPX) + LONG 20-delta call (bought at ~0.77x ATM IV on SPX) + LONG 5-delta "teeny" put (paid out of the skew credit, capping catastrophic downside!).
       * Profile (Table 8.10): Entered at net credit even after buying the 5-delta protective put; retains high positive skew (+2.69), unlimited upside, capped downside, and harvests the index skewness premium!
       * Anti-Pattern Warning ("Skew Flattening Myth", Eq. 8.1, Table 8.11, pdf pp. 164–165): Profit from skew change = Vega_call*(sigma_call,new - sigma_call,old) + Vega_put*(sigma_put,old - sigma_put,new) is dwarfed by daily delta/gamma P&L noise ($18–$52 skew profit vs $55/day random underlying noise) — NEVER trade risk reversals purely to bet on skew-slope mean reversion!
     - (F) RATIO SPREADS — BAN SHORT 1×2, ALLOW LONG 2×1 CATASTROPHE HEDGE (Tables 8.12–8.14, pdf pp. 165–168 / ebook pp. 164–167):
       * BAN: Long 1 ATM / Short 2 OTM ratio spreads ("financing" a long option by selling 2 OTM options takes on unlimited risk, negative skew -1.10, -$15.2k min loss, and requires predicting BOTH direction AND volatility simultaneously).
       * ALLOW (Catastrophe Tail Hedge): Short 1 OTM put + Long 2 further-OTM puts (e.g., SPY -11% / -14% 1×2 put backspread, Tables 8.13–8.14) — for identical net debit ($0.04) vs a single deeper put, delivers superior P&L in severe crashes (-20% to -30% SPY drops: $2,560–$5,300 vs $2,070–$4,650), with manageable slow-decline rebalancing risk.
Timeframes it applies to: Multi-day to multi-month directional option expressions on SPY/SPX (and adaptable to 1DTE–14DTE swing signals).
Inputs needed: Directional signal + expected return horizon (Layer 4), ATM IV, 20-delta put/call IVs, 5-delta put IV, ensemble RV_hat (Method 3.38).
Parameters the author leaves open: Exact numeric VRP cutoff switching from Long Call/Call Spread to Short Put Spread/Hedged Risk Reversal; exact delta choices (20d/5d vs 25d/10d) on short DTEs. [Suggestion: when VRP <= 0 use Long Call (or MES); when VRP > 0 and bullish use Downside-Hedged 20d/5d Risk Reversal or Short Put Spread; when bearish and VRP > 0 use Long Put Spread (selling expensive OTM put skew, Method 4.35).]
How the author says to confirm it: Run 10,000-path terminal P&L simulations incorporating ACTUAL current market skew ratios (not flat IV) and stress-test crash slides (-10%, -20%, -30% with postulated crash IVs like 30%/80%/120%, Tables 8.13–8.14) rather than linear regression extrapolations.
Author's claimed result, if any: 10,000-path simulations (Tables 8.1–8.14) show the 20-delta Risk Reversal with real SPX skew achieves +$1,430 avg profit, +2.69 skew, and 91% win rate (Table 8.10), while short-put-spread skew drag cuts average profit from $422 to $216 (Table 8.8) (author's claim, unverified).
How it could be measured:
  - Map Layer 4 bullish/bearish multi-day SPY signals in 2022 and 2023 separately across all 6 structures using real historical SPY/SPX bid-ask quotes and skew; compare net Sharpe, Pézier GSR, max drawdown, and tail loss.
Conflicts:
  - Directly upgrades Book #1 Method 5.1 (Vertical Spreads) & Method 5.2 (Uncapped Risk Reversal) by (a) adding the mandatory 5-delta downside tail wing to the Risk Reversal, (b) exposing the SPX put-skew drag on Short Put Spreads, and (c) explicitly banning Short 1×2 ratio spreads.
```
