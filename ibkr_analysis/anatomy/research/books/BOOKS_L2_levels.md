# Layer 2: Levels — Support & Resistance (Book Extractions)

**Scope:** Exact, computable definitions of price levels where the market is expected to react (bounce, stall, or break out).

---

### Method 2.1 — Classic Floor Pivot Point, Support (S) and Resistance (R)

```
Layer: 2 (cross-ref L4 setup, L5 entry, L8 target exit)
Method name: Daily Pivot Point (Center C), Support (S), and Resistance (R)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.14, p. 55 (Eqs. 3.60–3.62 & fn. 22)
What it claims to identify or do: Defines three reference intraday price levels (center pivot C, resistance R, support S) from the prior session's high, low, and close.
Exact rule:
  Using strictly the previous trading day's High (P_H), Low (P_L), and Close (P_C):
  1. Center (Pivot Point): C = (P_H + P_L + P_C) / 3
  2. Resistance:           R = 2 * C - P_L
  3. Support:              S = 2 * C - P_H
  Note: Book mentions (fn. 22) that alternative pivot definitions exist using today's open price and higher/lower levels (R2/S2), but does not write their formulas.
Timeframes it applies to: Computed on daily OHLC; applied intraday on 1m, 5m, 15m, 1h bars.
Inputs needed: Prior day High, Low, Close (SPY / ES).
Parameters the author leaves open: Proximity tolerance ("near" a level) is not specified. [Suggestion: define "touch/near" as |price - level| <= 0.25 * ATR_15m or <= 5 bps of SPY.]
How the author says to confirm it: No extra confirmation specified in Section 3.14; Section 3.21 (p. 66) notes single-asset S/R rules lack standalone theoretical grounding and must be empirically verified.
Author's claimed result, if any: None stated.
How it could be measured:
  - On 2022 and 2023 separately (1m and 15m SPY bars), measure reaction rate (reversal within K bars or stall/bounce > X bps) when price touches C, R, or S vs touches of random price levels drawn from the same daily range distribution.
  - Check separately in trending vs sideways Layer 1 regimes.
Conflicts: Section 3.14 uses C as a directional trigger (long above C, short below C) and R/S as profit targets, whereas many discretionary books treat R/S as reversal entry zones or breakout triggers.
```

---

### Method 2.2 — Donchian Channel Ceiling (Resistance) and Floor (Support)

```
Layer: 2 (cross-ref L3 volume confirmation, L4 channel reversal/breakout setup)
Method name: Donchian Channel Ceiling (B_up) and Floor (B_down)
Source: 151 Trading Strategies, Zura Kakushadze & Juan Andrés Serur, 1st ed. (2018), Chapter 3, Section 3.15, p. 55 (Eqs. 3.64–3.65)
What it claims to identify or do: Defines dynamic rolling support (channel floor) and resistance (channel ceiling) as the rolling min and max price over the last T bars, with channel width also reflecting current volatility.
Exact rule:
  Over the last T completed bars P(1), P(2), ..., P(T) (excluding current bar t = 0):
  1. Ceiling (Resistance): B_up   = max(P(1), P(2), ..., P(T))
  2. Floor (Support):      B_down = min(P(1), P(2), ..., P(T))
  3. Channel width (volatility proxy): W_T = B_up - B_down.
Timeframes it applies to: Daily (book); [Suggestion: directly computable on 1m, 15m, 1h, 4h, daily using bar highs for B_up and bar lows for B_down].
Inputs needed: Close (book Eq. 3.64–3.65 uses P(t)) or High/Low (SPY / ES).
Parameters the author leaves open: Lookback window T is not fixed numerically by the book (standard Donchian literature uses T = 20). [Suggestion: test T in {10, 20, 50} per timeframe.]
How the author says to confirm it: Book explicitly notes (p. 55) that channel levels are usually combined with other indicators, specifically stating that a reversal OR channel break is more robust when accompanied by an increase in traded volume (see Layer 3).
Author's claimed result, if any: None stated; cites Donchian (1960).
How it could be measured:
  - On 2022 and 2023 separately, test whether price touching B_up or B_down produces significantly different reaction (bounce or breakout acceleration) than random price levels.
  - Split tests by Layer 1 regime (sideways = expect bounce; confirmed trend = expect breakout) and by Layer 3 volume surge (high vs low volume at touch).
Conflicts: Section 3.15 explicitly notes the dual ambiguity of channels: price reaching B_up/B_down can either bounce (mean-reversion) OR break through (new trend). Therefore Layer 2 only defines the level; Layer 1 + Layer 3 + Layer 4 must decide bounce vs breakout.
```


---

## Book #2: *A Complete Guide to Volume Price Analysis* — Anna Coulling (1st ed., 2013)

---

### Method 2.3 — Isolated 3-Bar Pivots, Congestion Floor/Ceiling ("Elastic Bands") & Role Reversal

```
Layer: 2 (cross-ref L1 swing structure, L4 Method 4.11 breakout, L5 Method 5.5 stops)
Method name: Isolated 3-Bar Pivot High/Low, Congestion Zone Floor/Ceiling & Role-Reversal ("The House")
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 7, pp. 170–186 (Figs. 7.10–7.18), Chapter 8 (pp. 195–198, Fig. 8.12), Chapter 11 (pp. 246–251, Figs. 11.10–11.11)
What it claims to identify or do: Detects the real-time start of a sideways congestion zone ("congestion entrance") and defines dynamic horizontal support (floor) and resistance (ceiling) zones that flip roles when broken.
Exact rule:
  1. Isolated 3-Bar Pivot High (confirmed strictly causally on close of bar t+1 — Fig. 7.13 p. 172–173, Fig. 8.12 p. 196):
     Center bar t is an Isolated Pivot High iff ALL FOUR hold:
       High(t) > High(t-1)  AND  High(t) > High(t+1)
       Low(t)  > Low(t-1)   AND  Low(t)  > Low(t+1)
  2. Isolated 3-Bar Pivot Low (confirmed strictly causally on close of bar t+1 — Fig. 7.13 p. 172–173):
     Center bar t is an Isolated Pivot Low iff ALL FOUR hold:
       Low(t)  < Low(t-1)   AND  Low(t)  < Low(t+1)
       High(t) < High(t-1)  AND  High(t) < High(t+1)
  3. Congestion Entrance & Initial Zone (Figs. 7.14–7.15, pp. 173–175):
     - After an uptrend: first Isolated Pivot High sets the initial CEILING; the next Isolated Pivot Low sets the initial FLOOR.
     - After a downtrend: first Isolated Pivot Low sets the initial FLOOR; the next Isolated Pivot High sets the initial CEILING.
     - Subsequent pivots forming near the ceiling/floor reinforce the zone; even if one side lacks a strict 3-bar pivot, repeated stalls at the same price with below-average volume still define the floor/ceiling (p. 250).
  4. Elastic Band Principle (p. 170, 178, 247): Floor and ceiling are flexible ZONES ("rubber bands", not exact single-tick lines); minor pokes beyond the line are NOT breaks. Zone thickness: not specified numerically. [Suggestion: zone half-width = 0.25 * ATR_20.]
  5. Role Reversal ("The House", Fig. 7.18, pp. 181–185): Once price breaks cleanly above a Ceiling, that old Ceiling becomes a Support Floor; once price breaks cleanly below a Floor, that old Floor becomes a Resistance Ceiling.
  6. Significance Hierarchy (pp. 171, 185–186): Longer duration in congestion (Wyckoff Cause & Effect) + higher timeframe (daily > 1h > 15m > 5m) + prior major reversal at that price = stronger future S/R barrier.
Timeframes it applies to: 1m, 5m, 15m, 1h, 4h, daily, weekly (higher TF levels dominate lower TF levels, p. 186).
Inputs needed: OHLCV (SPY / ES) across 1m, 15m, 1h, 4h, daily.
Parameters the author leaves open: Zone tolerance ("elastic band" width), minimum number of bars in congestion before calling it a major zone, maximum age of historical dormant congestion zones (author says they "remain on the charts forever", p. 185).
How the author says to confirm it: Congestion entry is corroborated by volume dropping below average (p. 250); zone strength is corroborated by Volume At Price (Method 2.4).
Author's claimed result, if any: Claims markets spend ~70% of the time sideways in congestion and ~30% trending (p. 162); no numeric test statistics (author's claim, unverified).
How it could be measured:
  - Note Layer 1 already uses swing highs/lows with N = 5/5/4/3/3 each side; Coulling's Isolated Pivot uses N = 1 each side PLUS the extra higher-low / lower-high bar condition.
  - Measure on 2022 and 2023 separately whether congestion ceilings/floors built from Isolated Pivots (and role-reversed prior ceilings/floors) trigger more price reactions/stalls than random price levels, and compare N = 1 Isolated Pivots vs Layer 1's frozen swing levels.
Conflicts: Layer 1's frozen swing definition requires High(t) > N bars on each side (N = 3..5) without the Low(t) > Low(t+/-1) requirement; Coulling's Isolated Pivot is faster (1-bar lag instead of 3–5 bars) and stricter on the opposite bar extreme, making it a distinct Layer 2 candidate worth testing against Layer 1 swings.
```

---

### Method 2.4 — Volume At Price (VAP / Horizontal Volume Profile Density & Buy/Sell Balance)

```
Layer: 2 (cross-ref L3 volume, L4 Method 4.11 breakout, L5 Method 5.5 stop/target)
Method name: Volume At Price (VAP) Congestion Nodes & Time-Normalized Volume Density
Source: A Complete Guide to Volume Price Analysis, Anna Coulling, 1st ed. (2013), Chapter 3 (p. 53), Chapter 9 (pp. 203–214, Figs. 9.10–9.15)
What it claims to identify or do: Reveals the exact horizontal price bins where volume concentrated (making "invisible" S/R barriers visible), grades barrier thickness, and flags time-compressed ultra-high-density distribution/accumulation zones.
Exact rule:
  1. Horizontal Volume Histogram (pp. 204–208, Fig. 9.12):
     - Partition the lookback price range into horizontal price bins (bin width not specified by author; [Suggestion: 0.10%–0.20% of SPY price or 0.25 * ATR_15m]).
     - Accumulate bar volume into the price bin(s) traversed by each bar; optionally split each bin into bullish-bar volume (C > O, "blue") vs bearish-bar volume (C < O, "red") to gauge directional balance at that price (p. 208).
  2. Barrier Strength Grading (pp. 208–209, 213–214):
     - High-volume VAP nodes (above-average / extreme horizontal bars) = thick support/resistance platforms that require extreme volume to penetrate.
     - Low-volume VAP troughs (below-average horizontal bars) = weak secondary zones easily penetrated in either direction.
  3. Time-Normalized VAP Anomaly (pp. 209–210, MSFT 15m example):
     - Compare VAP volume density per unit time: if a short congestion (e.g., 1 session) accumulates nearly the same VAP bin volume as an earlier multi-day congestion (e.g., 3 sessions) while price stays range-bound, flag an extreme battle / impending sharp breakout (distribution at top or accumulation at bottom).
     [Suggestion: compute bin_density_rate = VAP_bin_volume / bars_spent_in_bin; flag anomaly when bin_density_rate >= 2.0 * median across prior congestion zones.]
Timeframes it applies to: Intraday (15m, 1h over 5-day rolling window, Figs. 9.12–9.14) and Daily (6-month rolling window, Fig. 9.15).
Inputs needed: OHLCV (1m bars aggregated into horizontal price bins for highest precision on SPY / ES).
Parameters the author leaves open: Number of price bins (NinjaTrader screenshot Fig. 9.12–9.15 shows 10 horizontal zones), rolling lookback window (5 days on 15m/1h; 6 months on daily), extreme-node threshold.
How the author says to confirm it: Author stresses (p. 206) VAP is a SUPPORTING tool to VPA, never a standalone replacement — use VAP to locate S/R depth, then use traditional bar-by-bar VPA (Methods 3.10–3.14) to confirm breakout vs reversal direction.
Author's claimed result, if any: Anecdotal MSFT 15m example fell $1.40 on next open after high-density top VAP node (p. 210); no statistical backtest (author's claim, unverified).
How it could be measured:
  - Layer 2 already tests Volume Profile (POC, Value Area). Specifically test Coulling's two additions on 2022 and 2023 SPY separately: (a) up-vs-down bar color ratio inside the POC/HVN bin, and (b) time-normalized VAP density rate (high volume packed into few bars) as a predictor of breakout speed / rejection rate vs random levels.
Conflicts: None (complements standard Market Profile / Volume Profile POC & VA already in Layer 2).
```



---

## Book #3: *Trades About to Happen: A Modern Adaptation of the Wyckoff Method* — David H. Weis (1st ed., Wiley, 2013)

*(Note: Source is the Wiley ebook edition without printed page numbers; page citations use `pdf p. XX` matching the 191-page ebook pagination alongside exact Chapter and Figure numbers.)*

---

### Method 2.5 — Trading Range Boundaries, Ice Lines, Axis Lines, Crisscross Areas & Vertical Acceleration Zones

```
Layer: 2 (cross-ref L4 Methods 4.15–4.18, L5 Method 5.6)
Method name: Wyckoff Structural Horizontal Levels (Ice Line, Axis Line, Crisscross Area & Vertical Breakout Zone)
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 1 (pdf pp. 18–19, Fig. 1.1), Chapter 2 (pdf pp. 21–24, Figs. 2.1–2.3), Chapter 3 (pdf pp. 35–38, 42–44, Figs. 3.1, 3.9–3.10), Chapter 4 (pdf p. 61, Fig. 4.7), Chapter 5 (pdf pp. 85–88), Chapter 7 (pdf p. 103), Chapter 8 (pdf pp. 110–113, Figs. 8.1–8.3)
What it claims to identify or do: Defines four distinct horizontal price-action levels around which institutional supply/demand battles concentrate and high-probability turning points (springs, upthrusts, retests) emerge.
Exact rule:
  1. Trading Range Support ("Ice Line") & Resistance (Ch. 1–3, pdf pp. 18–24, 42–44):
     - Frame every lateral congestion with a horizontal Resistance line across swing highs and a horizontal Support line ("Ice Line", Bob Evans metaphor, pdf p. 42) across swing lows.
     - Nested ranges: large multi-week/multi-day ranges routinely contain smaller sub-ranges (Fig. 2.2, pdf p. 22).
     - After a decisive breakdown below an Ice Line, rallies back up to the underside of the Ice Line serve as resistance / shorting tests (Fig. 3.9–3.10 QQQ, pdf pp. 42–44).
  2. Axis Line (Ch. 2–3, pdf pp. 22–23, 35–36, Figs. 2.2–2.3, 3.1; citing Edwards & Magee):
     - A horizontal price level that has ALTERNATELY acted as both resistance AND support across >= 2 prior swings (role-reversal pivot around which prices repeatedly revolve).
     - Weis notes (pdf p. 23): the final rally in a top formation or final downswing in a bottom frequently pivots directly along an Axis Line.
     - Standalone rule: an Axis Line alone generates NO signal — only price/volume behavior AT the line triggers action (pdf p. 23).
  3. Crisscross Area (Ch. 4 pdf p. 61 Fig. 4.7; Ch. 8 pdf p. 113 Fig. 8.3):
     - A narrow horizontal band where a prior swing high and a later swing low (or vice versa) overlapped/intersected ("earlier struggle zone"). Mark as an active S/R zone for future pullbacks/springs.
  4. High-Volume "Vertical" Acceleration Area (Intro pdf p. 16; Ch. 5 pp. 85–88; Ch. 8 pp. 110–111; Ch. 9 pp. 120, 141):
     - Identify bars (or 2–3 bar bursts) where price accelerated sharply upward (Demand overcoming Supply, D/S) or downward (Supply overcoming Demand, S/D) on wide True Range and heavy volume.
     - Record the vertical price span [Low_burst, High_burst] (and its midpoint) as a prime pull-back target zone: subsequent corrections routinely pull back INTO this vertical span before resuming (Method 4.18).
  Numeric tolerances (touch band width, minimum swing separation, volume threshold for vertical burst): not specified by author. [Suggestion: horizontal zone tolerance = +/- 0.20 * ATR_20; vertical burst = bar TR >= 1.8 * median(TR_20) AND V_rel >= 1.50; Axis Line = horizontal zone with >= 1 confirmed swing-high rejection AND >= 1 confirmed swing-low bounce within rolling lookback.]
Timeframes it applies to: All timeframes — 1m, 5m, 15m, 1h, daily, weekly, monthly (Weis explicitly notes hourly charts have small ranges < 1% wide while daily ranges can span 20%, pdf p. 22).
Inputs needed: OHLCV + Layer 1 swing highs/lows across 1m, 15m, 1h, 4h, daily.
Parameters the author leaves open: Zone width tolerance, minimum bars to define a trading range (Weis explicitly says no prescribed minimum duration — e.g., 4 days of 5m bars = 320 bars is ample, pdf p. 73), lookback decay horizon.
How the author says to confirm it: Confirm all horizontal levels via bar-by-bar price/volume interaction at the level (Methods 3.18, 3.20) — follow-through vs lack of follow-through upon penetration.
Author's claimed result, if any: Claims big trades appear with far greater frequency around the edges of trading ranges than in the middle ("fishing where the fish live", Foreword & Ch. 1, pdf pp. 11, 18) (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately, compare price reaction rate (bounce/reversal or acceleration) at (a) Axis Lines (flipped S/R), (b) High-Volume Vertical Acceleration Zones (midpoints & bases), and (c) Crisscross zones vs simple one-sided swing highs/lows and random prices.
Conflicts: Strongly aligns with Book #2 Method 2.3 ("The House" role reversal), while adding two concrete Layer 2 objects absent from Coulling: High-Volume Vertical Acceleration Zones and Crisscross Areas.
```

---

### Method 2.6 — Normal & Reverse Trend Channels, Broadened Parallels, Line Confluences, Apexes & "Shell Diver's Tragedy"

```
Layer: 2 (cross-ref L1 trend regime, L3 Method 3.21 SOT, L4 Methods 4.15–4.17, L8 Method 8.8)
Method name: Normal/Reverse Trend Channels, Overbought/Oversold Channel Overshoots, Line Confluences & Apexes
Source: Trades About to Happen, David H. Weis, 1st ed. (2013), Chapter 2 (pdf pp. 24–34, Figs. 2.4–2.15), Chapter 3 (pdf pp. 36–50, Figs. 3.2–3.17)
What it claims to identify or do: Uses angled trend lines and parallel channels (especially Reverse Trend Lines) to define dynamic S/R, flag true overbought/oversold exhaustion better than oscillators, locate multi-line turning-point confluences, and spot equilibrium Apex coils.
Exact rule:
  1. Normal Trend Channel (Ch. 2 pdf pp. 24–28, Fig. 2.7):
     - Up-Channel: Draw Demand Line through two rising swing lows (1 -> 2, NOT cutting through intervening price bars; formally confirmed once price exceeds intervening high 3, pdf p. 25). Draw parallel Supply Line through intervening high 3 (or higher swing if intervening high cuts through price, pdf p. 28).
     - Down-Channel: Symmetric — Supply Line across two falling swing highs; parallel Demand Line across intervening low.
     - Overbought / Oversold Definition (pdf pp. 28, 36, 79): Price thrusting ABOVE the upper Supply Line of an up-channel = OVERBOUGHT (exhaustion alert); thrusting BELOW the lower Demand Line of a down-channel = OVERSOLD (exhaustion alert).
  2. Broadened Parallel Channel (Ch. 2 pdf pp. 26, 29, 33, Figs. 2.6, 2.9, 2.15):
     - After lateral consolidation breaks a trendline or a trend steepens, anchor a SECOND parallel line preserving the original slope rather than redrawing an artificially shallow trendline.
  3. Reverse Trend Line & Reverse Trend Channel (Ch. 2 pdf pp. 29–33, Figs. 2.10–2.14; Ch. 3 pdf pp. 41–42):
     - Steep Uptrend: Draw Reverse Trend Line (dashed) across two RISING SWING HIGHS (1 -> 2); parallel line off intervening low (3) forms Reverse Up-Channel.
     - Steep Downtrend: Draw Reverse Trend Line across two FALLING SWING LOWS (1 -> 2); parallel off intervening high (3) forms Reverse Down-Channel.
     - Reversal Alert Rule (pdf pp. 30–32): A thrust/overshoot ABOVE an upward Reverse Trend Line (or BELOW a downward Reverse Trend Line) is Weis's highest-conviction trend-reversal alert ("No other trend line break has such predictive value", pdf p. 32).
     - Breadth variant noted (pdf p. 30): Count how many constituent stocks per day reach/exceed their upward Reverse Trend Lines — a surge in this count signals broad index vulnerability to a downturn.
  4. Converging Lines (Wedge) & Apex (Ch. 2 pdf p. 30; Ch. 3 pdf pp. 37, 44–50, Figs. 3.4, 3.11–3.17):
     - Normal Trend Line + Reverse Trend Line converging = Wedge (visualizes Shortening of Thrust -> tiring trend, pdf pp. 30, 37; Weis calls it the ONLY chart pattern of significance, pdf p. 30).
     - Converging downtrend line + uptrend line = Apex (equilibrium compression). Standalone Apex has ZERO directional bias (pdf p. 44) -> resolve solely via price tightness + volume/close clues (e.g., gradual hardening of price vs inability to hold rallies, Wyckoff quote pdf p. 45).
  5. Nexus / Confluence of Lines (Ch. 2 pdf p. 32; Ch. 3 pdf pp. 37, 42):
     - Flag any price-time coordinate where >= 2–3 distinct lines intersect (horizontal S/R + channel boundary + trend line) as an elevated turning-point alert zone.
  6. "Shell Diver's Tragedy" Post-Trendline-Break Rule (Ch. 2 pdf pp. 28–29, Bob Evans):
     - NEVER short automatically on a simple uptrend Demand Line break (pdf p. 24). Watch the ensuing rebound: if price fails to reach the upper Supply Line / prior high and rolls over -> trend reversal confirmed; if it surges to new highs -> uptrend resumes.
  Numeric tolerances (line-touch tolerance, overshoot depth, confluence radius): not specified by author. [Suggestion: construct lines causally from Layer 1 confirmed swings; touch/confluence radius = 0.25 * ATR_20; overshoot = bar High > Reverse_Up_Line + 0.10 * ATR_20 (or Low < Reverse_Down_Line - 0.10 * ATR_20).]
Timeframes it applies to: 5m, 15m, 1h, daily, weekly, monthly (Fig. 2.11 shows 5m intraday reverse channels; Fig. 2.12 shows daily S&P).
Inputs needed: OHLCV + Layer 1 confirmed swing highs/lows (plus constituent stock universe for the reverse-trendline breadth count variant).
Parameters the author leaves open: Exact swing definition used to anchor lines, minimum bar span between anchors, overshoot threshold, max line age.
How the author says to confirm it: Weis explicitly states (pdf p. 37) he rarely trades on lines alone — always confirm channel overshoots, confluences, and apexes with bar range, close position, and volume / wave volume (Methods 3.18, 3.20).
Author's claimed result, if any: Claims Reverse Trend Line overshoots have higher predictive value than any other trend line break (pdf p. 32) and cites S&P daily Oct 2011 overshoot leading to a 142-pt drop (Fig. 2.12); no statistical backtest (author's claim, unverified).
How it could be measured:
  - Programmatically construct causal Normal Channels and Reverse Trend Lines from Layer 1 confirmed swings on 2022 and 2023 SPY/ES (15m, 1h, daily); test whether overshoots beyond Reverse Trend Lines produce statistically higher forward reversal returns (5/15/30 bars) than standard RSI overbought/oversold or random bars.
  - Test the reverse-trendline breadth count across Layer 0's megacap/ETF universe as a daily/hourly SPY reversal filter.
Conflicts: Directly contrasts with Book #2 Method 4.12 where Anna Coulling dismisses traditional 3-touch trendlines as firing too late — Weis keeps trendlines & channels (anchored on just 2 swings, not 3) specifically for overbought/oversold overshoots, reverse trend lines, and line confluences, while agreeing with Coulling NEVER to enter blindly on a raw trendline break alone (pdf p. 24).
```

---

## Book #5: *Maximum Trading Gains with Anchored VWAP* — Brian Shannon, CMT (1st Printing, 2023)

*(Note: Source is the 409-page digital PDF without printed body page numbers; page citations use `pdf p. XX` alongside exact Part, Chapter, Section, and Chart/Table numbers.)*

---

### Method 2.7 — Anchored VWAP (`AVWAP`) Formula & Complete Event/Time/Price Anchor Taxonomy

```
Layer: 2 (cross-ref L0 Method 0.1, L3 Methods 3.23–3.24, L4 all AVWAP setups, L5 Method 5.8)
Method name: Anchored VWAP (AVWAP) Calculation & 4-Category Anchor Taxonomy (Calendar, Macro/High-Vol, Price/Swing/Gap, Overnight-ES/IPO)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part I Ch. 1 (pdf pp. 34–37, Chart 1.1), Part I Ch. 5 ("VWAP Calculation", "Data Settings", pdf pp. 82–85, Charts 5.1, 5.4–5.5), Part II Ch. 4 ("Where to Set the Anchor", pdf pp. 158–185, Charts 4.1–4.13), Part II Ch. 9 ("Futures versus ETFs", pdf pp. 287–289), Part II Ch. 11 ("IPO Trades with the AVWAP", pdf pp. 314–330, Charts 11.2–11.10)
What it claims to identify or do: Computes exact dynamic volume-weighted equilibrium levels ("hidden" support/resistance) anchored from economically and psychologically meaningful starting points shared by institutional and retail participants.
Exact rule:
  1. CORE FORMULA (Part I Ch. 5, pdf pp. 82, 85):
     From any anchor bar t_0 forward to current bar t (computed on 1-minute bars for maximum non-tick accuracy):
       P_i = (Open_i + High_i + Low_i + Close_i) / 4      [OHLC/4, author's explicit choice, pdf p. 85]
       AVWAP(t_0 -> t) = [ sum_{i = t_0}^{t} (P_i * Volume_i) ] / [ sum_{i = t_0}^{t} Volume_i ]
     - Each share receives equal weight ("one share, one vote", pdf p. 77).
     - Traditional Daily VWAP is the special case where t_0 = first 1m bar of the current RTH session (09:30 ET) and resets each day (pdf p. 34).
  2. FOUR MANDATORY ANCHOR CATEGORIES (Part II Ch. 4, pdf pp. 158–185; Ch. 9, pdf pp. 287–289; Ch. 11, pdf pp. 317–319):
     A. TIME-BASED CALENDAR ANCHORS (pdf pp. 171–178, Charts 4.7–4.10 — zero subjectivity, driven by institutional execution mandates):
        - Intraday Daily VWAP: 09:30 ET open of current day.
        - Week-to-Date (WTD): first bar of Monday (author keeps on all charts every week, pdf p. 172).
        - Month-to-Date (MTD): first bar of calendar month (pdf p. 173).
        - Quarter-to-Date (QTD): first bar of calendar quarter (pdf pp. 174–176).
        - Year-to-Date (YTD): first bar of calendar year — AND retain Prior-Year YTD AVWAP well into the new year (author shows relevance 15+ months later, Chart 4.10 pdf pp. 177–178).
     B. FUNDAMENTAL / MACRO & HIGH-VOLUME SHOCK ANCHORS (pdf pp. 158, 160–168, Charts 4.1–4.4):
        - Any bar/event with V_bar >= 1.5 * normal_volume AND larger-than-normal price move (gap or range breakout).
        - Macro releases directly applicable to SPY/ES: FOMC 14:00 ET announcement bar (Chart 4.4, pdf pp. 167–168), CPI, PPI, GDP, Jobs (NFP) reports, elections.
        - Single-stock catalysts: quarterly earnings report first RTH bar (Chart 4.3, pdf pp. 165–166), FDA, M&A, major news.
     C. PRICE-BASED TECHNICAL ANCHORS (pdf pp. 168–171, 180–182, Charts 4.5–4.6, 4.13):
        - Major Swing Highs & Swing Lows — STRICTLY CAUSAL ACTIVATION: anchor is retroactively placed at the swing bar t_0 ONLY AFTER confirmation (e.g., once price breaks below daily VWAP in Chart 5.1 pdf p. 77, breaks a prior low in Chart 5.1 pdf p. 187 / Chart 6.3 pdf p. 212, or builds momentum away in Chart 4.6 pdf p. 170).
        - Price Gaps (first RTH candle of gap day, Chart 4.13 pdf p. 181; see Method 4.24).
        - Handoff acceleration pivots (Method 2.9).
     D. SESSION / SPECIAL ZERO-POINT ANCHORS:
        - Overnight (ON) Futures AVWAP (Part II Ch. 9, pdf p. 289): anchor at start of ES Globex overnight session (18:00 ET prior evening) on SPY gap days.
        - Extended-Hours AVWAP (pdf p. 288): anchor at pre/post-market start when EH volume is unusually high.
        - Multi-Day Rolling-Origin AVWAP (Part II Ch. 8, pdf pp. 246, 260 fn. 1): anchor at 09:30 ET of Day t-1 ("2-day AVWAP") or Day t-2 ("3-day AVWAP") following a strong trend day.
        - IPO AVWAP (Part II Ch. 11, pdf pp. 317–319, Chart 11.2 — single stocks): anchor at Minute 1 (first trade print) AND on Day 1 only also anchor a second AVWAP at Minute 2 to exclude opening-print volume skew; after Day 1 drop the Minute-2 anchor.
  3. ANTI-CURVE-FITTING & CLEANUP RULE (Part II Ch. 4, pdf p. 182; Part II Ch. 6, pdf p. 211):
     - NEVER place anchors at random bars to "curve-fit" desired support/resistance.
     - Remove an anchor if price fails to move meaningfully away and turns sideways/choppy.
Timeframes it applies to: Computed on 1m OHLCV; projected across 1m, 5m, 15m, 30m, 65m, 195m, daily, weekly.
Inputs needed: 1m OHLCV (SPY + ES Globex), Layer 1 confirmed swing highs/lows, macro release timestamps (FOMC 14:00 ET, CPI/NFP 08:30 ET), calendar boundaries (D/W/M/Q/Y).
Parameters the author leaves open: Exact swing confirmation criterion (to activate a swing-H/L anchor causally), maximum age/expiration of historical swing/gap AVWAPs (author shows valid reactions 9–15 months later, Charts 4.1, 4.10, 9.6), and max number of simultaneous active AVWAPs. [Suggestion: bind causal swing anchors directly to Layer 1 frozen swings (`15m/1h/4h/daily`), plus deterministic calendar anchors (Daily, 2-Day, WTD, MTD, QTD, YTD, Prior-YTD), ES Overnight open, and FOMC/CPI/NFP event bars — zero manual curve-fitting!]
How the author says to confirm it: Confluence with other technical levels (prior horizontal S/R, 50-DMA, multiple AVWAPs clustering in the same zone) increases significance (Part II Ch. 2, pdf p. 116).
Author's claimed result, if any: Claims AVWAP reveals "hidden" S/R levels invisible on price-only charts (Charts 2.6–2.9, 3.8–3.11, 11.4); no empirical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES 1m & 15m bars separately, measure price reaction rate (bounce/stall/rejection within K bars) at each deterministic anchor family — (1) Daily VWAP, (2) 2-Day AVWAP, (3) ES Overnight AVWAP, (4) WTD/MTD/QTD/YTD AVWAP, (5) FOMC/CPI AVWAP, (6) Layer-1 Swing H/L AVWAP, (7) High-Vol `>= 1.5x` Gap/Breakout AVWAP — versus matched random price levels drawn from the same intraday range distribution!
Conflicts:
  - Fills a major gap in Books #1–#3 (none of Kakushadze/Serur, Coulling, or Weis define Anchored VWAP).
  - Causal activation lag for swing anchors mirrors Book #3's Weis Wave/Renko causality caveat: automated backtests MUST NOT activate a swing-high/low AVWAP before the swing pivot is causally confirmed!
```

---

### Method 2.8 — Dynamic AVWAP S/R Role Reversal ("Tap & Crap" / "Kiss & Run"), Porosity & Touch-Count Decay

```
Layer: 2 (cross-ref L3 Method 3.23, L4 Methods 4.20 & 4.24, L5 Method 5.8, L8 Method 8.11)
Method name: AVWAP Dynamic Support/Resistance Role Reversal, Porosity Zone & Touch-Count Exhaustion Rule
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 2 ("What is Support/Resistance", "How do We Use S&R", "Rising/Declining AVWAP Takeaways", pdf pp. 102–112, 121–124), Part II Ch. 3 ("Option A: Porosity", "Price Has Memory: Support Becomes Resistance / Resistance Becomes Support", "Key Levels and Price Targets", "Going Deeper: Support and Resistance Failure", pdf pp. 131, 139–157, Charts 3.5–3.21), Part II Ch. 4 (Chart 4.13, pdf pp. 181–182)
What it claims to identify or do: Defines AVWAP as a porous dynamic zone ("level of interest") whose first 1–2 touches yield the strongest reactions, whose repeated rapid tests signal imminent breakdown/breakout failure, and whose broken S/R flips polarity.
Exact rule:
  1. "LEVEL OF INTEREST" & POROSITY (Part II Ch. 2 pdf pp. 105–107; Ch. 3 pdf p. 131):
     - Treat every AVWAP as a "potential" S/R zone ("level of interest"), NOT an automatic limit-order bounce price ("Fear knows no Support; Greed knows no Resistance", pdf p. 106).
     - Porosity (citing Paul Levine, PhD, pdf p. 131): price often undershoots slightly or briefly pierces through an AVWAP before reversing — it is an area, not an exact single tick.
     - Zone half-width: not specified numerically. [Suggestion: porosity zone = AVWAP +/- 0.15 * ATR_20 to 0.25 * ATR_20 (matching Coulling's Elastic Band calibration).]
  2. TOUCH-COUNT DECAY RULE (Part II Ch. 2 pdf pp. 121–122, 124; Ch. 3 Charts 3.18–3.21 pdf pp. 146, 152–156; Ch. 4 Chart 4.13 pdf p. 182):
     - Touches #1 and #2 of a freshly sloped AVWAP have the HIGHEST probability of producing a vigorous bounce (rising AVWAP) or quick selloff (declining AVWAP).
     - Touch #3+ with shrinking bounce amplitude, decreasing time between touches, and a flattening AVWAP slope = EXHAUSTION / IMMINENT FAILURE ("the more times and more frequently S/R gets tested without a bounce away, the more likely it is to fail in the near term", pdf pp. 122, 124, 154).
     - Action on exhaustion: tighten stops on open trend trades (Method 8.11) and stop taking new continuation entries at that AVWAP.
  3. DYNAMIC ROLE REVERSAL ("PRICE HAS MEMORY", Part II Ch. 3, pdf pp. 139–149):
     - Support -> Resistance ("AVWAP Tap and Crap" / "AVWAP Thump and Dump", Chart 3.7 pdf p. 141): once price decisively breaks below a rising/flat AVWAP that previously acted as support, subsequent rallies back up to the underside of that same AVWAP attract trapped-long breakeven selling + fresh shorts -> dynamic Resistance.
     - Resistance -> Support ("AVWAP Kiss and Run" / "AVWAP Tap and Snap", Charts 3.12–3.15 pdf pp. 146–149): once price decisively breaks above a declining/flat AVWAP that previously acted as resistance, subsequent pullbacks to the topside of that same AVWAP attract trapped-short covering + sidelined buyers -> dynamic Support.
  4. OPPOSING PRIOR-EXTREME AVWAP AS DYNAMIC TARGET / OBSTACLE (Part II Ch. 3, Charts 3.16–3.17, pdf pp. 150–152):
     - In an advance with no nearby horizontal resistance, plot an AVWAP from the most significant prior major swing HIGH -> mark it as a dynamic overhead Resistance / stop-tightening level.
     - Symmetrically, in a decline, plot an AVWAP from the prior major swing LOW -> mark as a dynamic downside Support / short-covering level.
Timeframes it applies to: All timeframes (1m, 5m, 15m, 30m, 65m, daily).
Inputs needed: Active AVWAPs (Method 2.7), OHLCV, ATR (for [Suggestion] porosity band), touch counter and bounce-amplitude tracker per anchor.
Parameters the author leaves open: Exact porosity tolerance band, minimum bar separation between two distinct "touches", exact bounce-amplitude shrinkage defining a "weak bounce", and exact clearance confirming a polarity flip. [Suggestion: distinct touches separated by >= 5 bars where price exits the +/- 0.25*ATR porosity band; track bounce_ratio_k = bounce_height_k / bounce_height_1; flag decay when touch_count >= 3 AND bounce_ratio_k < 0.50.]
How the author says to confirm it: Observe price behavior around the Level of Interest on a shorter timeframe; confirm bounce/rejection via Option B momentum away from AVWAP (Method 5.7) before committing capital.
Author's claimed result, if any: Extensive chart walkthroughs across 15m, 30m, 65m, and daily charts (Charts 3.5–3.21); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES separately:
    1. Stratify AVWAP touch outcomes (bounce continuation vs breakdown) strictly by touch number (`touch #1`, `touch #2`, `touch #3`, `touch #4+`) to verify whether edge decays monotonically after touch #2.
    2. Measure rejection/bounce hit-rate on polarity-flipped AVWAPs ("Tap & Crap" / "Kiss & Run") vs non-flipped touches and random levels.
Conflicts:
  - Parallels Book #2 Method 2.3 ("Elastic Band" porosity & horizontal "The House" role reversal) and Book #3 Method 2.5 ("Axis Line" horizontal role reversal), but extends both into a **sloped, volume-weighted dynamic line** that captures intraday/multi-day institutional cost basis.
```

---

### Method 2.9 — AVWAP Handoff ("Layering") — Multi-Layer Dynamic Trend S/R Stack

```
Layer: 2 (cross-ref L2 Method 2.7, L4 Method 4.22, L8 Method 8.9)
Method name: AVWAP Handoff / Layering (Stacked Acceleration Anchors)
Source: Maximum Trading Gains with Anchored VWAP, Brian Shannon, CMT, 1st Printing (2023), Part II Ch. 4 ("Handoff", Chart 4.11, pdf pp. 178–179), Part II Ch. 6 ("New Anchor Points in a Trend (The Handoff)", Charts 6.1–6.7, pdf pp. 206–222)
What it claims to identify or do: Captures multi-speed trend acceleration by anchoring successive new AVWAPs at each confirmed bounce off (or near) an existing AVWAP, creating a layered stack of dynamic support/resistance floors.
Exact rule:
  1. UPTREND HANDOFF CONSTRUCTION (Charts 6.1–6.2, 6.5, pdf pp. 207–211, 216–217):
     - Start with an active primary rising AVWAP_0 anchored at initial swing low / event t_0.
     - Price pulls back to touch (or nearly touch — author explicitly notes in Chart 6.4 pdf pp. 214–215 that exact touch is NOT mandatory, capturing trend essence matters more than textbook perfection) AVWAP_0 at swing low t_1.
     - Wait strictly causally until price bounces vigorously away from t_1 and establishes renewed upward acceleration (e.g., breaks to a higher high or clears short-term resistance).
     - Anchor a NEW AVWAP_1 at bar t_1 ("Handoff #1") while KEEPING AVWAP_0 active on the chart as deeper secondary support.
     - Repeat on subsequent pullbacks to AVWAP_1 (creating AVWAP_2 at t_2, AVWAP_3 at t_3, etc. — "layering", Chart 6.1 pdf pp. 208–209).
  2. DOWNTREND HANDOFF CONSTRUCTION (Charts 6.3–6.4, 6.6, pdf pp. 212–218):
     - Mirror image: start with declining AVWAP_0 from initial peak t_0; when price rallies to/near AVWAP_0 at lower-high t_1 and accelerates sharply downward to a new lower-low, anchor AVWAP_1 at t_1 while retaining AVWAP_0 as overhead secondary resistance.
  3. ANCHOR PRUNING RULE (pdf p. 211):
     - Delete/deactivate a Handoff AVWAP if price fails to accelerate away and drifts sideways across it.
  Exact proximity for "nearly touched" and minimum acceleration distance to trigger a Handoff: not specified by author.
  [Suggestion: trigger Handoff_k at confirmed Layer 1 swing low t_k when (a) low(t_k) <= AVWAP_{k-1}(t_k) + 0.50 * ATR_20 and low(t_k) >= AVWAP_{k-1}(t_k) - 0.50 * ATR_20 (near-touch porosity), AND (b) subsequent price makes a new swing high exceeding prior swing high by >= 0.50 * ATR_20.]
Timeframes it applies to: All timeframes — explicitly shown on 2m intraday (Charts 6.5–6.6), 30m (Chart 6.7), daily (Charts 6.2–6.4), and weekly (Chart 6.1).
Inputs needed: 1m OHLCV, active AVWAP stack, Layer 1 confirmed swing highs/lows.
Parameters the author leaves open: Near-touch distance tolerance, minimum acceleration move required to confirm a handoff, maximum depth of stacked layers retained.
How the author says to confirm it: Always recognize and attach the Handoff anchor strictly AFTER the renewed impulse move is underway (pdf pp. 212–213); use the newest Handoff AVWAP for tighter entries/stops and older AVWAPs for deeper pullback zones.
Author's claimed result, if any: Annotated walkthroughs across 2m, 30m, daily, weekly (Charts 6.1–6.7); no statistical backtest (author's claim, unverified).
How it could be measured:
  - On 2022 and 2023 SPY/ES trending days (1m/5m/15m) and multi-day swings, measure whether bounce/continuation hit-rate and average risk-to-reward improve when anchoring fresh Handoff AVWAPs at each trend pullback vs tracking only the single initial session/swing AVWAP.
Conflicts: None with Books #1–#3 (novel Brian Shannon contribution; complements Book #3 Method 2.6 nested trend channels).
```

---

## Book #4: *Investing with Volume Analysis* — Buff Pelz Dormeier, CMT (1st Printing, FT Press, 2011)

*(Note: Source is the 353-page FT Press 1st-printing PDF, 305 body pages; `pdf p. = printed p. + 19`. All printed 1st-edition typesetting/equation bugs visually verified and explicitly flagged with safe `[Suggestion]` formulas.)*

---

### Method 2.10 — 3-Touch Demand/Supply Trendlines, Bar Extreme Barriers & Horizontal Volume-at-Price (`VAP`) Nodes

```
Layer: 2 (cross-ref L1 frozen swings, L3 Method 3.28, L4 Method 4.26)
Method name: 3-Touch Demand/Supply Trendlines, Bar High/Low Barriers & Volume-at-Price (VAP) S/R Levels
Source: Investing with Volume Analysis, Buff Pelz Dormeier, CMT, 1st ed. (2011), Ch. 3 (pp. 28–29 [pdf pp. 47–48]), Ch. 5 ("Support and Resistance", "Trends", Figs. 5.2–5.4, pp. 43–46 [pdf pp. 62–65]), Ch. 7 ("Drawing Trend Lines", Figs. 7.1–7.2, pp. 74–77 [pdf pp. 93–96]), Ch. 10 ("Volume at Price", Figs. 10.3–10.5, pp. 122–123 [pdf pp. 141–142])
What it claims to identify or do: Defines diagonal support/resistance via strict 3-touch trendlines, horizontal price-bar extreme barriers, and horizontal high-volume-at-price shelves where heavy prior ownership creates support/resistance.
Exact rule:
  1. STRICT 3-TOUCH TRENDLINE DEFINITION (Ch. 7, pp. 75–76, Figs. 7.1–7.2):
     - Minimum chart sample: "at least 20 or more" bars to detect a trend properly (p. 75).
     - "It takes TWO points to draw a line and AT LEAST THREE points to establish a trend" (p. 76).
     - Uptrend ("Rising Support / Demand Line"): connect the lowest bar to a subsequent higher trough, then confirm ONLY when a 3rd higher trough aligns along that same line angle; steeper pitch = stronger optimism; downward pitch drop = rising supply warning.
     - Downtrend ("Falling Resistance / Supply Line"): connect >= 3 aligned falling swing highs; steeper pitch = faster pessimism; upward pitch shift = rising demand warning.
     - More aligned touches = stronger support/resistance barrier (p. 76).
  2. SINGLE-BAR HIGH/LOW RESISTANCE & SUPPORT EXCEPTION (Ch. 3, p. 29; Ch. 6, p. 60):
     - Bar High = sellers' resistance stronghold, EXCEPT when Close == High (buyers simply ran out of time — no real resistance formed).
     - Bar Low = buyers' support stronghold, EXCEPT when Close == Low (bulls saved by the bell — no real support formed).
  3. HORIZONTAL VOLUME AT PRICE (VAP, Ch. 10, pp. 122–123, Figs. 10.3–10.5):
     - Plot cumulative shares traded horizontally along the vertical price axis; the longest horizontal VAP bars mark thick institutional cost-basis shelves acting as major support/resistance (author notes VAP is mostly used on intraday charts, p. 122).
  Numeric angular alignment tolerance for 3-touch trendlines and VAP bin width: not specified by author.
  [Suggestion: fit 3-point diagonal lines across Layer 1 swing lows/highs with residual tolerance <= 0.25 * ATR_20; VAP bin width = 0.15% of SPY price or 0.25 * ATR_15m.]
Timeframes it applies to: Monthly (primary), Weekly (intermediate), Daily (short-term), and Intraday (hours/minutes/ticks, p. 75).
Inputs needed: OHLCV + Layer 1 swing highs/lows.
Parameters the author leaves open: Exact collinearity tolerance for 3rd trendline touch, VAP bin count and rolling window.
How the author says to confirm it: Any valid break of a 3-touch trendline or S/R barrier MUST be validated by high volume; a low-volume break discounts the validity of the countertrend (Ch. 7, p. 78).
Author's claimed result, if any: Qualitative illustrations (Figs. 7.1–7.2, 10.3–10.5); no empirical backtest (author's claim, unverified).
How it could be measured:
  - Compare 3-touch diagonal trendlines (Dormeier) vs 2-swing Normal/Reverse channels (Book #3 Weis Method 2.6) vs horizontal Layer 2 swings/VAP on 2022–2023 SPY/ES reaction rates and breakout follow-through (high-vol vs low-vol breaks).
Conflicts:
  - **DIRECT CONFLICT WITH BOOK #2 (Coulling Method 2.3) & BOOK #3 (Weis Method 2.6):** Coulling explicitly rejects 3-touch trendlines as too late (using 3-bar Isolated Pivots instead) and Weis draws trendlines on just **2 swings**, whereas Dormeier strictly requires **>= 3 aligned touches** before calling a line an established trend (`p. 76`).
```

---

## Book #9: *Day Trading with Short Term Price Patterns and Opening Range Breakout* — Toby Crabel (Traders Press, 1990)

### Method 2.11 — Crabel `Stretch` Formula, `ORB` / `ORBP` Levels, `Pioneer Range` & `Moves-Away-From-Open` Reference Tiers

```text
Layer: 2 (cross-ref L0 09:30 ET RTH open, L3 Methods 3.41–3.42, L4 Methods 4.36–4.38)
Method name: 10-Day `Stretch` Calculation, `ORB`/`ORBP` Trigger Levels, `Pioneer Range` & `Moves-Away-From-Open` (`0% / 50% / 100%`) Reference Grid
Source: Crabel (1990), Ch. 1 "Opening Range Breakout I" (pdf pp. 13–14, 18), Ch. 3 "Moves Away From the Open — Critical Points" (pdf pp. 27–38, visually verified S&P table on pdf p. 32 / printed p. 20), Ch. 4 (pdf pp. 39–46), & Appendix (pdf pp. 295–296)
What it claims to identify or do: Establishes the exact dynamic intraday breakout distance (`Stretch`) above/below the `09:30 ET` RTH open (or 30-second Opening Range) where opening noise ends and directional intraday trend begins, plus three critical intraday reference levels (`Open`, `50%` midpoint of initial move, and `100%` breakout level) that anchor bias and pullback entries for the next `2–3` hours.
Exact rule:
  1. **10-Day `Stretch` Formula (`pdf pp. 13, 296`):**
     - For each of the previous `10` trading days `i = t-10 .. t-1`, compute the smaller distance from that day's RTH open to its nearest daily extreme (measuring typical "head-fake" noise off the open):
       `d_i = min(High_i - Open_i, Open_i - Low_i)`.
     - `Stretch_t = (1 / 10) * sum_{i=t-10}^{t-1} d_i`.
  2. **Opening Range (`OR`) & Breakout Levels (`pdf pp. 13, 295`):**
     - `OR` = High and Low of the first `30 seconds` of RTH trade (`09:30:00–09:30:30 ET`; in Crabel's later tables he simplifies to exact `Open_t` for uniform comparison, `pdf p. 6`).
     - **Symmetric `ORB` Levels:**
       * `ORB_Long  = OR_High + k * Stretch_t` (default `k = 1.0`, or `Open_t + k * Stretch_t`).
       * `ORB_Short = OR_Low  - k * Stretch_t` (default `k = 1.0`, or `Open_t - k * Stretch_t`).
       * First stop hit establishes position; opposite `ORB` level is initial protective stop.
     - **Directional `ORBP` (ORB Preference) Nullification Rule (`pdf pp. 13, 294`):** When higher-TF trend / Daily Bias (`3.44`) favors only ONE side, rest ONLY the bias-side entry stop — **if price hits the opposite `ORB` level FIRST, the `ORBP` is nullified and the resting stop order is immediately cancelled.**
  3. **Intraday Session Bias & `0% / 50% / 100%` Critical Reference Tiers (`pdf pp. 18, 27–32`):**
     - Whichever side of `Open +/- Stretch` trades first defines directional intraday bias for the next **`2–3 hours`** (`pdf p. 18`).
     - Once price moves `M` points off the open, track three critical pullback/close reference levels: `(1) Open`, `(2) Open +/- 0.50 * M`, and `(3) Open +/- M`.
     - Visually verified **S&P 500 `1982–1988` Control Table (`pdf p. 32`)** for moves of `80 / 160 / 300 / 600` pts (`~0.3% / 0.6% / 1.2% / 2.4%`):
       * **Moves Above Open:** Close > Open = `76% / 88% / 93% / 92%`; Close > `50%` = `68% / 79% / 86% / 88%`; Close > Indicated `100%` = `55% / 58% / 63% / 65%`.
       * **Moves Below Open:** Close < Open = `73% / 84% / 91% / 98%`; Close < `50%` = `64% / 72% / 76% / 89%`; Close < Indicated `100%` = `49% / 49% / 49% / 55%`.
  4. **Pioneer Range (Initial Balance — `pdf p. 295`):** First `60 minutes` of RTH trade (`09:30–10:30 ET`; author notes Stock Indexes historically used `open` to `1:30` CT in pit Market Profile) — range extension beyond Pioneer Range signals Other-Time-Frame (`OTF`) initiating flow.
Timeframes it applies to: Daily RTH open (`09:30 ET`) projected onto `1m` and `5m` intraday charts of `SPY` and `MES`.
Inputs needed: Trailing `10` RTH daily `(Open, High, Low)` bars and live `1m` / `30s` RTH open price.
Parameters the author leaves open:
  - Stretch multiplier `k` (`k = 1.0` default in Ch. 1, while later chapters test fixed `80` and `160` S&P pts ≈ `0.5×` to `1.2×` Stretch: "not specified" -> [Suggestion: test `k in {0.5, 0.75, 1.0, 1.25}` × `Stretch_10` AND `ATR(10)`-normalized fixed tiers `{0.25, 0.50, 0.75, 1.0} * ATR_10` on `2022` and `2023` SPY/MES separately]).
  - Exact `OR` window on modern 1m bar data (`30s` vs exact `09:30` Open vs `1m` bar H/L -> [Suggestion: use exact `09:30:00` RTH Open as baseline matching Ch. 3–35 tables, and ablate against `1m` and `5m` opening-range H/L]).
How the author says to confirm it: Use the `Moves-Away-From-Open` empirical probability table as the **mandatory control group** against which every contraction/expansion/pattern filter in the book is benchmarked (`pdf p. 6`).
Author's claimed result, if any: Visually verified S&P 500 `1982–1988` (`pdf p. 32`): after a `+160` pt (`~0.6%`) move above open, S&P closed above open `88%` of the time and above `+80` pts (`50%`) `79%` of the time; after `-160` pts below open, closed below open `84%` and below `-80` pts `72%` (author's historical study, gross / unverified on 2022–2023).
How it could be measured: Replicate Crabel's exact `Moves-Away-From-Open` control table on `2022` (bear) and `2023` (bull) `SPY`/`MES` RTH sessions at `k * Stretch_10` (`k = 0.5, 1.0, 1.5, 2.0`), measuring close-beyond-Open, close-beyond-`50%`, and close-beyond-`100%` hit rates.
Conflicts: Complements Book #5 (`Method 2.7` RTH Open AVWAP & Overnight ES AVWAP) and Book #1 (`Method 2.1` Floor Pivots): `Open +/- Stretch` gives a volatility-adaptive breakout boundary right from `09:30 ET` before intraday AVWAP has separated from spot.
```
