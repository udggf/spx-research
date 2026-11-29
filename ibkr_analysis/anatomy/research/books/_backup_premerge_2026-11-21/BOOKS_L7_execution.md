# Layer 7: Execution — Order Types, Timing & Adverse Selection (Book Extractions)

**Scope:** Computable rules for choosing passive limit vs aggressive market/marketable-limit orders, managing adverse selection, and avoiding slippage traps.

---

### Method 7.1 — Signal-Modulated Passive Limit vs Aggressive Market Order Rule

```
Layer: 7 (cross-ref L3 short- vs long-horizon momentum)
Method name: Adverse-Selection-Aware Passive vs Aggressive Order Selection
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.19 ("Strategy: Market-Making"), p. 63 (Eq. 3.94 & fn. 31–32)
What it claims to identify or do: Decides whether to enter with a passive limit order (at the bid/ask to save half the spread) or an aggressive marketable order (crossing the spread) based on short-horizon vs longer-horizon signal alignment and adverse selection risk.
Exact rule:
  1. Baseline cost warning (p. 63): Placing passive limit orders blindly ("buy at bid, sell at ask") suffers adverse selection — fills happen disproportionately when informed ("toxic") flow trades THROUGH your level, while winning moves run away unfilled.
  2. Two-horizon execution rule (p. 63):
     - Let S_long = longer-horizon intraday signal (higher expected cents-per-share, fn. 31) and S_short = short-horizon signal (e.g., 1m–5m).
     - Case A (S_long active, S_short neutral or mildly opposing): Place a PASSIVE limit order (buy at bid / sell at ask) to save the bid-ask spread; even if short-term flow trades slightly through it, the longer-horizon edge absorbs minor adverse selection.
     - Case B (S_long strong AND S_short strongly aligned in the SAME direction): Passive limit orders will likely NOT get filled as price runs away — switch to an AGGRESSIVE marketable order (cross the spread) to guarantee participation.
  3. Numeric thresholds for "strong" S_long / S_short: not specified by book. [Suggestion: use passive limit at bid/ask (or midpoint for SPX options) with a 1–2 minute cancel-replace timeout when |S_short| < 1.0 sigma; cross the spread aggressively when |S_short| >= 1.5 sigma in the same direction as S_long.]
Timeframes it applies to: Intraday execution (tick / 1m bars).
Inputs needed: Live bid/ask quotes (Layer 0 SPY quotes Nov 2025–Jul 2026), short-horizon (1m/5m) and longer-horizon (15m/1h) signals.
Parameters the author leaves open: Exact thresholds separating passive vs aggressive mode, cancel/timeout duration, queue-position assumptions.
How the author says to confirm it: Explicitly warns that passive fills without queue priority (#1 in queue) suffer non-fill bias on winners and 100% fill rate on losers; must measure BOTH fill rate and post-fill adverse selection.
Author's claimed result, if any: Qualitative microstructure principle; cites HFT/adverse-selection literature (fn. 32).
How it could be measured:
  - On the Nov 2025 – Jul 2026 real bid/ask quote dataset (once Layer 4/5 trades exist), simulate the exact same trade signals with: (a) market orders (crossing full spread), (b) passive limit at bid/ask (filled only if subsequent price trades strictly through the limit), and (c) signal-modulated hybrid. Compare net P&L, fill rate, and adverse selection cost.
Conflicts: None.
```

---

### Method 7.2 — Marketable Fill-or-Kill (FOK) Limit Orders for Slippage Control

```
Layer: 7 (cross-ref L4 Method 4.7)
Method name: Marketable Fill-or-Kill (FOK) Limit Execution
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 6, Section 6.4, p. 125
What it claims to identify or do: Caps worst-case entry slippage on fast-moving or wide-spread instruments by submitting a marketable limit order with an immediate Fill-or-Kill (or IOC) condition rather than an unprotected market order.
Exact rule:
  1. When crossing the spread aggressively, set limit price = current Ask (for buy) or current Bid (for sell) plus at most a max allowed slippage buffer delta_slip (book does not specify delta_slip; [Suggestion: 1 tick on MES, $0.01–$0.02 on SPY, or <= 25% of bid-ask spread on SPX options]).
  2. Attach Fill-or-Kill (FOK) / Immediate-or-Cancel (IOC) time-in-force so the order either fills immediately within the slippage cap or cancels cleanly without resting as stale liquidity.
Timeframes it applies to: Real-time intraday execution.
Inputs needed: Live top-of-book Bid and Ask quotes.
Parameters the author leaves open: Maximum slippage tolerance delta_slip (not specified).
How the author says to confirm it: Book warns that without fast execution and slippage control, ephemeral intraday edges are completely eaten by slippage (pp. 122, 125).
Author's claimed result, if any: None stated numerically.
How it could be measured:
  - Compare realized slippage distribution (especially 95th/99th percentile worst fills during high-vol minutes) of FOK marketable limits vs raw market orders in paper/live logs (Layer 9).
Conflicts: None.
```

---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 7.3 — Alert-Driven Confirmation, Stop-Market vs Stop-Limit Orders, Post-Open Stop Activation & Intraday Liquidity Hygiene

```
Layer: 7 (cross-ref L0 Method 0.1, L5 Method 5.7, L8 Method 8.11)
Method name: Alert-Before-Order Confirmation, Stop-Market vs Stop-Limit Execution, Post-Open Stop Activation & U-Shape Liquidity Awareness
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 3 ("Time Slicing", "Parent and Child Orders", Chart 3.1, pdf pp. 56–60), Part I Ch. 4 ("A Brief Discussion of Stop Losses", pdf p. 74), Part II Ch. 1 ("What About Extended Hours Trading?", pdf pp. 99–100), Part II Ch. 4 ("Month-to-Date", "Risk Management", pdf pp. 174, 182–183)
What it claims to identify or do: Reduces slippage, opening stop-hunting fills, and impulsive FOMO entries through structured order-type selection, post-open stop activation, and alignment with institutional intraday liquidity curves.
Exact rule:
  1. ALERT-BEFORE-ORDER ENTRY DISCIPLINE (Part II Ch. 4, pdf pp. 182–183):
     - Rather than resting blind passive buy-stops ahead of an unconfirmed level, set a trigger ALERT slightly ahead of the Level of Interest; only once the alert fires, inspect short-term price action/confirmation (Option B, Method 5.7) before submitting the entry order.
     - (In automated code: translate as a 2-stage state machine: `ARMED` when price enters alert proximity -> `TRIGGERED` only after short-TF confirmation rule fires.)
  2. STOP-MARKET vs STOP-LIMIT ORDERS (Part I Ch. 4, pdf p. 74):
     - Stop-Market: triggers at stop price P_stop and fills immediately at market (guarantees exit, exposed to slippage in thin books).
     - Stop-Limit: triggers at P_stop and fills only down to P_limit (author's example: "stop 24.35, limit 24.20" — ~0.6% collar — protects against flash-wick slippage, but risks non-execution if price gaps straight past P_limit).
     - Automated rule note: on liquid SPY/MES during RTH, specify max collar width or use Stop-Market for emergency stops and Stop-Limit collars for normal intraday exits.
  3. POST-OPEN STOP ACTIVATION (ANTI-STOP-HUNTING, Part II Ch. 4, pdf p. 174):
     - "It is always best to set your stop-loss orders AFTER the market is open" (do not leave overnight hard stop-market orders exposed to opening-bell 09:30 stop-hunting spikes; if gapped through, activate the 5-minute low/high stop at 09:35 ET, Method 8.11).
  4. EXTENDED-HOURS EXECUTION ASYMMETRY (Part II Ch. 1, pdf pp. 99–100):
     - Focus new entries strictly inside RTH (09:30–16:00 ET) because pre/post-market books are thin and prone to adverse fills.
     - Exception: TAKING PROFITS on an existing holding during large pre-market favorable moves is acceptable/encouraged (pdf p. 99).
  5. INSTITUTIONAL U-SHAPED INTRADAY VOLUME CURVE AWARENESS (Part I Ch. 3, Chart 3.1, pdf pp. 58–60):
     - Institutional VWAP participation algos slice parent orders into child orders (~55 child trades per parent order, citing O'Hara, pdf p. 56) weighted along the intraday U-shaped volume curve — heaviest liquidity in the first hour (09:30–10:30 ET) and final hour (15:00–16:00 ET), thinnest liquidity at midday.
     - Execution implication: midday breakouts/entries face thinner liquidity and higher slippage than open/close windows, and institutional VWAP algos actively participate most heavily in the first and last hours.
Timeframes it applies to: Real-time execution / 1m bars / quote ticks (RTH 09:30–16:00 ET).
Inputs needed: Live bid/ask quotes (SPY/MES/SPX options), RTH session clock, alert/confirmation state machine.
Parameters the author leaves open: Exact Stop-Limit collar width (example given is $0.15 on a $24.35 stock ~ 0.62%), exact alert lead distance ahead of Level of Interest, and passive limit vs marketable limit entry choice (not specified systematically). [Suggestion: for SPY/MES RTH stops, test marketable stop-limit collar of 2–4 ticks vs pure stop-market on the Nov 2025–Jul 2026 SPY quote dataset to measure fill-rate vs slippage tradeoff.]
How the author says to confirm it: Monitor actual execution slippage on opening minutes vs midday vs close, and never rest unmonitored market stops in thin pre-market/opening-print conditions.
Author's claimed result, if any: Cites O'Hara (mean 55 child trades per parent VWAP order) and Citadel Securities (~35% US retail volume); no personal execution backtest (author's claim, unverified).
How it could be measured:
  - Using our Layer 0 SPY bid/ask quotes (Nov 2025–Jul 2026), measure realized spread & slippage across: (a) 09:30–09:35 vs 09:35–10:30 vs 11:30–14:00 vs 15:00–16:00 ET; (b) Stop-Market vs Stop-Limit collars (1–5 bps) on simulated stop triggers; and (c) pre-open vs post-09:35 stop activation on gap opens.
Conflicts:
  - Complements Book #1 Methods 7.1–7.2 (adverse-selection-aware limit/market modulation & FOK marketable limits): Shannon's Stop-Limit example (`$24.35 / $24.20`) is directly analogous to a bounded marketable limit stop, while his post-09:30 stop activation specifically addresses US equity opening-auction microstructure not covered in Books #1–#3.
```

---

## Book #4: *Investing with Volume Analysis* — Buff Pelz Dormeier, CMT (1st Printing, FT Press, 2011)

*(Note: Source is the 353-page FT Press 1st-printing PDF, 305 body pages; `pdf p. = printed p. + 19`. All printed 1st-edition typesetting/equation bugs visually verified and explicitly flagged with safe `[Suggestion]` formulas.)*

---

### Method 7.4 — Post-Decimalization Microstructure: Effective Spread Benchmark, Opening-Auction Liquidity, Depth (`6¢` Deep) & Flash-Crash Market-Order Hazard

```
Layer: 7 (cross-ref L0 Method 0.2, L7 Book #1 Methods 7.1–7.2, L7 Book #5 Method 7.3)
Method name: Post-Decimalization Execution Hygiene (Effective Spread Metric, Opening Liquidity, Quote-Flickering Depth & Market-Order Flash-Crash Risk)
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 3 (pp. 28–29 [pdf pp. 47–48]), Ch. 22 ("Modern Day Volume Issues", "Contrasting Market Ages", Figs. 22.2–22.9, pp. 285–302 [pdf pp. 304–321])
What it claims to identify or do: Quantifies true execution cost via the Rule 605 Effective Spread formula and flags modern electronic-market execution hazards (quote flickering, shrinking average trade size, thin order-book depth beyond NBBO, and market/stop-market cascades during one-sided liquidity vacuums).
Exact rule:
  1. EFFECTIVE BID-ASK SPREAD MEASUREMENT FORMULA (Ch. 22, p. 295, Fig. 22.5):
     - Effective_Spread = 2 * |Actual_Fill_Price - NBBO_Midpoint_at_Order_Receipt|
     - Use this exact metric in live execution logging and quote-replay backtests (SPY Nov 2025–Jul 2026 bid/ask quotes!) rather than assuming quoted half-spread.
  2. OPENING-AUCTION LIQUIDITY NOTE (Ch. 3, pp. 28–29):
     - The opening print is frequently the largest single liquid print of the day, used by institutions to accumulate/distribute blocks with lower market impact (contrast with Shannon's Book #5 warning about opening stop-hunting on stop-market orders!).
  3. ELECTRONIC MICROSTRUCTURE EXECUTION HAZARDS (Ch. 22, pp. 291–301, Figs. 22.2–22.9):
     - Quote Flickering & Stuffing (Figs. 22.2–22.3, pp. 291–292): Cancellation-to-execution ratios tripled post-2003 (up to ~35–40:1) -> displayed top-of-book NBBO size is uncommitted ("microsecond longevity") and can vanish on impact.
     - Deeper Book Depth Benchmark (`6 cents` deep, Fig. 22.7, pp. 297–298): Evaluate real liquidity not just at NBBO, but cumulative shares within 6¢ of NBBO (vastly deeper on S&P 500 large caps/SPY than small caps/Russell 2000).
     - One-Sided Liquidity Vacuum / Flash-Crash Hazard (pp. 300–301): Because HFT market makers have NO affirmative obligation to stabilize one-sided sell-offs (unlike old NYSE specialists), they pull quotes immediately in freefalls -> **unguarded market orders and resting stop-market orders exacerbate extreme adverse fills and ETF NAV decoupling** (May 6, 2010 Flash Crash)!
     - Defensive Execution Implication: Prefer marketable limit orders / collared stop-limit orders (Book #1 Method 7.2 & Book #5 Method 7.3) over unguarded market orders during sudden volatility spikes, and stick to ultra-liquid S&P 500 instruments (SPY / MES / SPX) where 6¢ depth is strongest.
Timeframes it applies to: Real-time execution / quote ticks.
Inputs needed: Live NBBO bid/ask quotes & fills (SPY quote dataset Nov 2025–Jul 2026), effective spread logger.
Parameters the author leaves open: Exact limit-order collar width and quote-cancellation spike threshold to pause execution. [Suggestion: log `Effective_Spread` on every simulated/live fill; block or switch to collared limit orders whenever live SPY bid-ask spread widens > 3x normal median spread.]
How the author says to confirm it: Measure realized Effective Spread against NBBO midpoint over time (Rule 605 standard, p. 295).
Author's claimed result, if any: Cites Rule 605 / Knight Capital / Barclays data showing S&P 500 median spread fell from ~2.5¢ to < 1.5¢ and NYSE effective spread from 7¢ to < 2¢ (2001–2009), while mean NYSE trade size halved from ~800 to < 400 shares and cancel/fill ratio tripled (pp. 291–299).
How it could be measured:
  - On our Layer 0 SPY bid/ask quote dataset (Nov 2025–Jul 2026), compute actual `Effective_Spread` and spread-widening frequency across time-of-day bins and volatility spikes to calibrate realistic execution slippage in Layers 7–8!
Conflicts:
  - Directly reinforces Book #1 Methods 7.1–7.2 (marketable FOK limits / adverse-selection awareness) and Book #5 Method 7.3 (stop-limit collars & post-open stop activation) with concrete post-Reg-NMS market microstructure evidence.
```


---

### Method 7.5 — Option Delta-Hedging Cost Drag vs P&L Dispersion Trade-Off (Retail Over-Hedging Penalty)

```
Layer: 7 (cross-ref L4 Methods 4.30–4.34, L5 Method 5.9, L7 Method 7.6, L8 Method 8.4)
Method name: Option Delta-Hedging Cadence vs Transaction-Cost Drag Calibration
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 1 ("Options", pdf pp. 27–33 / ebook pp. 26–32, Eq. 1.7, Fig. 1.4, Table 1.1) & Appendix 1 (Fig. A1.3, pdf pp. 217–221 / ebook pp. 216–220)
What it claims to identify or do: Quantifies the exact trade-off between delta-hedging frequency (which shrinks terminal P&L dispersion toward Vega * (IV - RV)) and linear underlying transaction costs (which quickly wipe out retail/end-user volatility edge when over-hedged).
Exact rule:
  1. FUNDAMENTAL HEDGED-OPTION EXPECTED P&L IDENTITY (Ch. 1, Eq. 1.7, pdf p. 28 / ebook p. 27):
     - Under continuous frictionless delta hedging of a short-vol position (selling at IV, realizing RV):
       E[P&L_hedged] ≈ Vega * (IV - RV)    (Eq. 1.7)
     - Hedging does NOT increase expected value (it slightly reduces terminal mean in presence of costs); its sole purpose is collapsing P&L variance (Fig. 1.4).
  2. OVER-HEDGING COST DRAG RULE FOR NON-MARKET-MAKERS (Ch. 1, Table 1.1, pdf pp. 31–32 / ebook pp. 30–31):
     - Daily delta hedging incurs linear transaction costs proportional to shares traded * half-spread/commission.
     - Author's Quantitative Benchmark (Table 1.1, 100-share $100 stock, 30% vol, 1-yr ATM call, daily hedging):
       * Costless daily hedging: mean P&L -$6.10, SD $89.94.
       * With $0.10/share hedging cost: mean P&L plunges to -$121.54 (a -$115.44 drag — equivalent to ~2.0 full volatility points of pricing error!).
     - Actionable Rule: End-users / retail / small quant bots who pay non-zero spread/commissions MUST NOT delta-hedge mechanically on tight schedules like market makers. Instead:
       (a) Prefer defined-risk spreads / butterflies / condors / calendars (Method 5.9) that bound delta/gamma without continuous stock/futures rebalancing, OR
       (b) Hedge delta only when net portfolio delta breaches a wide cost-aware band (rather than fixed daily/intraday intervals), and hedge using the most liquid correlated instrument (e.g., MES/ES futures rather than illiquid options; note Fig. A1.3 warns imperfect hedge correlation rho < 1 leaves substantial residual P&L dispersion).
  3. IMPLIED-VOLATILITY DELTA HEDGING RULE (Appendix 1, pdf p. 221 / ebook p. 220, citing Ahmad & Wilmott 2005):
     - When computing BSM delta for hedging, evaluate delta at the CURRENT IMPLIED VOLATILITY (not forecast realized volatility) to minimize day-to-day mark-to-market P&L variance.
Timeframes it applies to: Intraday through multi-week delta-hedged SPY/SPX option books.
Inputs needed: Net position Delta, Gamma, Vega, current per-strike IV, underlying MES/SPY effective half-spread + commissions, realized volatility.
Parameters the author leaves open: Exact delta-rebalancing threshold band (e.g., Zakamouline / Whalley–Wilmott utility band) vs time interval for a given commission tier. [Suggestion: for SPY/SPX options hedged via MES, benchmark unhedged defined-risk wings vs EOD-only hedging vs |Delta_net| > [15, 25, 35] delta-band hedging on 2022–2023 net of realistic MES half-spread + $0.62/side fees.]
How the author says to confirm it: Simulate full-path hedging P&L BOTH gross and net of realistic per-share/per-contract costs (as in Table 1.1) and verify hedging cost drag in vol points stays well below expected VRP (IV - RV_hat).
Author's claimed result, if any: Daily delta hedging at $0.10/share imposes ~2 vol points of drag (-$121.54 vs -$6.10 costless on a $100 stock 1-yr ATM option, Table 1.1) (author's claim, unverified).
How it could be measured:
  - Compare gross vs fee-net Sharpe and P&L dispersion of 2022 and 2023 SPY/SPX short straddles across four hedging regimes: (a) none (defined-risk iron fly), (b) EOD daily MES hedge, (c) hourly MES hedge, and (d) delta-band MES hedge.
Conflicts:
  - Directly qualifies Book #1 Method 8.4 (continuous/periodic Gamma-Delta hedging), proving that naive high-frequency delta hedging destroys net expectancy for non-market-makers paying commissions and spread.
```

---

### Method 7.6 — Active Option & ETF Order-Book Execution (Size-Contingent Effective Spread, 1-Lot Hidden-Spread "Fishing", Directional Timing-Cost Rule & Bid/Ask Valuation)

```
Layer: 7 (cross-ref L4 Method 4.31 & 4.35, L7 Methods 7.1–7.4, L9 Method 9.3)
Method name: Active Option/ETF Order-Book Execution, 1-Lot Fishing Protocol & Timing-Cost Aggression Rule
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Appendix 3 ("Execution", pdf pp. 226–232 / ebook pp. 225–231, Table A3.1)
What it claims to identify or do: Minimizes total implementation shortfall for active option and ETF traders by distinguishing visible vs size-contingent spreads, discovering hidden inside-spread option liquidity via 1-lot "fishing", and matching order aggressiveness to expected short-term price drift so profitable trades are not missed.
Exact rule:
  1. FIVE-COMPONENT TRANSACTION-COST ACCOUNTING (Appendix 3, pdf pp. 226–227 / ebook pp. 225–226):
     - Measure total execution cost against Decision Price (typically mid-quote) across all 5 components:
       (1) Commissions & exchange/regulatory fees (fixed, visible),
       (2) Size-contingent Bid-Ask Spread (variable, partially hidden),
       (3) Timing / Price-Change Cost between decision and fill (negative on entry if signal has real drift; random on exit),
       (4) Temporary + Permanent Market Impact (invisible; splitting orders only mitigates temporary impact, NOT permanent information impact),
       (5) Opportunity Cost of missed fills (invisible — often the LARGEST cost for active strategies!).
  2. SIZE-CONTINGENT EFFECTIVE SPREAD & 1% VOLUME SLICING THRESHOLD (Appendix 3, Table A3.1, pdf pp. 228–230 / ebook pp. 227–229):
     - For an order of size Q on an equity/ETF book (Table A3.1 UVXY example: top-of-book spread is $0.01 for 800 shares, but walking 5,000 shares yields an effective spread of $0.0612):
       * If Q < ~1% of period market volume: complex optimal-slicing / VWAP algorithms add negligible value (and VWAP worsens timing cost for active directional/event trades!).
       * If Q >= ~1% of period market volume: delegate slicing to professional broker execution algos (VWAP/IS).
  3. OPTION HIDDEN-LIQUIDITY "1-LOT FISHING" PROTOCOL (Appendix 3, pdf pp. 229, 232 / ebook pp. 228, 231):
     - Option market makers quote wide displayed spreads for large size (e.g., 9.00 x 9.50 for 100-up) while willing to fill smaller orders tighter inside the spread (e.g., 9.20 x 9.30 for 5-lots).
     - Computable 4-Step Execution Loop (to sell N contracts; mirror symmetrically for buys):
       Step 1: Place a mid-market limit order (or test-probe 1 contract) inside the spread.
       Step 2: If unfilled after timeout tau, "fish" with a **1-lot** limit order and step the offer down tick-by-tick until the 1-lot fills at discovered price P_disc (revealing the market maker's true hidden reservation price).
       Step 3: Offer the remaining (N - 1) contracts at P_disc (or 1 tick better than P_disc).
       Step 4: If unfilled and expected trade profit at the displayed bid still exceeds minimum edge threshold -> CROSS THE SPREAD (hit the bid / lift the offer) rather than missing the trade!
  4. DIRECTIONAL TIMING-COST AGGRESSION RULE (Appendix 3, pdf pp. 231–232 / ebook pp. 230–231):
     - Match passive vs aggressive execution strictly to the expected near-term drift of the instrument you are trading:
       * Trade direction OPPOSES expected short-term drift (e.g., selling VIX futures / straddles into rising pre-FOMC/pre-earnings IV, or buying back short VIX futures into falling post-FOMC IV): BE PASSIVE — post on the offer / bid and let the market come to you.
       * Trade direction ALIGNS WITH expected short-term drift (e.g., buying futures 30m before FOMC expecting a pre-release rally, or buying a momentum breakout): BE AGGRESSIVE — lift the offer / hit the bid immediately so the market does not run away.
  5. ANTI-MISS BID/ASK PRE-TRADE VALUATION RULE (Appendix 3, pdf p. 232 / ebook p. 231):
     - Always evaluate expected trade P&L against the **BID when selling** and the **ASK when buying** (NOT mid-price) before entry! If expected profit is still attractive at the worse side (e.g., +$1.10 expected profit at the bid vs +$1.30 at mid, p. 231), never risk missing +$1.10 to fight for $0.20 of spread improvement.
Timeframes it applies to: Live tick/second-level order execution across SPY/SPX/single-stock options, MES/ES futures, and ETFs.
Inputs needed: Live L1/L2 option & underlying bid/ask prices and displayed sizes, order size Q vs period volume, expected pre-fill drift direction, expected trade profit at bid/ask.
Parameters the author leaves open: Exact fishing timeout tau per tick step; exact tick increment (1 cent vs 5 cents on SPX); exact minimum ratio of expected profit to spread to trigger crossing. [Suggestion: for SPY/SPX automated execution, evaluate edge strictly at bid (sell) / ask (buy); use tau = 5–10s per 1-tick step on passive contra-drift entries (max 3 steps before crossing if still +EV), and immediate marketable limit with 1–2 tick collar on with-drift momentum entries.]
How the author says to confirm it: Audit realized fill rate vs missed-trade opportunity cost and compare average fill price against decision mid-price and adverse-selection markout (cross-ref Layer 9 Method 9.3).
Author's claimed result, if any: Illustrated on August 10, 2016 UVXY order book ($0.01 quoted vs $0.0612 effective spread for 5,000 shares, Table A3.1) and FOMC/earnings straddle examples (author's claim, unverified).
How it could be measured:
  - Backtest all Layer 4 option and MES setups on 2022 and 2023 separately under THREE fill assumptions: (a) mid-price (upper bound), (b) bid/ask full-spread crossing (conservative floor), and (c) passive-limit with simulated queue fill + Wagner missed-trade opportunity cost (Method 9.3).
Conflicts:
  - Directly reinforces Layer 7 Method 7.1 (adverse-selection passive vs aggressive switching) and Layer 9 Method 9.3 (Wagner Opportunity Cost & Moallemi AS_60s), warning that passive-only fills on with-drift signals produce severe adverse selection and missed winners!
```
