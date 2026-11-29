# BOOKS2 — Alexander Elder, *The New Trading for a Living* (EMA, Channel, MACD, Impulse, Triple Screen & Stop Methods)

**Source:** Alexander Elder, *The New Trading for a Living: Psychology, Discipline, Trading Tools and Systems, Risk Control, Trade Management* (John Wiley & Sons, Hoboken, NJ, 2014; revised edition of *Trading for a Living*, 1993). PDF file read: `The new trading for a living  psychology, discipline, trading tools and systems, risk control, trade management (Elder, Alexander, 1950- author etc.) (z-library.sk, 1lib.sk, z-lib.sk).pdf` (**312 PDF pages**, full text extracted with `pypdf`, 738,398 characters; printed body p.1–286 ending with the Index, PDF 305–310 blank endpapers, PDF 311–312 jacket flaps/back cover).

**Page convention:** Printed book page vs PDF page is a constant offset across the entire numbered body: **PDF = printed + 18** (`p.1` = PDF 19 through `p.286` = PDF 304). Every reference below is written as `p.X (PDF Y)`. Front matter runs `p.vii–xiii` (PDF 11–16).

**Book's general conventions:**
- **Price input for EMAs & indicators:** Closing prices by default (`Ch. 22, p.75–76 [PDF 93–94]`; `Ch. 23, p.81 [PDF 99]`; `Ch. 27, p.100–101 [PDF 118–119]`). Elder notes that MAs can also use `(High + Low) / 2` for day traders (`Ch. 22, p.78 [PDF 96]`), but all daily/weekly examples in the book use closing prices. Software charts in the book are StockCharts.com and TradeStation, whose EMA calculation includes today's close.
- **EMA formula (`Ch. 22, p.76 [PDF 94]`):** $\text{EMA}_t = P_t \cdot K + \text{EMA}_{t-1} \cdot (1 - K)$, where $K = \frac{2}{N + 1}$. Initialization of the first EMA seed is not stated (standard software convention: SMA of first $N$ bars).
- **Bar vs. candle definition (`Ch. 17, p.51–53 [PDF 69–71]`):** Elder trades primarily with OHLC bar charts, while stating that all concepts apply equally to candlesticks (`p.53 [PDF 71]`). **Open** = amateurs' overnight orders (often near the day's high or low); **Close** = professionals' settlement verdict (dominates last hour); **High** = maximum power of bulls; **Low** = maximum power of bears; **High − Low** = conflict intensity. White/up candle (`Close > Open`) = pros more bullish than amateurs; black/down candle (`Close < Open`) = pros more bearish. Enter during short/normal bars (lower slippage); take profits on tall bars (`p.53 [PDF 71]`).
- **Timeframes & examples (`Ch. 21, p.72–73 [PDF 90–91]`; `Ch. 32, p.125–126 [PDF 143–144]`; `Ch. 33, p.126–132 [PDF 144–150]`):** Most chart examples are **daily** US stock/futures/index bars paired with a **weekly** strategic chart ("Factor of Five": 5 trading days per week; 25–30m or 39m paired with 5m or 8m for intraday day-trading). Weekly bars are plotted Monday–Friday **and updated daily** (`Ch. 23, p.85 [PDF 103]`): Monday's developing weekly bar equals Monday's daily bar (heavily discounted), gaining trust through Thursday–Friday.
- **Discretionary + mechanical guardrails (`Part 8 intro, p.150–151 [PDF 168–169]`):** Elder describes himself as a discretionary swing trader who enforces strict mechanical prohibitions: never buy above the upper channel line, never short below the lower channel line, never trade against the Impulse system, and never violate the 2% / 6% risk rules.
- **Note on omissions in the 2014 edition (`Preface, p.xi [PDF 15]`):** Elder trimmed technical chapters from the 1993 edition and moved several to a downloadable addendum. In particular, **Elder-ray (Bull Power / Bear Power)** is named only twice (`p.73 [PDF 91]`, `p.158 [PDF 176]`) with **no formula or rules** in this book; **Chandelier stops** do not appear anywhere in this book. Neither is imported from outside sources here.
- **No numerical backtest tables:** Elder provides chart case studies and qualitative claims rather than systematic backtest tables; every efficacy statement below is marked **"author's claim, unverified"**.

---

## Index

| Method | Name | Layer(s) | Chapter | Page (PDF) |
|---|---|---|---|---|
| E01 | Single EMA Slope Trend Filter, Flat-EMA Range Detector & Rejected MA Rules | 1 | 19, 22 | p.63, 74–78 (PDF 81, 92–96) |
| E02 | Pullback to Rising EMA / Rally Rejection at Falling EMA | 2, 4, 5, 8 | 19, 22 | p.61, 63–64, 77–78 (PDF 79, 81–82, 95–96) |
| E03 | Dual-EMA Value Zone (2:1 Fast/Slow EMA Pair) | 1, 2, 4 | 22, 38, 58 | p.78–80, 153, 240 (PDF 96–98, 171, 258) |
| E04 | Average EMA Penetration Limit-Order Entry (Triple Screen Screen 3) | 4, 5 | 39, 54 | p.159–161, 222–223 (PDF 177–179, 240–241) |
| E05 | Symmetrical EMA Channel / Autoenvelope (95% Containment, No-Chase Ban & Channel Tactics) | 2, 4, 8 | 22, 38, 41 | p.79, 150–151, 166–171 (PDF 97, 168–169, 184–189) |
| E06 | Multiple ATR Channels Around EMA (±1, ±2, ±3 ATR) | 2, 4, 5, 8 | 24, 41, 54 | p.93–94, 169, 221, 223 (PDF 111–112, 187, 239, 241) |
| E07 | 21-EMA Standard Deviation Channels (Bollinger Bands — Options Volatility Only) | 1, 5 | 41 | p.167, 172 (PDF 185, 190) |
| E08 | MACD Lines (12-26-9 EMA) Crossover | 1, 4, 5 | 23 | p.80–83 (PDF 98–101) |
| E09 | MACD-Histogram Slope, 3-Month Extreme Continuation & Indicator Seasons | 1, 3, 4, 8 | 19, 23, 32 | p.64, 83–85, 122–124 (PDF 82, 101–103, 140–142) |
| E10 | MACD-Histogram Zero-Crossover Divergence (With Channel/False-Breakout Confluence & Hound of the Baskervilles) | 3, 4, 5 | 23, 41, 55 | p.86–89, 170–171, 229 (PDF 104–107, 188–189, 247) |
| E11 | The Impulse System (Fast EMA Slope + MACD-Histogram Slope Censorship) | 1, 3, 4, 8 | 39, 40 | p.157, 162–166 (PDF 175, 180–184) |
| E12 | Triple Screen Trading System (Weekly Tide, Daily Oscillator Wave, Screen-3 Trigger) | 1, 3, 4, 5, 8 | 32, 39 | p.125–126, 154–162 (PDF 143–144, 172–180) |
| E13 | Force Index — 2-Day EMA Pullback Trigger, Exit & 5× Down-Spike Recoil | 3, 4, 5, 8 | 30, 39 | p.112–116, 158–159 (PDF 130–134, 176–177) |
| E14 | Force Index — 13-Day EMA Trend Control, Divergences & Weekly Envelope | 1, 3, 4 | 30, 57 | p.113, 116–117, 236 (PDF 131, 134–135, 254) |
| E15 | 5-Day EMA of Volume (Trend Affirmation & Pullback Volume Dry-Up) | 3, 4 | 22, 28, 29 | p.78, 107 (PDF 96, 125) |
| E16 | Stocks Above 50-Day MA Breadth Reversal (Weekly 75% / 25%) | 1, 4 | 35 | p.139–140 (PDF 157–158) |
| E17 | False Breakout Fade & Kangaroo Tail Rejection (At S/R, EMA, or Channel Lines) | 2, 4, 5, 8 | 18, 19, 20, 41, 55 | p.59–61, 65–67, 170, 229 (PDF 77–79, 83–85, 188, 247) |
| E18 | SafeZone Noise-Filtered Stop (22-EMA Trend-Gated) | 5, 6, 8 | 54 | p.220 (PDF 238) |
| E19 | Nic's Stop, Non-Round Placement, Breakeven "Cuffing", 1/3 Profit Trail & Catastrophic Stop | 5, 6, 8 | 18, 22, 54 | p.59, 77, 219–225 (PDF 77, 95, 237–243) |
| E20 | Profit Targets Tied to Value Zone, Channels & S/R ("Enough" + 2:1 Reward/Risk Gate) | 5, 8 | 38, 39, 53 | p.154, 162, 215–218 (PDF 172, 180, 233–236) |
| E21 | Channel-Height Trade Grading (A-Trade >= 30%), Buy/Sell Bar Grades & Trade Apgar (>= 7/10) | 4, 5, 8, 9 | 33, 55, 58, 59 | p.131, 225–228, 238–244 (PDF 149, 243–246, 256–262) |
| E22 | Risk Control Sizing: 2% Rule ("Iron Triangle") & 6% Monthly Drawdown Rule | 6 | 19, 49–51 | p.64, 202–210 (PDF 82, 220–228) |
| E23 | ETF & Options Vehicle Rules (SPY/QQQ Exception; Option Buying Rejected; Delta <= 0.10 Writing; Crash Puts) | 5, 7 | 43, 44 | p.176–185 (PDF 194–203) |

---

## Methods

### Method E01: Single EMA Slope Trend Filter, Flat-EMA Range Detector & Rejected MA Rules
- **Layer(s):** 1 (trend / market structure)
- **Source:** Ch. 19 "Trends and Trading Ranges", p.63 (PDF 81); Ch. 22 "Moving Averages", p.74–78 (PDF 92–96)
- **What it claims to identify or do:** Uses the slope of a 10–30 bar EMA to objectively classify market inertia as uptrend, downtrend, or aimless trading range, replacing subjective diagonal trendlines.
- **Exact rule:**
  1. Compute closing-price exponential moving average: $\text{EMA}_t = \text{Close}_t \cdot K + \text{EMA}_{t-1} \cdot (1 - K)$, with $K = \frac{2}{N + 1}$, $N \in [10, 30]$ (Elder's defaults: $N = 22$ for ~22 trading days/month or $N = 26$ for half the trading weeks in a year; never $N < 8$; $N = 200$ only for long-term stock investors, p.76).
  2. **Slope up (bullish inertia):** $\text{EMA}_t > \text{EMA}_{t-1}$ → trade from the long side only (p.77).
  3. **Slope down (bearish inertia):** $\text{EMA}_t < \text{EMA}_{t-1}$ → trade from the short side only (p.77).
  4. **Flat EMA / trading range detector (Ch. 19, p.63 [PDF 81]):** If the 20–30 bar EMA has not reached a new high or new low over the past month (suggestion, not from the book: 21 or 22 trading days, i.e., $\text{EMA}_t < \max(\text{EMA}_{t-21..t-1})$ and $\text{EMA}_t > \min(\text{EMA}_{t-21..t-1})$), classify the market as a trading range and **do not use trend-following methods** (p.77).
  5. **Explicitly rejected MA methods (what does NOT work):**
     - **Simple Moving Averages (SMAs, p.75 [PDF 93]):** "Fatal flaw — barks twice" (jumps once when new bar enters and again when an old extreme drops off; worst for short $N$, mild at $N = 200$).
     - **Weighted Moving Averages (WMAs, p.78 [PDF 96]):** Too complicated; use EMAs instead.
     - **Mechanical MA crossovers** (e.g., Donchian 4/9/18-day crossovers, p.78 [PDF 96]): Only work in strong trends; whipsaw badly in trading ranges.
     - **Mechanical close-through filters** (requiring 2 consecutive closes across the MA or penetration by a fixed margin, p.78 [PDF 96]): Explicitly rejected as self-defeating — they reduce profits as much as losses and ruin early trend lock-on.
     - **Per-stock parameter fiddling (p.77 [PDF 95]):** Use one fixed yardstick across all instruments in the same timeframe.
- **Timeframes:** Weekly, daily, or intraday (same $N$ across timeframes recommended, p.77, 79).
- **Inputs needed:** Daily (or weekly) closing prices.
- **Parameters the author leaves open:** Exact $N$ in $[10, 30]$ (22 or 26 favored); exact definition of "a month" for the flat-EMA test (21–22 trading days implied); minimum non-zero slope tolerance for "flat and only wiggles a little" (`p.77 [PDF 95]`, not specified).
- **How the author says to confirm it:** Combine with pattern of higher highs / higher lows (`Ch. 19, p.63`), Directional System / ADX (`Ch. 24`), or MACD-Histogram (`Ch. 23`); never trade on a single MA alone (`Ch. 22, p.79 [PDF 97]`).
- **What the author says makes it fail / when not to use it:** Whipsaws heavily in sideways trading ranges (`p.78 [PDF 96]`). Short EMAs ($N < 8$) defeat trend-following and multiply whipsaws (`p.76 [PDF 94]`).
- **Author's claimed result, if any:** Qualitative only ("EMA responds faster than SMA without jumping on old data drop-off"; author's claim, unverified).
- **How it could be measured on SPY:** On dividend-adjusted daily SPY (1994–2019 and 2020–2026), test $N \in \{22, 26\}$ (plus owner's $N = 60$): compare forward 1/5/10-day returns when $\text{EMA}_t > \text{EMA}_{t-1}$ vs $\text{EMA}_t < \text{EMA}_{t-1}$ vs flat-month regime, and test whether gating other rules with the flat-EMA filter improves profit beyond SPY's normal rise and reduces max drawdown.
- **Fit to the owner's idea:** Neither (Layer 1 regime/direction gate that conditions support-hold vs rejection).
- **Conflicts:** **Directly conflicts with Connors & Alvarez** (`BOOKS2_L4_connors_alvarez_v1.md`, M01/M06/M29), who use **simple** MAs (SMA5, SMA10, SMA200) and evaluate **level** (`Close > SMA200`) rather than **slope** (`EMA_t > EMA_{t-1}`). **Agrees with Grimes ch. 7**, who also favors a ~20-EMA for trend direction and avoiding chop rather than mechanical crossovers. **Differs from Nison ch. 13**, which emphasizes a longer 65-day MA for intermediate trend.

---

### Method E02: Pullback to Rising EMA / Rally Rejection at Falling EMA
- **Layer(s):** 2 (levels), 4 (setup), 5 (trade plan), 8 (exit)
- **Source:** Ch. 19 "Trends and Trading Ranges", p.61, 63–64 (PDF 79, 81–82); Ch. 22 "Moving Averages", p.77–78 (PDF 95–96)
- **What it claims to identify or do:** Treats a rising EMA as moving support (buy dips near it) and a falling EMA as moving resistance (short rallies up to it).
- **Exact rule:**
  1. **Long (support hold):** Daily EMA ($N = 22$ in Fig. 19.1, 19.2, 22.1; or $N = 26$) is rising ($\text{EMA}_t > \text{EMA}_{t-1}$). Buy when price dips "near" the EMA (p.77, 78 — exact proximity threshold **not specified**; see Open Questions; compare Ch. 21 p.70 [PDF 88] scan example: "rising EMA and price no more than 1% above EMA").
  2. **Long stop & breakeven move (p.77 [PDF 95]):** Place initial protective stop below the latest minor low; move stop to breakeven as soon as prices close higher than entry (exact timing: next higher close).
  3. **Short (rally rejection at falling EMA):** Daily EMA is falling ($\text{EMA}_t < \text{EMA}_{t-1}$). Sell short when price rallies "toward" the falling EMA (p.77; Fig. 19.1 p.61 [PDF 79] explicitly illustrates prices pulling back up to a declining 22-day EMA as a shorting setup).
  4. **Short stop & breakeven move (p.77 [PDF 95]):** Place initial protective stop above the latest minor high; lower stop to breakeven as prices drop.
  5. **What Elder says about EMA failure / close through EMA:** He **never** prescribes exiting on a close through the EMA (and rejects close-through filters on p.78); instead, a deep pullback warns of reversal (`Ch. 19, p.64 [PDF 82]`), and the slow EMA actually turning down marks the end of the uptrend (`Ch. 22, Fig. 22.2 p.80 [PDF 98]`).
- **Timeframes:** Daily (primary examples) or weekly/intraday.
- **Inputs needed:** Daily OHLC.
- **Parameters the author leaves open:** EMA length $N \in [10, 30]$ (22 default in Ch. 22); exact definition of "dip near" / "rally toward" EMA (not specified; p.70 mentions $\le 1\%$ above EMA for a scan); definition of "latest minor low/high" (not specified); profit target (left to Ch. 41/53 channels).
- **How the author says to confirm it:** Do not trade on EMA alone (`p.79 [PDF 97]`); confirm with higher-timeframe (weekly) trend (`Ch. 39`), Impulse censorship (`Ch. 40`), or volume drying up during the pullback (`Ch. 28, p.107 [PDF 125]`).
- **What the author says makes it fail / when not to use it:** (1) Flat EMA / trading range (`p.77–78`); (2) crowded pullback waiting areas (`Ch. 19, p.64 [PDF 82]`); (3) deep pullbacks that are actually early trend reversals (`p.64`, illustrated in Ch. 59 Fig. 59.3 MCP `p.246 [PDF 264]`, where buying a pullback to value failed because the larger bear trend resumed).
- **Author's claimed result, if any:** Qualitative only ("rising MA tends to serve as a floor, falling MA as a ceiling"; author's claim, unverified).
- **How it could be measured on SPY:** Direct level/signal test on daily adjusted SPY (1994–2019 and 2020–2026) for $N \in \{22, 26, 60\}$:
  - Support-hold variant: $\text{EMA}_t > \text{EMA}_{t-1}$, $\text{Low}_t \le \text{EMA}_t$ (or within $1\%$ above), $\text{Close}_t > \text{EMA}_t$ (and body-hold variant $\min(\text{Open}_t, \text{Close}_t) > \text{EMA}_t$).
  - Rejection variant: $\text{EMA}_t < \text{EMA}_{t-1}$, $\text{High}_t \ge \text{EMA}_t$ (or within $1\%$ below), $\text{Close}_t < \text{EMA}_t$ (and body-rejection variant $\max(\text{Open}_t, \text{Close}_t) < \text{EMA}_t$).
  - Compare 1/3/5-day forward returns against (a) ordinary days on the same side of the EMA and (b) identical touch-and-close candle shapes at non-EMA prices $1\text{–}4\%$ away. Separately test trade P&L with minor-low stop + breakeven move vs no breakeven move.
- **Fit to the owner's idea:** **Direct match — both support hold and rejection** (closest rule in the entire book to the owner's wick-touch / body-rejection hypothesis).
- **Conflicts:** **Directly conflicts with Grimes ch. 7**, who explicitly states MAs are *not* real support or resistance and rejects moving stops to breakeven early. **Agrees with Nison ch. 13** on MA touch needing confirmation/close, though Elder does not require a specific named candlestick pattern. **Conflicts with Connors & Alvarez M09/M31**, who find stops (including moving stops tighter) hurt mean-reversion stock/index returns.

---

### Method E03: Dual-EMA Value Zone (2:1 Fast/Slow EMA Pair)
- **Layer(s):** 1 (trend), 2 (levels), 4 (setup)
- **Source:** Ch. 22 "Moving Averages", p.78–80 & Fig. 22.2 (PDF 96–98); Ch. 38, p.153 (PDF 171); Ch. 58, p.240–241 (PDF 258–259)
- **What it claims to identify or do:** Defines objective "fair value" as the band between a fast and a slow EMA (2:1 ratio) so traders buy in or below value in uptrends and short in or above value in downtrends rather than chasing overextended prices.
- **Exact rule:**
  1. Plot two closing-price EMAs with ratio $\approx 2:1$: Elder's main pairs are **26 and 13** (used on both weekly and daily charts throughout the book, e.g., Fig. 22.2, 23.1, 23.2, 39.1–39.3, 40.2, 41.1, 41.3, 53.1, 55.1) or **22 and 11** on daily (`p.79 [PDF 97]`).
  2. **Trend:** Slope of the slow EMA ($\text{EMA}_{\text{slow}, t} > \text{EMA}_{\text{slow}, t-1}$ = uptrend; `<` = downtrend; Fig. 22.2 p.80).
  3. **Value zone:** The closed interval $[\min(\text{EMA}_{\text{fast}, t}, \text{EMA}_{\text{slow}, t}),\ \max(\text{EMA}_{\text{fast}, t}, \text{EMA}_{\text{slow}, t})]$.
  4. **Location states (codified in Trade Apgar, Ch. 58, p.240–241 [PDF 258–259]):**
     - *Long setups (slow EMA rising):* Price **above value** ($\text{Close}_t > \max(\text{EMA}_{\text{fast}}, \text{EMA}_{\text{slow}})$) = score `0` (vetoed / too late, do not overpay); **in value zone** = score `1` (acceptable pullback-to-value buy); **below value** ($\text{Close}_t < \min(\text{EMA}_{\text{fast}}, \text{EMA}_{\text{slow}})$) = score `2` (bargain buy).
     - *Short setups (slow EMA falling):* Price **below value** = score `0` (vetoed / chasing collapse); **in value zone** = score `1`; **above value** = score `2` (best shorting location).
  5. **Exit/reversal warning (Fig. 22.2 p.80 [PDF 98]; Fig. 23.4 p.88 [PDF 106]):** Slow EMA turning down ends the uptrend; prices punching below the value zone while MACD-H drops `< 0` marks a typical bull-market break; bear-market rallies commonly stall in the value zone (Fig. 23.3 p.86 [PDF 104]).
- **Timeframes:** Weekly (26/13-week) and daily (26/13-day or 22/11-day); same ratio on intraday (26/13-bar, Fig. 53.2).
- **Inputs needed:** Daily (and weekly) OHLC.
- **Parameters the author leaves open:** Choice of pair (`26/13` vs `22/11`, or any ~2:1 pair, p.79); whether "in value zone" is tested on the bar's `Close` or intraday `Low`/`High` (p.240 says "latest price" / close on daily homework p.236; Fig. 22.2 shows bar wicks and closes entering the zone).
- **How the author says to confirm it:** Must be combined with weekly trend / Impulse censorship (`Ch. 40`) and an entry trigger or divergence (`Ch. 39, 55, 58`). Never trade on dual EMAs alone (`p.79 [PDF 97]`).
- **What the author says makes it fail / when not to use it:** Buying a pullback into value fails when the broader trend has flipped bearish (`Ch. 59, Fig. 59.3 p.246 [PDF 264]`) or during flat, choppy ranges where the two EMAs tangle (`Ch. 22, p.77–78`).
- **Author's claimed result, if any:** Qualitative only ("pullback to value" is #2 of Elder's 3 personal strategies, `Ch. 38, p.153 [PDF 171]`; author's claim, unverified).
- **How it could be measured on SPY:** On daily adjusted SPY (`26/13` and `22/11` EMAs, 1994–2019 and 2020–2026), bucket all uptrend days ($\text{EMA}_{\text{slow}, t} > \text{EMA}_{\text{slow}, t-1}$) into 3 disjoint location bins: `below value`, `in value zone` (both Close-in-zone and Low-touching-zone with Close above slow EMA), and `above value`. Compare 1/3/5-day forward returns against (a) ordinary uptrend days above value and (b) synthetic bands shifted $1\text{–}4\%$ away from the EMAs. Repeat mirror test for downtrend days ($\text{EMA}_{\text{slow}, t} < \text{EMA}_{\text{slow}, t-1}$).
- **Fit to the owner's idea:** **Direct match — support hold & rejection zone** (generalizes a single EMA line into a two-EMA zone; explicitly distinguishes pullbacks into value from rallies stalling in a falling value zone).
- **Conflicts:** **Agrees conceptually with Connors & Alvarez** (M01/M04/M12: buying pullbacks beats buying strength/extended highs), though Connors & Alvarez measure pullback via 10-day lows / RSI(2) rather than a 2:1 EMA zone. **Agrees with Grimes ch. 7** on pullbacks after an impulse toward the 20-EMA, though Grimes treats the EMA as a rough mean-reversion magnet rather than structural support.

---

### Method E04: Average EMA Penetration Limit-Order Entry (Triple Screen Screen 3)
- **Layer(s):** 4 (setup), 5 (trade plan — entry trigger)
- **Source:** Ch. 39 "Triple Screen Trading System", p.159–161 & Fig. 39.3 (PDF 177–179); Ch. 54, p.222–223 (PDF 240–241)
- **What it claims to identify or do:** Places a pre-market limit buy below tomorrow's projected EMA (or limit short above it) at the historical average pullback overshoot, capturing noisy intraday dips below value without chasing breakouts.
- **Exact rule:**
  1. **Regime gate:** Weekly trend is up (Screen 1) and daily oscillator dips (Screen 2, e.g., 2-day Force Index $< 0$, p.160).
  2. **Look-back window:** Past **4 to 6 weeks** (`20` to `30` trading days on daily charts, p.159).
  3. **Measure penetrations (long):** Identify every bar $i$ in the look-back window whose $\text{Low}_i < \text{EMA}_i$, and compute depth $d_i = \text{EMA}_i - \text{Low}_i > 0$. Compute $\text{AvgPen} = \frac{1}{m}\sum_{i=1}^{m} d_i$, where $m$ is the number of penetrating bars (Fig. 39.3 p.160 uses **13-day fast EMA**; note Ch. 54 p.222 writes **slow EMA** — see Open Questions).
  4. **Project tomorrow's EMA (p.160 [PDF 178]):** $\widehat{\text{EMA}}_{t+1} = \text{EMA}_t + (\text{EMA}_t - \text{EMA}_{t-1})$.
  5. **Limit buy order for day $t+1$:** $\text{LimitBuy}_{t+1} = \widehat{\text{EMA}}_{t+1} - \text{AvgPen}$. Recalculate daily until filled or Screen 1 reverses.
  6. **Mirror for downtrend (short, p.160–161):** Use bars with $\text{High}_i > \text{EMA}_i$, $u_i = \text{High}_i - \text{EMA}_i$, $\text{AvgUpPen} = \text{mean}(u_i)$, $\text{LimitShort}_{t+1} = \widehat{\text{EMA}}_{t+1} + \text{AvgUpPen}$.
- **Timeframes:** Daily entry bars gated by weekly trend (p.159–161).
- **Inputs needed:** Daily OHLC (plus weekly trend and daily oscillator for Screens 1–2).
- **Parameters the author leaves open:** Look-back length within 4–6 weeks (20–30 bars); fast EMA (13-day, Fig. 39.3 p.160) vs slow EMA (26-day, Ch. 54 p.222); whether consecutive days of a single dip count as one penetration (Fig. 39.3 labels 4 distinct dip episodes A–D) or every bar below EMA; what to do when $m = 0$ (no penetrations in past 4–6 weeks — not specified).
- **How the author says to confirm it:** Gated by Triple Screen Screen 1 (weekly trend up / not Red) and Screen 2 (daily 2-day Force Index $< 0$ as alert, p.160).
- **What the author says makes it fail / when not to use it:** Misses runaway trends that never pull back below the EMA (Elder accepts this trade-off: "more peaceful than chasing runaway prices", p.160); downtrends move twice as fast as uptrends so short pullbacks are shallower/faster (`p.160 [PDF 178]`).
- **Author's claimed result, if any:** Qualitative only ("buys at a bargain level instead of paying a breakout premium"; author's claim, unverified).
- **How it could be measured on SPY:** On daily adjusted SPY (1994–2019 and 2020–2026), test both 13-EMA and 26-EMA variants with 25-day look-back (both per-bar and per-episode penetration averages): fill next day at $\min(\text{Open}_{t+1}, \text{LimitBuy}_{t+1})$ if $\text{Low}_{t+1} \le \text{LimitBuy}_{t+1}$, compare fill rate, adverse selection, and net return (after costs, one position at a time) against buying the Screen-2 setup close without the limit-entry rule (identical to Connors & Alvarez M13 comparison).
- **Fit to the owner's idea:** **Support hold / pullback entry** (directly quantifies how far a wick normally pierces below an EMA during a holding uptrend).
- **Conflicts:** **Directly echoes Connors & Alvarez M13** (next-day limit buy below prior close improves average return per filled trade, at the cost of missed trades and adverse selection on deep drops). **Partially aligns with Grimes ch. 7** (pullbacks often pierce the 20-EMA slightly before resuming).

---

### Method E05: Symmetrical EMA Channel / Autoenvelope (95% Containment, No-Chase Ban & Channel Tactics)
- **Layer(s):** 2 (levels), 4 (setup), 8 (exit)
- **Source:** Ch. 22, p.79 (PDF 97); Part 8 intro, p.150–151 (PDF 168–169); Ch. 41 "Channel Trading Systems", p.166–171 & Fig. 41.1, 41.3 (PDF 184–189)
- **What it claims to identify or do:** Wraps parallel percentage lines around the slow EMA containing ~95% of the last 100 bars' prices to define overvalued/undervalued extremes, ban chasing, set swing targets, and fade exhaustion breakouts.
- **Exact rule:**
  1. **Backbone:** Slow EMA of the dual-EMA pair (e.g., **26-day EMA** of close, p.167; or 22-day EMA).
  2. **Channel formulas (`p.167 [PDF 185]`):**
     - $\text{Upper}_t = \text{EMA}_t \cdot (1 + c)$
     - $\text{Lower}_t = \text{EMA}_t \cdot (1 - c)$
  3. **Setting coefficient $c$ (and Autoenvelope):** Start around `3%`–`5%` on daily charts (weekly coefficients $\approx 2\times$ daily, p.167) and tune $c$ so the channel contains **approximately 95% of all price data over the past 100 bars** (~5 months daily, p.79, 167; p.226 says 90%–95%). Elder's proprietary **Autoenvelope** computes $c$ automatically (exact Autoenvelope formula is **not printed** in the book; it is sold on elder-disks, p.168 — see Open Questions).
  4. **Hard mechanical censorship rule (`p.150–151 [PDF 168–169]`, `p.168 [PDF 186]`):**
     - **NEVER buy above the upper channel line** ("manic" zone).
     - **NEVER sell short below the lower channel line** ("depressed" zone).
  5. **Four channel trading tactics (`p.170–171 [PDF 188–189]`):**
     - *(a) Rising/falling channel swing (Elder, p.171):* When channel rises, buy in the value zone (between fast and slow EMAs) and take profits at the upper channel line. When channel falls, short in the value zone and cover at the lower channel line.
     - *(b) Flat channel (Appel, p.170):* Buy near the lower channel line, sell near the upper channel line.
     - *(c) Momentum breakout + EMA pullback (Appel, p.170):* In a sharp uptrend, penetration above the upper channel line signals strong momentum — expect a pullback to the EMA (buy the pullback) and sell on the return to the upper channel line (mirror for downside channel breakouts).
     - *(d) Fading exhaustion breakouts (p.170):* Because most channel breakouts fail, short when an upside channel breakout stalls and buy when a downside channel breakout returns inside the channel, targeting the **value zone**.
  6. **Strength/weakness diagnostics (`p.169 [PDF 187]`):** Closing outside the upper channel shows exceptional trend strength; a rally in an uptrend that **fails to reach the upper channel line** is a bearish weakness warning (mirror in downtrends).
- **Timeframes:** Daily (100-bar calibration; weekly ~2× width); also intraday (Fig. 39.4 uses 0.6% 5-min channel; Fig. 53.2 uses 25-min Autoenvelope).
- **Inputs needed:** Daily OHLC (100-bar rolling history for 95% containment).
- **Parameters the author leaves open:** Exact Autoenvelope calculation (rolling 95th percentile of $\max(|H - \text{EMA}|, |L - \text{EMA}|)/\text{EMA}$ vs $2\sigma$ of close-to-EMA deviations — not printed); whether 95% containment counts closes or full High–Low bars; exact definition of "stalls" on a fade or "relatively flat" channel.
- **How the author says to confirm it:** Combine channel wall hits with MACD-Histogram divergences (Stoller rule, `p.170–171`, covered in `E10`) and weekly trend direction (`p.171`).
- **What the author says makes it fail / when not to use it:** The no-chase ban will occasionally miss runaway trends (`p.168 [PDF 186]`). Fading a channel hit when MACD-Histogram just made a new record extreme fails because the extreme is likely to be retested or exceeded (`Fig. 41.3 Areas A and E, p.171 [PDF 189]`).
- **Author's claimed result, if any:** Qualitative only ("channels tend to hold because bears/bulls fight harder with backs against the wall"; author's claim, unverified).
- **How it could be measured on SPY:** Define computable rolling Autoenvelope as $c_t = \text{quantile}_{0.95}\!\left(\max\!\left(\frac{H_i - \text{EMA}_{26,i}}{\text{EMA}_{26,i}}, \frac{\text{EMA}_{26,i} - L_i}{\text{EMA}_{26,i}}\right)_{i=t-99..t}\right)$ (and close-only variant). Test (1) the hard no-chase filter (`Close <= Upper` for longs) on any SPY entry rule, (2) forward 5-day returns after upper-channel touches/rejections vs non-channel levels, and (3) upper-channel profit-taking vs holding for a fixed period (with costs, 1994–2019 & 2020–2026).
- **Fit to the owner's idea:** **Rejection at upper channel / support at lower channel + value-zone targets** (extends the owner's EMA rejection concept to symmetric EMA envelope walls).
- **Conflicts:** **Closely parallels Grimes ch. 7** (`20-EMA ± 2.25 ATR` Keltner bands, where 85–90% of bars stay inside), except Elder uses **percentage** envelopes calibrated to 95% over 100 bars rather than ATR multiples (though Elder also endorses Lovvorn's ATR channels in `E06`). **Agrees with Connors & Alvarez M02/M05/M11** that chasing extended highs loses money.

---

### Method E06: Multiple ATR Channels Around EMA (±1, ±2, ±3 ATR)
- **Layer(s):** 2 (levels), 4 (setup), 5 (trade plan — stops & targets), 8 (exit)
- **Source:** Ch. 24 "The Directional System — Average True Range", p.93–94 & Fig. 24.3 (PDF 111–112); Ch. 41, p.169 & Fig. 41.2 (PDF 187); Ch. 54, p.221, 223 & Fig. 54.2 (PDF 239, 241)
- **What it claims to identify or do:** Uses Kerry Lovvorn's 1-, 2-, and 3-ATR bands around a 21-day EMA to locate normal pullbacks, set noise-free stops, scale out of winners in thirds, and flag ±3-ATR exhaustion reversals.
- **Exact rule:**
  1. Compute **21-day EMA** of close (Fig. 24.3 p.94; Fig. 41.2 p.169) and **13-day ATR** (`p.93 [PDF 111]`: average of True Range $\max(H_t - L_t, |H_t - C_{t-1}|, |L_t - C_{t-1}|)$ over 13 days).
  2. Plot 6 bands: $\text{EMA}_{21} \pm k \cdot \text{ATR}_{13}$ for $k \in \{1, 2, 3\}$.
  3. **Entries (`p.93 [PDF 111]`; `Fig. 41.2 p.169 [PDF 187]`):**
     - Normal uptrend pullbacks bottom near **$-1\text{ ATR}$** below the rising EMA (buy below value).
     - Exhaustion reversal buy: false downside breakout stabs to **$-3\text{ ATR}$** and rejects that low (Fig. 41.2 Area E).
  4. **Stops (`p.93–94 [PDF 111–112]`; `p.221, 223 [PDF 239, 241]`):**
     - Initial stop at least **$1\text{ ATR}$** (safer: **$2\text{ ATR}$**) away from entry or entry-bar extreme (anything closer sits inside normal market noise).
     - **2-ATR close-only trailing stop (`Fig. 54.2, p.223 [PDF 241]`):** Trail stop $2 \times \text{ATR}$ below bar highs; intraday crosses do NOT trigger — market must **close** below the trailing stop to exit.
  5. **Profit targets & exhaustion exits (`p.94 [PDF 112]`; `Fig. 41.2 p.169 [PDF 187]`):**
     - Scale out in thirds: **1/3 at $+1\text{ ATR}$**, **1/3 at $+2\text{ ATR}$**, **1/3 at $+3\text{ ATR}$** (p.94).
     - **Outside $\pm 3\text{ ATR}$ exhaustion rule (`p.94, 169`):** Markets rarely stay outside $\pm 3\text{ ATR}$ for long — expect a pullback. Specifically in Fig. 41.2 (Areas A–B, F–I): after prices stab outside $+3\text{ ATR}$, watch $+2\text{ ATR}$; when prices fail to hold above $+2\text{ ATR}$, take profits on longs.
- **Timeframes:** Daily (primary examples); also applicable to weekly Force Index (`p.94 [PDF 112]`).
- **Inputs needed:** Daily OHLC.
- **Parameters the author leaves open:** Exact ATR smoothing (Wilder vs SMA vs EMA of TR — not specified; TradeStation default is Wilder/SMA); whether ATR targets are anchored to `EMA + k*ATR` (as plotted in Fig. 24.3, 41.2) or `Entry + k*ATR` (text on p.94 says "+1, +2, +3 ATRs" around the EMA); whether the 2-ATR close-only trail ratchets monotonically (`max` of prior trail and `High - 2*ATR`).
- **How the author says to confirm it:** Combine with false breakout / shrinking range & drying volume on pullback (Fig. 24.3 p.94) and Impulse/MACD-H (Fig. 41.2 p.169).
- **What the author says makes it fail / when not to use it:** Stops tighter than $1\text{ ATR}$ fail by getting whacked by random market noise (`p.93 [PDF 111]`).
- **Author's claimed result, if any:** Case studies only (LULU Fig. 24.3, RSOL Fig. 41.2, S&P 500 Spike Bounce Fig. 54.2; author's claim, unverified).
- **How it could be measured on SPY:** On daily adjusted SPY (1994–2019 and 2020–2026): (1) test $-1\text{ ATR}$ touches in rising 21-EMA uptrends vs ordinary uptrend days and non-EMA offsets; (2) test forward 1/5-day mean-reversion after closes or stabs beyond $\pm 3\text{ ATR}$ (and failure to hold $+2\text{ ATR}$); (3) test the 1/3 scaling ladder (`+1/+2/+3 ATR`) and the 2-ATR close-only trailing stop on SPY trend entries vs fixed hold / no stop.
- **Fit to the owner's idea:** **Support hold (`-1 ATR` below rising EMA) & overextension rejection (`+3 ATR` fail back below `+2 ATR`)** — directly operationalizes "how far below the EMA" a normal pullback runs.
- **Conflicts:** **Very close to Grimes ch. 7** (`20-EMA ± 2.25 ATR` Keltner bands and `>= 2× ATR` stop floor), differing only in band grid (`1/2/3 ATR` vs `2.25 ATR`) and ATR look-back (`13` vs `20`). **Conflicts with Connors & Alvarez M09/M31** on ATR trailing stops (and with Tharp's anti-scale-out rule in `BOOKS2_L8_exits.md` on taking 1/3 partials).

---

### Method E07: 21-EMA Standard Deviation Channels (Bollinger Bands — Options Volatility Only)
- **Layer(s):** 1 (volatility regime), 5 (instrument/option selection)
- **Source:** Ch. 41 "Channel Trading Systems — Standard Deviation Channels (Bollinger Bands)", p.167, 172 (PDF 185, 190)
- **What it claims to identify or do:** Measures realized volatility expansion/contraction around a 21-day EMA to time option buying (narrow bands) vs option writing (wide bands).
- **Exact rule:**
  1. Compute $\text{EMA}_{21}$ of closing prices (`p.172 [PDF 190]`).
  2. Compute deviations $d_i = \text{Close}_i - \text{EMA}_{21, i}$ over the 21-day window, then $\text{SD}_{21} = \sqrt{\frac{1}{21}\sum d_i^2}$ (note: Elder uses **21-day EMA**, not Bollinger's standard 20-day SMA, and omits the multiplier $k$, conventionally $k = 2$ — marked **check**).
  3. **Volatility regime rule (`p.172 [PDF 190]`):** Narrow band = sleepy/quiet market, options relatively cheap (major moves erupt from flat bases); wide band = high volatility, options expensive → **be more active writing options**.
  4. **Explicitly rejected use (`p.172 [PDF 190]`):** **Do NOT use Bollinger Bands as profit targets for stock/futures swing trades** ("hard enough without trying to shoot at a moving target"; use fixed-percentage symmetrical EMA channels instead).
- **Timeframes:** Daily (21-day).
- **Inputs needed:** Daily close (plus option IV if comparing to option prices).
- **Parameters the author leaves open:** Band multiplier $k$ (not printed; standard is `2.0` — check); exact quantitative thresholds for "narrow" vs "wide" band (not specified).
- **How the author says to confirm it:** Pair with Triple Screen directional view before writing options (`Ch. 44, p.182 [PDF 200]`).
- **What the author says makes it fail / when not to use it:** Fails as a directional profit target because volatility expansion moves the band away from price; also Elder warns that buying options (even when bands are narrow) is generally a losers' game (`p.172, 178–180`).
- **Author's claimed result, if any:** Qualitative only (author's claim, unverified).
- **How it could be measured on SPY:** Measure SPY 21-EMA band width $w_t = \text{SD}_{21, t} / \text{EMA}_{21, t}$ percentile rank (past 252 days) as a Layer 1 volatility-regime filter for SPY EMA pullback/rejection rules (low-vol vs high-vol half splits, 1994–2019 & 2020–2026).
- **Fit to the owner's idea:** Neither (volatility-regime / option-vehicle selector; explicitly rejects BB as swing target).
- **Conflicts:** **Differs from standard Bollinger (20-SMA)** by centering on 21-EMA. **Agrees with Grimes ch. 7** in preferring fixed/ATR channels over standard-deviation bands for price-action targets.

---

### Method E08: MACD Lines (12-26-9 EMA) Crossover
- **Layer(s):** 1 (trend), 4 (setup), 5 (trade plan)
- **Source:** Ch. 23 "Moving Average Convergence-Divergence", p.80–83 & Fig. 23.1–23.2 (PDF 98–101)
- **What it claims to identify or do:** Captures shifts in the balance of power between shorter-term (12-EMA) and longer-term (26-EMA) consensus via crossovers against a 9-EMA Signal line, with fewer whipsaws than a single MA.
- **Exact rule:**
  1. Compute $\text{EMA}_{12}(\text{Close})$ and $\text{EMA}_{26}(\text{Close})$.
  2. $\text{MACD}_t = \text{EMA}_{12, t} - \text{EMA}_{26, t}$ (fast solid line).
  3. $\text{Signal}_t = \text{EMA}_{9}(\text{MACD})$ (slow dashed line).
  4. **Buy signal (`p.82 [PDF 100]`):** $\text{MACD}_t > \text{Signal}_t$ and $\text{MACD}_{t-1} \le \text{Signal}_{t-1}$ → go long, stop below latest minor low.
  5. **Sell/short signal (`p.82 [PDF 100]`):** $\text{MACD}_t < \text{Signal}_t$ and $\text{MACD}_{t-1} \ge \text{Signal}_{t-1}$ → go short, stop above latest minor high.
  6. **Proxy (`p.83 [PDF 101]`):** If software lacks MACD, a 12-EMA / 26-EMA crossover serves as a quick-and-dirty proxy.
  7. **Pattern confirmation (`p.82, 87–88`):** A shallower second bottom/top on MACD Lines (though not strictly a divergence because MACD Lines have no zero-line rule here — note Elder actually writes "no zero line" on p.87, meaning he does not require MACD Lines to cross zero, though algebraically $\text{MACD}=0$ when $\text{EMA}_{12}=\text{EMA}_{26}$) reinforces MACD-Histogram divergences and signals an especially severe move.
- **Timeframes:** Weekly (Fig. 23.1) and daily (Fig. 23.2).
- **Inputs needed:** Daily (or weekly) OHLC.
- **Parameters the author leaves open:** Elder allows personalizing `(12, 26, 9)` but warns against frequent optimization ("fiddle long enough and you can make it give any signal you'd like", `p.82 [PDF 100]`); minor-low/high stop definition not specified.
- **How the author says to confirm it:** Confirm with dual EMAs rising/falling (Fig. 23.1 p.82) and MACD-Histogram divergences (`p.86–88`).
- **What the author says makes it fail / when not to use it:** Signals are **often delayed** (`Fig. 23.2, p.83 [PDF 101]`), giving back a large part of swings; Elder prefers MACD-Histogram and the Impulse system over raw MACD-Line crossovers.
- **Author's claimed result, if any:** Qualitative only ("fewer trades and whipsaws than a single MA"; author's claim, unverified).
- **How it could be measured on SPY:** Run standard `(12, 26, 9)` daily and weekly crossovers on SPY (1994–2019 & 2020–2026) as a Layer 1 trend-regime baseline (long when $\text{MACD} > \text{Signal}$ vs SPY buy-and-hold, with costs), and check whether MACD-Line state improves E02/E03 EMA pullback entries.
- **Fit to the owner's idea:** Neither (trend-following EMA spread, not a price-to-EMA touch/rejection rule).
- **Conflicts:** **Differs from Grimes ch. 7 / app. B**, who uses a much faster **`3/10/16` SMA-based MACD** (for impulse/pullback and "The Anti") rather than Elder's `12/26/9` EMA MACD.

---

### Method E09: MACD-Histogram Slope, 3-Month Extreme Continuation & Indicator Seasons
- **Layer(s):** 1 (trend), 3 (momentum), 4 (setup), 8 (exit)
- **Source:** Ch. 19, p.64 (PDF 82); Ch. 23, p.83–85 (PDF 101–103); Ch. 32 "Time — Indicator Seasons", p.122–124 & Fig. 32.1 (PDF 140–142)
- **What it claims to identify or do:** Measures acceleration/deceleration of EMA momentum via the 1-bar change in MACD-Histogram, classifies four cyclical "seasons" by slope × sign, and uses 3-month histogram extremes to predict retests of price highs/lows.
- **Exact rule:**
  1. $\text{MACDH}_t = \text{MACD}_t - \text{Signal}_t$ (standard `12-26-9` EMAs, `p.83 [PDF 101]`).
  2. **Slope (`p.84 [PDF 102]`):** Strictly the 2-bar difference: rising if $\text{MACDH}_t > \text{MACDH}_{t-1}$; falling if $\text{MACDH}_t < \text{MACDH}_{t-1}$. Slope direction is **more important than sign** (above/below zero, p.84).
  3. **Weekly-bar daily update convention (`p.85 [PDF 103]`):** Weekly MACD-H is evaluated every day on the developing Monday-to-current-day bar (discounted heavily on Monday, trusted increasingly through Thursday–Friday).
  4. **3-Month Extreme Continuation (`p.85 [PDF 103]`, `Ch. 19 p.64 [PDF 82]`):**
     - If daily $\text{MACDH}_t$ hits a **new 3-month high** (suggestion, not from the book: $\text{MACDH}_t = \max(\text{MACDH}_{t-62..t})$), bulls are very strong → expect the latest price peak to be **retested or exceeded** (do not fade).
     - Mirror: new 3-month low in $\text{MACDH}_t$ → expect latest price low to be retested or exceeded.
  5. **Indicator Seasons (`Ch. 32, p.123–124 [PDF 141–142]`):**
     - **Spring:** $\text{MACDH}_t < 0$ AND $\text{MACDH}_t > \text{MACDH}_{t-1}$ → **best long entry** (highest reward/risk).
     - **Summer:** $\text{MACDH}_t > 0$ AND $\text{MACDH}_t > \text{MACDH}_{t-1}$ → start taking long profits (lower reward, wider stops).
     - **Autumn:** $\text{MACDH}_t > 0$ AND $\text{MACDH}_t < \text{MACDH}_{t-1}$ → **best short entry**.
     - **Winter:** $\text{MACDH}_t < 0$ AND $\text{MACDH}_t < \text{MACDH}_{t-1}$ → start covering shorts.
- **Timeframes:** Weekly (primary for slope turns, Triple Screen Screen 1) and daily (3-month extreme continuation, Indicator Seasons, Impulse).
- **Inputs needed:** Daily (and weekly) closing prices.
- **Parameters the author leaves open:** Exact trading-day count for "past three months" (`~63` bars, suggestion not from book); exact weight/discount given to Monday–Wednesday developing weekly bars (qualitative only, p.85).
- **How the author says to confirm it:** Do not trade every daily MACD-H uptick/downtick standalone (`p.85 [PDF 103]` — too frequent/impractical); combine with EMA slope in the Impulse System (`E11`) or weekly Triple Screen (`E12`).
- **What the author says makes it fail / when not to use it:** Trading daily MACD-H slope flips mechanically generates excessive whipsaws (`p.85`); Indicator Seasons can suffer "spring frosts" or "Indian summers" (brief whipsaw ticks across zero, `p.123–124`).
- **Author's claimed result, if any:** Qualitative only ("best buy signals occur in Spring, best sells in Autumn"; author's claim, unverified).
- **How it could be measured on SPY:** (1) Bucket SPY daily bars (1994–2019 & 2020–2026) into the 4 Indicator Seasons (Spring/Summer/Autumn/Winter) and compare 5-day forward returns vs unconditional SPY; (2) test the 3-month MACD-H new-high rule: probability that SPY exceeds the signal-bar high within 5/10/20 trading days vs ordinary days; (3) test Spring/Autumn as a filter on E02/E03 EMA touches.
- **Fit to the owner's idea:** Neither standalone; serves as a **momentum confirmation/veto** for EMA pullbacks (e.g., Spring uptick while price touches EMA support; 3-month MACD-H high vetoes fading a rally).
- **Conflicts:** **Complements Grimes ch. 7**, who also uses new momentum highs (on 3/10/16 MACD) to qualify pullbacks ("Impulse-Qualified Pullback", `4B.12`). **Partially aligns with Connors & Alvarez** on buying early turning weakness (Spring) rather than extended strength (Summer).

---

### Method E10: MACD-Histogram Zero-Crossover Divergence (With Channel/False-Breakout Confluence & Hound of the Baskervilles)
- **Layer(s):** 3 (momentum), 4 (setup), 5 (trade plan — entry & stop-and-reverse)
- **Source:** Ch. 23, p.86–89 & Fig. 23.3–23.4 (PDF 104–107); Ch. 41, p.170–171 & Fig. 41.3 (PDF 188–189); Ch. 55, p.229 & Fig. 55.3 (PDF 247); Ch. 56, p.231 (PDF 249)
- **What it claims to identify or do:** Identifies major trend exhaustion reversals when price makes a new extreme but MACD-Histogram makes a much shallower extreme after strictly crossing its zero line in between — Elder's #1 personal strategy (`01 FB+BD`).
- **Exact rule:**
  1. **Bullish divergence (3 mandatory stages A → B → C, `p.86–87 [PDF 104–105]`):**
     - **A:** Price and `12-26-9` MACD-H fall to a new low.
     - **B ("breaking the back of the bear"):** Price rallies (commonly reaching the dual-EMA value zone, Fig. 23.3 p.86) and **MACD-H MUST cross strictly above 0**. *No zero crossover = no valid divergence* (`p.87 [PDF 105]`).
     - **C:** Price drops to a lower low ($\text{Low}_C < \text{Low}_A$), while MACD-H traces a shallower negative trough ($0 > \text{MACDH}_C > \text{MACDH}_A$).
     - **Trigger (`p.87 [PDF 105]`):** Buy on the **first uptick of MACD-H from bottom C** ($\text{MACDH}_t > \text{MACDH}_{t-1}$) while still below zero — do NOT wait for a second zero crossover.
  2. **Bearish divergence (mirror X → Y → Z, `p.87–88 [PDF 105–106]`):**
     - **X:** New price high + MACD-H peak.
     - **Y ("breaking the back of the bull"):** Pullback (commonly punching below the value zone, Fig. 23.4 p.88) where **MACD-H MUST drop strictly below 0**.
     - **Z:** Higher price high ($\text{High}_Z > \text{High}_X$) + lower positive MACD-H peak ($0 < \text{MACDH}_Z < \text{MACDH}_X$).
     - **Trigger (`p.87 [PDF 105]`):** Short on the **first downtick of MACD-H from peak Z** while still above zero.
  3. **Quantitative quality filters (Kerry Lovvorn, `p.88–89 [PDF 106–107]`):**
     - **Bar spacing:** Distance between peaks/bottoms A and C (or X and Z) is **`20` to `40` bars** (closer to `20` is better).
     - **Depth/height ratio:** Second MACD-H extreme is **$\le 50\%$** of the first ($|\text{MACDH}_C| \le 0.5 \cdot |\text{MACDH}_A|$).
  4. **Special variants:**
     - **Triple divergence (`p.89 [PDF 107]`):** Regular divergence aborts; 3rd price extreme has MACD-H shallower than 1st (not necessarily shallower than 2nd).
     - **Missing right shoulder (`p.88 [PDF 106]`):** Second peak fails even to cross back above zero (or second bottom stays above zero) — rare, advanced only.
     - **Stoller channel-wall confluence (`Ch. 41, p.170–171 [PDF 188–189]`):** Divergence occurring as price touches the upper/lower EMA channel line is the highest-grade signal.
     - **`01 FB+BD` confluence (`Ch. 55, p.229 [PDF 247]`):** Divergence paired with a false breakout across horizontal S/R + weekly Impulse no longer opposing (not Red for longs / not Green for shorts).
     - **Hound of the Baskervilles (`p.89 [PDF 107]`):** Elder's sole exception for **stop-and-reverse** — if a valid divergence aborts and price continues aggressively beyond the extreme, reverse into the powerful continuing trend.
- **Timeframes:** Weekly (major turns, Fig. 23.3–23.4) and daily (swing trades, Fig. 41.3, 55.3); more frequent intraday.
- **Inputs needed:** Daily (and weekly) OHLC.
- **Parameters the author leaves open:** Exact algorithmic pivot definition for identifying troughs A/C and peaks X/Z (Elder calls divergence an "analog pattern" hard to scan digitally, `Ch. 56, p.231 [PDF 249]`); exact stop-and-reverse trigger level for Hound of the Baskervilles (not specified).
- **How the author says to confirm it:** Weekly Impulse must not forbid the trade (`Ch. 55, p.229`); reinforced when MACD Lines also trace a shallower second extreme (`p.87–88`), or when paired with a false breakout (`E17`) or channel wall (`E05`).
- **What the author says makes it fail / when not to use it:** Without an intervening zero-line cross, lower indicator peaks simply reflect normal trend aging and are NOT divergences (`p.87 [PDF 105]`). Divergences too far apart ($> 40$ bars) or barely visible ("if you need a ruler, assume none", `p.87`) fail; regular divergences can abort into a triple divergence or a Hound of the Baskervilles runaway trend (`p.89`).
- **Author's claimed result, if any:** Qualitative only ("among the most powerful signals in technical analysis"; SLB diary case study `+$11,950` in 5 days, Fig. 55.3 p.229; author's claim, unverified).
- **How it could be measured on SPY:** Code deterministic swing pivots (minimum 5-bar local extreme + strict zero-line cross in between + `20–40` bar separation + second MACD-H extreme $\le 50\%$ of first) on daily SPY (1994–2019 & 2020–2026); measure 5/10-day forward returns after the first uptick/downtick vs ordinary days and test `01 FB+BD` (adding false-breakout + channel wall + Impulse filter) with costs and stops.
- **Fit to the owner's idea:** **Rejection / reversal confirmation** (especially when bearish divergence coincides with a rally failing at the upper channel or value zone, or bullish divergence coincides with a false breakdown).
- **Conflicts:** **Stronger/stricter than Grimes ch. 7** (Grimes treats momentum divergence as a secondary warning rather than a standalone reversal trigger). **Contrasts with Connors & Alvarez**, who rely on fast 2-day RSI / 7-day lows rather than 20–40 bar multi-swing divergences.

---

### Method E11: The Impulse System (Fast EMA Slope + MACD-Histogram Slope Censorship)
- **Layer(s):** 1 (trend), 3 (momentum), 4 (setup censorship filter), 8 (exit)
- **Source:** Ch. 39, p.157 (PDF 175); Ch. 40 "The Impulse System", p.162–166 & Fig. 40.1–40.2 (PDF 180–184)
- **What it claims to identify or do:** Combines inertia (fast EMA slope) and power (MACD-Histogram slope) into a three-color **censorship filter** across weekly and daily charts that prohibits trading against active momentum and flags early momentum loss for exits.
- **Exact rule:**
  1. **Inputs (`p.162–163 [PDF 180–181]`, `Fig. 40.2 p.165 [PDF 183]`):** Fast EMA of close (`13-bar EMA` in Fig. 40.2, 54.1, 55.1, 55.3) and `12-26-9` MACD-Histogram.
  2. **Bar color state (computed on each timeframe — weekly and daily):**
     - **Green (bullish):** $\text{EMA}_{13, t} > \text{EMA}_{13, t-1}$ **AND** $\text{MACDH}_t > \text{MACDH}_{t-1}$ → **Shorting PROHIBITED**; buying or flat allowed.
     - **Red (bearish):** $\text{EMA}_{13, t} < \text{EMA}_{13, t-1}$ **AND** $\text{MACDH}_t < \text{MACDH}_{t-1}$ → **Buying PROHIBITED**; shorting or flat allowed.
     - **Blue (neutral):** Slopes disagree (one up, one down, or flat tie) → **Nothing prohibited** (long, short, or flat allowed).
  3. **Two-timeframe censorship rule (`p.163–164 [PDF 181–182]`):**
     - **No buying** if *either* the weekly bar OR the daily bar is **Red**.
     - **No shorting** if *either* the weekly bar OR the daily bar is **Green**.
  4. **Entry patterns (`p.164–165 [PDF 182–183]`):**
     - *Short-term momentum entry:* Buy as soon as **both** weekly and daily turn Green (short when both turn Red).
     - *Reversal / pullback entry ("loss of color", Elder's preferred use, p.164–165 & Fig. 40.2):* When looking to buy a bottom/pullback, wait for Red to disappear (turn Blue or Green) on **both** daily and weekly charts — the best buy points occur immediately after Red disappears. Mirror for shorts: wait until Green disappears from both timeframes.
  5. **Exit rules (`p.165–166 [PDF 183–184]`):**
     - *Short-term momentum exit:* Exit immediately when **either** timeframe loses its color (Green fades to Blue for longs; Red fades to Blue for shorts) — "enter cautiously, exit fast".
     - *Swing-trade exit:* May hold through Blue, but **MUST exit immediately** if either timeframe flips to the opposing color (**Red** while long; **Green** while short). Also consider taking profits when Blue appears after a run of Green bars far above value (Fig. 40.2 p.165).
- **Timeframes:** Weekly + Daily (5:1 pair); also intraday 25m/5m (Fig. 53.2) or monthly (Fig. 33.2).
- **Inputs needed:** Daily closing prices (weekly bars built from daily data, updated Monday–Friday per Ch. 23 p.85).
- **Parameters the author leaves open:** Exact handling of exact equality (`EMA_t == EMA_{t-1}` or `MACDH_t == MACDH_{t-1}` — treat as Blue, suggestion not from book); whether weekly Impulse is judged on Friday's completed weekly close or the live Mon–Fri developing weekly bar (Elder checks weekly daily, discounting Monday, p.85); Elder allows testing other EMA/MACD lengths (`p.166 [PDF 184]`).
- **How the author says to confirm it:** The Impulse system is a **censor**, not a standalone entry system — pair it with a setup (`E03` pullback to value, `E10` divergence, `E17` false breakout).
- **What the author says makes it fail / when not to use it:** **Automatic buy-Green / short-Red trading FAILED in Elder's own backtesting (`p.163 [PDF 181]`)** because trading ranges whipsawed the system back and forth between Green and Red.
- **Author's claimed result, if any:** Qualitative only ("keeps me out of trouble"; automatic trading failed backtesting; author's claim, unverified).
- **How it could be measured on SPY:** Fully computable from daily SPY closes (1994–2019 & 2020–2026):
  1. Test as a **censorship overlay** on E02/E03 EMA support-hold & rejection signals (ban longs when weekly OR daily = Red; ban shorts when weekly OR daily = Green) vs unfiltered signals.
  2. Test the **loss-of-Red** signal (first non-Red day after Red while price is in/below value) vs ordinary days and non-EMA touches.
  3. Test both **Impulse exits** (momentum: exit on first Blue; swing: exit on first opposing Red/Green) against fixed 5-day hold and no-rule baseline with costs.
  4. Verify Elder's own negative claim by testing automatic buy-Green / sell-Red as a negative control.
- **Fit to the owner's idea:** **Strong complement to both support hold & rejection** — directly tests whether banning buys during Red Impulse (and waiting for Red→Blue) filters out falling knives when SPY touches an EMA.
- **Conflicts:** **Directly conflicts with Connors & Alvarez M04/M12/M15** (who buy directly into sharp down-days when daily EMA13 and MACD-H are almost always **Red**!). Testing Impulse censorship vs buying into Red on SPY directly resolves this classic Elder-vs-Connors contradiction. **Partially aligns with Grimes ch. 7**, who also avoids catching falling knives without momentum stabilization.

---

### Method E12: Triple Screen Trading System (Weekly Tide, Daily Oscillator Wave, Screen-3 Trigger)
- **Layer(s):** 1 (Screen 1 trend), 3 (Screen 2 oscillator), 4 (Screen 2 setup), 5 (Screen 3 trigger & daily stop), 8 (weekly profit target)
- **Source:** Ch. 32, p.125–126 (PDF 143–144); Ch. 39 "Triple Screen Trading System", p.154–162 & Fig. 39.1–39.4 (PDF 172–180)
- **What it claims to identify or do:** Resolves conflicting indicators and conflicting timeframes by using a 5× longer chart for trend direction (Screen 1), the trading chart's oscillator for counter-trend pullbacks (Screen 2), and an execution trigger (Screen 3) to enter in the tide's direction.
- **Exact rule:**
  1. **Timeframe Factor of Five (`p.155–156 [PDF 173–174]`):** Pick intermediate timeframe = **Daily**; long-term = **Weekly** (5× daily); optional short-term entry = **Hourly** or **25m/5m** (or `39m/8m` for US equity RTH `390 min`, `p.162 [PDF 180]`). Always analyze Screen 1 first.
  2. **Screen 1 — Market Tide (Layer 1, `p.156–158 [PDF 174–176]`):** Apply a trend filter to the **weekly** chart. Elder gives three historical versions in chronological preference:
     - *Current (2014) default:* **Weekly Impulse (`E11`)** — not Red permits longs; not Green permits shorts; Blue permits either.
     - *Intermediate version:* **Weekly EMA slope** (`26-week` or `13-week` EMA rising = long only; falling = short only).
     - *Original (1986) version:* **Weekly MACD-Histogram slope** (rising = long only; falling = short only).
  3. **Screen 2 — Market Wave (Layers 3 & 4, `p.158–159 [PDF 176–177]`):** On the **daily** chart, wait for an oscillator to move **against** the weekly tide:
     - *Preferred (Force Index):* Weekly up → **2-day EMA of Force Index $< 0$**, **provided** it does NOT hit a new multi-week low (`p.158 [PDF 176]`). Weekly down → 2-day EMA of Force Index $> 0$, provided it does NOT hit a new multi-week high.
     - *Alternatives:* Daily Slow Stochastic `< 30` (or `< 20`, Ch. 26 p.96, 98) in weekly uptrend / `> 70` (or `> 80`) in weekly downtrend; or daily RSI below/above its 5%-tail reference lines (`Ch. 27, p.100, 102`); Elder also mentions Elder-ray by name (`p.158`, omitted from this edition).
  4. **Screen 3 — Entry Trigger (Layer 5, `p.158–161 [PDF 176–179]`):** Three options:
     - *(a) Preferred EOD method:* **Average EMA Penetration limit order (`E04`)** below fast EMA (long) or above fast EMA (short).
     - *(b) Original trailing stop-entry method (`p.160–161 [PDF 178–179]`):* Long: place buy-stop **1 tick above prior day's high** (`High_t + $0.01`); if unfilled and price falls further, lower buy-stop each day to `1 tick` above the latest bar's high until filled or Screen 1 reverses. Short: sell-stop **1 tick below prior day's low**, raised daily if rally continues.
     - *(c) Intraday timing (`p.159, 161`):* Drop to 25m/5m charts to time entry, then return to daily charts.
  5. **Stops & Targets (Layers 5 & 8, `p.162 [PDF 180]`):**
     - **Target:** Set on the **weekly** chart (e.g., weekly value zone or weekly channel line).
     - **Stop:** Set fairly tightly on the **daily** chart (e.g., below entry day or prior day's low for original breakout entry, `Ch. 26, p.98 [PDF 116]`; or SafeZone/Nic/ATR stop per Ch. 54). "Get on with the tide — or get out."
- **Timeframes:** Weekly (Screen 1 + target) + Daily (Screen 2 + Screen 3 + stop); optional 25m/5m intraday for Screen 3.
- **Inputs needed:** Daily OHLCV (weekly bars computable directly from daily SPY data; intraday Screen 3(c) would require intraday bars, while Screen 3(a) and 3(b) need daily OHLCV only).
- **Parameters the author leaves open:** Choice of Screen 1 indicator (Impulse vs 26-EMA vs MACD-H), Screen 2 oscillator (2d Force Index vs Stochastic vs RSI), exact "multi-week" window for Force Index extreme veto (suggestion, not from book: 20 trading days / 4 weeks), and choice of Screen 3 trigger (3a limit vs 3b trailing buy-stop).
- **How the author says to confirm it:** All three screens must align; if weekly and daily conflict (and weekly forbids), stand aside (`p.158 [PDF 176]`).
- **What the author says makes it fail / when not to use it:** Original Screen 3(b) trailing breakout stop creates **wide stops after wide-range days** and **noise stop-outs after narrow days** (`p.159 [PDF 177]`, which is why Elder mostly switched to `E04` or intraday entry). Watching intraday charts *after* entering a swing trade shakes traders out prematurely (`p.162 [PDF 180]`).
- **Author's claimed result, if any:** Qualitative only ("used since 1985, stood the test of time"; author's claim, unverified).
- **How it could be measured on SPY:** Fully computable on daily adjusted SPY OHLCV (1994–2019 & 2020–2026) with weekly bars constructed from daily data (strictly using prior completed Friday weekly bar to avoid intra-week look-ahead, plus Mon–Fri developing weekly variant as sensitivity). Test ablations: Screen 1 alone, Screen 1+2 (buy close), Screen 1+2+3a (`E04` limit), Screen 1+2+3b (trailing buy-stop `High + 0.01`), each with daily stop + weekly target vs same trades without Screen 1 or Screen 3.
- **Fit to the owner's idea:** **Support hold / pullback in uptrend & rejection rally in downtrend** — frames the owner's EMA bounce/rejection inside a weekly-trend + daily-oscillator hierarchy.
- **Conflicts:** **Screen 3(b) trailing buy-stop conflicts with Connors & Alvarez M11** (who found buying next-day upside strength after a pullback/breakout hurt vs buying weakness/limit drops, M13 — which aligns instead with Elder's newer **Screen 3(a) `E04` limit entry**!). **Agrees with Grimes ch. 7** on higher-timeframe trend + lower-timeframe pullback alignment.

---

### Method E13: Force Index — 2-Day EMA Pullback Trigger, Exit & 5× Down-Spike Recoil
- **Layer(s):** 3 (momentum/volume), 4 (setup), 5 (trigger), 8 (exit)
- **Source:** Ch. 30 "Force Index", p.112–116 & Fig. 30.1 (PDF 130–134); Ch. 39, p.158–159 (PDF 176–177)
- **What it claims to identify or do:** Combines price change direction, magnitude, and volume smoothed by a 2-day EMA to pinpoint counter-trend pullback entries, short-term exits, and panic down-spike recoils.
- **Exact rule:**
  1. Raw Force Index: $\text{FI}_{\text{raw}, t} = \text{Volume}_t \cdot (\text{Close}_t - \text{Close}_{t-1})$ (`p.112 [PDF 130]`).
  2. Smooth with 2-day EMA ($K = 2 / (2 + 1) = 2/3$): $\text{FI}_{2, t} = \text{EMA}_2(\text{FI}_{\text{raw}})$ (`p.113 [PDF 131]`).
  3. **Pullback entry in uptrend (`p.114–115 [PDF 132–133]`):** When trend is up (e.g., weekly EMA rising, Fig. 30.1) and $\text{FI}_{2, t} < 0$ (and per Ch. 39 p.158 not a new multi-week low), place a buy-stop above day $t$'s high; lower daily if price keeps falling; once triggered, stop below latest minor low. Mirror in downtrend: $\text{FI}_{2, t} > 0$ → sell-stop below bar low, stop above minor high, move to breakeven ASAP.
  4. **Continuation extreme (`p.115 [PDF 133]`):** $\text{FI}_2$ at a 1-month low (~21 bars) predicts lower prices ahead; 1-month high predicts higher prices ahead.
  5. **5× Down-Spike Recoil (`p.115–116 [PDF 133–134]`):** When $\text{FI}_2$ spikes down to **$\ge 5\times$ its usual depth** and then recoils (ticks up), expect prices to rally over the coming days.
  6. **Exit rules (`p.115 [PDF 133]`):**
     - *Short-term trader:* Exit long when $\text{FI}_2$ turns positive (`> 0`); cover short when $\text{FI}_2$ turns negative (`< 0`).
     - *Longer-term trader:* Hold until the **13-day price EMA slope reverses** or a divergence appears between $\text{FI}_2$ and price.
  7. **Divergences (`p.115 [PDF 133]`):** Price new low + higher $\text{FI}_2$ trough = buy; price new high + lower $\text{FI}_2$ peak = sell.
- **Timeframes:** Daily (primary), weekly, or intraday (wherever real volume exists).
- **Inputs needed:** Daily OHLCV.
- **Parameters the author leaves open:** Exact definition of "usual depth" for the 5× down-spike rule (suggestion, not from book: 60-day median or mean of $|\text{FI}_2|$ over negative days); exact "1-month" window (`21` bars, suggestion not from book); whether volume-scaled Force Index needs normalization by price level across multi-decade SPY tests (raw `Volume * dClose` grows mechanically as SPY rises from `$45` in 1994 to `$600` in 2026 — scaling or rolling-window comparison is essential!).
- **How the author says to confirm it:** Must be traded **in the direction of the higher-timeframe trend** (weekly EMA rising/falling, Fig. 30.1 p.114; Triple Screen Screen 1, p.158).
- **What the author says makes it fail / when not to use it:** **Explicit asymmetry (`p.115–116 [PDF 133–134]`):** the 5× spike-recoil rule **does NOT work for up-spikes** ("greed persists, fear exhausts quickly"). Also avoid buying a $\text{FI}_2 < 0$ dip if it hits a new multi-week low (`p.158 [PDF 176]`).
- **Author's claimed result, if any:** Qualitative only (author's claim, unverified).
- **How it could be measured on SPY:** On daily adjusted SPY OHLCV (1994–2019 & 2020–2026): (1) test `FI_2 < 0` pullback entries in rising weekly/daily EMA uptrends with both short-term (`FI_2 > 0`) and `EMA_13`-slope exits; (2) test the `5×` down-spike recoil rule (`FI_2 < -5 * rolling_60d_mean(|FI_2|)` followed by uptick) for 5-day forward SPY return vs ordinary down days and verify Elder's asymmetry on `+5×` up-spikes.
- **Fit to the owner's idea:** **Support-hold / pullback confirmation & exit** (pairs volume-weighted selling exhaustion with an EMA pullback; also supplies an explicit EMA-13 slope exit).
- **Conflicts:** **Short-term exit (`FI_2 > 0`) resembles Connors & Alvarez M27 ("first up close exit")**, which Connors & Alvarez praised; **however, Elder's trailing buy-stop entry conflicts with Connors & Alvarez M11/M13** (preferring close or lower limit entries).

---

### Method E14: Force Index — 13-Day EMA Trend Control, Divergences & Weekly Envelope
- **Layer(s):** 1 (trend), 3 (momentum/volume), 4 (setup)
- **Source:** Ch. 30 "Force Index — Intermediate-Term Force Index", p.113, 116–117 & Fig. 30.2 (PDF 131, 134–135); Ch. 24, p.94 (PDF 112); Ch. 57, p.236 (PDF 254)
- **What it claims to identify or do:** Tracks intermediate bull/bear volume-price dominance via a 13-day EMA of Force Index, flags trend reversals via zero-line-crossover divergences, and detects weekly extremes via an envelope on weekly Force Index.
- **Exact rule:**
  1. $\text{FI}_{13, t} = \text{EMA}_{13}(\text{Volume}_t \cdot (\text{Close}_t - \text{Close}_{t-1}))$ (`p.113, 116 [PDF 131, 134]`).
  2. **Trend control (`p.113, 116–117`):** $\text{FI}_{13} > 0$ = bulls in control (long side); $\text{FI}_{13} < 0$ = bears in control (short side). Zero-line cross above 0 = buying volume entering; cross below 0 = "back of the bull broken".
  3. **Strict zero-crossover divergence (`p.117 [PDF 135]`):** Same 3-stage requirement as MACD-H (`E10`): to be legitimate, $\text{FI}_{13}$ **must** cross zero between the two peaks/troughs. No zero crossover = no legitimate divergence.
  4. **Weekly Force Index Envelope (`p.94 [PDF 112]`, `p.117 [PDF 135]`):** Add ATR channels or an envelope to **weekly** $\text{FI}_{13}$ (or weekly Force Index) to detect extreme deviations preceding reversals.
- **Timeframes:** Daily (trend control & divergences; Elder logs daily `13 FI` sign in his S&P 500 morning homework, `Ch. 57, p.235–236 [PDF 253–254]`); Weekly ONLY for the Force Index envelope (`p.117`).
- **Inputs needed:** Daily OHLCV (weekly aggregated from daily).
- **Parameters the author leaves open:** Exact envelope/ATR width on weekly Force Index (not specified; Ch. 24 p.94 uses ±1/2/3 ATR on weekly Force Index).
- **How the author says to confirm it:** Pair with 26-day EMA (Fig. 30.2 p.116) and price accumulation/support structure.
- **What the author says makes it fail / when not to use it:** **Explicit failure warning (`p.117 [PDF 135]`):** Envelopes on Force Index **do NOT work on daily or intraday charts** — weekly charts only. Divergences without a zero-line cross are invalid (`p.117`).
- **Author's claimed result, if any:** Qualitative only (author's claim, unverified).
- **How it could be measured on SPY:** Test `FI_13 > 0` vs `FI_13 < 0` as a Layer 1/3 regime filter on SPY daily EMA pullbacks/rejections (1994–2019 & 2020–2026); test weekly `FI_13` envelope extremes (`±2/3 ATR`) for multi-week reversal returns (and confirm Elder's warning that daily Force Index envelopes fail).
- **Fit to the owner's idea:** Neither directly; Layer 3 volume-trend confirmation filter for EMA support/rejection days.
- **Conflicts:** **Grimes ch. 7 / Bulkowski 3rd ed.** are skeptical of standalone volume-indicator edge on equity indices; testing whether adding `FI_13` beats price-only EMA/MACD on SPY settles whether volume helps.

---

### Method E15: 5-Day EMA of Volume (Trend Affirmation & Pullback Volume Dry-Up)
- **Layer(s):** 3 (volume), 4 (setup confirmation)
- **Source:** Ch. 22, p.78 (PDF 96); Ch. 28, p.107 (PDF 125); Ch. 29, p.107 (PDF 125)
- **What it claims to identify or do:** Uses a 5-day EMA of volume (and ±25% vs 2-week average) to confirm breakouts/trends on expanding volume and spot exhausted counter-trend pullbacks on shrinking volume.
- **Exact rule:**
  1. Compute $\text{EMA}_5(\text{Volume})$ (`Ch. 22 p.78 [PDF 96]`, `Ch. 29 p.107 [PDF 125]`; also `Ch. 24 Fig. 24.3 p.94` plots an 8-day EMA of volume).
  2. **High/low volume rule of thumb (`Ch. 28, p.107 [PDF 125]`):** High volume $\ge 1.25 \times \text{SMA}_{10}(\text{Volume})$ (past 2 weeks); low volume $\le 0.75 \times \text{SMA}_{10}(\text{Volume})$.
  3. **Trend confirmation (`p.78, 107`):** Rising $\text{EMA}_5(\text{Volume})$ / volume above its 5-day EMA affirms the current price trend; volume below its 5-day EMA shows waning interest in the minor trend and likely reversal.
  4. **Pullback dry-up entry cue (`Ch. 28 Rule 4, p.107 [PDF 125]`):** During a pullback against an uptrend, volume initially spikes on profit-taking, then **shrinks** as the dip continues → selling pressure is spent → buying opportunity. Mirror for rallies in a downtrend: volume shrinks after weak bears are flushed → shorting signal.
  5. **Climax retest (`Ch. 28 Rule 2, p.107`):** Very high-volume climax bottom is almost always retested on low volume (buying opportunity).
- **Timeframes:** Daily (primary).
- **Inputs needed:** Daily OHLCV.
- **Parameters the author leaves open:** Exact definition of "2-week average" (`10` trading days implied); `5-day` vs `8-day` volume EMA.
- **How the author says to confirm it:** Use alongside price EMA pullback (`E02`/`E03`) or S/R breakout (`Ch. 18, p.60 [PDF 78]`: true breakouts have heavy volume, false breakouts light volume).
- **What the author says makes it fail / when not to use it:** **Explicit asymmetry (`Ch. 28 Rule 3, p.107 [PDF 125]`):** Shrinking volume at new lows does **NOT** reliably warn of reversal in downtrends ("prices can fall of their own weight"), unlike shrinking volume at new highs.
- **Author's claimed result, if any:** Qualitative only (author's claim, unverified).
- **How it could be measured on SPY:** Condition E02/E03 EMA pullback touches on `Volume_t < EMA_5(Volume)` (or `<= 0.75 * SMA_10(Volume)`) vs high-volume touches (`>= 1.25 * SMA_10(Volume)`) on SPY 1994–2019 & 2020–2026 to test whether low-volume EMA support holds outperform high-volume ones.
- **Fit to the owner's idea:** **Support-hold & rejection filter** (tests whether a quiet-volume wick touch of an EMA holds better than a heavy-volume breakdown).
- **Conflicts:** **Bulkowski 3rd ed.** (`BOOKS2_L5_trade_plan.md`, 5B.25) found volume filters often degraded or barely helped chart patterns; **Grimes ch. 7** notes equity index volume behaves differently from single stocks.

---

### Method E16: Stocks Above 50-Day MA Breadth Reversal (Weekly 75% / 25%)
- **Layer(s):** 1 (broad market regime), 4 (intermediate timing signal)
- **Source:** Ch. 35 "Stocks above 50-Day MA", p.139–140 & Fig. 35.1 (PDF 157–158); Ch. 58, p.242 (PDF 260)
- **What it claims to identify or do:** Measures broad equity participation above the 50-day MA on a weekly chart to catch intermediate stock-market tops and bottoms when breadth reverses from extreme zones.
- **Exact rule:**
  1. Compute weekly percentage $B_w \in [0\%, 100\%]$ of NYSE + AMEX + NASDAQ stocks trading above their 50-day MA (`p.140 [PDF 158]` — MA type SMA vs EMA not stated; standard market-breadth feeds use 50-day SMA, **check**).
  2. Draw reference lines at **75%** (upper) and **25%** (lower) (`p.140 [PDF 158]`).
  3. **Top / sell signal:** $B_w$ rises to or above `75%`, then **sinks back below `75%`** (reversing away from the extreme — reaching `75%` alone is NOT the signal).
  4. **Bottom / buy signal:** $B_w$ falls to/below (or near) `25%`, then **turns upward** (note: in persistent low-pullback bull trends like late 2013, buy turns can occur above `25%`, Fig. 35.1 p.139).
- **Timeframes:** Weekly (reviewed on weekends; Elder explicitly says daily checks are unnecessary, `p.140`).
- **Inputs needed:** **External market breadth data** (percentage of US stocks above 50-day MA; cannot be computed from SPY OHLCV alone).
- **Parameters the author leaves open:** Exact universe (NYSE/AMEX/NASDAQ vs S&P 500 `% > 50-day MA`); 50-day SMA vs EMA (not specified — check); exact definition of "turns up" / "near 25%".
- **How the author says to confirm it:** Confirm with weekly NH-NL (`Ch. 34`: weekly NH-NL crossing back above `-4,000` = Spike buy, `p.137–138`), S&P 500 26-week MA, and technical indicators (`p.140`).
- **What the author says makes it fail / when not to use it:** Some reversals mark only temporary pauses in major trends rather than true turns (`p.140 [PDF 158]`); tops are broad while bottoms are sharper; never rely on it alone.
- **Author's claimed result, if any:** Qualitative only (S&P 500 weekly Fig. 35.1; author's claim, unverified).
- **How it could be measured on SPY:** Requires external breadth series (`$MMFI` / S&P 500 % stocks > 50d SMA) aligned to Friday SPY closes (1994–2019 & 2020–2026); test 5/20-day forward SPY returns after weekly `B_w` crosses below `75%` vs turns up from `<= 25%`, and test as a Layer 1 filter on SPY EMA rules.
- **Fit to the owner's idea:** Neither (market-breadth regime indicator; requires data outside SPY).
- **Conflicts:** **Related to Connors & Alvarez M07/M08/M21/M23** (external market-level timing via VIX and TRIN), though Elder rejects TRIN as obsolete (`Ch. 36, p.142 [PDF 160]`) and uses weekly 50d-MA breadth and NH-NL instead.

---

### Method E17: False Breakout Fade & Kangaroo Tail Rejection (At S/R, EMA, or Channel Lines)
- **Layer(s):** 2 (levels), 4 (setup), 5 (trigger & stop), 8 (exit/profit-taking cue)
- **Source:** Ch. 18, p.59–60 & Fig. 18.3 (PDF 77–78); Ch. 19, p.61 & Fig. 19.1 (PDF 79); Ch. 20 "Kangaroo Tails", p.65–67 & Fig. 20.1–20.2 (PDF 83–85); Ch. 41, p.170 (PDF 188); Ch. 55, p.229 & Fig. 55.3 (PDF 247)
- **What it claims to identify or do:** Captures rapid mean-reversion swings after failed bull/bear raids where price pierces a support, resistance, EMA, or channel level and immediately rejects back inside.
- **Exact rule:**
  1. **False Breakout Fade (`Ch. 18 p.59–60`; `Ch. 19 p.61`):**
     - Draw horizontal S/R across the **edges of congestion areas** (where bulk of bars stopped, NOT extreme panic wicks, `p.55 [PDF 73]`).
     - *False downside breakout (buy):* Price dips below support, spends **1–2 days** beyond it (often light volume / indicator divergence), then **closes back inside** the congestion zone → buy on that return close (or on a subsequent pullback to the support line, Fig. 18.3 p.60); stop near the bottom extreme of the false breakout (or Nic's stop, `E19`).
     - *False upside breakout (short):* Price pokes above resistance for 1–2 days and closes back inside congestion → short on return bar; stop near top extreme of false breakout.
     - *EMA turn confirmation (`Fig. 19.1, p.61 [PDF 79]`):* False breakout followed by the 22-day EMA turning in the reversal direction gives a strong trend-reversal signal.
  2. **Kangaroo Tail Rejection (`Ch. 20, p.65–67 [PDF 83–85]`):**
     - **3-bar pattern:** Bar 2 is a single **very tall bar** (**$> 2\times$ to $3\times$ average bar height**, `p.66–67`) protruding from a tight weave of prices, flanked by two normal-height bars (Bar 1 and Bar 3). Both Open and Close of Bar 2 sit near one end (within Bar 1's range, Fig. 20.1 p.66).
     - **Upward tail (sell/short):** Bar 2 spikes to a new high and closes near its open/low; Bar 3 opens near Bar 2's base and refuses to rally → enter short before/at Bar 3 close (`p.66`).
     - **Downward tail (buy):** Bar 2 spikes sharply down and closes near its top/open; Bar 3 trades in a narrow range near Bar 2's top → enter long before/at Bar 3 close (`p.66`).
     - **Stop rule (`p.67 [PDF 85]`):** Place protective stop **halfway through the tail** (at `(High_2 + Low_2) / 2`) — explicitly **NOT** at the tip of the tail (too much risk). If price "starts chewing its tail", get out.
     - **Time limit (`p.67 [PDF 85]`):** Short-term tactic; on daily charts, signals **fizzle out after a few days**. Also use upward tails in an uptrend to take profits and downward tails to add to longs (`p.67`).
- **Timeframes:** All timeframes; longer timeframes more meaningful (`p.65`); daily examples hold only a few days (`p.67`).
- **Inputs needed:** Daily OHLC (plus volume and MACD-H for confirmation).
- **Parameters the author leaves open:** Exact congestion look-back for horizontal S/R; exact bar-height ratio (`> 2×` vs `3×` average `High - Low`, and average look-back window — suggestion, not from book: 20-day mean `High - Low`); exact threshold for "near the base/top" on Bar 2 and Bar 3.
- **How the author says to confirm it:** Light volume on the false breakout (`p.60`), MACD-Histogram divergence (`E10`, `Ch. 55 p.229`), Impulse censorship (`E11`), or occurrence at an EMA / channel overshoot (`Fig. 23.4 p.88`, `Fig. 33.2 p.128`, `Fig. 41.2 p.169`).
- **What the author says makes it fail / when not to use it:** True breakouts (heavy volume + indicators making new extremes + weekly trend agreeing, `p.60`) should NOT be faded; holding a daily kangaroo-tail trade past a few days lets the edge fizzle (`p.67`); placing stops at the tail tip ruins risk/reward (`p.67`).
- **Author's claimed result, if any:** Qualitative only ("one of the best patterns in technical analysis"; "risk/reward so good pros can be wrong half the time and come out ahead", `p.60`; author's claim, unverified).
- **How it could be measured on SPY:** Directly test **EMA-anchored false breakouts and kangaroo tails** on daily SPY (1994–2019 & 2020–2026):
  - *EMA Rejection Kangaroo/False-Breakout:* Bar 2 pierces above a falling EMA (or upper channel) with range $\ge 2 \times \text{SMA}_{20}(H-L)$ and closes back below the EMA (or 1–2 day close above then close back below); test 1/3/5-day forward returns vs (a) ordinary below-EMA days and (b) identical tall rejection candles $1\text{–}4\%$ away from any EMA. Mirror for downward tails piercing below a rising EMA.
  - Test Bar-3 entry with halfway-tail stop vs tip stop over a 3–5 day max hold.
- **Fit to the owner's idea:** **Direct match — rejection & support hold** (formalizes the owner's exact wick-pierce + body-back-inside rejection anatomy and adds Elder's 3-bar confirmation + halfway-tail stop).
- **Conflicts:** **Closely matches Grimes ch. 7 ("Failure Test", 1–3 bar rejection, `4B.11`) and Nison ch. 13 (hammer/shooting-star rejection at MA needing confirmation close)**, except Elder prefers a tighter **mid-tail stop** rather than a tip stop. **Aligns with Connors & Alvarez M02/M03** that fading breakouts beats buying breakouts on SPY.

---

### Method E18: SafeZone Noise-Filtered Stop (22-EMA Trend-Gated)
- **Layer(s):** 5 (trade plan — stop), 6 (risk), 8 (trailing stop management)
- **Source:** Ch. 54 "How to Set Stops — Place Stops outside the Zone of 'Market Noise'", p.220 (PDF 238)
- **What it claims to identify or do:** Measures average counter-trend noise penetration over the prior 10–20 days (conditioned on 22-EMA trend slope) and sets a trailing stop at a multiple (`>= 2×` long, `>= 3×` short) outside normal noise.
- **Exact rule:**
  1. **Trend gate (`p.220 [PDF 238]`):** Use the slope of a **22-day EMA** to classify uptrend vs downtrend.
  2. **Look-back window:** `10` to `20` trading days (`p.220`).
  3. **Downtrend / Short SafeZone (clearly specified on p.220):**
     - Find all bars $i$ in the look-back window with an upside penetration above the **prior bar's high**: $u_i = \text{High}_i - \text{High}_{i-1} > 0$.
     - Compute $\text{AvgUpPen} = \frac{1}{m}\sum u_i$ (divided by the *count of penetrating bars* $m$, NOT total window days).
     - Multiply by coefficient $c_{\text{short}} \ge 3$ (starting with **3**, because shorting near highs needs wider stops) and add to each bar's high: $\text{Stop}_t = \text{High}_t + c_{\text{short}} \cdot \text{AvgUpPen}$.
  4. **Uptrend / Long SafeZone (IMPORTANT TEXTUAL INCONSISTENCY ON p.220 [PDF 238] — marked `check`):**
     - Paragraph 2 defines uptrend noise as protrusion below the **previous day's low** ($d_i = \text{Low}_{i-1} - \text{Low}_i > 0$).
     - Paragraph 3 then writes *"mark all downside penetrations of the **EMA** during the look-back period (10 to 20 days)"*, averages them over $m$, and multiplies by a factor of **$\ge 2$** — and **omits stating what anchor price to subtract it from** (the standard *Come into My Trading Room* SafeZone subtracts $c_{\text{long}} \cdot \text{AvgDownPen}$ of prior-bar lows from $\text{Low}_t$; this 2014 summary text conflated "prior low" with "EMA" and omitted the subtraction anchor).
  5. **Ratchet rule (`p.224 [PDF 242]`):** Stops may **only move in the direction of the trade** (long stop never lowered; short stop never raised).
- **Timeframes:** Daily (10–20 day look-back).
- **Inputs needed:** Daily OHLC.
- **Parameters the author leaves open:** Look-back `10–20` days; multiplier (`>= 2` long, `>= 3` short — Elder says to "fine-tune"); long-side penetration reference (`Low_{t-1}` vs `EMA_22`) and subtraction anchor (`Low_t` vs `EMA_22`) due to the p.220 text discrepancy; what happens if $m = 0$ (no penetrations in window — not specified).
- **How the author says to confirm it:** Pair with the 2% Rule / Iron Triangle (`E22`) so stop distance determines position size.
- **What the author says makes it fail / when not to use it:** Multiplier $< 2$ places the stop inside normal market noise and causes self-defeating whipsaws (`p.220 [PDF 238]`); Elder also warns SafeZone is not a mechanical gadget to replace judgment (`p.220`).
- **Author's claimed result, if any:** Qualitative only (author's claim, unverified).
- **How it could be measured on SPY:** Test **both** interpretations of long SafeZone (`Low_t - 2 * mean(Low_{i-1} - Low_i)` vs `Low_t - 2 * mean(EMA_{22,i} - Low_i)`, 15-day look-back, monotonic ratchet) as a Layer 8 trailing stop on SPY EMA pullback entries (1994–2019 & 2020–2026), comparing net profit beyond SPY's rise, worst trade, and max drawdown against (a) no stop, (b) `2× ATR` close-only stop (`E06`), and (c) close-through-EMA stop.
- **Fit to the owner's idea:** Neither (stop-loss rule; crucially, Elder uses noise multiples rather than closing through an EMA as a stop).
- **Conflicts:** **Directly conflicts with Connors & Alvarez M09/M31**, who reject all stops and trailing stops on equity indices. **Agrees with Grimes ch. 7 (`5B.8`)** on placing stops outside normal market noise (`>= 2× ATR`), though Grimes uses ATR rather than directional low/high penetrations.

---

### Method E19: Nic's Stop, Non-Round Placement, Breakeven "Cuffing", 1/3 Profit Trail & Catastrophic Stop
- **Layer(s):** 5 (trade plan — initial stop), 6 (risk), 8 (exit / trade management)
- **Source:** Ch. 18, p.59 (PDF 77); Ch. 22, p.77 (PDF 95); Ch. 54, p.219–225 & Fig. 54.1 (PDF 237–243)
- **What it claims to identify or do:** Places stops away from crowded extremes and round numbers, locks breakeven and 1/3 of open profits as trades move favorably, forbids ever widening a stop, and enforces a catastrophic hard GTC stop.
- **Exact rule:**
  1. **Nic's Stop (`p.221–222 & Fig. 54.1 [PDF 239–240]`):** For a long after a false downside breakout/bottom cluster, place stop a few cents below the **second-lowest recent bar low** (NOT below the absolute lowest low where crowd stops cluster — if price reaches the 2nd lowest low, Elder argues it will almost certainly sweep the lowest low with worse slippage). Mirror for shorts: a few cents above the **second-highest recent bar high**.
  2. **Avoid round numbers (`p.59, 221 [PDF 77, 239]`):** Never place stops on round dollars/quarters (e.g., use `$77.94` instead of `$78.00`; `$25.22` instead of `$25.25`).
  3. **Breakeven "cuffing" (`p.77 [PDF 95]`, `p.223 [PDF 241]`):** Move stop to breakeven either (a) on the first higher close (Ch. 22 p.77) or (b) once open profit reaches a pre-planned threshold (example on p.223: `30%` of target, e.g., `$300` of a `$1,000` target).
  4. **Open-profit protection trail (`p.223–224 [PDF 241–242]`):** After cuffing at breakeven, trail the stop to protect a pre-set fraction of open profit (example: **`1/3`** of open profit, e.g., `$200` protected at `$600` open profit).
  5. **Strict anti-widening rule (`p.224 [PDF 242]`):** Move stops **only** in the direction of the trade; never widen a stop to give a loser "more room".
  6. **Catastrophic GTC stop (`p.225 [PDF 243]`):** Even pros using soft/mental stops MUST place a hard GTC catastrophic stop at an absolute invalidation level; beginners/intermediates must use hard stops always.
  7. **Overnight gap beyond stop (`p.225 [PDF 243]`):** Beginners/intermediates take the opening loss immediately; disciplined pros may cancel the stop and day-trade out on an intraday bounce, **MUST exit before that day's close**.
- **Timeframes:** Daily (swing trading); intraday for overnight gap triage.
- **Inputs needed:** Daily OHLC (intraday data only for pro gap triage).
- **Parameters the author leaves open:** Look-back window defining "recent lows/highs" for Nic's stop (Fig. 54.1 uses a 4-bar bottom/top cluster A–D); exact offset cents beyond second extreme/round number; exact breakeven trigger % (30% of target is an example, "not set in stone", p.224) and open-profit protection fraction (`1/3` is an example).
- **How the author says to confirm it:** Write initial stop, catastrophic stop, and breakeven trigger price on the Tradebill *before* entering (`Ch. 58, p.241–242 [PDF 259–260]`).
- **What the author says makes it fail / when not to use it:** Trading without stops eventually guarantees a fatal "shark bite" (`p.219`); tighter Nic's stops increase whipsaw frequency while cutting loss per stop-out (`p.221`); Elder himself found in 2-month journal reviews that his stops had been slightly too tight (`Ch. 59, p.246 [PDF 264]`).
- **Author's claimed result, if any:** Qualitative only (KO & ISRG Fig. 54.1; author's claim, unverified).
- **How it could be measured on SPY:** On any SPY daily EMA trade rule (1994–2019 & 2020–2026), run controlled Layer 8 ablations (one position at a time, with costs): (a) Nic's 2nd-lowest low (past 5 bars) vs absolute lowest low; (b) adding breakeven cuffing (at 30% of target or +1 ATR) + 1/3 open-profit trail vs fixed stop only. Compare excess return, worst trade, and max drawdown.
- **Fit to the owner's idea:** Neither (stop placement & trade management overlay for EMA entries).
- **Conflicts:** **Directly conflicts with Connors & Alvarez M09/M31** (stops hurt equity-index mean reversion) and **conflicts with Grimes ch. 7 / Davey (`8B.15`)** on early breakeven stops (which both Grimes and Davey warn cut winners off prematurely on normal pullbacks). **Agrees with Grimes (`8B.8`, `8B.9`)** on never widening a stop and handling overnight gaps past stops decisively.

---

### Method E20: Profit Targets Tied to Value Zone, Channels & S/R ("Enough" + 2:1 Reward/Risk Gate)
- **Layer(s):** 5 (trade plan — target & R:R gate), 8 (exit)
- **Source:** Ch. 38, p.154 & Fig. 38.1 (PDF 172); Ch. 39, p.162 (PDF 180); Ch. 53 "How to Set Profit Targets", p.215–218 & Fig. 53.1–53.3 (PDF 233–236)
- **What it claims to identify or do:** Requires a pre-written realistic profit target anchored to EMAs, channels, or horizontal S/R with at least a 2:1 reward-to-risk ratio before taking any trade.
- **Exact rule:**
  1. **Pre-trade R:R gate (`p.154 [PDF 172]`, `p.216 [PDF 234]`):** Before entry, write Entry, Target, and Stop. Require $\frac{|\text{Target} - \text{Entry}|}{|\text{Entry} - \text{Stop}|} \ge 2.0$ (deviate only when technical signals are exceptionally strong; never fudge target to pass).
  2. **Target selection by trade type (`p.216–218 [PDF 234–236]`):**
     - *Counter-trend / channel-extreme / false-breakout swing trade (Fig. 53.1 VRSN, p.216, 218):* Enter near channel wall or false breakout → **take profit when price reaches the dual-EMA value zone** ("fast quarters beat slow dollars").
     - *Trend pullback-to-value swing/day trade (Ch. 41 p.171; Fig. 53.2 EGO, p.217–218):* Enter in value zone → **take profit at the opposite channel line** (upper channel for longs, lower channel for shorts), OR in Triple Screen set target at the **weekly value zone / weekly channel** (`Ch. 39, p.162 [PDF 180]`).
     - *Position / long-term trade (Fig. 53.3 IGOI, p.218):* Set target at prior horizontal support/resistance levels.
  3. **Early oscillator exit (`p.217 [PDF 235]`):** For shorter-term / day-trades, exit before the initial target if an oscillator divergence develops against the trade (Fig. 53.2 Area C).
- **Timeframes:** Daily swing trades (primary), weekly targets in Triple Screen, intraday day-trades.
- **Inputs needed:** Daily (and weekly) OHLC.
- **Parameters the author leaves open:** Exact edge of the value zone used as the target (fast EMA vs midpoint vs slow EMA — not specified); exact threshold for "exceptionally strong" signals allowing `< 2:1` R:R; exact "started turning" / "going nowhere" early exit rules listed in Trade Journal (`Ch. 59, p.244 [PDF 262]`).
- **How the author says to confirm it:** Must be written on the Tradebill before order entry (`Ch. 58, p.242`).
- **What the author says makes it fail / when not to use it:** Trading without a pre-set target causes emotional holding at tops and panic selling at bottoms (`p.216 [PDF 234]`); taking `< 2:1` trades resembles roulette (`p.216`); longer holding targets carry rapidly rising surprise risk (`p.217`).
- **Author's claimed result, if any:** Case studies only (VRSN `+$2,460`, EGO `+$380`; author's claim, unverified).
- **How it could be measured on SPY:** On SPY daily EMA pullback and fade trades (1994–2019 & 2020–2026), test (1) gating entries by `Reward / Risk >= 2.0` vs unfiltered entries, and (2) fixed EMA-channel / value-zone limit profit targets vs time exits (`5-day`) and Connors's `Close > SMA5` exit (with costs, one position at a time).
- **Fit to the owner's idea:** **Complementary exit/target layer** (pairs directly with support-hold entries -> upper channel target, and rejection/fade entries -> value-zone target).
- **Conflicts:** **Value-zone profit target for mean-reversion trades closely agrees with Connors & Alvarez M01/M29** (exit on snap-back to 5- or 10-day MA). **Conflicts with Chan (`8B.10`) and Carver (`8B.21`)**, who warn against capping trend-following trades with arbitrary profit targets.

---

### Method E21: Channel-Height Trade Grading (A-Trade >= 30%), Buy/Sell Bar Grades & Trade Apgar (>= 7/10)
- **Layer(s):** 4 (setup pre-filter — Trade Apgar), 5 (A-target), 8 (target), 9 (review / grading)
- **Source:** Ch. 33, p.131 (PDF 149); Ch. 55 "Is This an A-Trade?", p.225–228 & Fig. 55.1–55.2 (PDF 243–246); Ch. 58, p.238–242 & Fig. 58.1–58.3 (PDF 256–260); Ch. 59, p.244 (PDF 262)
- **What it claims to identify or do:** Standardizes trade selection via a 5-factor 0–10 Trade Apgar pre-screen (requiring >= 7 with no zeros) and grades execution and realized profit against the daily bar range and entry-day EMA channel height (30% = A-trade).
- **Exact rule:**
  1. **Trade Apgar Pre-Filter (`Ch. 58, p.239–241 & Fig. 58.1–58.2 [PDF 257–259]`):** Score 5 questions `0 / 1 / 2` before entering (`01 FB+BD` example; adaptable per strategy):
     - *Q1 Weekly Impulse (long):* Red = `0`, Green = `1`, Blue (after Red) = `2`. *(Short: Green = `0`, Red = `1`, Blue after Green = `2`.)*
     - *Q2 Daily Impulse (long):* Red = `0`, Green = `1`, Blue (after Red) = `2`. *(Short: mirror.)*
     - *Q3 Daily Price vs Value Zone (long):* Above value = `0`, In value zone = `1`, Below value = `2`. *(Short: Below = `0`, In = `1`, Above = `2`.)*
     - *Q4 False Breakout:* None = `0`, In place = `1`, Near / developing with divergence = `2`.
     - *Q5 Pattern Perfection:* Neither timeframe = `0`, One timeframe = `1`, Both timeframes = `2`.
     - **Go/no-go rule (`p.239–240, 242`):** Trade ONLY if $\text{Total Score} \ge 7$ **AND** **no single line scores `0`**.
  2. **Proactive "A Target" (`Ch. 58, p.242 [PDF 260]`):** $\text{A-Target}_{\text{long}} = \text{Entry} + 0.30 \cdot (\text{UpperChannel}_{\text{entry}} - \text{LowerChannel}_{\text{entry}})$ (mirror minus for shorts).
  3. **Post-Trade Execution & Channel Grades (`Ch. 55, p.226–227 [PDF 244–245]`):**
     - $\text{Buy Grade} = \frac{\text{High}_{\text{entry}} - \text{BuyPrice}}{\text{High}_{\text{entry}} - \text{Low}_{\text{entry}}} \times 100\%$ (`> 50%` = very good, lower half of bar).
     - $\text{Sell Grade} = \frac{\text{SellPrice} - \text{Low}_{\text{exit}}}{\text{High}_{\text{exit}} - \text{Low}_{\text{exit}}} \times 100\%$ (`> 50%` = very good, upper half of bar).
     - $\text{Trade Grade} = \frac{\text{SellPrice} - \text{BuyPrice}}{\text{UpperChannel}_{\text{entry}} - \text{LowerChannel}_{\text{entry}}} \times 100\%$ (`>= 30%` = **A-trade**; `10%` = **C-trade**, `Ch. 33 p.131`).
  4. **Two-month post-trade review (`Ch. 33 p.130`, `Ch. 59 p.244–247`):** Re-plot every closed trade 2 months later and track separate equity curves per strategy and per exit tactic.
- **Timeframes:** Daily bars for grades and A-target; weekly + daily for Trade Apgar.
- **Inputs needed:** Daily OHLC (plus weekly Impulse for Apgar Q1).
- **Parameters the author leaves open:** Q5 ("Perfection") is explicitly subjective and not directly computable without a codified proxy; channel type for Trade Grade (Elder accepts EMA percentage envelope, Autoenvelope, Keltner, or ATR channel as long as consistent, `p.226 [PDF 244]`); B-trade vs C-trade exact cutoffs (`>= 30%` = A and `10%` = C are stated; B range ~20–29% implied).
- **How the author says to confirm it:** Every trade must belong to a named strategy (Elder uses only 3: `01 FB+BD`, `04 Pullback to value`, `07 Fading an extreme`, `Fig. 55.2 p.228 [PDF 246]`) and pass the Apgar before sizing.
- **What the author says makes it fail / when not to use it:** Taking B/C trades on slow days flattens the equity curve (`p.227–228`); on 5-minute day-trading charts, channel height is so small that anything below straight-A (`>= 30%`) is ground up by slippage and commissions (`Ch. 33, p.131–132 [PDF 149–150]`).
- **Author's claimed result, if any:** Qualitative only ("as non-A-trades sharply declined, equity curve rose at a steeper angle", `p.228`; ADSK example `Buy 97%, Sell 35%, Trade 32% = A`, Fig. 55.1; author's claim, unverified).
- **How it could be measured on SPY:** Code the **objective 6-point EMA/Impulse sub-Apgar** (Q1 Weekly Impulse + Q2 Daily Impulse + Q3 Daily Price vs 13/26-EMA Value Zone, requiring no zeros and score $\ge 4/6$) as a Layer 4 filter on SPY daily setups; test the **A-target** (`Entry ± 0.30 * ChannelHeight_entry`) as a Layer 8 profit target vs upper channel line and 5-day hold across 1994–2019 & 2020–2026.
- **Fit to the owner's idea:** **Direct pre-filter & grading framework** (Q3 explicitly encodes "in/below value" vs "above value", and A-target tests a concrete `0.30 × channel` take-profit).
- **Conflicts:** **Channel-normalized grading complements Tharp's R-multiple review (`5B.23`)**; no conflict with Nison, Grimes, or Connors & Alvarez.

---

### Method E22: Risk Control Sizing — 2% Rule ("Iron Triangle") & 6% Monthly Drawdown Rule
- **Layer(s):** 6 (risk and size)
- **Source:** Ch. 19, p.64 (PDF 82); Ch. 49–51, p.202–210 & Fig. 50.1–50.2 (PDF 220–228)
- **What it claims to identify or do:** Caps single-trade stop-out loss at 2% of monthly starting equity via stop-distance sizing ("Iron Triangle") and halts all new entries for the rest of the calendar month once realized losses plus open stop-risk hit 6%.
- **Exact rule:**
  1. **Monthly equity anchor (`p.204, 208 [PDF 222, 226]`):** Measure account equity $E_0$ on the **first day of each calendar month** (apply separately to separate stock/options/futures accounts).
  2. **2% Rule / Iron Triangle (`p.203–205 [PDF 221–223]`):**
     - $A = \text{MaxDollarRisk} \le 0.02 \cdot E_0$ (pros often use `0.5%`–`1.0%`, `p.204`).
     - $B = |\text{Entry} - \text{Stop}|$ (risk per share/contract, including commission/slippage buffer).
     - $C = \text{MaxShares} = \lfloor A / B \rfloor$. If $C < 1$ contract/share (or required stop puts $> 2\%$ at risk), **pass the trade** (`p.64, 206`).
  3. **6% Rule & Available Risk (`p.208–210 [PDF 226–228]`):**
     - Compute $\text{UsedRisk} = \max(0,\ -\text{RealizedPnL}_{\text{month}}) + \sum_{\text{open}} \max(0,\ \text{Shares}_j \cdot (\text{Entry}_j - \text{Stop}_j))$ (for longs; mirror for shorts).
     - If $\text{UsedRisk} + \text{NewTradeRisk} > 0.06 \cdot E_0$, **no new trades allowed** for the rest of the calendar month (unless an open trade moves favorably and its stop is raised to/above breakeven, dropping its open risk to `$0` and freeing available risk, `p.208–209`).
  4. **Pyramiding rule (`p.210 [PDF 228]`):** Permitted only after the first position's stop is above breakeven, with the add-on risking $\le 2\%$ and total monthly risk $< 6\%$, managed as a separate trade.
- **Timeframes:** Monthly equity reset; applied on every trade entry.
- **Inputs needed:** Account equity, planned Entry, planned Stop, month-to-date realized P&L.
- **Parameters the author leaves open:** Exact fraction below `2%` (`0.5%`–`1%` for larger accounts, `p.204`; 1/3, 2/3, full max sizing by conviction, `p.205`); whether positive month-to-date profits add to the 6% available risk pool (text focuses on losses taken this month, `p.208` — conservative reading: do not expand risk above 6% of $E_0$).
- **How the author says to confirm it:** Mandatory hard guardrail on every trade (`p.202–204`).
- **What the author says makes it fail / when not to use it:** Money management **cannot rescue a negative-expectation system** (`Ch. 48, p.201 [PDF 219]`). Fails if stops are omitted or widened (`p.202, 224`), or if overnight gap risk exceeds the planned stop distance (relevant for options/futures).
- **Author's claimed result, if any:** Qualitative only ("2% saves from shark bites, 6% from piranhas"; author's claim, unverified).
- **How it could be measured on SPY:** Overlay Iron Triangle sizing (`1%` or `2%` risk per trade) and the `6%` monthly circuit-breaker on SPY daily trade systems (1994–2019 & 2020–2026) vs fixed-notional sizing; compare max drawdown, worst month, and annualized return (noting gaps through stops can exceed 2% in live SPY/options).
- **Fit to the owner's idea:** Neither (Layer 6 sizing & drawdown guard).
- **Conflicts:** **Conflicts with Connors & Alvarez M09** (without a stop, `Entry - Stop` is undefined so the Iron Triangle cannot be computed unless option premium paid = 100% max risk). **Agrees with Grimes and Tharp (`5B.24`)** on fixed-fractional stop-distance sizing.

---

### Method E23: ETF & Options Vehicle Rules (SPY/QQQ Exception; Option Buying Rejected; Delta <= 0.10 Writing; Crash Puts)
- **Layer(s):** 5 (instrument choice), 7 (execution)
- **Source:** Ch. 43 "ETFs", p.176–178 (PDF 194–196); Ch. 44 "Options", p.178–185 (PDF 196–203)
- **What it claims to identify or do:** Warns against tracking-error/roll-decay ETFs (except SPY/QQQ) and argues that buying options is structurally a losing game (1-in-3 odds), favoring Delta $\le 0.10$ option writing or rare far-OTM crash puts.
- **Exact rule:**
  1. **ETF vehicle filter (`Ch. 43, p.176–178 [PDF 194–196]`):** Avoid commodity, country, volatility (`VXX`), and leveraged/inverse ETFs due to roll losses and tracking haircuts; **only broad equity ETFs like `SPY` and `QQQ` trade decently** (`p.178 [PDF 196]`).
  2. **Option buying warning (`Ch. 44, p.178, 180 [PDF 196, 198]`):** Elder explicitly states **option buyers as a group lose money** because they must be right on three things simultaneously: direction, magnitude, AND speed (time decay accelerates sharply near expiry, `p.183`). Uptrends are better traded with underlying shares/futures (`p.185`).
  3. **Option writing rules (`p.181–184 [PDF 199–202]`):**
     - Analyze underlying with Triple Screen (`E12`); avoid holding across earnings; do not write in flat low-premium markets (`p.182`).
     - Sell OTM options with **2–3 months to expiration** (`p.183`) and **$\text{Delta} \le 0.10$** (`p.183`).
     - Profit exit: consider buying back at **50% profit**, MUST exit by **80% profit** (`p.184`).
     - Mental stops: exit if underlying reaches halfway to strike (before ITM) **OR** if the written option **doubles in price** (`2×` entry credit, `p.184`).
     - Execution ("slicing the spread", `p.183`): work limit orders 1 cent inside the ask/bid at a time rather than hitting wide spreads.
  4. **Sole exception for buying options — far-OTM Crash Puts (`p.185 [PDF 203]`):** Only when expecting a violent waterfall crash (prices fall 2× faster than they rise), buy cheap far-OTM puts with **$< 2$ months DTE** at the strike where incremental strike discounts flatten out ("all hope squeezed out"), aiming for **$10\times$** payoff, accepting 100% loss of premium without a stop.
- **Timeframes:** 2–3 months DTE (option writing); `< 2` months DTE (crash puts).
- **Inputs needed:** SPY OHLCV + SPY option chains (strikes, Greeks/Delta, bid/ask, IV, DTE).
- **Parameters the author leaves open:** Exact IV/Bollinger threshold for "low-premium markets"; exact DTE cutoff for short holds (owner trades short-hold SPY options, which Elder does not recommend buying).
- **How the author says to confirm it:** Triple Screen directional analysis (`p.182`) + wide Bollinger Bands (`E07`, `p.172`) before writing.
- **What the author says makes it fail / when not to use it:** Buying options on ordinary swing setups fails due to theta decay and triple-condition odds (`p.180`); writing naked options without strict size caps and mental stops exposes the account to catastrophic tail blowups (`p.184`, hence Elder's 10%-of-profit "insurance account").
- **Author's claimed result, if any:** Qualitative only ("option writers have 2-in-3 odds"; Morgan Stanley 2009 ETF tracking error 1.25% cited on p.176; author's claim, unverified).
- **How it could be measured on SPY:** Directly relevant to the owner's SPY options workflow: before trading any SPY EMA signal with bought short-DTE options, compare underlying SPY signal edge against option theta/spread drag (requires historical SPY option chains, not daily SPY OHLCV alone). On daily SPY OHLCV, note Elder confirms SPY is an acceptable underlying vehicle (`p.178`).
- **Fit to the owner's idea:** Neither (Layer 5/7 vehicle constraint — major warning for the owner's short-hold SPY option buying!).
- **Conflicts:** **Consistent with Sinclair (`BOOKS2_L4_setups.md` 4B.27–4B.30)** on VRP/option-selling edge over naive option buying; **not addressed by Nison, Grimes, or Connors & Alvarez** (Connors & Alvarez explicitly note options were not tested, `M09`).

---

## Five Most Testable EMA Rules (Ranked by Direct Fit to Owner's Support-Hold & Rejection Idea)

1. **Rank 1 — `E02` Single Rising/Falling EMA Touch & Close Hold / Rejection (Ch. 19 p.61, 63; Ch. 22 p.77–78):**
   Compute closing-price $\text{EMA}_N$ for $N \in \{22, 26\}$ (plus the owner's $N = 60$ benchmark). For **support hold**, require $\text{EMA}_{N,t} > \text{EMA}_{N,t-1}$, bar low touching or dipping into/below the EMA ($\text{Low}_t \le \text{EMA}_{N,t}$, or within $+1\%$ per p.70), and closing back above ($\text{Close}_t > \text{EMA}_{N,t}$; also test owner's candle-body variant $\min(\text{Open}_t, \text{Close}_t) > \text{EMA}_{N,t}$). For **rejection**, require $\text{EMA}_{N,t} < \text{EMA}_{N,t-1}$, bar high touching or piercing above the EMA ($\text{High}_t \ge \text{EMA}_{N,t}$), and closing back below ($\text{Close}_t < \text{EMA}_{N,t}$; body variant $\max(\text{Open}_t, \text{Close}_t) < \text{EMA}_{N,t}$). Measure 1/3/5-day forward SPY returns against both (a) ordinary days on the same side of the EMA and (b) identical touch-and-close candle shapes at non-EMA prices $1\text{–}4\%$ away, separately in 1994–2019 and 2020–2026.

2. **Rank 2 — `E03` Dual-EMA Value Zone Entry Filter (26/13 & 22/11 EMA Pair, Ch. 22 p.78–80; Ch. 58 p.240):**
   Compute $\text{EMA}_{\text{fast}}$ and $\text{EMA}_{\text{slow}}$ (`13/26` and `11/22` daily closes) and define the value zone $[\min(\text{EMA}_{\text{fast}}, \text{EMA}_{\text{slow}}),\ \max(\text{EMA}_{\text{fast}}, \text{EMA}_{\text{slow}})]$. When $\text{EMA}_{\text{slow}}$ is rising ($\text{EMA}_{\text{slow},t} > \text{EMA}_{\text{slow},t-1}$), flag pullbacks where price enters the value zone (variant A: $\text{Close}_t$ inside value zone; variant B: $\text{Low}_t \le \text{EMA}_{\text{fast},t}$ and $\text{Close}_t \ge \text{EMA}_{\text{slow},t}$) vs days above value and below value; mirror when $\text{EMA}_{\text{slow}}$ is falling (rallies into the falling value zone closing below $\text{EMA}_{\text{slow}}$). Compare 1/3/5-day forward SPY returns against ordinary trend days and non-EMA shifted bands ($1\text{–}4\%$ away) across 1994–2019 and 2020–2026.

3. **Rank 3 — `E11` Impulse System Censorship Overlay on EMA Pullbacks & Rejections (Ch. 40 p.162–166):**
   Compute 13-bar EMA slope and `12-26-9` MACD-Histogram slope on both **weekly** (built from daily SPY) and **daily** charts: **Green** = both rising, **Red** = both falling, **Blue** = mixed. Apply Elder's strict two-timeframe censorship rule to the Rank 1 (`E02`) and Rank 2 (`E03`) signals: **forbid long support-hold entries whenever weekly OR daily Impulse is Red** (and separately test Elder's "loss of Red" trigger: first non-Red day after Red while in/near value), and **forbid short rejection entries whenever weekly OR daily Impulse is Green**. Also test Impulse exits (momentum: exit on first Blue; swing: exit on first opposing Red/Green) vs fixed 5-day holds with costs.

4. **Rank 4 — `E04` Average EMA Penetration Limit-Buy / Limit-Sell Entry (Ch. 39 p.159–161; Ch. 54 p.222–223):**
   When weekly trend is up (Screen 1: weekly Impulse not Red or 26-week EMA rising) and daily 2-day Force Index $< 0$ (Screen 2), measure all downside penetrations $\text{EMA}_i - \text{Low}_i > 0$ over the prior 20–30 daily bars (`13-day` EMA per Fig. 39.3; also test `26-day` EMA per p.222), take their mean $\text{AvgPen}$, project tomorrow's EMA $\widehat{\text{EMA}}_{t+1} = 2\text{EMA}_t - \text{EMA}_{t-1}$, and place a next-day limit buy at $\widehat{\text{EMA}}_{t+1} - \text{AvgPen}$ (filled at $\min(\text{Open}_{t+1}, \text{Limit})$ if $\text{Low}_{t+1} \le \text{Limit}$; mirror for shorts in weekly downtrends). Compare fill rate, net return after costs, worst trade, and max drawdown against entering at the Screen-2 setup close without the penetration limit.

5. **Rank 5 — `E05` + `E06` EMA Channel / Autoenvelope & ±1/2/3 ATR Excursion Rejection + No-Chase Guard (Ch. 24 p.93–94; Ch. 41 p.166–171):**
   Construct (a) Elder's 95%-containment 100-bar rolling symmetrical channel around the 26-day EMA (`E05`) and (b) Lovvorn's `21-day EMA ± {1, 2, 3} × ATR(13)` channels (`E06`). Test three computable rules on daily SPY (1994–2019 & 2020–2026): (i) **support hold at $-1\text{ ATR}$** below rising 21-EMA; (ii) **hard no-chase guard** (ban longs when $\text{Close}_t > \text{UpperChannel}_t$); and (iii) **rejection/fade at upper channel or $+3\text{ ATR}$** (price pierces above upper channel or $+3\text{ ATR}$ and closes back inside channel / fails to hold $+2\text{ ATR}$, targeting the value zone), compared against ordinary days and non-EMA levels $1\text{–}4\%$ away.

*(Honorable mention for rejection anatomy: **`E17` Kangaroo Tail + False Breakout at EMA/Channel** — bar range $\ge 2\times \text{SMA}_{20}(H-L)$ piercing an EMA or channel and closing back inside, with Bar-3 confirmation and halfway-tail stop — directly tests the owner's rejection candle shape.)*

---

## Map of Triple Screen & the Impulse System onto Layers 1–8

| Layer | Role | Triple Screen (`E12`, Ch. 39) | Impulse System (`E11`, Ch. 40) |
|---|---|---|---|
| **Layer 1: Trend / Market Structure** | Strategic direction & regime | **Screen 1 (Market Tide):** Weekly chart (5× daily) using Weekly Impulse (current default), Weekly 26/13-EMA slope, or Weekly MACD-H slope; forbids counter-tide trading. | **Weekly Impulse color** (13-wk EMA slope + 12-26-9 wk MACD-H slope): Red bans longs, Green bans shorts, Blue permits either. |
| **Layer 2: Levels (S/R)** | Where value & extremes sit | Dual-EMA Value Zone (`13/26` daily & weekly, `E03`), horizontal congestion S/R (`Ch. 18`), and 95% Autoenvelope / ATR channels (`E05`, `E06`). | Distance from dual-EMA value zone used to judge profit-taking on Blue bars after a Green run far from value (`Fig. 40.2, p.165`). |
| **Layer 3: Momentum & Volume** | Counter-trend wave energy | **Screen 2 oscillator:** Daily 2-day EMA of Force Index (`E13`, volume × ΔClose), or Stochastic / RSI; checks against new multi-week extremes. | **MACD-Histogram slope** ($\text{MACDH}_t - \text{MACDH}_{t-1}$) = "power" half of Impulse on both weekly and daily charts. |
| **Layer 4: Setup** | Tradeable condition | Daily oscillator moves **against** Screen 1 weekly tide (e.g., weekly up + daily 2-day Force Index $< 0$, not at multi-week low). | **Two-timeframe censorship gate:** Neither weekly nor daily may be Red (for longs) or Green (for shorts); best reversal setups occur immediately on **loss of Red** (Red → Blue) or **loss of Green** (Green → Blue). Also 4 of 10 points on Trade Apgar (`E21`). |
| **Layer 5: Trade Plan (Trigger, Stop, Target, Vehicle)** | Exact entry & pre-trade brackets | **Screen 3 Trigger:** (a) `E04` Average EMA Penetration limit order below fast EMA, OR (b) trailing buy-stop 1 tick above prior day's high (sell-stop 1 tick below low), OR (c) 25m/5m intraday entry. **Daily tight stop** (`E18`/`E19`/`E06`) + **weekly profit target** (`E20`), requiring R:R $\ge 2:1$. | No mechanical entry price of its own (censorship only; automatic buy-Green failed backtesting, `p.163`); momentum variant enters when both weekly & daily turn Green (`p.164`). |
| **Layer 6: Risk & Size** | Position sizing & caps | **2% Rule / Iron Triangle (`E22`)** caps shares at $\lfloor 0.02 \cdot E_0 / |\text{Entry}-\text{Stop}| \rfloor$; **6% monthly drawdown rule** caps total open + realized monthly risk. | Same 2% / 6% rules govern any Impulse-permitted trade (`Ch. 50–51`). |
| **Layer 7: Execution** | Order handling | Pre-market daily limit update (`E04`) or trailing stop-order update (`p.160–161`); enter on normal/short bars to limit slippage (`Ch. 17, p.53`); avoid intraday chart-watching after swing entry (`p.162`). | Conditional bar coloring / optional alert; execute once closing bar confirms loss of opposing color (or intraday once color lock is clear, `Fig. 55.3 p.229`). |
| **Layer 8: Exit & Trade Management** | Stops, trails & profit exits | **Targets on weekly chart** (weekly value zone / weekly channel); **stops managed on daily chart** (never widened; cuff to breakeven + 1/3 profit protection, `E19`). | **Momentum exit:** Close immediately when *either* weekly or daily fades to Blue (`p.166`). **Swing exit:** May hold through Blue, but **MUST exit** immediately if *either* timeframe turns opposing color (Red for long, Green for short, `p.166`). |

---

## Open Questions (Where the Book Is Not Exact Enough to Code)

1. **Exact definition of "near the EMA" / "dip to the EMA" (`E02`, Ch. 22 p.77 [PDF 95]):**
   - Book never gives a numerical tolerance for "near" (only mentions "no more than 1% above EMA" as a scan example on `p.70 [PDF 88]`).
   - *Suggestion, not from the book:* Test two clean definitions on SPY: (a) **touch-and-hold** ($\text{Low}_t \le \text{EMA}_t$ and $\text{Close}_t > \text{EMA}_t$, plus body-hold $\min(O_t, C_t) > \text{EMA}_t$), and (b) **proximity band** ($\text{Low}_t \le \text{EMA}_t + 0.5 \cdot \text{ATR}_{14, t}$ and $\text{Close}_t > \text{EMA}_t$). Mirror for rejections.
2. **Value zone touch vs close (`E03`, Ch. 22 p.79–80; Ch. 58 p.240):**
   - Book defines value zone as the space between fast and slow EMA (`13/26` or `11/22`), and in the Trade Apgar rates "Daily price" as above / in / below value without stating whether intraday `Low`/`High` dipping into the zone counts if `Close` finishes above it.
   - *Suggestion, not from the book:* Test `Close` inside $[\text{EMA}_{\text{slow}}, \text{EMA}_{\text{fast}}]$ as primary (matching Ch. 57 p.236 "whether latest bar closed above, at, or below value") and `Low <= EMA_fast` with `Close >= EMA_slow` as a secondary wick-entry variant.
3. **SafeZone uptrend penetration reference & subtraction anchor (`E18`, Ch. 54 p.220 [PDF 238]):**
   - Book contradicts itself across two consecutive paragraphs: paragraph 2 defines uptrend noise as protrusion below the **previous day's low**, paragraph 3 summarizes SafeZone using *"downside penetrations of the **EMA**"* and omits the anchor price to subtract `>= 2×` from, while paragraph 4 uses **previous bars' highs** for shorts and adds `>= 3×` to each bar's high.
   - *Suggestion, not from the book:* Code both variants explicitly: (a) symmetric bar-extreme SafeZone $\text{Stop}_t = \max(\text{Stop}_{t-1},\ \text{Low}_t - 2 \cdot \text{mean}_{15}(\text{Low}_{i-1} - \text{Low}_i \mid \text{Low}_i < \text{Low}_{i-1}))$ (consistent with paragraph 2 & short-side paragraph 4), and (b) EMA-penetration SafeZone using $\text{EMA}_{22,i} - \text{Low}_i > 0$ subtracted from $\text{Low}_t$. Handle $m = 0$ (no penetrations in look-back) by holding prior stop or falling back to $2 \times \text{ATR}_{13}$.
4. **Average EMA Penetration: fast vs slow EMA, and per-bar vs per-episode (`E04`, Ch. 39 p.160 vs Ch. 54 p.222):**
   - Ch. 39 Fig. 39.3 (`p.160`) measures penetrations below the **fast 13-day EMA** across 4 distinct dip episodes (`A–D`) over 4–6 weeks; Ch. 54 (`p.222`) says **slow EMA**.
   - *Suggestion, not from the book:* Primary = `13-day EMA` over a 25-bar look-back averaging every penetrating bar $i$ with $\text{Low}_i < \text{EMA}_{13,i}$ (and sensitivity check on `26-day EMA` and on contiguous-episode max depth). If $m = 0$, place limit at $\widehat{\text{EMA}}_{t+1}$ itself.
5. **Autoenvelope exact formula (`E05`, Ch. 41 p.167–168 [PDF 185–186]):**
   - Book specifies the goal (~95% of prices over the past 100 bars) and symmetrical formula $\text{EMA} \cdot (1 \pm c)$, but does not print the Autoenvelope code.
   - *Suggestion, not from the book:* Compute rolling 100-bar 95th percentile of bar extremes: $c_t = \text{quantile}_{0.95}\!\left(\max\!\left(\frac{H_i - \text{EMA}_{26,i}}{\text{EMA}_{26,i}}, \frac{\text{EMA}_{26,i} - L_i}{\text{EMA}_{26,i}}\right)_{i=t-99..t}\right)$, updated weekly or daily; also test a close-only 95th-percentile variant.
6. **Weekly bar evaluation timing (`E09`, `E11`, `E12`, Ch. 23 p.85 [PDF 103]):**
   - Elder updates weekly bars daily Monday–Friday and says he "heavily discounts Monday" and "trusts Thursday more", with no mathematical rule.
   - *Suggestion, not from the book:* Primary = strictly causal **last completed Friday weekly bar** (zero intra-week repainting/flicker); sensitivity = live Monday–Friday developing weekly bar computed from daily closes through day $t$ (no future look-ahead, but changes color intra-week).
7. **Flat-EMA threshold (`E01`, Ch. 19 p.63; Ch. 22 p.77):**
   - Book gives a computable range test ("EMA has not reached a new high or low in a month", p.63) alongside vague prose ("flat and only wiggles a little", p.77).
   - *Suggestion, not from the book:* Use the p.63 rule literally over 21 trading days: flat if $\text{EMA}_t$ is neither the 21-day high nor 21-day low of $\text{EMA}$ (plus sensitivity check requiring $|\text{EMA}_t - \text{EMA}_{t-5}| / \text{ATR}_{14,t} < 0.25$).
8. **MACD-Histogram divergence pivot detection & Hound of the Baskervilles trigger (`E10`, Ch. 23 p.86–89; Ch. 56 p.231):**
   - Elder explicitly notes divergences are "analog patterns" hard to scan cleanly (`p.231`) and gives no stop-and-reverse trigger level for an aborted divergence (`p.89`).
   - *Suggestion, not from the book:* Define trough A as the minimum MACD-H inside a contiguous negative run (`MACDH < 0`), require a strictly positive run B (`MACDH > 0` for $\ge 1$ bar), then trough C in the next negative run occurring `20–40` bars after A with $\text{Low}_C < \text{Low}_A$ and $0 > \text{MACDH}_C \ge 0.5 \cdot \text{MACDH}_A$, triggering on the first day $\text{MACDH}_t > \text{MACDH}_{t-1}$. Define Hound of the Baskervilles abort as `Close` breaking below $\text{Low}_C$ within 5–10 bars of the bullish trigger.
9. **Force Index 5× down-spike "usual depth" & multi-decade price scaling (`E13`, Ch. 30 p.115–116 [PDF 133–134]):**
   - Book does not define "usual depth", and raw `Volume × ΔClose` scales with nominal SPY price (`$45` in 1994 → `$600` in 2026) and secular ETF volume changes.
   - *Suggestion, not from the book:* Measure depth relative to a rolling 60-day median (or mean) of $|\text{FI}_2|$ over negative $\text{FI}_2$ days (scale-invariant across 1994–2026), and define "new multi-week low" veto (`Ch. 39 p.158`) as a 20-day low.
10. **Kangaroo Tail quantitative thresholds (`E17`, Ch. 20 p.65–67 [PDF 83–85]):**
    - Book says "more than double" or "triple" average height, open/close "well within prior day's range", and Bar 3 "narrow range near top/base", without exact cutoffs.
    - *Suggestion, not from the book:* Bar 2 range $H_2 - L_2 \ge 2.0 \cdot \text{SMA}_{20}(H - L)$ (test `2.0×` and `2.5×`); for downward tail, $L_2 < \min(L_{t-10..t-1})$ (protruding extreme), $\min(O_2, C_2) \ge L_2 + 0.60(H_2 - L_2)$ (upper 40% of bar), and Bar 3 range $\le 1.25 \cdot \text{SMA}_{20}(H - L)$ with $L_3 > (H_2 + L_2)/2$ and $C_3 > \text{mid}_2$. Mirror for upward tail.
11. **Nic's Stop look-back & Breakeven trigger (`E19`, Ch. 54 p.221–224):**
    - Fig. 54.1 uses a 4-bar visual cluster for the "second lowest low", and p.223 gives `30%` of target / `1/3` profit lock as illustrative examples only.
    - *Suggestion, not from the book:* For Nic's Stop, take the 2nd-lowest `Low` (or 2nd-highest `High`) over the past 5 trading days (`t-4..t`) minus `$0.02`. For breakeven cuffing, test moving stop to entry once open profit reaches `+1.0 × ATR(13)` (or `30%` of target), then trailing at `Entry + (1/3) * MaxOpenProfit`.
12. **21-EMA Bollinger Band multiplier (`E07`, Ch. 41 p.172 [PDF 190]) & Stocks > 50d MA smoothing (`E16`, Ch. 35 p.139–140):**
    - `E07` gives the 21-EMA SD formula without stating the multiplier $k$ (standard `k = 2.0`, suggestion not from book); `E16` does not specify 50-day SMA vs EMA (standard breadth feeds use 50-day SMA, suggestion not from book).
13. **2-ATR close-only trailing stop monotonicity (`E06`, Ch. 54 Fig. 54.2 p.223 [PDF 241]):**
    - Caption says "trails two ATRs below the highs of the bars" and exits only on a close below the line, without explicitly stating whether the line ratchets upward only.
    - *Suggestion, not from the book:* Enforce Elder's general anti-widening rule (`p.224`): $\text{Trail}_t = \max(\text{Trail}_{t-1},\ \text{High}_t - 2 \cdot \text{ATR}_{13, t})$, exit on close if $\text{Close}_t < \text{Trail}_t$.
14. **Elder-ray (Bull Power / Bear Power) omitted from 2014 edition (`Preface p.xi`, `p.73`, `p.158`):**
    - Named as an optional Screen-2 oscillator (`p.158 [PDF 176]`), but its chapter and formulas were moved to an external downloadable addendum not included in this PDF.
    - *Suggestion, not from the book:* Do not backtest Elder-ray under this 2014 book citation unless the addendum or 1993 edition is explicitly added as a separate source.
