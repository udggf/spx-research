# Bulkowski *Encyclopedia of Candlestick Charts* (2008) — Complete 103-Pattern Reference, OCR Numeric Tables & Deep L3b/L4s Gap Audit

**Source:** Thomas N. Bulkowski, *Encyclopedia of Candlestick Charts* (John Wiley & Sons, 2008; `4,711,362` daily candle lines across 4 stock databases; standard frequency database = `500` S&P 500 stocks, `1,204,083` bars, Aug 1, 1996 – Aug 25, 2006; Bear market = S&P 500 Mar 24, 2000 – Oct 10, 2002; Bull market = all other days).
**Machine-Readable CSV:** `BOOKS2_BULKOWSKI_CANDLESTICK_STATS.csv` (**`103` patterns × `85` columns** — full HTML text + 2× bicubic Windows OCR of all 372 embedded statistical table images (`Table X.2/3/4/6`) + native HTML tables for Ch. 51, 52, 104, 105, programmatically verified **55/55 EXACT** against Chapter 2 ground-truth HTML and visually audited on Ch. 50!).
**Isolation Notice:** Lives strictly in `research\books2\`; completely separate from the locked Stage 2 preregistration and 926-column matrix (zero edits to active runs or existing `books2` files).

> **CRITICAL MODELING & AUDIT CAVEATS:**
> 1. **Daily Single Stocks Only (`author's claim, unverified`):** Bulkowski explicitly warns (Ch. 1): *"this applies only to stocks and not futures, exchange-traded funds, or other security types, so the results could change dramatically."*
> 2. **Round 1 SPY 2016–23 Negative Control:** Unconditional Nison candlestick patterns in context **FAILED** on SPY (`-7 pts` confirmed on `15m`; see `BOOKS2_INDEX.md`). Treat Bulkowski's numbers as **priors, pruning diagnostics, and Wave-3 conditioning hypotheses**, never standalone triggers.
> 3. **Small-Sample `< 100` Trap:** Twelve patterns (*Three-Line Strike Bear/Bull, Bearish/Bullish Breakaway, Concealing Baby Swallow, Collapsing Doji Star, Three Stars in the South, Mat Hold, Rising/Falling Three Methods, Bearish Kicking, 13 New Price Lines*) have `< 100` samples out of 4.7M bars (some `< 50` have no Tables X.2–X.6 in the book); Bulkowski flags them as statistically unreliable.
> 4. **S&P 500 Benchmark Bias (Glossary):** Bulkowski explicitly admits his S&P comparison is unfair (*"Olympic downhill skier"*): candles are conditioned on a known breakout direction while the S&P moves either way.
> 5. **Single-Stock Volatility vs SPY Intraday Scale:** Typical daily median heights in Bulkowski's Table X.3 are `3%–6%` of price (single stocks in 1996–2006), whereas SPY daily ATR is `~0.9%–1.5%` and intraday 15m bars are `~0.10%–0.25%`. Always normalize heights/shadows by rolling ATR or rolling bar-range median — NEVER hard-code single-stock `%` thresholds!

---

## Part I — Introduction Setup, Chapter 1 (All 18 Empirical Findings) & Exact Methodology

### A. Key Principles from Preface & Introduction
- **Why the book exists (Preface):** Bulkowski tested 103 candles after noticing textbook bearish patterns (e.g., *Bearish Engulfing*, *Hanging Man* under a *Rising Window*) repeatedly exploded upward in live trading. **31% of textbook candles fail** or work opposite to published literature.
- **Confluence Setup (Introduction walkthrough, May 16, 2007):** Multi-layer stack combining a chart pattern (*Descending Triangle* inside a *Big W / Eve & Eve Double Bottom*) + *Morning Doji Star* + **Opening-Gap Confirmation** (wait for next-day gap up after earnings; enter on intraday pullback) + **Exit on shrinking candle heights + CCI(20,5) rollover + next-day lower open**.
- **"Five Blind Men" Refutation (Introduction):** Refutes the claim that weak candles magically work in combinations — you must first separate the few sighted patterns from the majority that act randomly.
- **Leading Price Trend Rule (Introduction):** Measured via a `10`-day EMA with short-term (`1–2` day) override rules; typically `3–7` days leading into the pattern (distinct from the multi-month **Primary Trend**).
- **Breakout Lag Surprise (Introduction):** Even a *Dragonfly Doji* (closing at its absolute high) took an average of **4 days** to break out upward in bull markets (`20,000` samples) and 4 days downward in bear markets; *Hanging Man* averaged **3 days** to prove reversal.

### B. All 18 Empirical Findings (Chapter 1) & Exact Formulas (Glossary)

| # | Empirical Finding (Ch. 1) | Exact Quantitative Result | Exact Quantitative Definition / Formula (Ch. 1 & Glossary) |
|---:|---|---|---|
| 1 | Most candles fail or act near random; only **6% (13 patterns)** are **Investment Grade** | **69%** pass raw direction, **31%** fail; **24%** (`100/412` cells) hit `>= 60%`; **10%** hit `>= 60%` & freq rank `<= 51`; only **6%** hit `>= 66%` & freq rank `<= 51`. | Investment Grade (`13` patterns): *Above the Stomach; Belt Hold (Bear/Bull); Deliberation; Doji Star (Bear); Engulfing (Bear); Last Engulfing Bottom/Top; Three Outside Up/Down; Two Black Gapping Candles; Rising/Falling Windows*. |
| 2 | **Tall candles outperform short ones** (#1 single predictor) | **Tall: 96%** vs Short: 4% | `(max(H) - min(L)) / breakout_px > median_pattern_height_pct`. Median varies by pattern (exact 4-regime medians in CSV). |
| 3 | **Tall shadows outperform short shadows** | **Tall upper: 87%** vs 13%; **Tall lower: 88%** vs 12% | Compare current shadow against rolling average shadow of the **prior 6 bars** (excluding current bar). |
| 4 | **Unusually tall candle = short-term minor pivot turning point** | Minor high within `±1` day **67%** (uptrend); minor low within `±1` day **72%** (downtrend); Fig 1.1: `9/11 = 82%`. | Height `(H - L) > 1.46 × mean_22d(H - L)` (prior 22 trading days excl. current) AND `H > max(H[t-2], H[t-3])` (up) or `L < min(L[t-2], L[t-3])` (down). Wait instead of chasing. |
| 5 | **Breakouts below 50-day EMA outperform** | **Below 50-EMA: 86%** vs Above 50-EMA: 14% | Compare breakout price against the **50-trading-day EMA** (not calendar days; exact per-pattern Table X.6 numbers in CSV). |
| 6 | **Breakouts in lowest yearly third perform best** | Candles: **Lowest third 84%**, Mid 11%, High 5%. (Chart patterns: Up 41/32/27%; Down 55/25/20%.) | Split rolling 12-month (`252`-day) `[L_252, H_252]` into equal thirds. Don't short new highs; focus on lower-third breakouts. |
| 7 | **Breakout-day volume matters (`91%`); interior candle volume does not** | **Heavy breakout vol: 91%** vs Light: 9% (vs candle vol trend Rising 48% / Falling 52%; candle avg vol Above 58% / Below 42%). | Breakout-bar volume `> mean_21d(vol)` (prior 21 trading days ending the day before the pattern starts). |
| 8 | **Opening-gap confirmation dominates close & color** | **Opening gap: 82%**, Candle color: 13%, Closing price: 5% | Next bar opens in predicted direction (`open[t+1] > close[t]` bullish / `< close[t]` bearish) -> entry at open; beats waiting for next-day color (`13%`) or close (`5%`). |
| 9 | **Bear-market patterns outperform bull-market** | **Bear market: 96%** vs Bull market: 4% (even on upward breakouts) | Bear-market volatility regime expands post-breakout amplitude. |
| 10 | Reversals concentrate near yearly extremes | Reversals: **45%** top third, **43%** bottom third, only **12%** middle. (Continuations: 42% top, 48% bottom, 10% mid.) | Middle-third reversals are weak and rare. |
| 11 | Raw pattern frequency concentrates near yearly highs | All candles: **63%** highest third, **9%** middle, **28%** lowest. | Secular equity uptrend puts most bars near 52-week highs. |
| 12 | Reversals outperform continuations | **Reversals: 59%** vs Continuations: 41% | Young trend turns have more runway than aging continuations. |
| 13 | Last-candle closing third splits performance | Best performance: **Lowest third 40%**, Middle 32%, Highest 28% | Split last candle line's `[L, H]` into thirds via `(C - L) / (H - L)`. |
| 14 | Gaps (Windows) are POOR support/resistance zones | Rising window holds as overhead resistance only **20%** bull / **16%** bear; Falling window holds as support only **25%** bull / **33%** bear. | Do NOT rely on gaps to stop price; price shoots straight through `67%–84%` of the time. |
| 15 | Long-body S/R has NO 50% midpoint magic | `2×` 22d-avg body stops minor pivots **39%** (`41,301` bars, white=39%, black=39%); `4×` body stops **66%** (`25,285` bars) — **uniform across all 10% height deciles**. | Refutes the textbook "50% of a tall candle body is special S/R" myth (hit rate scales purely with geometric bar width). |
| 16 | Trade bullish candles in a rising primary trend | Rise-retrace setup: downward secondary pullback (`3–7` bars) inside upward primary trend. | Exit long on close below lowest low of the candle pattern. |
| 17 | Trade bearish candles in a falling primary trend | Drop-retrace setup: upward secondary bounce inside downward primary trend. | Never short primary uptrends expecting lasting reversals; exit short on close above highest high of pattern. |
| 18 | Price must have a prior trend to reverse | Congestion-zone reversals produce negligible follow-through. | Require measurable directional displacement leading into the pattern. |

**Additional Exact Formulas (Glossary):**
- **Breakout:** Close strictly above `max(H)` of the pattern (upward) or strictly below `min(L)` (downward). (For `8/10/12/13 New Price Lines`, close below the last bar's low/high rather than the 8–13 bar extreme.)
- **Measure-Rule Price Target:** `breakout_px ± (pattern_height × hit_rate_pct)`, where `hit_rate_pct` is the pattern's empirical `measure_hit_*` rate from Table X.3 (typically `50%–70%`).
- **Overall Performance Rank (`1` = best of `103`):** Sum of close-to-close returns at `+1, +3, +5, +10` trading days across all 4 regimes (Bull/Bear × Up/Down, down moves multiplied by `-1`), tie-broken by frequency.

---

## Part II — All 9 Chapter 2 Cross-Pattern Top-15 Ranking Tables

*(Note: Patterns marked `*` had `< 100` samples out of 4.7M bars. Rising/Falling Windows are excluded from Ch. 2 lists because they measure bars around gaps rather than gaps themselves — Bulkowski notes Falling Window would rank `#7` overall at `50.44%`, `#4` Bull/Up 10d at `5.93%`, `#8` Bear/Up 10d at `7.84%`; Rising Window `#4` Bull Cont at `75%`, `#11` Bull/Dn 10d at `4.49%`, `#5` Bear/Dn 10d at `7.74%`.)*

| # | Overall Sum (1+3+5+10d) | Bull Reversal % | Bull Continuation % |
|---:|---|---|---|
| 1 | Three-line strike, bearish: **67.38%** | Three stars in the South: **86%** | Mat hold: **78%** |
| 2 | Three-line strike, bullish: **65.23%** | Three-line strike, bearish: **84%** | Deliberation: **77%** |
| 3 | Three black crows: **59.83%** | Three white soldiers: **82%** | Concealing baby swallow: **75%** |
| 4 | Evening star: **55.85%** | Identical three crows: **79%** | Rising three methods: **74%** |
| 5 | Upside Tasuki gap: **54.44%** | Engulfing, bearish: **79%** | Separating lines, bullish: **72%** |
| 6 | Hammer, inverted: **51.73%** | Morning star: **78%** | Falling three methods: **71%** |
| 7 | Matching low: **50.00%** | Three black crows: **78%** | Doji star, bearish: **69%** |
| 8 | Abandoned baby, bullish: **49.73%** | Morning doji star: **76%** | Last engulfing top: **68%** |
| 9 | Two black gapping candles: **49.64%** | Three outside up: **75%** | Two black gapping candles: **68%** |
| 10 | Breakaway, bearish: **49.24%** | Evening star: **72%** | Side-by-side white lines, bullish: **66%** |
| 11 | Morning star: **49.05%** | Belt hold, bullish: **71%** | Hammer, inverted: **65%** |
| 12 | Piercing: **48.37%** | Evening doji star: **71%** | Last engulfing bottom: **65%** |
| 13 | Stick sandwich: **48.20%** | Abandoned baby, bullish: **70%** | Advance block: **64%** |
| 14 | Thrusting: **48.10%** | Abandoned baby, bearish: **69%** | Doji star, bullish: **64%** |
| 15 | Meeting lines, bearish: **48.07%** | Three outside down: **69%** | Separating lines, bearish: **63%** |

| # | Bear Reversal % | Bear Continuation % | 10d Bull/Up % |
|---:|---|---|---|
| 1 | Three stars in the South: **100%** | Kicking, bearish: **80%** | Doji star, collapsing: **7.32%** |
| 2 | Breakaway, bearish: **89%** | Rising three methods: **79%** | Three black crows: **6.95%** |
| 3 | Three white soldiers: **84%** | Separating lines, bearish: **76%** | Breakaway, bearish: **6.66%** |
| 4 | Three-line strike, bullish: **83%** | Deliberation: **75%** | Concealing baby swallow: **5.92%** |
| 5 | Engulfing, bearish: **82%** | 13 new price lines: **74%** | Identical three crows: **5.67%** |
| 6 | Three black crows: **79%** | Doji star, bullish: **70%** | Evening star: **5.37%** |
| 7 | Three-line strike, bearish: **77%** | Two black gapping candles: **69%** | Long day, black: **5.11%** |
| 8 | Three outside up: **74%** | Separating lines, bullish: **69%** | Doji star, bullish: **5.10%** |
| 9 | Upside gap three methods: **72%** | Doji star, bearish: **67%** | Hammer, inverted: **5.03%** |
| 10 | Identical three crows: **72%** | Last engulfing bottom: **67%** | Separating lines, bearish: **4.93%** |
| 11 | Evening star: **72%** | Hammer, inverted: **67%** | Upside gap three methods: **4.92%** |
| 12 | Breakaway, bullish: **71%** | Last engulfing top: **67%** | Three outside down: **4.84%** |
| 13 | Morning doji star: **71%** | Mat hold: **67%** | Two black gapping candles: **4.83%** |
| 14 | Belt hold, bullish: **71%** | Falling three methods: **67%** | Evening doji star: **4.79%** |
| 15 | Evening doji star: **71%** | In neck: **65%** | Stick sandwich: **4.69%** |

| # | 10d Bear/Up % | 10d Bull/Dn % | 10d Bear/Dn % |
|---:|---|---|---|
| 1 | Three-line strike, bullish: **16.91%** | Three-line strike, bearish: **8.81%** | Abandoned baby, bullish: **10.31%** |
| 2 | Three black crows: **13.31%** | Mat hold: **7.21%** | Upside Tasuki gap: **9.20%** |
| 3 | Identical three crows: **10.03%** | Concealing baby swallow: **7.10%** | Morning star: **8.53%** |
| 4 | Evening star: **8.77%** | Three white soldiers: **6.41%** | Separating lines, bullish: **8.05%** |
| 5 | Separating lines, bearish: **8.36%** | Abandoned baby, bullish: **6.04%** | Three white soldiers: **7.66%** |
| 6 | On neck: **8.32%** | Deliberation: **5.24%** | Three outside up: **7.14%** |
| 7 | Side-by-side white lines, bearish: **7.86%** | Rising three methods: **5.10%** | Ladder bottom: **7.07%** |
| 8 | Hammer, inverted: **7.74%** | Downside gap three methods: **4.97%** | Three inside up: **7.00%** |
| 9 | Three-line strike, bearish: **7.53%** | Breakaway, bearish: **4.71%** | Mat hold: **6.89%** |
| 10 | Stick sandwich: **7.43%** | Three outside up: **4.50%** | Three-line strike, bearish: **6.82%** |
| 11 | Meeting lines, bearish: **7.16%** | Morning star: **4.23%** | Deliberation: **6.72%** |
| 12 | Matching low: **7.15%** | Three-line strike, bullish: **4.23%** | Piercing: **6.57%** |
| 13 | Ladder bottom: **6.76%** | Doji star, bearish: **4.09%** | Engulfing, bullish: **6.31%** |
| 14 | Two black gapping candles: **6.45%** | Separating lines, bullish: **3.95%** | Morning doji star: **6.25%** |
| 15 | In neck: **6.34%** | Long day, white: **3.91%** | Long day, white: **6.21%** |

---

## Part III — Deep Code-Level Gap-Check of Our Pipeline (`nison_patterns.py`, `L3b`/`L4s` & All 1,000 Matrix Columns)

### A. Conditioning Filter Gap Audit (Bulkowski's Top Empirical Drivers vs Our 1,000-Column Matrix)

| # | Bulkowski Empirical Driver | Status in 1,000-Col Matrix | Closest Existing Columns | Exact Causal Wave-3 Candidate Formula (Post-Stage-2 Only) |
|---:|---|---|---|---|
| 1 | **Tall Candle (`96% vs 4%`) & `146%` 22-Bar Climax Turn (`67%/72%`)** | **MISSING** | Only binary `L3b_*_age` + `L3c_NR4/NR7` (narrow ranges — opposite tail!) | `range_ratio_22 = (H-L) / median_22(H-L)` (shifted 1); `climax_146 = ((H-L) > 1.46*mean_22(H-L)) & (H > max(H[t-2],H[t-3]) or L < min(L[t-2],L[t-3]))` across `15m/1h/daily`. |
| 2 | **Tall Upper/Lower Shadows (`87%` / `88%` vs prior 6-bar avg)** | **MISSING** | Baked into binary `HAM/SS/LLD`; zero continuous shadow ratios | `ushadow_ratio_6 = (H - max(O,C)) / mean_6(ushadow[t-6..t-1])`; `lshadow_ratio_6 = (min(O,C) - L) / mean_6(lshadow[t-6..t-1])` across `15m/1h/daily`. |
| 3 | **Breakout Below 50-Day EMA (`86% vs 14%`)** | **MISSING** | `L4_B_sma5_prev`, `L4_B_above200_prev` (have 5d & 200d, NO 50-EMA!) | `L1_dist_ema50_daily_prev_atr = (C_prev - EMA50_prev) / ATR14_prev` and `below_ema50_daily_prev` flag. |
| 4 | **12-Month (252-Day) Price Range Third (`84%` lowest third; reversals `45%/43%` at extremes vs `12%` mid)** | **MISSING** | `L2_PWH/PWL` (week), `L2_PMH/PML` (month), `L4_vix_pct252_prev` (VIX only, NOT SPY price!) | `L2_spy_pos_252d_prev = (C_prev - min_252(L)) / (max_252(H) - min_252(L))` + third bucket `{0, 1, 2}` (known at row `569`). |
| 5 | **Heavy Breakout-Bar Volume (`91%`) vs Interior Candle Volume (`48%/52%`)** | **PARTIAL** | `L3a_rvol_*` exists standalone, not conditioned on breakout bar vs pattern interior | Track `breakout_bar_rvol = L3a_rvol` specifically on the bar that closes beyond `[min_L, max_H]` of a completed pattern; downweight interior candle volume trend. |
| 6 | **Opening-Gap Confirmation (`82%`) vs Color (`13%`) vs Close (`5%`)** | **PARTIAL** | `B_gap_bp` & `L2_dalton_rth_gap_atr` exist standalone; `nison_patterns.py` `HM+`/`IH+` use **close** confirmation (`5%`!) | At row `569`/open, compute `daily_candle_gap_conf = prior_day_pattern_dir × sign(B_gap_bp)` (and `15m/1h` next-bar open confirmation). |
| 7 | **Last-Bar Closing Position Third (`40%` low / `32%` mid / `28%` high)** | **PARTIAL** | `L4_E_posr` exists ONLY at `15:59` for Playbook E; no continuous multi-TF bar CLV/IBS | `L3d_bar_clv_{tf} = (C - L) / (H - L)` (`IBS`) across `1m/15m/1h/4h/daily`. |
| 8 | **Primary Trend vs Secondary Trend Alignment (Rise-Retrace / Drop-Retrace)** | **PARTIAL** | `L1_ruleA_*` exists per TF, `L4_B_above200_prev` exists daily, but `nison_patterns.py` only checks same-TF `state` (`st1`)! | Pair higher-TF primary trend (`L1_ruleA_daily` / `above200`) with lower-TF secondary pullback (`L1_ruleA_15m` opposite sign) so reversals fire on *pullbacks inside primary trends*, not against them. |

### B. Code-Level Audit of `nison_patterns.py` + `nison_counts.txt` vs Bulkowski's Rules

Inspecting `D:\0dte\ibkr_analysis\anatomy\nison_patterns.py` (lines 39–122) and `nison_counts.txt` reveals **5 concrete mechanical defects** in how our `L3b` Nison patterns behave on SPY 2016–23:
1. **Zero-Count Dead Columns on `15m/1h/4h/daily` (`nison_counts.txt`):** `3BC` (`0/yr` on `15m/1h/4h/daily`!), `3WS` (`0/yr`!), `UG2C` (`0/yr`!), `TS_T`/`TS_B` (`0/yr`!), `R3M`/`F3M` (`0–1/yr`!), `DCC`/`MS`/`ES` (`0/yr` daily!). **Root cause:** `nison_patterns.py` demands strict real-body gaps (`o > V(c,1)` for `DCC`, `bl > V(bh,1)` for `MS/ES`, `long_` = `>= 1.3×` 20-bar median on all 3 bars + open strictly inside prior body for `3BC`/`3WS`), which almost never trigger on continuous intraday SPY bars (`open[t] ≈ close[t-1]`). **Result:** `~40+` of our `205` `L3b` columns are nearly constant (`age = NaN/max`) on `15m–daily`!
2. **Weakest Confirmation Type Hard-Coded in `HM+` and `IH+`:** `nison_patterns.py:63,81` defines `HM+` via next-bar **close** below body (`c < V(bl,1)`) — which Bulkowski found is the **worst** confirmation method (`5%`) vs **opening-gap confirmation (`82%`)**!
3. **Same-TF Trend Conflation (`st1` / `st2`):** `nison_patterns.py` checks only same-timeframe Layer 1 state (`st1 < 0` for bullish patterns) without separating **Primary Trend** vs **Secondary Pullback**, directly violating Bulkowski Findings #16–#17 (*"Avoid going long when the primary trend is downward"*).
4. **No Breakout-Close Trigger vs Completion-Bar Fire:** `L3b` flags every pattern on its completion bar (`m`), whereas Bulkowski proves breakouts take a median of **2–4 bars** after pattern completion (`days_to_brk_*` in CSV) and reversal/continuation validity is only established when price **closes past the pattern's high or low**.
5. **Heavy Exposure to Low-Rank & Textbook-Inverted Patterns:** Of the `38` Bulkowski chapters covered by `L3b`, **12 (`32%`) act OPPOSITE to textbook theory**, and **12 (`32%`) sit in the bottom quartile (`Overall Rank >= 75`)**, including high-frequency columns like `DJ_N` (`533/yr` on `15m`, rank `#83`), `TWT` (`758/yr`, rank `#81`), `SE` (`158/yr`, rank `#91`), `BE` (`124/yr`, rank `#84`), and `HM` (`76/yr`, rank `#87`)!

### C. All 12 Patterns Inside Our `L3b`/`L4s` That Behave **OPPOSITE** to Textbook Theory (Bull Market)

| Ch | Pattern | Our `L3b` / `L4s` | SPY `15m`/yr | Textbook Theory | Bulkowski Actual (Bull) | Actual (Bear) | Avg Move Bull Up/Dn | 10d Bull Up/Dn | OvRk | FrqRk |
|---:|---|---|---:|---|---|---|---:|---:|---:|---:|
| 41 | Hammer, Inverted | `L3b_IH` | 50 | Bullish reversal | **Bearish continuation 65%** | Bearish continuation 67% | 6.77% / -5.91% | 5.03% / -1.00% | 6 | 61 |
| 66 | Meeting Lines, Bearish | `L3b_CA_S` + `L4s` | 24 | Bearish reversal | **Bullish continuation 51%** | Bullish continuation 53% | 6.24% / -6.01% | 3.33% / -3.89% | 16 | 63 |
| 96 | Tweezers Bottom | `L3b_TWB` | 492 | Bullish reversal | **Bearish continuation 52%** | Bearish continuation 56% | 6.98% / -6.04% | 3.62% / -2.09% | 44 | 39 |
| 31 | Doji Star, Bullish | `L3b_DJS_B` + `L4s` | 18 | Bullish reversal | **Bearish continuation 64%** | Bearish continuation 71% | 6.76% / -5.57% | 5.10% / -1.31% | 49 | 53 |
| 46 | Harami Cross, Bullish | `L3b_HX_B` + `L4s` | 14 | Bullish reversal | **Bearish continuation 55%** | Bearish continuation 56% | 7.01% / -5.99% | 3.89% / -1.84% | 50 | 47 |
| 30 | Doji Star, Bearish | `L3b_DJS_T` + `L4s` | 28 | Bearish reversal | **Bullish continuation 69%** | Bullish continuation 67% | 6.01% / -5.59% | 2.09% / -4.09% | 51 | 43 |
| 43 | Harami, Bearish | `L3b_HAR_S` | 18 | Bearish reversal | **Bullish continuation 53%** | Bearish reversal 50% | 6.03% / -5.97% | 2.73% / -2.31% | 72 | 26 |
| 102 | Upside Gap Two Crows | `L3b_UG2C` | 0 | Bearish reversal | **Bullish continuation 60%** | Bullish continuation 53% | 6.60% / -5.83% | 2.94% / -3.64% | 74 | 75 |
| 45 | Harami Cross, Bearish | `L3b_HX_S` | 19 | Bearish reversal | **Bullish continuation 57%** | Bullish continuation 56% | 5.73% / -5.52% | 2.43% / -2.60% | 80 | 45 |
| 97 | Tweezers Top | `L3b_TWT` | 758 | Bearish reversal | **Bullish continuation 56%** | Bullish continuation 55% | 5.79% / -5.70% | 2.45% / -2.59% | 81 | 35 |
| 28 | Doji, Northern | `L3b_DJ_N` + `L4s` | 533 | Bearish reversal | **Bullish continuation 51%** | Bullish continuation 52% | 7.97% / -6.25% | 3.17% / -1.20% | 83 | 6 |
| 42 | Hanging Man | `L3b_HM` | 76 | Bearish reversal | **Bullish continuation 59%** | Bullish continuation 59% | 6.31% / -6.10% | 1.64% / -2.04% | 87 | 16 |

### D. All 7 Bulkowski **Investment-Grade** (`>= 66%` & Freq Rank `<= 51`) Patterns **MISSING** from Our `L3b`

| Ch | Pattern | Lines | N | Actual Bull / Bear | OvRk | FrqRk | Avg Move Bull Up/Dn | 10d Bull Up/Dn | Med H% | MeasHit% | Exact Identification Guidelines (`Table X.1`) |
|---:|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| 98 | **Two Black Gapping Candles** | Two | 18264 | Bearish continuation 68% / 69% | 10 | 29 | 6.97% / -6.09% | 4.83% / -1.64% | 4.16% | 61/% | First day: Price gaps lower from the prior day and forms a black candle. ; Second day: A lower high forms on the second black candle. |
| 9 | **Above the Stomach** | Two | 16929 | Bullish reversal 66% / 67% | 31 | 32 | 6.82% / -5.17% | 2.74% / -3.05% | 3.82% | 61/53% | First day: Black candle. ; Second day: White candle opening and closing at or above the midpoint of the prior black candle’s body. |
| 90 | **Three Outside Up** | Three | 20000+ | Bullish reversal 75% / 74% | 34 | 24 | 6.25% / -5.51% | 2.13% / -4.50% | 5.05% | 47/44% | First day: A black candle. ; Second day: A white candle opens below the prior body and closes above the body, too. Price need not engulf the shadows. ; Last day: A white candle in which price closes higher. |
| 89 | **Three Outside Down** | Three | 17569 | Bearish reversal 69% / 70% | 39 | 21 | 6.26% / -5.41% | 4.84% / -1.11% | 4.08% | 55/44% | First day: A white candle. ; Second day: A black candle opens higher and closes lower than the prior candle’s body, engulfing it. ; Last day: A candle with a lower close. |
| 54 | **Last Engulfing Bottom** | Two | 20000+ | Bearish continuation 65% / 67% | 48 | 13 | 6.63% / -5.44% | 3.99% / -0.91% | 2.93% |  | First day: A white candle. ; Second day: A black candle opens above the prior body and closes below the prior body. Price need not engulf the shadows. |
| 55 | **Last Engulfing Top** | Two | 20000+ | Bullish continuation 68% / 67% | 79 | 14 | 5.99% / -5.45% | 1.90% / -2.79% | 2.92% | 67/65% | First day: A black candle. ; Second day: A white candle, the body of which overlaps the prior black candle’s body. |
| 22 | **Deliberation** | Three | 7733 | Bullish continuation 77% / 75% | 93 | 48 | 5.65% / -5.16% | 1.82% / -5.24% | 6.03% |  | First and second days: Two long-bodied white candles. ; Third day: A small body that opens near the second day’s close. ; Open and close: Each candle opens and closes higher than the previous ones’ opens and closes. |

### E. All 9 Bulkowski **Top-15 Overall Performance Rank** Patterns **MISSING** from Our `L3b`

| OvRk | Ch | Pattern | Lines | N | Actual Bull | 10d Bull Up/Dn | 10d Bear Up/Dn | Med H% | Brk Vol Heavy/Light (Bull Up) | Caveat |
|---:|---:|---|---|---:|---|---:|---:|---:|---:|---|
| **1** | 87 | Three-Line Strike, Bearish | Four | 85 | Bullish reversal 84% | 2.47% / -8.81% | 7.53% / -6.82% | 5.69% | 5.05% / 5.75% | **RARE (<100)** |
| **2** | 88 | Three-Line Strike, Bullish | Four | 69 | Bearish reversal 65% | 4.25% / -4.23% | 16.91% / 1.30% | 3.39% | 5.45% / 3.68% | **RARE (<100)** |
| **5** | 103 | Upside Tasuki Gap | Three | 704 | Bullish continuation 57% | 4.49% / -3.24% | 4.70% / -9.20% | 6.57% | 7.25% / 5.73% |  |
| **8** | 65 | Matching Low | Two | 10283 | Bearish continuation 61% | 4.67% / -1.68% | 7.15% / -3.75% | 3.44% | 8.12% / 6.27% | Opp theory |
| **9** | 8 | Abandoned Baby, Bullish | Three | 293 | Bullish reversal 70% | 2.59% / -6.04% | 2.44% / -10.31% | 4.23% | 7.81% / 6.14% |  |
| **10** | 98 | Two Black Gapping Candles | Two | 18264 | Bearish continuation 68% | 4.83% / -1.64% | 6.45% / -3.11% | 4.16% | 7.38% / 6.46% |  |
| **11** | 14 | Breakaway, Bearish | Five | <100 | Bearish reversal 63% |  |  | % |  | **RARE (<100)** |
| **14** | 82 | Stick Sandwich | Three | 3402 | Bearish continuation 62% | 4.69% / -1.48% | 7.43% / -2.99% | 3.51% | 7.34% / 6.02% | Opp theory |
| **15** | 93 | Thrusting | Two | 4596 | Bullish reversal 57% | 3.34% / -2.57% | 4.40% / -5.92% | 3.61% | 7.30% / 6.18% | Opp theory |

### F. Bottom-Quartile (`Overall Rank >= 75`) Patterns Currently Sitting in `L3b`
**Tri-Star, Bearish** (`L3b_TS_T`, rank `76`, `15m=0/yr`), **Doji, Gravestone** (`L3b_GD`, rank `77`, `15m=47/yr`), **Doji, Southern** (`L3b_DJ_S`, rank `78`, `15m=392/yr`), **Harami Cross, Bearish** (`L3b_HX_S`, rank `80`, `15m=19/yr`), **Tweezers Top** (`L3b_TWT`, rank `81`, `15m=758/yr`), **Doji, Northern** (`L3b_DJ_N`, rank `83`, `15m=533/yr`), **Engulfing, Bullish** (`L3b_BE`, rank `84`, `15m=124/yr`), **Hanging Man** (`L3b_HM`, rank `87`, `15m=76/yr`), **Falling Three Methods** (`L3b_F3M`, rank `89`, `15m=1/yr`), **Engulfing, Bearish** (`L3b_SE`, rank `91`, `15m=158/yr`), **Rising Three Methods** (`L3b_R3M`, rank `94`, `15m=1/yr`), **Doji, Dragonfly** (`L3b_DD`, rank `98`, `15m=58/yr`)

---

## Part IV — Standardized Layer-by-Layer Methods for `books2` (Future Wave-3 Only — Do NOT Alter Stage 2)

- **`3B.5` (Layer 3 Context — Bulkowski Candle Geometry, Climax Turning Point & Breakout-Volume Filter):**
  1. Continuous relative candle height `(H - L) / median_22(H - L)` (Bulkowski's #1 predictor: `96% vs 4%`) and `146%` 22-bar climax turn flag (`(H-L) > 1.46 × mean_22(H-L)` at 2–3 bar extreme -> `67%` peak / `72%` valley within `±1` bar: wait rather than chase).
  2. Continuous upper/lower shadow ratios normalized by rolling **prior 6-bar average shadow** (`87%` / `88%` edge).
  3. **Breakout-bar volume (`> 21`-bar average, `91%` edge)** prioritized over interior candle volume trend (`48%/52%`, noise).
  4. Continuous bar closing-position third `(C - L) / (H - L)` (`40%` lowest / `32%` middle / `28%` highest) + **50-day EMA distance (`86%` below-50-EMA edge)** + **252-day yearly range position (`84%` lowest third)**.
- **`4B.54` (Layer 4 Setup — Investment-Grade & Primary-Trend-Aligned Candlestick Setups):**
  - Restrict candidate candlestick setups to non-rare Investment-Grade & Top-15 patterns (*Three Outside Up/Down*, *Two Black Gapping Candles*, *Above the Stomach*, *Last Engulfing Bottom/Top*, *Three Black Crows*, *Evening/Morning Star*, *Piercing*, *Matching Low*, *Stick Sandwich*, *Thrusting*) **strictly gated by**: (a) opposite-direction secondary pullback (`3–7` bars) inside an aligned higher-TF **Primary Trend** (Findings #16–#17), (b) yearly range extreme third (avoid middle third, where reversals occur only `12%`), and (c) **actual empirical direction** (inverting textbook labels on the 36 opposite-working patterns like *Inverted Hammer*, *Deliberation*, *Doji Star*, *Hanging Man*, *Matching Low*, *Stick Sandwich*, *Thrusting*).
- **`5B.37` (Layer 5 Trade Plan — Opening-Gap Confirmation & Measure-Rule Sizing):**
  - Require **Opening-Gap Confirmation (`82%`)** on bar `t+1` (gap in breakout direction -> enter at open) or close breakout past `[min_L, max_H]` on **heavy breakout volume (`> 21`-bar avg)** instead of unconfirmed completion-bar entry or weak closing confirmation (`5%`).
  - Compute causal target expectation via Bulkowski's haircut measure rule `breakout_px ± (pattern_height × hit_rate_pct)` and reject trades whose expected distance fails to clear round-trip costs + Carver cost speed limit.
- **`8B.26` (Layer 8 Exit Management — Pattern-Boundary Invalidation Stop & Short-Horizon Decay):**
  - **Hard structural invalidation stop:** Exit longs on a close below the candle pattern's lowest low; exit shorts on a close above the candle pattern's highest high (Ch. 1 Findings #16–#17).
  - **Short-term time stop & momentum exit:** Median time from candle end to trend end is **`6–10` bars** (`days_to_end_*` in CSV); exit early on diminishing bar heights, oscillator rollover (`CCI(20,5)`), or adverse opening gap (Introduction walkthrough). Do NOT expect gaps/windows (`16%–33%` hold rate) or tall-candle 50% midpoints (uniform `39%`) to act as reliable support/resistance.

---

## Part V — Complete 103-Pattern Master Reference Table (Sorted by Overall Performance Rank)

All `72` columns (all 4 regimes' sample counts, 1d/5d/10d returns, short vs tall perf, upper/lower shadow medians, breakout volume splits, opening-gap confirmation, above/below 50-EMA, 12-month `L/M/H` splits, full identification guidelines, and best-performance checklists) are in `BOOKS2_BULKOWSKI_CANDLESTICK_STATS.csv`.

| OvRk | Ch | Pattern | Lns | Frq | N | Bull Actual | Bear Actual | AvgMv B-Up/Dn | 10d B-Up/Dn | MedH% | MeasHit | Brk/End d | Opp | IG | `L3b`/`L4s` |
|---:|---:|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | 87 | Three-Line Strike, Bearish | Four | 94 | 85 | Bull rev 84% | Bull rev 77% | 5.45/-8.60 | 2.47/-8.81 | 5.69 |  | 3/7 | YES |  |  |
| 2 | 88 | Three-Line Strike, Bullish | Four | 95 | 69 | Bear rev 65% | Bear rev 83% | 4.60/-7.86 | 4.25/-4.23 | 3.39 | 45/ | 5/9 | YES |  |  |
| 3 | 84 | Three Black Crows | Three | 60 | 2660 | Bear rev 78% | Bear rev 79% | 5.52/-5.19 | 6.95/-0.51 | 6.38 | 33/29 | 10/12 |  |  | 3BC |
| 4 | 38 | Evening Star | Three | 71 | 903 | Bear rev 72% | Bear rev 72% |  | 5.37/-1.57 | 4.81 |  | 6/10 |  |  | ES |
| 5 | 103 | Upside Tasuki Gap | Three | 74 | 704 | Bull cont 57% | Bull cont 53% | 6.62/-5.72 | 4.49/-3.24 | 6.57 |  | 6/10 |  |  |  |
| 6 | 41 | Hammer, Inverted | Two | 61 | 2147 | Bear cont 65% | Bear cont 67% | 6.77/-5.91 | 5.03/-1.00 | 3.52 | 68/57 | 5/9 | YES |  | IH |
| 7 | 104 | Window, Falling | None | 23 | 13997 | Bear cont 67% | Bear cont 73% |  |  |  |  |  |  | **IG** | FW |
| 8 | 65 | Matching Low | Two | 58 | 10283 | Bear cont 61% | Bear cont 61% | 7.18/-6.09 | 4.67/-1.68 | 3.44 | 69/ | 5/8 | YES |  |  |
| 9 | 8 | Abandoned Baby, Bullish | Three | 92 | 293 | Bull rev 70% | Bull rev 55% | 6.77/-8.69 | 2.59/-6.04 | 4.23 |  | 3/ |  |  |  |
| 10 | 98 | Two Black Gapping Candles | Two | 29 | 18264 | Bear cont 68% | Bear cont 69% | 6.97/-6.09 | 4.83/-1.64 | 4.16 | 61/ | 5/11 |  | **IG** |  |
| 11 | 14 | Breakaway, Bearish | Five | 98 | <100 | Bear rev 63% | Bear rev 89% |  |  |  |  |  |  |  |  |
| 12 | 69 | Morning Star | Three | 66 | 1192 | Bull rev 78% | Bull rev 65% | 7.08/-5.90 | 2.33/-4.23 | 5.67 | 48/ | 3/7 |  |  | MS |
| 13 | 71 | Piercing Pattern | Two | 40 | 9488 | Bull rev 64% | Bull rev 60% | 6.66/-5.98 | 2.54/-3.47 | 3.44 | 67/ | 3/8 |  |  | PRC+L4s |
| 14 | 82 | Stick Sandwich | Three | 59 | 3402 | Bear cont 62% | Bear cont 63% | 6.70/-5.66 | 4.69/-1.48 | 3.51 | 67/56 |  | YES |  |  |
| 15 | 93 | Thrusting | Two | 56 | 4596 | Bull rev 57% | Bull rev 57% | 6.71/-5.50 | 3.34/-2.57 | 3.61 | 65/54 | 4/9 | YES |  |  |
| 16 | 66 | Meeting Lines, Bearish | Two | 63 | 4677 | Bull cont 51% | Bull cont 53% | 6.24/-6.01 | 3.33/-3.89 | 4.04 |  | 5/7 | YES |  | CA_S+L4s |
| 17 | 50 | In Neck | Two | 62 | 3287 | Bear cont 53% | Bear cont 65% | 6.88/-5.53 | 4.45/-2.08 | 4.03 | 61/53 | 5/9 |  |  |  |
| 18 | 67 | Meeting Lines, Bullish | Two | 72 | 4021 | Bull rev 56% | Bear cont 52% | 6.99/-5.57 | 4.29/-2.39 | 3.90 | 66/57 | 5/8 |  |  | CA_B+L4s |
| 19 | 56 | Long Black Day | One | 9 | 20000+ | Continuation 53% | Continuation 56% | 6.58/-5.38 | 5.11/-0.94 | 3.66 | 62/54 | 5/11 |  |  |  |
| 20 | 86 | Three Inside Up | Three | 31 | 20000+ | Bull rev 65% | Bull rev 63% | 6.73/-5.76 | 2.61/-3.44 | 4.04 |  | 3/7 |  |  |  |
| 21 | 48 | Homing Pigeon | Two | 34 | 16670 | Bear cont 56% | Bear cont 57% | 6.84/-5.86 | 3.79/-1.71 | 3.56 | 68/57 | 4/9 | YES |  |  |
| 22 | 21 | Dark Cloud Cover | Two | 46 | 6281 | Bear rev 60% | Bear rev 63% | 6.98/-6.46 | 4.59/-2.06 | 3.80 | 59/56 | 5/8 |  |  | DCC+L4s |
| 23 | 34 | Downside Tasuki Gap | Three | 68 | 1164 | Bull rev 54% | Bear cont 51% | 5.43/-5.66 | 4.16/-2.93 | 6.06 |  | 6/11 | YES |  |  |
| 24 | 49 | Identical Three Crows | Three | 83 | 921 | Bear rev 79% | Bear rev 72% | 4.83/-5.45 | 5.67/-0.88 | 6.82 |  | 13/11 |  |  |  |
| 25 | 68 | Morning Doji Star | Three | 78 | 932 | Bull rev 76% | Bull rev 71% | 6.32/-4.46 | 2.10/-3.49 | 4.78 | 49/ | 3/6 |  |  |  |
| 26 | 33 | Downside Gap Three Methods | Three | 84 | 464 | Bull rev 62% | Bull rev 59% | 6.48/-5.17 | 3.08/-4.97 | 5.61 |  | 4/9 | YES |  |  |
| 27 | 101 | Upside Gap Three Methods | Three | 85 | 424 | Bear rev 59% | Bear rev 72% | 6.46/-6.04 | 4.92/-2.57 | 6.14 |  | 8/12 | YES |  |  |
| 28 | 95 | Tri-Star, Bullish | Three | 79 | 5105 | Bull rev 60% | Bull rev 55% | 7.30/-5.59 | 3.63/-2.28 | 3.53 | 73/65 | 4/7 |  |  | TS_B |
| 29 | 78 | Side-by-Side White Lines, Bearish | Three | 86 | 355 | Bear cont 56% | Bear cont 57% | 7.01/-6.04 | 4.60/-2.04 | 4.02 |  | 5/9 |  |  |  |
| 30 | 37 | Evening Doji Star | Three | 81 | 774 | Bear rev 71% | Bear rev 71% | 6.03/-6.08 | 4.79/-1.70 | 4.25 | 52/48 | 6/8 |  |  |  |
| 31 | 9 | Above the Stomach | Two | 32 | 16929 | Bull rev 66% | Bull rev 67% | 6.82/-5.17 | 2.74/-3.05 | 3.82 | 61/53 | 3/7 |  | **IG** |  |
| 32 | 92 | Three White Soldiers | Three | 67 | 3333 | Bull rev 82% | Bull rev 84% | 5.88/-5.35 | 1.49/-6.41 | 6.97 |  | 3/5 |  |  | 3WS |
| 33 | 70 | On Neck | Two | 70 | 2881 | Bear cont 56% | Bear cont 58% | 6.57/-6.11 | 4.37/-2.25 | 4.00 | 61/ | 5/9 |  |  |  |
| 34 | 90 | Three Outside Up | Three | 24 | 20000+ | Bull rev 75% | Bull rev 74% | 6.25/-5.51 | 2.13/-4.50 | 5.05 | 47/44 | 3/7 |  | **IG** |  |
| 35 | 72 | Rickshaw Man | One | 55 | 11108 | Continuation 51% | Reversal 50% | 6.93/-5.63 | 3.58/-2.55 | 3.23 | 71/67 | 4/7 | ind |  |  |
| 36 | 75 | Separating Lines, Bullish | Two | 76 | 2842 | Bull cont 72% | Bull cont 69% | 6.50/-4.91 | 2.52/-3.95 | 3.81 |  | 3/5 |  |  | SL_B+L4s |
| 37 | 27 | Doji, Long-Legged | One | 41 | 16968 | Bull cont 51% | Bull rev 50% | 6.88/-5.38 | 3.56/-2.39 | 3.37 | 68/64 | 4/7 | ind |  | LLD |
| 38 | 44 | Harami, Bullish | Two | 25 | 20000+ | Bull rev 53% | Bull rev 51% | 7.11/-5.72 | 3.29/-1.99 | 3.25 | 69/59 | 3/9 |  |  | HAR_B |
| 39 | 89 | Three Outside Down | Three | 21 | 17569 | Bear rev 69% | Bear rev 70% | 6.26/-5.41 | 4.84/-1.11 | 4.08 | 55/44 | 6/11 |  | **IG** |  |
| 40 | 74 | Separating Lines, Bearish | Two | 82 | 2572 | Bear cont 63% | Bear cont 76% | 6.31/-6.09 | 4.93/-1.85 | 3.75 |  | 6/8 |  |  | SL_S+L4s |
| 41 | 53 | Ladder Bottom | Five | 80 | 451 | Bull rev 56% | Bear cont 51% | 5.13/-4.36 | 3.92/-2.93 |  |  | 8/11 |  |  |  |
| 42 | 105 | Window, Rising | None | 20 | 18229 | Bull cont 75% | Bull cont 72% |  |  |  |  |  |  | **IG** | RW |
| 43 | 59 | Marubozu, Closing Black | One | 18 | 20000 | Continuation 52% | Continuation 54% | 6.93/-5.55 | 4.52/-0.46 | 2.49 | 76/69 | 3/9 |  |  |  |
| 44 | 96 | Tweezers Bottom | Two | 39 | 20000+ | Bear cont 52% | Bear cont 56% | 6.98/-6.04 | 3.62/-2.09 | 3.17 | 71/65 | 4/7 | YES |  | TWB |
| 45 | 15 | Breakaway, Bullish | Five | 97 | <100 | Bull rev 59% | Bull rev 71% |  |  |  |  |  |  |  |  |
| 46 | 79 | Side-by-Side White Lines, Bullish | Three | 73 | 984 | Bull cont 66% | Bull cont 64% | 5.28/-5.09 | 2.02/-3.58 | 3.79 |  | 4/7 |  |  |  |
| 47 | 83 | Takuri Line | One | 28 | 20000+ | Bull rev 66% | Bull rev 63% | 7.90/-6.30 | 2.03/-2.66 | 2.43 | 82/78 | 2/9 |  |  |  |
| 48 | 54 | Last Engulfing Bottom | Two | 13 | 20000+ | Bear cont 65% | Bear cont 67% | 6.63/-5.44 | 3.99/-0.91 | 2.93 |  | 4/9 | YES | **IG** |  |
| 49 | 31 | Doji Star, Bullish | Two | 53 | 9394 | Bear cont 64% | Bear cont 71% | 6.76/-5.57 | 5.10/-1.31 | 4.17 | 59/51 | 6/10 | YES |  | DJS_B+L4s |
| 50 | 46 | Harami Cross, Bullish | Two | 47 | 20000+ | Bear cont 55% | Bear cont 56% | 7.01/-5.99 | 3.89/-1.84 | 2.82 | 74/ | 4/8 | YES |  | HX_B+L4s |
| 51 | 30 | Doji Star, Bearish | Two | 43 | 11810 | Bull cont 69% | Bull cont 67% | 6.01/-5.59 | 2.09/-4.09 | 4.21 |  | 3/6 | YES | **IG** | DJS_T+L4s |
| 52 | 77 | Shooting Star, Two-Candle | Two | 51 | 6434 | Bull cont 61% | Bull cont 58% | 6.01/-4.84 | 3.27/-2.48 | 4.26 |  | 5/7 | YES |  |  |
| 53 | 57 | Long White Day | One | 10 | 20000+ | Continuation 58% | Continuation 55% | 6.50/-6.02 | 2.02/-3.91 | 3.93 | 57/55 | 2/6 |  |  |  |
| 54 | 10 | Advance Block | Three | 65 | 1564 | Bull cont 64% | Bull cont 61% | 5.82/-5.14 | 2.59/-3.07 | 4.13 | 53/51 | 4/7 | YES |  |  |
| 55 | 76 | Shooting Star, One-Candle | One | 37 | 15917 | Bear rev 59% | Bear rev 60% | 6.22/-6.39 | 3.34/-1.34 | 2.03 |  | 3/6 |  |  | SS+L4s |
| 56 | 85 | Three Inside Down | Three | 33 | 20000+ | Bear rev 60% | Bear rev 63% | 5.85/-5.89 | 3.83/-1.78 | 3.62 | 58/56 |  |  |  |  |
| 57 | 58 | Marubozu, Black | One | 30 | 19993 | Continuation 53% | Continuation 54% | 7.28/-5.95 | 4.39/-0.88 | 2.26 | 78/76 | 4/8 |  |  |  |
| 58 | 61 | Marubozu, Opening Black | One | 5 | 20000+ | Continuation 52% | Continuation 53% | 7.12/-5.86 | 3.78/-1.20 | 2.74 |  | 4/10 |  |  |  |
| 59 | 11 | Below the Stomach | Two | 38 | 19500 | Bear rev 60% | Bear rev 65% | 5.02/-5.26 | 3.33/-1.55 | 3.25 | 60/ | 5/7 |  |  |  |
| 60 | 100 | Unique Three-River Bottom | Three | 89 | 80 | Bear cont 60% | Bear cont 57% | 6.94/-5.45 | 3.22/-2.13 | 3.56 |  | 7/11 | YES |  |  |
| 61 | 99 | Two Crows | Three | 64 | 1534 | Bear rev 54% | Bear rev 58% | 6.39/-6.29 | 4.30/-2.57 | 5.10 | 47/44 | 6/8 |  |  |  |
| 62 | 13 | Belt Hold, Bullish | One | 22 | 14542 | Bull rev 71% | Bull rev 71% | 6.77/-5.86 | 2.05/-2.92 | 2.78 | 74/71 | 2/ |  | **IG** | BH_B |
| 63 | 12 | Belt Hold, Bearish | One | 19 | 19198 | Bear rev 68% | Bear rev 69% | 6.41/-5.90 | 3.92/-1.07 | 2.43 | 75/71 | 4/8 |  | **IG** | BH_S |
| 64 | 7 | Abandoned Baby, Bearish | Three | 96 | 238 | Bear rev 69% | Bull cont 52% | 7.04/-5.59 | 4.16/-1.83 | 4.26 |  | 6/7 |  |  |  |
| 65 | 40 | Hammer | One | 36 | 20000+ | Bull rev 60% | Bull rev 59% | 7.51/-6.10 | 2.29/-2.25 | 1.99 |  | 2/8 |  |  | HAM+L4s |
| 66 | 17 | Candle, Short Black | One | 50 | 5593 | Reversal 52% | Continuation 53% | 7.98/-6.92 | 2.66/-1.25 | 1.22 | 95/93 | 2/8 | YES |  |  |
| 67 | 47 | High Wave | One | 17 | 20000+ | Reversal 51% | Reversal 52% | 7.04/-5.95 | 2.64/-1.72 | 2.46 | 77/ | 3/8 | ind |  |  |
| 68 | 19 | Candle, White | One | 4 | 23665 | Continuation 51% | Continuation 50% | 7.19/-5.90 | 1.96/-2.20 | 2.19 | 81/ | 2/7 | YES |  |  |
| 69 | 81 | Spinning Top, White | One | 2 | 20000+ | Reversal 50% | Reversal 52% | 7.26/-5.88 | 2.43/-1.69 | 2.03 | 83/80 | 2/7 | ind |  |  |
| 70 | 60 | Marubozu, Closing White | One | 15 | 20000+ | Continuation 55% | Continuation 55% | 6.77/-5.76 | 1.53/-3.23 | 2.59 | 72/71 | 2/6 |  |  |  |
| 71 | 63 | Marubozu, White | One | 27 | 20000+ | Continuation 56% | Continuation 56% | 6.83/-5.77 | 1.52/-3.55 | 2.42 | 75/73 | 2/6 |  |  |  |
| 72 | 43 | Harami, Bearish | Two | 26 | 20000+ | Bull cont 53% | Bear rev 50% | 6.03/-5.97 | 2.73/-2.31 | 3.08 |  | 4/7 | YES |  | HAR_S |
| 73 | 80 | Spinning Top, Black | One | 1 | 20000+ | Reversal 51% | Reversal 52% | 7.02/-5.91 | 2.74/-1.22 | 2.01 | 83/79 | 2/8 | ind |  |  |
| 74 | 102 | Upside Gap Two Crows | Three | 75 | 757 | Bull cont 60% | Bull cont 53% | 6.60/-5.83 | 2.94/-3.64 | 5.36 |  | 5/9 | YES |  | UG2C |
| 75 | 62 | Marubozu, Opening White | One | 7 | 20000+ | Continuation 54% | Continuation 54% | 6.41/-6.08 | 2.06/-2.84 | 2.87 |  | 2/7 |  |  |  |
| 76 | 94 | Tri-Star, Bearish | Three | 77 | 5555 | Bear rev 52% | Bear rev 61% | 6.70/-4.99 | 3.78/-1.46 | 3.42 |  | 5/7 |  |  | TS_T |
| 77 | 26 | Doji, Gravestone | One | 42 | 30000 | Bear rev 51% | Bear rev 51% | 6.81/-5.69 | 3.86/-1.01 | 2.25 | 78/77 | 4/6 | ind |  | GD |
| 78 | 29 | Doji, Southern | One | 8 | 20000+ | Bull rev 52% | Bull rev 51% | 8.22/-6.24 | 3.15/-1.37 | 1.89 |  | 2/8 |  |  | DJ_S |
| 79 | 55 | Last Engulfing Top | Two | 14 | 20000+ | Bull cont 68% | Bull cont 67% | 5.99/-5.45 | 1.90/-2.79 | 2.92 | 67/65 | 2/7 | YES | **IG** |  |
| 80 | 45 | Harami Cross, Bearish | Two | 45 | 20000+ | Bull cont 57% | Bull cont 56% | 5.73/-5.52 | 2.43/-2.60 | 2.75 | 69/68 | 4/6 | YES |  | HX_S |
| 81 | 97 | Tweezers Top | Two | 35 | 20000+ | Bull cont 56% | Bull cont 55% | 5.79/-5.70 | 2.45/-2.59 | 3.02 | 65/64 | 4/6 | YES |  | TWT |
| 82 | 16 | Candle, Black | One | 3 | 20000+ | Continuation 52% | Continuation 53% | 4.44/-6.53 | 0.28/-2.46 | 2.07 |  | 3/7 | YES |  |  |
| 83 | 28 | Doji, Northern | One | 6 | 20000+ | Bull cont 51% | Bull cont 52% | 7.97/-6.25 | 3.17/-1.20 | 1.79 |  | 2/7 | YES |  | DJ_N+L4s |
| 84 | 36 | Engulfing, Bullish | Two | 12 | 20000 | Bull rev 63% | Bull rev 62% | 4.60/-5.91 | -0.05/-3.77 | 3.17 |  | 2/6 |  |  | BE+L4s |
| 85 | 18 | Candle, Short White | One | 54 | 4886 | Reversal 52% | Reversal 51% | 7.72/-6.93 | 1.95/-2.05 | 1.26 |  |  | YES |  |  |
| 86 | 64 | Mat Hold | Five | 93 | 52 | Bull cont 78% | Bull cont 67% | 5.00/-8.47 | 0.72/-7.21 | 5.96 |  | 2/4 |  |  |  |
| 87 | 42 | Hanging Man | One | 16 | 20000+ | Bull cont 59% | Bull cont 59% | 6.31/-6.10 | 1.64/-2.04 | 1.71 | 85/85 | 2/7 | YES |  | HM |
| 88 | 24 | Doji, Gapping Down | One | 57 | 17603 | Bull rev 56% | Bull rev 54% | 7.54/-5.87 | 2.52/-1.93 | 0.48 | 95/93 | 2/8 | YES |  |  |
| 89 | 39 | Falling Three Methods | Five | 91 | <100 | Bear cont 71% | Bear cont 67% |  |  |  |  |  |  |  | F3M |
| 90 | 3 | 8 New Price Lines | Eight | 52 | 4224 | Bull cont 53% | Bear rev 50% | 5.88/-6.33 | 2.14/-2.01 | 10.07 | 81/92 | 3/6 | YES |  |  |
| 91 | 35 | Engulfing, Bearish | Two | 11 | 20000 | Bear rev 79% | Bear rev 82% | 2.79/-6.80 | -1.56/-3.56 | 2.62 | 45/74 | 4/5 |  | **IG** | SE+L4s |
| 92 | 25 | Doji, Gapping Up | One | 49 | 17176 | Bear rev 57% | Bear rev 58% | 6.19/-5.89 | 2.35/-1.03 | 0.98 | 92/93 | 2/6 | YES |  |  |
| 93 | 22 | Deliberation | Three | 48 | 7733 | Bull cont 77% | Bull cont 75% | 5.65/-5.16 | 1.82/-5.24 | 6.03 |  | 4/7 | YES | **IG** |  |
| 94 | 73 | Rising Three Methods | Five | 88 | 102 | Bull cont 74% | Bull cont 79% | 6.86/-4.31 | 3.96/-5.10 | 4.92 |  | 3/7 |  |  | R3M |
| 95 | 6 | 13 New Price Lines | Thirteen | 90 | 95 | Bear rev 57% | Bull cont 74% | 4.88/-4.24 | 2.52/-0.65 | 12.36 | 76/ | 3/6 |  |  |  |
| 96 | 52 | Kicking, Bullish | Two | 100 | 139 | Bull rev 53% | Bull rev 50% | 4.44/-2.69 | 2.78/-2.22 | 3.58 | 52/42 | 2/4 |  |  |  |
| 97 | 32 | Doji Star, Collapsing | Three | 101 | <100 | Bear rev 63% | None found % |  |  |  |  |  |  |  |  |
| 98 | 23 | Doji, Dragonfly | One | 44 | 20000+ | Reversal 50% | Continuation 51% | 4.60/-5.52 | -0.46/-3.89 | 2.17 | 78/77 | 3/6 | ind |  | DD |
| 99 | 5 | 12 New Price Lines | Twelve | 87 | 192 | Bull cont 51% | Bull cont 61% | 4.97/-4.88 | 2.07/-1.11 | 12.69 |  | 3/6 | YES |  |  |
| 100 | 4 | 10 New Price Lines | Ten | 69 | 901 | Bear rev 51% | Bull cont 54% | 5.04/-5.26 | 1.84/-1.17 | 10.82 | 73/85 | 2/6 |  |  |  |
| 101 | 20 | Concealing Baby Swallow | Four | 103 | <100 | Bear cont 75% | None found % |  |  |  |  |  | YES |  |  |
| 102 | 51 | Kicking, Bearish | Two | 102 | 116 | Bear rev 54% | Bear cont 80% | 6.62/6.36 | 3.90/-1.60 | 3.75 | 44/51 | 6/6 |  |  |  |
| 103 | 91 | Three Stars in the South | Three | 99 | <100 | Bull rev 86% | Bull rev 100% |  |  |  |  |  |  |  |  |
