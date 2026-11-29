# Layer 0: Data & Clock (Book Extractions)

**Scope:** Exact, computable rules for bar partitioning, intraday VWAP/AVWAP granularity, overnight/extended-hours data alignment, and mechanical gap/calendar exclusions.


---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 0.1 — Equal-Interval 390-Minute RTH Bar Partitioning, `OHLC/4` 1m AVWAP Precision & Cross-Session Gap Alignment

```
Layer: 0 (cross-ref L1 frozen timeframes, L2 Method 2.7, L3 Method 3.25, L4 Method 4.24)
Method name: Equal-Interval 390-Minute Bar Partitioning, 1m OHLC/4 AVWAP Granularity & Overnight/Dividend Data Hygiene
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 5 ("Data Settings", pdf pp. 83–85, Charts 5.4–5.5), Part II Ch. 9 ("Risk Management: Gap Anomalies", "Is It Really a Gap?", "Futures versus ETFs", "Dividends", pdf pp. 286–289, Charts 9.12–9.13), Appendix B ("Timeframe Considerations", "Intermediate-Term and the 5-Day Moving Average", Tables B-1 & B-7, pdf pp. 345–347, 355–357)
What it claims to identify or do: Ensures distortion-free intraday bar aggregation, highest-accuracy non-tick AVWAP computation, and clean handling of overnight futures, extended-hours volume, and ex-dividend price jumps.
Exact rule:
  1. EQUAL-INTERVAL RTH BAR PARTITIONING (Appendix B, Table B-1, pdf pp. 345–347):
     - US RTH session (09:30–16:00 ET) = 390 minutes. NEVER use bar intervals that do not evenly divide 390 (author explicitly rejects 60-minute "hourly" bars because 390/60 = 6.5 leaves a 30-minute stub bar that skews volume, candles, and moving averages).
     - Exact valid RTH divisors (bar minutes -> candles/day):
       1m (390), 2m (195), 3m (130), 5m (78), 6m (65), 10m (39), 13m (30), 15m (26), 26m (15), 30m (13), 39m (10), 65m (6), 78m (5), 130m (3), 195m (2), 390m (1).
     - Author specifically uses 65-minute bars (6 equal bars/day) in place of 1h, and 195-minute bars (2 equal bars/day) in place of 4h (Part II Ch. 2 Chart 2.13, Ch. 11 Chart 11.6, Appendix B Chart B-9).
  2. HIGHEST-GRANULARITY OHLC/4 AVWAP COMPUTATION (Part I Ch. 5, pdf pp. 83–85):
     - Tick data yields the exact VWAP; when tick data is unavailable, ALWAYS compute AVWAP from the shortest available bar interval — specifically 1-minute bars (sufficient for all non-HFT intraday trading) — even when plotting or trading on 15m, 30m, 65m, or daily charts.
     - Use typical 4-point bar price P_i = (O_i + H_i + L_i + C_i) / 4 ("OHLC/4 is best, as it is the most inclusive of the data available", pdf p. 85) rather than Open, High, Low, or Close alone.
     - Anchor bar value: the first point of the AVWAP starts at the actual VWAP (OHLC/4) of the anchor bar (Chart 5.4, pdf p. 83).
  3. OVERNIGHT FUTURES & EXTENDED-HOURS DATA ALIGNMENT (Part II Ch. 9, pdf pp. 287–289):
     - For SPY (and other major index ETFs) on large gap days, ingest S&P 500 E-mini Futures (ES) overnight Globex 1m OHLCV to compute the Overnight (ON) AVWAP from the overnight session open (levels hidden on RTH-only SPY charts).
     - For individual equities/ETFs with unusually heavy extended-hours volume after news, optionally compute an Extended-Hours AVWAP from the start of extended-hours trading alongside the RTH AVWAP (Chart 9.13, pdf p. 288).
  4. MECHANICAL GAP / NOISE EXCLUSIONS (Part II Ch. 9, pdf pp. 286–289):
     - Exclude ex-dividend days from gap-trading setups (dividend drop is a mechanical price adjustment, not a supply/demand imbalance, pdf p. 289).
     - Flag/avoid instruments that gap almost daily due to 24-hour overseas/commodity trading (ADRs, gold/oil commodity ETFs, thinly traded stocks, pdf pp. 286–287).
Timeframes it applies to: 1m base feed aggregated into 390-minute divisors (2m, 5m, 15m, 30m, 65m, 195m, daily) + ES overnight session.
Inputs needed: 1m OHLCV for SPY (RTH + optionally EH), 1m OHLCV for ES futures (Globex overnight + RTH), SPY ex-dividend calendar.
Parameters the author leaves open: Definition of "unusually active" extended-hours volume and "large gap day" requiring ES ON AVWAP are not specified numerically. [Suggestion: compute ES ON AVWAP every day automatically; flag "large gap" when |SPY_open - SPY_prev_close| >= 0.50 * ATR_20d or >= 0.50%; flag "unusual EH volume" when pre-market volume >= 2.0 * 20-day median pre-market volume.]
How the author says to confirm it: Mathematical divisibility into 390 minutes (Table B-1) and 1m-vs-5m comparison (Chart 5.5, pdf p. 84) showing 1m granularity yields closer approximation to true tick VWAP.
Author's claimed result, if any: None stated numerically; data-integrity requirement.
How it could be measured:
  - On 2022 and 2023 SPY 1m data separately, compare: (a) OHLC/4 vs HLC/3 vs Close-based 1m AVWAP drift against true trade-level/1m VWAP; (b) 65m vs 60m bar indicators (swings, 5-DMA, AVWAP touches) on reaction consistency and variance across bars of the day; (c) whether SPY RTH price reacts to ES Overnight AVWAP on gap days vs random price levels.
Conflicts:
  - Layer 1 in this project is FROZEN on `1m / 15m / 1h / 4h / daily` (`1h` and `4h` do NOT evenly divide 390 minutes — leaving a 30-minute stub on `1h` and a 150-minute stub on `4h`). Keep Layer 1 frozen as mandated, but test `65m` and `195m` as optional Layer 2/3 feature inputs and compare `OHLC/4` against standard `HLC/3` typical price.
```

---

## Book #4: *Investing with Volume Analysis* — Buff Pelz Dormeier, CMT (1st Printing, FT Press, 2011)

*(Note: Source is the 353-page FT Press 1st-printing PDF, 305 body pages; `pdf p. = printed p. + 19`. All printed 1st-edition typesetting/equation bugs visually verified and explicitly flagged with safe `[Suggestion]` formulas.)*

---

### Method 0.2 — Volume Data Reliability, Consolidated Tape Consistency, Seasonality & Calendar-Anchored Anti-Optimization Hygiene

```
Layer: 0 (cross-ref L3 all volume indicators, L3 Method 3.37 Cap-Weighted Volume)
Method name: Consolidated-Tape Volume Data Consistency, Secular/Seasonal Volume Context & Calendar-Anchored Parameter Rule
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 7 ("Volume Seasonality Trends", pp. 91–92 [pdf pp. 110–111]), Ch. 9 ("Optimization: A Warning", pp. 116–117 [pdf pp. 135–136]), Ch. 18 ("Breadth Data Pit Falls", pp. 214–218 [pdf pp. 233–237]), Ch. 19 (p. 240 [pdf p. 259]), Ch. 22 ("Modern Day Volume Issues", "Volume Data Reliability", pp. 281–305 [pdf pp. 300–324])
What it claims to identify or do: Prevents silent corruption of volume and breadth indicators from inconsistent data feeds, pre-16:15 ET unrevised totals, secular volume drift, seasonal volume distortions, and curve-fitted lookback windows.
Exact rule:
  1. SINGLE DATA VENDOR & CONSOLIDATED TAPE CONSISTENCY (Ch. 22, pp. 303–305):
     - US equity volume splits across Tape A (NYSE-listed), Tape B (NYSE Arca / Amex / ETFs — including SPY), and Tape C (Nasdaq-listed), with dark pools & internalizers reporting to FINRA TRFs under the 90-second rule (all trades eventually land on the consolidated tape).
     - NEVER mix volume across vendors or switch between single-tape (e.g., NYSE Tape A only) and consolidated tape; maintain one consistent automated feed.
     - Daily volume finality cutoff: NEVER finalize daily volume totals before 16:15 ET (CTA issues the adjusted market summary at 16:15 ET; after-hours trades carry special modifiers that distort daily totals if pulled inconsistently, pp. 304–305).
  2. SECULAR VOLUME GROWTH & HFT / DARK POOL HANDLING (Ch. 7 p. 82; Ch. 19 p. 240; Ch. 22 pp. 288–290, 302–303):
     - HFT (~50%–70% of volume) and dark pools (~10%–15% of volume) inflated absolute share counts secularly over years, NOT overnight -> NO need to try to "purify" short/intermediate relative volume ratios, BECAUSE relative volume compares current bars to recent rolling averages.
     - HOWEVER, for cumulative multi-year breadth/volume running totals (like Cap-Weighted Up/Down Volume or raw index volume), CAP cumulative lookback to <= 1 year (252 trading days) or use RATIO-ADJUSTED breadth formulas `(Adv - Dec) / (Adv + Dec)` so secular listing/volume growth does not skew long-horizon comparisons (pp. 215, 240).
     - Exchange breadth impurity warning (Ch. 18, pp. 216–217): NYSE exchange breadth contains > 40% non-operating issues (preferreds, closed-end bond funds, ETFs, REITs) -> prefer OPERATING-COMPANY-ONLY index breadth (e.g., S&P 500 components) rather than raw NYSE exchange totals.
  3. VOLUME SEASONALITY & INTRADAY U-SHAPE CONTEXT (Ch. 7, pp. 91–92):
     - Expect systematically lighter volume during holiday weeks (July 4, Thanksgiving, Christmas) and summer; heavier volume in winter, quarter-end rebalancing/window-dressing, tax-year turn, and monthly Options Expiration (3rd Friday).
     - Intraday U-shape & lunch-hour drift rule (pp. 91–92): volume peaks at open & close and troughs at midday lunch -> during midday lunch lull, price frequently drifts temporarily COUNTER to the morning trend on low volume (do NOT mistake low-vol midday drift for a real reversal!).
  4. ANTI-OPTIMIZATION / CALENDAR-ANCHORED PARAMETER RULE (Ch. 9, pp. 116–117):
     - Author explicitly warns AGAINST grid-searching indicator lengths ("curve-fitting"). Anchor indicator periods strictly to natural calendar cycles (e.g., 5 days = 1 week, 20 days = 1 month; intraday equivalent: e.g., 15m/60m/full-day blocks). "If an indicator does not 'work' over one time frame but supposedly works over another, the indicator itself does not work."
Timeframes it applies to: All timeframes (daily finalization at 16:15 ET; intraday U-shape TOD normalization; <= 252-day cap on cumulative volume breadth).
Inputs needed: Consistent consolidated-tape 1m/daily OHLCV feed (SPY, ES, megacaps), holiday/OpEx calendar, TOD clock.
Parameters the author leaves open: Exact midday "lunch hour" ET timestamps ([Suggestion: 11:30–14:00 ET]), exact rolling baseline length for TOD volume normalization ([Suggestion: 20 trading days per minute-of-day bin]).
How the author says to confirm it: Use operating-company index constituents + single consistent feed + calendar-matched lookbacks.
Author's claimed result, if any: Data-integrity guidelines; cites Barclays/Knight Capital/Rule 605 data (Ch. 22).
How it could be measured:
  - On 2022 and 2023 SPY 1m data separately, verify: (a) whether midday 11:30–14:00 ET counter-morning drifts on low TOD volume mean-revert back in the afternoon; and (b) whether calendar-fixed parameters (`5/20`, `10/50`) generalize better from 2022 -> 2023 than in-sample optimized lookbacks.
Conflicts:
  - Complements Book #5 Method 0.1 (390-minute equal divisors & U-shape curve) and Book #2 Method 3.16 (TOD relative volume normalization).
```
