# Layer 4 — New Open-Access Empirical Setups (Round 2: Non-Overlapping Papers for SPY 2016–2023)

**Scope:** Open-access peer-reviewed & working-paper setups on US equity index ETFs/futures (`SPY` / `S&P 500` / `ES`) that are **NOT** on Claude's parallel helper list (strictly excluding Zarattini/Aziz/Barbon, Gao et al., Baltussen et al., Lucca & Moench, Lou/Polk/Skouras, Heston/Korajczyk/Sadka, Vilkov, Beckmeyer/Branger/Gayda, Bandi/Fusari/Reno, Muravyev & Ni, Dim/Eraker/Vilkov, CBOE 0DTE notes, and Colin Bennett).
**Ordering:** Ranked roughly by out-of-sample / after-cost evidence strength and genuine structural separation from Round 1's disproven intraday chart/candle/volume/AVWAP/ORB/pivot setups (`LAYER4_RESULTS_FOR_OWNER.md`).
**Template:** Exact 12-field template with `"not specified"` for omitted numbers, `[Suggestion]` clearly tagged, explicit resemblance/difference against Round 1 failures, and explicit replication/decay evidence.

---

### Method 4B.1 — Scheduled Macroeconomic Announcement Day Risk Premium (CPI, PPI, NFP & FOMC) & FOMC Even-Week Cycle Decay Audit

```
Layer: 4 (cross-ref Round 1 Method 4.9 & 4.31 FOMC pre-drift, Layer 5 Methods 5B.1 & 5B.3)
Method name: Scheduled Macro Announcement Day Equity Premium (CPI / PPI / NFP / FOMC) & FOMC Even-Week Cycle
Source: Pavel Savor & Mungo Wilson, "How Much Do Investors Care About Macroeconomic Risk? Evidence from Scheduled Economic Announcements," Journal of Financial and Quantitative Analysis (JFQA), Vol. 48(2), pp. 343–375 (2013; open working paper via Penn/RePEc); Anna Cieslak, Adair Morse & Annette Vissing-Jorgensen, "Stock Returns over the FOMC Cycle," Journal of Finance, Vol. 74(5), pp. 2201–2248 (2019; open working paper via NYU/CBS)
What it claims to identify or do: Captures the structural equity risk premium earned specifically on scheduled US macroeconomic release days (CPI, PPI, Nonfarm Payrolls/Unemployment, and FOMC) — directly generalizing Round 1's sole passing Layer 4 setup (FOMC pre-drift) — while testing/auditing the bi-weekly FOMC cycle.
Exact rule:
  1. PRIMARY RULE — SCHEDULED MACRO ANNOUNCEMENT DAY PREMIUM (Savor & Wilson 2013):
     - Event Calendar (known months in advance, zero look-ahead): All scheduled release dates for US CPI, PPI, Employment Situation (Nonfarm Payrolls / Unemployment Rate), and FOMC rate decisions.
     - Entry: Go LONG SPY (or ES/MES) at the market close on trading day t - 1 (the day immediately preceding a scheduled CPI, PPI, NFP, or FOMC announcement day t).
     - Exit: Close the long position at the market close on announcement day t (1-day close-to-close holding window capturing both the 08:30 ET macro release / 14:00 ET FOMC release and the full announcement-day session).
     - Baseline comparison: Contrast announcement days against all non-announcement trading days (and separate CPI, PPI, NFP, and FOMC individually, since FOMC alone was already tested in Group E2).
  2. SECONDARY RULE — FOMC EVEN-WEEK CYCLE (Cieslak, Morse & Vissing-Jorgensen 2019 — HIGH DECAY WARNING):
     - Define FOMC cycle day 0 = scheduled FOMC announcement day; Week 0 = days [-1, +3], Week 1 = [+4, +8], Week 2 = [+9, +13], Week 3 = [+14, +18], Week 4 = [+19, +23], Week 5 = [+24, +28], Week 6 = [+29, +33] (in trading days).
     - Rule: Hold LONG SPY during EVEN FOMC cycle weeks (Weeks 0, 2, 4, 6); hold cash during ODD weeks (Weeks 1, 3, 5).
     - Replication / Decay Warning: Post-2013/2014 OOS replications document sharp attenuation/flattening of the even-vs-odd week wedge — include strictly as a decay audit, NOT an assumed edge.
Timeframes it applies to: Daily close-to-close (1-day hold for Savor & Wilson; 5-day blocks for Cieslak et al.); intraday 1-minute decomposition on SPY (`09:30–16:00 ET` vs overnight `16:00–09:30 ET`) to isolate whether the CPI/PPI/NFP premium accrues pre-open (`08:30 ET` jump) or intraday RTH!
Inputs needed: Exact historical release calendar for CPI, PPI, NFP, and FOMC (2016–2023), SPY 1m RTH bars & official daily close/open (to capture close_{t-1} -> open_t -> close_t).
Parameters the author leaves open: Whether to exclude overlapping/clustered release days, whether to trade intraday-only (`09:30–16:00`) vs full close-to-close (`close_{t-1} -> close_t`), and stop-loss / volatility scaling on high-inflation 2022 CPI shocks (not specified by authors). [Suggestion: test (a) full close_{t-1} -> close_t, (b) overnight close_{t-1} -> open_t around the 08:30 ET release, and (c) RTH-only open_t -> close_t separately for CPI, PPI, NFP, and non-FOMC pooled, on 2016–19 vs 2020–23.]
How the author says to confirm it: Two-sample t-test of excess returns on scheduled announcement days vs non-announcement days, plus Sharpe ratio and year-by-year consistency (and check if risk-free Treasury yields drop on announcement days).
Author's claimed result, if any:
  - Savor & Wilson (1958–2009): Average excess US equity return on scheduled macro announcement days = +11.4 bp/day vs +1.1 bp/day on non-announcement days (>60% of the entire annual equity risk premium earned on announcement days) (author's claim, unverified on 2016–2023 SPY).
  - Cieslak, Morse & Vissing-Jorgensen (1994–2013): Even FOMC weeks averaged ~+12 bp/day (strong t > 2), capturing ~100% of the equity premium vs ~0% in odd weeks — BUT later post-2014 replications show substantial out-of-sample decay toward zero (author's claim + OOS decay caveat).
How it could be measured:
  - Pre-register on SPY 2016–2019 (design) and confirm once on 2020–2023 (confirm), separating (1) CPI+PPI+NFP pooled (excluding FOMC already tested in E2), (2) close_{t-1} -> close_t vs open_t -> close_t (RTH 1m) vs overnight gap, and (3) Cieslak even-vs-odd weeks; evaluate day-level t-stat against SPY's non-announcement drift and net of 1–2 bp SPY/MES round-trip costs.
Conflicts:
  - What is already disproven here: Round 1 Group E2 (FOMC pre-drift, close t-2 -> 14:00 ET) was the ONLY setup to pass (+44.1 bp vs +7.8 bp, t = 2.14, 5/6 yrs positive, fragile). All intraday technical setups (candles, volume, AVWAP, ORB, pivots) failed.
  - What is genuinely different: Extends the macro-risk-resolution thesis beyond 8 FOMC days/yr to ~36 CPI/PPI/NFP days/yr (~44 macro days/yr total), testing whether macro-risk compensation (NOT chart patterns) survives in 2016–2023, while explicitly flagging 2022 inflation-surprise CPI shock risk and Cieslak even-week post-2014 decay.
```

---

### Method 4B.2 — Turn-of-the-Month (`T-1` to `T+3`) & Institutional "Dash for Cash" Month-End Liquidity Cycle (`T-8` to `T-4` vs `T` to `T+3`)

```
Layer: 4 (cross-ref Layer 5 Method 5B.1 linear SPY/MES vs option breakeven)
Method name: Turn-of-the-Month Equity Drift & Institutional "Dash for Cash" Liquidity Cycle
Source: John J. McConnell & Wei Xu, "Equity Returns at the Turn of the Month," Financial Analysts Journal (FAJ), Vol. 64(2), pp. 49–64 (2008; open Purdue working paper); Erkko Etula, Kalle Rinne, Matti Suominen & Lauri Vaittinen, "Dash for Cash: Monthly Market Impact of Institutional Liquidity Needs," Review of Financial Studies (RFS), Vol. 33(1), pp. 75–111 (2020; open Aalto working paper)
What it claims to identify or do: Exploits the recurring monthly institutional cash-management cycle — selling pressure 4 to 8 trading days before month-end to raise cash for payroll/pension/bond settlements, followed by concentrated buying pressure from the last trading day of the month through the third trading day of the new month.
Exact rule:
  1. CLASSIC TURN-OF-THE-MONTH (`ToM`) LONG WINDOW (McConnell & Xu 2008; Lakonishok & Smidt 1988):
     - Let T be the last trading day of calendar month m.
     - Entry: Buy SPY (or ES/MES) at the close of trading day T - 1 (penultimate trading day of month m, so the 4-day return covers trading days T, T+1, T+2, T+3).
     - Exit: Sell at the close of trading day T + 3 (the 3rd trading day of month m + 1).
     - Hold cash on all remaining ~17 trading days of the month (12 trades/year = ~48 trading days/year invested).
  2. TWO-LEG "DASH FOR CASH" INSTITUTIONAL LIQUIDITY CYCLE (Etula, Rinne, Suominen & Vaittinen 2020):
     - Selling-Pressure Window (Institutional Cash Raising): Trading days T - 8 through T - 4 (4 to 8 trading days before month-end T) -> institutions sell assets at >2 bp discount below VWAP (test flat/cash OR tactical short hedge during T-8..T-4).
     - Buying-Pressure / Reversal Window (Capital Redeployment): Trading days T through T + 3 (or T - 3 through T + 3 per Etula et al.'s broader 7-day reversal window) -> institutions buy at ~+4 bp premium above VWAP -> go LONG SPY/MES.
  3. OPTIONAL TREND-REGIME VARIANT (Quantpedia SPY replication note):
     - Optional regime gate: Only take the ToM long leg if Close_{T-1} > SMA_200 (not in McConnell & Xu's base paper; test strictly as a secondary ablation).
Timeframes it applies to: Multi-day calendar cycle (4 trading days/month for McConnell–Xu; 5-day sell + 4-day buy windows for Etula et al.); intraday 1-minute decomposition on SPY can also test whether ToM gains accrue overnight vs intraday RTH (`09:30–16:00 ET`).
Inputs needed: US exchange trading-day calendar (exact trading-day count to/from month-end), SPY daily close / 1m RTH bars.
Parameters the author leaves open: Exact entry timestamp on T - 1 (close vs open of T) and exact optional bear-market filter (not specified in McConnell & Xu 2008). [Suggestion: pre-register strictly on McConnell & Xu's exact canonical 4-day window (close T-1 -> close T+3) and Etula et al.'s exact T-8..T-4 vs T..T+3 windows — ZERO parameter tuning of window offsets to avoid overfitting.]
How the author says to confirm it: Compare mean daily return and Sharpe during [T..T+3] vs all other trading days of the month (rest-of-month ~0% excess return), net of 12 round-trip executions/year (~1–2 bp/round-trip on SPY/MES = ~12–24 bp/yr total friction).
Author's claimed result, if any:
  - McConnell & Xu (1926–2005 CRSP value-weighted): Average daily return during the 4-day ToM window = +0.15% (+15 bp/day), t = 7.81, vs -0.001%/day on all remaining trading days; persisted virtually unchanged in post-publication OOS era 1987–2005 (author's claim, unverified on 2016–2023 SPY).
  - Etula et al. (2020): Institutional sellers pay >2 bp below VWAP during T-8..T-4 and buyers pay +4 bp above VWAP during T..T+3 (author's claim, unverified on 2016–2023 SPY).
  - Quantpedia / modern SPY replications: Low time-in-market (~20%–35%), lower raw CAGR (~2.8%–3.8% unlevered) than buy-and-hold due to cash drag, Sharpe ~0.50–1.04 depending on era and SMA_200 filter; modest compression in recent decades but low turnover keeps friction tiny (unverified).
How it could be measured:
  - On SPY 2016–2019 (design) and 2020–2023 (confirm) separately: compute (a) 4-day ToM excess return over SPY's rest-of-month daily drift, (b) Etula T-8..T-4 vs T..T+3 spread, and (c) intraday-only vs overnight split of ToM returns; test after 1–2 bp/trade SPY/MES costs.
Conflicts:
  - What is already disproven here: All Round 1 intraday price-action/candle/volume/AVWAP/ORB/pivot setups failed.
  - What is genuinely different: Driven by structural institutional payment/settlement cash flows (non-discretionary calendar liquidity), zero chart/indicator inputs, ultra-low turnover (12 trades/yr), and multi-day hold (similar structurally to the passing FOMC drift).
```

---

### Method 4B.3 — Option-Expiration Week (`OpEx`) Drift, Expiration-Day Strike Pinning & Post-OpEx Reversal

```
Layer: 4 (cross-ref Round 1 Layer 1b GEX finding, Layer 5 Method 5B.7, Layer 8 Method 8B.4)
Method name: Monthly Option-Expiration Week (`OpEx`) Return Drift, Expiration-Day Pinning & Post-OpEx Hedge Unwind
Source: Chris Stivers & Licheng Sun, "Returns and Option Activity over the Option-Expiration Week for S&P 100 Stocks," Journal of Banking & Finance, Vol. 37(11), pp. 4226–4240 (2013; open RePEc working paper); Sophie X. Ni, Neil D. Pearson & Allen M. Poteshman, "Stock Price Clustering on Option Expiration Dates," Journal of Financial Economics (JFE), Vol. 78(1), pp. 49–87 (2005); Sophie X. Ni, Neil D. Pearson, Allen M. Poteshman & Joshua S. White, "Does Option Trading Have a Pervasive Impact on Underlying Stock Prices?," Review of Financial Studies (RFS), Vol. 34(4), pp. 1952–1986 (2021; open Illinois working paper)
What it claims to identify or do: Captures systematic positive return drift during standard monthly option-expiration (`OpEx`) week driven by market-maker short-stock hedge unwinding and declining implied uncertainty, plus expiration-day strike pinning and post-OpEx mean-reverting unwinds.
Exact rule:
  1. OPEX-WEEK LONG DRIFT RULE (Stivers & Sun 2013; Quantpedia SPY adaptation):
     - Identify the standard monthly option expiration date (3rd Friday of each calendar month; Thursday if Friday is a market holiday).
     - Entry: Buy SPY (or ES/MES) at the close of the Friday immediately preceding OpEx week (T - 5 trading days before 3rd Friday; i.e., Monday open through Thursday/Friday close of OpEx week).
     - Exit: Close at the close of Thursday (T - 1) or Friday (T, 3rd Friday) of OpEx week (test both Thursday close and Friday close — note monthly SPX AM-settled options settle Friday morning open while SPY/weekly PM options settle Friday 16:00 ET!).
  2. POST-OPEX UNWIND / REVERSAL TEST (Ni, Pearson, Poteshman & White 2021):
     - After monthly OpEx Friday close, option market makers unwind residual delta hedges -> test whether SPY exhibits negative or mean-reverting returns during the week immediately FOLLOWING OpEx (T + 1 through T + 5) relative to OpEx week, especially following large OpEx-week directional moves.
  3. EXPIRATION-DAY STRIKE PINNING FILTER (Ni, Pearson & Poteshman 2005):
     - On 3rd Friday expiration dates, prices of heavily optioned securities cluster abnormally tightly around open-interest-heavy round strikes due to gamma/charm rehedging -> avoid intraday breakout/trend-following entries on SPY on 3rd-Friday afternoons when price sits within a narrow band of a major strike (exact band width for SPY: not specified in 2005 paper, which studied individual stocks; [Suggestion: test |SPY - nearest $1 or $5 strike| <= 0.25% on 3rd Fridays]).
Timeframes it applies to: Monthly calendar cycle (12 OpEx weeks/year; 4–5 trading days per hold); intraday 3rd-Friday pinning check on 1m SPY bars.
Inputs needed: Standard monthly 3rd-Friday OpEx calendar (2016–2023), SPY 1m RTH bars & daily closes (optional: SPY/SPX open interest by strike if testing strike-pinning magnet directly).
Parameters the author leaves open: Exact exit day (Thursday close vs Friday close vs Friday 09:30 open for AM-settled SPX); whether quarterly "Triple/Quadruple Witching" months (Mar/Jun/Sep/Dec) differ from non-quarterly OpEx months (not specified as a separate trading filter in Stivers & Sun). [Suggestion: pre-register strictly on OpEx-week (Fri_{T-5} close -> Fri_T close) vs post-OpEx week (Fri_T close -> Fri_{T+5} close) on 2016–19 vs 2020–23, checking quarterly vs non-quarterly as a secondary diagnostic only.]
How the author says to confirm it: Compare mean OpEx-week return vs non-OpEx weeks (t-test / Newey-West SE) and test whether OpEx-week return minus post-OpEx-week return is significantly positive (indicating temporary hedge-unwind pressure rather than broad market drift).
Author's claimed result, if any:
  - Stivers & Sun (2013): Large-cap optionable S&P 100 stocks exhibit abnormally high returns during monthly OpEx week relative to non-OpEx weeks (t > 2 in historical sample, driven by OMM short-hedge reduction & falling IV) (author's claim, unverified on 2016–2023 SPY).
  - Ni, Pearson & Poteshman (2005): Expiration-day clustering alters optionable stock returns by an average of at least 16.5 bp on expiration dates (author's claim, unverified on 2016–2023 SPY).
  - Modern Decay Caveat: Explosion of weekly and daily 0DTE SPX/SPY options (2022–2023) distributes option expirations across EVERY trading day, potentially diluting the unique 3rd-Friday monthly OpEx effect — directly testable by comparing 2016–2019 (pre-daily-0DTE) vs 2020–2023 (daily-0DTE era)!
How it could be measured:
  - On SPY 2016–2019 (design) and 2020–2023 (confirm): measure excess return of (a) OpEx week vs non-OpEx weeks, (b) Post-OpEx week reversal, and (c) 3rd-Friday intraday range/breakout failure rate vs ordinary Fridays; net of 1–2 bp round-trip cost.
Conflicts:
  - What is already disproven here: Round 1 Layer 1b tested prior-day SqueezeMetrics GEX for intraday late-day momentum / 30m autocorrelation and FAILED on 2022–2025 (only 10 negative-gamma days in 2024–25).
  - What is genuinely different: Tests multi-day calendar OpEx-week institutional hedge-unwind drift and post-OpEx reversal (2016–2023) rather than daily GEX sign conditioning on intraday momentum, and directly diagnoses whether daily 0DTE options erased the monthly OpEx cycle after 2022.
```

---

### Method 4B.4 — Closing-Auction Temporary Price Pressure (`15:55–16:00 ET`) & Overnight Reversal

```
Layer: 4 (cross-ref Layer 0 Method 0.1/0.2 official close vs 15:59 bar, Layer 5 Method 5B.1)
Method name: Closing-Auction Imbalance Price Pressure & Overnight Reversion
Source: Vincent Bogousslavsky & Dmitriy Muravyev, "Who Trades at the Close? Implications for Price Discovery and Liquidity," Journal of Financial Markets (JFM), Vol. 66, 100850 (2023; open SSRN/RePEc working paper); David Cushing & Ananth Madhavan, "Stock Returns and Trading at the Close," Journal of Financial Markets, Vol. 3(1), pp. 45–67 (2000)
What it claims to identify or do: Exploits temporary, non-informational price pressure caused by massive passive-index and ETF Market-on-Close (`MOC`) order imbalances during the final 5–10 minutes (`15:50–16:00 ET`) and closing auction, which largely reverts by the next trading day's open.
Exact rule:
  1. CLOSING-AUCTION DEVIATION PROXY USING 1-MINUTE SPY DATA (Bogousslavsky & Muravyev 2023; Cushing & Madhavan 2000):
     - Because passive index funds and ETFs execute heavily via MOC orders at 16:00 ET, compute the closing-window price pressure return on day t:
       * Proxy A (Closing-auction jump, available in our Layer 0 data where `SPEC` notes last 1m close vs official close median diff = $0.03):
         r_auc(t) = (Close_official(t) - Close_1559(t)) / Close_1559(t)
       * Proxy B (Last-5-minute / Last-10-minute imbalance push, Cushing & Madhavan 2000):
         r_close5(t) = (Close_official(t) - Close_1555(t)) / Close_1555(t)   [or 15:50 -> 16:00 ET]
  2. REVERSAL ENTRY & EXIT RULE (Fading Extreme Closing Imbalance):
     - Trigger: When |r_auc(t)| or |r_close5(t)| exceeds an extreme tail threshold (Bogousslavsky & Muravyev report SPY/large-ETF mean |deviation| = 3.63 bp, 99th pct = 16.32 bp; exact trading cutoff threshold: not specified by authors).
       [Suggestion: test top/bottom decile or |r_close5(t)| > 10 bp / 15 bp, calibrated strictly on 2016–2019!]
     - Entry: Fade the closing push right at the 16:00 ET closing auction (or 15:59:55 ET / 16:00:05 ET post-close ES/MES futures):
       * If r_close5(t) > +threshold (buying imbalance pushed close up) -> SHORT SPY/MES.
       * If r_close5(t) < -threshold (selling imbalance pushed close down) -> LONG SPY/MES.
     - Exit: Cover/exit at the next trading day's open (09:30 ET, or 09:35 ET after opening auction settles) — capturing overnight reversion of temporary closing pressure.
Timeframes it applies to: Final 5–10 minutes (`15:50–16:00 ET`) signal -> overnight hold (`16:00 ET` to `09:30 ET` next morning).
Inputs needed: SPY 1-minute RTH bars (`15:50`, `15:55`, `15:59`), official daily closing auction print (`16:00 ET`), next-day official open (`09:30 ET`); optional NYSE/NASDAQ 15:50 ET MOC imbalance feed for live execution.
Parameters the author leaves open: Exact threshold magnitude on `r_auc(t)` / `r_close5(t)` to clear round-trip spread/slippage; whether to trade both directions or long-only (since overnight SPY has strong positive unconditional drift, shorting overnight fights drift!); exact exit time next morning (`09:30` vs `10:00`). [Suggestion: evaluate LONG-only after negative closing-auction drops vs symmetric long/short separately, measuring excess return over normal overnight SPY drift!]
How the author says to confirm it: Regress next-day overnight return `r_overnight(t+1) = (Open_{t+1} - Close_t) / Close_t` on closing-auction deviation `r_auc(t)` (and `r_close5(t)`) — a statistically significant negative slope confirms temporary price pressure reverting overnight; verify average reversion exceeds ~1–2 bp SPY/MES round-trip cost.
Author's claimed result, if any:
  - Bogousslavsky & Muravyev (2023): Large ETFs (`SPY`, `QQQ`, S&P sector ETFs) exhibit mean absolute closing-auction deviation of 3.63 bp (99th percentile 16.32 bp); auction deviations driven by MOC imbalances largely revert overnight / by the next trading day (author's claim, unverified as an after-cost standalone SPY trading rule).
  - Cushing & Madhavan (2000): Disproportionate share of daily return variance concentrates in the last 5 minutes (`15:55–16:00 ET`) due to institutional immediacy demand, followed by measurable reversal (author's claim, unverified on 2016–2023 SPY).
How it could be measured:
  - On SPY 2016–2019 (design) and 2020–2023 (confirm): regress `r_overnight(t+1)` on `r_close5(t)` and `r_auc(t)`, and test conditional fade rules on extreme closing pushes (`|r_close5|` in top 10% / 5% of trailing 60d), strictly net of realistic MOC/open execution costs (note: `SPEC` Layer 0 already verified our 1m last bar vs official close median diff = `$0.03`!).
Conflicts:
  - What is already disproven here: Round 1 tested generic intraday reversals (owner's 15m rule, candle patterns, volume sequences) and late-day momentum (`layer3_report.txt` FAIL).
  - What is genuinely different: Targets the mechanical 16:00 ET closing-auction liquidity imbalance specifically (NOT intraday chart patterns) and exits at the next open, exploiting a microstructure distortion whose growth accelerated with passive ETF share from 2016–2023!
```

---

### Method 4B.5 — Short-Term Daily Mean Reversion on SPY (`RSI(2)` + `SMA(200)` / `SMA(5)`) & VIX-Conditioned Liquidity-Provision Reversal

```
Layer: 4 (cross-ref Round 1 Method 4.3 IBS parked, Layer 5 Method 5B.1 & 5B.3, Layer 8 Method 8.15 no-stop rule)
Method name: Connors RSI(2) Daily Mean Reversion on SPY & Nagel VIX-Conditioned Reversal Filter
Source: Larry Connors & Cesar Alvarez, Short Term Trading Strategies That Work (TradingMarkets, 2008; exact canonical SPY rules widely replicated in public/open quantitative benchmarks 2008–2023); Stefan Nagel, "Evaporating Liquidity," Review of Financial Studies (RFS), Vol. 25(7), pp. 2005–2039 (2012; open NBER Working Paper 17653)
What it claims to identify or do: Captures sharp 1-to-5-day short-term oversold bounces on SPY inside a primary bull trend (where forced selling temporarily exhausts liquidity), and scales/gates reversal conviction using VIX based on Nagel's proof that short-term liquidity-provision returns spike when VIX is elevated.
Exact rule:
  1. CANONICAL CONNORS RSI(2) LONG-ONLY RULE ON SPY (Connors & Alvarez 2008):
     - Compute daily Close, 200-day Simple Moving Average `SMA_200`, 5-day Simple Moving Average `SMA_5`, and Wilder's 2-period RSI `RSI(2)` on daily closes.
     - Trend Filter: `Close_t > SMA_200(t)` (locks strategy out of prolonged bear-market crashes like 2022).
     - Entry Signal: `RSI(2)_t < 5` (canonical strict variant; also test secondary standard variant `RSI(2)_t < 10`). Buy SPY/MES at the close of day t (or next open t+1).
     - Exit Signal: Close the entire long position on the first day where `Close_t > SMA_5(t)` (canonical exit; alternative published variant: `RSI(2)_t > 70`).
     - Stop-Loss Policy: NO hard price stop-loss (consistent with Sinclair Method 8.15 proving price stops destroy expectancy on mean-reverting setups — though this exposes open-trade tail risk during fast crashes like March 2020!).
  2. NAGEL (2012) VIX-CONDITIONED LIQUIDITY-PROVISION FILTER:
     - Mechanism: Short-term reversal returns are compensation for supplying liquidity when intermediaries are capital-constrained; Nagel proves conditional reversal returns & Sharpe ratios rise steeply with VIX.
     - Computable Conditioning Test: Stratify RSI(2) (and 1-day/3-day negative-return bounce) trades by prior-day VIX regime (e.g., `VIX_{t-1} < 15`, `15–20`, `20–25`, `> 25` — matching frozen Layer 1 volatility buckets in `SPEC`!) to test whether high-VIX oversold dips generate materially higher per-trade excess return than low-VIX dips (exact VIX cutoff for SPY: not specified in Nagel 2012, which runs cross-sectional regressions on VIX).
Timeframes it applies to: Daily bars (typical holding period 2–5 trading days); low trade frequency (`~5%–15%` time in market).
Inputs needed: SPY daily closes (derived cleanly from our Layer 0 1m RTH data), prior-day VIX.
Parameters the author leaves open: Exact RSI(2) calculation convention (Wilder smoothing vs simple 2-day sum), entry cutoff (`< 5` vs `< 10`), entry fill (same-day 15:59 close vs next-day 09:30 open), and Nagel VIX regime threshold. [Suggestion: pre-register strictly on Wilder `RSI(2) < 5` + `Close > SMA_200` + exit `Close > SMA_5` (same-day 15:59 close fill) as the single primary test, with `< 10` and VIX-stratified conditioning as secondary diagnostics.]
How the author says to confirm it: Measure per-trade excess return over SPY's unconditional daily drift, win rate, profit factor, worst open-trade drawdown (especially March 2020!), and trade-level Sharpe across 2016–2019 (design) and 2020–2023 (confirm), net of 1–2 bp/trade SPY/MES costs.
Author's claimed result, if any:
  - Connors & Alvarez (pre-2008) & public 2016–2023 OOS SPY replications: High win rate (~75%–82%), profit factor ~1.4–2.2, low time-in-market (~5%–15%), unlevered CAGR ~3%–6% (lags buy-and-hold due to cash drag, though per-day-invested return is high; 2022 bear market correctly avoided by SMA_200 filter, while March 2020 produced severe open-trade heat before rebounding) (unverified on our exact 2016–2023 harness).
  - Nagel (2012, RFS): Short-term reversal conditional Sharpe ratio rises dramatically with VIX across US equities (1998–2010), peaking during liquidity crises (author's claim, unverified on single-index SPY 2016–2023).
How it could be measured:
  - Run on SPY 2016–2019 and 2020–2023 separately (note: requires 200-day warmup from 2015 or starting evaluation Oct 2016 on 2016–2023 parquet); report trade count, win rate, mean bp/trade vs same-length random SPY holds, max open drawdown, and breakdown by Layer 1 VIX buckets (`<15 / 15-20 / 20-25 / >25`).
Conflicts:
  - What is already disproven here: Round 1 tested 15m intraday reversals (owner's rule lost money after costs on 2016–19; Nison/volume reversals failed) and parked daily IBS (`4.3`).
  - What is genuinely different: Multi-day (2–5 day) daily-bar extreme oversold mean reversion gated by primary trend (`SMA_200`) and VIX liquidity regime — moves are 50–150+ bp (easily clearing 1–2 bp SPY/MES transaction costs, unlike 3–9 bp 15m reversals!), and avoids intraday confirmation lag.
```

---

### Method 4B.6 — Opening-Gap Regimes: Gap Continuation vs Retail-Attention Overnight-Jump Reversal (Asymmetry & Cost-Erosion Audit)

```
Layer: 4 (cross-ref Round 1 `layer4_batch_report.txt` gap-fade FAIL, Round 1 Method 4.24 AVWAP Gap Suite)
Method name: Asymmetric Opening-Gap Continuation vs Attention-Driven Gap-Up Reversal
Source: Guglielmo Maria Caporale, Alex Plastun, Xolani Sibande, Rangan Gupta & Mark E. Wohar, "Price Gap Anomaly in the US Stock Market: The Whole Story," North American Journal of Economics and Finance (NAJEF), Vol. 52, 101134 (2020; open working paper); Henk Berkman, Paul D. Koch, Laura Tuttle & Ying Jenny Zhang, "Paying Attention: Overnight Returns and the Hidden Cost of Buying at the Open," Journal of Financial and Quantitative Analysis (JFQA), Vol. 47(4), pp. 715–741 (2012; open SSRN/RePEc)
What it claims to identify or do: Separates two opposing empirical opening-gap dynamics — broad index opening-gap momentum (continuation from open to close) vs asymmetric intraday reversal following high-attention positive overnight jumps — while explicitly documenting transaction-cost erosion on raw index gap strategies.
Exact rule:
  1. OPENING-GAP CONTINUATION RULE (Caporale, Plastun et al. 2020):
     - Define overnight opening gap on day t: `Gap_t = (Open_t - Close_{t-1}) / Close_{t-1}`.
     - Threshold filter: Identify material opening gaps where `|Gap_t| >= g_min` (Caporale et al. test percentage gap filters; exact single optimal `g_min` for modern SPY: not specified uniformly across all tables -> [Suggestion: test canonical buckets `0.25% <= |Gap| < 0.75%` vs `|Gap| >= 0.75%`]).
     - Entry: Enter at 09:30 ET open IN THE DIRECTION OF THE GAP (LONG if `Gap_t >= +g_min`, SHORT if `Gap_t <= -g_min`).
     - Exit: Close at 16:00 ET same-day close (open-to-close return).
     - Critical Cost Caveat from Authors: While statistically non-random gross of costs, Caporale & Plastun explicitly conclude that transaction costs wipe out net economic profits on broad US indices like the S&P 500!
  2. ASYMMETRIC POSITIVE-GAP REVERSAL RULE (Berkman, Koch, Tuttle & Zhang 2012):
     - Mechanism: Retail/noise buyers react to overnight attention-grabbing news with market-on-open buy orders, temporarily inflating opening prices on POSITIVE gaps (`Gap_t > 0`), whereas short-sale constraints prevent symmetric retail shorting on negative gaps.
     - Testable Asymmetric Rule on SPY: Separate POSITIVE gaps (`Gap_t >= +g_min`, especially following high prior-day volume / news attention) from NEGATIVE gaps (`Gap_t <= -g_min`):
       * Hypothesis: Large POSITIVE gaps reverse intraday (SHORT `09:30 -> 16:00` or `09:30 -> 10:30`), while NEGATIVE gaps exhibit weaker reversal or continuation!
Timeframes it applies to: Intraday (`09:30 ET` open to `16:00 ET` close, plus early-session `09:30–10:30 ET` check) on 1m SPY data.
Inputs needed: SPY official daily close `t-1`, official open `t` (09:30 ET), 1m RTH bars, prior-day RVOL / VIX (as attention/volatility proxy).
Parameters the author leaves open: Exact gap-size threshold `g_min`, exact intraday exit time (first 60m vs 16:00 close), and exact attention-event proxy for SPY (Berkman et al. studied individual stocks via earnings/extreme volume/media). [Suggestion: pre-register a clean 2×2 split on SPY 2016–19 vs 2020–23: Gap Sign (`Up` vs `Down`) × Gap Size (`0.25%–0.75%` vs `>= 0.75%`), testing BOTH open-to-close and open-to-10:30 ET net of costs.]
How the author says to confirm it: Student t-test / Mann-Whitney test of post-gap open-to-close returns against non-gap days AND strict net-of-cost verification (Caporale et al. emphasize gross significance frequently vanishes after costs).
Author's claimed result, if any:
  - Caporale, Plastun et al. (2020, S&P 500 1928–2018): Reject random walk — statistically significant post-gap continuation gross of costs, BUT net profits fail to survive transaction costs on broad US indices (author's claim + cost-failure finding).
  - Berkman et al. (2012, JFQA): High-attention positive overnight returns suffer strong, statistically significant intraday reversals across US equities, creating a hidden cost to buying at the open (author's claim, cross-sectional stocks; unverified on aggregate SPY 2016–2023).
How it could be measured:
  - On SPY 2016–2019 (design) and 2020–2023 (confirm): measure open-to-close and open-to-60m returns across the 2×2 (Up/Down × Small/Large gap) matrix against unconditional SPY intraday drift, strictly after 1–2 bp SPY/MES round-trip costs.
Conflicts:
  - What is already disproven here: Round 1 `layer4_batch_report.txt` tested symmetric gap fade on SPY 2022–25 and FAILED (`2024–25 t = 0.3`).
  - What is genuinely different: Directly tests (a) the OPPOSITE sign (Caporale et al. gap continuation) AND (b) Berkman et al.'s gap-up vs gap-down asymmetry & size-regime split (small vs large gaps), while honestly flagging that Caporale et al. themselves found raw index gap trading fails after costs.
```

---

### Method 4B.7 — VIX-Based Market Timing: Contrarian Extreme VIX Percentiles & Quarterly Variance Risk Premium (`VIX^2 - RV`)

```
Layer: 4 (cross-ref Round 1 Method 3.39 & 4.33, Layer 1 frozen VIX buckets)
Method name: Contrarian Rolling VIX Percentile Timing & Variance Risk Premium (`VIX^2 - RV`) Equity Predictor
Source: Pierre Giot, "Relationships Between Implied Volatility Indexes and Stock Index Returns," Journal of Portfolio Management (JPM), Vol. 31(3), pp. 92–100 (2005; open working paper); Tim Bollerslev, George Tauchen & Hao Zhou, "Expected Stock Returns and Variance Risk Premia," Review of Financial Studies (RFS), Vol. 22(11), pp. 4463–4492 (2009; open Federal Reserve / Duke working paper)
What it claims to identify or do: Uses extreme upper-tail VIX spikes as a contrarian short-term (5- to 20-day) equity buying signal and uses the aggregate Variance Risk Premium (`VIX^2 - RV`) as an intermediate-horizon (1- to 3-month) directional equity risk-premium predictor.
Exact rule:
  1. CONTRARIAN VIX EXTREME PERCENTILE RULE (Giot 2005):
     - At each trading day close t, compute the empirical rolling percentile rank of `VIX_t` over a trailing historical window (Giot sorts VIX into 20 equally spaced rolling 5%-wide buckets — e.g., trailing 2-year / 504-day or expanding window; exact rolling window length in every robustness check: not specified as a single universal number -> [Suggestion: use trailing 252-day or 504-day causal rolling window]).
     - Trigger: When `VIX_t` enters the top bucket (`>= 90th` or `>= 95th` rolling percentile — extreme fear/panic state):
       * Entry: Buy SPY (or ES/MES) at close t (contrarian entry into peak fear).
       * Exit: Hold for fixed horizon `H = 5` trading days (1 week) or `H = 20` trading days (1 month), then exit to cash (or compare against unconditional H-day SPY return).
  2. VARIANCE RISK PREMIUM (`VRP`) EQUITY TIMING RULE (Bollerslev, Tauchen & Zhou 2009):
     - Compute annualized model-free implied variance: `IV_t = (VIX_t / 100)^2` (or monthly variance `VIX_t^2 / 12`).
     - Compute trailing 1-month (21-day) realized variance `RV_t` from 5-minute intraday SPY returns: `RV_t = sum_{i in last 21d} r_{5m,i}^2` (annualized `* 252 / 21`), strictly causal (no look-ahead!).
     - Define `VRP_t = IV_t - RV_t` (or `VIX_t^2 - RV_t` in variance units).
     - Signal: High `VRP_t` (e.g., `VRP_t > trailing median` or top tercile/quartile) predicts higher forward SPY excess returns, peaking at the **quarterly (63-trading-day / 3-month)** horizon (authors explicitly find weak/insignificant predictability at 1-month or shorter horizons!).
Timeframes it applies to: Short-term swing (`5-day` and `20-day` holds for Giot 2005); intermediate swing (`63-day` / 3-month horizon for Bollerslev–Tauchen–Zhou 2009) — NOT intraday 15m/1h.
Inputs needed: Daily VIX close, SPY 5-minute returns (aggregated from our Layer 0 1m RTH data for exact high-frequency `RV_t`), SPY daily closes.
Parameters the author leaves open: Exact rolling window for Giot's 20-percentile VIX rank (`252d` vs `504d` vs expanding); exact binary cutoff for turning BTZ's continuous VRP regression into a long/flat rule; post-entry stop-loss if a crash (e.g., Feb–Mar 2020) continues past the 95th VIX percentile. [Suggestion: pre-register Giot at rolling 504-day `>= 90th` and `>= 95th` VIX percentiles for 5d and 20d holds; test BTZ strictly at 21d and 63d horizons using 5m-derived causal `RV_t`.]
How the author says to confirm it: Newey-West adjusted t-statistics for overlapping H-day returns (mandatory because 5d/20d/63d returns overlap heavily!) plus Campbell–Thompson OOS R^2 for BTZ.
Author's claimed result, if any:
  - Giot (2005, S&P 100 / Nasdaq 100): Extreme upper-percentile VIX regimes are followed by positive, statistically significant 5-day and 20-day forward equity returns (contrarian fear-bottom effect) (author's claim, unverified on 2016–2023 SPY; vulnerable to catching falling knives on initial spike day in crashes).
  - Bollerslev, Tauchen & Zhou (2009, S&P 500 1990–2007): VRP achieves quarterly-horizon in-sample R^2 up to ~15% (t = 2.8–3.5+), outperforming P/E and dividend yield; monthly-horizon R^2 near zero; later post-2008 OOS replications confirm positive sign but attenuated OOS R^2 (author's claim + OOS attenuation note).
How it could be measured:
  - On SPY 2016–2019 (design) and 2020–2023 (confirm): run Newey-West overlapping-horizon regressions and non-overlapping entry tests for Giot (`5d`, `20d`) and BTZ (`21d`, `63d`), checking whether entering on the first day VIX spikes >= 95th pct vs waiting for VIX to turn down reduces March 2020 drawdown.
Conflicts:
  - What is already disproven here: Round 1 found prior-day VIX strongly predicts next-hour MOVE SIZE (Layer 1) but no intraday directional rule passed.
  - What is genuinely different: Multi-day (5–63 day) volatility-risk-premium timing on SPY (zero intraday chart patterns), directly using our 1m SPY data to compute true high-frequency 5m realized variance `RV_t` per Bollerslev–Tauchen–Zhou!
```

---

### Method 4B.8 — Volatility-Managed SPY Scaling (`c_t / RV_t^2`) — In-Sample Alpha vs Real-Time Out-of-Sample Degradation Audit

```
Layer: 4 (cross-ref Layer 6 Method 6.1 `1/sigma` vol targeting, Layer 4 Method 4B.7)
Method name: Moreira–Muir Inverse-Variance Market Timing & Cederburg et al. Real-Time OOS Audit
Source: Alan Moreira & Tyler Muir, "Volatility-Managed Portfolios," Journal of Finance, Vol. 72(4), pp. 1611–1644 (2017; open working paper); Scott Cederburg, Michael S. O'Doherty, Feifei Wang & Xuemin (Sterling) Yan, "On the Performance of Volatility-Managed Portfolios," Journal of Financial Economics (JFE), Vol. 138(1), pp. 95–117 (2020; open working paper)
What it claims to identify or do: Scales exposure to the aggregate equity market (`SPY`) inversely with trailing realized variance (`1 / RV^2`) to harvest the empirical fact that volatility spikes predict high future volatility without proportional increases in expected return — paired with Cederburg et al.'s strict real-time OOS audit proving estimation error in `c_t` can erase OOS gains.
Exact rule:
  1. MOREIRA & MUIR (2017) INVERSE-VARIANCE TIMING FORMULA:
     - At the end of month t, compute realized variance of daily excess SPY returns over month t (with D_t trading days):
       VAR_hat_t = sum_{d=1}^{D_t} R_{d,t}^2
     - Position weight for month t + 1:
       w_t = c_t / VAR_hat_t    (subject to realistic leverage cap w_max, e.g., 1.5x or 2.0x!)
     - CRITICAL REAL-TIME CAUSALITY RULE (Cederburg et al. 2020):
       * NEVER use full-sample unconditional mean variance `c = E[VAR_hat]` (look-ahead bias!).
       * Strictly use recursive/expanding causal constant:
         c_t = (1 / t) * sum_{j=1}^{t} VAR_hat_j
       * Evaluate strictly on Out-of-Sample Sharpe Ratio AND Mean-Variance Certainty Equivalent Return (`CER`):
         CER = mu_OOS - 0.5 * gamma * sigma_OOS^2    (Cederburg et al. benchmark: gamma = 5).
  2. HIGH-FREQUENCY / SHORT-HORIZON VARIANT (using our 1m SPY data):
     - Also test weekly (5-day) or 21-day rolling inverse-variance vs inverse-volatility (`1 / sqrt(VAR_hat_t)`, Round 1 Method 6.1) scaling with a hard leverage cap `w_t in [0, 1.5]`.
Timeframes it applies to: Monthly rebalancing (canonical Moreira–Muir); optional weekly/daily rebalancing ablation.
Inputs needed: SPY daily returns (and 5m returns for high-frequency `VAR_hat_t`), risk-free T-bill rate (for excess returns), recursive expanding mean `c_t`.
Parameters the author leaves open: Maximum leverage cap `w_max` (without a cap, quiet months like 2017 produce extreme >4x leverage that explodes on Volmageddon Feb 2018!), and inverse-variance (`1/sigma^2`) vs inverse-vol (`1/sigma`). [Suggestion: enforce `w_t <= 1.5` (or `<= 1.0` unlevered cash/SPY timing) and compare `1/VAR_hat_t` vs `1/sqrt(VAR_hat_t)` strictly recursively on 2016–19 and 2020–23.]
How the author says to confirm it: Evaluate strictly out-of-sample Sharpe ratio, CER (`gamma = 5`), max drawdown, and net-of-cost spanning alpha over unmanaged buy-and-hold SPY using recursive `c_t` (NOT full-sample `c`).
Author's claimed result, if any:
  - Moreira & Muir (2017, US market factor 1926–2015): Full-sample volatility-managed market portfolio yields large positive spanning alpha and raises Sharpe ratio materially by cutting exposure in high-vol crashes (author's claim, in-sample `c`).
  - Cederburg et al. (2020, JFE — CRITICAL OOS REFUTATION): Once full-sample look-ahead in `c` and combination weights is removed and evaluated strictly out-of-sample on `CER` and Sharpe, volatility-managed equity market timing severely degrades and frequently UNDERPERFORMS passive buy-and-hold! (OOS replication warning — included so Claude does NOT assume Moreira–Muir works out-of-the-box without checking!)
How it could be measured:
  - On SPY 2016–2019 and 2020–2023 separately (with causal 2016+ expanding `c_t` or pre-2016 baseline): compare (a) buy-and-hold SPY, (b) Moreira–Muir `min(w_max, c_t / VAR_hat_t)`, and (c) unlevered `min(1.0, c_t / VAR_hat_t)` on Sharpe, CER (`gamma = 5`), and max drawdown (specifically auditing Feb 2018 & Mar 2020).
Conflicts:
  - What is already disproven here: Round 1 Layer 1 confirmed volatility clustering is strong and real on SPY, while directional setups failed.
  - What is genuinely different: Tests whether pure volatility-state exposure scaling (zero directional signals!) generates positive OOS CER vs buy-and-hold, while explicitly warning via Cederburg et al. (2020) that inverse-variance leverage spikes in calm periods (2017 -> Feb 2018) often destroy real-time OOS utility.
```

---

### Method 4B.9 — Intraday & Non-US-Hours Seasonality: European-Open Overnight Drift (`02:00–03:00 ET`), Last-30-Min Arbitrage Unwind (`15:30–16:00 ET`) & Pre-Holiday Decay Audit

```
Layer: 4 (cross-ref Layer 0 RTH-only SPY data constraint vs MES/ES 24h futures, Round 1 Method 4.30 overnight option decay)
Method name: European-Open ES Overnight Drift (`02:00–03:00 ET`), Last-30-Min Arbitrage Unwind (`15:30–16:00 ET`) & Pre-Holiday Effect
Source: Nina Boyarchenko, Lars C. Larsen & Paul Whelan, "The Overnight Drift," Review of Financial Studies (RFS), Vol. 36(6), pp. 2445–2491 (2023; open NY Fed Staff Report 917); Vincent Bogousslavsky, "The Cross-Section of Intraday and Overnight Returns," Journal of Financial Economics (JFE), Vol. 141(1), pp. 172–194 (2021; open SSRN); Robert A. Ariel, "High Stock Returns before Holidays: Existence and Evidence on Possible Causes," Journal of Finance, Vol. 45(5), pp. 1611–1626 (1990)
What it claims to identify or do: Isolates three distinct clock-driven institutional liquidity/margin windows — the 02:00–03:00 ET European-open ES futures drift, the 15:30–16:00 ET pre-close arbitrage unwind, and the pre-holiday session — with explicit OOS decay warnings for large-cap S&P 500 pre-holiday trading.
Exact rule:
  1. EUROPEAN-OPEN OVERNIGHT DRIFT ON ES/MES FUTURES (Boyarchenko, Larsen & Whelan 2023 — REQUIRES 24h FUTURES DATA, NOT RTH-ONLY SPY):
     - Mechanism: Dealer inventory imbalances accumulated near the US close are absorbed when European equity markets open (`02:00–03:00 ET`).
     - Entry: Buy ES/MES futures at **02:00 ET**.
     - Exit: Close ES/MES futures at **03:00 ET** (1-hour holding window every trading night; note: cannot be tested on RTH-only SPY 1m parquet — requires Databento ES/MES Globex bars, respecting sealed dates `>= 2026-07-10`!).
  2. LAST-30-MINUTE INSTITUTIONAL UNWIND WINDOW (`15:30–16:00 ET`, Bogousslavsky 2021):
     - Mechanism: Margin-constrained arbitrageurs unwind intraday mispricing positions ahead of higher overnight margin charges during the final 30 minutes (`15:30–16:00 ET`).
     - Testable Rule on SPY 1m RTH: Measure unconditional and conditioned (e.g., following strong `09:30–15:30 ET` moves or high VIX) SPY return strictly inside `15:30–16:00 ET` vs rest-of-day 30-min buckets — testing whether `15:30–16:00 ET` exhibits systematic positive drift or systematic mean-reversion of the `09:30–15:30 ET` move (exact SPY-index cutoff: not specified by Bogousslavsky 2021, which focuses on cross-sectional size/illiquidity factors).
  3. PRE-HOLIDAY EFFECT (Ariel 1990 — DECAY AUDIT):
     - Calendar: Trading day immediately preceding all major US exchange holidays (New Year's Day, MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth [added 2022], Independence Day, Labor Day, Thanksgiving, Christmas).
     - Rule: Buy SPY at the close of day `H - 2` (2 trading days before the holiday) and exit at the close of pre-holiday day `H - 1` (capturing the pre-holiday session close-to-close; also test `open -> close` on `H - 1`).
     - Critical Post-1990 Decay Warning: Later replications (e.g., Autore et al.) report that the large-cap S&P 500 pre-holiday anomaly largely decayed/vanished post-1990 (surviving mainly in illiquid small-caps) — test strictly as a quick audit!
Timeframes it applies to: `02:00–03:00 ET` (1h overnight ES/MES); `15:30–16:00 ET` (30m RTH SPY); 1-day close-to-close (`~8–9` pre-holiday days/year).
Inputs needed: ES/MES Globex 1m bars (for Boyarchenko et al. ONLY); SPY 1m RTH bars & US exchange holiday calendar (for Bogousslavsky `15:30–16:00` and Ariel pre-holiday).
Parameters the author leaves open: Exact cost-filtered conditioning on `02:00–03:00 ET` (note: `+1.48 bp/day` gross vs MES `~0.5–1.0 bp` round-trip cost is razor-thin unless conditioned on prior-day US closing imbalance or day-of-week!); exact conditioning for `15:30–16:00 ET` on single-index SPY. [Suggestion: check Boyarchenko `02:00–03:00 ET` gross AND net of realistic Globex ES/MES spread; for SPY RTH 1m, audit all thirteen 30-min RTH clock buckets `09:30..16:00` on 2016–19 vs 2020–23.]
How the author says to confirm it: Day-level t-test of mean return inside the exact clock window vs zero and vs all other clock buckets, strictly net of bid-ask spread + commissions (`~0.5–1.5 bp` round-trip).
Author's claimed result, if any:
  - Boyarchenko, Larsen & Whelan (2023, RFS / NY Fed): S&P 500 E-mini futures earn ~+1.48 bp/day (~3.7% annualized) strictly during the 02:00–03:00 ET European-open hour (author's claim, gross of execution spread; unverified on 2016–2023 MES after costs).
  - Bogousslavsky (2021, JFE): Cross-sectional size/illiquidity premiums concentrate heavily in the 15:30–16:00 ET unwind window (author's claim, cross-sectional stocks; unverified on aggregate SPY).
  - Ariel (1990, JF, 1963–1982): Pre-holiday days averaged 9x–14x ordinary daily returns (>35% of total annual return in 8 days/yr), BUT post-1990 replications find large-cap S&P 500 pre-holiday edge largely disappeared (author's claim + documented decay).
How it could be measured:
  - SPY 1m RTH 2016–19 vs 2020–23: (a) 30-minute clock-bucket profile (`09:30–16:00`), specifically testing `15:30–16:00 ET` unconditional and conditioned on `09:30–15:30` return; (b) Ariel pre-holiday day excess return over ordinary days.
  - ES/MES Globex (if pulled from local historical store < 2026-07-10): test `02:00–03:00 ET` gross and net of 1-tick ES/MES spread.
Conflicts:
  - What is already disproven here: Round 1 `SPEC` Layer 9 noted the owner's manual SPX trades outside US hours lost heavily on average (`-$107/pos` overall, `NO_SPX_OUTSIDE_US_HOURS` frozen in Layer 6) — if Boyarchenko's `02:00–03:00 ET` drift is ever tested, it MUST be automated on liquid ES/MES (never manual SPX options!) and verified after Globex spread.
  - What is genuinely different: Purely clock/institutional-settlement driven (NOT Heston–Korajczyk–Sadka return-autocorrelation periodicity, which Claude's helpers are already reading).
```

---

### Method 4B.10 — Leveraged-ETF (`LETF`) End-of-Day Rebalancing Flow (`15:00–16:00 ET`) & Capital-Flow Attenuation Audit

```
Layer: 4 (cross-ref Round 1 Method 4.6 LETF rebalancing, Round 1 `layer3_report.txt` late-day momentum FAIL, Layer 4 Method 4B.4 closing auction)
Method name: Leveraged/Inverse ETF End-of-Day Mechanical Rebalancing Flow (`15:00–16:00 ET`) & Attenuation Guard
Source: Minder Cheng & Ananth Madhavan, "The Dynamics of Leveraged and Inverse Exchange-Traded Funds," Journal of Investment Management, Vol. 7(4), pp. 43–62 (2009); Tuğkan Tüzün, "Are Leveraged and Inverse ETFs the New Portfolio Insurers?," Federal Reserve Board FEDS Working Paper 2013-48 / 2014; Pauline Shum, Walid Hejazi, Edgar Haryanto & Arthur Rodier, "Intraday Share Price Volatility and Leveraged ETF Rebalancing," Review of Finance, Vol. 20(6), pp. 2379–2409 (2016); Ivan T. Ivanov & Stephen L. Lenkey, "Do Leveraged ETFs Really Amplify Late-Day Returns and Volatility?," Journal of Financial Markets, Vol. 38, pp. 1–24 (2018; open SEC DERA / Fed working paper)
What it claims to identify or do: Quantifies the exact mechanical late-day (`15:00–16:00 ET`) buying/selling pressure generated by 2x/3x bull and bear S&P 500 leveraged ETFs (`SSO`, `UPRO`, `SDS`, `SPXU`) after large intraday moves — paired with Ivanov & Lenkey's SEC/Fed refutation showing real-world ETF capital flows shrink actual S&P 500 price impact below 1 bp.
Exact rule:
  1. EXACT MECHANICAL REBALANCING DEMAND FORMULA (Cheng & Madhavan 2009; Tuzun 2014):
     - For a leveraged or inverse ETF with start-of-day AUM `A_0`, daily leverage multiplier `beta` (e.g., `+2`, `+3`, `-2`, `-3`), and intraday underlying return `r_day(t) = (P_t - Close_{t-1}) / Close_{t-1}` measured at `t = 15:00 ET` (or `15:30` / `15:45 ET`):
       Required_Rebal_Notional(t) = A_0 * (beta^2 - beta) * r_day(t)
       * Crucial Property: Because `beta^2 - beta > 0` for EVERY leveraged (`+2 -> 2`, `+3 -> 6`) AND EVERY inverse (`-1 -> 2`, `-2 -> 6`, `-3 -> 12`) ETF, BOTH bull AND bear LETFs MUST rebalance in the **SAME direction as `r_day(t)`** (buy when SPY is up, sell when SPY is down!).
     - Aggregate across all S&P 500 LETFs: `Total_Rebal_Demand(t) = sum_k A_{0,k} * (beta_k^2 - beta_k) * r_day(t)`.
  2. LATE-DAY FLOW-THRESHOLD SETUP (Tuzun 2014; Shum et al. 2016):
     - Trigger: Only on extreme move days where `|r_day(15:00)|` (or `|r_day(15:45)|`) exceeds a large stress threshold (e.g., `|r_day| >= 1.5%` or `>= 2.0%`, where mechanical LETF rebalancing demand reaches billions of dollars — exact universal `%` cutoff across eras: not specified because dollar impact scales with `Total_LETF_AUM / SPY_daily_volume`).
     - Entry: Enter at `15:00 ET` (or `15:45 ET`) IN THE DIRECTION OF `r_day(t)` (pro-cyclical momentum into 16:00 ET close) — OR test post-close overnight reversal (16:00 -> next 09:30 open) if rebalancing creates temporary closing-auction overshoot (linking to Method 4B.4!).
     - Exit: Close at `16:00 ET` (momentum leg) or `09:30 ET` next morning (reversal leg).
  3. CRITICAL REFUTATION / ATTENUATION CHECK (Ivanov & Lenkey 2018, SEC DERA / JFM):
     - Real-world ETF creation/redemption capital flows frequently offset mechanical daily rebalancing demand, AND transparent pre-announced `15:45–16:00 ET` rebalancing is front-run/absorbed by liquidity providers -> actual S&P 500 price impact is often `< 1 bp` (below transaction costs!).
Timeframes it applies to: Late-day intraday (`15:00–16:00 ET` or `15:45–16:00 ET`) on SPY 1m data, plus optional overnight reversal (`16:00 -> 09:30 ET`).
Inputs needed: SPY 1m RTH bars (`09:30`, `15:00`, `15:30`, `15:45`, `16:00`), prior official close; optional daily AUM of `SSO/UPRO/SDS/SPXU` if computing exact dollar rebalancing demand.
Parameters the author leaves open: Exact intraday move threshold (`1.0%`, `1.5%`, `2.0%`) and exact entry timestamp (`15:00` vs `15:30` vs `15:45 ET`). [Suggestion: pre-register strictly on `|r_day(15:30)| >= 1.5%` and `>= 2.0%`, testing BOTH `15:30 -> 16:00` continuation AND `15:45 -> 16:00` continuation vs `16:00 -> 09:30` reversal on 2016–19 vs 2020–23.]
How the author says to confirm it: Regress `15:45–16:00 ET` (and `15:00–16:00 ET`) SPY return on `r_day(t)` specifically on extreme-move days (`|r_day| >= 1.5%`), checking whether net-of-cost return exceeds ~1–2 bp SPY/MES round-trip spread (Ivanov & Lenkey warn statistical significance with `< 1 bp` economic effect is untradeable!).
Author's claimed result, if any:
  - Tuzun (2014) & Shum et al. (2016): Document statistically significant late-day (`15:45–16:00`) volatility amplification and pro-cyclical price pressure during high-stress crisis periods (2008–2009, 2011) (author's claim, unverified on 2016–2023 SPY).
  - Ivanov & Lenkey (2018, JFM): Capital flows neutralize a substantial share of mechanical rebalancing; economic price impact on broad S&P 500 averages `< 1 bp` and has declined as liquidity providers anticipate the predictable close flow (replication refutation).
How it could be measured:
  - On SPY 2016–2019 and 2020–2023 separately: filter strictly to large intraday move days (`|r_day(15:30)| >= 1.5%` and `>= 2.0%`) and compare `15:30 -> 16:00` continuation vs `15:45 -> 16:00` continuation vs overnight reversal (`16:00 -> 09:30`), strictly after costs.
Conflicts:
  - What is already disproven here: Round 1 `layer3_report.txt` tested unconditional late-day momentum (`Gao et al.` style) and FAILED (`no variant t >= 2.6 on 2022–23; 2024–25 -0.19 bp/day`).
  - What is genuinely different: Restricts strictly to extreme-tail intraday move days where `beta^2 - beta` LETF mechanical rebalancing is largest (`|r_day| >= 1.5%–2.0%`) AND explicitly tests the Ivanov–Lenkey `< 1 bp` null hypothesis and overnight-reversal flip rather than assuming unconditional late-day momentum works.
```


---

## PART II — PRICE-STRUCTURE & SWING-TRADING TEMPLATES (ADAM GRIMES, 2012)

> **Source Verification Note:** The 234-page PDF copy of *The Art and Science of Technical Analysis* initially uploaded was truncated (missing Chapters 3–10 & 12). All methods below (`4B.11–4B.16`, `5B.8–5B.10`, `8B.6–8B.9`) were extracted directly from the owner's complete Wiley EPUB edition (`2012`, Chapters 1–12 + Appendices A–C, including visual verification of `Table 7.1`).

---

### Method 4B.11 — Failure Test (Wyckoff Spring / Upthrust / Sperandeo 2B with Strict Hard Stop & 1–3 Bar Rejection Filter)

```
Layer: 4 (cross-ref Round 1 Crabel upthrust/spring FAIL, Layer 5 Method 5B.8 stop placement, Layer 8 Method 8B.7 early failure exit)
Method name: Failure Test (Wyckoff Spring / Upthrust / Sperandeo 2B Countertrend Reversal with 1–3 Bar Rejection Gate)
Source: Adam Grimes, The Art and Science of Technical Analysis: Market Structure, Price Action, and Trading Strategies, Wiley Trading (2012), Ch. 1 (p. 67 spring excursion), Ch. 4 ("Support and Resistance in Action"), Ch. 5 ("Failure Test of Breakout Level", "Last Gasp"), Ch. 6 ("Failure Test"), Ch. 10 ("Failure Test", "Failure Test Failures")
What it claims to identify or do: Captures short-lived stop-hunting probes beyond clearly visible support or resistance levels that lack institutional follow-through and snap back inside the level, trapping breakout traders and yielding asymmetric countertrend reversals with an unambiguous stop level.
Exact rule:
  1. PREREQUISITE CONTEXT (Ch. 5 "Last Gasp" & Ch. 6 "Failure Test"):
     - Either (a) a mature, overextended trend (typically accompanied by momentum divergence on the trading timeframe), OR (b) an extended consolidation tight against S/R where breakout traders are primed to enter ("Last Gasp" trap).
     - Level must be clearly visible to market participants (multiple prior tests, obvious swing pivot extreme, or prior session HOD/LOD).
  2. TRIGGER (SHORT; LONG IS EXACTLY SYMMETRICAL):
     - Price trades beyond a clearly defined resistance level (penetrating resting stops) but lacks conviction beyond the level.
     - Price immediately reverses on the SAME bar or the FOLLOWING bar and closes back BELOW resistance (Ch. 5 working rule of thumb: no more than `2–3` bars outside the breakout level before strong reversal close back inside; Ch. 1 notes classic intraday/swing spring excursion lasts `< 1/4` of the bar timeframe).
     - Enter SHORT on the CLOSE of the bar that closes back inside (below) resistance.
  3. HARD STOP & RE-ENTRY PROTOCOL:
     - Place hard stop just beyond the absolute extreme reached during the probe beyond the level (if the prior bar set the extreme high and the current bar closed back inside, stop goes beyond the PRIOR bar's extreme).
     - NEVER add to a losing failure test; respect the stop unconditionally.
     - One-time Re-Entry Rule: If stopped out on a new extreme that immediately closes back inside the level on the same or very next bar (a higher-timeframe failure test), re-enter on the second failure. Size BOTH entries smaller so combined risk of both attempts does not significantly exceed 1 standard trade risk `R`.
  4. IMMEDIATE PRICE-REJECTION VALIDATION:
     - Successful failure tests move sharply away from the level and become profitable within `1–3` bars. If price instead consolidates near the level for `2–3` bars without reaching the first target (`1R`), treat as an impending breakout failure and reduce or exit (Method 8B.7).
Timeframes it applies to: All liquid markets and timeframes; Grimes explicitly recommends `2–3` day to `2` week swing timeframes (daily/HTF bars) to escape intraday HFT noise and arbitrary intraday bar-close artifacts (Ch. 1 & Ch. 8).
Inputs needed: OHLC bars on trading timeframe (daily or intraday), objectively defined visible swing high/low S/R pivots (from frozen Layer 2), optional Modified `3/10/16` SMA MACD (Method 5B.10) for momentum-divergence precondition.
Parameters the author leaves open: Exact lookback defining a "clearly visible" S/R pivot, exact minimum/maximum penetration depth beyond S/R, exact number of ticks/ATR buffer beyond the probe extreme for the hard stop, and exact split fraction when reserving risk for the 2nd re-entry (`not specified`). [Suggestion: define visible S/R as 20-day / 50-day or prior-session extreme with >= 2 prior touches; require bar high > S/R and close < S/R within <= 2 bars; test strictly on SPY daily bars first before intraday 30m/1h.]
How the author says to confirm it: Confirm immediate price rejection away from S/R within `1–3` bars (profitability without hovering near the broken level); verify that S/R levels beat randomly drawn hidden-bar lines ("Dark Secret of Support and Resistance", Ch. 4).
Author's claimed result, if any: Grimes calls Failure Test the simplest, most clearly defined of his eight templates and notes it is a 100-year-old Wyckoff / Sperandeo "2B" edge, while warning overnight gap risk can exceed stops and most winners yield `1R` partials rather than full trend reversals (no aggregate win-rate or return table reported — author's claim, unverified).
How it could be measured:
  - On SPY daily bars (`2016–19` design -> `2020–23` confirm) and separately on `30m/1h` RTH bars: tag probes above rolling `N`-bar swing highs (or below lows) that close back inside within `1–2` bars, enter at close with hard stop at probe extreme, apply `1–3` bar rejection/time-stop rule, and benchmark vs random entries matched for holding period and ATR risk.
Conflicts:
  - What is already disproven here: Directly resembles Round 1's disproven **Crabel strict 4-rule upthrust/spring** (`2016–19` passed, `2020–23` FAILED at `+2.1 pts, t = 0.67`) and **Nison 15m reversal candles** (`-7 pts` confirmed).
  - What is genuinely different: (1) Requires explicit multi-test S/R violation + close back inside (`<= 2–3` bars) rather than candle shape alone; (2) adds mature-trend / pre-breakout-trap context; (3) adds the `1–3` bar non-consolidation early exit and 1-time split-risk re-entry rule; (4) targets **daily swing** (`2–14` day) horizons rather than noisy 15m SPY bars. Must still be treated with high skepticism on intraday SPY given Crabel's `2020–23` failure!
```

---

### Method 4B.12 — Impulse-Qualified Pullback (Simple Support/LTF-Breakout Entry, MACD Fast-Line Hook & Two-Legged Complex Pullback)

```
Layer: 4 (cross-ref Layer 4 Method 4B.15 Keltner pullback, Layer 5 Method 5B.9 MMO target & 5B.10 MACD, Layer 8 Method 8B.6–8B.7)
Method name: Impulse-Qualified Pullback (Simple Pullback, LTF Breakout Trigger, MACD Fast-Line Hook & Complex ABCD Pullback)
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 3 ("Pullbacks", "Characteristics of Winning Pullbacks", "Common Characteristics of Failed Pullbacks"), Ch. 6 ("Pullback, Buying Support or Shorting Resistance", "Pullback, Entering Lower Time Frame Breakout", "Trading Complex Pullbacks"), Ch. 7 ("Fast Line Pop", "Fast Line Hook", "Position of the Slow Line", "Higher Time Frame Pullbacks"), Ch. 10 ("Trend Continuation")
What it claims to identify or do: Enters established trends on low-volatility countertrend retracements following a confirmed directional impulse leg, filtering out overextended climaxes, late-stage trends, and equilibrium chop, while handling two-legged complex pullbacks (`ABCD`) that stop out naive trend traders.
Exact rule:
  1. TREND & IMPULSE PREREQUISITES (ALL REQUIRED — Ch. 3, Ch. 6, Ch. 7):
     - Preceding setup leg must show strong directional impulse, quantified by EITHER:
       (a) Modified `3/10/16` SMA MACD fast line (`SMA_3 - SMA_10`) hitting a significant new extreme — Grimes suggests top/bottom decile (`>= 90th` or `<= 10th` percentile) over a `40-bar` rolling window ("Fast Line Pop", Ch. 7), OR
       (b) Price closing outside Modified Keltner Channels (`20 EMA ± 2.25 ATR`, Method 4B.15).
     - NO momentum divergence on the setup leg (new price extreme must be accompanied by new/matching MACD momentum extreme).
     - NOT after a buying/selling climax (parabolic acceleration + multiple Keltner free bars — veto simple pullbacks; wait for a complex pullback instead!).
     - Trend Maturity Gate: Prefer 1st or 2nd trend leg; avoid 3rd+ leg (Ch. 6 notes intraday equity-index products rarely trend beyond `3` legs; Ch. 7 explicitly filters "Market is not on the third or later trend leg").
     - Pullback Character: Reduced bar ranges / lower countertrend activity (note: Grimes explicitly states lighter volume is common but is NOT the distinguishing feature — smaller bar ranges and absence of sharp countertrend momentum are!). Typical retracement depth `25%–75%` (centered `~50%`) of setup leg. Avoid pullbacks with `>= 3` tests of support (lower highs into support signal impending failure).
  2. THREE ENTRY TRIGGERS (CHOOSE ONE CONSISTENTLY):
     - Trigger A — Failure-Test Flush in Pullback (Ch. 6 Fig. 6.4A): Draw sloping parallel channel around pullback; enter when price briefly pierces pullback support (lower-TF climax washout) and immediately recovers back inside the channel within a few bars.
     - Trigger B — Lower-Timeframe (`LTF`) Breakout Entry (Ch. 6 Fig. 6.9): Enter on a breakout out of pullback resistance on a `3–5×` lower timeframe (e.g., `1m/5m`, `10m/30m`, `78m/daily`, `daily/weekly`), OR on trading-TF breakout above `2–3` equal bar highs/lows (Grimes warns naive prior-1-bar high breakouts are "hit or miss").
     - Trigger C — Systematic MACD Fast-Line Hook (Ch. 7 Figs. 7.18 & 7.20): After price penetrates/closes outside the Keltner channel (with no momentum divergence), enter on the close of the first bar that hooks the `3/10/16` MACD fast line back in the trend direction — optionally conditioned on fast/slow disagreement (slow `16`-bar line extended above zero while fast line has pulled back below zero for longs; reversed for shorts).
  3. COMPLEX PULLBACK (`ABCD`) VARIANT (Ch. 3 Fig. 3.11 & Ch. 6):
     - Two distinct countertrend legs separated by an aborted trend-resumption bounce (either visible as `ABCD` on trading TF, or "hidden" as `1–2` with-trend candles inside a pullback).
     - Alternation tendency: extended trends tend to alternate simple and complex pullbacks; complex pullbacks also allow re-entry after a small climax where simple pullbacks are forbidden.
     - Second countertrend leg often terminates near its own `AB = CD` Measured Move Objective; stop just beyond the termination of the 2nd leg is much cleaner than in simple pullbacks.
  4. EARLY FAILURE SIGNALS (Ch. 3):
     - Pullback fails via: (1) going flat sideways for `4–5` bars with no resumption (scratch), (2) sharp countertrend bar breaking out the wrong side, or (3) stalling/failing at the prior setup-leg pivot extreme.
Timeframes it applies to: Daily/weekly swing trades (primary recommendation) and paired intraday MTF frames (`1m/5m`, `10m/30m`, `78m/daily` — factor `3–5×` between frames); explicit warning that intraday index futures/ETFs rarely exceed `3` trend legs.
Inputs needed: Trading-TF and LTF OHLC bars, `20-EMA ± 2.25 ATR` Keltner channels, Modified `3/10/16` SMA MACD, rolling `40-bar` MACD percentile, swing pivots (`A, B, C`).
Parameters the author leaves open: Exact ATR lookback for Keltner (`not specified`), exact bar-range contraction threshold for "reduced activity" (`not specified`), exact pullback max bar count before "flat" (`4–5` bars cited as example in Fig. 3.20, not hard universal cutoff), exact LTF breakout lookback (`not specified`), and exact sizing rule when re-entering a complex pullback right after stopping out of a simple pullback (`not specified`). [Suggestion: test Trigger C (fully mechanical `3/10/16` MACD Fast-Line Hook after `2.25 ATR` Keltner close, filtered by 40-bar MACD decile and no divergence) on SPY daily and 1h/30m bars first before coding discretionary sloping channels.]
How the author says to confirm it: Confirm alignment with Higher Time Frame (`3–5×` higher TF not overextended outside Keltner channel and not in opposing trend), absence of sharp countertrend momentum on pullback, and continuation past prior pivot toward `AB = CD` MMO.
Author's claimed result, if any: Grimes describes pullbacks as the single most robust discretionary trend pattern in his toolkit (no aggregate win-rate or CAGR table published — author's claim, unverified).
How it could be measured:
  - Pre-register Trigger C (mechanical `3/10/16` MACD Fast-Line Hook + `20-EMA ± 2.25 ATR` prior band close + `40-bar` MACD top/bottom decile + no divergence + `< 3` legs) on SPY daily (`2016–19` vs `2020–23`) and `30m/1h`, comparing simple vs complex pullback expectancy, net of costs, against unconditional MA-pullback entries (which Grimes states have zero edge!).
Conflicts:
  - What is already disproven here: Round 1 disproved **VWAP trend**, **Shannon AVWAP cross** (`1h +3.1 pts, t = 1.24`), and **volume sequences** (`-3.5` to `-4.2 pts`).
  - What is genuinely different: Grimes explicitly rejects volume-sequence rules and moving-average touch entries ("no inherent edge to simply executing at a moving average"), substituting a quantified **prior momentum impulse** (`40-bar` MACD decile or `2.25 ATR` band penetration) + **non-climax / `< 3`-leg cap** + **complex pullback (`ABCD`)** structure.
```

---

### Method 4B.13 — The Anti (First Pullback After Trend-Change Impulse — Modified `3/10/16` MACD Counter-Slope Setup)

```
Layer: 4 (cross-ref Layer 4 Method 4B.12 pullback triggers & 4B.16 climax filter, Layer 5 Method 5B.9 MMO & 5B.10 MACD, Layer 8 Method 8B.6 partial exit)
Method name: The Anti (First Controlled Pullback Following a Confirmed Trend-Breaking Impulse — `3/10/16` MACD Counter-Slope Pattern)
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 6 ("The Anti", direct `30-minute SPY` Figure 6.14 worked example), Ch. 10 ("The Anti", "Anti Failures"), Appendix B (`3/10/16` Modified SMA MACD). (Pattern name and indicator concept adapted from Linda Raschke, Street Smarts, 1996.)
What it claims to identify or do: Provides a strictly structured, non-knife-catching entry into potential trend reversals by waiting for the prior trend to show exhaustion AND suffer a genuine momentum-breaking countertrend impulse leg before entering on the first controlled pullback in the new direction.
Exact rule:
  1. STAGE 1 — PRIOR TREND EXHAUSTION PRECONDITION (Ch. 6 & Ch. 10):
     - Existing trend shows a legitimate reason to expect termination: (a) overextension / climax gap above upper `2.25 ATR` Keltner channel (as in SPY 30m Fig. 6.14), (b) momentum divergence on successive thrusts, (c) double top/bottom unable to extend, or (d) a Failure Test (Method 4B.11).
  2. STAGE 2 — CHANGE OF CHARACTER (TREND-BREAKING IMPULSE LEG):
     - Market produces a sharp countertrend impulse leg that is LONGER in both price and time than prior countertrend swings in the old trend.
     - Momentum Confirmation: Modified `3/10/16` SMA MACD fast line (`SMA_3 - SMA_10`) registers a significant new extreme OPPOSITE the old trend (e.g., significant new low in an uptrend), causing the `16`-bar slow line (`SMA_16(Fast)`) to roll over in the new direction.
  3. STAGE 3 — FIRST PULLBACK ENTRY ("ANTI" COUNTER-SLOPE):
     - Price stages a weak, controlled first pullback against the Stage 2 impulse leg.
     - Indicator Signature (Raschke/Grimes "Anti"): The MACD slow line (`16`-bar) is now sloping in the NEW trend direction, while the fast line (`3/10`) hooks temporarily AGAINST the slow line during the pullback (short-term momentum opposing newly shifted intermediate momentum).
     - Entry Trigger: Enter in the direction of the Stage 2 impulse via EITHER (a) a lower-timeframe breakout out of the pullback (Grimes notes breakout entry has slightly better edge in Anti setups than in normal pullbacks), OR (b) pullback S/R entry, OR (c) conservative entry anywhere inside the weak pullback against the prior trend extreme stop.
  4. STOP & PROFIT TARGET (COUNTERTREND DISCIPLINE):
     - Conservative Hard Stop: Just beyond the prior trend extreme (absolute invalidation of reversal thesis; MUST be respected without exception). Aggressive option: beyond the pullback pivot.
     - Profit Management: Because countertrend moves frequently exhaust at the `AB = CD` Measured Move Objective (converting into a complex pullback of the OLD trend!), exit `33%–66%` of position at the first target (`1R` or `MMO`), move stop to breakeven on the remainder, and watch price action closely at `MMO` for continuation vs complex-consolidation reversal.
Timeframes it applies to: All timeframes; Grimes specifically illustrates a Sell Anti on **`30-minute SPY` bars** (Fig. 6.14) and notes the pattern is "especially powerful for intraday traders when combined with time-of-day influences," as well as on daily/weekly charts.
Inputs needed: OHLC bars (`30m` SPY or daily SPY), Modified `3/10/16` SMA MACD (`Fast`, `Slow`, slope of both), `20-EMA ± 2.25 ATR` Keltner channel (Stage 1 overextension check), swing highs/lows for `AB = CD` MMO and Stage 2 swing-length comparison.
Parameters the author leaves open: Exact lookback window for "significant new MACD extreme" (`40` bars suggested in Ch. 7), exact minimum ratio by which Stage 2 swing must exceed prior countertrend swings (`not specified`), exact bar count or retracement cap defining a "weak/controlled" Stage 3 pullback (`not specified`), and exact `TOD` windows for intraday SPY (`not specified` — can cross-check against frozen Layer 1 TOD RV!). [Suggestion: mechanize Stage 2 as `Fast` hitting 40-bar extreme after prior opposite-side Keltner close, flipping `Slow` slope; Stage 3 = `1–5` bars where `Fast` slopes opposite `Slow` while retracing `< 62%` of Stage 2 leg; trigger on first bar `Fast` hooks back with `Slow` or breaks prior LTF pullback pivot.]
How the author says to confirm it: Stage 3 pullback must be visibly weak/reluctant (smaller bars, no sharp re-acceleration toward old extreme); failure modes to exit immediately on (Ch. 10 "Anti Failures") are prolonged sideways consolidation, stalling at prior swing extreme, or sharp momentum returning in the old trend's direction.
Author's claimed result, if any: Grimes describes The Anti as one of his most powerful and reliable structured reversal patterns across all timeframes (no aggregate backtest statistics published — author's claim, unverified).
How it could be measured:
  - Test the exact mechanized 3-stage `3/10/16` MACD Anti rule on **`30m` SPY** (matching Grimes Fig. 6.14!) and **daily SPY** across `2016–19` (design) -> `2020–23` (confirm), evaluating both raw reversal expectancy to `MMO`/`1R` and whether conditioning on frozen Layer 1 TOD volatility regimes improves post-cost Sharpe.
Conflicts:
  - What is already disproven here: Round 1 disproved **owner's 15m reversal rule** (`-0.38 bp` after costs on `2016–19`) and **Nison single-bar reversal candles** (`-7 pts` on `15m`).
  - What is genuinely different: Explicitly FORBIDS fading an extended move or catching the turning bar! Requires (1) prior overextension/climax, (2) a confirmed trend-breaking impulse leg that flips `3/10/16` MACD `Slow` slope, and (3) entry ONLY on the *first weak pullback* — directly solving the premature countertrend-fade failure mode.
```

---

### Method 4B.14 — Breakout Trilogy: Tight Pre-Breakout Base (`< 25%` Height), First Post-Breakout Pullback & Failed-Breakout Pullback Reversal

```
Layer: 4 (cross-ref Round 1 Crabel ORB FAIL & pivot FAIL, Layer 5 Method 5B.8 limit-order adverse selection, Layer 8 Method 8B.6)
Method name: Structured Breakout Trilogy (Pre-Breakout Tight Base `< 25%`, Post-Breakout First Pullback & Failed-Breakout Failure Pullback)
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 5 ("Breakout Trade: Trading Range to Trend", "Patterns Preceding Good Breakouts", "Characteristic Patterns at Good Breakouts", "Patterns Following Good Breakouts", "Patterns of Failed Breakouts", "Failure Pullback"), Ch. 6 ("Breakouts, Entering in the Preceding Base", "Breakouts, Entering on First Pullback Following", "Failed Breakouts"), Ch. 10 ("Trading at Support and Resistance", "Breakout Failures")
What it claims to identify or do: Replaces naive raw breakout chasing — noting explicitly that **"most breakouts fail"** and that Turtle-style 20/55-day channel breaks suffer severe noise/slippage on swing horizons — with three structured pre-, post-, and failed-breakout templates built around visible multi-test levels.
Exact rule:
  1. BREAKOUT LEVEL QUALIFICATION (Ch. 5 & Ch. 6):
     - S/R must be obvious and cleanly tested multiple times WITHOUT prolonged prior penetrations that already expended breakout energy (brief springs/upthrusts OK).
     - Distinguish valid breakouts by: (a) instantaneous bar-range volatility expansion (`Range_t / AvgRange`), (b) immediate follow-through ("immediate satisfaction"), and (c) **negative slippage as confirmation** — Grimes notes receiving *positive slippage* (easy fill below breakout price) warns of excess opposing supply and impending breakout failure!
     - Gaps through clean breakout levels ("gap and go") are valid high-conviction breakouts, not to be automatically skipped.
  2. TEMPLATE A — ENTERING IN THE PRE-BREAKOUT BASE (Ch. 5 Fig. 5.3 & Ch. 6):
     - Setup: Tight consolidation pinned against the breakout edge of a larger range, with **base height `< 25%` of the larger range height** (OR a sequence of successively higher lows pressing into flat resistance / lower highs into support, plus optional Wyckoff springs inside the base).
     - Entry: Establish inside the base (3 choices: limit near base bottom, spring close back inside base, or market/anywhere inside base — explicitly warning of **limit-order adverse selection**: bidding base bottom gets 100% fill on losers and misses runaway winners!).
     - Stop: Below pre-breakout base extreme (or wider volatility stop with early exit if price consolidates BELOW base support). After breakout occurs, do NOT tighten stop to the breakout level itself!
  3. TEMPLATE B — ENTERING ON FIRST PULLBACK FOLLOWING BREAKOUT (Ch. 5 Figs. 5.4–5.5 & Ch. 6):
     - Setup: Clean breakout with strong volatility/volume expansion beyond level, followed by a controlled first pullback (rarely a complex pullback — Ch. 10 notes initial post-breakout pullbacks are normally simple pullbacks).
     - Critical Stop Rule: **NEVER place stops right at the breakout level** (nor flip short if it breaks) — Grimes emphasizes strong institutional breakouts routinely violate/retest the breakout level to shake out weak hands. Valid invalidation reference is the pre-breakout base pivot / highest low preceding breakout.
     - Entry & Targets: Use standard pullback triggers (Method 4B.12); take `25%–33%` partial at `1R`, hold runner without a fixed cap because successful breakouts start multi-leg trends.
  4. TEMPLATE C — FAILED BREAKOUT / FAILURE PULLBACK (Ch. 5 Fig. 5.8 & Ch. 6):
     - Setup: Breakout fails NOT merely by dipping across the breakout line, but when the **first post-breakout pullback fails violently out the wrong side** (sharp counter-momentum bar(s) erasing most of the breakout thrust, or a Failure Test at the breakout high).
     - Entry: Enter on the failure confirmation OR on the **Failure Pullback** (first weak bounce back toward the broken level after sharp failure momentum).
     - Stop & Target: Hard stop strictly beyond the breakout extreme (tail-risk warning: NEVER average a losing failed-breakout fade!). Take aggressive early partial (`> 50%` at `1R`), holding remainder for possible liquidation cascade through pre-breakout base.
Timeframes it applies to: Swing (daily/weekly) and intraday (`5m`–`60m`) around multi-test ranges; Ch. 6 specifically notes failed-breakout collapses are "slightly more likely in shorter time frames."
Inputs needed: OHLC bars, range boundaries (multi-test horizontal S/R), bar range ratio `Range_t / ATR`, pre-breakout base height vs parent range height (`< 0.25`).
Parameters the author leaves open: Exact minimum number of range touches or minimum range duration (`not specified`), exact bar-range expansion ratio confirming a valid breakout (`not specified`), exact retracement % defining "most of breakout thrust erased" (`not specified`), and exact time window for "immediate satisfaction" (`seconds` intraday, `few days` weekly — exact bar count `not specified`). [Suggestion: pre-register Template A with parent range >= 10 bars, tight base >= 3 bars with height <= 0.25 * parent range in top/bottom 25% of range; pre-register Template B as breakout bar range >= 1.5 * ATR followed by 1–4 bar pullback staying above pre-breakout base midpoint.]
How the author says to confirm it: Confirm breakout validity via instantaneous range expansion + immediate directional follow-through + absence of easy/positive slippage; confirm Template C failure via sharp countertrend momentum breaking the wrong side of the first pullback.
Author's claimed result, if any: Explicit qualitative claim that **"most breakouts fail"** and naive breakout chasing yields death by a thousand cuts, while pre-qualified tight-base (`< 25%`) and first-pullback entries offer superior location and lower slippage (no aggregate backtest table reported — author's claim, unverified).
How it could be measured:
  - On SPY daily and `15m/30m` bars (`2016–19` -> `2020–23`): compare (i) naive `20-bar` range breakout (baseline), (ii) Template A (`< 25%` tight pre-breakout base), (iii) Template B (first pullback after `>= 1.5 ATR` breakout), and (iv) Template C (failed-breakout reversal) strictly net of spread/slippage, and directly test Grimes's claim that breakout-level stops underperform pre-base stops.
Conflicts:
  - What is already disproven here: Round 1 disproved **Crabel ORB** (failed `2020–23`) and **pivot-point breakouts**.
  - What is genuinely different: Explicitly agrees with Round 1 that naive breakouts fail! Replaces raw time-of-day ORB breaks with (a) structural `< 25%` tight coiling bases, (b) post-breakout first pullbacks with stops kept clear of the breakout-retest shakeout zone, and (c) dedicated failed-breakout pullback reversals.
```

---

### Method 4B.15 — Modified Keltner Channel (`20 EMA ± 2.25 ATR`) Excursion Fade, Pullback-to-EMA & Band-Slide / Whiplash Veto Gate

```
Layer: 4 (cross-ref Layer 4 Method 4B.12 & 4B.16, Layer 5 Method 5B.10 indicator hygiene)
Method name: Modified Keltner Channel (`20 EMA ± 2.25 ATR`) Excursion Gate (Fade Outside Bands vs Pullback-to-EMA vs Free-Bar/Whiplash Veto)
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 3 ("Using Indicators", "Climaxes", "Retracement Percentage"), Ch. 7 ("Channels: Emotional Extremes", **Table 7.1**, "Fade Move Outside the Channels", "Enter on a Pullback from the Bands", "Slide Outside the Bands", "Spike through Both Bands")
What it claims to identify or do: Uses volatility-normalized ATR Keltner channels — empirically calibrated across `2,403,774` bars to contain `85%–90%` of all bar ranges without Bollinger Bands' standard-deviation "balloon" distortion — as an objective statistical gate separating mean-reversion fade zones, pullback-to-mean continuation setups, and high-hazard no-trade regimes.
Exact rule:
  1. CHANNEL CONSTRUCTION (Ch. 3 & Ch. 7):
     - `Mid_t   = EMA(Close, 20)`
     - `Upper_t = Mid_t + 2.25 * ATR_t`
     - `Lower_t = Mid_t - 2.25 * ATR_t`
     - (Note: ATR lookback period is `not specified` explicitly by Grimes; Keltner channels are preferred over `20 SMA ± 2 SD` Bollinger Bands because Grimes empirically shows Bollinger `±2 SD` contains only `~88%` of closes — NOT the textbook `96%` — and suffers "ballooning" / aggressive squeeze distortion.)
     - **Free Bar Definition (Ch. 7):** A bar whose ENTIRE range lies outside the channel (`Low_t > Upper_t` or `High_t < Lower_t`).
  2. FOUR COMPUTABLE CHANNEL RULES (Ch. 7 Figs. 7.8–7.10):
     - **Rule 1 — Mean-Reversion Fade Gate (`Fig. 7.8A`):** NEVER fade a market in equilibrium near the EMA. Only consider countertrend fade trades when price extends/closes OUTSIDE the `±2.25 ATR` Keltner channel (paired with a strict hard risk stop — the band is an alert level, NOT a physical barrier!).
     - **Rule 2 — Pullback-to-EMA Trend Continuation (`Fig. 7.8B`):** When price CLOSES outside the upper (lower) Keltner channel (confirming a real directional imbalance, WITHOUT multi-bar parabolic free-bar climax), wait for mean reversion back to the `20 EMA` midline and enter long (short) on the pullback near the `20 EMA` (using Method 4B.12 trigger/risk rules).
     - **Rule 3 — Band-Slide / Free-Bar Climax Veto (`Fig. 7.9`):** When price presses continuously against or slides outside a single band (especially printing multiple **free bars**), veto BOTH new with-trend pullback chasing AND blind fading — stand aside (manage existing positions only, or wait for a structured Anti / Failure Test).
     - **Rule 4 — Spike-Through-Both-Bands Whiplash Veto (`Fig. 7.10`):** When a sharp spike pierces one Keltner band and is immediately reversed by an equally sharp spike piercing the OPPOSITE Keltner band, expect a low-edge contracting triangle consolidation -> veto directional entries until a fresh clean range breakout resolves.
Timeframes it applies to: Daily/weekly bars (tested across `2,403,774` bars in Table 7.1) and intraday bars (`5m`, `30m`, `1h`).
Inputs needed: OHLC bars, `20`-period EMA of Close, `ATR` (True Range average).
Parameters the author leaves open: Exact ATR lookback window (`not specified` — `[Suggestion: 20-period ATR to match 20-EMA, or standard 14-period Wilder ATR]`), exact number of consecutive bars defining a "band slide" (`not specified`), exact bar separation defining an "immediate" opposite-band spike (`not specified`), and exact stop/holding window for Rule 1 fade vs Rule 2 pullback (`not specified`).
How the author says to confirm it: Benchmark channel excursion and post-excursion drift explicitly against random-walk series (Table 7.1 shows random series also have `86.8%` range inside and `3.8%` free bars — proving the band itself has no magic unless post-excursion returns statistically diverge from random drift!).
Author's claimed result, if any:
  - **Table 7.1 (visually verified, `2,403,774` bars across 5 asset classes):**
    * Large-Cap Stocks (`496` stocks): Inside `= 87.7%` (Min `67.0%`, Max `100.0%`), Free bars `= 3.4%` (Min `0.0%`, Max `11.7%`).
    * Small-Cap Stocks (`500` stocks): Inside `= 85.4%` (Min `36.0%`, Max `96.2%`), Free bars `= 4.3%` (Min `0.2%`, Max `21.2%`).
    * Futures (`16` contracts): Inside `= 85.9%` (Min `77.8%`, Max `92.5%`), Free bars `= 3.8%` (Min `0.7%`, Max `6.4%`).
    * Forex (`9` pairs): Inside `= 89.8%` (Min `87.8%`, Max `92.0%`), Free bars `= 2.3%` (Min `1.5%`, Max `3.7%`).
    * Randomly Generated Data (`7` series): Inside `= 86.8%` (Min `85.8%`, Max `87.7%`), Free bars `= 3.8%` (Min `3.3%`, Max `4.4%`).
  - Qualitative claim of a "slight statistical edge to fading moves to the upper or lower Keltner channel" in many markets and reliable pullbacks to `20 EMA` after band closes (no strategy P&L table printed — author's claim, unverified on SPY).
How it could be measured:
  - On SPY daily and `15m/30m/1h` (`2016–19` -> `2020–23`): (a) test Rule 1 (fade close outside `20 EMA ± 2.25 ATR` over `1–5` bars, testing long-below-lower vs short-above-upper separately given equity positive drift!), (b) test Rule 2 (enter at `20 EMA` touch following a `±2.25 ATR` band close), and (c) test Rules 3 & 4 as regime veto filters on other Layer 4 setups.
Conflicts:
  - What is already disproven here: Round 1 disproved **vol-surprise momentum** and **generic gap fades** (`layer4_batch_report.txt`).
  - What is genuinely different: Uses `2.25 ATR` Keltner bands (`85%–90%` range containment) to separate *fade* (outside band) from *continuation* (reversion to `20 EMA` after band close) and adds explicit free-bar climax & two-sided whiplash vetoes, with direct random-walk baseline calibration. Also cross-checks cleanly against Connors `RSI(2)` (Method 4B.5) on daily SPY lower-band mean reversion!
```

---

### Method 4B.16 — Parabolic Climax & Three-Pushes Exhaustion Veto (Plus LTF Climax into HTF Structure Entry)

```
Layer: 4 (cross-ref Layer 4 Method 4B.11–4B.13 & 4B.15, Layer 8 Method 8B.8 parabolic prior-bar trailing stop)
Method name: Parabolic Climax & Three-Pushes Exhaustion Filter (Plus Lower-Timeframe Climax into Higher-Timeframe Structure Entry)
Source: Adam Grimes, The Art and Science of Technical Analysis, Wiley Trading (2012), Ch. 3 ("Climaxes", "Three Pushes"), Ch. 5 ("Parabolic Blow-Off into Climax", "Expectations Following Parabolic Exhaustion", Fig. 5.13), Ch. 7 ("Higher Time Frame Mean Reversion"), Ch. 10 ("Trading Parabolic Climaxes", "Climax Failures")
What it claims to identify or do: Detects unsustainable late-trend exhaustion regimes (parabolic blow-offs and accelerating three-push drives) to veto naive trend-continuation entries, tighten stops on existing winners, and isolate Grimes's highest-conviction multi-timeframe entry: fading a lower-timeframe climax directly into a higher-timeframe structural level or pullback MMO.
Exact rule:
  1. PARABOLIC CLIMAX DETECTOR & VETO (Ch. 3 & Ch. 5):
     - Context: Occurs after `>= 2` trend legs at a significant new high or low (avoid calling climaxes on fresh breakouts out of low-volatility trading ranges, where range expansion looks artificially large and usually continues!).
     - Quantitative Signatures: (a) Steepening trend acceleration / expanding bar ranges pulling away from `20 EMA`, (b) multiple Keltner **free bars** (`Low > Upper` or `High < Lower`, Method 4B.15), (c) volume spike reaching `4×–5×` average volume, (d) consecutive bars closing near absolute bar highs (buying climax) or lows (selling climax; Ch. 1 notes several consecutive closes on absolute highs statistically signals short-term exhaustion).
     - Action: (i) **VETO** all new with-trend simple pullback entries; (ii) tighten stops aggressively on existing with-trend winners (prior bar's low/high, Method 8B.8); (iii) **DO NOT blind-fade** — wait for sharp countertrend momentum to confirm exhaustion and enter via Failure Test (4B.11) or Anti (4B.13). If a climax resolves into a prolonged **two-legged complex pullback**, with-trend trading may resume only after the complex pullback completes.
  2. THREE-PUSHES EXHAUSTION DETECTOR (Ch. 3 Figs. 3.13–3.14):
     - Three drives to marginal new highs (or lows) after an extended trend that are roughly symmetrical in price and time, spaced MORE CLOSELY in time than earlier trend swings (example cited: highs every `5` bars vs prior trend highs every `15` bars), with the 3rd push piercing a trendline across pushes 1 and 2 (often with MACD divergence).
     - Action: Veto increasing with-trend risk into the next pullback; tighten stops on existing trend positions; watch for Anti or Failure Test reversal.
  3. MTF LTF-CLIMAX INTO HTF-STRUCTURE ENTRY (Ch. 5 Fig. 5.13 & Ch. 7):
     - Setup: Higher Time Frame (`HTF`, `3–5×` above trading TF) is approaching a high-probability structural entry zone — e.g., the `AB = CD` Measured Move Objective of a complex pullback in an intact HTF trend, or a major HTF range boundary.
     - Trigger: Lower Time Frame (`LTF`) prints a counter-HTF parabolic selling (or buying) climax (free bars outside LTF `2.25 ATR` Keltner bands + range/volume spike + sharp reversal bar) directly into that HTF structural zone.
     - Action: Enter WITH the HTF trend against the LTF climax (combines LTF mean-reversion snapback with HTF directional tailwind!).
  4. HTF OVEREXTENSION VETO (Ch. 7 Figs. 7.21–7.24):
     - If the HTF (`3–5×` higher) is extended outside its own `2.25 ATR` Keltner channel (especially with free bars or MACD divergence), veto or slash risk on trading-TF with-trend continuation entries (avoid shorting into an oversold HTF rubber band or buying into an overbought HTF blow-off).
Timeframes it applies to: All nested timeframe pairs separated by factor `3–5×` (e.g., `5m/30m`, `15m/1h`, `daily/weekly`).
Inputs needed: Dual-timeframe OHLCV bars (`LTF` and `HTF` at `3–5×` ratio), `20-EMA ± 2.25 ATR` Keltner channels on both frames, trailing average volume (`4×–5×` spike flag), swing-high/low spacing, and Modified `3/10/16` MACD.
Parameters the author leaves open: Exact minimum number of free bars (`not specified` — "multiple" or `>= 2` in examples), exact lookback for `4×–5×` average volume (`not specified`), exact close-near-high cutoff (e.g., `(Close - Low) / Range >= 0.85` — `not specified`), and exact spacing compression ratio for Three Pushes (`5` vs `15` bars is illustrative only — `not specified`). [Suggestion: codify Parabolic Climax veto as `>= 2` Keltner free bars within last 3 bars OR `Vol >= 4 * SMA_20(Vol)` with close outside `2.25 ATR` band after `>= 2` trend legs; test MTF LTF-climax entry on `15m` SPY free-bar flush into `1h/daily` pullback support.]
How the author says to confirm it: Climax exhaustion is ONLY confirmed by subsequent sharp countertrend momentum (if no countertrend momentum appears, the trend may simply be unusually strong); never short a runaway climax without a hard stop ("career-ending loss" warning, Ch. 5).
Author's claimed result, if any: Grimes calls "positioning with a higher time frame pattern against a parabolic exhaustion on a lower time frame" one of the best and most reliable setups in technical analysis, and cites historical 1929 and post-9/11 DJIA selling climaxes plus May 2011 Silver buying climax (qualitative/case-study evidence, no aggregate strategy return table — author's claim, unverified).
How it could be measured:
  - Test (a) Parabolic Climax free-bar / `4×` volume flag as a **regime veto** on SPY trend-continuation entries (`2016–19` -> `2020–23`), measuring reduction in tail drawdowns, and (b) test MTF `15m` Keltner free-bar exhaustion aligned with `daily` uptrend/pullback support (combining with Method 4B.5 daily `RSI(2)`!).
Conflicts:
  - What is already disproven here: Round 1 disproved **Nison 15m single-bar reversal candles** (`-7 pts` confirmed) and **unconditional late-day momentum**.
  - What is genuinely different: Replaces single-bar shapes with multi-bar geometric/volatility acceleration (`2.25 ATR` free bars + `4–5×` volume + `>= 2` prior legs) and uses it primarily as a **with-trend veto + MTF alignment filter** rather than unconditional countertrend fading.
```


---

## PART III — STATISTICAL ARBITRAGE, CPO & REGIME EMPIRICS (ERNEST P. CHAN, *QUANTITATIVE TRADING*, 2ND ED., 2021)

---

### Method 4B.17 — Cointegrated Pair / Single-Leg Lead-Lag Spread Mean Reversion (`ADF`/`CADF`/`Johansen`, Hurst/VR Gate, `OU` Lookback, Bollinger `Z`-Score & 5m `ES` Cost-Death Guard)

```
Layer: 4 (cross-ref Layer 5 Method 5B.11 CPO, 5B.12 cost/look-ahead hygiene & 5B.14 spread representation, Layer 8 Method 8B.10 OU half-life exit)
Method name: Cointegrated Pair & Single-Leg Lead-Lag Spread Mean Reversion (`ADF`/`CADF`/`Johansen` + Hurst/VR Gate + `L = round(tau_half)` + Bollinger `Z`-Score + 5m `ES` Cost-Death Guard)
Source: Ernest P. Chan, Quantitative Trading: How to Build Your Own Algorithmic Trading Business, 2nd ed., Wiley (2021), Ch. 2 (p. 26: 5m ES Bollinger cost collapse), Ch. 3 (Example 3.6 GLD–GDX, pp. 63–71), Ch. 7 (Example 7.1 GLD–GDX 1m single-leg lead-lag, pp. 140–147; Examples 7.2–7.3 GLD–GDX vs KO–PEP, pp. 147–159); Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale, Wiley (2013), Ch. 2 (pp. 39–62 / pdf pp. 57–80, Eq. 2.1–2.7, Examples 2.1–2.8) & Ch. 3 (pp. 70–72 / pdf pp. 88–90, Example 3.2)
What it claims to identify or do: Exploits stationary `I(0)` mean-reverting linear combinations of two or more economically linked assets — screened pre-trade by ADF/CADF/Johansen, Hurst/Variance-Ratio, and Ornstein–Uhlenbeck half-life (`L = round(tau_half)`) — trading either both legs as a market-neutral pair OR using the spread purely as a lead-lag signal to trade the single more liquid leg intraday, while warning that high-frequency single-asset `ES` Bollinger reversion dies at `1 bp` cost.
Exact rule:
  1. PRE-TRADE STATIONARITY & COINTEGRATION GATE (QT Ch. 7 pp. 147–159; AT Ch. 2 pp. 41–58):
     - **Univariate ADF / Bivariate CADF (AT Eq. 2.1, pp. 42, 54):** Regress `Delta_y(t) = lambda * y(t-1) + mu + alpha_1 * Delta_y(t-1) + eps_t` (`k = 1`, zero drift) over the `252`-day training window. Test `t_ADF = lambda / SE(lambda)` against critical values (`1%/5%/10%`: `-3.458 / -2.871 / -2.594` univariate; `-3.880 / -3.359 / -3.038` bivariate CADF, e.g., `GLD–GDX` MATLAB `cadf = -3.18`, R `CADFtest = -3.24, p = 0.005`).
     - **Order-Independent Multivariate Johansen Test (AT Eq. 2.7, pp. 54–58):** Fit `Delta_Y(t) = Lambda * Y(t-1) + M + A_1 * Delta_Y(t-1) + eps_t`. Reject `r = 0` via Trace and Max-Eigenvalue stats (`>= 90%–95%` confidence); select eigenvector `v_1` corresponding to the **LARGEST eigenvalue `lambda_1`** (shortest half-life) to form `y_port(t) = sum_i v_{1,i} * y_i(t)`.
     - **Generalized Hurst Exponent & Lo–MacKinlay Variance Ratio (AT Eq. 2.2–2.4, pp. 44–46):** On `z(t) = log(y(t))`, `Var(tau) ~ tau^(2*H)`; mean reversion requires `H < 0.5` and `VR(tau) = Var(z(t) - z(t-tau)) / (tau * Var(z(t) - z(t-1))) < 1`.
     - **Correlation Trap (QT pp. 154–159):** High return correlation (`KO–PEP` daily `r = 0.4849, p < 2.2e-16`) can STILL fail cointegration (`t = -2.14`) — NEVER select pairs by correlation alone!
     - **OU Half-Life Lookback Rule (AT Eq. 2.5–2.6, pp. 46–47):** Regress `Delta_y(t) = lambda * y(t-1) + mu + eps_t`. **HARD GATE:** If `lambda >= 0`, DO NOT trade mean reversion. For `lambda < 0`, compute `tau_half = -ln(2) / lambda` and set moving lookback strictly to **`L = round(tau_half)`** (eliminating brute-force lookback optimization).
  2. SPREAD & Z-SCORE CONSTRUCTION:
     - Static training-set scaling (QT Example 3.6, daily): `Spread_t = P_{1,t} - beta * P_{2,t}`; `Z_t = (Spread_t - mu_train) / sigma_train` (fit `beta` strictly on training set, e.g., `GLD - 1.631 * GDX`).
     - Rolling SMA/SD scaling at `L = round(tau_half)` (AT Examples 2.5, 2.8, 3.2): `Z_t = (y_port(t) - SMA(y_port, L)) / SD(y_port, L)`.
     - Rolling exponential Bollinger scaling (QT Example 7.1, 1m intraday, p. 147 verified formula):
       * `alpha = 2 / lookback_period` (note: Chan uses `2 / L`, NOT `2 / (L + 1)`)
       * `Spread_EMA(t+1) = alpha * Spread(t+1) + (1 - alpha) * Spread_EMA(t)`
       * `Spread_VAR(t+1) = alpha * (Spread(t+1) - Spread_EMA(t+1))^2 + (1 - alpha) * Spread_VAR(t)`
       * `Z_t = (Spread_t - Spread_EMA_t) / sqrt(Spread_VAR_t)`
  3. THREE EXECUTION MODES:
     - **Mode 0 — Parameterless Linear Z-Score Diagnostic (AT Examples 2.5 & 2.8, pp. 48–50, 58–60):** Hold `numUnits(t) = -Z(t)` unit portfolios continuously. Use as a zero-parameter pre-screen to confirm raw mean-reversion edge after costs before adding entry/exit thresholds.
     - **Mode A — Daily Pair Bollinger Threshold Trade (QT Example 3.6, pp. 65–67 & AT Example 3.2, pp. 70–72):**
       * Enter Long Spread (`+1 P_1, -beta P_2`) if `Z_t <= -z_entry`; Short Spread (`-1 P_1, +beta P_2`) if `Z_t >= +z_entry`.
       * Exit Long if `Z_t >= -z_exit`; Exit Short if `Z_t <= +z_exit`. (Tested pairs: `(z_entry, z_exit) = (2.0, 1.0)` and `(1.0, 0.5)` in QT; `(1.0, 0.0)` with `L = 20` in AT Example 3.2.)
     - **Mode B — Intraday 1m Single-Leg Lead-Lag Trade (QT Example 7.1, pp. 140–141):**
       * Compute `Spread_t = P_{1,t} - w * P_{2,t}` on 1-minute RTH bars (`09:30–15:59 ET`), but trade **ONLY asset 1** (`+1` if `Z_t < -z_entry`, `-1` if `Z_t > +z_entry`).
       * Exit Long if `Z_t > z_exit`, Exit Short if `Z_t < -z_exit`, where `z_exit = -0.6 * z_entry` (partial reversion toward zero: e.g., enter Long at `Z < -1.0`, exit at `Z > -0.6`); force-liquidate flat at `16:00 ET`.
       * Adaptable to `SPY` vs cointegrated/linked ETF (`IVV`/`VOO`/`QQQ`/`IWM`/`RSP`/sector basket) trading ONLY `SPY` or `MES`!
  4. SINGLE-ASSET 5m `ES` BOLLINGER COST-DEATH BENCHMARK (QT Ch. 2, p. 26):
     - Single-asset `ES` 5-minute Bollinger Band mean reversion (enter at `±2 SD`, exit at `±1 SD`) produces `Sharpe ≈ +3` gross, but collapses to **`Sharpe = -3` after `1 bp` transaction cost** — proves high-frequency single-index Bollinger reversion fails net of spread!
Timeframes it applies to: Daily bars (Mode 0 & Mode A pair/basket trading) and 1-minute RTH bars `09:30–15:59 ET` with `16:00` flat (Mode B lead-lag single-leg).
Inputs needed: Split/dividend-adjusted contemporaneous closing prices (or intraday 1m bid/ask midpoints, `AT p. 15`) for two or more economically linked instruments (`SPY` and companion ETFs/futures `QQQ`, `IWM`, `RSP`, `ES`, sector ETFs).
Parameters the author leaves open: Exact choice of companion instrument for SPY (`not specified`), maximum acceptable `tau_half` for a trading horizon (Chan notes `115` days on `USD.CAD` is too long while `7.84` days on `GLD–GDX` and `23` days on `EWA–EWC–IGE` are tradable), exact rolling hedge-ratio re-estimation cadence (`20d` in AT Example 3.2; `250d` rolling Johansen suggested; optimized grid `w`, `z_entry`, `lookback in {30..720}` min in QT Example 7.1), and transaction-cost hurdle in Mode B (`not specified`). [Suggestion: for intraday 1m SPY RTH lead-lag (`SPY` vs `QQQ`/`IWM`/`RSP`), require rolling 20d 1m `tau_half <= 90` min (`lambda < -0.0077/min`), test Mode 0 (`numUnits = -Z`) + Mode B strictly AFTER `1–2 bp` round-trip cost, and enforce explicit intercept + lag `k = 1` in Python `statsmodels.coint` / `OLS`!]
How the author says to confirm it: Pass `ADF`/`CADF`/`Johansen` cointegration test on training set (`|t| >` 90%–95% critical value) with `lambda < 0` and short `tau_half`, run parameterless `numUnits = -Z` diagnostic first, pass out-of-sample Sharpe test on held-out test set, run Chan's `T - N` truncation look-ahead test (Method 5B.12), and deduct realistic bid-ask + commission costs.
Author's claimed result, if any:
  - `EWA–EWC–IGE` Johansen triplet linear strategy (AT Example 2.8, 2006–2012, `tau_half = 23` days, gross): **APR `12.6%`, Sharpe `1.4`** (author's claim, unverified).
  - `GLD–USO` 20-day rolling OLS (AT Examples 3.1–3.2, 2006–2012, gross): Linear APR `10.9%`, Sharpe `0.59`; Bollinger (`z_entry = 1, z_exit = 0`) **APR `17.8%`, Sharpe `0.96`** (author's claim, unverified).
  - `GLD–GDX` daily pair (QT Example 3.6, 2006–2007, `tau_half = 7.84` days, gross): `(2, 1)` thresholds -> Train Sharpe `2.08` (MATLAB) / `1.92` (Python) / `2.33` (R), **Test Sharpe `1.49–1.51`**; `(1, 0.5)` -> Train Sharpe `2.9`, **Test Sharpe `3.0`** (author's claim, unverified on 2016–2023).
  - `GLD–GDX` 1m single-leg (QT Example 7.1, 2018–2020 OOS): Unconditional `17.29%/yr, Sharpe 1.947, Calmar 0.984`; with CPO (Method 5B.11) `19.77%/yr, Sharpe 2.325, Calmar 1.454` (author's claim, transaction-cost assumption not stated — unverified).
  - `ES` 5m single-asset Bollinger (`±2 SD -> ±1 SD`, QT Ch. 2 p. 26): `Sharpe +3` gross -> **`Sharpe -3` after `1 bp` cost** (direct refutation of naive 5m ES mean reversion!).
How it could be measured:
  - On SPY `2016–19` (design) -> `2020–23` (confirm): (1) test univariate SPY and cross-asset spreads (`SPY - h*RSP`, `SPY - h*QQQ`, `SPY - h*IWM`) for rolling `lambda < 0` and `tau_half = -ln(2)/lambda`; (2) evaluate Mode 0 diagnostic and Mode B single-leg `SPY`/`MES` (flat `16:00 ET`) net of `1–2 bp` costs; (3) replicate Chan's single-asset `5m` SPY/ES Bollinger cost-death test as a negative control.
Conflicts:
  - What is already disproven here: Chan proves mathematically (`AT pp. 39–40, 89`) that single-asset equity prices (`SPY` alone) follow a near-random walk (`H ≈ 0.5, lambda ≈ 0`), explaining why Round 1's single-asset SPY reversals lost money after costs (`-0.38 bp` on `2016–19`; Chan's own `5m ES` Bollinger drops from `Sharpe +3` to `-3` at `1 bp`!).
  - What is genuinely different: Replaces single-asset indicator bands with a **stationarity-verified cross-asset cointegrated lead-lag spread** (`Spread_t = P_1 - w*P_2`, `L = round(tau_half)`) executed single-leg on `SPY`/`MES` (Method 5B.14), paired with OU half-life exits (Method 8B.10).
  - **Verified Code/Print Notes (`QT p. 151` & `p. 140`):** On `p. 151`, Python `statsmodels.coint` gave `-2.36` vs MATLAB `-3.18` / R `-3.24` due to differing deterministic-trend (`trend='c'` vs no-intercept `OLS`) and lag defaults (`k = 1` vs AIC autolag), NOT broken Python libraries; on `p. 140`, `entry_threshold` prints `{..., 2, 2, 5}` (typo for `2, 2.5` matching the 10-element grid).
```

---

### Method 4B.18 — Cross-Sectional 1-Day Equity Mean Reversion (`Khandani–Lo`): Close-to-Close Cost Failure vs Open-to-Open Refinement

```
Layer: 4 (cross-ref Layer 4 Method 4B.4 closing-auction reversion & 4B.6 opening gaps, Layer 5 Method 5B.12 data/cost hygiene)
Method name: Cross-Sectional 1-Day Mean Reversion (`Khandani–Lo` Linear Weighting) — Open-to-Open vs Close-to-Close Audit
Source: Ernest P. Chan, Quantitative Trading, 2nd ed., Wiley (2021), Ch. 3 (Examples 3.7–3.8, pp. 72–78; citing Khandani & Lo 2007), Ch. 7 ("Mean-Reverting versus Momentum Strategies", pp. 134–136)
What it claims to identify or do: Captures short-term cross-sectional liquidity-provision reversal across an equity universe (buying prior-day relative losers and shorting prior-day relative winners), demonstrating both how large-cap transaction costs destroy naive close-to-close execution AND how shifting execution timing to the market open (`Open-to-Open`) restores net profitability.
Exact rule:
  1. LINEAR CROSS-SECTIONAL WEIGHT FORMULA (Example 3.7, pp. 73–76):
     - Given a universe of `N` stocks (e.g., S&P 500 constituents or sector ETFs) with 1-day returns `r_{i,t} = (P_{i,t} - P_{i,t-1}) / P_{i,t-1}`:
     - Compute equal-weighted cross-sectional mean return: `r_{mkt,t} = (1 / N_t) * sum_i r_{i,t}` (ignoring `NaN`s).
     - Assign dollar-neutral weights inversely proportional to relative return:
       `w_{i,t} = -(r_{i,t} - r_{mkt,t}) / sum_j |r_{j,t} - r_{mkt,t}|`
       (so gross leverage `sum_i |w_{i,t}| = 1`, net exposure `sum_i w_{i,t} = 0`).
     - Rebalance daily: `DailyPnL_t = sum_i w_{i,t-1} * r_{i,t} - oneway_tcost * sum_i |w_{i,t} - w_{i,t-1}|`.
  2. CLOSE-TO-CLOSE FAILURE ON LARGE CAPS (Example 3.7, pp. 74–77):
     - On `S&P 500` daily close prices (`2006`), gross Sharpe collapses from Khandani–Lo's `4.47` (driven by small/micro-caps) to `0.25–0.96` gross, and **`-2.16` to `-3.38` after `5 bp` one-way transaction cost**!
  3. OPEN-TO-OPEN TIMING REFINEMENT (Example 3.8, p. 78):
     - Replace daily Close prices (`cl`) with daily **Open prices (`op`)** everywhere — computing 1-day open-to-open returns and updating/rebalancing positions at the market open (`MOO`) instead of the close (`MOC`).
     - Reported effect: flips S&P 500 performance to **"very positive" both before and after `5 bp` costs** (and even stronger on S&P 400 mid-cap / S&P 600 small-cap universes).
  4. MANDATORY DATA-HYGIENE WARNINGS FOR MEAN REVERSION (Ch. 7, p. 135):
     - **Quote-Error Inflation:** Any single bad/fictitious tick artificially inflates mean-reversion backtests (buys fake dip, sells next valid print).
     - **Survivorship-Bias Inflation:** Disproportionately inflates mean reversion because delisted bankrupt stocks (bought on crash) and acquired buyouts (shorted on spike) disappear from survivor-only databases!
Timeframes it applies to: Daily (`Open-to-Open` vs `Close-to-Close`) across multi-stock / multi-ETF cross-sections.
Inputs needed: Point-in-time (survivorship-bias-free) daily Open and Close prices across S&P 500 constituents (or our liquid S&P megacap + 9–11 SPDR sector ETF universe); realistic one-way cost (`1–5 bp`).
Parameters the author leaves open: Exact universe (`S&P 500` vs `S&P 400` vs `S&P 600` vs sector ETFs), exact exclusion filters (Ch. 3 p. 77 mentions excluding pharma / pending M&A stocks), and exact realized `MOO` slippage vs primary-exchange open price (Ch. 3 p. 46). [Suggestion: test Example 3.8 (`Open-to-Open` vs `Close-to-Close`) on the 11 SPDR S&P 500 sector ETFs (`XLK, XLF, XLE, ...`) + megacap basket on `2016–19` -> `2020–23` strictly after `2–5 bp` cost to verify whether open-auction liquidity reversal survives modern markets!]
How the author says to confirm it: Deduct explicit turnover-weighted one-way costs (`sum |w_t - w_{t-1}| * c`), verify on survivorship-bias-free data, and screen out `> 4 SD` outlier ticks before trusting mean-reversion Sharpe.
Author's claimed result, if any:
  - Example 3.7 (`S&P 500` close-to-close, 2006): Gross Sharpe `0.25` (MATLAB) / `0.96` (Python) / `0.42` (R); after `5 bp` one-way cost: **`-3.19` / `-2.16` / `-3.38`** (complete failure; author's claim, unverified on 2016–2023).
  - Example 3.8 (`S&P 500` open-to-open, 2006): Sharpe **"very positive" before AND after `5 bp` costs** (exact numerical Sharpe not printed — author's claim, unverified on 2016–2023).
How it could be measured:
  - Replicate both Example 3.7 (`Close-to-Close`) and Example 3.8 (`Open-to-Open`) on liquid S&P 500 sector ETFs and our S&P megacap universe (`2016–19` -> `2020–23`), checking post-cost Sharpe, max drawdown, and exposure to Aug-2007-style quant contagion (Ch. 6, pp. 120–122).
Conflicts:
  - What is already disproven here: Round 1 disproved single-asset SPY `15m` reversals (`-0.38 bp` after costs) and symmetric SPY gap fades.
  - What is genuinely different: **Cross-sectional** (relative-value market-neutral) 1-day reversal executed at the **market open (`Open-to-Open`)** rather than single-asset intraday SPY reversals or close-to-close rebalancing. Also complements Method 4B.4 (closing-auction noise) by explaining why open-vs-close execution timing changes reversal edge dramatically!
```

---

### Method 4B.19 — Statistical Factor Momentum (`PCA` Top-`k` Eigenvectors) & Information-Diffusion (`PEAD`) Momentum Decay Audit

```
Layer: 4 (cross-ref Layer 4 Method 4B.1 macro announcement drift, Layer 8 Method 8B.10 momentum holding-period decay)
Method name: Statistical Factor Momentum (`PCA` Top-`k` Eigenvectors) & Information-Diffusion (`PEAD`) Momentum Horizon-Compression Audit
Source: Ernest P. Chan, Quantitative Trading, 2nd ed., Wiley (2021), Ch. 2 (p. 11 PEAD), Ch. 7 ("Mean-Reverting versus Momentum Strategies", pp. 135–137; "Factor Models" & Example 7.4 PCA, pp. 160–169)
What it claims to identify or do: Extracts unobservable statistical risk factors via Principal Component Analysis (`PCA`) to trade assumed short-term factor-return persistence (and documents its low gross Sharpe and style-shift drawdown risk), alongside Chan's taxonomy of momentum drivers explaining why news/PEAD momentum horizons steadily compress under competition.
Exact rule:
  1. ROLLING `PCA` STATISTICAL FACTOR MOMENTUM (Example 7.4, pp. 163–168):
     - On each day `t`, form trailing return matrix `R` over `lookback = 252` trading days across stocks with complete finite data.
     - Compute PCA of `R` and retain the top `numFactors = 5` principal components (factor exposures `X`).
     - Regress day-`t` cross-sectional returns `y_t` onto `[1, X]` via multivariate OLS to estimate current factor returns `b_t`.
     - Assume 1-day factor-return persistence (`b_{t+1} = b_t`): compute expected next-day return `R_exp = X_reg * b_t`.
     - Go equal-weight LONG the `topN = 50` stocks with highest `R_exp` and equal-weight SHORT the `topN = 50` stocks with lowest `R_exp`, held 1 day.
  2. EMPIRICAL WEAKNESS & STYLE-SHIFT HAZARD (pp. 161, 164, 168–169):
     - Gross annualized return on `S&P 600` small-caps (`IJR`) is only **`2.0%` (MATLAB, `Sharpe 0.21`) to `4.05%` (Python/R, `Sharpe 0.58`) BEFORE transaction costs** — unprofitable once realistic costs are deducted!
     - Fundamental/macro factor models (`Fama–French` `SMB`, `HML`) suffer multi-year regime reversals (`HML` value underperformed in 8 of 12 years through 2020; `SMB` underperformed in 3 recent years; abrupt 2020 COVID sector shift) -> steep drawdowns whenever factor momentum breaks.
  3. INFORMATION-DIFFUSION (`PEAD`) & COMPETITION HORIZON COMPRESSION (pp. 11, 135–137, 170):
     - Slow information diffusion (e.g., Post-Earnings Announcement Drift: long positive earnings surprise, short negative) and institutional forced-flow rebalancing generate cleaner momentum than retail herding or hidden institutional execution (whose tipping points are unpredictable).
     - **Competition Law (pp. 137, 170):** Increasing competition in **mean reversion** drives return/opportunity count smoothly toward zero (leaving a higher fraction of fundamental-shift traps), whereas increasing competition in **momentum** **compresses the optimal holding period** (e.g., a 1-week drift shrinks to 1 day or disappears as news is priced faster!).
Timeframes it applies to: Daily cross-sectional (`PCA` 1-day hold) and event-driven multi-day/1-day `PEAD` momentum.
Inputs needed: Multi-stock daily return panel (`252`-day rolling window) for PCA; point-in-time earnings surprise & announcement timestamps (e.g., IBKR Zacks + Wall Street Horizon, p. 94) for PEAD.
Parameters the author leaves open: Exact number of PCA eigenvectors `numFactors`, universe size, holding horizon (`1` day in Example 7.4; `not specified` for PEAD), and exact earnings-surprise threshold (`not specified`). [Suggestion: treat Example 7.4 raw 1-day PCA factor momentum as a low-priority / expected-fail benchmark on SPY constituents; if testing PEAD on SPY megacaps, test compressed `1-day` and intraday post-announcement windows first given Chan's horizon-compression law.]
How the author says to confirm it: Evaluate net of transaction costs (`5 bp` one-way for stocks) and across multiple factor-regime cycles (growth vs value, expansion vs recession); for PCA, note that Chan explicitly shows `2%–4%` gross return fails stand-alone viability (`Sharpe < 1`).
Author's claimed result, if any:
  - Example 7.4 (`IJR` S&P 600 small-caps, `lookback=252, numFactors=5, topN=50`, zero cost): `AvgAnnRet = 2.02%, Sharpe = 0.21` (MATLAB) / `AvgAnnRet = 4.05%, Sharpe = 0.58` (Python & R) — explicitly weak even BEFORE costs (author's claim, unverified on 2016–2023).
  - Qualitative citation of Grinold & Kahn (1999): good 50-factor monthly model across 1,000 stocks achieves `R^2 ~ 30%–40%`.
How it could be measured:
  - Not recommended as a primary SPY/ES setup given `Sharpe 0.21–0.58` gross before costs; useful mainly as a **negative benchmark** against stronger Round 2 setups (`4B.1–4B.5`, `4B.18`) and as a horizon-decay diagnostic for `4B.1` macro drift (testing whether optimal macro-drift holding windows shortened from 2016–19 to 2020–23!).
Conflicts:
  - What is already disproven here: Round 1 disproved unconditional intraday SPY momentum (`layer3_report.txt`) and vol-surprise momentum.
  - What is genuinely different: Tests cross-sectional statistical factor persistence (`PCA`) and explicitly formalizes Chan's **momentum holding-period compression under competition** law.
```

---

### Method 4B.20 — Equity Seasonality Decay Audit (`January Effect` & `Heston–Sadka` YoY Failure) vs Physical-Demand Commodity Futures Seasonals (`RB` / `NG`)

```
Layer: 4 (cross-ref Layer 4 Method 4B.1–4B.3 & 4B.9 calendar anomalies — direct decay audit for Round 2 calendar selection)
Method name: Equity Calendar Seasonality Decay Audit (`January Effect` & `YoY` Failure) vs Physical-Demand Commodity Futures Seasonals (`RB` Gasoline / `NG` Natural Gas)
Source: Ernest P. Chan, Quantitative Trading, 2nd ed., Wiley (2021), Ch. 2 (p. 13–14), Ch. 7 ("Seasonal Trading Strategies", Examples 7.6–7.7 & Sidebars, pp. 174–186)
What it claims to identify or do: Demonstrates empirically that widely publicized equity calendar-month seasonalities (small-cap January tax-loss reversal and year-on-year same-month cross-sectional momentum) have weakened or disappeared in modern markets, whereas physical-demand commodity futures seasonals (`RB` summer driving season) survived 9-year out-of-sample testing (while `NG` degraded with extreme tail drawdowns).
Exact rule:
  1. EQUITY SEASONALITY DECAY AUDITS (NEGATIVE EVIDENCE — Ch. 7, pp. 175–183):
     - **January Effect (Example 7.6, S&P 600 `IJR`, `5 bp` one-way cost):** At Dec close, go long bottom decile of prior-year returns and short top decile; exit at Jan close (`2 * onewaytcost` deducted). Result: failed in 2006 (`-2.44%`) and 2007 (`-0.68%`), won only in Jan 2008 (`+8.81%`, emergency 75 bp Fed cut).
     - **Year-on-Year Same-Month Equity Seasonality (Example 7.7, Heston & Sadka 2007 on S&P 500):** At each month-end `m-1`, sort stocks by same-month return `12` months earlier (`m-12`), long top decile, short bottom decile for month `m`. Result: `> +13%/yr` pre-2002, **collapsed completely to `-1.29%/yr, Sharpe = -0.12` (`-0.11` R)** post-2002 ("even worse" in most recent 5 years)!
     - Chan's verdict (pp. 175, 191): *"Much of the seasonality in equity markets has weakened or even disappeared in recent years."*
  2. PHYSICAL-DEMAND COMMODITY FUTURES SEASONALS (2007–2016 OOS AUDIT — pp. 183–186):
     - **Unleaded Gasoline (`NYMEX RB`, May contract):** Buy 1 May `RB` contract at close of **April 13** (or next trading day if holiday), exit at close of **April 25** (or prior trading day if holiday). Rationale: pre-summer North American driving demand.
     - **Natural Gas (`NYMEX NG`, June contract):** Buy 1 June `NG` contract at close of **February 25** (or next trading day), exit at close of **April 15** (or prior trading day). Rationale: pre-summer power-generation/AC demand.
     - **Low-N Data-Snooping Guard (p. 186):** Because annual seasonals produce only 1 trade/year, test sensitivity to shifting entry/exit dates by several days AND require a clear physical economic driver (never trade pure data-mined calendar dates!).
Timeframes it applies to: Multi-week annual calendar windows (daily close entry/exit); relevant to our SPY project primarily as a **negative filter** warning against generic equity month-of-year seasonals and reinforcing focus on forced institutional cash-flow dates (`4B.1` Macro, `4B.2` ToM, `4B.3` OpEx).
Inputs needed: Daily settlement/close prices for equity universes or specific maturity futures contracts (`May RB`, `June NG`).
Parameters the author leaves open: Exact date-shift sensitivity tolerance (`±1–5` days, `not specified`), exact stop-loss or volatility cap for `NG` (`not specified` — Chan notes `mini QG` half-size contract for lower risk and warns `mini QU` gasoline is illiquid).
How the author says to confirm it: Evaluate strictly on true post-publication out-of-sample years (Chan explicitly flags `2007–2015`/`2008–2016` with `*` as OOS) AND perturb entry/exit dates to confirm robustness against 1-trade/yr snooping.
Author's claimed result, if any:
  - Example 7.6 (`IJR` January Effect, 5 bp cost): `2006: -2.44%`, `2007: -0.68%`, `2008: +8.81%`.
  - Example 7.7 (`SPX` YoY Monthly Seasonality, gross): **`-1.29%/yr, Sharpe = -0.124`** (MATLAB) / `-1.27%, Sharpe = -0.122` (Python) / `-1.14%, Sharpe = -0.110` (R) — documented decay from `>13%/yr` pre-2002.
  - `RB` Gasoline (May contract, Apr 13 -> Apr 25): Profitable `19/21` years (`1995–2015`), including **`7/9` OOS years (`2007–2015`)** (`+$9,740` 2008, `+$8,539` 2015, worst OOS `-$7,997` 2012, max intratrade DD `-$8,742`).
  - `NG` Natural Gas (June contract, Feb 25 -> Apr 15): `13/13` in-sample (`1995–2007`), degraded to **`5/9` OOS (`2008–2016`)** with large losses (`-$4,240` 2009, `-$8,360` 2010, `-$7,180` 2012, `-$2,770` 2015) — author explicitly warns `NG` did NOT hold up well OOS!
How it could be measured:
  - Use Chan's date-perturbation test (`±1, ±2` trading days) as a mandatory validation check on ALL Round 2 SPY calendar setups (`4B.1`, `4B.2`, `4B.3`, `4B.9`) across `2016–19` -> `2020–23` to ensure no single arbitrary date drives results; skip generic equity month-of-year seasonals on SPY.
Conflicts:
  - What is already disproven here: Reinforces Round 2 Method `4B.9c` (Ariel pre-holiday post-1990 large-cap decay) and `4B.1b` (Cieslak post-2014 FOMC even-week decay) — confirming pure equity calendar effects without ongoing institutional liquidity mechanics decay rapidly.
  - Scope note: Example 7.7 is Heston & Sadka (2007) *monthly* cross-sectional seasonality (refuted by Chan) and does NOT overlap with Claude's helper paper on Heston–Korajczyk–Sadka *intraday* return periodicity.
```


---

## PART IV — KALMAN STATE-SPACE, GAP/CONSTITUENT REVERSION, VX–ES BASIS & NON-OVERLAPPING MOMENTUM (ERNEST P. CHAN, *ALGORITHMIC TRADING*, WILEY 2013)

---

### Method 4B.21 — Dynamic Kalman Filter State-Space Spread & Volume-Modulated Market-Making Fair-Value Mean-Reversion Setup

```
Layer: 4 (cross-ref Layer 3 AVWAP / fair-value filters, Layer 4 Method 4B.17, Layer 5 Method 5B.14)
Method name: Kalman Filter Dynamic Linear Regression Spread & Volume-Modulated Fair-Value Mean-Reversion Setup
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 3, pp. 74–83 / pdf pp. 92–101 (Box 3.1, Example 3.3, Eq. 3.5–3.20; citing Montana, Triantafyllopoulos & Tsagaris 2009 and Sinclair 2010)
What it claims to identify or do: Eliminates the abrupt window-cutoff artifacts of fixed rolling OLS/SMA windows by using a linear state-space Kalman Filter to simultaneously update (1) the dynamic hedge ratio `beta_1(t)`, (2) the dynamic spread intercept/mean `beta_2(t)`, and (3) the one-step forecast error standard deviation `sqrt(Q(t))` as an adaptive Bollinger threshold — plus a single-asset volume-modulated Kalman market-making fair-value estimator.
Exact rule:
  1. KALMAN FILTER DYNAMIC SPREAD MEAN-REVERSION SETUP (Eq. 3.5–3.13, Box 3.1, Example 3.3, pp. 76–81):
     - Define observable scalar `y(t)` (Asset 2 price at bar `t`) and augmented `1x2` observation row vector `x(t) = [x_1(t), 1]` (Asset 1 price and constant `1`).
     - Hidden `2x1` state vector `beta(t) = [slope(t), intercept(t)]^T`.
     - State & Measurement Equations:
         y(t) = x(t) * beta(t) + epsilon(t),      Var(epsilon(t)) = V_e
         beta(t) = beta(t - 1) + omega(t - 1),    Cov(omega(t - 1)) = V_w = (delta / (1 - delta)) * I_2
     - Initialization at `t = 1`: `beta_hat(1|0) = [0, 0]^T`, `R(0|0) = zeros(2, 2)`.
     - Exact Bar-by-Bar Causal Recursion for `t = 1, ..., T`:
       a. State & Covariance Prediction:
            beta_hat(t|t-1) = beta_hat(t-1|t-1)
            R(t|t-1) = R(t-1|t-1) + V_w
       b. Measurement Prediction & Forecast Error:
            y_hat(t) = x(t) * beta_hat(t|t-1)
            e(t) = y(t) - y_hat(t)
            Q(t) = x(t) * R(t|t-1) * x(t)^T + V_e
       c. Kalman Gain & Posterior Update:
            K(t) = R(t|t-1) * x(t)^T / Q(t)
            beta_hat(t|t) = beta_hat(t|t-1) + K(t) * e(t)
            R(t|t) = R(t|t-1) - K(t) * x(t) * R(t|t-1)
     - Exact Trading Rules (Example 3.3, p. 80):
       - Enter LONG unit spread (`+1` unit of `y`, `-beta_hat_1(t|t)` units of `x_1`) when `e(t) < -sqrt(Q(t))`.
       - Enter SHORT unit spread (`-1` unit of `y`, `+beta_hat_1(t|t)` units of `x_1`) when `e(t) > +sqrt(Q(t))`.
       - Exit LONG when `e(t) > -sqrt(Q(t))` (or `e(t) >= 0` for full reversion); exit SHORT when `e(t) < +sqrt(Q(t))` (or `e(t) <= 0`).
     - Author's Exact Hyperparameters (Example 3.3, p. 78): `delta = 0.0001` (`V_w = (0.0001 / 0.9999) * I_2`), `V_e = 0.001`.
  2. SINGLE-ASSET VOLUME-MODULATED KALMAN MARKET-MAKING FAIR-VALUE FILTER (Eq. 3.14–3.20, pp. 82–83 — WITH VERIFIED ERRATUM FIX):
     - For a single asset price `y(t)` with unobserved fair mean `m(t)`:
         y(t) = m(t) + epsilon(t),    m(t) = m(t - 1) + omega(t - 1)
     - Modulate measurement variance `V_e(t)` inversely with bar/trade volume `T(t)` relative to benchmark maximum volume `T_max` (a trained fraction of prior day's total volume) using the **CORRECTED Eq. 3.20** (fixing Chan's inverted `T / T_max - 1` print typo on `book p. 83 / pdf p. 101`, which produces negative `V_e` and exploding gain `K > 1` for `T < T_max`):
         V_e(t) = R(t|t-1) * (T_max / min(T(t), T_max) - 1)
       yielding valid Kalman gain `K(t) = min(T(t), T_max) / T_max in (0, 1]` and update:
         m(t|t) = m(t|t-1) + K(t) * (y(t) - m(t|t-1)),    Q(t) = R(t|t-1) + V_e(t),    R(t|t) = (1 - K(t)) * R(t|t-1)
     - Fade deviations `|y(t) - m(t|t-1)| > k * sqrt(Q(t))` when volume `T(t)` is small (high `V_e`, noise print), and do NOT fade when `T(t) -> T_max` (`K(t) -> 1`, informed institutional print shifts fair value `m(t|t)` to `y(t)`).
Timeframes it applies to: Daily bars (`Example 3.3`) and intraday 1-minute / tick bars (`pp. 82–83`).
Inputs needed: Prices of `y(t)` and `x_1(t)` (for pair/index spread) or price `y(t)` and bar volume `T(t)` + prior day total volume (for single-asset volume-modulated Kalman filter).
Parameters the author leaves open: State-transition noise ratio `delta` and measurement variance `V_e` (set to `delta = 0.0001, V_e = 0.001` in `Example 3.3` "with the benefit of hindsight", `p. 78`; author cites Rajamani & Rawlings 2007/2009 autocovariance least squares to estimate `V_w, V_e`), entry multiplier on `sqrt(Q(t))` (`1.0` in `Example 3.3`), and benchmark volume fraction `T_max / Vol_{d-1}` (`p. 83`, `not specified`). [Suggestion: on SPY `2016–19` design data, calibrate `(delta, V_e)` via MLE / grid `{1e-5, 1e-4, 1e-3}` and set `T_max = 0.02 * Vol_{d-1}` for 1m bars, freezing on `2020–23` confirm.]
How the author says to confirm it: Compare out-of-sample APR and Sharpe ratio of the Kalman filter spread strategy against fixed-lookback OLS Bollinger Bands (`4B.17`).
Author's claimed result, if any:
  - `EWA–EWC` Kalman Filter strategy (`Example 3.3`, April 2006 – April 2012, `delta = 0.0001, V_e = 0.001`): APR `26.2%`, Sharpe `2.4` before transaction costs — outperforming fixed-lookback Johansen linear (`12.6%`, Sharpe `1.4`) (author's claim, unverified).
How it could be measured:
  - On SPY `2016–19` (design) -> `2020–23` (confirm): (1) run the 2-state Kalman Filter on 1m RTH `SPY` vs `QQQ`/`IWM`/`RSP`/`ES` (trading single-leg `SPY` per `5B.14` when `|e(t)| > k * sqrt(Q(t))`), and (2) run the corrected Volume-Modulated Kalman Fair-Value filter (`Eq. 3.20` fixed) on 1m SPY bars, comparing net after-cost expectancy against Round 1's failed static AVWAP cross (`Group C`).
Conflicts:
  - What is already disproven here: Round 1 Group C (Shannon static swing AVWAP cross) and Group B1 (volume sequences) failed on 15m/1h SPY (`t = 1.24`, not significant).
  - What is genuinely different: Static AVWAP weights cumulative volume equally regardless of time elapsed, whereas the Volume-Modulated Kalman Filter (`Eq. 3.16–3.20` fixed) weights *both* recency and relative trade size (`K(t) = min(T(t), T_max)/T_max`) and produces an exact real-time error-variance band `sqrt(Q(t))` that widens on low-volume noise and snaps to fair value on large institutional prints.
```

---

### Method 4B.22 — Trend-Filtered Intraday Buy-on-Gap / Short-on-Gap S&P 500 Mean-Reversion Setup (with `VIX > 35` Amplification)

```
Layer: 4 (cross-ref Round 2 Method 4B.6 Asymmetric Opening Gaps & 4B.26 Opening-Gap Momentum, Layer 8 Method 8B.10 VIX leading risk indicator)
Method name: Trend-Filtered Intraday Buy-on-Gap / Short-on-Gap S&P 500 Reversion Setup
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 4, Example 4.1, pp. 92–96 / pdf pp. 110–114 & Ch. 8, p. 184 / pdf p. 202
What it claims to identify or do: Exploits intraday open-to-close mean reversion of liquidity-driven opening panic gaps in S&P 500 stocks by requiring BOTH an extreme overnight gap beyond yesterday's low/high (scaled by 90-day volatility) AND a superimposed 20-day counter-gap trend filter (`Open > SMA_20` for gap-downs; `Open < SMA_20` for gap-ups) that screens out fundamental/news collapses.
Exact rule:
  1. LONG SETUP — BUY-ON-GAP WITH SUPERIMPOSED 20-DAY UPTREND FILTER (Example 4.1, pp. 93–94):
     - Universe: S&P 500 constituent stocks (or sector ETFs / SPY).
     - Volatility Benchmark: 90-day rolling SD of daily close-to-close returns lagged by 1 trading day:
         sigma_{C2C,90d,i}(t - 1) = SD(R_{C2C,i}(t - 90 : t - 1))
     - Gap Definition (measured from yesterday's LOW, NOT yesterday's close!):
         retGap_i(t) = (Open_i(t) - Low_i(t - 1)) / Low_i(t - 1)
     - Condition 1 (Panic Gap-Down Below Prior Low):
         Open_i(t) < Low_i(t - 1) * (1 - entryZscore * sigma_{C2C,90d,i}(t - 1)),   with `entryZscore = 1.0`.
     - Condition 2 (Superimposed 20-Day Momentum Filter — MANDATORY, Rule 2, p. 93):
         Open_i(t) > SMA_{20}(Close_i, t - 1)
       (Chan notes on `p. 95` that omitting Rule 2 suffered diminishing returns from 2009 onward because large gap-downs below `SMA_20` reflect adverse corporate news that trends rather than reverts.)
     - Selection & Sizing (Rule 3, p. 93): Rank qualifying stocks by `retGap_i(t)` ascending (most negative gap first) and buy top `topN = 10` stocks (weighting each `1 / topN` of capital).
     - Exit (Rule 4, p. 93): Liquidate all positions at the `16:00 ET` market close (`retO2C = (Close_i(t) - Open_i(t)) / Open_i(t)`).
  2. SHORT SETUP — SHORT-ON-GAP MIRROR WITH 20-DAY DOWNTREND FILTER (p. 95):
     - Condition 1: `Open_i(t) > High_i(t - 1) * (1 + 1.0 * sigma_{C2C,90d,i}(t - 1))`.
     - Condition 2: `Open_i(t) < SMA_{20}(Close_i, t - 1)`.
     - Rank by `(Open_i(t) - High_i(t - 1)) / High_i(t - 1)` descending, short top `topN = 10` at open, cover at `16:00 ET` close (or hedge with S&P 500 futures, `p. 95`).
  3. `VIX > 35` REGIME AMPLIFICATION RULE (Ch. 8, p. 184):
     - Unlike opening-gap breakout momentum (`4B.26`) which fails when `VIX(t - 1) > 35`, Buy-on-Gap mean reversion thrives in panic regimes (`VIX(t - 1) > 35` doubles APR from `8.7%` to `17.2%`, Sharpe `1.4`, `p. 184`) -> NEVER disable Buy-on-Gap during high-VIX regimes.
Timeframes it applies to: Daily signal check at `09:30 ET` open (or `09:28–09:30 ET` ARCA/primary pre-open auction indication, `p. 95`) with intraday hold `09:30 -> 16:00 ET`.
Inputs needed: Daily OHLC prices of S&P 500 constituents (or SPY / sector ETFs) and prior-day VIX close.
Parameters the author leaves open: Pre-open execution timestamp to avoid look-ahead on official open prints (`p. 95`, recommends pre-open indicative prices or `09:31 ET` executable 1m close), optional intraday profit caps (`p. 96`, `not specified`), and index-level SPY `entryZscore` if applied directly to SPY rather than constituent stocks. [Suggestion: on SPY 1m bars `2016–23`, test (a) direct SPY level with `entryZscore in {0.5, 1.0}` using `09:31 ET` price vs `Low(t-1)` gated by `Open(t) > SMA_20(Close, t-1)`, and (b) S&P 500 sector-ETF Buy-on-Gap vs Short-on-Gap breadth at `09:31 ET` triggering directional `SPY`/`MES` O2C.]
How the author says to confirm it: Backtest on survivorship-bias-free S&P 500 constituents using primary-exchange (or `09:31 ET` executable) open and `16:00 ET` close prices, verifying APR, Sharpe, MaxDD, and `VIX(t-1) > 35` regime lift.
Author's claimed result, if any:
  - Buy-on-Gap on S&P 500 stocks (`Example 4.1`, May 11, 2006 – April 24, 2012): APR `8.7%`, Sharpe `1.5` before costs (and APR `17.2%`, Sharpe `1.4` on days following `VIX > 35`, `p. 184`); Chan states he traded a live version profitably (`p. 94`, author's claim, unverified, survivorship bias present in book dataset).
  - Short-on-Gap mirror (May 2006 – April 2012, `p. 95`): APR `46%`, Sharpe `1.27` before costs with steeper drawdowns (author's claim, unverified).
How it could be measured:
  - On SPY `2016–19` (design) -> `2020–23` (confirm): using `09:31 ET` executable 1m price as `Open(t)`, test Chan's exact dual filter (`Open(t) < Low(t-1)*(1 - k*sigma_90d)` AND `Open(t) > SMA_20(Close, t-1)` for Long; mirror for Short) for `k in {0.5, 1.0}` held to `16:00 ET`, net of `1–2 bp` SPY/MES costs.
Conflicts:
  - What is already disproven here: Round 1 generic gap fade (`layer4_batch_report.txt`) and Round 2 `4B.6` note that *unconditional* SPY opening-gap fades fail after costs because large downward gaps below trend continue.
  - What is genuinely different: Chan's mandatory `Rule 2` (`Open(t) > SMA_20` for gap-downs below `Low_{t-1}`; `Open(t) < SMA_20` for gap-ups above `High_{t-1}`) explicitly *forbids* fading with-trend breakdown/breakout gaps and isolates strictly counter-trend panic gaps beyond yesterday's extreme, pairing naturally with `4B.26` (`VIX <= 35` breakout vs `VIX > 35` fade).
```

---

### Method 4B.23 — `SPY` vs Cointegrated S&P 500 Constituent Subset Arbitrage & Intraday `09:30 -> 16:00` Cross-Sectional C2O Relative-Return Reversion

```
Layer: 4 (cross-ref Layer 3 Method 3.37 Megacap CWV / Constituent VPCI, Layer 4 Method 4B.18 Open-to-Open Khandani–Lo, Layer 5 Method 5B.14)
Method name: SPY vs Cointegrated S&P 500 Constituent Subset Arbitrage & Intraday Open-to-Close Cross-Sectional C2O Mean Reversion
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 4, Examples 4.2 & 4.4, pp. 96–105 / pdf pp. 114–123 (citing Khandani & Lo 2007)
What it claims to identify or do: Captures two multi-asset S&P 500 mean-reversion edges complementary to `4B.18` (Open-to-Open): (1) a cointegrated subset arbitrage between `SPY` and the proper subset of S&P 500 constituents that individually pass a 252-day Johansen test with `SPY`, and (2) an intraday parameterless `09:30 -> 16:00 ET` cross-sectional portfolio that fades each stock's overnight close-to-open gap relative to the equal-weighted S&P 500 open.
Exact rule:
  1. SETUP A — `SPY` VS COINTEGRATED S&P 500 CONSTITUENT SUBSET ARBITRAGE (Example 4.2, pp. 97–102):
     - Step 1 (Individual Constituent Johansen Screen): Over a `252`-trading-day training window, for each S&P 500 stock `s` with `> 250` valid prices, run bivariate Johansen (`p = 0, k = 1`) on `[Close_s, Close_SPY]`. Retain stock `s` in subset `C` if Trace statistic `lr1(1) > cvt(1, 1)` (`>= 90%` confidence; selected `98` stocks in 2007).
     - Step 2 (Equal-Capital Constituent Basket Confirmation): Form log-market-value series of an equal-dollar portfolio of `C`:
         logMktVal_long(t) = sum_{s in C} log(Close_s(t))
       Run a second bivariate Johansen test (`p = 0, k = 1`) on `[logMktVal_long(t), log(Close_SPY(t))]` (`>= 95%` confidence) and extract largest-eigenvalue eigenvector `v_1 = [w_basket, w_SPY]^T`.
     - Step 3 (5-Day Linear Z-Score Spread Rule, p. 100):
         y_port(t) = w_basket * logMktVal_long(t) + w_SPY * log(Close_SPY(t))
         numUnits(t) = -(y_port(t) - SMA_5(y_port, t)) / SD_5(y_port, t)
       Allocate dollar capital `numUnits(t) * w_basket` to each stock in `C` and `numUnits(t) * w_SPY` to `SPY`. (Retrain subset `C` and `v_1` periodically on a rolling `252`-day window, `p. 100`.)
  2. SETUP B — INTRADAY `09:30 -> 16:00 ET` CROSS-SECTIONAL OVERNIGHT-GAP REVERSION (Example 4.4, pp. 102–105):
     - At `09:30 ET` open on day `t`, compute each stock/sector's overnight close-to-open return:
         r_{i,C2O}(t) = (Open_i(t) - Close_i(t - 1)) / Close_i(t - 1)
         r_bar_{C2O}(t) = (1 / N) * sum_{j=1}^N r_{j,C2O}(t)
     - Parameterless Dollar-Neutral Weights (`Eq. 4.1` applied to C2O returns, `pp. 103, 105`):
         w_i(t) = -(r_{i,C2O}(t) - r_bar_{C2O}(t)) / sum_{k=1}^N |r_{k,C2O}(t) - r_bar_{C2O}(t)|
     - Enter at `09:30 ET` open and liquidate 100% flat at `16:00 ET` close the same day:
         R_port(t) = sum_{i=1}^N w_i(t) * ((Close_i(t) - Open_i(t)) / Open_i(t))
       (Distinct from `4B.18` Open-to-Open overnight hold: strictly zero overnight risk, though double daily turnover!)
Timeframes it applies to: Daily close-to-close (`Setup A`) and intraday open-to-close `09:30–16:00 ET` (`Setup B`); `Box 4.1 (p. 97)` also notes high-frequency intraday index arbitrage when `ES`/`SPY` lag component stocks.
Inputs needed: Daily Open and Close prices of `SPY` and S&P 500 constituents (or 11 SPDR sector ETFs / `RSP` equal-weight S&P 500 / top megacaps as a low-friction proxy).
Parameters the author leaves open: Retraining cadence for the 252-day Johansen subset `C` (`p. 100` notes performance decayed late in 2008–2012 without periodic retraining), and optional P/E or earnings-revision filter in Setup B (`pp. 104–105`, `not specified`). [Suggestion: adapt to single-instrument `SPY`/`MES` trading on `2016–23` by computing (a) quarterly-retrained 252d Johansen `L = 5` Z-score of `SPY` vs its cointegrated sector/megacap basket, and (b) `09:31 ET` cap-weighted vs equal-weighted (`SPY` vs `RSP`) overnight divergence `r_{SPY,C2O} - r_{RSP,C2O}`, trading ONLY `SPY`/`MES` to `16:00 ET`!]
How the author says to confirm it: Verify out-of-sample Johansen cointegration (`p < 0.05`) and check Sharpe/APR net of transaction costs and primary-exchange open/close execution slippage (`p. 105`).
Author's claimed result, if any:
  - `SPY` vs `98` Cointegrated SPX Constituents (`Example 4.2`, Jan 2, 2008 – Apr 9, 2012 OOS): APR `4.5%`, Sharpe `1.3` before costs (author's claim, unverified).
  - Intraday Open-to-Close Linear Long-Short on SPX (`Example 4.4`, Jan 2, 2007 – Dec 30, 2011): APR `73%`, Sharpe `4.7` before costs (author's claim, unverified — subject to open-auction noise and double daily turnover; compare `4B.18` Open-to-Open which halves turnover).
How it could be measured:
  - On SPY `2016–19` (design) -> `2020–23` (confirm): test (1) `SPY` vs `RSP` overnight close-to-`09:31 ET` divergence fade held to `16:00 ET` trading ONLY `SPY`/`MES`, and (2) rolling 252d Johansen `L = 5` residual between `SPY` and its cointegrated sector/megacap basket, net of `1–2 bp` costs.
Conflicts:
  - What is already disproven here: Round 1 showed univariate SPY chart/volume indicators have no reliable predictive edge on `2016–23`.
  - What is genuinely different: Exploits cross-sectional relative mispricing between `SPY` (cap-weighted index) and its own underlying constituents/equal-weighted peers (`logMktVal_long` vs `log(SPY)` and `r_{SPY,C2O} - r_{RSP,C2O}`), isolating index-vs-constituent order-flow dispersion rather than univariate price patterns.
```

---

### Method 4B.24 — Post-2008 Dollar-Weighted `ES–VX` Stationary Portfolio Mean Reversion, `VX_back / VX_front` Ratio Reversion & Simon–Campasano Daily Roll-Basis Momentum

```
Layer: 4 (cross-ref Round 1 Methods 4.5 VIX-VX Basis, 4.32 VIX Contango, 4.34 Index VRP, Round 2 Method 4B.7 VRP Gate & 4B.21 Kalman Filter)
Method name: Post-2008 Dollar-Weighted `50*ES + 390.6*VX` Stationary Portfolio Mean Reversion, `VX_back / VX_front` 15-Day Ratio Reversion & Simon–Campasano Daily Roll-Basis Momentum
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 5, pp. 122, 126–131 / pdf pp. 140, 144–149 (Eq. 5.11, Figures 5.6, 5.8, 5.10–5.12) & Ch. 6, pp. 143–144 / pdf pp. 161–162 (Figure 6.4; citing Simon & Campasano 2012)
What it claims to identify or do: Demonstrates that while spot `VIX` is stationary (ADF 99%), front-month `VX` futures do NOT mean-revert unconditionally due to persistent `~-50%/yr` contango roll yield — and provides three computable setups pricing VX roll decay explicitly: (1) a single-regime dollar-weighted stationary portfolio of `ES` ($50/pt) and `VX` ($1,000/pt), (2) a 15-day Z-score mean-reversion rule on `VX_back / VX_front`, and (3) Simon & Campasano's hedged `ES + VX` 1-day roll-basis momentum rule (`|VX_1 - VIX| > 0.10 * T_settle`).
Exact rule:
  1. SETUP A — DOLLAR-WEIGHTED `ES + VX` STATIONARY PORTFOLIO MEAN REVERSION (Ch. 5, pp. 129–131, Eq. 5.11):
     - **Regime Separation Rule (`pp. 129–130`):** Never fit an ES–VX cointegration regression across a structural volatility regime shift (Chan documents 2004–May 2008 vs post-Aug 2008). Train on a single-regime `500`-trading-day window.
     - **Dollar-Notional Regression (`Eq. 5.11, p. 130`):** Convert front-month `ES` (`$50/pt`) and front-month `VX` (`$1,000/pt`) to dollar notional and fit OLS over the `500`-day training window:
         ES(t) * 50 = -h_VX * (VX(t) * 1000) + mu_dollar + resid(t)
       (Post-Aug 2008 training fit: `h_VX = 0.3906`, `mu_dollar = $77,150`, `sigma_resid = $2,047`.)
     - **Stationary Portfolio Value:**
         V_port(t) = 50 * ES(t) + h_VX * 1000 * VX(t)
       (i.e., LONG `1` `ES` + LONG `0.3906` `VX`, or equivalent delta-notional in `SPY`/`MES` + `VXM`).
     - **Bollinger Entry/Exit (`p. 130`):**
       * SHORT `V_port` (`-1 ES, -0.3906 VX`) when `V_port(t) - mu_dollar > +1.0 * sigma_resid`.
       * BUY `V_port` (`+1 ES, +0.3906 VX`) when `V_port(t) - mu_dollar < -1.0 * sigma_resid`.
       * Exit when `V_port(t)` reverts to `mu_dollar`.
  2. SETUP B — `VX` CALENDAR-SPREAD RATIO (`VX_back / VX_front`) 15-DAY MEAN REVERSION (Ch. 5, pp. 126–127):
     - `R_VX(t) = VX_back(t) / VX_front(t)` (passes ADF 99% stationarity even though `VX_front` alone is non-stationary).
     - `Z_VX(t) = (R_VX(t) - SMA_{15}(R_VX, t)) / SD_{15}(R_VX, t)`.
     - Hold linear position `numUnits(t) = -Z_VX(t)` in the equal-dollar calendar spread (`long VX_back / short VX_front` when `Z_VX < 0`, mirror when `Z_VX > 0`).
  3. SETUP C — SIMON & CAMPASANO (2012) HEDGED `VX + ES` DAILY ROLL-BASIS MOMENTUM (Ch. 6, pp. 143–144):
     - Let `T_settle(t)` = exact number of trading days remaining until front-month `VX` settlement (day after contract expiration, `p. 144`).
     - Daily roll-basis threshold = `0.10 * T_settle(t)` (i.e., `0.10` VIX points per trading day to settlement):
       * **Steep Contango Roll-Down Carry:** If `VX_front(t) - VIX(t) > +0.10 * T_settle(t)` -> SHORT `0.3906 VX_front` AND SHORT `1.0 ES` at close of day `t`, hold `1` trading day (`t -> t+1`).
       * **Steep Backwardation Roll-Up Carry:** If `VX_front(t) - VIX(t) < -0.10 * T_settle(t)` -> BUY `0.3906 VX_front` AND BUY `1.0 ES` at close of day `t`, hold `1` trading day (`t -> t+1`).
       * Otherwise: hold flat (`0` contracts).
Timeframes it applies to: Daily synchronized `16:00 / 16:15 ET` settlement/close bars (`1`-day hold for Setup C; multi-day for Setups A & B).
Inputs needed: Synchronized daily `16:00 ET` prices (`AT pp. 15–16`) of `ES` (or `SPY`), spot `VIX`, `VX_1`, `VX_2`, and exact `VX` settlement calendar (`T_settle`).
Parameters the author leaves open: Rolling vs fixed `500`-day update of `h_VX`, `mu_dollar`, `sigma_resid` in Setup A (Chan used a fixed post-Aug 2008 500d window for July 2010–May 2012 OOS), and single-leg `SPY`/`MES` conditioning vs two-leg `ES + VX` execution. [Suggestion: on `2016–19` (design) -> `2020–23` (confirm), test rolling 500d OLS (or Kalman `4B.21`) for `50*ES` vs `1000*VX_1`, and evaluate both (a) 2-leg hedged `ES/MES + VX/VXM` and (b) single-leg `SPY`/`MES` gated by `(VX_1 - VIX)/T_settle` and `V_port` Z-score.]
How the author says to confirm it: ADF stationarity (`>= 99%`) on `V_port` and `VX_back / VX_front`, plus out-of-sample APR and Sharpe on held-out post-training years without refitting.
Author's claimed result, if any:
  - Setup A (`ES + 0.3906 VX` Bollinger, July 29, 2010 – May 8, 2012 OOS, `p. 131`): APR `12.3%`, Sharpe `1.4` before costs, strong gains during Aug 2011 downgrade spike (author's claim, unverified).
  - Setup B (`VX_back / VX_front` 15d ratio, Oct 27, 2008 – Apr 23, 2012, `p. 127`): APR `17.7%`, Sharpe `1.5` before costs (performed poorly pre-Oct 2008 regime shift; author's claim, unverified).
  - Setup C (Simon–Campasano `VX + ES` 1-day roll momentum, July 29, 2010 – May 7, 2012 OOS, `p. 144`): APR `6.9%`, Sharpe `1.0` before costs (author's claim, unverified).
How it could be measured:
  - Evaluate Setups A & C on `SPY`/`ES` + `VX` daily data across `2016–19` (design) -> `2020–23` (confirm), plus single-leg `SPY`/`MES` directional conditioning on `(VX_1 - VIX)/T_settle > +0.10` vs `< -0.10`, net of `1–2 bp` costs.
Conflicts:
  - What is already disproven here: Unconditional intraday technical setups failed on SPY `2016–23`.
  - What is genuinely different: Directly prices the structural `-50%/yr` VIX futures roll yield and `-0.75` daily `ES–VX` correlation (`p. 143`) into an explicit dollar-hedged state variable (`50*ES + 390.6*VX` and `(VX_1 - VIX)/T_settle`), complementing Round 1 Methods `4.5` & `4.32` with exact contract-multiplier hedge ratios (`0.3906 VX` per `1 ES`, or `1.0 mini-VXM` per `~0.256 ES` / `~1.28 MES`).
```

---

### Method 4B.25 — Non-Overlapping Lag/Hold Correlation Gate, Tranche-Staggered TSMOM, Combined Momentum + Pullback Filter & 3-Tier Monte Carlo Audit

```
Layer: 4 (cross-ref Round 1 Method 4.2, Layer 8 Method 8B.10 zero profit-cap & signal-flip exit)
Method name: Non-Overlapping Lag/Hold Correlation Gate (`Box 6.1`), Combined Time-Series Momentum + Pullback Filter & 3-Tier Monte Carlo Significance Audit
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 1 Example 1.1 (pp. 18–21 / pdf pp. 36–39) & Ch. 6 (pp. 134–141 / pdf pp. 152–159, Box 6.1, Tables 6.1–6.2, Example 6.1; citing Moskowitz, Ooi & Pedersen 2012)
What it claims to identify or do: Prevents false momentum detection from overlapping return windows by testing strictly non-overlapping `(lookback, holddays)` pairs (stepped by `max(lookback, holddays)`), combines long-horizon time-series momentum (`Close(t) > Close(t - L_long)`) with a shorter-horizon mean-reversion pullback filter (`Close(t) < Close(t - L_short)`), and audits passing strategies against kurtosis-matched and entry-date-permutation nulls.
Exact rule:
  1. NON-OVERLAPPING RETURN-PAIR CORRELATION GATE (Box 6.1, pp. 135–137):
     - Across candidate grid `lookback in {1, 5, 10, 25, 60, 120, 250}` and `holddays in {1, 5, 10, 25, 60, 120, 250}` bars:
       a. Compute lagged return `R_lag(t) = (Close(t) - Close(t - lookback)) / Close(t - lookback)` and forward return `R_fut(t) = (Close(t + holddays) - Close(t)) / Close(t)`.
       b. Subsample strictly non-overlapping indices with step `Delta = max(lookback, holddays)`: `indepSet = 1 : max(lookback, holddays) : T`.
       c. Compute Pearson correlation `cc` (and `corr(sign(R_lag), sign(R_fut))`) and `pval` on `indepSet`.
       d. Select `(lookback, holddays)` pairs with `cc > 0`, `pval < 0.05`, and shortest `holddays` (maximizing independent trades and Sharpe, `p. 136`).
  2. TRANCHE-STAGGERED TIME-SERIES MOMENTUM (`TSMOM`, Example 6.1, p. 138):
     - Given validated `(lookback, holddays)` (e.g., `(250, 25)` TU, `(100, 10)` BR, `(40, 40)` HG): generate tranche signal `S(t) = sign(Close(t) - Close(t - lookback))`, hold each tranche `holddays` bars with weight `1 / holddays`: `pos(t) = (1 / holddays) * sum_{h=0}^{holddays-1} S(t - h)`.
  3. COMBINED LONG-HORIZON MOMENTUM + SHORT-HORIZON PULLBACK FILTER (Ch. 6, p. 140):
     - With `L_long = 40` and `L_short = 30` trading days (`L_short < L_long`):
       * Enter/hold LONG (`+1`) at close of bar `t` iff `Close(t) > Close(t - L_long)` AND `Close(t) < Close(t - L_short)`.
       * Enter/hold SHORT (`-1`) at close of bar `t` iff `Close(t) < Close(t - L_long)` AND `Close(t) > Close(t - L_short)`.
       * Otherwise flatten (`pos(t) = 0`).
  4. THREE-TIER MONTE CARLO SIGNIFICANCE AUDIT (Ch. 1, Example 1.1, pp. 18–21):
     - Audit any passing momentum backtest against 3 null benchmarks: (i) Gaussian daily Sharpe `sqrt(T) * SR >= 2.326` (`p <= 0.01`, Table 1.1, `p. 17`), (ii) `10,000` Pearson-system simulated return paths matching empirical `(mean, std, skew, kurtosis)` with zero serial correlation (`pearsrnd`), and (iii) `100,000` random trade-entry-date permutations (`randperm`) preserving exact long/short counts and holding periods. (Reject strategies where fat kurtosis alone generates `>= 5%` random-path beats.)
Timeframes it applies to: Daily bars (`Ch. 6`) or intraday multi-bar horizons (`15m`/`65m`/`1h` screened via `Box 6.1`).
Inputs needed: Close price series `Close(t)` of `SPY` / `ES` / `MES`.
Parameters the author leaves open: Exact `(L_short, L_long)` pair for equity index futures (`(30, 40)` days given on `p. 140` for `CL`, adding equity index futures `IBX` and `SXF` to the profitable table). [Suggestion: run `Box 6.1` non-overlapping correlation grid on SPY `2016–19` across both daily `L in {5, 10, 20, 30, 40, 60, 120, 250}` and intraday `15m`/`65m` bars, and test exact `(30d, 40d)` combined momentum-pullback on `2016–19` design -> `2020–23` confirm.]
How the author says to confirm it: Non-overlapping correlation `p < 0.05` (`Box 6.1`), OOS Sharpe `>= 1.0`, and passing the 3-tier Monte Carlo moment-matched + entry-date-permutation audit (`Example 1.1`).
Author's claimed result, if any:
  - Pure TSMOM (`Example 6.1`, Table 6.2, June 2004 – May 2012): TU `(250, 25)` APR `1.7%` unlevered, Sharpe `1.04`, MaxDD `-2.5%` (`p = 0.0000` on 100k entry-date permutations, `p = 0.1166` on 10k kurtosis-matched Pearson sims); BR `(100, 10)` APR `17.7%`, Sharpe `1.09`; HG `(40, 40)` APR `18.0%`, Sharpe `1.05` (author's claim, unverified).
  - Combined `(L_short = 30, L_long = 40)` Momentum + Pullback (`p. 140`): CL APR `12%`, Sharpe `1.1`, turning 7 additional futures (including equity index futures `IBX` and `SXF`) profitable while lifting Sharpe of existing contracts (author's claim, unverified).
How it could be measured:
  - On SPY `2016–19` (design) -> `2020–23` (confirm): (1) run `Box 6.1` non-overlapping correlation grid on 1m/15m/65m/daily SPY to identify whether *any* `(lookback, holddays)` pair has stable `cc != 0` (`p < 0.05`) across both halves; (2) test `(30d, 40d)` combined rule (and intraday `(30-bar, 40-bar)` equivalent) net of `1–2 bp` costs + 3-tier Monte Carlo audit.
Conflicts:
  - What is already disproven here: Round 1 showed pure intraday breakout (Crabel ORB Group D) failed confirmation on `2020–23` (`t = 0.67`), and unconditional 15m reversal (Group F) failed after costs.
  - What is genuinely different: First diagnoses via strictly non-overlapping `Box 6.1` correlation *which* horizon has true serial dependence before trading, and enters trend continuation *only during a counter-trend pullback* (`Close(t) < Close(t-30)` inside `Close(t) > Close(t-40)`), avoiding chasing extended highs.
```

---

### Method 4B.26 — Intraday Stop-Cascade & Event-Driven Momentum Setups (Opening Gap Breakout with `VIX <= 35`, Same-Day `PEAD` O2C, LETF `15:45` Rebalance & Signed Order-Flow Breakout)

```
Layer: 4 (cross-ref Round 2 Methods 4B.6 Opening Gaps, 4B.10 LETF Rebalancing, 4B.19 PEAD & 4B.22 Buy-on-Gap, Layer 8 Method 8B.10 VIX <= 35 gate)
Method name: Intraday Stop-Cascade & Event-Driven Momentum Setups (Opening Gap Breakout `VIX <= 35`, Same-Day `PEAD` O2C, LETF `15:45` MOC Rebalance & Signed Order-Flow / Stop-Hunt Breakout)
Source: Ernest P. Chan, Algorithmic Trading: Winning Strategies and Their Rationale (Wiley, 2013), Ch. 7, pp. 155–168 / pdf pp. 173–186 (Examples 7.1 & 7.2, Box 7.1, Figures 7.1–7.3; citing Bernard & Thomas 1989, Osler 2000/2001, Lyons 2001, Maslov & Mills 2001, Cheng & Madhavan 2009) & Ch. 8, p. 184 / pdf p. 202
What it claims to identify or do: Isolates four short-horizon intraday momentum mechanisms immune to multi-day momentum crashes: (1) overnight gap stop-order cascades beyond prior High/Low gated by `VIX(t-1) <= 35`, (2) same-day `09:30 -> 16:00 ET` post-earnings announcement drift (`PEAD`) triggered by `>= 0.5 SD` overnight earnings gaps, (3) `15:45 -> 16:00 ET` leveraged-ETF forced MOC rebalancing after `>= 2%` moves, and (4) signed transaction order-flow surges and round-number S/R stop-hunting cascades.
Exact rule:
  1. SUB-SETUP A — VOLATILITY-SCALED OPENING GAP STOP-CASCADE BREAKOUT WITH `VIX <= 35` GATE (Example 7.1, pp. 156–157 & Ch. 8, p. 184 — WITH VERIFIED CODE ERRATUM FIX):
     - Volatility Benchmark: 90-day rolling SD of daily close-to-close returns lagged by 1 day, `sigma_{C2C,90d}(t - 1)`.
     - Entry at Market Open (`09:30 ET`, `entryZscore = 0.1`):
       * Go LONG (`+1`) if `Open(t) > High(t - 1) * (1 + 0.1 * sigma_{C2C,90d}(t - 1))`.
       * Go SHORT (`-1`) if `Open(t) < Low(t - 1) * (1 - 0.1 * sigma_{C2C,90d}(t - 1))`.
     - **MANDATORY LEADING RISK GATE (`Ch. 8, p. 184`):** Require `VIX(t - 1) <= 35`. When `VIX(t - 1) > 35`, DO NOT trade Opening Gap Momentum (FSTX APR collapses `13.0% -> 2.6%`, Sharpe `1.4 -> 0.16` as panic gaps mean-revert via `4B.22`!).
     - Exit: Liquidate flat at `16:00 ET` market close.
     - **Verified Code Erratum Fix (`book p. 156 / pdf p. 174`):** Printed MATLAB code writes `ret = positions .* (op - cl) ./ op;` (inverted short return!). Corrected equation: `ret = positions .* (cl - op) ./ op;` (matching `Example 7.2, p. 161`).
  2. SUB-SETUP B — SAME-DAY INTRADAY `PEAD` OPEN-TO-CLOSE DRIFT (Box 7.1 & Example 7.2, pp. 158–162):
     - Event Filter: S&P 500 stocks announcing earnings strictly after prior `16:00 ET` close (`AMC`) or before today's `09:30 ET` open (`BMO`) (`earnann_i(t) == 1`).
     - Overnight Return & 90-Day Benchmark:
         retC2O_i(t) = (Open_i(t) - Close_i(t - 1)) / Close_i(t - 1)
         stdC2O_i(t) = SD(retC2O_i(t - 89 : t))
     - Entry at `09:30 ET` Open: Buy (`+1`) if `earnann_i == 1` AND `retC2O_i >= +0.5 * stdC2O_i`; Short (`-1`) if `earnann_i == 1` AND `retC2O_i <= -0.5 * stdC2O_i` (zero EPS consensus parsing required).
     - **Mandatory Same-Day Close Exit (`pp. 161–162`):** Liquidate 100% at `16:00 ET` close — do NOT hold overnight (modern post-PEAD overnight drift turned negative as horizon compressed to intraday, reinforcing `4B.19`).
  3. SUB-SETUP C — LEVERAGED-ETF `15:45 -> 16:00 ET` MOC REBALANCE MOMENTUM (Ch. 7, pp. 163–164):
     - At `15:45 ET`, compute `R_{C2,15:45}(t) = (P_{15:45}(t) - Close(t - 1)) / Close(t - 1)`.
     - Go LONG if `R_{C2,15:45}(t) > +0.02` (`+2.0%`), SHORT if `R_{C2,15:45}(t) < -0.02` (`-2.0%`); exit at `16:00 ET` close. (Cross-ref `4B.10` Ivanov–Lenkey attenuation warning!)
  4. SUB-SETUP D — SIGNED ORDER-FLOW SURGE & ROUND-NUMBER S/R STOP-CASCADE BREAKOUT (Ch. 7, pp. 164–168 & Ch. 8, p. 185):
     - Signed Order Flow (`pp. 167–168`, Lyons 2001): Classify ticks as `+V_k` at ask / `-V_k` at bid; compute cumulative signed order flow `OF_L(t) = sum_{k in [t-L, t]} signed_V_k`.
     - Stop-Cascade Breakout (`p. 167`, Osler 2000/2001): Breach of a round-number or published daily S/R level accompanied by same-sign `OF_L(t)` triggers a short-term stop cascade in the breach direction.
Timeframes it applies to: Intraday open-to-close (`09:30–16:00 ET`, Sub-Setups A & B), final 15 minutes (`15:45–16:00 ET`, Sub-Setup C), and tick / 1-minute bars (Sub-Setup D).
Inputs needed: Daily/1m OHLCV bars for `SPY` / S&P 500 constituents, prior-day `VIX` close, `AMC`/`BMO` earnings release timestamps, and signed trade/quote tick data.
Parameters the author leaves open: Optional shorter intraday PEAD exit earlier than `16:00 ET` (`p. 162`, notes shorter intraday hold may improve returns), and exact lookback `L` & threshold for signed order flow `OF_L(t)` (`p. 168`, `not specified`). [Suggestion: on SPY `2016–23`, test (1) Sub-Setup A (`0.1 * sigma_90d` gap beyond prior High/Low gated by `VIX(t-1) <= 35`, paired against `4B.22` fade when `VIX(t-1) > 35`), (2) Sub-Setup B aggregated to SPY on peak megacap earnings mornings (`>= 10%` SPX market cap reporting `AMC`/`BMO` with net cap-weighted `|retC2O| >= 0.5 * stdC2O`), and (3) Sub-Setup C (`15:45 -> 16:00 ET` after `|R| > 2%`).]
How the author says to confirm it: Backtest open-to-close (or `15:45–16:00`) returns net of transaction costs and verify `VIX(t-1) <= 35` regime separation.
Author's claimed result, if any:
  - Sub-Setup A (Opening Gap Momentum on `FSTX`, `Example 7.1`, July 2004 – May 2012, `p. 156`): APR `13%`, Sharpe `1.4` gross (collapses to APR `2.6%`, Sharpe `0.16` when `VIX(t-1) > 35`, `p. 184`); `GBPUSD` (`05:00–17:00 ET`, 2007–2012): APR `7.2%`, Sharpe `1.3` (author's claim, unverified).
  - Sub-Setup B (Same-Day `PEAD` on SPX stocks, `Example 7.2`, Jan 2011 – Apr 2012, `p. 161`): Unlevered APR `6.7%` (`~27%` at 4x intraday leverage), Sharpe `1.5` gross across max 30 concurrent names (author's claim, unverified).
  - Sub-Setup C (LETF `15:45–16:00 ET` on `DRN`, Oct 2011 – Oct 2012, `p. 164`): APR `15%`, Sharpe `1.8` gross (author's claim, unverified).
How it could be measured:
  - On SPY 1m bars `2016–19` (design) -> `2020–23` (confirm): test (1) Sub-Setup A (`Open > High_{t-1}*(1 + 0.1*sigma_90d)` or `< Low_{t-1}*(1 - 0.1*sigma_90d)` with `VIX_{t-1} <= 35`), (2) Sub-Setup B (megacap earnings-morning net surprise drift on SPY `09:31 -> 16:00 ET` and `09:31 -> 11:00 ET`), and (3) Sub-Setup C (`15:45 -> 16:00 ET` after `|R| > 2%`), net of `1–2 bp` SPY/MES costs.
Conflicts:
  - What is already disproven here: Round 1 ORB (`Group D`) failed `2020–23` (`t = 0.67`), and unconditional late-day momentum (`layer3_report.txt`) failed; `4B.10` (Ivanov & Lenkey) also warns LETF flow impact on S&P 500 is `< 1 bp`.
  - What is genuinely different: Sub-Setup A triggers strictly on overnight gap beyond prior High/Low gated by `VIX(t-1) <= 35` (handing `VIX > 35` days to `4B.22` mean reversion), Sub-Setup B trades verified `AMC`/`BMO` earnings-announcement mornings with `>= 0.5 SD` gaps, and Sub-Setup C fires at `15:45 ET` strictly on `>= 2%` extreme-move days.
```


---

## PART V — INDEX VARIANCE PREMIUM, VIX TERM STRUCTURE, EVENT VOLATILITY & LEVERAGED-ETF REALIZED VARIANCE (EUAN SINCLAIR, *VOLATILITY TRADING*, 2ND ED., WILEY 2013)

---

### Method 4B.27 — VIX-Level & VIX-EWMA Gated Index Variance Risk Premium (`VRP`) Short Strangle / Straddle & Short 30-Delta Risk-Reversal Skew Harvesting

```
Layer: 4 (cross-ref Round 2 Method 4B.7 VRP Gate & 5B.3 Natenberg IV-anchored spreads, Layer 8 Method 8B.12 Zakamouline hedging bands)
Method name: VIX-Level (`VIX < 35`) & Declining-VIX (`VIX < EWMA_0.95`) Gated Index Short Strangle / Straddle & Short 30-Delta Risk-Reversal Skew Setup
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 3 (pp. 45–46: bull vs bear 30d vol regime), Ch. 4 (Table 4.3, pp. 62–65: VRP by VIX bucket), Ch. 11 (Figures 11.1–11.8, Table 11.1, pp. 213–222; citing Coval & Shumway 2001, Broadie, Chernov & Johannes 2009, Kozhan, Neuberger & Schneider 2011)
What it claims to identify or do: Captures the structural equity-index variance and skewness risk premia (which do NOT reliably exist on individual equities) while avoiding catastrophic crisis-regime losses by exploiting the empirical fact that percentage VRP is highest when VIX is low and turns sharply negative when `VIX > 50`.
Exact rule:
  1. EMPIRICAL VRP REGIME FILTER (Ch. 4 Table 4.3, S&P 500 Jan 1990 – May 2012, p. 63):
     - Percentage volatility spread `(VIX - RV) / RV` declines monotonically with VIX level:
       * `VIX < 20` (`3,102` days): **`+27.75%`**
       * `20 <= VIX < 30` (`1,925` days): **`+19.78%`**
       * `30 <= VIX < 40` (`407` days): **`+13.73%`**
       * `40 <= VIX < 50` (`111` days): **`+9.26%`**
       * `VIX >= 50` (`56` days): **`-11.52%`** (NEGATIVE — selling index vol in extreme panic destroys capital!)
     - Bull vs Bear Baseline (Ch. 3, p. 45, S&P 500 1990–2011): Median 30-day RV is **`12.1%`** when `Close > SMA_200` vs **`21.6%`** when `Close < SMA_200`.
  2. SETUP A — `VIX < 35` LEVEL-GATED SHORT SECOND-MONTH INDEX STRANGLE (Ch. 11, Figures 11.2–11.6, pp. 214–217):
     - Instrument: Broad equity index options (`SPX`/`XSP`/`SPY`/`QQQ`) — NEVER single stocks (`Table 11.1` shows Dow 30 single-stock short strangles yield negative Sharpe on `AA -0.22, GE -0.22, JPM -0.23, MRK -0.19` with `60%–92%` drawdowns!).
     - Expiration: Second-month expiration (rolling before front-month gamma explosion); strikes at `20-delta` (or `10-delta` / `30-delta` / ATM straddle).
     - Entry Gate: Hold short strangle ONLY when `VIX < 35` (sits flat/out during 2008-style crisis turmoil).
     - Delta Hedge: Rebalance delta weekly (or via Zakamouline bands, Method 8B.12) and statically cap tail jump risk with far-OTM long wings (`Ch. 6, p. 108`).
  3. SETUP B — DECLINING-VIX (`VIX < EWMA`) GATED SHORT STRANGLE (Ch. 11, Figure 11.7, pp. 217–218):
     - Compute `EWMA_t(VIX) = 0.95 * EWMA_{t-1}(VIX) + 0.05 * VIX_t` (`lambda = 0.95`).
     - Hold short second-month `20-delta` index strangle ONLY when `VIX_t < EWMA_t(VIX)`.
     - **Explicit Overfitting Warning (`pp. 217–218`):** Sinclair warns the EWMA filter is *less robust* than the simple `VIX < 35` level filter because most outperformance occurred pre-2004 in oscillatory VIX regimes (`2000–2003`); post-2004 both filters produced similar equity doubling.
  4. SETUP C — SHORT 30-DELTA INDEX RISK REVERSAL (SKEWNESS PREMIUM, Ch. 11, Figure 11.8, pp. 219–220):
     - Sell 2nd-expiration `30-delta` OTM put + buy 2nd-expiration `30-delta` OTM call on `SPX`/`SPY`/`QQQ`, delta-hedging weekly — isolates index skew premium (citing Kozhan, Neuberger & Schneider 2011: ~50% of OTM put excess return on S&P 500 `1996–2009` stems from skewness risk premium).
Timeframes it applies to: Multi-week positional option trades (second-month expiration, weekly delta re-hedging, daily VIX regime check).
Inputs needed: Daily `SPX`/`SPY`/`QQQ` second-month option chains (10/20/30-delta & ATM), spot `VIX`, `EWMA(VIX, 0.95)`, and underlying prices for delta hedging.
Parameters the author leaves open: Exact wing-protection delta for jump inoculation (`p. 108`, `not specified`), exact exit/roll day prior to expiration (`not specified` — implied monthly roll at front expiry), and exact transaction-cost / bid-ask deduction in Figures 11.2–11.8 (`not specified`; strategy-based margin assumed on `\$100,000` capital). [Suggestion: test on European cash-settled `SPX`/`XSP` (avoiding American SPY pin/assignment risk per `8B.3–8B.4`) with `5-delta` static protective wings, comparing `VIX < 35`, `VIX < EWMA(0.95)`, and `SPY > SMA_200` across `2016–19` design -> `2020–23` confirm including Mar 2020!]
How the author says to confirm it: Evaluate annualized weekly return, compounded return, Sharpe ratio, and maximum percentage drawdown across multiple delta choices (`10d, 20d, 30d, ATM`) and check sensitivity to VIX threshold so the edge is not dependent on one curve-fit cutoff.
Author's claimed result, if any:
  - `QQQ` 2nd-expiration short options (`Jan 2000 – Apr 2010`, weekly delta hedge, strategy margin, `\$100k` start — author's claim, unverified net of realistic option spreads):
    * Unconditional `10-delta` strangle (`Fig. 11.2`): `19.9%` wkly ann, `41.6%` total ann, **Sharpe `1.32`**, MaxDD `20.6%`.
    * Unconditional `20-delta` strangle (`Fig. 11.3`): `26.7%` wkly ann, `93.3%` total ann, **Sharpe `1.21`**, MaxDD `34.2%`.
    * Unconditional `30-delta` strangle (`Fig. 11.4`): `22.5%` wkly ann, `64.1%` total ann, **Sharpe `1.14`**, MaxDD `32.9%`.
    * Unconditional ATM straddle (`Fig. 11.5`): `21.7%` wkly ann, `58.6%` total ann, **Sharpe `1.14`**, MaxDD `32.7%`.
    * **`VIX < 35` gated `20-delta` strangle (`Fig. 11.6`):** `17.8%` wkly ann, `41.7%` total ann, **Sharpe `1.30`**, MaxDD `31.4%` (avoids 2008 turmoil).
    * **`VIX < EWMA(0.95)` gated `20-delta` strangle (`Fig. 11.7`):** `21.8%` wkly ann, `69.8%` total ann, **Sharpe `1.68`**, **MaxDD `10.3%`**.
    * Short `30-delta` risk reversal (`Fig. 11.8`): `13.5%` wkly ann, `22.2%` total ann, **Sharpe `0.69`**, MaxDD `26.9%`.
How it could be measured:
  - On `SPY`/`SPX` options `2016–19` (design) -> `2020–23` (confirm): test wing-capped 2nd-month `20-delta` iron condors / short strangles gated by `VIX < 35` and `VIX < EWMA(0.95)`, net of realistic bid-ask spreads and weekly delta-hedge slippage, verifying behavior across Feb 2018 Volmageddon, Mar 2020 COVID crash (`VIX > 80`), and 2022 bear market.
Conflicts:
  - What is already disproven here: Round 1 showed **always-long 0DTE ATM SPY options lost `\$5–\$6/trade` across every setup** — Sinclair's Chapter 11 explains *why* structurally (broad indices carry a persistent `+20%–28%` VRP in low/normal VIX, making systematic index option buying negative-EV and systematic index option selling positive-EV).
  - What is genuinely different from Round 2 `4B.7` (Giot contrarian VIX): `4B.7` buys underlying SPY at extreme *high* VIX percentiles (`>= 90th`), whereas `4B.27` harvests option VRP specifically during *low/moderate* VIX (`VIX < 35` / `VIX < EWMA`), shutting off before `VIX > 50` turns VRP negative (`-11.52%`)!
```

---

### Method 4B.28 — Model-Free `IVTS = VIX / VXV` Dynamic `VXX/VXZ` Portfolio, VIX Contango Calendar Put Spreads, `1×2` Put Ratio Spreads & 5-Day Hedged VIX-Basis Trade

```
Layer: 4 (cross-ref Round 2 Method 4B.24 Chan ES-VX 1-day basis & 4B.27 VRP)
Method name: Model-Free `IVTS = VIX / VXV` Dynamic `VXX/VXZ` Allocation, VIX Contango Calendar Put Spread, VIX `1×2` Put Ratio Spread & 5-Day Hedged VIX-Basis Trade
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 12 ("The VIX", Eq. 12.1–12.7, Tables 12.1–12.3, Figures 12.1–12.2, pp. 223–230; citing Simon & Campasano 2012, Donninger 2011, Barnea & Hogan 2012)
What it claims to identify or do: Monetizes the non-rational-expectations roll convergence of the VIX futures term structure and the VIX-option variance risk premium (`+3.26%`) via four concrete volatility-product structures, including capped-tail VIX option spreads that survive sudden VIX spikes.
Exact rule:
  1. SETUP A — DONNINGER `IVTS = VIX / VXV` 4-TIER DYNAMIC `VXX / VXZ` PORTFOLIO (Eq. 12.7, Table 12.3, pp. 228–229):
     - Compute the model-free implied volatility term structure ratio using spot 30-day `VIX` and 3-month `VXV` (`VIX3M`):
         IVTS_t = VIX_t / VXV_t
       (`IVTS < 1` = contango; `IVTS > 1` = backwardation.)
     - Rebalance portfolio daily at the `16:00 ET` close into short-term (`VXX`, 1st/2nd month rolling 30d) and mid-term (`VXZ`, 4th–7th month) VIX ETNs using exact 4-tier weights (`Table 12.3`; `beta_{VXZ/VXX} ≈ 0.45`):
       * `IVTS <= 0.91` (steep contango, net short vol): `w_VXX = -0.60,  w_VXZ = +0.40`
       * `0.91 < IVTS <= 0.97` (moderate contango, beta-neutral): `w_VXX = -0.32,  w_VXZ = +0.68`
       * `0.97 < IVTS <= 1.05` (flat/mild backwardation, net long vol): `w_VXX = -0.25,  w_VXZ = +0.75`
       * `IVTS > 1.05` (steep backwardation, strong long vol): `w_VXX = -0.10,  w_VXZ = +0.90`
  2. SETUP B — VIX CONTANGO EQUAL-DOLLAR CALENDAR PUT SPREAD (p. 229):
     - Condition: VIX futures curve in contango (`VX_1 > VIX` / `VX_2 > VX_1`).
     - Structure: BUY front-month ATM VIX put and SELL an equal dollar amount of second-month VIX put at the **same strike**.
     - Payoff asymmetry: As `VX_1` rolls down toward cash `VIX`, the long front put gains faster due to higher gamma; if VIX spikes violently, BOTH puts expire worthless (strictly capped tail risk!).
  3. SETUP C — VIX VRP + BASIS FUSION (`1×2` PUT RATIO SPREAD, pp. 229–230):
     - Combines Barnea & Hogan's (2012) VIX-option variance premium (`+3.26%` average `2006–2010`) with contango roll-down: when VIX futures are low and in contango, BUY `1` higher-strike VIX put and SELL `2` lower-strike VIX puts -> simultaneously short variance and short directional VIX (limited downside tail because VIX rarely crashes violently downward from already-low contango levels).
  4. SETUP D — SIMON & CAMPASANO 5-DAY HEDGED VIX-BASIS TRADE (Tables 12.1–12.2, pp. 225–227):
     - Extending Chan's 1-day hold (`4B.24`): If `(VX_1 - VIX) / T_settle > +0.10` VIX pts/day -> SHORT `VX_1` (hedged by SHORT `ES` via regression of VIX returns on SPX returns and time-scaled SPX returns); if `(VX_1 - VIX) / T_settle < -0.10` -> BUY `VX_1` (hedged by LONG `ES`). Hold for **5 trading days**.
Timeframes it applies to: Daily close rebalancing (`16:00 ET` for Setup A; 5-day hold for Setup D; monthly roll for Setups B & C).
Inputs needed: Daily closes of `VIX`, `VXV` (`VIX3M`), `VX_1`, `VX_2`, `VXX`, `VXZ`, `ES`/`SPY`, and VIX option chains.
Parameters the author leaves open: Exact expiration roll schedule and exit trigger for VIX calendar puts (`p. 229`, `not specified`), exact strike deltas for the `1×2` VIX put ratio spread (`p. 230`, `not specified`), and short-borrow fee / hard-to-borrow costs for shorting `VXX` (`not specified`). [Suggestion: on `2016–19` (design) -> `2020–23` (confirm), test Setup A using `VIX / VIX3M` both (a) directly on `VXX`/`VXZ` (incorporating realistic `VXX` short-borrow fees & 2019 `VXXB` note transition) and (b) as a Layer 4 regime signal for `SPY`/`MES` (`IVTS <= 0.91` risk-on vs `IVTS > 1.05` panic/vol-expansion)!]
How the author says to confirm it: Compare hedged vs unhedged P&L and win/loss ratios (`Tables 12.1–12.2`), and benchmark dynamic `VXX/VXZ` Sharpe and MaxDD against static short-`VXX` across volatility spikes (e.g., Jul–Oct 2011 `VXX` rally `20.11 -> 56.84`).
Author's claimed result, if any:
  - Setup A (`VXX/VXZ` dynamic `IVTS`, Mid-Aug 2010 – Mid-Aug 2012, `p. 228–229`): **Annualized return `99%`, MaxDD `12%`, Sharpe `2.62`** vs static short `VXX` (Sharpe `1.5`, huge drawdown Jul–Oct 2011; author's claim, unverified net of borrow fees & 2018/2020 spikes).
  - Setup B (VIX Calendar Put Spreads, `2009–2011`, `p. 229`): **Annualized return `15.2%`, Sharpe `1.2`, MaxDD `18%`** (author's claim, unverified).
  - Setup C (Barnea & Hogan VIX VRP, `Oct 2006 – Nov 2010`, `p. 229`): Average VIX variance swap premium **`+3.26%`** (author's claim, unverified).
  - Setup D (Simon–Campasano 5-day VIX Basis, `2006–2011`, `Tables 12.1–12.2`): Unhedged Shorts `\$656` (`53/29` W/L), Longs `\$1,040` (`22/20`); **ES-Hedged Shorts `\$539` (`55/27` W/L), Longs `\$908` (`27/15` W/L)** (author's claim, unverified).
How it could be measured:
  - Test Setup A (`VIX/VIX3M` 4-tier `VXX`/`VXZ` with borrow costs) and Setup D (5-day hedged `VX_1 + ES` vs Chan's 1-day `4B.24`) on `2016–19` (design) -> `2020–23` (confirm), explicitly stress-testing Feb 5, 2018 Volmageddon and Mar 2020!
Conflicts:
  - Directly extends Round 2 Method `4B.24` (Chan 1-day Simon–Campasano) to 5-day holding periods, ETN term-structure spreading, and tail-capped VIX calendar put spreads.
  - **Verified Print Erratum Caught (`Ch. 12, Eq. 12.5, book p. 224 / pdf p. 237`):** Book prints `Delta X_i = (X_{i+1} + X_{i-1}) / 2` (PLUS sign typo!) instead of the true CBOE VIX strike spacing `Delta X_i = (X_{i+1} - X_{i-1}) / 2`.
```

---

### Method 4B.29 — Pre-Event Volatility Run-Up Long Straddle (`T-10 -> T-1`), Over-Event Short Straddle with Forward-Vol Implied Jump (`sigma_E`) & 52-Week Extreme IV Anchoring

```
Layer: 4 (cross-ref Round 2 Method 4B.1 Macro Days & 4B.26b Same-Day PEAD, Layer 5 Method 5B.15 volatility cones)
Method name: Pre-Event IV Run-Up Long Straddle (Earnings `T-10 -> T-1` & NFP Mon -> Thu), Over-Event Short Straddle (`sigma_E` Implied Jump + Analyst Dispersion) & 52-Week High/Low IV Anchoring
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 5 (Eq. 5.2–5.4, Tables 5.1–5.2, Figures 5.8–5.11, pp. 74–80; citing Panos 1997), Ch. 10 (Table 10.1, pp. 198, 207–208; citing Driessen, Lin & Van Hemert 2011)
What it claims to identify or do: Exploits three predictable implied-volatility event dynamics: (1) front-month IV rising systematically ahead of scheduled macro (NFP) and earnings releases, (2) over-priced event implied jumps (`E(|R|) = sqrt(2/pi) * sigma_E`) driven by analyst forecast dispersion and the availability heuristic, and (3) systematic IV compression approaching 52-week highs/lows followed by sharp IV expansion upon breakout.
Exact rule:
  1. SETUP A — PRE-EVENT VOLATILITY RUN-UP LONG STRADDLE (Ch. 5, pp. 74–77, 79):
     - **Macro NFP Version (`Panos 1997, p. 79` — Directly Testable on SPY/ES/Rates):**
       * Buy a delta-neutral front-month ATM straddle at the **Monday close of Nonfarm Payrolls (NFP) week** (NFP released Friday `08:30 ET`).
       * Exit 100% at the **Thursday close** BEFORE the announcement (capturing pre-event IV bid without taking binary jump risk).
     - **Equity Earnings Version (`pp. 75–77`, `Table 5.1`):**
       * Buy front-month ATM straddle `10` trading days before scheduled earnings release; sell at close `T-1` before announcement.
       * **Fundamental Dispersion Filter (`Table 5.1`):** Rank stocks by Analyst Estimate Dispersion `= (High_Est - Low_Est) / Mean_Est` and restrict strictly to **Top Quartile (Q4)** dispersion (`\$48` avg P&L vs `\$3` in Q1; PE, market cap, dividend yield, and analyst count show no consistent signal).
  2. SETUP B — OVER-EVENT SHORT STRADDLE WITH EXACT FORWARD-VOL IMPLIED JUMP HURDLE (Eq. 5.2–5.4, Tables 5.2 & 10.1, pp. 77–80, 198):
     - Require front-month ATM IV `sigma_1 >` second-month ATM IV `sigma_2` (if `sigma_1 <= sigma_2`, market prices zero event jump -> DO NOT sell).
     - Compute forward volatility `sigma_{12}` between front expiry `T_1` and second expiry `T_2`:
         sigma_{12} = sqrt((sigma_2^2 * T_2 - sigma_1^2 * T_1) / (T_2 - T_1))
     - Extract isolated event variance/volatility `sigma_E` and **implied expected absolute jump `E(|R|)`**:
         sigma_E = sqrt(T_1 * (sigma_1^2 - sigma_{12}^2)) = sqrt((sigma_1^2 - sigma_2^2) * T_1 * T_2 / (T_2 - T_1))
         E(|R|) = sqrt(2 / pi) * sigma_E ≈ 0.7979 * sigma_E
     - **Entry Rule:** Sell front-month ATM straddle at `T-1` close (prior to release) and buy back at `T+1` close (after release) ONLY when implied jump `E(|R|)` significantly exceeds the historical average absolute event move (e.g., GOOG `Table 10.1`: `16%` implied vs `7.7%` 9-quarter avg after recent `9.6%` print) AND preferably in high analyst-dispersion names (`Table 5.2`: Q4 `\$25` vs Q1 `\$11`; avoid top-quartile PE growth stocks `-\$2`).
  3. SETUP C — 52-WEEK HIGH / LOW IMPLIED-VOLATILITY ANCHORING & BREAKOUT EXPANSION (Ch. 10, p. 208; citing Driessen, Lin & Van Hemert 2011):
     - As price approaches its 52-week high or 52-week low without breaking through, behavioral anchoring suppresses IV (`-0.9` vol pts approaching 52w high, `t = 12.9`; `-0.4` pts approaching 52w low, `t = 3.8`).
     - **Breakout Volatility Trigger:** Upon breaching the 52-week high or 52-week low, IV systematically jumps (`+1.12` pts breaking 52w high, `t = 5.6`; `+1.16` pts breaking 52w low, `t = 3.9`) -> buy front-month straddles/long vega when compressed near a 52-week extreme ahead of a breakout, or sell IV strictly while price approaches (before breach) and exit on breach!
Timeframes it applies to: Multi-day event windows (`Mon -> Thu` NFP week, `T-10 -> T-1` pre-earnings, `T-1 -> T+1` over-event) and daily 52-week high/low proximity checks.
Inputs needed: Front-month (`T_1`) and second-month (`T_2`) ATM straddle prices & IVs (`SPY`/`SPX`/large-cap stocks), scheduled NFP/CPI/FOMC/earnings calendar, historical event close-to-close jumps, analyst estimate dispersion, and rolling 252-day High/Low.
Parameters the author leaves open: Exact threshold ratio `E(|R|) / HistAvg(|R_event|)` required to sell an over-event straddle (`not specified`; GOOG example had `16% / 7.7% = 2.08×`), exact definition of "approaching" 52-week high/low (`not specified` in Sinclair text — refers to Driessen et al. 2011 proximity window), and delta-hedging cadence during the `T-10 -> T-1` hold (`not specified`). [Suggestion: on `SPY`/`SPX` `2016–19` (design) -> `2020–23` (confirm), test (1) **Mon close -> Thu close pre-NFP / pre-CPI / pre-FOMC delta-neutral straddle** vs `4B.1` underlying drift, (2) **52-week high/low `IV` compression vs breach expansion** on `SPY` (`within 1%` of 252d high/low vs breakout bar), and (3) `Eq. 5.3–5.4` implied-jump ratio `E(|R|) / HistAvg` on `SPX` FOMC/CPI days!]
How the author says to confirm it: Normalize P&L by underlying price (fixed notional per trade, e.g., `\$10,000`), deduct realistic option bid-ask spreads (`2¢` tested for large-caps), inspect skewness/kurtosis alongside win rate, and verify quartile monotonicity across fundamental filters (`Tables 5.1–5.2`).
Author's claimed result, if any:
  - Pre-Earnings Long Straddle `T-10 -> T-1` (`73` large-caps, `Q1 2005 – Q3 2010`, `2¢` spread, `\$10k` notional, `pp. 75–77`): `43%` profitable, win/loss `1.70`, skew `+5.4`, excess kurtosis `76.6`, cumulative `~\$35,000` (`Fig. 5.9`); Q4 dispersion `\$48` vs Q1 `\$3` (`Table 5.1`) (author's claim, unverified).
  - Pre-NFP Long Straddle `Mon -> Thu` (`Panos 1997`, `1994–1996`, `p. 79`): `+9` option ticks (`+6.53%` return) (author's claim, unverified on modern SPY).
  - Over-Earnings Short Straddle `T-1 -> T+1` (`73` large-caps, `2005–2010`, `pp. 77–78`): `64%` profitable, win/loss `0.69`, skew `-2.1`, kurtosis `12.2`, cumulative `~\$27,000` (`Fig. 5.11`); Q4 dispersion `\$25` vs Q1 `\$11` (`Table 5.2`) (author's claim, unverified).
  - 52-Week High/Low IV Anchoring (`Driessen, Lin & Van Hemert 2011`, `p. 208`): `-0.9` vol pts approaching high (`t = 12.9`), `-0.4` approaching low (`t = 3.8`), `+1.12` breaking high (`t = 5.6`), `+1.16` breaking low (`t = 3.9`).
How it could be measured:
  - On `SPY`/`SPX` `2016–19` -> `2020–23`: compute `Eq. 5.3–5.4` implied macro-event jump `E(|R|)` before FOMC/CPI/NFP using weekly/daily expirations, test pre-event Mon->Thu long straddle AND post-event short straddle when `E(|R|) > 1.3 * HistAvg`, and test 52-week high/low IV compression/breakout on `SPY`.
Conflicts:
  - Complements Round 2 `4B.1` (Savor & Wilson macro underlying drift) by offering a pure **volatility-surface expression** (`Mon -> Thu` pre-NFP long straddle & `sigma_E` implied-jump mispricing) with zero directional equity beta, and avoids Round 1's failed always-long 0DTE trap by entering strictly ahead of scheduled vol catalysts or selling overpriced event jumps!
```

---

### Method 4B.30 — Term-Structure Back-Month Overreaction (`Stein 1989`), Perpetual Realized-Variance Leveraged-ETF Long-Short Pair & `S_0 * k*` Leveraged-ETF Option Arbitrage

```
Layer: 4 (cross-ref Round 2 Method 4B.10 LETF Rebalancing & 5B.14 3x LETF Kelly Drag, Layer 8 Method 8B.2 Natenberg term-structure vega)
Method name: Term-Structure Back-Month IV Overreaction Calendar (`Stein 1989`), Perpetual Realized-Variance Leveraged-ETF Pair & `S_0 * k*` Leveraged-ETF Option Arbitrage
Source: Euan Sinclair, Volatility Trading, 2nd ed., Wiley (2013), Ch. 5 ("Term Structure Dynamics", Eq. 5.22–5.23, pp. 90–91; citing Stein 1989) & Ch. 13 ("Leveraged ETFs", Eq. 13.1–13.20, Table 13.1, Figure 13.1, pp. 231–237; citing Zhang 2010, Carr & Madan 1998)
What it claims to identify or do: Exploits three structural volatility relative-value mispricings: (1) systematic overreaction of longer-dated option IV to front-month IV shocks (`0.95` actual beta vs `0.85` rational AR(1) beta), (2) constructing an expiration-free perpetual realized-variance position by pairing a leveraged ETF (`SSO`/`UPRO`/`SDS`) against `lambda` dollars of `SPY`, and (3) mapping leveraged-ETF option IVs to exact reference-ETF strikes `S_0 * k*` to detect compound-option mispricing.
Exact rule:
  1. SETUP A — STEIN (1989) TERM-STRUCTURE BACK-MONTH OVERREACTION CALENDAR (Ch. 5, Eq. 5.22–5.23, pp. 90–91):
     - Rational expectations test on front-month IV `sigma^s`, longer-dated IV `sigma^l`, and long-run mean `<sigma>`:
         (sigma^s_{t+Delta_t} - sigma^s) - 2 * (sigma^l - sigma^s) = 0
     - Under AR(1) mean-reverting volatility, rational back-month IV should move by `~0.85 * (sigma^s - <sigma>)`, whereas option markets actually move back-month IV by `~0.95 * (sigma^s - <sigma>)` (overreacting by `~0.10 * (sigma^s - <sigma>)`, e.g., `1.0` full vol pt when `<sigma> = 15%` and `sigma^s = 25%`).
     - **Trading Rule:**
       * When front-month IV spikes sharply ABOVE `<sigma>` and back-month IV follows with beta `> 0.90`: **SELL back-month IV / BUY front-month IV** (vega-weighted reverse calendar spread) targeting back-month IV mean reversion.
       * When front-month IV drops sharply BELOW `<sigma>` and drags back-month IV down too far: **BUY back-month IV / SELL front-month IV** (standard calendar spread).
  2. SETUP B — PERPETUAL REALIZED-VARIANCE LEVERAGED-ETF LONG-SHORT PAIR (Ch. 13, Eq. 13.6–13.10, pp. 233–234):
     - Exact continuous-rebalance GBM evolution of a `lambda`-leveraged ETF `L` tracking reference `S` (`SPY`):
         L(t) = L_0 * (S(t) / S_0)^lambda * exp(-0.5 * lambda * (lambda - 1) * sigma^2 * t)
     - **Long Convexity / Short Realized-Variance Structure:** Buy `\$1` of `L` (`SSO`, `lambda = 2`) and sell short `\$lambda` (`\$2`) of `S` (`SPY`). Account equity is a perpetual parabolic straddle:
         E(t) = (S(t) / S_0)^2 * exp(-sigma^2 * t) - 2 * (S(t) / S_0) + 1
       Profits on large steady directional trends beyond breakevens `S / S_0 = exp(sigma^2 * t) * (1 ± sqrt(1 - exp(-sigma^2 * t)))`; loses to realized variance `sigma^2 * t` in choppy sideways markets!
     - **Short Convexity / Long Realized-Variance Harvest (Inverse Pair):** Short `\$1` of `L` (`SSO` or `-2x SDS`, or short equal-beta `+2x` & `-2x` LETFs) and hedge delta with `SPY` to capture `-0.5 * lambda * (lambda - 1) * sigma^2 * t` variance drag in high-volatility mean-reverting regimes (where `lambda > f_Kelly = mu / sigma^2`, e.g., `FXI/FXP` Oct–Nov 2008 `Table 13.1`: `FXI +9%`, `FXP -49.2%` at `146%` RV -> `f_Kelly = 0.04 << 2`).
  3. SETUP C — LEVERAGED-ETF VS REFERENCE-ETF OPTION VOL MAPPING (`S_0 * k*` RULE, Eq. 13.15–13.20, pp. 235–236 — WITH VERIFIED `Eq. 13.16` SIGN FIX):
     - For a European option on `lambda`-LETF `L` with strike `k` and expiry `t`, compute the "most likely" reference strike `S_0 * k*` using the **CORRECTED Eq. 13.16** (fixing Sinclair's inverted exponent sign `(lambda - lambda^2)/2` on `p. 236` so it matches `Eq. 13.20` on the same page!):
         k* = [ (k / L_0) * exp( +((lambda^2 - lambda) / 2) * sigma^2 * t ) ]^(1 / lambda)
     - **No-Arbitrage Benchmark (`p. 236`):** Implied volatility of LETF option at strike `k` should satisfy:
         IV_L(k, t) ≈ |lambda| * IV_S(S_0 * k*, t)
     - Trade option spreads whenever `IV_L(k)` diverges materially from `|lambda| * IV_S(S_0 * k*)` beyond transaction costs (e.g., `SSO`/`UPRO` vs `SPY`, or `UVXY` vs `VXX` options, `p. xx`).
Timeframes it applies to: Multi-week positional relative-value trades (daily close monitoring / rebalancing).
Inputs needed: Front-month and back-month ATM IVs (`SPY`/`SPX`), daily/intraday prices & borrow rates of `SPY` and `SSO`/`SDS`/`UPRO`/`SPXU`, and matched-expiry option chains on `SPY` and `SSO`.
Parameters the author leaves open: Exact front/back tenor pair (`1m` vs `2m/3m`) and trigger deviation `|sigma^s - <sigma>|` for Stein's calendar (`not specified`), exact rebalancing/borrow-cost threshold for Setup B (`not specified`), and exact `|IV_L - |lambda|*IV_S(S_0*k*)|` threshold for Setup C (`not specified`). [Suggestion: on `2016–19` (design) -> `2020–23` (confirm), test (1) Stein's `1m vs 3m` SPX/SPY calendar spread triggered when `VIX` crosses `>= 1.5 SD` above/below its 252d mean (cross-checked against `4B.28` `IVTS`), and (2) `SSO/SPY` `S_0 * k*` option vol spread net of bid-ask!]
How the author says to confirm it: Regress front-month IV changes on the term-structure slope (`Eq. 5.23`) to verify persistence of back-month overreaction; plot `IV_L(k)` against theoretical `|lambda| * IV_S(S_0 * k*)` (`Fig. 13.1` SSO July 23, 2012) to confirm mispricing exceeds option spread + borrow cost.
Author's claimed result, if any:
  - Stein (1989) term-structure overreaction (`pp. 90–91`): Empirical back-to-front proportionality `0.95` vs theoretical `0.85` (`+1.0` vol pt mispricing on `15% -> 25%` spike — economically significant in modern markets, Sinclair notes effect still persisted >20 years later; author's claim, unverified on 2016–2023).
  - Leveraged ETF examples (`pp. 232–233`): High-vol drag `FXI +9.0%` vs `FXP -49.2%` (`Oct–Nov 2008`, `146%` RV); steady-trend overperformance `TLT +37.9%` vs `UBT +82.1%` (`+6.3%` overperformance, `Jun 2011 – Jun 2012`) — refuting the "LETFs always go to zero" myth!
How it could be measured:
  - On `SPY`/`SPX` and `SSO`/`SDS` across `2016–19` (design) -> `2020–23` (confirm): measure (1) Stein's `Eq. 5.23` regression slope and vega-neutral `1m–3m` calendar P&L after spreads, and (2) `SSO - 2*SPY` short-pair P&L conditioned on `RV > sqrt(2*mu)` vs `TLT`-style trend regimes, net of borrow fees.
Conflicts:
  - Directly addresses Round 1's failure of directional SPY timing by creating **directionally neutral, expiration-free or calendar-hedged volatility relative-value spreads**, and refines `5B.14` by showing *both* conditions under which LETFs underperform (high `sigma^2 * t` chop) AND outperform (steady trend like `TLT/UBT`).
  - **Verified Print Errata Caught (`Ch. 13, Eq. 13.16 & 13.19, book p. 236 / pdf p. 249`):** `Eq. 13.16` flips the exponent sign `(lambda - lambda^2)/2` -> corrected to `+(lambda^2 - lambda)/2` (matching `Eq. 13.20`); `Eq. 13.19` prints integration limits `k*` to `0` instead of `k*` to `inf` / reversed sign.
```


---

## PART VI — CLASSICAL & EVENT CHART PATTERNS WITH EMPIRICAL FAILURE-RATE GATES (THOMAS N. BULKOWSKI, *ENCYCLOPEDIA OF CHART PATTERNS*, 2ND ED., 2005)

> **Source Audit Note:** Extracted from Thomas N. Bulkowski, *Encyclopedia of Chart Patterns* (2nd Ed., John Wiley & Sons, 2005; `1,035` PDF pp. / `1,005` book pp., `63` chapters: `53` chart patterns + `10` event patterns, `>38,500` equity formations `1991–2004`). **Critical Methodological Caveat (`book pp. 8, 982, 992 / pdf pp. 31, 1005, 1015`):** Bulkowski's reported Average Rise/Decline (`ARD`) measures a **perfect trade** from breakout price to the **Ultimate High/Low** (peak/trough before a `>= 20%` reversal) with zero commissions or slippage (`author's claim, unverified`). Actionable quantitative discriminators for our pre-registered SPY tests are therefore **Break-Even (`5%`) Failure Rate**, **Measure-Rule Target Hit Rate (`1.0 * H` vs `0.5 * H`)**, **Mandatory Confirmation Closes (`64%–65%` unconfirmed twin-pivot failure proof)**, **Tall-and-Narrow 2×2 Size Gate (`5B.19`)**, **Throwback/Pullback Rebound Timing (`5B.19`)**, and **Busted-Pattern Counter-Moves (`4B.35`)**.

### Method 4B.31 — Multi-Bar Spike, Gap & Island Reversals (Pipe Bottoms/Tops, Horn Bottoms/Tops, Breakaway vs Area/Exhaustion Gaps, Island Reversals, Long Islands & Shark-32)

```
Layer:              4 (Setups — 4B.31)
Method name:        Multi-Bar Spike, Gap & Island Reversals (Pipe Bottoms/Tops, Horn Bottoms/Tops, Breakaway vs Exhaustion Gaps, Island Reversals, Long Islands & Shark-32)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Ch. 23 (Gaps, book pp. 362–373 / pdf pp. 385–396), Ch. 28–29 (Horn Bottoms & Tops, book pp. 438–463 / pdf pp. 461–486), Ch. 30–31 (Island Reversals & Long Islands, book pp. 464–494 / pdf pp. 487–517), Ch. 35–36 (Pipe Bottoms & Tops, book pp. 536–562 / pdf pp. 559–585), Statistics Summary (book pp. 965–981 / pdf pp. 988–1004), Index of Short-Bar Patterns (book pp. 994–999 / pdf pp. 1017–1022).
What it claims to identify or do:
                    Identifies high-velocity trend reversals and breakouts formed by twin adjacent wide-range spikes (Pipes), twin separated spikes (Horns), volume-confirmed consolidation escape gaps (Breakaway Gaps vs fast-closing Area/Exhaustion gaps), dual-gap price clusters (Island Reversals & Long Islands), and 3-bar double inside-bar compressions (Shark-32), strictly gated by a subsequent confirmation close beyond the entire spike/island structure.
Exact rule:
                    1. Sub-Type A — Pipe Bottom / Pipe Top (2-Bar Adjacent Parallel Spike Reversal, Ch. 35–36, book pp. 538, 546–547, 552, 559–560):
                       - Adjacent bars k and k+1 both have wide ranges R_k = H_k - L_k and R_{k+1} = H_{k+1} - L_{k+1} in the top decile (>= 90th percentile of rolling 252-bar ranges, [Suggestion] for Bulkowski's "longer than similar spikes over the prior year") with large vertical price overlap:
                         Overlap_Ratio = (min(H_k, H_{k+1}) - max(L_k, L_{k+1})) / max(R_k, R_{k+1}) >= 0.65 [Suggestion].
                       - Pipe Bottom (after falling trend Close_{k-1} < SMA_{20, k-1}): Both spikes protrude below neighbors, max(L_k, L_{k+1}) < min(L_{k-1}, L_{k+2}), with L_{k-1} and L_{k+2} near max(H_k, H_{k+1}). High-edge qualifiers (Table 35.8, p. 546): L_k < L_{k+1} (+47% vs +44% Bull), right spike is an Inside Bar (H_{k+1} < H_k & L_{k+1} > L_k: +47% Bull / +35% Bear vs +43% / +24% outside bar), and V_k > V_{k+1}.
                         * LONG Trigger at bar t (1–3 bars after k+1): Close_t > max(H_k, H_{k+1}) with no intervening breach of min(L_k, L_{k+1}).
                       - Pipe Top (after rising trend or upward retrace, Ch. 36, p. 552): Both spikes protrude above neighbors, min(H_k, H_{k+1}) > max(H_{k-1}, H_{k+2}), with small peak difference |H_k - H_{k+1}| / max(H_k, H_{k+1}) <= 0.015 (median 0.64% Bull / 1.33% Bear, Table 36.8, p. 559).
                         * SHORT Trigger at bar t: Close_t < min(L_k, L_{k+1}).
                    2. Sub-Type B — Horn Bottom / Horn Top (3-Bar Separated Twin-Spike Reversal, Ch. 28–29, book pp. 438–463):
                       - Same dual-spike geometry at bars k and k+2 separated by a center bar k+1 whose extremum clears the spikes:
                         * Horn Bottom: L_{k+1} > max(L_k, L_{k+2}) + 0.35 * (max(H_k, H_{k+1}, H_{k+2}) - min(L_k, L_{k+2})) [Suggestion]; right horn inside left horn boosts Bull rise (+40% vs +27%, p. 446). LONG Trigger at bar t: Close_t > max(H_k, H_{k+1}, H_{k+2}).
                         * Horn Top: H_{k+1} < min(H_k, H_{k+2}) - 0.35 * (max(H_k, H_{k+2}) - min(L_k, L_{k+1}, L_{k+2})) [Suggestion]; right horn outside left horn boosts Bull decline (-22% vs -18%, p. 459). SHORT Trigger at bar t: Close_t < min(L_k, L_{k+1}, L_{k+2}).
                    3. Sub-Type C — Breakaway Gap vs Area/Exhaustion Gap Filter & Island Reversals (Ch. 23, 30, 31, book pp. 362–373, 464–494):
                       - Breakaway Gap: Bar t gaps out of a multi-bar consolidation (L_t > H_{t-1} upward; H_t < L_{t-1} downward), closes outside the consolidation boundary, and prints V_t >= 1.5 * SMA(V, 20)_{t-1} (breakaway gaps average +94% above 30d avg volume on breakout day with 2 further rising-volume days; Area gaps close in avg 3 days; Exhaustion gaps occur after vertical runs and close in 7–9 days, pp. 364–367).
                       - Island Reversal (Ch. 30, p. 467): Isolated bar cluster [k_1, k_2] (duration <= 60 bars) bounded by opposite-direction gaps whose price intervals overlap:
                         * Island Bottom (LONG at bar t): Gap 1 down (H_{k_1} < L_{k_1 - 1}), Gap 2 up (L_t > H_{k_2}), non-empty overlap [max(H_{k_1}, H_{k_2}), min(L_{k_1 - 1}, L_t)].
                         * Island Top (SHORT at bar t): Gap 1 up (L_{k_1} > H_{k_1 - 1}), Gap 2 down (H_t < L_{k_2}), overlapping Gap 1.
                       - Long Island (Ch. 31, p. 483): Two unaligned wide gaps (each >= 1.0% or >= $1.00) separated by < 4 months (~84 trading days), with sequence duration NOT contracting below 55% of the first island (sequence decay averages 53 -> 44 -> 42 -> 38 -> 32 -> 28 days near exhaustion, p. 491).
                    4. Sub-Type D — Shark-32 & 1–3 Bar Confirmation Micro-Patterns (book pp. 994–999):
                       - Shark-32 (p. 999): Two consecutive inside bars (H_{t-1} < H_{t-2}, L_{t-1} > L_{t-2} and H_t < H_{t-1}, L_t > L_{t-1}); enter on bar t+1 close beyond H_{t-2} (LONG) or L_{t-2} (SHORT).
                       - Key Reversal / Outside Bar (pp. 996–997) & Hook Reversal / Inside Bar (pp. 995–996): Permitted ONLY as entry-timing confirmations inside a parent Layer 2/4 setup, never standalone.
Timeframes it applies to:
                    Weekly bars (author's native testbed for Pipes and Horns) and Daily bars (Gaps, Islands, Long Islands, Shark-32); adaptable to 15m/65m RTH bars [Suggestion].
Inputs needed:      OHLCV bars (weekly/daily/intraday), rolling 252-bar range percentile, SMA(20) price & volume, pattern height H = Pattern_High - Pattern_Low, ATR_14.
Parameters the author leaves open:
                    Exact range-percentile floor for "long spike" (90th pct [Suggestion]), exact vertical overlap fraction (0.65 [Suggestion]), Horn center-bar clearance (0.35 [Suggestion]), and intraday mapping of weekly Pipe/Horn bars.
How the author says to confirm it:
                    (1) Mandatory confirmation close beyond the entire multi-spike opposite extreme (Close_t > max(H) for bottoms; Close_t < min(L) for tops; unconfirmed twin spikes fail >60% of the time).
                    (2) High volume on at least one spike (Pipes/Horns) or U-shaped / falling volume across an Island Reversal (Table 30.7, p. 476: U-shaped yields +27% Bull Up / -25% Bear Down).
                    (3) Tall Pattern Gate (5B.19): Pattern height / Breakout_Price must exceed rolling median (12.2% Bull / 15.5% Bear Pipe Bottoms, p. 536; 11.1% / 15.0% Pipe Tops, p. 550; 9.0%–15.2% Islands, p. 464).
                    (4) Invalidation: Close beyond spike extreme plus buffer (max($0.05, 0.15 * ATR_14), or $0.50 on weekly Pipes, p. 547), or complete fill of the breakaway/island gap.
Author's claimed result, if any:
                    All stats below are author's claim, unverified, equity samples (1991–2004), measuring perfect-trade ARD to 20% ultimate high/low:
                    - Pipe Bottoms (Ch. 35, p. 536; 786 Bull / 226 Bear): Rank #2 Bull Up; ARD +45% (Bull) / +32% (Bear); 5% failure rate 5% (Bull) / 7% (Bear); measure-rule target hit 83% (Bull) / 72% (Bear); throwback 40% / 42%.
                    - Pipe Tops (Ch. 36, p. 550; 622 Bull / 226 Bear): Rank #4 Bull Down / #3 Bear Down; ARD -20% / -27%; 5% failure 11% (Bull) / 2% (Bear); target hit 70% / 68%; pullback 53% / 49%.
                    - Horn Bottoms (Ch. 28, p. 438; 351 Bull / 129 Bear): ARD +37% / +27%; 5% failure 7% / 9%; target hit 76% / 70%.
                    - Horn Tops (Ch. 29, p. 451; 362 Bull / 142 Bear): ARD -20% / -27%; 5% failure 7% / 2%; target hit 73% / 71%.
                    - Island Reversals (Ch. 30, p. 464; 439 samples): Up +24% (Bull, 13% fail) / +20% (Bear, 10% fail); Down -17% (Bull, 17% fail) / -23% (Bear, 9% fail); throwback/pullback 59%–71%.
                    - Long Islands (Ch. 31, p. 481; 690 samples): Up +31% (Bull, 7% fail, 82% half-height hit); Down -21% (Bull, 12% fail) / -26% (Bear, 3% fail, 80% half-height hit).
How it could be measured:
                    On SPY/QQQ/IWM weekly, daily, and 65m bars (2016–2019 design -> 2020–2023 confirm), evaluate confirmed Pipe/Horn/Island/Breakaway-Gap signals strictly on next-bar open fill with 5B.19 Tall gate and 8B.14 stops/targets; report 5% (or 1.0*ATR) failure rate, target hit rate, and net R-expectancy vs unconfirmed spike baseline.
Conflicts:          Directly addresses Round 1 failures of 1-bar VPA climax reversals (4.5, 4.23), Nison candle patterns (L4 FAIL), and raw 2d/3d AVWAP handoffs (4.18, 4.19) on SPY: entering on bar k or k+1 catches falling knives, whereas Bulkowski requires BOTH parallel spikes to finish AND a subsequent close beyond the full twin-spike opposite extreme. Contrasts with Round 1 symmetric gap-fade FAIL by isolating volume-backed Breakaway Gaps from fast-closing Area/Exhaustion gaps.
```

### Method 4B.32 — Momentum Consolidation & Measured-Move Continuation (High-and-Tight Flags, Standard Flags, Pennants & Measured Move Up/Down)

```
Layer:              4 (Setups — 4B.32)
Method name:        Momentum Consolidation & Measured-Move Continuation (High-and-Tight Flags, Standard Flags, Pennants & Measured Move Up/Down)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Ch. 21 (Flags, book pp. 335–349 / pdf pp. 358–372), Ch. 22 (Flags, High and Tight, book pp. 350–361 / pdf pp. 373–384), Ch. 32 (Measured Move Down, book pp. 495–508 / pdf pp. 518–531), Ch. 33 (Measured Move Up, book pp. 509–522 / pdf pp. 532–545), Ch. 34 (Pennants, book pp. 523–535 / pdf pp. 546–558), Statistics Summary (book pp. 965–981 / pdf pp. 988–1004).
What it claims to identify or do:
                    Captures high-velocity trend continuation breakouts strictly conditioned on a preceding near-vertical flagpole impulse followed by a brief (<= 15–25 bar), volume-contracting consolidation (Flag, Pennant, High-and-Tight Flag) or proportional 38%–62% counter-trend corrective phase (Measured Move Up/Down).
Exact rule:
                    1. Sub-Type A — High and Tight Flag (HTF, Ch. 22, book pp. 350–361 — Rank #1 Overall Pattern):
                       - Flagpole Surge: Over L_pole <= 40 trading days (~2 months) ending at peak bar k_1, price rises >= +90% from trend start low L_{k_0}: (H_{k_1} - L_{k_0}) / L_{k_0} >= 0.90 (median +115% Bull / +108% Bear in 34–38 calendar days, p. 352; index/intraday volatility-scaled adaptation [Suggestion]: (H_{k_1} - L_{k_0}) >= 4.0 * ATR_{14, k_0} over <= 20 bars).
                       - Flag Consolidation [k_1, t-1]: Compact pause/drift lasting 5 <= (t - k_1) <= 25 bars (median 18d Bull / 13d Bear, Table 22.5, p. 356), retracing <= 35% of flagpole height ((H_{k_1} - min L) / (H_{k_1} - L_{k_0}) <= 0.35 [Suggestion]), with negative linear-regression volume slope over [k_1, t-1] (88%–90% of HTFs have receding volume, outperforming rising volume +72% vs +51% Bull, Table 22.6, p. 357).
                       - Unique Size Exception (Table 22.5, p. 356): Unlike all other Bulkowski patterns, HTFs require a SHORT AND NARROW flag consolidation (Flag_Height / Breakout_Price <= median AND Flag_Length <= median: +77% Bull / +56% Bear vs +53% / +27% Tall and Wide).
                       - LONG Breakout Trigger at bar t: Close_t > H_{k_1} (close above highest high of flagpole/formation, p. 358).
                    2. Sub-Type B — Standard Flag (Ch. 21, pp. 335–349) & Pennant (Ch. 34, pp. 523–535):
                       - Steep Flagpole [k_0, k_1]: Near-vertical move |Close_{k_1} - Close_{k_0}| >= 2.5 * ATR_{14, k_0} over 3–15 bars [Suggestion].
                       - Strictly Time-Capped Consolidation [k_1, t-1] lasting <= 15 trading days (<= 3 calendar weeks — MANDATORY upper bound; formations > 3 weeks are channels, rectangles, triangles, or wedges, Tables 21.1 & 34.1, pp. 337, 524):
                         * Standard Flag: Bounded by two parallel trendlines sloping against or horizontally across the flagpole.
                         * Pennant: Bounded by two converging trendlines sloping against or horizontally across the flagpole.
                       - Receding volume across [k_1, t-1] (Slope(Vol) < 0), and NOT the second consecutive flag/pennant in the same trend (p. 346: second flag fails more often).
                       - Breakout Trigger at bar t: Close_t > Upper_Trendline_t (LONG) or Close_t < Lower_Trendline_t (SHORT) in the flagpole direction.
                    3. Sub-Type C — Measured Move Up (MMU, Ch. 33, pp. 509–522) & Measured Move Down (MMD, Ch. 32, pp. 495–508):
                       - First Leg [k_0, k_1]: Straight-line trend along a well-defined trendline (median First Leg +44% Bull / +36% Bear over 43–64d for MMU, Table 33.2, p. 513; -31% / -35% over 42–53d for MMD, Table 32.2, p. 499).
                       - Corrective Phase [k_1, k_2]: Retraces 38%–62% of the First-Leg dollar move (empirical median 44%–47% MMU, 48%–50% MMD, pp. 499, 513).
                       - Second-Leg Trigger at bar t: Price reverses out of corrective extreme k_2, breaks the corrective counter-trendline, and closes beyond the first minor swing inside the corrective phase (pp. 504, 518).
Timeframes it applies to:
                    Daily bars natively; adaptable to 5m / 15m / 65m bars using ATR-scaled flagpole thresholds [Suggestion].
Inputs needed:      OHLCV bars, ATR_14, linear-regression volume slope over consolidation window, parallel/converging trendline fits, Layer 2 horizontal resistance/support levels.
Parameters the author leaves open:
                    Exact flagpole velocity threshold for Standard Flags/Pennants (2.5 * ATR_14 [Suggestion]) and intraday HTF scaling (4.0 * ATR_14 [Suggestion]); exact HTF max retracement cap (35% [Suggestion]).
How the author says to confirm it:
                    (1) Receding volume during the flag/pennant/corrective phase (Slope(Vol) < 0); heavy breakout volume on Pennants (Table 34.7, p. 532).
                    (2) Overhead Resistance Veto: No horizontal VAP / swing resistance zone within 0.5 * (H_{k_1} - L_{k_0}) of breakout price (Table 22.7, p. 358).
                    (3) Invalidation: Flag/Pennant exceeds 15 bars (3 weeks) without breaking out, closes beyond the opposite flag/pennant boundary, or MMU/MMD corrective retrace exceeds 65% of First Leg.
Author's claimed result, if any:
                    All stats author's claim, unverified (perfect-trade ARD to 20% ultimate high/low, 1991–2004 equities):
                    - High and Tight Flags (Ch. 22, p. 350; 253 Bull / 54 Bear): Rank #1 overall in Bull & Bear; ARD +69% (Bull) / +42% (Bear); 5% failure rate 0% (Bull) / 0% (Bear) (only 5 / 307 failed to rise >= 10%, Table 22.3, p. 354); half-flagpole target hit 90% (Bull) / 91% (Bear); throwback 50% / 46%.
                    - Pennants (Ch. 34, p. 523; 292 samples): Up +33% (Bull, 2% fail, 67% target hit) / +19% (Bear, 0% fail, 52% hit); Down -19% (Bull, 4% fail, 58% hit) / -21% (Bear, 0% fail, 54% hit).
                    - Standard Flags (Ch. 21, p. 335; 395 samples): Up +23% (Bull, 4% fail, 64% hit) / +19% (Bear, 0% fail, 59% hit); Down -16% (Bull, 2% fail, 48% hit) / -22% (Bear, 0% fail, 55% hit).
                    - Measured Move Up (Ch. 33, p. 509; 669 samples): 2nd-leg ARD +37% (Bull) / +27% (Bear); 83% (Bull) / 63% (Bear) exceed First-Leg high.
                    - Measured Move Down (Ch. 32, p. 495; 604 samples): 2nd-leg ARD -21% (Bull) / -28% (Bear); 85% (Bull) / 93% (Bear) break below First-Leg low.
How it could be measured:
                    On SPY/QQQ/single-stock daily and 15m/65m bars (2016–19 design -> 2020–23 confirm), compare impulse-gated Flags/Pennants (strictly <= 15 bars, receding volume, first flag only) vs unconditional breakouts; track 5% / 1*ATR failure rate, 0.5*H & 1.0*H target hit rates (8B.14), and net R-expectancy.
Conflicts:          Directly explains why Round 1 unconditional ORB (4.2), Donchian (4.3), and NR7 (4.22) breakouts lost money on SPY (-0.029R to -0.233R): they broke out of low-velocity drift ranges, whereas Bulkowski shows continuation breakouts only achieve 0%–4% failure rates after a steep flagpole impulse + strictly time-capped (<= 15–25 bar) volume-contracting pause. Aligns strongly with Grimes Impulse-Qualified Pullback (4B.12) and Tight Pre-Breakout Base (4B.14). Note: +90% HTF rarely triggers on SPY itself and applies primarily to megacap single stocks / leveraged ETFs unless ATR-scaled.
```

### Method 4B.33 — Classical Multi-Swing Reversals with Mandatory Confirmation Gates (Double Bottoms/Tops Adam/Eve Taxonomy, Triple Bottoms/Tops, Head-and-Shoulders & Bump-and-Run Reversals)

```
Layer:              4 (Setups — 4B.33)
Method name:        Classical Multi-Swing Reversals with Mandatory Confirmation Gates (Double Bottoms/Tops Adam/Eve Taxonomy, Triple Bottoms/Tops, Head-and-Shoulders & Bump-and-Run Reversals)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Ch. 7–8 (Bump-and-Run Reversal Bottoms & Tops, book pp. 115–148 / pdf pp. 138–171), Ch. 13–16 (Double Bottoms: Adam & Adam, Adam & Eve, Eve & Adam, Eve & Eve, book pp. 213–274 / pdf pp. 236–297), Ch. 17–20 (Double Tops: Adam & Adam, Adam & Eve, Eve & Adam, Eve & Eve, book pp. 275–334 / pdf pp. 298–357), Ch. 24–27 (Head-and-Shoulders Bottoms, Complex Bottoms, Tops & Complex Tops, book pp. 374–437 / pdf pp. 397–460), Ch. 50–51 (Triple Bottoms & Tops, book pp. 765–793 / pdf pp. 788–816), Statistics Summary (book pp. 965–981 / pdf pp. 988–1004).
What it claims to identify or do:
                    Formalizes multi-swing structural reversal patterns (Double/Triple Bottoms & Tops stratified by Adam sharp vs Eve rounded pivots, Head-and-Shoulders with neckline/shoulder asymmetry filters, and arithmetic-scale Bump-and-Run Reversals) enforcing a mandatory confirmation close beyond the intervening peak/trough/neckline because 64%–65% of unconfirmed twin pivots fail.
Exact rule:
                    1. Sub-Type A — Double Bottoms (Ch. 13–16, pp. 213–274) & Double Tops (Ch. 17–20, pp. 275–334) + Triple Bottoms/Tops (Ch. 50–51, pp. 765–793):
                       - Adam vs Eve Pivot Shape Taxonomy (pp. 215, 233, 277): Measure local half-width at 25% of formation height H:
                         * Adam = narrow, pointed V-spike (1–2 bars at extremum; Width_{0.25H} <= 3 bars [Suggestion]).
                         * Eve = wide, rounded multi-bar extremum (Width_{0.25H} >= 5 bars or >= 3 overlapping bars [Suggestion]).
                       - Twin-Pivot Geometry:
                         * Double Bottom (after downtrend): Two distinct swing lows L_{k_1}, L_{k_2} separated by 10 <= (k_2 - k_1) <= 45 bars (optimal 2–6 weeks, p. 215), |L_{k_2} - L_{k_1}| / L_{k_1} <= 0.03 (<= 2%–5%), and intervening center peak H_c = max_{j in (k_1, k_2)} H_j at least +10% above min(L_{k_1}, L_{k_2}) (or >= 2.0 * ATR_14 intraday [Suggestion]).
                         * Double Top (after uptrend): Two distinct swing highs H_{k_1}, H_{k_2} separated by 15 <= (k_2 - k_1) <= 45 bars (optimal 5–7 weeks, p. 277), |H_{k_2} - H_{k_1}| / H_{k_1} <= 0.03, and intervening center trough L_c at least -10% below max(H_{k_1}, H_{k_2}) (or >= 2.0 * ATR_14 intraday [Suggestion]).
                       - MANDATORY CONFIRMATION GATE (pp. 233, 287): 64% of unconfirmed twin bottoms continue lower (p. 233) and 65% of unconfirmed twin tops continue higher (p. 287).
                         * Double Bottom LONG Trigger at bar t: Close_t > H_c.
                         * Double Top SHORT Trigger at bar t: Close_t < L_c.
                       - Triple Bottom (p. 767) / Triple Top (p. 781): Three distinct swing lows/highs; LONG Trigger Close_t > max(H_{c1}, H_{c2}) (higher right low L_{k_3} > L_{k_2} boosts Bull rise +47% vs +34%, p. 775); SHORT Trigger Close_t < min(L_{c1}, L_{c2}).
                    2. Sub-Type B — Head-and-Shoulders Bottoms (Ch. 24–25, pp. 374–404) & Tops (Ch. 26–27, pp. 405–437 — Rank #1 Bull Down Breakout):
                       - H&S Bottom: Three consecutive swing lows (L_{LS}, L_{Head}, L_{RS}) after downtrend with L_{Head} < min(L_{LS}, L_{RS}), shoulder-duration ratio 0.5 <= (k_{RS} - k_{Head}) / (k_{Head} - k_{LS}) <= 2.0, neckline NL(t) connecting armpit highs (H_{N1}, H_{N2}). High-edge asymmetry (Table 24.8, p. 384): down-sloping neckline (H_{N2} < H_{N1}: +42% vs +34% Bull) & L_{LS} > L_{RS} (+39% vs +37%), heaviest volume on left shoulder or head (Table 24.7, p. 383).
                         * LONG Trigger at bar t: Close_t > NL(t) (if steep down-sloping neckline puts NL(t) < H_{N2} - 0.5*(H_{N1} - L_{Head}), require Close_t > H_{N2}, p. 377).
                       - H&S Top: Three consecutive swing highs (H_{LS}, H_{Head}, H_{RS}) after uptrend with H_{Head} > max(H_{LS}, H_{RS}), neckline NL(t) connecting armpit troughs (L_{N1}, L_{N2}). High-edge asymmetry (Table 26.8, p. 414): horizontal or up-sloping neckline (L_{N2} >= L_{N1}: -24%/-23% vs -21% Bull) & H_{LS} > H_{RS} (-25% Bull / -30% Bear vs -20% / -27%).
                         * SHORT Trigger at bar t: Close_t < NL(t) (if steep up-sloping neckline, require Close_t < L_{N2}, p. 408).
                    3. Sub-Type C — Bump-and-Run Reversal (BARR) Bottoms (Ch. 7, pp. 115–131) & Tops (Ch. 8, pp. 132–148):
                       - Arithmetic price scale MANDATORY (pp. 118, 135).
                       - Lead-In Phase [k_0, k_1] (>= 20 trading days / 1 month): Steady trend along lead-in trendline TL_{lead}(t) (moderate 30–45 deg slope) with max lead-in distance H_L = max_{j in [k_0, k_1]} |Price_j - TL_{lead}(j)| (median H_L / Breakout = 8.9%–10.7% Bottoms, 6.9%–7.7% Tops, Tables 7.2 & 8.2, pp. 120, 138).
                       - Bump Phase [k_1, k_2]: Speculative acceleration away from TL_{lead}(t) (45–60+ deg slope) reaching H_B = max_{j in [k_1, k_2]} |Price_j - TL_{lead}(j)| >= 2.0 * H_L (crossing both 1.0*H_L Warning Line and 2.0*H_L Sell/Buy Line, pp. 118, 145).
                       - Run Phase Confirmation Trigger at bar t: Price reverses and closes across TL_{lead}(t) (Close_t > TL_{lead}(t) for BARR Bottom LONG; Close_t < TL_{lead}(t) for BARR Top SHORT).
Timeframes it applies to:
                    Daily bars natively; adaptable to 15m / 65m / 1h bars using causal Layer 1 confirmed swing pivots [Suggestion].
Inputs needed:      OHLCV bars, causal Layer 1 confirmed swing highs/lows, linear trendline / neckline fits, ATR_14, arithmetic price coordinates (for BARR).
Parameters the author leaves open:
                    Exact bar-width cutoff for Adam vs Eve (<= 3 vs >= 5 bars [Suggestion]), exact intraday ATR floor for center peak/trough depth (2.0 * ATR_14 [Suggestion]), and visual chart-aspect scaling of 30–45 deg vs 45–60 deg BARR slopes (replaced cleanly by the scale-free H_B >= 2.0 * H_L ratio).
How the author says to confirm it:
                    (1) Left pivot/shoulder volume > right pivot/shoulder volume on Double Tops (Table 17.7), Triple Tops (Table 51.7), and H&S Tops (Table 26.7); rising or heavy breakout volume on Double/Triple/H&S Bottoms (Tables 16.7, 24.7, 50.7).
                    (2) Tall Pattern Gate (5B.19): H / Breakout_Price above pattern median (16%–19% daily stocks, or >= 2.5 * ATR_14 intraday [Suggestion]).
                    (3) Invalidation: Close below right-most trough (L_{k_2} or L_{RS}) for Bottoms; close above right-most peak (H_{k_2} or H_{RS}) for Tops; close back beyond bump extremum or 1.0 * H_L Warning Line for BARR.
Author's claimed result, if any:
                    All stats author's claim, unverified (perfect-trade ARD to 20% ultimate high/low, 1991–2004 equities):
                    - Double Bottoms (Ch. 13–16; 2,535 samples): Eve & Eve +40% (Bull, 4% fail, 70% hit) / +27% (Bear, 7% fail); Adam & Adam +37% (5% fail, 64% hit) / +26% (6% fail); Adam & Eve +37% (5% fail, 66% hit) / +26% (10% fail); Eve & Adam +35% (3% fail, 67% hit) / +23% (9% fail).
                    - Double Tops (Ch. 17–20; 2,520 samples): Adam & Adam -19% (Bull, 8% fail) / -27% (Bear, 2% fail, Rank #2 Bear Down); Adam & Eve -18% (11% fail) / -23% (3% fail); Eve & Eve -18% (11% fail) / -25% (3% fail); Eve & Adam -15% (14% fail) / -22% (11% fail).
                    - H&S Tops & Complex H&S Tops (Ch. 26–27; 1,600 + 630 samples): Rank #1 & #3 Bull Down; ARD -22% to -23% (Bull, 4% fail) / -25% to -29% (Bear, 1% fail); target hit 55% (Bull) / 61%–69% (Bear).
                    - H&S Bottoms & Complex H&S Bottoms (Ch. 24–25; 1,580 + 592 samples): ARD +38%–39% (Bull, 3%–4% fail, 74% hit) / +30%–31% (Bear, 7% fail, 58%–67% hit).
                    - BARR Bottoms (Ch. 7; 273 samples): ARD +37% (Bull, 2% fail) / +31% (Bear, 1% fail).
                    - BARR Tops (Ch. 8; 704 samples): ARD -19% (Bull, 5% fail, 78% hit) / -27% (Bear, 1% fail, 90% hit).
How it could be measured:
                    Using strictly causal Layer 1 swing pivots on SPY/QQQ daily & 65m bars (2016–19 design -> 2020–23 confirm), run an ablation comparing confirmed (Close > H_c / Close < L_c / neckline break) vs unconfirmed second-pivot entries; verify whether Bulkowski's 64%–65% unconfirmed failure rate reproduces on SPY and measure net R-expectancy under 8B.14 stops/targets.
Conflicts:          Directly explains Round 1 failures of Wyckoff Springs/Upthrusts (4.9, 4.10) and 123 Trend Change (4.13) on SPY (-0.088R to -0.236R): entering on the first micro-rejection of a swing low/high trades inside the 64%–65% unconfirmed twin-pivot failure zone! Waiting for Close > H_c / Close < L_c or TL_{lead} confirmation removes that bleed (at the cost of later entry price, managed via 5B.19 throwback scheduling).
```

### Method 4B.34 — Boundary-Convergence Setups, Counter-Trend Triangle/Wedge Breakouts & Intra-Pattern Partial Rise / Partial Decline Triggers

```
Layer:              4 (Setups — 4B.34)
Method name:        Boundary-Convergence Setups, Counter-Trend Triangle/Wedge Breakouts & Intra-Pattern Partial Rise / Partial Decline Triggers
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Ch. 1–6 (Broadening Bottoms, Tops, Right-Angled & Wedges, book pp. 3–114 / pdf pp. 26–137), Ch. 9–10 (Cup with Handle & Inverted Cup with Handle, book pp. 149–180 / pdf pp. 172–203), Ch. 11–12 (Diamond Bottoms & Tops, book pp. 181–212 / pdf pp. 204–235), Ch. 37–38 (Rectangle Bottoms & Tops, book pp. 563–596 / pdf pp. 586–619), Ch. 47–49 (Ascending, Descending & Symmetrical Triangles, book pp. 712–764 / pdf pp. 735–787), Ch. 52–53 (Falling & Rising Wedges, book pp. 794–825 / pdf pp. 817–848), Glossary & Statistics Summary (book pp. 965–990 / pdf pp. 988–1013).
What it claims to identify or do:
                    Identifies high-expectancy breakouts from multi-touch converging/diverging/horizontal boundaries — specifically highlighting counter-intuitive high-edge breakouts (Descending Triangles breaking UP, Ascending Broadening Wedges breaking UP, Inverted Cup & Handle / Diamond Tops breaking DOWN) — plus an intra-pattern early-entry trigger (Partial Decline / Partial Rise) when price fails to reach the opposite boundary after >= 4 alternating touches.
Exact rule:
                    1. Prerequisite Multi-Touch Boundary Geometry (Tables 37.1, 47.1, 48.1, 49.1, pp. 566, 715, 734, 751):
                       - >= 2 distinct minor highs touching upper boundary UB(t) AND >= 2 distinct minor lows touching lower boundary LB(t) (>= 4 alternating touches with interior "white-space fill" crossing from boundary to boundary, NOT hugging one side), and duration > 15 bars (> 3 weeks).
                    2. Sub-Type A — High-Edge Upward Breakouts (LONG Trigger at bar t: Close_t > UB(t)):
                       - Descending Triangle Breaking UP (Ch. 48, pp. 732–747 — Rank #5 Bull Up): Horizontal LB(t) = L_0 & down-sloping UB(t); rising or U-shaped volume boosts Bull rise to +52% / +55% (Table 48.7, p. 743); breakout at 53%–64% of distance to apex (p. 738).
                       - Ascending Broadening Wedge Breaking UP (Ch. 5, pp. 83–99 — 2% Bull / 0% Bear failure): Both slopes positive with Slope(UB) > Slope(LB) > 0 (upward megaphone).
                       - Falling Wedge Breaking UP (Ch. 52, pp. 794–810): Slope(UB) < Slope(LB) < 0 (>= 5 total touches).
                       - Ascending / Symmetrical Triangle (Ch. 47, 49), Rectangle Bottom/Top (Ch. 37–38; pre-formation drop lifts Rectangle Top upward breakout from +34% to +45%, p. 591), Diamond Bottom (Ch. 11), or Cup with Handle (Ch. 9; handle retrace <= 50% of cup height, duration 7–65 weeks).
                    3. Sub-Type B — High-Edge Downward Breakouts (SHORT Trigger at bar t: Close_t < LB(t)):
                       - Inverted Cup with Handle (Ch. 10, pp. 166–180 — Rank #1 Bear Down) & Diamond Top (Ch. 12, pp. 197–212 — Rank #5 Bull Down).
                       - Rising Wedge (Ch. 53), Broadening Top/Bottom (Ch. 1–4), Rectangle (Ch. 37–38), or Triangle (Ch. 47–49) breaking downward.
                    4. Sub-Type C — Intra-Pattern Partial Decline (Bullish) & Partial Rise (Bearish) Early Triggers (pp. 9, 43, 63, 76, 563, 575, 591, 989–990):
                       - Prerequisite: Pattern already established with >= 2 touches of UB and >= 2 touches of LB; define midline M(k) = 0.5 * (UB(k) + LB(k)).
                       - Partial Decline (LONG, p. 989): Price touches or approaches within 5% of UB(k_1), declines past M(k), forms swing low L_{k_2} stopping well short of LB ((L_{k_2} - LB(k_2)) / (UB(k_2) - LB(k_2)) >= 0.15 [Suggestion]); trigger LONG aggressively on curl-up Close_t > M(t) OR standard Close_t > UB(t) (>70% upward breakout accuracy in Broadening Tops p. 28, Right-Angled Broadening p. 63, Rectangle Bottoms p. 575).
                       - Partial Rise (SHORT, p. 990): Price touches/approaches LB(k_1), rallies past M(k), forms swing high H_{k_2} stopping well short of UB ((UB(k_2) - H_{k_2}) / (UB(k_2) - LB(k_2)) >= 0.15 [Suggestion]); trigger SHORT aggressively on rollover Close_t < M(t) OR standard Close_t < LB(t) (72%–88% downward accuracy in Broadening patterns pp. 43, 76).
Timeframes it applies to:
                    Daily bars natively; adaptable to 15m / 65m / 1h bars [Suggestion].
Inputs needed:      OHLCV bars, causal Layer 1 minor swing highs/lows, upper/lower trendline regressions UB(t) & LB(t), apex projection coordinate, SMA(20) volume.
Parameters the author leaves open:
                    Exact boundary-touch tolerance (5% of height [Suggestion]), exact Partial Decline/Rise clearance fraction from opposite boundary (0.15 [Suggestion]), and exact "white-space fill" interior crossing ratio.
How the author says to confirm it:
                    (1) Volume: Receding volume across formation development (69%–82% of triangles/rectangles/wedges), followed by heavy breakout volume (> 1.25 * SMA(V, 20)), except Bear-market downward triangle breakouts where light breakout volume performs equally well (Table 49.7, p. 761).
                    (2) Triangle Apex Distance (pp. 719, 738, 755): Breakout occurs between 53% and 74% of formation start-to-apex distance.
                    (3) Tall-and-Narrow Gate (5B.19).
                    (4) Invalidation: For Partial Decline/Rise intra-pattern entry, exit immediately if price touches UB(t)/LB(t) and reverses back across M(t) (p. 591). For confirmed boundary breakouts, close back beyond opposite boundary invalidates and triggers 4B.35 (Busted Pattern) if initial breakout stalled <= 5%.
Author's claimed result, if any:
                    All stats author's claim, unverified (perfect-trade ARD to 20% ultimate high/low, 1991–2004 equities):
                    - Descending Triangles Up (Ch. 48, p. 732; 525 samples): Rank #5 Bull Up; ARD +47% (Bull, 7% fail, 84% hit) / +27% (Bear, 12% fail, 67% hit) vs Down (776 samples): -16% (16% fail, 54% hit) / -25% (6% fail, 64% hit).
                    - Ascending Broadening Wedges Up (Ch. 5, p. 83; 146 samples): +38% (Bull, 2% fail, 81% hit) / +23% (Bear, 0% fail, 73% hit).
                    - Ascending Triangles (Ch. 47, p. 712; 1,251 samples): Up +35% (Bull, 11% fail, 75% hit); Down -19% (11% fail) / -24% (Bear, 5% fail).
                    - Symmetrical Triangles (Ch. 49, p. 748; 1,303 samples): Up +31% (10% fail, 75% hit); Down -17% (15% fail) / -20% (Bear, 10% fail).
                    - Rectangle Bottoms/Tops (Ch. 37–38; 551 + 797 samples): Up +35% to +41% (Bull, 6%–7% fail, 81%–85% hit); Down -17% to -18% (12%–15% fail) / -23% to -25% (Bear, 5% fail).
                    - Diamond Tops (Ch. 12, p. 197; 356 samples): Down -21% (Bull, 4% fail, 76% hit) / -26% (Bear, 1% fail, 82% hit).
                    - Inverted Cup with Handle (Ch. 10, p. 166; 253 samples): Rank #1 Bear Down; -19% (Bull, 7% fail) / -27% (Bear, 2% fail).
How it could be measured:
                    Encode deterministic causal trendline/rectangle/triangle detectors requiring >= 4 alternating Layer 1 pivots on SPY/QQQ daily & 65m bars (2016–19 design -> 2020–23 confirm); specifically test (a) counter-trend Descending Triangle UP breakouts vs standard Down breakouts, and (b) Partial Decline/Rise directional prediction accuracy and net R-expectancy vs naive Donchian breakouts.
Conflicts:          Directly addresses Round 1 failures of naive 20-bar Donchian breakouts (4.3) and Bollinger squeezes (4.4) on SPY (-0.233R to -0.178R): naive rolling-min/max channels lack >= 4 alternating interior-crossing touches, whereas Bulkowski shows genuine multi-touch counter-directional breakouts (Descending Triangle UP) and Partial Decline/Rise failed boundary retests carry far lower failure rates.
```

### Method 4B.35 — Busted Chart Pattern Counter-Breakout Reversal (Fading Breakouts That Fail Within `<= 5%` / `< 1.0 * H` and Close Beyond the Opposite Boundary)

```
Layer:              4 (Setups — 4B.35)
Method name:        Busted Chart Pattern Counter-Breakout Reversal (Fading Breakouts That Fail Within <= 5% / < 1.0 * H and Close Beyond Opposite Boundary)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Ch. 1–4 (Broadening Bottoms, Tops & Right-Angled, book pp. 17, 34, 49, 64 / pdf pp. 40, 57, 72, 87), Ch. 40 (Rounding Tops, book p. 613 / pdf p. 636), Ch. 48–49 (Descending & Symmetrical Triangles, book pp. 732, 748, 761 / pdf pp. 755, 771, 784), Ch. 51 (Triple Tops, book p. 779 / pdf p. 802), Ch. 52–53 (Falling & Rising Wedges, book pp. 794, 811 / pdf pp. 817, 834), Statistics Summary (book pp. 965–981 / pdf pp. 988–1004), Glossary (book p. 984 / pdf p. 1007).
What it claims to identify or do:
                    Captures violent trapped-trader counter-trend reversals when a confirmed breakout from a multi-touch chart pattern fails to achieve the 5% break-even hurdle (or < 1.0 * H intraday), reverses all the way across the pattern, and closes beyond the OPPOSITE pattern boundary.
Exact rule:
                    1. Initial Confirmed Breakout at Bar k_1 (k_1 < t):
                       - A valid multi-touch pattern (Triangle, Wedge, Broadening Formation, Rectangle, Double/Triple Top or Bottom, or H&S with upper boundary UB, lower boundary LB, height H = UB - LB) prints a confirmed breakout close:
                         * Initial Upward Breakout: Close_{k_1} > UB(k_1) at P_{brk} = UB(k_1).
                         * Initial Downward Breakout: Close_{k_1} < LB(k_1) at P_{brk} = LB(k_1).
                    2. Breakout Stall / Break-Even Failure Condition over [k_1, t-1] (pp. 761, 984):
                       - Maximum post-breakout excursion in the initial direction fails to clear 5% on daily equities (or fails to clear min(0.05 * P_{brk}, 0.75 * H) on intraday / index bars [Suggestion]):
                         * Initial Upward: max_{j in [k_1, t-1]} (H_j - P_{brk}) / P_{brk} <= 0.05 AND max (H_j - P_{brk}) < H.
                         * Initial Downward: max_{j in [k_1, t-1]} (P_{brk} - L_j) / P_{brk} <= 0.05 AND max (P_{brk} - L_j) < H.
                    3. Opposite-Boundary Reversal Confirmation Trigger at Bar t (within t - k_1 <= 30 bars [Suggestion]):
                       - Busted Downward Breakout -> Trigger LONG at bar t: Price reverses upward across the entire formation and closes above the upper boundary / pattern high: Close_t > UB(t) (pp. 761, 779, 984).
                       - Busted Upward Breakout -> Trigger SHORT at bar t: Price reverses downward across the entire formation and closes below the lower boundary / pattern low: Close_t < LB(t) (pp. 761, 984).
Timeframes it applies to:
                    Daily bars natively; adaptable to 5m / 15m / 65m bars using height-scaled stall threshold [Suggestion].
Inputs needed:      OHLCV bars, active Layer 4 pattern boundaries UB(t) & LB(t) (from 4B.33–4B.34), post-breakout MFE tracker, SMA(20) volume.
Parameters the author leaves open:
                    Maximum bar horizon between initial breakout and opposite-boundary close (<= 30 bars [Suggestion]) and intraday index scaling of the 5% equity stall cap (min(0.05 * P_{brk}, 0.75 * H) [Suggestion]).
How the author says to confirm it:
                    (1) Volume Surge on Counter-Breakout: V_t > SMA(V, 20)_{t-1} reflecting trapped initial-breakout liquidation.
                    (2) Parent Pattern Suitability: Highest edge on patterns with elevated 10%–26% base failure rates (Broadening Bottoms/Tops, Symmetrical/Descending Triangles, Rising/Falling Wedges, Rounding Tops, Triple Tops, pp. 965–971) or when the initial breakout ran counter to the S&P 500 regime (5B.19).
                    (3) Invalidation: Price re-enters the pattern and closes back beyond pattern midline M(t) = 0.5*(UB(t) + LB(t)), or beyond the trapped breakout extreme (min L_j for LONG / max H_j for SHORT).
Author's claimed result, if any:
                    All stats author's claim, unverified (perfect-trade ARD to 20% ultimate high/low, 1991–2004 equities):
                    - Triple Tops — Busted Downward Breakout (Ch. 51, p. 779; 10% Bull fail): +63% (Bull) / +20% (Bear).
                    - Broadening Bottoms — Busted Breakouts (Ch. 1, p. 17): Busted Down (17% Bull fail) +51%; Busted Up (11% Bear fail) -43% (Bear).
                    - Broadening Right-Angled Descending (Ch. 4, p. 64): Busted Down (20% Bull fail) +50% (Bull) / +44% (Bear).
                    - Broadening Tops (Ch. 2, p. 34): Busted Down (14% Bull fail) +45% (Bull); Busted Up -30% (Bear).
                    - Rounding Tops (Ch. 40, p. 613): Busted Down (12%–15% fail) +48% (Bull) / +43% (Bear).
                    - Symmetrical Triangles (Ch. 49, pp. 748, 761; 10%–15% fail): "Busted patterns perform better than the originals" (p. 748).
How it could be measured:
                    Track every confirmed breakout from 4B.33/4B.34 (and Round 1 range/box breakouts) on SPY/QQQ daily & 15m/65m bars (2016–19 design -> 2020–23 confirm); trigger counter-position ONLY on full opposite-boundary close after stalled MFE, and compare expectancy directly against both raw breakouts and Round 1's failed 4.8 immediate-re-entry trap.
Conflicts:          Directly solves TWO simultaneous Round 1 SPY failures: (a) raw breakouts (4.2 ORB, 4.3 Donchian, 4.4 BB Squeeze, 4.22 NR7) lost money because SPY breakouts routinely stall and snap back, AND (b) Round 1's 4.8 Failed Breakout Trap (re-entering inside the range on the very next bar) also lost (-0.111R) due to midline chop. Bulkowski requires price to traverse the ENTIRE pattern and close beyond the OPPOSITE boundary before triggering. Complements Grimes's Failed-Breakout Pullback (4B.14).
```

### Method 4B.36 — Corporate & Macro Event Patterns (Earnings Flags, Dead-Cat Bounce Secondary Breakdown & 6-Month Long Veto, Wide-Range Earnings Surprises & Busted Upgrade Down-Breakouts)

```
Layer:              4 (Setups — 4B.36)
Method name:        Corporate & Macro Event Patterns (Earnings Flags, Dead-Cat Bounce Secondary Breakdown & 6-Month Long Veto, Wide-Range Earnings Surprises & Busted Upgrade Down-Breakouts)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns (2nd Ed., Wiley, 2005), Part Two — Event Patterns: Ch. 54–55 (Dead-Cat Bounce & Inverted Dead-Cat Bounce, book pp. 829–854 / pdf pp. 852–877), Ch. 56–58 (Earnings Surprise Bad, Good & Downward Breakout, book pp. 855–892 / pdf pp. 878–915), Ch. 59 (Flag, Earnings, book pp. 893–907 / pdf pp. 916–930), Ch. 62–63 (Stock Downgrades & Upgrades, book pp. 934–964 / pdf pp. 957–987), Statistics Summary (book pp. 965–981 / pdf pp. 988–1004).
What it claims to identify or do:
                    Exploits post-announcement drift and structural fragility after major corporate/macro shocks via four distinct rules: (1) Earnings Flags (Rank #1 event pattern: post-shock impulse + ~12–14d receding-volume flag), (2) Dead-Cat Bounce secondary breakdown shorts + a mandatory 3–6 month long veto after any >= 15% shock collapse, (3) tall announcement-day range breakouts, and (4) fading failed downward breakouts following stock upgrades.
Exact rule:
                    1. Sub-Type A — Earnings Flag (Ch. 59, pp. 893–907 — Rank #1 Event Pattern in Bull & Bear Markets):
                       - Event Flagpole [k_0, k_1]: Within 0–2 trading days of a positive earnings/macro shock at bar k_0, near-vertical rise from announcement low L_{k_0} to flagpole peak H_{k_1} with (H_{k_1} - L_{k_0}) / L_{k_0} >= 0.08 (median height 14.1% Bull / 16.4% Bear, Table 59.6, p. 902; index/macro-event adaptation [Suggestion]: >= 2.0 * ATR_{14, k_0}).
                       - Flag Consolidation [k_1, t-1]: Pause/drift above L_{k_0} lasting 4 <= (t - k_0) <= 25 trading days (median 14d Bull / 12d Bear, p. 903) with negative linear-regression volume slope over [k_0, t-1] (93% of Earnings Flags exhibit falling volume, outperforming +35% vs +26% Bull, Table 59.7, p. 903).
                       - Tall-and-Narrow Qualifier (Table 59.6, p. 902): Height above median AND duration <= 14 days (+44% Bull / +36% Bear vs +22% / +9% Short).
                       - LONG Trigger at bar t: Close_t > H_{k_1} (or close piercing a well-defined upper flag trendline, Table 59.8, p. 904).
                    2. Sub-Type B — Dead-Cat Bounce (DCB) Secondary Breakdown Short & Mandatory 6-Month Long Veto (Ch. 54, pp. 829–843):
                       - Event Collapse [k_0, k_1]: Negative shock causes gap-down plunge >= 15% (median -31% Bull / -35% Bear, Table 54.4, p. 837) over 1–8 trading days (bottoming in 1–2 days 46% of the time) to Event Low L_{event} = L_{k_1}.
                       - MANDATORY LONG VETO (pp. 16, 840–841): Veto ALL standard long chart-pattern breakouts in that asset for 3–6 months (67% Bull / 75% Bear subsequently break below L_{event}, and 26% Bull / 47% Bear suffer a second DCB within 3 months).
                       - DCB SHORT Trigger at bar t: Price bounces +15% to +35% off L_{event} over 5–25 trading days (avg 21–23d, Table 54.4) to H_{bounce} WITHOUT closing the event gap (77%–78% fail to close gap); draw up-sloping trendline TL_{bounce}(t) across bounce minor lows (p. 840) and trigger SHORT when Close_t < TL_{bounce}(t) (or conservatively Close_t < L_{event}).
                    3. Sub-Type C — Wide-Range Event-Day Breakouts & Busted Upgrade Down-Breakout (Ch. 56–57, 62–63, pp. 855–881, 934–964):
                       - Event-Day Range Gate: Require tall announcement-day range R_{k_0} = (H_{k_0} - L_{k_0}) / Close_{k_0} > 0.055 (> 2.0 * SMA(R, 30)_{k_0 - 1}; tall beats short +38% vs +27% on Good Earnings Surprises Table 57.6, p. 877, and +29% vs +20% on Stock Upgrades Table 63.6, p. 958).
                       - Trigger 1 (Good Earnings Surprise Upward Continuation, Ch. 57, p. 879): LONG at bar t when Close_t > H_{k_0}.
                       - Trigger 2 (Bad Earnings Surprise Downward Continuation, Ch. 56, p. 865): When plunge < 15% (not a DCB), SHORT at bar t when Close_t < L_{k_0}.
                       - Trigger 3 (Stock Upgrade Busted Downward Breakout, Ch. 63, pp. 950, 960–961): When an upgrade at k_0 breaks DOWNWARD (Close_{k_1} < L_{k_0}), 38% fail in Bull markets and 53%–66% reach their ultimate low within <= 7–14 days (Table 63.3, p. 954); trigger LONG at bar t (t - k_1 <= 15) when Close_t > H_{k_0}.
Timeframes it applies to:
                    Daily bars (1–20 trading-day post-event holding horizon); adaptable to SPY/QQQ macro shock days (CPI/FOMC/NFP) using ATR-scaled flagpole thresholds [Suggestion].
Inputs needed:      Daily OHLCV bars, earnings/upgrade/macro event calendar timestamps, 30-day average range SMA(R, 30), linear-regression volume slope, bounce minor-low trendline.
Parameters the author leaves open:
                    Exact index/macro-event scaling of the >= 8% Earnings Flag impulse and >= 15% DCB collapse thresholds (2.0 * ATR_14 [Suggestion] for SPY macro flags; DCB applies primarily to single stocks / megacap constituents).
How the author says to confirm it:
                    (1) Earnings Flag: Receding volume during consolidation (93% base rate) and LIGHT breakout volume (+36% light vs +33% heavy Bull; +24% vs +20% Bear, Table 59.7, p. 903).
                    (2) DCB Short Gap Guard: Cover DCB short immediately if the bounce fills the original event-day breakaway gap (p. 840).
                    (3) Invalidation: Earnings Flag LONG -> Close_t < Flag_Low; Good/Upgrade Breakout LONG -> Close_t < L_{k_0}; DCB SHORT -> Close_t > H_{bounce} or event gap filled (Close_t >= L_{k_0 - 1}).
Author's claimed result, if any:
                    All stats author's claim, unverified (perfect-trade ARD to 20% ultimate high/low, 1991–2004 equities):
                    - Earnings Flag (Ch. 59, p. 893; 351 Bull / 124 Bear): Rank #1 Event Pattern; ARD +34% (Bull, 10% fail) / +22% (Bear, 19% fail); measure-rule target hit 86% (Bull) / 84% (Bear); throwback 52% / 53%.
                    - Dead-Cat Bounce (Ch. 54, p. 829; 325 Bull / 219 Bear): Median plunge -31% / -35%; bounce +28% / +35%; post-bounce drop -30% / -40%, with 67% (Bull) / 75% (Bear) breaking below Event Low by an extra -18% / -27% (Table 54.5, p. 838).
                    - Good Earnings Surprise Up (Ch. 57, p. 870; 598 samples): +33% (Bull, 9% fail, 76% hit) / +20% (Bear, 15% fail, 66% hit).
                    - Bad Earnings Surprise Down (Ch. 56, p. 855; 604 samples): -17% (Bull, 14% fail, 65% hit) / -24% (Bear, 8% fail, 74% hit).
                    - Stock Upgrades Busted Down (Ch. 63, p. 950; 525 down samples): 38% Bull fail; 53% bottom in week 1 (66% in 2 weeks, Table 63.3, p. 954), reversing +35% (Bull) / +44% (Bear).
How it could be measured:
                    On S&P 500 megacap constituents (earnings dates) and SPY/QQQ (CPI/FOMC/NFP shock days, 2016–19 design -> 2020–23 confirm), compare Day-0 chase vs Earnings Flag breakout (4–25d receding-volume consolidation) and audit the 6-month DCB long-veto impact on portfolio max drawdown.
Conflicts:          Complements Round 1 E2 FOMC drift (4.32), Chan Same-Day PEAD (4B.26), and Sinclair Post-Event Vol Collapse (4B.29): Bulkowski reveals why buying raw Day-0 earnings spikes suffers a 52%–61% throwback rate, whereas waiting for the 12–14 day receding-volume Earnings Flag raises measure-rule target hit rate to 84%–86% — note the tension with Chan's PEAD horizon-compression finding (4B.19, 4B.26) in modern post-2010 HFT markets, making modern OOS validation mandatory.
```


---

## PART VII — ALGORITHMIC FUTURES SETUPS & MULTI-SESSION REVERSAL TEMPLATES (KEVIN J. DAVEY, *BUILDING WINNING ALGORITHMIC TRADING SYSTEMS*, 2014)

> **Source Audit Note:** Extracted from Kevin J. Davey, *Building Winning Algorithmic Trading Systems, + Website* (Wiley Trading, 2014; complete 25-chapter + 6-backmatter EPUB including full EasyLanguage source code in Appendices A, B & C, plus key charts/tables visually verified). All World Cup contest and walk-forward return claims are tagged `author's claim, unverified`; verified code/print/caption errata (6 total) are fixed inline and cataloged in `BOOKS2_INDEX.md`.

### Method 4B.37 — Davey World-Cup RSI-Gated 48-Bar Close Breakout with Asymmetric Post-Win / Post-Loss Cooldown Bars

```
Layer:              4 (Setups — 4B.37; cross-ref Round 1 Crabel/Donchian FAIL, Round 2 Method 4B.25 Chan TSMOM & 8B.15 hybrid stop)
Method name:        Davey World-Cup RSI-Gated 48-Bar Close Breakout with Asymmetric Post-Win / Post-Loss Cooldown Bars
Source:             Kevin J. Davey, Building Winning Algorithmic Trading Systems (Wiley, 2014), Ch. 2 (p. "Time to Evaluate") & Ch. 3 ("World Cup Championship of Futures Trading Triumph", 2005–2007 live contest system).
What it claims to identify or do:
                    Captures multi-week trend breakouts across diversified daily futures using a 48-bar closing-price breakout confirmed by medium-term RSI momentum (> 50 long, < 50 short), paired with asymmetric post-trade cooldown delays to suppress both post-loss range whipsaws and post-win trend-exhaustion re-entries.
Exact rule:
                    1. Market & Bar Basis: Daily closing bars (evaluated at daily close; orders executed next bar open). Author traded a basket of 9 futures (Corn, Cotton, Copper, Gold, Sugar, 5Y/10Y T-Notes, Coffee, Japanese Yen, Nikkei Index); adaptable to SPY / QQQ / ES / MES / sector ETFs [Suggestion].
                    2. Entry Trigger at Daily Close t (enter next bar open t+1):
                       - LONG:  Close_t = max(Close_{t-47..t})  AND  RSI(30)_t > 50  AND  Cooldown_Clear(t)
                       - SHORT: Close_t = min(Close_{t-47..t})  AND  RSI(30)_t < 50  AND  Cooldown_Clear(t)
                    3. Asymmetric Cooldown Filter (Cooldown_Clear(t)):
                       - If last closed trade in this instrument was a LOSER: block new entries for 5 bars (minimizes choppy trading-range whipsaws).
                       - If last closed trade in this instrument was a WINNER: block new entries for 20 bars (enforces patience after big trends instead of re-entering near exhaustion).
                    4. Exits (details in 8B.15):
                       - Initial/Active Stop: fixed dollar stop ($1,000 per contract in 2005) combined with Y * ATR from entry, plus Z * ATR profit target (exact Y, Z multipliers and ATR lookback "not specified" in Ch. 3; Ch. 2 also describes an earlier variant with a moving stop + tightening stop on big open profits).
Timeframes it applies to:
                    Daily bars natively (swing/position horizon lasting days to months; e.g., 2006 Copper trade held Feb 17–May 1, 2006).
Inputs needed:      Daily OHLC (specifically closing prices / exchange settlement), 48-bar rolling Close max/min, RSI(30), ATR, trade-history outcome tracker (bars since last closed win/loss).
Parameters the author leaves open:
                    Exact ATR lookback period, stop multiplier Y, profit-target multiplier Z, and tightening-stop thresholds ("not specified" in Ch. 3; author explicitly warns he cherry-picked 9 of 20–25 markets and guessed correlations).
How the author says to confirm it:
                    (1) Must pass full 6-gate Strategy Factory (5B.20–5B.21): walk-forward testing (never cherry-pick top 9 of 25 markets in-sample!), >= 70% profitable parameter neighborhood, 8,000-run Monkey Test, Monte Carlo Ret/DD > 2.0, and 3–6 month incubation.
                    (2) Take EVERY signal: trend-following returns are heavily right-skewed (a single 2006 Copper trade generated $28,875 / >95% of annual profit), so skipping signals after losing streaks destroys expectancy.
Author's claimed result, if any:
                    World Cup Championship of Futures Trading real-money contest accounts starting at $15,000/yr (author's claim, unverified): 2005: 2nd place (>100% return, survived 4-month >40% drawdown); 2006: 1st place (>100% return; peaked +200% on May 1 after $28,875 Copper trade, then 6-month drawdown); 2007: 2nd place (>100% return after 50% Q1 drawdown). Author explicitly notes he targeted 100% return with up to 75% allowable contest drawdown — far more aggressive than normal accounts.
How it could be measured:
                    On SPY/QQQ/IWM/TLT/GLD/ES daily bars (2016–19 design -> 2020–23 confirm), run an ablation of 48-bar close breakout WITH vs WITHOUT (a) RSI(30) > 50 / < 50 filter and (b) 5-bar post-loss / 20-bar post-win cooldown bars, evaluating single-unit walk-forward Sharpe, Tharp Expectancy (> 0.10), and 8,000-run Monkey Test percentile (5B.20).
Conflicts:          Contrasts sharply with Round 1's failed intraday Donchian/ORB breakouts (4.2, 4.3): Davey explicitly observes (Ch. 10) that 9 out of 10 breakout/day-trading ideas fail on 1m–5m bars due to noise, HFT competition, and cost drag, whereas daily-bar close breakouts capture multi-week supply/demand trends. Note also Davey's self-critique in Ch. 3: selecting the best 9 of 25 markets is hidden market-optimization (selection bias), so SPY/ES must pass standalone without cherry-picking.
```

### Method 4B.38 — Davey Complementary Session-Split Intraday Reversal Pair: "Rubber-Band" ATR Limit Reversal (`Euro Night` 105m) & HTF-Momentum-Gated Thrust-Exhaustion Limit Fade (`Euro Day` 60m)

```
Layer:              4 (Setups — 4B.38; cross-ref Round 1 15m reversal FAIL, Round 2 Method 4B.15 Grimes Keltner fade, 5B.21 diversification & 8B.15 dual-regime exits)
Method name:        Davey Complementary Session-Split Intraday Reversal Pair: "Rubber-Band" ATR Limit Reversal (Euro Night 105m) & HTF-Momentum-Gated Thrust-Exhaustion Limit Fade (Euro Day 60m)
Source:             Kevin J. Davey, Building Winning Algorithmic Trading Systems (Wiley, 2014), Ch. 15 (Diversification), Ch. 18 (Goals, Initial and Walk-Forward Testing, Figs. 18.1–18.3, Table 18.1), Ch. 19 (Monte Carlo & Incubation), Ch. 24 (Real Time), Appendix B (Euro Night EasyLanguage Code) & Appendix C (Euro Day EasyLanguage Code).
What it claims to identify or do:
                    Pairs two non-overlapping intraday limit-order mean-reversion strategies on the same futures contract that deliberately invert each other's payoff profiles and bar resolutions — a high-win-rate, tight-target overnight ATR rubber-band fade paired with a low-win-rate, uncapped-runner daytime pullback-thrust fade aligned with the 70–80 hour trend — yielding superior portfolio Return/Drawdown and equity-curve linearity (R^2) without cross-asset complexity.
Exact rule:
                    Both sub-strategies enforce max 1 trade per session, strictly non-overlapping session hours (flat at session close via SetExitOnClose), hard dollar stop <= $425 (34 ticks on 6E; scale to ATR/tick equivalent on MES/ES/SPY [Suggestion]), and passive limit-order entry away from market (requiring >= 1 tick penetration in backtesting, 5B.20):

                    1. Sub-Type A — "Euro Night" ATR Rubber-Band Limit Reversal (Appendix B; 105-minute bars; active 18:00–07:00 ET, entries only 18:00–23:59 ET):
                       - Compute symmetric ATR-displaced limit entry prices at close of bar t:
                           ShortPrice_t = SMA(Low,  N_b)_t + ATRmult * ATR(N_ATR)_t
                           LongPrice_t  = SMA(High, N_b)_t - ATRmult * ATR(N_ATR)_t
                         (Author's walk-forward parameter ranges, Fig. 18.3 & Appendix B: N_b in {9, 14, 19}, N_ATR in {73, 83, 93}, ATRmult in [2.55, 3.15].)
                       - Closest-Order Single-Side Selector (prevents simultaneous dual-fill ambiguity):
                           If |Close_t - LongPrice_t| <= |Close_t - ShortPrice_t| -> place Buy limit next bar at LongPrice_t;
                           Else -> place SellShort limit next bar at ShortPrice_t.
                       - Trade cap: MarketPosition = 0 AND EntriesToday = 0 AND 18:00 <= Time < 23:59.
                       - Exit (Appendix B): Profit limit next bar at EntryPrice +/- TRmult * TrueRange_t (TRmult in [0.51, 0.71]); hard stop Stoplo in [$375, $425]; SetExitOnClose at 07:00 ET.

                    2. Sub-Type B — "Euro Day" HTF-Momentum-Gated Thrust-Exhaustion Limit Fade (Appendix C; 60-minute bars; active 07:00–15:00 ET, closing at 15:00 to avoid thin 15:00–17:00 volume):
                       - Requires short-term counter-trend extreme AGAINST an intact higher-timeframe (70–80 bar) trend, then places a limit order pipadd ticks BEYOND the bar extreme ("one last thrust before rubber-band snapback"):
                           * SHORT: High_t >= Highest(High, xb)  AND  Close_t < Close_{t - xb2}  -> SellShort next bar at (High_t + pipadd * TickSize) limit.
                           * LONG:  Low_t  <= Lowest(Low,  xb)   AND  Close_t > Close_{t - xb2}  -> Buy next bar at (Low_t - pipadd * TickSize) limit.
                         (Author's walk-forward ranges, Fig. 18.3 & Appendix C: xb in [3, 5], xb2 in [70, 80], pipadd in [2, 11] ticks, Stopl in [$225, $425].)
                       - Trade cap: 0 trades so far in current session AND Time < 15:00 ET.
                       - Exit (Appendix C): Fixed hard stop Stopl ($225–$425), effectively UNCAPPED profit target ($5,000 unreachable ceiling -> ride winners to session close), SetExitOnClose at 15:00 ET.
                       - [Erratum Fix, Appendix C]: Author's final date clause prints `date < 11400101` (8 digits); corrected TradeStation 7-digit date is `1140101` (2014-01-01).
Timeframes it applies to:
                    105-minute bars (overnight session 18:00–07:00 ET) and 60-minute bars (day session 07:00–15:00 ET) on 6E futures; directly adaptable to ES/MES overnight (18:00–09:30 ET) vs RTH (09:30–15:55 ET) or SPY 65m RTH bars for Sub-Type B [Suggestion].
Inputs needed:      Intraday 60m & 105m OHLC bars, SMA(High/Low, N_b), ATR(N_ATR), TrueRange, rolling xb-bar High/Low, xb2-bar lagged Close, session-clock boundaries, tick size, conservative limit-penetration fill simulator (>= 1 tick through limit).
Parameters the author leaves open:
                    Walk-forward re-optimization window lengths for Euro Day vs Euro Night (code shows ~5.5-month out-periods for Euro Night and ~11-month out-periods for Euro Day in Appendices B & C, though exact in-period lengths are "not specified" in text); adaptation of dollar stops ($225–$425) and pipadd (2–11 ticks) to ES/MES/SPY tick values [Suggestion].
How the author says to confirm it:
                    (1) Must pass full Strategy Factory gates (5B.20–5B.21): >= 70% profitable core grid in limited test (Table 18.1: 85% Euro Night, 81% Euro Day), 1–5 bar fixed-bar exit edge, Monkey Test pass, walk-forward equity continuity, combined daily Monte Carlo Ret/DD > 2.0, and 3–6 month unseen incubation (t-test p > 0.20; actual p = 0.56).
                    (2) Verify passive limit fills require >= 1 tick penetration in backtesting (5B.20) so live fills outperform backtest rather than disappoint.
Author's claimed result, if any:
                    All results author's claim, unverified (6E futures, walk-forward Jul 2009–Mar 2013 + 5-month incubation Mar–Aug 2013 + 15-week live diary Aug–Dec 2013, $17.50 RT cost):
                    - Euro Night standalone (MC at $6,250): Median Return 52%, Median MaxDD 25.0%, Ret/DD 2.0, RoR 6%, Prob>0 85%, R^2 = 0.9370.
                    - Euro Day standalone (MC at $6,250): Median Return 129%, Median MaxDD 23.7%, Ret/DD 5.45, RoR 4%, Prob>0 94%, R^2 = 0.9745.
                    - Combined Daily Day+Night (MC at $6,250, 151 trade-days/yr): Median Return 176%, Median MaxDD 25.8%, Ret/DD 6.59 (6.6), RoR 5%, Prob>0 95% (Table 15.3 cites 6.7 / 98%), R^2 = 0.9817, MaxDD $3,265.
                    - Live 15-week trading (Ch. 24, Aug–Dec 2013): Actual account +9.0% vs backtest engine +1.0% (+$700 live outperformance from conservative slippage & touch fills, despite one -$550 uncanceled-order automation glitch in Week 9).
How it could be measured:
                    Test Sub-Type B (60m/65m SPY & ES RTH: fade 3–5 bar counter-trend extremes IN THE DIRECTION OF 70–80 bar trend via limit order pipadd ticks beyond bar extreme, hold to 15:55 ET with fixed stop) and Sub-Type A (ES/MES overnight 105m ATR limit fade) on 2016–19 design -> 2020–23 confirm with strict trade-through limit fills and $5 + 1.5–2.0 tick slippage.
Conflicts:          Directly solves why Round 1's owner 15m reversal rule LOST money after costs (-0.38 bp/trade): (1) Sub-Type B moves up to 60m bars, (2) aligns every short-term fade WITH the 70–80 hour trend (Close > Close[xb2] for longs, < for shorts) rather than fighting trend days, (3) enters via passive limit orders placed pipadd ticks beyond the extreme (eliminating market-order spread bleed), and (4) holds winners uncapped until session close rather than taking tiny 5–9 bp scalps. Also explicitly warns (Ch. 19) that Euro Day relies on 4–6 outlier days/yr (13.6% chance of <= 2 big days/yr), requiring 100% signal adherence.
```

### Method 4B.39 — Davey 2-Bar Close Mean-Reversion Benchmark, Countertrend N-Day High/Low Close Fade & `2×`-Cost-Adjusted Signal-Inversion ("George Costanza") Filter

```
Layer:              4 (Setups — 4B.39; cross-ref Round 1 mean-reversion tests, Round 2 Method 4B.5 Connors RSI(2) & 5B.20 limited testing)
Method name:        Davey 2-Bar Close Mean-Reversion Benchmark, Countertrend N-Day High/Low Close Fade & 2x-Cost-Adjusted Signal-Inversion Filter
Source:             Kevin J. Davey, Building Winning Algorithmic Trading Systems (Wiley, 2014), Ch. 12 ("Core System Testing" & "Monkey Testing — Example", Tables 12.1–12.4), Ch. 13 ("A Walk-Forward Primer", Table 13.1, Figs. 13.1–13.2) & Appendix A (Baseline Strategy EasyLanguage Code).
What it claims to identify or do:
                    Provides two ultra-parsimonious daily countertrend benchmarks (a 0-entry-parameter 2-bar consecutive-close reversal with a single walk-forward ATR stop, and a negative-control X/Y-day close fade on ES) plus an exact mathematical cost-doubling rule specifying when reversing a losing strategy's signals can — and usually cannot — yield positive net expectancy.
Exact rule:
                    1. Sub-Type A — 2-Bar Consecutive-Close Mean-Reversion Benchmark (Appendix A, Strategy 1; 0 entry parameters, 1 stop parameter):
                       - LONG (next bar open):  Close_t < Close_{t-1}  AND  Close_{t-1} < Close_{t-2}
                       - SHORT (next bar open): Close_t > Close_{t-1}  AND  Close_{t-1} > Close_{t-2}
                       - Stop-and-reverse exit on opposite 2-bar signal, protected by hybrid volatility-capped stop (8B.15):
                           Stop = min(ssl1 * BigPointValue * ATR(14), $2,000)
                         where ssl1 is re-optimized annually via walk-forward (Appendix A values: 0.75, 0.75, 0.75, 0.50, 0.50, 1.25, 0.75).
                    2. Sub-Type B — Countertrend X/Y-Day High/Low Close Fade on ES (Ch. 13 Negative Control):
                       - [Erratum Fix, Ch. 13]: Initial code block mistakenly flips buy/sellshort; corrected logic matching both prose and Walk-Forward History code is:
                           * SHORT (next bar open): Close_t = Highest(Close, X)
                           * LONG  (next bar open): Close_t = Lowest(Close, Y)
                           * Stop: SetStopLoss(Z).
                       - Serves as Davey's textbook negative control demonstrating massive in-sample mirage (+$55,162 optimized on 2000–2010 ES) collapsing in walk-forward (-$9,938 across 2005–2010, Table 13.1) and remaining flat out-of-sample (2010–2013, Fig. 13.2).
                    3. Sub-Type C — Two-Sided Cost-Doubled Signal-Inversion ("George Costanza") Filter (Ch. 12):
                       - During limited grid testing, evaluate Signal Inversion ONLY if < 30% of grid iterations are profitable.
                       - Exact Cost-Doubling Hurdle: Let E_net be the original strategy's average net trade profit and C be total round-turn slippage + commission (C > 0).
                           E_gross_orig   = E_net + C
                           E_gross_flip   = -E_gross_orig = -(E_net + C)
                           E_net_flip     = E_gross_flip - C = -E_net - 2 * C
                       - Necessary Condition to Test Inversion: E_net < -2 * C  (equivalently, E_gross_orig < -C; example Ch. 12: E_net = -$50 with C = $30 -> E_gross = -$20 -> flipped E_net = +$20 - $30 = -$10, STILL A LOSER!).
Timeframes it applies to:
                    Daily bars natively (Appendix A avg holding period 2.5 bars; Ch. 13 ES daily 2000–2013); Sub-Type C cost-doubling rule applies to all timeframes.
Inputs needed:      Daily OHLC bars, ATR(14), BigPointValue, round-turn slippage + commission C.
Parameters the author leaves open:
                    Exact market symbol for Appendix A baseline ("not specified" in Ch. 12/Appendix A, though daily bars with $2,000 stop cap and 430 trades over 1,165 days = 0.37 trades/day).
How the author says to confirm it:
                    Run the 3-tier 8,000-run Monkey Test (5B.20) both at launch (Table 12.2) and rolling every 6–12 months live (Tables 12.3–12.4) to detect edge decay in real time (Appendix A baseline passed 94%–100% in 2007–2011, degraded in Mar 2012, and failed completely by May 2013 -> retired!).
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - Appendix A 2-Bar Close Baseline (3/19/2007–11/1/2011, Table 12.1–12.2): Net Profit +$72,650, Max Intraday DD -$22,270, 430 trades (40% long, 2.5 avg bars), beat 99%–100% of Monkey Profit runs and 94%–99% of Monkey DD runs; subsequently decayed to +$780 (Mar 2011–Mar 2012) and -$1,105 (May 2012–May 2013, failing Monkey Test at 1%–72%).
                    - Ch. 13 ES Countertrend X/Y-Day Fade (2000–2010, $25 RT cost): In-sample optimized +$55,162 (X=9, Y=5, Z=$600) vs 5yr-in/1yr-out Walk-Forward total -$9,938 (-$3,138, -$2,325, +$5,963, -$19,113, +$8,675, Table 13.1), staying flat 2010–2013.
How it could be measured:
                    Test Appendix A 2-bar close mean reversion on SPY/ES daily bars (2016–19 design -> 2020–23 confirm) both symmetric (Long+Short) and long-only above SMA(200) (comparing directly against 4B.5 Connors RSI(2)), AND enforce the E_net < -2*C rule before ever proposing to invert any failed Round 1 or Round 2 setup!
Conflicts:          Directly explains why simply flipping Round 1's failed SPY setups (which lost -0.38 bp to -5 bp/trade net of costs) almost never produces a viable edge after paying 2x spread/slippage. Also demonstrates via Appendix A (2007–2011 strong -> 2012–2013 dead) that even ultra-simple 0-entry-parameter mean-reversion edges decay and require live rolling Monkey decay monitoring (8B.16).
```


---

## PART VIII — R-MULTIPLE ENTRY SETUPS, KAUFMAN ADAPTIVE TIMING & VELOCITY/ACCELERATION TRIGGERS (VAN K. THARP, *TRADE YOUR WAY TO FINANCIAL FREEDOM*, 1998)

> **Source Audit Note:** Extracted from Van K. Tharp, Ph.D., *Trade Your Way to Financial Freedom* (1st Ed., McGraw-Hill, 1998; complete `343` numbered book pages / `181` 2-up PDF pages, Chapters 1–13 + Appendices I–II, visually verified page-by-page). All author/contributor return statistics are tagged `author's claim, unverified`; **8 visually verified print/arithmetic errata** (including `Table 11-1`'s `10×` daily-volume error on Trader 3, `Table 6-2`'s swapped win/loss counts, and `p. 219`'s missing `0.9` in the EMA formula) are fixed inline and cataloged in `BOOKS2_INDEX.md`.

### Method 4B.40 — Tharp Orthogonal-Data Setup Taxonomy & Stalking Triggers: Volatility Compression (`5d/50d <= 0.60`), `5`-Day Arms/TRIN Extremes (`> 1.2` / `< 0.8`), Trend-Day Follow-Through Test & Trend-Aligned Oscillator Retracement

```
Layer:              4 (Setups — 4B.40; cross-ref Round 1 NR7/VPA/oscillator FAILs, Round 2 Method 4B.12 Grimes pullback & 4B.32 Bulkowski flags)
Method name:        Tharp Orthogonal-Data Setup Taxonomy & Stalking Triggers: Volatility Compression (5d/50d <= 0.60), 5-Day Arms/TRIN Extremes (> 1.2 / < 0.8), Trend-Day Follow-Through Test & Trend-Aligned Oscillator Retracement
Source:             Van K. Tharp, Trade Your Way to Financial Freedom (McGraw-Hill, 1998), Ch. 4 (Step 9 Huge R-Multiple Trades, pp. 74–76), Ch. 7 (Using Setups: Stalking, Filters vs Setups, pp. 165–184, Figs. 7-1 to 7-3) & Ch. 8 (Channel Breakouts, Volatility Breakouts, Oscillators & Retracements, pp. 202–220).
What it claims to identify or do:
                    Separates genuinely informative setups (derived from orthogonal non-price data streams: volatility compression, market breadth/volume TRIN, NYSE TICK, or ordered multi-bar sequences) from curve-fitting same-data price filters, and pairs them with explicit price-confirmation triggers (volatility breakout, >= 40d breakout, or trend-resumption breakout) to improve reliability or unlock 10R–20R payoff asymmetry.
Exact rule:
                    Core Filter-vs-Setup Law (Tharp & LeBeau, pp. 179–180): Ban stacking multiple redundant indicators computed from the same OHLC price series; admit setup conditions ONLY if drawn from distinct data dimensions (volatility, breadth/volume, composite constituents, time, or strict ordered price sequences).

                    1. Sub-Type A — Volatility-Compression Trend Continuation (pp. 182–183, 203, 211):
                       - Setup: Market in established trend (above/below MA or rising ADX) AND enters narrow volatility contraction:
                           Range(5d) / Range(50d) <= 0.60   (where Range(k) = max(High, k) - min(Low, k) or sum/avg of daily ranges),
                         OR Inside Day (H_t < H_{t-1} and L_t > L_{t-1}) with narrowest daily range of prior X days.
                       - Entry Trigger (must wait for directional price move):
                         * Volatility Breakout (p. 211): Enter LONG at Close_{t-1} + 0.8 * ATR(10) or SHORT at Close_{t-1} - 0.8 * ATR(10) (also recommended entry trigger for any timing/calendar/prediction setup window [t_target - 1d, t_target + 1d], p. 125, using 1.5 * ATR(10)); OR
                         * Channel Breakout (p. 203): >= 40–100+ day high for LONG; shorter breakout lookback permitted for SHORT because bear declines are faster/sharper (explicitly warns 20-day breakouts degraded into frequent false breakouts).
                    2. Sub-Type B — Composite Breadth / Volume Extremes (SPY / S&P Index Edge, pp. 181–182):
                       - Tharp emphasizes that trading an equity index (S&P/SPY) on price alone puts the trader at a severe disadvantage vs composite-breadth traders.
                       - 5-Day Arms Index (TRIN) Setup: Compute SMA(TRIN, 5) where TRIN = (Advances / Declines) / (UpVolume / DownVolume).
                         * SMA(TRIN, 5) > 1.2 -> Short-term (1–3d) bottom setup -> enter LONG ONLY on directional upward price confirmation.
                         * SMA(TRIN, 5) < 0.8 -> Short-term (1–3d) top setup -> enter SHORT ONLY on directional downward price confirmation.
                       - NYSE TICK Extreme Setup (p. 181–182): Extreme intraday TICK reading sets up a short-term reversal, entered ONLY on subsequent price reversal confirmation.
                    3. Sub-Type C — Trend-Day Follow-Through Test Pattern & Gap Climax Veto/Reversal (pp. 173–177, Fig. 7-2):
                       - Trend-Day Follow-Through Test (Fig. 7-2, pp. 174–175):
                         * Day 1: Trending day (opens near one extreme, closes near opposite extreme; note 70%–80% probability of opening further in close direction next morning, p. 173–174).
                         * Day 2: Opens with a gap/thrust further in Day 1's close direction, then reverses intraday back across Day 1's close/extreme -> enter reversal at Day 1 extreme break.
                       - Gap Climax Exhaustion (pp. 176–177): Market reaches new extreme under high volatility (ATR(5) = 2x–3x ATR(50)) and gaps to new extreme without follow-through, closing at opposite end of bar or filling gap next day. Author warns climax fades are hazardous ("stopping a freight train") and are primarily valuable to trend followers as an ENTRY VETO against chasing climaxes.
                    4. Sub-Type D — Trend-Aligned Oscillator Retracement for Tight-Stop High-R Trades (pp. 74–76, 177–178, 219–220, 263):
                       - Ban standalone overbought/oversold oscillator top/bottom picking (p. 219: no better than chance) and standalone chart patterns (p. 209: no evidence > 50% reliability).
                       - Permitted Retracement Sequence: (1) Clear major trend established -> (2) Counter-trend pullback drives oscillator (e.g., Wilder RSI) to an extreme -> (3) Enter IN TREND DIRECTION when price resumes past prior pre-pullback swing high/low, placing tight initial stop at the reaction extreme (low 1R -> unlocks 10R–20R upside, 8B.18).
Timeframes it applies to:
                    Daily bars natively (1–3 day short-term horizon for TRIN/Trend-Day Test; multi-week swing for Volatility Compression & Retracements); NYSE TICK applies intraday (1m–15m RTH bars).
Inputs needed:      Daily OHLCV bars, ATR(5/10/50), 5d/50d high-low range, NYSE TRIN (Advances/Declines/UpVol/DownVol), intraday NYSE TICK, Wilder RSI, trend classifier (MA or ADX).
Parameters the author leaves open:
                    Exact directional confirmation trigger for TRIN/TICK setups ("not specified" beyond "price moving in expected direction"), exact RSI extreme threshold for Sub-Type D, exact inside-day NR-X lookback X, and exact shorter short-side channel lookback (< 40d).
How the author says to confirm it:
                    (1) Always require price movement confirmation in the trade direction before entering any setup (Phase 4 Market Timing, p. 172).
                    (2) Evaluate setup + entry independently via LeBeau–Lucas multi-horizon reliability test (4B.42) and check false-positive base rate (p. 71).
                    (3) Combine with explicit 1R stop (8B.17), profit exits (8B.18), and anti-martingale position sizing (5B.24).
Author's claimed result, if any:
                    All stats author's claim, unverified: Adding the 5d/50d <= 0.60 narrow-range setup "can easily add 10 to 15 cents to your expectancy per dollar risked in a long-term trend-following system" (p. 182); closing near daily range extreme yields 70%–80% next-morning open follow-through (pp. 173–174); O'Neil breakout volume >= 1.5x daily average cited as key mass/confirmation factor (p. 225).
How it could be measured:
                    On SPY/ES daily & intraday bars (2016–19 design -> 2020–23 confirm), run orthogonal-data ablations: (a) baseline 40d+ or 0.8*ATR(10) breakout WITH vs WITHOUT 5d/50d <= 0.60 compression filter, (b) 5-day TRIN > 1.2 / < 0.8 + next-bar directional trigger, and (c) Trend-Day + follow-through open reversal across Day 1 close.
Conflicts:          Directly explains Round 1's SPY failures on standalone Nison candles, standalone oscillators, and raw 20-day Donchian/NR7 breakouts: Tharp explicitly warns (pp. 173, 203, 209, 219) that standalone patterns/oscillators do not beat 50% random entry and 20-day breakouts suffer heavy false-breakout decay, whereas orthogonal breadth (TRIN/TICK), >= 40d channels, and 5d/50d <= 0.60 compression + 0.8*ATR(10) confirmation target genuine edge or high-R asymmetry. Note: TRIN log-bias caveat from Round 1 Book 4 (Dormeier) still applies.
```

### Method 4B.41 — Kaufman Efficiency Ratio (`ER`) & Adaptive Moving Average (`AMA` / KAMA) Volatility-Filtered Breakout + LeBeau–Lucas `ADX` Surge Triggers

```
Layer:              4 (Setups — 4B.41; cross-ref Round 1 frozen Layer 3 efficiency/trend context & Round 2 Method 8B.18 Kaufman ER >= 0.80 exit)
Method name:        Kaufman Efficiency Ratio (ER) & Adaptive Moving Average (AMA / KAMA) Volatility-Filtered Breakout + LeBeau–Lucas ADX Surge Triggers
Source:             Van K. Tharp, Trade Your Way to Financial Freedom (McGraw-Hill, 1998), Ch. 7 (Perry Kaufman's Market Efficiency Model, pp. 190–192) & Ch. 8 (Directional Movement & ADX, pp. 213–216; Adaptive Moving Averages & Kaufman Adaptive Entry, pp. 218–219, 226–228).
What it claims to identify or do:
                    Separates clean directional trends from random sideways noise (~80%–85% of market time) by scaling moving-average speed dynamically via Kaufman's Efficiency Ratio (ER) squared and requiring a volatility-normalized AMA turn filter to eliminate whipsaws, complemented by LeBeau–Lucas ADX momentum-surge entry triggers.
Exact rule:
                    1. Sub-Type A — Kaufman Efficiency Ratio (ER) & Adaptive Moving Average (AMA) System (pp. 191–192, 226–228):
                       - Step 1 (10-Day Efficiency Ratio — [Erratum Fix, p. 191]: numerator requires absolute value so ER in [0, 1]):
                           Direction_t  = |Close_t - Close_{t-10}|
                           Volatility_t = sum_{i=0..9} |Close_{t-i} - Close_{t-i-1}|
                           ER_t         = Direction_t / Volatility_t   (0 if Volatility_t = 0; standalone setup gate ER_t > 0.60, p. 192).
                       - Step 2 (Scaled Smoothing Constant mapping Fast = 2-day, Slow = 30-day):
                           SC_fast = 2 / (2 + 1)  = 0.66667
                           SC_slow = 2 / (30 + 1) = 0.06452
                           SC_t    = ER_t * (SC_fast - SC_slow) + SC_slow = ER_t * 0.60215 + 0.06452
                       - Step 3 (Squared Smoothing Constant AMA — suppresses noise trades when ER is low):
                           AMA_t = AMA_{t-1} + (SC_t^2) * (Close_t - AMA_{t-1})
                       - Step 4 (Volatility-Filtered Directional Entry, p. 228):
                           Filter_t = k_pct * StdDev(AMA_j - AMA_{j-1}, j = t-19..t)
                         where k_pct = 0.10 (10%) for futures & FX, and k_pct = 1.00 (100%) for equities & interest rates.
                         * LONG Trigger:  In a downtrend/flat AMA state, AMA_t rises >= Filter_t above the lowest AMA trough in the down move.
                         * SHORT Trigger: In an uptrend AMA state, AMA_t falls >= Filter_t below the highest AMA peak in the up move.
                       - Note (p. 228): ER can also adapt channel-breakout lookback length or volatility-breakout ATR multiplier directly.

                    2. Sub-Type B — Wilder / LeBeau–Lucas Directional Movement & ADX Surge Triggers (pp. 213–216):
                       - Compute Wilder +DI, -DI, and ADX over N = 14–20 days (LeBeau & Lucas report N = 18 optimal, p. 214).
                       - Regime Rules (LeBeau & Lucas, p. 215): (a) Rising ADX > 15 indicates active trend; (b) Jump magnitude matters more than absolute level (15 -> 20 beats 25 -> 27); (c) Falling ADX = weakening/range (oscillators ONLY work when ADX is falling, NEVER when rising!); (d) Note ADX lags spikes and can briefly turn down on V-reversals.
                       - Three Entry Triggers (pp. 215–216):
                         * Trigger 1 (Wilder Original): +DI crosses above -DI AND price penetrates prior day's High (LONG); -DI crosses above +DI AND price penetrates prior day's Low (SHORT).
                         * Trigger 2 (ADX 2-Day Surge): ADX_t - ADX_{t-2} > 4.0 points -> enter in direction of prevailing trend setup.
                         * Trigger 3 (ADX 10-Day Breakout): ADX_t = max(ADX_{t-9..t}) -> enter in direction of prevailing trend setup.
Timeframes it applies to:
                    Daily bars natively (futures, equities, interest rates, FX); adaptable to 65m / 1h intraday bars [Suggestion].
Inputs needed:      Daily OHLC bars, 10-day close changes, 20-day rolling standard deviation of 1-day AMA changes, 14–18 day Wilder +DI/-DI/ADX.
Parameters the author leaves open:
                    Choice of ER lookback (10 days default; author notes larger N allowed), directional trend-classifier paired with ADX Triggers 2 & 3, and exact threshold for ER-mapped channel/volatility breakout variants.
How the author says to confirm it:
                    For AMA, squaring SC_t plus applying the 20-day StdDev Filter_t provides built-in sideways-market suppression; pair with Tharp's statistical volatility/MAE/Dev stops (8B.17) rather than Kaufman's basic fixed-percent close stop (p. 251), and test Kaufman's ER >= 0.80 exhaustion profit-taking exit (8B.18).
Author's claimed result, if any:
                    Not specified quantitatively in Tharp (cited qualitatively from Perry Kaufman's Smarter Trading, 1995, and LeBeau & Lucas, 1992, as two of the very few entry methods that can beat random entry in trending regimes; author's claim, unverified).
How it could be measured:
                    On SPY/ES/QQQ daily & 65m bars (2016–19 design -> 2020–23 confirm), evaluate exact KAMA (`2/30/10`) with `k_pct = 1.00` (equities) vs `0.10` (ES futures) and `ADX(18)` `> 4`-pt 2-day surge, verifying LeBeau–Lucas multi-horizon reliability (`4B.42`) and net R-expectancy under `8B.17–8B.18` exits.
Conflicts:          Explicitly addresses Round 1's whipsaw losses in simple moving-average and Donchian systems by freezing `AMA` (`SC^2 -> 0.0042` when `ER -> 0`) during the ~80%–85% sideways periods (p. 217). Also reconciles Round 1's failed oscillator signals via LeBeau–Lucas Rule 4 (`p. 215`): oscillators MUST be gated by falling ADX (`ADX_t < ADX_{t-1}`).
```

### Method 4B.42 — Tharp Velocity & Deceleration-to-Acceleration Retracement Entry, Tharp–Basso Coin-Flip Random-Entry Baseline & LeBeau–Lucas Multi-Horizon Entry Reliability Test

```
Layer:              4 (Setups — 4B.42; cross-ref Round 2 Method 5B.20 Davey Monkey Benchmark & 8B.17–8B.18 volatility/high-R exits)
Method name:        Tharp Velocity & Deceleration-to-Acceleration Retracement Entry, Tharp–Basso Coin-Flip Random-Entry Baseline & LeBeau–Lucas Multi-Horizon Entry Reliability Test
Source:             Van K. Tharp, Trade Your Way to Financial Freedom (McGraw-Hill, 1998), Ch. 4 (Step 6 Entry Testing, pp. 70–71) & Ch. 8 (Trying to Beat Random Entry, pp. 200–202; Designing Your Own Entry Signal — Velocity & Acceleration, pp. 220–224, Table 8-2, Fig. 8-4).
What it claims to identify or do:
                    Defines a physics-derived second-derivative price-acceleration trigger to catch trend resumption right as a post-breakout pullback transitions from deceleration back to acceleration (minimizing initial stop 1R), paired with two foundational null-hypothesis benchmarks: the Tharp–Basso Coin-Flip Random Entry System and the LeBeau–Lucas Multi-Horizon Entry Reliability Test.
Exact rule:
                    1. Sub-Type A — Physics-of-Motion Velocity & Deceleration-to-Acceleration Entry (pp. 220–224, Table 8-2):
                       - Velocity (1st derivative — "speed", mistakenly called "momentum" by technicians, p. 221):
                           V_t(N) = (Close_t - Close_{t-N}) / N      (Table 8-2 uses N = 20 days; text also mentions N = 10).
                       - Acceleration / Deceleration (2nd derivative — rate of change of velocity, p. 222):
                           A_t(K) = (V_t(N) - V_{t-K}(N)) / K        (Table 8-2 tests K = 5 and K = 10 days; prose p. 222 also notes 3–5d).
                       - Two Trigger Templates:
                         * Zero-Cross Acceleration Trigger (p. 221): V_t crosses zero and begins accelerating in the new direction.
                         * Retracement Deceleration-to-Acceleration Trigger (p. 224): After an initial trend/breakout (V_t > 0 for uptrend), wait for a pullback causing deceleration (A_t < 0), then enter LONG on the bar when A_t flips back > 0 (vice versa for SHORT: V_t < 0, A_t > 0 pullback -> enter on A_t < 0), placing a tight stop at the pullback extreme for high-R-multiple payoff.
                       - Note: Tharp explicitly labels Sub-Type A an UNTESTED conceptual template ("not tested... would require extensive testing", pp. 220, 224).

                    2. Sub-Type B — Tharp–Basso Coin-Flip Random-Entry Benchmark (pp. 200–201):
                       - Purpose: Prove empirically that exits + position sizing alone can generate consistent profits even with zero entry edge, establishing a strict null baseline every real Layer 4 entry must beat!
                       - Exact Rule (10-market futures test, always in market):
                         * At flat state, flip a fair 50/50 coin -> enter LONG or SHORT immediately.
                         * Volatility measure: Vol_t = EMA(TrueRange, 10)_t.
                         * Trailing Stop (both initial 1R stop and profit exit): 3.0 * Vol_t trailed daily from Close_t, moving ONLY in the trade's favor (tightens when price advances OR when Vol_t shrinks!).
                         * Position Sizing: 1% Percent Risk Model (5B.24).
                         * Immediately flip coin again upon stop-out to re-enter.

                    3. Sub-Type C — LeBeau–Lucas Isolated Multi-Horizon Entry Reliability Test (pp. 70–71, 201):
                       - Test ANY candidate Layer 4 entry COMPLETELY ISOLATED from stops, profit targets, and transaction costs!
                       - Measure Win% (reliability = % of entries profitable at exit) strictly at fixed forward horizons: 1 hour, End-of-Day, and 1, 2, 5, 10, 15, and 20 trading days.
                       - PASS Rule (p. 71): Random entry yields ~50% (45%–55%); a genuine reliability-based entry MUST achieve >= 55% win rate (especially at 1–5 days) BEFORE stops/costs (since adding stops & costs drops Win% by ~5%–12%, pp. 73, 236), OR explicitly qualify under Step 9 as a low-win-rate / high-R tail-capture entry (10R+ payoff).
Timeframes it applies to:
                    Daily bars natively (Table 8-2 Corn study & 10-market random-entry study); LeBeau–Lucas reliability test applies from 1-hour to 20-day horizons across all asset classes.
Inputs needed:      Daily OHLC bars, N-day close difference, K-day velocity change, 10-day EMA of TrueRange (for Coin-Flip baseline), forward close returns at 1h/EOD/1d/2d/5d/10d/15d/20d.
Parameters the author leaves open:
                    Exact (N, K) lookback choices for Velocity/Acceleration (Table 8-2 illustrates N=20, K=5/10), exact tight stop placement on Sub-Type A retracement, and exact 10 futures symbols used in the Tharp–Basso replication ("not specified").
How the author says to confirm it:
                    Run Sub-Type C isolated reliability test across multiple horizons AND compare full-system expectancy against the Sub-Type B Coin-Flip Random-Entry baseline (paired with Davey's matched 8,000-run Monkey Test 5B.20).
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - Tharp–Basso Coin-Flip Random-Entry System (10 futures markets, $100 RT slippage/comm in Basso's 4-market test, pp. 200–201): Profitable on 80% of runs at fixed 1 contract and 100% of runs with 1% Percent-Risk position sizing, despite a 38% win rate (note: 100% pass occurred on multi-commodity trending 1980s–90s data!).
                    - Table 8-2 Corn Case Study (p. 222–223): Positive 20d velocity started Feb 24 — 7 trading days BEFORE the March 6 20d/40d channel breakout.
                    - LeBeau–Lucas Empirical Warning (p. 201, Note 13 p. 232): Virtually ALL standard oscillators and moving-average crossover combinations failed to beat 50% random entry over 5–20 days!
How it could be measured:
                    (1) Run LeBeau–Lucas fixed-horizon (1h, EOD, 1d, 2d, 5d, 10d, 20d) zero-stop/zero-cost reliability audit on every Round 2 SPY setup (must exceed 55% or demonstrate >= 3R–10R right-tail skew). (2) Run Tharp–Basso's Coin-Flip + 3*EMA(ATR,10) baseline on SPY/ES 2016–2023 to check whether single-index SPY even permits random-entry trend profits (likely NO in mean-reverting SPY, contrasting multi-commodity futures!). (3) Test Sub-Type A Velocity(20)/Acceleration(5) pullback-reacceleration trigger on SPY/QQQ daily bars.
Conflicts:          Provides the theoretical origin for Davey's Monkey Benchmark (5B.20) AND directly explains Round 1's massive failure rate across MA crossovers and oscillators (LeBeau–Lucas found none beat random entry!). Important SPY caveat: Tharp–Basso's 100%-profitable Coin-Flip system relied on 10 trending commodities in 1981–1991; on mean-reverting single-instrument SPY (2016–2023), a coin-flip 3*ATR trend stop will likely lose after costs — making SPY entry selection far more critical than in diversified CTA futures.
```


---

## PART IX — HARMONIC FIBONACCI, WOLFE WAVE, SHARP-V / DIVING-BOARD PATTERNS, REVISED `<= 10%` BUSTED PATTERNS & 30-YEAR DECAY AUDIT (THOMAS N. BULKOWSKI, *ENCYCLOPEDIA OF CHART PATTERNS*, 3RD ED., 2021)

> **Source Audit Note:** Extracted from Thomas N. Bulkowski, *Encyclopedia of Chart Patterns*, 3rd Ed. (John Wiley & Sons, 2021; complete 76-chapter EPUB, `150,000` samples across `1,396` NYSE/NASDAQ stocks from July 1991 into 2020 — `3.9×` the 2nd edition's `38,500` samples, adding `23` new chart patterns, `Table x.7` empirical stop-hit rates, `Table x.8` decade-by-decade `1990s/2000s/2010s` decay tables, and `Table x.9` Single/Double/Triple+ busted-pattern statistics). Deduplicated strictly against 2nd-edition methods `4B.31–4B.36`, `5B.19`, and `8B.14` (event patterns such as Dead-Cat Bounce & Earnings remain covered from the 2nd ed. in `4B.36`). All performance numbers are tagged `author's claim, unverified` and remain subject to Bulkowski's zero-cost perfect-trade `20%` Ultimate High/Low caveat (`BOOKS2_INDEX.md` Audit #22); **3 newly verified 3rd-edition errata/methodology shifts** are logged in `BOOKS2_INDEX.md` (`#37–#39`).

### Method 4B.43 — Bulkowski 3rd-Ed Harmonic Fibonacci Reversal Suite (`AB=CD`, `Bat`, `Butterfly`, `Crab`, `Gartley` — Bullish & Bearish)

```
Layer:              4 (Setups — 4B.43; cross-ref Round 2 Method 4B.12 Grimes ABCD pullback & 4B.33 Bulkowski double tops/bottoms)
Method name:        Bulkowski 3rd-Ed Harmonic Fibonacci Reversal Suite (AB=CD, Bat, Butterfly, Crab, Gartley — Bullish & Bearish)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns, 3rd Ed. (Wiley, 2021), Ch. 2–3 (AB=CD, Bearish/Bullish), Ch. 4–5 (Bat, Bearish/Bullish), Ch. 16–17 (Butterfly, Bearish/Bullish), Ch. 19–20 (Crab, Bearish/Bullish), Ch. 37–38 (Gartley, Bearish/Bullish), & Statistics Summary (b01.xhtml).
What it claims to identify or do:
                    Predicts the exact price turning point D of 4-turn (ABCD) and 5-turn (XABCD) swing structures in advance using strict Fibonacci retracement and extension ratios, allowing swing traders to anticipate reversals at point D and set empirical profit targets at prior pivot turns (X, A, B, C).
Exact rule:
                    Bar-Range Fibonacci Tolerance Law (Ch. 5, 19, 38): Because exact tick-level Fibonacci matches are too rare, Bulkowski accepts a candidate minor pivot (e.g., B or D) as valid whenever the bar's [Low, High] price range spans the target Fibonacci ratio (e.g., compute ratio at bar High and bar Low; accept if target Fibonacci number lies inside [ratio_low, ratio_high]). Maximum pattern duration capped at 6 months; no intermediate peak/valley may exceed the endpoints of legs AB, BC, or CD.

                    1. Bearish / Bullish AB=CD (Ch. 2–3, 4 turns A-B-C-D):
                       - Retrace BC/BA (bear) or CB/AB (bull) in {0.382, 0.500, 0.618, 0.707, 0.786, 0.886}.
                       - Extension DC/BC (bear) or CD/CB (bull) in {1.13, 1.27, 1.41, 1.618, 2.00, 2.24, 2.618, 3.14}.
                       - CRITICAL EMPIRICAL WARNING (Tables 2.3 & 3.3): Price reaches/exceeds D 95%–100% of the time, BUT reverses at D ONLY 32%–38% of the time (bull/bear)! Therefore AB=CD is a C->D continuation projection tool, NOT a reliable blind reversal fade at D!
                    2. Bearish / Bullish Bat (Ch. 4–5, 5 turns X-A-B-C-D):
                       - B retrace of XA in {0.382, 0.500}; C retrace of AB in {0.382, 0.500, 0.618, 0.707, 0.786, 0.886}; CD/BC extension in {1.618, 2.00, 2.24, 2.618}; D retrace of XA = 0.886.
                    3. Bearish / Bullish Butterfly (Ch. 16–17, 5 turns X-A-B-C-D):
                       - B retrace of XA = 0.786; C retrace of AB in {0.382, 0.500, 0.618, 0.707, 0.786, 0.886}; CD/BC extension in {1.618, 2.00, 2.24}; D extension of XA = 1.27.
                    4. Bearish / Bullish Crab (Ch. 19–20, 5 turns X-A-B-C-D):
                       - B retrace of XA in {0.382, 0.500, 0.618}; C retrace of AB in {0.382, 0.500, 0.618, 0.707, 0.786, 0.886}; CD/BC extension in {2.618, 3.14, 3.618}; D extension of XA = 1.618.
                    5. Bearish / Bullish Gartley (Ch. 37–38, 5 turns X-A-B-C-D):
                       - B retrace of XA = 0.618; C retrace of AB in {0.382, 0.500, 0.618, 0.707, 0.786, 0.886}; CD/BC extension in {1.13, 1.27, 1.41, 1.618}; D retrace of XA = 0.786.
                       - Bearish Gartley Post-D Stop-Run Trap (Ch. 37, 100-stock audit): 27% of bearish Gartleys dip briefly after D and then spike back ABOVE D before rolling over -> banning tight 1-cent stops immediately above D!
                    6. Entry & Target Protocol (Tables 4.3, 5.3, 16.3, 17.3, 19.3, 20.3, 37.3, 38.3):
                       - Pre-calculate D from X, A, B, C; wait for price to turn at D (do not blind-fade AB=CD!).
                       - Primary realistic swing target = pivot B (hit rate 76%–99% across Bat, Butterfly, Gartley; 30%–51% for stretched Crab where X is hit 55%–68%); secondary target = C (31%–64%) or A (14%–58%).
Timeframes it applies to:
                    Daily swing bars natively (up to 6-month max duration); adaptable to 1h / 4h swing bars [Suggestion].
Inputs needed:      Daily OHLC bars, minor-high / minor-low pivot detector (>= 5-bar separation per Glossary), Fibonacci ratio matcher on bar [Low, High].
Parameters the author leaves open:
                    Exact minor-pivot confirmation lag (Glossary defines minor high/low as "usually separated by at least 5 price bars"), exact entry trigger bar after D turns (next-day open vs close reversal bar), and exact stop distance beyond D/X.
How the author says to confirm it:
                    Verify automated Patternz/script detection strictly causally (waiting for minor-pivot confirmation at D — note Bulkowski's 84%–92% "turn at D" rate is conditioned on a completed pattern where D exists as a minor pivot!) and measure realistic post-confirmation net return to pivot B/C targets against random swing entries.
Author's claimed result, if any:
                    All stats author's claim, unverified (special post-D Ultimate High/Low measure, 1991–2020):
                    - Bullish Bat (n=259 bull): #1 Fib avg rise +44.3%, 10.2% fail, turns at D 91%, hits B 86%, C 64%, A 58%.
                    - Bullish Crab (n=553 bull / 184 bear): #1 fewest Fib failures 7.1% bull / 2.6% bear, avg rise +39.1% / +32.7%, turns at D 92%/84%, hits X 65%/55%.
                    - Bullish Butterfly (n=709 bull / 173 bear): +39.5% / +27.8%, 11.4% / 2.6% fail, turns at D 91%/88%, hits B 79%/69%.
                    - Bullish Gartley (n=1,918 bull / 394 bear): +36.3% / +29.2%, 13.5% / 5.9% fail, turns at D 90%/86%, hits B 98%/98%!
                    - Bearish Bat/Crab/Butterfly/Gartley: -13.0% to -14.3% bull / -20.2% to -23.3% bear; fail 17.7%–27.3% bull / 4.5%–8.9% bear; Bearish Gartley hits B 99%/98%.
                    - AB=CD (n=2,649 bear / 1,741 bull): reaches D 95%–100%, turns at D ONLY 32%–38%!
How it could be measured:
                    On SPY/QQQ/IWM + S&P 500 constituents (2016–19 design -> 2020–23 confirm), implement a STRICTLY CAUSAL XABCD scanner (using ONLY bars <= t to project D, NO hindsight pivot conditioning!) to measure: (a) unconditional reversal probability when price first touches the projected D zone (testing whether the 84%–92% turn rate survives once hindsight D-selection bias is removed!), and (b) net R-expectancy targeting pivot B.
Conflicts:          CRITICAL CAUSAL AUDIT WARNING: Bulkowski's 84%–92% "turn at D" rates for XABCD harmonics contrast sharply with AB=CD's 32%–38% because his XABCD scanner requires a minor-pivot turn at D to catalog the pattern in the first place (look-ahead conditioning on D being a pivot!), whereas AB=CD checked unconditionally after C! On SPY daily/intraday data, harmonic D-zones MUST be tested strictly prospectively from X-A-B-C (entering only on post-touch reversal confirmation) so hindsight pivot selection never inflates win rates.
```

### Method 4B.44 — Bulkowski 3rd-Ed Converging-Channel Wolfe Wave, Sharp-V / Extended-V, Big M/W, Diving Board & Cloudbank Suite (Plus Flat-Top Double Bottom Veto)

```
Layer:              4 (Setups — 4B.44; cross-ref Round 2 Method 4B.33 Bulkowski double bottoms/tops & 4B.34 boundary convergence)
Method name:        Bulkowski 3rd-Ed Converging-Channel Wolfe Wave, Sharp-V / Extended-V, Big M/W, Diving Board & Cloudbank Suite (Plus Flat-Top Double Bottom Veto)
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns, 3rd Ed. (Wiley, 2021), Ch. 1 (Pothole & Flat-Top Veto, Figs. 1.5–1.6), Ch. 6–7 (Big M / Big W), Ch. 18 (Cloudbanks), Ch. 25 (Diving Board), Ch. 53–54 (Roof / Inverted Roof), Ch. 62 (Three Peaks & Domed House), Ch. 69–72 (V-Bottoms/Tops & Extended), Ch. 75–76 (Wolfe Wave, Bearish/Bullish), & Statistics Summary.
What it claims to identify or do:
                    Expands Bulkowski's chart-pattern universe with exact geometric rules for converging 5-point Wolfe Waves (with explicit time/price arrival target ETA/EPA), sharp-plunge/sharp-rally V and Extended-V patterns, tall-sided Big M / Big W reversals, weekly Diving Boards, and multi-year bear-market Cloudbanks, while explicitly flagging weak standalone setups (Roof, Inverted Roof, unquantified Three Peaks & Domed House) and a key flat-top bullish-pattern trap.
Exact rule:
                    1. Converging-Channel Wolfe Wave (Ch. 75–76, 5 alternating minor pivots 1–2–3–4–5):
                       - Bullish Wolfe Wave (Ch. 76): Point 1 = minor low; Point 2 = minor high; Point 3 = minor low BELOW Point 1; Point 4 = minor high BELOW Point 2 (so lines 1–3 and 2–4 MUST converge into a future apex = ETA); Point 5 = minor low after Point 4 (need not touch line 1–3); no higher peak/lower valley between turns 1..5. Enter LONG after Point 5 turns; Target = EPA line (ray extending through Points 1 and 4).
                       - Bearish Wolfe Wave (Ch. 75): Exact mirror (Point 1 = minor high, Point 2 = minor low, Point 3 > Point 1, Point 4 > Point 2, converging apex = ETA, exit at EPA line 1–4).
                    2. Sharp V-Bottom / V-Top & Extended V-Bottom / V-Top (Ch. 69–72):
                       - V-Bottom (Ch. 69): Steep plunge >= 15% (avg 30%), duration 3w–3m; VALID CONFIRMATION ONLY when price retraces >= 38.2% of the left-side drop! Target = left-side top (hit 52% bull / 42% bear; 0.5x hit 85%/85%; 2/3 hit 70%/69%).
                       - V-Top (Ch. 71): Steep rise >= 15%, duration 14d–3m; confirmed when price retraces >= 38.2% downward. Target = left bottom (hit 37% bull / 55% bear; 0.5x hit 82%/91%).
                       - Extended V-Bottom (Ch. 70) / Extended V-Top (Ch. 72): Steep >= 15% drop (or >= 10% rise) followed by partial retrace and a sideways-to-countertrend pause ("extension", median 14 days) that does NOT form a second bottom/top; enter on close breaking past the right-side V pivot / extension boundary (0.5x hit 92%–98%!).
                    3. Big M & Big W (Ch. 6–7):
                       - Twin tops/bottoms near same price (Big W median bottom diff $0.14; Big M median width ~1m) preceded by an unusually tall, steep straight-line launch leg (>= 1.0x pattern height beyond pattern). Confirm strictly on close below center valley (Big M) or above center peak (Big W). Return to launch price: 70% bull / 51% bear (Big W); 52% bull / 59% bear (Big M).
                    4. Weekly Diving Board & Pothole vs Flat-Top Bullish Veto (Ch. 1 Figs. 1.5–1.6, Ch. 25):
                       - Diving Board (Ch. 25, weekly scale): Long flat base ("board", avg > 5.5 months) followed by a sharp plunge (total avg 7m); enter LONG on weekly close above board high (veto if a second, lower plunge occurs!).
                       - Pothole Setup (Ch. 1 Fig. 1.6): Long downtrend -> flat base -> brief bear-trap double-bottom dip below base -> breakout long.
                       - FLAT-TOP BULLISH VETO (Ch. 1 Fig. 1.5): Strong multi-month uptrend -> long horizontal top -> bullish double/triple/H&S bottom forming just below the horizontal top -> AVOID LONG (high probability of upward-breakout bust and collapse!).
                    5. Monthly Cloudbanks (Ch. 18, bear-market bottom-fishing) & Low-Value / Unquantified Controls:
                       - Cloudbank: Multi-year horizontal resistance base (avg 2.8 yrs) followed by >= 40% plunge (avg 68%; 69% bottom in bear markets). Entry: monthly close above 4-month SMA (while still >= 40% below cloud base); Exit: base of cloudbank (86% recovery rate).
                       - Roof / Inverted Roof (Ch. 53–54): Weak standalone (34% / -14% to -15%, 22%–26% fail); trade ONLY as Single-Busted Inverted Roof downward breakouts (+61% bull avg rise, Table 54.9).
                       - Three Peaks & Domed House (Ch. 62, Lindsay 1971): 28-point ~2-year macro template; Bulkowski explicitly notes backward-only search with ZERO forward statistics -> treat as non-computable / do NOT deploy.
Timeframes it applies to:
                    Daily swing bars (Wolfe Wave 12–17d to EPA, V/Extended-V 2w–3m, Big M/W 1–9m, Roof); Weekly bars (Diving Board, Pothole, Flat-Top Veto); Monthly bars (Cloudbanks).
Inputs needed:      Daily/weekly/monthly OHLC bars, minor-pivot detector, converging trendline intersection solver (Wolfe Wave ETA/EPA), 4-month SMA (Cloudbanks).
Parameters the author leaves open:
                    Exact minor-pivot window for Wolfe Wave turns 1–5; exact "flat base" horizontal tolerance for Diving Board/Pothole/Cloudbanks; exact plunge minimum for Diving Board ("didn't set a minimum depth").
How the author says to confirm it:
                    Require strict confirmation closes (38.2% retrace on V-patterns, extension breakout on Extended-V, center-pivot close on Big M/W, board-high close on Diving Board) and monitor Wolfe Wave EPA/stop-out hit rates strictly out-of-sample.
Author's claimed result, if any:
                    All stats author's claim, unverified (1991–2020, 20% Ultimate High/Low):
                    - Bullish Wolfe Wave (n=5,084 bull / 1,167 bear): #1 fewest bear-market failures (5.2% UH / 2% EPA), avg rise +35% bull / +32% bear (+13% / +20% to EPA in 17d/12d), hits EPA 47%/38% (hits BOTH ETA±2d & EPA only 24%), stopped out 45%/43%. Bearish Wolfe Wave (n=5,937 / 1,140): weak (-12% / -19%, 30% bull fail, 56% stopped out).
                    - Extended V-Top (n=1,217 / 334): #1 bear-down (-25.7%, 5.1% fail) and #2 bull-down (-18.4%, 15.0% fail); Extended V-Bottom (n=288 / 135): +39.5% / +33.4% (#3 bear-up, 7.4% fail).
                    - Big W (n=2,172 / 514): +46.1% / +29.6%, 9.3% fail; Big M (n=2,090 / 569): -16.6% / -22.3%, 14.3% / 8.1% fail (Single-Busted Big M: +55%!).
                    - Diving Board (weekly, n=760): #1 weekly pattern (+73.0%, 4.0% fail, 455d to UH, 62% hit full height).
                    - Cloudbanks (monthly, n=439): 86% recover to cloud base (median +178%, 1.1 yr median time).
How it could be measured:
                    On SPY/QQQ/IWM + S&P 500 daily bars (2016–19 design -> 2020–23 confirm): (1) Test causal Bullish Wolfe Wave (12–17d EPA horizon — shortest swing horizon in the entire book!) and Extended V-Top/Bottom (`>= 10–15%` scaled to `>= 2–3×` 20d vol on SPY [Suggestion] since SPY rarely drops 15% in 2w outside crashes); (2) Test Ch. 1 Flat-Top Bullish Veto as a filter blocking bullish breakouts after extended rallies + horizontal tops.
Conflicts:          SPY Index-Volatility Scaling Warning: Raw 15% single-stock V-plunge thresholds (Ch. 69–72) and 40% Cloudbank drops (Ch. 18) occur on SPY only during rare crises (2020 COVID, 2022 bear); for SPY/ES, Wolfe Wave geometry (scale-free!) and volatility-normalized Extended-V / Big M & W / Flat-Top Veto are directly portable, while Cloudbanks & Diving Boards belong primarily to individual stocks/sector ETFs. Also note Wolfe Wave's 45%–56% stop-out rate (Tables 75.5/76.5) confirms it is a moderate-win-rate asymmetric swing trade, NOT a high-precision timing oracle (only 24%–36% hit ETA±2d & EPA together!).
```

### Method 4B.45 — Bulkowski 3rd-Ed Revised `<= 10%` Single/Double/Triple+ Busted Pattern Engine & 30-Year (`1990s -> 2010s`) Chart-Pattern Decay Audit

```
Layer:              4 (Setups — 4B.45; updates Round 2 Method 4B.35 Busted Patterns & 4B.32 High & Tight Flags with 2021 3rd-Ed 150,000-sample data)
Method name:        Bulkowski 3rd-Ed Revised <= 10% Single/Double/Triple+ Busted Pattern Engine & 30-Year (1990s -> 2010s) Chart-Pattern Decay Audit
Source:             Thomas N. Bulkowski, Encyclopedia of Chart Patterns, 3rd Ed. (Wiley, 2021), Ch. 1 (Table 1.9 Single Busted Patterns vs Proxy), Ch. 35 (Flags, High and Tight, Table 35.8), Glossary (Busted Pattern, Fig. G1), & Table x.8 / Table x.9 across all 75 chapters (150,000 samples, 1991–2020).
What it claims to identify or do:
                    Revises Bulkowski's busted-pattern definition from 5% (2nd ed.) to <= 10% with explicit Single/Double/Triple+ bust risk stratification, proving across 150,000 samples that single-busted downward breakouts in bull markets dramatically outperform non-busted patterns — while simultaneously exposing a major 30-year structural decay in classical chart patterns from the 1990s to the 2010s.
Exact rule:
                    1. Revised 3rd-Ed Busted Pattern Definition & Multi-Bust Taxonomy (Glossary, Fig. G1):
                       - Step 1 (Initial Breakout): Valid confirmed pattern breaks out UP or DOWN at bar t_0.
                       - Step 2 (Failure / Stall Condition — CHANGED from <= 5% in 2nd ed. to <= 10% in 3rd ed.!): Price moves <= 10% in the initial breakout direction before reversing.
                       - Step 3 (Bust Trigger): Price reverses back across the entire formation and CLOSES beyond the OPPOSITE boundary of the chart pattern -> enter counter-breakout trade (LONG on busted downward breakout; SHORT on busted upward breakout).
                       - Step 4 (Single vs Double vs Triple+ Bust Classification):
                         * Single Bust: Post-bust move exceeds > 10% in the new (opposite) direction.
                         * Double Bust: Post-bust move stalls <= 10% and reverses BACK across the original breakout side (> 10%).
                         * Triple+ Bust: Three or more consecutive <= 10% failed reversals across both boundaries (choppy whip-saw).
                    2. Regime-Aligned Single-Bust Priority Rule (Table 1.9, 150,000 samples):
                       - HIGHEST EDGE — Busted DOWNWARD Breakouts in BULL Markets (go LONG): Single busts beat non-busted proxies in 94% of pattern contests (+53% vs +41% avg rise), AND 70% of all busts stay Single Busts (only 30% whipsaw into Double/Triple+!). Example: Single-Busted Big M = +55% (67% single bust, Table 6.9); Single-Busted V-Top = +48% (84% single bust, Table 71.9); Single-Busted Inverted Roof = +61% (68% single bust, Table 54.9).
                       - SECOND — Busted UPWARD Breakouts in BEAR Markets (go SHORT): Single busts beat proxies in 75% of contests (-24% vs -22%), with 76% Single-Bust occurrence.
                       - CAUTION — Busted UPWARD Breakouts in BULL Markets (counter-trend SHORT): Beat proxies in 97% of contests (-22% vs -15%), BUT Single-Bust occurrence drops to ONLY 53% (47% double/triple+ bust whip-saw risk from shorting into a bull market!).
                    3. 30-Year Structural Decay Gate (Cross-Chapter Aggregation of Table x.8, Bull Markets, 1990s -> 2000s -> 2010s):
                       - Across all 42 UP-breakout pattern types with Table x.8: Mean 5% failure rate rose +58% relatively from 11.4% (1990s) -> 11.8% (2000s) -> 18.0% (2010s, median 19.0%), while mean rise declined from +49.5% (2000s) -> +40.5% (2010s).
                       - Across all 38 DOWN-breakout pattern types: Mean 5% failure rate jumped from 17.5% (1990s) -> 26.3% (2000s) -> 26.2% (2010s).
                       - Extreme Decay Case — High & Tight Flags (Ch. 35, Table 35.8): 2nd edition (2005) claimed 0% failure / +69% rise; 3rd edition (n=1,028 bull) reveals 15.1% overall failure (+38.6% rise) and 21% failure / +33% rise in the 2010s!
                       - Operational Rule: Do NOT rely on pre-2005 textbook win/failure rates; prioritize patterns whose 2010s failure rate remained low (e.g., Big W 11%, Diving Board 6%, Bullish Wolfe Wave 16% flat across decades) AND exploit the rising 2010s failure rate directly by trading Busted Patterns!
Timeframes it applies to:
                    Daily swing bars natively (with 3-decade regime tracking); adaptable to 1h / 4h swing bars with volatility-scaled bust threshold [Suggestion].
Inputs needed:      Daily OHLC bars, confirmed pattern boundary levels (top/bottom), 10% excursion tracker (or ATR-scaled bust threshold on low-vol indices like SPY [Suggestion]), market-regime classifier (bull vs bear).
Parameters the author leaves open:
                    Whether to use fixed 10% bust cap on low-volatility equity indices like SPY (where 10% is a major correction; a 1.5–2.5% or 1.5–2.0× ATR(20) bust cap is the index-scaled analogue [Suggestion]); exact maximum elapsed days between initial breakout and bust close.
How the author says to confirm it:
                    Verify counter-breakout edge by comparing Single-Busted + All-Busted (including Double/Triple+ whipsaw losses!) net expectancy directly against Non-Busted Proxy patterns across 2016–2019 design and 2020–2023 confirm periods.
Author's claimed result, if any:
                    All stats author's claim, unverified (Table 1.9, 150,000 samples, 1991–2020):
                    - Bull Down-Breakout Single Bust (go LONG): wins 94% of contests, +53% vs +41% proxy (70% single-bust rate).
                    - Bear Down-Breakout Single Bust (go LONG): wins 79% of contests, +40% vs +28% proxy (63% single-bust rate).
                    - Bull Up-Breakout Single Bust (go SHORT): wins 97% of contests, -22% vs -15% proxy (53% single-bust rate -> high double-bust risk).
                    - Bear Up-Breakout Single Bust (go SHORT): wins 75% of contests, -24% vs -22% proxy (76% single-bust rate).
How it could be measured:
                    On SPY/QQQ/IWM daily bars (2016–19 design -> 2020–23 confirm): (1) Re-test ALL failed downward breakouts of Double Tops, Big Ms, Rectangles, Triangles, and V-Tops in bull regimes (`SPY > SMA_200`) using BOTH All-Busted net returns (no hindsight Single-Bust conditioning!) and volatility-scaled bust caps (`<= 2%–5%` on SPY vs `<= 10%` on stocks); (2) Verify whether 2016–2023 SPY shows the exact same rising raw-breakout failure rate seen in Bulkowski's 2010s decade tables.
Conflicts:          CRITICAL LOOK-AHEAD WARNING on "Single Busted" Performance: Knowing *in advance* that a bust will be a Single Bust (not Double/Triple+) is impossible at entry! Notice Table 6.9 (Big M): Single-Busted = +55%, whereas ALL Busted Patterns = +38% (still strong, vs +46% non-busted Big W), and Table 54.9 (Inverted Roof): Single-Busted = +61% vs All Busted = +44% (still beats +34% non-busted!). Therefore, ALWAYS backtest and size using the **All Busted Patterns** expectancy (which includes Double/Triple+ whipsaw costs), NEVER the hindsight-conditioned Single-Bust average!
```


---

## PART X — CONTINUOUS VOLATILITY-STANDARDIZED FORECASTS (`EWMAC` & `CARRY`) & BINARY-TO-CONTINUOUS CONVERSION (ROBERT CARVER, *SYSTEMATIC TRADING*, 2015)

> **Source Audit Note:** Extracted from Robert Carver, *Systematic Trading: A Unique New Method for Designing Trading and Investing Systems* (Harriman House, 2015; complete 15-chapter EPUB + Appendices A–D read in full). All author return/Sharpe/turnover numbers are tagged `author's claim, unverified`; **5 verified equation/table/text errata** — critically including **Appendix B's inverted futures Carry sign (`Current - Nearer` / `Next - Current`)** vs Chapter 7's worked Eurodollar & Crude Oil examples, plus the EWMA expansion index typo — are fixed inline and cataloged in `BOOKS2_INDEX.md` (`#40–#44`).

### Method 4B.46 — Carver Continuous Volatility-Standardized Forecast Rules: Multi-Speed `EWMAC` (`2:8` to `64:256`), Futures/Equity `Carry` (Sign Fixed) & Binary-to-Continuous Rule Conversion

```
Layer:              4 (Setups — 4B.46; cross-ref Layer 5 Method 5B.26–5B.28 Carver validation/blending/cost limits & Layer 8 Method 8B.21 Position Inertia)
Method name:        Carver Continuous Volatility-Standardized Forecast Rules: Multi-Speed EWMAC (2:8 to 64:256), Futures/Equity Carry (Sign Fixed) & Binary-to-Continuous Rule Conversion
Source:             Robert Carver, Systematic Trading (Harriman House, 2015), Ch. 7 (Forecasts: EWMAC, Carry & Adapting Rules, pp. 119–134), Ch. 15 (Table 43 Turnovers), Appendix B (Trading Rules, Table 49, pp. 291–301), Appendix C (Tables 56–57), & Appendix D (Rescaling Forecasts & 36d EWMA Volatility).
What it claims to identify or do:
                    Replaces lumpy binary buy/sell triggers with continuous, volatility-standardized forecasts scaled to E[|f|] = 10 and capped at [-20, +20] (proportional to expected Sharpe ratio), combining positive-skew multi-speed trend following (EWMAC) with negative-skew Carry (~85% of Carver's full multi-rule hedge-fund system performance) and giving a universal recipe to convert any discrete setup into a continuous forecast.
Exact rule:
                    Universal Forecast Contract (Ch. 7 & Appendix D): Every individual trading rule variation k outputs a continuous scalar forecast f_k(t) proportional to risk-adjusted expected return, rescaled so long-run E[|f_k|] = 10 (pooled across instruments WITHOUT inspecting PnL: ForecastScalar = 10 / mean(|raw_f_k|)), and hard-capped to [-20, +20] (or [0, +20] if shorting is prohibited). Never combine variations with forecast correlation > 0.95 (Ch. 3 & 7).

                    1. Multi-Speed EWMAC (Exponentially Weighted Moving Average Crossover, positive skew, Appendix B):
                       - Fixed 4:1 slow-to-fast span ratio across 6 geometrically spaced pairs (adjacent return corr ~0.90, Table 57):
                         (L_fast, L_slow) in {(2,8), (4,16), (8,32), (16,64), (32,128), (64,256)}.
                       - Decay parameter: alpha(L) = 2 / (L + 1); recursive EWMA: E_t = alpha * P_t + (1 - alpha) * E_{t-1} ([Erratum Fix, App. B]: printed infinite expansion duplicates P_{t-1}; use recursive form!).
                       - Volatility standardization: sigma_price(t) = P_t * sigma_pct(t), where sigma_pct(t) is 36-day EWMA daily return std dev (alpha_vol = 2/37 = 0.054, equivalent to 25-day SMA, Appendix D) computed on Panama back-adjusted futures / split-adjusted prices.
                       - Raw crossover & scaled forecast:
                           raw_EWMAC(t) = (E_fast(t) - E_slow(t)) / sigma_price(t)
                           f_EWMAC(t)   = clip(ForecastScalar * raw_EWMAC(t), -20, +20)
                       - Exact Pooled Forecast Scalars (Table 49) & Raw Turnovers (Table 43, round trips/yr):
                         * EWMAC(2,8):    scalar = 10.6  | turnover = 54.0 RT/yr (max std cost 0.0024 SR)
                         * EWMAC(4,16):   scalar =  7.5  | turnover = 28.0 RT/yr (max std cost 0.0046 SR)
                         * EWMAC(8,32):   scalar =  5.3  | turnover = 16.0 RT/yr (max std cost 0.0081 SR)
                         * EWMAC(16,64):  scalar =  3.75 | turnover = 11.0 RT/yr (max std cost 0.0120 SR)
                         * EWMAC(32,128): scalar =  2.65 | turnover =  8.5 RT/yr (max std cost 0.0150 SR)
                         * EWMAC(64,256): scalar =  1.87 | turnover =  7.5 RT/yr (max std cost 0.0170 SR)
                       - Minimum Speed Diversity Rule (Ch. 15): Use at least 3 EWMAC speeds (e.g., 16/64, 32/128, 64/256 -> weights 21%/8%/21% with Carry 50%, Table 45) rather than overfitting a single lookback.

                    2. Universal Multi-Asset Carry Rule (negative skew, Koijen–Moskowitz–Pedersen–Vrugt spec, Ch. 7 & Appendix B):
                       - Annualized net expected price-point return assuming unchanged prices/curve:
                         * Equities / ETFs:   ER_ann = (DivYield_pct - FundingCost_pct) * P_t
                         * FX Cash:           ER_ann = (ForeignRate_pct - DomesticRate_pct) * P_t
                         * Futures [CRITICAL ERRATUM FIX, App. B vs Ch. 7]: Appendix B mistakenly prints (Current - Nearer) and (Next - Current), which INVERTS roll-down carry! Matching Ch. 7 Eurodollar (Mar 98.01 - Jun 97.94 = +0.07) & Crude Oil (nearer < current -> short) examples:
                             - Not trading nearest contract (preferred): ER_ann = (P_nearer - P_current) / Delta_T_years
                             - Trading nearest contract (approx):        ER_ann = (P_current - P_next)   / Delta_T_years
                           (where Delta_T_years = 0.25 for quarterly, 0.083 for monthly).
                       - Volatility-standardized forecast (256 business days -> annualize daily sigma_price by * 16):
                           raw_Carry(t) = ER_ann / (16 * sigma_price(t))
                           f_Carry(t)   = clip(30.0 * raw_Carry(t), -20, +20)
                       - Update frequency: Check/smooth weekly to suppress spurious roll noise (rule-of-thumb turnover ~10 RT/yr; max std cost 0.013 SR).

                    3. 5-Step Binary-to-Continuous Rule Conversion Recipe (Ch. 7):
                       - Strip discretionary conditionals -> replace binary sign (e.g., Open > Close_{t-1}) with continuous difference (Open - Close_{t-1}) -> divide by daily price volatility sigma_price -> recompute every bar (eliminating separate over-fitted exit rules!) -> rescale via ForecastScalar = 10 / mean(|raw_f|) & cap at [-20, +20].
Timeframes it applies to:
                    Daily bars natively (holding periods from ~4 business days for EWMAC 2:8 to ~2 months for EWMAC 64:256; weekly sampling for Carry); binary-to-continuous conversion applies to any swing or intraday bar frequency [Suggestion].
Inputs needed:      Daily adjusted OHLC/close series (Panama back-adjusted for futures), unadjusted front/second futures contract prices (or dividend yield & funding rate for SPY/ES), 36-day EWMA daily return volatility.
Parameters the author leaves open:
                    Subset of EWMAC speeds retained per instrument (determined strictly by the instrument's standardized cost vs Table 43 speed limits, NOT by backtest Sharpe!); exact weekly smoothing window for Carry.
How the author says to confirm it:
                    NEVER select variations by single-instrument Sharpe; pool across a diversified multi-asset book, verify turnover stays under the 0.13 SR/yr cost speed limit (5B.28), and run expanding-window OOS bootstrap (5B.26–5B.27).
Author's claimed result, if any:
                    All stats author's claim, unverified: Blending EWMAC (16/32/64) + Carry across 6 futures (Eurodollar, 5y T-Note, Euro Stoxx, V2TX, MXP/USD, Corn) achieved OOS bootstrapped after-cost SR = 0.53 (0.40 realistic after 0.75 haircut, Ch. 15); these 2 rules alone capture ~85% of Carver's full 8-rule/45-market hedge-fund system (35-yr OOS bootstrap SR ~1.0, Ch. 7 & 9).
How it could be measured:
                    (1) On SPY/MES + VIX futures (`VX1/VX2`) + `TLT`/`QQQ`/`GLD` (2016–19 design -> 2020–23 confirm): test EWMAC(16/32/64) + corrected-sign VIX/ES Carry directly as a continuous baseline and as a benchmark for Round 2 binary setups converted via Carver's 5-step continuous rescaling (`[-20, +20]`). (2) Directly applies to the standalone 4-coin Crypto Perp CTA (combining funding-rate Carry with multi-speed EWMAC!).
Conflicts:          Explicitly warns against standalone single-instrument SPY trend fitting (`Ch. 3`: single-instrument rule SR ~0.30 requires 37 years to pass a t-test!); Carver's EWMAC + Carry architecture shines across multi-asset futures (including VIX futures `VX`/`V2TX` carry, which directly overlaps Sinclair `4B.28` & Chan `4B.24`!) and provides the cleanest continuous forecast interface for combining passing Layer 4 setups (`4B.1`, `4B.2`, `4B.5`, `4B.22`, `4B.27`, etc.) on SPY/MES!
```


---

## PART XI — INFORMATION-DRIVEN SAMPLING, FRACTIONAL DIFFERENTIATION (`FFD`), STRUCTURAL BREAKS (`SADF`), ENTROPY & MICROSTRUCTURAL TOXICITY FEATURES (MARCOS M. LÓPEZ DE PRADO, *ADVANCES IN FINANCIAL MACHINE LEARNING*, 2018)

> **Source Audit Note:** Extracted from Marcos M. López de Prado, *Advances in Financial Machine Learning* (John Wiley & Sons, 1st Ed., 2018; complete 22-chapter EPUB text + visually inspected equation & code snippet `.jpg` images across Ch. 1–19). All author-reported backtest/simulation numbers (ES `d* = 0.35`, 87 futures ADF table, GUI round-size ratios, synthetic OU Sharpe ratios, HRP Monte Carlo variance) are tagged `author's claim, unverified`; **8 visually confirmed 1st-edition code/equation/table errata** are fixed inline and cataloged in `BOOKS2_INDEX.md` (`#45–#52`).

### Method 4B.47 — López de Prado Information-Driven Bars (`Dollar`, `VIB`/`DIB`, `VRB`/`DRB`), Symmetric `CUSUM` Event Filter & Fixed-Width Fractional Differentiation (`FFD`, Minimum `d*` Stationarity–Memory Frontier)

```
Layer:              4 (Setups — 4B.47; cross-ref Layer 5 Method 5B.29 Triple-Barrier/Meta-Labeling & 5B.30 Non-IID Sample Weights)
Method name:        López de Prado Information-Driven Bars (Dollar, VIB/DIB, VRB/DRB), Symmetric CUSUM Event Filter & Fixed-Width Fractional Differentiation (FFD, Minimum d* Stationarity-Memory Frontier)
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 2 (Sec. 2.3 Bars, Sec. 2.4 ETF Trick & Single-Future Roll, Sec. 2.5.2.1 Symmetric CUSUM Filter) & Ch. 5 (Fractionally Differentiated Features, Snippets 5.1–5.4, Fig. 5.5, Table 5.1).
What it claims to identify or do:
                    Replaces heteroscedastic chronological time bars with activity- and order-flow-synchronized bars whose returns are closer to IID Gaussian, samples setups strictly on statistically meaningful cumulative price-shift events via a Symmetric CUSUM filter (preventing over-sampling and false triggers), and applies Fixed-Width Window Fractional Differentiation (FFD) at the minimum order d* that passes the ADF stationarity test while preserving maximum long-range price memory.
Exact rule:
                    1. Standard Activity-Clock & Information-Driven Bars (Ch. 2.3):
                       - Ban fixed-time bars as primary ML inputs (they oversample quiet midday/overnight hours and undersample open/close bursts, inducing serial correlation and heteroscedasticity).
                       - Dollar Bars (Sec. 2.3.1.4): Emit a bar every time cumulative dollar value traded sum(p_t * v_t) hits a target threshold (optionally scaled dynamically to free-float market cap; robust to stock splits, buybacks, and large price level changes; far more stable bars/day than tick or volume bars).
                       - Tick Rule (Sec. 2.3.2.1): Assign trade aggressor sign b_t = sign(p_t - p_{t-1}) if p_t != p_{t-1}, else b_t = b_{t-1} (with b_0 = terminal b_T of prior bar).
                       - Volume/Dollar Imbalance Bars (VIB / DIB, Sec. 2.3.2.2): Track cumulative signed volume/dollars theta_T = sum_{t=1}^T (b_t * v_t). Emit bar at earliest T* where:
                           |theta_T| >= E_0[T] * |2 * v+ - E_0[v_t]|
                         where E_0[T] is EWMA of prior bar tick counts T and (2*v+ - E_0[v_t]) is EWMA of prior signed volumes (b_t * v_t).
                       - Volume/Dollar Runs Bars (VRB / DRB, Sec. 2.3.2.4): Track one-sided buy/sell runs without offsetting:
                           theta_T = max(sum_{t: b_t=1} v_t, sum_{t: b_t=-1} v_t)
                         Emit bar at earliest T* where theta_T >= E_0[T] * max(P[b_t=1]*E_0[v_t|b_t=1], (1 - P[b_t=1])*E_0[v_t|b_t=-1]).
                       - Multi-Product / Futures Roll Hygiene (Sec. 2.4): Transform rolled futures or dynamic spreads into a strictly positive $1 total-return series ("ETF trick") or subtract cumulative roll-gap series (strictly avoiding negative prices before log-returns / percentage denominators!).

                    2. Symmetric CUSUM Event Sampling Filter (Sec. 2.5.2.1):
                       - Track cumulative upward and downward deviations of price/log-price y_t relative to y_{t-1}:
                           S_t+ = max(0, S_{t-1}+ + y_t - E_{t-1}[y_t])
                           S_t- = min(0, S_{t-1}- + y_t - E_{t-1}[y_t])   (with S_0+ = S_0- = 0; simplest E_{t-1}[y_t] = y_{t-1})
                       - Trigger an event timestamp t in tEvents whenever S_t+ >= h (reset S_t+ = 0) OR S_t- <= -h (reset S_t- = 0), where threshold h is typically set to 1x–2x daily EWM return volatility (Ch. 3 Ex. 1 & Ch. 5 Ex. 6).
                       - Crucial advantage over Bollinger Bands: resets to zero upon trigger, preventing multiple redundant triggers while price hovers around a threshold!

                    3. Fixed-Width Window Fractional Differentiation (FFD, Ch. 5.4–5.6):
                       - Iterative fractional binomial weights (w_0 = 1):
                           w_k = -w_{k-1} * (d - k + 1) / k    for k = 1, 2, ...
                       - Reject expanding-window fracdiff (induces artificial negative drift as weights grow over time).
                       - Fixed-Width Cutoff (FFD): Truncate weights at the smallest l* where |w_k| < tau (default tau = 1e-5 in Snippet 5.3; note Snippet 5.4 uses tau = 0.01) so every bar uses the exact same constant window length width = l* ([Erratum #46 Fix]: Snippet 5.3 calls getWeights_FFD(d, thres), which is omitted from Ch. 5 — implement via iterative while abs(w[-1]) >= thres loop!).
                       - Minimum-d* Stationarity-Memory Protocol (Sec. 5.6–5.7):
                         * Apply FFD(d) on log-prices (or cumulative sums of features) across d in [0, 1].
                         * Select the MINIMUM d* whose Augmented Dickey-Fuller (ADF, maxlag=1, regression='c') statistic crosses the 95% critical threshold (p < 0.05, e.g., -2.8623).
                         * Use FFD(d*) instead of integer returns (d = 1) as the stationary predictive feature so long-range price-level memory is preserved!
Timeframes it applies to:
                    Tick/intraday streams (Dollar, VIB/DIB, VRB/DRB bars) and daily or dollar-bar series (Symmetric CUSUM & FFD).
Inputs needed:      Raw trade ticks (price, volume, timestamp) for activity/information bars, rolled ETF-trick price series for futures, rolling daily volatility threshold h for CUSUM, log-price series + ADF test (`statsmodels.tsa.stattools.adfuller`) for FFD(d*).
Parameters the author leaves open:
                    Target dollar bar size (e.g., calibrated to ~50 bars/day in Ch. 19 Ex. 3), EWMA spans for E_0[T] and imbalance/run expectations, CUSUM threshold h (1x–2x daily vol), FFD weight cutoff tau (1e-5 in Snippet 5.3 vs 0.01 in Snippet 5.4), and ADF lag/trend spec (`maxlag=1, regression='c'` in Snippet 5.4).
How the author says to confirm it:
                    Verify that Dollar/DIB bars reduce serial correlation, heteroscedasticity, and Jarque-Bera non-normality relative to time bars, and confirm via Snippet 5.4 that FFD(d*) achieves ADF p < 0.05 while retaining high correlation (> 0.90) with the original log-price series (unlike d = 1 returns).
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - E-mini S&P 500 daily log-prices (Fig. 5.5): Raw series ADF = -0.3387 (non-stationary); returns (d = 1) ADF = -46.9114 with correlation to raw log-price = ONLY 0.03 (memory wiped out); FFD at d* = 0.35 crosses 95% ADF critical value (-2.8623) while keeping correlation = 0.995!
                    - 87 Most Liquid Global Futures (Table 5.1): In ALL 87 contracts, stationarity is achieved with d* < 0.6 (integer d = 1 over-differentiates every single futures contract; some like OJ and Live Cattle need d* = 0).
How it could be measured:
                    On SPY/MES 2016–2019 design -> 2020–2023 confirm (for the A100 ML feature pipeline): (1) Build SPY/MES dollar bars (~50 bars/day) and Symmetric CUSUM event timestamps (h = 1.0 * daily_vol); (2) Compute minimum d* strictly on 2016–2019 design log-prices (zero look-ahead into 2020–2023!) and verify whether adding FFD(d*) features improves OOS Purged-CV log-loss/F1 over raw d = 1 returns!
Conflicts:          Reconciles the classic econometrics divide noted in Ch. 5.7 (Chan's cointegration `4B.17` preserves memory via unstable Engle-Granger vectors, while standard Box-Jenkins returns destroy memory): FFD(d*) gives single-instrument SPY/MES ML models stationary inputs WITHOUT wiping out price-level memory. Note a practical implementation caution: strictly fit d* on the design/training fold only, and be aware that tau = 1e-5 with small d (~0.3) requires hundreds to thousands of warm-up bars (while tau = 1e-2 needs far fewer bars at slight approximation cost).
```

### Method 4B.48 — López de Prado Structural-Break Explosiveness (`SADF`, `QADF`, `CADF`, Level-`CUSUM`, `DFC` & `SMT`) & Information-Theoretic Entropy (`Plug-in`, `Kontoyiannis LZ` & Order-Flow Adverse-Selection Entropy) Features

```
Layer:              4 (Setups — 4B.48; cross-ref Layer 4 Method 4B.47 FFD/Dollar bars & Layer 5 Method 5B.31 Feature Importance)
Method name:        López de Prado Structural-Break Explosiveness (SADF, QADF, CADF, Level-CUSUM, DFC & SMT) & Information-Theoretic Entropy (Plug-in, Kontoyiannis LZ & Order-Flow Adverse-Selection Entropy) Features
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 17 (Structural Breaks, Sec. 17.3–17.4, Snippets 17.1–17.4) & Ch. 18 (Entropy Features, Sec. 18.2–18.8, Snippets 18.1–18.4).
What it claims to identify or do:
                    Constructs quantitative regime-transition and market-efficiency features for ML classifiers: (a) right-tail explosiveness tests detecting unsustainable exponential rallies or collapses ("bubbles and bursts") where trapped participants are forced to stop out, and (b) information-theoretic entropy estimators separating "compressed" (low-entropy, redundant, bubble/momentum-prone) regimes from "decompressed" (high-entropy, efficient, mean-reverting) regimes and quantifying unpredictable order-flow adverse selection.
Exact rule:
                    1. Structural-Break Explosiveness Features (Ch. 17 — ALWAYS use LOG-PRICES y_t = ln(P_t), Sec. 17.4.2.1!):
                       - Chu–Stinchcombe–White CUSUM on Levels (Sec. 17.3.2, fast O(t) null H_0: E[Δy_t] = 0):
                           S_{n,t} = (y_t - y_n) / (sigma_hat_t * sqrt(t - n)),   sigma_hat_t^2 = (1/(t-1)) * sum_{i=2}^t (Δy_i)^2
                         One-sided 5% critical value: c_{alpha}[n,t] = sqrt(b_0.05 + ln(t - n)), with b_0.05 = 4.6 (Monte Carlo). Take S_t = sup_{n in [1,t]} S_{n,t} over backward-shifting start points.
                       - Chow-Type Dickey-Fuller (DFC, Sec. 17.4.1, single break at tau*T):
                           Δy_t = delta * y_{t-1} * D_t[tau*] + eps_t,   DFC_{tau*} = delta_hat / se(delta_hat),   SDFC = sup_{tau* in [tau_0, 1-tau_0]} DFC_{tau*}
                         ([Erratum #52 Fix]: Text prints H_1: delta > 1; exact explosive alternative is H_1: delta > 0, corresponding to rho = 1 + delta > 1!).
                       - Supremum Augmented Dickey-Fuller (SADF, Phillips–Wu–Yu 2011, Sec. 17.4.2, handles multiple bubbles/bursts):
                         At each bar t, regress over all backward-expanding start points t_0 in [1, t - tau] (min length tau):
                           Δy_s = alpha + beta * y_{s-1} + sum_{l=1}^L gamma_l * Δy_{s-l} + eps_s
                           SADF_t = sup_{t_0 in [1, t - tau]} (beta_hat_{t_0, t} / se(beta_hat_{t_0, t}))   (test H_0: beta <= 0 vs H_1: beta > 0)
                         Three dynamic states (zero-lag log-price): beta < 0 (steady mean-reversion, half-life = -ln(2)/ln(1+beta)), beta = 0 (unit-root martingale), beta > 0 (explosive bubble/collapse).
                       - Outlier-Robust Variants:
                         * Quantile ADF (QADF, Sec. 17.4.2.4): q-quantile Q_{t,q} (e.g., q = 0.95) and dispersion Q_{t, q+v} - Q_{t, q-v} (e.g., v = 0.025) of the backward-window ADF distribution s_t.
                         * Conditional ADF (CADF, Sec. 17.4.2.5): Tail mean C_{t,q} = E[x | x >= Q_{t,q}] (e.g., q = 0.95) and conditional dispersion; strictly <= SADF_t, filtering single-window outliers!
                       - Sub-/Super-Martingale Explosiveness Tests (SMT, Sec. 17.4.3 — detects BOTH rallies and crashes via |beta|):
                         Fit SM-Poly1 (y_t = a + b*t + c*t^2), SM-Poly2 (y_t = a + b*t + c*t^2 + d*t^3), SM-Exp (ln(y_t) = a + b*t), or SM-Power (ln(y_t) = a + b*ln(t)) on backward windows [t_0, t], with horizon penalty phi in [0, 1]:
                           SMT_t = sup_{t_0 in [1, t - tau]} (|beta_hat_{t_0, t}| / (se(beta_hat_{t_0, t}) * (t - t_0)^phi))
                         (phi = 0.5 offsets standard sqrt(n) se decay; phi -> 0 favors long bubbles, phi -> 1 favors short bursts).

                    2. Information-Theoretic Entropy Features (Ch. 18):
                       - Discretization Encodings (Sec. 18.5 — encode FFD(d*) series rather than d = 1 returns; [Erratum #52]: Ch. 18.5 mis-cites Ch. 4 instead of Ch. 5!):
                         * Binary: 1 if r_t > 0, 0 if r_t < 0 (drop r_t = 0; valid mainly on constant-|r| price bars).
                         * Quantile Encoding: Map r_t into q in-sample quantile letters (use >= 10 letters! Fig. 18.1 proves alphabets < 10 underestimate Gaussian H ≈ 1.42).
                         * Sigma Encoding: Uniform-width step sigma -> ceil((max - min)/sigma) letters (rare tail codes spike entropy).
                       - Plug-in (MLE) Entropy Rate (Sec. 18.3, word length w << n): H_hat_w = -(1/w) * sum p_hat_w * log_2(p_hat_w).
                       - Kontoyiannis / Gao et al. (2008) Sliding-Window Lempel–Ziv Estimator (Sec. 18.4, Snippets 18.3–18.4):
                         Define L_i^n = 1 + longest match length starting at i found within the prior n symbols [i-n, i-1] (symmetric matching window; even message length N; bias/variance balanced at N ≈ n + (log_2(n))^2, e.g., N = 256 -> n ≈ 198, k ≈ 58):
                           H_hat_{n,k} = ( (1/k) * sum_{i=2}^{k+1} (L_i^n / log_2(n)) )^{-1}   (or log_2(i) for expanding window)
                         * Recency Fix (Sec. 18.4): Because symmetric windows can ignore final irregular bits, compute Kontoyiannis entropy on the REVERSED recent message so the latest bars participate in every match!
                       - Order-Flow Adverse-Selection Entropy Feature (Sec. 18.8.4): On volume bars of size V, compute buy-volume fraction v_tau^B = V_tau^B / V, quantize into q-quantiles -> message X, compute rolling Kontoyiannis entropy H[X_tau], and feed its empirical CDF F[H[X_tau]] in (0, 1) as a feature predicting unpredictable informed-trader adverse selection!
                       - Portfolio Eigen-Entropy Concentration (Meucci 2009, Sec. 18.8.3): From covariance V*W = W*Lambda and PC risk shares theta_i = (f_i^2 * lambda_i) / sum(f_j^2 * lambda_j), compute effective independent bets N_eff = exp(-sum theta_i * ln(theta_i)).
Timeframes it applies to:
                    Dollar/volume bars and daily bars (note SADF complexity is O(T^3) for full history — e.g., 242 PFLOPs on 356,631 ES dollar bars in Table 17.1! -> ideal for bounded-window rolling computation or A100 GPU vectorization [Suggestion]).
Inputs needed:      Log-price series (rolled ETF-trick for futures), FFD(d*) series, buy/sell volume fractions per volume bar, minimum regression window tau, alphabet size q >= 10.
Parameters the author leaves open:
                    Minimum SADF window tau and ADF lag L (and outer max-lookback cap to keep GPU/CPU runtime tractable), QADF/CADF quantile q (0.95 example), SMT horizon penalty phi in [0, 1], entropy message length N / window n, and encoding alphabet size q (>= 10 recommended).
How the author says to confirm it:
                    NEVER backtest features directly! Evaluate SADF, QADF/CADF, SMT, and Kontoyiannis entropy ex-ante via Purged-CV MDA/MDI/SFI Feature Importance (5B.31) on orthogonalized features, and verify Gaussian benchmark accuracy (H ≈ 1.42 on standard normal draws, Fig. 18.1) before deploying entropy features.
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - E-mini S&P 500 SADF (Fig. 17.1–17.3): Spikes cleanly during bubble regimes and drops upon bursts; CADF removes right-tail outlier spikes where SADF > -1.5 jumps ahead of CADF.
                    - Gaussian Entropy Benchmark (Fig. 18.1, N = 100): Alphabets of >= 10 letters recover true H ≈ 1.42 under Kontoyiannis LZ, whereas 2-, 5-, and 7-letter encodings systematically underestimate entropy.
How it could be measured:
                    On SPY/MES daily and 50-bar/day dollar bars (2016–2019 design -> 2020–2023 confirm, A100 GPU): (1) Compute capped-lookback rolling CADF/QADF (q = 0.95), Chu–Stinchcombe–White Level-CUSUM, SMT (phi = 0.5 & 1.0), and reversed-string 10-quantile Kontoyiannis entropy on FFD(d*); (2) Test whether low-entropy ("compressed") regimes boost momentum setups (`4B.25`, `4B.37`, `4B.46`) while high-entropy ("decompressed") regimes boost mean-reversion setups (`4B.5`, `4B.22`, `4B.38`), gated strictly by Purged-CV MDA (`5B.31`)!
Conflicts:          Explicitly warns against running ADF/SADF on RAW prices (induces structural heteroscedasticity across multi-year level changes — MUST use log-prices!) and warns that raw SADF is O(T^3) and outlier-sensitive (prefer QADF/CADF or rolling max-window cap on the A100). Also flags that low-entropy regimes predict momentum/bubbles whereas high-entropy regimes predict mean-reversion — providing a rigorous ML regime gate for ALL Round 2 trend vs mean-reversion setups!
```

### Method 4B.49 — López de Prado Multi-Generation Microstructural Toxicity, Spread & Footprint Features (`Roll`, `Corwin–Schultz`, `Becker–Parkinson`, `Kyle's Lambda`, `Amihud`, `Hasbrouck`, `VPIN`, `GUI`/TWAP & Cross-Entropy `φ_τ`)

```
Layer:              4 (Setups — 4B.49; cross-ref Layer 4 Method 4B.26d Chan signed order flow & Layer 5 Method 5B.15 Sinclair OHLC volatility)
Method name:        López de Prado Multi-Generation Microstructural Toxicity, Spread & Footprint Features (Roll, Corwin-Schultz, Becker-Parkinson, Kyle's Lambda, Amihud, Hasbrouck, VPIN, GUI/TWAP & Cross-Entropy phi_tau)
Source:             Marcos M. López de Prado, Advances in Financial Machine Learning (Wiley, 2018), Ch. 19 (Microstructural Features, Sec. 19.3–19.7, Snippets 19.1–19.2).
What it claims to identify or do:
                    Extracts three generations of market-microstructure features — effective bid-ask spread, price-impact illiquidity, volume-synchronized order-flow toxicity (VPIN), human-vs-algorithmic order-size footprints, institutional TWAP execution signatures, and cross-entropy market-maker adverse-selection complexity — to predict short-horizon liquidity crises, volatility bursts, and informed directional flow.
Exact rule:
                    Key Feature-Engineering Law (Sec. 19.4): For all regression-based microstructural estimators (Kyle, Amihud, Hasbrouck), feed the REGRESSION T-VALUE (lambda_hat / se(lambda_hat)) rather than the raw point estimate lambda_hat into ML models — rescaling by estimation error adds precision information absent in raw means!

                    1. First Generation — Price-Sequence Spread & High-Low Volatility (Sec. 19.3):
                       - Roll Effective Half-Spread (Sec. 19.3.2): c = sqrt(max(0, -Cov(Δp_t, Δp_{t-1}))); true unobserved price variance sigma_u^2 = Var(Δp_t) + 2*Cov(Δp_t, Δp_{t-1}).
                       - Parkinson High-Low Volatility (Sec. 19.3.3): sigma_HL^2 = E[(ln(H_t / L_t))^2] / (4 * ln(2)).
                       - Corwin–Schultz High-Low Effective Spread % (Sec. 19.3.4, Snippet 19.1):
                         Over rolling 2-bar high H_{t-1,t} = max(H_{t-1}, H_t) and low L_{t-1,t} = min(L_{t-1}, L_t), with window length sl:
                           beta_t  = mean_{sl}[ ln(H_{t-1}/L_{t-1})^2 + ln(H_t/L_t)^2 ]
                           gamma_t = ln(H_{t-1,t} / L_{t-1,t})^2
                           den     = 3 - 2*sqrt(2)
                           alpha_t = max(0, (sqrt(2) - 1) * sqrt(beta_t) / den - sqrt(gamma_t / den))
                           S_t     = 2 * (exp(alpha_t) - 1) / (1 + exp(alpha_t))
                       - Becker–Parkinson High-Low Volatility (Snippet 19.2, k_2 = sqrt(8/pi)):
                           sigma_t = max(0, (2^{-0.5} - 1)*sqrt(beta_t)/(k_2*den) + sqrt(gamma_t/(k_2^2 * den))).

                    2. Second Generation — Strategic Price-Impact Illiquidity Lambdas (Sec. 19.4):
                       - Kyle's Lambda (Sec. 19.4.1): Regress Δp_t = lambda * (b_t * V_t) + eps_t (signed volume / net order flow; higher lambda = lower liquidity / greater informed presence).
                       - Amihud's Lambda (Sec. 19.4.2): Regress |ln(P_tau / P_{tau-1})| = lambda * sum_{t in B_tau}(p_t * V_t) + eps_tau (price move per dollar volume; high rank corr to intraday effective spread).
                       - Hasbrouck's Lambda (Sec. 19.4.3): Regress ln(P_{i,tau} / P_{i,tau-1}) = lambda_i * sum_{t in B_{i,tau}}(b_{i,t} * sqrt(p_{i,t} * V_{i,t})) + eps_{i,tau} (signed square-root dollar volume; sample on Dollar/Volume bars rather than Hasbrouck's 5m time bars!).

                    3. Third Generation — VPIN Flow Toxicity & Behavioral Footprints (Sec. 19.5–19.7):
                       - VPIN (Volume-Synchronized Probability of Informed Trading, Easley–López de Prado–O'Hara 2011/2012, Sec. 19.5.2):
                         Across n equal-volume bars of fixed size V (V_tau^B + V_tau^S = V):
                           VPIN_tau = (sum_{k=tau-n+1}^tau |V_k^B - V_k^S|) / (n * V)
                       - Behavioral & Structural Footprints (Sec. 19.6):
                         * GUI Round-Lot Ratio (Sec. 19.6.1): Deviation in frequency of round trade sizes {5, 10, 20, 25, 50, 100, 200, 250, 500} (human conviction/trends) vs randomized non-round sizes ("silicon" HFT sideways flow).
                         * Quote Cancellation / Limit-vs-Market Order Rates (Sec. 19.6.2): Detects quote stuffers, danglers, liquidity squeezers, and stop-hunting pack hunters.
                         * TWAP Beginning-of-Minute Imbalance (Sec. 19.6.3): Signed order imbalance during the first few seconds of each minute (especially 00:00–01:00, 05:00–09:00, 13:00–15:00, and 20:00–21:00 GMT) targeting institutional TWAP slices.
                         * Option TRADES vs Option QUOTES (Sec. 19.6.4, Muravyev et al. 2013; Cremers–Weinbaum 2010): Option *quotes* carry negligible price discovery, whereas option *trades* (put-call implied stock price & call-minus-put IV spread changes) predict stock returns (+50 bp/wk, author's claim, unverified).
                         * Signed Order-Flow Serial Correlation (Sec. 19.6.5, Toth et al. 2011): Positive lag-1 autocorrelation of signed volume tracks institutional parent-order splitting (< few hours) and herding.
                       - Cross-Entropy Microstructural Information phi_tau (Sec. 19.7):
                         Train a market-maker profit/loss binary classifier on microstructural matrix X; compute OOS cross-entropy loss L_tau (Ch. 9.4); fit a KDE to {-L_t} to obtain CDF F; output phi_tau = F[-L_tau] in (0, 1). Rising cross-entropy loss (falling phi_tau) signals acute informed adverse selection (e.g., May 6, 2010 Flash Crash warning!).
Timeframes it applies to:
                    High-frequency tick/FIX streams and equal-volume/dollar bars (`VPIN`, Kyle, Hasbrouck, GUI/TWAP); daily/intraday OHLC bars (`Roll`, `Corwin–Schultz`, `Becker–Parkinson`, `Amihud` — directly usable on IBKR 1m/daily SPY/MES OHLCV without costly Level-3 FIX feeds!).
Inputs needed:      OHLCV bars (for Roll, Corwin–Schultz, Becker–Parkinson, Amihud); trade ticks with price, volume, and tick-rule sign b_t (for Kyle, Hasbrouck, VPIN, GUI round-lot, TWAP); optional L2/L3 quote feed (for cancellation rates) and option trade tape (for put-call implied price).
Parameters the author leaves open:
                    Corwin–Schultz smoothing length sl (default 1 in Snippet 19.1), rolling regression window for Kyle/Amihud/Hasbrouck lambdas, VPIN volume bucket size V and lookback n (e.g., 50 buckets/day in ELO literature, not fixed in Ch. 19), and KDE bandwidth for phi_tau.
How the author says to confirm it:
                    Evaluate non-linear ML predictive power via Purged-CV MDA/SFI (5B.31) — AFML explicitly rejects linear-regression critiques of VPIN (Andersen & Bondarenko 2013) as blind to non-linear microstructure interactions — and verify that Corwin–Schultz / Becker–Parkinson / Roll spread & vol estimates agree across sampling frequencies.
Author's claimed result, if any:
                    All stats author's claim, unverified:
                    - ES GUI Round-Size Ratios (Sec. 19.6.1, Easley et al. 2016): Size 10 is 2.9x more frequent than 9; 50 is 10.9x vs 49; 100 is 16.8x vs 99; 200 is 27.2x vs 199; 250 is 32.5x vs 249; 500 is 57.1x vs 499.
                    - Cremers–Weinbaum (2010) Option-Trade Vol Spread (Sec. 19.6.4): High call-minus-put IV spread stocks outperform low by +50 bp/wk (strongest when option liquidity high & stock liquidity low).
                    - Flash Crash Case Study (Sec. 19.7): Rising market-maker cross-entropy loss (adverse selection) accumulated over thousands of errors prior to May 6, 2010 liquidity collapse.
How it could be measured:
                    On IBKR SPY/MES 1m & daily OHLCV (2016–2019 design -> 2020–2023 confirm, no L3 FIX required!): (1) Compute Corwin–Schultz spread S_t, Becker–Parkinson vol, Roll spread, Amihud lambda t-value, and bulk-bar VPIN proxy as meta-labeling features (`5B.29`) gating Round 2 directional and VRP setups (`4B.27`, `4B.22`, `4B.5`); (2) Test whether high VPIN / spiking Corwin–Schultz spread predicts short-term VRP blowups (complementing Sinclair's `VIX < 35` gate `4B.27`!).
Conflicts:          Explicitly warns against testing VPIN or microstructure features with naive 18th-century linear regressions (must use tree/non-linear ML or tail-regime conditioning!) and warns (Muravyev et al. 2013) NOT to build features from stale option *quotes* (use option *trades* only). Complements Sinclair's OHLC volatility estimators (`5B.15`) by adding Becker–Parkinson + Corwin–Schultz spread decomposition directly from identical OHLC bars!
```

---

## Part XII — James F. Dalton, Eric T. Jones & Robert B. Dalton, *Mind Over Markets: Power Trading with Market Generated Information, Updated Edition* (2nd Ed., 2013) — Top-Down Market Profile Setups (`4B.50–4B.53`)

*Cross-Reference:* All four Dalton Layer 4 setups below are strictly gated by the **Top-Down Layers 1 → 2 → 3 Condition Map (`1B.1–1B.4`, `2B.1–2B.4`, `3B.1–3B.4`)** in [BOOKS2_L1_L2_L3_dalton_market_profile.md](BOOKS2_L1_L2_L3_dalton_market_profile.md).

---

### Method 4B.50 — Dalton "Special Situations" Asymmetric Overnight-Continuation Suite: `3 to I` (`3-to-0 Initiative`) Days, `2I to 1R` Days & `Neutral-Extreme` Close Days

```
Layer:              4 (Top-Down Market Profile Asymmetric Continuation Suite; gated by Layer 1 Methods 1B.1 & 1B.3, Layer 2 Methods 2B.1 & 2B.2, Layer 3 Method 3B.2; cross-ref Layer 5 Method 5B.36 "Free Exposure" overnight exemption)
Method name:        Dalton Special Situations Overnight & Next-Morning Continuation Suite: (1) 3 to I (3-to-0 Initiative) Days, (2) 2I to 1R Days & (3) Neutral-Extreme Close Days
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 2, pp. 28–31 (pdf pp. 48–51), Figure 2.9; Ch. 4 ("Competent — Special Situations"), pp. 238–244 (pdf pp. 258–264), Figures 4.102–4.103 & Empirical Summary Tables (p. 243 / pdf p. 263); Ch. 5, pp. 285, 292 (pdf pp. 305, 312), Figure 5.1.
What it claims to identify or do:
                    Identifies the three highest-conviction end-of-day Market Profile configurations that qualify for Dalton's **"Free Exposure" overnight inventory exemption (`Ch. 4, p. 239; Ch. 5, pp. 285, 292`)**—sessions where Other Timeframe (OTF) directional control is so one-sided by the `16:00 ET` close that carrying a position overnight into the first 90 minutes (`09:30–11:00 ET`) of Day `t+1` historically provided a `92%` to `100%` probability of trading within or better than Day `t`'s Value Area (`p. 243`), allowing the trader either to harvest strong follow-through continuation or to scratch/exit inside Day `t`'s Value Area if next-morning conviction reverses.
Exact rule:
                    Evaluate at `15:45–16:00 ET` on Day `t` using Prior Day `t-1`'s Value Area `[VAL_{t-1}, VAH_{t-1}]` (`Method 2B.1`) as the Initiative vs Responsive anchor (`Method 1B.3`):
                    1. Setup A — `3 to I` Day (`3-to-0 Initiative Day`, pp. 239–241, Fig. 4.102):
                       Classify the three intraday Market Profile directional components on Day `t`:
                       - Factor 1 (Tail, `Method 2B.2`): Valid single-print Buying Tail (`>= 2` TPOs at `Low_t`, period `< M`) or Selling Tail (`>= 2` TPOs at `High_t`, period `< M`).
                       - Factor 2 (Range Extension, `Method 1B.1`): Strictly one-sided Range Extension beyond the Initial Balance (`A+B` periods, `09:30–10:30 ET`): `RE_up > 0 and RE_dn == 0` (Bullish) or `RE_dn > 0 and RE_up == 0` (Bearish).
                       - Factor 3 (Body TPO Count, `Method 3B.2`): Net TPO imbalance excluding single-print tails favors the trend direction: `N_buy_below_POC > N_sell_above_POC` (Bullish) or `N_sell_above_POC > N_buy_below_POC` (Bearish).
                       - Trigger (`3 to I Bullish`): All three factors are **Initiative Buying** (occurring above `VAL_{t-1}`, specifically `Initiative Buying Tail + Initiative Buyer Range Extension + Initiative Buying TPOs`, with zero adverse responsive factors).
                       - Trigger (`3 to I Bearish`): All three factors are **Initiative Selling** (occurring below `VAH_{t-1}`, specifically `Initiative Selling Tail + Initiative Seller Range Extension + Initiative Selling TPOs`).

                    2. Setup B — `2I to 1R` Day (`2-Initiative to 1-Responsive Reversal Day`, pp. 241–242, Fig. 4.103):
                       - Trigger (`2I to 1R Bullish`): Session opens below `VAL_{t-1}` and forms a **Responsive Buying Tail (`1R`)** below `VAL_{t-1}`, then rallies into/above `VA_{t-1}` to generate **Initiative Buyer Range Extension + Initiative Buying TPOs (`2I`)** (or `1` Responsive Selling Tail defeated by `2` Initiative Buying factors).
                       - Trigger (`2I to 1R Bearish`): Session opens above `VAH_{t-1}` and forms a **Responsive Selling Tail (`1R`)** above `VAH_{t-1}`, then drives down into/below `VA_{t-1}` to generate **Initiative Seller Range Extension + Initiative Selling TPOs (`2I`)**.

                    3. Setup C — `Neutral-Extreme` Close Day (pp. 28–31, 241–244, Fig. 2.9 right):
                       - Intraday profile generates **dual-sided Range Extension** beyond the Initial Balance (`RE_up > 0 AND RE_dn > 0`, indicating an intraday battle between OTF buyers and OTF sellers).
                       - Trigger (`Bullish Neutral-Extreme`): The upward extension occurs second (or recaptures the session) and the market settles on its upper extreme:
                           ClosePos_t = (Close_t - Low_t) / (High_t - Low_t) >= 0.85
                       - Trigger (`Bearish Neutral-Extreme`): The downward extension wins the battle and the market settles on its lower extreme:
                           ClosePos_t = (Close_t - Low_t) / (High_t - Low_t) <= 0.15

                    4. Execution, Entry Location & Next-Morning Exit Protocol (pp. 239, 243–244):
                       - Ideal Entry Location: Enter in the direction of the `3 to I` / `2I to 1R` / `Neutral-Extreme` signal during the late afternoon while price is within Day `t`'s Value Area `[VAL_t, VAH_t]` (or at the `15:55–16:00 ET` close if closing on the extreme).
                       - Primary Holding Window: Hold overnight into the **First 90 Minutes of Day `t+1` (`09:30–11:00 ET`, `A+B+C` periods)**.
                       - Next-Morning Triage on Day `t+1`:
                         * If Day `t+1` opens and accepts in the continuation direction (`Open-Drive`, `Open-Test-Drive`, or `Gap Hold` per `1B.2`), hold for Day `t+1` trend continuation.
                         * If Day `t+1` opens and rejects continuation (`Open-Rejection-Reverse` or re-entry into `[VAL_t, VAH_t]`), **exit inside Day `t`'s Value Area `[VAL_t, VAH_t]`** for a scratch or small profit (`p. 239, 244`).
Timeframes it applies to:
                    End-of-day signal (`15:45–16:00 ET` on Day `t`) held overnight into Day `t+1` First 90 Minutes (`09:30–11:00 ET`, `A+B+C` periods) or Day `t+1` Close (`16:00 ET`).
Inputs needed:      1-minute SPY OHLCV bars (`spy_1m_2016_2023_panel.parquet`) aggregated to 30-minute RTH TPO periods (`A..M`), yielding `[VAL_{t-1}, VAH_{t-1}]`, `[VAL_t, POC_t, VAH_t]`, `IB_High/Low`, `RE_up/dn`, `Buying/Selling_Tail_t`, and `TPO_Ratio_t`.
Parameters the author leaves open:
                    Exact close percentile for `Neutral-Extreme` (`>= 0.85 / <= 0.15` vs top/bottom `10%–20%`), minimum net TPO difference for Factor 3 (`>= 1` TPO vs `|\text{TPO\_Imb}_t| >= 0.05`), and exact exit minute inside the first 90 minutes (`10:30` vs `11:00 ET`).
How the author says to confirm it:
                    Verify that all three profile components (`Tail`, `Range Extension`, `TPO Count`) are computed strictly after excluding final-period (`M`) unconfirmed single prints (`p. 14, 179`), and monitor Day `t+1`'s opening call and first 30–90 minutes (`1B.2`) to decide whether to ride continuation or scratch inside `[VAL_t, VAH_t]`.
Author's claimed result, if any:
                    Empirical CBOT Treasury Bond Study (`Ch. 4, p. 243 / pdf p. 263`, June 24, 1986–May 29, 1987 for `3 to I` and `2I to 1R`; June 24, 1986–August 12, 1987 for `Neutral-Extreme`, tracking where price traded relative to Day `t`'s Value Area `[VAL_t, VAH_t]`; all stats `author's claim, unverified`):
                    1. `3 to I` Days:
                       - First 90 Minutes of Next Session (`t+1`): **94% traded Better than Day `t` Value Area**, **6% traded Within Day `t` Value Area** (**100% gave an opportunity to exit within or better than Day `t`'s Value Area!**), **0% traded Worse**.
                       - Next Day Close (`t+1`): **59% closed Better than Day `t` Value Area**, **38% closed Within** (**97% Within or Better**), **3% closed Worse**.
                    2. `2I to 1R` Days:
                       - First 90 Minutes of Next Session (`t+1`): **71% traded Better than Day `t` Value Area**, **29% traded Within** (**100% Within or Better**), **0% traded Worse**.
                       - Next Day Close (`t+1`): **46% closed Better**, **36% closed Within** (**82% Within or Better**), **18% closed Worse**.
                    3. `Neutral-Extreme` Days:
                       - First 90 Minutes of Next Session (`t+1`): **64% traded Better than Day `t` Value Area**, **28% traded Within** (**92% Within or Better**), **8% traded Worse**.
                       - Next Day Close (`t+1`): **45% closed Better**, **28% closed Within** (**73% Within or Better**), **27% closed Worse**.
How it could be measured:
                    On `spy_1m_2016_2023_panel.parquet` (`2,012` trading days, `2016–2019` design -> `2020–2023` confirm):
                    1. Replicate Dalton's exact `p. 243` `3 x 3` Contingency Table (`Better than VA_t`, `Within VA_t`, `Worse than VA_t` during `09:30–11:00 ET` and at `16:00 ET` close on Day `t+1`) for `3 to I`, `2I to 1R`, and `Neutral-Extreme` days on SPY.
                    2. Evaluate net close-to-open (`16:00 -> 09:30 ET`), close-to-11:00 ET (`16:00 -> 11:00 ET`), and close-to-close (`16:00 -> 16:00 ET`) returns, excess returns over SPY trailing 252d drift, and Sharpe/MaxDD on linear SPY/MES.
Conflicts:          DIRECT INTERACTION WITH PLAYBOOK E (`4B.4` Late-Day Fade / Closing-Auction Reversal): Playbook E fades late-day rallies (`short at 16:00 -> cover at 09:30`), whereas Dalton's `3 to I`, `2I to 1R`, and `Neutral-Extreme` rules predict **overnight & first-90-minute CONTINUATION** when an extreme close is backed by full Market Profile structure (`Tail + Range Extension + TPO Count` or `Dual-Sided Range Extension`)! Testing `4B.50` alongside Playbook E tests whether late-day continuation (`4B.50`) vs late-day mean-reversion (`Playbook E`) separates cleanly by Layer 1–3 Market Profile conviction!
```

---

### Method 4B.51 — Dalton Value-Area Rule (`80%` Traversal Rule with 3 Mandatory Context Gates), Late-Day Spike 6-Case Next-Day Matrix & Overnight Inventory Adjustment Fade

```
Layer:              4 (Top-Down Value-Area Traversal, Spike Acceptance/Rejection & Overnight Inventory Setup; gated by Layer 1 Method 1B.2, Layer 2 Methods 2B.1 & 2B.3, Layer 3 Method 3B.4)
Method name:        Dalton Value-Area Rule (Double-TPO Re-Entry -> Full VA Traversal Gated by Distance, Narrow VA Width & HTF Trend), Late-Day Spike 6-Case Next-Day Matrix & Overnight Inventory Liquidation Fade vs Non-Adjustment Breakout
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent — Special Situations"), pp. 244–252, 255 (pdf pp. 264–272, 275), Figures 4.104–4.110; Ch. 7 ("Master"), pp. 305–307 (pdf pp. 325–327), Figure 7.5.
What it claims to identify or do:
                    Provides three concrete intraday execution setups anchored to prior-day structural boundaries:
                    1. **The Value-Area Rule (`pp. 244–246, Fig. 4.104`):** When a market opens outside yesterday's Value Area `[VAL_{t-1}, VAH_{t-1}]` and subsequently re-enters and builds **double TPO prints (acceptance)** inside `[VAL_{t-1}, VAH_{t-1}]`, it exhibits a high probability of traversing the **entire** prior Value Area to the opposite edge—*provided* three mandatory context conditions hold (Dalton explicitly warns on `p. 246` that firing the Value-Area Rule blindly without these three filters is *"little better than a flip of a coin"*!).
                    2. **Late-Day Spike 6-Case Matrix (`pp. 247–252, 255, Figs. 4.105–4.110`):** Trades the next morning's (`t+1`) opening acceptance or rejection of a final-period (`L/M`, `15:00–16:00 ET`) breakout spike `[Spike_Bottom, Spike_Top]`.
                    3. **Overnight Inventory Adjustment vs Non-Adjustment (`Ch. 7, pp. 305–307, Fig. 7.5`):** Fades overextended weaker-hand overnight inventory (`Net Long / Net Short` vs $\text{Settle}_{t-1}$) back to prior Settle/POC when early RTH stalls, or rides the breakout when the market refuses to adjust.
Exact rule:
                    Sub-Setup A — The Value-Area Rule with 3 Mandatory Context Filters (pp. 244–246, Fig. 4.104):
                    1. Raw Trigger:
                       - Market opens outside prior day's Value Area: `Open_t < VAL_{t-1}` (Bullish candidate) or `Open_t > VAH_{t-1}` (Bearish candidate).
                       - Price auctions back inside `[VAL_{t-1}, VAH_{t-1}]` and prints **double TPOs** (`>= 2` consecutive 30-minute periods printing at the same price level inside `[VAL_{t-1}, VAH_{t-1}]`, confirming time acceptance).
                    2. Three Mandatory Context Filters (`p. 246` — ALL THREE required to avoid coin-flip whipsaws):
                       - **Filter 1 (Distance from Value / Rejection Velocity):** Either `Open_t` was close to the Value Area boundary (`|Open_t - VA_edge| <= 0.35 * VA_Width_{t-1}`) so entering value did not already exhaust the morning move, OR `Open_t` opened further out of balance and was rejected swiftly by a responsive `Open-Test-Drive` tail (`1B.2`).
                       - **Filter 2 (Narrow Prior Value-Area Width / Low Volume Slowing):** Prior day's Value Area must be **narrow** relative to recent norms (`VA_Width_{t-1} <= Median20(VA_Width)` or low prior-day volume `1B.4`), because wide high-volume Value Areas (`HVA`, `2B.3`) slow price down and stall traversal mid-VA (`p. 246`)!
                       - **Filter 3 (Long-Term Auction Direction Alignment):** The traversal direction (Up for re-entry above `VAL_{t-1}`; Down for re-entry below `VAH_{t-1}`) aligns with the dominant multi-day `1-TF` / LTAR trend (`1B.3`, `1B.4`).
                    3. Execution, Target & Stop:
                       - Enter Long (above `VAL_{t-1}`) or Short (below `VAH_{t-1}`) upon confirmation of the second TPO period inside `VA_{t-1}`.
                       - Target: Opposite boundary of prior Value Area (`VAH_{t-1}` for Longs; `VAL_{t-1}` for Shorts).
                       - Close-on-Extreme Bonus (`p. 244`): If the market traverses the entire Value Area and **closes on the extreme beyond the opposite VA boundary**, hold/re-enter for Day `t+1` continuation.
                       - Stop (`8B.24`): Exit immediately if price rotates back outside the entered VA boundary and builds double TPO prints outside `VA_{t-1}`.

                    Sub-Setup B — Late-Day Spike Next-Morning 6-Case Matrix (pp. 247–252, Fig. 4.110 p. 255):
                    When Day `t-1` ended with a Late-Day Buying Spike or Selling Spike `[Spike_Bottom, Spike_Top]` in periods `L/M` (`15:00–16:00 ET`, `Method 2B.3`), evaluate Day `t`'s `09:30 ET` Open (`Open_t`):
                    1. **Case B1 — Open Above a Buying Spike (`Open_t > Spike_Top`, p. 249, Fig. 4.107):**
                       - Extreme bullish acceptance (out of balance); look to **BUY** an early pullback to `Spike_Top` support (**first probe only!**).
                    2. **Case B2 — Open Above a Selling Spike (`Open_t > Spike_Top`, pp. 249–252, Fig. 4.108):**
                       - Bullish rejection of yesterday's late selling spike; look to **BUY** a pullback to `Spike_Top` support (**first probe only!**) or ride `Open-Drive` higher.
                    3. **Case B3 & B4 — Open Within a Buying Spike or Within a Selling Spike (`Spike_Bottom <= Open_t <= Spike_Top`, pp. 247–249, Figs. 4.105–4.106):**
                       - Balancing acceptance of the new price level ("spike treated like a new day", `p. 249`); expect a 2-TF Normal / Neutral rotational session with daily range potential $\approx \text{Spike\_Top} - \text{Spike\_Bottom}$; fade the **first probe** to `Spike_Top` (Short) or `Spike_Bottom` (Long).
                    4. **Case B5 — Open Below a Selling Spike (`Open_t < Spike_Bottom`, p. 252, Fig. 4.109):**
                       - Extreme bearish acceptance; look to **SHORT** an early bounce to `Spike_Bottom` resistance (**first probe only!**).
                    5. **Case B6 — Open Below a Buying Spike (`Open_t < Spike_Bottom`, p. 252):**
                       - Bearish rejection of yesterday's late buying spike; look to **SHORT** a bounce to `Spike_Bottom` resistance (**first probe only!**).
                    - **Hard Cancellation Rule (`p. 252, Fig. 4.110`):** `Spike_Top` and `Spike_Bottom` hold ONLY for the **first price probe**. Multiple probes within the same 30-minute period or **double TPO prints** beyond the spike boundary cancel the level immediately (exit and reverse if double prints accept beyond the spike!).

                    Sub-Setup C — Overnight Inventory Adjustment Fade vs Non-Adjustment Breakout (Ch. 7, pp. 305–307, Fig. 7.5):
                    - Given `ON_GapSettle_t = (Open_t - Settle_{t-1}) / ATR_{20, t-1}` (`Method 3B.4`):
                      * **Adjustment Fade (`Branch 1`):** When `|ON_GapSettle_t| >= 0.20` (`Net Long` or `Net Short` overnight inventory) AND `Open_t` opens inside or near `Range_{t-1}` AND the first 15 minutes (`09:30–09:45 ET`) stall (`ORR` or `OTD`) and cross back through `Open_t` toward `Settle_{t-1}` -> fade back to target `Settle_{t-1}` (`Unched`) and/or `POC_{t-1}`, with stop above the morning `A`-period extreme.
                      * **Non-Adjustment Breakout (`Branch 2`, p. 307):** When `|ON_GapSettle_t| >= 0.20` AND during the first 30 minutes (`A` period) price **refuses to adjust back toward `Settle_{t-1}`** (`Open-Drive` or `Gap Hold` outside `Range_{t-1}`) -> enter in the direction of the overnight move at `10:00 ET` with stop at the `A`-period tail erasure point.
Timeframes it applies to:
                    Intraday 1-minute / 30-minute RTH execution (`09:30–16:00 ET`), triggered during the first 30–120 minutes (`A–D` periods).
Inputs needed:      Prior-day `[Low_{t-1}, VAL_{t-1}, POC_{t-1}, VAH_{t-1}, High_{t-1}, Settle_{t-1}]`, prior-day `Late_Spike` `[Spike_Bottom, Spike_Top]`, multi-day LTAR trend direction (`1B.4`), and current-day 1-minute / 30-minute TPO bars.
Parameters the author leaves open:
                    Exact quantile for "narrow" prior Value Area in Filter 2 (`<= 50th` percentile of trailing 20-day `VA_Width`), minimum late-day spike amplitude (`>= 0.25 * IB_Width`), and exact first-probe touch tolerance (`1–2` ticks).
How the author says to confirm it:
                    - For the Value-Area Rule (`Sub-Setup A`), strictly require **double TPO prints** (`>= 2` thirty-minute periods) inside `[VAL_{t-1}, VAH_{t-1}]` (`p. 244, Fig. 4.104`) AND all 3 context filters (`p. 246`).
                    - For Late-Day Spikes (`Sub-Setup B`), cancel any resting order after the first probe or if double TPOs print through the spike boundary (`p. 252, Fig. 4.110`).
Author's claimed result, if any:
                    Dalton notes (`p. 246`) that the unfiltered Value-Area Rule is *"little better than a flip of a coin"*, whereas applying the 3 context filters (close open distance / harsh rejection, narrow prior VA width, and HTF trend alignment) restores high-probability traversal (`author's claim, unverified`).
How it could be measured:
                    On `spy_1m_2016_2023_panel.parquet` (`2016–2019` design -> `2020–2023` confirm):
                    1. Compare the raw unfiltered Value-Area Rule (`double TPO` entry -> opposite VA edge target) against the 3-Filter Gated Value-Area Rule (`Filter 1 + Filter 2 + Filter 3`), measuring traversal completion rate (`%` reaching opposite VA boundary before stop-out) and net bp/trade.
                    2. Test all 6 cells of the Late-Day Spike matrix (`Cases B1–B6`) and Both branches (`Adjustment Fade` vs `Non-Adjustment Breakout`) of Overnight Inventory (`Sub-Setup C`).
Conflicts:          Explicitly explains why naive unfiltered intraday mean-reversion/VA-traversal rules fail in quantitative backtests (`"little better than a flip of a coin"`, `p. 246`): wide high-volume prior Value Areas (`HVA`) trap price in the middle, and counter-trend traversals get run over by OTF trend resumption.
```

---

### Method 4B.52 — Dalton Multi-Day Balance-Area / Bracket Breakout, Intraday Ledge Breakout & Auction-Failure ("Rock One Way, Break the Other") Outside-Day Flip

```
Layer:              4 (Top-Down Balance-Area Responsive Fade, Breakout & Auction-Failure Outside-Day Reversal; gated by Layer 1 Methods 1B.1–1B.4, Layer 2 Methods 2B.3 & 2B.4, Layer 3 Method 3B.1)
Method name:        Dalton Three Balanced-Market Scenarios: (1) Responsive Bracket-Extreme Fade (Rules 1–4), (2) Direct Multi-Day Balance / Inside-Day / Intraday Ledge Breakout & (3) Auction-Failure ("Rock One Way, Break the Other") Outside-Day Reversal Flip
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent"), pp. 105–110, 129–130, 188–214, 252–259 (pdf pp. 125–130, 149–150, 208–234, 272–279), Figures 4.24–4.26, 4.39, 4.81–4.92, 4.111–4.112; Ch. 7 ("Master"), pp. 305, 308, 320–323 (pdf pp. 325, 328, 340–343), Figures 7.6, 7.10–7.11.
What it claims to identify or do:
                    Operationalizes Dalton's **Three Balanced-Market Scenarios (`Ch. 7, p. 305`)** whenever the market enters a Multi-Day Bracket (`>= 3–8` days of overlapping Value Areas, `Method 2B.4`), an Inside Day (`High_t <= High_{t-1}` and `Low_t >= Low_{t-1}`, `p. 308, 323, Figs. 7.6, 7.11`), or an Intraday Flat Ledge (`>= 3–4` consecutive 30m periods stopping at the exact same high/low, `Method 2B.3`, `pp. 129–130, Fig. 4.39`):
                    - **Scenario 1 (Remain in Balance):** Responsive fade at the top/bottom quarter of the bracket (`Rules 1–4`, banning middle-of-bracket entries).
                    - **Scenario 2 (Direct Balance / Ledge Breakout):** Initiative breakout trade with a tight re-entry stop placed just inside the broken balance boundary (`pp. 252–257, Fig. 4.111`).
                    - **Scenario 3 (Auction Failure / False Breakout -> Dynamic Outside-Day Flip, `"Rock One Way, Break the Other"`, `pp. 105–110, 202–214, 257–258, 320–321, Figs. 4.24–4.26, 4.112, 7.10`):** When a probe beyond a known bracket/balance/prior-day reference level fails to attract follow-through volume/range extension and rotates back inside balance, **two forces ignite simultaneously** (`p. 109` — trapped breakout traders liquidating + aggressive OTF counter-entry), producing a high-velocity traversal to the opposite side of the balance area (and frequently a violent **Outside Day**).
Exact rule:
                    Prerequisite Layer 1 & Layer 2 State:
                    Identify an active Balance Structure $\mathcal{B} = [B_{\text{low}}, B_{\text{high}}]$ with midpoint $B_{\text{mid}} = (B_{\text{low}} + B_{\text{high}})/2$ from one of three causal definitions:
                    - (a) **Multi-Day Bracket (`2B.4`, `pp. 183–192, 252–259`):** `N_bal >= 3` (typically `3–8`) consecutive sessions with overlapping Value Areas; $B_{\text{high}} = \max_{j} \text{High}_j$ (or upper VA cluster `Bracket_VAH`), $B_{\text{low}} = \min_{j} \text{Low}_j$ (or lower VA cluster `Bracket_VAL`).
                    - (b) **Inside Compression Day (`Ch. 7, pp. 308, 323, Figs. 7.6, 7.11`):** Day `t-1` is an Inside Day ($\text{High}_{t-1} \le \text{High}_{t-2}$ and $\text{Low}_{t-1} \ge \text{Low}_{t-2}$), especially after failing to fill an overhead gap (`Fig. 7.6`) or after an excess tail (`Fig. 7.11`); $B_{\text{high}} = \text{High}_{t-1}$, $B_{\text{low}} = \text{Low}_{t-1}$.
                    - (c) **Intraday Ledge (`2B.3`, `pp. 129–130, Fig. 4.39`):** `>= 3–4` consecutive 30-minute periods halting at the exact same High or Low (`Ledge_Level`) within `<= 1` tick.

                    Scenario 1 — Responsive Bracket-Extreme Fade (pp. 189–192, Fig. 4.81):
                    - Gating Condition: Market is in `2-TF` rotational state (`1B.3`), `Open_t` is inside `[B_low, B_high]`, and prior tests of the bracket extreme number `< 4` (`Rule 2`: average `3–5` tests before breakout, `p. 190`).
                    - Entry:
                      * **Responsive Short:** Price probes the upper zone `[Bracket_VAH, B_high]`, fails to extend range for `1` 30m period or forms a `>= 2`-TPO responsive selling tail (`2B.2`), and rotates down.
                      * **Responsive Long:** Price probes the lower zone `[B_low, Bracket_VAL]`, fails to extend range for `1` 30m period or forms a `>= 2`-TPO responsive buying tail (`2B.2`), and rotates up.
                      * **Hard Ban (`Rule 1`, p. 190):** Never enter in the middle half of the bracket `[B_low + 0.25*(B_high - B_low), B_high - 0.25*(B_high - B_low)]`.
                    - Target: `B_mid` (first tranche / conservative) and opposite bracket extreme `[Bracket_VAL, B_low]` or `[Bracket_VAH, B_high]`.

                    Scenario 2 — Direct Multi-Day Balance / Inside-Day / Ledge Breakout ("Go-With", pp. 129–130, 252–257, 308, 323, Figs. 4.39, 4.111, 7.6, 7.11):
                    - Trigger: Price breaks outside $B_{\text{high}}$ (Bullish Breakout) or $B_{\text{low}}$ (Bearish Breakout) by more than a few ticks (`>= max($0.10, 0.10 * IB_Width)`) via an Initiative Range Extension (`1B.3`) or `Open-Drive` / `Open-Test-Drive` (`1B.2`) backed by expanding volume / wide VA pace (`1B.4`).
                    - Action: Enter immediately in the breakout direction ("get on board early", `p. 65, 193, 257`).
                    - Tight Structural Stop (`p. 257, Fig. 4.111`): Place protective stop **a few ticks back inside the broken balance boundary** ($B_{\text{high}} - \delta$ for Longs; $B_{\text{low}} + \delta$ for Shorts). If price re-enters and accepts (double TPOs) back inside $[B_{\text{low}}, B_{\text{high}}]$, exit at minimal loss and immediately trigger Scenario 3!

                    Scenario 3 — Auction-Failure / False-Breakout Reversal ("Rock One Way, Break the Other" -> Outside Day, pp. 105–110, 202–214, 257–258, 320–321, Figs. 4.24–4.26, 4.87–4.92, 4.112, 7.10):
                    - Trigger:
                      1. Price probes above $B_{\text{high}}$ (or `PDH` / `Weekly High`) or below $B_{\text{low}}$ (or `PDL` / `Weekly Low`).
                      2. The probe **fails to attract new initiative follow-through** (spends `<= 1` 30m period outside $[B_{\text{low}}, B_{\text{high}}]$, leaving a single-print rejection tail or stalling on low volume).
                      3. Price rotates back inside $[B_{\text{low}}, B_{\text{high}}]$ and builds **double TPO prints** inside the balance area (or drives back through `Open_t` via `Open-Test-Drive`).
                    - Execution ("Stop-and-Reverse Flip", `p. 258, Fig. 4.112`):
                      * Liquidate any Scenario-2 breakout position immediately upon re-entry into balance.
                      * **Reverse (Flip) in the opposite direction** (Short on failed upside breakout above $B_{\text{high}}$; Long on failed downside breakout below $B_{\text{low}}$).
                      * Stop: Just beyond the failed breakout extreme ($\text{High}_{\text{probe}} + \delta$ or $\text{Low}_{\text{probe}} - \delta$).
                      * Target (`pp. 106, 210, 258, 320–321, Fig. 7.10`): Full traversal across the entire balance range to the **opposite boundary** ($B_{\text{low}}$ for failed upside breakouts; $B_{\text{high}}$ for failed downside breakouts), often extending beyond the opposite boundary to form an **Outside Day** ($\text{High}_t > \text{High}_{t-1}$ and $\text{Low}_t < \text{Low}_{t-1}$).
                      * **Magnitude Scaling Law (`pp. 106, 210`):** The velocity and distance of the post-failure rejection are directly proportional to the age/timeframe of the tested reference level (failing at a 10-day Bracket High or Weekly High unleashes a multi-day trend reversal; failing at a 1-day `PDH` unleashes an intraday traversal to `PDL`).
Timeframes it applies to:
                    Intraday 30-minute TPO periods (`A..M`) executing against Multi-Day (`3–15` day) Brackets, Prior-Day (`PDH/PDL` / Inside Day) boundaries, and Intraday (`>= 3–4` period) Ledges.
Inputs needed:      Multi-Day Bracket levels `[B_low, Bracket_VAL, B_mid, Bracket_VAH, B_high]`, prior-day `[Low_{t-1}, High_{t-1}]`, Inside-Day flag, intraday Ledge flag, and 1-minute / 30-minute TPO bars.
Parameters the author leaves open:
                    Minimum number of overlapping balance days `N_bal` (`>= 3` vs `>= 5` days, `pp. 184, 255`), exact tick buffer $\delta$ for breakout/re-entry stops (`2–4` ticks vs `0.10 * IB_Width`), and whether to require double TPOs back inside balance before flipping on Scenario 3.
How the author says to confirm it:
                    - Confirm Scenario 2 (genuine breakout) via `1-TF` continuation (`1B.3`), expanding volume (`1B.4`), and absence of re-entry into the broken bracket edge (`p. 257, Fig. 4.111`).
                    - Confirm Scenario 3 (Auction Failure) by checking that the probe outside $[B_{\text{low}}, B_{\text{high}}]$ left a single-print rejection tail (`>= 2` TPOs, `2B.2`) and built double TPOs back inside balance (`pp. 106–110, 258, Fig. 4.112`).
Author's claimed result, if any:
                    Markets spend **`70%–80%` of the time in brackets** and test a bracket extreme an average of **`3 to 5 times`** before breaking out (`pp. 51, 183, 190, 201`); illustrated via Treasury Bond, Crude Oil, Gold, and S&P 500 case studies (`Figures 4.24–4.26, 4.39, 4.81–4.92, 4.111–4.112, 7.6, 7.10–7.11`) (`author's claim, unverified`).
How it could be measured:
                    On `spy_1m_2016_2023_panel.parquet` (`2016–2019` design -> `2020–2023` confirm):
                    1. Detect all Multi-Day Brackets (`>= 3–5` overlapping VA days), Inside Days, and Intraday Ledges (`>= 3` equal 30m extremes).
                    2. Measure the win rate, MAE/MFE, and net expectancy of: (a) Scenario 1 Responsive Bracket Fades (contrasting extreme quartiles against the banned middle half); (b) Scenario 2 Direct Breakouts with tight re-entry stops; and (c) Scenario 3 Auction-Failure Flips (measuring the empirical probability that a failed probe above `PDH` / `B_high` traverses all the way to `PDL` / `B_low` to form an Outside Day).
Conflicts:          Reconciles Bulkowski's Busted-Pattern Reversal (`4B.35`, `4B.45`) and Grimes's Failure Test (`4B.11`) with intraday Market Profile execution: instead of treating a breakout failure as a random loss, Scenario 3 (`Fig. 4.112`) pairs a tight balance-re-entry stop on Scenario 2 with an immediate high-conviction flip targeting the opposite bracket edge.
```

---

### Method 4B.53 — Dalton Special-Situation RTH Gap Suite (First-Hour Gap-Hold Clock, Moderate-Gap Drive vs Extreme-Gap Pullback Entry) & Scheduled-News `2 × 2 × 2` Expectation-Reaction Matrix

```
Layer:              4 (Top-Down Out-of-Balance Gap Continuation vs Reversal & Scheduled Macro News Reaction Matrix; gated by Layer 1 Methods 1B.2–1B.4, Layer 2 Method 2B.4, Layer 5 Method 5B.34)
Method name:        Dalton Strict RTH Gap Suite (First-Hour Gap-Fill Clock, Gap-Size Continuation Paradox, Moderate-Gap First-30m Drive vs Extreme-Gap Responsive-Pullback Entry with Gap-Erasure Stop) & Scheduled-News 8-Scenario Expectation-Reaction Matrix
Source:             James F. Dalton, Eric T. Jones & Robert B. Dalton, Mind Over Markets, Updated 2nd Ed. (2013), Ch. 4 ("Competent — Special Situations: Gaps & News"), pp. 84–87, 155, 260–265, 269–275 (pdf pp. 104–107, 175, 280–285, 289–295), Figures 4.13–4.14, 4.52, 4.113–4.115, 4.119–4.120 & News Matrix Table (p. 274 / pdf p. 294); Ch. 7 ("Master"), pp. 307–308, 318, 329–330 (pdf pp. 327–328, 338, 349–350).
What it claims to identify or do:
                    1. Defines a **true Gap strictly from the previous RTH day's High or Low** ($\text{Open}_t > \text{High}_{t-1}$ or $\text{Open}_t < \text{Low}_{t-1}$, **never** from prior close/settle, `p. 87, 260, 318`) as an "invisible tail" (`p. 155`) signaling that the market is out of balance, and enforces two core auction laws:
                       - **The First-Hour Gap-Fill Clock (`p. 260`):** *"In the day timeframe, if a gap is going to be retraced (filled) by responsive participants, the rejection will usually fill the gap within the first hour. The longer a gap holds, the greater the probability of its continuation."*
                       - **The Gap-Size Continuation Paradox (`Ch. 7, pp. 329–330`):** *"The bigger the gap, the smaller the odds that the gap will be filled during the current trading day... the more likely that longer timeframe traders are caught the wrong way, and will have to trade in the direction of the gap to adjust their existing inventory."*
                    2. Separates gap execution into **Moderate Gap + Open-Drive (`Fig. 4.113`, immediate first-30m trend entry)** versus **Extreme Overextended Gap (`Fig. 4.114`, waiting 30–60 minutes for early responsive profit-taking to stall above the gap boundary before entering with the trend)**, while flipping on **First-30m Gap-Fill Rejection (`Fig. 4.115`)**.
                    3. Evaluates scheduled macroeconomic news releases (CPI, PPI, NFP, GDP/GNP) through an **8-Scenario `(Major Auction Direction) × (Consensus News Expectation) × (Post-Release Day-Timeframe Reaction)` Matrix (`p. 274, Figs. 4.119–4.120; Ch. 7, p. 329`)**, identifying the highest-conviction signal in trading: **"what could have happened and didn't"** (e.g., bearish news released in an uptrend, yet the market rallies anyway -> `Row 1: Very Strong`!).
Exact rule:
                    Part A — Strict RTH Gap Suite (pp. 260–265, Figs. 4.113–4.115; Ch. 7, pp. 307–308, 318, 329–330):
                    1. Strict RTH Gap Definition (`p. 87, 260, 318`):
                       - **Gap Up:** $\text{Gap\_Up}_t = \text{Open}_t - \text{High}_{t-1} > 0$, with **Gap Erasure Point** $P_{\text{erase}} = \text{High}_{t-1}$.
                       - **Gap Down:** $\text{Gap\_Dn}_t = \text{Low}_{t-1} - \text{Open}_t > 0$, with **Gap Erasure Point** $P_{\text{erase}} = \text{Low}_{t-1}$.
                       - Normalize gap size by trailing 20-day ATR: $G_t = \text{Gap}_t / \text{ATR}_{20, t-1}$.
                    2. Protocol A1 — Moderate RTH Gap + Open-Drive / Open-Test-Drive Continuation (`0 < G_t <= G_extreme`, pp. 260–262, Fig. 4.113):
                       - Trigger: Market opens outside `Range_{t-1}` with a moderate gap and exhibits an `Open-Drive` or `Open-Test-Drive` (`1B.2`) away from `Range_{t-1}` during the first 30 minutes (`A` period, `09:30–10:00 ET`), leaving a single-print tail in the direction of the gap.
                       - Entry: Enter in the direction of the gap during/at the close of `A` period (`10:00 ET`).
                       - Protective Stop (`p. 261`): Place stop at the **Gap Erasure Point** $P_{\text{erase}}$ ($\text{High}_{t-1} - \delta$ for Gap Up; $\text{Low}_{t-1} + \delta$ for Gap Down), where price would trade completely back through the gap into yesterday's range.
                    3. Protocol A2 — Extreme Overextended RTH Gap Pullback-to-Support Continuation (`G_t > G_extreme`, pp. 262–264, Fig. 4.114):
                       - Context: When a market gaps unusually far above $\text{High}_{t-1}$ (or below $\text{Low}_{t-1}$), responsive traders almost always enter early to partially narrow the gap during the first 30–60 minutes (`A/B` periods), making immediate `09:30 ET` market entries vulnerable to deep pullback heat (`p. 262`).
                       - Trigger:
                         a. Wait during the early responsive counter-rotation (`A/B` periods).
                         b. Verify that the responsive pullback **wanes and holds above the Gap Erasure Point** ($\text{Low}_{\text{A,B}} > \text{High}_{t-1}$ for Gap Up; $\text{High}_{\text{A,B}} < \text{Low}_{t-1}$ for Gap Down) before the first-hour gap-fill clock expires (`10:30 ET`).
                         c. Enter in the direction of the gap as soon as the 30-minute rotation resumes with the initiative gap trend (first higher 30m high / upward Range Extension after the pullback).
                       - Protective Stop (`p. 264`): Place stop at the **Gap Erasure Point** $P_{\text{erase}}$ ($\text{High}_{t-1}$ / $\text{Low}_{t-1}$).
                    4. Protocol A3 — First-Hour Gap-Fill Rejection & Value-Area Re-Entry Flip (`pp. 85, 265, Figs. 4.14, 4.115`):
                       - Trigger: Market gaps outside `Range_{t-1}`, fails to generate an `Open-Drive`, fills the entire gap ($P \le \text{High}_{t-1}$ on Gap Up; $P \ge \text{Low}_{t-1}$ on Gap Down) within the **first 30–60 minutes (`A/B` periods)**, and builds **double TPO prints** back inside `[VAL_{t-1}, VAH_{t-1}]`.
                       - Action: Cover any gap-continuation position immediately at $P_{\text{erase}}$ and enter in the **opposite (gap-fade) direction** targeting the opposite boundary of `VA_{t-1}` / `Range_{t-1}` (`Method 1B.2` Case 3B & `Method 4B.51A`).

                    Part B — Scheduled-News 2 x 2 x 2 Expectation-Reaction Matrix (pp. 269–275, Figs. 4.119–4.120, Table p. 274; Ch. 7, p. 329):
                    1. Pre-Announcement Hygiene (`p. 269, 274`, cross-ref `Method 5B.34`):
                       - Stand aside / balance inventory prior to major scheduled macro announcements (CPI, PPI, NFP, GDP, FOMC), recording three pre-release inputs:
                         (i) **Direction of Major Auction** (`Major_Dir in {Up, Down}` from Layer 1 `1B.3–1B.4`);
                         (ii) **Consensus News Expectation / Release Surprise** (`News_Signal in {Bullish, Bearish}`);
                         (iii) **Recent Structural Reference Levels** (`Bracket/Balance High & Low`, `PDH/PDL`).
                    2. Post-Release 8-Scenario Classification (`Table p. 274 / pdf p. 294`, observing post-release `Day_Dir in {Up, Down}`):
                       - **Row 1:** `Major_Dir = Up` | `News = Bearish` | `Day_Dir = Up` $\implies$ **Market Performance: VERY STRONG** (*"What could have happened and didn't"*, `p. 329`: market shrugged off bearish news and rallied -> aggressive OTF buyer control; **BUY** breakout/continuation!).
                       - **Row 2:** `Major_Dir = Up` | `News = Bearish` | `Day_Dir = Down` $\implies$ **Market Performance: Neutral, Expected** (normal corrective dip on bearish news inside uptrend; monitor lower support references for responsive buying).
                       - **Row 3:** `Major_Dir = Up` | `News = Bullish` | `Day_Dir = Up` $\implies$ **Market Performance: Strong** (`Fig. 4.120` p. 274*: bullish news + upward `Open-Drive` breaking out of multi-day balance -> **BUY** trend continuation).
                       - **Row 4:** `Major_Dir = Up` | `News = Bullish` | `Day_Dir = Down` $\implies$ **Market Performance: VERY WEAK** (`Fig. 4.119`: bullish news failed to lift market -> OTF sellers used the bullish print to distribute/liquidate; **SHORT** once prior reference support breaks!).
                       - **Row 5:** `Major_Dir = Down` | `News = Bearish` | `Day_Dir = Up` $\implies$ **Market Performance: VERY STRONG** (bearish news failed to push market lower -> major short-covering / OTF bottom reversal; **BUY**!).
                       - **Row 6:** `Major_Dir = Down` | `News = Bearish` | `Day_Dir = Down` $\implies$ **Market Performance: Weak** (downtrend continuation; **SHORT**).
                       - **Row 7:** `Major_Dir = Down` | `News = Bullish` | `Day_Dir = Up` $\implies$ **Market Performance: Neutral, Expected** (expected short-covering bounce inside downtrend; monitor overhead resistance for `P`-shape stall `1B.1`).
                       - **Row 8:** `Major_Dir = Down` | `News = Bullish` | `Day_Dir = Down` $\implies$ **Market Performance: VERY WEAK** (market shrugged off bullish news and sold off anyway -> aggressive OTF seller control; **SHORT**!).
Timeframes it applies to:
                    First 30–60 minutes of RTH (`09:30–10:30 ET`, `A` and `B` periods) held to `16:00 ET` close (or multi-day swing on news breakouts out of balance).
Inputs needed:      Prior-day RTH `[Low_{t-1}, VAL_{t-1}, VAH_{t-1}, High_{t-1}]`, `09:30 ET` `Open_t`, 1-minute / 30-minute TPO bars (`A, B, C`), trailing `ATR_20`, scheduled macro release calendar (CPI, PPI, NFP, GDP, FOMC), and Layer 1 `Major_Dir` (`1B.3–1B.4`).
Parameters the author leaves open:
                    Threshold $G_{\text{extreme}}$ separating a Moderate RTH Gap (`Protocol A1`) from an Extreme Overextended RTH Gap (`Protocol A2`, e.g., $G_t > 0.50 \times \text{ATR}_{20}$), and how to proxy `News_Signal in {Bullish, Bearish}` when Bloomberg consensus surprise data is unavailable (e.g., direction of the initial `08:30–08:35 ET` futures/pre-market impulse vs the `09:30–10:30 ET` RTH response!).
How the author says to confirm it:
                    - Confirm Gap Continuation (`Protocols A1 & A2`) by verifying that the gap remains **unfilled at `10:30 ET`** (the First-Hour Gap-Fill Clock, `p. 260`) and that a single-print tail or morning `IB` breakout develops in the gap direction.
                    - Confirm News Matrix signals (`Rows 1, 3, 4, 5, 6, 8`) by checking whether the post-news move breaks and accepts outside a multi-day balance reference level (`pp. 270–274, Figs. 4.119–4.120`).
Author's claimed result, if any:
                    Qualitative auction laws (`p. 260` First-Hour Gap-Fill Clock; `pp. 329–330` Gap-Size Continuation Paradox; `p. 274` 8-Scenario News Matrix) illustrated on Treasury Bonds (`Figures 4.113–4.115, 4.119–4.120`) and S&P 500 (`Ch. 7, pp. 307–308, 329–330`) (`author's claim, unverified`).
How it could be measured:
                    On `spy_1m_2016_2023_panel.parquet` (`2,012` days, `2016–2019` design -> `2020–2023` confirm):
                    1. Identify all strict RTH gaps ($\text{Open}_t > \text{High}_{t-1}$ or $\text{Open}_t < \text{Low}_{t-1}$) and test Dalton's two empirical laws directly on SPY:
                       - (a) **First-Hour Gap-Fill Clock (`p. 260`):** Plot the empirical hazard rate of gap fills by 30-minute bucket (`09:30–10:00`, `10:00–10:30`, `10:30–11:00`, ..., `15:30–16:00 ET`) and measure rest-of-day continuation drift once a gap survives past `10:30 ET`!
                       - (b) **Gap-Size Continuation Paradox (`pp. 329–330`):** Partition RTH gaps into tertiles/quartiles by normalized gap size $G_t = \text{Gap}_t / \text{ATR}_{20}$ and verify whether same-day gap-fill rates decrease monotonically with gap size!
                    2. Benchmark `Protocol A1` (Moderate Gap + `A`-period Drive), `Protocol A2` (Extreme Gap + Pullback holding Gap Erasure Point), and `Protocol A3` (First-Hour Gap Fill + Double-TPO VA Re-Entry Flip).
                    3. On scheduled CPI/PPI/NFP/FOMC days (`4B.1`), classify the `08:30 ET` pre-market surprise direction (`Open_t - Close_{t-1}`) vs `09:30–10:30 ET` RTH reaction (`Close_{10:30} - Open_t`) across `Major_Dir in {Up, Down}` to test the 8-row News Matrix (`p. 274`).
Conflicts:          DIRECT RECONCILIATION WITH ROUND 1 GAP-FADE FAILURE & CHAN (`4B.22` / `4B.26`):
                    1. Explains why Round 1's unconditional gap fade failed on SPY: (a) Round 1 measured gaps from prior close (`Close_{t-1}`) rather than Dalton's strict RTH range (`High_{t-1}` / `Low_{t-1}`, `p. 318`), mixing in-range overnight noise with true out-of-balance gaps; and (b) by Dalton's Gap-Size Paradox (`pp. 329–330`), larger true RTH gaps trap longer-timeframe inventory and **continue** rather than fill, especially once they hold past the first hour (`10:30 ET`, `p. 260`)!
                    2. Complements Chan's `4B.22` (Buy-on-Gap mean reversion when `VIX > 35` inside an uptrend) and `4B.26` (Opening Gap Breakout when `VIX <= 35`) by adding the **exact `10:00/10:30 ET` First-Hour Gap-Hold vs Double-TPO VA Re-Entry discriminator** and the **Gap Erasure Stop ($\text{High}_{t-1} / \text{Low}_{t-1}$)**.
```
