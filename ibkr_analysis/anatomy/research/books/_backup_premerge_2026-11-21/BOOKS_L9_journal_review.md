# Layer 9: Journal, Post-Trade Attribution & Review (Book & Literature Extractions)

**Scope:** Exact, computable per-trade and weekly diagnostics (execution-path MAE/MFE & efficiency, R-multiple distributional quality, Perold/Wagner implementation shortfall & passive adverse selection, PlayBook Setup × Regime scorecards with FDR control & deterministic error codes, and pre-deployment/monthly overfitting & baseline-calibration gates). Real-time sequential kill-switches that actively halt live capital live in [BOOKS_L6_risk_governor.md](BOOKS_L6_risk_governor.md) (`Method 6.20`).

---

## Source #7: *Layer 9 Post-Trade Attribution, PlayBook Scorecards & Statistical Drift Monitoring Synthesis* (Sweeney / Stridsman / Faith / Tharp / Keating–Shadwick / Schwager / Perold / Wagner / Kissell / Almgren–Chriss / Moallemi / Bellafiore / Kaufman / Benjamini–Hochberg / Lo / Bailey & López de Prado / Harvey–Liu)

---

### Method 9.1 — Execution Path Diagnostics: MAE/MFE (in R), MFE Capture Ratio, Entry/Exit/Total Efficiency & ATR Edge Ratio (`E_n-Ratio`)

```
Layer: 9 (cross-ref L5 stop/target plan, L8 exit management)
Method name: Intra-Trade Excursion (MAE/MFE in R), MFE Capture, Entry/Exit/Total Efficiency & Faith ATR Edge Ratio
Source: John Sweeney, Maximum Adverse Excursion: Analyzing Price Fluctuations for Trading Management (Wiley, 1996/1997) & Technical Analysis of Stocks & Commodities; Thomas Stridsman, Trading Systems That Work (TradeStation / NinjaTrader / Adaptrade standard); Curtis Faith, Way of the Turtle (McGraw-Hill, 2007), Chapter 5
What it claims to identify or do: Audits entry timing, stop-loss heat, and exit capture independently of final dollar P&L by tracking exact intra-trade price extremes normalized by initial stop risk and entry ATR.
Exact rule:
  For every completed parent position i (direction d = +1 Long, d = -1 Short), log entry fill VWAP P_entry, exit fill VWAP P_exit, immutable initial planned stop P_stop (initial per-unit risk r_0 = |P_entry - P_stop| > 0), and exact intra-trade market extremes P_max, P_min between entry fill timestamp and final exit fill timestamp:
  1. Risk-Normalized MAE & MFE (Sweeney 1996/1997 — strictly non-negative):
     - If Long (d = +1):   MAE_price = max(0, P_entry - P_min);   MFE_price = max(0, P_max - P_entry)
     - If Short (d = -1):  MAE_price = max(0, P_max - P_entry);   MFE_price = max(0, P_entry - P_min)
     - Normalize by initial risk:
         MAE_R = MAE_price / r_0,     MFE_R = MFE_price / r_0
  2. MFE Capture Ratio (defined when MFE_price > 0):
       MFE_Capture = [ d * (P_exit - P_entry) ] / MFE_price
  3. Entry, Exit & Total Efficiency Ratios (Stridsman / TradeStation — guarded for Delta_P = P_max - P_min >= 1 tick; else NaN):
     - If Long (d = +1):
         Entry_Eff = (P_max - P_entry) / Delta_P
         Exit_Eff  = (P_exit - P_min)  / Delta_P
         Total_Eff = (P_exit - P_entry) / Delta_P
     - If Short (d = -1):
         Entry_Eff = (P_entry - P_min) / Delta_P
         Exit_Eff  = (P_max - P_exit)  / Delta_P
         Total_Eff = (P_entry - P_exit) / Delta_P
     - Exact Accounting Identity (holds per trade AND in arithmetic cohort averages):
         Total_Eff = Entry_Eff + Exit_Eff - 1     (trade is profitable iff Entry_Eff + Exit_Eff > 1)
  4. Volatility-Adjusted ATR Edge Ratio (Curtis Faith, Way of the Turtle Ch. 5):
     Decouples pure entry-signal edge from exit rules over a fixed forward horizon of n bars post-entry (e.g., n in {15, 30, 60} 1-minute bars on SPY/MES), normalizing by entry-bar ATR_i:
       E_n = [ (1/N) * sum_{i=1}^N (MFE_{i,n} / ATR_i) ] / [ (1/N) * sum_{i=1}^N (MAE_{i,n} / ATR_i) ]
     Random entry ~ 1.0; positive directional entry edge > 1.0.
  5. Weekly Diagnostic Audit Flags (practitioner heuristics — trigger OOS backtest audit ONLY, NEVER auto-update live stops!):
     - Stop Heat Audit: stratify winners by (setup_id, volatility_regime) and inspect the 80th–90th percentile of winner MAE_R (do NOT use mean MAE due to right-skew). Also log fixed-horizon post-stop excursion (flag if > 30% of stopped losers recover past entry).
     - Exit Leakage Flag: average MFE_Capture < 40%–60% (typical well-calibrated futures strategies ~ 60%–75%) OR mean Entry_Eff / Exit_Eff < 60%.
     - Entry Decay Flag: rolling E_n-Ratio approaches <= 1.0 over >= 100 trades.
Timeframes it applies to: Tick-level live L1 quote/trade feed in production (minimum 1-minute bars in historical backtest reconstruction); weekly cohort review.
Inputs needed: Exact entry/exit timestamps & fills, immutable initial stop P_stop, intra-trade L1 tick (or 1m) high/low, entry-bar ATR, post-stop price path.
Parameters the author leaves open: Forward bar horizon n for E_n-Ratio; exact minimum cell sample floor (practitioner floors: N >= 50–100 per cell for MAE stop audits, N >= 200 for MFE target audits).
How the author says to confirm it: Always stratify MAE/MFE strictly by (setup_id, volatility_regime) — never pool breakouts with mean-reversion fades or low-VIX with high-VIX weeks.
Author's claimed result, if any: Faith (Ch. 5) reports adding a trend portfolio filter raised E_70 from 1.20 to 1.33 and E_120 to ~1.6 (author's claim, unverified on intraday SPY/MES).
How it could be measured:
  - Compute MAE_R, MFE_R, MFE_Capture, Efficiency Ratios, and E_15/E_30/E_60 across all 2022 and 2023 SPY/ES backtest trades separately; verify whether entry setups with E_30 > 1.15 in 2022 retain E_30 > 1.0 in 2023.
Conflicts: STOP-CENSORING & SURVIVORSHIP BIAS — tightening live stops mechanically to the 85th-percentile winner MAE alters trade survival, hold times, and downstream signals; always replay full uncensored price paths out-of-sample before modifying Layer 5/8 stops. Flag same-bar 1m entry/exit trades where intra-bar sequencing is ambiguous.
```

---

### Method 9.2 — Distributional Quality: Immutable R-Multiple Expectancy, Van Tharp `SQN_100`, Omega Ratio, Daily Gain-to-Pain (`GPR`) & Tail Ratio

```
Layer: 9 (cross-ref L6 Method 6.17–6.20, L9 Method 9.1)
Method name: Net R-Multiple Expectancy, SQN_100 (Positive-Skew Guarded), Keating–Shadwick Omega, Daily GPR & Tail Ratio
Source: Van K. Tharp, Trade Your Way to Financial Freedom (McGraw-Hill, 1998); Con Keating & William F. Shadwick, "A Universal Performance Measure" (Finance Development Centre, 2002); Jack D. Schwager, Market Wizards (1989) & Hedge Fund Market Wizards (Wiley, 2012, Appendix 1)
What it claims to identify or do: Evaluates strategy quality independently of contract size and equity level using R-multiples and distribution-free higher-moment tail metrics, while guarding against SQN's positive-skew paradox and metric redundancy.
Exact rule:
  First aggregate all partial fills by parent position_id (NEVER count split fills or simultaneous SPY+MES trades on the same S&P move as separate independent trades!).
  1. Immutable-Risk Net R-Multiple (Van Tharp 1998):
     Record initial planned dollar risk at entry fill (NEVER recalculate if stop is later moved):
       R_{0,i} = |P_entry,i - P_stop,i| * Multiplier * Qty_i
       R_i     = [ d_i * (P_exit,i - P_entry,i) * Multiplier * Qty_i - TotalFees_i ] / R_{0,i}
  2. Expectancy, Expectunity & Capped System Quality Number (SQN_100):
     Given N completed parent trades {R_1..R_N} with mean R_bar = (1/N)*sum R_i and sample standard deviation s_R = sqrt((1/(N-1))*sum (R_i - R_bar)^2):
       Expectunity  = R_bar * Trades_per_Period
       SQN_uncapped = sqrt(N) * (R_bar / s_R)            [identical to 1-sample t-stat for H_0: E[R] = 0]
       SQN_100      = sqrt(min(N, 100)) * (R_bar / s_R)  [capped at N = 100 so active bots don't inflate score]
     Tharp heuristic screening scale (N >= 30 preliminary, N >= 100 for live grading): <1.6 poor, 1.6–1.9 below avg, 2.0–2.4 avg, 2.5–2.9 good, 3.0–5.0 excellent, 5.1–6.9 superb, >=7.0 "Holy Grail" (on backtests, >5.0 warrants immediate curve-fitting audit).
  3. Keating–Shadwick (2002) Discrete Omega Ratio (captures ALL higher moments non-parametrically):
     For trade R-multiples or daily returns {r_1..r_T} and return hurdle tau (compute weekly at BOTH tau = 0 AND a positive hurdle tau = tau_hurdle > 0):
       Omega(tau) = [ sum_{t=1}^T max(r_t - tau, 0) ] / [ sum_{t=1}^T max(tau - r_t, 0) ]
     (Heuristic screening bands at tau = 0: >1.5 solid, <1.2 warning.)
  4. Jack Schwager's Gain-to-Pain Ratio (GPR — computed strictly on DAILY and WEEKLY aggregated P&L):
       GPR = [ sum_{t=1}^T r_t ] / [ sum_{t=1}^T |min(r_t, 0)| ]
     (Schwager bands: >1.0 very good, >1.5 excellent.)
     REDUNDANCY GUARD: On identical trade-level observations, GPR_trade === Profit_Factor - 1 === Omega(0) - 1! Never treat those three as independent confirmations — compute Profit Factor per trade and compute GPR & Omega(0) on DAILY aggregated P&L to capture intraday netting & smoothness.
  5. Empirical Tail Ratio (95th / 5th Percentile, for Q_0.95 > 0 and Q_0.05 < 0):
       Tail_Ratio = Q_{0.95}(r) / |Q_{0.05}(r)|
  6. Composite Weekly Pause Flag (Positive-Skew Paradox Guard):
     Flag for pause/audit ONLY when SQN_100 < 2.0 (at N >= 100) AND Omega(0) < 1.2 (blocks false alarms caused by big positive outliers!).
Timeframes it applies to: Per-trade R-multiple log; weekly trailing 50-trade, 100-trade, and daily/weekly return rollups.
Inputs needed: Parent-aggregated net trade R-multiples R_i, daily & weekly net return series.
Parameters the author leaves open: Positive Omega hurdle tau_hurdle ([Suggestion: tau_hurdle = 0.05R per trade or +0.10% daily]); rolling window lengths (50 and 100 trades).
How the author says to confirm it: Pair distribution metrics with pathwise drawdown / Ulcer Index (Method 6.15–6.19 protocol) and quadratic downside deviation (Sortino / 95% Historical Expected Shortfall), because R-multiple moments are sequence-blind and Omega weights losses linearly.
Author's claimed result, if any: Standard quantitative performance metrics; verified positive-skew paradox test shows adding a single +15R runner to 99 alternating +1.25R/-0.75R trades raises profit by +13.0R yet drops SQN_100 from 2.73 ("Good") to 2.29 ("Average")!
How it could be measured:
  - Compute SQN_100, Omega(0), Omega(0.05R), Daily GPR, Tail Ratio, and 95% Historical ES separately on 2022 and 2023 SPY/ES out-of-sample trade streams to establish baseline reference bands before paper deployment.
Conflicts: Short-window denominator collapse (e.g., 15-trade week with zero losing days makes Omega(0)/GPR undefined and depresses s_R) -> NEVER scale position size up from short-window SQN or Omega spikes!
```

---

### Method 9.3 — Perold & Wagner Expanded Implementation Shortfall (`IS`), Live-vs-Backtest Attribution & Moallemi Passive Adverse-Selection Markout (`AS_60s`)

```
Layer: 9 (cross-ref L7 Methods 7.1–7.4, L9 Method 9.4 error codes)
Method name: Expanded Implementation Shortfall (Perold/Wagner/Kissell), Excess Slippage & Moallemi Post-Fill Markout
Source: Andre F. Perold, "The Implementation Shortfall: Paper vs. Reality," JPM (1988); Wayne H. Wagner (1990/1993); Robert Kissell, The Science of Algorithmic Trading and Portfolio Management (Academic Press, 2013, Eqs. 3.6–3.7); Robert Almgren & Neil Chriss (1999/2000); Ciamac C. Moallemi & Kai Yuan, "The Value of Queue Position in a Limit Order Book" (2014/2016)
What it claims to identify or do: Decomposes total live-vs-backtest execution drag into API/routing Delay Cost, Order-Book Trading/Impact Cost, Missed-Fill Opportunity Cost, and Explicit Fees — exposing passive limit-order adverse selection hidden by zero-slippage illusions.
Exact rule:
  Capture four chronological lifecycle timestamps and prevailing NBBO mid-prices on EVERY entry and exit order of target quantity S and side d in {+1 Buy, -1 Sell}:
    t_d -> Decision Price P_d (mid/bar-close at alpha signal instant)
    t_0 -> Arrival Price P_0  (mid at exchange/broker order ack)
    t_fill -> Executed fills {s_j, p_j}, total filled S_fill = sum s_j, fill VWAP P_avg = (sum s_j * p_j) / S_fill
    t_n -> Period-End / Cancel Price P_n (mid when unfilled/partial order expires or cancels)
  1. Perold (1988) Implementation Shortfall (Kissell Eq. 3.6):
       IS_total = d * S_fill * (P_avg - P_d) + d * (S - S_fill) * (P_n - P_d) + Explicit_Fees
  2. Wagner (1990/1993) Expanded Implementation Shortfall (Kissell Eq. 3.7 — splits at Arrival Price P_0):
       Delay_Cost       = d * S * (P_0 - P_d)
                          [splits into Trading Delay d*S_fill*(P_0 - P_d) + Opportunity Delay d*(S - S_fill)*(P_0 - P_d)]
       Trading_Cost     = d * S_fill * (P_avg - P_0)             [spread + market impact]
       Opportunity_Cost = d * (S - S_fill) * (P_n - P_0)         [missed-fill drift]
       IS_total         = Delay_Cost + Trading_Cost + Opportunity_Cost + Explicit_Fees
     Log every order in Dollars, Basis Points (IS_bps = (IS_total / (S * P_d)) * 10000), and R-drag:
       IS_R = (IS_entry + IS_exit) / R_0
  3. Live-vs-Backtest Excess IS Attribution (Segmented by Order Type):
     Maintain separate backtest cost baselines for LIMIT_ENTRY, MARKET_ENTRY, TARGET_LIMIT_EXIT, and STOP_MARKET_EXIT; compute weekly:
       Delta_IS_i = IS_live,i - IS_bt,i
     Normalize Trading_Cost by prevailing bid-ask spread or 1m ATR before firing infrastructure alerts (prevents false alarms on high-VIX1D / macro-news days).
     MES Non-Proportional Fee Warning: CME MES fees (~$0.37/side exchange + $0.25–$0.50/side broker -> ~$1.50 RT) do NOT drop 10x vs ES, consuming ~7.5% of a 4-pt ($20) MES stop-loss -> explicitly track Explicit_Fees / R_0 weekly!
  4. Passive Limit-Order Adverse Selection Diagnostics (Moallemi 2014/2016: V(q, delta) = alpha(q)*delta - beta(q)):
     (a) Post-Fill Adverse Selection Markout:
           AS_{Delta_t} = d * (P_mid(t_fill + Delta_t) - P_fill)   at Delta_t = 60s (primary) and Delta_t = 5s (fast check)
         Persistently negative AS_60s diagnoses FIFO back-of-queue adverse fill toxicity.
     (b) Conditional Fill-Rate Asymmetry:
         Compare live fill rate on signals whose hypothetical path reached target (FillRate_win) vs signals whose hypothetical path hit stop (FillRate_loss). If FillRate_loss >> FillRate_win while Opportunity_Cost rises, passive entries are leaking edge despite $0.00 fill slippage!
Timeframes it applies to: Per-order real-time logging; weekly attribution review vs backtest assumptions (and real-time Page–Hinkley cost monitoring in Method 6.20).
Inputs needed: Order lifecycle timestamps & fills, live L1 NBBO mid-prices (t_d, t_0, t_fill + 5s, t_fill + 60s, t_n), explicit commissions/exchange fees, backtest slippage baselines.
Parameters the author leaves open: Evaluation horizon t_n for canceled/unfilled orders ([Suggestion: setup's median holding time or EOD]); excess-IS alert tolerance ([Suggestion: weekly mean Delta_IS_R > +0.05R or > 2.0x normal spread]).
How the author says to confirm it: ALWAYS include Wagner Opportunity Cost alongside executed Trading Cost so passive limit offsets cannot create a "zero-slippage illusion".
Author's claimed result, if any: Exact accounting identities (Perold 1988; Wagner 1990; Kissell 2013); Moallemi (2014/2016) LOB studies confirm adverse fills occur on a majority of passive executions in FIFO queues.
How it could be measured:
  - Replay simulated Limit vs Marketable Limit vs Stop-Market orders on our Layer 0 SPY bid/ask quote dataset (Nov 2025–Jul 2026) to establish realistic IS_bt baselines and measure AS_60s & FillRate_win vs FillRate_loss before live paper launch.
Conflicts: Directly guards against overly optimistic bar-touch limit-order backtests (reinforces Book #1 Method 7.1 adverse-selection limit/market modulation and Book #4 Method 7.4 Rule 605 Effective Spread).
```

---

### Method 9.4 — Bellafiore PlayBook Setup × Volatility (`VIX1D`) × Efficiency (`KER`) Scorecard, Deterministic 8-Code Error Taxonomy & Benjamini–Hochberg / BY FDR Control

```
Layer: 9 (cross-ref L1 regime, L4 setups, L9 Methods 9.1 & 9.3)
Method name: Automated PlayBook Process-vs-Outcome Scorecard, 8-Code Error Taxonomy & BH/BY Multiple-Testing FDR Screen
Source: Mike Bellafiore, The PlayBook (FT Press, 2014); Perry J. Kaufman, Smarter Trading (McGraw-Hill, 1995 — Efficiency Ratio); Cboe VIX1D Methodology; Yoav Benjamini & Yosef Hochberg, JRSS-B (1995); Yoav Benjamini & Daniel Yekutieli (2001); Marcos López de Prado, Alexander Lipton & Vincent Zoonekynd, ADIA Lab Research Paper No. 19 (2025)
What it claims to identify or do: Replaces subjective trading journals with an immutable pre-trade feature scorecard, deterministic machine-auditable execution error codes, and FDR-controlled weekly cell testing to promote A+ setups and retire broken regime-setup pairs without false discoveries.
Exact rule:
  1. Frozen Entry-Time PlayBook Feature Vector (logged strictly at entry — grade on process, NEVER on realized P&L):
     - Volatility Axis (Cboe VIX1D): bin into trailing 60-day SAME-TIME-OF-DAY terciles {LOW_VOL, MID_VOL, HIGH_VOL}. (MANDATORY TOD BINNING: Cboe VIX1D blends 0DTE & 1DTE options intraday and switches exclusively to 1DTE < 60m before close — raw 09:45 vs 15:15 readings are not comparable!)
     - Trend-Efficiency Axis (Kaufman Efficiency Ratio on 15-minute bars — Kaufman advises against lower TFs):
         KER_N(t) = |C_t - C_{t-N}| / sum_{i=0}^{N-1} |C_{t-i} - C_{t-i-1}|   in [0, 1]
       Bin into {CHOP, TREND} (practitioner guides use > 0.60 for strong trend; also log trade-duration realized KER to separate regime-transition lag from setup decay).
     - Intraday Fundamentals: binary Macro Catalyst flag (FOMC/CPI/NFP/GDP) + TOD-normalized Relative Volume (RVOL vs 20d median).
     - Technical & Tape Context: immutable setup_id, ATR-normalized distance to prior H/L/overnight/VWAP, top-of-book OBI = (q_b - q_a)/(q_b + q_a), spread in ticks, and signed volume imbalance.
     - Process-vs-Outcome 2x2 Matrix: cross-tabulate Pre-Trade Grade (A+, A, B, OUT_OF_PLAYBOOK) x Execution Hygiene (CLEAN vs ERROR_FLAGGED) x Outcome (WIN vs LOSS). Quarantine winning ERROR_FLAGGED trades as "bad-process traps".
  2. Deterministic 8-Code Bot Error Taxonomy (non-exclusive per-trade flags; tau_* are configurable engineering heuristics to calibrate to instrument tick/latency):
     - ERR_DATA_STALE:      quote age > tau_age (e.g., 500ms) or Cboe VIX1D republish-filter trip -> exclude from alpha attribution.
     - ERR_LATENCY_DELAY:   Wagner Delay Cost d*(P_0 - P_d) > tau_delay (e.g., 0.5*spread or 0.10R) -> audit network/event loop.
     - ERR_ADVERSE_FILL:    passive limit fill AS_60s < -tau_AS (e.g., -0.25R) -> review queue timing / switch to marketable limit.
     - ERR_STOP_SLIPPAGE:   hard-stopped exit net R < -tau_stop (e.g., -1.25R) -> audit fast-market stop fills / news blackouts.
     - ERR_MISSED_FILL:     unfilled limit Wagner Opportunity Cost > tau_opp (e.g., 0.50R) -> tune limit offset.
     - ERR_OUT_OF_PLAYBOOK: order outside approved (setup_id, VIX1D, KER, session) whitelist or DLL -> HALT module immediately.
     - ERR_PREMATURE_EXIT:  winner with MFE_Capture < 40% AND Exit_Eff < 60% -> audit trailing/breakeven rules over 100 trades.
     - ERR_IMMEDIATE_FAIL:  stopped loser with MFE_R < tau_mfe (e.g., 0.15R) AND hold < 25% of median -> entry-trigger breakdown.
  3. Multiple-Testing Control — Benjamini–Hochberg (BH) & Benjamini–Yekutieli (BY) FDR Screen:
     Keep scorecard coarse (<= 12–18 active cells to avoid sample starvation; e.g., setups x VIX1D x KER). For all m cells meeting N >= 30:
     - Compute raw one-sided p-values p_1..p_m (testing H_0: E[R_cell] <= 0 for promotion, or H_0: E[R_cell] >= mu_{bt,cell} for decay).
     - Sort ascending: p_(1) <= p_(2) <= ... <= p_(m).
     - Compute step-up BH adjusted p-values from j = m down to 1:
         p_BH_(m) = min(1.0, p_(m))
         p_BH_(j) = min(p_BH_(j+1), (m / j) * p_(j))
     - Under arbitrary/negative cell dependence (e.g., breakout vs mean-reversion setups trading opposite directions on SPY), apply Benjamini–Yekutieli (BY): replace (m / j) with (m * c(m) / j), where c(m) = sum_{k=1}^m (1 / k).
     - Action thresholds: exploratory review at q* = 0.10; disable/suspend cell ONLY when N >= 100 AND p_BH (or p_BY) <= 0.05!
Timeframes it applies to: Per-trade feature & error-code tagging; weekly BH/BY scorecard screen.
Inputs needed: Entry-time L0/L1/L3 features (VIX1D or L1 realized vol proxy if historical VIX1D unavailable pre-2023, 15m KER, RVOL, OBI, macro calendar) + Method 9.1/9.3 execution telemetry.
Parameters the author leaves open: KER lookback N ([Suggestion: N = 10 on 15m bars]); exact error-code engineering tolerances tau_*; FDR q* (0.10 review, 0.05 suspend).
How the author says to confirm it: Never permanently retire a setup-regime cell on fewer than N = 100 trades or without BH/BY FDR adjustment; note Cboe VIX1D launched April 2023 -> on 2022–2023 historical backtests, substitute Layer 1 TOD-adjusted 60m realized volatility terciles (or VIX) for pre-launch dates.
Author's claimed result, if any: Benjamini & Hochberg (1995) prove exact FDR control <= q*; Bellafiore (2014) qualitative prop-desk methodology.
How it could be measured:
  - Build the Setup x Vol-Regime x KER scorecard on 2022 and 2023 SPY/ES separately; verify whether cells passing BH-FDR (q* <= 0.05) in 2022 outperform unadjusted p <= 0.05 cells out-of-sample in 2023.
Conflicts: Explicitly rejects Bonferroni/Holm FWER for multi-cell weekly review (destroys power as m grows) while rejecting unadjusted p < 0.05 (guarantees regular false "toxic cell" flags across 24 cells).
```

---

### Method 9.5 — Pre-Deployment & Monthly Overfitting/Drift Baseline Suite: Lo Autocorrelation-Adjusted Sharpe, PSR & MinTRL (Raw Kurtosis Fix), Deflated Sharpe Ratio (`DSR`), Harvey–Liu `HSR` & CSCV `PBO`

```
Layer: 9 (cross-ref L6 Method 6.20 real-time kill-switch baseline calibration)
Method name: Non-Inflated Baseline & Monthly Drift Audit Suite (Lo Sharpe, PSR/MinTRL, DSR, Harvey–Liu HSR & CSCV PBO)
Source: Andrew W. Lo, "The Statistics of Sharpe Ratios," Financial Analysts Journal (2002); David H. Bailey & Marcos López de Prado, "The Sharpe Ratio Efficient Frontier," Journal of Risk (2012) & "The Deflated Sharpe Ratio," JPM (2014); Campbell R. Harvey & Yan Liu, "Backtesting," JPM (2015); David H. Bailey, Jonathan M. Borwein, Marcos López de Prado & Qiji Jim Zhu, "The Probability of Backtest Overfitting," Journal of Computational Finance (2017)
What it claims to identify or do: Filters out backtest overfitting before promotion to live/paper capital and establishes statistically non-inflated, haircutted out-of-sample (mu_0, sigma_0) baselines so real-time Layer 6 kill-switches do not suffer perpetual false shutdowns.
Exact rule:
  1. Autocorrelation-Adjusted Sharpe Ratio (Lo 2002):
     Standard sqrt(q) annualization assumes i.i.d. returns (positive autocorrelation of +0.30 inflates Sharpe ~50%, and up to 65% in hedge funds).
     - Test serial correlation via Ljung–Box Q = T * (T + 2) * sum_{k=1}^K (rho_k^2 / (T - k)) at K = 10, 20.
     - Given per-period Sharpe SR_p = mu_hat / sigma_hat and aggregation factor q (e.g., q = 252 daily -> annual; cap max lag at q/2 on short series):
         eta(q)   = q / sqrt( q + 2 * sum_{k=1}^{q-1} (q - k) * rho_k )
         SR_Lo(q) = eta(q) * SR_p
  2. Probabilistic Sharpe Ratio (PSR) & Minimum Track Record Length (MinTRL) (Bailey & López de Prado 2012):
     CRITICAL IMPLEMENTATION WARNING: Always use NON-ANNUALIZED per-period Sharpe SR_hat and RAW PEARSON KURTOSIS gamma_4_hat (Normal = 3.0; in scipy.stats.kurtosis pass fisher=False or add +3 — plugging excess kurtosis into (gamma_4 - 1)/4 is a widespread blog bug!).
       sigma_SR = sqrt( (1 - gamma_3_hat * SR_hat + ((gamma_4_hat - 1) / 4) * SR_hat^2) / (T - 1) )
       PSR(SR*) = Phi( (SR_hat - SR*) / sigma_SR )
       MinTRL(SR*, alpha_conf) = 1 + (1 - gamma_3_hat * SR_hat + ((gamma_4_hat - 1) / 4) * SR_hat^2) * (z_{alpha_conf} / (SR_hat - SR*))^2
  3. Deflated Sharpe Ratio (DSR — Bailey & López de Prado 2014):
     Adjusts SR* for selection bias across N independent backtest trials with cross-trial non-annualized Sharpe variance V[{SR_k}] (Euler–Mascheroni gamma = 0.5772156649):
       E[max Z_N] = (1 - gamma) * Phi^(-1)(1 - 1/N) + gamma * Phi^(-1)(1 - 1 / (N * e))
       SR_0_hat   = sqrt(V[{SR_k}]) * E[max Z_N]
       DSR        = PSR(SR_0_hat)
     (Verified illustration: SR_ann = 2.00 [daily 0.1260], T = 252, skew = -0.5, raw kurt = 6.0 -> PSR(0) = 97.25%, MinTRL(0, 95%) = 185.6 days; selecting from N = 50 trials with cross-trial daily SR SD = 0.04 raises hurdle to SR_0 = 0.0911 [1.45 ann] and drops DSR to 70.26% -> FAILS 95% gate!)
  4. Harvey & Liu (2015) Haircut Sharpe Ratio (HSR):
     Convert backtest t-ratio through Bonferroni, Holm, or BHY adjusted p-values to compute nonlinear Haircut HC = 1 - E[SR] / SR (replacing naive flat 50% backtest haircuts).
  5. CSCV Probability of Backtest Overfitting (PBO — Bailey et al. 2017):
     Partition the T x N strategy return matrix into an even integer S of equal submatrices; over all C(S, S/2) symmetric IS/OOS splits c:
     - Find IS-optimal trial n*, compute its OOS relative rank omega_bar_c = r_bar_{c, n*} / (N + 1) in (0, 1).
     - Map to logit lambda_c = ln( omega_bar_c / (1 - omega_bar_c) ).
     - PBO = fraction of splits where lambda_c < 0 (IS winner falls below OOS median).
  6. Promotion & Monthly Live-vs-Backtest Audit Gate:
     - Pre-deployment promotion requires: DSR >= 0.95 AND PBO < 0.50 AND Ljung–Box verified.
     - Anchor Method 6.20 real-time kill-switches strictly to walk-forward OOS / HSR-haircutted (mu_0, sigma_0).
     - Monthly live-vs-backtest audit: test live decay via PSR_live(SR_bt_OOS) OR unpaired two-sample Sharpe z-test using SE_diff = sqrt(SE_live^2 + SE_bt^2).
Timeframes it applies to: Pre-deployment promotion gate (especially critical before/after the A100 GPU optimizer sweep!) and monthly live/paper audit.
Inputs needed: Full matrix of all N backtest/optimizer trials (NEVER discard failed trials — N and V[{SR_k}] are mandatory for DSR & PBO!), daily return series, live/paper return series.
Parameters the author leaves open: CSCV partition count S (typically S in {8, 10, 16}); confidence hurdle alpha_conf (default 95%).
How the author says to confirm it: Log EVERY parameter trial executed during the A100 GPU optimization run so N and V[{SR_k}] are exact rather than guessed.
Author's claimed result, if any: Peer-reviewed exact/asymptotic statistical frameworks (Lo 2002; Bailey & López de Prado 2012, 2014, 2017; Harvey & Liu 2015).
How it could be measured:
  - Run PSR, MinTRL, DSR, HSR, and CSCV-PBO across the full A100 optimizer trial matrix on 2022–2023 before touching locked post-2023 years; verify DSR >= 0.95 and PBO < 0.50.
Conflicts: Essential safeguard for your planned A100 GPU optimization phase — running thousands of parameter combinations without DSR and CSCV-PBO virtually guarantees severe backtest overfitting and perpetual live kill-switch false alarms.
```


---

### Method 9.6 — Structural Edge Classification (Risk Premia vs Decaying Inefficiencies) & Mean-Adjusted Bootstrap / Bonferroni Overfitting Audit

```
Layer: 9 (cross-ref L2–L4 strategy selection, L6 Method 6.20, L9 Method 9.5)
Method name: Risk-Premium vs Inefficiency Lifecycle Classifier & Mean-Adjusted Bootstrap / Bonferroni Data-Mining Guard
Source: Positional Option Trading: An Advanced Guide, Euan Sinclair, 1st ed., John Wiley & Sons (2020), Ch. 2 ("The Efficient Market Hypothesis, Alpha Decay, Behavioral Finance & Technical Analysis / Data Mining", pdf pp. 34–51 / ebook pp. 33–50, citing McLean & Pontiff 2016; Chordia et al. 2014; Aronson 2007; White 2000; Harvey et al. 2016)
What it claims to identify or do: Classifies candidate strategies into durable Risk Premia vs finite-half-life Inefficiencies (governing capital allocation and decay expectations) and tests whether the best rule selected from M backtested candidates survives mean-adjusted bootstrap / White's Reality Check and Bonferroni multiple-testing adjustment.
Exact rule:
  1. TWO-CLASS STRUCTURAL EDGE TAXONOMY (Ch. 2, pdf pp. 36–39 / ebook pp. 35–38):
     - Classify every candidate Layer 4 strategy BEFORE live capital allocation:
       * CLASS A — RISK PREMIA (e.g., S&P 500 variance risk premium, skew premium, equity risk premium, overnight/weekend non-trading risk transfer):
         - Economic reason: Compensates liquidity/insurance providers for bearing genuine undesired risk (jump/crash/overnight gap risk).
         - Persistence: Durable across decades even after publication.
         - Portfolio role: Build the **core long-term trading business** around risk premia.
       * CLASS B — MARKET INEFFICIENCIES / BEHAVIORAL ANOMALIES (e.g., technical patterns, undocumented microstructure quirks, temporary cross-asset mispricings):
         - Empirical Alpha Decay Benchmarks cited by author:
           (a) McLean & Pontiff (2016): Academic publication reduces anomaly returns by up to **58%** (26% out-of-sample pre-publication decay + 32% post-publication arbitrage decay).
           (b) Chordia et al. (2014): Rising market liquidity and trading activity attenuate anomaly excess returns by **~50%**.
           (c) Typical practitioner inefficiency half-life: **6 months to 5 years** (pdf p. 38).
         - Portfolio role: Exploit **aggressively** (subject to Layer 6 risk caps) while alive, continuously monitor with Layer 6 CUSUM/SPRT kill-switches (Method 6.20), and expect eventual retirement.
  2. BONFERRONI MULTIPLE-TESTING CORRECTION (Ch. 2, pdf p. 46 / ebook p. 45):
     - When testing M candidate rules/parameterizations at family-wise error rate alpha (e.g., 0.05), require per-rule p-value <= alpha / M (conservative upper guard against data-mining false positives; compare with BH/BY FDR control in Method 9.4 and DSR/HSR in Method 9.5).
  3. MEAN-ADJUSTED BOOTSTRAP NULL TEST / WHITE'S REALITY CHECK (Ch. 2, pdf pp. 46–48 / ebook pp. 45–47, citing Aronson 2007):
     - Given M backtested trading rules with observed mean returns {r_bar_1, ..., r_bar_M} over T bars, let r_bar_best = max_k r_bar_k:
       Step 1 (Center each rule to Zero-Edge Null): For every rule k = 1..M and every bar t = 1..T, form mean-adjusted returns:
         r_tilde_{k,t} = r_{k,t} - r_bar_k    (preserving cross-rule correlations and return distribution shape while enforcing true mean = 0).
       Step 2 (Bootstrap Resampling): Repeat b = 1..B times (e.g., B = 1,000–10,000): resample T timestamps with replacement (or stationary block bootstrap to preserve serial correlation, matching Layer 6 Lift Protocol) simultaneously across all M centered rules, compute each rule's bootstrap mean r_bar_tilde^{(b)}_k, and record the BEST bootstrap mean across all M rules:
         M_max^{(b)} = max_{k=1..M} r_bar_tilde^{(b)}_k
       Step 3 (Data-Mining-Adjusted p-Value):
         p_WRC = (1 / B) * sum_{b=1}^B I(M_max^{(b)} >= r_bar_best)
       Step 4 (Decision): Reject the data-mining null ONLY if p_WRC < alpha (e.g., 0.05).
  4. PHENOMENON-OVER-PARAMETER ROBUSTNESS TEST (Conclusion, pdf pp. 209–210 / ebook pp. 208–209):
     - Before deploying any A100-optimized rule, verify that the underlying phenomenon remains profitable across MULTIPLE markets/timeframes and across neighboring parameterizations (not a fragile single-parameter spike).
Timeframes it applies to: Pre-deployment backtest validation (2022–2023 sweep auditing) and quarterly strategy-lifecycle review.
Inputs needed: Full matrix of bar-by-bar or trade-by-trade returns for all M tested strategies/parameter variants from the research sweep (NEVER discard failed trials!).
Parameters the author leaves open: Exact bootstrap sample size B, block length for serially correlated returns, and significance cutoff alpha. [Suggestion: log EVERY trial run during the A100 GPU optimization sweep and run Stationary-Block White's Reality Check (B = 5,000) alongside DSR and CSCV PBO (Method 9.5) before promoting any candidate to locked validation years.]
How the author says to confirm it: Require BOTH (a) an intelligible economic/behavioral reason for edge existence (Risk Premium vs Inefficiency) AND (b) statistical survival under multi-rule bootstrap (`p_WRC < 0.05`) and parameter-perturbation robustness.
Author's claimed result, if any: Cites McLean & Pontiff (2016) up to 58% post-publication anomaly decay and Chordia et al. (2014) ~50% liquidity-driven attenuation (author's claim, unverified).
How it could be measured:
  - Apply the Mean-Adjusted Block Bootstrap (`p_WRC`) over all M candidate Layer 3–5 combinations tested on 2022 and 2023 SPY/ES separately; verify whether Class A Risk-Premia setups (Methods 4.30–4.33) exhibit higher 2022->2023 cross-year retention than Class B technical patterns.
Conflicts:
  - Directly complements Layer 9 Method 9.5 (DSR, Harvey–Liu HSR, CSCV PBO) by adding the non-parametric cross-rule White's Reality Check bootstrap and the strategic Risk-Premium vs Inefficiency lifecycle classification.
```
