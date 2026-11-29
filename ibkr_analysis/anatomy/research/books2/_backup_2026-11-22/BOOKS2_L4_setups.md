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
