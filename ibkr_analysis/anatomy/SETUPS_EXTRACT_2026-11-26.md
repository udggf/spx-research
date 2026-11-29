# Extracted SPY / SPX / ES Setups from Books and Overnight-Session Papers (2026-11-26)

- **Brief:** `D:\0dte\ibkr_analysis\anatomy\PROMPT_ANTIGRAVITY_2026-11-26_book-setups_v1.md`
- **Date:** 2026-11-26
- **Total Setups Extracted:** **132** across **12 accessed primary sources** (4 complete books + 8 full peer-reviewed paper PDFs); **1 book** and **3 papers** explicitly marked **`NOT ACCESSED`** (zero rules or numbers reconstructed from memory or summaries).
- **Verification:** All 132 setup blocks verified programmatically for 100% presence of all 16 schema fields. Visual image/SVG/scanned-page inspection performed on Fisher (*The Logical Trader* Appendix Table A.5, all 26 Macro ACD scoring charts, printed Index SVGs, S&P charts) and Larry Williams (40 scanned PDF pages with tables and System Writer printouts) to preserve exact printed book page numbers and flag print errata.

---

## Sources Accessed vs. NOT ACCESSED & Setup Counts

| Order | Source | Status | Setups Extracted | ID Range |
|---|---|---|---:|---|
| 1 | Mark B. Fisher, *The Logical Trader: Applying a Method to the Madness* (Wiley, 2002; EPUB + rendered SVG/JPG charts & Index) | **ACCESSED** | 33 | `FISHER-ACD-01` – `FISHER-ACD-33` |
| 2 | Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st Ed. (Wiley, 1999; 254-pp PDF + 40 scanned table/printout pages visually read) | **ACCESSED** | 29 | `WILLIAMS-01` – `WILLIAMS-29` |
| 3 | John F. Carter, *Mastering the Trade*, 2nd Ed. (McGraw-Hill, 2012; EPUB with 460 printed page anchors) | **ACCESSED** | 26 | `CARTER-01` – `CARTER-26` |
| 4 | Linda Bradford Raschke, *Trading Sardines* (2019; EPUB, 58 chapters; *Street Smarts* 1995 duplicates excluded) | **ACCESSED** | 14 | `RASCHKE-TS-01` – `RASCHKE-TS-14` |
| 5 | Perry J. Kaufman, *Trading Systems and Methods* (6th ed.) | **NOT ACCESSED** | 0 | — |
| 6a | Boyarchenko, Larsen & Whelan, *The Overnight Drift* (NY Fed SR 917, rev. Aug 2022 / RFS 2023; 98-pp PDF) | **ACCESSED** | 8 | `PAPER-ON-01` – `PAPER-ON-08` |
| 6b | Bondarenko & Muravyev, *Market Return Around the Clock: A Puzzle* (NFA 2020 WP / JFQA 2023; 59-pp PDF) | **ACCESSED** | 4 | `PAPER-ON-09` – `PAPER-ON-12` |
| 6c | Lou, Polk & Skouras, *A Tug of War: Overnight Versus Intraday Expected Returns* (JFE 2019 / LSE MS; 52-pp PDF) | **ACCESSED** | 5 | `PAPER-ON-13` – `PAPER-ON-17` |
| 6d | Heston, Korajczyk & Sadka, *Intraday Patterns in the Cross-section of Stock Returns* (JF 2010 / arXiv:1005.3535; 29-pp PDF) | **ACCESSED** | 2 | `PAPER-ON-18` – `PAPER-ON-19` |
| 6e | Lucca & Moench, *The Pre-FOMC Announcement Drift* (NY Fed SR 512 / JF 2015; 63-pp PDF) | **ACCESSED** | 2 | `PAPER-ON-20` – `PAPER-ON-21` |
| 6f | Baltussen, Da, Lammers & Martens, *Hedging Demand and Market Intraday Momentum* (JFE 142, 2021; 27-pp PDF) | **ACCESSED** | 4 | `PAPER-ON-22` – `PAPER-ON-25` |
| 6g | Hendershott, Livdan & Rösch, *Asset Pricing: A Tale of Night and Day* (JFE 138, 2020; 28-pp PDF) | **ACCESSED** | 2 | `PAPER-ON-26` – `PAPER-ON-27` |
| 6h | Bogousslavsky, *The Cross-Section of Intraday and Overnight Returns* (JMP 2016 / JFE 2021; 56-pp PDF) | **ACCESSED** | 3 | `PAPER-ON-28` – `PAPER-ON-30` |
| 6i | Cliff, Cooper & Gulen (2008), *Like Night and Day* (plus Gao et al. 2018; Kelly & Clark 2011) | **NOT ACCESSED** | 0 | — |
| **TOTAL** | **12 Accessed Sources (4 Books + 8 Papers)** | | **132** | |

## Complete Inventory of Setups Marked `needs data we lack`

Every setup below explicitly flags `needs data we lack` for either its core signal or an optional filter/variant (47 setups total across all 132):

| ID | Name | Inputs / Missing Data Note |
|---|---|---|
| `FISHER-ACD-31` | Markets That Don't Meet the Call (Overnight Globex vs. RTH Open Failure) | ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); Daily bars SPY (for 9-day or 20-day high/low check); optional economic/news release timesta |
| `FISHER-ACD-32` | Daily Sentiment Index (DSI) Divergence Gap Trade | Daily bars SPY (O, H, L, C); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); **Daily Sentiment Index (DSI, 0–100 scale, trade-futures.com)  |
| `FISHER-ACD-33` | Good News / Bad Action (and Bad News / Good Action) | RTH minute bars SPY 2016-2025 (09:30-16:00 NY); Daily bars SPY; **fundamental news / earnings / macro surprise events and pre-open expected opening call — needs data we lack** |
| `WILLIAMS-06` | S&P 500 Three-Day Swing Volatility Breakout with T-Bond Filter (and TDW Combo) | Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 / ES futures 1-minute; **U.S. Treasury Bond futures daily closes — needs data we lack** |
| `WILLIAMS-20` | S&P 500 Greatest Swing Value (GSV) Breakout with Bond Filter, 6-Day Overextension, and TDW | Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 / ES futures 1-minute; **U.S. Treasury Bond futures daily closes — needs data we lack** |
| `WILLIAMS-22` | S&P 500 Monday GSV Breakout Following Friday Down Close + Bond Uptrend | Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 / ES futures 1-minute; **U.S. Treasury Bond futures daily closes — needs data we lack** |
| `WILLIAMS-24` | Will-Spread S&P 500 Intraday System (Standalone & First-of-Month Filter) | RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (aggregated to 30-min bars); **intraday 30-minute U.S. T-Bill or T-Bond futures prices — needs data we lack** |
| `WILLIAMS-25` | S&P 500 First Trading Day of the Month Buy (Base, Target-Month, and Bond-Filtered) | Daily bars SPY: O, H, L, C; ES futures 1-minute (for intraday stop checks after entry day). **Optional Bond-uptrend filter variant (p. 149) requires U.S. Treasury Bond futures dail |
| `WILLIAMS-27` | S&P 500 Buy on 14-Day T-Bond Channel Breakout (Bond Exit, S&P Exit, and 1/1 Bailout Variants) | Daily bars SPY: O, H, L, C; ES futures 1-minute (for intraday stop checks); **U.S. Treasury Bond futures daily highs, lows, and closes — needs data we lack** |
| `CARTER-01` | The Opening Gap Play (Gap Fade) | ES futures 1-minute, full 24-hour session (sliced to cash-hours gap chart 09:30–16:15 NY); RTH minute bars SPY; Daily bars SPY; VIX daily close; **needs data we lack** for the opti |
| `CARTER-03` | Multipivot Levels — Trending Day Pullback Play | ES futures 1-minute, full 24-hour session (for 24h daily H/L/C, weekly H/L/C, monthly H/L/C); RTH minute bars SPY; **needs data we lack** if ES 5-minute contract volume (`> 25,000` |
| `CARTER-04` | Multipivot Levels — Choppy Day Fade Play | ES futures 1-minute, full 24-hour session; **needs data we lack** if ES 5-minute contract volume (`< 25,000` contracts) is absent from ES data; bonus `$TICK ±1,000` confluence vari |
| `CARTER-06` | Tick Fades (Extreme $TICK Fade) | ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: real-time/intraday NYSE `$TICK` bar highs and lows (not close-only line charts, p. 126) |
| `CARTER-07` | "Going With" the $TICK (Zero-Line Pullback Trend Play) | ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: intraday 1-minute NYSE `$TICK` (and 8- and 21-period EMAs of 1-minute `$TICK`), plus ES 5-mi |
| `CARTER-08` | Daily Closing $TRIN Extreme Next-Day Reversal | Daily bars SPY; ES futures 1-minute, full 24-hour session; **needs data we lack**: daily closing NYSE Arms Index (`$TRIN`) |
| `CARTER-09` | $TIKI Program Opposing-Signal Fade | ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: intraday Dow 30 tick index (`$TIKI`) with high/low bar alerts at `±26`, `±28`, `±30` |
| `CARTER-10` | Intraday Market Internals Directional Filter, $VOLSPD Late-Day Signal & $TICK ±800/±1,000 Exit Overlay | ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: intraday NYSE `$TICK`, NYSE `$TRIN`, Nasdaq `$TRINQ`, CBOE combined equity/index put/call ra |
| `CARTER-11` | Daily $VIX Upper Bollinger Band Panic Reversal | VIX daily close; Daily bars SPY (for the intraday 5-minute `$VIX` breakout/breakdown variant on p. 149: **needs data we lack** — 5-minute intraday VIX) |
| `CARTER-13` | The Squeeze (TTM Squeeze) — Intraday Setup | ES futures 1-minute, full 24-hour session (resampled to 5-min primary, or 1-, 2-, 15-min); RTH minute bars SPY (including 39-min bars = 10 bars/day for SPY/stocks, p. 246); **needs |
| `CARTER-15` | Scalper Alerts (Three Consecutive Closes Reversal) | ES futures 1-minute, full 24-hour session (for 5-, 15-, 60-min, and daily ES); Daily bars SPY; **needs data we lack** for the tick-chart variants (233-tick and 987-tick ES bars, 14 |
| `CARTER-17` | The Ping-Pong Play (200 / 500 SMA Dynamic Channel) | RTH minute bars SPY (note: Carter uses 24-hour pre/postmarket 2-minute stock bars for SMA calculation — **needs data we lack** for pre/postmarket SPY equity bars, though ES 24-hour |
| `CARTER-19` | Box Plays (Four-Test Horizontal Consolidation Breakout) | ES futures 1-minute, full 24-hour session (if adapted to ES despite author's warning; author's actual market is currencies — **needs data we lack** for FX pairs) |
| `CARTER-21` | Delta Divergence (Aggressive Bid/Ask Volume Reversal) | **needs data we lack**: real-time trade-level volume traded at/above ask minus volume traded at/below bid (bid/ask volume delta histogram) |
| `CARTER-23` | TTM Momentum & TTM Trigger "Crossover" Play (Single-Chart & Multi-Time-Frame) | ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: exact mathematical definitions of the proprietary `TTM Momentum` (slow and fast buy/sell bar |
| `CARTER-24` | TTM Momentum & TTM Trigger "Trigger-Reversal" Play (Single-Chart & Multi-Time-Frame) | ES futures 1-minute, full 24-hour session; RTH minute bars SPY; Daily bars SPY; **needs data we lack**: proprietary `TTM Momentum` and `TTM Trigger` indicator formulas are not disc |
| `CARTER-26` | Six-Point Unretraced ES Move Fade ("Uncle Point" Play) | ES futures 1-minute, full 24-hour session |
| `RASCHKE-TS-02` | NYSE TICK Stall Bounce (and Post-2001 Momentum Shift) | RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); **NYSE TICK (`needs data we lack`)**; opt |
| `RASCHKE-TS-05` | Program 1 Consolidation-Day Spike Fade (Post-Big-Move, Pre-Event, or Light-Volume Day) | RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); Daily bars SPY (prior-day range / N-day r |
| `RASCHKE-TS-06` | Multi-ROC Max-Min Volatility Model (Long / Short Index Straddles) | Daily bars SPY (close prices to compute multiple N-period rates of change); **historical SPY/SPX option chain / straddle prices (`needs data we lack` for exact option straddle P&L  |
| `PAPER-ON-02` | Buy-the-Dip Conditional Overnight Drift (`BtD` — Negative Closing Order Imbalance Reversal) | ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute); **needs data we lack**: tick-by-tick trades matched to top-of-book bid/ask quotes to compute closing relative sig |
| `PAPER-ON-03` | Volatility-Amplified Closing Order Imbalance Reversal (`RSV_close < 0` x Closing VIX) | ES futures 1-minute, full 24-hour session; VIX daily close (paper samples VIX at 16:15 ET); **needs data we lack**: tick-by-tick ES signed order flow for `RSV_close` (15:15–16:15 E |
| `PAPER-ON-04` | Daylight Saving Time (DST) Shifted Asian and European Open Reversal Windows | ES futures 1-minute, full 24-hour session; U.S. and European DST calendar dates; **needs data we lack**: tick-level `RSV_close` (15:15–16:15 ET) for the conditional order-imbalance |
| `PAPER-ON-08` | Overnight VIX Futures (`VX`) European-Open Drop and Asian-Session Rebound (and ES-Imbalance-Predicted `VX` Moves) | **needs data we lack**: intraday VIX futures (`VX`) quotes/bars (and tick-level closing ES signed volume `ES SV_close` 15:15–16:15 ET for the conditional variant); our glossary onl |
| `PAPER-ON-10` | Conditional EU-Open Long (Filtered by Prior U.S. Return, VIX Shock vs 5-Day Avg, Pre-EU Asian Volatility/Volume, and Weekday) | ES futures 1-minute, full 24-hour session (for prior U.S. return and 18:00–23:30 ET Asian realized volatility); VIX daily close (for VIX level and VIX relative to 5-day moving aver |
| `PAPER-ON-12` | VIX Futures (`VX`) Around-the-Clock Cycle (Long Asia 18:00–23:30 ET, Short EU-Open 23:30–03:30 ET, Short U.S. Close 14:00–16:15 ET) | **needs data we lack**: intraday VIX futures (`VX`) 1-minute bars/quotes (our glossary only has daily VIX close) |
| `PAPER-ON-14` | Overnight-Only Execution of Time-Series Momentum (TSMOM) on Equity Index Futures | Daily bars SPY / ES futures 1-minute (for single-index S&P 500 variant: trailing 12-month return sign and daily open/close 30-min VWAP); **needs data we lack for the full 22-index  |
| `PAPER-ON-15` | Cross-Sectional Overnight and Intraday Return Persistence and Cross-Period Reversal | **needs data we lack**: cross-sectional panel of individual U.S. stocks (CRSP + TAQ 09:30–10:00 VWAP, close, market cap, share price) |
| `PAPER-ON-16` | Cross-Sectional Factor Anomaly Overnight-Only vs Intraday-Only Execution Split | **needs data we lack**: individual U.S. stock panel (returns, prices, 09:30–10:00 VWAP, market cap, Compustat fundamentals, IBES earnings surprises, SIC industries) |
| `PAPER-ON-17` | Tug-of-War Spread Factor Timing Predictor | **needs data we lack**: monthly overnight and intraday returns of the 11 cross-sectional equity factor portfolios (plus short interest & characteristic spread controls) |
| `PAPER-ON-18` | Cross-Sectional Same-Half-Hour Daily Periodicity Continuation (Lags 1 to 40 Trading Days) | **needs data we lack**: cross-sectional panel of individual NYSE / S&P 500 stocks at 30-minute RTH intervals (transaction or quote-midpoint prices); cross-sectional sort subtracts  |
| `PAPER-ON-19` | Short-Term Intraday Reversal (< 60-Minute Quote-Midpoint Resiliency at Lag 1; Nondaily Lags 1–12 Reversal on Trade Prices) | **needs data we lack**: cross-sectional panel of individual NYSE stocks at 30-minute intervals (bid, ask, midpoint, and transaction prices) |
| `PAPER-ON-21` | Conditional Pre-FOMC Drift Scaled by Lagged VIX (T-2 Close) and Trailing 8-Meeting Pre-FOMC Moving Average (`MA8`) | RTH minute bars SPY / ES futures 1-minute; VIX daily close (at T-2 close); scheduled FOMC calendar; **optional yield-curve Slope factor (`needs data we lack`)**: 1–5 year zero-coup |
| `PAPER-ON-25` | Negative Option Market Maker Net Gamma Exposure (`NGE < 0`) Amplified Intraday Momentum | RTH minute bars SPY / ES futures 1-minute; **needs data we lack**: full-sample S&P 500 index option open interest and option gammas across strikes/expirations to compute daily Net  |
| `PAPER-ON-26` | Cross-Sectional "Bet on Beta" Overnight and "Bet Against Beta" Intraday | **needs data we lack**: cross-sectional panel of individual U.S. stocks (CRSP daily open and close prices to estimate rolling 12-month night betas and form beta-sorted portfolios) |
| `PAPER-ON-27` | U.S. Treasury Futures Day-Positive / Night-Negative Return Pattern | **needs data we lack**: intraday 5-year and 10-year U.S. Treasury futures midquote prices (not in our SPY/ES/VIX glossary) |
| `PAPER-ON-29` | Cross-Sectional Size and Illiquidity Last-Half-Hour Surge (15:30–16:00 ET) vs First-Half-Hour Reversal (09:35–10:00 ET) | **needs data we lack**: cross-sectional panel of individual U.S. stocks (market cap, Amihud illiquidity, and 30-min quote-midpoint returns) |
| `PAPER-ON-30` | Cross-Sectional Mispricing Anomalies (`IVOL`, `Gross Profitability`, `Net Stock Issues`, `Accruals`) Intraday Accrual vs Overnight & Closing-Half-Hour Reversal (and `Momentum` Overnight-Only Accrual) | **needs data we lack**: cross-sectional panel of individual U.S. stocks (returns, 30-min quote midpoints, idiosyncratic volatility, gross profitability, net stock issues, accruals, |

---
## Source 1: Mark B. Fisher, *The Logical Trader: Applying a Method to the Madness* (Wiley, 2002)

*(Note on proprietary/undisclosed items omitted from the rule blocks below: Fisher references an undisclosed proprietary volatility formula for calculating fixed A and C point differentials (p. 14), a proprietary computer-generated monthly Change in Trend calendar based on 15+ years of data with no published algorithm (pp. 151–152, Tables A.6–A.8 pp. 223t–224t, Glossary p. 240), and a proprietary `$ Risk` cross-asset sizing column on daily pivot sheets (pp. 185, 221t, 227t). Where Fisher publishes explicit S&P 500, Nasdaq, or stock A/C/opening-range figures in the text, charts, or Appendix Table A.5 (p. 222t), those exact numbers are reported verbatim below.)*

---

### FISHER-ACD-01
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 1, pp. 10–16, 18–23; Chapter 8, pp. 194–196, 200–202; Appendix Table A.5, p. 222t
- name: Point A Opening-Range Breakout (A-Up / A-Down)
- market & period the author used: S&P 500 futures, Nasdaq 100 futures, energy/commodity futures (crude oil, natural gas, unleaded gasoline, gold, coffee), currencies, and U.S. equities; examples span 2000–2001 (author states ~20 years of personal use and ~15 years of teaching)
- timeframe: intraday
- session window (New York time): S&P 500 futures trading hours 09:30–16:15 NY with 15-minute opening range 09:30–09:45 NY (Table A.5, p. 222t; Figs 1.14 & 3.2, pp. 32i, 58i); U.S. equities trading hours 09:30–16:00 NY with 20-minute opening range 09:30–09:50 NY (p. 10; Figs 4.4–4.26, pp. 85i–96i); entries after opening range closes until end of session
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market must have sufficient liquidity and intraday volatility (pp. 3, 34).
  2. Define the Opening Range (`OR_low`, `OR_high`) over a fixed opening interval in the instrument's domicile market: 15 minutes (09:30–09:45 NY) for S&P 500 and Nasdaq futures (Table A.5, p. 222t); 20 minutes (09:30–09:50 NY) for U.S. stocks, or first 20 minutes of active trading after a delayed open (p. 10); 5 to 30 minutes for commodities depending on horizon (p. 10).
  3. Compute `A_up = OR_high + A_val` and `A_down = OR_low - A_val`. Author's published values (Table A.5, p. 222t): S&P 500 futures `A_val = 2.00` index points (at ~1150–1350 index level); Nasdaq futures `A_val = 17.5` points; stocks use a stock-specific volatility-based dollar/cent value (e.g., MSFT $0.47, CSCO $0.31, JPM $0.33, YHOO $0.27–$1.79 in Ch 4 figures).
  4. Only one Point A can be established per session: once A-up is confirmed, no A-down can occur that day, and vice versa (p. 15).
  5. Time-confirmation filter: price must trade at or above `A_up` (or at or below `A_down`) for at least half the opening-range duration (`7.5` minutes for a 15-minute S&P OR; `10` minutes for a 20-minute stock OR; `2.5` minutes for a 5-minute commodity OR) (pp. 14, 19–20).
- trigger and direction: Go long upon confirmation of A-up (price sustains at or above `OR_high + A_val` for `0.5 * OR_minutes`); go short upon confirmation of A-down (price sustains at or below `OR_low - A_val` for `0.5 * OR_minutes`).
- entry price / time rule: Enter immediately after the `0.5 * OR_minutes` time confirmation completes at or beyond the Point A price level (e.g., long 1 tick above A-up or at market once time threshold is met, p. 16).
- stop rule: Point B, defined as the opposite boundary of the opening range — exit long if price trades below `OR_low`; exit short if price trades above `OR_high` (pp. 15–16, 246). Bias becomes neutral at Point B.
- target / exit rule: No fixed profit target given; hold intraday while price stays on the favorable side of the opening range (or trail with intraday reference points / rolling pivot range if carrying multi-day).
- time exit: Maximum time stop — if price does not move in the expected direction within a duration equal to `1x` the opening range (e.g., 15 minutes for a 15-min OR; p. 19; Midterm Q9 p. 110 cites 40 minutes = `2x` a 20-min OR), liquidate immediately; otherwise exit at session close (16:00 NY for SPY / 16:15 NY for ES) unless carried overnight under Macro ACD rules.
- variants the author gives: (a) Floor-scalper RN variant (pp. 194–196): 1-minute opening range on second-month crude oil with wider A-value (`15` cents vs standard `8` cents); (b) Trader Dove variant (pp. 201–202): 30-minute opening range entering directly on breakout through `OR_high` or `OR_low` with zero A-value offset; (c) Trader Vernon variant (p. 200–201): 20- or 30-minute OR used as daily bias filter for longer-term signals.
- author's stated results (label as claims; numbers, sample size, years): Author's claim: in volatile markets, a 10-minute opening range marks the session high or low 17%–23% of the time (vs 1/16 = 6.25% under random walk across 32 ten-minute bars), and a 5-minute opening range marks the high or low 15%–18% of the time (vs 1/32 = 3.125% across 64 five-minute bars), summarized as roughly 20% of the time (pp. 11–13, 248); no sample size, ticker list, or years given for this statistic. Author's claim: of ~4,000 people taught over ~15 years, ~1,000 implemented ACD and ~100 make over $750,000/year, with a 40%–50% success rate vs 10%–15% baseline (p. 3); no audited backtest statistics provided.
- inferred numbers: None for S&P 500 2001 parameters (`OR = 15 min`, `A = 2.00` points). For SPY or modern ES levels, `A_val` is not given as a percentage formula; Fisher's `2.00` points on S&P ~1200–1350 equates to ~0.15%–0.17% of index price `[inferred only if scaling Fisher's 2001 fixed points to 2016–2025 prices, because Fisher withholds his proprietary volatility formula]`.
- ambiguities: (1) Whether the `0.5 * OR_minutes` time confirmation requires uninterrupted consecutive ticks/minutes at or beyond A, or cumulative time spent at or beyond A. (2) Exact scaling of `A_val` over time as SPY/ES price and volatility regimes change (Fisher states A values are based on proprietary volatility measurements and updated periodically, p. 14). (3) Whether Point B stop triggers on a 1-tick breach beyond OR or a close beyond OR (text says trades below `OR_low` / above `OR_high`, pp. 15–16). (4) Maximum time stop is stated as `1x` OR duration on p. 19 (`15` min on p. 33) vs `2x` OR duration (`40` min for 20-min OR in Midterm Q9 p. 110, and `2x` OR in Ch 3 p. 72 & Ch 6 p. 147).

---

### FISHER-ACD-02
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 1, pp. 16–20, 22–24; Midterm, pp. 109–111; Appendix Table A.5, p. 222t; Glossary, pp. 240, 246
- name: Point C Intraday Reversal (C-Up / C-Down)
- market & period the author used: S&P 500 futures, Nasdaq 100 futures, unleaded gasoline, crude oil, sugar, and U.S. equities (e.g., BRCM Mar 1, 2001; unleaded gas May 29, 2001; Table A.5 Dec 2001)
- timeframe: intraday
- session window (New York time): S&P 500 futures 09:30–16:15 NY (OR 09:30–09:45 NY); U.S. equities 09:30–16:00 NY (OR 09:30–09:50 NY); Point C occurs after an earlier confirmed Point A and reversal through the opening range
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. A valid Point A (confirmed for at least `0.5 * OR_minutes`) must have already occurred earlier in the same session (pp. 16, 240).
  2. Price must subsequently reverse and trade through the opening range (triggering Point B neutral bias; Midterm Next-17 Q1 confirms no Point C without a prior B signal, pp. 110, 112).
  3. Compute Point C on the opposite side of the opening range from Point A: if A-up occurred, `C_down = OR_low - C_val`; if A-down occurred, `C_up = OR_high + C_val` (pp. 16–17).
  4. Author's published `C_val`: for S&P 500 futures, `C_val = 1.50` index points (note: smaller than `A_val = 2.00`, Table A.5 p. 222t and Fig 1.14 p. 32i); for Nasdaq futures, `C_val = 20.5` points (vs `A_val = 17.5`, Table A.5 p. 222t); for ALL stocks, `C_val` equals `A_val` (pp. 16, 23, 111, 240).
  5. Time-confirmation filter: price must trade at or beyond Point C for at least half the opening-range duration (`7.5` minutes for S&P 15-min OR; `10` minutes for 20-min stock OR) (pp. 17, 20, 23).
- trigger and direction: If A-up occurred earlier, go short upon confirmation of C-down (`price <= OR_low - C_val` sustained for `0.5 * OR_minutes`); if A-down occurred earlier, go long upon confirmation of C-up (`price >= OR_high + C_val` sustained for `0.5 * OR_minutes`).
- entry price / time rule: Enter upon completion of the `0.5 * OR_minutes` time confirmation at or beyond Point C.
- stop rule: Point D, set 1 tick beyond the opposite edge of the opening range — for C-down short, stop is `OR_high + 1 tick`; for C-up long, stop is `OR_low - 1 tick` (p. 17, Figs 1.4–1.5 p. 18i). Once Point D is triggered, stop trading that instrument for the rest of the session (p. 246).
- target / exit rule: No fixed profit target given; hold into session close (or carry overnight if a late-day Point C through the pivot occurs, see FISHER-ACD-16).
- time exit: Maximum time stop of `1x` to `2x` OR duration if price stalls without moving favorably (pp. 19, 32–33); otherwise exit at session close.
- variants the author gives: Combined with daily pivot range (see FISHER-ACD-15 and FISHER-ACD-16); trader RIBI uses Point C primarily as a bailout stop for wrong-way positions (p. 199).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: Point C is a strong crossover signal that rarely occurs; anecdotal single-day examples shown for unleaded gasoline (May 29, 2001, Fig 1.8) and BRCM (Mar 1, 2001, Fig 1.9); no aggregate win rate or sample statistics given.
- inferred numbers: None for S&P 2001 values (`C_val = 1.50` points, `OR = 15 min`). Scaling `C_val` to SPY or 2016–2025 ES is not given (same proprietary volatility-scaling note as FISHER-ACD-01).
- ambiguities: (1) Same consecutive-vs-cumulative ambiguity on the `0.5 * OR_minutes` hold timer. (2) For SPY ETF vs ES futures: Fisher specifies `C_val = A_val` for stocks (p. 16) vs `C_val = 1.50, A_val = 2.00` for S&P 500 futures (Table A.5, p. 222t) — a coder testing SPY must choose whether to treat SPY under the stock convention (`C = A`, 20-min OR) or the S&P futures convention (`C = 0.75 * A`, 15-min OR).

---

### FISHER-ACD-03
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 1, pp. 24–28, Figs 1.10–1.12 pp. 25i–26i; Glossary, p. 241
- name: Failed Point A (Rubber Band Trade)
- market & period the author used: Crude oil futures and generic Commodity Z (hypothetical/illustrative examples, 2001–2002)
- timeframe: intraday
- session window (New York time): After opening range completes (09:45 NY for ES 15-min OR; 09:50 NY for SPY 20-min OR) through RTH close
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. No confirmed Point A has occurred yet in the session (p. 27).
  2. Price stretches outside the opening range toward `A_up` (or `A_down`) and fails to confirm it via one of two modes (p. 241): (a) approaches within a few ticks (e.g., 1 tick short of `A_up` or `A_down`) without touching it and reverses quickly, OR (b) touches/pierces `A_up` (or `A_down`) but stays there for strictly less than `0.5 * OR_minutes` before reversing sharply back toward/into the opening range.
  3. Price exhibits rapid snap-back reversal away from the failed Point A level (pp. 24–26).
- trigger and direction: Go short just below the snap-back point after a failed A-up (without waiting for A-down); go long just above the snap-back point after a failed A-down (without waiting for A-up) (pp. 24–26, 28).
- entry price / time rule: Enter immediately once the snap-back acceleration away from the failed A level is observed (illustrated as 3–5 ticks below A-up in crude oil examples: short 20.73 vs A-up 20.78, or short 14.46 vs A-up 14.50 after touching 14.49, pp. 25, 28).
- stop rule: Price stop at the failed Point A level (`A_up` for shorts; `A_down` for longs) (pp. 25–26, 28).
- target / exit rule: Hold as price accelerates through and beyond the opposite edge of the opening range; once price has broken through the opening range, exit if it subsequently trades back into the opening range (p. 26). No fixed numerical profit target given.
- time exit: Exit if the market does not begin accelerating in the anticipated direction within `2x` the opening-range duration (explicit example on p. 25: 5-minute OR -> exit if no downside acceleration within 10 minutes); otherwise exit by session close.
- variants the author gives: Failed A against or within the daily pivot range (higher conviction, stop placed beyond pivot range — see FISHER-ACD-14).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: reward potential far outweighs the small tick risk (illustrative examples risk 4–5 ticks for 20–126 ticks, pp. 25–28); no empirical sample size, years, or win rate given.
- inferred numbers: None; note that the exact proximity threshold (how close price must get to A without touching it) and exact snap-back entry offset are not quantified as a universal formula.
- ambiguities: (1) How close price must come to `A_up` / `A_down` to count as a non-touching failed A (examples show 1 tick short, pp. 24–28; Ch 4 Fig 4.17 MSFT failed A-up approaches within ~$0.25 of A-up). (2) Whether price must re-enter the opening range before entry (Glossary p. 241 says reverses and trades back into the opening range, whereas Ch 1 pp. 25, 28 enters between the snap-back point and the top of the opening range before re-entering OR). (3) Exact definition of downside or upside acceleration for entry confirmation and the `2x` OR time stop.

---

### FISHER-ACD-04
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 1, pp. 28–30, Fig 1.13 p. 29i; Chapter 8, p. 200
- name: ACD Reference-Point Pullback (Buy the Dip / Sell the Rally)
- market & period the author used: Generic commodity/futures examples (2001–2002) and Vernon's commodities/stocks/currencies day trading
- timeframe: intraday
- session window (New York time): After confirmed Point A and initial excursion, through RTH close (09:45–16:15 NY for ES; 09:50–16:00 NY for SPY)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. A confirmed Point A has already been established earlier in the day (A-up for bullish bias; A-down for bearish bias) (p. 30).
  2. Price has NOT violated Point B (for A-up, price has remained above `OR_low`; for A-down, price has remained below `OR_high`) (p. 30).
  3. After an initial favorable move away from Point A, price pulls back below `A_up` (for longs) while staying above `OR_low`, or rallies above `A_down` (for shorts) while staying below `OR_high`.
  4. Price must establish a local turning point and begin moving back in the Point A direction (buy the bounce after a pullback low forms; sell the turn down after a rally high stalls — never catch a falling knife) (p. 30).
- trigger and direction: Go long after price bounces off a pullback low above `OR_low` following a confirmed A-up; go short after price turns lower from a rally high below `OR_high` following a confirmed A-down.
- entry price / time rule: Enter on the bounce off the local dip low (for longs) or 1 tick below the stall high (for shorts, e.g., stall at 20.38 -> short 20.37, p. 30).
- stop rule: Point B — exit long at `OR_low`; exit short at `OR_high` (p. 30); local pullback extreme also cited as secondary reference point (p. 30).
- target / exit rule: Not given; intraday discretionary profit-taking or hold until session close.
- time exit: Session close (plus general ACD time-stop principle if trade stagnates).
- variants the author gives: Trader RN (p. 195) counter-scalps bounces off intraday extremes back to the A-down level and re-shorts at the A-down price.
- author's stated results (label as claims; numbers, sample size, years): Not given (illustrative examples only).
- inferred numbers: None; the exact bounce/turn confirmation size (number of ticks or bars) is not given.
- ambiguities: (1) Exact mechanical definition of forming a local pullback low and bouncing, or stalling at a rally high and turning down (number of bars or ticks required). (2) Whether stop should be placed at the pullback extreme or at the opposite edge of the opening range (both are referenced on p. 30, with Point B explicitly specified as the stop).

---

### FISHER-ACD-05
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 1, pp. 31–33, Fig 1.14 p. 32i; Chapter 4, Fig 4.15 p. 91i; Glossary, p. 242
- name: Failed Point C Fade (Good A Up, Failed C Down / Good A Down, Failed C Up)
- market & period the author used: March S&P 500 futures (Jan 22, 2001 — Fig 1.14 & Fig 4.15) and crude oil futures example
- timeframe: intraday
- session window (New York time): S&P 500 futures 09:30–16:15 NY (OR 09:30–09:45 NY; Jan 22, 2001 example confirmed A-up at 10:07 NY and touched failed C-down at 13:42 NY)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market confirms a Point A earlier in the day (e.g., March S&P futures Jan 22, 2001: `OR = 1346.00–1351.50`, `A_val = 2.00`, `A_up = 1353.50` confirmed on 3rd 15-min bar at 10:07 NY).
  2. Market later reverses through the opening range and approaches or touches the opposite Point C level (`C_down = OR_low - C_val`; in S&P Jan 22, 2001, `C_val = 1.50`, `C_down = 1344.50` touched at 13:42 NY).
  3. Price fails to sustain trading at or beyond Point C for `0.5 * OR_minutes` (`7.5` minutes for S&P 15-min OR) and snaps back toward the opening range (pp. 31–32, 242).
- trigger and direction: Go long just above the failed C-down bounce (after prior confirmed A-up); go short just below the failed C-up snap-back (after prior confirmed A-down) (p. 31).
- entry price / time rule: Enter immediately after price bounces away from the failed Point C level without completing the `0.5 * OR_minutes` confirmation.
- stop rule: Point C price level (`C_down` for longs; `C_up` for shorts) (p. 31).
- target / exit rule: Ride reversal back toward and through the opening range (no fixed target price given; S&P example closed at 1351.30–1359 near top/above OR).
- time exit: Explicit maximum time stop equal to `1x` the opening-range duration: on S&P 500 with a 15-minute OR, if price just sits sideways and fails to move higher within `15` minutes of entry, exit immediately (p. 33). Otherwise exit at session close.
- variants the author gives: Failed C coinciding with the daily pivot range (the Treacherous Trade — see FISHER-ACD-18).
- author's stated results (label as claims; numbers, sample size, years): Single illustrative S&P 500 futures chart (Jan 22, 2001, Fig 1.14); no aggregate backtest statistics given.
- inferred numbers: None for S&P 2001 values (`OR = 15 min`, `A = 2.00`, `C = 1.50`, half-OR hold = `7.5 min`, time stop = `15 min`); exact tick/bar bounce threshold for entering off failed C is not given.
- ambiguities: (1) Fig 1.14 box prints `Opening Range: 1346.00-1351.50 (9:30-9:50)` while the chart x-axis shows 15-minute bars `9:30-9:45` and text on pp. 31–33 explicitly states a 15-minute OR and `7.5`-minute half-OR timer (consistent with Table A.5 p. 222t). (2) Exact tick/bar confirmation needed to declare a bounce off Point C before entry.

---

### FISHER-ACD-06
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 35–43, Figs 2.1 & 2.3 pp. 40i, 42i; Chapter 8, pp. 196, 202; Glossary, p. 241
- name: Daily Pivot Range Bounce (Fade)
- market & period the author used: Hypothetical U.S. stock examples (Stock X, Stock XYZ), crude oil, and Nasdaq futures (RN example Nov 2001, p. 196)
- timeframe: intraday
- session window (New York time): RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute today's Daily Pivot Range from prior trading day's `H_prev`, `L_prev`, `C_prev` (pp. 37–38, 241):
     - `P = (H_prev + L_prev + C_prev) / 3`
     - `M = (H_prev + L_prev) / 2`
     - `diff = abs(P - M)`
     - `PR_low = P - diff`, `PR_high = P + diff`
  2. Determine tone from prior close vs pivot range: bullish if `C_prev > PR_high` (PR acts as support); bearish if `C_prev < PR_low` (PR acts as resistance); neutral if inside PR (pp. 38–39).
  3. For bullish fade: market opens above `PR_high`, trades down to near or touching `PR_high` without penetrating through the pivot range, and snaps back higher (e.g., PR 35.00–35.20, low 35.22, bounces to 35.25, p. 39).
  4. For bearish fade: market opens below `PR_low`, trades up to near or touching `PR_low` without penetrating through the pivot range, and reverses lower (e.g., PR 44.72–44.80, touches 44.72, reverses to 44.71–44.69, p. 41).
  5. While price trades inside `[PR_low, PR_high]`, wait (neutral zone, p. 42).
- trigger and direction: Go long when price snaps back upward off support `PR_high`; go short when price reverses downward off resistance `PR_low`.
- entry price / time rule: Enter on immediate reversal ticks after price fails to penetrate the near edge of the daily pivot range (pp. 39, 41).
- stop rule: Opposite boundary of the daily pivot range — stop below `PR_low` for longs; stop above `PR_high` for shorts (pp. 39, 41).
- target / exit rule: No fixed profit target given; hold intraday (or until session close).
- time exit: Session close; also general pivot time rule (Ch 3, p. 62): if price later enters and sits inside the pivot range for longer than `3x` the opening-range duration, the pivot is invalidated for the day -> exit.
- variants the author gives: Trader RN variant (p. 196): when opening range sits immediately below the daily pivot range (e.g., crude oil OR 25.15–25.20 vs PR 25.22–25.28; Nasdaq open 1615 vs pivot 1622 before Thanksgiving 2001), short immediately expecting the pivot to mark the high of the day, risking to `PR_high`.
- author's stated results (label as claims; numbers, sample size, years): Author's claim: Nasdaq futures example before Thanksgiving 2001 settled 73.50 points lower with pivot as high of day (p. 196); no systematic backtest or sample statistics given.
- inferred numbers: None; exact proximity tolerance to `PR_high` / `PR_low` and reversal tick count are not defined numerically.
- ambiguities: (1) How close price must approach `PR_high` / `PR_low` (example shows 2 cents away on a $35 stock, or exact touch at 44.72). (2) Exact tick/bar rule defining a snap-back reversal. (3) For ES futures, whether prior-day `H/L/C` uses RTH (09:30–16:15) or full 24h Globex session (Fisher's 2001 pit data used regular pit session H/L/settlement, Table A.4 p. 220t).

---

### FISHER-ACD-07
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 35–44, Figs 2.2, 2.5, 2.6 pp. 41i, 43i, 44i; Chapter 3, p. 62
- name: Daily Pivot Range Breakout
- market & period the author used: Hypothetical U.S. stock examples (Stock X, Stock XYZ) and natural gas futures (Aug 7, 2001, Fig 2.6)
- timeframe: intraday
- session window (New York time): RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute Daily Pivot Range `[PR_low, PR_high]` from prior day's `H_prev, L_prev, C_prev`: `P = (H_prev + L_prev + C_prev)/3`, `diff = abs(P - (H_prev + L_prev)/2)`, `PR_low = P - diff`, `PR_high = P + diff` (pp. 37–38).
  2. Do not trade while price is inside `[PR_low, PR_high]` (neutral zone, p. 42).
  3. Time invalidation filter (Ch 3, p. 62): price must NOT linger inside `[PR_low, PR_high]` for longer than `3x` the opening-range duration (e.g., `45` minutes for a 15-min S&P OR; `60` minutes for a 20-min stock OR; `30` minutes for a 10-min OR). If it stays inside longer than `3x` OR, the daily pivot is invalidated for the day.
  4. Market slices cleanly through the pivot range from one side to the other (from above `PR_high` down through `PR_low`, or from below `PR_low` up through `PR_high`) (pp. 40, 42–43).
- trigger and direction: Go short when price breaks cleanly below `PR_low` after entering from above; go long when price breaks cleanly above `PR_high` after entering from below (pp. 40, 42–43).
- entry price / time rule: Enter 1 tick beyond the far boundary of the pivot range (`PR_low - 1 tick` for short; `PR_high + 1 tick` for long; e.g., PR 44.72–44.80 -> long at 44.81, p. 42).
- stop rule: Opposite boundary of the daily pivot range — stop above `PR_high` for short; stop below `PR_low` for long (pp. 40, 42).
- target / exit rule: No fixed profit target given; hold into session close for momentum follow-through (p. 43).
- time exit: Exit if price stagnates or re-enters and sits inside the pivot range beyond `3x` OR duration (p. 62); otherwise exit at session close.
- variants the author gives: Combined with Point A or Point C breakouts for higher conviction (see FISHER-ACD-13 and FISHER-ACD-15); trader Dove variant (p. 202): after a gap down below prior day's low that rallies back into prior day's range, go long targeting the daily pivot range.
- author's stated results (label as claims; numbers, sample size, years): Single illustrative natural gas chart (Aug 7, 2001, Fig 2.6); no systematic performance metrics given.
- inferred numbers: None.
- ambiguities: (1) Whether a 1-tick break beyond `PR_high` / `PR_low` suffices or whether a bar close / time-hold filter is required (text says trades below 35.00 / trades 44.81, pp. 40, 42, while Fig 2.6 shows 20-minute bars closing below PR). (2) What happens when `PR_low == PR_high` (i.e., `C_prev == (H_prev + L_prev)/2`, zero width pivot range — see FISHER-ACD-08).

---

### FISHER-ACD-08
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 44–46, Fig 2.7 p. 45i; Chapter 3, Scenario 3 p. 74; Glossary, pp. 247–248
- name: Small (Narrow) Daily Pivot Range Volatility Expansion
- market & period the author used: September crude oil futures (June 25–28, 2001, Fig 2.7; also crude oil Scenario 3, p. 74)
- timeframe: daily
- session window (New York time): Computed after prior session close; applied across the next RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (prior-day H, L, C, N-day ranges); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Prior trading day exhibited a normal daily trading range (`H_prev - L_prev`, e.g., $0.36 vs $0.42 prior day in crude oil example, p. 45).
  2. Today's daily pivot range width (`PR_high - PR_low = 2 * abs(P - M)`) is unusually narrow (example on p. 45: `2` cents wide after a `36`-cent daily range, i.e., ~5.6% of prior day's range, compared with `6` and `9` cents on prior two days; Scenario 3 p. 74: `2` cents wide `27.09–27.11`).
- trigger and direction: Non-directional volatility expansion forecast — trade breakouts in the direction of today's opening gap, Point A breakout (FISHER-ACD-01), or Pivot First-Hour High/Low (FISHER-ACD-17) anticipating a much wider-than-normal daily range (p. 45, 74).
- entry price / time rule: Not standalone — acts as a regime filter/catalyst paired with ACD breakout entries (Point A, gap break, or Pivot First-Hour High/Low).
- stop rule: Use the paired ACD entry's stop rule (Point B or opposite side of narrow pivot range).
- target / exit rule: Expect a larger-than-normal daily trading range (example: $1.12 daily range vs prior $0.36–$0.42 range, p. 45); hold trend into session close.
- time exit: Session close.
- variants the author gives: Combined with Pivot First-Hour High/Low (Ch 3 Scenario 3, p. 74).
- author's stated results (label as claims; numbers, sample size, years): Single crude oil example (June 27, 2001: $0.02 pivot width led to $1.12 daily range vs $0.36 prior day, p. 45); no systematic sample statistics given.
- inferred numbers: No universal numerical cutoff for an unusually narrow pivot range is given; the book's example has `PR_width / (H_prev - L_prev) = 0.02 / 0.36 = 0.056` (`<= 6%` of prior day's range, or bottom decile of rolling `PR_width` `[inferred if coding a threshold, as Fisher gives only a qualitative description of narrowness plus the 2-cent vs 6–9-cent example]`).
- ambiguities: (1) Exact quantitative definition of a normal daily trading range and a very narrow daily pivot range (absolute vs ratio to `H_prev - L_prev` or ATR). (2) Direction is not specified by the narrow pivot alone; requires pairing with a directional trigger (gap, Point A, or pivot breakout).

---

### FISHER-ACD-09
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 44–46, Fig 2.7 p. 45i; Chapter 7, p. 182; Appendix Table A.15, pp. 235t–236t; Glossary, pp. 245–246
- name: Pivot on Gap Day (Untouched Daily Pivot Support / Resistance)
- market & period the author used: September crude oil futures (June 27, 2001, Fig 2.7), crude oil (1990 Gulf War, p. 182), crude oil & natural gas (April 18, 2001, Table A.15 pp. 235t–236t)
- timeframe: multi-day
- session window (New York time): RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES); level persists across subsequent days/weeks
- inputs needed: Daily bars SPY (O, H, L, C, prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute day `t`'s daily pivot range `[PR_low_t, PR_high_t]` from day `t-1`'s `H, L, C`.
  2. On day `t`, the market gaps open strictly below `PR_low_t` (gap down) OR strictly above `PR_high_t` (gap up).
  3. Throughout the entire session on day `t`, price NEVER trades into `[PR_low_t, PR_high_t]` (i.e., `H_t < PR_low_t` for a gap-down pivot on gap day; `L_t > PR_high_t` for a gap-up pivot on gap day) (p. 45, Glossary p. 245).
- trigger and direction: On any subsequent day/week when price returns to test `[PR_low_t, PR_high_t]`: treat a gap-down pivot-on-gap level as major overhead resistance (fade/short rejection or cover longs; p. 45) and a gap-up pivot-on-gap level as major underlying support (buy bounce or cover shorts, as Fisher did in 1990 Gulf War crude oil, p. 182).
- entry price / time rule: Enter on bounce/rejection when price approaches the stored pivot-on-gap zone in future sessions (or use as profit target / cover zone for existing trades, p. 182).
- stop rule: Not explicitly given for standalone entry (by pivot-range symmetry, opposite edge of the stored pivot-on-gap range `[inferred from Ch 2 pivot stop rule, pp. 39–42]`).
- target / exit rule: Not given.
- time exit: Level remains active over subsequent days or weeks (p. 45); no exact expiration day count given.
- variants the author gives: Used as a profit-taking / reversal zone for intraday shorts reaching a prior gap-up pivot-on-gap support (p. 182).
- author's stated results (label as claims; numbers, sample size, years): Anecdotal examples in crude oil (June 2001 & 1990 Gulf War); no systematic statistics given.
- inferred numbers: Expiration window for stored pivot-on-gap zones (e.g., until filled/penetrated, or N weeks) is not given.
- ambiguities: (1) Whether a pivot-on-gap level is deactivated after its first touch/fill or remains valid for a fixed number of weeks. (2) Whether to fade the touch or trade a breakout through it (Ch 2 p. 45 specifies expecting significant resistance/support, without detailing exact entry/stop mechanics).

---

### FISHER-ACD-10
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 47–49, Fig 2.9 p. 49i; Chapter 6, pp. 133–137, Fig 6.1 p. 136i; Appendix Table A.12, p. 229t; Glossary, pp. 247–248
- name: Three-Day (N-Day) Rolling Pivot Range (RPR) Entry & Trailing Stop
- market & period the author used: June unleaded gasoline futures (May 11–21, 2001, Fig 2.9 & Fig 6.1), S&P 500 & Nasdaq futures (Table A.12 Dec 12, 2001, p. 229t), crude oil, stocks
- timeframe: multi-day
- session window (New York time): Calculated daily after session close; monitored during RTH (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (H, L, C over rolling N days); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Choose a fixed rolling window `N` trading days and never change it mid-trade: standard `N = 3` days (pp. 47–48, Table A.12 p. 229t); `N = 2` to `3` days for short-term traders extending a trade by 1–2 days; `N = 5` to `6` days for longer-term traders (p. 134); `N = 4` also illustrated (p. 135).
  2. Using the most recent `N` completed trading days (`t-N` through `t-1`), compute:
     - `H_N = max(H_{t-N..t-1})`, `L_N = min(L_{t-N..t-1})`, `C_N = C_{t-1}` (settlement of the Nth/most recent day, p. 47; verified against S&P Dec 7–11, 2001 in Table A.12 p. 229t: `3D High = 1165.50`, `3D Low = 1133.50`, `3D Settle = 1136.50`, `3D Piv = 1145.17`, `+/- = 4.33`, `3D Pivot Box = 1140.84–1149.50`).
     - `RPR_P = (H_N + L_N + C_N) / 3`, `RPR_diff = abs(RPR_P - (H_N + L_N)/2)`, `RPR_low = RPR_P - RPR_diff`, `RPR_high = RPR_P + RPR_diff`.
  3. On each new trading day, drop the oldest day and add the newest day.
- trigger and direction: (a) Entry: go long when price breaks above `RPR_high` (often confirmed with an intraday A-up); go short when price breaks below `RPR_low` (often confirmed with an intraday A-down) (pp. 47–48, 135, 137). (b) Trailing stop / reversal exit: exit long if price penetrates below `RPR_low` OR if price stalls sideways and the rising RPR catches up to and crosses above price; exit short if price penetrates above `RPR_high` OR if price stalls sideways and the falling RPR catches up to and crosses below price (pp. 47–48, 135–136).
- entry price / time rule: Enter on intraday penetration of `RPR_high` (long) or `RPR_low` (short), optionally waiting for intraday Point A confirmation (p. 48).
- stop rule: Protective/trailing stop just below `RPR_low` for longs and just above `RPR_high` for shorts (p. 47).
- target / exit rule: Trail position using updated daily RPR until either price breaks the opposite boundary of RPR or RPR catches up to stalled price (and optionally reverse direction on the RPR break, p. 137).
- time exit: None fixed; author notes trades can last several days up to 1–3 weeks on parabolic moves (pp. 47, 136).
- variants the author gives: `N = 2–3` days (short-term), `N = 4` days (crude oil example p. 135), `N = 5–6` days (longer-term, p. 134); also used as the longer-term trailing exit for Trend Reversal Trades (Ch 6, p. 148).
- author's stated results (label as claims; numbers, sample size, years): Single unleaded gasoline example (May 11–21, 2001: short below ~1.070 RPR / 1.051 A-down rode down near 0.95, reversed long May 17 above RPR / 1.0010 A-up, pp. 48, 137); no aggregate statistics given.
- inferred numbers: None (exact S&P 3-day formula verified directly on Table A.12, p. 229t).
- ambiguities: (1) Whether the stop/catch-up exit triggers intraday on a 1-tick breach of `RPR_low` / `RPR_high` or on a daily close beyond RPR (the text notes breaking above the rolling pivot range early in the day, p. 137, implying intraday monitoring). (2) Exact rule for the rolling pivot catching up when price is inside `[RPR_low, RPR_high]` vs strictly crossing to the far side (p. 135 triggers exit once the rolling pivot reaches the market price or crosses to its other side).

---

### FISHER-ACD-11
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 49–51, Figs 2.10–2.11 p. 51i; Chapter 3, pp. 60–61, 65, 76; Midterm Q11 & Q14, pp. 109–111; Appendix Tables A.3 & A.13, pp. 207t–219t, 230t–232t; Glossary, pp. 244, 246
- name: Plus Day / Minus Day 30-Trading-Day Cycle
- market & period the author used: Crude oil (including Aug 1, 1990 example, p. 76), natural gas (Midterm Q11), S&P 500 & Nasdaq futures (tracked daily in Appendix Table A.3, p. 207t), U.S. equities (Table A.13, pp. 230t–232t)
- timeframe: daily
- session window (New York time): Evaluated at end of opening range (09:45 NY for ES; 09:50 NY for SPY) and held into RTH close (16:00 NY for SPY; 16:15 NY for ES)
- inputs needed: Daily bars SPY (O, H, L, C over >= 31 trading days); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Classify every historical trading day `k` against its own daily pivot range `[PR_low_k, PR_high_k]` (pp. 49–50, 111, 244, 246):
     - **Plus Day (`+1`)**: `OR_high_k < PR_low_k` (opening range entirely below pivot range) AND `C_k > PR_high_k` (close above pivot range) — written by Fisher as `Opening Range < Pivot Range < Close`.
     - **Minus Day (`-1`)**: `OR_low_k > PR_high_k` (opening range entirely above pivot range) AND `C_k < PR_low_k` (close below pivot range) — written by Fisher as `Opening Range > Pivot Range > Close`.
     - **Zero Day (`0`)**: all other days.
  2. Look back exactly **30 trading days** (`t - 30`, counting trading sessions excluding weekends/holidays, including half-days, p. 97).
  3. Alignment condition at today's open (mandatory, p. 50):
     - For bullish bias: day `t - 30` was a **Plus Day** (and a volatile session, p. 50) AND today's opening range opens **below** today's daily pivot range (`OR_high_t < PR_low_t`). If today opens above the pivot range, the Plus Day cycle does NOT line up (no signal).
     - For bearish bias: day `t - 30` was a **Minus Day** (and a volatile session) AND today's opening range opens **above** today's daily pivot range (`OR_low_t > PR_high_t`).
- trigger and direction: Bullish bias expecting price to rally through and close above today's pivot range (long when paired with A-up through pivot, failed A-down, or C-up through pivot, pp. 60–61, 65, 76); bearish bias expecting price to drop through and close below today's pivot range (short when paired with A-down through pivot, failed A-up, or C-down through pivot).
- entry price / time rule: Used primarily as a high-conviction directional filter and size multiplier (e.g., 2x–3x normal contracts, p. 61) alongside an intraday ACD trigger (Point A through pivot, Failed A, or Point C); if tested standalone, enter on open/OR completion once alignment holds `[inferred for standalone testing]`.
- stop rule: Stop of the paired ACD trigger (opposite edge of daily pivot range or Point B); no standalone stop specified.
- target / exit rule: Expect settlement on the far side of today's daily pivot range (above `PR_high` for Plus Day; below `PR_low` for Minus Day) (p. 50).
- time exit: Session close (16:00 NY for SPY; 16:15 NY for ES).
- variants the author gives: Appendix Tables A.3 & A.13 (pp. 207t–219t, 230t–232t) also track rolling `12 Day Cum +/-` and `30 Day Cum +/-` cumulative sums of Plus/Minus days (rules for trading those cumulative sums are not specified in the text).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: statistically significant tendency for a volatile Plus or Minus day to repeat 30 trading days later when opening alignment holds (p. 50); anecdotal Aug 1, 1990 crude oil trade cited (pp. 76–78); no sample size or win rate published.
- inferred numbers: Threshold for what makes day `t - 30` a volatile session is not given (p. 50).
- ambiguities: (1) Text on p. 49–50 initially writes `open < pivot < close`, whereas formula graphics (pp. 49–50), Midterm Q14 (p. 111), and Glossary (pp. 244, 246) explicitly define it using the **Opening Range** (`Opening Range < Pivot Range < Close`), which requires clarifying whether strict inequality applies to `OR_high < PR_low` or only the open price vs pivot midpoint. (2) Exact definition of a volatile session 30 trading days ago.

---

### FISHER-ACD-12
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 2, pp. 46–47, 52–54, Figs 2.8 & 2.12 pp. 46i, 53i; Appendix Tables A.1, A.2 & A.11, pp. 205t, 206t, 228t; Glossary, p. 247
- name: Longer-Term Half-Year Pivot Range Breakout (First Two Weeks of January / July)
- market & period the author used: Natural gas futures (Jan–Jul 2001, Fig 2.12), S&P 500 & Nasdaq futures & 29 commodities (Table A.2 Jan 2001, p. 206t), 38 U.S. equities (Table A.11 July 2001, p. 228t); sugar futures May–Aug 2001 for First Trading Day of Month (Fig 2.8)
- timeframe: multi-day
- session window (New York time): Daily/weekly bars over H1 (mid-January through last trading day of June) and H2 (mid-July through last trading day of December)
- inputs needed: Daily bars SPY (H, L, C); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. For H1 (January–June): take the highest high (`H_2w`), lowest low (`L_2w`), and final trading day's close (`C_2w`) of the **first two weeks of January** (e.g., S&P March contract in Table A.2 p. 206t: Jan 3 high 1370.00, Jan 8 low 1287.50, Jan 12 close 1330.30 -> `Pivot Low = 1328.75`, `Pivot High = 1329.78`).
  2. For H2 (July–December): reset at mid-year using the **first two weeks of July** (e.g., Table A.11 p. 228t uses July 2–13, 2001).
  3. Compute the 2-week pivot range `[PR2w_low, PR2w_high]` via the standard pivot formula: `P = (H_2w + L_2w + C_2w)/3`, `diff = abs(P - (H_2w + L_2w)/2)`.
  4. Compute long-term breakout levels `A_up_LT` and `A_down_LT` using a long-term A-value (example in Ch 2 p. 52: natural gas uses `200` ticks vs daily `15–20` ticks, added/subtracted from the 2-week pivot range; note conflict with Table A.11 equities p. 228t, which adds/subtracts the stock's A-value from `H_2w` / `L_2w`!).
- trigger and direction: Go long when price trades above `A_up_LT`; go short when price trades below `A_down_LT` (pp. 52–53).
- entry price / time rule: Enter upon penetration of `A_up_LT` or `A_down_LT` after the 2-week reference window closes (example enters on 3rd weekly bar of January, p. 53).
- stop rule: Opposite boundary of the 2-week pivot range — exit long if price trades below `PR2w_low`; exit short if price trades above `PR2w_high` (p. 54).
- target / exit rule: Hold trend until the half-year cycle ends or stop is hit (p. 54).
- time exit: Last trading day of June (for H1 trades) or last trading day of December (for H2 trades), when the market resets (pp. 53–54).
- variants the author gives: **First Trading Day of the Month** (pp. 46–47, Fig 2.8 p. 46i, Table A.1 p. 205t, Table A.15 pp. 235t–238t): the first trading day of each calendar month is stated to mark the monthly high or low at a statistically significant frequency; Fisher publishes each commodity's (including S&P 500 and Nasdaq) first-trading-day H/L/C and daily pivot range as a monthly reference level, though without specifying a separate mechanical entry/stop rule.
- author's stated results (label as claims; numbers, sample size, years): Single natural gas example (Jan–Jun 2001: short at 8.450 held to 3.200 on June 30, p. 53); four consecutive months of 2001 sugar futures shown for First Trading Day of Month (Fig 2.8); no multi-year backtest or S&P results given.
- inferred numbers: Long-term A-value for S&P 500 / SPY is not given (only natural gas `200` ticks = ~10x–13x its daily A-value, p. 52, and individual stock daily A-values in Table A.11, p. 228t).
- ambiguities: (1) Major internal discrepancy between Ch 2 p. 52–53 (`A_up_LT = PR2w_high + A_LT`, `A_down_LT = PR2w_low - A_LT`) and Appendix Table A.11 p. 228t (`A_up = H_2w + A_val`, `A_down = L_2w - A_val`). (2) Exact definition of the first two weeks (first 10 trading days vs first two calendar Monday–Friday weeks; Table A.2 uses Jan 2–12 = 9 trading days, Table A.11 uses July 2–13 = 9 trading days excluding July 4). (3) No long-term time-hold duration (half of 2 weeks?) is specified for confirming `A_up_LT` / `A_down_LT`.

---

### FISHER-ACD-13
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, pp. 55–62, 65, Figs 3.1–3.3 pp. 56i, 58i, 59i; Midterm Q17 & Next-17 Q6, pp. 110–112; Glossary, p. 246
- name: Good Point A Through the Pivot
- market & period the author used: S&P 500 futures (July 17, 2001, Fig 3.2 p. 58i), crude oil, and generic commodities (Commodity X, Commodity B)
- timeframe: intraday
- session window (New York time): S&P 500 futures 09:30–16:15 NY (OR 09:30–09:45 NY); U.S. equities 09:30–16:00 NY (OR 09:30–09:50 NY)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute Opening Range (`OR_low`, `OR_high`), `A_up = OR_high + A_val`, `A_down = OR_low - A_val`, and prior-day Daily Pivot Range `[PR_low, PR_high]` (S&P 500 July 17, 2001 example, p. 57 & Fig 3.2: `OR = 1203.50–1208.80` 09:30–09:45 NY, `A_val = 2.00`, `A_up = 1210.80`, `PR = 1212.14–1215.40`).
  2. Daily pivot range sits near, encompasses, or lies directly beyond Point A in the breakout direction (pp. 55–59).
  3. Market confirms Point A (sustains at/beyond A for `0.5 * OR_minutes`) AND penetrates completely through the daily pivot range (`price > PR_high` for long; `price < PR_low` for short). Explicit S&P rule (p. 57): if `PR` sits above `A_up` (or below `A_down`), wait on the sidelines until price breaks through the far side of `PR` as well.
  4. Pivot time-invalidation filter (p. 62): price must NOT stall inside `[PR_low, PR_high]` for longer than `3x` the opening-range duration (`45` min for 15-min S&P OR; `60` min for 20-min stock OR).
- trigger and direction: Go long when both A-up is confirmed and price trades above `PR_high`; go short when both A-down is confirmed and price trades below `PR_low` (pp. 56–59, 65).
- entry price / time rule: Enter at `max(A_up, PR_high)` (long) or `min(A_down, PR_low)` (short) once both A-confirmation and pivot penetration are satisfied. Author recommends increasing position size (e.g., 2.5x normal size for equal dollar risk due to tighter stop, p. 60).
- stop rule: Tighter stop at the opposite edge of the **daily pivot range** instead of Point B — directly below `PR_low` for longs; directly above `PR_high` for shorts (pp. 56, 59, 65, 111).
- target / exit rule: No fixed profit target given; hold intraday into session close.
- time exit: Exit immediately if price fails to move within the ACD time stop or sits inside the pivot range longer than `3x` OR duration (pp. 62, 65); otherwise exit at session close.
- variants the author gives: Layered with 30-trading-day Plus/Minus Day alignment (FISHER-ACD-11) for maximum position size (2x–3x contracts, pp. 60–61).
- author's stated results (label as claims; numbers, sample size, years): Single S&P 500 futures chart (July 17, 2001: broke above PR 1215.40 midday and closed near highs at 1220.50, p. 57 & Fig 3.2); no aggregate statistics given.
- inferred numbers: None (same `A_val` scaling caveat for modern ES/SPY as FISHER-ACD-01).
- ambiguities: (1) When `PR` sits slightly beyond `A_up` (as in S&P July 17, 2001), Fisher does not specify whether price must also hold above `PR_high` for `0.5 * OR_minutes` or whether penetrating `PR_high` after an earlier confirmed A-up triggers immediately. (2) Exact distance defining when a pivot range is close enough above A-up so as to require waiting vs far enough away to trade plain Point A.

---

### FISHER-ACD-14
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, pp. 62–65, Figs 3.4–3.5 pp. 63i, 64i; Midterm Q18, pp. 110–111; Glossary, pp. 241–242
- name: Failed Point A Against / Within the Pivot
- market & period the author used: Generic commodity examples (Commodity C, Commodity D, 2001–2002)
- timeframe: intraday
- session window (New York time): After opening range completes (09:45 NY for ES; 09:50 NY for SPY) through RTH close; author emphasizes high quality when occurring early in the session in a trending market (p. 64)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute Opening Range, `A_up` / `A_down`, and Daily Pivot Range `[PR_low, PR_high]`.
  2. Point A lies within, adjacent to, or just beyond the daily pivot range (e.g., `A_up` inside `[PR_low, PR_high]`, pp. 62–63).
  3. Price moves into or against the daily pivot range toward Point A, fails to reach Point A or fails to hold at Point A for `0.5 * OR_minutes`, and snaps back sharply away from the pivot range (pp. 62–64).
- trigger and direction: Go short on the snap-back after a failed A-up against/within the pivot range; go long on the snap-back after a failed A-down against/within the pivot range (pp. 63–65).
- entry price / time rule: Enter immediately at the snap-back price reversing out of the pivot/A zone (e.g., short 20.19 after failing short of 20.20 A-up inside 20.15–20.25 PR, p. 62; long 20.51 after bouncing off 20.49 inside 20.40–20.50 PR short of 20.47 A-down, p. 63).
- stop rule: 1 tick beyond the far boundary of the daily pivot range — `PR_high + 1 tick` for shorts (e.g., 20.26 vs PR high 20.25, p. 62); `PR_low - 1 tick` for longs (pp. 63, 65).
- target / exit rule: No fixed profit target given; hold intraday for reversal move across the opening range.
- time exit: Time stop (if market fails to move favorably within trading time frame, exit, p. 65); otherwise session close.
- variants the author gives: Strongest when occurring early in the session in the direction of the prevailing multi-day uptrend/downtrend (e.g., early failed A-down in an uptrend) AND/OR combined with a matching 30-trading-day Plus/Minus Day (pp. 64–65).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: low-risk, high-conviction trade (p. 64, Midterm Q18 p. 111); no empirical sample statistics given.
- inferred numbers: None; exact proximity/snap-back threshold is not quantified.
- ambiguities: (1) Same proximity and snap-back definition ambiguity as FISHER-ACD-03. (2) Stop placement is described as `PR_low - 1 tick` on pp. 63, 65, while p. 64 also informally mentions risking only a few ticks back to the failed A-down level — coder must pick `PR_low - 1 tick` (the explicit summary rule on p. 65) vs `A_down`.

---

### FISHER-ACD-15
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, pp. 66–69, 79–81, Figs 3.6–3.7 pp. 67i, 69i; Chapter 7, pp. 177–179; Glossary, p. 246
- name: Point C Through the Pivot (Point C Pivot Trade)
- market & period the author used: Hypothetical U.S. stock (Stock XYZ), heating oil futures (Dec 29, 1989, pp. 79–81), sugar futures (~1991, pp. 177–179)
- timeframe: intraday
- session window (New York time): RTH session after opening range and prior confirmed Point A (09:45–16:15 NY for ES; 09:50–16:00 NY for SPY)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. For bullish Point C Pivot (all 3 required, p. 66): (a) Opening range is strictly below the daily pivot range (`OR_high < PR_low`); (b) market confirms an A-down earlier in the session; (c) market rallies back through the opening range, confirms C-up (`price >= OR_high + C_val` for `0.5 * OR_minutes`), AND breaks completely above `PR_high`.
  2. For bearish Point C Pivot (all 3 required, p. 66): (a) Opening range is strictly above the daily pivot range (`OR_low > PR_high`); (b) market confirms an A-up earlier in the session; (c) market sells off through the opening range, confirms C-down (`price <= OR_low - C_val` for `0.5 * OR_minutes`), AND breaks completely below `PR_low`.
  3. Point C lies within or adjacent to the daily pivot range (pp. 67–68).
- trigger and direction: Go long at/above `max(C_up, PR_high)` once C-up is confirmed and `PR_high` is penetrated; go short at/below `min(C_down, PR_low)` once C-down is confirmed and `PR_low` is penetrated (pp. 67–69).
- entry price / time rule: Enter immediately upon confirmation of Point C and penetration through the far boundary of the daily pivot range; author recommends maximizing position size (pp. 66–68).
- stop rule: Opposite boundary of the **daily pivot range** instead of Point D — directly below `PR_low` for longs; directly above `PR_high` for shorts (pp. 67–69, 246).
- target / exit rule: No fixed profit target given; hold into session close (or carry overnight if occurring late in the day — see FISHER-ACD-16).
- time exit: Session close (unless converted to overnight hold under FISHER-ACD-16).
- variants the author gives: Combining daily pivot range with 3-day rolling pivot range (sugar futures example, p. 178: C-down through both daily PR and 3-day RPR); Late-day overnight variant (FISHER-ACD-16).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: rare, infrequent setup that typically yields a large move (p. 66); anecdotal trades cited in heating oil (Dec 29, 1989: bought 0.9950, rose to 1.50 before exchange capped at 1.10, pp. 79–81) and sugar (short ~12:30, dropped 40–50 points before 13:45 close, p. 178); no aggregate statistics given.
- inferred numbers: None.
- ambiguities: (1) Whether Point C must lie strictly inside `[PR_low, PR_high]` or may sit slightly before/after the pivot range (Fig 3.6 shows C-up inside PR; Fig 3.7 shows C-down 4 cents above PR high before breaking through PR). (2) Whether `0.5 * OR_minutes` hold applies to Point C alone or also beyond the far edge of the pivot range.

---

### FISHER-ACD-16
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, pp. 69–71, 76–79; Midterm Next-17 Q7 & Q12, pp. 110, 112; Glossary, p. 243
- name: Late-Day Point C Pivot (Overnight Gap Carry)
- market & period the author used: Crude oil futures (Aug 1, 1990 Iraq/Kuwait eve example, pp. 76–79); general equities and futures
- timeframe: overnight (24h session)
- session window (New York time): Entry late in the RTH session (e.g., final hour to final 10–15 minutes before close: ~15:00–16:00 NY for SPY, ~15:15–16:15 NY for ES); hold overnight and exit on/after next morning's RTH open (09:30 NY)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. All conditions of Point C Through the Pivot (FISHER-ACD-15) hold (prior confirmed A, reversal through OR, confirmed Point C through the daily pivot range).
  2. The Point C through the pivot occurs **late in the trading session** (examples describe the final hour down to the final 10–15 minutes of trading, pp. 70, 76–77).
  3. **Mandatory overnight hold filter** (p. 71; Midterm Next-17 Q12 pp. 110, 112): carry the position home overnight **ONLY IF** the session closes beyond BOTH Point C and the daily pivot range (`Close > C_up` and `Close > PR_high` for longs; `Close < C_down` and `Close < PR_low` for shorts).
- trigger and direction: Go long on late-day C-up through pivot and carry overnight if close holds above both `C_up` and `PR_high`; go short on late-day C-down through pivot and carry overnight if close holds below both `C_down` and `PR_low`.
- entry price / time rule: Enter intraday upon late-day Point C pivot break (or at/near the close once the closing condition is assured).
- stop rule: Intraday stop at opposite side of daily pivot range (`PR_low` for longs; `PR_high` for shorts); if close fails to hold beyond both Point C and pivot range, flatten at the close (do not hold overnight, p. 71). Overnight gap risk has no intraday stop in RTH-only equities.
- target / exit rule: Exit into the anticipated next-morning gap open in the direction of the trade as trapped opposite-side traders liquidate at the open (pp. 70–71, 78).
- time exit: Next trading day's opening (09:30 NY) / opening range; no exact minute past the open specified.
- variants the author gives: Layered with 30-trading-day Plus/Minus Day alignment and dropping bearish day on 30-day Number Line (Aug 1, 1990 crude oil example, pp. 76–78).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: highest-conviction setup in the ACD methodology (p. 243); single Aug 1, 1990 crude oil example cited (long 21.15–21.25, settled 21.55, gapped $2+ higher next morning); no multi-trade sample statistics given.
- inferred numbers: Exact cutoff defining late in the session (e.g., final 60 minutes of RTH, 15:00–16:00 NY `[inferred from the Aug 1, 1990 example stating ~1 hour before the close, p. 76]`).
- ambiguities: (1) Exact start start timestamp of the late-session window (last 60 min vs last 30 min vs last 15 min). (2) Exact exit time on day `t+1` (open print vs end of next day's opening range).

---

### FISHER-ACD-17
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, pp. 71–74; Midterm Q19, pp. 110–111; Glossary, p. 245
- name: Pivot First-Hour High / Low
- market & period the author used: Crude oil and natural gas futures examples (Scenarios 1–3, pp. 72–74)
- timeframe: intraday
- session window (New York time): Evaluated exactly at the end of the first hour of RTH (10:30 NY for SPY and ES opening at 09:30 NY); held intraday into close
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute the first-hour high (`FH_high`), first-hour low (`FH_low`), and price at the end of the first hour (`P_1h`, at 10:30 NY) along with prior-day Daily Pivot Range `[PR_low, PR_high]`.
  2. **Engulfment condition** (strict containment verified by Scenario 1, p. 73):
     - Bullish (Pivot First-Hour Low): `PR_low <= FH_low <= PR_high` (daily pivot range strictly engulfs the first-hour low; if `FH_low < PR_low`, setup is invalid).
     - Bearish (Pivot First-Hour High): `PR_low <= FH_high <= PR_high` (daily pivot range strictly engulfs the first-hour high).
  3. **Point A condition**: a confirmed A-up (for bullish) or confirmed A-down (for bearish) has been made within the first hour (pp. 71–72).
  4. **15% extreme-close condition**: at the end of the first hour, price is within `15%` of the favorable first-hour extreme (pp. 72–74, 111):
     - Bullish: `(FH_high - P_1h) / (FH_high - FH_low) <= 0.15` (example p. 72: range 25.10–25.60, `P_1h = 25.56` -> 8% from high).
     - Bearish: `(P_1h - FH_low) / (FH_high - FH_low) <= 0.15` (example p. 73: range 24.50–25.10, `P_1h = 24.55` -> 8.3% from low).
- trigger and direction: Go long (or add to existing Point A long) at the close of the first hour on a Pivot First-Hour Low; go short (or add to existing Point A short) at the close of the first hour on a Pivot First-Hour High (p. 72).
- entry price / time rule: Enter at `P_1h` (end of first hour, 10:30 NY).
- stop rule: Price stop at the Point A level — `A_up` for longs (e.g., 25.38, p. 72); `A_down` for shorts (p. 72).
- target / exit rule: Anticipate a full trend day in the trade direction; hold into session close (no fixed price target given).
- time exit: Explicit time stop equal to `2x` the opening-range duration (if market does not move in the anticipated direction within `2 * OR_minutes` after entry, exit, p. 72); otherwise exit at session close.
- variants the author gives: Layered with a narrow daily pivot range (FISHER-ACD-08) for wide-range trend days (Scenario 3, p. 74).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: reliable early sign of a trending day (pp. 71–72); no empirical statistics or sample size given.
- inferred numbers: None (all thresholds — 1 hour, 15%, `2x` OR time stop, strict pivot engulfment — are explicitly given by Fisher).
- ambiguities: (1) Scenario 3 (p. 74) cites a range of `27.10–28.20` (`width = 1.10`) and `P_1h = 28.00` (`(28.20 - 28.00)/1.10 = 18.2%`), yet Fisher treats it as meeting the 15% criterion — minor arithmetic slip in his illustration; the stated rule is strictly `15%` (pp. 72, 111). (2) Exact bar definition of failing to move in the anticipated direction for the `2x` OR time stop (e.g., failing to make a new high/low beyond `FH_high` / `FH_low` or simply below entry price).

---

### FISHER-ACD-18
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, pp. 74–75; Midterm Q20, pp. 110–111; Glossary, p. 242
- name: Failed Point C Against the Pivot (The Treacherous Trade)
- market & period the author used: General highly volatile futures/equities (conceptual setup, 2002)
- timeframe: intraday
- session window (New York time): RTH session after confirmed Point A and wide swing back to Point C (09:45–16:15 NY for ES; 09:50–16:00 NY for SPY)
- inputs needed: Daily bars SPY (prior-day H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market is experiencing exceptionally high intraday volatility with wide swings between Point A and Point C (p. 74).
  2. A confirmed Point A occurred earlier in the day (e.g., A-up).
  3. Price reverses violently through the opening range toward the opposite Point C, which coincides with the daily pivot range `[PR_low, PR_high]`.
  4. Price touches or comes within a few ticks of Point C / the pivot range without sustaining `0.5 * OR_minutes` there, and snaps back toward the opening range (pp. 74–75, 242).
- trigger and direction: Fade the failed Point C — go long on snap-back off a failed C-down against the pivot; go short on snap-back off a failed C-up against the pivot (p. 74).
- entry price / time rule: Enter immediately upon snap-back bounce away from the failed Point C / pivot zone.
- stop rule: Failed Point C level (Glossary p. 242 specifies clear point of reference at the failed C level).
- target / exit rule: Immediate-gratification scalp — take quick profits immediately on the bounce rather than holding for a long trend, because high volatility makes rapid reversal likely (p. 74). No numerical target given.
- time exit: Short/immediate exit (exact minutes not given; exit by session close at latest).
- variants the author gives: None.
- author's stated results (label as claims; numbers, sample size, years): Not given (author warns it is difficult and treacherous).
- inferred numbers: No numerical definition given for exceptionally high volatility or quick profit-taking.
- ambiguities: (1) Threshold for exceptionally high volatility (e.g., intraday range > N * ATR). (2) Exact quick-profit target (e.g., returning to OR edge vs fixed tick/ATR multiple).

---

### FISHER-ACD-19
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 3, p. 75; Chapter 4, pp. 99–101; Midterm Next-17 Q13, pp. 110, 112; Glossary, p. 248
- name: System-Failure Trade
- market & period the author used: U.S. stocks (Jan–Jul 2001 cited as ideal choppy period, p. 75) and general futures
- timeframe: intraday | multi-day
- session window (New York time): Intraday version: RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES); Macro version: daily closes
- inputs needed: Daily bars SPY (O, H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Regime filter** (one of the following): (a) market is choppy, non-volatile, and directionless with recent Point A/C breakouts getting stopped out (p. 75); (b) Pivot Moving Averages (`14/30/50`) are in a confused (diverging) state (Glossary p. 248); or (c) Macro 30-day Number Line is oscillating between `-9` and `+9`, repeatedly touching `±9` without a 2nd-day confirmation, OR failed to move within `2–3` trading sessions after 2 consecutive `±9` days (pp. 99–101).
  2. **Intraday trigger condition** (p. 75): skip taking the standard Good A Through the Pivot breakout; wait for price to fail beyond Point A and reverse completely back across the daily pivot range to the far side (the exact level where a normal Good A Through Pivot trader would be stopped out).
  3. **Macro trigger condition** (pp. 99–101): after 2 consecutive days at `>= +9` (or `<= -9`) on the 30-day Number Line, market fails to advance in that direction within `2–3` trading sessions; OR Number Line repeatedly hits `±9` without confirming a 2nd day -> fade intraday ACD signals until 2 consecutive `±9` days occur.
- trigger and direction: Intraday: go short just below `PR_low` after a failed A-up through the pivot; go long just above `PR_high` after a failed A-down through the pivot (p. 75). Macro: exit the Macro Number Line trend trade and reverse to fade the false `±9` breakout (p. 100).
- entry price / time rule: Intraday: enter 1 tick below `PR_low` (short) or 1 tick above `PR_high` (long) on the failure reversal (p. 75). Macro: reverse at/after session 2–3 of non-follow-through (p. 100).
- stop rule: Author explicitly warns there is **no defined point of reference for a stop** on the intraday System-Failure Trade (p. 75); trade cautiously.
- target / exit rule: Immediate gratification — take profits quickly on the intraday fade (p. 75); no numerical target given.
- time exit: Intraday version: exit quickly / by session close. Macro version: not given.
- variants the author gives: Intraday choppy-market pivot fade (p. 75) vs Macro Number Line failed `±9` fade (pp. 99–101).
- author's stated results (label as claims; numbers, sample size, years): Author cites U.S. equities Jan–Jul 2001 as an excellent period for this strategy (p. 75); no performance numbers given.
- inferred numbers: Stop loss and quick-profit target are explicitly not given.
- ambiguities: (1) Because Fisher explicitly states there is no defined reference stop (p. 75), a coder must choose a synthetic stop (e.g., intraday high/low of the failed A excursion or fixed time stop) to test risk-managed PnL. (2) Exact mechanical criterion for a choppy or low-volatility intraday regime if not using the confused PMA or Number Line filter.

---

### FISHER-ACD-20
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 4, pp. 83–107, Figs 4.1–4.26 pp. 84i–96i, Table 4.1 pp. 104t–105t; Midterm Q7–8, Q13, Q16–17 & Q21–23, pp. 109–112; Appendix Tables A.3, A.13 & A.15, pp. 207t–219t, 230t–232t, 235t–238t; Glossary, p. 245
- name: Macro ACD 30-Trading-Day Number Line Trend Breakout (0 to ±9 Confirmation)
- market & period the author used: Coffee futures (Jan–Jun 1997, Table 4.1 pp. 104t–105t); daily scoring illustrated across 26 charts including March S&P 500 futures (Jan 22, 2001, Fig 4.15 p. 91i), Sept Nasdaq futures (June 28, 2001, Fig 4.3 p. 85i), commodities, and U.S. stocks (2000–2001); tracked daily for S&P/Nasdaq in Appendix Table A.3 (p. 207t) and stocks in Table A.13 (pp. 230t–232t)
- timeframe: multi-day
- session window (New York time): Scored daily at RTH close (16:00 NY for SPY; 16:15 NY for ES); intraday monitoring possible on day 2 using known dropping value from 30 trading days prior
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); Daily bars SPY; ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. At each session close, assign a daily Macro ACD score in `{-4, -3, -2, -1, 0, +1, +2, +3, +4}` based on intraday A/C/D events and close relative to the opening range (extracted from Figs 4.1–4.26, pp. 84i–96i, and Midterm pp. 109–112):
     - `+4`: confirmed A-down, then confirmed C-up, never hit Point D, and closes above `OR_high` (Figs 4.7, 4.9).
     - `-4`: confirmed A-up, then confirmed C-down, never hit Point D, and closes below `OR_low` (Figs 4.8, 4.10).
     - `+3`: failed A-down then confirmed A-up and closes above `OR_high` (Fig 4.18, Midterm Next-17 Q17); OR confirmed A-up then failed C-down (Fig 4.15 S&P futures Jan 22, 2001 closed inside OR = `+3`; Midterm Next-17 Q5 & Q17 state confirmed A-up + failed C-down settling above OR = `+3` — see ambiguities!).
     - `-3`: failed A-up then confirmed A-down and closes below `OR_low` (Fig 4.17); OR confirmed A-down then failed C-up (Fig 4.16 ARBA closed inside OR = `-3` — see ambiguities!).
     - `+2`: confirmed A-up (no C-down) and closes above `OR_high` (Figs 4.1, 4.5). *(Note: Fig 4.25 BBY also assigns `+2` to A-up + failed C-down closing above OR — see ambiguities.)*
     - `-2`: confirmed A-down (no C-up) and closes below `OR_low` (Figs 4.2, 4.6). *(Note: Fig 4.26 FRX also assigns `-2` to A-down + failed C-up closing below OR — see ambiguities.)*
     - `+1`: failed A-down only (never reaches A-up) and closes in or above OR (Fig 4.22); OR failed A-down then confirmed A-up and closes inside OR (Fig 4.20).
     - `-1`: failed A-up only (never reaches A-down) and closes below OR (Fig 4.21); OR failed A-up then confirmed A-down and closes inside OR (Fig 4.19).
     - `0`: confirmed A-up failing to close above `OR_high` (Fig 4.3 Nasdaq); confirmed A-down failing to close below `OR_low` (Fig 4.4); confirmed A + confirmed C closing back inside OR (Figs 4.11–4.12); confirmed A + confirmed C followed by hitting Point D (trading beyond opposite side of OR, even if closing favorably, Figs 4.13–4.14); both failed A-up and failed A-down (Figs 4.23–4.24); or no A attempt at all.
  2. Compute the rolling 30-trading-day cumulative sum `NL_30(t) = sum(score_{t-29..t})` (trading days only, excluding weekends/holidays, including half-days, p. 97).
  3. **Origin condition**: `NL_30` must have moved from a base of `0` (zero crossing / neutral zone) to reach `>= +9` (bullish) or `<= -9` (bearish) (pp. 97, 100–101). Signals are stronger the longer the elapsed time since the previous `0 -> ±9` event (infrequency rule, p. 102).
  4. **Two-day confirmation**: `NL_30` must remain `>= +9` for **2 consecutive trading days** (`NL_30(t-1) >= +9` and `NL_30(t) >= +9`) for longs, or `<= -9` for **2 consecutive trading days** (`NL_30(t-1) <= -9` and `NL_30(t) <= -9`) for shorts (pp. 97, 100–101, 105).
- trigger and direction: Go long on close of the 2nd consecutive day with `NL_30 >= +9` (coming from 0); go short on close of the 2nd consecutive day with `NL_30 <= -9` (coming from 0) (pp. 105–106).
- entry price / time rule: Long-term system enters at the settlement/close of confirmation day 2 (p. 105). Intraday/swing variant (pp. 102–103, 106): knowing the score dropping off from `t - 30`, calculate before the open what daily score today is needed to sustain `±9` (the `# needed to +/-9` row on Appendix Table A.3, p. 207t); when today makes the qualifying Point A, increase size and hold part of the position overnight if price remains on the favorable side of the opening range.
- stop rule: **Instant gratification rule** (pp. 99–101, 112): market MUST begin moving in the signal direction within **2 to 3 trading sessions** after day-2 confirmation; if not, signal is invalid -> exit (and look for System-Failure reversal, FISHER-ACD-19). For intraday-entered swing portion, intraday risk is Point B (opposite side of OR, p. 103).
- target / exit rule: Technically hold until `NL_30` crosses back through `0` (`<= 0` for longs; `>= 0` for shorts) for **2 consecutive trading days** (p. 106). Active profit-locking exit: take partial/full profits on a sharp rapid drop in `NL_30` from its peak (e.g., dropping from `+20` to `+14` within 3 trading days, or falling back below `+9`, p. 107).
- time exit: `2–3` trading sessions if no immediate movement (instant gratification stop, pp. 99–100); otherwise governed by Number Line reset to `0` for 2 consecutive days.
- variants the author gives: (a) Stay out of long-term trend trades whenever `NL_30` oscillates between `-9` and `+9` (choppy regime, p. 100); (b) Fade intraday ACD signals when `NL_30` repeatedly touches `±9` without confirming a 2nd consecutive day (p. 100); (c) Options volatility alert: `0 -> ±9` two-day confirmation signals an expected spike in volatility (p. 98); (d) 3-day mini-context check (e.g., `+2, 0, +2` = supportive bias, pp. 98–99); (e) Appendix Tables A.3 & A.13 (pp. 207t–219t, 230t–232t) also print a `12 Day Cum ABCD` line alongside `30 Day Cum ABCD`.
- author's stated results (label as claims; numbers, sample size, years): Author's claim: reaching `±9` from `0` for 2 consecutive days is statistically significant (pp. 97–98). Single worked example in coffee futures (Jan–Jun 1997, Table 4.1 pp. 104t–107): long on Jan 17 at 124.00 (`NL_30` hit `+9` Jan 16 and `+10` Jan 17) reached 314.80 on May 29 (`NL_30 = +20`), claimed profit of `$72,000` per 1-lot long-term contract (and `$125,000–$130,000` on 2 day-trader carry lots). No multi-market backtest or S&P performance statistics given.
- inferred numbers: Exact numerical measure of favorable price follow-through within 2–3 sessions (e.g., `Close(t+3) > Close(t)` for long `[inferred]`) and exact threshold for a sharp, rapid decline in `NL_30` are not formulaically defined.
- ambiguities: (1) **Direct internal contradiction in daily scoring for Good A + Failed C**: Fig 4.15 (S&P Jan 22, 2001: A-up + failed C-down, closed IN OR) scores `+3` and Fig 4.16 (ARBA: A-down + failed C-up, closed IN OR) scores `-3`; Midterm Next-17 Q5 & Q17 (pp. 110–112) also score Good A-up + failed C-down settling ABOVE OR as `+3`; YET Fig 4.25 (BBY: A-up + failed C-down, closed ABOVE OR) scores `+2` and Fig 4.26 (FRX: A-down + failed C-up, closed BELOW OR) scores `-2`! A coder must pick one consistent rule (e.g., `±3` per Midterm Q16 rule that any odd daily score implies an intraday failed signal, p. 112). (2) Exact definition of originating from a base of 0: whether `NL_30` must have equaled `0` (or crossed `0`) since the last `±9` event. (3) Whether a Failed A-up closing inside OR (rather than below OR as in Fig 4.21) also scores `-1` (symmetric with Fig 4.22 EBAY which explicitly allows closing inside or above OR to score `+1`).

---

### FISHER-ACD-21
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 5, pp. 113–122, 129–132, Figs 5.1–5.3h & 5.7a–f; Glossary, pp. 240, 245–247
- name: Pivot Moving Average (PMA) Slope Alignment (Kindergarten Trader)
- market & period the author used: Australian bond futures (Sept 29, 2000–Nov 29, 2001, Figs 5.7e–f pp. 131i–132i), unnamed market Apr–Nov 2001 (Figs 5.7a–d pp. 129i–131i), general commodities & stocks
- timeframe: daily | intraday
- session window (New York time): Daily bars (computed at session close) OR intraday 5-, 10-, or 30-minute bars during RTH (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute each bar's/day's Pivot Price `P_t = (H_t + L_t + C_t) / 3` (NOT closing price, p. 113).
  2. Compute three simple rolling moving averages of `P_t`: **14-period**, **30-period**, and **50-period** (`PMA_14`, `PMA_30`, `PMA_50`) (p. 116).
  3. Classify market phase solely by the **slopes** of the three lines (NOT by price crossing the moving averages, pp. 114, 117–118, 129):
     - **Bullish**: all 3 lines (`PMA_14`, `PMA_30`, `PMA_50`) sloping upward.
     - **Bearish**: all 3 lines sloping downward.
     - **Neutral**: all 3 lines parallel and flat (stand aside; imminent breakout possible).
     - **Confused**: lines diverge (e.g., one upward, one downward, one flat; no sustained trend — do not trend-follow, look for fades).
- trigger and direction: Go long (or adopt bullish bias / maximize size) when all three PMA slopes align upward (transitioning from neutral or confused to bullish); go short when all three PMA slopes align downward (transitioning from neutral or confused to bearish); stay flat when neutral (pp. 117–122, 129).
- entry price / time rule: Enter on transition to 3-line slope alignment (standalone Kindergarten Trader approach, pp. 129–132) or use as a multi-layer confirmation filter with Point A and Macro Number Line `±9` (pp. 118–119: if A-up + `NL_30 = +9` + all 3 PMAs sloping up -> maximize size; if A-up conflicts with downward-sloping PMAs and `NL_30 = -2` -> skip, trade minimal size, or fade).
- stop rule: Not given as a standalone price stop; exit when slope consensus breaks (flattens to neutral or diverges to confused, Figs 5.3c–d, 5.3g–h, pp. 120i–122i).
- target / exit rule: Hold while all 3 PMA slopes remain aligned in trade direction; exit when slopes flatten or turn opposite (pp. 117, 120i–122i).
- time exit: None given.
- variants the author gives: Intraday 14-, 30-, and 50-bar PMAs on 5-, 10-, or 30-minute bars (p. 116); Appendix Pivot Sheets (pp. 220t, 226t) print `30dAvg` and `14dAvg` with `+`/`-` slope sign tags.
- author's stated results (label as claims; numbers, sample size, years): Author's claim: visual slope alignment alone without price bars can create profitable trading opportunities (illustrated on Australian bond futures Sept 2000–Nov 2001, Figs 5.7e–f); no win rate or PnL statistics given.
- inferred numbers: Numerical threshold distinguishing flat lines from upward- or downward-sloping lines (e.g., `PMA(t) - PMA(t-1)` vs an ATR-scaled deadband) is not given.
- ambiguities: (1) Lookback `k` used to compute slope (`PMA(t) - PMA(t-1)` vs regression over `k` bars) and flat-zone tolerance are not stated numerically (Appendix Pivot Sheets pp. 220t, 226t show a binary `+` or `-` next to `14dAvg`, while Table A.15 pp. 235t–238t uses `^`, `N`, `v` for up/neutral/down on 14d, 30d, and 50d). (2) Whether standalone entry requires all 3 lines sloping or allows 2-of-3 when turning out of neutral.

---

### FISHER-ACD-22
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 5, pp. 122–124, 128, Fig 5.4 p. 123i; Glossary, pp. 244–245
- name: Moving Average Fake-Out (MAF)
- market & period the author used: General daily-bar equities and commodities (conceptual/diagrammatic presentation, Fig 5.4 p. 123i)
- timeframe: daily
- session window (New York time): Daily bars (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (H, L, C); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. All three Pivot Moving Averages (`PMA_14`, `PMA_30`, `PMA_50` computed on daily `P_t = (H_t + L_t + C_t)/3`) are clearly sloping in the same direction (all upward for bullish; all downward for bearish) (pp. 122, 124).
  2. Price initially trades in the trend direction beyond all three PMAs (above all 3 in uptrend; below all 3 in downtrend) (p. 122).
  3. Price pulls back and crosses the **14-day** PMA (`low` or `close` drops below `PMA_14` in uptrend; rises above `PMA_14` in downtrend) (pp. 122–124).
  4. **Invalidation rule**: on the pullback, price MUST NOT cross the **30-day** PMA (if price crosses `PMA_30`, the MAF setup is cancelled, pp. 122, 124).
  5. While price remains on the pullback side of `PMA_14`, do not enter; wait for reversal back across `PMA_14` (p. 123).
- trigger and direction: Go long when price bounces and crosses back **above** `PMA_14` (in an uptrend); go short when price reverses and crosses back **below** `PMA_14` (in a downtrend) (pp. 123–124).
- entry price / time rule: Enter on the cross back over `PMA_14` in the trend direction (can be layered with an intraday A-up / A-down and `NL_30` reaching `±9`, p. 128).
- stop rule: Extreme of the pullback move — exit long if price trades below the lowest low of the pullback bar(s); exit short if price trades above the highest high of the bounce bar(s) (pp. 123–124).
- target / exit rule: Not given (trail with trend / Rolling Pivot Range / PMA slope change).
- time exit: None given.
- variants the author gives: Layered with Macro Number Line reaching `±9` + intraday Point A (increasing position size, p. 128).
- author's stated results (label as claims; numbers, sample size, years): Not given.
- inferred numbers: None (14-, 30-, and 50-day periods and pullback-bar stop are explicitly given).
- ambiguities: (1) Whether crossing `PMA_14` and staying away from `PMA_30` are evaluated on intraday highs/lows or daily closes (Fig 5.4 shows bar lows/highs staying above `PMA_30`). (2) Exact numerical slope definition for all three lines sloping in the same direction (same as FISHER-ACD-21).

---

### FISHER-ACD-23
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 5, pp. 124–128, Figs 5.5a–d & 5.6 pp. 125i–126i, 128i; Glossary, pp. 243–244
- name: Moving Average Divergence (MAD) & Island Reversal Fade
- market & period the author used: Generic commodity example (Commodity X island reversal, p. 127) and diagrammatic setups (Figs 5.5a–5.6)
- timeframe: daily
- session window (New York time): Daily bars + intraday ACD entry during RTH (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (O, H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. The 14-, 30-, and 50-period Pivot Moving Averages are either **confused** (diverging — preferred) or **neutral** (flat, parallel) (p. 124).
  2. Supporting condition (improves odds, p. 127): 30-day Macro ACD Number Line is also hovering near zero (e.g., `-2` to `+2` or `-4` to `+4`).
  3. Price makes a sharp excursion away from the PMAs (upward or downward) and then fails, establishing a clear point of reference (no reference point = no trade, Figs 5.5a–b p. 125i).
  4. **Ideal pattern — Island Reversal Formation** (pp. 127–128, Fig 5.6):
     - Bearish Island: Day 1 range `[L_1, H_1]`; Day 2 gaps strictly above `H_1` (`L_2 > H_1`, e.g., Day 1 `15.10–15.50`, Day 2 opens `15.90` up to `16.50`); Day 3 gaps lower below `L_2` and trades back into/in line with Day 1's range (e.g., opens `15.70` down to `15.20`, leaving Day 2 isolated by two gaps).
     - Bullish Island: symmetric gap-down Day 2 isolated below Day 1 and Day 3.
  5. Entry execution must use an intraday good or failed Point A or good or failed Point C (pp. 124, 244).
- trigger and direction: Fade the failed excursion — go short after an upward fake-out / bearish island reversal confirmed by an ACD sell signal (failed A-up, good A-down, failed C-up, or good C-down); go long after a downward fake-out / bullish island reversal confirmed by an ACD buy signal (pp. 124, 127–128).
- entry price / time rule: Enter on the confirming intraday ACD signal (good/failed A or C) once the failure/island reversal forms (pp. 124, 127).
- stop rule: The failed excursion's point of reference (e.g., high of the failed move / Day 2 island high for shorts; low of the failed move / Day 2 island low for longs, or the ACD signal's stop) (pp. 124, 127).
- target / exit rule: Mean-reversion back toward the Pivot Moving Averages (no exact numerical target given).
- time exit: Not given.
- variants the author gives: Neutral PMAs (acceptable) vs Confused PMAs (best, Fig 5.5d p. 126i); pure price spike fade vs Island Reversal Formation fade (pp. 127–128).
- author's stated results (label as claims; numbers, sample size, years): Not given (illustrative diagrams only).
- inferred numbers: Minimum distance for a sharp excursion away from the moving averages is not given.
- ambiguities: (1) Exact gap requirement on Day 3 of the Island Reversal example on p. 127: Day 1 high is `15.50`, Day 2 low is `15.90` (gap 1 = `0.40`), Day 3 opens at `15.70` (`< 15.90`, leaving a gap below Day 2's low `15.90`, though above Day 1's high `15.50` before trading down to `15.20`). (2) Exact selection among the four permitted ACD entry triggers (good A, failed A, good C, failed C).

---

### FISHER-ACD-24
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 137–138; Appendix Tables A.4 & A.10, pp. 220t–221t, 226t–227t; Glossary, p. 244
- name: 8-Trading-Day Close Momentum Exit Rule
- market & period the author used: Crude oil futures example (pp. 137–138); published daily for S&P 500, Nasdaq, commodities, and equities on Pivot Sheets (Tables A.4 & A.10, pp. 220t, 226t)
- timeframe: multi-day
- session window (New York time): Daily settlement/close (16:00 NY for SPY; 16:15 NY for ES)
- inputs needed: Daily bars SPY (C over rolling 9 trading days); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Trader holds an existing multi-day trend position (long or short) after a significant move that has stalled/flattened (p. 137).
  2. Compute 8-trading-day close-to-close momentum: `Mom_8(t) = Close(t) - Close(t - 8)` (author specifies 8 trading days as default; 6 or 10 days acceptable if held strictly constant, p. 137; Tables A.4 & A.10 print `Mom#`, `Close8`, `Close7`, `Close6`!).
  3. Momentum changes sign relative to the open trade direction:
     - While short (prior `Mom_8 < 0`): `Mom_8(t) > 0` (even slightly, e.g., `+0.20` after 3 flat days, p. 138).
     - While long (prior `Mom_8 > 0`): `Mom_8(t) < 0`.
- trigger and direction: Exit-only signal — cover short when `Close(t) > Close(t - 8)`; liquidate long when `Close(t) < Close(t - 8)` (pp. 137–138).
- entry price / time rule: Exit-only rule (not a standalone entry).
- stop rule: Acts as a time/momentum trailing exit even before price breaks adversely against the trade (p. 138).
- target / exit rule: Exit immediately at the close (or next open) when `Mom_8` flips sign (p. 138).
- time exit: Governed by the 8-trading-day lookback rollover.
- variants the author gives: `N = 6` or `N = 10` trading-day lookbacks (p. 137).
- author's stated results (label as claims; numbers, sample size, years): Hypothetical crude oil 8-day close series only (pp. 137–138); no backtest statistics given.
- inferred numbers: None (`N = 8` explicitly specified, with `6` and `10` as variants).
- ambiguities: (1) Whether `Mom_8(t) == 0` triggers exit or strictly requires a sign flip (`> 0` / `< 0`). (2) Whether exit executes on the same-day close `Close(t)` or next-day open `Open(t+1)`.

---

### FISHER-ACD-25
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 139–144, Figs 6.2–6.7 pp. 142i–144i; Appendix Table A.15, p. 238t; Glossary, p. 247
- name: ACD Reversal Trade
- market & period the author used: U.S. equities (IBM example, pp. 139–140; OTC stocks), U.S. energy/bond futures (Table A.15 p. 238t), German Bund, London financials, Australian markets; author cites performance over the preceding 2–3 years (~1999–2001)
- timeframe: multi-day
- session window (New York time): Intraday Point A confirmation during RTH (09:45–16:15 NY for ES; 09:50–16:00 NY for SPY), tracked across consecutive trading days
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market generates **exactly two** consecutive confirmed Point A signals in the SAME direction — either two A-downs (at confirmed trigger prices `P_1`, `P_2`) or two A-ups (at `P_1`, `P_2`). Daily settlement prices on those two days do not matter (p. 139).
  2. **Neutral-day allowance**: 1 or 2 neutral days with ZERO ACD signals (no Point A, B, C, or D) may occur between the signals (Figs 6.5–6.7 show 1 neutral day between A1 and A2, and 1 neutral day between A2 and the reversal A); too many neutral days invalidates the setup (p. 140).
  3. **Strict invalidators**:
     - A **third** consecutive Point A in the same direction invalidates the setup and resets the count (p. 140, Fig 6.3 p. 142i).
     - A confirmed **Point C** in the opposite direction on the second signal day invalidates the setup (p. 140, Fig 6.2 p. 142i).
     - Alternating signals (A-up then A-down) are not a setup (p. 140).
  4. **Price-clearing requirement**: the next confirmed ACD signal is an opposite-direction Point A at price `P_3` strictly beyond BOTH prior Point A trigger prices (pp. 139–140, Figs 6.4–6.7 pp. 143i–144i):
     - Bullish Reversal Trade: after two A-downs at `P_1, P_2`, a confirmed A-up at `P_3 > max(P_1, P_2)`.
     - Bearish Reversal Trade: after two A-ups at `P_1, P_2`, a confirmed A-down at `P_3 < min(P_1, P_2)` (Fig 6.4 explicitly rejects A-down at $84 after A-ups at $82 and $86; Fig 6.5 accepts $80; Fig 6.7 shows $76 is better than $80).
- trigger and direction: Go long on confirmation of the clearing A-up (`P_3 > max(P_1, P_2)`); go short on confirmation of the clearing A-down (`P_3 < min(P_1, P_2)`) (pp. 139–141). Larger gap/differential beyond both prior A levels increases probability of success (pp. 140–141, Fig 6.7).
- entry price / time rule: Enter intraday immediately upon `0.5 * OR_minutes` confirmation of the third (opposite) Point A signal.
- stop rule: Straight ACD management — exit only when an opposite confirmed ACD signal occurs: intraday Point C in the opposite direction on entry day, or a subsequent day's opposite confirmed Point A (p. 141).
- target / exit rule: Ride multi-day trend until an opposite confirmed ACD signal (intraday Point C or later day's opposite Point A) is generated (p. 141).
- time exit: None fixed; author states trades have lasted up to 2 weeks (p. 141).
- variants the author gives: Gap-open high-differential variant (e.g., IBM gapping $8 higher after two A-downs — higher conviction, p. 140).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: best system he used over the prior 2–3 years (~1999–2001) across open-outcry futures and OTC stocks worldwide (pp. 139, 141, 247); no win rate, Sharpe, or sample size published.
- inferred numbers: Exact maximum count of neutral days allowed between signals (p. 140 allows one or two neutral days while noting that too many neutral days invalidate the pattern -> cap at `<= 2` neutral days between consecutive signals `[inferred from text wording]`).
- ambiguities: (1) Whether requiring zero ACD signals on an intervening neutral day excludes days with a Failed Point A (an unconfirmed A attempt). (2) Whether intraday Point B stops out the trade on entry day or whether the position is held strictly until an opposite Point C or next-day opposite Point A (p. 141 holds until an intraday opposite Point C or a later day's opposite Point A rather than exiting at Point B).

---

### FISHER-ACD-26
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 145–146, Fig 6.8 p. 145i; Glossary, p. 249
- name: Two-Way Swing Area
- market & period the author used: Nasdaq Composite (Apr 3–Nov 6, 2001, `1620–1660` swing zone, Fig 6.8 p. 145i) and crude oil hypothetical (`24–25` range)
- timeframe: multi-day
- session window (New York time): Daily / RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (O, H, L, C); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market establishes a prior significant rangebound support zone (or resistance zone) tested multiple times (e.g., Nasdaq Composite April 2001 support `1620–1660`, p. 145).
  2. Market gaps strictly below that prior support zone (or strictly above that prior resistance zone) (pp. 145, 249).
  3. Price subsequently rallies back to retest the broken support zone from below (or drops back to retest the broken resistance zone from above).
- trigger and direction: Sell/short retests of the broken support zone (now resistance) until price breaks cleanly back above the zone, at which point flip bias to bullish and buy retests of the zone as support again (symmetric for upward gap above resistance) (p. 145).
- entry price / time rule: Enter on retest of the swing zone (exact entry trigger not mechanically specified).
- stop rule: Penetration back through the far side of the two-way swing zone (flipping polarity, p. 145).
- target / exit rule: Not given.
- time exit: Not given.
- variants the author gives: None.
- author's stated results (label as claims; numbers, sample size, years): Single illustrative Nasdaq Composite chart (Apr–Nov 2001: `1620–1660` acted as resistance for ~1 month after Sept 11 gap down, then became support after reclaiming it, p. 145); no statistics given.
- inferred numbers: Exact lookback window, touch count, and zone thickness defining prior significant support or resistance are not given.
- ambiguities: (1) Mechanical definition of how a prior support/resistance zone is detected and sized. (2) Exact entry trigger on retest (limit order at zone edge vs intraday ACD signal).

---

### FISHER-ACD-27
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 146–150, 158; Glossary, p. 249
- name: Trend Reversal Trade (TRT / Walk Around the Block)
- market & period the author used: Nasdaq Composite (March 10, 2000 all-time top, p. 150), Dow Jones Industrial Average (Sept 3, 1929 all-time top, p. 158), crude oil futures (pp. 147–148)
- timeframe: intraday | multi-day
- session window (New York time): RTH session (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES); partial position optionally carried multi-day/long-term
- inputs needed: Daily bars SPY (O, H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Sustained prior trend**: market has been in a strong uptrend (for top TRT) or downtrend (for bottom TRT) for at least a couple of weeks; 1 month is better, 6+ months better still (p. 146).
  2. **Exhaustion gap**: market gaps open in the direction of the prevailing trend to a **new high** (e.g., 3-month high or all-time high) in an uptrend, or a **new low** in a downtrend (pp. 146, 148–149).
  3. **Opposite Point A**: market reverses early and makes a real, confirmed **A-down** (after gap-up) or **A-up** (after gap-down), trading below `A_down` / above `A_up` for at least `0.5 * OR_minutes` (pp. 146, 149).
  4. **Failed Point C**: after a lull, price reverses back through the opening range toward Point C-up (after gap-up) or Point C-down (after gap-down), making a new intraday extreme or approaching C, and **FAILS** (either falls short of C or fails to hold for `0.5 * OR_minutes`) (e.g., Nasdaq Composite Mar 10, 2000: OR `5080–5100`, A-down `5063`, intraday low `5055`, rallied to `5132.52` short of C-up `5135`, p. 150).
  5. **Retracement to OR**: after the failed Point C, price retraces back into the **middle of the opening range** (pp. 147, 149–150).
- trigger and direction: Go short when price returns to the middle of the opening range after gap-up + confirmed A-down + failed C-up; go long when price returns to the middle of the opening range after gap-down + confirmed A-up + failed C-down (pp. 147, 149).
- entry price / time rule: Enter intraday once price retraces back into the opening range (middle of OR) following the failed Point C.
- stop rule: Price stop at the Point C level (`C_up` for shorts; `C_down` for longs) (p. 147).
- target / exit rule: Short-term minimum target is a **new intraday low** (for shorts, taking out the post-A-down low) or **new intraday high** (for longs); do not take just a few ticks (p. 148). Optionally retain a partial position long-term managed with the Rolling Pivot Range (FISHER-ACD-10) (p. 148).
- time exit: Mandatory walk-around-the-block time stop of **no longer than `2x` the opening-range duration** (e.g., 20 minutes for a 10-min OR; `30` minutes for a 15-min S&P OR; `40` minutes for a 20-min stock OR) — if price has not moved favorably within `2 * OR_minutes`, exit immediately (p. 147).
- variants the author gives: Combined with post-holiday capitulation gap (Mad As Hell trade — see FISHER-ACD-28).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: 9 times out of 10, a successful TRT settles at or below the prior intraday low (or above prior intraday high for bottom TRT) (p. 148); illustrative historical examples cited for Nasdaq Composite Mar 10, 2000 top (p. 150) and DJIA Sept 3, 1929 top (p. 158); no systematic sample size given.
- inferred numbers: Exact trend-duration lookback (author states >= 2 weeks, better 1–6 months, p. 146; e.g., new 20-day to 63-day high/low `[inferred]`).
- ambiguities: (1) Exact entry price within the opening range (mid-opening-range on p. 147 vs anywhere inside the opening range on p. 149). (2) Exact definition of favorable movement at the `2 * OR_minutes` time stop.

---

### FISHER-ACD-28
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 150–151, 158; Glossary, p. 243
- name: I'm Mad As Hell and Can't Take It Anymore (MAH) Trade
- market & period the author used: Qualcomm (QCOM, 2000 post-holiday gap top, p. 151) and Dow Jones Industrial Average (Sept 3, 1929 post-Labor Day top, p. 158)
- timeframe: intraday | multi-day
- session window (New York time): First RTH trading session immediately following a long weekend or major U.S. market holiday (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (O, H, L, C + calendar dates); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market has been in a sustained uptrend (or downtrend) (p. 150).
  2. Trading resumes on the first session after a **long weekend or market holiday** (e.g., Memorial Day, July 4th, Labor Day, Thanksgiving, p. 150).
  3. Market gaps open in the direction of the prevailing trend to a new high (uptrend) or new low (downtrend) — strictly outside the pre-holiday session's range `[L_prev, H_prev]` (pp. 150–151).
  4. Combined TRT+MAH form (p. 151): market makes a confirmed A-down (after gap-up) and a failed C-up (symmetric for downtrend).
  5. Market subsequently retraces back into the **prior (pre-holiday) trading day's range** (`price <= H_prev` after gap-up; `price >= L_prev` after gap-down) (p. 151).
- trigger and direction: Go short when price retraces back into the prior trading day's range after a post-holiday gap-up in a sustained uptrend (if not already short from the TRT entry in the opening range); go long symmetrically after a post-holiday gap-down in a sustained downtrend (p. 151).
- entry price / time rule: Enter intraday as price crosses back into `[L_prev, H_prev]` (e.g., QCOM pre-holiday range `640–660`, gapped to `680–685`, short upon trading back into `640–660`, p. 151).
- stop rule: Not explicitly restated separate from TRT (by TRT linkage, Point C / intraday high of the post-holiday gap session `[inferred from TRT rule on p. 147]`).
- target / exit rule: Hold for major trend top/bottom reversal (manage longer-term via Rolling Pivot Range as in TRT).
- time exit: Not given.
- variants the author gives: Pure gap-into-prior-range fade (QCOM example) vs full combined TRT + MAH sequence (gap to new high + A-down + failed C-up + retrace into prior day's range, p. 151).
- author's stated results (label as claims; numbers, sample size, years): Anecdotal examples in QCOM (2000: never traded higher after re-entering 640–660) and DJIA (Sept 3, 1929 post-Labor Day); no sample statistics given.
- inferred numbers: Stop loss if traded without the full TRT Point-C component is not given.
- ambiguities: (1) Whether the intraday A-down + failed C-up sequence is strictly required or optional (p. 151 describes both the simple QCOM retracement into prior day's range and the combined TRT+MAH sequence). (2) Exact set of qualifying holidays (3-day weekends and major market holidays where calendar gap >= 3 calendar days).

---

### FISHER-ACD-29
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 152–154, Figs 6.9–6.11 pp. 153i–154i; Glossary, p. 248
- name: Sushi Roll
- market & period the author used: Crude oil futures 10-minute bar example (p. 153) and daily-bar / intraday diagrams (Figs 6.9–6.11)
- timeframe: daily | intraday
- session window (New York time): Daily bars (close at 16:00 NY for SPY / 16:15 NY for ES) OR intraday 10-minute bars during RTH (09:30–16:00 NY for SPY; 09:30–16:15 NY for ES)
- inputs needed: Daily bars SPY (H, L, C); RTH minute bars SPY 2016-2025 (09:30-16:00 NY); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Choose a fixed bar size and stay consistent: daily bars (`5` trading days vs prior `5` trading days) OR intraday 10-minute bars (`5` ten-minute bars = 50 minutes vs prior `5` ten-minute bars, pp. 152–153).
  2. Compute the high and low of the **prior 5-bar window** (`bars t-9..t-5`, called the inside bars): `H_prev5 = max(H_{t-9..t-5})`, `L_prev5 = min(L_{t-9..t-5})`.
  3. Over the **latest 5-bar window** (`bars t-4..t`, called the outside bars):
     - **Bearish Sushi Roll**: price first trades strictly above `H_prev5`, then trades strictly below `L_prev5`, AND the 5th bar (`bar t`) **closes strictly below `L_prev5`** (p. 153).
     - **Bullish Sushi Roll**: price first trades strictly below `L_prev5`, then trades strictly above `H_prev5`, AND the 5th bar (`bar t`) **closes strictly above `H_prev5`** (p. 152).
- trigger and direction: Primary rule — mandatory exit of existing opposite trend position (liquidate longs on Bearish Sushi Roll; liquidate shorts on Bullish Sushi Roll, pp. 152–153). Optional reversal entry (short on Bearish Sushi Roll; long on Bullish Sushi Roll; author treats reversing as optional while treating liquidation of an existing position as mandatory, p. 153).
- entry price / time rule: Execute exit (or optional reversal entry) at the close of bar `t` (the 5th outside bar) once the close beyond `L_prev5` / `H_prev5` is confirmed.
- stop rule: For optional reversal entries, not explicitly stated in the Sushi Roll section (by outside-reversal symmetry, the opposite extreme of the outside 5-bar window `[inferred]`).
- target / exit rule: Primarily an early-warning exit rule for existing positions; no profit target given for optional reversal entries.
- time exit: Intraday 10-minute version: session close; daily version: none given.
- variants the author gives: 10-bar intraday pattern (5 + 5 ten-minute bars, Figs 6.9–6.11 showing occurrence at extremes of day vs middle of day) vs 10-day rolling pattern (5 + 5 trading days) vs fixed calendar week (see FISHER-ACD-30).
- author's stated results (label as claims; numbers, sample size, years): Hypothetical crude oil 10-minute example only (p. 153); no empirical statistics given.
- inferred numbers: Stop loss for optional reversal entry is not given.
- ambiguities: (1) Whether the sequence order within bars `t-4..t` is strictly enforced (i.e., the new high `> H_prev5` must occur strictly BEFORE the break below `L_prev5` for a bearish Sushi Roll, as implied by trading above the prior 5-bar high before breaking below the prior 5-bar low, p. 153). (2) Whether `N = 5` bars rolls on every bar `t` continuously (p. 152 describes a five-day rolling window) or only on non-overlapping blocks.

---

### FISHER-ACD-30
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 6, pp. 155–160, Figs 6.12–6.14 pp. 156i, 157i, 159i; Appendix Table A.15, p. 237t (S&P note); Glossary, p. 245
- name: Outside Reversal Week (and Outside Reversal Month)
- market & period the author used: Enron (ENE, Apr 23–May 4, 2001, Fig 6.12 p. 156i), Dow Jones Industrial Average (Sept 1929 top & July 1932 bottom, Figs 6.13–6.14 pp. 157i, 159i), S&P 500 futures (Apr 18, 2001 note on failed outside up week, Table A.15 p. 237t)
- timeframe: multi-day
- session window (New York time): Fixed calendar Monday–Friday weekly bars (Friday close 16:00 NY for SPY; 16:15 NY for ES); monthly bars for variant
- inputs needed: Daily bars SPY (H, L, C aggregated by Monday–Friday calendar week or calendar month); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute prior calendar week's (Monday–Friday) high `H_w1` and low `L_w1`.
  2. During the current calendar week (Monday–Friday), compute `H_w2`, `L_w2`, and Friday settlement `C_w2`.
  3. **Bearish Outside Reversal Week** (p. 155): Week 2 first trades strictly above `H_w1` (`H_w2 > H_w1`), then trades strictly below `L_w1` (`L_w2 < L_w1`), AND settles on Friday strictly below `L_w1` (`C_w2 < L_w1`) (e.g., ENE Week 1 `60.32–63.99`; Week 2 high `64.75`, low `59.50`, Friday close `59.48`, p. 156).
  4. **Bullish Outside Reversal Week** (p. 155): Week 2 first trades strictly below `L_w1` (`L_w2 < L_w1`), then trades strictly above `H_w1` (`H_w2 > H_w1`), AND settles on Friday strictly above `H_w1` (`C_w2 > H_w1`).
- trigger and direction: Go short (and liquidate longs) on confirmed Friday close of a Bearish Outside Reversal Week; go long (and cover shorts) on confirmed Friday close of a Bullish Outside Reversal Week (pp. 155–156).
- entry price / time rule: Enter at Friday's close (or Monday's open immediately following confirmation).
- stop rule: Opposite extreme of the reversal week (`H_w2` for bearish short; `L_w2` for bullish long — Glossary p. 245 notes a low-risk reference point, exact stop level `[inferred as Week 2 extreme]`).
- target / exit rule: Major trend reversal hold (weeks to months); no fixed profit target given.
- time exit: None given.
- variants the author gives: (a) **Monthly Outside Reversal** (same rule applied to consecutive calendar months — author claims monthly reversals work even better than weekly, p. 155); (b) **Failed Outside Week** noted in Appendix Table A.15 S&P commentary (p. 237t: failure to sustain trade above prior week's high warns to shed speculative longs and await ACD confirmation for selloff); (c) 4-day or 6-day windows acceptable if consistent (p. 155).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: high-probability, low-risk signal for major market tops and bottoms (p. 155); anecdotal examples in ENE (May 2001 at 59.48 -> under $0.50 by Dec 2001), DJIA near-miss Sept 1929 top, and DJIA near-miss July 1932 bottom; no systematic sample statistics given.
- inferred numbers: Stop placement at Week 2's opposite extreme (`H_w2` / `L_w2`) is `[inferred]` because the text describes a low-risk reference point without naming the exact tick stop.
- ambiguities: (1) Whether a 4-day holiday week counts as a valid calendar Monday–Friday week. (2) Whether temporal order within Week 2 (high before low for bearish; low before high for bullish) must be strictly enforced using daily bar timestamps.

---

### FISHER-ACD-31
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 7, pp. 166–167
- name: Markets That Don't Meet the Call (Overnight Globex vs. RTH Open Failure)
- market & period the author used: S&P 500 futures (Globex vs RTH pit open example, p. 166), natural gas futures (Access vs Nymex), crude oil (London Brent vs NY WTI Aug 1991)
- timeframe: intraday
- session window (New York time): Overnight electronic session close at 09:15 NY vs RTH open at 09:30 NY (S&P 500 futures example, p. 166); trade during RTH (09:30–16:15 NY)
- inputs needed: ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); Daily bars SPY (for 9-day or 20-day high/low check); optional economic/news release timestamps between 09:15 and 09:30 NY (needs data we lack)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. During the overnight electronic session (e.g., S&P on Globex up to 09:15 NY), the market makes a significant directional move — e.g., S&P Globex closes at 09:15 NY `+10` handles higher, pushing into new **9-day high** territory (or natural gas up `10` cents overnight to a new **20-day high**) (p. 166).
  2. **No news invalidation filter**: NO breaking news or economic report is released between the overnight cutoff (09:15 NY) and the RTH open (09:30 NY) — any release in that window invalidates the setup (p. 166).
  3. At the RTH open (09:30 NY), the market fails to meet its overnight call — opening noticeably weaker than the overnight level (e.g., S&P opens only `+5` to `+6` handles higher instead of `+10`, i.e., giving back ~40%–50% of the overnight gain) and immediately begins selling off (symmetric for overnight selloff opening materially higher at 09:30 NY and rallying) (p. 166).
- trigger and direction: Fade the failed overnight move — go short at/after the 09:30 NY open when a bullish overnight call is missed and price immediately sells off; go long when a bearish overnight call is missed and price immediately rallies (pp. 166–167).
- entry price / time rule: Enter immediately at/after the 09:30 NY open as price sells off below the weak open (or rallies above a strong open after an overnight drop).
- stop rule: Not explicitly given (overnight high / 09:15 call price `[inferred as natural reference stop]`).
- target / exit rule: Reversal back toward prior day's close / unchanged (Aug 1991 crude oil example returned all the way to unchanged by day's end, p. 166).
- time exit: Session close (16:00 NY for SPY / 16:15 NY for ES).
- variants the author gives: Cross-market call mismatch (London Brent crude vs NY WTI open, p. 166) and earnings/OPEC call mismatch (see FISHER-ACD-33).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: reliable early-warning sign of course reversal; Aug 1991 Russian coup oil anecdote cited; no sample statistics given.
- inferred numbers: Minimum overnight move size, exact shortfall fraction (examples show 40%–50% shortfall: +5 to +6 vs +10 handles on S&P; +6 vs +10 cents on natural gas; +2 vs +4 on crude oil `[inferred as >= 40% shortfall]`), and stop placement are not defined as universal formulas.
- ambiguities: (1) In modern 2016–2025 ES futures, Globex does NOT close at 09:15 NY (trading is continuous through 09:30 NY), so a coder must compare the overnight session high/low (or 09:15 NY price) against the 09:30 NY RTH open (or SPY cash open vs ES 09:15 level). (2) Filtering out 09:15–09:30 NY breaking news (e.g., 09:15 Industrial Production) requires a news/macro calendar (`needs data we lack`).

---

### FISHER-ACD-32
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 7, pp. 175–177; Glossary, p. 247
- name: Daily Sentiment Index (DSI) Divergence Gap Trade
- market & period the author used: S&P 500 futures (Black Monday, Oct 19, 1987, pp. 176–177), crude oil futures example (pp. 175–176), U.S. bonds, Boeing
- timeframe: intraday
- session window (New York time): Evaluated on prior two days' closes and DSI readings; entry on Day `t+1` RTH gap open (09:30 NY)
- inputs needed: Daily bars SPY (O, H, L, C); ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); **Daily Sentiment Index (DSI, 0–100 scale, trade-futures.com) — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Bullish DSI Divergence**: on Day `t`, the market makes a substantial advance (`C_t > C_{t-1}`, e.g., crude oil rallies 50 cents from 23.50 to 24.00), YET the Daily Sentiment Index **declines** (`DSI_t < DSI_{t-1}`, e.g., drops from 30 to 20), indicating participants disbelieve the rally and faded it (p. 175).
  2. **Bearish DSI Divergence**: on Day `t`, the market declines sharply (`C_t < C_{t-1}`), YET the Daily Sentiment Index **increases** (`DSI_t > DSI_{t-1}`, e.g., S&P DSI rose from the 30s on Thursday to higher on Friday before Black Monday 1987, p. 177).
  3. **Mandatory gap-open confirmation on Day `t+1`** (pp. 175–176):
     - Bullish: Day `t+1` MUST **gap open higher** (`O_{t+1} > C_t`, e.g., +40 cents to +$1.00 higher). If Day `t+1` opens unchanged or lower, there is **NO TRADE**.
     - Bearish: Day `t+1` MUST **gap open lower** (`O_{t+1} < C_t`, e.g., Black Monday 1987 S&P gap down). If Day `t+1` opens unchanged or higher, there is **NO TRADE**.
  4. Larger gap size and gapping into new contract high/low territory increase probability of success (p. 176).
- trigger and direction: Buy the gap-higher open on Day `t+1` after a bullish DSI divergence; short the gap-lower open on Day `t+1` after a bearish DSI divergence (pp. 175–177).
- entry price / time rule: Enter directly at Day `t+1`'s gap opening (09:30 NY) before trapped traders can cover (p. 175).
- stop rule: Point C in the opposite direction cited in the S&P 1987 Black Monday trade (stop on all 25 short S&P contracts placed at Point C-up, p. 177); no general non-ACD stop stated.
- target / exit rule: Ride panic liquidation move (Black Monday S&P short covered 3 hours later, p. 177); no fixed target given.
- time exit: Not given (intraday hold / 3 hours in S&P example).
- variants the author gives: New-high / new-low gap filter (gap placing price in new contract high/low territory is higher conviction than mid-range gap, p. 176).
- author's stated results (label as claims; numbers, sample size, years): Author's claim: works across bonds, crude oil, stocks, and S&P futures; single Black Monday Oct 19, 1987 S&P futures trade cited (added 5 shorts to 20 existing shorts, covered 3 hours later for a very large profit, p. 177); no systematic statistics given.
- inferred numbers: Minimum thresholds for a substantial prior-day move on Day `t`, minimum DSI divergence points (example shows 10-point drop from 30 to 20), and minimum gap size on Day `t+1` are not defined as universal formulas.
- ambiguities: (1) Requires external Daily Sentiment Index (DSI) data (`needs data we lack`). (2) Exact minimum price move, DSI change, and gap-open thresholds are qualitative.

---

### FISHER-ACD-33
- source: Mark B. Fisher, The Logical Trader (Wiley, 2002) | page(s) or section: Chapter 7, pp. 164–165, 167; Chapter 8, p. 202; Glossary, p. 242
- name: Good News / Bad Action (and Bad News / Good Action)
- market & period the author used: Corn futures hypothetical (flood news, pp. 164–165), Company XYZ earnings example & OPEC production cut example (p. 167), energy futures (Granite interview, p. 202)
- timeframe: intraday | multi-day
- session window (New York time): RTH open and first hour (09:30–10:30 NY for SPY/ES); move may persist over next couple of days (p. 165)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY); Daily bars SPY; **fundamental news / earnings / macro surprise events and pre-open expected opening call — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Clearly directional fundamental news is released (strongly bullish news such as severe crop flood, spectacular earnings beat, or OPEC production cut; or strongly bearish news for the symmetric case) creating an expected large directional opening call (pp. 164–165, 167).
  2. At the open, price fails to meet the expected opening call (e.g., expected limit-up +10 cents but opens only +6 cents; expected +$2 on earnings but opens only +$0.50; expected higher on OPEC cut but opens lower) (pp. 165, 167).
  3. Within the first hour (example p. 165), price quickly trades back to unchanged on the day (`C_prev`) — or in the Bad News / Good Action variant (Granite, p. 202), after bearish news/sentiment and an early drop, price rallies back above the top of the opening range (`OR_high`).
- trigger and direction: Go short on Good News / Bad Action (weak open below call and drop back toward/to unchanged); go long on Bad News / Good Action (strong open above bearish call or rally back above `OR_high` despite bearish news) (pp. 165, 167, 202).
- entry price / time rule: Enter at the weak open (earnings/OPEC examples, p. 167) or once price fails back to prior close / breaks opposite edge of opening range within the first hour (pp. 165, 202).
- stop rule: Not explicitly given (intraday high/low or opposite edge of opening range `[inferred]`).
- target / exit rule: Author states market usually continues in the counter-news direction for a couple of days (p. 165); no exact target given.
- time exit: Author mentions 2-day continuation tendency (p. 165); no exact exit rule given.
- variants the author gives: Bad News / Good Action via opening-range breakout (Granite, p. 202: short against `OR_high` if rally stalls, reverse long if price breaks above `OR_high`).
- author's stated results (label as claims; numbers, sample size, years): Hypothetical/anecdotal examples only; no statistics given.
- inferred numbers: Stop loss and quantitative news-surprise / expected-call threshold are not given.
- ambiguities: (1) Requires news/event classification and pre-open expected call (`needs data we lack`). (2) Entry timing varies across Fisher's examples (immediately at weak open on p. 167 vs after trading back to unchanged within 1 hour on p. 165 vs breaking `OR_high` on p. 202).

---

## Source 2: Larry Williams, *Long-Term Secrets to Short-Term Trading*, First Edition (John Wiley & Sons, 1999)

> **Source notes (for exact coding):**
> - **Contract & point-value convention:** All S&P 500 backtest printouts in this edition use CME S&P 500 pit futures normalized to `$2.50` per `0.01` index point (`$250` per full S&P index point), so stated dollar stops correspond to fixed index-point distances on that contract (e.g., `$1,500` = `6.00` pts, `$1,750` = `7.00` pts, `$2,000` = `8.00` pts, `$2,500` = `10.00` pts, `$3,000` = `12.00` pts, `$3,250` = `13.00` pts, `$3,500` = `14.00` pts). Although Williams states on p. 51 that `$50` commission is deducted across all results in the book, most S&P 500 software printouts actually display `Comm $0` (Ch. 3 Figs. 3.7–3.11 display `$50`; Ch. 15 Figs. 15.1–15.2A display `$45`).
> - **Bailout exit technique (Ch. 11, p. 157):** Developed with Ralph Vince and reused across many setups below. After entering a trade, exit at the market on the first subsequent day's opening price that shows any open profit (even a single tick above entry for longs, or a single tick below entry for shorts). For slower-moving markets, Williams delays the bailout by 1–2 days; for the S&P 500, he applies it starting on the very next session's open unless a setup specifies a delay. Chapter 11 also specifies two companion universal exit rules: (1) always carry a protective dollar stop, and (2) exit and reverse immediately if an opposite signal fires.
> - **Printed page numbers:** All page citations below are printed book page numbers verified directly against the scanned pages of the 1999 First Edition.

---

### WILLIAMS-01
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 1, pp. 15–22 (section Understanding Market Structure); Chapter 9, pp. 133–135 (section Swing Points as Trend Change Indication)
- name: Market Structure Swing-Point (Ringed High/Low) Breakout & Trend Change
- market & period the author used: Multi-market examples (British Pound, Pork Bellies, Swiss Franc, Coffee daily charts in Ch. 1; T-Bonds 15-minute bars in 1989 and April 1998 in Ch. 9); stated to apply to all markets and timeframes including S&P 500
- timeframe: daily | intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred] for daily/intraday SPY bars, or full 24h ES session (18:00–17:00 NY) [inferred]; author gives no clock hours
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; or RTH minute bars SPY 2016-2025 (09:30-16:00 NY): open, high, low, close (aggregated to 15-min or other intraday bars); or ES futures 1-minute, full 24-hour session 2016-2025: ES_O/H/L/C
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Exclude inside bars (bars where `H <= prior_H` and `L >= prior_L`) from swing-point identification.
  2. For outside bars (`H > prior_H` and `L < prior_L`), determine the intrabar sequence of high vs. low by examining price flow from open to close.
  3. Define a short-term swing low as any non-inside bar whose low is strictly lower than the lows of the adjacent non-inside bars on both sides; define a short-term swing high as any non-inside bar whose high is strictly higher than the highs of adjacent non-inside bars on both sides.
  4. Define an intermediate-term swing low (high) as a short-term swing low (high) flanked by higher short-term lows (lower short-term highs) on both sides; define a long-term swing low (high) analogously from intermediate-term swing points.
  5. Optional higher-timeframe nesting filter (Ch. 1, p. 21): prefer entries where confirming a new short-term swing low simultaneously confirms an intermediate-term or long-term swing low (i.e., higher than the prior short-term low).
  6. Optional Ch. 9 Pattern A preference (pp. 134–135): for trend reversals, breaking the short-term swing high immediately preceding a new swing low (bullish) or breaking the short-term swing low immediately preceding a new swing high (bearish) is preferred over breaking a secondary swing point after a failed retest (Pattern B).
- trigger and direction:
  - Ch. 1 swing-formation entry (p. 21): Go long intraday when price rallies above the high of a bar that made a lower low than the prior bar (confirming a short-term low); go short intraday when price declines below the low of a bar that made a higher high than the prior bar (confirming a short-term high).
  - Ch. 9 trend-change breakout entry (pp. 133–135): Go long when price trades above the most recent short-term swing high; go short when price trades below the most recent short-term swing low.
- entry price / time rule: Intraday stop order at the penetration of the qualifying bar high/low (Ch. 1) or the most recent short-term swing high/low (Ch. 9); exact tick offset not given.
- stop rule: Place protective stop at the violation of the opposing swing point (p. 22) or fixed dollar stop per Ch. 11 (exact dollar amount not given for this standalone setup; p. 224 rule of thumb for S&P is $1,750–$2,500).
- target / exit rule: Exit and reverse on an opposing swing-point violation or trend-change signal (Ch. 9, pp. 133–135; Ch. 11, p. 157); fixed profit target not given.
- time exit: not given
- variants the author gives: (1) Daily swing-point entries vs. intraday quote-screen (15-min) swing-point reversals; (2) Using swing-point trend changes purely as a directional filter paired with TDW, TDM, intermarket data, or the 3-bar high/low pullback system (WILLIAMS-23); (3) Requiring nested intermediate/long-term swing confirmation (p. 21).
- author's stated results (label as claims; numbers, sample size, years): Claim: no backtest table given for entries. Author reports an auxiliary descriptive study of 50,692 trading sessions across 9 commodities finding 3,892 inside days (7.6%) and 3,487 outside days (~7%, though p. 17 also states roughly 3 percent in the preceding sentence).
- inferred numbers:
  - RTH 09:30–16:00 NY / 24h ES session [inferred] because author only references daily and 15-minute bar charts without specifying exchange clock times.
- ambiguities: (1) Chapter 1 (p. 21) triggers on breaking the high/low of the candidate turning bar itself, whereas Chapter 9 (pp. 133–135) triggers on breaking the prior confirmed short-term swing high/low — a coder must treat these as two distinct trigger definitions. (2) Note a literal typo on p. 133 where Williams swaps "up to down" and "down to up" in one sentence (stating that breaking above a short-term high flips an uptrend to a downtrend), though pp. 134–135 and Figs. 9.1–9.2 make clear that exceeding a short-term high is a bullish reversal and breaking a short-term low is a bearish reversal. (3) Outside-day ordering when only daily OHLC is available is not algorithmically specified beyond examining open-to-close price flow. (4) Exact minimum tick penetration (e.g., 1 tick vs. touch) is not stated.

### WILLIAMS-02
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 3, pp. 51–54 (Figures 3.7–3.11)
- name: Monday Lower-Open S&P 500 Buy
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 07/02/1982–08/24/1998 (`$50` commission deducted)
- timeframe: daily | multi-day
- session window (New York time): Entry at Monday RTH open 09:30 NY [inferred]; exit at Monday close 16:00 NY [inferred] (or subsequent session close)
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; or ES futures 1-minute (for RTH open/close and intraday stop checks)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Today is Monday (first trading day of the week).
  2. Monday's opening price is strictly lower than Friday's closing price (`O_Mon < C_Fri`).
- trigger and direction: Go long on Monday's opening price.
- entry price / time rule: Market on Open (MOO) on Monday.
- stop rule: Fixed protective dollar stop of `$3,000` per big S&P 500 futures contract (`12.00` S&P index points at `$250/pt` [inferred]).
- target / exit rule: No fixed profit target in the recommended versions (author explicitly shows fixed `$500` and `$1,000` targets underperform holding to the close).
- time exit: Primary intraday version (Fig. 3.9): Market on Close (MOC) on Monday (entry day). Extended holding versions: MOC on the 1st close after entry day (Tuesday, Fig. 3.10) or MOC 6 trading days after entry (Fig. 3.11), whichever occurs before the `$3,000` stop.
- variants the author gives: (1) `$500` profit target + `$3,000` stop (Fig. 3.7); (2) `$1,000` profit target + `$3,000` stop (Fig. 3.8); (3) Hold to entry-day close (Fig. 3.9); (4) Hold to next day's close (Fig. 3.10); (5) Hold to close 6 trading days after entry (Fig. 3.11).
- author's stated results (label as claims; numbers, sample size, years): Claim (all S&P 500 futures, 07/02/1982–08/24/1998, `$50` commission):
  - `$500` target (Fig. 3.7): net `-$8,150`, 389 trades, 232 wins (59%), avg `-$20.95`, max DD `-$12,837.50`.
  - `$1,000` target (Fig. 3.8): net `+$13,737.50`, 389 trades, 217 wins (55%), avg `+$35.31`, max DD `-$8,887.50`.
  - Exit on entry-day close (Fig. 3.9): net `+$39,075.00`, 389 trades, 210 wins (53%), avg `+$100.45`, PF `1.36`, max DD `-$6,550.00`.
  - Exit on next day's close (Fig. 3.10): net `+$68,312.50`, 397 trades, 222 wins (55%), avg `+$172.07`, PF `1.43`, max DD `-$11,000.00`.
  - Exit 6 days after entry (Fig. 3.11): net `+$71,600.00`, 285 trades, 151 wins (52%), avg `+$251.23`, PF `1.31`, max DD `-$19,725.00`.
- inferred numbers:
  - Entry 09:30 NY / exit 16:00 NY [inferred] for SPY RTH mapping (CME pit was 09:30–16:15 NY).
  - `$3,000` stop = `12.00` S&P index points [inferred] from printout `P. Value $2.500` per `0.01` point (`$250/pt`).
- ambiguities: (1) Behavior on Monday market holidays (whether Tuesday becomes the trigger day or the week is skipped) is not stated. (2) Notice Fig. 3.10 reports 397 trades vs. 389 in Figs. 3.7–3.9 on identical dates, and Fig. 3.11 drops to 285 trades because a 6-day hold overlaps the next Monday (no pyramiding / skip new signal while already long). (3) Largest losing trade in Fig. 3.10 (`-$3,500`) and Fig. 3.11 (`-$4,175`) exceeds `$3,000` due to overnight gap slippage beyond the stop.

### WILLIAMS-03
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 4, pp. 58–60 (Tables 4.1, 4.2, 4.3)
- name: Volatility Breakout — Always-In Daily Range Expansion (Open Anchor & Close/High-Low Variants)
- market & period the author used: S&P 500 futures (among 11 commodities in Tables 4.1–4.3); exact start/end dates not printed in Tables 4.1–4.3
- timeframe: daily | multi-day
- session window (New York time): RTH 09:30–16:00 NY [inferred] (stops active throughout trading day from the open)
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; or RTH minute bars SPY 2016-2025 / ES futures 1-minute (to verify intrabar trigger order)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute prior trading day's daily range: `R_{t-1} = H_{t-1} - L_{t-1}`. (Note: p. 58 prose misprints high minus close once, while p. 58 wheat example and Ch. 2 p. 27 define daily range as high minus low.)
  2. Compute today's buy breakout level and sell breakout level using today's opening price `O_t` and the S&P 500 multiplier `50%` (`0.50`) from Table 4.3: `Buy_Level = O_t + 0.50 * R_{t-1}` and `Sell_Level = O_t - 0.50 * R_{t-1}`.
- trigger and direction:
  - Go long (or reverse from short to long) when intraday price trades at or above `O_t + 0.50 * R_{t-1}`.
  - Go short (or reverse from long to short) when intraday price trades at or below `O_t - 0.50 * R_{t-1}`.
- entry price / time rule: Resting buy stop at `O_t + 0.50 * R_{t-1}` and resting sell stop at `O_t - 0.50 * R_{t-1}` placed immediately after today's open `O_t` is established.
- stop rule: None in the benchmark Tables 4.1–4.3 test (author explicitly states no protective stop was used; positions stay always-in, stop-and-reverse).
- target / exit rule: Exit and reverse only when the opposite volatility breakout trigger is hit.
- time exit: None (always in the market, multi-day hold until reversal).
- variants the author gives:
  - Anchor Variant A (Table 4.1, p. 59 — Close anchor, S&P 500): Buy at `C_{t-1} + 1.00 * R_{t-1}`; sell short at `C_{t-1} - 1.90 * R_{t-1}` (always-in, no stop).
  - Anchor Variant B (Table 4.2, p. 59 — High/Low anchor, S&P 500): Buy at `H_{t-1} + 1.00 * R_{t-1}`; sell short at `L_{t-1} - 1.00 * R_{t-1}` (always-in, no stop).
  - Author notes (p. 58) that an N-day average range can also substitute for yesterday's range, though he prefers yesterday's single-day range.
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, years not given):
  - Open anchor 50%/50% (Table 4.3, p. 60): net `$247,850`, 1,727 trades (768 wins, 44%), avg `$143`.
  - Close anchor 100%/190% (Table 4.1, p. 59): net `$85,350`, 330 trades (133 wins, 40%), avg `$258`.
  - High/Low anchor 100%/100% (Table 4.2, p. 59): net `$80,787`, 569 trades (225 wins, 40%), avg `$141`.
- inferred numbers:
  - `R_{t-1} = H_{t-1} - L_{t-1}` [inferred] despite one prose typo on p. 58 (high minus close), consistent with p. 27 definition of range and Table 4.1–4.3 mechanics.
  - Session window 09:30–16:00 NY [inferred] for SPY RTH mapping.
- ambiguities: (1) Exact handling if a wide intraday bar hits both `O_t + 0.50 * R_{t-1}` and `O_t - 0.50 * R_{t-1}` on the same day requires intraday minute data (or a tie-break rule). (2) Exact tick offset (at level vs. 1 tick beyond) is not specified. (3) Whether true range (including overnight gap) or pure `H_{t-1} - L_{t-1}` is used is not explicitly contrasted here; prose says yesterday's range (`H - L`).

### WILLIAMS-04
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 4, pp. 61, 66–71 (section A Look at Volatility in the S&P 500, Figures 4.8–4.19); Chapter 11, p. 157
- name: S&P 500 Daily Range Volatility Breakout with Day-of-Week (TDW) Filter & Bailout Exit
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 07/02/1982–08/25/1998 (`Comm $0` on printouts)
- timeframe: daily | multi-day
- session window (New York time): Intraday stop entries during RTH 09:30–16:00 NY [inferred]; bailout exits at next profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday stop trigger & stop-loss verification)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute prior trading day's range: `R_{t-1} = H_{t-1} - L_{t-1}`.
  2. Apply the S&P 500 Trading Day of the Week (TDW) filter (p. 67):
     - Allow LONG entries only on Monday, Tuesday, or Wednesday (all days except Thursday and Friday).
     - Allow SHORT entries only on Thursday or Friday (author notes Thursday is best and Friday is a push, included in Fig. 4.18).
- trigger and direction:
  - Symmetric 50% version (Fig. 4.18, pp. 66–70):
    - Long (Mon/Tue/Wed): Buy when price trades at or above `O_t + 0.50 * R_{t-1}`.
    - Short (Thu/Fri): Sell short when price trades at or below `O_t - 0.50 * R_{t-1}`.
  - Asymmetric 40%/200% optimized version (Fig. 4.19, pp. 70–71):
    - Long (Mon/Tue/Wed): Buy when price trades at or above `O_t + 0.40 * R_{t-1}`.
    - Short (Thu/Fri): Sell short when price trades at or below `O_t - 2.00 * R_{t-1}`.
- entry price / time rule: Intraday buy stop at `O_t + k_buy * R_{t-1}` (Mon/Tue/Wed) or sell stop at `O_t - k_sell * R_{t-1}` (Thu/Fri), active from the opening print.
- stop rule: Exact S&P dollar/range stop is not explicitly restated in the pp. 66–71 prose; p. 67 says the exit is the same as the Bonds test on p. 61 (which used a `$1,500` dollar stop or `50%` of the previous day's range from entry). From Figs. 4.8–4.19 (`Avg losing trade` ~ `-$1,826` to `-$2,152` on single-day tests and `-$1,219` on Fig. 4.18), a protective stop of `50%` of prior day's range or a fixed S&P dollar stop (`~$1,500–$2,000` [inferred]) was used.
- target / exit rule: Bailout exit (first profitable opening after entry day, even if profit is 1 tick, Ch. 11 p. 157); also exit and reverse on an opposite signal if applicable.
- time exit: None beyond the Bailout exit (printouts show avg bars in winners = 1, avg bars in losers = 1–3).
- variants the author gives:
  - Individual single-day-of-week tests (Figs. 4.8–4.12 longs Mon–Fri; Figs. 4.13–4.17 shorts Mon–Fri) using 50% of prior range.
  - Combined TDW 50% symmetric version (Fig. 4.18): Long Mon/Tue/Wed at `O + 50%`, Short Thu/Fri at `O - 50%`.
  - Combined TDW asymmetric version (Fig. 4.19): Long Mon/Tue/Wed at `O + 40%`, Short Thu/Fri at `O - 200%`.
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 07/02/1982–08/25/1998, `$0` comm on printouts):
  - Fig. 4.18 (50%/50% TDW): net `$227,822.50`, 1,333 trades, 993 wins (74% on printout; prose says 75%), avg `$170.91`, PF `1.54`, max DD `-$13,737.50`.
  - Fig. 4.19 (40% buy / 200% sell TDW): net `$213,560.00`, 850 trades, 709 wins (83%), avg `$251.25`, PF `1.82`, max closed DD `-$9,712.50` / intraday DD `-$10,087.50`.
  - Single-day 50% Longs: Mon `$75,712.50` (347 trades, 85%, avg `$218.19`); Tue `$63,075.00` (294, 83%, `$214.54`); Wed `$73,297.50` (326, 85%, `$224.84`); Thu `$56,400.00` (307, 84%, `$183.71`); Fri `$60,162.50` (297, 86%, `$202.57`).
  - Single-day 50% Shorts: Mon `-$4,812.50` (277, 73%); Tue `-$21,400.00` (329, 75%); Wed `-$15,987.50` (312, 74%); Thu `+$36,250.00` (318, 75%, `$113.99`); Fri `+$26,350.00` (347, 76%, `$75.94`).
- inferred numbers:
  - Protective stop value (`50%` of prior day's range or `$1,500–$2,000` fixed stop) [inferred] because p. 67 says the exit matches the bond example (p. 61 used `$1,500` or `50%` of prior range) without printing the exact S&P stop formula.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Exact S&P protective stop (whether fixed `$1,500`, `$2,000`, or `50%` of prior day's range, and whether active on entry day) is omitted from pp. 66–71 text. (2) For Fig. 4.19 (40% buy / 200% sell), prose says applying the prior rules (which implies Mon/Tue/Wed buys and Thu/Fri sells), though the total trades (850) could also reflect a slightly different subset of days or no-overlap rule while already in a position. (3) Whether a trade open from Wednesday blocks a Thursday short or reverses it is not explicitly coded in prose (Ch. 11 rule 3 says exit and reverse on opposite signal).

### WILLIAMS-05
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 4, pp. 71–72 (section Separating Buyers from Sellers to Find Volatility Using Market Swings, Figure 4.20)
- name: S&P 500 Three-Day Swing Volatility Breakout (Talon-Style, Unfiltered)
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 07/02/1982–08/25/1998 (`Comm $0` on printout)
- timeframe: daily | multi-day
- session window (New York time): Intraday stop entries during RTH 09:30–16:00 NY [inferred]; bailout exits at next profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday stop checks)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. At the close of day `t-1` (yesterday), compute two multi-day swing values:
     - `Swing1 = H_{t-4} - L_{t-1}` (the high 3 days before yesterday minus yesterday's low; in Williams's p. 71 phrasing, evaluated on "today" for "tomorrow's opening": high 3 days ago minus today's low).
     - `Swing2 = H_{t-2} - L_{t-4}` (the high 1 day before yesterday minus the low 3 days before yesterday; in Williams's phrasing: high 1 day ago minus low 3 days ago).
  2. Set `SwingValue = max(Swing1, Swing2)`.
- trigger and direction:
  - Long: Buy on day `t` when price trades at or above `O_t + 0.80 * SwingValue` (`80%` of swing value above the open).
  - Short: Sell short on day `t` when price trades at or below `O_t - 1.20 * SwingValue` (`120%` of swing value below the open).
- entry price / time rule: Resting intraday buy stop at `O_t + 0.80 * SwingValue` and sell stop at `O_t - 1.20 * SwingValue` placed after day `t`'s open `O_t`.
- stop rule: Fixed dollar stop of `$1,750` per big S&P 500 contract (`7.00` S&P index points at `$250/pt` [inferred]).
- target / exit rule: Bailout exit (exit on the first profitable opening after entry day, Ch. 11 p. 157); exit and reverse on opposite signal.
- time exit: None beyond the Bailout exit (Fig. 4.20 shows avg bars in winners = 1, avg bars in losers = 2).
- variants the author gives: Filtered versions adding a T-Bond trend filter and TDW filter are extracted separately in `WILLIAMS-06` because they require T-Bond data.
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 4.20, S&P 500 futures, 07/02/1982–08/25/1998, `$0` comm on printout): net `$122,837.50`, 538 trades, 454 wins (84%), avg `$228.32`, PF `1.86`, max closed DD `-$13,025.00`, max intraday DD `-$13,112.50`, largest loss `-$8,150.00`.
- inferred numbers:
  - `$1,750` stop = `7.00` S&P index points [inferred] from `P. Value $2.500` per `0.01` pt.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Whether `Swing1 = H_{t-4} - L_{t-1}` and `Swing2 = H_{t-2} - L_{t-4}` take absolute values (`abs(...)`) if a strong trend makes one difference negative is not stated; taking `max(Swing1, Swing2)` will normally stay positive unless the market moved strongly in one direction over 3 days (a coder should verify whether `abs()` is needed if both differences are negative). (2) Largest losing trade (`-$8,150`) far exceeds the `$1,750` stop, indicating either overnight gaps (e.g., 1987 crash) or no intraday stop on entry day.

### WILLIAMS-06
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 4, pp. 72–73 (sections Results and One Step Further, Figure 4.21); Chapter 6, p. 85 (Figure 6.1 — misprinted chapter printout matching p. 73 stats)
- name: S&P 500 Three-Day Swing Volatility Breakout with T-Bond Filter (and TDW Combo)
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`) filtered by U.S. Treasury Bond futures, 07/02/1982–08/25/1998 (`Comm $0` on printout)
- timeframe: daily | multi-day
- session window (New York time): Intraday stop entries during RTH 09:30–16:00 NY [inferred]; bailout exits at next profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 / ES futures 1-minute; **U.S. Treasury Bond futures daily closes — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute `SwingValue = max(H_{t-4} - L_{t-1}, H_{t-2} - L_{t-4})` as in `WILLIAMS-05`.
  2. T-Bond filter (evaluated as of day `t-1` close, before day `t`'s open):
     - For LONG trades: T-Bond closing price on `t-1` is greater than T-Bond closing price 5 trading days earlier (`Bond_C_{t-1} > Bond_C_{t-6}`).
     - For SHORT trades: T-Bond closing price on `t-1` is lower than T-Bond closing price 35 trading days earlier (`Bond_C_{t-1} < Bond_C_{t-36}`). (Note: print on p. 72 has a spacing kerning gap `3 5`, reading 35 days ago.)
  3. Optional TDW filter (the One Step Further test, p. 73): restrict trades to the best S&P 500 TDWs (Mon/Tue/Wed for longs, Thu/Fri for shorts, from pp. 67–70 [inferred]).
- trigger and direction:
  - Long: Buy on day `t` when price trades at or above `O_t + 0.80 * SwingValue` (when Bond long filter holds).
  - Short: Sell short on day `t` when price trades at or below `O_t - 1.20 * SwingValue` (when Bond short filter holds).
- entry price / time rule: Resting intraday stop order at `O_t + 0.80 * SwingValue` (long) or `O_t - 1.20 * SwingValue` (short).
- stop rule: Fixed dollar stop of `$1,750` per big S&P 500 contract (`7.00` S&P index points [inferred]).
- target / exit rule: Bailout exit (first profitable opening after entry day, Ch. 11 p. 157).
- time exit: None beyond Bailout exit (avg bars in winners = 1, avg bars in losers = 3–4).
- variants the author gives: (1) Bond-filtered only (Fig. 4.21, p. 72); (2) Bond-filtered + best TDWs (the One Step Further test, p. 73; matching printout appears mislabeled as Fig. 6.1 on p. 85).
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 07/02/1982–08/25/1998, `$0` comm):
  - Bond-filtered (Fig. 4.21, p. 72): net `$82,987.50`, 295 trades, 258 wins (87%), avg `$281.31`, PF `2.26`, max DD `-$5,250.00`, largest loss `-$2,075.00`.
  - Bond + TDW filtered (p. 73 prose & Fig. 6.1 p. 85): net `$76,400.00`, 172 trades, 156 wins (90%), avg `$444.19`, PF `3.69`, max DD `-$5,912.50`, largest loss `-$2,075.00`.
- inferred numbers:
  - Exact TDW days for the One Step Further test (Mon/Tue/Wed longs, Thu/Fri shorts) [inferred] from Chapter 4's immediately preceding S&P TDW section (p. 67), as p. 73 says only the best TDWs.
  - `$1,750` stop = `7.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Page 72 prints `3 5 days ago` with a space between `3` and `5`; it is almost certainly `35 days ago`, though a coder should note the typesetting artifact. (2) Exact TDWs used in the p. 73 / Fig. 6.1 test are not re-listed on p. 73.

### WILLIAMS-07
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 6, pp. 82–86 (section The Market Is Not a Coin Flip, Tables 6.1, 6.3, 6.4, 6.5)
- name: S&P 500 Trading Day of the Week (TDW) Monday Bias (Intraday & 3-Day Hold)
- market & period the author used: S&P 500 futures, 1982–1998 (17 years of data, p. 87)
- timeframe: daily | multi-day
- session window (New York time): Entry Monday RTH open 09:30 NY [inferred]; exit Monday RTH close 16:00 NY [inferred] (or close 3 trading days later)
- inputs needed: Daily bars SPY: O, H, L, C; or ES futures 1-minute (RTH open/close)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Today is Monday (the stated bullish bias day for the S&P 500).
- trigger and direction: Go long S&P 500 on Monday's open.
- entry price / time rule: Market on Open (MOO) on Monday.
- stop rule: not given (author presents this as an unfiltered bias test / building block, not a full standalone stopped system).
- target / exit rule: None; time exit only.
- time exit:
  - Intraday bias test (pp. 84–85): Market on Close (MOC) on Monday (same day).
  - Three-day hold bias test (Table 6.5, p. 86): Exit on the close 3 trading days after entry.
- variants the author gives: (1) Same-day open-to-close Monday hold; (2) 3-day hold starting on Monday's open (Table 6.5); (3) Short bias observation on Thursday/Friday (Table 6.1 shows negative average `Close - Open` on Thursday `-.044` and Friday `-.1164`).
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 1982–1998, sample trade count not printed in tables):
  - Table 6.1 (p. 82, avg `Close - Open` in index points): Mon `+.631`, Tue `+.130`, Wed `+.221`, Thu `-.044`, Fri `-.1164`.
  - Prose p. 85 (Monday open-to-close): 57% closed above open, avg profit `$109` per trade. (Note: Table 6.4 on p. 84 prints `57%, +$109` on the Friday row and `50%, +$45` on Monday — see ambiguities.)
  - Table 6.5 (p. 86, Monday open, 3-day hold): 57% up, avg profit `$212` per trade.
- inferred numbers:
  - Entry 09:30 NY / exit 16:00 NY [inferred] for SPY RTH mapping.
- ambiguities: (1) Significant typesetting discrepancy between prose/Table 6.1 and Tables 6.3–6.4: Table 6.1 (p. 82) and prose (pp. 83, 85, 87) clearly identify Monday as the strongest S&P open-to-close rally day (`+.631` pts; `57%`, `+$109`) and Friday as negative (`-.1164`), whereas Table 6.4 (p. 84) prints `57% / +$109` on the Friday row and `50% / +$45` on Monday (and Table 6.3 prints `57% / +$134` on Friday). Coders testing day-of-week biases should test all 5 weekdays individually. (2) For the 3-day hold (Table 6.5), whether exiting three days later means Wednesday's close (day 3 inclusive) or Thursday's close (Monday + 3 trading days) is not clarified. (3) Holiday-shortened weeks (Tuesday after Monday holiday) are not addressed.

### WILLIAMS-08
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 6, pp. 86–87 (Figure 6.2)
- name: S&P 500 Monday Open + 5% of Friday's Range Breakout
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 07/02/1982–08/26/1998 (`Comm $0` on printout)
- timeframe: intraday
- session window (New York time): Entry after Monday RTH open 09:30 NY [inferred]; exit Monday RTH close 16:00 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday breakout fill and stop check)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Today is Monday.
  2. Compute Friday's (previous trading day's) daily range: `R_Fri = H_Fri - L_Fri`.
- trigger and direction: Go long on Monday when price trades at or above `O_Mon + 0.05 * R_Fri` (text prints `+.05 percent`, which means `0.05` = `5%` of Friday's range; see ambiguities).
- entry price / time rule: Resting buy stop at `O_Mon + 0.05 * R_Fri` placed immediately after Monday's open.
- stop rule: Not stated in prose on p. 86, but Fig. 6.2 prints `Largest losing trade $-3,000.00`, indicating a fixed `$3,000` protective stop (`12.00` S&P index points [inferred]).
- target / exit rule: No fixed profit target; hold to close (author notes better exits like Bailout could be substituted).
- time exit: Market on Close (MOC) on Monday (entry day; Fig. 6.2 confirms `Avg # bars in winners = 0`, `Avg # bars in losers = 0`).
- variants the author gives: Generalizes the template to any market's best TDW (e.g., T-Bonds on Tuesday open + 70% of Monday's range, p. 87).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 6.2, S&P 500 futures, 07/02/1982–08/26/1998, `$0` comm): net `$95,150.00`, 758 trades, 435 wins (57%), avg `$125.53`, PF `1.49`, max DD `-$16,337.50`, largest loss `-$3,000.00`.
- inferred numbers:
  - Multiplier `5%` (`0.05`) rather than `0.05%` (`0.0005`) [inferred] because `0.05%` of a ~4.45-pt S&P range is `0.002` points (smaller than one tick) and would fill nearly 100% of Mondays, whereas 758 trades across ~835 Mondays (~91% fill rate) matches a `5%` (`0.05 * R_Fri`) offset.
  - Protective stop `$3,000` (`12.00` S&P points) [inferred] from Fig. 6.2's exact `-$3,000.00` largest losing trade.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Text literally prints `+.05 percent` on p. 86, which a literal reader could read as `0.0005` instead of `0.05` (`5%`). (2) Stop rule is omitted from prose despite the `-$3,000.00` cap visible in Fig. 6.2. (3) Holiday Mondays are not addressed.

### WILLIAMS-09
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 6, pp. 87–89 (Table 6.6)
- name: S&P 500 Best Trading Days of the Month (TDM) Three-Day Hold
- market & period the author used: S&P 500 futures, 1982–1998 (Table 6.6)
- timeframe: multi-day
- session window (New York time): Entry at RTH open 09:30 NY [inferred] on qualifying TDM; exit at RTH close 16:00 NY [inferred] 3 trading days later
- inputs needed: Daily bars SPY: O, H, L, C; or ES futures 1-minute (for intraday stop checks after entry day)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Count the sequential trading day number within the current calendar month (excluding weekends and market holidays), where the first trading day of the month is `TDM = 1`.
  2. Today's TDM is one of the seven S&P 500 bias days in Table 6.6: `TDM in {6, 7, 8, 19, 20, 21, 22}`. (Note: months with fewer than 22 trading days naturally omit TDM 22, etc.)
- trigger and direction: Go long on the open of TDM 6, 7, 8, 19, 20, 21, or 22.
- entry price / time rule: Market on Open (MOO) on the qualifying TDM.
- stop rule: Two conflicting figures appear on p. 88: paragraph 1 states a `$2,500` stop (`10.00` S&P index points [inferred]); paragraph 5 states **no stop on entry day**, followed by a `$2,000` stop (`8.00` S&P index points [inferred]) active after entry day.
- target / exit rule: No fixed profit target; exit via stop or time exit.
- time exit: Market on Close (MOC) on the third trading day after entry (`entry_day + 3`).
- variants the author gives: Author recommends not trading TDMs blindly, instead stacking them with TDW, patterns, or intermarket setups. (Table 6.7 gives the T-Bond equivalent TDMs: 8, 18, 19, 20, 21, 22.)
- author's stated results (label as claims; numbers, sample size, years): Claim (Table 6.6, S&P 500 futures, 1982–1998; prose p. 88 sums total profit as `$387,320` across the 7 days):
  - TDM 6: `$48,787` | 166 trades / 97 wins (58%) | avg `$293` | DD `$13,025`
  - TDM 7: `$54,212` | 168 trades / 212 [sic, print typo] (60%) | avg `$322` | DD `$6,100`
  - TDM 8: `$51,312` | 175 trades / 102 wins (printed 68%, though 102/175 = 58.3%) | avg `$293` | DD `$10,675`
  - TDM 19: `$64,162` | 145 trades / 84 wins (57%) | avg `$442` | DD `$8,187`
  - TDM 20: `$55,600` | 110 trades / 60 wins (54%) | avg `$505` | DD `$11,825`
  - TDM 21: `$70,875` | 75 trades / 48 wins (64%) | avg `$945` | DD `$7,750`
  - TDM 22: `$42,375` | 61 trades / 40 wins (65%) | avg `$694` | DD `$10,075`
- inferred numbers:
  - `$2,000` stop = `8.00` S&P points, `$2,500` stop = `10.00` S&P points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Page 88 states `$2,500` stop at the top of the page and then omitting the stop on entry day and applying a `$2,000` stop thereafter near the bottom of the same page. (2) Table 6.6 tests each TDM independently (overlapping 3-day holds on consecutive TDMs 6–7–8 and 19–20–21–22); combining all 7 in one portfolio requires deciding whether to allow concurrent positions or ignore new entries while already long. (3) Whether closing on the third day after entry means `t+3` (4 trading sessions inclusive) or the 3rd session inclusive (`t+2`) is slightly ambiguous. (4) Page 87 introduces TDMs as long or short entries, yet Table 6.6 does not mark any of the 7 S&P TDMs as short; context on p. 88 (rally tendencies) indicates all 7 are long buys.

### WILLIAMS-10
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, p. 94 (section The Common Element)
- name: S&P 500 Consecutive Down Closes Mean-Reversion Buy (1-Day & 3-Day)
- market & period the author used: S&P 500 futures, July 1982–February 1998
- timeframe: daily | multi-day
- session window (New York time): Entry at RTH open 09:30 NY [inferred] on day `t+1`; exit at RTH close 16:00 NY [inferred] on day `t+2` (or `t+1`, see ambiguities)
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; or ES futures 1-minute (for intraday stop checks)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Variant A (1 down close): Today's close is lower than yesterday's close (`C_t < C_{t-1}`).
  2. Variant B (3 consecutive down closes): Three consecutive lower closes (`C_t < C_{t-1}` AND `C_{t-1} < C_{t-2}` AND `C_{t-2} < C_{t-3}`).
- trigger and direction: Go long on the next trading day's open (`t+1`).
- entry price / time rule: Market on Open (MOO) on day `t+1`.
- stop rule: Fixed protective dollar stop of `$3,250` per big S&P 500 contract (`13.00` S&P index points [inferred]).
- target / exit rule: None; stop or time exit only.
- time exit: Exit on the next close (see ambiguities: either close of day `t+2` [next day's close] or close of entry day `t+1`).
- variants the author gives: Baseline benchmark (buy every day, exit next close, `$3,250` stop); 1-down-close filter; 3-consecutive-down-closes filter.
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, July 1982–February 1998):
  - Buy every day baseline: 2,064 trades, 52% accuracy, avg `$134`.
  - After 1 down close: 1,334 trades, 52% accuracy, avg `$212`.
  - After 3 consecutive down closes: 248 trades, 58% accuracy, avg `$353`.
- inferred numbers:
  - `$3,250` stop = `13.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) entering tomorrow and exiting on the next close — notice the buy-every-day baseline had 2,064 trades over ~15.6 years (~3,950 trading days), which is almost exactly half of all trading days (`3,950 / 2 ≈ 1,975`–`2,064`), strongly implying each trade is held across **2 days** (buy open of `t+1`, exit close of `t+2`), preventing entry on day `t+2` while already long! Coders should test both `t+2` close (matching the trade count) and `t+1` close. (2) Whether down close means `C_t < C_{t-1}` (close-to-close) or `C_t < O_t` (open-to-close) is not explicitly formula-printed here, though close-to-close is standard in Ch. 7.

### WILLIAMS-11
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, p. 95 (section The Common Element)
- name: S&P 500 30-Day Uptrend / 9-Day Pullback Buy (All Days & Monday-Only)
- market & period the author used: S&P 500 futures, July 1982–February 1998 [inferred from p. 94 immediately preceding test]
- timeframe: multi-day
- session window (New York time): Entry at RTH open 09:30 NY [inferred] on day `t+1`; exit at RTH close 16:00 NY [inferred] on day `t+2`
- inputs needed: Daily bars SPY: O, H, L, C; or ES futures 1-minute (for intraday stop checks)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Uptrend filter: Today's close is strictly greater than the close 30 trading days ago (`C_t > C_{t-30}`).
  2. Short-term pullback filter: Today's close is strictly lower than the close 9 trading days ago (`C_t < C_{t-9}`).
  3. Optional Monday TDW variant: Entry day `t+1` is Monday (so setup day `t` is Friday).
- trigger and direction: Go long on tomorrow's open (`t+1`).
- entry price / time rule: Market on Open (MOO) on day `t+1`.
- stop rule: Not explicitly restated in the p. 95 paragraph; `$3,250` protective stop (`13.00` S&P points) [inferred] carried forward from the immediately preceding p. 94 baseline test.
- target / exit rule: None; stop or time exit only.
- time exit: Exit on the next day's close (close of day `t+2`, i.e., 1 full trading day after entry day).
- variants the author gives: (1) All days of week; (2) Monday entries only.
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, July 1982–February 1998 [inferred]):
  - All days: 354 trades, 57% accuracy, avg `$421` per trade.
  - Monday only: 59% accuracy, avg `$672` per trade (trade count not given).
- inferred numbers:
  - Test period July 1982–February 1998 and `$3,250` stop (`13.00` S&P points) [inferred] from continuity with the p. 94 benchmark test on the prior page.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Exact stop size on p. 95 is not repeated (could be `$3,250` from p. 94 or unstopped). (2) Whether the following day's close means `t+2` close (1 day after entry day `t+1`) or `t+1` close (same day as entry, i.e., the day after setup day `t`) can be read two ways; consistent with p. 94's trade count, `t+2` close is the primary reading.

### WILLIAMS-12
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 95–98 (Figures 7.2, 7.3)
- name: S&P 500 Outside Day with Down Close + Lower Open Buy
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 07/02/1982–08/27/1998 (`Comm $0` on printouts)
- timeframe: multi-day
- session window (New York time): Entry at RTH open 09:30 NY [inferred] on day `t+1`; bailout exit at first profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; or ES futures 1-minute (for intraday stop checks)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Setup day `t` is an outside day: `H_t > H_{t-1}` AND `L_t < L_{t-1}`.
  2. Setup day `t` closes strictly below the prior day's low: `C_t < L_{t-1}`.
  3. Entry day `t+1` opens strictly lower than setup day `t`'s close: `O_{t+1} < C_t`.
  4. Optional TDW variant (Fig. 7.3, p. 97): Entry day `t+1` is NOT Thursday (take entries on Monday, Tuesday, Wednesday, or Friday only).
- trigger and direction: Go long on day `t+1`'s open.
- entry price / time rule: Market on Open (MOO) on day `t+1` (once `O_{t+1} < C_t` is observed at the open).
- stop rule: Fixed protective dollar stop of `$2,000` per big S&P 500 contract (`8.00` S&P index points [inferred]).
- target / exit rule: Bailout exit — exit at the market on the first profitable opening after entry day (even 1 tick profit, Ch. 11 p. 157).
- time exit: None beyond the Bailout exit (printouts show avg bars in winners = 2, avg bars in losers = 1).
- variants the author gives: (1) All days of week (Fig. 7.2); (2) Exclude Thursday entries (Fig. 7.3); (3) T-Bonds version with `$1,500` stop (Figs. 7.4–7.5, p. 97–98).
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 07/02/1982–08/27/1998, `$0` comm):
  - All days (Fig. 7.2, p. 96): net `$52,062.50`, 109 trades, 93 wins (85%), avg `$477.64`, PF `2.62`, max DD `-$8,000.00`, avg/largest loss `-$2,000.00`.
  - Exclude Thursday (Fig. 7.3, p. 97): net `$50,037.50`, 90 trades, 78 wins (86%), avg `$555.97`, PF `3.07`, max DD `-$6,000.00`, largest loss `-$2,150.00`.
- inferred numbers:
  - `$2,000` stop = `8.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Page 95 prose says buying on the opening of the day after the outside day when that session opens below the outside day's close — the next opening refers to that same tomorrow (`t+1`, the day after the outside day) opening below `C_t`, not `t+2`; confirmed by the Bonds description on p. 97 (the bond description, which enters on the lower opening immediately following the outside day). (2) In practice on live markets, executing literally at `O_{t+1}` after checking `O_{t+1} < C_t` requires either pre-open indication/limit order below `C_t` or entering immediately after the opening print (e.g., 09:31 NY).

### WILLIAMS-13
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 98–99 (Figure 7.6)
- name: S&P 500 Three Consecutive Up Closes with Third Close Above Prior High — Tuesday-to-Wednesday Sell
- market & period the author used: S&P 500 futures, 1986–1998
- timeframe: multi-day
- session window (New York time): Entry Wednesday RTH open 09:30 NY [inferred]; bailout exit at first profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; or ES futures 1-minute (for intraday stop checks)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Setup day `t` is Tuesday.
  2. Setup day `t` is the third consecutive up close (`C_t > C_{t-1}` AND `C_{t-1} > C_{t-2}` AND `C_{t-2} > C_{t-3}`).
  3. Setup day `t` closes strictly above the previous day's (Monday's) high: `C_t > H_{t-1}`.
- trigger and direction: Sell short on Wednesday (day `t+1`).
- entry price / time rule: Market on Open (MOO) on Wednesday [inferred] (prose states that this sets up Wednesday shorts without explicitly writing on the open; see ambiguities).
- stop rule: Fixed protective dollar stop of `$2,000` per big S&P 500 contract (`8.00` S&P index points [inferred]).
- target / exit rule: Bailout exit (exit at market on the first profitable opening after entry day, Ch. 11 p. 157).
- time exit: None beyond the Bailout exit.
- variants the author gives: T-Bonds version on Thursday setting up sells for Friday (`$1,500` stop, 1989–Aug 1998, 28 trades, 89% accuracy, `$13,303` net).
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 1986–1998): 25 trades, 19 winners (76%), net profit `$21,487` (`$859.48` avg/trade implied).
- inferred numbers:
  - Entry at Wednesday MOO [inferred] because no intraday breakout/fade price level is specified and p. 99 compares it directly with the prior pattern's MOO/bailout format.
  - `$2,000` stop = `8.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Exact Wednesday entry method (MOO vs. intraday break of Tuesday's low, as in a Smash Day) is not explicitly specified in the p. 99 text; MOO is inferred from the surrounding section, though testing both MOO and a break of `L_Tue` is prudent. (2) Whether Tuesday must be strictly preceded by a down close on `t-3` (exactly 3 up closes) or at least 3 up closes (`>= 3`) is not stated; Fig. 7.6 shows 4 bars where bars 2, 3, 4 close consecutively higher.

### WILLIAMS-14
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 101–102, 104–108, 113 (sections My Smash Day Patterns and How to Use Smash Day Patterns, Figures 7.7–7.9, 7.12–7.17)
- name: Regular Smash Day Reversal (Naked Close Buy & Sell)
- market & period the author used: Multi-market chart examples (Silver, Wheat, etc., daily bars) plus explicit note (p. 113) applying to 5-minute, 30-minute, and 60-minute intraday charts across markets; no S&P 500 backtest table printed
- timeframe: daily | intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred] for daily or intraday 5-/30-/60-min bars
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday breakout trigger or intraday bar aggregation)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Smash Day Buy Setup (bar `t`):** Bar `t` closes strictly below the previous bar's low (`C_t < L_{t-1}`, a naked close). Author notes the strongest examples also close below the prior 3 to 8 bars' lows.
  2. **Smash Day Sell Setup (bar `t`):** Bar `t` closes strictly above the previous bar's high (`C_t > H_{t-1}`). Author notes strongest examples also break out above a trading range.
  3. **Optional context qualifiers (pp. 104–105, 113):** Use either (a) in sharp trends to re-enter with the trend (buy smash down days in an uptrend; sell smash up days in a downtrend), or (b) in a choppy trading range to catch false-breakout reversals; author advises stacking with TDW, TDM, overbought/oversold, or intermarket bias.
- trigger and direction:
  - **Long:** On the very next bar (`t+1`) only, buy if price reverses and trades above the Smash Day's high (`H_t`).
  - **Short:** On the very next bar (`t+1`) only, sell short if price reverses and trades at or below the Smash Day's low (`L_t`).
- entry price / time rule: Resting stop order placed at `H_t` (plus 1 tick [inferred]) for longs, or `L_t` (minus 1 tick [inferred] — note p. 102 says reaching the smash day low for sells and trading above the smash day high for buys), valid ONLY for bar `t+1`. Cancel if not filled on bar `t+1`.
- stop rule: Not given specifically for Smash Days; apply Ch. 11 universal dollar stop (e.g., `$1,750–$2,500` on S&P 500 per p. 224 [inferred]) or opposite extreme of the Smash Day (`L_t` for longs, `H_t` for shorts [inferred]).
- target / exit rule: Not given specifically for Smash Days; apply Ch. 11 Bailout exit (first profitable opening) or exit-and-reverse on opposite signal [inferred].
- time exit: Entry setup expires at the end of bar `t+1` if not triggered; holding-period time exit not given.
- variants the author gives: (1) Daily bars vs. intraday 5-minute, 30-minute, or 60-minute bars (p. 113); (2) With-trend pullback entry vs. choppy trading-range false breakout entry (pp. 104–105); (3) Requiring close beyond prior 3–8 days' lows/highs.
- author's stated results (label as claims; numbers, sample size, years): Claim: no statistical backtest table or win-rate numbers given; illustrated via hand-selected historical charts only.
- inferred numbers:
  - 1-tick breakout offset above `H_t` / below `L_t` [inferred] for stop-order execution.
  - Protective stop (`$1,750–$2,500` or Smash Day low/high) and Bailout exit [inferred] from Ch. 11 (p. 157) and Ch. 14 (p. 224) since Ch. 7 omits explicit stops/exits for Smash Days.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) No mechanical definition of sharp trend or choppy trading range is provided. (2) Exact stop-loss and profit-taking exit are omitted in the Smash Day section. (3) Whether an opening gap on `t+1` already above `H_t` (for buys) or below `L_t` (for sells) fills at `O_{t+1}` or invalidates the setup is not stated.

### WILLIAMS-15
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 102–105, 113 (Figures 7.10, 7.11)
- name: Hidden Smash Day Reversal (Buy & Sell)
- market & period the author used: Stylized pattern diagrams (Figs. 7.10–7.11) and general multi-market daily/intraday application (5-, 30-, 60-minute bars, p. 113); no S&P 500 backtest table printed
- timeframe: daily | intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred] for daily or intraday 5-/30-/60-min bars
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday trigger or bar aggregation)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Hidden Smash Day Buy Setup (bar `t`):**
     - Bar `t` has an up close (`C_t > C_{t-1}`).
     - Bar `t` closes in the lower 25% of its own range: `(C_t - L_t) / (H_t - L_t) <= 0.25` (with `H_t > L_t`).
     - In the best patterns (p. 102), bar `t` also closes below its own opening price (`C_t < O_t`).
  2. **Hidden Smash Day Sell Setup (bar `t`):**
     - Bar `t` has a down close (`C_t < C_{t-1}`).
     - Bar `t` closes in the upper 25% of its own range: `(H_t - C_t) / (H_t - L_t) <= 0.25` (i.e., `(C_t - L_t) / (H_t - L_t) >= 0.75`).
     - Bar `t` closes above its own opening price (`C_t > O_t`, stated as a requirement on p. 104).
  3. **Background qualifier (p. 104):** Author advises taking Hidden Smash signals when aligned with background tools such as TDW, TDM, intermarket relationships, overbought/oversold, or trend.
- trigger and direction:
  - **Long:** On the very next bar (`t+1`) only, go long if price rallies above bar `t`'s high (`H_t`).
  - **Short:** On the very next bar (`t+1`) only, go short if price falls below bar `t`'s low (`L_t`).
- entry price / time rule: Resting stop order above `H_t` (long) or below `L_t` (short), active ONLY for bar `t+1`.
- stop rule: Not given specifically for Hidden Smash Days; apply Ch. 11 universal dollar stop (`$1,750–$2,500` on S&P 500 per p. 224 [inferred]) or opposite extreme of bar `t` [inferred].
- target / exit rule: Not given specifically for Hidden Smash Days; apply Ch. 11 Bailout exit (first profitable opening) or exit-and-reverse on opposite signal [inferred].
- time exit: Setup expires at the close of bar `t+1` if untriggered; holding-period time exit not given.
- variants the author gives: (1) With vs. without the `C_t < O_t` requirement on the buy side (in the strongest instances, p. 102); (2) Daily bars vs. 5-, 30-, or 60-minute intraday bars (p. 113).
- author's stated results (label as claims; numbers, sample size, years): Claim: no statistical backtest results given.
- inferred numbers:
  - Protective stop (`$1,750–$2,500` or bar `t` low/high) and Bailout exit [inferred] from Ch. 11 / Ch. 14.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) On the buy side, `C_t < O_t` is described as characterizing the strongest instances (optional filter), whereas on the sell side `C_t > O_t` is stated directly as part of the pattern definition. (2) Exact handling of a gap opening past `H_t` (buy) or `L_t` (sell) on bar `t+1` is not stated. (3) No stop or exit rule is given in this section.

### WILLIAMS-16
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 108–113 (section Specialists' Trap, Figures 7.18–7.25)
- name: Specialists' Trap (Buy & Sell)
- market & period the author used: Multi-market chart examples (Gold, Exxon stock, etc., Figs. 7.18–7.25) plus explicit applicability to intraday 5-, 30-, and 60-minute bars (p. 113); no S&P 500 backtest table printed
- timeframe: daily | intraday | multi-day
- session window (New York time): RTH 09:30–16:00 NY [inferred] for daily or 5-/30-/60-min bars
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C, N-day ranges; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday breakout fill or bar aggregation)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Specialists' Sell Trap Setup:**
     - Prior trend is UP (uptrending market).
     - Price then moves sideways in a congestion box for `5 to 10` consecutive bars (days).
     - On breakout bar `t`, price breaks above the congestion box and closes strictly above the highest high of the entire 5–10 bar trading range (`C_t > max(H_{t-1}, ..., H_{t-N})`, where `N in [5, 10]`).
     - Record the true low of breakout bar `t`: `TrueLow_t = min(L_t, C_{t-1})`.
  2. **Specialists' Buy Trap Setup:**
     - Prior trend is DOWN (downtrending market).
     - Price then stabilizes sideways in a congestion box for `5 to 10` consecutive bars (days).
     - On breakdown bar `t`, price breaks below the congestion box and closes strictly below the lowest low of the entire 5–10 bar trading range (`C_t < min(L_{t-1}, ..., L_{t-N})`, where `N in [5, 10]`).
     - Record the true high of breakdown bar `t`: `TrueHigh_t = max(H_t, C_{t-1})`.
- trigger and direction:
  - **Short (Sell Trap):** Go short if price falls below `TrueLow_t` within the next `1 to 3` bars (`t+1` through `t+3`).
  - **Long (Buy Trap):** Go long if price rallies above `TrueHigh_t` within the next `1 to 3` bars (`t+1` through `t+3`; 1–3 day window stated explicitly on the sell side and applied symmetrically to the buy side [inferred]).
- entry price / time rule: Resting sell stop below `TrueLow_t` (for sell trap) or buy stop above `TrueHigh_t` (for buy trap), kept active across bars `t+1` through `t+3`.
- stop rule: Not given specifically for Specialists' Trap; apply Ch. 11 universal dollar stop (`$1,750–$2,500` on S&P 500 per p. 224 [inferred]) or breakout bar extreme (`TrueHigh_t` for shorts, `TrueLow_t` for longs [inferred]).
- target / exit rule: Not given specifically; apply Ch. 11 Bailout exit (first profitable opening) or exit-and-reverse on opposite signal [inferred].
- time exit: Entry setup expires after bar `t+3` if untriggered; holding-period time exit not given.
- variants the author gives: Daily bars vs. 5-minute, 30-minute, or 60-minute intraday bars (p. 113); author stresses adding external qualifiers (TDW, TDM, intermarket) rather than trading price structure alone.
- author's stated results (label as claims; numbers, sample size, years): Claim: no statistical backtest results given; demonstrated on visual charts only.
- inferred numbers:
  - `1 to 3` bar trigger window on the buy trap [inferred] by symmetry with the explicitly stated 1–3 day window on the sell trap (p. 109).
  - Standard definition `TrueLow_t = min(L_t, C_{t-1})` and `TrueHigh_t = max(H_t, C_{t-1})` [inferred] from Williams's phrase true low and true high.
  - Protective stop and Bailout exit [inferred] from Ch. 11 / Ch. 14.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) No quantitative definition is given for uptrending or downtrending market or moving sideways in a 5-to-10-day consolidation box (e.g., max box width or ATR ratio). (2) Exact stop and exit rules are omitted in this section.

### WILLIAMS-17
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 113–117 (section Oops! This Is Not a Mistake, Figures 7.26–7.28, 7.31)
- name: S&P 500 Oops! Gap Reversal (Buy & Sell with TDW Filter)
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 09/15/1987–08/28/1998 (`Comm $0` on printouts)
- timeframe: multi-day
- session window (New York time): Gap evaluated at RTH open 09:30 NY [inferred]; intraday stop trigger during RTH 09:30–16:00 NY [inferred]; bailout exit at next profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday trigger & stop verification)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Oops! Buy Setup (S&P 500, Fig. 7.28):**
     - Today is Monday, Tuesday, or Friday (any day of the week EXCEPT Wednesday or Thursday, p. 114).
     - Today's opening price gaps strictly below the previous trading day's low: `O_t < L_{t-1}`.
  2. **Oops! Sell Setup (S&P 500, Fig. 7.31):**
     - Today is Thursday (best sell day in S&P 500, p. 117).
     - Today's opening price gaps strictly above the previous trading day's high: `O_t > H_{t-1}`.
- trigger and direction:
  - **Long:** After `O_t < L_{t-1}`, buy on a stop when intraday price rallies back up to `L_{t-1}` (Fig. 7.26).
  - **Short:** After `O_t > H_{t-1}`, sell short on a stop when intraday price falls back down to `H_{t-1}` (Fig. 7.27).
- entry price / time rule: Place a resting buy stop at `L_{t-1}` (for buy gap) or sell stop at `H_{t-1}` (for sell gap) immediately after the opening print confirms the gap; valid for entry day `t` only.
- stop rule: Fixed flat dollar stop of `$2,000` per big S&P 500 contract (`8.00` S&P index points [inferred]) on both longs (p. 114, Fig. 7.28) and shorts (Fig. 7.31 shows exact `-$2,000.00` avg and largest loss).
- target / exit rule: Bailout exit — exit at the market on the first profitable opening after entry day (p. 114 notes trade usually lasts ~1.5 days, exiting on tomorrow's open; Ch. 11 p. 157).
- time exit: None beyond the Bailout exit (Fig. 7.28 avg bars in winners/losers = 1; Fig. 7.31 avg bars in winners/losers = 2).
- variants the author gives:
  - T-Bonds Oops! buy (excl. Wed, `$1,800` stop, bailout, Fig. 7.29) and sell (Wed only, `$1,000` stop, 4-day bailout, Fig. 7.30).
  - S&P 500 Oops! filtered by 9-day MA trend -> extracted in `WILLIAMS-18`.
  - S&P 500 Oops! filtered by end-of-month (> 17th TDM) -> extracted in `WILLIAMS-19`.
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 09/15/1987–08/28/1998, `$0` comm on printouts):
  - Buy excl. Wed/Thu (Fig. 7.28, p. 116): net `$42,687.50`, 98 trades, 81 wins (82%), avg `$435.59` (prose p. 114 says `$438`), PF `2.25`, max DD `-$6,000.00`, largest/avg loss `-$2,000.00`.
  - Sell Thursday only (Fig. 7.31, p. 117): net `$14,200.00`, 60 trades, 47 wins (78%), avg `$236.67`, PF `1.54`, max closed DD `-$6,725.00`, max intraday DD `-$7,012.50`, largest/avg loss `-$2,000.00`.
- inferred numbers:
  - `$2,000` stop = `8.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Whether the entry stop is placed exactly at `L_{t-1}` / `H_{t-1}` or 1 tick beyond is not specified; prose says returning to the prior day low for buys or prior day high for sells, and Figs. 7.26–7.27 point directly to the prior low/high line. (2) Minimum gap size beyond `L_{t-1}` / `H_{t-1}` (e.g., strictly `<` by 1 tick) is not specified. (3) For the Thursday short (Fig. 7.31), prose does not explicitly restate the stop/exit, though the printout's exact `-$2,000.00` average and largest losing trade confirms the `$2,000` stop and bailout exit.

### WILLIAMS-18
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 117–120 (section S&P Oops! Trading, Figures 7.34, 7.35)
- name: S&P 500 Oops! with 9-Day Moving Average Oversold/Overbought Filter (Krutsinger Filter)
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), 09/15/1987–08/28/1998 (`Comm $0` on printouts)
- timeframe: daily | multi-day
- session window (New York time): Gap evaluated at RTH open 09:30 NY [inferred]; intraday stop trigger during RTH 09:30–16:00 NY [inferred]; exit at first profitable RTH open (or same-day close — see ambiguities)
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday stop trigger & stop-loss verification)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute the 9-day simple moving average of daily closes: `SMA9_k = mean(C_k, ..., C_{k-8})`.
  2. **S&P 500 Buy Setup (Fig. 7.34, p. 119):**
     - Oversold 9-day trend: prior day's 9-day MA is strictly less than the 9-day MA one day earlier (`SMA9_{t-1} < SMA9_{t-2}`, i.e., falling 9-day MA — generalized from the Bond example on p. 118 comparing Friday's 9-day MA below Thursday's; see ambiguities).
     - Today is Tuesday, Wednesday, or Friday.
     - Oops! buy gap: today opens strictly below yesterday's low (`O_t < L_{t-1}`).
  3. **S&P 500 Sell Setup (Fig. 7.35, pp. 119–120):**
     - Overbought 9-day trend: prior day's 9-day MA is strictly greater than the 9-day MA one day earlier (`SMA9_{t-1} > SMA9_{t-2}`, i.e., rising 9-day MA — matching p. 118 Tuesday's 9-day MA exceeding Monday's for a Wednesday sell).
     - Today is Wednesday.
     - Oops! sell gap: today opens strictly above yesterday's high (`O_t > H_{t-1}`).
- trigger and direction:
  - **Long:** Buy on a stop when intraday price rallies back to `L_{t-1}`.
  - **Short:** Sell short on a stop when intraday price falls back to `H_{t-1}`.
- entry price / time rule: Resting stop order at `L_{t-1}` (long) or `H_{t-1}` (short) active during day `t` after the opening gap is observed.
- stop rule: Fixed flat dollar stop of `$2,000` per big S&P 500 contract (`8.00` S&P index points [inferred]) — confirmed by Fig. 7.34 (`Avg losing trade -$2,026.39`, `Largest -$2,237.50`) and Fig. 7.35 (`Avg/Largest losing trade -$2,000.00`).
- target / exit rule: Bailout exit (first profitable opening after entry day); see ambiguities regarding conflicting prose comments (entering and exiting within the same day on p. 119 vs. exiting at the first profitable opening after holding three days on p. 118 for Bonds).
- time exit: None beyond Bailout exit (Fig. 7.34 shows `Avg # bars in winners = 1`, `Avg # bars in losers = 0`; Fig. 7.35 shows `Avg # bars in winners = 1`, `Avg # bars in losers = 2`).
- variants the author gives: T-Bonds 9-day MA Oops! buys (excl. Thu, Fig. 7.32) and sells (Wed, Fig. 7.33), p. 118.
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, 09/15/1987–08/28/1998, `$0` comm):
  - Buy (Tue/Wed/Fri, Fig. 7.34, p. 119): net `$22,362.50` (prose p. 119 says `$22,650`), 49 trades, 40 wins (81%), avg `$456.38`, PF `2.22`, max DD `-$4,925.00`, largest loss `-$2,237.50`.
  - Sell (Wed, Fig. 7.35, pp. 119–120): net `$18,962.50`, 39 trades (prose says 35 trades, which is actually the 35 winners out of 39 total!), 35 wins (89%), avg `$486.22`, PF `3.37`, max DD `-$4,000.00`, largest/avg loss `-$2,000.00`.
- inferred numbers:
  - `$2,000` stop (`8.00` S&P index points) [inferred] from Figs. 7.34–7.35 average/largest loss values.
  - Rolling 1-day slope of 9-day SMA (`SMA9_{t-1} < SMA9_{t-2}` for buy, `>` for sell) [inferred] generalized from p. 118's weekday phrasing.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) **Major publisher caption error on Fig. 7.35 (p. 120):** Fig. 7.35 is captioned Oops! after the 17th trading day of the month, yet its exact numbers (`$18,962.50`, `89%`, `35` winners, `$486.22` avg) match the prose on p. 119 for the Wednesday 9-day MA overbought sell test! (2) On p. 118 for Bonds, Williams describes the oversold rule as comparing Friday's 9-day MA below Thursday's (which literally refers only to the prior week's Friday vs. Thursday, OR was a slip for the prior day's 9-day MA being below two days earlier, as confirmed by the next sentence for Wednesday sells: Tuesday's 9-day MA exceeding Monday's). Coders should test the rolling `SMA9_{t-1} < SMA9_{t-2}` (and optionally compare Friday-vs-Thursday weekly check). (3) Exit ambiguity: p. 119 calls the S&P buy entering and exiting within the same day, yet Fig. 7.34 prints `Avg # bars in winners = 1` (exiting on next morning's open, i.e., standard Bailout), whereas p. 118 Bonds used first profitable opening after three days.

### WILLIAMS-19
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 7, pp. 119–120 (section S&P Oops! Trading)
- name: S&P 500 End-of-Month Oops! Buy (After 17th Trading Day of Month)
- market & period the author used: S&P 500 futures (period not explicitly printed because Fig. 7.35 was misprinted with the Wednesday 9-day MA sell stats; surrounding S&P Oops! tests use 09/15/1987–08/28/1998 [inferred])
- timeframe: multi-day
- session window (New York time): Gap evaluated at RTH open 09:30 NY [inferred]; intraday stop trigger during RTH 09:30–16:00 NY [inferred]; bailout exit at first profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Count sequential trading days in the current calendar month (`TDM = 1` on first trading day of month).
  2. Today is strictly after the 17th trading day of the month (`TDM > 17`, i.e., `TDM >= 18` through the last trading day of the month).
  3. Oops! buy gap: today opens strictly below the previous trading day's low (`O_t < L_{t-1}`).
- trigger and direction: Go long on a stop when intraday price rallies back up to `L_{t-1}`.
- entry price / time rule: Resting buy stop at `L_{t-1}` active during day `t` after `O_t < L_{t-1}` is confirmed at the open.
- stop rule: Not explicitly restated on pp. 119–120; `$2,000` flat dollar stop (`8.00` S&P index points) [inferred] from all other S&P Oops! setups in Ch. 7 (pp. 114–119).
- target / exit rule: Bailout exit (first profitable opening after entry day) [inferred] from all other S&P Oops! setups in Ch. 7 and Ch. 11 (p. 157).
- time exit: None beyond Bailout exit [inferred].
- variants the author gives: T-Bonds spillover window taking Oops! buys from TDM 1 through TDM 5 (p. 119); also notes (p. 120) that Oops! buys can be taken during any bullish window of opportunity.
- author's stated results (label as claims; numbers, sample size, years): Claim: no verified backtest stats printed (see ambiguities — Fig. 7.35 carries this setup's caption on p. 120, but its numbers belong to the Wednesday 9-day MA sell test described on p. 119).
- inferred numbers:
  - `$2,000` stop (`8.00` S&P index points) and Bailout exit [inferred] from the other S&P Oops! tests on pp. 114–119.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Because Fig. 7.35's printout matches the Wednesday 9-day MA sell test rather than the post-17th-TDM buy test, the true sample results and exact stop/exit for this setup are missing from the printed edition. (2) Prose says occurring at month-end after the 17th trading day (with a minor print typo substituting and for any) (likely typo for any trading day after the 17th) and mentions the rally spills into the start of the next month — unclear whether TDM 1–5 of the next month should also be included for S&P (explicitly tested for Bonds on p. 119).

### WILLIAMS-20
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 8, pp. 123–126 (sections Greatest Swing Value and Stock Index Trading with Greatest Swing Value, Figure 8.3)
- name: S&P 500 Greatest Swing Value (GSV) Breakout with Bond Filter, 6-Day Overextension, and TDW
- market & period the author used: S&P 500 futures filtered by U.S. Treasury Bond futures (Fig. 8.3 header cropped; Ch. 8 Bond test uses 1990–1998 and Fig. 8.4 uses 09/15/1987–08/28/1998; exact dates for Fig. 8.3 not printed)
- timeframe: multi-day
- session window (New York time): Intraday stop entries during RTH 09:30–16:00 NY [inferred]; bailout exits at first profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 / ES futures 1-minute; **U.S. Treasury Bond futures daily closes — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **For LONG setups (evaluated after day `t-1` close for entry on day `t`):**
     - Overextended pullback in S&P 500: yesterday's close is strictly lower than the close 6 trading days earlier (`C_{t-1} < C_{t-7}`).
     - T-Bond uptrend filter: yesterday's T-Bond close is strictly higher than the T-Bond close 15 trading days earlier (`Bond_C_{t-1} > Bond_C_{t-16}`).
     - TDW filter: entry day `t` is Monday, Tuesday, or Wednesday.
     - Compute 4-day average buy swing value over the prior 4 trading days (`t-1` to `t-4`): `AvgBuySwing = mean_{i=1..4}(H_{t-i} - O_{t-i})`.
  2. **For SHORT setups (evaluated after day `t-1` close for entry on day `t`):**
     - Overextended rally in S&P 500: yesterday's close is strictly higher than the close 6 trading days earlier (`C_{t-1} > C_{t-7}`).
     - T-Bond downtrend filter: yesterday's T-Bond close is strictly lower than the T-Bond close 15 trading days earlier (`Bond_C_{t-1} < Bond_C_{t-16}`).
     - TDW filter: entry day `t` is Tuesday, Wednesday, Thursday, or Friday (any day except Monday).
     - Compute 4-day average sell swing value over the prior 4 trading days (`t-1` to `t-4`): prose on p. 124 writes `mean_{i=1..4}(C_{t-i} - L_{t-i})` (written as close minus low), whereas the general GSV definition on pp. 122–124 and Table 8.1 uses `mean_{i=1..4}(O_{t-i} - L_{t-i})` (written as open minus low); see ambiguities.
- trigger and direction:
  - **Long:** Buy on day `t` when intraday price trades at or above `O_t + 1.80 * AvgBuySwing` (180% of 4-day average buy swing above the open; note Fig. 8.3 caption prints `.80` = 80%, see ambiguities).
  - **Short:** Sell short on day `t` when intraday price trades at or below `O_t - 1.80 * AvgSellSwing` (180% of 4-day average sell swing below the open; note Fig. 8.3 caption prints `.80`).
- entry price / time rule: Resting buy stop at `O_t + 1.80 * AvgBuySwing` (long) or sell stop at `O_t - 1.80 * AvgSellSwing` (short), placed immediately after day `t`'s open `O_t`.
- stop rule: Backtest (Fig. 8.3) uses a fixed flat dollar stop of `$2,500` per big S&P 500 contract (`10.00` S&P index points [inferred]), noting computer software did not allow an intraday entry-day stop. Real-time trading variant (p. 125): once filled, place stop at/near the day's opening price `O_t` (slightly below `O_t` for longs, slightly above `O_t` for shorts), or at least below the day's low `L_t` (longs) / above day's high `H_t` (shorts).
- target / exit rule: Bailout exit (first profitable opening after entry day, Ch. 11 p. 157; note p. 124 Bond version delayed bailout until 2 days in the trade, whereas S&P prose just says the bailout exit, though Fig. 8.3 prints `Avg # bars in winners = 4`).
- time exit: None beyond the Bailout exit (Fig. 8.3 prints avg bars in winners = 4, avg bars in losers = 4).
- variants the author gives: (1) Real-time tighter stop at/near opening price `O_t` or day's low/high (p. 125); (2) Failure-swing-only GSV averaging (pp. 123, 128): averaging `H - O` only on down-close days and `O - L` only on up-close days, or adding 1–2 standard deviations of failure swings (conceptual variants without S&P backtest numbers); (3) Lookback of 1 to 4 days (p. 128 states 1–4 days beats 10 days).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 8.3, p. 126, S&P 500 futures, years cropped):
  - All trades: net `$105,675.00`, 247 trades, 167 wins (67%), avg `$427.83`, PF `1.61`, max closed DD `-$12,500.00`, max intraday DD `-$13,462.50`, largest loss `-$3,587.50`.
  - Long trades: net `$51,575.00`, 123 trades, 81 wins (65%), avg `$419.31`.
  - Short trades: net `$54,100.00`, 124 trades, 86 wins (69%), avg `$436.29`, PF `1.72`.
- inferred numbers:
  - `$2,500` stop = `10.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) **Multiplier discrepancy:** Prose on p. 124 states `180 percent` (`1.80`), whereas Fig. 8.3's caption on p. 126 says `at .80` (`80%`). Coders should test both `1.80` and `0.80`. (2) **Sell swing formula discrepancy:** Page 124 writes `closes minus the lows` for the S&P sell swing, contradicting p. 122–124 (`open minus low`) and Table 8.1 (`open minus low`); likely an author slip, so test both `O - L` and `C - L`. (3) **Failure-swing filtering vs. all 4 days:** Conceptually (p. 123), Williams explains GSV as failure swings (`H - O` on down days, `O - L` on up days), yet his actual 4-day average instructions (pp. 123–124) and Table 8.1 arithmetic average ALL 4 consecutive prior days regardless of close direction. (4) `Avg # bars in winners = 4` in Fig. 8.3 suggests the S&P backtest may have delayed the bailout exit by 2+ days (like the Bonds test on p. 124) rather than exiting on day 1.

### WILLIAMS-21
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 8, p. 127 (Table 8.1, section More Uses for the Concept)
- name: S&P 500 Intraday Contra-Trend (Fade) Greatest Swing Value (GSV)
- market & period the author used: S&P 500 futures, March 11–17, 1998 worked example (Table 8.1); no multi-year backtest table printed
- timeframe: intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday limit fill and stop execution)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. For a contra-trend **LONG (oversold fade)** setup: compute the 4-day simple average of daily `(Open - Low)` over the prior 4 trading days (`AvgSellSwing = mean_{i=1..4}(O_{t-i} - L_{t-i})`, verified directly in Table 8.1 where all 4 days including down-close 3/13 are averaged).
  2. For a contra-trend **SHORT (overbought fade)** setup: compute the 4-day simple average of daily `(High - Open)` over the prior 4 trading days (`AvgBuySwing = mean_{i=1..4}(H_{t-i} - O_{t-i})`).
- trigger and direction:
  - **Long (fade drop below open):** Place a limit buy order at `O_t - 1.80 * AvgSellSwing` (180% of the 4-day average downswing below today's open).
  - **Short (fade rally above open):** Place a limit sell order at `O_t + 1.80 * AvgBuySwing` (180% of the 4-day average upswing above today's open).
- entry price / time rule: Limit order at `O_t - 1.80 * AvgSellSwing` (long) or `O_t + 1.80 * AvgBuySwing` (short), placed immediately after today's open `O_t`.
- stop rule:
  - Long stop: `O_t - 2.25 * AvgSellSwing` (`225%` of the 4-day average swing value subtracted from the open, p. 127).
  - Short stop: `O_t + 2.25 * AvgBuySwing` (`225%` of the 4-day average swing value added to the open, p. 127; prose on p. 127 also notes intraday traders may make this a stop-and-reverse slightly beyond the fade zone).
- target / exit rule: Not explicitly specified for the contra-trend fade; exit at session close (intraday) [inferred] or use Ch. 11 Bailout exit [inferred].
- time exit: End of trading day (RTH close 16:00 NY) [inferred] because section introduces this specifically for intraday traders.
- variants the author gives: (1) Using the single largest failed swing of the past few days instead of 180% of the 4-day average (conceptual mention, p. 127); (2) Using the 225% stop level as a stop-and-reverse breakout entry rather than a pure stop-out.
- author's stated results (label as claims; numbers, sample size, years): Claim: no statistical backtest results given; single worked example on March 17, 1998 S&P 500 (open 1092.20, low 1086.00, close 1094.20).
- inferred numbers:
  - Intraday close exit at 16:00 NY [inferred] from intraday traders framing since no exit rule is given.
- ambiguities: (1) Internal arithmetic error on p. 127: Table 8.1 correctly computes 4-day sum `14.30 / 4 = 3.575`, times `1.80 = 6.435` (printed `6.45`), giving buy level `1092.20 - 6.45 = 1085.75` (which would NOT have filled on 3/17 low `1086.00`!), whereas the prose two paragraphs above writes `(5.50 points)` and fill at `1086.70`, then correctly uses `3.57 * 2.25 = 8.03` (printed `8.00`) for the stop at `1084.20`. The formula itself (`180%` entry, `225%` stop) is unambiguous. (2) Profit-taking / exit rule is omitted.

### WILLIAMS-22
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 8, pp. 127–128 (Figure 8.4)
- name: S&P 500 Monday GSV Breakout Following Friday Down Close + Bond Uptrend
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`) filtered by U.S. Treasury Bond futures; printout Fig. 8.4 shows `09/15/1987–08/28/1998` (`Comm $0`), while prose on p. 127 says 1982 through March 1998
- timeframe: multi-day
- session window (New York time): Intraday stop entry on Monday RTH 09:30–16:00 NY [inferred]; bailout exit at first profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 / ES futures 1-minute; **U.S. Treasury Bond futures daily closes — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Friday (prior trading day) in the S&P 500 has a down close (`C_Fri < C_Thu`).
  2. Friday's closing price in U.S. Treasury Bonds is strictly greater than the T-Bond closing price 15 trading days earlier (`Bond_C_Fri > Bond_C_{Fri-15}`).
  3. Compute Friday's single-day buying swing value: `FriBuySwing = H_Fri - O_Fri`.
- trigger and direction: Go long on Monday when intraday price trades at or above `O_Mon + FriBuySwing` (`Monday_Open + (Friday_High - Friday_Open)`).
- entry price / time rule: Resting buy stop at `O_Mon + (H_Fri - O_Fri)` placed immediately after Monday's open `O_Mon`.
- stop rule: Backtest (Fig. 8.4) prose states a `$2,500` dollar stop (`10.00` S&P index points [inferred]), though Fig. 8.4 printout shows exact `-$2,750.00` average and largest losing trade (`11.00` S&P points [inferred]). Practical live-trading stop variant (p. 127): exit at `O_Mon - FriBuySwing`, unless `FriBuySwing` is very large, in which case place the stop below Friday's low (`L_Fri`).
- target / exit rule: Bailout exit — exit at the market on the first profitable opening after entry day (Ch. 11 p. 157).
- time exit: None beyond the Bailout exit (Fig. 8.4 shows avg bars in winners = 1, avg bars in losers = 2).
- variants the author gives: (1) Backtest `$2,500` (or `$2,750`) flat dollar stop vs. practical stop at `O_Mon - FriBuySwing` (or `L_Fri` if swing value is very large).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 8.4, p. 128, S&P 500 futures, `09/15/1987–08/28/1998`, `$0` comm): net `$57,087.50`, 161 trades, 139 wins (86%), avg `$354.58`, PF `1.94`, max DD `-$5,500.00`, largest/avg loss `-$2,750.00`.
- inferred numbers:
  - `$2,500` stop = `10.00` pts (`$2,750` = `11.00` pts) [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Discrepancy between prose (`$2,500` stop; period 1982 through March 1998) and Fig. 8.4 printout (`-$2,750.00` exact average and largest losing trade across all 22 losers; `Calc Dates 09/15/87 - 08/28/98`). (2) In the practical stop variant, except when the swing value is very large is not quantitatively defined. (3) Holiday Mondays are not addressed. (4) Whether a Friday down close means `C_Fri < C_Thu` (close-to-close) or `C_Fri < O_Fri` (open-to-close) is not explicitly formula-stated; close-to-close is standard throughout the book.

### WILLIAMS-23
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 9, pp. 136–138 (section The Three-Bar High/Low System, Figures 9.5, 9.6)
- name: Three-Bar High/Low Moving Average System (Filtered by Swing-Point Trend)
- market & period the author used: T-Bonds 15-minute bar charts shown (Figs. 9.5–9.6); stated to apply across markets on 5-minute, 15-minute, or 60-minute intraday bars
- timeframe: intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred] for SPY intraday bars, or 24h ES session [inferred]; author gives no clock hours
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY): open, high, low, close (aggregated to 5-min, 15-min, or 60-min bars); or ES futures 1-minute, full 24-hour session 2016-2025: ES_O/H/L/C
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Aggregate intraday bars to chosen timeframe (`5-minute` for frequent signals, `15-minute` recommended default, or `60-minute`).
  2. Track short-term swing points (ringed highs/lows, excluding inside bars, per `WILLIAMS-01`) to determine the current intraday trend:
     - Trend switches to **UP** when price breaks above the most recent short-term swing high.
     - Trend switches to **DOWN** when price breaks below the most recent short-term swing low.
  3. Compute two 3-bar simple moving averages:
     - `MA3_High = mean(H_{b}, H_{b-1}, H_{b-2})`
     - `MA3_Low = mean(L_{b}, L_{b-1}, L_{b-2})`
  4. **Invalidation guard (p. 138):** In an uptrend, skip a buy entry at `MA3_Low` if trading down to `MA3_Low` would simultaneously violate the prior short-term swing low (reversing trend to down). Symmetrically, in a downtrend, skip a short entry at `MA3_High` if trading up to `MA3_High` would violate the prior short-term swing high.
- trigger and direction:
  - **Long (when trend is UP):** Buy on a pullback limit order at `MA3_Low`.
  - **Short (when trend is DOWN):** Sell short on a rally limit order at `MA3_High`.
- entry price / time rule: Limit order resting at the current bar's `MA3_Low` (for longs in uptrend) or `MA3_High` (for shorts in downtrend); re-enter repeatedly on each qualifying pullback/rally while trend persists.
- stop rule: Exit and reverse (or stop out) if price violates the governing swing-point trend reversal level (p. 138), plus a protective dollar stop per Ch. 11 (exact intraday dollar stop not given).
- target / exit rule:
  - Long profit target: Sell to close at `MA3_High` (3-bar SMA of highs).
  - Short profit target: Buy to cover at `MA3_Low` (3-bar SMA of lows).
- time exit: Intraday day-trading system — flatten at end of RTH session 16:00 NY [inferred] (Ch. 9 p. 131 frames quote-screen day trading as flat overnight, though exact end-of-day cutoff is not stated).
- variants the author gives: 5-minute, 15-minute, or 60-minute bar sizes (pp. 136, 138). Note also Ch. 14 p. 206 quote-screen rule of thumb: cancel any entry if there have been `18` consecutive rally bars on 5-, 30-, or 60-minute charts.
- author's stated results (label as claims; numbers, sample size, years): Claim: author states he once had more than 30 straight winning trades using this strategy (p. 136); no systematic backtest table, sample size, or years given.
- inferred numbers:
  - Session window 09:30–16:00 NY and end-of-day flatten [inferred] from Ch. 9 day-trading context.
  - Lagged vs. live `MA3_Low` / `MA3_High` calculation: using the last 3 **completed** bars (`b-1, b-2, b-3`) to set resting limit orders for bar `b` [inferred] to prevent lookahead bias.
- ambiguities: (1) Whether `MA3_High` and `MA3_Low` are computed from the prior 3 closed bars (required for non-lookahead resting limit orders) or updated dynamically with the forming bar's high/low is not stated. (2) Exact stop-loss price when a trade goes against you prior to a full swing-point reversal is not stated. (3) Whether a trade can enter at `MA3_Low` and exit at `MA3_High` within the same bar is not specified.

### WILLIAMS-24
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 9, pp. 138–145 (sections A New Indicator for Short-Term Traders: Will-Spread and Will-Spread and the S&P 500 Stock Index, Figures 9.8–9.10)
- name: Will-Spread S&P 500 Intraday System (Standalone & First-of-Month Filter)
- market & period the author used: S&P 500 futures (30-minute bars) vs. U.S. T-Bills or T-Bonds (30-minute bars): October 1987 crash example (pp. 141–142), 1997–1998 slides, and full-year 1997 turn-of-month walkthrough (pp. 143–145)
- timeframe: intraday | multi-day
- session window (New York time): 30-minute bars during RTH 09:30–16:00 NY [inferred] (CME pit S&P & T-Bond overlapping session)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (aggregated to 30-min bars); **intraday 30-minute U.S. T-Bill or T-Bond futures prices — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Construct 30-minute bars for both the primary market (`S&P 500`) and the secondary market (`T-Bills` or `T-Bonds`).
  2. Compute the raw intermarket spread on each 30-minute bar: `Spread = (Primary / Secondary) * 100`.
  3. Compute the `Will-Spread` oscillator for S&P 500 on 30-minute bars (p. 141) as the difference between a `3-period` EMA and a `15-period` EMA of `Spread`: `WillSpread = EMA(3, Spread) - EMA(15, Spread)` (note p. 138 phrasing subtracting the fast EMA from the slow EMA — see ambiguities on sign convention!).
  4. **Confirmation condition (pp. 139–140):**
     - For a **LONG** setup: `WillSpread` crosses from negative (`< 0`) to positive (`> 0`) on crossing bar `b`.
     - For a **SHORT** setup: `WillSpread` crosses from positive (`> 0`) to negative (`< 0`) on crossing bar `b`.
  5. **Optional Turn-of-Month filter (pp. 143–145):** Restrict entries to **LONG** signals occurring in the month-end / first-of-month turn-of-month window (roughly last 2–3 trading days of prior month through first 1–2 trading days of new month), with special focus on `February, March, May, July, September, October, and November` (though the 1997 walkthrough trades all 12 months when signals fire in the window).
- trigger and direction:
  - **Long:** Once `WillSpread` crosses above zero on bar `b`, go long on a subsequent bar when price rallies above the high of crossing bar `b` (`H_b`, pp. 139–140).
  - **Short (standalone):** Once `WillSpread` crosses below zero on bar `b`, go short (or exit and reverse) on a subsequent bar when price falls below the low of crossing bar `b` (`L_b`, pp. 139–140).
- entry price / time rule: Stop order above `H_b` (long) or below `L_b` (short) starting on bar `b+1` (continuing while `WillSpread` remains on that side of zero until triggered, as illustrated in the May 8–18 Bond walkthrough on p. 140).
- stop rule: Protective dollar stop per Ch. 11 (exact dollar amount not stated in Ch. 9); in the standalone version, an opposite confirmed `WillSpread` crossing serves as a trailing exit-and-reverse stop.
- target / exit rule:
  - Standalone version (pp. 139–142): Hold until `WillSpread` crosses to the opposite side of zero (and optionally breaks the crossing bar's extreme to reverse).
  - Turn-of-Month long-only version (pp. 143–145): Exit when `WillSpread` crosses back below zero OR after `2 to 3` trading days in the month-end/start window (unless the index remains strongly bullish).
- time exit: None in standalone version; `2 to 3` days in Turn-of-Month variant (exact cutoff varies in the 1997 walkthrough, e.g., July held 6 calendar days to July 7).
- variants the author gives: (1) 15-minute bar variant using `5-period` EMA vs. `20-period` EMA (p. 138); (2) Using Bonds vs. Gold (`Will-Spread` for Bonds, pp. 138–141); (3) Turn-of-Month S&P 500 long-only filtered version (pp. 143–145).
- author's stated results (label as claims; numbers, sample size, years): Claim:
  - Oct 1987 crash example (pp. 141–142): short on Oct 14 at `311.50`, covered Oct 20 at `219.50` (`+92.00` pts / `$46,000` per `$500/pt` contract at the time).
  - 1997 Turn-of-Month S&P walkthrough (pp. 143–145): 13 total trades, 10 winners, net `+99.70` S&P points (`$24,925` at `$250/pt`).
- inferred numbers:
  - Sign convention `EMA(fast) - EMA(slow)` [inferred] so that rising `Primary/Secondary` produces positive `WillSpread` (consistent with Oct 1987 crash turning negative as stocks fell vs. T-Bills).
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) **Sign-order ambiguity:** Page 138 literally says subtracting the 5-period EMA from the 20-period EMA (`EMA20 - EMA5`), which would go *negative* when the primary market outperforms the secondary; however, in the 1987 crash (p. 141) and 1997 rallies (pp. 143–145), `Will-Spread` goes positive during rallies and negative during crashes, proving `EMA(fast) - EMA(slow)` is intended. (2) Exact price definition of `Secondary` (T-Bill futures price vs. T-Bond futures price, or yield) is left as either T-Bills or T-Bonds. (3) In the 1997 Turn-of-Month walkthrough, exact start/end TDM bounds of the turn-of-month window are not numerically defined (entries occurred from the 28th to the 3rd, while April 7 was called outside the target window). (4) The 1997 walkthrough sometimes exits on the negative crossing itself without waiting for a break of the crossing bar's low.

### WILLIAMS-25
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 10, pp. 147–149 (sections Month-End Trading in Stock Indexes, Target Months, and Making It Better, Figure 10.1, Table 10.1)
- name: S&P 500 First Trading Day of the Month Buy (Base, Target-Month, and Bond-Filtered)
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`), printout Fig. 10.1 shows `09/18/1987–08/31/1998` (`Comm $0`), while prose p. 148 says testing back to 1982
- timeframe: multi-day
- session window (New York time): Entry at RTH open 09:30 NY [inferred] on TDM 1; bailout exit at first profitable RTH open 09:30 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C; ES futures 1-minute (for intraday stop checks after entry day). **Optional Bond-uptrend filter variant (p. 149) requires U.S. Treasury Bond futures daily closes — needs data we lack** (base setup and Target-Month variant need ONLY SPY/ES data).
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Today is the first trading day of the calendar month (`TDM = 1`).
  2. Optional Target-Month filter (p. 148, Table 10.1): Skip the three weakest months — `January, February, and October` (trade only Mar, Apr, May, Jun, Jul, Aug, Sep, Nov, Dec).
  3. Optional Bond-uptrend filter (p. 149 — **needs data we lack**): On the trading day prior to entry (`t-1`), U.S. Treasury Bonds closed strictly higher than 30 trading days earlier (`Bond_C_{t-1} > Bond_C_{t-31}`).
- trigger and direction: Go long S&P 500 on the open of TDM 1.
- entry price / time rule: Market on Open (MOO) on the first trading day of the month.
- stop rule: **No protective stop on entry day** (`TDM 1`). Starting after entry day (`TDM 2` onward), maintain a fixed protective dollar stop of `$1,500` per big S&P 500 contract (`6.00` S&P index points [inferred]) at all times.
- target / exit rule: Bailout exit — exit at the market on the first profitable opening after entry day (Ch. 11 p. 157).
- time exit: None beyond the Bailout exit (Fig. 10.1 shows avg bars in winners = 1, avg bars in losers = 1).
- variants the author gives: (1) Base all-12-months TDM 1 buy (Fig. 10.1); (2) Target-Month filter skipping Jan, Feb, Oct (p. 148, Table 10.1); (3) Bond-uptrend filter (`Bond_C_{t-1} > Bond_C_{t-31}`, p. 149, needs data we lack); (4) T-Bonds TDM 1 equivalent (`$1,100` stop, skipping Jan/Feb/Apr/Oct, Fig. 10.2, pp. 149–150).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 10.1 & Table 10.1, S&P 500 futures, `09/18/1987–08/31/1998`, `$0` comm):
  - All 12 months (Fig. 10.1): net `$73,437.50`, 129 trades, 110 wins (85%), avg `$569.28`, PF `3.46`, max closed DD `-$3,325.00`, max intraday DD `-$3,950.00`, largest loss `-$2,437.50`.
  - Table 10.1 month-by-month net profit & win/total: Jan `$2,325` (9/11), Feb `$3,437` (8/11), Mar `$5,650` (9/10), Apr `$5,437` (10/11), May `$6,075` (9/10), Jun `$6,500` (10/11), Jul `$5,875` (9/11), Aug `$12,500` (9/10), Sep `$5,557` (9/10), Oct `$1,150` (8/11), Nov `$10,500` (11/11), Dec `$8,150` (9/11). (Note: Target-month and Bond-filtered totals are not separately printed.)
- inferred numbers:
  - `$1,500` stop = `6.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Prose p. 148 says testing back to 1982 and over the prior 16 years, yet Fig. 10.1's `Calc Dates` are `09/18/87 - 08/31/98` (11 years, 129 trades = ~11 months per year, matching Table 10.1's 10–11 trades per month). (2) On TDM 2, if price opens below entry by more than `$1,500`, the stop triggers at the open (producing the `-$2,437.50` largest loss).

### WILLIAMS-26
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 10, pp. 150–152 (Figure 10.4, citing Mike Stock)
- name: S&P 500 End-of-Month Multi-Day Hold (Turn-of-Month Window)
- market & period the author used: S&P 500 futures, 1983–1996 (Fig. 10.4 equity curve)
- timeframe: multi-day
- session window (New York time): Entry at RTH open 09:30 NY [inferred]; exit at RTH close 16:00 NY [inferred]
- inputs needed: Daily bars SPY: O, H, L, C; or ES futures 1-minute (for intraday stop check)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **Prose specification (p. 152):** Today is the **third-to-last trading day of the month** (counting backward from the final trading day of the month: e.g., if a month has `M` trading days, entry is on `TDM = M - 2`).
  2. **Chart annotation specification (Fig. 10.4, p. 151):** Today is the **first trading day of the month** (`TDM = 1`), held for `4` trading days (see ambiguities!).
- trigger and direction: Go long S&P 500 on the opening price of the qualifying day.
- entry price / time rule: Market on Open (MOO) on the 3rd-to-last trading day of the month (prose p. 152) OR on the 1st trading day of the month (Fig. 10.4 chart text).
- stop rule: Prose p. 152 specifies a `$1,500` protective dollar stop (`6.00` S&P index points [inferred]); Fig. 10.4 chart text states no stop (matching Fig. 10.3's no-stop annotation for T-Bonds).
- target / exit rule: No fixed profit target; exit via stop or time exit.
- time exit:
  - Prose specification (p. 152): Hold for `6` trading sessions and exit on the close of the 6th trading session.
  - Chart annotation specification (Fig. 10.4, p. 151): Hold for `4` trading days starting at TDM 1, exit on the close of the 4th trading day (`TDM = 4`).
- variants the author gives: T-Bonds companion equity curve (Fig. 10.3, p. 151, whose chart label specifies buying the open 5 trading days before month-end and selling the close of the 3rd trading day of the next month with no stop).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 10.4 equity curve, S&P 500, 1983–1996): visual equity curve rises from `$0` (dipping to roughly `-$10,000` in 1986) to approximately `+$38,000` by 1996; exact trade count, win rate, and net dollar total are not tabulated.
- inferred numbers:
  - `$1,500` stop = `6.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: **Major prose-vs-chart discrepancy:** Prose on p. 152 says the chart buys on the third-to-last trading day of each month and holds for six trading sessions with a `$1,500` stop, whereas the text printed directly inside Fig. 10.4 (p. 151) says buying on the open of the 1st trading day of each month, holding 4 trading days, and exiting on the close (And Fig. 10.3 for Bonds says 5th-to-last trading day to 3rd trading day of next month, no stops.) A coder must treat these as two distinct calendar windows and test both independently.

### WILLIAMS-27
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 15, pp. 234–237 (sections These Words Are My Bond and A Look at Data A and Data B, Figures 15.1, 15.2, 15.2A)
- name: S&P 500 Buy on 14-Day T-Bond Channel Breakout (Bond Exit, S&P Exit, and 1/1 Bailout Variants)
- market & period the author used: S&P 500 futures (`S&P 500 IND-9967`) triggered by U.S. Treasury Bond futures, `08/09/1982–03/01/1998` (`Comm $45` on printouts)
- timeframe: multi-day
- session window (New York time): Entry at RTH close 16:00 NY [inferred] (MOC); exits via trailing stop or dollar stop during RTH [inferred]
- inputs needed: Daily bars SPY: O, H, L, C; ES futures 1-minute (for intraday stop checks); **U.S. Treasury Bond futures daily highs, lows, and closes — needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute the highest high of U.S. Treasury Bonds over the previous `14` trading days: `Bond_HH14 = max(Bond_H_{t-1}, ..., Bond_H_{t-14})`.
  2. Today's T-Bond closing price closes strictly above that 14-day highest high: `Bond_C_t > Bond_HH14`.
- trigger and direction: Go long the S&P 500 on the close of day `t` (Market on Close).
- entry price / time rule: Market on Close (MOC) on day `t` (same day T-Bonds break out above their 14-day highest high).
- stop rule: Fixed protective dollar stop of `$3,000` per big S&P 500 contract (`12.00` S&P index points [inferred]) from entry price (Fig. 15.1, p. 235).
- target / exit rule:
  - Base version (Fig. 15.1, p. 235): Trailing stop exit when T-Bonds break below the lowest low of the last `17` trading days in T-Bonds (`Bond_LL17 = min(Bond_L_{t-1}, ..., Bond_L_{t-17})`), OR hit the `$3,000` dollar stop, whichever comes first.
  - S&P-Exit Variant (Fig. 15.2, pp. 236–237): Same 14-day T-Bond breakout entry; exit when the S&P 500 breaks below the lowest low of the last `12` trading days in the S&P 500 (`SP_LL12`), plus `$3,000` dollar stop [inferred].
  - Short-Term Bailout Variant (Fig. 15.2A, pp. 236–237): Very short-term T-Bond channel breakouts (exact channel length not given in book — seminar material) exited with `1/1 bailout` (first profitable opening after 1 day).
- time exit: None (held until trailing channel exit or stop; Fig. 15.1 avg bars in winners = 46, losers = 12; Fig. 15.2 avg bars in winners = 35, losers = 9; Fig. 15.2A avg bars in winners = 2, losers = 3).
- variants the author gives: (1) 14-day Bond entry / 17-day Bond low exit + `$3,000` stop (Fig. 15.1); (2) 14-day Bond entry / 12-day S&P low exit (Fig. 15.2); (3) Short-term Bond channel breakout + 1/1 bailout exit (Fig. 15.2A).
- author's stated results (label as claims; numbers, sample size, years): Claim (S&P 500 futures, `08/09/1982–03/01/1998`, `$45` comm):
  - Fig. 15.1 (14d Bond / 17d Bond exit): net `$141,792.50`, 81 trades, 43 wins (53%), avg `$1,750.52`, PF `2.49`, max closed DD `-$18,722.50`, max intraday DD `-$19,880.00`, largest loss `-$14,107.50` (10/22/87).
  - Fig. 15.2 (14d Bond / 12d S&P exit): net `$123,355.00`, 106 trades, 48 wins (45%), avg `$1,163.73`, PF `2.49`, max closed DD `-$15,017.50`, max intraday DD `-$17,280.00`, largest loss `-$5,857.50`.
  - Fig. 15.2A (short-term Bond breakout / 1/1 bailout): net `$88,055.00`, 480 trades, 398 wins (82%), avg `$183.45`, PF `1.97`, max closed DD `-$11,752.50`, max intraday DD `-$13,580.00` (prose p. 237 also notes 42/49 winners and `$527` avg in the last year).
- inferred numbers:
  - `$3,000` stop = `12.00` S&P index points [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) In CME pit hours, T-Bonds closed at 15:00 NY while S&P 500 closed at 16:15 NY (so Bond close was known before S&P MOC); on modern 24h markets, a coder must choose a synchronized daily close timestamp (e.g., 15:00 NY or 16:00 NY). (2) Whether the 17-day Bond low exit triggers intraday or only on a daily close below `Bond_LL17` is not explicitly specified. (3) Exact lookback length for Fig. 15.2A's very short-term T-Bond channel breakouts is withheld (not given).

### WILLIAMS-28
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 15, pp. 238–239 (section How to Break Bad Habits — Truth 1, Figure 15.3)
- name: S&P 500 High-Close Strength Continuation Buy (Truth 1: Close Above 65% of Range)
- market & period the author used: S&P 500 futures (period not explicitly printed in Fig. 15.3; surrounding Ch. 15 tests cover 1982–1998 [inferred])
- timeframe: multi-day
- session window (New York time): Entry at RTH close 16:00 NY [inferred] (MOC); exit at RTH close 16:00 NY [inferred] N trading days later
- inputs needed: Daily bars SPY: O, H, L, C; or ES futures 1-minute (for intraday stop check)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Today's daily range is positive (`H_t > L_t`).
  2. Today's closing price finishes above `65%` of today's daily range from the low (i.e., `(C_t - L_t) / (H_t - L_t) >= 0.65`, per Fig. 15.3 caption finishing above 65% of the daily range; see ambiguities regarding prose phrasing upper 65%).
- trigger and direction: Go long S&P 500 on today's close (Market on Close).
- entry price / time rule: Market on Close (MOC) on day `t`.
- stop rule: Prose states including a protective stop (p. 238), but the exact dollar stop amount is **not given** (next page's Truth 2 test uses `$3,500`, and Ch. 15 Fig. 15.1 uses `$3,000`).
- target / exit rule: None; fixed-day time exit or protective stop.
- time exit: Exit on the close `N` trading days after entry, where Williams tabulates `N in {5, 10, 15, 20, 25}` trading days (Fig. 15.3).
- variants the author gives: Five holding periods (`5, 10, 15, 20, 25` days) in Fig. 15.3; mirror-image short concept stated qualitatively on p. 238 (selling on closes at or near the session low, no short table printed).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 15.3, p. 238, S&P 500 futures, years not printed):
  - `5` days: `$95,745`, 53% wins, 533 trades, `$179` avg
  - `10` days: `$86,507`, 53% wins, 334 trades, `$259` avg
  - `15` days: `$133,745`, 56% wins, 537 trades, `$537` avg [sic — print typo: `$133,745 / 537 = $249`, or trade count was `249`!]
  - `20` days: `$152,115`, 54% wins, 199 trades, `$764` avg
  - `25` days: `$118,390`, 51% wins, 178 trades, `$665` avg
- inferred numbers:
  - Threshold formula `(C_t - L_t) / (H_t - L_t) >= 0.65` (top 35% of range) [inferred] from Fig. 15.3's caption (the close exceeding 65% of the daily range) and the premise of buying near the high.
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) **Threshold wording ambiguity:** Prose says closing inside the upper 65% of the bar (which literally means `(C_t - L_t)/(H_t - L_t) >= 0.35`), whereas Fig. 15.3's caption says when the close sits above 65% of the bar range (`>= 0.65`, i.e., top 35% of the bar). Coders should test `>= 0.65` as primary and optionally compare `>= 0.35`. (2) Protective stop dollar amount is omitted (including a protective stop). (3) Notice the 15-day row in Fig. 15.3 prints `537` in BOTH `Number of Trades` and `Average Profit` — clearly a typesetting error where `$133,745 / 249 ≈ $537`, meaning true trade count was `~249` (monotonically declining between 334 at 10 days and 199 at 20 days).

### WILLIAMS-29
- source: Larry Williams, *Long-Term Secrets to Short-Term Trading*, 1st ed. (Wiley, 1999) | page(s) or section: Chapter 15, pp. 239–240 (section How to Break Bad Habits — Truth 2, Figure 15.4)
- name: S&P 500 X-Day High Breakout Continuation Buy (Truth 2: Buy New Highs)
- market & period the author used: S&P 500 futures (period not explicitly printed in Fig. 15.4; surrounding Ch. 15 tests cover 1982–1998 [inferred])
- timeframe: multi-day
- session window (New York time): Intraday breakout entry during RTH 09:30–16:00 NY [inferred]; exit at RTH close 16:00 NY [inferred] 13 trading days later
- inputs needed: Daily bars SPY: O, H, L, C, prior-day O/H/L/C; RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute (for intraday breakout fill and stop check)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Choose breakout lookback `X` from `{1, 5, 10, 15, 20}` trading days (Fig. 15.4).
  2. Setup filter on day `t-1` (yesterday, p. 239): Yesterday's high is strictly less than the highest high of the prior `X` days (`H_{t-1} < max(H_{t-2}, ..., H_{t-1-X})`), ensuring the market is not already making a new X-day high before today's breakout. (Note: for `X = 1`, this simplifies to `H_{t-1} < H_{t-2}`.)
- trigger and direction: Go long on day `t` when intraday price breaks above the highest high of the prior `X` days (`HH_X = max(H_{t-1}, ..., H_{t-X})`, or `max(H_{t-2}, ..., H_{t-1-X})` if anchored to the setup window — see ambiguities).
- entry price / time rule: Resting buy stop placed at `HH_X` (+1 tick [inferred]) for day `t`.
- stop rule: Fixed protective dollar stop of `$3,500` per big S&P 500 contract (`14.00` S&P index points [inferred], p. 239–240).
- target / exit rule: None; protective stop or fixed-day time exit only.
- time exit: Exit `13` trading days after entry (Market on Close on day `entry + 13`, Fig. 15.4).
- variants the author gives: Five breakout lookbacks (`X = 1, 5, 10, 15, 20` days) in Fig. 15.4; mirror-image short concept stated qualitatively (selling new lows, p. 239, no short table printed).
- author's stated results (label as claims; numbers, sample size, years): Claim (Fig. 15.4, p. 239, S&P 500 futures, years not printed):
  - `X = 1` day: `$106,945`, 58% wins, 209 trades, `$511` avg
  - `X = 5` days: `$67,197`, 51% wins, 187 trades, `$359` avg
  - `X = 10` days: `$58,270`, 50% wins, 169 trades, `$344` avg
  - `X = 15` days: `$75,325`, 56% wins, 145 trades, `$519` avg
  - `X = 20` days: `$55,342`, 53% wins, 136 trades, `$406` avg
- inferred numbers:
  - `$3,500` stop = `14.00` S&P index points [inferred].
  - 1-tick buy-stop offset above `HH_X` [inferred].
  - Session window 09:30–16:00 NY [inferred].
- ambiguities: (1) Exact indexing of requiring the prior bar high to sit below the X-day highest high when `X = 1`: if `Highest(H, 1)` includes today (`H_{t-1}`), `H_{t-1} < H_{t-1}` is impossible, so `Highest(H, X)` in the setup filter must be shifted by 1 bar (`H_{t-1} < max(H_{t-2}, ..., H_{t-1-X})`), or the `X = 1` row simply buys a breakout above yesterday's high `H_{t-1}` without the setup filter. (2) No-pyramiding rule is implied by the small trade counts (only 209 trades at `X = 1` over ~16 years because each trade is held up to 13 days).

---

## Source 3: John F. Carter, *Mastering the Trade*, Second Edition (McGraw-Hill, 2012)

> **Scope and global notes from source:**
> - **Session & calendar filters Carter applies across intraday ES/SPY trading** (Ch 24, pp. 405, 407, 424; Ch 26, p. 438): prefers Tuesday–Thursday; avoids initiating new S&P trades during midday doldrums (12:00–14:00 NY on p. 407; 11:30–14:30 NY on p. 438); stops trading after 12:00 NY on Fridays; avoids trading the overnight S&P session; trades light or skips the last three days of options expiration week, Thanksgiving week, the last two weeks of December, and August; sample beginner plan (Eric Grywalski, p. 424) also minimizes trading on Fed days and Thursday–Friday of options expiration week.
> - **Global intraday risk/exit overlay** (Ch 6, p. 153; Ch 7, p. 159): Carter states he filters all intraday stock-index setups using market internals (`$TICK`, `$TRIN`, `$PCVA`, `$VOLSPD`, sector list — **needs data we lack**) and stops trading for the day if his first three trades are stopped out (or often stops if his first three are winners).
> - **Universal volatility stop fallback** (Ch 10, p. 215; Ch 11, p. 225): when unsure of stop distance on any instrument or timeframe, Carter sets the stop to `2 × 14-period ATR`.
> - **Omitted non-ES/SPY setups**: Chapter 20 (contributed by Hubert Senters, pp. 327–338) presents three COMEX gold futures (`GC`) setups tied to the 13:30 NY gold settlement and 23:30 NY Asian session open (Good Night Gold, Gold Rush, Gold Spike); these are omitted as gold-only setups. Chapter 20's general market setups (Delta Divergence and Darvas Box) and Chapters 16 & 18 (Ping-Pong and Currency Box, with explicit market notes) are included for completeness.

---

### CARTER-01
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 7, pp. 157–171 (sample plan variant: Chapter 24, pp. 416–418)
- name: The Opening Gap Play (Gap Fade)
- market & period the author used: ES, YM, SPY, DIA (and One Chicago DIA futures); chart examples from 2003–2004, VIX-scaled volume update from September 2011
- timeframe: intraday
- session window (New York time): premarket volume check at 09:20 NY (covering 08:00–09:20 NY); entry at 09:30 NY cash open; exit by closing bell (16:00 NY SPY / 16:15 NY ES)
- inputs needed: ES futures 1-minute, full 24-hour session (sliced to cash-hours gap chart 09:30–16:15 NY); RTH minute bars SPY; Daily bars SPY; VIX daily close; **needs data we lack** for the optional premarket cash-stock volume filter (08:00–09:20 NY premarket volume in AAPL, GOOG, PCLN, BIDU, AMZN — or 2005 list KLAC, MXIM, NVLS, AMAT)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Construct an intraday gap chart collecting data only from 09:30 to 16:15 NY so the gap is measured from the prior day's 16:15 NY ES close (or 16:00 NY SPY close) to today's 09:30 NY open.
  2. Absolute gap size at 09:30 NY must be at least 1.00 ES point (10 YM points).
  3. Calendar filter: skip Mondays (lowest fill rate); skip monthly options expiration day (third Friday of each month) and the first trading day of each month unless premarket volume is very low.
  4. Premarket volume filter at 09:20 NY across the bellwether cash stocks (AAPL, GOOG, PCLN, BIDU, AMZN; discard any single stock with company-specific news and average the rest):
     - At baseline `VIX ≈ 20`: light volume `< 30,000` shares each (take full-fill trade); moderate volume `~50,000` shares each (take half-target scaled trade); heavy volume `> 70,000` shares each (skip trade).
     - Scale the volume thresholds proportionally with `VIX / 20` (e.g., at `VIX = 40` double thresholds to `<60k / 100k / >140k`; at `VIX = 60` triple them; at `VIX = 10` halve them).
     - Carter notes (p. 163) that if premarket volume is confusing or unavailable, raw gap odds still justify taking the setup.
  5. If the gap exceeds 7.00 ES points (70 YM points), check premarket volume carefully and take only if volume is light or moderate.
  6. Maximum one gap trade per day.
- trigger and direction: contrarian fade at the 09:30 NY open — go long on a gap down (`Open_0930 <= PriorClose - 1.00 ES`), go short on a gap up (`Open_0930 >= PriorClose + 1.00 ES`).
- entry price / time rule: market order at 09:30 NY regular cash open.
- stop rule: fixed hard stop with NO trailing stop:
  - If `|gap| < 4.00 ES points` (`< 40 YM points`): stop distance = `1.5 × |gap|` from entry.
  - If `|gap| >= 4.00 ES points` (`>= 40 YM points`): stop distance = `1.0 × |gap|` from entry (exact 4.00 ES example on p. 167 uses a 4.00-point stop).
  - If stopped out, the gap play is finished for the day.
- target / exit rule:
  - Light premarket volume: limit order to exit 100% at the exact prior-day closing price (100% gap fill).
  - Moderate premarket volume: exit 50% of position at 50% of the gap fill (midpoint between open and prior close), hold remaining 50% for 100% gap fill; do NOT move the original stop after the first half fills (p. 162).
  - Optional blanket modification (p. 171): exit 50% at the 50% gap-retracement midpoint on all gaps regardless of light vs. moderate volume.
- time exit: if neither stop nor target is hit by the closing bell (16:00 NY SPY / 16:15 NY ES), exit at the market.
- variants the author gives:
  - Beginner sample plan variant (Eric Grywalski, Ch 24, pp. 416–418): trade Tuesday–Friday only; require open to lie at or between daily R1 and S1; YM gap size 20–60 points; moderate volume defined as 30,000–80,000 shares (trade half size, target 50% fill) and heavy `> 80,000` (skip and trade first pullback/squeeze in gap direction); also skip rollover Thursday and day after, gaps larger than prior day's narrow range, and gaps opening outside prior session's high/low; take profits at the daily central pivot if it lies closer than prior close.
- author's stated results (label as claims; numbers, sample size, years): claims ~85% same-day fill rate for light premarket volume (`<30k`), ~60% full fill / ~85% midpoint fill for moderate volume (`~50k`), ~30% fill for heavy volume (`>70k`) (pp. 161–162); claims 55–60% fill rate on opex Fridays and first trading day of month (p. 163); claims >80% win rate using his 1:1 and 1.5:1 stop ratios versus <30% using tight stops (p. 166); sample size and years for Table 7.2 day-of-week stats are not printed in text (Table 7.2 was an image).
- inferred numbers:
  - `[inferred]` For SPY, scale ES point thresholds by 0.10 (i.e., `1.00 ES ≈ $0.10 SPY`, `4.00 ES ≈ $0.40 SPY`, `7.00 ES ≈ $0.70 SPY`, or equivalent % of index price ~0.09% / ~0.36% / ~0.64% at 2004 ES ~1100, since Carter's 2011 example on p. 206 equates 15 ES points to `$1.50` on SPY).
  - `[inferred]` Exact boundary between light/moderate/heavy premarket volume is stated as `<30k`, `50k`, `>70k` (p. 161–162), leaving `30k–50k` and `50k–70k` unbracketed in Ch 7; Ch 24 (p. 416) brackets `<30k`, `30k–80k`, `>80k`.
- ambiguities:
  - Text on p. 164 writes "under 4 ES points" and "over 4 ES points" without stating equality, though the p. 167 worked example of an exact 4.00-point ES gap uses a 1:1 (4.00-point) stop.
  - Exact closing bell minute for ES exit (16:00 NY cash close vs. 16:15 NY ES close) is not specified in Rule 9 (p. 164), though Rule 1 defines the gap chart end time as 16:15 NY.
  - Table 7.1 and Table 7.2 numbers were stored as images in the EPUB and not rendered as text.

---

### CARTER-02
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 7, pp. 168–170; Chapter 23, p. 392
- name: Unfilled ("Black Hole") Open Gap Play
- market & period the author used: YM, ES; example from August 18–22 (year not printed, 2003–2004 era)
- timeframe: multi-day / intraday
- session window (New York time): RTH intraday (09:30–16:15 NY) over the 5–10 trading days following an unfilled gap
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; Daily bars SPY
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. A prior regular-session opening gap failed to fill on the day it occurred (leaving an open gap at that prior day's close).
  2. Within the next 5 to 10 trading days, price remains on the unfilled side of that open gap level.
  3. An intraday continuation pattern forms in the direction of the unfilled gap (in Carter's worked example on p. 170, an afternoon bear-flag consolidation after a morning gap-up fade completes).
- trigger and direction: breakout of the intraday continuation pattern toward the unfilled open gap (short breakdown toward a lower unfilled gap; long breakout toward a higher unfilled gap).
- entry price / time rule: stop entry order (sell stop below bear flag breakdown / buy stop above bull flag breakout).
- stop rule: above intraday resistance (for shorts) or below intraday support (for longs).
- target / exit rule: limit order at the exact price level of the prior unfilled gap (that prior session's close).
- time exit: not given (example closes intraday when the gap fills).
- variants the author gives: none specified beyond marking all unfilled gaps on the premarket checklist (Ch 23, p. 392) and watching for confluence with daily pivots (p. 393).
- author's stated results (label as claims; numbers, sample size, years): claims open gaps usually fill within 5 to 10 trading days (pp. 170, 392); single illustrative YM trade gained 88 points ($440/contract). No sample statistics given.
- inferred numbers: none.
- ambiguities:
  - No mechanical definition of the bear/bull flag consolidation, breakout trigger bar, or intraday resistance/support stop distance.
  - Unclear whether positions are held overnight if the open gap is not reached on the entry day.

---

### CARTER-03
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 8, pp. 172–188, 190–195; Chapter 6, pp. 142–144; Chapter 24, pp. 418–420
- name: Multipivot Levels — Trending Day Pullback Play
- market & period the author used: ES, YM, NQ, TF, SPY, DIA, QQQ, IWM, individual stocks (KLAC example); examples from 2004–2005, session hours & volume threshold updated September 2011
- timeframe: intraday
- session window (New York time): entries 09:30–15:30 NY if playable gap exists, otherwise 09:45–15:30 NY; flat by 16:10 NY (futures) or 15:58 NY (stocks/ETFs)
- inputs needed: ES futures 1-minute, full 24-hour session (for 24h daily H/L/C, weekly H/L/C, monthly H/L/C); RTH minute bars SPY; **needs data we lack** if ES 5-minute contract volume (`> 25,000` contracts) is absent from the ES minute-bar dataset (glossary lists volume for SPY minute bars but only OHLC for ES)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute daily floor pivots from the prior 24-hour ES session (16:30 NY previous day to 16:15 NY settlement close; use official settlement price for `C`):
     - `P = (H + L + C) / 3`
     - `R1 = 2*P - L`, `S1 = 2*P - H`
     - `R2 = P + (H - L)`, `S2 = P - (H - L)`
     - `R3 = R1 + (H - L)`, `S3 = S1 - (H - L)`
     - Also compute daily midpoints `(level_i + level_{i+1}) / 2` whenever adjacent daily pivot spacing exceeds 40 YM points (~4 ES points; acceptable down to 30 YM points / ~3 ES points; p. 191).
     - Compute weekly and monthly `P, R1–R3, S1–S3` from prior completed weekly/monthly 24-hour bars (no midpoints).
  2. Trending-day volume filter: ES 5-minute bar volume is consistently above 25,000 contracts after 10:00 NY (Ch 8, pp. 173, 180; Ch 6, p. 144 states most of the first six 5-minute bars are at or well above 25,000 contracts; 2005 first-edition threshold was 10,000 contracts, Ch 6 p. 146 & Ch 24 p. 419).
  3. Session timing: if there is no playable opening gap (`<= 1.00 ES` / `<= 10 YM`), wait until 09:45 NY before initiating the first trade; if a playable gap exists, the first pivot trade may be taken at the open in conjunction with the gap. No new positions initiated after 15:30 NY.
  4. Daily loss limit: stop trading pivot plays for the day after two consecutive losing pivot trades.
  5. Breakout confirmation: price penetrates a pivot level (daily, midpoint, weekly, or monthly) and advances at least 25% of the distance toward the next pivot level in the breakout direction.
- trigger and direction: after a breakout penetrates a pivot level by >= 25% of the distance to the next pivot, place a resting limit order to buy the first pullback back to the violated pivot (long) or sell the first bounce back to the violated pivot (short).
- entry price / time rule: limit order only, placed "just in front of" the pivot level:
  - Buffer: `+0.25 ES` (`+3 YM`, `+0.50 NQ`, `+0.20 TF`, `+$0.05` stocks/ETFs) for longs; `-0.25 ES` (`-3 YM`, `-0.50 NQ`, `-0.20 TF`, `-$0.05` stocks/ETFs) for shorts.
  - If the calculated pivot is not on a valid tick increment (e.g., `1117.38` on ES), first round in the direction of the trade (`1117.50` for long -> bid `1117.75`; `1117.25` for short -> offer `1117.00`).
  - When two pivot levels lie close together (e.g., within ~10 YM / ~1 ES point), place the entry on the level closest to current price (p. 189; sample plan on p. 419 defers to daily over weekly).
  - If price breaks through the next pivot without filling the resting order, raise/lower the resting limit order to the newly broken pivot level.
- stop rule: fixed initial stop from entry:
  - `2.00 ES points` (`20 YM`, `4.00 NQ`, `1.50 TF`; for stocks: `$0.20` if price `<$10`, `$0.30` for `$10–$20`, adding `$0.10` per `$10` price tier).
  - Do NOT trail the stop until Target 1 is hit.
  - Once Target 1 is hit, move the stop on the remaining half to the entry pivot level minus the buffer (i.e., `entry_pivot - 0.25 ES` for longs; `entry_pivot + 0.25 ES` for shorts).
- target / exit rule:
  - Exit 50% (Target 1) on a limit order just in front of the next pivot level (`next_pivot - 0.25 ES` for longs; `next_pivot + 0.25 ES` for shorts).
  - Exit remaining 50% (Target 2) on a limit order just in front of the pivot level after that (`second_next_pivot - 0.25 ES` for longs; `second_next_pivot + 0.25 ES` for shorts).
- time exit: if still open near the close, exit at market at 16:10 NY for futures (ES/YM/NQ/TF) or 15:58 NY for stocks/ETFs (SPY).
- variants the author gives:
  - For order sizes `> 10` contracts, use Market-If-Touched (MIT) orders instead of limit orders to avoid partial fills (Ch 24, p. 419).
  - Combine with Scalper Alerts (Ch 14, p. 273) on a 233-tick ES chart for entry confirmation (or exit within 15–20 minutes if no confirmation, Ch 24 p. 420 — **needs data we lack** for 233-tick bars).
  - Never short into a pivot while an active 5-minute Squeeze long is in force (Ch 11, p. 230).
  - Confluence with Carolyn Boroden Fibonacci price clusters (0.382, 0.50, 0.618, 0.786 retracements; 1.272, 1.618 extensions; 1.00, 1.618 projections) strengthens a pivot level (Ch 8, pp. 191–194).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or return statistics given for trending pivot pullbacks; multiple individual 2004 chart walkthroughs shown.
- inferred numbers:
  - `[inferred]` Daily midpoint activation threshold for ES: `4.00 ES points` (scaled 1/10 from Carter's `40 YM points`, or `3.00 ES` from `30 YM`, p. 191).
  - `[inferred]` For SPY, Carter's stock stop formula (`$0.10` per `$10` price tier, p. 180–181) gives `~1%` of share price, whereas `2.00 ES` in 2004 (~1100 ES) was ~0.18%; SPY ETF equivalent of `2.00 ES` is `$0.20` [inferred from 10:1 ES:SPY ratio].
- ambiguities:
  - Exact count/window for "consistently above 25,000 contracts" after 10:00 NY vs. "most of the first six 5-minute bars" (09:30–10:00 NY) differs slightly between Ch 6 (p. 144) and Ch 8 (p. 173).
  - On high-VIX regimes (e.g., `VIX = 40` in 2011), Carter notes R3/S3 are tested more frequently (p. 174), without specifying whether the 2.00-point ES stop should be scaled (though Ch 10 p. 215 gives `2 × 14-ATR` as general fallback).
  - When daily, midpoint, weekly, and monthly levels are all plotted, the exact ordering of "next pivot" vs. "pivot after that" can change depending on whether midpoints are enabled on that day.

---

### CARTER-04
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 8, pp. 172–173, 181, 188–191; Chapter 6, pp. 142–144
- name: Multipivot Levels — Choppy Day Fade Play
- market & period the author used: ES and YM (Carter specifically restricts choppy-day pivot fades to YM and ES, p. 181); examples from 2005
- timeframe: intraday
- session window (New York time): entries 09:45–15:30 NY (or 09:30 NY with gap); flat by 16:10 NY
- inputs needed: ES futures 1-minute, full 24-hour session; **needs data we lack** if ES 5-minute contract volume (`< 25,000` contracts) is absent from ES data; bonus `$TICK ±1,000` confluence variant also **needs data we lack**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Calculate daily, midpoint (when spacing > 40 YM / ~4 ES pts), weekly, and monthly floor pivots as in `CARTER-03`.
  2. Choppy-day volume filter: ES 5-minute bar volume is consistently below 25,000 contracts after 10:00 NY (or most of the first six 5-minute bars 09:30–10:00 NY are well under 25,000 contracts, Ch 6 p. 144).
  3. No new positions initiated after 15:30 NY.
  4. Stop trading pivots for the day after two consecutive losing trades.
- trigger and direction: place resting fade limit orders simultaneously against the nearest pivot below current price (buy limit at `pivot + 0.25 ES` / `pivot + 3 YM`) and the nearest pivot above current price (sell limit at `pivot - 0.25 ES` / `pivot - 3 YM`); fill whichever triggers first.
- entry price / time rule: resting limit orders just in front of nearest pivot (`±0.25 ES` / `±3 YM`), with odd pivot values rounded in the direction of the trade first.
- stop rule:
  - Initial hard stop: `2.00 ES points` (`20 YM points`) from entry.
  - Once Target 1 (`+1.00 ES` / `+10 YM`) is hit, trail the stop on the remaining half to `entry_pivot - 0.25 ES` for longs (`entry_pivot + 0.25 ES` for shorts), which on YM is `breakeven - 6 points` (p. 189) and on ES is `breakeven - 0.50 points`.
- target / exit rule:
  - Target 1 (50% of position): mechanical fixed target of `+1.00 ES point` (`+10 YM points`) from entry.
  - Target 2 (remaining 50%): limit order just in front of the next pivot level in the trade direction (`next_pivot - 0.25 ES` for longs; `next_pivot + 0.25 ES` for shorts).
  - Optional reverse-at-target (p. 189): double order size at Target 2 to simultaneously close the remaining half and reverse into a new fade trade in the opposite direction.
- time exit: close any open position at market at 16:10 NY.
- variants the author gives:
  - Bonus high-conviction choppy-day setup (p. 173): price moves into a key pivot level simultaneously with a `+1,000` (short) or `-1,000` (long) NYSE `$TICK` reading (**needs data we lack**).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or backtest statistics given; single multi-trade YM choppy-day example shown (pp. 188–190).
- inferred numbers:
  - `[inferred]` Entry-pivot trailed stop on ES after Target 1 equals `breakeven - 0.50 ES` (since entry is `pivot + 0.25` and trailed stop is `pivot - 0.25`, matching Carter's explicit `breakeven - 6` on YM where buffer is 3 points).
- ambiguities:
  - Same ES 5-minute volume threshold ambiguity (first six bars vs. after 10:00 NY) as `CARTER-03`, and whether 25,000 contracts should be adjusted for post-2011 ES volume growth.
  - When both standing buy and sell limits are placed around price, Carter does not explicitly state whether the opposing entry order is canceled immediately upon fill (OCO) or left working as a later reverse order.

---

### CARTER-05
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 8, pp. 174, 176–177, 181, 187
- name: Central Daily Pivot First-Test Fade & R3/S3 Exhaustion Fade
- market & period the author used: ES, YM, NQ, TF, SPY, DIA; examples from 2004–2005
- timeframe: intraday
- session window (New York time): entries before 15:30 NY (starting 09:30 NY / 09:45 NY per pivot rules); exit by 16:10 NY (futures) or 15:58 NY (SPY)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute daily floor pivots (`P, R1–R3, S1–S3`) from the prior 24-hour ES session (16:30–16:15 NY settlement close).
  2. Sub-rule A (Central Pivot first test, p. 176): market opens or trades strictly above `P` and declines to `P` for the first time that day (long), OR trades strictly below `P` and rallies to `P` for the first time that day (short).
  3. Sub-rule B (R3/S3 extreme fade, pp. 181, 187): price rallies to daily `R3` (short) or sells off to daily `S3` (long).
  4. No new entries after 15:30 NY; stop after 2 consecutive pivot losses.
- trigger and direction:
  - Sub-rule A: fade the first move to `P` (buy limit at `P + 0.25 ES` from above; sell limit at `P - 0.25 ES` from below).
  - Sub-rule B: always fade initial moves reaching `R3` (sell limit at `R3 - 0.25 ES`) or `S3` (buy limit at `S3 + 0.25 ES`).
- entry price / time rule: resting limit order just in front of `P`, `R3`, or `S3` (`±0.25 ES` / `±3 YM`), rounded in trade direction first.
- stop rule: `2.00 ES points` (`20 YM points`); move stop to `entry_pivot ∓ 0.25 ES` after Target 1 is hit (p. 180–181).
- target / exit rule: same pivot target structure as `CARTER-03` (trending) or `CARTER-04` (choppy); in the p. 187 YM R3 fade example, Carter holds into the close and covers at 16:10 NY.
- time exit: 16:10 NY futures (15:58 NY SPY).
- variants the author gives:
  - Sample plan (Ch 24, p. 418–419) also suggests holding the first daily-pivot fade until an opposing Scalper Alert fires, and notes opening above `P` invites short setups targeting `P` (and vice versa).
- author's stated results (label as claims; numbers, sample size, years): claims stock indexes test the daily central pivot on 90% of trading days (p. 176) and have a 90% probability of not closing above R2 or below S2 under normal volatility (p. 177), with sustained moves beyond R3/S3 being rare (pp. 174, 181). Sample size and years not given.
- inferred numbers: none.
- ambiguities:
  - Carter states on p. 174 that in high-volatility regimes (`VIX = 40` in September 2011), R3 and S3 are tested regularly, without stating a VIX cutoff for disabling the R3/S3 fade.
  - Sub-rule A ("always fade the first move to the daily pivot", p. 176) can conflict with `CARTER-03` on a high-volume trend day; Carter does not specify priority between them.

---

### CARTER-06
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 9, pp. 196–205; Chapter 6, pp. 125–128
- name: Tick Fades (Extreme $TICK Fade)
- market & period the author used: ES, YM (also SPY, DIA, NQ, TF, index-correlated stocks, and SPY options with delta >= 0.70); examples from May–September 2004
- timeframe: intraday
- session window (New York time): entries strictly 10:00–15:30 NY; latest exit 35 minutes after last entry (no later than 16:05 NY)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: real-time/intraday NYSE `$TICK` bar highs and lows (not close-only line charts, p. 126)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Current time is between 10:00 NY and 15:30 NY (skip first 30 minutes and last 30 minutes).
  2. NYSE `$TICK` reaches `>= +1,000` (for short fade) or `<= -1,000` (for long fade) on an intraday high/low print (do not round or anticipate readings like `+988` or `+978`).
  3. Hard-stop daily cutoff: fewer than two consecutive hard-stop losses have occurred on Tick Fades today (time-stop exits do NOT count toward the two-loss cutoff; after two consecutive hard stops, stop Tick Fades and switch to `CARTER-07`).
  4. One-sided power-day filter (after 10:00 NY): if `$TICK` has spent 100% of its time on one side of zero (e.g., all positive) past 10:00 NY, wait until `$TICK` dips across zero at least once before taking the first fade.
  5. Midday power-day cutoff: if by 12:00 NY `$TICK` has spent more than 85% of the session above zero (or below zero), skip all further Tick Fades for the rest of the day.
- trigger and direction: when `$TICK >= +1,000`, short ES/YM/SPY at the market; when `$TICK <= -1,000`, buy ES/YM/SPY at the market.
- entry price / time rule: market order immediately upon the `±1,000` `$TICK` alert.
- stop rule: fixed hard stop of `3.00 ES points` (`30 YM points`) from entry; no trailing stop.
- target / exit rule: fixed limit target of `2.00 ES points` (`20 YM points`) from entry.
- time exit: exactly 35 minutes after entry — if neither stop nor target has been hit, exit at the market immediately.
- variants the author gives:
  - Executable via slightly in-the-money SPY options with `delta >= 0.70` (p. 197).
  - First extreme `$TICK` reading of the day is noted as an especially favorable fade even after a large opening gap, provided the market is still choppy rather than making trend extremes (p. 206–207).
- author's stated results (label as claims; numbers, sample size, years): claims power days (`>85%` of `$TICK` on one side) occur about once every 4 to 6 weeks (p. 198). No aggregate win rate, sample size, or backtest period given; nine single-day 2004 examples shown.
- inferred numbers:
  - `[inferred]` For SPY, scale ES stop/target by 0.10 (`$0.30` stop, `$0.20` target) if trading SPY shares directly.
- ambiguities:
  - Unclear whether overlapping signals are allowed while already in a 35-minute trade if `$TICK` hits `±1,000` again before exit.
  - Exact definition of "more than 85 percent of their time above zero" (percentage of 1-minute or 5-minute bar closes vs. bar midpoints vs. tick-by-tick elapsed seconds) is not specified.

---

### CARTER-07
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 9, pp. 198, 205–210; Chapter 6, pp. 128, 143–144
- name: "Going With" the $TICK (Zero-Line Pullback Trend Play)
- market & period the author used: ES, SPY; examples from May 6, 2010 (flash crash) and September 27–October 3, 2011
- timeframe: intraday
- session window (New York time): RTH intraday (09:30–16:00 NY; Carter notes evaluating persistent `$TICK` bias after 10:30 NY on p. 128, or immediately after 2 consecutive Tick Fade stops)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: intraday 1-minute NYSE `$TICK` (and 8- and 21-period EMAs of 1-minute `$TICK`), plus ES 5-minute contract volume (`> 25,000` contracts)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market transitions from chop to a directional trend / runaway day, identified by one or more of:
     - Two consecutive hard-stop losses on Tick Fades (`CARTER-06`, p. 198), OR
     - Price breaks to new intraday highs (bullish) or new intraday lows (bearish) accompanied by ES 5-minute volume spiking and staying above 25,000 contracts (Ch 6, p. 143), AND
     - NYSE `$TICK` registers repeated extreme readings (`>= +1,000` for bullish; `<= -1,000` or `-1,200` to `-1,500` for bearish), hangs near those extremes rather than snapping back, spends 85–90%+ of its time on one side of zero, and both the 8-period EMA and 21-period EMA of 1-minute `$TICK` remain on that same side of zero (`> 0` for longs, `< 0` for shorts).
  2. Counter-rallies in `$TICK` are rejected near the 0.00 line (or `<= +200` on sell days, p. 207) without both the 8- and 21-period EMAs crossing zero.
- trigger and direction:
  - Bullish trend day: go long ES/SPY when `$TICK` pulls back to `0.00`.
  - Bearish trend day: go short ES/SPY when `$TICK` rallies back to `0.00`.
- entry price / time rule: market order on `$TICK` return to `0.00`.
- stop rule: whichever occurs first (p. 207):
  - For shorts: `$TICK` stays above `+600` for more than 1 minute, OR price moves `4.00 to 6.00 ES points` against entry.
  - For longs: `$TICK` stays below `-600` for more than 1 minute, OR price moves `4.00 to 6.00 ES points` against entry.
- target / exit rule:
  - Option A (reload method, p. 207): take profit when `$TICK` reaches the next extreme (`-1,000` for shorts, `+1,000` for longs), then reload on the next `$TICK` return to `0.00`.
  - Option B (trend-hold method, Ch 6 p. 128): stay in the position through repeated `0.00` rejections until `$TICK` hits an opposing `±600` reading (`+600` to cover shorts; `-600` to exit longs) or the trendline on the 8-period EMA of 1-minute `$TICK` breaks (p. 208).
- time exit: not given explicitly for this variant (standard intraday ES close by 16:00–16:10 NY).
- variants the author gives:
  - Using 8-EMA / 21-EMA crosses on 1-minute `$TICK` while below zero: 8-EMA crossing below 21-EMA indicates accelerating selling pressure; 8-EMA crossing above 21-EMA (while still `< 0`) indicates a pause (p. 209).
- author's stated results (label as claims; numbers, sample size, years): no win rate or sample statistics given; illustrative 2010–2011 charts shown.
- inferred numbers:
  - `[inferred]` Midpoint stop of `5.00 ES points` where Carter specifies a range of `4 to 6 ES points` (p. 207).
- ambiguities:
  - Exact count of "repeated" `±1,000` `$TICK` readings required to switch from fade mode to go-with mode is not specified (aside from the 2-hard-stop trigger on p. 198).
  - Exact price stop is given as a range (`4 to 6 ES points`) rather than a single number.

---

### CARTER-08
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 6, p. 134; Chapter 23, p. 395
- name: Daily Closing $TRIN Extreme Next-Day Reversal
- market & period the author used: YM, ES, US equities; examples from July 2004 and January 2005
- timeframe: daily
- session window (New York time): signal at 16:00 NY NYSE close; directional bias applied next RTH session (09:30–16:00 NY)
- inputs needed: Daily bars SPY; ES futures 1-minute, full 24-hour session; **needs data we lack**: daily closing NYSE Arms Index (`$TRIN`)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. For next-day bullish bias: daily NYSE `$TRIN` closes above `2.00`.
  2. For next-day bearish bias: daily NYSE `$TRIN` closes below `0.60` (Ch 6, p. 134; Ch 23, p. 395 cites `< 0.50`).
- trigger and direction:
  - If prior day `$TRIN` close `> 2.00`: expect an up day next session — take long setups only and ignore short setups on the next trading day.
  - If prior day `$TRIN` close `< 0.60` (or `< 0.50`): expect a down day next session — take short setups only and ignore long setups on the next trading day.
  - Secondary breakdown signal (p. 134): if `$TRIN` closes `> 2.00` and the market fails to close higher the very next day, treat as a bearish signal of a major multi-week sell-off.
- entry price / time rule: not given as a standalone mechanical entry (Carter uses it as a next-day directional filter for his intraday setups; for a pure daily test, entry would be at next-day 09:30 NY open `[inferred]`).
- stop rule: not given.
- target / exit rule: not given (next-day opposing move; Carter notes moves are not necessarily large).
- time exit: next trading day's close (16:00 NY) `[inferred from "rallying/selling off the next day"]`.
- variants the author gives: Ch 23 (p. 395) uses `< 0.50` instead of `< 0.60` for the low `$TRIN` threshold.
- author's stated results (label as claims; numbers, sample size, years): claims 80% probability of a next-day rally after `$TRIN > 2.0` and 80% probability of a next-day sell-off after `$TRIN < 0.60`; claims these readings occur roughly a dozen times per year (p. 134). No sample size or years given.
- inferred numbers:
  - `[inferred]` Entry at next-day 09:30 NY open and exit at 16:00 NY close if tested as a standalone daily rule, since Carter states the probability of the market rallying/selling off "the next day" without specifying an intraday entry/exit timestamp.
- ambiguities:
  - Low-`$TRIN` threshold is `< 0.60` in Ch 6 (p. 134) and `< 0.50` in Ch 23 (p. 395).
  - Unclear whether "rallying the next day" is measured close-to-close or open-to-close.

---

### CARTER-09
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 6, pp. 128–131
- name: $TIKI Program Opposing-Signal Fade
- market & period the author used: YM, ES (stock index futures); example from March 29, 2005
- timeframe: intraday
- session window (New York time): RTH intraday (09:30–16:00 NY)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: intraday Dow 30 tick index (`$TIKI`) with high/low bar alerts at `±26`, `±28`, `±30`
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Monitor `$TIKI` alerts at `±26` (small program), `±28` (medium program), and `±30` (massive all-30-stock program).
  2. Establish dominant program direction: repeated buy programs (`>= +26`) are successfully driving the index to new intraday highs (bullish regime), OR repeated sell programs (`<= -26`) are successfully driving the index to new intraday lows (bearish regime).
  3. An isolated opposing program hits (`<= -26` during a buy-program uptrend, or `>= +26` during a sell-program downtrend).
- trigger and direction:
  - In a buy-program uptrend: buy on the occasional opposing sell program (e.g., paired with a pullback into a pivot level, p. 131).
  - In a sell-program downtrend: short on the occasional opposing buy program.
- entry price / time rule: not given as a standalone price rule (Carter pairs it with setups such as Pivot Plays in Ch 8, p. 131).
- stop rule: not given (Carter explicitly states `$TIKI` is NOT used for exit stops — wait for NYSE `$TICK ±800` for early exit confirmation, p. 129).
- target / exit rule: not given.
- time exit: not given.
- variants the author gives: watching whether a buy program fails to push the index to new highs as an early divergence warning of underlying selling pressure (p. 130).
- author's stated results (label as claims; numbers, sample size, years): not given.
- inferred numbers: none.
- ambiguities:
  - Exact number of prior trend-confirming programs required (example on p. 130 shows four sell programs before fading the opposing buy program) and which threshold (`±26`, `±28`, or `±30`) triggers the fade are not specified.
  - No standalone stop, target, or exit time is provided.

---

### CARTER-10
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 6, pp. 123–147, 150–153; Chapter 24, p. 403
- name: Intraday Market Internals Directional Filter, $VOLSPD Late-Day Signal & $TICK ±800/±1,000 Exit Overlay
- market & period the author used: ES, YM, SPY, DIA; examples from February–April 2005 and September–October 2011
- timeframe: intraday
- session window (New York time): RTH intraday (09:30–16:00 NY; `$TRIN` ignores first 5-min bar 09:30–09:35 NY; `$PCVA` active after 10:00 NY; `$TICK` 90% bias evaluated after 10:30 NY; `$VOLSPD` active in final hour 15:00–16:00 NY)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: intraday NYSE `$TICK`, NYSE `$TRIN`, Nasdaq `$TRINQ`, CBOE combined equity/index put/call ratio (`$PCVA`), S&P 500 up-down volume difference (`$VOLSPD`), sector indexes/ETFs (`BKX`, `XBD`, `SOX`, or 9 SPDRs `XLY/XLF/XLB/XLP/XLV/XLK/XLE/XLI/XLU`), 5-minute `AUDJPY`, and CME pit audio
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. **`$TICK` early-exit & profit-exit rules** (for intraday trades on `<= 5-minute` charts, pp. 123–125):
     - Ignore `$TICK` readings strictly between `-400` and `+400` as noise; treat `±600` as heads-up only.
     - Adverse exit: if long and `$TICK` hits `-800` (before stop is hit), exit immediately at market; if short and `$TICK` hits `+800` (before stop is hit), exit immediately at market.
     - Favorable exit: if long and `$TICK` hits `+1,000`, exit remainder at market; if short and `$TICK` hits `-1,000`, exit remainder at market.
  2. **`$TICK` one-sided trend filter** (after 10:30 NY, p. 128): if `$TICK` spends 90% of time above 0 with repeated extreme highs (`~1,200–1,400`), ignore all short setups; if 90% below 0 with repeated extreme lows, ignore all long setups.
  3. **`$TRIN` / `$TRINQ` intraday trend filter** (pp. 131–134): discard the first 5-minute bar (09:30–09:35 NY); benchmark from the start of the second 5-minute bar (09:35 NY). If `$TRIN` trends higher making new intraday highs, ignore all long setups; if `$TRIN` trends lower making new intraday lows (or consolidates steadily near `~0.50` after a gap up), ignore all short setups. Stronger when `$TRINQ` aligns.
  4. **`$PCVA` combined put/call ratio filter** (after 10:00 NY; skip monthly options expiration days, pp. 136–139):
     - If `$PCVA > 1.00`, ignore all short setups and look only for longs.
     - If `$PCVA < 0.60`, ignore all long setups and look only for shorts.
     - Neutral zone `0.70–0.90`: check trend — rising price confirmed by rising `$PCVA` (crowd shorting/buying puts); falling price confirmed by falling `$PCVA` (crowd buying calls).
  5. **Sector Sorter & `AUDJPY` confirmation** (pp. 141–142, 151): moves without banks (`BKX`), brokers (`XBD`), and semiconductors (`SOX`) are suspect; half green / half red sectors indicates chop; intraday `AUDJPY` falling hard confirms ES sell-off, while mild `AUDJPY` pullback during an ES drop warns of ES reversal upward.
  6. **`$VOLSPD` final-hour signal** (15:00–16:00 NY, pp. 146–148): ignore early in the day; in the last hour, sustained rising `$VOLSPD` signals a rally into the close and sustained falling `$VOLSPD` signals a sell-off into the close — if SPY/ES moves counter to `$VOLSPD` (e.g., rallies while `$VOLSPD` makes new intraday lows), fade the fake-out into the close.
- trigger and direction: overlay filter blocking counter-bias entries on all intraday ES/SPY setups (`CARTER-03`, `CARTER-04`, `CARTER-13`, etc.), early exit on adverse `±800` `$TICK`, final exit on favorable `±1,000` `$TICK`, and final-hour fade/continuation in the direction of `$VOLSPD`.
- entry price / time rule: applies continuously to base setups; `$VOLSPD` divergence applies in the final hour (example enters after 14:45 NY / 13:45 CT rally fails, p. 147).
- stop rule: inherits base setup stop, overridden early by adverse `±800` `$TICK` market exit; no standalone stop given for `$VOLSPD`.
- target / exit rule: inherits base setup target, overridden by favorable `±1,000` `$TICK` market exit; `$VOLSPD` holds into the 16:00 NY close.
- time exit: 16:00 NY (SPY) / 16:10–16:15 NY (ES).
- variants the author gives: Ch 23 (p. 394) also monitors the 10-day moving average of the put/call ratio (`~1.00` = multi-week bottom; `~0.70` = top/pause) and AAII sentiment / NYSE member net buy-sell (**needs data we lack**).
- author's stated results (label as claims; numbers, sample size, years): no quantitative performance claims; Carter explicitly states (p. 153) that these internals filters make mechanical backtesting of his setups difficult because he skips signals opposing the internals.
- inferred numbers: none.
- ambiguities:
  - When multiple internals conflict (e.g., `$TRIN` making new highs while `$TICK` stays above zero), Carter calls it "chop mode" (p. 146) without a formal voting rule.
  - No mechanical threshold is specified for `$VOLSPD` divergence magnitude or exact entry minute in the final hour.

---

### CARTER-11
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 6, pp. 148–149
- name: Daily $VIX Upper Bollinger Band Panic Reversal
- market & period the author used: SPY and `$VIX`; chart example covers 2010–2011 (including May 2010 flash crash)
- timeframe: daily (intraday 5-minute `$VIX` variant also noted)
- session window (New York time): daily close evaluation (16:00 NY)
- inputs needed: VIX daily close; Daily bars SPY (for the intraday 5-minute `$VIX` breakout/breakdown variant on p. 149: **needs data we lack** — 5-minute intraday VIX)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Plot standard Bollinger Bands on daily `$VIX` with settings `length = 20`, `standard deviations = 2.0`.
  2. Daily `$VIX` rallies up to the upper Bollinger Band, and especially closes above the upper Bollinger Band.
- trigger and direction: long SPY/ES (and stop pressing shorts) anticipating a market bottom and potentially violent multi-day relief rally.
- entry price / time rule: not given explicitly (`[inferred]` close of the daily bar where `$VIX` closes above its upper 20/2 Bollinger Band, or next day's 09:30 NY open).
- stop rule: not given (general fallback from Ch 10 p. 215 would be `2 × 14-period ATR`).
- target / exit rule: not given (example notes a violent multi-day rally exceeding pre-sell-off highs).
- time exit: not given.
- variants the author gives:
  - Intraday 5-minute `$VIX` chart (p. 149): watch for `$VIX` to break out above intraday resistance (short SPY/ES while `$VIX` trends higher) or break down below intraday support (long SPY/ES) — **needs data we lack** (5-minute VIX).
- author's stated results (label as claims; numbers, sample size, years): claims that whenever daily `$VIX` reaches or closes above the upper 20/2 Bollinger Band, a market bottom and relief rally follow; no sample statistics given.
- inferred numbers:
  - `[inferred]` Entry at 16:00 NY close on the signal day (or 09:30 NY next open) since Carter gives the daily closing band breach as the trigger without stating an execution timestamp.
- ambiguities:
  - Carter mentions both touching the upper band ("rallies up to") and closing above it ("especially when it closes above") without picking one as mandatory.
  - No stop, profit target, or holding-period exit rule is stated.

---

### CARTER-12
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 10, pp. 212–220
- name: Reversion to the Mean (RTM) — Modified Keltner Channel Pullback
- market & period the author used: stock index futures (ES/SPY), commodities (GC, SF), individual stocks (AMZN, GS) and delta >= 0.70 stock options / weekly vertical credit spreads; examples from 2011
- timeframe: daily (or weekly; author explicitly states on pp. 216 and 218 that he does NOT trade RTM on intraday charts)
- session window (New York time): daily bars (RTH daily for SPY/stocks; daily futures session for ES)
- inputs needed: Daily bars SPY (O, H, L, C, 14-period ATR); ES futures 1-minute, full 24-hour session (aggregated to daily bars)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Plot modified Keltner Channels on the daily chart: center line ("mean") = `13-period EMA` (Carter also notes the 13-EMA and 21-EMA zone on p. 212), upper band = `13-period EMA + 1.5 × 14-period ATR`, lower band = `13-period EMA - 1.5 × 14-period ATR`.
  2. Trend filter: take longs only when the Keltner bands are sloping upward; take shorts only when the Keltner bands are sloping downward.
  3. No-squeeze filter (mandatory): NO active TTM Squeeze (`CARTER-14`) has fired off. Once a Squeeze fires (first gray/blue dot), immediately ignore/remove the Keltner bands until the Squeeze loses momentum (two consecutive darker/weakening momentum histogram bars, p. 217).
- trigger and direction:
  - Uptrend (bands sloping up): buy a pullback to the mean (`13-period EMA`).
  - Downtrend (bands sloping down): short a rally to the mean (`13-period EMA`).
- entry price / time rule: limit entry at the `13-period EMA` mean level (or market on pullback to the mean).
- stop rule: place hard stop just outside the opposite outer Keltner band (`13-period EMA - 1.5 × 14-ATR` for longs; `13-period EMA + 1.5 × 14-ATR` for shorts), or use Carter's universal stop of `2 × 14-period ATR` from entry (p. 215).
- target / exit rule: take profit after a move of `1.0 × 14-period ATR` (or slightly less, rather than waiting for the full `1.5 × ATR` outer band, pp. 214, 218).
- time exit: not given (examples on stocks hit targets in 1–9 trading days, p. 218).
- variants the author gives:
  - Scale-in rescue (p. 215): enter half size at the mean; if price moves against entry near the opposite outer band, add the second half (to reach normal full size, keeping the hard stop outside the band) and exit the entire position on a bounce back to the mean for a profit (or exit original single entry at the mean for a scratch/small loss).
  - Option directional vehicle (pp. 216–218): buy `delta >= 0.70` ITM calls (uptrend) or puts (downtrend) at the mean.
  - Counter-trend option credit spread (pp. 216, 218–220): when price spikes into an outer Keltner band with only a few days to expiration (and no active Squeeze), sell an ATM option and buy the next strike OTM (vertical credit spread) to capture decay; stop on spread price (example sold at `$2.30`, stop at `$3.50`).
- author's stated results (label as claims; numbers, sample size, years): claims RTM without the Squeeze filter works ~70% of the time before giving back gains during the ~30% of the time when a Squeeze is active (p. 217). No sample size or years given.
- inferred numbers: none.
- ambiguities:
  - "Bands are sloping upward/downward" has no numeric slope threshold or lookback window.
  - "Just outside the lower/upper band" does not specify an exact tick offset beyond `1.5 × ATR` (though `2.0 × 14-ATR` is given on the same page).

---

### CARTER-13
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 11, pp. 221–237, 246–248; Chapter 12, pp. 249–256; Chapter 13, pp. 257–260; Chapter 24, pp. 403, 420; Chapter 26, pp. 444–446
- name: The Squeeze (TTM Squeeze) — Intraday Setup
- market & period the author used: ES, YM, NQ, TF, SPY, US 30-year bonds, EURUSD, individual stocks (GOOG, AAPL, BIDU); examples from 2004 and 2010–2011
- timeframe: intraday
- session window (New York time): RTH intraday on 24-hour ES chart (09:30–16:10 NY; Carter notes 5-min Squeeze is the one setup allowed during midday doldrums, Ch 24 p. 420; flat by 16:10 NY, p. 231)
- inputs needed: ES futures 1-minute, full 24-hour session (resampled to 5-min primary, or 1-, 2-, 15-min); RTH minute bars SPY (including 39-min bars = 10 bars/day for SPY/stocks, p. 246); **needs data we lack** for optional intraday filters/charts: 377-tick bar variant (trade-count bars), `$TICK ±800/±1,000` / `$TRIN` filter (Ch 6 p. 153, Ch 24 p. 403), and TTM Wave A/B/C filter (proprietary formula explicitly withheld by creator Rodney Julian on p. 251)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Use a 24-hour chart for ES (to include overnight price action); primary intraday timeframe is 5-minute (also 1-, 2-, 15-minute, or 39-minute for SPY/stocks).
  2. Plot Bollinger Bands (`length = 20`, `std dev = 2.0`), Keltner Channels (`length = 20`, `ATR multiplier = 1.5`), and a `12-period` Momentum Index Oscillator on close (TradeStation defaults, pp. 224, 226).
  3. Compression ("squeeze on" / black or red dot): at least 1 consecutive bar has BOTH Bollinger Bands strictly inside the Keltner Channels (`BB_upper < KC_upper` and `BB_lower > KC_lower`; sample plan in Ch 24 p. 420 requires at least 2 consecutive squeeze bars, whereas Ch 11 p. 227 explicitly accepts 1-dot squeezes).
  4. Optional higher-timeframe anchor filter (Ch 11 pp. 246–247; Ch 12 pp. 249–250): do not take intraday Squeeze signals opposing an active Squeeze on a higher timeframe (e.g., 60-minute, daily, or weekly).
- trigger and direction:
  - Release ("squeeze fires" / first gray or blue dot): on the first bar where the Bollinger Bands move back outside the Keltner Channels after >= 1 compression bar:
    - Go long if the 12-period momentum histogram is `> 0` (or `< 0` and ascending, p. 225).
    - Go short if the 12-period momentum histogram is `< 0` (or `> 0` and descending).
- entry price / time rule: market order immediately upon the release bar closing outside the Keltner Channels (Ch 24 p. 420 confirms waiting for the 5-minute bar to close with the release dot).
- stop rule:
  - Default intraday money-management hard stop (`<= 5-minute` charts, p. 225): `2.00 ES points` (`20 YM`, `4.00 NQ`, `1.50 TF`, `$0.50` stocks).
  - If a key price support/resistance level (e.g., daily pivot) sits just beyond the default stop, widen stop just past that level (e.g., `2.50 ES` instead of `2.00 ES`), or use `2 × 14-period ATR` if unsure.
  - Base rule: do NOT trail stops (p. 226).
  - Re-compression abort (p. 229): if the very next bar goes back inside the Keltner Channels (dot reverts to black/red), exit immediately at market and wait for a clean re-fire.
- target / exit rule:
  - Base rule (pp. 226–229): open target; hold while momentum histogram continues making higher highs (longs) or lower lows (shorts); exit at market on the first weakening histogram bar (first lower high for longs; first higher low for shorts).
  - Two-bar momentum confirmation variant (Ch 10 p. 217; Ch 24 p. 420): wait for two consecutive weakening histogram bars before exiting.
  - TTM Trend scale-out variant (Ch 13 pp. 258–260; Ch 26 pp. 444–446): take off 50% at momentum loss (or at `+2.00 ES` / 8 ticks on the 377-tick chart with a `2.50 ES` initial stop, p. 445), move stop to breakeven, and hold the remaining 50% until two consecutive opposing **TTM Trend** bars form (TTM Trend paints a bar bullish if the average price of the prior 6 bars lies in the upper half of the 6-bar range, and bearish if in the lower half, p. 258).
- time exit: if momentum remains strong into the close, exit at market at 16:10 NY (p. 231).
- variants the author gives:
  - Ch 24 personal business plan variant (p. 403, YM 5-min): scale out 50% at `+10 YM` (choppy) or `+20 YM` (volatile per ES 5-min volume), move stop to breakeven, and exit remaining 50% on stop, adverse `±800 $TICK`, favorable `±1,000 $TICK`, or Squeeze momentum loss (**needs data we lack** for `$TICK`).
  - Ch 24 beginner plan variant (p. 420, YM 5-min): require `>= 2` red dots, scale out 50% at `+10 YM`, move stop to `breakeven - 10 YM`, hold second half until 2 consecutive weakening histogram bars.
  - TTM Wave A/B/C filter (Ch 12, pp. 250–253): take longs only when Wave C `> 0` (shorts only when Wave C `< 0`); highest-conviction "Porsche setup" when Waves A, B, and C are all on the trade side of zero; if taking a counter-Wave-C Squeeze, exit at `1.0 × ATR` (p. 253).
- author's stated results (label as claims; numbers, sample size, years): claims an average Squeeze signal lasts about 6 bars on any timeframe (p. 222); claims a 2-minute YM chart fires 3–5 signals/day moving 10–20 YM points, and a 15-minute chart moves 30–50 YM points (p. 224). No win rate, sample size, or backtest years given.
- inferred numbers:
  - `[inferred]` Keltner Channel center line is the 20-period SMA/EMA and offset is `1.5 × 20-period ATR` (TradeStation default Keltner Channel calculation; note Carter mistakenly writes "standard deviation" in a prose description of Keltner Channels on p. 224 while specifying TradeStation's default `20, 1.5` Keltner Channel study, which uses Average True Range — confirmed in Ch 10 p. 213).
  - `[inferred]` Exact Momentum Index Oscillator formula: TradeStation's standard 12-period Momentum (`Close - Close[12]`) vs. later TTM Squeeze linear-regression smoothed momentum histogram (not distinguished mathematically in the text).
- ambiguities:
  - Exact momentum histogram exit: Ch 11 examples exit on the first lower high / higher low (1 bar), whereas Ch 10 (p. 217) and Ch 24 (p. 420) specify 2 consecutive weakening bars.
  - Exact Keltner Channel moving-average type (SMA vs. EMA) and ATR period (20 vs. 14) on TradeStation defaults vs. later TTM Squeeze builds.
  - Proprietary TTM Wave A/B/C math is not published ("my best guess" is 6, 15, and 30 bars, p. 251).

---

### CARTER-14
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 11, pp. 224–226, 233–235, 241–246; Chapter 10, p. 217; Chapter 12, pp. 254–256; Chapter 26, pp. 447–448
- name: The Squeeze (TTM Squeeze) — Daily / Weekly Swing Setup
- market & period the author used: ES, YM, Dow Cash Index, SPY/DIA options, US bonds, GC, SI, DXY, soybeans, stocks (RAX, POT, AMZN, GS); examples from 1929, 1987, 2001, 2003–2004, 2008–2011
- timeframe: multi-day (daily or weekly bars)
- session window (New York time): evaluated on daily (or weekly) bar close; entry at market near next session open (e.g., within 15 minutes of 09:30 NY open, p. 234) or at close of signal day
- inputs needed: Daily bars SPY; ES futures 1-minute, full 24-hour session (aggregated to daily/weekly bars)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Daily (or weekly) chart with Bollinger Bands (`20, 2.0`), Keltner Channels (`20, 1.5`), and `12-period` Momentum Index Oscillator on close.
  2. At least 1 bar of compression (`BB` inside `KC`, black/red dot) followed by the first release bar (`BB` back outside `KC`, gray/blue dot).
- trigger and direction:
  - Long when release bar appears with 12-period momentum histogram `> 0` (or `< 0` and ascending).
  - Short when release bar appears with 12-period momentum histogram `< 0` (or `> 0` and descending).
- entry price / time rule: market order near the open of the session following the signal bar (pp. 234–235), or limit orders at intraday support on a 5-minute chart to build a full position that day (Ch 26, p. 447).
- stop rule:
  - Default daily swing hard stop (p. 226): `15.00 ES points` (`150 YM`, `25 NQ`, `8 TF`, `$2.50` stocks), or `2 × 14-period daily ATR` (recommended when daily ATR expands/contracts, p. 225).
  - No trailing stop on base setup (except ATR scale-out variant below).
- target / exit rule:
  - Base rule (pp. 226, 234–235): exit at market (near open or close) when momentum histogram weakens (first lower high / higher low, or 2 consecutive weakening bars per Ch 10 p. 217).
  - ATR scaling variant (Ch 10, p. 217): exit 25% at `+1 × ATR`, exit 25% at `+2 × ATR` and move stop to entry (breakeven), exit 25% at `+3 × ATR`, hold final 25% until momentum rolls over (if momentum weakens before `+1 × ATR`, exit entire position immediately).
- time exit: none (hold until stop or momentum exit; typical swing lasts ~6 bars, or 1–3 weeks on daily charts, pp. 217, 222).
- variants the author gives:
  - Early scale-in using TTM Waves (Ch 12, pp. 254–256): on daily/weekly charts, once the first black dot appears, if Waves B and C are above zero and Waves A, B, C are trending higher (Wave A may be `< 0` if trending up), scale in gradually (e.g., 1/5 per bar over 5 bars) before the Squeeze fires (proprietary TTM Wave math not given).
  - SPY/stock option vehicle (pp. 217, 238, 447): buy slightly ITM `delta >= 0.70` calls/puts with at least 2–6 weeks to expiration (if `< 1 week` to expiry, use next month).
  - 52-week-high breakout Squeeze targets (Ch 26, pp. 447–448): when a daily Squeeze fires near a 52-week high, scale out at `1.272` Fibonacci extension (move stop to breakeven) and hold remainder for `1.618` Fibonacci extension or TTM Trend color flip.
- author's stated results (label as claims; numbers, sample size, years): claims daily chart fires 6–7 Squeeze signals per year (p. 224); claims ~90% probability of firing in the direction of Waves A/B/C when all three trend in the same direction with B & C past zero (p. 254); claims stocks exceeding a 52-week high have an 85% probability of reaching the 1.272 Fibonacci extension and 65% probability of reaching 1.618 (p. 448). No sample sizes or test periods given.
- inferred numbers: same indicator formula notes as `CARTER-13`.
- ambiguities:
  - Entry timing varies across examples: next-day open (p. 234), 15 minutes after next-day open (p. 234), or intraday limit scaling on signal day (p. 447).
  - Unclear whether daily Squeeze uses 24-hour ES bars or RTH-only daily bars (Rule 1 p. 225 says 24-hour chart; Ch 14 p. 263 uses regular session for daily charts).

---

### CARTER-15
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 14, pp. 261–273
- name: Scalper Alerts (Three Consecutive Closes Reversal)
- market & period the author used: ES, YM, CL, KLAC, major forex pairs (EURUSD, GBPUSD, AUDUSD, USDCHF, USDJPY, USDCAD, EURJPY, EURGBP); examples from June–October 2004 and April–August 2005
- timeframe: intraday (233-tick, 987-tick, 5-min, 15-min) and multi-day (60-min, daily)
- session window (New York time): intraday charts (`<= 15-min` or tick charts) use 24-hour data for indicator calculation, traded during RTH and exited flat by 16:10 NY; `>= 60-min` charts hold overnight; daily charts use regular session hours (p. 263)
- inputs needed: ES futures 1-minute, full 24-hour session (for 5-, 15-, 60-min, and daily ES); Daily bars SPY; **needs data we lack** for the tick-chart variants (233-tick and 987-tick ES bars, 144-tick YM bars, 377-tick commodity/stock bars require individual trade-count tick data)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Chart setup: 24-hour data for intraday bars (`5-min`, `15-min`, `60-min`, or tick bars); regular session for daily bars.
  2. Core close-sequence rule (pp. 261, 263): three consecutive bar closes strictly higher (`C[t] > C[t-1] > C[t-2] > C[t-3]`) signal an upward reversal; three consecutive bar closes strictly lower (`C[t] < C[t-1] < C[t-2] < C[t-3]`) signal a downward reversal.
  3. Consolidation filter (p. 262): ignore a 3-bar sequence of lower closes if price does not break below the prior long signal bar's low (and ignore 3 higher closes not breaking above the prior short signal bar's high). Carter also describes the painted-bar indicator rule on p. 262: for a long signal, identify the first bar with a higher low than the previous bar (trigger bar); once a subsequent bar closes above that trigger bar's high, the prior low bar is painted as the swing low signal.
  4. Only reversing signals fire (repeated 3-bar sequences in the same direction while already in a signal are ignored, p. 264).
- trigger and direction:
  - Long at market at the close of the 3rd bar in a 3-consecutive-higher-close reversal sequence.
  - Short at market at the close of the 3rd bar in a 3-consecutive-lower-close reversal sequence.
- entry price / time rule: market order at the close of bar 3 (the confirming bar that paints bar 1).
- stop rule:
  - Intraday charts (`<= 15-min` / tick charts): NO hard stop loss; the opposing reversal signal acts as the stop-and-reverse exit (p. 263).
  - Daily charts: hard stop placed at the low of bar 1 (the painted bar — first of the 3-bar sequence) for longs, or high of bar 1 for shorts (p. 263, 265–266).
- target / exit rule: stay in the trade until an opposing reversal signal fires, then exit at market (and simultaneously reverse position if intraday and market is still open).
- time exit:
  - Timeframes `<= 15 minutes` (and tick charts): if open at session end, exit at market at 16:10 NY (p. 263–264).
  - Timeframes `>= 60 minutes`: hold overnight until the next opposing signal.
- variants the author gives:
  - Combine with Pivot Plays (p. 273): wait for a 233-tick ES Scalper Alert at a daily pivot level for entry confirmation, or use an opposing Scalper Alert to exit a pivot trade (**needs data we lack** for 233-tick).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or backtest results given; 18 individual 2004–2005 chart examples across ES, YM, CL, KLAC, and forex shown.
- inferred numbers: none.
- ambiguities:
  - Two slightly different trigger definitions appear in the chapter: Rule 2 (p. 263) states simply "three consecutive higher/lower closes," while p. 262 describes a swing-pivot paintbar (first bar with higher low + subsequent bar closing above that bar's high) that "in most cases happens with three higher closes" but handles non-clean consolidations.
  - For 60-minute overnight trades, Carter does not state whether a hard stop at bar 1's extreme is used (as on daily) or no hard stop (as on `<= 15-min`).

---

### CARTER-16
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 15, pp. 274–279
- name: Brick Plays (Three-Brick Intraday Reversal)
- market & period the author used: YM (mini-sized Dow futures; Carter notes exiting at the 16:15 NY ES close); examples from October 2004 and February–March 2005
- timeframe: intraday (2-min, 3-min, 5-min; primarily `<= 5-min`) and daily swing
- session window (New York time): RTH intraday on 24-hour chart; exit flat by 16:15 NY (ES close, p. 278)
- inputs needed: ES futures 1-minute, full 24-hour session (note: Carter demonstrates exclusively on YM, though he uses ES close as the liquidity cutoff)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Use a 24-hour intraday chart (`<= 5-minute`, e.g., 2-, 3-, or 5-minute) overlaid with bricks (a three-line-break-style overlay where 3 consecutive higher closes form an "up" brick and 3 consecutive lower closes form a "down" brick, p. 274).
  2. While down bricks are forming (downtrend), count backward 3 bricks and mark a horizontal line across the top of the 3rd brick back; trail this horizontal line downward each time a new down brick forms. (Reversed for shorts: during up bricks, mark the bottom of the 3rd up brick back and trail upward.)
- trigger and direction:
  - Long when price breaks above the horizontal line across the top of the 3rd down brick back.
  - Short when price breaks below the horizontal line across the bottom of the 3rd up brick back.
- entry price / time rule: resting buy stop / sell stop order at the 3rd-brick-back horizontal line (or market order upon breakout, p. 274–277).
- stop rule: three management methods given (pp. 275–276):
  - **Carter's method**: fixed `20 YM points` stop (`~2.00 ES` `[inferred]`), no trailing stop.
  - **Senters's method**: fixed `10 YM points` stop (`~1.00 ES` `[inferred]`); at `+10 YM` move stop to `breakeven - 3 YM`; at `+20 YM` move stop to `breakeven + 3 YM`.
  - **Pure reversal method**: `20 YM points` initial stop, hold full position until opposite 3-brick reversal.
- target / exit rule:
  - **Carter's method**: exit 50% at `+15 YM points` (`~1.50 ES` `[inferred]`); hold remaining 50% until an opposing brick reversal signal forms.
  - **Senters's method**: exit 50% at `+10 YM`, exit 25% at `+20 YM`, hold final 25% until an opposing brick reversal signal.
  - **Pure reversal method**: after an opposing brick forms, trail a stop 3 bricks back in the trend bricks (p. 277).
- time exit: if no reversal signal occurs before the end of the day, exit at market at 16:15 NY (ES futures close, p. 278).
- variants the author gives: daily chart swing version holding across weeks until an opposing brick reversal (p. 279).
- author's stated results (label as claims; numbers, sample size, years): no aggregate statistics given; eight 2004–2005 YM examples shown.
- inferred numbers:
  - `[inferred]` ES point equivalents scaled 1/10 from YM (`2.00 ES` stop / `1.50 ES` T1 for Carter; `1.00 ES` stop / `1.00 ES` T1 / `2.00 ES` T2 / `±0.30` rounded to `±0.25 ES` BE offset for Senters), matching Carter's 10:1 YM:ES ratio across Chapters 7, 8, 9, 11, and 17.
- ambiguities:
  - Exact mathematical construction of a "brick" (e.g., standard Japanese Three-Line Break chart vs. a custom TradeStation overlay requiring 3 consecutive closes in the same direction) is only described informally in prose (three consecutive higher closes forming an up brick, p. 274) and not given as a formula.
  - Rule 2 (p. 275) instructs counting back to the third brick once the bricks shift color to mark a direction change, whereas the worked example on p. 276 trails the horizontal line across the 3rd down brick back *before* the brick changes color so price breaking that line triggers the entry.

---

### CARTER-17
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 16, pp. 280–287
- name: The Ping-Pong Play (200 / 500 SMA Dynamic Channel)
- market & period the author used: KLAC (primarily) and volatile high-volume day-trading stocks (GOOG, PCLN, AAPL, AMZN) and single-stock futures; NOT presented on ES/SPY; examples from May–October 2004
- timeframe: intraday
- session window (New York time): RTH intraday on a 24-hour 2-minute chart (pre- and postmarket data included for SMA calculation, p. 281; no explicit cutoff time stated)
- inputs needed: RTH minute bars SPY (note: Carter uses 24-hour pre/postmarket 2-minute stock bars for SMA calculation — **needs data we lack** for pre/postmarket SPY equity bars, though ES 24-hour 1-minute bars have full 24h coverage if adapted to ES)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Set up a 2-minute candlestick/bar chart with 24-hour data enabled.
  2. Plot a `200-period SMA` and a `500-period SMA` (representing the 2-minute 200 SMA and the 5-minute 200 SMA on one chart).
  3. Momentum setup: price was trading strictly outside both SMAs (below both for long; above both for short), then crosses into the channel between the two SMAs.
  4. Fade setup: price is trading inside the channel between the two SMAs and tests/bounces off one boundary SMA.
- trigger and direction:
  - Momentum long: first 2-minute bar closes inside the channel from below (short: first 2-minute bar closes inside the channel from above).
  - Fade long: price tests the bottom boundary SMA of the channel and a 2-minute bar closes back above it inside the channel (short: tests top boundary SMA and a 2-minute bar closes back below it inside the channel).
- entry price / time rule: market order immediately after the qualifying 2-minute bar closes (limit order if trading single-stock futures).
- stop rule:
  - Fixed initial stop of `$0.50` per `$50` of share price (`1.0%` of price; e.g., `$0.50` on ~$40–$50 KLAC, `$2.00` on `$200` AMZN, p. 281).
  - Trailing rule: ONLY if the two SMAs are more than `$0.50` (1× initial stop) apart AND the trade reaches `+1× initial stop` (`+$0.50` on KLAC) in profit, move the stop to the current level of the entry SMA. If the SMAs are narrower than `$0.50`, leave the initial stop static and do not trail.
- target / exit rule: exit at the market (or dynamically updated limit) as soon as price touches the opposite moving average (`500-period SMA` if entered off `200-period SMA`, or `200-period SMA` if entered off `500-period SMA`).
- time exit: not given (intraday scalp; close by 16:00 NY `[inferred]`).
- variants the author gives: executable via single-stock futures using limit orders (p. 282).
- author's stated results (label as claims; numbers, sample size, years): no aggregate statistics given; 12 KLAC examples from May–October 2004 shown.
- inferred numbers:
  - `[inferred]` EOD exit by 16:00 NY if neither stop nor opposite SMA is touched.
- ambiguities:
  - Author never applies this setup to ES or SPY; stop scaling (`$0.50` per `$50` = 1%) is calibrated for high-beta single stocks (`KLAC`), not index volatility.
  - Fade trigger ("close on a bounce off the channel") does not define whether price must touch the SMA exact tick or merely come within a tolerance.

---

### CARTER-18
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 17, pp. 288–296
- name: The 3:52 Play
- market & period the author used: ES and YM; examples from July–October 2004
- timeframe: intraday
- session window (New York time): observation 15:30–15:52 NY; entry at 15:52 NY; exit at 16:13 NY (21-minute hold)
- inputs needed: ES futures 1-minute, full 24-hour session (cannot be executed on RTH-only SPY because exit occurs at 16:13 NY during the 16:00–16:15 NY futures post-cash-close window)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Use a 1-minute bar chart of ES (or YM) with no indicators.
  2. Mark the futures price at 15:30 NY.
  3. At 15:52 NY, ES must be trading at least `1.00 point` away from its 15:30 NY price (`>= 10 points` on YM); if `< 1.00 ES` (`< 10 YM`), skip the day.
  4. Predominant move clarity (p. 292): there must be a clear initial directional move starting off 15:30 NY (if the market is dead quiet with no 15:30 reaction, skip; if price drops off 15:30 and then stabilizes/drifts up slightly around 3:40 while still `>= 1.00 ES` below 15:30, fade the predominant 15:30 downward move, not the minor 3:40 bounce).
- trigger and direction:
  - Fade the 15:30–15:52 move: if ES rallied `>= 1.00 point` above its 15:30 NY price by 15:52 NY, go short; if ES sold off `>= 1.00 point` below its 15:30 NY price by 15:52 NY, go long.
- entry price / time rule: market order at the open of the 15:52 NY 1-minute bar (immediately after the 15:51 bar closes).
- stop rule: fixed hard stop of `2.00 ES points` (`20 YM points`) from entry; do NOT trail stops.
- target / exit rule: no fixed profit target; hold to the 16:13 NY time exit unless stopped out.
- time exit: market order at the open of the 16:13 NY 1-minute bar (providing a 2-minute safety buffer before the 16:15 NY ES close).
- variants the author gives: Carter notes in the 2nd edition update (p. 296) that he later added market-internals tweaks and calls it the "end-of-day play," but does not publish those tweaks in the book (refers to external videos).
- author's stated results (label as claims; numbers, sample size, years): claims a clear setup occurs roughly 4 days out of 5 (p. 292) and that the 2-point ES / 20-point YM stop is rarely hit, leaving losses typically small (pp. 290, 293); 13 individual 2004 examples shown (12 winners, 1 small `-0.50 ES` loss). No formal backtest stats given.
- inferred numbers: none.
- ambiguities:
  - Exact reference price at 15:30 NY: 15:30 bar open vs. 15:30 bar close (text says "where the futures are trading at 3:30 p.m.").
  - On days where price drops sharply at 15:30 and rebounds partially by 15:52 (Figure 17.7, p. 292; Figure 17.11, p. 294), the rule `Price_1552 - Price_1530` naturally captures net direction if still `>= 1.00 ES` away, though Carter's phrase "predominant move off 3:30" could diverge if price fully retraced past its 15:30 level before 15:52.

---

### CARTER-19
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 18, pp. 297–310
- name: Box Plays (Four-Test Horizontal Consolidation Breakout)
- market & period the author used: Currency futures (EC) and cash forex (EURUSD, AUDUSD, EURGBP, USDCHF, EURJPY, GBPJPY); examples from 2004–2005. **Author explicitly warns (p. 309) against trading breakouts like Box Plays on ES because ES tends to generate false breakouts and breakdowns.**
- timeframe: intraday (1-, 2-, 3-, 5-, 15-min) and multi-day / overnight (60-, 120-, 240-min, daily)
- session window (New York time): 24-hour session (especially across Tokyo, London, Australia, and New York 08:00 local openings)
- inputs needed: ES futures 1-minute, full 24-hour session (if adapted to ES despite author's warning; author's actual market is currencies — **needs data we lack** for FX pairs)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Identify a clear horizontal trading range ("box") on any bar chart timeframe with at least two distinct tests of the upper boundary (high) and at least two distinct tests of the lower boundary (low).
  2. Tests must alternate/offset across the range (e.g., three touches of the highs with only one touch of the lows does NOT qualify until a second test of the lows occurs, p. 307). Minor isolated "wayward ticks" protruding a few ticks beyond the main boundary may be excluded or included without altering the setup (pp. 300–301, 304).
  3. Confirmation of the 4th test: after the 4th boundary test holds, price must retrace back into the interior of the box by at least `25%` of the box's height (`0.25 × (Box_High - Box_Low)`) before orders are placed (p. 299).
- trigger and direction: once the 25% interior retracement completes, place OCO bracket breakout orders simultaneously:
  - Buy stop `1 tick` above `Box_High` (long on upward breakout).
  - Sell stop `1 tick` below `Box_Low` (short on downward breakdown).
- entry price / time rule: stop order fill at `Box_High + 1 tick` (long) or `Box_Low - 1 tick` (short).
- stop rule: leave the unfilled opposite entry stop in place as the hard stop loss (`Box_Low - 1 tick` for longs; `Box_High + 1 tick` for shorts), giving slightly over 1:1 risk/reward; do NOT trail stops (p. 299).
- target / exit rule: limit order at `Entry + Box_Width` (longs) or `Entry - Box_Width` (shorts), where `Box_Width = Box_High - Box_Low` (p. 300). Cancel remaining stop order once target fills (OCO).
- time exit: none (hold until stop or target is hit; example on p. 305 waits 44 hours for entry and 34 hours for exit).
- variants the author gives:
  - Multi-lot scale-out in thirds on the way to the box-width target, keeping 1/3 to 1/2 for the full target (p. 308).
  - Combining a 60-minute Box Play with a 60-minute Squeeze overnight on currencies with open targets (pp. 309–310).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or backtest results given; 13 currency examples from 2004–2005 shown.
- inferred numbers: none.
- ambiguities:
  - No algorithmic definition for minimum bar separation between tests, tolerance band around `Box_High`/`Box_Low`, or what constitutes a "wayward tick" to ignore.

---

### CARTER-20
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 19, pp. 311–320; Chapter 23, p. 392
- name: HOLP (High of the Low Period) and LOHP (Low of the High Period)
- market & period the author used: ES, YM, NQ, US 30-year bonds, forex (EURUSD, EURGBP, GBPUSD), individual stocks (GOOG, TZOO, EXM) and stock options; examples from 2003–2005 (ES daily examples from September–October 2004, pp. 313–314)
- timeframe: multi-day (daily, weekly, 60-min primary) and intraday (author explicitly states valid on all timeframes including smaller intraday charts, p. 312)
- session window (New York time): evaluated at each bar close (for daily ES examples, Carter executes right after the 16:00 NY regular cash session close, p. 314)
- inputs needed: ES futures 1-minute, full 24-hour session (for intraday or daily ES bars); Daily bars SPY; RTH minute bars SPY
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market is trending and makes a new `20-period` high (for LOHP short) or a new `20-period` low (for HOLP long); Carter notes `17- or 18-period` extremes are also acceptable (pp. 312–313).
  2. Identify the extreme bar:
     - **High bar** (for LOHP short): the bar containing the highest print of the entire move up; record its bar low (`LOHP`). If a later bar makes a higher high, update the high bar to that new bar.
     - **Low bar** (for HOLP long): the bar containing the lowest print of the entire move down; record its bar high (`HOLP`). If a later bar makes a lower low, update the low bar to that new bar.
- trigger and direction:
  - **LOHP Short**: a subsequent bar CLOSES strictly below the low of the high bar (`Close < Low_of_High_Bar`).
  - **HOLP Long**: a subsequent bar CLOSES strictly above the high of the low bar (`Close > High_of_Low_Bar`).
  - (Wait for bar close rather than entering intrabar to avoid reversals that close back inside, p. 313.)
- entry price / time rule: market order at the close of the confirming bar (right after 16:00 NY on daily ES examples, p. 314).
- stop rule:
  - **Initial stop** (periods 1–2 of trade): the high of the high bar (for LOHP shorts) or the low of the low bar (for HOLP longs).
  - **Two-bar trailing closing stop** (starting on period 3 — after 2 periods in the trade, p. 312, 314): exit at the close of any bar that closes above the highest high of the prior two bars (for shorts) or below the lowest low of the prior two bars (for longs). (Note: p. 314 example 2 writes "closes below the low of the previous two bars"; p. 314 example 3 writes "closes below the close of the two-bar trailing stop" — see ambiguities.)
  - **Rule 5 static-hold exception** (pp. 312, 319–320): if price breaches the 2-bar trailing stop intrabar but rallies/reverses to close safely inside it — such that advancing the 2-bar stop to the next bar would place the stop beyond current price and immediately trigger an exit — hold the closing stop frozen at that prior 2-bar level until either a bar closes through it OR price makes a new trend extreme (new trend high for longs / new trend low for shorts), at which point resume normal 2-bar trailing.
- target / exit rule: no fixed profit target; exit exclusively via the initial stop or the 2-bar trailing closing stop.
- time exit: none on swing timeframes; not specified for intraday timeframes.
- variants the author gives: intrabar entry on break of HOLP/LOHP is mentioned as possible but discouraged by Carter (p. 313); intrabar exit on the 2-bar stop is likewise discouraged in favor of closing-basis stops (p. 317).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or backtest results given; 13 examples from 2003–2005 shown (including 2 ES daily trades).
- inferred numbers: none.
- ambiguities:
  - Lookback period is "ideally 20 periods" with 17–18 periods also accepted (exact minimum lookback not fixed).
  - Two-bar trailing stop definition varies in one phrase: p. 314 ES example explicitly says "closes below the low of the previous two bars" (standard 2-bar extreme), whereas the YM example on the same page says "closes below the close of the two-bar trailing stop" (likely a typo for "level").
  - Whether the initial stop (extreme of the high/low bar) is triggered intrabar or only on a bar close is not explicitly stated, though the trailing stop is explicitly closing-basis.

---

### CARTER-21
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 20, pp. 338–339 (contributed by Hubert Senters)
- name: Delta Divergence (Aggressive Bid/Ask Volume Reversal)
- market & period the author used: any market with trade volume (stocks, ES, futures — everything except spot forex); examples from 2011
- timeframe: intraday
- session window (New York time): RTH intraday (exact hours not given)
- inputs needed: **needs data we lack**: real-time trade-level volume traded at/above ask minus volume traded at/below bid (bid/ask volume delta histogram)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute per-bar volume delta: `(volume traded at or above ask) - (volume traded at or below bid)`, plotted as a histogram.
  2. For long: price makes a current low or new tick low while the delta histogram spikes sharply positive (aggressive buyers absorbing at lows).
  3. For short: price makes a current high or new tick high while the delta histogram spikes sharply negative (aggressive sellers absorbing at highs).
- trigger and direction: buy at/near the low on bullish delta divergence; short at/near the high on bearish delta divergence.
- entry price / time rule: not given.
- stop rule: not given.
- target / exit rule: not given (described as starting as a scalp that can turn into a turning-point swing).
- time exit: not given.
- variants the author gives: none.
- author's stated results (label as claims; numbers, sample size, years): not given.
- inferred numbers: none.
- ambiguities:
  - No numeric threshold for what qualifies as a delta "spike," no bar timeframe specified, and no stop, target, or exit rules provided.

---

### CARTER-22
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 20, pp. 339–341 (contributed by Hubert Senters)
- name: Darvas Box Breakout
- market & period the author used: general / stocks & futures (chart ticker not labeled in text; 2011 era)
- timeframe: intraday or daily (not restricted in text)
- session window (New York time): not given
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; Daily bars SPY
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Identify a completed Darvas Box with a defined top (`Box_High`) and bottom (`Box_Low`).
  2. Measure the height of the box: `Box_Height = Box_High - Box_Low`.
- trigger and direction:
  - Long on a price break above `Box_High`.
  - Short on a price break below `Box_Low`.
- entry price / time rule: on price break of the box boundary (exact order type — stop vs. bar close — not stated).
- stop rule: place stop at or below `Box_Low` (for longs) or at or above `Box_High` (for shorts).
- target / exit rule: fixed target equal to `Box_Height` projected from the breakout level (`Box_High + Box_Height` for longs; `Box_Low - Box_Height` for shorts).
- time exit: not given.
- variants the author gives: none.
- author's stated results (label as claims; numbers, sample size, years): not given.
- inferred numbers: none.
- ambiguities:
  - The chapter does not state the algorithmic bar-count rules for constructing a Darvas Box (typically 3 consecutive bars failing to exceed a new high/low in Nicolas Darvas's method, which is referenced only by book title).
  - Exact offset ("at or below/above") and whether breakouts require a bar close or intrabar touch are not specified.

---

### CARTER-23
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 21, pp. 342–349 (Live Trading Room, indicators introduced by Rob Hoffman)
- name: TTM Momentum & TTM Trigger "Crossover" Play (Single-Chart & Multi-Time-Frame)
- market & period the author used: ES, TF, YM (plus ETFs/stocks); examples from August–September 2011
- timeframe: intraday (5-minute primary, with 15-minute and 30-minute higher timeframes for MTFA; also 60-min, 987-tick, and daily/weekly swing)
- session window (New York time): 24-hour chart for ES/futures; RTH for SPY/ETFs (exact intraday session entry/exit cutoff hours not specified)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; **needs data we lack**: exact mathematical definitions of the proprietary `TTM Momentum` (slow and fast buy/sell bars) and `TTM Trigger` (histogram around zero centerline) indicators are NOT given anywhere in the book
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Use a 24-hour chart for ES/futures (RTH for SPY/ETFs), typically 5-minute.
  2. Single-chart short setup (longs reversed): the `TTM Momentum` slow sell momentum bar is active (firing sell signals) AND the `TTM Trigger` histogram crosses from positive (buy side) to negative (sell side) below the zero line.
  3. Multi-Time-Frame Analysis (MTFA) filter variant (pp. 346–349): on the next two higher timeframes monitored (e.g., 15-minute and 30-minute when trading 5-minute), both `TTM Trigger` histograms must already be on the trade side of zero (and rising for longs / falling for shorts); optional extra confirmation if the slow momentum bar is also active on those higher timeframes.
- trigger and direction:
  - Short when slow sell momentum bar is active and `TTM Trigger` closes below zero.
  - Long when slow buy momentum bar is active and `TTM Trigger` closes above zero.
- entry price / time rule: market order at the close of the bar where `TTM Trigger` closes across the zero line.
- stop rule: initial stop per Chapter 10/11 rules — default intraday stop (`2.00 ES` / `20 YM` / `1.50 TF` in normal volatility) OR `2 × 14-period ATR`; Carter emphasizes doubling the stop and halving position size when ATR is elevated 100–200% (p. 344).
- target / exit rule: exit at the close of the first bar closing back across the `13-period SMA` (close above `13-SMA` to cover shorts; close below `13-SMA` to exit longs), or use a trailing stop.
- time exit: not given.
- variants the author gives: daily/weekly swing version (entering on the open of the next daily bar, p. 355–356).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or backtest results given; six 2011 futures examples (including two ES 5-minute trades: `+8.50 ES` short on Sept 13, 2011, and `+14.50 ES` long on Sept 26, 2011).
- inferred numbers: none.
- ambiguities:
  - Because `TTM Momentum` and `TTM Trigger` are commercial closed-source indicators whose formulas are omitted from the book, the setup cannot be coded faithfully without obtaining those indicator definitions.
  - Exact trailing stop alternative is not defined.

---

### CARTER-24
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 21, pp. 349–356 (Live Trading Room, indicators introduced by Rob Hoffman)
- name: TTM Momentum & TTM Trigger "Trigger-Reversal" Play (Single-Chart & Multi-Time-Frame)
- market & period the author used: ES, TF, YM (intraday 5-min) and stocks PCLN, AAPL (daily/weekly); examples from 2010–2011
- timeframe: intraday (5-minute with 15- and 30-minute MTFA) and multi-day (daily with weekly MTFA)
- session window (New York time): 24-hour chart for ES/futures; RTH for SPY/ETFs (exact intraday session cutoff not specified)
- inputs needed: ES futures 1-minute, full 24-hour session; RTH minute bars SPY; Daily bars SPY; **needs data we lack**: proprietary `TTM Momentum` and `TTM Trigger` indicator formulas are not disclosed in the book
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Use a 24-hour chart for ES/futures (RTH for SPY/ETFs), typically 5-minute (or daily for swings).
  2. Single-chart short setup (longs reversed): the `TTM Momentum` slow sell momentum bar is active AND the `TTM Trigger` histogram reverses slope from rising to falling while still on the buy side of zero (for longs: slow buy momentum bar active AND `TTM Trigger` reverses from falling to rising while still on the sell side of zero).
  3. MTFA filter variant (pp. 351–355): on the next two higher timeframes (15-min and 30-min for 5-min trades; weekly for daily trades), both `TTM Trigger` histograms are either already on the trade side of zero OR reversing/moving bar-over-bar toward the zero line in the trade direction.
- trigger and direction:
  - Short when slow sell momentum bar is active and `TTM Trigger` closes lower than the previous bar (reversing from rising buy-side).
  - Long when slow buy momentum bar is active and `TTM Trigger` closes higher than the previous bar (reversing from falling sell-side).
- entry price / time rule:
  - Intraday charts: enter at the close of the qualifying trigger-reversal bar.
  - Daily charts: enter at the open of the next bar following the signal bar (pp. 355–356).
- stop rule: initial stop per Chapter 10/11 rules (`2 × 14-period ATR`, or volatility-adjusted intraday stops, p. 350, 352).
- target / exit rule: exit at the close of the first bar closing back across the `13-period SMA` (above `13-SMA` for shorts; below `13-SMA` for longs), or use a trailing stop.
- time exit: not given.
- variants the author gives: single-chart vs. MTFA (3-timeframe alignment); intraday 5-min vs. daily/weekly swing.
- author's stated results (label as claims; numbers, sample size, years): no aggregate statistics given; eight 2010–2011 examples shown (including ES 5-min short `+27.75 ES` on Aug 10, 2011, and ES 5-min long `+35.00 ES` on Aug 8, 2011).
- inferred numbers: none.
- ambiguities:
  - Same closed-source proprietary indicator limitation as `CARTER-23`.

---

### CARTER-25
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 22, pp. 358–378; Chapter 23, pp. 386–387
- name: Propulsion Plays (8/21 EMA Pullback)
- market & period the author used: primarily individual stocks, single-stock futures, and delta >= 0.70 stock options (EBAY, QCOM, KLAC, QLGC, CEPH, SBUX, GS, PSFT, TZOO, SNDK, CMG), AND explicitly adapted for stock index futures (ES, YM) on daily and 60-minute charts (p. 366; ES 60-minute worked example Ch 23 pp. 386–387; ES daily chart 2011 p. 376); examples from 2004–2005 and 2011
- timeframe: multi-day (daily) and intraday/overnight swing (60-minute ES/YM)
- session window (New York time): GTC / continuous session orders on 60-minute or daily ES; RTH daily for SPY/stocks (note: Ch 22 p. 378 shows mimicking daily 8/21 EMAs intraday on a 15-minute RTH chart using 208-EMA and 546-EMA)
- inputs needed: ES futures 1-minute, full 24-hour session (resampled to 60-min or daily bars); Daily bars SPY; RTH minute bars SPY
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Plot an `8-period EMA` and a `21-period EMA` on the daily chart (or 60-minute chart for stock index futures).
  2. Trend alignment: `8-EMA > 21-EMA` for longs; `8-EMA < 21-EMA` for shorts.
  3. Re-entry after stop-out rule (pp. 370–371): if stopped out while `8-EMA` remains on the same side of `21-EMA`, wait for a bar to close back on the trend side of the `8-EMA` (below `8-EMA` for shorts; above `8-EMA` for longs) before placing a new pullback entry order.
  4. Optional higher-timeframe filters: require `8-EMA > 21-EMA` on the weekly chart for daily longs (p. 366), or MACD/RSI alignment across monthly/daily/60-min charts (Ch 23 pp. 386–388), and skip the trade if the `200-period EMA` sits between the entry price and the profit target (Ch 23 p. 386).
- trigger and direction:
  - Long: pullback touching the `8-period EMA` while `8-EMA > 21-EMA`.
  - Short: rally touching the `8-period EMA` while `8-EMA < 21-EMA`.
- entry price / time rule: resting GTC limit order at the `8-period EMA` (or "just in front of" it, e.g., `$0.10–$0.15` above `8-EMA` on stocks, p. 378; in the ES 60-min example on p. 386, Carter bids right above the `8-EMA`). If price gaps past the limit order on the open, take the better opening fill and recalculate stop/target percentages from actual fill price (p. 375).
- stop rule:
  - **Stock index futures — 60-minute chart (ES/YM, p. 366 & Ch 23 p. 386)**: initial stop = `max(0.25% of index entry price, distance to 21-EMA)` (i.e., wider of `0.0025 × price` or `21-EMA`). Once position reaches `+0.25%` profit ("watermark"), move stop to the `21-period EMA` and update/trail at the `21-period EMA` at the close of each bar.
  - **Stock index futures — daily chart (ES/YM, p. 366)**: initial stop = `max(0.50% of index entry price, distance to 21-EMA)`. Once position reaches `+0.50%` profit (watermark), trail stop at the `21-period EMA` updated end-of-day.
  - **Individual stocks — daily chart (p. 366)**: initial stop = `max(4.0% of stock entry price, distance to 21-EMA)`. Once position reaches `+4.0%` profit (watermark), trail stop at the `21-period EMA` updated end-of-day.
- target / exit rule:
  - **Stock index futures — 60-minute chart**: firm GTC limit target at `0.50%` (`0.005 × entry price`, rounded to nearest tick/quarter-point).
  - **Stock index futures — daily chart**: firm GTC limit target at `1.00%` (`0.01 × entry price`).
  - **Individual stocks — daily chart**: firm GTC limit target at `8.0%` (`0.08 × entry price`).
  - After exiting at target, immediately place a fresh limit order to re-enter on the next pullback to the `8-EMA` as long as `8-EMA` stays on the trend side of `21-EMA`.
- time exit: none (GTC swing orders held until stop or target hits; typical duration several days to a few weeks on daily charts).
- variants the author gives:
  - Combining with TTM Squeeze + TTM Trend (pp. 376–377): exit 50% at the fixed percentage target, move stop to breakeven, and hold the remaining 50% until two consecutive opposing TTM Trend bars form (or trail the `21-EMA`).
  - Filtering counter-trend 8/21 EMA crosses using TTM Wave C (p. 376 — proprietary indicator formula not given).
  - Executing stock Propulsion Plays via ITM options with `<30%` time premium (`delta >= 0.70`, near month unless `< 2 weeks` to expiry) or single-stock futures (pp. 363–364, 368–369).
- author's stated results (label as claims; numbers, sample size, years): no aggregate win rate or sample statistics given; Carter states trial-and-error showed firm percentage targets outperformed pure trailing stops (p. 377).
- inferred numbers:
  - `[inferred]` For SPY ETF, apply the stock index futures percentage rules (`0.50%` target / `0.25%` stop on 60-min; `1.00%` target / `0.50%` stop on daily) rather than the single-stock `8%/4%` rules.
  - `[inferred]` On daily ES/YM Propulsion Plays, Carter explicitly states `0.50%` initial stop and `1.00%` target on p. 366, and explicitly states `0.25%` watermark for the 60-min ES example on p. 386; therefore the daily ES/YM watermark is inferred to be `0.50%` (matching the 1:1 stop-to-watermark ratio used in both the 4%/8% stock rule and the 0.25%/0.50% 60-min ES rule).
- ambiguities:
  - On the 60-minute ES chart, Carter does not state whether 24-hour bars or RTH-only bars are used for the 8/21 EMAs (most of his futures charts in Part 2 use 24-hour data).
  - Exact frequency for checking the watermark trigger (intrabar touch vs. bar close) and trailing 21-EMA stop (intrabar stop order updated at each bar close vs. closing-basis stop) — examples on pp. 372–373 update the stop order at each day's close and let it execute intrabar.

---

### CARTER-26
- source: John F. Carter, *Mastering the Trade*, 2nd ed. (McGraw-Hill, 2012) | page(s) or section: Chapter 25, p. 427 ("Thank You, Sir, May I Have Another?")
- name: Six-Point Unretraced ES Move Fade ("Uncle Point" Play)
- market & period the author used: ES (E-mini S&P 500 futures); period not given (2004–2005 era)
- timeframe: intraday
- session window (New York time): RTH intraday (exact hours not given)
- inputs needed: ES futures 1-minute, full 24-hour session
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. ES makes a directional move of `6.00 points` without any meaningful retracement (Carter's observed pain threshold / stop-run point for newer traders).
- trigger and direction: fade the 6.00-point move — go short after a `6.00-point` unretraced rally; go long after a `6.00-point` unretraced decline.
- entry price / time rule: market/limit entry once the `6.00-point` unretraced excursion is reached (exact order type not specified).
- stop rule: not given.
- target / exit rule: not given.
- time exit: not given.
- variants the author gives: none.
- author's stated results (label as claims; numbers, sample size, years): not given.
- inferred numbers:
  - `[inferred]` The 6.00 ES point threshold dates from 2004–2005 when ES traded near `~1100–1200` (`~0.50%–0.55%` of index price); a coder testing 2016–2025 may need to test both raw `6.00 ES` and percentage/ATR-scaled equivalents.
- ambiguities:
  - "Meaningful retracement" is not defined numerically (e.g., max counter-swing in points or % of the 6-point leg) and no lookback window is specified.
  - Stop loss, profit target, and time exit are completely omitted.

---

## Summary for Source 3 (John F. Carter, *Mastering the Trade*, 2nd ed. 2012)

- **Source accessed:** Yes (full 2nd edition text with 460 printed page anchors).
- **Number of setups extracted:** **26** (`CARTER-01` through `CARTER-26`).
- **Setups requiring data we lack (either completely or for key filters/indicators):**
  1. **Completely dependent on data we lack (cannot be tested directly on our SPY/ES/VIX dataset):**
     - `CARTER-06` — Extreme `$TICK` Fade (requires intraday NYSE `$TICK`)
     - `CARTER-07` — "Go With" `$TICK` Zero-Line Pullback (requires 1-min NYSE `$TICK` and ES 5-min volume)
     - `CARTER-08` — Daily Closing `$TRIN` Extreme Next-Day Reversal (requires daily closing NYSE `$TRIN`)
     - `CARTER-09` — `$TIKI` Program Opposing-Signal Fade (requires intraday Dow 30 `$TIKI`)
     - `CARTER-10` — Intraday Internals Filter, `$VOLSPD` Late-Day Signal & `$TICK ±800/±1,000` Exit Overlay (requires `$TICK`, `$TRIN`, `$TRINQ`, `$PCVA`, `$VOLSPD`, sector ETFs, 5-min `AUDJPY`, pit audio)
     - `CARTER-21` — Delta Divergence (requires trade-level bid/ask volume delta)
     - `CARTER-23` — TTM Momentum & TTM Trigger Crossover Play (proprietary indicator formulas omitted from book)
     - `CARTER-24` — TTM Momentum & TTM Trigger "Trigger-Reversal" Play (proprietary indicator formulas omitted from book)
  2. **Testable in core form on our SPY/ES/VIX data, but with optional filters/variants needing data we lack:**
     - `CARTER-01` — Opening Gap Fade (core raw-gap + VIX/calendar rules testable; premarket bellwether cash-stock volume filter at 09:20 NY needs data we lack)
     - `CARTER-03` & `CARTER-04` — Pivot Points Trending & Choppy Plays (pivot math & price rules testable; ES 5-min contract volume `> / < 25,000` needs ES volume if absent from ES OHLC dataset; bonus `$TICK ±1,000` pivot confluence & 233-tick Scalper confirmation need data we lack)
     - `CARTER-11` — Daily `$VIX` Upper Bollinger Band Reversal (daily version fully testable on `VIX daily close` + `Daily bars SPY`; 5-min intraday `$VIX` variant needs data we lack)
     - `CARTER-13` & `CARTER-14` — The Squeeze Intraday & Swing (core BB/KC/12-period momentum setup testable; optional `$TICK`/`$TRIN` filter, 377-tick chart, and proprietary TTM Wave A/B/C filter need data we lack)
     - `CARTER-15` — Scalper Alerts (5-, 15-, 60-min, and daily ES versions testable; 233-tick / 987-tick trade-count bar variants need data we lack)
     - `CARTER-17` — Ping-Pong Play (200/500 SMA rules codeable on 24h ES if adapted; original pre/postmarket stock 2-min bars on KLAC/high-beta stocks need data we lack)
     - `CARTER-19` — Box Plays (price rules codeable, though author's primary market is FX pairs — needs FX data — and author explicitly warns against ES)

---

## Source 4: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019)

**Edition & Pagination Note:** Accessed via full EPUB text extraction (all 58 TOC entries / 46 numbered chapters plus front/back matter and Glossary audited). This EPUB contains **0 printed page anchors**; every rule cites `EPUB (no printed page numbers)` along with the exact chapter number, chapter title, and EPUB spine/file identifier.

**Nature of Source:** *Trading Sardines* is primarily a trading memoir combined with high-level trading methodology and research stories. Only concrete setups, patterns, or modeling templates explicitly described by Raschke in *Trading Sardines*—and **not** already published in *Street Smarts* (Connors & Raschke, 1995)—are extracted below. Wherever Raschke omits a numeric parameter, filter, or exit rule, it is explicitly recorded as `not given` (never fabricated).

### Excluded *Street Smarts* (1995) Duplicates & Non-Setup Items

1. **Excluded *Street Smarts* (1995) Duplicates Mentioned in *Trading Sardines*:**
   - **2-Period Rate of Change (2-Period ROC) & 2-Period ROC Antis** (Ch. 14, 15, 20, 22) — already in *Street Smarts* (Ch. 6 & Ch. 7).
   - **Momentum Pinball** (named as pinballs in Ch. 15 with no rules restated) — already in *Street Smarts* (Ch. 5).
   - **Anti** (name-checked in Ch. 15) — already in *Street Smarts* (Ch. 7).
   - **Trend Days & Volatility Breakouts / Range Expansion** (Ch. 13 Bob Buran reference, Ch. 15, Ch. 20) — already covered in *Street Smarts* (Ch. 21–22), and *Trading Sardines* adds no new numeric breakout formula.
   - **Fade the News / Morning Economic News Reversals** (Ch. 8, early-1980s bond news fades) — already covered in *Street Smarts* (Ch. 14–15).
   - **5-Day and 10-Day TRIN Moving Averages** (Ch. 13, Arch Crawford / Gerry reference; no numeric entry or exit thresholds provided) — TRIN / Smart Money Indicators are already covered in *Street Smarts* (Ch. 19–20).
   - Other *Street Smarts* setups not repeated in *Trading Sardines* (Holy Grail, Turtle Soup, Turtle Soup Plus One, 80-20s, ADX Gapper, Whiplash, Wolfe Waves, Three-Day Unfilled Gap Reversal, ID/NR4, Historical Volatility Meets Toby Crabel, Spike & Ledge / Splash) do not appear as setups here.

2. **Non-Setup Mentions, Undescribed Names & Out-of-Scope Markets Not Fabricated into Setups:**
   - **Undescribed pattern names / one-line mentions:** Five fingers and the black trade (Ch. 15, named in a list with zero rules); Victoria's short skirt trade (late-swing small bull flag scalps) and bee's butt trade (tight coil breakout, Ch. 27, jokes without rules); Robert's three pushes up or down fade on 5-minute SP charts (Ch. 13, single-sentence mention with zero push definition, trigger, stop, or exit); Art Merrill's pre-U.S.-holiday higher-close tendency (Ch. 34, single-sentence historical attribution); abandoned ROC-derivative neural network prototype outputting -5 to +5 daily bias (Ch. 20, architecture and ROC periods undisclosed).
   - **Non-SPY/SPX/ES commodity, FX, bond, or multi-market items:** Copper October seasonal (Ch. 19), Bonds May 21–June 14 seasonal and Crude Oil January failed seasonal (Ch. 21), Lean Hogs spring seasonal (Ch. 41), Oats below 120 (Ch. 27), Yen carry unwind and FXI post-parabolic short (Ch. 40), Steve Moore's cross-sectional top-3 most overbought futures rotation (Ch. 21), and intraday stock new-high/new-low or top-%-from-open scanners (Ch. 10).
   - **Execution, sizing, and training heuristics (not standalone entry setups):** Bidding 1–2 ticks above and offering 1–2 ticks below big round numbers (Ch. 6); quarterly 30-day average daily dollar range unit sizing with 1/2-unit correlation adjustment (Ch. 22); avoiding shorting low-volatility rising creeper trends (Ch. 8); exiting longs if a market makes new intraday lows on Friday afternoon (Ch. 25); original Turtle spike-high breakout add-on unit (Ch. 18); MIT intern OODA-loop 3–4 tick stop-entry training drill with unspecified stop placement (Ch. 32).

---

### RASCHKE-TS-01
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 7: Pipeline to God (SPINE 014: chap07.xhtml); Chapter 10: Insight (SPINE 017: chap10.xhtml); Chapter 15: My Trading Program (SPINE 022: chap15.xhtml); Chapter 22: Moving Up to the Big Leagues (SPINE 029: chap22.xhtml); Glossary of Trading Lingo (SPINE 058: glossary.xhtml)
- name: 3/10 Oscillator 8-to-12 Bar Divergence (SMR Oscillator Divergence)
- market & period the author used: Individual stocks, equity indexes, and futures (explicit examples include Palladium, July 1993 Soybeans, Cocoa, weekly Crude Oil, and stock indexes); 1980s–2010s
- timeframe: multi-day (daily bars; also illustrated on weekly bars and applied beneath intraday charts)
- session window (New York time): not given (daily bar evaluation)
- inputs needed: Daily bars SPY (O, H, L, C, ADX); alternatively ES futures daily bars constructed from ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute the fast 3/10 oscillator line as `SMA(3) - SMA(10)` of price (Ch. 10 notes the SMR version was rescaled; Glossary defines it directly as the 3-period minus 10-period simple moving average), and overlay a slow signal line defined as the `16`-period simple moving average of the 3/10 oscillator line.
  2. Market regime exclusion (Ch. 22): ADX must NOT be low and price action must NOT be a choppy consolidation with heavy price-bar overlap (exact numeric ADX cutoff not given; Raschke states directional oscillators are useless in low-ADX overlap consolidations).
  3. Bullish divergence: price forms two successive swing lows with the second low lower than the first, while the 3/10 oscillator forms a higher low on the second swing. Bearish divergence: price forms two successive swing highs with the second high higher than the first, while the 3/10 oscillator forms a lower high on the second swing.
  4. Cycle-spacing requirement (Ch. 7): the two divergence points must be spaced `8` to `12` bars apart (derived from half of a `21`-day market cycle).
- trigger and direction: Long on a bullish 3/10 divergence spaced 8–12 bars apart; short on a bearish 3/10 divergence spaced 8–12 bars apart (exact bar-by-bar entry confirmation trigger not given).
- entry price / time rule: not given (author entered via call/put spreads or outright futures upon observing the completed daily divergence formation).
- stop rule: not given.
- target / exit rule: Exit when price produces a reaction in the direction of the divergence (exact price target not given).
- time exit: `3` to `4` days after entry (Ch. 7 states she exited call/put spreads 3–4 days later upon the reaction).
- variants the author gives: Author notes in Ch. 10 that the 3/10 oscillator behaves similarly to a slow stochastic with `%K = 7` and `%D = 12`. Also notes using the 3/10 oscillator on weekly charts (Crude Oil caption, Ch. 15) and combining index sell divergences with index non-confirmations (Ch. 30).
- author's stated results (label as claims; numbers, sample size, years): Claim — author states the pattern was lucrative across many stocks she traded in the 1980s and produced a windfall in June 1993 Soybeans (aided by Mississippi River flooding); also reports notable losses when trading it in Palladium (overnight limit-down gap) and Cocoa (mistakenly entered inside a low-ADX consolidation). No win rate, return percentage, or sample size reported.
- inferred numbers: None required for core parameters (`3`, `10`, `16` SMAs; `8`–`12` bar spacing; `21`-day cycle rationale; `3`–`4` day exit all explicitly given).
- ambiguities: (1) Exact price input to SMA(3) and SMA(10) (Close vs H+L/2) is not stated (Close is standard). (2) Ch. 10 mentions rescaling the 3/10 difference, whereas the Glossary gives raw `SMA(3) - SMA(10)` without rescaling. (3) Exact pivot/swing-point definition for measuring the 8–12 bar distance is not given. (4) Exact numeric ADX threshold defining a low-ADX consolidation is not given. (5) Exact entry trigger bar (close of divergence bar vs next-bar breakout) and stop-loss rule are not given.

---

### RASCHKE-TS-02
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 7: Pipeline to God (SPINE 014: chap07.xhtml); Chapter 15: My Trading Program (SPINE 022: chap15.xhtml)
- name: NYSE TICK Stall Bounce (and Post-2001 Momentum Shift)
- market & period the author used: S&P 500 futures (SP); early 1980s–1990s for the fade rule, post-2001 decimalization for the momentum shift
- timeframe: intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred from NYSE cash equity trading hours required for NYSE TICK]
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); **NYSE TICK (`needs data we lack`)**; optional heavier-volume filter from SPY/ES volume
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Legacy pre-2001 fade version (Ch. 7): S&P futures are declining intraday and have reached an oversold condition (exact oversold threshold not given).
  2. Monitor live NYSE TICK updates every few seconds (net number of NYSE stocks last trading on an uptick minus downtick).
  3. Post-2001 decimalization regime filter (Ch. 15): Raschke states that after 2001 decimalization, fading TICK extremes became less reliable and TICK works better as a momentum indicator, especially during heavier-volume sessions (exact volume cutoff not given).
- trigger and direction:
  - Legacy Ch. 7 fade rule: Go long SP futures at the market the moment NYSE TICK readings stop declining (stabilize / turn up).
  - Post-2001 Ch. 15 momentum variant: Trade in the direction of strong NYSE TICK momentum rather than fading TICK extremes (exact numeric TICK momentum threshold not given).
- entry price / time rule: Market order upon TICK stabilization (Ch. 7); exact bar/timestamp rule not given.
- stop rule: not given.
- target / exit rule: Exit after a bounce of a few SP points (exact point count or ATR multiple not given).
- time exit: not given (intraday scalp).
- variants the author gives: Ch. 15 explicitly contrasts pre-2001 TICK extreme fading with post-2001 TICK momentum trading, noting that market internals work best on heavier-volume days.
- author's stated results (label as claims; numbers, sample size, years): Claim — author states that in the 1980s (when stocks traded in 1/8ths), even a small percentage of shares ticking up one tick produced a bounce of a few SP points; no numeric win rate or sample size reported.
- inferred numbers: `09:30–16:00 NY` [inferred because NYSE TICK only exists during regular NYSE trading hours].
- ambiguities: (1) Requires **NYSE TICK (`needs data we lack`)**. (2) No numeric threshold for what makes the market oversold, how many seconds/bars confirm that TICK has stopped falling, or what defines a post-2001 TICK momentum trigger. (3) No stop-loss or exact profit target specified.

---

### RASCHKE-TS-03
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 9: Oops! (SPINE 016: chap09.xhtml)
- name: Weak-Friday Monday Mid-Morning Margin-Call Liquidation Bounce
- market & period the author used: S&P 500 futures (SP); 1980s (explicitly discussed in the context of October 19, 1987 Black Monday)
- timeframe: intraday (conditioned on prior Friday daily close)
- session window (New York time): Monday mid-morning entry (exact clock minutes not given); exit same day or next day (not specified)
- inputs needed: Daily bars SPY (prior Friday O, H, L, C) and RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Prior trading day is a Friday that closed weak (exact numeric threshold for a weak close not given).
  2. On Monday morning, an additional wave of forced liquidation (unmet margin calls) pushes S&P futures lower into mid-morning (exact decline size or clock window for mid-morning not given).
  3. Avoid applying this on extreme crash/outlier days (author notes Black Monday 1987—when SP futures traded at a 20-handle discount and undid a year of gains in hours—was not a normal day and warns strongly against averaging losers).
- trigger and direction: Go long S&P futures once the Monday mid-morning liquidation selling exhausts itself, playing for an upward reaction bounce (exact reversal trigger bar not given).
- entry price / time rule: Enter on Monday mid-morning after liquidation selling subsides (exact timestamp and order type not given).
- stop rule: not given (author explicitly warns never to average down on a losing position).
- target / exit rule: Exit into the subsequent upward reaction bounce (exact target not given).
- time exit: not given.
- variants the author gives: Author notes that during extreme liquidation (Black Monday), futures also traded at a steep discount to the cash index (20 handles), with further forced liquidation into the close from debit accounts.
- author's stated results (label as claims; numbers, sample size, years): Claim — author states that following a weak Friday close, extra mid-morning liquidation followed by a reaction bounce occurred typically in normal markets, but caused a five-month profit wipeout intraday on Black Monday (Oct 19, 1987) before recovering on a 25-point gap up the next morning. No sample size or win rate reported.
- inferred numbers: None.
- ambiguities: (1) No numeric definition of a weak Friday close (e.g., negative return, close in bottom quartile of range, or percentage drop). (2) Mid-morning clock window (e.g., 10:00–11:30 NY) is not specified. (3) No mechanical trigger defining when margin-call liquidation is complete, no stop rule, and no exit target/time.

---

### RASCHKE-TS-04
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 14: Working the System (SPINE 021: chap14.xhtml)
- name: The Golf System
- market & period the author used: Big S&P 500 futures (SP, pre-E-mini era, 200–300 contracts); early 1990s through summer 1997
- timeframe: overnight (24h session) / next-day exit
- session window (New York time): Entry at market close (16:00 NY for SPY / 16:15 NY historic SP pit close [inferred]); resting target and stop active during the next trading session
- inputs needed: Daily bars SPY (O, H, L, C) and RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. 100% mechanical system developed by hand from daily S&P data (inspired by Taylor and 2-period ROC research, though the exact formula is not disclosed).
  2. Direction (long or short) is determined at the close strictly by where the market closes (exact closing-price condition is **not given** by the author).
  3. Two trade-skip filters must NOT fire (the exact definitions of both filters are **not given** by the author).
- trigger and direction: Enter long or short on the close based on the undisclosed closing-price location rule whenever neither of the two filters blocks the trade.
- entry price / time rule: Market-on-Close (MOC) order at the end of the day so resting exit orders can be placed for the following day without watching screens.
- stop rule: Protective stop set at `3` times the profit target (`stop = 3 * target`). Author notes that in 1997, illiquid Globex overnight trading prevented overnight stops on 200–300 big SP contracts, causing a large overnight gap loss during the Asian currency crisis.
- target / exit rule: Small fixed profit target for the next trading day (exact point value or % of range **not given**).
- time exit: Next trading day (exact intraday cutoff if neither target nor stop is hit is not given).
- variants the author gives: None (author states she abandoned the system after summer 1997 due to overnight gap risk).
- author's stated results (label as claims; numbers, sample size, years): Claim — author states a `85%` win rate with a `3:1` stop-to-target ratio, calling it her best mechanical trade prior to the summer 1997 Asian currency crisis overnight gap loss. Sample size and net profit/return figures not given.
- inferred numbers: `16:00 NY` (SPY close) / `16:15 NY` (historic SP futures pit close) [inferred from author specifying entry at market close].
- ambiguities: **Critical non-disclosure:** Raschke intentionally withholds (1) the exact closing-location formula determining long vs short, (2) both no-trade filters, and (3) the exact point or ATR size of the small fixed target. Only the system architecture (MOC entry, next-day small fixed target, `3x` target stop, 85% claimed win rate) is given in the book.

---

### RASCHKE-TS-05
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 15: My Trading Program (SPINE 022: chap15.xhtml)
- name: Program 1 Consolidation-Day Spike Fade (Post-Big-Move, Pre-Event, or Light-Volume Day)
- market & period the author used: S&P 500 futures / E-mini S&P 500 futures (SP / ES, 4000-tick chart similar to a 5-minute chart); 1982–2018 (36+ years)
- timeframe: intraday
- session window (New York time): RTH 09:30–16:00 NY [inferred from SP day-trading program]
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY); Daily bars SPY (prior-day range / N-day ranges); scheduled FOMC / major economic release calendar (not in glossary — external calendar required for Condition 1b); optional market internals mentioned for Program 1 (NYSE TICK, TRIN, breadth — `needs data we lack`; VIX daily close is available)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Classify the session as a Consolidation Day (as opposed to a Trend Day) via at least one of three explicit contexts:
     - (a) Day immediately following a big directional move (exact size threshold not given);
     - (b) Trading day ahead of a major scheduled economic report or FOMC release scheduled for the next day; or
     - (c) Light-volume trading session (exact volume threshold not given).
  2. Operate on intraday 4000-tick bars (which Raschke equates in appearance to 5-minute bars; also mentions 15-minute bar equivalents).
- trigger and direction: Fade small intraday spikes upward (go short) and downward (go long), and fade tests of prior intraday highs/lows during light-volume sessions (exact spike amplitude or reversal-bar trigger not given).
- entry price / time rule: Intraday discretionary/tape-reading entries targeting 2–3 opportunities per day for small scalps (exact timestamps not given).
- stop rule: not given.
- target / exit rule: Small scalp profit target (exact ticks or ATR fraction not given).
- time exit: Intraday only (Program 1 is strictly SP day trading; flat by RTH close [inferred]).
- variants the author gives: Contrasted directly with Trend Days (approx. 1–2 per month, where the trader stays with the trend, scalps continuation patterns, and holds to the close — already in *Street Smarts*).
- author's stated results (label as claims; numbers, sample size, years): Claim — author states her overall Program 1 SP scalping achieves a consistent `85%` win rate with at least `2`–`3` decent opportunities per day, while explicitly noting that the largest money is made on Trend Days and heavy-volume days rather than consolidation days. No sample size or dollar/Sharpe stats given.
- inferred numbers: `09:30–16:00 NY` and flat by close [inferred from day-trading context]; `5-minute` bar approximation directly stated by author as equivalent to `4000-tick` ES chart.
- ambiguities: (1) No numeric thresholds for a big prior move, small spikes, or light volume. (2) Pre-FOMC/major-economic-report condition requires a macroeconomic event calendar not listed in the input glossary. (3) Program 1 optionally references NYSE TICK, TRIN, and breadth (`needs data we lack`), though the three day-type consolidation regimes themselves do not require internals. (4) No mechanical stop or target size given.

---

### RASCHKE-TS-06
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 20: Synchronicity and the Morgue File (SPINE 027: chap20.xhtml)
- name: Multi-ROC Max-Min Volatility Model (Long / Short Index Straddles)
- market & period the author used: OEX (S&P 100) index options; early 1990s (developed on Insight software prior to her neural-net project)
- timeframe: daily / multi-day
- session window (New York time): End-of-day evaluation (exact entry/exit clock time not given)
- inputs needed: Daily bars SPY (close prices to compute multiple N-period rates of change); **historical SPY/SPX option chain / straddle prices (`needs data we lack` for exact option straddle P&L backtesting; signal generation itself uses only Daily bars SPY, and underlying realized-volatility / absolute-return expansion can be tested with Daily bars SPY + VIX daily close)**
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute multiple Rate-of-Change (ROC) indicators of different lookback lengths overlaid on the same chart (exact list of ROC periods not given).
  2. At each bar, compute the spread/envelope between the maximum and minimum values across all overlaid ROC lines (`ROC_spread = max(ROC_i) - min(ROC_i)`).
  3. Long-volatility (buy straddle) condition: all overlaid ROC readings are tightly clustered together and the max-to-min spread is low (exact numeric low threshold not given).
  4. Short-volatility (sell straddle) condition: the overlaid ROC bands are spread far apart, such as after a large standard-deviation price move (exact numeric high threshold or standard-deviation multiple not given).
- trigger and direction:
  - Volatility compression (`ROC_spread` low): Buy index straddles (long volatility; direction neutral).
  - Volatility expansion (`ROC_spread` wide): Sell index straddles (short volatility; direction neutral).
- entry price / time rule: not given.
- stop rule: not given.
- target / exit rule: not given.
- time exit: not given (option expiration / DTE selection not given).
- variants the author gives: Author later fed the 1st and 2nd derivatives of these ROC lines into a neural network (retrained every 3 months) to forecast next-day bias (-5 to +5), discovering that extreme +5/-5 readings occurred at equilibrium and signaled a large range day of unknown direction rather than reliable directional bias (subsequently abandoned).
- author's stated results (label as claims; numbers, sample size, years): None stated numerically (illustrated with a schematic chart caption marking B for buy straddles and S for sell straddles).
- inferred numbers: None.
- ambiguities: (1) Exact set of ROC lookback periods (e.g., 2, 5, 10, 20 days) is not given. (2) Exact numeric thresholds (or percentile cutoffs) defining low vs wide `max - min` ROC spread are not given. (3) Option strike selection (ATM assumed), DTE, stop-loss, delta-hedging, and exit rules are not given. (4) Historical option straddle prices are not in the input glossary (`needs data we lack` for option P&L; testable as a realized-volatility expansion/contraction signal on Daily bars SPY and VIX daily close).

---

### RASCHKE-TS-07
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 26: Making Waffles (SPINE 033: chap26.xhtml)
- name: Positive Feedback Loop Model (PF3) and Failed-PF3 Next-Day Reversal
- market & period the author used: Futures markets / stock indexes (backtested with Steve Moore / MRCI in the mid-1990s)
- timeframe: daily / intraday (hourly bar range confirmation noted; next-day failure reversal)
- session window (New York time): not given
- inputs needed: Daily bars SPY (O, H, L, C, N-day ranges) and RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY) (for hourly bar range expansion and volume confirmation)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Non-news context: focus on market-generated positive feedback loops rather than sudden news-event shocks.
  2. PF3 setup condition: measure positive feedback using `3` separate momentum indicators (exact identities and lookback periods of the 3 momentum indicators are **not given**); the first derivative (rate of change / slope) of each of the 3 indicators must simultaneously be in a position to increase.
  3. Confirmation characteristics as the positive feedback move begins (continuation branch): increasing volume, consecutive higher highs and higher lows (for upside) or lower lows and lower highs (for downside), and expanding hourly bar ranges.
  4. Failure condition (reversal branch): a PF3 setup triggers, but the market **fails** to deliver the expected range expansion (exact range-expansion threshold and failure evaluation window not given).
- trigger and direction:
  - Primary PF3 branch: Trade in the direction of the emerging momentum/range expansion once the 3 momentum derivatives align and range/volume expansion begins.
  - Failed-PF3 reversal branch: If a PF3 condition fails to produce range expansion, trade in the **opposite direction on the next trading day**.
- entry price / time rule: not given.
- stop rule: not given.
- target / exit rule: not given.
- time exit: Next trading day for the Failed-PF3 reversal branch (exact exit clock time not given); primary PF3 holding period not given.
- variants the author gives: Explicitly structured as a two-branch Bayesian decision tree (if A happens, expect B; if B occurs, expect D; if B fails, expect C in the opposite direction).
- author's stated results (label as claims; numbers, sample size, years): Claim — author states Steve Moore (MRCI) ran early backtests in the mid-1990s and found a nominal statistical edge. No win rate, return, or sample size reported.
- inferred numbers: None.
- ambiguities: (1) The exact 3 momentum indicators and their lookback periods are not disclosed. (2) Exact numeric definition for each indicator's rising first derivative is not given. (3) No numeric threshold for what counts as sufficient vs failed range expansion, nor exact entry/stop/exit timestamps.

---

### RASCHKE-TS-08
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 33: Burning Dog (SPINE 040: chap33.xhtml)
- name: Burning Dog (S&P Opening Gap Fade)
- market & period the author used: S&P 500 futures (SP); 3-year hand-compiled sample (circa 1999–2001, conducted after the September 2001 conference)
- timeframe: intraday
- session window (New York time): Entry at RTH open 09:30 NY [inferred from SP opening gap]; primary evaluation window through 12:00 NY (noon)
- inputs needed: Daily bars SPY (prior-day C) and RTH minute bars SPY 2016-2025 (09:30-16:00 NY); or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY) (prior RTH close and 09:30 open)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Initial study universe included every trading day where S&P 500 futures opened with a gap greater than `2` index points from the prior close.
  2. Trading signal condition: the opening gap in S&P 500 futures exceeds `4` index points (`|Open - Prior_Close| > 4` SP points; author explicitly cautions that fixed `4`-point values do not scale across volatility regimes, noting that in 2009 average gaps were `3` times larger).
- trigger and direction:
  - Gap up > 4 SP points (`Open - Prior_Close > 4`): Go **short** (fade the gap).
  - Gap down > 4 SP points (`Prior_Close - Open > 4`): Go **long** (fade the gap).
- entry price / time rule: Enter at or immediately after the opening price (09:30 NY [inferred]; author notes she recorded maximum excursion on both sides of the opening price to calibrate risk and targets, rather than prescribing a blind mechanical order).
- stop rule: not given (author notes recording adverse excursion on the non-fade side of the open to evaluate risk, without specifying a fixed stop number).
- target / exit rule: Exit when price retraces a minimum of `4` SP points from the open back toward the prior close.
- time exit: `12:00` noon (Ch. 33 notes that if the 4-point retracement is not hit by noon, odds shift toward afternoon continuation in the gap direction — see `RASCHKE-TS-09`).
- variants the author gives: Author explicitly warns that the fixed 4-point threshold needs volatility/range adjustment in higher-volatility eras (citing 2009 gaps being 3× larger than the ~1999–2001 study period).
- author's stated results (label as claims; numbers, sample size, years): Claim — over the 3-year hand-tabulated sample (~1999–2001), when SP futures gapped by more than `4` points, the market retraced at least `4` points `76%` of the time. Exact trade count, average adverse excursion, and net P&L not given.
- inferred numbers: `09:30 NY` open [inferred RTH open]; `12:00 NY` [inferred Eastern time because Raschke lived and traded in Wellington, Florida during this period and uses EST/ET elsewhere in the book].
- ambiguities: (1) **Fixed-point scaling:** `4` SP points when SPX traded ~1000–1500 (~0.27%–0.40%) is much smaller in percentage terms on 2016–2025 SPX (~2000–6000) or SPY; coder must decide whether to test raw 4 ES points (~0.40 SPY) and/or a volatility-normalized equivalent (e.g., % of spot or ATR fraction), as Raschke herself flags. (2) **Timezone of noon cutoff:** `12:00 NY` (Eastern, where Raschke lived) vs `12:00 Chicago` (`13:00 NY`, CME floor time). (3) **Gap reference:** RTH open vs prior RTH 16:00/16:15 close (standard for SPY and pit-era SP futures). (4) Exact stop-loss level is not given.

---

### RASCHKE-TS-09
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 14: Working the System (SPINE 021: chap14.xhtml); Chapter 33: Burning Dog (SPINE 040: chap33.xhtml)
- name: Failed Opening-Gap Fill Afternoon Continuation Flip (Noon / 3-Hour Rule)
- market & period the author used: S&P 500 futures (SP) and general markets; ~1999–2001 (Ch. 33) and 1990s modeling framework (Ch. 14)
- timeframe: intraday
- session window (New York time): Entry at `12:00 NY` (Ch. 33 noon rule [inferred ET]) or `12:30 NY` (Ch. 14 three trading hours after 09:30 NY open [inferred]); exit in afternoon / by 16:00 NY close [inferred]
- inputs needed: Daily bars SPY (prior-day C) and RTH minute bars SPY 2016-2025 (09:30-16:00 NY); or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Session opens with a large opening gap: either `|Open - Prior_Close| > 4` SP points (Ch. 33 Burning Dog rule) or a large opening gap generally (Ch. 14, exact threshold not given).
  2. Non-fill time condition:
     - Ch. 33 rule: by `12:00` noon, price has NOT retraced `4` points from the open back toward the gap.
     - Ch. 14 variant: during the first `3` trading hours after the open, price has NOT traded into the gap area.
- trigger and direction:
  - Gap up that fails to retrace 4 points by noon (or fails to enter the gap within 3 hours): Go **long**, anticipating new afternoon highs in the direction of the initial gap.
  - Gap down that fails to retrace 4 points by noon (or fails to enter the gap within 3 hours): Go **short**, anticipating new afternoon lows in the direction of the initial gap.
- entry price / time rule: Enter at `12:00 NY` (Ch. 33) or `12:30 NY` (3 hours after 09:30 NY open, Ch. 14) [inferred from NY RTH clock]; exact order type (market vs breakout of morning high/low) not given.
- stop rule: not given.
- target / exit rule: Play for new afternoon highs (gap up) or new afternoon lows (gap down); exact price target not given.
- time exit: End of afternoon session / RTH close 16:00 NY [inferred; exact minute not given].
- variants the author gives: Ch. 14 states the general 3-hour non-entry-into-gap version; Ch. 33 states the specific SP Burning Dog noon / 4-point non-retracement version.
- author's stated results (label as claims; numbers, sample size, years): Claim — author states that if the 4-point retracement is not reached by noon (or price does not enter the gap within 3 trading hours), there are higher odds of the market trading in the initial gap direction and making new afternoon highs or lows. No numeric percentage or sample size reported for this conditional branch.
- inferred numbers: `12:00 NY` (Ch. 33 noon, author in FL Eastern time); `12:30 NY` (`09:30 + 3 hours` for Ch. 14); `16:00 NY` exit [all inferred from US RTH session hours].
- ambiguities: (1) Two slightly different failure criteria across chapters: failing to retrace `4` SP points by noon (Ch. 33) vs failing to trade into the gap zone within `3` trading hours (Ch. 14). (2) Timezone of noon (`12:00 NY` vs `13:00 NY` if Chicago pit time). (3) Whether entry is immediate at noon/12:30 or waits for a breakout past the morning high/low. (4) No stop-loss or fixed profit target specified.

---

### RASCHKE-TS-10
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 34: Nigel (SPINE 042: chap34.xhtml)
- name: Opening 15-Minute Bar Breakout (Time-Based Exit Model)
- market & period the author used: Futures / index markets (modeled during Raschke & Nigel's 8-year research collaboration, ~2002–2010)
- timeframe: intraday
- session window (New York time): Opening range bar `09:30–09:45 NY` [inferred from RTH open]; entry on breakout after `09:45 NY`; initial evaluation/exit window `09:45–10:00 NY` (next 15-minute bar) or alternative fixed time exits
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Record the high and low of the first `15`-minute bar immediately following the session open (`OR15_high`, `OR15_low`).
  2. No prior-day oscillator filter is specified (distinguishing this from *Street Smarts* Momentum Pinball, which uses the first hour and a 3-period RSI of 1-period ROC).
- trigger and direction:
  - Long on an upside breakout above the first `15`-minute bar high (`OR15_high`).
  - Short on a downside breakout below the first `15`-minute bar low (`OR15_low`).
  (Exact breakout clearance — e.g., 1 tick vs bar close — not given.)
- entry price / time rule: Enter upon breakout of the first 15-minute bar after `09:45 NY` [inferred RTH open + 15m]; exact stop-order vs close-order execution not given.
- stop rule: not given (Ch. 34 also notes she used a modified Welles Wilder ATR-based volatility stop in her broader modeling, without specifying an ATR multiplier or period).
- target / exit rule: No fixed price target; Ch. 34 explicitly emphasizes **time-based exits** as robust and independent of volatility regime.
- time exit: Primary Ch. 34 modeling window evaluates tick excursion over the **next `15`-minute bar** (`09:45–10:00 NY` [inferred]); Ch. 34 also lists four standard time-based exits used across her modeling:
  1. Exit after `1` hour;
  2. Exit when Europe closes (`11:30 NY` [inferred from 16:30 London / 17:30 CET cash close]);
  3. Exit on the close (MOC, `16:00 NY` [inferred]);
  4. Exit on the next day's close.
- variants the author gives: Multiple time-based exit horizons (`15` min, `1` hour, European close, MOC, next-day close).
- author's stated results (label as claims; numbers, sample size, years): None stated — presented explicitly as an example modeling question from Raschke and Nigel's 8-year research program (she notes ~90% of their modeling experiments led to nothing while ~10% produced valuable findings, without disclosing which specific example belonged to the 10%).
- inferred numbers: `09:30–09:45 NY` for first 15-minute bar, `09:45–10:00 NY` for next 15-minute bar, `11:30 NY` for European close, `16:00 NY` for MOC [all inferred from standard US/European cash market hours].
- ambiguities: (1) Framed as a modeling template rather than a finished published rule set with performance claims. (2) Exact breakout trigger (1 tick past `OR15_high`/`OR15_low` vs 1m/5m close beyond) is not given. (3) Whether both long and short breakouts can trigger on the same day (stop-and-reverse vs one-and-done) is not specified. (4) No stop-loss formula is given.

---

### RASCHKE-TS-11
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 34: Nigel (SPINE 042: chap34.xhtml)
- name: Pre-Last-Hour 15-Minute Bar Breakout to MOC
- market & period the author used: Futures / index markets (modeled during Raschke & Nigel's 8-year research collaboration, ~2002–2010)
- timeframe: intraday
- session window (New York time): Reference bar `14:45–15:00 NY` (15-minute bar going into the last hour [inferred from 15:00–16:00 NY RTH final hour]); entry window `15:00–16:00 NY`; exit `16:00 NY` (MOC)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Record the high and low of the `15`-minute bar immediately preceding the final trading hour (`PreLastHr15_high`, `PreLastHr15_low`, i.e., `14:45–15:00 NY` [inferred]).
- trigger and direction:
  - Long on an upside breakout above the `14:45–15:00` 15-minute bar high (`PreLastHr15_high`).
  - Short on a downside breakout below the `14:45–15:00` 15-minute bar low (`PreLastHr15_low`).
  (Exact breakout clearance — 1 tick vs bar close — not given.)
- entry price / time rule: Enter on breakout after `15:00 NY` [inferred]; exact order type (stop order vs bar close) not given.
- stop rule: not given.
- target / exit rule: None (pure time-based exit).
- time exit: Exit **MOC (Market on Close)** (`16:00 NY` for SPY / RTH close [inferred]).
- variants the author gives: None for this specific late-day template (part of the same Ch. 34 time-based exit modeling suite as `RASCHKE-TS-10`).
- author's stated results (label as claims; numbers, sample size, years): None stated — presented explicitly as one of Raschke and Nigel's intraday modeling questions, with no specific hit rate or P&L claimed.
- inferred numbers: `14:45–15:00 NY` reference bar, `15:00–16:00 NY` last trading hour, `16:00 NY` MOC exit [inferred from US RTH equity/SPY session; note CME ES futures pit historically closed at 16:15 NY, which would shift the bar to 15:00–15:15 NY if aligned to 16:15].
- ambiguities: (1) Framed as a research modeling question rather than a claimed profitable rule. (2) Ambiguity on whether the final hour means `15:00–16:00 NY` (cash/SPY close, making the preceding 15-min bar `14:45–15:00 NY`) or `15:15–16:15 NY` (historic SP pit close, making the bar `15:00–15:15 NY`), or the first 15-min bar *of* the last hour (`15:00–15:15 NY`). (3) Exact breakout clearance and stop-loss are not given.

---

### RASCHKE-TS-12
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 41: Bulls and Bears Make Money and Pigs Get Slaughtered (SPINE 049: chap41.xhtml)
- name: Measured Equal-Swing Pullback with Momentum-Stall Support Entry
- market & period the author used: S&P 500 futures (SP); illustrated on May 2010 (Flash Crash day)
- timeframe: multi-day swing context with intraday execution
- session window (New York time): Intraday (RTH / active session; exact clock window not given)
- inputs needed: Daily bars SPY (O, H, L, C to identify prior corrective swing length) and RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Market is in an established primary trend (illustrated: uptrend from 2009 lows correcting an overbought condition in May 2010).
  2. Measure the point length of the **previous corrective swing** in the same direction (e.g., prior daily corrective downswing was approximately `100` SP points).
  3. Wait for the current corrective swing to approach approximately the same length as the prior corrective swing (example: down ~`90`–`100` SP points from low 1200s to 1125–1130; exact tolerance band around 100% symmetry not given).
  4. Momentum-stall confirmation (do not catch a falling knife): wait for downside momentum to slow and for price to begin trading within a tight range of a **few ticks** to establish a short-term support base (exact tick count and duration not given).
- trigger and direction:
  - Long pullback in uptrend: Buy once price approaches equal-swing length AND stalls in a few-ticks range establishing support.
  - Short bounce in downtrend (symmetric, as the author states the stall rule applies to both declines and rallies): Short once countertrend upswing approaches prior corrective upswing length AND stalls in a few-ticks range establishing resistance.
- entry price / time rule: Enter upon formation of the tight few-ticks support/resistance stall near the measured swing target (exact order type and bar close rule not given).
- stop rule: Initial risk/stop placed immediately **below the established few-ticks support** (for longs) or above resistance (for shorts).
- target / exit rule: Immediate-reaction rule: a bounce/reaction in the opposite direction must begin **quickly**; if downward acceleration resumes (as when SP dropped 8 handles in 10 seconds during the May 2010 Flash Crash), flatten immediately at market. Exact profit target not given.
- time exit: Rapid-failure exit if price does not react quickly off the support base (exact number of minutes/bars not given; author's May 2010 entry lasted ~1 minute before flattening on the crash drop).
- variants the author gives: Re-entry after a shock flush: after flattening on the Flash Crash drop (another 70 points over 5 minutes), Raschke re-entered long once price actually stopped falling and began acting bouncy, trading back to breakeven by the close.
- author's stated results (label as claims; numbers, sample size, years): Claim — presented as her core three-guideline tape-reading framework rather than a backtested system; in the single May 2010 Flash Crash example, her initial entry took a fast 6-point slippage loss on exit (1122 to 1116), and subsequent re-entries after the 70-point drop brought the day back to breakeven. No aggregate stats reported.
- inferred numbers: None.
- ambiguities: (1) Exact swing-high/swing-low algorithm for measuring the prior daily corrective swing length is not specified. (2) Exact percentage tolerance around 100% equal-swing length (e.g., 90%–110% of prior swing) is not given. (3) Exact definition of a few-ticks stall range, minimum base duration, and quick-reaction time cutoff are not given. (4) No profit target or trailing-stop formula is given.

---

### RASCHKE-TS-13
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 45: What Do You Do for Fun? (SPINE 053: chap45.xhtml)
- name: Midday Light-Volume 5-Minute Bollinger Band Countertrend Fade (Intern 1 SP Strategy)
- market & period the author used: S&P 500 futures (SP / ES); 4-week simulated trading contest in Raschke's Chicago office (circa 2011–2013, max 25 contracts per trade)
- timeframe: intraday (`5`-minute bars)
- session window (New York time): Middle of the trading day when intraday volume is lighter, explicitly waiting until after the morning trend risk has passed (exact start/end clock minutes not given; e.g., midday lunch/doldrums window)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY) (aggregated to 5-minute OHLCV bars)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Time-of-day and volume filter: wait until the middle of the day when trading volumes are lighter and risk of being run over by a strong morning trend is low (exact clock boundaries and volume cutoff not given).
  2. Compute Bollinger Bands on `5`-minute bars of SP futures (lookback period and standard-deviation multiplier not given).
- trigger and direction: Countertrend trades using the 5-minute Bollinger Bands — short when price reaches/exceeds the upper Bollinger Band and long when price reaches/falls below the lower Bollinger Band (exact touch vs close-outside vs re-entry trigger not given).
- entry price / time rule: Midday `5`-minute bar signals (exact order type not given).
- stop rule: not given.
- target / exit rule: not given (mean reversion toward middle/opposite band is standard for Bollinger fades, not stated explicitly).
- time exit: Intraday day-trading contest (flat by session close [inferred]; exact midday exit cutoff not given).
- variants the author gives: None (contrasted directly with Intern 2's morning trend strategy, `RASCHKE-TS-14`).
- author's stated results (label as claims; numbers, sample size, years): Claim (SIMULATOR ONLY) — in a `4`-week simulator contest (Photon simulator, max `25` contracts), the two interns combined were profitable roughly `90%` of days and generated roughly `+$500,000` simulated P&L with a steady equity curve (individual breakdown between Intern 1 and Intern 2 not given).
- inferred numbers: Intraday flat by close [inferred from author's explicit statement that both were day trading].
- ambiguities: (1) Exact midday start/end timestamps (e.g., 11:30–14:00 NY) and light-volume threshold are not given. (2) Bollinger Band parameters (default 20-period, 2.0 SD vs other) are not given. (3) Exact entry trigger (band touch vs close outside vs close back inside), stop-loss, and exit target are not given. (4) Claimed performance is from a 4-week unverified simulator contest combined across two traders.

---

### RASCHKE-TS-14
- source: Linda Bradford Raschke, *Trading Sardines: Lessons in the Markets from a Lifelong Trader* (2019), EPUB (no printed page numbers) | page(s) or section: Chapter 45: What Do You Do for Fun? (SPINE 053: chap45.xhtml)
- name: Early-Morning MACD Trend-Following Entry (Intern 2 SP Strategy)
- market & period the author used: S&P 500 futures (SP / ES), Euro currency futures, and Gold futures; 4-week simulated trading contest in Raschke's Chicago office (circa 2011–2013, max 25 contracts per trade)
- timeframe: intraday (bar interval not given)
- session window (New York time): Early morning session (exact start/end clock minutes not given; aimed at capturing the morning trend)
- inputs needed: RTH minute bars SPY 2016-2025 (09:30-16:00 NY) or ES futures 1-minute, full 24-hour session 2016-2025 (18:00 previous evening - 17:00 NY)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Time-of-day filter: trade early in the morning to capture the sweet spot of the morning trend (exact start/end clock window not given).
  2. Compute a MACD oscillator on intraday bars (bar interval and MACD fast/slow/signal periods not given).
- trigger and direction: Enter trend-following trades in the direction signaled by the morning MACD oscillator (long on bullish MACD signal, short on bearish MACD signal; exact crossover vs zero-line vs histogram trigger not given).
- entry price / time rule: Early-morning intraday entry (exact timestamp and order type not given).
- stop rule: Author notes the intern tolerated modest initial adverse excursion to stay with the morning trend; exact stop size not given.
- target / exit rule: Ride the morning trend (exact profit target or trailing exit not given).
- time exit: Intraday day-trading contest (flat by end of morning trend or session close [inferred]; exact exit timestamp not given).
- variants the author gives: Also applied to Euro currency and Gold futures alongside SP futures.
- author's stated results (label as claims; numbers, sample size, years): Claim (SIMULATOR ONLY) — in a `4`-week simulator contest (Photon simulator, max `25` contracts), the two interns combined were profitable roughly `90%` of days and generated roughly `+$500,000` simulated P&L with a steady equity curve (individual breakdown between Intern 1 and Intern 2 not given).
- inferred numbers: Intraday flat by close [inferred from author's explicit statement that both were day trading].
- ambiguities: (1) Intraday bar interval (e.g., 1m, 5m, 15m) is not given. (2) Exact early-morning entry/exit clock window (e.g., 09:30–11:00 NY) is not given. (3) MACD parameters (standard 12/26/9 vs custom) and exact trigger (signal-line cross vs zero-line cross) are not given. (4) Stop size and exit rule are not given. (5) Claimed performance is from a 4-week simulator contest combined across two traders.

---

## Source 5: Perry J. Kaufman, *Trading Systems and Methods*, 6th Edition

**NOT ACCESSED.** Book file was not present in local directories (`Downloads`, `Documents`, `D:\0dte`) or on `train2`. Per the brief rules, no setups, rules, or numbers were reconstructed from memory or summaries.


---

## Source 6: Peer-Reviewed Papers on the Overnight Session & 24-Hour Intraday Clock

## Access Status

### Accessed and Read Page-by-Page (8 peer-reviewed papers)
1. **Boyarchenko, Nina, Lars C. Larsen, and Paul Whelan**, *"The Overnight Drift"*, Federal Reserve Bank of New York Staff Reports No. 917 (February 2020; revised August 2022; published *Review of Financial Studies* 2023) — 98 PDF pages (main paper printed pp. 1–43 + figures + Internet Appendix printed pp. 1–27).
2. **Bondarenko, Oleg, and Dmitriy Muravyev**, *"Market Return Around the Clock: A Puzzle"*, Northern Finance Association 2020 conference working paper (March 29, 2020; published *Journal of Financial and Quantitative Analysis* 2023) — 59 PDF pages (printed pp. 1–58).
3. **Lou, Dong, Christopher Polk, and Spyros Skouras**, *"A Tug of War: Overnight Versus Intraday Expected Returns"*, *Journal of Financial Economics* (2019), LSE accepted manuscript — 52 PDF pages (printed pp. 1–34 + Tables I–VIII & Figures 1–3).
4. **Heston, Steven L., Robert A. Korajczyk, and Ronnie Sadka**, *"Intraday Patterns in the Cross-section of Stock Returns"*, *Journal of Finance* (2010), arXiv:1005.3535v1 (May 3, 2010) — 29 PDF pages (printed pp. 1–28).
5. **Lucca, David O., and Emanuel Moench**, *"The Pre-FOMC Announcement Drift"*, Federal Reserve Bank of New York Staff Reports No. 512 (published *Journal of Finance* 2015) — 63 PDF pages (printed pp. 1–61).
6. **Baltussen, Guido, Zhi Da, Sten Lammers, and Martin Martens**, *"Hedging Demand and Market Intraday Momentum"*, *Journal of Financial Economics* 142 (2021), pp. 377–403 — 27 PDF pages.
7. **Hendershott, Terrence, Dmitry Livdan, and Dominik Rösch**, *"Asset Pricing: A Tale of Night and Day"*, *Journal of Financial Economics* 138 (2020), pp. 635–662 — 28 PDF pages.
8. **Bogousslavsky, Vincent**, *"The Cross-Section of Intraday and Overnight Returns"*, Job Market Paper (December 21, 2016; published *Journal of Financial Economics* 2021) — 56 PDF pages (printed pp. 1–56).

### NOT ACCESSED (Full PDF Could Not Be Opened — Zero Rules Reconstructed)
- **Cliff, Michael, Michael Cooper, and Huseyin Gulen (2008)**, *"Return Differences between Trading and Non-trading Hours: Like Night and Day"* — **NOT ACCESSED**.
- **Gao, Lei, Yufeng Han, Sophia Zhengzi Li, and Guofu Zhou (2018)**, *"Market Intraday Momentum"* (*Journal of Financial Economics* 129, pp. 394–414) — **NOT ACCESSED**. (Note: Baltussen et al. 2021 above is accessed and independently tests the overnight-plus-first-half-hour and rest-of-day market intraday momentum strategies on S&P 500 E-mini futures.)
- **Kelly, Michael A., and Steven P. Clark (2011)**, *"Returns in Trading versus Non-Trading Hours: The Difference Is Day and Night"* (*Journal of Asset Management* 12, pp. 132–145) — **NOT ACCESSED**.

---

## 1. Boyarchenko, Larsen & Whelan — *The Overnight Drift* (NY Fed SR 917, Feb 2020 / rev. Aug 2022)

### PAPER-ON-01
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Sections II.A–C (pp. 8–12), Section V (pp. 27–29), Table I (p. 35), Table IX (p. 43), Internet Appendix B.1–B.2 (pp. 1–2), Tables A.2–A.3 (pp. 15–16), Table A.5 (p. 18)
- name: Unconditional Overnight Drift (`OD` 02:00–03:00 ET and `OD+` 01:30–03:30 ET)
- market & period the author used: CME S&P 500 E-mini futures (`ES`, most actively traded contract), January 5, 1998 – December 31, 2020 (hourly return stats); January 2004 – December 2020 (trading strategy & transaction cost tests)
- timeframe: overnight (24h session)
- session window (New York time): `OD` core window: entry 02:00 ET, exit 03:00 ET; `OD+` extended window: entry 01:30 ET, exit 03:30 ET (preceding drift hours 00:00–02:00 ET and 06:00–07:00 ET also documented)
- inputs needed: ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute); front-month contract rolled to back-month when back-month becomes most actively traded
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Trading day follows standard CME Globex 24-hour cycle (Sunday 18:00 ET – Friday 17:00 ET; 02:00–03:00 ET occurs on all five weekday sessions Monday through Friday).
  2. Unconditional calendar-clock rule; no prior return, volatility, or announcement filter is required (authors verify significance persists on non-macro, non-FOMC, and non-earnings days, and across all five weekdays and 9 of 12 calendar months).
  3. Standard 5-hour New York–London time difference applies for the baseline clock window (see `PAPER-ON-04` for the 3-week asynchronous US–EU DST period).
- trigger and direction: Unconditional long ES futures over the European open window (02:00–03:00 ET for `OD`; 01:30–03:30 ET for `OD+`).
- entry price / time rule: Buy ES at 02:00 ET (`OD`) or 01:30 ET (`OD+`). Authors evaluate both mid-quote prices (pre-cost) and best ask (post-cost).
- stop rule: not given
- target / exit rule: Exit at the end of the fixed clock window; no profit target.
- time exit: Sell ES at 03:00 ET (`OD`) or 03:30 ET (`OD+`) (mid-quote pre-cost; best bid post-cost).
- variants the author gives: (a) `OD` 02:00–03:00 ET; (b) `OD+` 01:30–03:30 ET; (c) adjacent positive overnight hours in Table I(a) p. 35: 00:00–01:00 ET (+0.46 bps, t=2.77), 01:00–02:00 ET (+0.43 bps, t=2.75), 06:00–07:00 ET (+0.61 bps, t=2.46); (d) extended 00:00–03:00 ET window (p. 12).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1998–2020, 23 years, Table I p. 35 & Section II pp. 8–12): `OD` (02:00–03:00 ET) mean log return = +1.48 bps/day (~3.7% p.a.), median = +0.64 bps, sdev = 15.78 bps, HAC t-stat = 7.13 (p = 1.1e-12; only hour significant at 1% after Bonferroni and Benjamini-Yekutieli multiple-testing adjustments); positive in 20/23 years (significant at 10% in 17/23 years; max 10.7% in 2020; negative in 2002, 2008, 2019); subsample 1998–2010 mean +1.42 bps (t=5.43, Table A.2) and 2011–2020 mean +1.55 bps (t=4.65, Table A.3); significant on every weekday (Table A.5, Appendix p. 18: Mon +1.54 t=3.23, Tue +1.55 t=3.26, Wed +1.69 t=3.94, Thu +1.32 t=2.83, Fri +1.28 t=2.60). Strategy results over 2004–2020 (Table IX p. 43, annualized): `OD` pre-cost mean 3.75%, sdev 2.65%, Sharpe 1.10, beta 0.02; `OD` post-cost (full bid-ask spread) mean -0.59%, Sharpe -0.54; `OD+` (01:30–03:30 ET) pre-cost mean 6.21%, sdev 4.13%, Sharpe 1.30, beta 0.04; `OD+` post-cost mean 1.91%, sdev 4.12%, Sharpe 0.26. (Single short quote from this paper: "overnight drift", p. 1.)
- inferred numbers: none
- ambiguities: Authors compute benchmark returns from mid-quotes of best bid-offer rather than 1-minute bar closes (Internet Appendix Table A.1 reports trade-price VWAP returns are very close). Contract roll timing ("most traded contract") requires volume comparison across front and back ES maturities.

### PAPER-ON-02
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Sections III.B, III.D (pp. 16–20), IV.A–C (pp. 22–24), V (pp. 27–29), Table III (p. 37), Table V (p. 39), Table VII(a) (p. 41), Table IX (p. 43), Internet Appendix A.2 (pp. 2–3)
- name: Buy-the-Dip Conditional Overnight Drift (`BtD` — Negative Closing Order Imbalance Reversal)
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 1998 – December 2020 (regressions); January 2004 – December 2020 (`BtD` trading strategy); 2007–2020 (raw signed volume `SV` robustness)
- timeframe: overnight (24h session)
- session window (New York time): Signal measurement 15:15–16:15 ET on day t-1; trade entry 01:30 ET, exit 03:30 ET on day t (regression predictability strongest in 02:00–03:00 ET and 03:00–04:00 ET, plus 20:00–21:00 ET)
- inputs needed: ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute); **needs data we lack**: tick-by-tick trades matched to top-of-book bid/ask quotes to compute closing relative signed volume `RSV_close = (#buy orders - #sell orders) / (#buy orders + #sell orders)` (or raw signed volume `SV_close = #buy contracts - #sell contracts`) over 15:15–16:15 ET
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute closing order imbalance `RSV_close` over the final hour before the CME maintenance break (15:15–16:15 ET on day t-1), classifying trades at the best ask as buys and trades at the best bid as sells.
  2. `RSV_close < 0` (net seller-initiated closing order flow; holds on approximately 50% of trading days).
  3. Days when the London–New York time difference differs from 5 hours are excluded in regression Tables V–VII (standard 5-hour offset).
- trigger and direction: Long ES futures during the overnight European open window (`OD+`: 01:30–03:30 ET) when `RSV_close < 0`; stay flat when `RSV_close >= 0` (authors show reversals following positive closing imbalances are small/muted due to demand shock asymmetry).
- entry price / time rule: Buy ES at 01:30 ET (mid-quote pre-cost; best ask post-cost).
- stop rule: not given
- target / exit rule: Exit at fixed clock time (volume-time variant: authors note reversal completes after ~60,000 overnight contracts trade, pp. 2, 17).
- time exit: Sell ES at 03:30 ET (for `BtD` in Table IX) or 03:00 ET (for `OD` regression focus).
- variants the author gives: (a) Linear regression signal using continuous `RSV_close` (Table V(a) p. 39) or raw `SV_close` (2007–2020, Table A.9); (b) 02:00–03:00 ET and 03:00–04:00 ET windows (both have strongly negative `RSV_close` slopes); (c) Asian open window 20:00–21:00 ET (`beta_RSV = -6.81`, t=-4.16, Table V(a)); (d) volume-time exit after 60,000 cumulative ES contracts traded overnight (pp. 2, 17).
- author's stated results (label as claims; numbers, sample size, years): Author claims: In Table IX (2004–2020, p. 43), `BtD` (long 01:30–03:30 ET when `RSV_close < 0`, active ~50% of days) earns pre-cost annualized mean 6.07%, sdev 2.95%, Sharpe 1.78, beta 0.02, skew 4.89; post-cost (full bid-ask spread) mean 4.04%, sdev 2.92%, Sharpe 1.10, beta 0.02 (turning $1 in 2004 into $1.90 post-cost by Dec 2020, p. 29). In Table V(a) (1998–2020, p. 39), univariate slope of hourly bps return on `RSV_close` is -17.46 (t=-8.14, Adj R²=0.57%) for 02:00–03:00 ET, -17.96 (t=-6.01, Adj R²=0.31%) for 03:00–04:00 ET, -5.75 (t=-3.19) for 01:00–02:00 ET, and -6.81 (t=-4.16) for 20:00–21:00 ET; a 1-SD (6.55%) decrease in `RSV_close` predicts +1.15 bps in 02:00–03:00 ET (p. 23). In Table VII(a) (p. 41), the `RSV_close < 0` dummy (`NEG`) coefficient for 02:00–03:00 ET is +3.60 bps (t=3.46, Adj R²=1.33%), while the continuous positive-regime slope is insignificant (-1.99, t=-0.20).
- inferred numbers: none
- ambiguities: `RSV_close` requires tick-level trade-vs-quote signing (`needs data we lack`). A coder with only 1-minute ES OHLC bars might consider approximating `RSV_close < 0` with negative 15:15–16:15 ET return, but the paper explicitly defines `RSV_close` from signed order flow and does not test a price-return proxy.

### PAPER-ON-03
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Sections III.E (pp. 20–21), IV.C (pp. 24–25), Table IV (p. 38), Table VII(b) (p. 41), Internet Appendix Table A.8
- name: Volatility-Amplified Closing Order Imbalance Reversal (`RSV_close < 0` x Closing VIX)
- market & period the author used: CME S&P 500 E-mini futures (`ES`) and CBOE VIX index, January 1998 – December 2020
- timeframe: overnight (24h session)
- session window (New York time): Signal inputs at 15:15–16:15 ET (`RSV_close`) and 16:15 ET (`VIX_close`) on day t-1; trade window 02:00–03:00 ET on day t (interaction also significant in 20:00–21:00 ET and 00:00–01:00 ET)
- inputs needed: ES futures 1-minute, full 24-hour session; VIX daily close (paper samples VIX at 16:15 ET); **needs data we lack**: tick-by-tick ES signed order flow for `RSV_close` (15:15–16:15 ET)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Prior U.S. closing order imbalance is negative: `RSV_close(15:15–16:15 ET) < 0`.
  2. Prior U.S. closing VIX (`VIX_close` at 16:15 ET) is elevated — double-sort divides days into VIX terciles (Low avg ~12.9–13.2, Med avg ~18.8–19.2, High avg ~28.4–30.6 in Table IV Panel B2) or uses linear interaction `RSV_close * VIX_close`.
  3. Days with non-5-hour London–New York time offset excluded in Table VII(b).
- trigger and direction: Long ES futures during 02:00–03:00 ET following negative `RSV_close` days, scaled or filtered by higher closing VIX (near-zero effect when VIX is at its 10th percentile ~12%; amplified at VIX = 20% and 90th percentile VIX = 30%).
- entry price / time rule: Buy ES at 02:00 ET (mid-quote basis).
- stop rule: not given
- target / exit rule: Exit at end of hourly window.
- time exit: Sell ES at 03:00 ET.
- variants the author gives: (a) 3x3 double sort on `RSV_close` terciles and `VIX_close` terciles within `RSV_close < 0` days (Table IV Panel B3, p. 38); (b) Continuous interaction regression `r_{t,n} = mu_n + beta_RSV * RSV_close + beta_VIX * VIX_close + beta_{RSV*VIX} * RSV_close * VIX_close` (Table VII(b), p. 41); (c) Significant negative `RSV x VIX` interaction also appears at 20:00–21:00 ET (-3.05, t=-2.44) and 00:00–01:00 ET (-2.09, t=-3.78) (Table VII(b), p. 41); (d) `SV_close` x VIX double sort over 2007–2020 (Table A.8).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1998–2020): In Table VII(b) (p. 41) for 02:00–03:00 ET, `beta_RSV = +66.39` (t=3.53), `beta_{RSV*VIX} = -5.33` (t=-4.23), Adj R² = 2.48%. Per pp. 24–25, a 1-SD (-6.55%) drop in `RSV_close` predicts +2.6 bps when VIX = 20% (sample mean 19.8%), +6.1 bps when VIX = 30% (90th percentile), and close to 0 bps when VIX = 12% (10th percentile). In Table IV Panel B3 (p. 38, negative `RSV_close` days), OD average returns across (VIX Low, Med, High) are: RSV Low magnitude (0.88, 4.93, 12.66; High-Low +11.78, p=0.00), RSV Med (3.23, 6.33, 13.03; High-Low +9.80, p=0.00), RSV High magnitude (4.42, 8.93, 7.01; High-Low +2.60, p=0.31); no monotonic pattern appears on positive `RSV_close` days (Panel A3).
- inferred numbers: none
- ambiguities: Table IV caption (p. 38) does not explicitly print the unit for Panel A3/B3 return averages (whether annualized percentage points or basis points), though comparison with the unconditional mean (+3.7% p.a. vs +1.48 bps/day) and Table VII(b) implied bps (+2.6 to +6.1 bps) indicates Panel A3/B3 values are annualized percentages. Also requires `RSV_close` (`needs data we lack`), and our glossary has daily VIX close (16:15 ET CBOE VIX close matches standard daily close).

### PAPER-ON-04
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Section IV.D (pp. 25–27), Table VIII (p. 42), Internet Appendix Table A.12
- name: Daylight Saving Time (DST) Shifted Asian and European Open Reversal Windows
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 1998 – December 2020 (European DST mismatch test: 3,282 standard 5-hour-offset days vs 240 asynchronous 4-hour-offset days)
- timeframe: overnight (24h session)
- session window (New York time): Asian open reversal: 18:00–20:00 ET in U.S. winter (DST off) shifting to 20:00–21:00 ET in U.S. summer (DST on); European open reversal: 02:00–03:00 ET when London–NY offset is 5 hours shifting to 04:00–05:00 ET when London–NY offset is 4 hours
- inputs needed: ES futures 1-minute, full 24-hour session; U.S. and European DST calendar dates; **needs data we lack**: tick-level `RSV_close` (15:15–16:15 ET) for the conditional order-imbalance reversal slope
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Asia DST rule: Define `1_DST = 1` during U.S. summer (DST active, when Tokyo opens at 20:00 ET) and `1_DST = 0` during U.S. winter (DST off, when Australia opens at 18:00 ET and Tokyo opens at 19:00 ET).
  2. Europe DST rule: Define `1_DIFF = 1` on the ~3 weeks/year when the London–New York time difference is 4 hours instead of 5 hours, and `1_DIFF = 0` when the offset is 5 hours.
  3. Condition on negative prior closing order imbalance `RSV_close(15:15–16:15 ET) < 0` for directional long reversal.
- trigger and direction: Long ES during the DST-aligned foreign market open hour following negative `RSV_close`: (a) 18:00–20:00 ET in U.S. winter vs 20:00–21:00 ET in U.S. summer for Asia; (b) 02:00–03:00 ET when London–NY offset is 5 hours vs 04:00–05:00 ET when London–NY offset is 4 hours for Europe.
- entry price / time rule: Enter at the start of the DST-adjusted hour (mid-quote basis).
- stop rule: not given
- target / exit rule: Exit at the end of the 1-hour window.
- time exit: 1 hour after entry.
- variants the author gives: Raw `SV_close` DST robustness test in Table A.12 (2007–2020).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1998–2020, Table VIII p. 42): (a) Asia Panel (a): In U.S. winter (`DST=0`), `beta_RSV` for 18:00–19:00, 19:00–20:00, 20:00–21:00 ET is -9.34 (t=-2.11), -13.46 (t=-1.98), -6.70 (t=-1.62); in U.S. summer (`DST=1`), adding `beta_{RSV*DST}` (+10.77 t=2.09; +12.03 t=1.80; -1.20 t=-0.27) yields combined slopes +1.43, -1.43, and -7.90 (text p. 26 prints -6.85) — shifting predictability forward 1 hour to 20:00–21:00 ET. (b) Europe Panel (b): Under 5h offset (`DIFF=0`, 3,282 obs), 02:00–03:00 ET has `beta_RSV = -31.32` (t=-5.15) and `mu = +1.57` bps (t=7.13); under 4h offset (`DIFF=1`, 240 obs), `beta_{RSV*DIFF}` at 02:00–03:00 is +37.30 (t=1.73, cancelling predictability) while 04:00–05:00 `beta_{RSV*DIFF}` shifts to -38.80 (t=-1.50).
- inferred numbers: none
- ambiguities: Minor typo in source text vs Table VIII(a): summing `-6.70 + (-1.20) = -7.90`, whereas text p. 26 prints `-6.85`. Also note in Table VIII(b), the unconditional `DIFF` intercept dummy at 02:00–03:00 ET is actually positive (+1.24 bps, t=2.91) even though the `RSV` predictability disappears — meaning the unconditional drift and `RSV` reversal behave differently during the 4-hour mismatch weeks.

### PAPER-ON-05
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Sections II.A–C (pp. 8–12), Table I(b) (p. 35), Table IX caption (p. 43), Internet Appendix B.1–B.2 (pp. 1–2), Tables A.2–A.3 (pp. 15–16), Table A.5(b) (p. 18)
- name: Opening Hour Short (`OR` 09:00–10:00 ET, Especially Thursdays & Fridays) and Friday Close / Monday Open Day-of-Week Effects
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 1998 – December 2020 (with subsamples 1998–2010 and 2011–2020)
- timeframe: intraday (and overnight transition for Monday 18:00–19:00 ET)
- session window (New York time): Opening hour: entry 09:00 ET, exit 10:00 ET (Table IX caption also mentions `-OR` as 08:30–10:00 ET); Friday late-day variant: 15:00–16:00 ET; Monday open variant: Sunday 18:00–19:00 ET (labeled Monday 18–19 in Table A.5a)
- inputs needed: ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute); day of week; calendar month
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Baseline `OR` rule: Every trading day 09:00–10:00 ET (or restricted to Thursdays and Fridays per Appendix B.1 p. 2).
  2. Authors note negative `OR` returns occurred primarily during recessionary/distress periods (2000–2003, 2007–2009, 2020) and in September (-3.45% in Figure A.4 / Appendix p. 2), and were flat in 2011–2020.
  3. Day-of-week variants from Table A.5 (Appendix p. 18): Friday 15:00–16:00 ET (long), Monday 18:00–19:00 ET (short — note CME Monday trading day starts Sunday 18:00 ET and includes weekend return), Friday 19:00–21:00 ET (short — Thursday evening of Friday's CME session).
- trigger and direction: Short ES futures from 09:00 to 10:00 ET (all days, or Thursdays & Fridays only).
- entry price / time rule: Sell ES at 09:00 ET (mid-quote basis).
- stop rule: not given
- target / exit rule: Exit at end of hourly window.
- time exit: Cover ES at 10:00 ET.
- variants the author gives: (a) All-day 09:00–10:00 ET short; (b) Thursday & Friday only 09:00–10:00 ET short; (c) 08:30–10:00 ET short (`-OR`, mentioned in Table IX caption p. 43 though omitted from Table IX columns); (d) Friday 15:00–16:00 ET long (+3.53 bps, t=2.62, Table A.5b); (e) Monday 18:00–19:00 ET short (-3.65 bps, t=-2.39, Table A.5a); (f) Friday-session 19:00–21:00 ET short (-1.20 bps t=-2.63 for 19–20 and -1.48 bps t=-2.90 for 20–21, Table A.5a).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1998–2020): Full-sample 09:00–10:00 ET mean = -1.24 bps/day (sdev 36.11 bps, HAC t=-2.60, p=0.093 [note typo in Table I(b) p. 35 where t=-2.60 is paired with p=0.093], Table I(b) p. 35). Subsamples: 1998–2010 mean = -2.24 bps (t=-3.27, p=0.0011, Table A.2); 2011–2020 mean = +0.05 bps (t=0.08, Table A.3). By weekday (Table A.5b, Appendix p. 18): Thu -2.10 bps (t=-2.02), Fri -3.03 bps (t=-2.76), Mon -1.21 (t=-0.92), Tue -0.01 (t=-0.01), Wed +0.12 (t=0.12). Also Fri 11:00–12:00 ET -2.28 bps (t=-2.24) and Fri 15:00–16:00 ET +3.53 bps (t=2.62).
- inferred numbers: none
- ambiguities: Table I(b) (p. 35) prints `t-stat = -2.60` alongside `p-value = 0.093` (inconsistent under Student-t, where t=-2.60 gives p≈0.0093). In Table A.5(a), CME's trading-day convention means "Friday 19–20" is Thursday 19:00–20:00 ET and "Monday 18–19" incorporates the Friday 18:00 to Sunday 18:01 weekend gap (fn. 15, p. 8). Table IX caption mentions `-OR (8:30–10:00)` but the column is absent from Table IX.

### PAPER-ON-06
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Sections II.A–B (pp. 8–10, fn. 19), V (pp. 27–28), Table I(b) (p. 35), Table IX (p. 43), Internet Appendix A.1 (p. 1), Tables A.1–A.3 (pp. 14–16)
- name: Full Overnight (`CTO` 16:15–09:30 ET) vs Intraday (`OTC` 09:30–16:15 ET) Split and 17:00–18:00 ET Maintenance-Window Negative Drift
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 1998 – December 2020 (hourly & long-horizon split); January 2004 – December 2020 (Table IX strategies); big `SP` + `ES` 1983–2020 (Appendix A.1)
- timeframe: overnight (24h session)
- session window (New York time): `CTO`: entry 16:15 ET day t-1, exit 09:30 ET day t (Table IX caption prints 16:15–08:30 ET); `OTC`: entry 09:30 ET, exit 16:15 ET; Maintenance hour: 17:00–18:00 ET
- inputs needed: ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Unconditional daily session split: hold long ES during `CTO` (overnight) or `OTC` (intraday), or short ES across 17:00–18:00 ET.
  2. Note for 17:00–18:00 ET: CME daily maintenance break occurred 17:30–18:00 ET during 1998–2012 and 17:00–18:00 ET by 2020 (fn. 12 p. 6, fn. 19 p. 10), so 17:00–18:00 ET measures the gap across maintenance rather than continuous liquid trading.
- trigger and direction: (a) Long ES overnight (`CTO`); (b) Long ES intraday (`OTC`); (c) Short ES across 17:00–18:00 ET (mid-quote basis only).
- entry price / time rule: Enter at session start (16:15 ET for `CTO`, 09:30 ET for `OTC`, 17:00 ET for maintenance window).
- stop rule: not given
- target / exit rule: Exit at session end.
- time exit: Exit at 09:30 ET (`CTO`, or 08:30 ET per Table IX caption), 16:15 ET (`OTC`), or 18:00 ET (maintenance window).
- variants the author gives: `CTO` vs `OTC` vs passive `CTC` (16:15–16:15 ET); trade-price VWAP vs mid-quote returns for 17:00–18:00 ET (fn. 19 p. 10 notes 17:00–18:00 ET is NOT significant using trade prices).
- author's stated results (label as claims; numbers, sample size, years): Author claims: Over 1998–2020 (p. 8), `CTC` log return = 5.9% p.a. and `CTO` (16:15–09:30 ET) = 3.6% p.a. Over 1983–2020 (`SP`/`ES`, Appendix p. 1), `CTC` = 8.65% p.a., `OTC` = 5.12% p.a., `CTO` = 3.53% p.a. Over 2004–2020 (Table IX p. 43): `CTC` mean 8.95% p.a., sdev 19.35%, Sharpe 0.42; `CTO` pre-cost mean 4.62% p.a., sdev 11.23%, Sharpe 0.34, beta 0.37 (post-cost mean 0.38%, Sharpe -0.04); `OTC` pre-cost mean 4.20% p.a., sdev 14.90%, Sharpe 0.23, beta 0.63 (post-cost mean -0.05%, Sharpe -0.06). For 17:00–18:00 ET mid-quote returns (Table I(b) p. 35): 1998–2020 mean = -0.43 bps/day (t=-3.62, p=0.00030, survives BF/BY multiple testing); 1998–2010 mean = -0.31 bps (t=-1.74, Table A.2); 2011–2020 mean = -0.59 bps (t=-4.03, p=5.6e-5, Table A.3).
- inferred numbers: none
- ambiguities: Section V text (p. 27) defines `CTO` as `16:15 -> 9:30`, whereas Table IX caption (p. 43) prints `16:15 to 8:30`. Also, 17:00–18:00 ET spans the CME maintenance break (closed 17:00–18:00 since 2020) and disappears when computed from trade prices instead of mid-quotes (fn. 19 p. 10).

### PAPER-ON-07
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Internet Appendix A.4.C.2 (pp. 11–12), Table A.14 (p. 26)
- name: Scheduled Macro & Central Bank Overnight Announcement Hour Returns (U.S. Macro 08:00–09:00 ET, BoE 19:00–21:00 ET, FOMC 04:00–05:00 ET)
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 1998 – December 2020
- timeframe: overnight (24h session)
- session window (New York time): U.S. macro days: 08:00–09:00 ET (releases at 08:30 ET); BoE days: 19:00–21:00 ET (evening before 07:00 ET release); FOMC days: 04:00–05:00 ET (ahead of 14:15/14:00 ET release)
- inputs needed: ES futures 1-minute, full 24-hour session; **external calendar required (not in price glossary)**: scheduled announcement dates for U.S. NFP/CPI-core/GDP, Bank of England (BoE), and FOMC
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. U.S. Macro dummy `1_US = 1` on calendar days with scheduled U.S. Nonfarm Payrolls, Core CPI (Ex Food and Energy), or GDP QoQ announcements (released ~08:30 ET).
  2. Central bank dummies `1_BoE = 1`, `1_FOMC = 1`, `1_BoJ = 1` on calendar days of scheduled target rate announcements (BoE at 07:00 ET, FOMC at ~14:15 ET, BoJ 22:00–01:00 ET).
  3. Evaluated via multivariate hourly regression `r_{t,n} = mu_n + b1*1_UK + b2*1_EU + b3*1_JP + b4*1_US + e_{t,n}` (and central bank analogue).
- trigger and direction: (a) Long ES 08:00–09:00 ET on U.S. macro release days (and 18:00–19:00 ET previous evening); (b) Long ES 19:00–21:00 ET on BoE announcement sessions; (c) Long ES 04:00–05:00 ET on FOMC announcement days; (d) Long ES 21:00–22:00 ET on BoJ announcement days.
- entry price / time rule: Buy ES at the start of the specified hour (mid-quote basis).
- stop rule: not given
- target / exit rule: Exit at the end of the specified hour.
- time exit: 1 hour (or 2 hours for BoE 19:00–21:00 ET) after entry.
- variants the author gives: Also UK macro days 03:00–04:00 ET (-1.48 bps, t=-1.74, 10% level); non-announcement baseline `OD` (02:00–03:00 ET) remains +1.52 bps (t=5.98) excluding macro days and +1.40 bps (t=6.52) excluding central bank days.
- author's stated results (label as claims; numbers, sample size, years): Author claims (1998–2020, Table A.14, Appendix p. 26, incremental bps over non-announcement intercept, HAC t-stats): U.S. macro dummy at 08:00–09:00 ET = +3.22 bps (t=2.29) and at 18:00–19:00 ET = +1.15 bps (t=2.01); BoE dummy at 19:00–20:00 ET = +5.52 bps (t=3.18) and 20:00–21:00 ET = +4.19 bps (t=2.67); FOMC dummy at 04:00–05:00 ET = +3.19 bps (t=2.13); BoJ dummy at 21:00–22:00 ET = +1.80 bps (t=2.16).
- inferred numbers: none
- ambiguities: Table A.14 defines dummies by current calendar day of the CME trading session (which begins 18:00 ET the prior evening); note that 08:00–09:00 ET spans the actual 08:30 ET U.S. news release (containing announcement risk rather than pure pre-announcement drift). Requires public macro/central-bank calendar dates.

### PAPER-ON-08
- source: Boyarchenko, Larsen & Whelan, "The Overnight Drift", NY Fed Staff Report No. 917 (Feb 2020, rev. Aug 2022) | page(s) or section: Internet Appendix A.4.C.3 (pp. 12–13), Table A.15 (p. 27)
- name: Overnight VIX Futures (`VX`) European-Open Drop and Asian-Session Rebound (and ES-Imbalance-Predicted `VX` Moves)
- market & period the author used: CBOE front-month VIX futures (`VX`, rolled to next-to-delivery on the Monday preceding expiration Wednesday), January 2015 – December 2020 (N = 1,403 days)
- timeframe: overnight (24h session)
- session window (New York time): Asian rebound: 18:00–01:00 ET (notably 21:00–22:00 ET); European-open drop: 02:00–04:00 ET (especially 02:00–03:00 ET)
- inputs needed: **needs data we lack**: intraday VIX futures (`VX`) quotes/bars (and tick-level closing ES signed volume `ES SV_close` 15:15–16:15 ET for the conditional variant); our glossary only has daily VIX close
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Roll front-month `VX` futures on the Monday preceding expiration Wednesday to avoid settlement returns.
  2. Standard 5-hour London–New York offset days (non-5h days excluded in Table A.15).
  3. Unconditional clock rule, or conditioned on `ES SV_close` (15:15–16:15 ET): negative ES closing signed volume predicts negative `VX` returns at 02:00–03:00 ET (positive slope `beta_{ES_SV} = +4.83`, t=2.27).
- trigger and direction: (a) Short `VX` futures during 02:00–03:00 ET (or 02:00–04:00 ET); (b) Long `VX` futures during 18:00–01:00 ET (notably 21:00–22:00 ET).
- entry price / time rule: Enter `VX` at 02:00 ET (short) or 18:00 ET / 21:00 ET (long).
- stop rule: not given
- target / exit rule: Exit at end of clock window.
- time exit: 03:00 ET (or 04:00 ET) for short; 01:00 ET (or 22:00 ET) for long.
- variants the author gives: Conditional `VX` regression on `ES SV_close` and `VX SV_close` (Table A.15 Panel (c), p. 27): `ES SV_close` significantly predicts `VX` returns in 20:00–21:00 (+5.42, t=2.12), 21:00–22:00 (+5.14, t=2.39), and 02:00–03:00 ET (+4.83, t=2.27).
- author's stated results (label as claims; numbers, sample size, years): Author claims (2015–2020, N=1,403, Appendix pp. 12–13 & Table A.15 p. 27): Unconditional `VX` hourly mean returns are -11.41 bps (t=-7.58) in 02:00–03:00 ET and -6.27 bps (t=-1.57) in 03:00–04:00 ET (totaling ~-50% p.a. over 02:00–04:00 ET); Asian hours 18:00–01:00 ET earn ~+50% p.a., led by 21:00–22:00 ET at +4.37 bps (t=2.15).
- inferred numbers: none
- ambiguities: Entirely requires intraday `VX` futures data (`needs data we lack`).

---

## 2. Bondarenko & Muravyev — *Market Return Around the Clock: A Puzzle* (NFA 2020 WP / JFQA 2023)

### PAPER-ON-09
- source: Bondarenko & Muravyev, "Market Return Around the Clock: A Puzzle", NFA 2020 Working Paper (March 29, 2020; published JFQA 2023) | page(s) or section: Sections 1 (pp. 1–2), 3.2 (pp. 15–17), 4 (p. 19), 5.1 (pp. 22–23), Table 1 (p. 34), Table 4 (p. 37), Table 5 (p. 38), Table 6 (p. 39)
- name: Unconditional 4-Hour "EU-open" Long Window (23:30–03:30 ET)
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 2004 – December 2018 (3,649 trading days; extended 1998–2018 sample in Appendix Table A.3)
- timeframe: overnight (24h session)
- session window (New York time): Entry 23:30 ET (day t-1), exit 03:30 ET (day t); second-half concentration variant: 01:30–03:30 ET (all times in New York Eastern Time, aligned to European clock across DST)
- inputs needed: ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Trade every CME trading day during the 4-hour European-open window (23:30–03:30 ET, corresponding to 04:30–08:30 UK / 05:30–09:30 CET during standard 5-hour US–UK offset).
  2. DST alignment (Section 5.1, pp. 22–23): The pattern is fixed in European local time (not Asian time); during the brief ~4 weeks/year when U.S. DST is active and European DST is not (3 weeks in March, 1 week in November), European open occurs 1 hour later in NY time (authors exclude these 4 weeks from DST tests).
  3. No additional filter in the baseline strategy (also positive across all 5 weekdays and all 12 calendar months, Table 5 p. 38).
- trigger and direction: Unconditional long ES futures from 23:30 ET to 03:30 ET.
- entry price / time rule: Buy ES at 23:30 ET (trade-implied mid/last pre-cost; best ask paying full 1-tick spread post-cost).
- stop rule: not given
- target / exit rule: Exit at end of 4-hour window.
- time exit: Sell ES at 03:30 ET (best bid post-cost).
- variants the author gives: (a) Second half of window 01:30–03:30 ET (accounts for 5.4% p.a. of the 7.6% p.a. total, p. 15); (b) Weekday-only (Tue–Fri, excluding Monday post-weekend session where return is lower: 4.83% p.a. t=1.63 on Mon vs 8.51%–9.64% Tue–Thu and 6.02% Fri, Table 5A p. 38); (c) Holding cash / flat during the remaining 20 hours (18:00–23:30 + 03:30–16:15 ET), which averaged -0.80% p.a. (t=-0.17, Sharpe -0.05).
- author's stated results (label as claims; numbers, sample size, years): Author claims (2004–2018, 15 years, Table 1 p. 34, Table 4 p. 37, Table 6 p. 39): Annualized log return (`period return * 252`) during 23:30–03:30 ET = +7.60% p.a. (HAC t=6.35), sdev 4.55%, Sharpe 1.67, skew +1.64, max drawdown 7.96% (vs Rest of Day -0.80% p.a., t=-0.17, sdev 17.79%, Sharpe -0.05, max drawdown 66.40%; Entire Day +6.80% p.a., Sharpe 0.36). Positive in all 15/15 individual years (min +2.25% in 2017, max +16.24% in 2009; +9.80% in 2008, Table 4 p. 37). Table 6 trading strategy: Baseline pre-cost = +7.56% p.a., sdev 4.59%, Sharpe 1.65, t=6.27; post-cost (paying full 1-tick bid-ask spread, ~1.56 bps round-trip) = +3.16% p.a., sdev 4.59%, Sharpe 0.69, t=2.62. (Single short quote from this paper: "EU-open", p. 1.)
- inferred numbers: none
- ambiguities: Authors write "EST" in labels (e.g., Fig. 1, Table 1) but explain on p. 22 (fn. 17) that NY observes DST in sync with Europe for ~48 weeks/year and that the pattern tracks European local time; coders must decide whether to hold clock time fixed at 23:30–03:30 NY local time or shift +1h during the 3–4 US/EU DST mismatch weeks. Table 1 caption prints 7.42% in example text while the table body prints 7.60% (Table 6 prints 7.56%).

### PAPER-ON-10
- source: Bondarenko & Muravyev, "Market Return Around the Clock: A Puzzle", NFA 2020 Working Paper (March 29, 2020; published JFQA 2023) | page(s) or section: Sections 4 (pp. 19–20), 5.2 (pp. 25–26), 5.3 (p. 27), Table 6 (p. 39), Table 7 (p. 40)
- name: Conditional EU-Open Long (Filtered by Prior U.S. Return, VIX Shock vs 5-Day Avg, Pre-EU Asian Volatility/Volume, and Weekday)
- market & period the author used: CME S&P 500 E-mini futures (`ES`) and CBOE VIX, January 2004 – December 2018 (N = 3,640–3,649 trading days)
- timeframe: overnight (24h session)
- session window (New York time): Predictor measurement: prior U.S. session return and VIX close at 16:00/16:15 ET (day t-1), plus pre-EU Asian session 18:00–23:30 ET; trade entry 23:30 ET, exit 03:30 ET
- inputs needed: ES futures 1-minute, full 24-hour session (for prior U.S. return and 18:00–23:30 ET Asian realized volatility); VIX daily close (for VIX level and VIX relative to 5-day moving average); **partial data gap (`needs data we lack` for one predictor)**: `Volume Asia` (18:00–23:30 ET ES contract volume) is not listed in our glossary (`ES_O/H/L/C per minute`), and macro-sentiment controls in Table 7 col [2] (TED spread, Sentix, AAII, UofM) are not in our glossary. All price/volatility/VIX/weekday predictors ARE available in our glossary.
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Prior to 23:30 ET, compute ex-ante predictors of the upcoming 23:30–03:30 ET EU-open return from predictive regression:
     - Prior U.S. session return (lower/negative prior U.S. return -> higher expected EU-open return; text p. 19).
     - `VIX Shock`: prior U.S. close VIX relative to its 5-day moving average (higher -> higher expected EU-open return; Table 7 col [6]).
     - `Volat. Asia`: realized volatility during pre-EU-open Asian session 18:00–23:30 ET (higher -> higher expected EU-open return; Table 7 col [4]).
     - `Volume Asia`: trading volume during pre-EU-open Asian session 18:00–23:30 ET (higher -> higher expected EU-open return; Table 7 col [5]).
     - Optional Table 7 predictors: prior close `VIX` level (positive, col [1]), `Weekend` dummy for Monday EU-open (negative, col [2]).
  2. Trade ONLY on days in the top quantile of predicted expected EU-open return (text pp. 19–20 states top 50% of days; Table 6 caption p. 39 states top 30% of days), allocating equal capital on each active day and staying in cash on skipped days.
- trigger and direction: Long ES futures from 23:30 ET to 03:30 ET when predicted EU-open return exceeds the top-half (or top-30%) threshold; flat otherwise.
- entry price / time rule: Buy ES at 23:30 ET (best ask post-cost).
- stop rule: not given
- target / exit rule: Exit at end of 4-hour EU-open window.
- time exit: Sell ES at 03:30 ET (best bid post-cost).
- variants the author gives: Univariate filters testable without Asian volume (Table 7, p. 40): (a) High `VIX Shock` (VIX close vs 5-day avg; slope +0.13, t=4.08, R²=3.32%); (b) High `Volat. Asia` (18:00–23:30 ET realized volatility; slope +0.11, t=3.04, R²=2.44%); (c) High `VIX` level (slope +0.066, t=2.37, R²=0.79%); (d) Exclude Mondays (`Weekend` dummy = -0.08, t=-2.60 in col [2]; also p. 27 reports weekend EU-open gain +5.2% vs weekday +8.2%, diff t=2.3).
- author's stated results (label as claims; numbers, sample size, years): Author claims (2004–2018, Table 6 p. 39 & pp. 19–20): The 3-predictor regression achieves in-sample R² = 7.9% (and slightly lower out-of-sample R²). Conditional strategy earns pre-cost annualized return = +7.44% p.a., sdev 3.84%, Sharpe 1.94, t=7.38 (skipped days average only +0.12% p.a.); post-cost (full 1-tick spread) annualized return = +5.30% p.a., sdev 3.82%, Sharpe 1.39, t=5.29. Univariate Table 7 regressions (standardized/scaled slopes, N=3,640–3,649): `VIX Shock` +0.13 (t=4.08, R²=3.32%), `Volume Asia` +0.13 (t=3.46, R²=3.25%), `Volat. Asia` +0.11 (t=3.04, R²=2.44%), `VIX` +0.066 (t=2.37, R²=0.79%), `Ret Asia` -0.06 (t=-1.04, insignificant), `Weekend` -0.08 (t=-2.60).
- inferred numbers: none
- ambiguities: Significant internal discrepancy in source between Section 4 text (pp. 19–20: "trades on half [50%] of all days" using prior U.S. return, VIX shock, and Asian volume) and Table 6 caption (p. 39: "trades on 30% of days" using Asian volatility, Asian volume, and prior U.S. session return). Exact rolling/expanding estimation window for out-of-sample regression weights is not specified, nor is the exact scaling of Table 7 regressors (appears standardized by SD). `Volume Asia` requires ES 1-minute volume (`needs data we lack`).

### PAPER-ON-11
- source: Bondarenko & Muravyev, "Market Return Around the Clock: A Puzzle", NFA 2020 Working Paper (March 29, 2020; published JFQA 2023) | page(s) or section: Sections 3.2 (p. 15), 5.3 (p. 28), Figure 1 (p. 1), Figure 3 (p. 42)
- name: Late-Day Pre-Close Surge (14:00–16:15 ET) and Post-Close Reversal (16:15–18:00 ET)
- market & period the author used: CME S&P 500 E-mini futures (`ES`), January 2004 – December 2018
- timeframe: intraday / overnight (24h session)
- session window (New York time): Pre-close surge: 14:00–16:15 ET; Post-close reversal: 16:15–18:00 ET (across the post-close/Globex reopen gap)
- inputs needed: ES futures 1-minute, full 24-hour session (ES_O/H/L/C per minute)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Unconditional clock-time pattern across regular CME trading days.
  2. Note: 16:15–18:00 ET encompasses CME's post-close halt/maintenance window (historically closed 16:15–16:30 and 17:15/17:30–18:00, and 17:00–18:00 by 2020).
- trigger and direction: (a) Long ES from 14:00 to 16:15 ET; (b) Short ES from 16:15 ET to 18:00 ET reopen.
- entry price / time rule: Enter at 14:00 ET (long) or 16:15 ET (short).
- stop rule: not given
- target / exit rule: Exit at end of clock window.
- time exit: Exit at 16:15 ET (long) or 18:00 ET (short).
- variants the author gives: none
- author's stated results (label as claims; numbers, sample size, years): Author claims (2004–2018, pp. 15 & 28): During 14:00–16:15 ET, cumulative annualized ES return rises by +4% p.a. (from 6% to 10%, p. 28), which the authors explicitly note is NOT statistically significant due to high late-day volatility (p. 15). Between 16:15 ET close and 18:00 ET reopen, the pre-close rise reverses with an average return of -2.8% p.a. (p. 15; t-statistic not reported in text).
- inferred numbers: none
- ambiguities: Execution across 16:15–18:00 ET crosses the Globex maintenance break and low-liquidity reopen at 18:00 ET; authors do not report separate t-stats or after-cost returns for these two windows.

### PAPER-ON-12
- source: Bondarenko & Muravyev, "Market Return Around the Clock: A Puzzle", NFA 2020 Working Paper (March 29, 2020; published JFQA 2023) | page(s) or section: Section 5.2 (pp. 26–27), Table 8 (p. 41), Figures 12–13 (pp. 51–52)
- name: VIX Futures (`VX`) Around-the-Clock Cycle (Long Asia 18:00–23:30 ET, Short EU-Open 23:30–03:30 ET, Short U.S. Close 14:00–16:15 ET)
- market & period the author used: CBOE VIX futures (`VX`, front-month), June 22, 2014 – December 2018 (when 24-hour trading in VX began, p. 26)
- timeframe: overnight (24h session) / intraday
- session window (New York time): Asia pre-EU-open: 18:00–23:30 ET; EU-open: 23:30–03:30 ET; U.S. close: 14:00–16:15 ET
- inputs needed: **needs data we lack**: intraday VIX futures (`VX`) 1-minute bars/quotes (our glossary only has daily VIX close)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Unconditional clock-time partition of the 24-hour `VX` trading day into four windows: 18:00–23:30, 23:30–03:30, 03:30–14:00, and 14:00–16:15 ET.
- trigger and direction: (a) Long `VX` 18:00–23:30 ET; (b) Short `VX` 23:30–03:30 ET; (c) Short `VX` 14:00–16:15 ET.
- entry price / time rule: Enter `VX` at start of respective window (18:00, 23:30, or 14:00 ET).
- stop rule: not given
- target / exit rule: Exit at end of respective window.
- time exit: 23:30 ET, 03:30 ET, or 16:15 ET.
- variants the author gives: Post-EU-open window 03:30–14:00 ET (-21.39% p.a., t=-0.88, insignificant).
- author's stated results (label as claims; numbers, sample size, years): Author claims (2014–2018, Table 8 p. 41, annualized log returns = period return * 252): Asia pre-EU-open (18:00–23:30 ET) = +37.47% p.a. (t=2.69, sdev 28.26%, Sharpe 1.33); EU-open (23:30–03:30 ET) = -46.26% p.a. (t=-5.20, sdev 18.04%, Sharpe -2.56); U.S. close (14:00–16:15 ET) = -50.83% p.a. (t=-2.20, sdev 46.90%, Sharpe -1.08); Total day (18:00–16:15 ET) = -81.01% p.a. (t=-2.17, Sharpe -1.07).
- inferred numbers: none
- ambiguities: Transaction costs for `VX` futures are not evaluated in Table 8, and intraday `VX` data is unavailable in our dataset (`needs data we lack`).

---

## 3. Lou, Polk & Skouras — *A Tug of War: Overnight Versus Intraday Expected Returns* (JFE 2019)

### PAPER-ON-13
- source: Lou, Polk & Skouras, "A Tug of War: Overnight Versus Intraday Expected Returns", JFE (2019), LSE accepted manuscript | page(s) or section: Sections 3 (pp. 7–8; PDF pp. 10–11), 4.2 (p. 12; PDF p. 15), Table II (PDF p. 39)
- name: Aggregate U.S. Equity Market Overnight vs Intraday Return Split (VWAP Opening Price Definition)
- market & period the author used: Value-weighted CRSP U.S. equity index (NYSE/AMEX/NASDAQ matched to TAQ, excluding price < $5 and bottom NYSE size quintile for cross-sectional tables), 1993–2013
- timeframe: overnight (24h session) / intraday
- session window (New York time): Overnight: entry at 16:00 ET close (day t-1), exit at 09:30–10:00 ET VWAP (day t); Intraday: entry at 09:30–10:00 ET VWAP, exit at 16:00 ET close
- inputs needed: RTH minute bars SPY 2016–2025 (09:30–16:00 NY, open/high/low/close/volume per minute to compute 09:30–10:00 VWAP and 16:00 close) and Daily bars SPY (for dividend-adjusted close-to-close return)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute intraday return `r_intraday,s = P_close,s / P_open,s - 1` where `P_open,s` is the volume-weighted average price (VWAP) over 09:30–10:00 ET (which captures 14.25% of daily dollar volume, p. 7).
  2. Impute overnight return `r_overnight,s = (1 + r_close_to_close,s) / (1 + r_intraday,s) - 1`, attributing dividend/split adjustments to the overnight leg.
  3. Unconditional daily holding of the market portfolio during the overnight leg (vs intraday leg).
- trigger and direction: Unconditional long U.S. equity market overnight (16:00 ET close to next-day 09:30–10:00 ET VWAP).
- entry price / time rule: Buy at 16:00 ET close (day t-1).
- stop rule: not given
- target / exit rule: Exit at next-day 09:30–10:00 ET VWAP.
- time exit: 09:30–10:00 ET VWAP (day t).
- variants the author gives: Footnote 8 (p. 7) states results are robust to replacing 09:30–10:00 VWAP with (a) CRSP open price, (b) first TAQ trade price, or (c) midpoint of quoted bid-ask spread at open.
- author's stated results (label as claims; numbers, sample size, years): Author claims (1993–2013, Table II PDF p. 39 & p. 12): Value-weight CRSP market index earns an average monthly excess return of +0.55%/month overnight (t=3.62, 12-lag serial-correlation-adjusted SE) vs +0.38%/month intraday (t=1.87); roughly 60% of the equity premium accrues overnight and 40% intraday.
- inferred numbers: none
- ambiguities: Authors measure aggregate CRSP value-weight index (not SPY specifically), and executing literally at the 09:30–10:00 ET VWAP requires spreading execution across the first 30 minutes rather than a single bar open.

### PAPER-ON-14
- source: Lou, Polk & Skouras, "A Tug of War: Overnight Versus Intraday Expected Returns", JFE (2019), LSE accepted manuscript | page(s) or section: Section 4.2 (p. 14; PDF p. 17), Table III Panels A & B (PDF pp. 40–41)
- name: Overnight-Only Execution of Time-Series Momentum (TSMOM) on Equity Index Futures
- market & period the author used: 22 international equity index front-month futures (including CME S&P 500 E-mini starting September 10, 1997), 1996–2016 (TRTH data)
- timeframe: overnight (24h session) / multi-day signal (monthly rebalancing)
- session window (New York time): Overnight leg: entry at 30-minute VWAP centered on the afternoon busiest minute ("close", ~16:00 ET for ES), exit at 30-minute VWAP centered on the morning busiest minute ("open", ~09:30 ET for ES)
- inputs needed: Daily bars SPY / ES futures 1-minute (for single-index S&P 500 variant: trailing 12-month return sign and daily open/close 30-min VWAP); **needs data we lack for the full 22-index global portfolio** (21 non-U.S. equity index futures and ES 1-min trade volume for exact VWAP)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Construct the Moskowitz, Ooi, and Pedersen (2012) time-series momentum signal for each equity index (sign of trailing 12-month excess return, volatility-scaled, rebalanced monthly).
  2. Define daily "open" as the 30-minute VWAP centered on the morning (pre-noon) minute with highest cumulative trade count, and "close" as the 30-minute VWAP centered on the afternoon (post-noon) minute with highest trade count.
  3. Hold the TSMOM directional position (long if past 12-month return > 0, short if < 0) ONLY during the overnight period (close day t-1 to open day t); stay flat during the intraday period (open day t to close day t).
- trigger and direction: Follow TSMOM sign (long or short) overnight only; flat intraday.
- entry price / time rule: Enter at daily close (30-min VWAP centered on busiest post-noon minute, ~16:00 ET for ES).
- stop rule: not given
- target / exit rule: Exit at next-day open (30-min VWAP centered on busiest pre-noon minute, ~09:30 ET for ES).
- time exit: Daily open (~09:30 ET for ES), re-entered each afternoon close while the monthly TSMOM signal remains active.
- variants the author gives: Compare Close-to-Close TSMOM vs Overnight-only TSMOM vs Intraday-only TSMOM (Table III Panel A).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1996–2016, 22 equity index futures, Table III Panel A PDF p. 40): Close-to-close TSMOM earns raw +0.81%/month (t=1.39), CAPM alpha +1.29% (t=2.04), stdev 7.30%, skew -0.491. **Overnight-only TSMOM** earns raw +1.10%/month (t=2.67), CAPM alpha +1.40% (t=3.24), 3-factor alpha +1.42% (t=3.18), 4-factor alpha +1.54% (t=3.64), stdev 4.24%, skew +0.178. **Intraday-only TSMOM** earns raw -0.29%/month (t=-0.78), CAPM alpha -0.10% (t=-0.24), stdev 4.85%, skew -2.767 (100% of TSMOM profits accrue overnight and all negative skewness occurs intraday).
- inferred numbers: Trailing 12-month lookback and volatility scaling are referenced by citation to Moskowitz, Ooi & Pedersen (2012) rather than restated equation-by-equation in Table III `[inferred from MOP 2012 citation on p. 14]`.
- ambiguities: Table III reports the 22-country pooled portfolio only, not S&P 500 E-mini standalone (`needs data we lack` for exact 22-country replication; single-index ES/SPY adaptation is testable on our data). Also omits transaction costs from daily close/open round-trips.

### PAPER-ON-15
- source: Lou, Polk & Skouras, "A Tug of War: Overnight Versus Intraday Expected Returns", JFE (2019), LSE accepted manuscript | page(s) or section: Section 4.1 (pp. 9–11; PDF pp. 12–14), Table I (PDF p. 38), Figure 2 (PDF p. 51)
- name: Cross-Sectional Overnight and Intraday Return Persistence and Cross-Period Reversal
- market & period the author used: CRSP–TAQ U.S. common stocks (price >= $5, excluding bottom NYSE size quintile), 1993–2013 (plus 9 international equity markets)
- timeframe: overnight (24h session) / intraday / multi-day (monthly sort, daily session execution)
- session window (New York time): Overnight leg: 16:00 ET close (t-1) to 09:30–10:00 ET VWAP (t); Intraday leg: 09:30–10:00 ET VWAP (t) to 16:00 ET close (t)
- inputs needed: **needs data we lack**: cross-sectional panel of individual U.S. stocks (CRSP + TAQ 09:30–10:00 VWAP, close, market cap, share price)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Exclude stocks with share price < $5 or in the bottom NYSE market-cap quintile.
  2. At the end of each month, sort stocks into value-weighted deciles by either (A) cumulative lagged 1-month overnight return, or (B) cumulative lagged 1-month intraday return.
  3. Form zero-cost Decile 10 (winners) minus Decile 1 (losers) portfolios held for the next month.
- trigger and direction: (a) Sorted on past 1-month overnight return: long D10 / short D1 **overnight** (continuation), and reverse to short D10 / long D1 **intraday** (cross-period reversal); (b) Sorted on past 1-month intraday return: long D10 / short D1 **intraday** (continuation), and reverse to short D10 / long D1 **overnight** (cross-period reversal).
- entry price / time rule: Execute at daily 16:00 ET close and 09:30–10:00 ET VWAP (also verified with open quote midpoint, p. 10).
- stop rule: not given
- target / exit rule: Hold each session leg for the full month, rebalanced monthly.
- time exit: Daily session boundary (open VWAP / 16:00 close); monthly portfolio rebalance.
- variants the author gives: 60-month half-life EWMA of past overnight (`EWMA_NIGHT`) and intraday (`EWMA_DAY`) returns skipping the most recent month (significant up to 5 years in event time, Figure 2 & Appendix Table A2, p. 11).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1993–2013, Table I PDF p. 38 & pp. 9–10): Past 1-month overnight-return D10-D1 earns +3.47%/month excess overnight (t=16.57; 3F alpha +3.47%, t=16.83) and -3.24%/month excess intraday (t=-9.34; 3F alpha -3.02%, t=-9.74); using open quote midpoints instead of VWAP, 3F alphas remain +1.88% overnight (t=8.75) and -1.43% intraday (t=-7.05). Past 1-month intraday-return D10-D1 earns +2.19%/month excess intraday (t=6.72; 3F alpha +2.41%, t=7.70) and -1.81%/month excess overnight (t=-8.44; 3F alpha -1.77%, t=-7.89); using open quote midpoints, 3F alphas are +1.35% intraday (t=4.86) and -0.85% overnight (t=-3.31). (Single short quote from this paper: "tug of war", p. 1.)
- inferred numbers: none
- ambiguities: Pure cross-sectional stock strategy (`needs data we lack`); paper does not test whether SPY/market-level past overnight return predicts future market-level overnight or intraday returns.

### PAPER-ON-16
- source: Lou, Polk & Skouras, "A Tug of War: Overnight Versus Intraday Expected Returns", JFE (2019), LSE accepted manuscript | page(s) or section: Section 4.2 (pp. 12–19; PDF pp. 15–22), Table II (PDF p. 39), Table IV (PDF pp. 42–43)
- name: Cross-Sectional Factor Anomaly Overnight-Only vs Intraday-Only Execution Split
- market & period the author used: CRSP–Compustat–TAQ U.S. stocks (price >= $5, ex bottom NYSE size quintile), 1993–2013
- timeframe: overnight (24h session) / intraday / multi-day (monthly sort)
- session window (New York time): Overnight: 16:00 ET close to 09:30–10:00 ET VWAP; Intraday: 09:30–10:00 ET VWAP to 16:00 ET close
- inputs needed: **needs data we lack**: individual U.S. stock panel (returns, prices, 09:30–10:00 VWAP, market cap, Compustat fundamentals, IBES earnings surprises, SIC industries)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Sort eligible stocks monthly into value-weighted extreme deciles (quintiles for 20 SIC industries `INDMOM`) on each standard characteristic.
  2. Group A (Overnight-accruing anomalies): 12-month price momentum skipping recent month (`MOM`), earnings surprise (`SUE`), 12-month industry momentum (`INDMOM`), 1-month short-term reversal (`STR`, long losers / short winners). Hold ONLY overnight.
  3. Group B (Intraday-accruing anomalies with negative overnight legs): low idiosyncratic volatility (`IVOL`), high profitability (`ROE`), low equity issuance (`ISSUE`), low accruals (`ACCRUALS`), low asset growth (`INV`), low beta (`BETA`), low turnover (`TURNOVER`), value (`BM`), small size (`ME`). Hold ONLY intraday (or reverse overnight for the strongly negative overnight legs).
- trigger and direction: Hold Group A long-short anomalies overnight only; hold Group B long-short anomalies intraday only (and optionally flip Group B overnight where overnight alphas are significantly negative).
- entry price / time rule: Enter/exit at 16:00 ET close and 09:30–10:00 ET VWAP.
- stop rule: not given
- target / exit rule: Daily session close/open execution; monthly rebalancing.
- time exit: Daily session boundary.
- variants the author gives: Multivariate WLS Fama-MacBeth regressions (Table IV, PDF pp. 42–43); pre-1962 U.S. placebo (1927–1962, p. 27) where low institutional ownership makes momentum intraday rather than overnight.
- author's stated results (label as claims; numbers, sample size, years): Author claims (1993–2013, monthly CAPM alphas, Table II PDF p. 39): Group A Overnight vs Intraday: `MOM` +0.98% (t=3.84; overnight Sharpe 0.77 vs CTC 0.31, p. 13) vs -0.02% (t=-0.06); `SUE` +0.56% (t=3.20) vs +0.21% (t=0.70); `INDMOM` +1.07% (t=6.47) vs -0.63% (t=-2.03); `STR` +0.93% (t=4.28) vs -1.05% (t=-3.25). Group B Intraday vs Overnight: `IVOL` +2.48% (t=6.21) vs -1.46% (t=-5.23); `ROE` +1.42% (t=5.58) vs -0.95% (t=-6.25); `ISSUE` +1.13% (t=6.13) vs -0.52% (t=-3.27); `ACCRUALS` +1.10% (t=4.73) vs -0.47% (t=-3.25); `INV` +0.97% (t=4.39) vs -0.28% (t=-2.10); `BETA` +0.70% (t=2.40) vs -0.49% (t=-2.17); `TURNOVER` +0.57% (t=2.58) vs -0.29% (t=-1.98); `BM` +0.48% (t=2.21) vs -0.10% (t=-0.67); `ME` +0.43% (t=1.85) vs +0.11% (t=0.75).
- inferred numbers: none
- ambiguities: Cross-sectional stock panel required (`needs data we lack`); daily round-trip transaction costs are not netted out in Table II.

### PAPER-ON-17
- source: Lou, Polk & Skouras, "A Tug of War: Overnight Versus Intraday Expected Returns", JFE (2019), LSE accepted manuscript | page(s) or section: Section 4.4 (pp. 20–21; PDF pp. 23–24), Table V (PDF p. 44)
- name: Tug-of-War Spread Factor Timing Predictor
- market & period the author used: 11 U.S. long-short equity factor decile portfolios (CRSP–Compustat–TAQ), 1993–2013
- timeframe: multi-day (monthly close-to-close return forecasting)
- session window (New York time): Monthly close-to-close holding period; signal constructed from historical overnight (16:00–VWAP) and intraday (VWAP–16:00) factor return streams
- inputs needed: **needs data we lack**: monthly overnight and intraday returns of the 11 cross-sectional equity factor portfolios (plus short interest & characteristic spread controls)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute 60-month half-life exponentially weighted moving averages `r_overnight,t^EWMA` and `r_intraday,t^EWMA` for strategy `s`.
  2. Define `TugOfWar_t^s = r_overnight,t^EWMA - r_intraday,t^EWMA` for overnight strategies (`MOM`, `STR`), and `r_intraday,t^EWMA - r_overnight,t^EWMA` for intraday strategies (other 9 factors).
  3. Forecast next-month close-to-close factor return `r_{t+1}^s` positively with `TugOfWar_t^s`.
- trigger and direction: Increase exposure to factor `s` in month t+1 when `TugOfWar_t^s` is high (positive predictive slope).
- entry price / time rule: Monthly rebalance at month-end close.
- stop rule: not given
- target / exit rule: Hold 1 month.
- time exit: End of month t+1.
- variants the author gives: Authors note robustness to alternative EWMA half-lives (p. 20).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1993–2013, Table V PDF p. 44 & p. 21): 10 of 11 factors have positive `TugOfWar` slopes, 6 individually significant at 5% (joint p < 0.01): `TURNOVER` 2.098 (t=3.53), `ISSUE` 2.277 (t=2.86), `MOM` 1.967 (t=2.48), `ROE` 1.100 (t=2.47), `STR` 1.402 (t=2.39), `IVOL` 1.207 (t=2.11), `INV` 1.339 (t=1.93). Across the average strategy, a +1 SD increase in `TugOfWar` forecasts +1.01% higher next-month close-to-close return (~18% of monthly return volatility).
- inferred numbers: none
- ambiguities: Cross-sectional factor panels required (`needs data we lack`); paper reports forecasting regressions rather than a standalone thresholded timing rule.

---

## 4. Heston, Korajczyk & Sadka — *Intraday Patterns in the Cross-section of Stock Returns* (JF 2010 / arXiv:1005.3535)

### PAPER-ON-18
- source: Heston, Korajczyk & Sadka, "Intraday Patterns in the Cross-section of Stock Returns", Journal of Finance (2010), arXiv:1005.3535v1 (May 3, 2010) | page(s) or section: Sections I.A (pp. 5–8), I.C–D (pp. 10–12), II.A–C (pp. 12–17), IV.A–D (pp. 20–23)
- name: Cross-Sectional Same-Half-Hour Daily Periodicity Continuation (Lags 1 to 40 Trading Days)
- market & period the author used: 1,715 NYSE common stocks (CRSP share codes 10 and 11) matched to TAQ, January 2001 – December 2005 (post-decimalization; pre-decimalization 1993–1997 and 1997–2000 also compared in Section III.D)
- timeframe: intraday (explicitly excludes overnight returns)
- session window (New York time): All 13 RTH half-hour intervals from 09:30 to 16:00 ET; strongest in opening half-hour (09:30–10:00 ET) and closing half-hour (15:30–16:00 ET)
- inputs needed: **needs data we lack**: cross-sectional panel of individual NYSE / S&P 500 stocks at 30-minute RTH intervals (transaction or quote-midpoint prices); cross-sectional sort subtracts the market return by construction
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Divide RTH (09:30–16:00 ET) into 13 consecutive 30-minute intervals (`k = 13` half-hours = 1 trading day).
  2. For a target half-hour `t`, rank all stocks into equal-weighted deciles based on their return during the EXACT same half-hour interval `d` trading days earlier (`k = 13*d`, for `d = 1, 2, 3, ..., 40` days, i.e., `k = 13, 26, 39, ..., 520`).
  3. Optional liquidity filters (Section II.A, pp. 12–13): exclude share price < $5, or require >= 10 trades per half-hour in prior month, or restrict to S&P 500 constituents (Section IV.D, pp. 22–23).
- trigger and direction: Long top decile (prior same-half-hour winners) and short bottom decile (prior same-half-hour losers) during half-hour `t` (or use as execution timing: buy before / delay selling until after a stock's historically positive half-hour).
- entry price / time rule: Enter at start of target half-hour `t` (transaction prices or bid-to-bid / ask-to-ask / midpoint-to-midpoint quotes).
- stop rule: not given
- target / exit rule: Exit at end of the 30-minute interval.
- time exit: 30 minutes after entry.
- variants the author gives: (a) 5-minute interval grid (78 intervals/day, lags at multiples of 78, Section IV.A p. 20–21); (b) S&P 500 stocks only (Section IV.D pp. 22–23, where closing half-hour 15:30–16:00 ET is 9.61x stronger than mid-day); (c) Small-, medium-, and large-cap terciles (Section II.B pp. 13–15); (d) Quote-midpoint returns (confirming effect is not bid-ask bounce, Section I.B p. 9).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1,715 NYSE stocks, 2001–2005): Lag 13 (Day 1) D10-D1 equal-weighted spread averages +3.01 bps/half-hour (winners +1.66 bps, losers -1.35 bps, p. 8 & p. 10; smallest Fama-MacBeth t-stat across lags 13, 26, 39, 52, 65 is 9.62, p. 7); spreads remain > +1 bp (t > 8.7) through Day 5 and statistically significant through Day 40 (lag 520, p. 8). By time of day (p. 11): Day-1 spread > +11 bps in 09:30–10:00 ET, > +8 bps in 15:30–16:00 ET, and +1.75 bps average across 10:00–15:30 ET; Day-5 (k=65) market-risk-adjusted spread is +4.84 bps in 09:30–10:00 ET and +3.42 bps in 15:30–16:00 ET (p. 16). Excluding price < $5: Day-1 spread = +1.93 bps (t=10.34, p. 13). S&P 500 stocks only (pp. 22–23): Day-1 overall = +2.19 bps, closing half-hour 15:30–16:00 ET = +9.42 bps vs mid-day +0.98 bps. **Post-spread transaction costs (pp. 14–15)**: standalone long-short round-trips lose money across all size terciles (-23.78 bps small, ~-20 bps medium, ~-14 bps large); authors frame value as execution timing saving ~1 effective half-spread. (Single short quote from this paper: "predictable demand for immediacy", p. 23.)
- inferred numbers: none
- ambiguities: Strictly a cross-sectional relative-return stock effect (`needs data we lack`); note Baltussen et al. (2021, Table 4) show that at the aggregate equity index futures level, `r_{LH,t-1}` actually negatively predicts `r_{LH,t}` (opposite sign to HKS individual-stock periodicity).

### PAPER-ON-19
- source: Heston, Korajczyk & Sadka, "Intraday Patterns in the Cross-section of Stock Returns", Journal of Finance (2010), arXiv:1005.3535v1 (May 3, 2010) | page(s) or section: Sections I.B–D (pp. 8–12), II.A–B (pp. 12–15)
- name: Short-Term Intraday Reversal (< 60-Minute Quote-Midpoint Resiliency at Lag 1; Nondaily Lags 1–12 Reversal on Trade Prices)
- market & period the author used: 1,715 NYSE common stocks matched to TAQ, January 2001 – December 2005
- timeframe: intraday (excludes overnight returns)
- session window (New York time): RTH 09:30–16:00 ET (13 half-hour intervals)
- inputs needed: **needs data we lack**: cross-sectional panel of individual NYSE stocks at 30-minute intervals (bid, ask, midpoint, and transaction prices)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Resiliency (non-bid-ask-bounce) rule: Using bid-to-bid, ask-to-ask, or midpoint-to-midpoint 30-minute returns, sort stocks on the immediately preceding half-hour return (`k = 1`, i.e., 30 minutes prior). Reversal is statistically significant ONLY at lag `k = 1` (depth recovers in > 30 min and < 60 min, p. 9).
  2. Transaction-price nondaily rule: Sort stocks into equal-weighted deciles on average transaction return over nondaily lags `k = 1..12` (previous 24h excluding exact lag 13).
- trigger and direction: Contrarian reversal — long prior losers (Decile 1) and short prior winners (Decile 10) for the next 30-minute interval.
- entry price / time rule: Enter at start of next half-hour interval `t`.
- stop rule: not given
- target / exit rule: Exit after 30 minutes.
- time exit: End of half-hour interval `t`.
- variants the author gives: Nondaily lags Day 2 (`k = 14..25`) through Day 4 remain significant on transaction prices due to bid-ask bounce, but disappear on bid-to-bid / ask-to-ask quotes beyond lag `k = 1` (p. 9).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1,715 NYSE stocks, 2001–2005): On quote midpoints / bid-to-bid / ask-to-ask returns, only lag `k = 1` shows significant negative reversal (exact bps in Figure 3 not reprinted in arXiv text). On transaction prices, Day-1 nondaily (`k = 1..12`) D10-D1 spread = -4.67 bps/half-hour (losers +3.16 bps, winners -1.51 bps, pp. 10 & 12; risk-adjusted -4.65 bps, p. 16); by time of day (p. 11): > -8 bps in 09:30–10:00 ET, -11 bps in 15:30–16:00 ET, -3.74 bps across 10:00–15:30 ET; excluding price < $5: -1.77 bps (t=-8.07, p. 12); S&P 500 stocks only: < 1 bp loss vs -5.58 bps non-S&P 500 (p. 22). Post-spread execution is negative (-25.03 bps for small stocks, p. 14).
- inferred numbers: none
- ambiguities: Cross-sectional individual stock panel required (`needs data we lack`); the arXiv manuscript omits the tables/figures pages, so lag `k = 1` midpoint reversal magnitude is not numerically printed in prose beyond significance.

---

## 5. Lucca & Moench — *The Pre-FOMC Announcement Drift* (NY Fed SR 512 / JF 2015)

### PAPER-ON-20
- source: Lucca & Moench, "The Pre-FOMC Announcement Drift", NY Fed Staff Report No. 512 (published JF 2015) | page(s) or section: Sections 2 (pp. 5–7; PDF pp. 7–9), 3.1–3.2 (pp. 7–11; PDF pp. 9–13), Table 1 (p. 36; PDF p. 38), Table 2 (p. 37; PDF p. 39), Table 3 (p. 38; PDF p. 40)
- name: Unconditional Pre-FOMC Announcement Drift (24-Hour `14:00 T-1 -> 14:00 T` and Overnight-Through-Midday `Close T-1 -> 14:00 T`)
- market & period the author used: S&P 500 index (`SPX`, cum-dividend excess return over 1-month T-bill; also verified on `SPY` & `ES` futures and international indices), September 1994 – March 2011 (131 scheduled FOMC meetings; 1980–2011 = 244 meetings)
- timeframe: overnight (24h session)
- session window (New York time): Primary 24h window: entry 14:00 ET day T-1 (day before scheduled FOMC announcement), exit 14:00 ET day T (15 minutes prior to the ~14:15 ET announcement in 1994–2011); Overnight+morning variant: entry 16:00 ET close day T-1, exit 14:00 ET day T
- inputs needed: RTH minute bars SPY 2016–2025 or ES futures 1-minute (14:00 ET and 16:00 ET prices); **external calendar required (public schedule)**: scheduled FOMC announcement dates and release times (exclude unscheduled inter-meeting announcements)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Day T is a **scheduled** FOMC policy announcement day (~8 meetings per year; unscheduled/inter-meeting announcements excluded; March 26, 1996 morning release excluded, fn. 7 p. 5).
  2. Hold cash on all non-FOMC days.
  3. Exit 15 minutes before the scheduled FOMC statement release so the holding window contains zero announcement information (in 1994–March 2011 announcements occurred at/after ~14:15 ET, never before 14:10 ET, so exit was 14:00 ET; authors note on p. 5 that starting April 2011 announcements moved to 12:30–14:00 ET on press-conference days, and subsequently standardized at 14:00 ET).
- trigger and direction: Long S&P 500 (`SPY` / `ES`) over the 24-hour pre-FOMC window (14:00 ET day T-1 to 14:00 ET day T, or 15 min before scheduled release).
- entry price / time rule: Buy at 14:00 ET on day T-1 (primary), or at 16:00 ET close on day T-1 (overnight-through-midday variant).
- stop rule: not given
- target / exit rule: Exit 15 minutes before the scheduled FOMC release (no reversal documented in the 5 days after, Table 5 p. 11; 14:00–16:00 ET post-announcement return averaged +0.002%).
- time exit: 14:00 ET on day T (in 1994–2011 sample; see ambiguity note for post-2011 14:00 ET release schedule).
- variants the author gives: (a) `2pm T-1 -> 2pm T` (Table 2 col 1–2); (b) `Close T-1 -> 2pm T` (Table 2 col 5, highest Sharpe); (c) `Close T-2 -> 2pm T` (Table 2 col 6); (d) `Close T-1 -> Close T` (Table 2 col 4); (e) Also tested on other U.S. macro releases (NFP, CPI, PPI, GDP, ISM, IP, Claims, Housing Starts, Personal Income — Table 7 p. 42 finds NO statistically significant pre-news drift for any of them).
- author's stated results (label as claims; numbers, sample size, years): Author claims (Sep 1994 – Mar 2011, 131 scheduled meetings, Tables 1–3 pp. 36–38 & pp. 7–10): `2pm T-1 -> 2pm T` mean excess return = +0.488% (+48.8 bps, SE 0.11%, p<0.01; 98 of 131 = 75% positive; sdev 1.215%; trimmed ex top/bottom 1% = +45 bps), annualized excess return 3.89% vs 0.88% on all 4,010 other days (~80% of equity premium in 8 days/yr), annualized Sharpe = 1.14 (`sqrt(8) * mean/sd`). `Close T-1 -> 2pm T` mean = +0.335% (+33.5 bps, SE 0.06%, p<0.01), annualized Sharpe = 1.43. `Close T-2 -> 2pm T` mean = +0.544% (SE 0.14%), Sharpe = 0.98. `Close T-1 -> Close T` mean = +0.330% (SE 0.10%), Sharpe = 0.84. Post-announcement `2pm -> Close T` mean = +0.002% (SE 0.09%, Sharpe = 0.01). Over 1997–2011 (107 meetings, Table 11 p. 46), `2pm-2pm` mean = +0.54% (SE 0.13%). (Single short quote from this paper: "pre-FOMC announcement drift", p. 1.)
- inferred numbers: none
- ambiguities: In the 1994–2011 sample FOMC announcements occurred at ~14:15 ET so "15 minutes before announcement" = 14:00 ET; in our 2016–2025 backtest window FOMC announcements occur at 14:00 ET, so a coder must decide whether to follow the paper's functional rule (`13:45 T-1 -> 13:45 T`, or `Close T-1 -> 13:45 T`) or literal clock times (`14:00 T-1 -> 14:00 T`, which would touch the exact 14:00 ET release minute).

### PAPER-ON-21
- source: Lucca & Moench, "The Pre-FOMC Announcement Drift", NY Fed Staff Report No. 512 (published JF 2015) | page(s) or section: Section 3.8 (pp. 18–19; PDF pp. 20–21), Table 9 (p. 44; PDF p. 46), Table 10 (p. 45; PDF p. 47)
- name: Conditional Pre-FOMC Drift Scaled by Lagged VIX (T-2 Close) and Trailing 8-Meeting Pre-FOMC Moving Average (`MA8`)
- market & period the author used: S&P 500 index (`SPX`) and CBOE VIX, September 1994 – March 2011 (130 meetings, Table 9) and 1980/1990 – March 2011 (161–243 meetings, Table 10)
- timeframe: overnight (24h session)
- session window (New York time): Signal inputs measured at T-2 market close (VIX) and across prior 8 scheduled FOMC meetings (`MA8`); trade entry 14:00 ET day T-1, exit 14:00 ET day T (15 min before release)
- inputs needed: RTH minute bars SPY / ES futures 1-minute; VIX daily close (at T-2 close); scheduled FOMC calendar; **optional yield-curve Slope factor (`needs data we lack`)**: 1–5 year zero-coupon Treasury yield principal component at T-2 close is not in our glossary (VIX and `MA8` ARE available in our glossary)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Day T is a scheduled FOMC announcement day.
  2. Conditioning variable 1 (`VIX`): CBOE VIX closing level two trading days before the scheduled FOMC meeting (`VIX_{T-2}`). Higher `VIX_{T-2}` predicts larger positive pre-FOMC return.
  3. Conditioning variable 2 (`pre-FOMC(MA8)`): Moving average of the pre-FOMC 24-hour returns over the prior 8 scheduled FOMC meetings (~1 year). Higher `MA8` predicts larger positive pre-FOMC return.
  4. Optional conditioning variable 3 (`Slope`, requires Treasury yield data): 2nd PC (slope) of 1–5y zero-coupon Treasury yields at T-2 close (negatively related: flatter/inverted curve predicts larger drift).
- trigger and direction: Long S&P 500 (`SPY` / `ES`) over the pre-FOMC window on scheduled FOMC days, scaled up or filtered when `VIX_{T-2}` is elevated and/or `pre-FOMC(MA8)` is positive/high.
- entry price / time rule: Buy at 14:00 ET day T-1 (or 15 min before release on T-1).
- stop rule: not given
- target / exit rule: Exit 15 minutes before the scheduled FOMC announcement.
- time exit: 14:00 ET day T (or 13:45 ET for post-2011 14:00 ET announcements).
- variants the author gives: Univariate `VIX_{T-2}` (col 5), univariate `pre-FOMC(MA8)` (col 7), joint `VIX + MA8 + Slope` (col 8). NBER recession dummy (+0.62%, SE 0.33%, p<0.10 in 1994–2011, insignificant in 1980–2011), IP growth, CPI, tightening/easing dummies, and ex-post monetary policy surprises are insignificant.
- author's stated results (label as claims; numbers, sample size, years): Author claims (1994–2011, 130 meetings, standardized regressors, Table 9 p. 44 & p. 18): Univariate `VIX_{T-2}` slope = +0.31% (+31 bps per 1-SD higher VIX, SE 0.08%, p<0.01, Adj R² = 10%); univariate `pre-FOMC(MA8)` slope = +0.28% (+28 bps per 1-SD, SE 0.08%, p<0.01, Adj R² = 8%); univariate Treasury `Slope` = -0.19% (SE 0.10%, p<0.10). Joint regression (col 8): `VIX` +0.26% (SE 0.10%, p<0.01), `MA8` +0.17% (SE 0.08%, p<0.05), `Slope` -0.23% (SE 0.08%, p<0.01), Adj R² = 18%. Longer sample (Table 10 p. 45): `VIX` (1990–2011, N=161) = +0.26% (SE 0.08%, p<0.01, Adj R² = 8%); `MA8` (1980–2011, N=243) = +0.18% (SE 0.06%, p<0.01, Adj R² = 3%).
- inferred numbers: none
- ambiguities: Authors estimate predictive regressions with standardized regressors rather than specifying a discrete cutoff threshold (e.g., VIX > median or MA8 > 0) for binary trade entry.

---

## 6. Baltussen, Da, Lammers & Martens — *Hedging Demand and Market Intraday Momentum* (JFE 142, 2021)

### PAPER-ON-22
- source: Baltussen, Da, Lammers & Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics 142 (2021), pp. 377–403 | page(s) or section: Sections 1 (p. 378), 2 (p. 381), 3 (pp. 382–388), Table 6 (p. 387), Table 12 (p. 394), Table A1 (p. 395), Table B1 (p. 397)
- name: Market Intraday Momentum — Rest-of-Day Return (`r_ROD`) Predicting Last Half-Hour (`r_LH` 15:30–16:00 ET)
- market & period the author used: S&P 500 futures (`SP`/`ES`, April 23, 1982 – May 1, 2020, 9,535 days; plus 16 other global equity index futures, 1974–2020)
- timeframe: intraday (using overnight + intraday cumulative signal `r_ROD`)
- session window (New York time): Signal `r_ROD`: prior cash close 16:00 ET (day t-1) to 15:30 ET (day t) [= `ON` (16:00–09:30) + `FH` (09:30–10:00) + `M` (10:00–15:00) + `SLH` (15:00–15:30)]; Trade entry 15:30 ET, exit 16:00 ET (`r_LH`)
- inputs needed: RTH minute bars SPY 2016–2025 (09:30–16:00 NY) or ES futures 1-minute (09:30–16:00 NY); daily close at 16:00 ET
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Regular full trading day (exclude holidays, early-close days such as Memorial Day / half-days, and days with total volume < 100 contracts, p. 381).
  2. Compute `r_ROD` = return from day t-1 16:00 ET close to day t 15:30 ET.
  3. Primary timing rule `eta(r_ROD)`: trade every day based on `sign(r_ROD)`.
  4. Confirmation variant `eta(r_ONFH, r_ROD)`: compute `r_ONFH` (day t-1 16:00 ET close to day t 10:00 ET) and trade ONLY when `sign(r_ONFH) == sign(r_ROD)`; stay flat when signs disagree.
- trigger and direction: For `eta(r_ROD)`: long ES/SPY at 15:30 ET if `r_ROD > 0`, short if `r_ROD < 0`. For `eta(r_ONFH, r_ROD)`: long if BOTH `r_ONFH > 0` and `r_ROD > 0`, short if BOTH `< 0`, flat otherwise.
- entry price / time rule: Enter at 15:30 ET (1-minute bar close/open).
- stop rule: not given
- target / exit rule: Exit at cash equity close (16:00 ET — Table 12 p. 394 shows predictability does NOT extend beyond 16:00 ET to 16:15 ET).
- time exit: 16:00 ET (exact 30-minute hold; also tested on 15:45–16:00 ET and 15:55–16:00 ET in Table 12).
- variants the author gives: (a) `eta(r_ONFH)` using only 16:00 T-1 to 10:00 T return (Table 6); (b) Last 15 minutes 15:45–16:00 ET and last 5 minutes 15:55–16:00 ET on S&P 500 (Table 12 Panel A, p. 394); (c) Multivariate `r_ONFH` + `r_M` + `r_SLH` regression where `r_SLH` (15:00–15:30 ET) has the largest slope (12.39% on ES, Table B1 p. 397).
- author's stated results (label as claims; numbers, sample size, years): Author claims: For **S&P 500 futures (`ES`, 1982–2020, N=9,535, Table B1 Panel B p. 397)**: univariate `r_ROD -> r_LH` slope = +6.18% (Newey-West t=4.97, p<0.01), in-sample Adj R² = 3.41%, out-of-sample `R²_OOS = +2.29%` (p<0.01); univariate `r_ONFH -> r_LH` slope = +5.24% (t=3.38), R² = 0.98%, `R²_OOS = -1.68%`; multivariate `(r_ONFH, r_M, r_SLH)` slopes = (+4.81% t=3.25, +6.06% t=2.48, +12.39% t=3.49), R² = 3.74%, `R²_OOS = +1.21%` (p<0.01). In Table 12 Panel A (S&P 500 16:00 close, 1982–2020, p. 394): `r_ROD` predicts 15:30–16:00 (+5.98%, t=4.78, R²=3.28%), 15:45–16:00 (+2.83%, t=3.99, R²=1.81%), and 15:55–16:00 (+1.94%, t=5.03, R²=2.65%). For equal-weighted 17-equity-futures portfolio (Table 6 Panel A p. 387, pre-cost): `eta(r_ROD)` = +6.86% p.a., std 3.96%, Sharpe 1.73, hit rate 55%; `eta(r_ONFH, r_ROD)` = +5.47% p.a., std 3.42%, Sharpe 1.60, hit rate 61%; `eta(r_ONFH)` = +4.21% p.a., std 3.95%, Sharpe 1.07, hit rate 55% (vs Always Long 15:30–16:00 = +0.44% p.a., Sharpe 0.11). (Single short quote from this paper: "market intraday momentum", p. 377.)
- inferred numbers: none
- ambiguities: Table 6 reports Sharpe ratios for the 1/N portfolio of 17 global equity index futures rather than ES standalone (ES standalone regression statistics are in Table B1 and Table 12). Table 6 does not deduct bid-ask transaction costs.

### PAPER-ON-23
- source: Baltussen, Da, Lammers & Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics 142 (2021), pp. 377–403 | page(s) or section: Section 4.3 (pp. 391–392), Table 10 (p. 392)
- name: Intraday Large-Jump Continuation to the Market Close (and Last Half-Hour)
- market & period the author used: 17 global equity index futures (including S&P 500 `ES`), December 1974 – May 2020 (pooled regression)
- timeframe: intraday (using cumulative return from prior close 16:00 ET)
- session window (New York time): Monitoring each RTH half-hour interval 09:30–15:30 ET; entry after jump half-hour (or at 15:30 ET), exit at 16:00 ET
- inputs needed: RTH minute bars SPY 2016–2025 or ES futures 1-minute; historical daily close-to-close return distribution for 10th/90th percentile thresholds
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. At the end of each intraday half-hour interval, compute the cumulative return from day t-1 close (16:00 ET) to that half-hour end.
  2. A "jump" occurs when this cumulative return falls below the 10th percentile (downside jump) or exceeds the 90th percentile (upside jump) of the asset's daily return distribution (authors verify robustness using 5%/95% and 2.5%/97.5% percentiles, p. 391).
- trigger and direction: Trade in the direction of the cumulative jump return (long after an upside jump > 90th percentile; short after a downside jump < 10th percentile), holding from post-jump to 16:00 ET close (or specifically during 15:30–16:00 ET `r_LH`).
- entry price / time rule: Enter at the end of the jump half-hour (for `r_Post_jump`), or at 15:30 ET (for `r_LH`).
- stop rule: not given
- target / exit rule: Exit at 16:00 ET cash market close.
- time exit: 16:00 ET.
- variants the author gives: 5%/95% and 2.5%/97.5% jump percentile thresholds (p. 391); sub-window split between `r_Post_jump_to_SLH` (post-jump to 15:30 ET, weaker/insignificant for equities) and `r_LH` (15:30–16:00 ET, where most of the continuation occurs).
- author's stated results (label as claims; numbers, sample size, years): Author claims (17 equity index futures pooled, 1974–2020, Table 10 p. 392): Regressing post-jump returns on cumulative return from prior close to jump yields: `r_Post_jump` (post-jump to 16:00 ET) slope = +6.74% (t=5.03, p<0.01, Adj R²=1.83%); `r_Post_jump_to_SLH` slope = +1.50% (t=1.40, R²=0.14%, insignificant); `r_LH` (15:30–16:00 ET) slope = +5.16% (t=7.51, p<0.01, Adj R²=4.96%).
- inferred numbers: none
- ambiguities: Paper uses full-sample percentiles of daily returns to define the 10th/90th jump thresholds (p. 391); a causal live backtest must use an expanding or rolling historical percentile window to avoid look-ahead bias. If multiple half-hours on the same day cross the threshold, the table caption ("each daily half hour in which...") implies multiple observations per jump day; a trading rule must specify acting on the first crossing or entering at 15:30 ET.

### PAPER-ON-24
- source: Baltussen, Da, Lammers & Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics 142 (2021), pp. 377–403 | page(s) or section: Sections 3.3 (p. 385), 4.4 (pp. 392–393), Table 4 (p. 386), Table 11 & Figure 5 (p. 393)
- name: Last-Half-Hour (`r_LH`) Multi-Day Reversal Over Next 1–3 Days and Next-Day Last-Half-Hour Reversal
- market & period the author used: 17 global equity index futures (including S&P 500 `ES`), December 1974 – May 2020 (pooled regressions)
- timeframe: multi-day (1–3 trading days) and intraday (`r_{LH,t-1} -> r_{LH,t}`)
- session window (New York time): Signal: last half-hour return `r_{LH,t}` (15:30–16:00 ET on day t); Multi-day reversal hold: 16:00 ET day t to 16:00 ET day t+1, t+2, or t+3; Next-day close reversal hold: 15:30–16:00 ET on day t+1
- inputs needed: RTH minute bars SPY 2016–2025 or ES futures 1-minute (15:30 ET and 16:00 ET prices)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Compute today's last half-hour return `r_{LH,t}` from 15:30 ET to 16:00 ET.
  2. Reversal direction is strictly opposite to `r_{LH,t}` (hedging-induced price impact at the close reverts over subsequent days).
- trigger and direction: (a) Multi-day fade: short at 16:00 ET day t if `r_{LH,t} > 0` (long if `r_{LH,t} < 0`), holding for 1, 2, or 3 trading days (strongest over 2 days); (b) Next-day closing-half-hour fade: short 15:30–16:00 ET on day t+1 if `r_{LH,t} > 0` (long if `r_{LH,t} < 0`), controlling for day t+1 `r_ROD`.
- entry price / time rule: Enter at 16:00 ET day t (multi-day reversal) or 15:30 ET day t+1 (next-day last-half-hour reversal).
- stop rule: not given
- target / exit rule: Exit at fixed multi-day close (t+1, t+2, or t+3 16:00 ET) or at 16:00 ET day t+1.
- time exit: 16:00 ET on day t+1, t+2, or t+3 (multi-day fade); 16:00 ET on day t+1 (next-day `r_LH` fade).
- variants the author gives: 1-day (`r_{t+1}`), 2-day (`r_{t+2}`), and 3-day (`r_{t+3}`) close-to-close horizons (Table 11); also Figure 5 traces progressive cumulative reversal from `r_ROD` through close t+3.
- author's stated results (label as claims; numbers, sample size, years): Author claims (17 equity index futures pooled, 1974–2020): In Table 11 Panel A (p. 393), slope of future close-to-close return on `r_{LH,t}` is -14.51% for next 1 day (t=-1.70, p<0.10, R²=0.13%), -29.05% for next 2 days (t=-3.16, p<0.01, R²=0.27%), and -27.98% for next 3 days (t=-2.61, p<0.01, R²=0.17%). In Table 4 Panel A (p. 386), controlling for today's `r_ROD`, yesterday's last half-hour return `r_{LH,t-1}` predicts today's `r_{LH,t}` with slope = -6.81% (t=-2.75, p<0.01; -6.68% t=-2.66 controlling for `r_ONFH`, -6.56% t=-2.71 controlling for `r_ONFH`, `r_M`, `r_SLH`).
- inferred numbers: none
- ambiguities: Authors report pooled equity-futures predictive regressions rather than standalone ES strategy Sharpe ratios or explicit sign/magnitude entry thresholds.

### PAPER-ON-25
- source: Baltussen, Da, Lammers & Martens, "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics 142 (2021), pp. 377–403 | page(s) or section: Section 4.1 (pp. 388–389), Tables 7 & 8 (p. 389), Figure 3 (p. 389)
- name: Negative Option Market Maker Net Gamma Exposure (`NGE < 0`) Amplified Intraday Momentum
- market & period the author used: S&P 500 futures (`ES`) and S&P 500 index options (`SPX` from OptionMetrics / SqueezeMetrics), January 1996 – May 2020
- timeframe: intraday
- session window (New York time): Gamma regime measured at prior close (`NGE_{t-1}`); intraday momentum signal `r_ROD` (16:00 ET day t-1 to 15:30 ET day t); trade entry 15:30 ET, exit 16:00 ET (`r_LH`)
- inputs needed: RTH minute bars SPY / ES futures 1-minute; **needs data we lack**: full-sample S&P 500 index option open interest and option gammas across strikes/expirations to compute daily Net Gamma Exposure (`NGE_{t-1}` = net option market maker gamma assuming dealers are long calls and short puts, scaled by S&P 500 market cap; our glossary only has 1 year of SPY option open interest)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Prior-day Net Gamma Exposure of S&P 500 option market makers is negative: `NGE_{t-1} < 0` (dealers are net short gamma).
  2. When `NGE_{t-1} >= 0` (dealers net long gamma), stay flat (intraday momentum disappears).
  3. Compute `r_ROD` from prior 16:00 ET close to 15:30 ET.
- trigger and direction: When `NGE_{t-1} < 0`, go long ES/SPY 15:30–16:00 ET if `r_ROD > 0`, short if `r_ROD < 0`; no trade when `NGE_{t-1} >= 0`.
- entry price / time rule: Enter at 15:30 ET.
- stop rule: not given
- target / exit rule: Exit at 16:00 ET close.
- time exit: 16:00 ET.
- variants the author gives: Continuous interaction `NGE * r_ROD` (Table 8 cols 3 & 5, p. 389); put-only NGE robustness (p. 389); `r_ONFH` or `r_M` instead of `r_ROD` (unreported, p. 389).
- author's stated results (label as claims; numbers, sample size, years): Author claims (S&P 500 futures, Jan 1996 – May 2020, Table 7 p. 389): When `NGE_{t-1} < 0`, `r_ROD -> r_LH` slope = +6.63% (t=4.78, p<0.01, Adj R² = 3.58%); when `NGE_{t-1} >= 0`, slope collapses to +0.82% (t=1.03, Adj R² = 0.05%, insignificant). In Table 8 (p. 389): interaction `I_{NGE<=0} * r_ROD` = +5.05% (t=3.04, p<0.01) over baseline +1.41% (t=1.72); continuous `NGE * r_ROD` = -123.04 (t=-3.42, p<0.01, Adj R²=3.78%); difference-in-difference `Delta NGE * r_ROD` = -119.79 (t=-4.06, p<0.01, Adj R²=4.63%).
- inferred numbers: none
- ambiguities: Requires full-history SPX option chain OI (`needs data we lack`, except for a 1-year test window on SPY option OI).

---

## 7. Hendershott, Livdan & Rösch — *Asset Pricing: A Tale of Night and Day* (JFE 138, 2020)

### PAPER-ON-26
- source: Hendershott, Livdan & Rösch, "Asset Pricing: A Tale of Night and Day", Journal of Financial Economics 138 (2020), pp. 635–662 | page(s) or section: Sections 1 (pp. 636–637), 3.1–3.2 (pp. 639–646), 4.1–4.2 (pp. 651–654), Table 1 (p. 639), Table 5 (p. 646), Table 10 (p. 651), Table 11 (p. 652), Fig. A.1 (p. 657)
- name: Cross-Sectional "Bet on Beta" Overnight and "Bet Against Beta" Intraday
- market & period the author used: All CRSP U.S. publicly listed common stocks, 1992–2016 (also confirmed across 39 international markets 1990–2014, and TAQ 30-min intervals 1993–2016)
- timeframe: overnight (24h session) / intraday (daily flip)
- session window (New York time): Night leg: 16:00 ET close (day t-1) to 09:30 ET open (day t) (17.5 hours, longer over weekends/holidays); Day leg: 09:30 ET open to 16:00 ET close (6.5 hours)
- inputs needed: **needs data we lack**: cross-sectional panel of individual U.S. stocks (CRSP daily open and close prices to estimate rolling 12-month night betas and form beta-sorted portfolios)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Each month, estimate each stock's market beta using daily **night** returns over a rolling 1-year window and sort stocks into 10 beta deciles (or assign weights `beta_i - avg_beta` across all stocks).
  2. Overnight (close-to-open): stock returns are positively related to beta.
  3. Intraday (open-to-close): stock returns are negatively related to beta (starting negative at 09:30 open and turning positive toward 15:30–16:00 close, Fig. 8 / p. 654).
- trigger and direction: (a) Overnight: long high-beta decile (D10) / short low-beta decile (D1) ("bet on beta"); (b) Intraday: reverse at the open to long low-beta decile (D1) / short high-beta decile (D10) ("bet against beta").
- entry price / time rule: Execute at daily close (16:00 ET) and open (09:30 ET).
- stop rule: not given
- target / exit rule: Flip position at every market open and close; re-sort beta portfolios monthly.
- time exit: Daily 09:30 ET open and 16:00 ET close.
- variants the author gives: (a) All-stock continuous beta-weighted zero-cost portfolio (`w_i = beta_i - mean(beta)` at night, negated intraday, Table 10 Panel A); (b) Extreme deciles D10 vs D1 (Table 10 Panel B); (c) Beta-neutral Frazzini-Pedersen BaB `(r_L - r_f)/beta_L - (r_H - r_f)/beta_H` intraday and reversed overnight (`beta_L = 0.45`, `beta_H = 1.77`, Table 10 Panel C); (d) Multi-night closures (3-night weekend / 4-night holiday closures preserve the positive night slope, pp. 644–645); (e) Excluding stocks priced < $5 (Fig. A.2 p. 657).
- author's stated results (label as claims; numbers, sample size, years): Author claims (CRSP U.S. stocks, 1992–2016, Table 1 p. 639 & Table 10 p. 651): Fama-MacBeth slope on beta across 10 beta deciles: Value-weighted Night = +6.4 bps/day per unit beta (t=7.77) vs Day = -7.7 bps/day (t=-5.52; panel Day*Beta diff = -15.9 bps, t=-7.00); Equal-weighted Night = +12.1 bps/day (t=13.39) vs Day = -13.5 bps/day (t=-8.68; panel Day*Beta diff = -26.7 bps, t=-15.65). Trading strategies (Table 10 p. 651 & p. 637, daily returns / daily Sharpe before transaction costs): (a) All-stock continuous beta weights: Day +0.05%/day (daily SR 0.095), Night +0.05%/day (daily SR 0.112), Combined +0.10%/day (25.2% p.a., annualized SR 2.03); (b) Extreme deciles D10 vs D1: Day +0.25%/day (daily SR 0.164), Night +0.19%/day (daily SR 0.214), Combined +0.44%/day (108.4% p.a., annualized SR 3.78); (c) Beta-neutral BaB reversed at night: Day +0.39%/day (daily SR 0.359), Night +0.09%/day (daily SR 0.110), Combined +0.48%/day (daily SR 0.334). (Single short quote from this paper: "a tale of night and day", p. 635.)
- inferred numbers: none
- ambiguities: Cross-sectional individual-stock strategy (`needs data we lack`); Table 10 reports pre-transaction-cost returns (daily flipping of extreme-beta stocks incurs substantial real-world trading costs not deducted in Table 10).

### PAPER-ON-27
- source: Hendershott, Livdan & Rösch, "Asset Pricing: A Tale of Night and Day", Journal of Financial Economics 138 (2020), pp. 635–662 | page(s) or section: Section 4.3 / Table 12 (p. 656)
- name: U.S. Treasury Futures Day-Positive / Night-Negative Return Pattern
- market & period the author used: Front-month and 2nd front-month 5-year and 10-year U.S. Treasury futures (TRTH 5-minute midquotes), 1996–2013
- timeframe: intraday / overnight (24h session)
- session window (New York time): Day (U.S. equity/bond open-to-close) vs Night (close-to-open)
- inputs needed: **needs data we lack**: intraday 5-year and 10-year U.S. Treasury futures midquote prices (not in our SPY/ES/VIX glossary)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Measure daily Day and Night midquote returns on front-month and 2nd front-month 5-year and 10-year U.S. Treasury futures (winsorized at 1% and 99%).
  2. Consistent with the implied SML risk-free rate being high during the day and negative at night, Treasury futures earn positive returns during the day and negative returns at night.
- trigger and direction: Long 5-year or 10-year U.S. Treasury futures during the Day session; short (or flat) during the Night session.
- entry price / time rule: Enter at Day open / Night close midquotes.
- stop rule: not given
- target / exit rule: Exit at Day close / Night open midquotes.
- time exit: Session close / open.
- variants the author gives: Front-month vs 2nd front-month 5y and 10y contracts (and other tenors/countries in Appendix Table A.2).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1996–2013, Table 12 p. 656, average daily returns): 5-Year Front month: Day +0.010% (t=3.59), Night -0.006% (t=-1.67), Day-Night +0.016% (t=3.46); 5-Year 2nd Front: Day +0.010% (t=2.32), Night -0.011% (t=-1.83), Day-Night +0.022% (t=2.69); 10-Year Front month: Day +0.009% (t=2.25), Night -0.001% (t=-0.27), Day-Night +0.010% (t=1.65); 10-Year 2nd Front: Day +0.013% (t=2.73), Night -0.007% (t=-1.16), Day-Night +0.020% (t=2.57).
- inferred numbers: none
- ambiguities: Exact NY clock cutoff timestamps used for Treasury futures "Day" vs "Night" are not printed on p. 656 (presumably aligned with equity open/close 09:30–16:00 ET); asset class not in our glossary (`needs data we lack`).

---

## 8. Bogousslavsky — *The Cross-Section of Intraday and Overnight Returns* (JMP Dec 2016 / JFE 2021)

### PAPER-ON-28
- source: Bogousslavsky, "The Cross-Section of Intraday and Overnight Returns", Job Market Paper (December 21, 2016; published JFE 2021) | page(s) or section: Sections 4.1 (pp. 11–12), 4.8 (pp. 26–28), 5.1 (p. 29), Table 1 (p. 41), Table 7 (p. 48), Table 8 (p. 49)
- name: Aggregate U.S. Large-Cap Market Overnight Drift, Afternoon 14:30–15:00 ET Drift, and Scheduled FOMC Half-Hour Profile
- market & period the author used: NYSE, AMEX, and NASDAQ (since 1993) common stocks (price > $5, market cap > $100M), October 1, 1985 – December 31, 2015 (split into 1985–1992, 1993–2004, 2005–2015); FOMC sample 1994–2015
- timeframe: overnight (24h session) / intraday
- session window (New York time): Overnight (`OV`): 16:00 ET close (day t-1) to 09:35 ET quote midpoint (or first trade) on day t; Intraday intervals: 09:35–10:00 ET and twelve 30-min intervals 10:00–16:00 ET (notably 14:30–15:00 ET in 2005–2015, and on FOMC days `OV` plus 13:30–14:00 ET)
- inputs needed: RTH minute bars SPY 2016–2025 (09:30–16:00 NY; using SPY as large-cap market proxy for the paper's Large NYSE > 50th pct value-weighted portfolio, which represents 91.2% of U.S. market cap, p. 11); scheduled FOMC dates for the FOMC sub-rule
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Large-cap market portfolio (top 50% NYSE market cap = 91.2% of total U.S. market cap; SPY approximates this large-cap universe).
  2. Opening price definition matters (Table 8 p. 49): `OV` is largest using first trade or 09:35 ET quote midpoint, and smaller using 09:30–10:00 ET VWAP.
  3. Unconditional clock rules: (a) Long `OV` (16:00 close to 09:35 open); (b) Long 14:30–15:00 ET (significant in 2005–2015); (c) Scheduled FOMC announcement days (`1_FOMC = 1`, 1994–2015): Long `OV` and Long 13:30–14:00 ET (plus 11:30–12:00 ET).
- trigger and direction: (a) Long market overnight (16:00 ET close to 09:35 ET); (b) Long market 14:30–15:00 ET (recent 2005–2015 subsample); (c) On scheduled FOMC days, long market overnight (`OV`) and 13:30–14:00 ET.
- entry price / time rule: Enter at 16:00 ET close (`OV`), 14:30 ET, or 13:30 ET (FOMC days).
- stop rule: not given
- target / exit rule: Exit at end of respective interval (09:35 ET, 15:00 ET, or 14:00 ET).
- time exit: 09:35 ET (`OV`), 15:00 ET (afternoon drift), or 14:00 ET (FOMC pre-announcement half-hour).
- variants the author gives: Comparing 3 opening price definitions in Table 8 (p. 49, Large stocks 2005–2015): first trade `OV` +2.90 bps (t=2.20) vs `IN` +0.68 bps (t=0.36); 09:35 quote midpoint `OV` +2.82 bps (t=2.12) vs `IN` +0.74 bps (t=0.40); 09:30–10:00 VWAP `OV` +2.02 bps (t=1.55) vs `IN` +1.45 bps (t=0.81). Note that the negative opening-hour return for large stocks (-0.91 bps at 09:35 and -1.10 bps at 10:00 in 1993–2004) disappeared in 2005–2015 (-0.42 bps t=-0.70 and +0.40 bps t=0.71, Table 1 p. 41).
- author's stated results (label as claims; numbers, sample size, years): Author claims (Table 1 p. 41, Large value-weighted portfolio, Newey-West 14-lag t-stats, bps/day): `OV` excess return = +2.99 bps (t=2.10) in 1985–1992, +4.00 bps (t=3.91) in 1993–2004, +2.30 bps (t=1.74) in 2005–2015; 14:30–15:00 ET = +0.76 bps (t=1.78) in 1985–1992, +0.17 bps (t=0.42) in 1993–2004, +1.06 bps (t=2.26) in 2005–2015. In Table 7 (p. 48, 1994–2015, market `MK` incremental bps on scheduled FOMC days): `OV` = +6.02 bps (t=3.49), 09:35–10:00 = +2.76 bps (t=1.84), 10:30–11:00 = +2.09 bps (t=1.76), 11:30–12:00 = +2.40 bps (t=2.22), 12:00–12:30 = +1.88 bps (t=1.76), and 13:30–14:00 ET = +5.67 bps (t=4.14). (Single short quote from this paper: "trading around market closures", p. 5.)
- inferred numbers: none
- ambiguities: Table 1 & Table 7 use quote midpoints starting at 09:35 ET (leaving the first 5 minutes 09:30–09:35 ET inside `OV`), whereas standard SPY RTH minute bars open at 09:30 ET; Table 8 shows 09:30 first-trade `OV` (+2.90 bps) is virtually identical to 09:35 quote `OV` (+2.82 bps).

### PAPER-ON-29
- source: Bogousslavsky, "The Cross-Section of Intraday and Overnight Returns", Job Market Paper (December 21, 2016; published JFE 2021) | page(s) or section: Sections 4.1–4.3 (pp. 12–20), Table 1 (p. 41), Table 3 (p. 44)
- name: Cross-Sectional Size and Illiquidity Last-Half-Hour Surge (15:30–16:00 ET) vs First-Half-Hour Reversal (09:35–10:00 ET)
- market & period the author used: NYSE, AMEX, and NASDAQ (since 1993) common stocks (price > $10 at prior month-end, >= 10 nonzero-volume days; NASDAQ excluded for illiquidity), October 1, 1985 – December 31, 2015
- timeframe: intraday
- session window (New York time): Opening reversal: 09:35–10:00 ET (and 10:30–11:00 ET); Closing surge: 15:30–16:00 ET
- inputs needed: **needs data we lack**: cross-sectional panel of individual U.S. stocks (market cap, Amihud illiquidity, and 30-min quote-midpoint returns)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. At month-end, sort stocks with price > $10 and >= 10 nonzero-volume days into value-weighted deciles using NYSE breakpoints for Size (small minus big) or Illiquidity (illiquid minus liquid, excluding NASDAQ).
  2. Hold long-short portfolio specifically in the final 30 minutes (15:30–16:00 ET) where nearly 100% of Size and Illiquidity premia accrue, and avoid (or reverse during) 09:35–10:00 ET.
- trigger and direction: (a) Long small/illiquid decile and short large/liquid decile during 15:30–16:00 ET; (b) Reverse (short small/illiquid, long large/liquid) during 09:35–10:00 ET.
- entry price / time rule: Enter at 15:30 ET (or 09:35 ET for reversal) using quote midpoints.
- stop rule: not given
- target / exit rule: Exit at 16:00 ET (or 10:00 ET for opening reversal).
- time exit: 16:00 ET (or 10:00 ET).
- variants the author gives: Aggregate small-stock and micro-stock long-only portfolios in Table 1 (p. 41) show large 15:30–16:00 ET surges (e.g., Micro: +2.71 bps t=9.29 in 1985–1992, +3.75 bps t=9.16 in 1993–2004, +2.13 bps t=2.48 in 2005–2015) and large 09:35–10:00 ET drops in 2005–2015 (Small -2.07 bps t=-2.37; Micro -3.59 bps t=-4.52).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1985–2015, Table 3 p. 44, daily half-hour bps, Newey-West 14-lag t-stats): **Size (Small minus Big)** in 15:30–16:00 ET earns raw +3.13 bps (t=10.85), market alpha +3.20 bps (t=11.92); in 09:35–10:00 ET earns raw -1.21 bps (t=-4.13), alpha -1.37 bps (t=-4.91); overnight `OV` is insignificant (-0.35 bps raw, +0.52 bps alpha t=1.45). **Illiquidity (Illiquid minus Liquid)** in 15:30–16:00 ET earns raw +2.24 bps (t=8.02), alpha +2.30 bps (t=8.77); in 09:35–10:00 ET earns raw -0.69 bps (t=-2.19), alpha -0.83 bps (t=-2.70).
- inferred numbers: none
- ambiguities: Cross-sectional stock panel required (`needs data we lack`); quote-midpoint returns do not deduct bid-ask crossing costs for daily 30-minute rebalancing.

### PAPER-ON-30
- source: Bogousslavsky, "The Cross-Section of Intraday and Overnight Returns", Job Market Paper (December 21, 2016; published JFE 2021) | page(s) or section: Sections 4.4–4.5 (pp. 20–24), Table 3 (pp. 43–44)
- name: Cross-Sectional Mispricing Anomalies (`IVOL`, `Gross Profitability`, `Net Stock Issues`, `Accruals`) Intraday Accrual vs Overnight & Closing-Half-Hour Reversal (and `Momentum` Overnight-Only Accrual)
- market & period the author used: NYSE, AMEX, and NASDAQ (since 1993) common stocks (price > $10, >= 10 nonzero-volume days, ex-financials for accounting variables), October 1, 1985 – December 31, 2015
- timeframe: overnight (24h session) / intraday
- session window (New York time): Intraday main accrual: 09:35–15:30 ET (especially 09:35–11:30 ET); Closing reversal: 15:30–16:00 ET; Overnight reversal (and Momentum accrual): 16:00 ET close to 09:35 ET
- inputs needed: **needs data we lack**: cross-sectional panel of individual U.S. stocks (returns, 30-min quote midpoints, idiosyncratic volatility, gross profitability, net stock issues, accruals, 12-month momentum)
- condition rules (ALL must hold, numbered, with every number the author gives):
  1. Sort eligible stocks monthly into value-weighted NYSE-breakpoint deciles on each anomaly (long anomaly-positive leg, short anomaly-negative leg).
  2. Mispricing group (`IVOL`, `Gross Profitability`, `Net Stock Issues`, `Accruals`): positive returns accrue during 09:35–15:30 ET (concentrated early in the trading day), then turn strongly **negative** in BOTH the final 30 minutes (15:30–16:00 ET) AND overnight (`OV`).
  3. `Momentum` (12-month): positive returns accrue almost exclusively **overnight** (`OV`), with zero or slightly negative intraday returns.
- trigger and direction: (a) For `IVOL`, `Gross Profitability`, `Net Stock Issues`, `Accruals`: hold long-short anomaly portfolio 09:35–15:30 ET, exit before 15:30 ET (or flip opposite direction during 15:30–16:00 ET and `OV`); (b) For `Momentum`: hold long-short portfolio overnight (`16:00–09:35 ET`) only.
- entry price / time rule: Enter/exit at 09:35 ET, 15:30 ET, and 16:00 ET quote midpoints.
- stop rule: not given
- target / exit rule: Exit at specified intraday/overnight clock boundaries; rebalance monthly.
- time exit: 15:30 ET, 16:00 ET, or 09:35 ET depending on leg.
- variants the author gives: Volume-filtered robustness (Table 9 p. 50); earnings-announcement vs non-announcement months (Table 6 p. 47, showing intraday momentum is positive in non-announcement months); scheduled FOMC day beta reversal at 14:00–14:30 vs 14:30–15:00 ET (Table 7 p. 48).
- author's stated results (label as claims; numbers, sample size, years): Author claims (1985–2015, Table 3 pp. 43–44, daily interval bps, Newey-West 14-lag t-stats):
  - `Idiosyncratic Volatility` (low minus high): `OV` raw -8.14 bps (t=-10.05; alpha -5.89 bps, t=-9.09), 15:30–16:00 raw -1.35 bps (t=-4.46; alpha -1.29 bps, t=-4.63), vs 09:35–10:00 raw +3.18 bps (t=6.70) and 10:00–10:30 +2.69 bps (t=6.56).
  - `Net Stock Issues`: `OV` raw -2.75 bps (t=-6.39; alpha -2.35 bps, t=-5.56), 15:30–16:00 raw -1.66 bps (t=-9.03; alpha -1.66 bps, t=-9.02), vs 09:35–10:00 +1.52 bps (t=5.48) and 10:00–10:30 +1.47 bps (t=6.42).
  - `Gross Profitability`: `OV` raw -0.86 bps (t=-1.93; alpha -0.76 bps, t=-1.68), 15:30–16:00 raw -1.23 bps (t=-6.72; alpha -1.24 bps, t=-6.85), vs 09:35–12:30 positive (e.g., 10:30–11:00 +0.80 bps, t=3.68; 14:30–15:00 +0.71 bps, t=4.45).
  - `Accruals`: 15:30–16:00 raw -0.54 bps (t=-2.69; alpha -0.56 bps, t=-2.83), vs 09:35–10:00 raw +1.01 bps (t=3.22; alpha +1.05 bps, t=3.37) and `OV` raw +0.52 bps (t=1.09, insignificant).
  - `Momentum`: `OV` raw +6.41 bps (t=8.04; alpha +6.58 bps, t=8.31), vs 15:00–15:30 -0.50 bps (t=-1.83) and 15:30–16:00 -0.53 bps (t=-1.79).
- inferred numbers: none
- ambiguities: Cross-sectional stock panel required (`needs data we lack`); quote-midpoint returns exclude transaction costs.

---

## Summary of Source 6 Extraction

### Sources Accessed & Setup Counts
| # | Source (Peer-Reviewed Paper) | Status | Setup IDs | Count |
|---|------------------------------|--------|-----------|-------|
| 1 | Boyarchenko, Larsen & Whelan (NY Fed SR 917, Feb 2020 / rev. Aug 2022; RFS 2023) | Accessed (98 pp.) | `PAPER-ON-01` – `PAPER-ON-08` | 8 |
| 2 | Bondarenko & Muravyev (NFA 2020 WP, Mar 2020; JFQA 2023) | Accessed (59 pp.) | `PAPER-ON-09` – `PAPER-ON-12` | 4 |
| 3 | Lou, Polk & Skouras (JFE 2019 / LSE manuscript) | Accessed (52 pp.) | `PAPER-ON-13` – `PAPER-ON-17` | 5 |
| 4 | Heston, Korajczyk & Sadka (JF 2010 / arXiv:1005.3535) | Accessed (29 pp.) | `PAPER-ON-18` – `PAPER-ON-19` | 2 |
| 5 | Lucca & Moench (NY Fed SR 512 / JF 2015) | Accessed (63 pp.) | `PAPER-ON-20` – `PAPER-ON-21` | 2 |
| 6 | Baltussen, Da, Lammers & Martens (JFE 142, 2021, pp. 377–403) | Accessed (27 pp.) | `PAPER-ON-22` – `PAPER-ON-25` | 4 |
| 7 | Hendershott, Livdan & Rösch (JFE 138, 2020, pp. 635–662) | Accessed (28 pp.) | `PAPER-ON-26` – `PAPER-ON-27` | 2 |
| 8 | Bogousslavsky (JMP Dec 2016 / JFE 2021) | Accessed (56 pp.) | `PAPER-ON-28` – `PAPER-ON-30` | 3 |
| — | Cliff, Cooper & Gulen (2008), *"Like Night and Day"* | **NOT ACCESSED** | — | 0 |
| — | Gao, Han, Li & Zhou (2018), *"Market Intraday Momentum"* | **NOT ACCESSED** | — | 0 |
| — | Kelly & Clark (2011), *"Returns in Trading vs Non-Trading Hours"* | **NOT ACCESSED** | — | 0 |
| **Total** | **8 Accessed / 3 NOT ACCESSED** | | **`PAPER-ON-01` – `PAPER-ON-30`** | **30** |

### Data Availability Audit (vs. Glossary)
- **Directly testable with our current SPY/ES/VIX glossary data (11 setups, plus 3 partial-variant setups):**
  - Fully testable on ES/SPY 1-min & daily VIX: `PAPER-ON-01`, `PAPER-ON-05`, `PAPER-ON-06`, `PAPER-ON-09`, `PAPER-ON-11`, `PAPER-ON-13`, `PAPER-ON-22`, `PAPER-ON-23`, `PAPER-ON-24`, `PAPER-ON-28`.
  - Directly testable with public FOMC/macro release calendar dates: `PAPER-ON-07` (U.S. macro / BoE / FOMC dates), `PAPER-ON-20` (FOMC dates), `PAPER-ON-21` (FOMC dates + VIX T-2 + MA8; only optional Treasury yield curve slope needs extra data).
  - Partially testable (index/price-only sub-variants testable on our glossary; full paper spec needs extra data): `PAPER-ON-10` (Prior U.S. return, VIX shock, VIX level, Asian realized volatility, and weekday filters ARE testable; `Volume Asia` ES 1-min volume and sentiment surveys need data we lack), `PAPER-ON-14` (single-index ES/SPY overnight TSMOM IS testable; 22-country global futures panel needs data we lack).
- **Explicitly marked `"needs data we lack"` (16 setups in full spec, plus partial dependencies above):**
  - Tick-level ES signed order flow (`RSV_close` / `SV_close`): `PAPER-ON-02`, `PAPER-ON-03`, `PAPER-ON-04` (and `PAPER-ON-08` conditional).
  - Intraday VIX futures (`VX`) bars: `PAPER-ON-08`, `PAPER-ON-12`.
  - Intraday 5y/10y U.S. Treasury futures bars: `PAPER-ON-27`.
  - Full-sample SPX option open interest / Net Gamma Exposure (`NGE`; glossary has 1 year SPY OI only): `PAPER-ON-25`.
  - Individual U.S. stock cross-sectional panels (intraday/overnight prices, fundamentals, betas, illiquidity): `PAPER-ON-15`, `PAPER-ON-16`, `PAPER-ON-17`, `PAPER-ON-18`, `PAPER-ON-19`, `PAPER-ON-26`, `PAPER-ON-29`, `PAPER-ON-30`.
  - Partial extra data in otherwise testable setups: `PAPER-ON-10` (`Volume Asia` ES 1-min volume & sentiment surveys), `PAPER-ON-14` (21 non-U.S. equity index futures), `PAPER-ON-21` (optional Treasury yield curve slope).
